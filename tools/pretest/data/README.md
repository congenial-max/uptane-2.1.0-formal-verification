# Recorded oracle calls used by `pretest_oracle_replay.py`

The seven files hold recorded oracle calls (input goal lists and the oracle's answers): three round-3
counterfactual proofs run by the round-3 reviewer in their own sandbox with a scratch oracle in which the
program-counter predecessor was recognised by content (same Tamarin 1.12.0 binary, unmodified round-3
models, one thread), plus four round-4b/5 proofs extracted from the completed round-4b logs prior to
launching round 5 (so `pretest_oracle_replay.py` could guard against oracle regressions before the
40-hour campaign began; R5-e2):

| file | lemma | model | result of the recorded run |
| --- | --- | --- | --- |
| `cf_split_H5_Rank.calls.gz` | `H5_Rank` | `uptane_2_1_0_split_ecu.spthy` (round 3) | verified, 1,661 steps, 143 s |
| `cf_split_H5_Contig.calls.gz` | `H5_Contig` | `uptane_2_1_0_split_ecu.spthy` (round 3) | verified, 417 steps, 95 s |
| `cf_fidelity_H5_Rank.calls.gz` | `H5_Rank` | `uptane_2_1_0_fidelity_fixed.spthy` (round 3) | verified, 1,650 steps, 194 s |
| `r5_split_Sec_FastForwardRecovery.calls.gz` | `Sec_FastForwardRecovery` | `uptane_2_1_0_split_ecu.spthy` (extracted from round 4b; exercises `no_last`, `own_base_only`) | verified, 104 steps (round 5: 104 steps) |
| `r5_split_I1_StoresSingle.calls.gz` | `I1_StoresSingle` | `uptane_2_1_0_split_ecu.spthy` (extracted from round 4b; exercises `no_last`) | verified, 47 steps in round 4b fixture (round 5: 45 steps) |
| `r5_split_I3_FullPhases.calls.gz` | `I3_FullPhases` | `uptane_2_1_0_split_ecu.spthy` (extracted from round 4b; dead `bind_first` removed in round 5) | verified, 136 steps (round 5: 136 steps) |
| `r5_fidelity_Sec_NoMixAndMatch_JointTargets.calls.gz` | `Sec_NoMixAndMatch_JointTargets` | `uptane_2_1_0_fidelity_fixed.spthy` (extracted from round 4b; exercises `defer_neg_disj`) | verified, 14 steps (round 5: 14 steps) |

Tamarin's proof search is deterministic for a given oracle answer at every step, so an oracle that gives
the same first goal at every one of these calls reproduces these proofs on the same statements. The
round-5 oracle must do so; the replay checks it (`R4-m3`). Only the oracle-call blocks of the runs' stderr are kept.
