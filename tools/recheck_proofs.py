#!/usr/bin/env python3
"""recheck_proofs.py -- independently re-check solved Tamarin proof scripts WITHOUT oracle.py (round 5, R4-m7).

For every finished all-traces prove run in by_lemma/*/verdict.txt (or with --include-exists, exists-trace
runs too), copies the saved solved theory <track>/spthy/<run_id>.spthy into a fresh isolated temporary
directory containing NO oracle.py, and invokes:

    tamarin-prover --derivcheck-timeout=0 --open-chains=<N> [-D=...] solved.spthy +RTS ... -RTS

Because --prove is omitted and no oracle.py is present, Tamarin replays only the saved proof script inside
solved.spthy, verifying every step independently of the oracle that originally found it.  A run PASSES iff:
  - Tamarin exits cleanly (code 0),
  - the summary line for the target lemma matches verdict.txt's verdict (verified / falsified),
  - for all-traces verified proofs, the step count matches verdict.txt (for --stop-on-trace=SEQDFS bounded
    counterexamples such as h70, only the falsified verdict is compared; step count is informational), and
  - zero 'invalid proof step' annotations appear in Tamarin's output.

Usage:
    recheck_proofs.py --root <archive root> [--max-rss-mib N] [--only REGEX] [--include-exists]
                      [--tamarin PATH] [--ghc-heap 8G] [--threads 2] [--timeout 1800]
                      [--mem-max CAP] [--out <report.txt>]

Memory safety: --mem-max defaults to "" (no systemd cgroup wrapper; GHC -M is the only limit).
Pass --mem-max explicitly to enforce a hard cgroup v2 ceiling with MemorySwapMax=0 via
systemd-run --user (when available).  Keep --ghc-heap <= 80% of --mem-max so GHC stops cleanly
before cgroup throttling; e.g., for a strict 4 GiB laptop ceiling use:
    --max-rss-mib 4096 --ghc-heap 3G --mem-max 4G

Empirical memory telemetry: each invocation is measured with /usr/bin/time -v (falling back to
tools/gnu_time_shim.py if /usr/bin/time is absent) to capture Max RSS (RSS_MIB), and in systemd
cgroup mode also records kernel cgroup v2 memory.peak (CGROUP_MIB via tools/unit_exec.sh, falling
back to systemd-run stderr).  PEAK_MIB records max(RSS_MIB, CGROUP_MIB) for each checked proof.
Python >= 3.8, standard library only.
"""
import argparse
import datetime
import glob
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True

_BYTES_UNIT = {"": 1, "B": 1, "K": 1024, "M": 1024 ** 2, "G": 1024 ** 3, "T": 1024 ** 4, "P": 1024 ** 5}


def read_kv(path):
    rec = {}
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if ":" in line:
                k, v = line.split(":", 1)
                rec[k.strip()] = v.strip()
    return rec


def read_text_file(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def parse_mib(val):
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def resolve_time_cmd():
    if os.access("/usr/bin/time", os.X_OK):
        return ["/usr/bin/time"], "/usr/bin/time"
    shim = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gnu_time_shim.py")
    if os.path.isfile(shim):
        return [sys.executable, "-B", shim], "tools/gnu_time_shim.py"
    return None, "unavailable"


def parse_time_rss_mib(path):
    text = read_text_file(path)
    m = re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)", text)
    return round(int(m.group(1)) / 1024.0, 1) if m else None


def parse_cgroup_file(path):
    res = {"peak_mib": None, "oom_kill": None, "ceiling": None}
    text = read_text_file(path)
    if not text.strip():
        return res
    m = re.search(r"^memory\.peak=(\d+)\s*$", text, re.M)
    if m:
        res["peak_mib"] = round(int(m.group(1)) / 1048576.0, 1)
    m = re.search(r"^memory\.events\.oom_kill=(\d+)\s*$", text, re.M)
    if m:
        res["oom_kill"] = int(m.group(1))
    m = re.search(r"^cgroup_ceiling_reached=(yes|no)\s*$", text, re.M)
    if m:
        res["ceiling"] = m.group(1)
    return res


def parse_systemd_mem_peak_mib(text):
    m = re.search(r"Memory peak:\s*([0-9]+(?:\.[0-9]+)?)\s*([BKMGTP]?)(?:i?B)?\b", text)
    if not m:
        return None
    nbytes = float(m.group(1)) * _BYTES_UNIT[m.group(2)]
    return round(nbytes / 1048576.0, 1)


def fmt_mib(val):
    return ("%.1f" % val) if val is not None else "-"


