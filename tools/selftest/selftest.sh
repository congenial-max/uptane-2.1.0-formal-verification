#!/usr/bin/env bash
# =============================================================================================
#  selftest.sh -- plumbing self-test of the campaign runner with a FAKE prover.
#
#  It copies the package into a temporary directory, puts tools/selftest/fake_tamarin.py on PATH
#  as 'tamarin-prover', and runs the real run_campaign_100gb_6h.sh three times with tiny caps
#  (1 GiB, 4 s).  It checks verdict records, cap classification, resume behaviour and reports.
#  It proves NOTHING about Uptane and never runs the real Tamarin.  Typical duration: 1-2 minutes.
#
#  On a host with a working 'systemd-run --user' this also exercises the real cgroup path
#  (MemoryMax, MemorySwapMax, Result and Memory peak capture) before a multi-day campaign.
#
#  Usage: ./run_campaign_100gb_6h.sh --selftest      or      bash tools/selftest/selftest.sh
#  KEEP=1 keeps the temporary directory.
# =============================================================================================
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
PKG="$(cd "$HERE/../.." && pwd -P)"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/uptane5-selftest.XXXXXX")" || exit 2
T="$WORK/pkg"
PASS=0; FAIL=0

ok()   { PASS=$((PASS + 1)); echo "  ok    $*"; }
bad()  { FAIL=$((FAIL + 1)); echo "  FAIL  $*"; }
has()  { if grep -qE -- "$2" "$1" 2>/dev/null; then ok "$3"; else bad "$3   [missing /$2/ in ${1#$T/}]"; fi; }
hasnt(){ if grep -qE -- "$2" "$1" 2>/dev/null; then bad "$3   [unexpected /$2/ in ${1#$T/}]"; else ok "$3"; fi; }
isfile(){ if [ -s "$1" ]; then ok "$2"; else bad "$2   [no file ${1#$T/}]"; fi; }
eq()   { if [ "$1" = "$2" ]; then ok "$3"; else bad "$3   [got '$1', wanted '$2']"; fi; }

mkdir -p "$T/tools/selftest" "$T/models" "$T/00_preflight/inputs" "$WORK/bin"
cp "$PKG/run_campaign_100gb_6h.sh" "$T/"
cp "$PKG"/tools/*.py "$PKG"/tools/*.sh "$T/tools/"
cp "$PKG"/tools/selftest/* "$T/tools/selftest/"
# the self-test runs its own 25-run plan on the original model (the fake prover answers those lemmas)
cp "$HERE/selftest_plan.psv" "$T/tools/campaign_plan.psv"
cp "$PKG"/models/* "$T/models/"
cp "$PKG"/00_preflight/inputs/* "$T/00_preflight/inputs/"
cp "$HERE/fake_tamarin.py" "$WORK/bin/tamarin-prover"
cp "$HERE/fake_maude.sh"   "$WORK/bin/maude"
chmod 0755 "$WORK/bin/tamarin-prover" "$WORK/bin/maude" "$T/run_campaign_100gb_6h.sh" "$T/models/oracle.py"

cat > "$WORK/bin/fake_behaviour.txt" <<'BEH'
Sec_DirectorControlsPartial@SEQDFS=falsified
Sec_DirectorControlsPartial=timeout
Aux_EcuKeySecrecy@NO_REPO_BOUND=incomplete
Aux_DelegKeySecrecy@NO_REPO_BOUND=crash
Aux_TimeKeySecrecy@no_derivcheck=falsified
Exec_Encrypted=heap
Exec_FastForwardRecovery=sigkill
BEH

run_campaign() {   # extra VAR=value words are passed through env
  ( cd "$T" && env PATH="$WORK/bin:$PATH" TP="$WORK/bin/tamarin-prover" \
      MEM_MAX=1G GHC_HEAP=800M TIMEOUT_SEC=4 KILL_AFTER_SEC=2 SMOKE_TIMEOUT_SEC=30 \
      "$@" ./run_campaign_100gb_6h.sh )
}
v() { echo "$T/by_lemma/$1/verdict.txt"; }

echo "selftest: package copy in $T"
echo "== invocation 1: full plan with the fake prover"
run_campaign > "$WORK/run1.log" 2>&1; rc=$?
eq "$rc" "0" "runner exit status is 0"
MODE="$(sed -n 's/^run_mode: *//p' "$T/environment.txt" | head -n1)"
echo "   run mode on this host: ${MODE:-unknown}"
isfile "$T/environment.txt" "environment.txt written"
has "$T/environment.txt" '^smoke_symenc: PASS' "smoke check symenc passes"
has "$T/environment.txt" '^smoke_naturals: PASS' "smoke check naturals passes"
has "$T/environment.txt" '=== SHA256 OF BINARIES ===' "binary hashes recorded"
if [ "$MODE" = "systemd" ]; then
  has "$T/environment.txt" 'memory.max=1073741824' "cgroup probe saw MemoryMax=1G inside the unit"
  has "$T/02_rule_witnesses/logs/w01_Exec_FullUpdate.systemd" 'Finished with result: success' "systemd result captured"
  isfile "$T/02_rule_witnesses/logs/w01_Exec_FullUpdate.cgroup" "kernel cgroup record written from inside the unit"
  if [ "${SELFTEST_NO_KERNEL_CGROUP:-0}" != "1" ]; then
    has "$T/02_rule_witnesses/logs/w01_Exec_FullUpdate.cgroup" '^memory.max=1073741824$' "the unit's own cgroup shows MemoryMax=1G"
    has "$T/02_rule_witnesses/logs/w01_Exec_FullUpdate.cgroup" '^memory.swap.max=0$' "the unit's own cgroup shows MemorySwapMax=0"
    has "$(v w01_Exec_FullUpdate)" '^cgroup_peak_source: kernel memory.peak$' "peak memory taken from the kernel's memory.peak"
  fi
