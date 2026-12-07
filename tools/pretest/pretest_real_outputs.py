"""Pre-test of the package's parsers against REAL Tamarin 1.12.0 output (Rounds 1 and 2 of the archive).

Builds a throw-away package tree from the 43 archived runs, runs tools/parse_verdict_and_telemetry.py
on each, and compares with the operator's own verdict.txt.  Then runs check_rule_coverage.py and
build_final_reports.py on that tree.
usage: pretest_real_outputs.py <archive root> <package root> <work dir>
"""
import os, re, shutil, subprocess, sys

arch, pkg, work = [os.path.abspath(x) for x in sys.argv[1:4]]
tree = os.path.join(work, "real_tree")
shutil.rmtree(tree, ignore_errors=True)
os.makedirs(os.path.join(tree, "models"))
os.makedirs(os.path.join(tree, "tools"))
for f in os.listdir(os.path.join(pkg, "models")):
    shutil.copy(os.path.join(pkg, "models", f), os.path.join(tree, "models", f))
for f in os.listdir(os.path.join(pkg, "tools")):
    src = os.path.join(pkg, "tools", f)
    if os.path.isfile(src):
        shutil.copy(src, os.path.join(tree, "tools", f))
parser = os.path.join(tree, "tools", "parse_verdict_and_telemetry.py")

def kv(path):
    d = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        if ":" in line:
            k, v = line.split(":", 1)
            d[k.strip()] = v.strip()
    return d

rounds = [("r1", os.path.join(arch, "by_lemma"), "91_round1"),
          ("r2", os.path.join(arch, "rerun_100gb_12h", "by_lemma"), "92_round2")]
n = bad = 0
for tag, base, track in rounds:
    for name in sorted(os.listdir(base)):
        d = os.path.join(base, name)
        ref = kv(os.path.join(d, "verdict.txt"))
        run_id = "%s_%s" % (tag, name)
        for sub in ("spthy", "dot", "json", "logs"):
            os.makedirs(os.path.join(tree, track, sub), exist_ok=True)
        for ext, sub in ((".spthy", "spthy"), (".dot", "dot"), (".out", "logs"), (".err", "logs"), (".time", "logs")):
            src = os.path.join(d, name + ext)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(tree, track, sub, run_id + ext))
        lemma = ref["lemma"]
        quant = "exists-trace" if lemma.startswith("Exec_") else "all-traces"
        expect = "verified" if ref.get("expected", "").startswith("verified") else ("falsified" if ref.get("expected", "").startswith("falsified") else "any")
        cmd = [sys.executable, "-I", parser, "write", "--root=" + tree, "--run-id=" + run_id, "--track=" + track,
               "--kind=prove", "--model=uptane_2_1_0_base.spthy", "--lemma=" + lemma, "--quant=" + quant,
               "--flags=" + ref.get("extra_args", ""), "--expected=" + ref.get("expected", ""), "--expect=" + expect,
               "--mode=scope", "--mem-max=x", "--timeout-sec=" + ref.get("time_cap_s", ""), "--runner-rc=" + ref["exit_code"]]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print("PARSER ERROR", run_id, r.stderr[-300:]); bad += 1; continue
        got = kv(os.path.join(tree, "by_lemma", run_id, "verdict.txt"))
        n += 1
        problems = []
        rv = ref["verdict"]
        want_v = rv if rv in ("verified", "falsified") else "no verdict"
        got_v = got["verdict"] if got["verdict"] in ("verified", "falsified") else "no verdict"
        if want_v != got_v: problems.append("verdict %s vs %s" % (got["verdict"], rv))
        if got["exit_code"] != ref["exit_code"]: problems.append("exit %s vs %s" % (got["exit_code"], ref["exit_code"]))
        if abs(float(got["max_rss_mib"]) - int(ref["peak_rss_kB"]) / 1024.0) > 0.06: problems.append("rss %s vs %s kB" % (got["max_rss_mib"], ref["peak_rss_kB"]))
        if abs(float(got["wall_sec"]) - float(ref["wall_s"])) > 3.5: problems.append("wall %s vs %s" % (got["wall_sec"], ref["wall_s"]))
        m = re.search(r"\((\d+) steps\)", ref.get("summary", ""))
        if m and got["steps"] != m.group(1): problems.append("steps %s vs %s" % (got["steps"], m.group(1)))
        if not m and got["steps"] != "NA": problems.append("steps %s vs none" % got["steps"])
        exp_term = {"137": "sigkill", "124": "timeout", "0": "clean-exit"}[ref["exit_code"]]
        if got["termination"] != exp_term: problems.append("termination %s vs %s" % (got["termination"], exp_term))
        if rv in ("verified", "falsified") and got["wf_warnings"] != "1": problems.append("wf_warnings %s (the archived runs carry the derivcheck time-out warning)" % got["wf_warnings"])
        # resume check must agree with completion
        done = subprocess.run([sys.executable, "-I", parser, "is-done", "--root=" + tree, "--run-id=" + run_id, "--track=" + track, "--kind=prove", "--lemma=" + lemma]).returncode == 0
        if done != (rv in ("verified", "falsified")): problems.append("is-done=%s" % done)
        if problems:
            bad += 1
            print("MISMATCH", run_id, "; ".join(problems))
