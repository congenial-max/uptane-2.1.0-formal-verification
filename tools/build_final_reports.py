#!/usr/bin/env python3
"""
build_final_reports.py -- consolidate a finished (or interrupted) campaign.

Reads every by_lemma/<run_id>/verdict.txt and writes, in the package root:
  VERDICTS_TABLE.md          one table per track, verdicts next to (never mixed with) expectations
  PROOF_STATUS.md            for every all-traces lemma: its verdict AND the status of every reuse
                             lemma the proof assumed (read from the model, same -D configuration)
  SUMMARY.txt                the live rows stay; a consolidated FINAL REPORT block is (re)appended
  RULE_COVERAGE_REPORT.txt   via check_rule_coverage.py (original rules: base, attacks_and_witnesses, guided)
  RULE_COVERAGE_SPLIT_MODEL.txt     the same for the refactored rules of the split-ECU model
  RULE_COVERAGE_FIDELITY_MODEL.txt  the same for the rules of the fidelity model (default configuration +
                                    per-switch summary, round 5 / R4-m8)
  RESULTS_SUMMARY.md         the results in one page, keeping Standard-faithful, unbounded (-D=NO_REPO_BOUND),
                             and hardened/fidelity theorems strictly separate (round 5 / R4-M2, R4-m1)
  RECHECK_RESOURCE_TABLE.md  per-proof memory/time table and laptop-fit tiers for tools/recheck_proofs.py
                             (round 5 / R4-m7)
  CAMPAIGN_LOG_SNAPSHOT.txt  copy of campaign.log at report time; campaign.log itself keeps growing and is not
                             in SHA256SUMS, the snapshot is (review finding C7)
  DOCS/*, README.md          regenerated with the outcomes (tools/gen/build_docs.py --results)
  SHA256SUMS                 sha256 of every file of the package and its outputs

Usage:  build_final_reports.py --root <package root> [--no-sha] [--no-docs] [--plan-count N]

A 'no verdict' row is neither a proof nor an attack; this tool never turns telemetry into a verdict.
Python >= 3.8, standard library only.
"""
import argparse
import datetime
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_info  # noqa: E402

FINAL_MARK = "=== FINAL REPORT"
SHA_EXCLUDE_NAMES = {"SHA256SUMS", ".campaign.lock", "campaign.log"}
SHA_EXCLUDE_DIRS = {"__pycache__", ".git"}


def read_kv(path):
    rec = {}
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if ":" in line:
                    k, v = line.split(":", 1)
                    rec[k.strip()] = v.strip()
    except OSError:
        pass
    return rec


def load_records(root):
    recs = []
    for vpath in sorted(glob.glob(os.path.join(root, "by_lemma", "*", "verdict.txt"))):
        rec = read_kv(vpath)
        if rec.get("run_id"):
            recs.append(rec)
    recs.sort(key=lambda r: (r.get("track", ""), r.get("run_id", "")))
    return recs


def md_escape(s):
    return (s or "").replace("|", "\\|")


def na(v):
    return "" if v in (None, "NA") else v


def why(rec):
    """Telemetry that explains a missing verdict (never a verdict itself)."""
    term = rec.get("termination", "NA")
    sysd = rec.get("systemd_result", "NA")
    parts = []
    if term not in ("NA", "clean-exit"):
        parts.append(term)
    if sysd not in ("NA", "success", "not-used"):
        parts.append("systemd=" + sysd)
    return ", ".join(parts)