else
  has "$T/environment.txt" 'WARNING: systemd-run --user is NOT in use' "fallback warning present in environment.txt"
  has "$T/01_hygiene/logs/h10_Aux_TimeKeySecrecy.systemd" 'no cgroup memory limit is enforced' "fallback warning present in the .systemd file"
fi

eq "$(ls "$T/by_lemma" | wc -l | tr -d ' ')" "25" "25 verdict records"
has "$(v h10_Aux_TimeKeySecrecy)" '^verdict: verified$' "verified is read from the summary line"
has "$(v h10_Aux_TimeKeySecrecy)" '^steps: 9$' "step count parsed"
has "$(v h10_Aux_TimeKeySecrecy)" '^exit_code: 0$' "exit code 0"
has "$(v h10_Aux_TimeKeySecrecy)" '^ghc_max_residency_mib: 50.0$' "GHC maximum residency parsed from +RTS -s"
has "$(v h10_Aux_TimeKeySecrecy)" '^max_rss_mib: [0-9.]+$' "max RSS parsed from the time file"
has "$(v h10_Aux_TimeKeySecrecy)" '^assessment: as-expected$' "assessment as-expected"
has "$(v h10_Aux_TimeKeySecrecy)" '^spthy: 01_hygiene/spthy/h10_Aux_TimeKeySecrecy.spthy$' "relative path to the output theory"
has "$(v h20_Aux_TimeKeySecrecy_NO_REPO_BOUND)" '^defines: NO_REPO_BOUND$' "defines recorded"
has "$T/01_hygiene/logs/h20_Aux_TimeKeySecrecy_NO_REPO_BOUND.systemd" 'runner_command: .* -D=NO_REPO_BOUND ' "-D flag passed to the prover"
has "$T/01_hygiene/logs/h10_Aux_TimeKeySecrecy.systemd" 'runner_command: .*--derivcheck-timeout=0 .*\+RTS -N4 -A64m -qn2 -M800M -s -RTS' "prove runs disable the derivation check and carry the RTS flags"
has "$T/01_hygiene/logs/h01_wf_base.systemd" 'runner_command: .*--derivcheck-timeout=3600 ' "well-formedness runs use the long derivation check"
has "$T/02_rule_witnesses/logs/w01_Exec_FullUpdate.systemd" 'runner_command: .*--stop-on-trace=SEQDFS --heuristic=O --oraclename=oracle.py' "Exec runs carry the oracle flags"
has "$T/02_rule_witnesses/logs/w01_Exec_FullUpdate.systemd" "runner_cwd: $T/models" "working directory is models/"
has "$(v h40_bound22_seqdfs_Sec_DirectorControlsPartial)" '^verdict: falsified$' "falsified is read from the summary line"
has "$(v h40_bound22_seqdfs_Sec_DirectorControlsPartial)" '^quantifier: all-traces$' "quantifier recorded"
has "$(v h41_bound22_dfs_Sec_DirectorControlsPartial)" '^verdict: no verdict \(timeout\)$' "time-out gives no verdict"
has "$(v h41_bound22_dfs_Sec_DirectorControlsPartial)" '^exit_code: 124$' "time-out exit code 124"
has "$(v h41_bound22_dfs_Sec_DirectorControlsPartial)" '^assessment: no-verdict$' "time-out is not counted as a deviation"
has "$(v h23_Aux_EcuKeySecrecy_NO_REPO_BOUND)" '^verdict: no verdict \(analysis incomplete\)$' "analysis incomplete gives no verdict"
has "$(v h22_Aux_DelegKeySecrecy_NO_REPO_BOUND)" '^verdict: no verdict \(exit-1\)$' "prover error gives no verdict"
has "$(v w05_Exec_Encrypted)" '^verdict: no verdict \(ghc-heap-limit\)$' "GHC heap limit recognised"
has "$(v w05_Exec_Encrypted)" '^exit_code: 251$' "GHC heap limit exit code 251"
has "$(v w06_Exec_FastForwardRecovery)" '^verdict: no verdict \((sigkill|cgroup-oom-kill)\)$' "SIGKILL gives no verdict"
has "$(v w06_Exec_FastForwardRecovery)" '^exit_code: 137$' "SIGKILL exit code 137"
has "$(v h01_wf_base)" '^verdict: wf_ok$' "well-formedness success read from the theory footer"
has "$(v h03_wf_no_derivcheck)" '^verdict: wf_warnings$' "derivation-check findings reported"
has "$(v h03_wf_no_derivcheck)" '^wf_flagged_rules: E0_ImageRepo_SignTopTargets_OneImage,G0_Primary_ReceiveVersionReport$' "flagged rules extracted"
has "$(v h03_wf_no_derivcheck)" '^assessment: as-expected$' "findings confined to the five annotated rules are as expected"
has "$(v h04_pre_base)" '^verdict: precomputed \(deconstructions complete\)$' "precomputation result parsed"
has "$(v h04_pre_base)" '^raw_sources: 31$' "source count parsed"
isfile "$T/01_hygiene/spthy/h10_Aux_TimeKeySecrecy.spthy" "output theory in <track>/spthy"
isfile "$T/02_rule_witnesses/dot/w01_Exec_FullUpdate.dot" "trace graph in <track>/dot"
isfile "$T/02_rule_witnesses/json/w01_Exec_FullUpdate.json" "JSON trace in <track>/json"
isfile "$T/02_rule_witnesses/logs/w01_Exec_FullUpdate.time" "time file in <track>/logs"
if command -v dot >/dev/null 2>&1; then
  isfile "$T/02_rule_witnesses/dot/w01_Exec_FullUpdate.svg" "trace graph rendered to SVG"
  isfile "$T/02_rule_witnesses/dot/w01_Exec_FullUpdate.png" "trace graph rendered to PNG"
