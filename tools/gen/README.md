# Generators

Every generated file of the archive comes from this directory: eight generated models, the oracle, the two run
plans and seven documents (`README.md` plus six files in `DOCS/`). The only hand-written model is `models/uptane_2_1_0_base.spthy` (the
original).

| file | writes |
| --- | --- |
| `lemmas_aw.py`, `gen_aw.py` | `models/uptane_2_1_0_attacks_and_witnesses.spthy`: the base text plus one block of exists-trace lemmas |
| `lemmas_r4.py` | rounds 4–5: guided freeze attack and H16 witness, two-install and strict-upgrade witnesses (`w31`, `w32`), honest H04 witness (`w33`), FFR Root-compromise witness, coinciding-version F7 negative control (`s13`), fresh-time clock-tick witness, rule-witness lists |
| `gen_guided.py` | `models/uptane_2_1_0_guided_traces.spthy`: the base text plus the guided and non-vacuity lemmas |
| `gen_no_derivcheck.py` | round 5 (`R4-m4`): strips `[no_derivcheck]` from E0–E2, G0, G1 to produce `uptane_2_1_0_{no_derivcheck,split_ecu_no_derivcheck,fidelity_fixed_no_derivcheck}.spthy` |
| `spthy_tools.py` | a small parser for rules (shared) |
| `gen_split.py` | the split-ECU rules: replaces the `Ecu` fact by `EcuPc` and stores, adds observer actions, checks that nothing else changed |
| `gen_split_targets_binding.py` | round 5b (`R5-m4`): appends the verbatim `Sec_DirectorTargetsVehicleBinding` theorem to byte-identical `split_ecu` rules to produce `models/uptane_2_1_0_split_ecu_targets_binding.spthy` |
| `split_lemmas.py` | helper lemmas H0-H6 and I3, the invariants I1-I3, which helpers each lemma may use (the `[hide_lemma]` lists), and the `ORACLE` table: the proof strategy each lemma declares |
| `gen_fidelity.py`, `fidelity_lemmas.py` | `models/uptane_2_1_0_fidelity_fixed.spthy`: split rules plus F4/F6/F7/F8 and (round 4) F9, and their lemmas |
| `gen_oracle_tables.py`, `oracle_core.py` | `models/oracle.py`: a fixed header, tables derived from the models and the `ORACLE` tables, and the ranking code `oracle_core.py`, which names no lemma |
| `gen_plan.py` | `tools/campaign_plan.psv` and `tools/campaign_plan_optional.psv` |
| `build_docs.py`, `doc_*.md` | `README.md` and `DOCS/*.md`: counts from the plans, every run id checked against them; with `--results <archive>` the outcome column of the traceability matrix is filled from the verdicts |
| `pretest_results.tsv` | results of the round-3 authoring-sandbox runs; `gen_plan.py` copies them into the plan's notes |
| `lemma_deps_split.tsv`, `lemma_deps_fidelity.tsv` | listing of helper dependencies as the lemma tables define them (the reports read them from the models instead) |
| `regenerate_models.sh` | rebuilds all of the above in a temporary directory and compares with the files in place, byte for byte |

To change a lemma, edit the table (`lemmas_aw.py`, `lemmas_r4.py`, `split_lemmas.py` or
`fidelity_lemmas.py`), regenerate, and run `python3 tools/pretest/pretest_models.py .` and
`python3 tools/pretest/pretest_oracle_replay.py . .` from the archive root.
