#!/usr/bin/env python3
"""check_theory_consistency.py -- does every solved theory belong to the model that is shipped?  (round 5)

usage: check_theory_consistency.py --root <archive root> [--tamarin tamarin-prover] [--out <report>]

For every run with a verdict (verified / falsified) and a solved theory <track>/spthy/<run_id>.spthy, the
theory header declarations (builtins, functions, equations, predicates, macros, heuristic, tactic), the
rules, the restrictions and every lemma (name, attributes, quantifier, formula) of the solved theory are
compared with  tamarin-prover --parse-only [-D=..] models/<model>  in the run's configuration.  Comments
are ignored (Tamarin adds variant and formula comments when it proves).  A difference means the result
was obtained on another model than the one in models/: it must not be counted.

Exit status 0 = every solved theory matches; 1 = a difference; 2 = usage or tool error.
Python >= 3.8, standard library only; needs tamarin-prover (and Maude) for the parse-only renderings.
"""
import argparse
import glob
import os
import re
import subprocess
import sys


def strip_comments(t):
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    return re.sub(r"//[^\n]*", "", t)


HEADER_KEYS = ("builtins", "functions", "equations", "predicates", "macros", "heuristic", "tactic")
HEADER_RE = re.compile(
    r"^(%s):[^\n]*(?:\n(?:[ \t]+[^\n]*|[ \t]*))*(?=\n\S|\Z)" % "|".join(HEADER_KEYS),
    re.M,
)


def parts(text):
    t = strip_comments(text)
    header, rules, restr, lem = {}, {}, {}, {}
    for m in HEADER_RE.finditer(t):
        kw = m.group(1)
        header.setdefault(kw, []).append(" ".join(m.group(0).split()))
    for m in re.finditer(r"^rule\s+(?:\(modulo E\)\s+)?(\w+)[^\n]*\n(.*?)(?=^\S)", t, re.M | re.S):
        rules[m.group(1)] = " ".join(m.group(0).split())
    for m in re.finditer(r"^restriction\s+(\w+)[^\n]*\n?(.*?)(?=^\S)", t, re.M | re.S):
        restr[m.group(1)] = " ".join(m.group(0).split())
    for m in re.finditer(r'^lemma\s+(\w+)([^:]*):\s*(all-traces|exists-trace)?\s*"(.*?)"', t, re.M | re.S):
        lem[m.group(1)] = (" ".join(m.group(2).split()), m.group(3) or "all-traces", " ".join(m.group(4).split()))
    return header, rules, restr, lem


def read_kv(path):
    rec = {}
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if ":" in line:
                k, v = line.split(":", 1)
                rec[k.strip()] = v.strip()
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True)
    ap.add_argument("--tamarin", default=os.environ.get("TAMARIN", "tamarin-prover"))
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    groups = {}
    for vpath in sorted(glob.glob(os.path.join(root, "by_lemma", "*", "verdict.txt"))):
        r = read_kv(vpath)
        if r.get("kind") != "prove" or r.get("verdict") not in ("verified", "falsified"):
            continue
        sp = r.get("spthy", "NA")
        if sp in ("NA", "", None) or not os.path.isfile(os.path.join(root, sp)):
            continue
        d = r.get("defines", "-")
        d = "" if d in ("-", "NA") else " ".join(sorted(d.split()))
        groups.setdefault((os.path.basename(r.get("model", "")), d), []).append((r.get("run_id"), os.path.join(root, sp)))
    lines, bad, n = [], 0, 0
    for (model, defs), runs in sorted(groups.items()):
        cmd = [a.tamarin, "--parse-only"] + ["-D=%s" % x for x in defs.split()] + [model]
        try:
            p = subprocess.run(cmd, cwd=os.path.join(root, "models"), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               universal_newlines=True, timeout=600)
        except (OSError, subprocess.TimeoutExpired) as exc:
            sys.stderr.write("check_theory_consistency: %s failed: %s\n" % (" ".join(cmd), exc))
            return 2
        if p.returncode != 0:
            sys.stderr.write("check_theory_consistency: %s exited %d\n%s" % (" ".join(cmd), p.returncode, p.stderr[-2000:]))
            return 2
        ref = parts(p.stdout)
        ok_runs = 0
        for run_id, path in runs:
            n += 1
            got = parts(open(path, encoding="utf-8", errors="replace").read())
            diff = []
            for kind, x, y in (("header", ref[0], got[0]), ("rules", ref[1], got[1]),
                               ("restrictions", ref[2], got[2]), ("lemmas", ref[3], got[3])):
                if x != y:
                    names = sorted(set(k for k in set(x) | set(y) if x.get(k) != y.get(k)))
                    diff.append("%s differ: %s" % (kind, ", ".join(names[:5]) + (" ..." if len(names) > 5 else "")))
            if diff:
                bad += 1
                lines.append("MISMATCH %s (%s%s): %s" % (run_id, model, (" -D " + defs) if defs else "", "; ".join(diff)))
            else:
                ok_runs += 1
        lines.append("group %-44s %-40s %d of %d solved theories match" % (model, ("-D " + defs) if defs else "default",
                                                                         ok_runs, len(runs)))
    lines.append("RESULT: %d solved theories checked, %d mismatches" % (n, bad))
    text = "\n".join(lines) + "\n"
    sys.stdout.write(text)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
