#!/usr/bin/env python3
"""
parse_verdict_and_telemetry.py -- turn the raw files of ONE Tamarin run into a verdict record.

The verdict comes ONLY from Tamarin's own summary line (stdout) or, for well-formedness runs, from
the footer Tamarin writes into the output theory.  Exit codes, the systemd result, GNU time and the
GHC run-time statistics are telemetry: they explain WHY a run has no verdict, they never create one.

Sub-commands
  header                         print the SUMMARY.txt column header
  is-done   --root R --run-id I --track T --kind K [--lemma L]
                                 exit 0 if this run already has a completed result (resume check)
  write     --root R --run-id I --track T --kind K --model M [...]
                                 write by_lemma/<run_id>/verdict.txt and print one SUMMARY.txt row

Kinds
  prove     one lemma proved/refuted with --prove=<lemma>
  wf        well-formedness + derivation check of a theory (no --prove)
  pre       --precompute-only (source computation only)

Python >= 3.8, standard library only.
"""
import argparse
import os
import re
import sys

SUMMARY_COLUMNS = [
    ("run_id", 46), ("track", 18), ("verdict", 40), ("steps", 6), ("exit", 5),
    ("systemd", 10), ("wall_s", 8), ("rss_MiB", 9), ("cg_MiB", 9), ("ghc_MiB", 9),
    ("assessment", 12),
]

RE_SUMMARY_LINE = re.compile(
    r"^\s*(?P<lemma>[A-Za-z0-9_]+)\s+\((?P<quant>all-traces|exists-trace)\):\s+"
    r"(?P<status>.+?)\s+\((?P<steps>\d+) steps?\)\s*$")
RE_WF_WARN = re.compile(r"WARNING:\s+(\d+)\s+wellformedness check(?:s)? failed")
RE_PROC_TIME = re.compile(r"processing time:\s*([0-9.]+)s")
RE_DERIV_RULE = re.compile(r"Rule\s+([A-Za-z0-9_]+)\s*:\s*\n\s*Failed to derive Variable\(s\):\s*(.*)")
WF_OK_TEXT = "All wellformedness checks were successful"
WF_FAIL_TEXT = "WARNING: the following wellformedness checks failed"