fi
eq "$(find "$T/by_lemma" -type f ! -name verdict.txt | wc -l | tr -d ' ')" "0" "by_lemma holds verdict.txt files only"
eq "$(grep -cE '^(h|w)[0-9]{2}_' "$T/SUMMARY.txt")" "25" "25 live rows in SUMMARY.txt"
has "$T/SUMMARY.txt" '^=== FINAL REPORT' "final block in SUMMARY.txt"
has "$T/SUMMARY.txt" 'RUNS WITHOUT A VERDICT \(5\)' "five runs without a verdict listed"
has "$T/SUMMARY.txt" 'DEVIATIONS FROM THE RECORDED EXPECTATION \(0\)' "no deviation reported"
isfile "$T/VERDICTS_TABLE.md" "VERDICTS_TABLE.md written"
isfile "$T/PROOF_STATUS.md" "PROOF_STATUS.md written"
sect() { awk -v h="$1" '$0 == h {f=1; next} /^## /{f=0} f' "$T/PROOF_STATUS.md" > "$WORK/sect.txt"; echo "$WORK/sect.txt"; }
has "$(sect '## uptane_2_1_0_base.spthy')" '^\| Sec_ImageConfidentiality \| PROVED \| verified ' "a verified lemma whose four reused lemmas are verified is PROVED"
has "$(sect '## uptane_2_1_0_base.spthy')" '^\| Sec_DirectorControlsPartial \| FALSIFIED \| falsified ' "a counterexample found by a bounded search counts"
hasnt "$(sect '## uptane_2_1_0_base.spthy')" 'h41_bound22_dfs' "a bounded search without a counterexample is not a proof attempt"
has "$(sect '## uptane_2_1_0_base.spthy  with -D NO_REPO_BOUND')" '^\| Sec_ImageConfidentiality \| CONDITIONAL \| verified .*Aux_DelegKeySecrecy, Aux_EcuKeySecrecy' "verified on top of unproved reuse lemmas is CONDITIONAL, and the open lemmas are named"
has "$(sect '## uptane_2_1_0_base.spthy  with -D NO_REPO_BOUND')" '^\| Aux_RepoKeySecrecy \| PROVED ' "status is per -D configuration"
has "$(sect '## uptane_2_1_0_no_derivcheck.spthy')" '^\| Sec_ImageConfidentiality \| VOID \| verified .*Aux_TimeKeySecrecy' "verified on top of a falsified reuse lemma is VOID"
has "$(sect '## uptane_2_1_0_no_derivcheck.spthy')" '^\| Aux_TimeKeySecrecy \| FALSIFIED ' "a falsified helper is reported as such"
has "$T/SUMMARY.txt" '^PROOF STATUS OF THE SECURITY AND OBSERVATION LEMMAS' "proof status block in SUMMARY.txt"
has "$T/SUMMARY.txt" '^    VOID +Sec_ImageConfidentiality +\(rests on falsified: Aux_TimeKeySecrecy\)' "VOID result is flagged in SUMMARY.txt"
has "$T/SUMMARY.txt" 'FALSIFIED +helper Aux_TimeKeySecrecy in uptane_2_1_0_no_derivcheck.spthy' "falsified helper is flagged in SUMMARY.txt"
has "$T/RULE_COVERAGE_REPORT.txt" 'SUMMARY: 9 of 76 rules witnessed' "coverage counts rule instances of verified exists-trace runs only"
has "$T/RULE_COVERAGE_REPORT.txt" '^Y0_Compromise_RepoRoleKey +cex-only' "counterexample rules are listed separately"
has "$T/RULE_COVERAGE_REPORT.txt" 'rules_in_model: 76 \(expected 76\)$' "76 rules found in the model"
isfile "$T/SHA256SUMS" "SHA256SUMS written"
if ( cd "$T" && sha256sum --quiet -c SHA256SUMS > "$WORK/sha.log" 2>&1 ); then ok "SHA256SUMS verifies"; else bad "SHA256SUMS verifies"; fi
# round 4
isfile "$T/RESULTS_SUMMARY.md" "RESULTS_SUMMARY.md written"
has "$T/SHA256SUMS" '  CAMPAIGN_LOG_SNAPSHOT.txt$' "the campaign.log snapshot is in SHA256SUMS"
hasnt "$T/SHA256SUMS" '  campaign.log$' "the live campaign.log is not in SHA256SUMS"
has "$T/VERDICTS_TABLE.md" '\| cgroup ceiling \|' "VERDICTS_TABLE.md has the cgroup-ceiling column"
has "$(v h10_Aux_TimeKeySecrecy)" '^cgroup_throttled: ' "verdict.txt records whether the cgroup ceiling was reached"
has "$T/PROOF_STATUS.md" '^Rows: [0-9]+ ' "PROOF_STATUS.md counts every (lemma, configuration) row"

