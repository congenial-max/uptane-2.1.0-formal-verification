#!/usr/bin/env bash
# regenerate_models.sh -- rebuild every generated file of the package in a temporary directory and
# compare it, byte for byte, with the file in place.  Nothing in the package is modified.
#   usage: tools/gen/regenerate_models.sh          (needs python3 only; no Tamarin)
# Exit status 0: all generated files are reproducible from models/uptane_2_1_0_base.spthy, the lemma
# tables and templates in this directory and (for the outcome column of the generated documents) the
# verdicts under by_lemma/.
# Generated files (round 5/5b): models/uptane_2_1_0_{attacks_and_witnesses,split_ecu,
# split_ecu_targets_binding,fidelity_fixed,guided_traces,no_derivcheck,split_ecu_no_derivcheck,
# fidelity_fixed_no_derivcheck}.spthy,
# models/oracle.py, tools/campaign_plan.psv, tools/campaign_plan_optional.psv,
# tools/gen/lemma_deps_{split,fidelity}.tsv, README.md and DOCS/*.md.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
ROOT="$(cd "$HERE/../.." && pwd -P)"
PY="${PYTHON:-python3}"
T="$(mktemp -d "${TMPDIR:-/tmp}/uptane5-regen.XXXXXX")" || exit 2
trap 'rm -rf "$T"' EXIT
export PYTHONDONTWRITEBYTECODE=1
BASE="$ROOT/models/uptane_2_1_0_base.spthy"
fail=0
run() { "$PY" -B "$@" > "$T/log" 2>&1 || { echo "FAILED: $*"; sed 's/^/    /' "$T/log"; fail=1; }; }
same() {   # same <generated> <shipped> <label>
  if cmp -s "$1" "$2"; then echo "  identical  $3"; else echo "  DIFFERENT  $3"; fail=1; fi
}
mkdir -p "$T/pkg/DOCS" "$T/pkg/tools" "$T/pkg/models"
run "$HERE/gen_aw.py"            "$BASE"         "$T/aw.spthy"
run "$HERE/gen_split.py"         "$BASE"         "$T/split.spthy" --lemmas split_lemmas --deps "$T/deps_split.tsv"
run "$HERE/gen_split_targets_binding.py" "$T/split.spthy" "$T/split_tb.spthy"
run "$HERE/gen_fidelity.py"      "$BASE"         "$T/fid.spthy" --deps "$T/deps_fid.tsv"
run "$HERE/gen_guided.py"        "$BASE"         "$T/guided.spthy"
run "$HERE/gen_no_derivcheck.py" "$BASE"         "$T/base_nd.spthy"
run "$HERE/gen_no_derivcheck.py" "$T/split.spthy" "$T/split_nd.spthy"
run "$HERE/gen_no_derivcheck.py" "$T/fid.spthy"   "$T/fid_nd.spthy"
run "$HERE/gen_plan.py"          "$T/plan.psv" --optional "$T/plan_opt.psv" --pretest "$HERE/pretest_results.tsv"
run "$HERE/gen_oracle_tables.py" --write "$T/oracle.py" "$T/split.spthy" "$T/fid.spthy" "$T/aw.spthy" "$T/guided.spthy"
same "$T/aw.spthy"       "$ROOT/models/uptane_2_1_0_attacks_and_witnesses.spthy"       "models/uptane_2_1_0_attacks_and_witnesses.spthy"
same "$T/split.spthy"    "$ROOT/models/uptane_2_1_0_split_ecu.spthy"                   "models/uptane_2_1_0_split_ecu.spthy"
same "$T/split_tb.spthy" "$ROOT/models/uptane_2_1_0_split_ecu_targets_binding.spthy"   "models/uptane_2_1_0_split_ecu_targets_binding.spthy"
same "$T/fid.spthy"      "$ROOT/models/uptane_2_1_0_fidelity_fixed.spthy"              "models/uptane_2_1_0_fidelity_fixed.spthy"
same "$T/guided.spthy"   "$ROOT/models/uptane_2_1_0_guided_traces.spthy"               "models/uptane_2_1_0_guided_traces.spthy"
same "$T/base_nd.spthy"  "$ROOT/models/uptane_2_1_0_no_derivcheck.spthy"               "models/uptane_2_1_0_no_derivcheck.spthy"
same "$T/split_nd.spthy" "$ROOT/models/uptane_2_1_0_split_ecu_no_derivcheck.spthy"     "models/uptane_2_1_0_split_ecu_no_derivcheck.spthy"
same "$T/fid_nd.spthy"   "$ROOT/models/uptane_2_1_0_fidelity_fixed_no_derivcheck.spthy" "models/uptane_2_1_0_fidelity_fixed_no_derivcheck.spthy"
same "$T/oracle.py"      "$ROOT/models/oracle.py"                                      "models/oracle.py"
same "$T/plan.psv"       "$ROOT/tools/campaign_plan.psv"                               "tools/campaign_plan.psv"
same "$T/plan_opt.psv"   "$ROOT/tools/campaign_plan_optional.psv"                      "tools/campaign_plan_optional.psv"
same "$T/deps_split.tsv" "$HERE/lemma_deps_split.tsv"                                  "tools/gen/lemma_deps_split.tsv"
same "$T/deps_fid.tsv"   "$HERE/lemma_deps_fidelity.tsv"                               "tools/gen/lemma_deps_fidelity.tsv"
# the generated documents (they read the models, the plans, tools/model_info.py and, for the outcome
# column, the verdicts of the archive in place)
cp "$BASE" "$T/pkg/models/"
cp "$T/base_nd.spthy" "$T/pkg/models/uptane_2_1_0_no_derivcheck.spthy"
cp "$T/split_nd.spthy" "$T/pkg/models/uptane_2_1_0_split_ecu_no_derivcheck.spthy"
cp "$T/fid_nd.spthy" "$T/pkg/models/uptane_2_1_0_fidelity_fixed_no_derivcheck.spthy"
cp "$T/aw.spthy" "$T/pkg/models/uptane_2_1_0_attacks_and_witnesses.spthy"
cp "$T/split.spthy" "$T/pkg/models/uptane_2_1_0_split_ecu.spthy"
cp "$T/split_tb.spthy" "$T/pkg/models/uptane_2_1_0_split_ecu_targets_binding.spthy"
cp "$T/fid.spthy" "$T/pkg/models/uptane_2_1_0_fidelity_fixed.spthy"
cp "$T/guided.spthy" "$T/pkg/models/uptane_2_1_0_guided_traces.spthy"
cp "$ROOT/tools/model_info.py" "$ROOT/tools/build_final_reports.py" "$T/pkg/tools/"
cp "$T/plan.psv" "$T/pkg/tools/campaign_plan.psv"; cp "$T/plan_opt.psv" "$T/pkg/tools/campaign_plan_optional.psv"
run "$HERE/build_docs.py" "$T/pkg" --results "$ROOT"
for f in README.md DOCS/AUDIT_TRACEABILITY_MATRIX.md DOCS/REFACTORING_EQUIVALENCE.md DOCS/LEMMA_DEPENDENCIES.md \
         DOCS/ATTACK_IMPLICATIONS.md DOCS/MODELLING_NOTES.md DOCS/ABSTRACTION_REGISTER.md; do
  same "$T/pkg/$f" "$ROOT/$f" "$f"
done
if [ "$fail" -eq 0 ]; then echo "RESULT: every generated file is reproduced exactly"; else echo "RESULT: DIFFERENCES FOUND"; fi
exit "$fail"