def throttled(root, rec):
    """'yes' when the run reached its cgroup's memory ceiling (memory.events max or high > 0).  Read from
    verdict.txt (round 4) or, for older records, from the run's .cgroup file."""
    v = rec.get("cgroup_throttled")
    if v in ("yes", "no"):
        return v
    cg = rec.get("cgroup", "NA")
    if cg in ("NA", "", None):
        cg = os.path.join(rec.get("track", ""), "logs", rec.get("run_id", "") + ".cgroup")
    try:
        with open(os.path.join(root, cg), "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return "n/a"
    n = 0
    for key in ("memory.events.max", "memory.events.high"):
        m = re.search(r"^" + re.escape(key) + r"=(\d+)\s*$", text, re.M)
        if m:
            n += int(m.group(1))
    return "yes" if n > 0 else "no"


def build_table(recs, root):
    lines = []
    lines.append("# Verdicts of the campaign, round 5 (100 GiB / 6 h per run)")
    lines.append("")
    lines.append("Generated %s UTC from `by_lemma/*/verdict.txt`."
                 % datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"))
    lines.append("")
    lines.append("- A verdict is Tamarin's own summary line (or, for `wf` runs, the footer of the output theory).")
    lines.append("- `no verdict (...)` is neither a proof nor an attack. The text in brackets is telemetry.")
    lines.append("- `expected` is a hypothesis recorded before the run. `assessment` only compares the two.")
    lines.append("- For `h70` (`--bound=22 --stop-on-trace=SEQDFS`), only the `falsified` verdict within bound 22 is")
    lines.append("  claimed; SEQDFS step counts vary across runs and prover schedules (review finding R4-e5).")
    lines.append("- `cgroup ceiling`: `yes` when the kernel's memory.events counters `max` or `high` are above 0, i.e.")
    lines.append("  the run reached the cgroup's memory limit and was reclaimed and throttled; its stop reason (time-out,")
    lines.append("  heap limit) is then partly a consequence of that.")
    lines.append("")
    tracks = []
    for r in recs:
        if r.get("track") not in tracks:
            tracks.append(r.get("track"))
    for t in tracks:
        lines.append("## %s" % t)
        lines.append("")
        lines.append("| run_id | model | defines | lemma | quantifier | verdict | steps | wall s | max RSS MiB "
                     "| cgroup peak MiB | GHC max residency MiB | cgroup ceiling | stop reason | expected | assessment |")
        lines.append("| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- |")
        for r in [x for x in recs if x.get("track") == t]:
            lines.append("| %s |" % " | ".join(md_escape(x) for x in (
                r.get("run_id", ""), r.get("model", ""), na(r.get("defines", "")).replace("-", "") or "",
                na(r.get("lemma", "")), na(r.get("quantifier", "")), r.get("verdict", ""),
                na(r.get("steps", "")), na(r.get("wall_sec", "")), na(r.get("max_rss_mib", "")),
                na(r.get("cgroup_peak_mib", "")), na(r.get("ghc_max_residency_mib", "")),
                throttled(root, r), why(r), na(r.get("expected", "")), r.get("assessment", ""))))
        lines.append("")
    return "\n".join(lines) + "\n"


def build_final_block(recs, plan_count, root=None):
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    by_verdict, by_assess = {}, {}
    for r in recs:
        v = r.get("verdict", "?")
        key = "no verdict" if v.startswith("no verdict") else v
        by_verdict[key] = by_verdict.get(key, 0) + 1
        a = r.get("assessment", "?")
        by_assess[a] = by_assess.get(a, 0) + 1
    out = []
    out.append("%s %s ===" % (FINAL_MARK, now))
    out.append("runs with a record: %d%s" % (len(recs), "" if plan_count is None else " of %d planned" % plan_count))
    out.append("by verdict:    " + ", ".join("%s=%d" % kv for kv in sorted(by_verdict.items())))
    out.append("by assessment: " + ", ".join("%s=%d" % kv for kv in sorted(by_assess.items())))
    dev = [r for r in recs if r.get("assessment") == "DEVIATES"]
    nov = [r for r in recs if r.get("verdict", "").startswith("no verdict")]
    out.append("")
    out.append("DEVIATIONS FROM THE RECORDED EXPECTATION (%d)" % len(dev))
    for r in dev:
        out.append("  %-46s verdict=%s | expected=%s" % (r.get("run_id"), r.get("verdict"), r.get("expected")))
    if not dev:
        out.append("  none")
    out.append("")
    out.append("RUNS WITHOUT A VERDICT (%d) -- neither proof nor attack" % len(nov))
    for r in nov:
        out.append("  %-46s %s | exit=%s systemd=%s wall_s=%s rss_MiB=%s cgroup_MiB=%s ghc_MiB=%s ceiling=%s"
                   % (r.get("run_id"), r.get("verdict"), r.get("exit_code"), r.get("systemd_result"),
                      r.get("wall_sec"), r.get("max_rss_mib"), r.get("cgroup_peak_mib"),
                      r.get("ghc_max_residency_mib"), throttled(root, r) if root else "n/a"))
    if not nov:
        out.append("  none")
    out.append("")
    out.append("See VERDICTS_TABLE.md, PROOF_STATUS.md, RULE_COVERAGE_REPORT.txt and by_lemma/<run_id>/verdict.txt.")
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------------------- proof status
STATUS_ORDER = ["PROVED", "CONDITIONAL", "VOID", "FALSIFIED", "NO VERDICT", "NOT RUN"]


def defines_of(rec):
    d = rec.get("defines", "-")
    return "" if d in ("-", "NA", "") else " ".join(sorted(d.split()))


def is_plain_prove(rec):
    """A record that can decide a lemma: any unbounded proof attempt, or a bounded search that found a
    counterexample (a trace is a trace; a bounded search can never establish 'verified')."""
    if rec.get("kind") != "prove":
        return False
    return "--bound" not in rec.get("tamarin_flags", "") or rec.get("verdict") == "falsified"


def bounded_records(recs):
    """(model, defines, lemma) -> a bounded search without counterexample (it cannot decide the lemma)."""
    out = {}
    for r in recs:
        if r.get("kind") == "prove" and not is_plain_prove(r):
            out[(os.path.basename(r.get("model", "")), defines_of(r), r.get("lemma", ""))] = r
    return out


def best_records(recs):
    """(model, defines, lemma) -> the most informative unbounded record (a verdict beats no verdict)."""
    best = {}
    for r in recs:
        if not is_plain_prove(r):
            continue
        key = (os.path.basename(r.get("model", "")), defines_of(r), r.get("lemma", ""))
        v = r.get("verdict", "")
        rank = 2 if v in ("verified", "falsified") else 1
        if key not in best or rank > best[key][0]:
            best[key] = (rank, r)
    return {k: v[1] for k, v in best.items()}


def load_plan(root, optional=False):
    plan = []
    names = ["campaign_plan.psv"] + (["campaign_plan_optional.psv"] if optional else [])
    for name in names:
        try:
            with open(os.path.join(root, "tools", name), "r", encoding="utf-8") as fh:
                for line in fh:
                    if line.strip() and not line.lstrip().startswith("#"):
                        f = line.rstrip("\n").split("|")
                        if len(f) >= 9:
                            d = dict(zip(("run_id", "track", "kind", "model", "defines", "lemma", "quantifier",
                                          "flags", "expect", "expected"), f + [""]))
                            d["optional"] = name != "campaign_plan.psv"
                            plan.append(d)
        except OSError:
            pass
    return plan


def proof_status(root, recs):
    """One entry per all-traces lemma of every (model, defines) configuration that was planned or run.

    PROVED       verified, and every reuse lemma its proof assumed is PROVED in the same configuration
    CONDITIONAL  verified, but at least one assumed reuse lemma has no verdict or was not run
    VOID         verified, but an assumed reuse lemma is FALSIFIED (the proof assumed something false)
    FALSIFIED    Tamarin found a counterexample trace (a trace is a trace: no helper is involved)
    NO VERDICT   a run exists but ended without a verdict (or only a bounded search without counterexample)
    NOT RUN      no run exists
    Every all-traces lemma of every configuration that occurs in the plan (active or optional) or in a record
    gets a row (round 4, review: the round-3 file omitted seven undecided lemma-configurations).
    """
    best = best_records(recs)
    bounded = bounded_records(recs)
    plan = load_plan(root, optional=True)
    planned = set((os.path.basename(r.get("model", "")), " ".join(sorted(r.get("defines", "").split())), r.get("lemma", ""))
                  for r in plan if r.get("kind") == "prove" and "--bound" not in r.get("flags", ""))
    configs = []
    for src in (plan, recs):
        for r in src:
            if r.get("kind") != "prove":
                continue
            d = r.get("defines", "")
            d = "" if d in ("-", "NA") else " ".join(sorted(d.split()))
            key = (os.path.basename(r.get("model", "")), d)
            if key not in configs:
                configs.append(key)
    result = []
    for model, defs in configs:
        path = os.path.join(root, "models", model)
        try:
            with open(path, "r", encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            continue
        items = model_info.lemma_items(text, defs.split())
        full = model_info.rests_on(items)
        direct = model_info.visible_reuse(items)
        status = {}
        rows = []
        for it in items:
            if it["quantifier"] != "all-traces":
                continue
            name = it["name"]
            rec = best.get((model, defs, name))
            bnd = bounded.get((model, defs, name)) if rec is None else None
            verdict = rec.get("verdict", "") if rec else ""
            deps = full[name]
            bad = [d for d in deps if status.get(d) in ("FALSIFIED", "VOID")]
            open_ = [d for d in deps if status.get(d) not in ("PROVED", "FALSIFIED", "VOID")]
            if rec is None and bnd is not None:
                st = "NO VERDICT"
                rec = bnd
                verdict = "bounded search (%s): %s" % (
                    " ".join(f for f in bnd.get("tamarin_flags", "").split() if f.startswith("--bound")),
                    bnd.get("verdict", ""))
            elif rec is None:
                st = "NOT RUN"
            elif verdict == "falsified":
                st = "FALSIFIED"
            elif verdict == "verified":
                st = "VOID" if bad else ("CONDITIONAL" if open_ else "PROVED")
            else:
                st = "NO VERDICT"
            status[name] = st
            rows.append({"lemma": name, "status": st, "verdict": verdict or "-", "reuse": it["reuse"],
                         "planned": (model, defs, name) in planned,
                         "run_id": rec.get("run_id", "-") if rec else "-",
                         "steps": na(rec.get("steps", "")) if rec else "",
                         "expect": rec.get("expect", "") if rec else "",
                         "deps": deps, "direct": direct[name], "bad": bad, "open": open_})
        result.append({"model": model, "defines": defs, "rows": rows})
    return result


def is_target(name):
    return name.startswith(("Sec_", "Obs_"))


def build_proof_status(root, recs):
    ps = proof_status(root, recs)
    L = []
    L.append("# Proof status of the all-traces lemmas")
    L.append("")
    L.append("Generated %s UTC from `by_lemma/*/verdict.txt` and from the lemma order and `[reuse]` / `[hide_lemma=...]`"
             % datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"))
    L.append("attributes in `models/*.spthy` (`tools/model_info.py`).")
    L.append("")
    L.append("Tamarin assumes every visible `[reuse]` lemma in a proof without checking that it was proved. So a")
    L.append("`verified` line is a proof only together with `verified` for every lemma it rests on, in the same model and")
    L.append("with the same `-D` flags. This file does that bookkeeping.")
    L.append("")
    L.append("| status | meaning |")
    L.append("| --- | --- |")
    L.append("| PROVED | verified, and every lemma it rests on is PROVED in the same configuration |")
    L.append("| CONDITIONAL | verified, but a lemma it rests on has no verdict or was not run: not yet a proof |")
    L.append("| VOID | verified, but a lemma it rests on is falsified: the result is worthless |")
    L.append("| FALSIFIED | Tamarin found a counterexample trace; this does not depend on any helper lemma |")
    L.append("| NO VERDICT | the run hit a cap or failed: neither proof nor attack |")
    L.append("| NOT RUN | no run of this lemma in this configuration (planned or not) |")
    L.append("")
    L.append("A run with `--bound` decides a lemma only if it found a counterexample; a bounded search that found none")
    L.append("is listed as NO VERDICT with the bound. Every all-traces lemma of every configuration in the plan (active")
    L.append("and optional) has a row, whether or not it was run.")
    L.append("")
    counts = {}
    for cfg in ps:
        for r in cfg["rows"]:
            counts[r["status"]] = counts.get(r["status"], 0) + 1
    L.append("Rows: %d (%s)." % (sum(counts.values()), ", ".join("%s %d" % (k, counts[k]) for k in STATUS_ORDER
                                                                 if k in counts)))
    L.append("")
    for cfg in ps:
        rows = cfg["rows"]
        if not rows:
            continue
        L.append("## %s%s" % (cfg["model"], ("  with -D " + cfg["defines"]) if cfg["defines"] else ""))
        L.append("")
        for title, sel in (("Security and observation lemmas", [r for r in rows if is_target(r["lemma"])]),
                           ("Helper lemmas (`[reuse]`) and invariants", [r for r in rows if not is_target(r["lemma"])])):
            if not sel:
                continue
            L.append("### %s" % title)
            L.append("")
            L.append("| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |")
            L.append("| --- | --- | --- | ---: | --- | ---: | --- |")
            for r in sel:
                pend = r["bad"] + [d for d in r["open"] if d not in r["bad"]]
                txt = ", ".join(pend[:8]) + (" and %d more" % (len(pend) - 8) if len(pend) > 8 else "")
                L.append("| %s | %s | %s | %s | %s | %d | %s |" % (
                    r["lemma"], r["status"], md_escape(r["verdict"]), r["steps"], r["run_id"], len(r["deps"]),
                    txt or ("-" if r["deps"] else "")))
            L.append("")
    return "\n".join(L) + "\n", ps


def proof_status_block(ps):
    out = ["", "PROOF STATUS OF THE SECURITY AND OBSERVATION LEMMAS (all-traces; see PROOF_STATUS.md)"]
    for cfg in ps:
        rows = [r for r in cfg["rows"] if is_target(r["lemma"]) and (r["status"] != "NOT RUN" or r["planned"])]
        if not rows:
            continue
        out.append("  %s%s" % (cfg["model"], ("  -D " + cfg["defines"]) if cfg["defines"] else ""))
        for r in rows:
            note = ""
            if r["status"] == "CONDITIONAL":
                note = "  (open: %d of %d lemmas it rests on)" % (len(r["open"]), len(r["deps"]))
            elif r["status"] == "VOID":
                note = "  (rests on falsified: %s)" % ", ".join(r["bad"][:4])
            exp = r["expect"]
            flag = ""
            if exp in ("verified", "falsified") and r["verdict"] in ("verified", "falsified") and exp != r["verdict"]:
                flag = "   <-- DEVIATES from the recorded expectation (%s)" % exp
            out.append("    %-12s %-52s%s%s" % (r["status"], r["lemma"], note, flag))
    helpers = [(c, r) for c in ps for r in c["rows"]
               if not is_target(r["lemma"]) and r["reuse"] and (r["planned"] or r["status"] != "NOT RUN")]
    count = {}
    for _, r in helpers:
        count[r["status"]] = count.get(r["status"], 0) + 1
    out.append("  planned helper lemmas over all configurations: " + (", ".join(
        "%s=%d" % (k, count[k]) for k in STATUS_ORDER if k in count) or "none"))
    bad = [(c, r) for c, r in helpers if r["status"] in ("FALSIFIED", "VOID")]
    for c, r in bad:
        out.append("    %-10s helper %s in %s%s  -- every result that rests on it is VOID"
                   % (r["status"], r["lemma"], c["model"], (" -D " + c["defines"]) if c["defines"] else ""))
    return "\n".join(out) + "\n"


def results_summary(root, recs, ps, cov_lines):
    """RESULTS_SUMMARY.md: what the campaign established, in one page (round 5: Standard vs. unbounded vs.
    hardened/fidelity theorems reported separately; review findings R4-M2, R4-m1, R4-e5)."""
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    plan = load_plan(root, optional=True)
    byid = dict((r.get("run_id"), r) for r in recs)
    L = ["# Results of the campaign (round 5)", "",
         "Generated %s UTC by `tools/build_final_reports.py` from `by_lemma/*/verdict.txt`, the plan and the models." % now,
         "Nothing here is typed by hand. Details: `PROOF_STATUS.md` (every lemma and configuration), `VERDICTS_TABLE.md`",
         "(every run), `RECHECK_RESOURCE_TABLE.md` (per-proof re-check memory tiers), `DOCS/AUDIT_TRACEABILITY_MATRIX.md`",
         "(findings and their outcome).", ""]
    active = [p for p in plan if not p["optional"]]
    done = [p for p in active if p["run_id"] in byid]
    L.append("## Runs")
    L.append("")
    vc = {}
    for p in done:
        v = byid[p["run_id"]].get("verdict", "?")
        v = "no verdict" if v.startswith("no verdict") else v
        vc[v] = vc.get(v, 0) + 1
    L.append("Active plan: %d runs, %d with a record (%s). Optional plan: %d runs, %d with a record."
             % (len(active), len(done), ", ".join("%s %d" % kv for kv in sorted(vc.items())) or "none",
                len(plan) - len(active), sum(1 for p in plan if p["optional"] and p["run_id"] in byid)))
    dev = [r for r in recs if r.get("assessment") == "DEVIATES"]
    L.append("Deviations from the recorded expectation: %d%s." % (
        len(dev), (" (" + ", ".join("`%s`" % r.get("run_id") for r in dev) + ")") if dev else ""))
    L.append("")

    def append_theorem_table(heading, blurb, pred):
        trows = []
        for cfg in ps:
            for r in cfg["rows"]:
                if is_target(r["lemma"]) and (r["planned"] or r["status"] != "NOT RUN") and pred(cfg, r):
                    trows.append((cfg["model"], cfg["defines"] or "default", r["lemma"], r["status"], r["run_id"]))
        n_proved = sum(1 for x in trows if x[3] == "PROVED")
        n_distinct = len(set(x[2] for x in trows if x[3] == "PROVED"))
        L.append("### %s (%d distinct theorems PROVED; %d PROVED rows of %d listed)"
                 % (heading, n_distinct, n_proved, len(trows)))
        L.append("")
        L.append(blurb)
        L.append("")
        L.append("| model | configuration | lemma | status | run |")
        L.append("| --- | --- | --- | --- | --- |")
        for m, d, lem, st, rid in trows:
            note = " (bounded SEQDFS counterexample; only the `falsified` verdict is claimed)" if rid.startswith("h70_") else ""
            L.append("| %s | %s | `%s` | %s%s | `%s` |" % (m, d, lem, st, note, rid))
        L.append("")

    L.append("## Security and observation theorems (separated by model & threat scope)")
    L.append("")
    L.append("Standard-faithful Uptane 2.1.0 results, unbounded (`-D=NO_REPO_BOUND`) per-repository results, and")
    L.append("hardened/fidelity-model results are reported separately and never lumped into a single count (R4-M2).")
    L.append("")
    append_theorem_table(
        "A. Standard-faithful Uptane 2.1.0 model (under §4.2 adversary bounds)",
        "Rules faithful to Uptane Standard 2.1.0 (`uptane_2_1_0_base.spthy`, its split-ECU refactoring "
        "`uptane_2_1_0_split_ecu.spthy`, and companion `uptane_2_1_0_split_ecu_targets_binding.spthy` adding "
        "`Sec_DirectorTargetsVehicleBinding` on byte-identical Standard-faithful rules [R5-m4]; default "
        "configuration with `Bound_OneRepository` and `Bound_OneECUPerVehicle`; no F4/F7 hardening and no N1-N3 changes).",
        lambda cfg, r: cfg["model"] in ("uptane_2_1_0_base.spthy", "uptane_2_1_0_split_ecu.spthy",
                                        "uptane_2_1_0_split_ecu_targets_binding.spthy") and not cfg["defines"],
    )
    append_theorem_table(
        "B. Standard-faithful model without `Bound_OneRepository` (`-D=NO_REPO_BOUND`)",
        "Per-repository theorems re-proved on `uptane_2_1_0_split_ecu.spthy` with `-D=NO_REPO_BOUND` (dropping "
        "the §4.2 one-repository bound; `Bound_OneECUPerVehicle` remains active; review finding R4-m1).",
        lambda cfg, r: cfg["model"] in ("uptane_2_1_0_base.spthy", "uptane_2_1_0_split_ecu.spthy") and cfg["defines"] == "NO_REPO_BOUND",
    )
    append_theorem_table(
        "C. Hardened / fidelity-model theorems (`uptane_2_1_0_fidelity_fixed.spthy`)",
        "Results on `uptane_2_1_0_fidelity_fixed.spthy`, which adds proposed hardening (F7 always on; F4 behind "
        "`-D=FRESH_TIME_ATTESTATION`), N1-N3 hygiene (F9 always on), and supplier-compromise separation (F8 "
        "behind `-D=SEPARATE_SUPPLIER_COMPROMISE`). These are NOT claims about unmodified Uptane 2.1.0.",
        lambda cfg, r: cfg["model"] == "uptane_2_1_0_fidelity_fixed.spthy",
    )

    L.append("## Traces (exists-trace lemmas: attacks, witnesses, non-vacuity)")
    L.append("")
    L.append("| run | lemma | model | verdict |")
    L.append("| --- | --- | --- | --- |")
    for p in active:
        if p["kind"] == "prove" and p["quantifier"] == "exists-trace" and p["lemma"].startswith("Attack_"):
            r = byid.get(p["run_id"])
            L.append("| `%s` | `%s` | %s | %s |" % (p["run_id"], p["lemma"], p["model"], r.get("verdict") if r else "not run"))
    ex = [p for p in active if p["kind"] == "prove" and p["quantifier"] == "exists-trace"
          and not p["lemma"].startswith("Attack_")]
    exv = sum(1 for p in ex if byid.get(p["run_id"], {}).get("verdict") == "verified")
    L.append("")
    L.append("Witness and executability lemmas: %d of %d verified." % (exv, len(ex)))
    L.append("")
    L.append("## Refactoring invariants I1-I3")
    L.append("")
    inv_status = {}
    for cfg in ps:
        for row in cfg["rows"]:
            inv_status[(cfg["model"], cfg["defines"], row["lemma"])] = row["status"]
    for p in active:
        if p["kind"] == "prove" and re.match(r"I[123]_", p["lemma"]):
            defs = "" if p["defines"] in ("-", "NA", "") else " ".join(sorted(p["defines"].split()))
            st = inv_status.get((os.path.basename(p["model"]), defs, p["lemma"]))
            if st is None:
                r = byid.get(p["run_id"])
                st = r.get("verdict") if r else "NOT RUN"
            L.append("- `%s` (%s): %s" % (p["run_id"], p["model"], st))
    L.append("")
    L.append("## Rule coverage (default configurations; see `RULE_COVERAGE_FIDELITY_MODEL.txt` for `-D` switches)")
    L.append("")
    for line in cov_lines:
        L.append("- " + line.strip())
    L.append("")
    nov = [r for r in recs if r.get("verdict", "").startswith("no verdict")]
    L.append("## Runs without a verdict (%d)" % len(nov))
    L.append("")
    for r in nov:
        L.append("- `%s`: %s; cgroup ceiling reached: %s" % (r.get("run_id"), r.get("verdict"), throttled(root, r)))
    if not nov:
        L.append("none")
    L.append("")
    return "\n".join(L) + "\n"


def build_resource_table(recs):
    """RECHECK_RESOURCE_TABLE.md: per-proof memory/time profile and laptop-fit tiers (round 5, R4-m7)."""
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    all_t = [r for r in recs if r.get("kind") == "prove" and r.get("quantifier") == "all-traces"
             and r.get("verdict") in ("verified", "falsified")]

    def peak_of(r):
        for k in ("cgroup_peak_mib", "max_rss_mib"):
            try:
                return float(r.get(k, ""))
            except (TypeError, ValueError):
                pass
        return 0.0

    def tier(mib):
        if mib <= 4096.0:
            return "laptop (<=4 GiB)"
        if mib <= 16384.0:
            return "workstation (<=16 GiB)"
        return "server (>16 GiB)"

    all_t.sort(key=lambda r: (-peak_of(r), r.get("run_id", "")))
    c_lap = sum(1 for r in all_t if peak_of(r) <= 4096.0)
    c_ws = sum(1 for r in all_t if 4096.0 < peak_of(r) <= 16384.0)
    c_srv = sum(1 for r in all_t if peak_of(r) > 16384.0)
    L = [
        "# Proof re-check resource table (round 5, review finding R4-m7)",
        "",
        "Generated %s UTC from `by_lemma/*/verdict.txt`." % now,
        "",
        "Each solved all-traces proof script (`<track>/spthy/<run_id>.spthy`) can be independently re-checked",
        "without `models/oracle.py` using `tools/recheck_proofs.py`.",
        "",
        "Memory tier classification note: the `%d/%d <= 4 GiB` tier breakdown below classifies proofs by"
        % (c_lap, len(all_t)),
        "**original proof-search peak cgroup memory** (`cgroup_peak_mib`, falling back to `max_rss_mib`),",
        "which serves as a tier-sizing proxy for oracle-free replay memory and is supplemented by empirical",
        "RSS/cgroup-instrumented oracle-free re-checks in `00_preflight/prechecks_r5/recheck_*.txt`.",
        "",
        "```bash",
        "# Laptop tier (<= 4 GiB original proof-search peak; strict 4 GiB cgroup ceiling, GHC heap <= 80%):",
        "python3 tools/recheck_proofs.py --root . --max-rss-mib 4096 --ghc-heap 3G --mem-max 4G",
        "",
        "# Workstation tier (<= 16 GiB original proof-search peak; headroom matching recheck_workstation_16g.txt, GHC heap <= 80%):",
        "python3 tools/recheck_proofs.py --root . --max-rss-mib 16384 --ghc-heap 16G --mem-max 24G",
        "",
        "# Full archive (100 GiB host):",
        "python3 tools/recheck_proofs.py --root . --ghc-heap 80G --mem-max 100G",
        "```",
        "",
        "Summary across %d finished all-traces runs (sorted by original proof-search peak cgroup memory descending):" % len(all_t),
        "- `laptop (<=4 GiB)`: **%d** runs" % c_lap,
        "- `workstation (<=16 GiB)`: **%d** runs" % c_ws,
        "- `server (>16 GiB)`: **%d** runs" % c_srv,
        "",
        "| run_id | model | defines | lemma | verdict | steps | wall s | max RSS MiB | cgroup peak MiB | GHC max res MiB | tier |",
        "| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for r in all_t:
        pk = peak_of(r)
        L.append("| `%s` | %s | %s | `%s` | %s | %s | %s | %s | %s | %s | %s |" % (
            r.get("run_id", ""), r.get("model", ""), na(r.get("defines", "")).replace("-", "") or "default",
            r.get("lemma", ""), r.get("verdict", ""), na(r.get("steps", "")), na(r.get("wall_sec", "")),
            na(r.get("max_rss_mib", "")), na(r.get("cgroup_peak_mib", "")), na(r.get("ghc_max_residency_mib", "")),
            tier(pk)))
    L.append("")
    return "\n".join(L) + "\n"


def snapshot_campaign_log(root):
    src = os.path.join(root, "campaign.log")
    if not os.path.exists(src):
        return None
    dst = os.path.join(root, "CAMPAIGN_LOG_SNAPSHOT.txt")
    tmp = dst + ".tmp"
    shutil.copy2(src, tmp)
    os.replace(tmp, dst)
    return dst


def refresh_summary(root, block):
    path = os.path.join(root, "SUMMARY.txt")
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        text = ""
    idx = text.find(FINAL_MARK)
    if idx >= 0:
        text = text[:idx]
    if text and not text.endswith("\n"):
        text += "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + block)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def write_sha256sums(root):
    entries = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SHA_EXCLUDE_DIRS)
        for fn in sorted(filenames):
            if fn in SHA_EXCLUDE_NAMES or fn.endswith(".tmp"):
                continue
            full = os.path.join(dirpath, fn)
            if os.path.islink(full) or not os.path.isfile(full):
                continue
            entries.append((os.path.relpath(full, root), full))
    entries.sort()
    tmp = os.path.join(root, "SHA256SUMS.tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        for relp, full in entries:
            try:
                fh.write("%s  %s\n" % (sha256_file(full), relp))
            except OSError as exc:
                fh.write("# unreadable: %s (%s)\n" % (relp, exc))
    os.replace(tmp, os.path.join(root, "SHA256SUMS"))
    return len(entries)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True)
    ap.add_argument("--no-sha", action="store_true", help="skip SHA256SUMS (it reads every output file)")
    ap.add_argument("--no-docs", action="store_true", help="do not regenerate README.md and DOCS/* with outcomes")
    ap.add_argument("--plan-count", type=int, default=None)
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    if a.plan_count is None:
        a.plan_count = len(load_plan(root))

    recs = load_records(root)
    with open(os.path.join(root, "VERDICTS_TABLE.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build_table(recs, root))
    status_md, ps = build_proof_status(root, recs)
    with open(os.path.join(root, "PROOF_STATUS.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(status_md)

    cov = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_rule_coverage.py")
    cov_lines = []
    for model, out_name, extra in (("models/uptane_2_1_0_base.spthy", "RULE_COVERAGE_REPORT.txt", []),
                                   ("models/uptane_2_1_0_split_ecu.spthy", "RULE_COVERAGE_SPLIT_MODEL.txt", []),
                                   ("models/uptane_2_1_0_fidelity_fixed.spthy", "RULE_COVERAGE_FIDELITY_MODEL.txt", ["--switch-summary"])):
        if not os.path.exists(os.path.join(root, model)):
            continue
        p = subprocess.run([sys.executable, "-B", cov, "--root", root, "--model", model, "--out", out_name] + extra,
                           stdout=subprocess.PIPE, universal_newlines=True)
        if p.returncode not in (0, 2):
            sys.stderr.write("build_final_reports: check_rule_coverage.py failed for %s (exit %d)\n"
                             % (model, p.returncode))
        sys.stdout.write(p.stdout)
        cov_lines.append("  %-34s %s" % (os.path.basename(model), p.stdout.strip()))
    block = build_final_block(recs, a.plan_count, root) + proof_status_block(ps)
    block += "\nRULE COVERAGE (rule instances in traces that Tamarin found)\n" + "\n".join(cov_lines) + "\n"
    refresh_summary(root, block)
    with open(os.path.join(root, "RESULTS_SUMMARY.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(results_summary(root, recs, ps, cov_lines))
    with open(os.path.join(root, "RECHECK_RESOURCE_TABLE.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build_resource_table(recs))
    if not a.no_docs and os.path.exists(os.path.join(root, "tools", "gen", "build_docs.py")):
        p = subprocess.run([sys.executable, "-B", os.path.join(root, "tools", "gen", "build_docs.py"), root,
                            "--results", root], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           universal_newlines=True)
        sys.stdout.write(p.stdout)
        if p.returncode != 0:
            sys.stderr.write("build_final_reports: tools/gen/build_docs.py failed (exit %d)\n" % p.returncode)
    snap = snapshot_campaign_log(root)

    if not a.no_sha:
        n = write_sha256sums(root)
        sys.stdout.write("SHA256SUMS: %d files\n" % n)
    sys.stdout.write("final reports written: VERDICTS_TABLE.md, PROOF_STATUS.md, SUMMARY.txt (final block), "
                     "RESULTS_SUMMARY.md, RECHECK_RESOURCE_TABLE.md, RULE_COVERAGE_REPORT.txt, "
                     "RULE_COVERAGE_SPLIT_MODEL.txt, RULE_COVERAGE_FIDELITY_MODEL.txt%s\n"
                     % (", CAMPAIGN_LOG_SNAPSHOT.txt" if snap else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