print("real runs parsed: %d, mismatches: %d" % (n, bad))

# well-formedness and precompute records of Round 1
for sub in ("spthy", "logs"):
    os.makedirs(os.path.join(tree, "90_check", sub), exist_ok=True)
chk = os.path.join(arch, "01_check")
shutil.copy(os.path.join(chk, "uptane_2_1_0_checked.spthy"), os.path.join(tree, "90_check", "spthy", "c_wf.spthy"))
for ext in (".out", ".err", ".time"):
    shutil.copy(os.path.join(chk, "wellformedness" + ext), os.path.join(tree, "90_check", "logs", "c_wf" + ext))
    shutil.copy(os.path.join(chk, "precompute_c20" + ext), os.path.join(tree, "90_check", "logs", "c_pre" + ext))
# a real 'derivation checks timed out' footer, taken from a Round 1 prove output, as a wf_warnings sample
shutil.copy(os.path.join(arch, "by_lemma", "03_aux__Aux_TimeKeySecrecy", "03_aux__Aux_TimeKeySecrecy.spthy"), os.path.join(tree, "90_check", "spthy", "c_wf_timeout.spthy"))
open(os.path.join(tree, "90_check", "logs", "c_wf_timeout.out"), "w").write(open(os.path.join(arch, "by_lemma", "03_aux__Aux_TimeKeySecrecy", "03_aux__Aux_TimeKeySecrecy.out")).read())
for rid, kind, exp in (("c_wf", "wf", "wf_ok"), ("c_pre", "pre", "complete"), ("c_wf_timeout", "wf", "wf_derivcheck_only:E0,E1,E2,G0,G1")):
    subprocess.run([sys.executable, "-I", parser, "write", "--root=" + tree, "--run-id=" + rid, "--track=90_check", "--kind=" + kind,
                    "--model=uptane_2_1_0_base.spthy", "--expect=" + exp, "--mode=scope"], check=True, capture_output=True)
    g = kv(os.path.join(tree, "by_lemma", rid, "verdict.txt"))
    print("%-13s verdict=%s | assessment=%s | wall=%s | rss=%s | %s" % (rid, g["verdict"], g["assessment"], g["wall_sec"], g["max_rss_mib"],
          " ".join("%s=%s" % (k, g[k]) for k in ("raw_sources", "refined_sources", "precompute_rules", "wf_topics", "wf_derivcheck_timed_out", "wf_warnings") if k in g)))

r = subprocess.run([sys.executable, "-I", os.path.join(tree, "tools", "build_final_reports.py"), "--root", tree], capture_output=True, text=True)
print(r.stdout.strip()); print(r.stderr.strip()[-400:])
rep = open(os.path.join(tree, "RULE_COVERAGE_REPORT.txt"), encoding="utf-8").read()
for line in rep.splitlines():
    if line.startswith(("SUMMARY", "NOT WITNESSED", "rules_in_model", "witness_runs", "  of which")):
        print(line)
