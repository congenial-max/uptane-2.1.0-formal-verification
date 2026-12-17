#!/usr/bin/env python3
"""pretest_oracle_replay.py -- replay recorded oracle calls through the package's models/oracle.py (round 5).

usage: pretest_oracle_replay.py [<archive root> [<package root>]] [--max-calls N] [--no-archive]
                                [--allow-stripped] [--allow-round4-diff]

Tamarin calls the oracle with the open goals and takes the FIRST goal of the answer.  Its proof search is
deterministic given those answers, so an oracle that gives the same first goal at every recorded call of a
finished run reproduces that run's proof (or trace) on the same statement.

  1. Recorded test data shipped with the package (tools/pretest/data/*.calls.gz): verified counterfactual
     and round-5 proofs.  Every call must agree.
  2. Every run of the archive with a verdict (verified / falsified) that used the oracle: its stderr log
     holds the calls.  By default, zero tolerance applies to every archive run (R6-m7): any differing
     first choice fails the check.  Pass --allow-round4-diff only when replaying a legacy round-3 archive
     against the round-4+ oracle so lemmas with ROUND4_FLAGS report differences without failing.
     If an archive root is passed without --no-archive and 0 archive calls are found (for example, when
     .err logs were stripped by tools/refine_archive.py), the script fails closed with exit status 2; pass
     --allow-stripped to waive stripped archive logs and validate bundled regression fixtures only.
     Pass --max-calls 0 to replay every non-empty call without truncation.
  3. Sanity: an unknown lemma gets an empty answer; an all-traces lemma gets every goal exactly once.

Exit status: 0 = all checks passed; 1 = oracle replay / sanity check failed; 2 = archive check failed
closed (e.g., stripped .err logs without --allow-stripped, or 0 archive calls found).
Read-only on the archive.  Python >= 3.8, standard library only.
"""
import argparse
import glob
import gzip
import importlib.util
import os
import re
import sys

sys.dont_write_bytecode = True
SI = ">>>>>>>>>>>>>>>>>>>>>>>> START INPUT"
SO = ">>>>>>>>>>>>>>>>>>>>>>>> START OUTPUT"
EN = ">>>>>>>>>>>>>>>>>>>>>>>> END Oracle call"
STRIPPED_PREFIX = "[refine_archive]"
RE_STRIPPED_COUNT = re.compile(r"\[refine_archive\]\s+(\d+)\s+oracle calls removed")
ROUND4_FLAGS = ("identity_first", "defer_history", "bind_first", "own_steps_only", "pc_regress", "no_last", "defer_neg_disj", "own_base_only")


def calls(lines_iter, limit=0, stats=None):
    """Yield (input_lines, recorded_first_choice) for up to `limit` non-empty oracle calls (0 = unlimited).

    When `stats` (a dict) is provided, the full stream is scanned past `limit` so exact raw, non-empty,
    empty, replayed, truncated, and [refine_archive]-stripped counts are populated.
    """
    if stats is not None:
        stats.update(raw=0, non_empty=0, empty=0, replayed=0, truncated=0,
                     stripped=False, stripped_removed=0)
    state, cur, out, n = None, [], [], 0
    capped = False
    has_nonempty = False
    for line in lines_iter:
        if stats is not None and state is None and line.startswith(STRIPPED_PREFIX):
            stats["stripped"] = True
            m = RE_STRIPPED_COUNT.search(line)
            if m:
                stats["stripped_removed"] += int(m.group(1))
        if line.startswith(SI):
            state = "in"
            cur = [] if not capped else None
            out = [] if not capped else None
            has_nonempty = False
            continue
        if line.startswith(SO):
            if state is not None:
                state = "out"
                out = [] if not capped else None
            continue
        if line.startswith(EN):
            if state is None:
                continue
            state = None
            if stats is not None:
                stats["raw"] += 1
            nonempty = any(l.strip() for l in cur) if not capped else has_nonempty
            if nonempty:
                if stats is not None:
                    stats["non_empty"] += 1
                if not capped:
                    rec = [x.strip() for x in out if x.strip().isdigit()]
                    yield cur, (rec[0] if rec else None)
                    n += 1
                    if stats is not None:
                        stats["replayed"] = n
                    if limit and n >= limit:
                        if stats is None:
                            return
                        capped = True
                else:
                    stats["truncated"] += 1
            else:
                if stats is not None:
                    stats["empty"] += 1
            cur = [] if not capped else None
            out = [] if not capped else None
            has_nonempty = False
            continue
        if state == "in":
            if not capped:
                cur.append(line)
            elif not has_nonempty and line.strip():
                has_nonempty = True
        elif state == "out" and not capped:
            out.append(line)


def read_kv(path):
    rec = {}
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if ":" in line:
                k, v = line.split(":", 1)
                rec[k.strip()] = v.strip()
    return rec