# ----------------------------------------------------------------------------- small helpers
def read_text(path, limit=None):
    """Read a text file leniently; '' if it does not exist."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read() if limit is None else fh.read(limit)
    except OSError:
        return ""


def read_tail(path, nbytes=262144):
    """Last nbytes of a (possibly huge) file as text; '' if it does not exist."""
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as fh:
            if size > nbytes:
                fh.seek(size - nbytes)
            return fh.read().decode("utf-8", errors="replace")
    except OSError:
        return ""


def file_size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return -1


def mib(nbytes):
    return None if nbytes is None else round(nbytes / 1048576.0, 1)


def fmt(v):
    return "NA" if v is None or v == "" else str(v)


# ----------------------------------------------------------------------------- parsers
def parse_out_summary(out_text, lemma):
    """Parse Tamarin's 'summary of summaries' block.

    Returns dict: status (verified|falsified|incomplete|None), steps, quant, summary_line,
    wf_warnings (int), processing_s, other_results (number of OTHER lemmas with a real result).
    """
    res = {"status": None, "status_raw": None, "steps": None, "quant": None, "summary_line": None,
           "wf_warnings": 0, "processing_s": None, "other_results": 0, "has_summary": False}
    if "summary of summaries" in out_text:
        res["has_summary"] = True
    m = RE_WF_WARN.search(out_text)
    if m:
        res["wf_warnings"] = int(m.group(1))
    m = RE_PROC_TIME.search(out_text)
    if m:
        res["processing_s"] = float(m.group(1))
    for line in out_text.splitlines():
        m = RE_SUMMARY_LINE.match(line)
        if not m:
            continue
        status = m.group("status").strip()
        # Tamarin's own status strings (Theory/Proof.hs, showProofStatus): "verified",
        # "falsified - found trace", "falsified - no trace found", "analysis incomplete",
        # "analysis undetermined", "analysis cannot be finished (...)", "proof has been invalidated".
        norm = ("verified" if status == "verified"
                else "falsified" if status.startswith("falsified") else "incomplete")
        if lemma and m.group("lemma") == lemma:
            res.update(status=norm, steps=int(m.group("steps")), quant=m.group("quant"),
                       summary_line=line.strip(), status_raw=status)
        elif norm != "incomplete":
            res["other_results"] += 1
    return res


def parse_elapsed(s):
    """GNU time 'h:mm:ss' or 'm:ss.cc' -> seconds (float)."""
    parts = s.strip().split(":")
    try:
        nums = [float(p) for p in parts]
    except ValueError:
        return None
    sec = 0.0
    for n in nums:
        sec = sec * 60.0 + n
    return sec


def parse_time_file(text):
    """Parse '/usr/bin/time -v' output (GNU time 1.7-1.9 or the bundled shim)."""
    res = {"exit": None, "signal": None, "wall_s": None, "max_rss_kb": None, "user_s": None,
           "sys_s": None, "cpu_pct": None, "majflt": None, "minflt": None, "present": bool(text.strip())}
    m = re.search(r"Command terminated by signal (\d+)", text)
    if m:
        res["signal"] = int(m.group(1))
    m = re.search(r"Exit status:\s*(-?\d+)", text)
    if m:
        res["exit"] = int(m.group(1))
    if res["signal"] is not None:
        # GNU time prints "Exit status: 0" for a signalled command; the first line is authoritative.
        res["exit"] = 128 + res["signal"]
    m = re.search(r"Elapsed \(wall clock\) time \(h:mm:ss or m:ss\):\s*([0-9:.]+)", text)
    if m:
        res["wall_s"] = parse_elapsed(m.group(1))
    for key, pat in (("max_rss_kb", r"Maximum resident set size \(kbytes\):\s*(\d+)"),
                     ("majflt", r"Major \(requiring I/O\) page faults:\s*(\d+)"),
                     ("minflt", r"Minor \(reclaiming a frame\) page faults:\s*(\d+)")):
        m = re.search(pat, text)
        if m:
            res[key] = int(m.group(1))
    for key, pat in (("user_s", r"User time \(seconds\):\s*([0-9.]+)"),
                     ("sys_s", r"System time \(seconds\):\s*([0-9.]+)")):
        m = re.search(pat, text)
        if m:
            res[key] = float(m.group(1))
    m = re.search(r"Percent of CPU this job got:\s*(\d+)%", text)
    if m:
        res["cpu_pct"] = int(m.group(1))
    return res


_UNIT = {"": 1, "B": 1, "K": 1024, "M": 1024 ** 2, "G": 1024 ** 3, "T": 1024 ** 4, "P": 1024 ** 5}


def parse_systemd_bytes(s):
    """'1.5G', '820.0M', '12K', '512B', '123456' (systemd FORMAT_BYTES, IEC) -> bytes."""
    m = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)\s*([BKMGTP]?)(?:i?B)?\s*$", s)
    if not m:
        return None
    return int(float(m.group(1)) * _UNIT[m.group(2)])


def parse_systemd_file(text):
    """Parse what 'systemd-run --user --wait' prints on stderr (plus the runner's own notes)."""
    res = {"result": None, "main": None, "main_code": None, "main_status": None,
           "mem_peak": None, "swap_peak": None, "cpu_time": None, "runtime": None,
           "unit": None, "mode": None}
    m = re.search(r"^runner_mode:\s*(\S+)", text, re.M)
    if m:
        res["mode"] = m.group(1)
    m = re.search(r"Running as unit:\s*(\S+)", text)
    if m:
        res["unit"] = m.group(1).rstrip(";")
    m = re.search(r"Finished with result:\s*(\S+)", text)
    if m:
        res["result"] = m.group(1)
    # systemd <= 255: "code=exited/status=0"; newer: "code=exited, status=0/SUCCESS" or "status=9/KILL"
    m = re.search(r"Main processes terminated with:\s*code=([A-Za-z]+)\s*[/,]\s*status=(\S+)", text)
    if m:
        res["main_code"], res["main_status"] = m.group(1), m.group(2).split("/")[0]
        res["main"] = "%s/%s" % (m.group(1), m.group(2))
    m = re.search(r"Memory peak:\s*(\S+)", text)
    if m:
        res["mem_peak"] = parse_systemd_bytes(m.group(1))
    m = re.search(r"Memory swap peak:\s*(\S+)", text)
    if m:
        res["swap_peak"] = parse_systemd_bytes(m.group(1))
    m = re.search(r"CPU time consumed:\s*(.+)", text)
    if m:
        res["cpu_time"] = m.group(1).strip()
    m = re.search(r"Service runtime:\s*(.+)", text)
    if m:
        res["runtime"] = m.group(1).strip()
    return res


def parse_cgroup_file(text):
    """Kernel counters written by tools/unit_exec.sh from inside the unit (cgroup v2).
    memory.events (round 4, review finding C6): 'max' counts how often the cgroup's usage reached
    memory.max (the kernel then reclaims and throttles the process), 'high' the same for memory.high,
    'oom' the OOM situations, 'oom_kill' the processes the OOM killer ended."""
    res = {"present": bool(text.strip()), "peak": None, "swap_peak": None, "max": None,
           "swap_max": None, "oom_kill": None, "oom": None, "ev_max": None, "ev_high": None}
    for key, name in (("peak", "memory.peak"), ("swap_peak", "memory.swap.peak"),
                      ("oom_kill", "memory.events.oom_kill"), ("oom", "memory.events.oom"),
                      ("ev_max", "memory.events.max"), ("ev_high", "memory.events.high")):
        m = re.search(r"^" + re.escape(name) + r"=(\d+)\s*$", text, re.M)
        if m:
            res[key] = int(m.group(1))
    for key, name in (("max", "memory.max"), ("swap_max", "memory.swap.max")):
        m = re.search(r"^" + re.escape(name) + r"=(\S+)\s*$", text, re.M)
        if m:
            res[key] = m.group(1)
    return res


def parse_ghc_stats(err_tail):
    """Parse the '+RTS -s' block GHC prints to stderr at exit, and the heap-limit message."""
    res = {"max_residency": None, "total_mem_mib": None, "gc_elapsed_s": None,
           "mut_elapsed_s": None, "productivity_pct": None, "heap_exhausted": False,
           "stats_present": False}
    if re.search(r"Heap exhausted|heap overflow", err_tail, re.I):
        res["heap_exhausted"] = True
    m = re.search(r"([0-9,]+) bytes maximum residency", err_tail)
    if m:
        res["max_residency"] = int(m.group(1).replace(",", ""))
        res["stats_present"] = True
    m = re.search(r"([0-9,]+) Mi?B total memory in use", err_tail)
    if m:
        res["total_mem_mib"] = int(m.group(1).replace(",", ""))
    m = re.search(r"^\s*GC\s+time\s+[0-9.]+s\s+\(\s*([0-9.]+)s elapsed\)", err_tail, re.M)
    if m:
        res["gc_elapsed_s"] = float(m.group(1))
    m = re.search(r"^\s*MUT\s+time\s+[0-9.]+s\s+\(\s*([0-9.]+)s elapsed\)", err_tail, re.M)
    if m:
        res["mut_elapsed_s"] = float(m.group(1))
    m = re.search(r"Productivity\s+([0-9.]+)% of total user", err_tail)
    if m:
        res["productivity_pct"] = float(m.group(1))
    return res


def parse_wf(spthy_tail, out_text):
    """Well-formedness result from the footer of the output theory (authoritative) and stdout."""
    res = {"status": None, "topics": [], "flagged_rules": [], "derivcheck_timed_out": False,
           "wf_warnings_stdout": 0}
    m = RE_WF_WARN.search(out_text)
    if m:
        res["wf_warnings_stdout"] = int(m.group(1))
    if WF_OK_TEXT in spthy_tail:
        res["status"] = "wf_ok"
        return res
    idx = spthy_tail.rfind(WF_FAIL_TEXT)
    if idx >= 0:
        block = spthy_tail[idx:]
        end = block.find("*/")
        if end >= 0:
            block = block[:end]
        res["status"] = "wf_warnings"
        lines = block.splitlines()
        for i in range(1, len(lines)):
            if re.match(r"^\s*=+\s*$", lines[i]) and lines[i - 1].strip():
                res["topics"].append(lines[i - 1].strip())
        res["flagged_rules"] = sorted(set(m.group(1) for m in RE_DERIV_RULE.finditer(block)))
        res["derivcheck_timed_out"] = "Derivation checks timed out" in block
    return res


def parse_precompute(out_text):
    res = {"rules": None, "raw": None, "refined": None, "raw_complete": None,
           "refined_complete": None}
    m = re.search(r"Multiset rewriting rules and restrictions:\s*(\d+)", out_text)
    if m:
        res["rules"] = int(m.group(1))
    m = re.search(r"Raw sources:\s*(\d+) cases?,\s*(.+)", out_text)
    if m:
        res["raw"] = int(m.group(1))
        res["raw_complete"] = m.group(2).strip()
    m = re.search(r"Refined sources:\s*(\d+) cases?,\s*(.+)", out_text)
    if m:
        res["refined"] = int(m.group(1))
        res["refined_complete"] = m.group(2).strip()
    return res


# ----------------------------------------------------------------------------- paths
def run_paths(root, track, run_id):
    t = os.path.join(root, track)
    return {
        "spthy": os.path.join(t, "spthy", run_id + ".spthy"),
        "dot": os.path.join(t, "dot", run_id + ".dot"),
        "json": os.path.join(t, "json", run_id + ".json"),
        "out": os.path.join(t, "logs", run_id + ".out"),
        "err": os.path.join(t, "logs", run_id + ".err"),
        "time": os.path.join(t, "logs", run_id + ".time"),
        "systemd": os.path.join(t, "logs", run_id + ".systemd"),
        "cgroup": os.path.join(t, "logs", run_id + ".cgroup"),
        "verdict": os.path.join(root, "by_lemma", run_id, "verdict.txt"),
    }


def rel(root, path):
    return os.path.relpath(path, root)


# ----------------------------------------------------------------------------- resume check
def is_done(root, track, run_id, kind, lemma):
    """A run is done when Tamarin itself reported a final result and wrote its output theory."""
    p = run_paths(root, track, run_id)
    out_text = read_text(p["out"], limit=4 * 1048576)
    if kind == "prove":
        spthy_tail = read_tail(p["spthy"], 65536)
        if "Generated from:" not in spthy_tail:        # footer = theory completely written
            return False
        s = parse_out_summary(out_text, lemma)
        return s["status"] in ("verified", "falsified")
    if kind == "wf":
        spthy_tail = read_tail(p["spthy"], 262144)
        return parse_wf(spthy_tail, out_text)["status"] is not None
    if kind == "pre":
        pc = parse_precompute(out_text)
        return pc["raw"] is not None and pc["refined"] is not None
    return False


# ----------------------------------------------------------------------------- assessment
def assess(kind, verdict, expect, wf):
    """Compare a verdict with the machine-readable expectation.  Never changes the verdict."""
    expect = (expect or "any").strip()
    if verdict.startswith("no verdict"):
        return "no-verdict"
    if expect == "any":
        return "recorded"
    if kind == "prove":
        if expect in ("verified", "falsified"):
            return "as-expected" if verdict == expect else "DEVIATES"
        return "recorded"
    if kind == "wf":
        if expect == "wf_ok":
            return "as-expected" if verdict == "wf_ok" else "DEVIATES"
        if expect.startswith("wf_derivcheck_only:"):
            allowed = set(x for x in expect.split(":", 1)[1].split(",") if x)
            if verdict == "wf_ok":
                return "as-expected"
            other_topics = [t for t in wf["topics"] if t != "Message Derivation Checks"]
            prefixes = set(r.split("_")[0] for r in wf["flagged_rules"])
            if (not other_topics and not wf["derivcheck_timed_out"] and prefixes
                    and prefixes <= allowed):
                return "as-expected"
            return "DEVIATES"
        return "recorded"
    if kind == "pre":
        if expect == "complete":
            return "as-expected" if verdict == "precomputed (deconstructions complete)" else "DEVIATES"
        return "recorded"
    return "recorded"


# ----------------------------------------------------------------------------- main record
def build_record(a):
    root = os.path.abspath(a.root)
    p = run_paths(root, a.track, a.run_id)
    out_text = read_text(p["out"], limit=8 * 1048576)
    err_tail = read_tail(p["err"], 262144)
    tm = parse_time_file(read_text(p["time"], limit=65536))
    sd = parse_systemd_file(read_text(p["systemd"], limit=262144))
    ghc = parse_ghc_stats(err_tail)
    cg = parse_cgroup_file(read_text(p["cgroup"], limit=65536))
    wf = {"status": None, "topics": [], "flagged_rules": [], "derivcheck_timed_out": False,
          "wf_warnings_stdout": 0}
    summ = parse_out_summary(out_text, a.lemma)

    # ---- exit code: GNU time (inside the unit) > systemd main status > what the runner saw
    exit_code = tm["exit"]
    if exit_code is None and sd["main_status"] is not None:
        if sd["main_code"] == "exited" and re.match(r"^-?\d+$", sd["main_status"]):
            exit_code = int(sd["main_status"])
        elif sd["main_code"] in ("killed", "dumped"):
            signum = {"HUP": 1, "INT": 2, "QUIT": 3, "ABRT": 6, "KILL": 9, "SEGV": 11,
                      "TERM": 15}.get(sd["main_status"])
            if signum is None and re.match(r"^\d+$", sd["main_status"]):
                signum = int(sd["main_status"])
            exit_code = None if signum is None else 128 + signum
    if exit_code is None and a.runner_rc is not None:
        exit_code = a.runner_rc

    # ---- did the run reach the cgroup's memory ceiling (round 4, finding C6)?  Then the kernel reclaimed
    #      and throttled it, and a later timeout or heap limit is partly a consequence of that.
    throttled = (cg["ev_max"] or 0) > 0 or (cg["ev_high"] or 0) > 0
    # ---- why did it stop (telemetry only)
    if sd["result"] == "oom-kill" or (cg["oom_kill"] or 0) > 0:
        termination = "cgroup-oom-kill"
    elif ghc["heap_exhausted"] or exit_code == 251:
        termination = "ghc-heap-limit"
    elif exit_code == 124 or sd["result"] == "timeout":
        termination = "timeout"
    elif exit_code == 137:
        termination = "sigkill"
    elif exit_code == 143:
        termination = "sigterm"
    elif exit_code == 0:
        termination = "clean-exit"
    elif exit_code is None:
        termination = "unknown"
    else:
        termination = "exit-%d" % exit_code

    # ---- verdict: Tamarin's own words only
    steps = None
    extra = {}
    if a.kind == "prove":
        if summ["status"] == "verified":
            verdict = "verified"
        elif summ["status"] == "falsified":
            verdict = "falsified"
        elif summ["status"] == "incomplete":
            verdict = "no verdict (%s)" % (summ["status_raw"] or "analysis incomplete")
        else:
            verdict = "no verdict (%s)" % termination
        steps = summ["steps"]
        extra["wf_warnings"] = summ["wf_warnings"]
    elif a.kind == "wf":
        wf = parse_wf(read_tail(p["spthy"], 262144), out_text)
        if wf["status"] is None:
            verdict = "no verdict (%s)" % termination
        else:
            verdict = wf["status"]
        extra["wf_topics"] = "; ".join(wf["topics"])
        extra["wf_flagged_rules"] = ",".join(wf["flagged_rules"])
        extra["wf_derivcheck_timed_out"] = "yes" if wf["derivcheck_timed_out"] else "no"
        extra["wf_warnings"] = wf["wf_warnings_stdout"]
    elif a.kind == "pre":
        pc = parse_precompute(out_text)
        if pc["raw"] is None or pc["refined"] is None:
            verdict = "no verdict (%s)" % termination
        else:
            complete = (pc["raw_complete"] == "deconstructions complete"
                        and pc["refined_complete"] == "deconstructions complete")
            verdict = ("precomputed (deconstructions complete)" if complete
                       else "precomputed (PARTIAL deconstructions)")
        extra["precompute_rules"] = pc["rules"]
        extra["raw_sources"] = pc["raw"]
        extra["refined_sources"] = pc["refined"]
        m = RE_WF_WARN.search(out_text)
        extra["wf_warnings"] = int(m.group(1)) if m else 0
    else:
        verdict = "no verdict (unknown kind %s)" % a.kind

    assessment = assess(a.kind, verdict, a.expect, wf)

    wall = tm["wall_s"] if tm["wall_s"] is not None else a.runner_wall
    rec = [
        ("run_id", a.run_id),
        ("track", a.track),
        ("kind", a.kind),
        ("model", a.model),
        ("defines", a.defines or "-"),
        ("lemma", a.lemma or "-"),
        ("quantifier", summ["quant"] or a.quant or "-"),
        ("verdict", verdict),
        ("steps", steps),
        ("exit_code", exit_code),
        ("systemd_result", sd["result"] or ("not-used" if (sd["mode"] or a.mode) == "direct" else None)),
        ("wall_sec", None if wall is None else round(float(wall), 2)),
        ("max_rss_mib", None if tm["max_rss_kb"] is None else round(tm["max_rss_kb"] / 1024.0, 1)),
        ("cgroup_peak_mib", mib(cg["peak"] if cg["peak"] is not None else sd["mem_peak"])),
        ("ghc_max_residency_mib", mib(ghc["max_residency"])),
        ("spthy", rel(root, p["spthy"]) if file_size(p["spthy"]) > 0 else None),
        ("dot", rel(root, p["dot"]) if file_size(p["dot"]) > 0 else None),
        ("json", rel(root, p["json"]) if file_size(p["json"]) > 0 else None),
        ("out", rel(root, p["out"])),
        ("err", rel(root, p["err"])),
        ("time", rel(root, p["time"])),
        ("systemd", rel(root, p["systemd"])),
        # ---- beyond the mandatory keys
        ("summary_line", summ["summary_line"]),
        ("expected", a.expected or "-"),
        ("expect", a.expect or "any"),
        ("assessment", assessment),
        ("termination", termination),
        ("tamarin_flags", a.flags or "-"),
        ("tamarin_processing_sec", summ["processing_s"]),
        ("runner_mode", sd["mode"] or a.mode),
        ("systemd_unit", sd["unit"]),
        ("systemd_main", sd["main"]),
        ("cgroup_swap_peak_mib", mib(cg["swap_peak"] if cg["swap_peak"] is not None else sd["swap_peak"])),
        ("cgroup_peak_source", "kernel memory.peak" if cg["peak"] is not None
         else ("systemd-run summary" if sd["mem_peak"] is not None else None)),
        ("cgroup_oom_kills", cg["oom_kill"]),
        ("cgroup_events_max", cg["ev_max"]),
        ("cgroup_events_high", cg["ev_high"]),
        ("cgroup_events_oom", cg["oom"]),
        ("cgroup_throttled", ("yes" if throttled else "no") if cg["present"] else None),
        ("cgroup_memory_max", cg["max"]),
        ("cgroup_swap_max", cg["swap_max"]),
        ("systemd_reported_peak_mib", mib(sd["mem_peak"])),
        ("cgroup", rel(root, p["cgroup"]) if cg["present"] else None),
        ("systemd_cpu_time", sd["cpu_time"]),
        ("ghc_total_memory_mib", ghc["total_mem_mib"]),
        ("ghc_gc_elapsed_sec", ghc["gc_elapsed_s"]),
        ("ghc_mut_elapsed_sec", ghc["mut_elapsed_s"]),
        ("ghc_productivity_pct", ghc["productivity_pct"]),
        ("ghc_heap_exhausted", "yes" if ghc["heap_exhausted"] else "no"),
        ("cpu_user_sec", tm["user_s"]),
        ("cpu_sys_sec", tm["sys_s"]),
        ("cpu_percent", tm["cpu_pct"]),
        ("major_page_faults", tm["majflt"]),
        ("minor_page_faults", tm["minflt"]),
        ("time_file_present", "yes" if tm["present"] else "no"),
        ("runner_exit_code", a.runner_rc),
        ("started_utc", a.started),
        ("finished_utc", a.finished),
        ("mem_max", a.mem_max),
        ("timeout_sec", a.timeout_sec),
        ("ghc_heap", a.ghc_heap),
        ("threads", a.threads),
        ("open_chains", a.open_chains),
    ]
    for k in sorted(extra):
        rec.append((k, extra[k]))
    return rec, p


def summary_header():
    return "  ".join(name.ljust(width) for name, width in SUMMARY_COLUMNS).rstrip()


def summary_row(rec):
    d = dict(rec)
    vals = {
        "run_id": d["run_id"], "track": d["track"], "verdict": d["verdict"], "steps": d["steps"],
        "exit": d["exit_code"], "systemd": d["systemd_result"], "wall_s": d["wall_sec"],
        "rss_MiB": d["max_rss_mib"], "cg_MiB": d["cgroup_peak_mib"],
        "ghc_MiB": d["ghc_max_residency_mib"], "assessment": d["assessment"],
    }
    return "  ".join(fmt(vals[name]).ljust(width) for name, width in SUMMARY_COLUMNS).rstrip()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("header")
    for name in ("is-done", "write"):
        sp = sub.add_parser(name)
        sp.add_argument("--root", required=True)
        sp.add_argument("--run-id", required=True)
        sp.add_argument("--track", required=True)
        sp.add_argument("--kind", required=True, choices=("prove", "wf", "pre"))
        sp.add_argument("--lemma", default="")
        if name == "write":
            sp.add_argument("--model", required=True)
            sp.add_argument("--defines", default="")
            sp.add_argument("--quant", default="")
            sp.add_argument("--flags", default="")
            sp.add_argument("--expected", default="")
            sp.add_argument("--expect", default="any")
            sp.add_argument("--mode", default="")
            sp.add_argument("--started", default="")
            sp.add_argument("--finished", default="")
            sp.add_argument("--runner-rc", type=int, default=None)
            sp.add_argument("--runner-wall", type=float, default=None)
            sp.add_argument("--mem-max", default="")
            sp.add_argument("--timeout-sec", default="")
            sp.add_argument("--ghc-heap", default="")
            sp.add_argument("--threads", default="")
            sp.add_argument("--open-chains", default="")
    a = ap.parse_args(argv)

    if a.cmd == "header":
        print(summary_header())
        return 0
    if a.cmd == "is-done":
        return 0 if is_done(os.path.abspath(a.root), a.track, a.run_id, a.kind, a.lemma) else 1

    rec, p = build_record(a)
    os.makedirs(os.path.dirname(p["verdict"]), exist_ok=True)
    tmp = p["verdict"] + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        for k, v in rec:
            fh.write("%s: %s\n" % (k, fmt(v)))
    os.replace(tmp, p["verdict"])
    print(summary_row(rec))
    return 0


if __name__ == "__main__":
    sys.exit(main())