def mem_stats_str(label, vals):
    if not vals:
        return "%s=n/a" % label
    return "%s max=%.1f median=%.1f" % (label, max(vals), statistics.median(vals))


def has_systemd_user():
    if not shutil.which("systemd-run") or not shutil.which("systemctl"):
        return False
    try:
        p = subprocess.run(["systemctl", "--user", "is-system-running"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           universal_newlines=True)
    except OSError:
        return False
    return p.stdout.strip() in ("running", "degraded", "starting")


def open_chains_of(root, rec, default="20"):
    """Resolve the --open-chains value used by the original run:
    1. explicit `open_chains` key in verdict.txt (round 5b / R5-e4),
    2. `--open-chains=N` in the run's recorded `runner_command:` line inside logs/<run_id>.systemd,
    3. `--open-chains=N` in `tamarin_flags`,
    4. fallback default (20)."""
    oc = rec.get("open_chains", "")
    if oc and oc.isdigit():
        return oc
    sysd_rel = rec.get("systemd", "")
    if sysd_rel and sysd_rel not in ("-", "NA"):
        sysd_path = os.path.join(root, sysd_rel)
        try:
            with open(sysd_path, "r", encoding="utf-8", errors="replace") as fh:
                txt = fh.read(65536)
            m = re.search(r"--open-chains=(\d+)", txt)
            if m:
                return m.group(1)
        except OSError:
            pass
    m = re.search(r"--open-chains=(\d+)", rec.get("tamarin_flags", "") or "")
    return m.group(1) if m else default


def summary_verdict(stdout, lemma):
    """Parse Tamarin's summary line for `lemma`, handling both `verified (N steps)` and
    `falsified - found trace (N steps)` / `falsified (N steps)` (round 5b, R5-m8)."""
    m = re.search(
        r"^\s*%s\s+\((all-traces|exists-trace)\):\s+(verified|falsified)(?:\s*-\s*[^(\n]+?)?\s+\((\d+)\s+steps?\)"
        % re.escape(lemma),
        stdout,
        re.M,
    )
    if m:
        return m.group(2), m.group(3)
    m2 = re.search(r"^\s*%s\s+\((all-traces|exists-trace)\):\s+(.+)$" % re.escape(lemma), stdout, re.M)
    return (m2.group(2).strip(), "") if m2 else ("missing", "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, help="campaign archive root")
    ap.add_argument("--tamarin", default=os.environ.get("TP") or shutil.which("tamarin-prover") or "tamarin-prover")
    ap.add_argument("--max-rss-mib", type=float, default=None,
                    help="only re-check runs whose recorded peak memory (cgroup_peak_mib / max_rss_mib) <= this MiB")
    ap.add_argument("--only", default="", help="extended regex filter on run_id")
    ap.add_argument("--include-exists", action="store_true", help="also re-check exists-trace solved scripts")
    ap.add_argument("--ghc-heap", default="8G", help="GHC RTS -M cap per proof check (default: 8G)")
    ap.add_argument("--mem-max", default="",
                    help="systemd-run MemoryMax cap (e.g. 4G with --ghc-heap 3G); empty = no systemd wrapper")
    ap.add_argument("--threads", type=int, default=2, help="GHC RTS -N threads (default: 2)")
    ap.add_argument("--timeout", type=int, default=1800, help="per-proof timeout in seconds (default: 1800)")
    ap.add_argument("--out", default="", help="optional path to write the report")
    a = ap.parse_args(argv)

    root = os.path.abspath(a.root)
    tamarin = os.path.abspath(a.tamarin) if (os.sep in a.tamarin or (os.altsep and os.altsep in a.tamarin)) else a.tamarin
    only_re = re.compile(a.only) if a.only else None
    use_sd = bool(a.mem_max) and has_systemd_user()
    if a.mem_max and not use_sd:
        sys.stderr.write("recheck_proofs: WARNING --mem-max requested but systemd-run --user unavailable; using GHC -M only\n")
    time_cmd, time_label = resolve_time_cmd()
    if time_cmd is None:
        sys.stderr.write("recheck_proofs: WARNING neither /usr/bin/time nor tools/gnu_time_shim.py found; RSS_MIB unavailable\n")
    unit_exec = os.path.join(os.path.dirname(os.path.abspath(__file__)), "unit_exec.sh")
    use_unit_exec = use_sd and os.path.isfile(unit_exec)
    cg_label = ("kernel memory.peak via unit_exec.sh" if use_unit_exec
                else ("systemd-run Memory peak" if use_sd else "none"))

    recs = []
    for vpath in sorted(glob.glob(os.path.join(root, "by_lemma", "*", "verdict.txt"))):
        r = read_kv(vpath)
        if r.get("kind") != "prove" or r.get("verdict") not in ("verified", "falsified"):
            continue
        if not a.include_exists and r.get("quantifier") != "all-traces":
            continue
        rid = r.get("run_id", "")
        if only_re and not only_re.search(rid):
            continue
        sp = r.get("spthy", "NA")
        if sp in ("NA", "", None) or not os.path.isfile(os.path.join(root, sp)):
            continue
        recs.append(r)

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sep = "-" * 149
    lines = [
        "PROOF RE-CHECK REPORT (oracle-free, round 5 / R4-m7)",
        "generated_utc: %s" % now,
        "root: %s" % root,
        "tamarin: %s" % tamarin,
        "filter_max_rss_mib: %s" % (a.max_rss_mib if a.max_rss_mib is not None else "none"),
        "caps: timeout=%ds ghc_heap=%s threads=%d systemd_mem_max=%s"
        % (a.timeout, a.ghc_heap, a.threads, a.mem_max if use_sd else "none"),
        "memory_probe: time=%s cgroup=%s; PEAK_MIB=max(RSS_MIB, CGROUP_MIB)" % (time_label, cg_label),
        "",
        "%-48s %-10s %-10s %-10s %-10s %-8s %10s %10s %10s %s"
        % ("RUN_ID", "STATUS", "VERDICT", "STEPS", "ORIG_ST", "WALL_S", "PEAK_MIB", "RSS_MIB", "CGROUP_MIB", "NOTE"),
        sep,
    ]
    passed = failed = skipped = 0
    peak_vals, rss_vals, cg_vals = [], [], []
    for r in recs:
        rid = r["run_id"]
        peak = parse_mib(r.get("cgroup_peak_mib")) or parse_mib(r.get("max_rss_mib"))
        if a.max_rss_mib is not None and peak is not None and peak > a.max_rss_mib:
            skipped += 1
            continue
        lemma = r["lemma"]
        quant = r.get("quantifier", "all-traces")
        orig_v = r["verdict"]
        orig_st = r.get("steps", "")
        flags = r.get("tamarin_flags", "")
        defs = r.get("defines", "-")
        defs_list = [] if defs in ("-", "NA", "") else defs.split()
        oc = open_chains_of(root, r)
        sp_path = os.path.join(root, r["spthy"])

        with tempfile.TemporaryDirectory(prefix="uptane-recheck-") as tmpd:
            # Isolated temp directory: explicitly NO oracle.py present.
            # All temporary timing/output/cgroup files live inside tmpd and are deleted on exit.
            dst = os.path.join(tmpd, "solved.spthy")
            shutil.copyfile(sp_path, dst)
            assert not os.path.exists(os.path.join(tmpd, "oracle.py"))
            time_path = os.path.join(tmpd, "recheck.time")
            out_path = os.path.join(tmpd, "recheck.out")
            err_path = os.path.join(tmpd, "recheck.err")
            cg_path = os.path.join(tmpd, "recheck.cgroup")

            tcmd = [tamarin, "--derivcheck-timeout=0", "--open-chains=" + oc]
            for d in defs_list:
                tcmd.append("-D=" + d)
            tcmd += ["solved.spthy", "+RTS", "-N%d" % a.threads, "-A64m", "-M%s" % a.ghc_heap, "-RTS"]
            base_cmd = ["timeout", "--signal=TERM", "--kill-after=30", str(a.timeout)] + tcmd
            timed_cmd = (time_cmd + ["-v", "-o", time_path] + base_cmd) if time_cmd else base_cmd
            if use_sd:
                sd_env = ["-E", "PYTHONDONTWRITEBYTECODE=1"]
                for var in ("PATH", "HOME", "LANG", "LC_ALL", "MAUDE_LIB"):
                    if os.environ.get(var):
                        sd_env += ["-E", "%s=%s" % (var, os.environ[var])]
                if use_unit_exec:
                    cmd = ["systemd-run", "--user", "--wait", "--collect",
                           "-p", "MemoryMax=" + a.mem_max, "-p", "MemorySwapMax=0",
                           "--working-directory=" + tmpd] + sd_env + [
                           "/bin/bash", unit_exec, out_path, err_path, cg_path, "--"] + timed_cmd
                else:
                    cmd = ["systemd-run", "--user", "--wait", "--collect", "--pipe",
                           "-p", "MemoryMax=" + a.mem_max, "-p", "MemorySwapMax=0",
                           "--working-directory=" + tmpd] + sd_env + timed_cmd
                cwd = None
            else:
                cmd = timed_cmd
                cwd = tmpd
            t0 = time.time()
            p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               universal_newlines=True)
            dt = time.time() - t0
            if use_sd and use_unit_exec:
                stdout_text = read_text_file(out_path) if os.path.isfile(out_path) else p.stdout
                stderr_text = read_text_file(err_path) if os.path.isfile(err_path) else p.stderr
                sd_stderr = p.stderr
            else:
                stdout_text = p.stdout
                stderr_text = p.stderr
                sd_stderr = p.stderr if use_sd else ""

            rss_mib = parse_time_rss_mib(time_path) if time_cmd else None
            cg_info = (parse_cgroup_file(cg_path) if (use_sd and use_unit_exec)
                       else {"peak_mib": None, "oom_kill": None, "ceiling": None})
            cg_mib = cg_info["peak_mib"]
            if use_sd and cg_mib is None:
                cg_mib = parse_systemd_mem_peak_mib(sd_stderr)
            avail_mib = [v for v in (cg_mib, rss_mib) if v is not None]
            peak_mib = max(avail_mib) if avail_mib else None
            if peak_mib is not None:
                peak_vals.append(peak_mib)
            if rss_mib is not None:
                rss_vals.append(rss_mib)
            if cg_mib is not None:
                cg_vals.append(cg_mib)

            got_v, got_st = summary_verdict(stdout_text, lemma)
            invalid = stdout_text.count("invalid proof step") + stderr_text.count("invalid proof step")
            seqdfs_bounded = ("--bound" in flags and orig_v == "falsified")
            added_sorry = 0
            if quant == "exists-trace" and orig_v == "verified" and got_st.isdigit() and orig_st.isdigit():
                # On re-load of an exists-trace proof script, Tamarin re-materialises each pruned sibling
                # branch as a 'by sorry' leaf and includes those leaves in the printed step count (R5-m8).
                with open(sp_path, "r", encoding="utf-8", errors="replace") as fh:
                    orig_sorry = fh.read().count("by sorry")
                added_sorry = stdout_text.count("by sorry") - orig_sorry
                step_ok = (int(got_st) - added_sorry == int(orig_st))
            elif seqdfs_bounded:
                step_ok = True
            else:
                step_ok = (got_st == orig_st)
            ok = (p.returncode == 0 and got_v == orig_v and step_ok and invalid == 0)
            note = []
            if p.returncode != 0:
                note.append("rc=%d" % p.returncode)
            if cg_info.get("oom_kill"):
                note.append("cgroup_oom_kill=%d" % cg_info["oom_kill"])
            elif use_sd and re.search(r"Finished with result:\s*oom-kill\b", sd_stderr):
                note.append("cgroup_oom_kill")
            elif cg_info.get("ceiling") == "yes":
                note.append("cgroup_ceiling_reached")
            if invalid:
                note.append("invalid_steps=%d" % invalid)
            if added_sorry:
                note.append("exists-trace added_sorry=%d (%s-%d=%s)" % (added_sorry, got_st, added_sorry, orig_st))
            if seqdfs_bounded and got_st != orig_st:
                note.append("SEQDFS bounded steps differ (verdict matches)")
            elif not step_ok:
                note.append("step mismatch")
            if ok:
                passed += 1
                st_lbl = "PASS"
            else:
                failed += 1
                st_lbl = "FAIL"
            row = "%-48s %-10s %-10s %-10s %-10s %7.1fs %10s %10s %10s %s" % (
                rid, st_lbl, got_v, got_st or "-", orig_st or "-", dt,
                fmt_mib(peak_mib), fmt_mib(rss_mib), fmt_mib(cg_mib), "; ".join(note))
            lines.append(row)
            sys.stdout.write(row + "\n")
            sys.stdout.flush()

    lines.append(sep)
    mem_summary = "%s; %s; %s" % (
        mem_stats_str("peak_mib", peak_vals),
        mem_stats_str("rss_mib", rss_vals),
        mem_stats_str("cgroup_mib", cg_vals),
    )
    summary = "RESULT: %d checked (%d PASS, %d FAIL), %d skipped by --max-rss-mib | %s" % (
        passed + failed, passed, failed, skipped, mem_summary)
    lines.append(summary)
    text = "\n".join(lines) + "\n"
    sys.stdout.write(summary + "\n")
    if a.out:
        out_dir = os.path.dirname(os.path.abspath(a.out))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