def parse_args(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archive", nargs="?", default=None, help="campaign archive root containing by_lemma/")
    ap.add_argument("package", nargs="?", default=None, help="package root containing models/oracle.py")
    ap.add_argument("--max-calls", type=int, default=5000,
                    help="max non-empty oracle calls replayed per archive run (0 = unlimited; default: 5000)")
    ap.add_argument("--no-archive", action="store_true",
                    help="skip archive replay and run bundled regression fixtures + sanity checks only")
    ap.add_argument("--allow-stripped", action="store_true",
                    help="do not fail closed when archive .err logs were stripped by tools/refine_archive.py")
    ap.add_argument("--allow-round4-diff", action="store_true",
                    help="report differences on ROUND4_FLAGS lemmas without failing (legacy round-3 archives only)")
    ns = ap.parse_intermixed_args(argv)
    if ns.max_calls < 0:
        ap.error("--max-calls must be >= 0")
    return ns


def main(argv):
    opts = parse_args(argv)
    arch = os.path.abspath(opts.archive) if opts.archive else None
    pkg = (os.path.abspath(opts.package) if opts.package
           else os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
    limit = opts.max_calls
    allow_r4_diff = opts.allow_round4_diff
    no_archive = opts.no_archive
    allow_stripped = opts.allow_stripped

    spec = importlib.util.spec_from_file_location("oracle_under_test", os.path.join(pkg, "models", "oracle.py"))
    orc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(orc)
    prof = orc.LEMMA_PROFILE
    fail = 0
    fail_closed = False
    fail_closed_reason = ""

    def first(lemma, lines):
        o = orc.order(lemma, lines)
        return o[0] if o else None

    print("1. recorded test data (tools/pretest/data)")
    fixture_paths = sorted(glob.glob(os.path.join(pkg, "tools", "pretest", "data", "*.calls.gz")))
    if not fixture_paths:
        fail += 1
        print("  FAIL no recorded test data (*.calls.gz) found in %s" % os.path.join(pkg, "tools", "pretest", "data"))
    for path in fixture_paths:
        lemma = os.path.basename(path).split(".")[0].split("_", 2)[2]
        n = bad = 0
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            for lines, rec in calls(fh, 0):
                n += 1
                if first(lemma, lines) != rec:
                    bad += 1
        fail += bad != 0 or n == 0
        print("  %-4s %-34s lemma=%-10s calls=%5d differing=%d" % ("ok" if bad == 0 and n else "FAIL",
                                                                   os.path.basename(path), lemma, n, bad))

    print("2. finished runs of the archive")
    tot = totbad = expected_diff = 0
    tot_raw = tot_ne = tot_empty = tot_trunc = 0
    eligible_runs = missing_logs = stripped_logs = stripped_removed = 0
    truncated_runs = []
    if no_archive:
        print("  skipped (--no-archive)")
    elif not arch:
        print("  skipped (no archive given)")
    elif not os.path.isdir(os.path.join(arch, "by_lemma")):
        fail_closed = True
        fail_closed_reason = ("archive path %s has no by_lemma/ directory (0 archive calls replayed); "
                              "pass a valid archive root or --no-archive" % arch)
        print("  ERROR: %s" % fail_closed_reason)
    else:
        for vpath in sorted(glob.glob(os.path.join(arch, "by_lemma", "*", "verdict.txt"))):
            r = read_kv(vpath)
            if r.get("kind") != "prove" or r.get("verdict") not in ("verified", "falsified"):
                continue
            if "--heuristic=O" not in r.get("tamarin_flags", ""):
                continue
            eligible_runs += 1
            err = os.path.join(arch, r.get("err", ""))
            if not os.path.isfile(err):
                missing_logs += 1
                print("  skip %-46s (no log)" % r.get("run_id"))
                continue
            lemma = r.get("lemma", "")
            changed = allow_r4_diff and any((prof.get(lemma) or {}).get(f) for f in ROUND4_FLAGS)
            n = bad = 0
            st = {}
            with open(err, "r", encoding="utf-8", errors="replace") as fh:
                for lines, rec in calls(fh, limit, stats=st):
                    n += 1
                    if first(lemma, lines) != rec:
                        bad += 1
            tot_raw += st["raw"]
            tot_ne += st["non_empty"]
            tot_empty += st["empty"]
            tot_trunc += st["truncated"]
            if st["stripped"]:
                stripped_logs += 1
                stripped_removed += st["stripped_removed"]
            if st["truncated"] > 0:
                truncated_runs.append((r.get("run_id"), n, st["non_empty"], st["truncated"], st["raw"]))
            if n == 0:
                continue
            tot += n
            if changed:
                expected_diff += bad
                tag = "new"
            else:
                totbad += bad
                tag = "ok" if bad == 0 else "FAIL"
            notes = []
            if st["truncated"] > 0:
                notes.append("WARNING: truncated by --max-calls %d; skipped %d of %d non-empty calls (raw=%d)"
                             % (limit, st["truncated"], st["non_empty"], st["raw"]))
            if changed:
                notes.append("strategy changed in round 4; --allow-round4-diff")
            suffix = ("  (" + "; ".join(notes) + ")") if notes else ""
            print("  %-4s %-46s calls=%5d differing=%d%s" % (tag, r.get("run_id"), n, bad, suffix))
        fail += totbad != 0
        if stripped_logs > 0:
            print("  detected %d archive .err log(s) stripped by refine_archive.py (%d oracle calls removed)"
                  % (stripped_logs, stripped_removed))
        counts_note = ("raw=%d, non_empty=%d, empty=%d, replayed=%d, skipped_by_max_calls=%d"
                       % (tot_raw, tot_ne, tot_empty, tot, tot_trunc))
        if allow_r4_diff:
            print("  TOTAL calls=%d differing (unchanged strategy)=%d differing (changed strategy)=%d (%s)"
                  % (tot, totbad, expected_diff, counts_note))
        else:
            print("  TOTAL calls=%d differing=%d (strict mode; all archive runs enforced; %s)"
                  % (tot, totbad, counts_note))
        if truncated_runs:
            print("  WARNING: --max-calls %d truncated %d run(s), skipping %d non-empty oracle call(s) "
                  "(replayed %d of %d non-empty calls; pass --max-calls 0 to replay all):"
                  % (limit, len(truncated_runs), tot_trunc, tot, tot_ne))
            for rid, n_rep, n_ne, n_sk, n_raw in truncated_runs:
                print("    %s: replayed=%d total_non_empty=%d skipped=%d raw=%d"
                      % (rid, n_rep, n_ne, n_sk, n_raw))
        if tot == 0:
            if stripped_logs > 0 and allow_stripped:
                print("  NOTE: archive .err logs were stripped by refine_archive.py; --allow-stripped given, "
                      "so archive replay is waived and only bundled regression fixtures + sanity checks are enforced.")
            elif stripped_logs > 0:
                fail_closed = True
                fail_closed_reason = (
                    "0 archive oracle calls replayed: %d archive .err log(s) were stripped by refine_archive.py "
                    "(%d oracle calls removed). Re-run with --allow-stripped to validate bundled regression "
                    "fixtures only, or with --no-archive to skip archive replay."
                    % (stripped_logs, stripped_removed))
                print("  ERROR: %s" % fail_closed_reason)
            else:
                fail_closed = True
                fail_closed_reason = (
                    "0 archive oracle calls replayed across %d eligible oracle run(s) (%d missing .err log(s)); "
                    "refusing vacuous pass. Pass a raw archive with oracle logs or --no-archive."
                    % (eligible_runs, missing_logs))
                print("  ERROR: %s" % fail_closed_reason)
        elif stripped_logs > 0 and not allow_stripped:
            fail_closed = True
            fail_closed_reason = (
                "%d archive .err log(s) were stripped by refine_archive.py (%d oracle calls removed); "
                "re-run with --allow-stripped to allow partial archive replay."
                % (stripped_logs, stripped_removed))
            print("  ERROR: %s" % fail_closed_reason)

    print("3. sanity")
    sample = ["%d: !KU( ~k%d ) @ #vk.%d\n" % (i, i, i) for i in range(5)] + ["5: (#i < #j) ∥ (#j < #i)\n"]
    ok = orc.order("No_Such_Lemma", sample) == []
    fail += not ok
    print("  %-4s unknown lemma: empty answer" % ("ok" if ok else "FAIL"))
    bad_perm = []
    for lemma in sorted(prof):
        if prof[lemma].get("q") == "all":
            got = orc.order(lemma, sample)
            if sorted(got, key=int) != [str(i) for i in range(len(sample))]:
                bad_perm.append(lemma)
    fail += len(bad_perm)
    print("  %-4s every all-traces lemma gets every goal exactly once (%d lemmas) %s"
          % ("ok" if not bad_perm else "FAIL", sum(1 for l in prof if prof[l].get("q") == "all"), bad_perm[:3] or ""))
    if fail_closed:
        extra = (" (%d check(s) also failed)" % fail) if fail else ""
        print("RESULT: FAILED (archive check failed closed)%s" % extra)
        sys.stderr.write("pretest_oracle_replay: ERROR: %s\n" % fail_closed_reason)
        return 2
    if fail:
        print("RESULT: %d CHECK(S) FAILED" % fail)
        return 1
    if arch and not no_archive and stripped_logs > 0 and allow_stripped:
        if tot == 0:
            print("RESULT: all checks passed (bundled regression fixtures + sanity only; stripped archive waived via --allow-stripped)")
        else:
            print("RESULT: all checks passed (partial archive replay: %d calls checked; %d stripped log(s) waived via --allow-stripped)"
                  % (tot, stripped_logs))
    else:
        print("RESULT: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