echo "== invocation 2: resume"
run_campaign > "$WORK/run2.log" 2>&1; rc=$?
eq "$rc" "0" "resume exit status is 0"
eq "$(grep -c '\] RUN  ' "$WORK/run2.log")" "3" "resume re-runs only the three runs that neither finished nor hit a cap"
has "$WORK/run2.log" 'SKIP h10_Aux_TimeKeySecrecy \(already has a completed result\)' "completed runs are skipped"
has "$WORK/run2.log" 'SKIP h41_bound22_dfs_Sec_DirectorControlsPartial \(hit a cap earlier' "capped runs are not repeated by default"
has "$WORK/run2.log" 'RUN  h22_Aux_DelegKeySecrecy_NO_REPO_BOUND' "a crashed run is repeated"
eq "$(grep -c '^=== FINAL REPORT' "$T/SUMMARY.txt")" "1" "exactly one final block after resume"
eq "$(ls "$T/by_lemma" | wc -l | tr -d ' ')" "25" "still 25 verdict records"

echo "== invocation 3: RETRY_NO_VERDICT=1 with a larger time cap, one run"
sed -i 's/^Sec_DirectorControlsPartial=timeout$/Sec_DirectorControlsPartial=falsified/' "$WORK/bin/fake_behaviour.txt"
run_campaign RETRY_NO_VERDICT=1 ONLY='^h41_' > "$WORK/run3.log" 2>&1; rc=$?
eq "$rc" "0" "selective retry exit status is 0"
eq "$(grep -c '\] RUN  ' "$WORK/run3.log")" "1" "ONLY restricts the plan to one run"
has "$(v h41_bound22_dfs_Sec_DirectorControlsPartial)" '^verdict: falsified$' "the retried run now has a verdict"

