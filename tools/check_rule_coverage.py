#!/usr/bin/env python3
"""
check_rule_coverage.py -- which protocol rules occur in a trace that Tamarin actually found?

A rule counts as WITNESSED when it occurs as a rule instance in the trace of a run whose verdict is
'verified' for an exists-trace lemma, on a model whose rules and restrictions (in the run's -D
configuration) are exactly those of the reference model.  Rule instances in the counterexample of a 'falsified'
all-traces lemma are real executions too; they are listed in their own column and counted
separately.

Evidence, in order of preference:
  1. the trace graph  <track>/dot/<run_id>.dot   (node labels '#i : RuleName[...]')
  2. the proof script <track>/spthy/<run_id>.spthy ('case RuleName' steps of the solved path;
     marked '~' because a case name identifies the source rule, not every instance)
The JSON trace, when present, is only used as a cross-check (any string naming the rule).

Usage:
  check_rule_coverage.py --root <package root> [--model models/uptane_2_1_0_base.spthy]
                         [--count-models a.spthy,b.spthy] [--out RULE_COVERAGE_REPORT.txt]
                         [--require-full]

Exit status: 0 = report written; 2 = --require-full given and coverage is incomplete;
             1 = usage or input error.
Python >= 3.8, standard library only.
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_info  # noqa: E402

RE_RULE = re.compile(r"^rule\s+([A-Za-z0-9_]+)", re.M)
RE_DOT_NODE = re.compile(r"#[A-Za-z0-9_.]+\s*:\s*([A-Za-z0-9_]+)\s*\[")
RE_CASE = re.compile(r"\bcase\s+([A-Za-z0-9_]+)")
JSON_SCAN_LIMIT = 256 * 1048576      # do not load JSON traces larger than this for the cross-check


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def read_kv(path):
    rec = {}
    for line in read_text(path).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            rec[k.strip()] = v.strip()
    return rec


def model_rules(path):
    """Rule names in declaration order (comments are stripped first)."""
    text = read_text(path)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    seen, out = set(), []
    for name in RE_RULE.findall(text):
        if name not in seen:
            seen.add(name)
            out.append(name)
    return out


def rules_from_dot(path, ruleset):
    counts = {}
    for name in RE_DOT_NODE.findall(read_text(path)):
        if name in ruleset:
            counts[name] = counts.get(name, 0) + 1
    return counts


def lemma_proof_text(spthy_text, lemma):
    """Text of one lemma (statement + proof script) inside an analysed theory."""
    m = re.search(r"^lemma\s+" + re.escape(lemma) + r"\b", spthy_text, re.M)
    if not m:
        return ""
    rest = spthy_text[m.start():]
    n = re.search(r"^(lemma|restriction|rule|end)\b", rest[5:], re.M)
    return rest if not n else rest[:5 + n.start()]


def rules_from_spthy(path, lemma, ruleset):
    """Approximate: source rules named by 'case' steps.  Case names may carry '_case_N' suffixes."""
    text = lemma_proof_text(read_text(path), lemma)
    counts = {}
    names_by_len = sorted(ruleset, key=len, reverse=True)
    for case in RE_CASE.findall(text):
        for name in names_by_len:
            if case == name or case.startswith(name + "_case_"):
                counts[name] = counts.get(name, 0) + 1
                break
    return counts


def strings_in_json(obj, acc):
    if isinstance(obj, str):
        acc.add(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            acc.add(k)
            strings_in_json(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            strings_in_json(v, acc)


def rules_from_json(path, ruleset):
    """Cross-check only.  Returns a set of rule names, or None if the file is unusable."""
    try:
        if os.path.getsize(path) <= 0 or os.path.getsize(path) > JSON_SCAN_LIMIT:
            return None
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return None
    acc = set()
    strings_in_json(data, acc)
    found = set()
    for s in acc:
        if s in ruleset:
            found.add(s)
        else:
            for tok in re.findall(r"[A-Za-z0-9_]+", s):
                if tok in ruleset:
                    found.add(tok)
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True)
    ap.add_argument("--model", default="models/uptane_2_1_0_base.spthy")
    ap.add_argument("--count-models", default="",
                    help="comma-separated model file names whose runs count; default: every model "
                         "whose rule names equal those of --model")
    ap.add_argument("--out", default="RULE_COVERAGE_REPORT.txt")
    ap.add_argument("--expect-rules", type=int, default=76)
    ap.add_argument("--require-full", action="store_true")
    ap.add_argument("--switch-summary", action="store_true",
                    help="also report per-(-D) switch trace coverage for runs of the same model file (round 5, R4-m8)")
    a = ap.parse_args(argv)

    root = os.path.abspath(a.root)
    model_path = a.model if os.path.isabs(a.model) else os.path.join(root, a.model)
    rules = model_rules(model_path)
    if not rules:
        sys.stderr.write("check_rule_coverage: no rules found in %s\n" % model_path)
        return 1
    ruleset = set(rules)

    count_models = set(x.strip() for x in a.count_models.split(",") if x.strip())
    same_rules_cache = {}
    ref_print = model_info.rules_fingerprint(read_text(model_path))

    def model_counts(model_name, defines):
        """A run counts when its model, in the run's -D configuration, has exactly the rules and
        restrictions of the reference model (comments, lemmas and layout do not matter)."""
        if count_models:
            return model_name in count_models
        key = (model_name, defines)
        if key not in same_rules_cache:
            other = read_text(os.path.join(root, "models", model_name))
            same_rules_cache[key] = bool(other) and model_info.rules_fingerprint(other, defines.split()) == ref_print
        return same_rules_cache[key]

    witness = {r: [] for r in rules}        # rule -> [(lemma, run_id, n, source)]
    counterex = {r: [] for r in rules}
    runs_exists, runs_cex, skipped_models, notes = [], [], set(), []
    switch_runs = {}                        # defines -> [(run_id, lemma, rules_seen)]
    ref_basename = os.path.basename(model_path)

    for vpath in sorted(glob.glob(os.path.join(root, "by_lemma", "*", "verdict.txt"))):
        rec = read_kv(vpath)
        if rec.get("kind") != "prove":
            continue
        verdict, quant = rec.get("verdict", ""), rec.get("quantifier", "")
        is_witness = (quant == "exists-trace" and verdict == "verified")
        is_cex = (quant == "all-traces" and verdict == "falsified")
        if not (is_witness or is_cex):
            continue
        model_name = os.path.basename(rec.get("model", ""))
        defines = rec.get("defines", "-")
        defines = "" if defines in ("-", "NA") else defines
        if not model_counts(model_name, defines):
            skipped_models.add(model_name + (" -D " + defines if defines else ""))
            if a.switch_summary and model_name == ref_basename and defines and is_witness:
                dot = rec.get("dot", "NA")
                spthy = rec.get("spthy", "NA")
                c_sw = rules_from_dot(os.path.join(root, dot), ruleset) if dot != "NA" else {}
                if not c_sw and spthy != "NA":
                    c_sw = rules_from_spthy(os.path.join(root, spthy), rec.get("lemma", "?"), ruleset)
                switch_runs.setdefault(defines, []).append((rec.get("run_id", "?"), rec.get("lemma", "?"), sorted(c_sw)))
            continue
        run_id, lemma = rec.get("run_id", "?"), rec.get("lemma", "?")
        dot = rec.get("dot", "NA")
        spthy = rec.get("spthy", "NA")
        jsn = rec.get("json", "NA")
        counts, source = {}, "dot"
        if dot != "NA":
            counts = rules_from_dot(os.path.join(root, dot), ruleset)
        if not counts and spthy != "NA":
            counts = rules_from_spthy(os.path.join(root, spthy), lemma, ruleset)
            source = "~spthy"
        if not counts:
            notes.append("%s: verdict %s but no rule instance could be read from its outputs" % (run_id, verdict))
            continue
        if jsn != "NA":
            jr = rules_from_json(os.path.join(root, jsn), ruleset)
            if jr is not None and source == "dot":
                missing = sorted(set(counts) - jr)
                if missing:
                    notes.append("%s: JSON cross-check does not name %d rule(s) found in the trace graph: %s"
                                 % (run_id, len(missing), ", ".join(m.split("_")[0] for m in missing)))
        (runs_exists if is_witness else runs_cex).append((run_id, lemma, sum(counts.values()), len(counts), source))
        target = witness if is_witness else counterex
        for r, n in counts.items():
            target[r].append((lemma, run_id, n, source))

    covered = [r for r in rules if witness[r]]
    uncovered = [r for r in rules if not witness[r]]
    cex_only = [r for r in uncovered if counterex[r]]

    out = []
    out.append("RULE COVERAGE REPORT")
    out.append("generated_utc: %s" % datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    out.append("model: %s (default configuration: no -D switches)" % os.path.relpath(model_path, root))
    out.append("scope: default configuration only; rules in -D switch configurations are excluded from this table")
    out.append("       because their rules or restrictions differ from the default configuration.")
    out.append("rules_in_model: %d (expected %d)%s" % (
        len(rules), a.expect_rules, "" if len(rules) == a.expect_rules else "   <-- MISMATCH"))
    out.append("witness_runs: %d verified exists-trace runs, %d falsified all-traces runs (counterexamples)"
               % (len(runs_exists), len(runs_cex)))
    out.append("")
    out.append("A rule is WITNESSED when it is a rule instance in the trace of a verified exists-trace lemma.")
    out.append("'xN' = number of instances in that trace; '~' = read from the proof script, not the trace graph.")
    out.append("")
    out.append("%-46s %-9s %s" % ("RULE", "STATUS", "VERIFIED EXISTS-TRACE LEMMA [run_id] xN   | COUNTEREXAMPLE OF"))
    out.append("-" * 130)
    for r in rules:
        w = "; ".join("%s%s [%s] x%d" % ("~" if s != "dot" else "", l, rid, n) for l, rid, n, s in witness[r])
        c = "; ".join("%s [%s] x%d" % (l, rid, n) for l, rid, n, s in counterex[r])
        status = "witnessed" if witness[r] else ("cex-only" if counterex[r] else "MISSING")
        out.append("%-46s %-9s %s%s" % (r, status, w or "-", ("   | " + c) if c else ""))
    out.append("-" * 130)
    out.append("")
    pct = 100.0 * len(covered) / len(rules)
    out.append("SUMMARY: %d of %d rules witnessed by verified exists-trace lemmas (%.1f%%)" % (len(covered), len(rules), pct))
    out.append("NOT WITNESSED (%d): %s" % (len(uncovered), ", ".join(r.split("_")[0] for r in uncovered) or "none"))
    if cex_only:
        out.append("  of which seen only in a counterexample trace (%d): %s"
                   % (len(cex_only), ", ".join(r.split("_")[0] for r in cex_only)))
    out.append("")
    out.append("WITNESS RUNS")
    for rid, lemma, n, d, s in runs_exists:
        out.append("  exists-trace  %-44s %-34s instances=%-4d distinct=%-3d source=%s" % (rid, lemma, n, d, s))
    for rid, lemma, n, d, s in runs_cex:
        out.append("  counterex.    %-44s %-34s instances=%-4d distinct=%-3d source=%s" % (rid, lemma, n, d, s))
    if skipped_models:
        out.append("")
        out.append("Runs in these configurations were not counted (their rules or restrictions differ from the")
        out.append("reference model, so their traces are not traces of it): %s" % ", ".join(sorted(skipped_models)))
    if a.switch_summary:
        out.append("")
        out.append("SWITCH-CONFIGURATION TRACE COVERAGE (%s, non-default -D flags; round 5, R4-m8)" % ref_basename)
        out.append("Each -D switch alters one or more rules, so full 76-rule coverage is checked for the default")
        out.append("configuration above, while each -D switch has targeted executability / attack witnesses:")
        if switch_runs:
            for sw, lst in sorted(switch_runs.items()):
                all_r = sorted(set(r for _, _, rs in lst for r in rs))
                out.append("  -D=%-32s %d verified exists-trace run(s), %d of %d rules exercised"
                           % (sw, len(lst), len(all_r), len(rules)))
                for rid, lem, rs in lst:
                    out.append("      %-46s %-44s (%d distinct rules)" % (rid, lem, len(rs)))
        else:
            out.append("  (no verified exists-trace runs recorded under non-default -D flags)")
    if notes:
        out.append("")
        out.append("NOTES")
        out.extend("  " + n for n in notes)
    text = "\n".join(out) + "\n"

    out_path = a.out if os.path.isabs(a.out) else os.path.join(root, a.out)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    sys.stdout.write("rule coverage: %d of %d witnessed -> %s\n" % (len(covered), len(rules), os.path.relpath(out_path, root)))
    if a.require_full and uncovered:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