echo "== other entry points"
( cd "$T" && ./run_campaign_100gb_6h.sh --list ) > "$WORK/list.log" 2>&1
eq "$(grep -cE '^(h|w)[0-9]{2}_' "$WORK/list.log")" "25" "--list prints 25 runs"
( cd "$T" && env PATH="$WORK/bin:$PATH" ./run_campaign_100gb_6h.sh --reports-only ) > "$WORK/reports.log" 2>&1
eq "$?" "0" "--reports-only works"
printf 'h99_opt_Aux_TimeKeySecrecy|01_hygiene|prove|uptane_2_1_0_base.spthy||Aux_TimeKeySecrecy|all-traces||verified|optional run of the self-test\n' \
  > "$T/tools/campaign_plan_optional.psv"
( cd "$T" && ./run_campaign_100gb_6h.sh --list --include-optional ) > "$WORK/list2.log" 2>&1
eq "$(grep -cE '^(h|w)[0-9]{2}_' "$WORK/list2.log")" "26" "--list --include-optional adds the optional plan"
( cd "$T" && env PATH="$WORK/bin:$PATH" MEM_MAX=1G GHC_HEAP=1000M ./run_campaign_100gb_6h.sh --preflight-only ) > "$WORK/heap.log" 2>&1
eq "$?" "2" "GHC_HEAP above 80 % of MEM_MAX is refused"

echo
echo "selftest: $PASS checks passed, $FAIL failed (run mode: ${MODE:-unknown})"
if [ "$FAIL" -eq 0 ] && [ "${KEEP:-0}" != "1" ]; then
  rm -rf "$WORK"
else
  echo "selftest: files kept in $WORK"
fi
[ "$FAIL" -eq 0 ]
