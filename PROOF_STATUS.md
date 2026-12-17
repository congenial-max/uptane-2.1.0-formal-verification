# Proof status of the all-traces lemmas

Generated 2026-12-06 22:49:33 UTC from `by_lemma/*/verdict.txt` and from the lemma order and `[reuse]` / `[hide_lemma=...]`
attributes in `models/*.spthy` (`tools/model_info.py`).

Tamarin assumes every visible `[reuse]` lemma in a proof without checking that it was proved. So a
`verified` line is a proof only together with `verified` for every lemma it rests on, in the same model and
with the same `-D` flags. This file does that bookkeeping.

| status | meaning |
| --- | --- |
| PROVED | verified, and every lemma it rests on is PROVED in the same configuration |
| CONDITIONAL | verified, but a lemma it rests on has no verdict or was not run: not yet a proof |
| VOID | verified, but a lemma it rests on is falsified: the result is worthless |
| FALSIFIED | Tamarin found a counterexample trace; this does not depend on any helper lemma |
| NO VERDICT | the run hit a cap or failed: neither proof nor attack |
| NOT RUN | no run of this lemma in this configuration (planned or not) |

A run with `--bound` decides a lemma only if it found a counterexample; a bounded search that found none
is listed as NO VERDICT with the bound. Every all-traces lemma of every configuration in the plan (active
and optional) has a row, whether or not it was run.

Rows: 1172 (PROVED 305, FALSIFIED 1, NOT RUN 866).

## uptane_2_1_0_base.spthy

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 4 | - |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 4 | - |
| Sec_NoRollback | NOT RUN | - |  | - | 4 | - |
| Sec_NoImageRollback | NOT RUN | - |  | - | 4 | - |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | - |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 4 | - |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 4 | - |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial | FALSIFIED | falsified | 22 | h70_bound22_seqdfs_Sec_DirectorControlsPartial | 4 | - |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 4 | - |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 4 | - |
| Sec_ImageConfidentiality | PROVED | verified | 10 | h60_Sec_ImageConfidentiality | 4 | - |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 4 | - |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 4 | - |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | PROVED | verified | 2 | h40_Aux_TimeKeySecrecy | 0 |  |
| Aux_RepoKeySecrecy | PROVED | verified | 28 | h41_Aux_RepoKeySecrecy | 1 | - |
| Aux_DelegKeySecrecy | PROVED | verified | 8 | h42_Aux_DelegKeySecrecy | 2 | - |
| Aux_EcuKeySecrecy | PROVED | verified | 34 | h43_Aux_EcuKeySecrecy | 3 | - |

## uptane_2_1_0_base.spthy  with -D NO_REPO_BOUND

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 4 | - |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 4 | - |
| Sec_NoRollback | NOT RUN | - |  | - | 4 | - |
| Sec_NoImageRollback | NOT RUN | - |  | - | 4 | - |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | - |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 4 | - |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 4 | - |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 4 | - |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 4 | - |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | - |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 4 | - |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 4 | - |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | PROVED | verified | 2 | h50_Aux_TimeKeySecrecy_NO_REPO_BOUND | 0 |  |
| Aux_RepoKeySecrecy | PROVED | verified | 28 | h51_Aux_RepoKeySecrecy_NO_REPO_BOUND | 1 | - |
| Aux_DelegKeySecrecy | PROVED | verified | 8 | h52_Aux_DelegKeySecrecy_NO_REPO_BOUND | 2 | - |
| Aux_EcuKeySecrecy | PROVED | verified | 34 | h53_Aux_EcuKeySecrecy_NO_REPO_BOUND | 3 | - |

## uptane_2_1_0_attacks_and_witnesses.spthy

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoRollback | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoImageRollback | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | NOT RUN | - |  | - | 0 |  |
| Aux_RepoKeySecrecy | NOT RUN | - |  | - | 1 | Aux_TimeKeySecrecy |
| Aux_DelegKeySecrecy | NOT RUN | - |  | - | 2 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy |
| Aux_EcuKeySecrecy | NOT RUN | - |  | - | 3 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy |

## uptane_2_1_0_guided_traces.spthy

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoRollback | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoImageRollback | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | NOT RUN | - |  | - | 0 |  |
| Aux_RepoKeySecrecy | NOT RUN | - |  | - | 1 | Aux_TimeKeySecrecy |
| Aux_DelegKeySecrecy | NOT RUN | - |  | - | 2 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy |
| Aux_EcuKeySecrecy | NOT RUN | - |  | - | 3 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy |

## uptane_2_1_0_attacks_and_witnesses.spthy  with -D NO_REPO_BOUND

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoRollback | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoImageRollback | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | NOT RUN | - |  | - | 0 |  |
| Aux_RepoKeySecrecy | NOT RUN | - |  | - | 1 | Aux_TimeKeySecrecy |
| Aux_DelegKeySecrecy | NOT RUN | - |  | - | 2 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy |
| Aux_EcuKeySecrecy | NOT RUN | - |  | - | 3 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy |

## uptane_2_1_0_split_ecu.spthy

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | PROVED | verified | 62 | s200_Sec_InstallIntegrity | 23 | - |
| Sec_CompromiseResilience | PROVED | verified | 31 | s201_Sec_CompromiseResilience | 23 | - |
| Sec_NoRollback | PROVED | verified | 330 | s202_Sec_NoRollback | 45 | - |
| Sec_NoImageRollback | PROVED | verified | 38 | s203_Sec_NoImageRollback | 10 | - |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | - |
| Sec_NoFreeze_CheckedInCycle | PROVED | verified | 9 | s205_Sec_NoFreeze_CheckedInCycle | 8 | - |
| Sec_NoMixAndMatch | PROVED | verified | 4903 | s206_Sec_NoMixAndMatch | 26 | - |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial_HonestDirector | PROVED | verified | 264 | s209_Sec_DirectorControlsPartial_HonestDirector | 13 | - |
| Sec_FastForwardRecovery | PROVED | verified | 104 | s210_Sec_FastForwardRecovery | 39 | - |
| Sec_ImageConfidentiality | PROVED | verified | 10 | s211_Sec_ImageConfidentiality | 4 | - |
| Sec_VersionReportAuthenticity | PROVED | verified | 820 | s212_Sec_VersionReportAuthenticity | 12 | - |
| Sec_PrimaryForwardIntegrity | PROVED | verified | 24 | s213_Sec_PrimaryForwardIntegrity | 22 | - |
| Sec_NoMixAndMatch_JointTargets | PROVED | verified | 14 | s214_Sec_NoMixAndMatch_JointTargets | 15 | - |
| Sec_FastForwardRecovery_RootKeyOnly | PROVED | verified | 104 | s215_Sec_FastForwardRecovery_RootKeyOnly | 39 | - |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | PROVED | verified | 2 | s20_Aux_TimeKeySecrecy | 0 |  |
| Aux_RepoKeySecrecy | PROVED | verified | 28 | s21_Aux_RepoKeySecrecy | 1 | - |
| Aux_DelegKeySecrecy | PROVED | verified | 8 | s22_Aux_DelegKeySecrecy | 2 | - |
| Aux_EcuKeySecrecy | PROVED | verified | 34 | s23_Aux_EcuKeySecrecy | 3 | - |
| H0_EcuOrigin | PROVED | verified | 350 | sh_H0_EcuOrigin | 4 | - |
| H0_CreatedOnce | PROVED | verified | 39 | sh_H0_CreatedOnce | 4 | - |
| H0_UniqueHandle | PROVED | verified | 14 | sh_H0_UniqueHandle | 5 | - |
| H0_AuthorizedVin | PROVED | verified | 70 | sh_H0_AuthorizedVin | 4 | - |
| H0_Link_Pc | PROVED | verified | 19153 | sh_H0_Link_Pc | 4 | - |
| H0_Link_DirRoot | PROVED | verified | 1757 | sh_H0_Link_DirRoot | 4 | - |
| H0_Link_ImgRoot | PROVED | verified | 737 | sh_H0_Link_ImgRoot | 4 | - |
| H0_Link_DirTsSn | PROVED | verified | 220 | sh_H0_Link_DirTsSn | 4 | - |
| H0_Link_ImgTsSn | PROVED | verified | 250 | sh_H0_Link_ImgTsSn | 4 | - |
| H0_Link_DirTgVer | PROVED | verified | 1550 | sh_H0_Link_DirTgVer | 4 | - |
| H0_Link_ImgTgVer | PROVED | verified | 16 | sh_H0_Link_ImgTgVer | 4 | - |
| H0_Link_DelAVer | PROVED | verified | 1319 | sh_H0_Link_DelAVer | 4 | - |
| H0_Link_DelBVer | PROVED | verified | 1319 | sh_H0_Link_DelBVer | 4 | - |
| H0_Link_RcOwn | PROVED | verified | 554 | sh_H0_Link_RcOwn | 4 | - |
| H0_Link_OwnReport | PROVED | verified | 52 | sh_H0_Link_OwnReport | 4 | - |
| H0_Link_PeerReport | PROVED | verified | 52 | sh_H0_Link_PeerReport | 4 | - |
| H0_Link_Time | PROVED | verified | 294 | sh_H0_Link_Time | 4 | - |
| H0_Link_Image | PROVED | verified | 891 | sh_H0_Link_Image | 4 | - |
| H0_Link_RcPeer | PROVED | verified | 143 | sh_H0_Link_RcPeer | 4 | - |
| H0_Fun_Pc | PROVED | verified | 802 | sh_H0_Fun_Pc | 4 | - |
| H0_Fun_DirRoot | PROVED | verified | 164 | sh_H0_Fun_DirRoot | 4 | - |
| H0_Fun_ImgRoot | PROVED | verified | 128 | sh_H0_Fun_ImgRoot | 4 | - |
| H0_Fun_DirTsSn | PROVED | verified | 62 | sh_H0_Fun_DirTsSn | 4 | - |
| H0_Fun_ImgTsSn | PROVED | verified | 70 | sh_H0_Fun_ImgTsSn | 4 | - |
| H0_Fun_DirTgVer | PROVED | verified | 28 | sh_H0_Fun_DirTgVer | 4 | - |
| H0_Fun_ImgTgVer | PROVED | verified | 10 | sh_H0_Fun_ImgTgVer | 4 | - |
| H0_Fun_DelAVer | PROVED | verified | 41 | sh_H0_Fun_DelAVer | 4 | - |
| H0_Fun_DelBVer | PROVED | verified | 82 | sh_H0_Fun_DelBVer | 4 | - |
| H0_Fun_RcOwn | PROVED | verified | 22 | sh_H0_Fun_RcOwn | 4 | - |
| H1_KU_TimeKey | PROVED | verified | 2 | sh_H1_KU_TimeKey | 4 | - |
| H1_KU_RepoKey | PROVED | verified | 28 | sh_H1_KU_RepoKey | 4 | - |
| H1_KU_DelegKey | PROVED | verified | 8 | sh_H1_KU_DelegKey | 4 | - |
| H1_KU_EcuKey | PROVED | verified | 18 | sh_H1_KU_EcuKey | 4 | - |
| H1_Sig_Root | PROVED | verified | 9 | sh_H1_Sig_Root | 4 | - |
| H1_Sig_Targets | PROVED | verified | 22 | sh_H1_Sig_Targets | 4 | - |
| H1_Sig_Snapshot | PROVED | verified | 10 | sh_H1_Sig_Snapshot | 4 | - |
| H1_Sig_Timestamp | PROVED | verified | 10 | sh_H1_Sig_Timestamp | 4 | - |
| H1_Sig_Time | PROVED | verified | 4 | sh_H1_Sig_Time | 4 | - |
| H1_Sig_Manifest | PROVED | verified | 5 | sh_H1_Sig_Manifest | 4 | - |
| H3_RepoKeysPrev | PROVED | verified | 1180 | sh_H3_RepoKeysPrev | 4 | - |
| H3_Fun_RepoKeys | PROVED | verified | 152 | sh_H3_Fun_RepoKeys | 4 | - |
| H3_RepoOrigin | PROVED | verified | 97 | sh_H3_RepoOrigin | 5 | - |
| H3_RepoUnique | PROVED | verified | 12 | sh_H3_RepoUnique | 4 | - |
| H3_RepoKeysOrigin | PROVED | verified | 61 | sh_H3_RepoKeysOrigin | 5 | - |
| H3_RootKeys | PROVED | verified | 6 | sh_H3_RootKeys | 4 | - |
| H3_RepoVersion | PROVED | verified | 74 | sh_H3_RepoVersion | 8 | - |
| H3_RootReleaseStrict | PROVED | verified | 6 | sh_H3_RootReleaseStrict | 9 | - |
| H3_KeyCreatedOnce | PROVED | verified | 111 | sh_H3_KeyCreatedOnce | 4 | - |
| H3_TsKeyHistory | PROVED | verified | 67 | sh_H3_TsKeyHistory | 8 | - |
| H3_TsKeyCreated | PROVED | verified | 19 | sh_H3_TsKeyCreated | 5 | - |
| H3_TsKeyCreatedBefore | PROVED | verified | 4 | sh_H3_TsKeyCreatedBefore | 7 | - |
| H3_SnKeyHistory | PROVED | verified | 67 | sh_H3_SnKeyHistory | 8 | - |
| H3_SnKeyCreated | PROVED | verified | 19 | sh_H3_SnKeyCreated | 5 | - |
| H3_SnKeyCreatedBefore | PROVED | verified | 4 | sh_H3_SnKeyCreatedBefore | 7 | - |
| H3_RepoKeysInit | PROVED | verified | 14 | sh_H3_RepoKeysInit | 6 | - |
| H3_RepoHandleUnique | PROVED | verified | 24 | sh_H3_RepoHandleUnique | 8 | - |
| H3_RootVersionUnique | PROVED | verified | 62 | sh_H3_RootVersionUnique | 13 | - |
| H3_RootOrder | PROVED | verified | 30 | sh_H3_RootOrder | 12 | - |
| H3_NoOldRootTsKey | PROVED | verified | 6 | sh_H3_NoOldRootTsKey | 17 | - |
| H3_NoOldRootSnKey | PROVED | verified | 6 | sh_H3_NoOldRootSnKey | 17 | - |
| H2_DirRootStore | PROVED | verified | 63 | sh_H2_DirRootStore | 10 | - |
| H2_ReadDirRoot | PROVED | verified | 4 | sh_H2_ReadDirRoot | 11 | - |
| H2_ImgRootStore | PROVED | verified | 73 | sh_H2_ImgRootStore | 10 | - |
| H2_ReadImgRoot | PROVED | verified | 4 | sh_H2_ReadImgRoot | 11 | - |
| H2_ImgSnapshotStore | PROVED | verified | 169 | sh_H2_ImgSnapshotStore | 13 | - |
| H2_ReadImgSnapshot | PROVED | verified | 4 | sh_H2_ReadImgSnapshot | 14 | - |
| H5_CycleOrigin | PROVED | verified | 317 | sh_H5_CycleOrigin | 4 | - |
| H5_CycleStartOnce | PROVED | verified | 12 | sh_H5_CycleStartOnce | 4 | - |
| H5_AcceptTimeUnique | PROVED | verified | 64 | sh_H5_AcceptTimeUnique | 4 | - |
| H5_Rank | PROVED | verified | 1661 | sh_H5_Rank | 10 | - |
| H5_Contig | PROVED | verified | 417 | sh_H5_Contig | 10 | - |
| H5_CycleTime | PROVED | verified | 47 | sh_H5_CycleTime | 4 | - |
| H5_CycleTD | PROVED | verified | 178 | sh_H5_CycleTD | 4 | - |
| H5_CycleIc | PROVED | verified | 142 | sh_H5_CycleIc | 4 | - |
| H5_UsedSnapshotUnique | PROVED | verified | 48 | sh_H5_UsedSnapshotUnique | 12 | - |
| H5_IcSnapshot | PROVED | verified | 5 | sh_H5_IcSnapshot | 5 | - |
| H5_Pass2 | PROVED | verified | 108 | sh_H5_Pass2 | 4 | - |
| H5_ExpireChecked | PROVED | verified | 129 | sh_H5_ExpireChecked | 6 | - |
| H5_InstallResolved | PROVED | verified | 575 | sh_H5_InstallResolved | 5 | - |
| H5_DistributeResolved | PROVED | verified | 16 | sh_H5_DistributeResolved | 4 | - |
| H5_DirectorAuthorized | PROVED | verified | 148 | sh_H5_DirectorAuthorized | 12 | - |
| H5_DirectorAuthorized_Dist | PROVED | verified | 148 | sh_H5_DirectorAuthorized_Dist | 12 | - |
| H5_ImageAuthorized | PROVED | verified | 4447 | sh_H5_ImageAuthorized | 14 | - |
| H4_RcOwn | PROVED | verified | 70 | sh_H4_RcOwn | 8 | - |
| H4_DirRootVer | PROVED | verified | 97 | sh_H4_DirRootVer | 8 | - |
| H4_ImgRootVer | PROVED | verified | 70 | sh_H4_ImgRootVer | 8 | - |
| H4_ImgTgVer | PROVED | verified | 22 | sh_H4_ImgTgVer | 8 | - |
| H4_DelAVer | PROVED | verified | 83 | sh_H4_DelAVer | 8 | - |
| H4_DelBVer | PROVED | verified | 162 | sh_H4_DelBVer | 8 | - |
| H4_DirTsSn | PROVED | verified | 100 | sh_H4_DirTsSn | 8 | - |
| H4_ImgTsSn | PROVED | verified | 120 | sh_H4_ImgTsSn | 8 | - |
| H5_DtvSetWrites | PROVED | verified | 4 | sh_H5_DtvSetWrites | 4 | - |
| H5_DtgNoWrite | PROVED | verified | 446 | sh_H5_DtgNoWrite | 12 | - |
| H5_DirTgVerStable | PROVED | verified | 9 | sh_H5_DirTgVerStable | 17 | - |
| H5_PImgOrigin | PROVED | verified | 8 | sh_H5_PImgOrigin | 4 | - |
| H5_DtgNoWritePartial | PROVED | verified | 349 | sh_H5_DtgNoWritePartial | 12 | - |
| H5_DirTgVerStablePartial | PROVED | verified | 9 | sh_H5_DirTgVerStablePartial | 16 | - |
| H4_DirTgVerStep | PROVED | verified | 45 | sh_H4_DirTgVerStep | 21 | - |
| H4_DirTgVer | PROVED | verified | 107 | sh_H4_DirTgVer | 22 | - |
| H6_OwnReportStore | PROVED | verified | 11 | sh_H6_OwnReportStore | 5 | - |
| H6_ReadOwnReport | PROVED | verified | 4 | sh_H6_ReadOwnReport | 6 | - |
| H6_PeerReportStore | PROVED | verified | 14 | sh_H6_PeerReportStore | 5 | - |
| H6_ReadPeerReport | PROVED | verified | 6 | sh_H6_ReadPeerReport | 6 | - |
| H1_Sig_Report | PROVED | verified | 19 | sh_H1_Sig_Report | 10 | - |
| I3_FullPhases | PROVED | verified | 136 | sh_I3_FullPhases | 5 | - |
| I3_PartialPhases | PROVED | verified | 16 | sh_I3_PartialPhases | 5 | - |
| I1_PcSingle | PROVED | verified | 4 | si_I1_PcSingle | 5 | - |
| I1_StoresSingle | PROVED | verified | 45 | si_I1_StoresSingle | 18 | - |
| I2_NatStores | PROVED | verified | 128 | si_I2_NatStores | 4 | - |
| I3_DtgIsFull | PROVED | verified | 16 | si_I3_DtgIsFull | 6 | - |
| I3_PtgIsPartial | PROVED | verified | 5 | si_I3_PtgIsPartial | 6 | - |

## uptane_2_1_0_split_ecu.spthy  with -D NO_REPO_BOUND

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | PROVED | verified | 62 | sNRB_Sec_InstallIntegrity | 23 | - |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 23 | - |
| Sec_NoRollback | NOT RUN | - |  | - | 45 | H4_DirRootVer, H0_Fun_DirRoot, H4_ImgRootVer, H0_Fun_ImgRoot, H4_ImgTgVer, H0_Link_ImgTgVer, H0_Fun_ImgTgVer, H4_DelAVer and 27 more |
| Sec_NoImageRollback | PROVED | verified | 38 | sNRB_Sec_NoImageRollback | 10 | - |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | - |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 8 | H5_AcceptTimeUnique, H5_ExpireChecked, H5_CycleTime |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 26 | H2_ReadImgSnapshot, H0_Link_ImgTsSn, H2_ImgSnapshotStore, H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial_HonestDirector | PROVED | verified | 264 | sNRB_Sec_DirectorControlsPartial_HonestDirector | 13 | - |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 39 | H3_RootVersionUnique, H3_RepoUnique, H3_RootReleaseStrict, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin, H3_RepoKeysInit, H3_RepoHandleUnique and 13 more |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | - |
| Sec_VersionReportAuthenticity | PROVED | verified | 820 | sNRB_Sec_VersionReportAuthenticity | 12 | - |
| Sec_PrimaryForwardIntegrity | PROVED | verified | 24 | sNRB_Sec_PrimaryForwardIntegrity | 22 | - |
| Sec_NoMixAndMatch_JointTargets | NOT RUN | - |  | - | 15 | H5_UsedSnapshotUnique, H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce, H5_IcSnapshot |
| Sec_FastForwardRecovery_RootKeyOnly | NOT RUN | - |  | - | 39 | H3_RootVersionUnique, H3_RepoUnique, H3_RootReleaseStrict, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin, H3_RepoKeysInit, H3_RepoHandleUnique and 13 more |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | PROVED | verified | 2 | sNRB_Aux_TimeKeySecrecy | 0 |  |
| Aux_RepoKeySecrecy | PROVED | verified | 28 | sNRB_Aux_RepoKeySecrecy | 1 | - |
| Aux_DelegKeySecrecy | PROVED | verified | 8 | sNRB_Aux_DelegKeySecrecy | 2 | - |
| Aux_EcuKeySecrecy | PROVED | verified | 34 | sNRB_Aux_EcuKeySecrecy | 3 | - |
| H0_EcuOrigin | PROVED | verified | 350 | sNRB_H0_EcuOrigin | 4 | - |
| H0_CreatedOnce | PROVED | verified | 39 | sNRB_H0_CreatedOnce | 4 | - |
| H0_UniqueHandle | PROVED | verified | 14 | sNRB_H0_UniqueHandle | 5 | - |
| H0_AuthorizedVin | PROVED | verified | 70 | sNRB_H0_AuthorizedVin | 4 | - |
| H0_Link_Pc | NOT RUN | - |  | - | 4 | - |
| H0_Link_DirRoot | PROVED | verified | 1757 | sNRB_H0_Link_DirRoot | 4 | - |
| H0_Link_ImgRoot | PROVED | verified | 737 | sNRB_H0_Link_ImgRoot | 4 | - |
| H0_Link_DirTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Link_ImgTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Link_DirTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_ImgTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_DelAVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_DelBVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_RcOwn | PROVED | verified | 554 | sNRB_H0_Link_RcOwn | 4 | - |
| H0_Link_OwnReport | PROVED | verified | 52 | sNRB_H0_Link_OwnReport | 4 | - |
| H0_Link_PeerReport | PROVED | verified | 52 | sNRB_H0_Link_PeerReport | 4 | - |
| H0_Link_Time | NOT RUN | - |  | - | 4 | - |
| H0_Link_Image | NOT RUN | - |  | - | 4 | - |
| H0_Link_RcPeer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_Pc | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirRoot | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgRoot | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DelAVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DelBVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_RcOwn | PROVED | verified | 22 | sNRB_H0_Fun_RcOwn | 4 | - |
| H1_KU_TimeKey | NOT RUN | - |  | - | 4 | - |
| H1_KU_RepoKey | PROVED | verified | 28 | sNRB_H1_KU_RepoKey | 4 | - |
| H1_KU_DelegKey | PROVED | verified | 8 | sNRB_H1_KU_DelegKey | 4 | - |
| H1_KU_EcuKey | PROVED | verified | 18 | sNRB_H1_KU_EcuKey | 4 | - |
| H1_Sig_Root | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Targets | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Snapshot | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Timestamp | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Time | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Manifest | NOT RUN | - |  | - | 4 | - |
| H3_RepoKeysPrev | PROVED | verified | 1180 | sNRB_H3_RepoKeysPrev | 4 | - |
| H3_Fun_RepoKeys | NOT RUN | - |  | - | 4 | - |
| H3_RepoOrigin | NOT RUN | - |  | - | 5 | - |
| H3_RepoUnique | NOT RUN | - |  | - | 4 | - |
| H3_RepoKeysOrigin | PROVED | verified | 61 | sNRB_H3_RepoKeysOrigin | 5 | - |
| H3_RootKeys | PROVED | verified | 6 | sNRB_H3_RootKeys | 4 | - |
| H3_RepoVersion | NOT RUN | - |  | - | 8 | H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_RootReleaseStrict | NOT RUN | - |  | - | 9 | H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin, H3_RepoUnique |
| H3_KeyCreatedOnce | PROVED | verified | 111 | sNRB_H3_KeyCreatedOnce | 4 | - |
| H3_TsKeyHistory | NOT RUN | - |  | - | 8 | H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_TsKeyCreated | NOT RUN | - |  | - | 5 | - |
| H3_TsKeyCreatedBefore | NOT RUN | - |  | - | 7 | H3_TsKeyCreated |
| H3_SnKeyHistory | NOT RUN | - |  | - | 8 | H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_SnKeyCreated | NOT RUN | - |  | - | 5 | - |
| H3_SnKeyCreatedBefore | NOT RUN | - |  | - | 7 | H3_SnKeyCreated |
| H3_RepoKeysInit | NOT RUN | - |  | - | 6 | H3_RepoOrigin |
| H3_RepoHandleUnique | NOT RUN | - |  | - | 8 | H3_RepoUnique, H3_RepoKeysInit, H3_RepoOrigin |
| H3_RootVersionUnique | NOT RUN | - |  | - | 13 | H3_RepoUnique, H3_RootReleaseStrict, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin, H3_RepoKeysInit, H3_RepoHandleUnique |
| H3_RootOrder | NOT RUN | - |  | - | 12 | H3_RepoVersion, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_RepoHandleUnique, H3_RepoKeysInit |
| H3_NoOldRootTsKey | NOT RUN | - |  | - | 17 | H3_TsKeyHistory, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_TsKeyCreatedBefore, H3_TsKeyCreated, H3_RepoHandleUnique, H3_RepoKeysInit and 2 more |
| H3_NoOldRootSnKey | NOT RUN | - |  | - | 17 | H3_SnKeyHistory, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_SnKeyCreatedBefore, H3_SnKeyCreated, H3_RepoHandleUnique, H3_RepoKeysInit and 2 more |
| H2_DirRootStore | PROVED | verified | 63 | sNRB_H2_DirRootStore | 10 | - |
| H2_ReadDirRoot | PROVED | verified | 4 | sNRB_H2_ReadDirRoot | 11 | - |
| H2_ImgRootStore | PROVED | verified | 73 | sNRB_H2_ImgRootStore | 10 | - |
| H2_ReadImgRoot | PROVED | verified | 4 | sNRB_H2_ReadImgRoot | 11 | - |
| H2_ImgSnapshotStore | NOT RUN | - |  | - | 13 | H0_Link_ImgTsSn |
| H2_ReadImgSnapshot | NOT RUN | - |  | - | 14 | H0_Link_ImgTsSn, H2_ImgSnapshotStore |
| H5_CycleOrigin | NOT RUN | - |  | - | 4 | - |
| H5_CycleStartOnce | NOT RUN | - |  | - | 4 | - |
| H5_AcceptTimeUnique | NOT RUN | - |  | - | 4 | - |
| H5_Rank | NOT RUN | - |  | - | 10 | H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_Contig | NOT RUN | - |  | - | 10 | H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_CycleTime | NOT RUN | - |  | - | 4 | - |
| H5_CycleTD | PROVED | verified | 178 | sNRB_H5_CycleTD | 4 | - |
| H5_CycleIc | PROVED | verified | 142 | sNRB_H5_CycleIc | 4 | - |
| H5_UsedSnapshotUnique | NOT RUN | - |  | - | 12 | H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_IcSnapshot | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| H5_Pass2 | PROVED | verified | 108 | sNRB_H5_Pass2 | 4 | - |
| H5_ExpireChecked | NOT RUN | - |  | - | 6 | H5_CycleTime |
| H5_InstallResolved | PROVED | verified | 575 | sNRB_H5_InstallResolved | 5 | - |
| H5_DistributeResolved | PROVED | verified | 16 | sNRB_H5_DistributeResolved | 4 | - |
| H5_DirectorAuthorized | PROVED | verified | 148 | sNRB_H5_DirectorAuthorized | 12 | - |
| H5_DirectorAuthorized_Dist | PROVED | verified | 148 | sNRB_H5_DirectorAuthorized_Dist | 12 | - |
| H5_ImageAuthorized | PROVED | verified | 4447 | sNRB_H5_ImageAuthorized | 14 | - |
| H4_RcOwn | PROVED | verified | 70 | sNRB_H4_RcOwn | 8 | - |
| H4_DirRootVer | NOT RUN | - |  | - | 8 | H0_Fun_DirRoot |
| H4_ImgRootVer | NOT RUN | - |  | - | 8 | H0_Fun_ImgRoot |
| H4_ImgTgVer | NOT RUN | - |  | - | 8 | H0_Link_ImgTgVer, H0_Fun_ImgTgVer |
| H4_DelAVer | NOT RUN | - |  | - | 8 | H0_Link_DelAVer, H0_Fun_DelAVer |
| H4_DelBVer | NOT RUN | - |  | - | 8 | H0_Link_DelBVer, H0_Fun_DelBVer |
| H4_DirTsSn | NOT RUN | - |  | - | 8 | H0_Link_DirTsSn, H0_Fun_DirTsSn |
| H4_ImgTsSn | NOT RUN | - |  | - | 8 | H0_Link_ImgTsSn, H0_Fun_ImgTsSn |
| H5_DtvSetWrites | NOT RUN | - |  | - | 4 | - |
| H5_DtgNoWrite | NOT RUN | - |  | - | 12 | H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce, H5_Contig |
| H5_DirTgVerStable | NOT RUN | - |  | - | 17 | H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_DtvSetWrites, H5_DtgNoWrite, H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin and 2 more |
| H5_PImgOrigin | NOT RUN | - |  | - | 4 | - |
| H5_DtgNoWritePartial | NOT RUN | - |  | - | 12 | H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce, H5_Contig |
| H5_DirTgVerStablePartial | NOT RUN | - |  | - | 16 | H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_PImgOrigin, H5_DtgNoWritePartial, H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin and 2 more |
| H4_DirTgVerStep | NOT RUN | - |  | - | 21 | H5_DirTgVerStable, H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_DtvSetWrites, H5_DtgNoWrite, H5_Rank, H0_Link_Pc, H0_Fun_Pc and 6 more |
| H4_DirTgVer | NOT RUN | - |  | - | 22 | H0_Link_DirTgVer, H0_Fun_DirTgVer, H4_DirTgVerStep, H5_DirTgVerStable, H5_DtvSetWrites, H5_DtgNoWrite, H5_Rank, H0_Link_Pc and 7 more |
| H6_OwnReportStore | PROVED | verified | 11 | sNRB_H6_OwnReportStore | 5 | - |
| H6_ReadOwnReport | PROVED | verified | 4 | sNRB_H6_ReadOwnReport | 6 | - |
| H6_PeerReportStore | PROVED | verified | 14 | sNRB_H6_PeerReportStore | 5 | - |
| H6_ReadPeerReport | PROVED | verified | 6 | sNRB_H6_ReadPeerReport | 6 | - |
| H1_Sig_Report | PROVED | verified | 19 | sNRB_H1_Sig_Report | 10 | - |
| I3_FullPhases | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| I3_PartialPhases | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| I1_PcSingle | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| I1_StoresSingle | NOT RUN | - |  | - | 18 | H0_Link_DirTsSn, H0_Link_ImgTsSn, H0_Link_DirTgVer, H0_Link_ImgTgVer, H0_Link_DelAVer, H0_Link_DelBVer, H0_Link_Time, H0_Link_Image and 1 more |
| I2_NatStores | NOT RUN | - |  | - | 4 | - |
| I3_DtgIsFull | NOT RUN | - |  | - | 6 | I3_FullPhases, H0_Link_Pc |
| I3_PtgIsPartial | NOT RUN | - |  | - | 6 | I3_PartialPhases, H0_Link_Pc |

## uptane_2_1_0_split_ecu_targets_binding.spthy

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 23 | H5_CycleTD, H5_InstallResolved, H5_Pass2, H5_DirectorAuthorized, H5_ImageAuthorized, H1_KU_DelegKey, H2_ReadImgRoot, H0_Link_ImgRoot and 2 more |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 23 | H5_CycleTD, H5_InstallResolved, H5_Pass2, H5_DirectorAuthorized, H5_ImageAuthorized, H1_KU_DelegKey, H2_ReadImgRoot, H0_Link_ImgRoot and 2 more |
| Sec_NoRollback | NOT RUN | - |  | - | 45 | H0_UniqueHandle, H0_EcuOrigin, H4_DirRootVer, H0_CreatedOnce, H0_Fun_DirRoot, H4_ImgRootVer, H0_Link_ImgRoot, H0_Fun_ImgRoot and 32 more |
| Sec_NoImageRollback | NOT RUN | - |  | - | 10 | H0_UniqueHandle, H0_EcuOrigin, H4_RcOwn, H0_CreatedOnce, H0_Link_RcOwn, H0_Fun_RcOwn |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | - |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 8 | H5_AcceptTimeUnique, H5_ExpireChecked, H5_CycleTime, H5_CycleTD |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 26 | H0_UniqueHandle, H0_EcuOrigin, H2_ReadImgRoot, H0_Link_ImgRoot, H2_ImgRootStore, H2_ReadImgSnapshot, H0_Link_ImgTsSn, H2_ImgSnapshotStore and 6 more |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 13 | - |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 39 | H0_UniqueHandle, H0_EcuOrigin, H3_RootVersionUnique, H3_RepoUnique, H3_RootReleaseStrict, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin and 19 more |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | - |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 12 | H1_KU_EcuKey, H1_Sig_Report, H6_ReadOwnReport, H0_Link_OwnReport, H6_OwnReportStore, H6_ReadPeerReport, H0_Link_PeerReport, H6_PeerReportStore |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 22 | H5_CycleTD, H5_DistributeResolved, H5_DirectorAuthorized_Dist, H5_ImageAuthorized, H1_KU_DelegKey, H2_ReadImgRoot, H0_Link_ImgRoot, H2_ImgRootStore and 1 more |
| Sec_NoMixAndMatch_JointTargets | NOT RUN | - |  | - | 15 | H0_UniqueHandle, H0_EcuOrigin, H5_CycleIc, H5_UsedSnapshotUnique, H5_Rank, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc and 3 more |
| Sec_FastForwardRecovery_RootKeyOnly | NOT RUN | - |  | - | 39 | H0_UniqueHandle, H0_EcuOrigin, H3_RootVersionUnique, H3_RepoUnique, H3_RootReleaseStrict, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin and 19 more |
| Sec_DirectorTargetsVehicleBinding | PROVED | verified | 783 | sTB_Sec_DirectorTargetsVehicleBinding | 13 | - |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | PROVED | verified | 2 | sTB_Aux_TimeKeySecrecy | 0 |  |
| Aux_RepoKeySecrecy | PROVED | verified | 28 | sTB_Aux_RepoKeySecrecy | 1 | - |
| Aux_DelegKeySecrecy | PROVED | verified | 8 | sTB_Aux_DelegKeySecrecy | 2 | - |
| Aux_EcuKeySecrecy | PROVED | verified | 34 | sTB_Aux_EcuKeySecrecy | 3 | - |
| H0_EcuOrigin | NOT RUN | - |  | - | 4 | - |
| H0_CreatedOnce | NOT RUN | - |  | - | 4 | - |
| H0_UniqueHandle | NOT RUN | - |  | - | 5 | H0_EcuOrigin |
| H0_AuthorizedVin | PROVED | verified | 70 | sTB_H0_AuthorizedVin | 4 | - |
| H0_Link_Pc | NOT RUN | - |  | - | 4 | - |
| H0_Link_DirRoot | PROVED | verified | 1757 | sTB_H0_Link_DirRoot | 4 | - |
| H0_Link_ImgRoot | NOT RUN | - |  | - | 4 | - |
| H0_Link_DirTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Link_ImgTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Link_DirTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_ImgTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_DelAVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_DelBVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_RcOwn | NOT RUN | - |  | - | 4 | - |
| H0_Link_OwnReport | NOT RUN | - |  | - | 4 | - |
| H0_Link_PeerReport | NOT RUN | - |  | - | 4 | - |
| H0_Link_Time | NOT RUN | - |  | - | 4 | - |
| H0_Link_Image | NOT RUN | - |  | - | 4 | - |
| H0_Link_RcPeer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_Pc | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirRoot | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgRoot | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DelAVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DelBVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_RcOwn | NOT RUN | - |  | - | 4 | - |
| H1_KU_TimeKey | NOT RUN | - |  | - | 4 | - |
| H1_KU_RepoKey | PROVED | verified | 28 | sTB_H1_KU_RepoKey | 4 | - |
| H1_KU_DelegKey | NOT RUN | - |  | - | 4 | - |
| H1_KU_EcuKey | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Root | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Targets | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Snapshot | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Timestamp | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Time | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Manifest | NOT RUN | - |  | - | 4 | - |
| H3_RepoKeysPrev | PROVED | verified | 1180 | sTB_H3_RepoKeysPrev | 4 | - |
| H3_Fun_RepoKeys | NOT RUN | - |  | - | 4 | - |
| H3_RepoOrigin | NOT RUN | - |  | - | 5 | - |
| H3_RepoUnique | NOT RUN | - |  | - | 4 | - |
| H3_RepoKeysOrigin | PROVED | verified | 61 | sTB_H3_RepoKeysOrigin | 5 | - |
| H3_RootKeys | PROVED | verified | 6 | sTB_H3_RootKeys | 4 | - |
| H3_RepoVersion | NOT RUN | - |  | - | 8 | H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_RootReleaseStrict | NOT RUN | - |  | - | 9 | H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin, H3_RepoUnique |
| H3_KeyCreatedOnce | PROVED | verified | 111 | sTB_H3_KeyCreatedOnce | 4 | - |
| H3_TsKeyHistory | NOT RUN | - |  | - | 8 | H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_TsKeyCreated | NOT RUN | - |  | - | 5 | - |
| H3_TsKeyCreatedBefore | NOT RUN | - |  | - | 7 | H3_TsKeyCreated |
| H3_SnKeyHistory | NOT RUN | - |  | - | 8 | H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_SnKeyCreated | NOT RUN | - |  | - | 5 | - |
| H3_SnKeyCreatedBefore | NOT RUN | - |  | - | 7 | H3_SnKeyCreated |
| H3_RepoKeysInit | NOT RUN | - |  | - | 6 | H3_RepoOrigin |
| H3_RepoHandleUnique | NOT RUN | - |  | - | 8 | H3_RepoUnique, H3_RepoKeysInit, H3_RepoOrigin |
| H3_RootVersionUnique | NOT RUN | - |  | - | 13 | H3_RepoUnique, H3_RootReleaseStrict, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin, H3_RepoKeysInit, H3_RepoHandleUnique |
| H3_RootOrder | NOT RUN | - |  | - | 12 | H3_RepoVersion, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_RepoHandleUnique, H3_RepoKeysInit |
| H3_NoOldRootTsKey | NOT RUN | - |  | - | 17 | H3_TsKeyHistory, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_TsKeyCreatedBefore, H3_TsKeyCreated, H3_RepoHandleUnique, H3_RepoKeysInit and 2 more |
| H3_NoOldRootSnKey | NOT RUN | - |  | - | 17 | H3_SnKeyHistory, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_SnKeyCreatedBefore, H3_SnKeyCreated, H3_RepoHandleUnique, H3_RepoKeysInit and 2 more |
| H2_DirRootStore | PROVED | verified | 63 | sTB_H2_DirRootStore | 10 | - |
| H2_ReadDirRoot | PROVED | verified | 4 | sTB_H2_ReadDirRoot | 11 | - |
| H2_ImgRootStore | NOT RUN | - |  | - | 10 | H0_Link_ImgRoot |
| H2_ReadImgRoot | NOT RUN | - |  | - | 11 | H0_Link_ImgRoot, H2_ImgRootStore |
| H2_ImgSnapshotStore | NOT RUN | - |  | - | 13 | H0_Link_ImgTsSn, H2_ReadImgRoot, H0_Link_ImgRoot, H2_ImgRootStore |
| H2_ReadImgSnapshot | NOT RUN | - |  | - | 14 | H0_Link_ImgTsSn, H2_ImgSnapshotStore, H2_ReadImgRoot, H0_Link_ImgRoot, H2_ImgRootStore |
| H5_CycleOrigin | NOT RUN | - |  | - | 4 | - |
| H5_CycleStartOnce | NOT RUN | - |  | - | 4 | - |
| H5_AcceptTimeUnique | NOT RUN | - |  | - | 4 | - |
| H5_Rank | NOT RUN | - |  | - | 10 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_Contig | NOT RUN | - |  | - | 10 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_CycleTime | NOT RUN | - |  | - | 4 | - |
| H5_CycleTD | NOT RUN | - |  | - | 4 | - |
| H5_CycleIc | NOT RUN | - |  | - | 4 | - |
| H5_UsedSnapshotUnique | NOT RUN | - |  | - | 12 | H0_UniqueHandle, H0_EcuOrigin, H5_Rank, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_IcSnapshot | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| H5_Pass2 | NOT RUN | - |  | - | 4 | - |
| H5_ExpireChecked | NOT RUN | - |  | - | 6 | H5_CycleTime, H5_CycleTD |
| H5_InstallResolved | NOT RUN | - |  | - | 5 | H5_Pass2 |
| H5_DistributeResolved | NOT RUN | - |  | - | 4 | - |
| H5_DirectorAuthorized | NOT RUN | - |  | - | 12 | - |
| H5_DirectorAuthorized_Dist | NOT RUN | - |  | - | 12 | - |
| H5_ImageAuthorized | NOT RUN | - |  | - | 14 | H1_KU_DelegKey, H2_ReadImgRoot, H0_Link_ImgRoot, H2_ImgRootStore, H5_CycleIc |
| H4_RcOwn | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_RcOwn, H0_Fun_RcOwn |
| H4_DirRootVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Fun_DirRoot |
| H4_ImgRootVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgRoot, H0_Fun_ImgRoot |
| H4_ImgTgVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTgVer, H0_Fun_ImgTgVer |
| H4_DelAVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelAVer, H0_Fun_DelAVer |
| H4_DelBVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelBVer, H0_Fun_DelBVer |
| H4_DirTsSn | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTsSn, H0_Fun_DirTsSn |
| H4_ImgTsSn | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTsSn, H0_Fun_ImgTsSn |
| H5_DtvSetWrites | NOT RUN | - |  | - | 4 | - |
| H5_DtgNoWrite | NOT RUN | - |  | - | 12 | H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce, H5_Contig |
| H5_DirTgVerStable | NOT RUN | - |  | - | 17 | H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_CycleTD, H5_DtvSetWrites, H5_DtgNoWrite, H0_EcuOrigin, H0_CreatedOnce, H5_Rank and 5 more |
| H5_PImgOrigin | NOT RUN | - |  | - | 4 | - |
| H5_DtgNoWritePartial | NOT RUN | - |  | - | 12 | H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce, H5_Contig |
| H5_DirTgVerStablePartial | NOT RUN | - |  | - | 16 | H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_PImgOrigin, H5_DtgNoWritePartial, H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc and 4 more |
| H4_DirTgVerStep | NOT RUN | - |  | - | 21 | H5_DirTgVerStable, H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_CycleTD, H5_DtvSetWrites, H5_DtgNoWrite, H0_EcuOrigin, H0_CreatedOnce and 9 more |
| H4_DirTgVer | NOT RUN | - |  | - | 22 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTgVer, H0_Fun_DirTgVer, H4_DirTgVerStep, H5_DirTgVerStable, H5_CycleTD, H5_DtvSetWrites and 10 more |
| H6_OwnReportStore | NOT RUN | - |  | - | 5 | H0_Link_OwnReport |
| H6_ReadOwnReport | NOT RUN | - |  | - | 6 | H0_Link_OwnReport, H6_OwnReportStore |
| H6_PeerReportStore | NOT RUN | - |  | - | 5 | H0_Link_PeerReport |
| H6_ReadPeerReport | NOT RUN | - |  | - | 6 | H0_Link_PeerReport, H6_PeerReportStore |
| H1_Sig_Report | NOT RUN | - |  | - | 10 | H6_ReadOwnReport, H0_Link_OwnReport, H6_OwnReportStore, H6_ReadPeerReport, H0_Link_PeerReport, H6_PeerReportStore |
| I3_FullPhases | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| I3_PartialPhases | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| I1_PcSingle | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| I1_StoresSingle | NOT RUN | - |  | - | 18 | H0_Link_ImgRoot, H0_Link_DirTsSn, H0_Link_ImgTsSn, H0_Link_DirTgVer, H0_Link_ImgTgVer, H0_Link_DelAVer, H0_Link_DelBVer, H0_Link_RcOwn and 5 more |
| I2_NatStores | NOT RUN | - |  | - | 4 | - |
| I3_DtgIsFull | NOT RUN | - |  | - | 6 | I3_FullPhases, H0_Link_Pc |
| I3_PtgIsPartial | NOT RUN | - |  | - | 6 | I3_PartialPhases, H0_Link_Pc |

## uptane_2_1_0_fidelity_fixed.spthy

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 23 | H0_AuthorizedVin, H5_CycleTD, H5_InstallResolved, H5_Pass2, H5_DirectorAuthorized, H5_ImageAuthorized, H1_KU_DelegKey |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 23 | H0_AuthorizedVin, H5_CycleTD, H5_InstallResolved, H5_Pass2, H5_DirectorAuthorized, H5_ImageAuthorized, H1_KU_DelegKey |
| Sec_NoRollback | NOT RUN | - |  | - | 45 | H4_ImgTgVer, H0_Fun_ImgTgVer, H4_DelAVer, H0_Fun_DelAVer, H4_DelBVer, H0_Fun_DelBVer, H4_DirTsSn, H0_Fun_DirTsSn and 13 more |
| Sec_NoImageRollback | NOT RUN | - |  | - | 10 | H4_RcOwn, H0_Fun_RcOwn |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | - |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 8 | H5_AcceptTimeUnique, H5_ExpireChecked, H5_CycleTime, H5_CycleTD |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 26 | H2_ReadImgSnapshot, H2_ImgSnapshotStore |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 13 | H0_AuthorizedVin |
| Sec_FastForwardRecovery | PROVED | verified | 104 | f_Sec_FastForwardRecovery | 39 | - |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | - |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 12 | H1_KU_EcuKey, H1_Sig_Report, H6_ReadOwnReport, H6_OwnReportStore, H6_ReadPeerReport, H6_PeerReportStore |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 22 | H0_AuthorizedVin, H5_CycleTD, H5_DistributeResolved, H5_DirectorAuthorized_Dist, H5_ImageAuthorized, H1_KU_DelegKey |
| Sec_DirectorTargetsVehicleBinding | PROVED | verified | 325 | f_Sec_DirectorTargetsVehicleBinding | 12 | - |
| Sec_DirectorEmptyTargetsVehicleBinding | PROVED | verified | 377 | f_Sec_DirectorEmptyTargetsVehicleBinding | 12 | - |
| Sec_NoMixAndMatch_JointTargets | PROVED | verified | 14 | f_Sec_NoMixAndMatch_JointTargets | 15 | - |
| Obs_NoFreeze_WallClock | NOT RUN | - |  | - | 4 | - |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | PROVED | verified | 2 | f_Aux_TimeKeySecrecy | 0 |  |
| Aux_RepoKeySecrecy | PROVED | verified | 28 | f_Aux_RepoKeySecrecy | 1 | - |
| Aux_DelegKeySecrecy | PROVED | verified | 8 | f_Aux_DelegKeySecrecy | 2 | - |
| Aux_EcuKeySecrecy | PROVED | verified | 34 | f_Aux_EcuKeySecrecy | 3 | - |
| H0_EcuOrigin | PROVED | verified | 359 | f_H0_EcuOrigin | 4 | - |
| H0_CreatedOnce | PROVED | verified | 39 | f_H0_CreatedOnce | 4 | - |
| H0_UniqueHandle | PROVED | verified | 14 | f_H0_UniqueHandle | 5 | - |
| H0_AuthorizedVin | NOT RUN | - |  | - | 4 | - |
| H0_Link_Pc | PROVED | verified | 19435 | f_H0_Link_Pc | 4 | - |
| H0_Link_DirRoot | PROVED | verified | 2000 | f_H0_Link_DirRoot | 4 | - |
| H0_Link_ImgRoot | PROVED | verified | 737 | f_H0_Link_ImgRoot | 4 | - |
| H0_Link_DirTsSn | PROVED | verified | 220 | f_H0_Link_DirTsSn | 4 | - |
| H0_Link_ImgTsSn | PROVED | verified | 250 | f_H0_Link_ImgTsSn | 4 | - |
| H0_Link_DirTgVer | PROVED | verified | 1793 | f_H0_Link_DirTgVer | 4 | - |
| H0_Link_ImgTgVer | PROVED | verified | 16 | f_H0_Link_ImgTgVer | 4 | - |
| H0_Link_DelAVer | PROVED | verified | 1319 | f_H0_Link_DelAVer | 4 | - |
| H0_Link_DelBVer | PROVED | verified | 1319 | f_H0_Link_DelBVer | 4 | - |
| H0_Link_RcOwn | PROVED | verified | 554 | f_H0_Link_RcOwn | 4 | - |
| H0_Link_OwnReport | PROVED | verified | 52 | f_H0_Link_OwnReport | 4 | - |
| H0_Link_PeerReport | PROVED | verified | 52 | f_H0_Link_PeerReport | 4 | - |
| H0_Link_Time | PROVED | verified | 294 | f_H0_Link_Time | 4 | - |
| H0_Link_Image | PROVED | verified | 891 | f_H0_Link_Image | 4 | - |
| H0_Link_RcPeer | PROVED | verified | 143 | f_H0_Link_RcPeer | 4 | - |
| H0_Fun_Pc | PROVED | verified | 802 | f_H0_Fun_Pc | 4 | - |
| H0_Fun_DirRoot | PROVED | verified | 164 | f_H0_Fun_DirRoot | 4 | - |
| H0_Fun_ImgRoot | PROVED | verified | 128 | f_H0_Fun_ImgRoot | 4 | - |
| H0_Fun_DirTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DelAVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DelBVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_RcOwn | NOT RUN | - |  | - | 4 | - |
| H1_KU_TimeKey | NOT RUN | - |  | - | 4 | - |
| H1_KU_RepoKey | PROVED | verified | 28 | f_H1_KU_RepoKey | 4 | - |
| H1_KU_DelegKey | NOT RUN | - |  | - | 4 | - |
| H1_KU_EcuKey | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Root | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Targets | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Snapshot | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Timestamp | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Time | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Manifest | NOT RUN | - |  | - | 4 | - |
| H3_RepoKeysPrev | PROVED | verified | 1180 | f_H3_RepoKeysPrev | 4 | - |
| H3_Fun_RepoKeys | PROVED | verified | 152 | f_H3_Fun_RepoKeys | 4 | - |
| H3_RepoOrigin | PROVED | verified | 97 | f_H3_RepoOrigin | 5 | - |
| H3_RepoUnique | PROVED | verified | 12 | f_H3_RepoUnique | 4 | - |
| H3_RepoKeysOrigin | PROVED | verified | 61 | f_H3_RepoKeysOrigin | 5 | - |
| H3_RootKeys | PROVED | verified | 6 | f_H3_RootKeys | 4 | - |
| H3_RepoVersion | PROVED | verified | 74 | f_H3_RepoVersion | 8 | - |
| H3_RootReleaseStrict | PROVED | verified | 6 | f_H3_RootReleaseStrict | 9 | - |
| H3_KeyCreatedOnce | PROVED | verified | 111 | f_H3_KeyCreatedOnce | 4 | - |
| H3_TsKeyHistory | PROVED | verified | 67 | f_H3_TsKeyHistory | 8 | - |
| H3_TsKeyCreated | PROVED | verified | 19 | f_H3_TsKeyCreated | 5 | - |
| H3_TsKeyCreatedBefore | PROVED | verified | 4 | f_H3_TsKeyCreatedBefore | 7 | - |
| H3_SnKeyHistory | PROVED | verified | 67 | f_H3_SnKeyHistory | 8 | - |
| H3_SnKeyCreated | PROVED | verified | 19 | f_H3_SnKeyCreated | 5 | - |
| H3_SnKeyCreatedBefore | PROVED | verified | 4 | f_H3_SnKeyCreatedBefore | 7 | - |
| H3_RepoKeysInit | PROVED | verified | 14 | f_H3_RepoKeysInit | 6 | - |
| H3_RepoHandleUnique | PROVED | verified | 24 | f_H3_RepoHandleUnique | 8 | - |
| H3_RootVersionUnique | PROVED | verified | 62 | f_H3_RootVersionUnique | 13 | - |
| H3_RootOrder | PROVED | verified | 30 | f_H3_RootOrder | 12 | - |
| H3_NoOldRootTsKey | PROVED | verified | 6 | f_H3_NoOldRootTsKey | 17 | - |
| H3_NoOldRootSnKey | PROVED | verified | 6 | f_H3_NoOldRootSnKey | 17 | - |
| H2_DirRootStore | PROVED | verified | 63 | f_H2_DirRootStore | 10 | - |
| H2_ReadDirRoot | PROVED | verified | 4 | f_H2_ReadDirRoot | 11 | - |
| H2_ImgRootStore | PROVED | verified | 73 | f_H2_ImgRootStore | 10 | - |
| H2_ReadImgRoot | PROVED | verified | 4 | f_H2_ReadImgRoot | 11 | - |
| H2_ImgSnapshotStore | NOT RUN | - |  | - | 13 | - |
| H2_ReadImgSnapshot | NOT RUN | - |  | - | 14 | H2_ImgSnapshotStore |
| H5_CycleOrigin | PROVED | verified | 326 | f_H5_CycleOrigin | 4 | - |
| H5_CycleStartOnce | PROVED | verified | 12 | f_H5_CycleStartOnce | 4 | - |
| H5_AcceptTimeUnique | NOT RUN | - |  | - | 4 | - |
| H5_Rank | PROVED | verified | 1608 | f_H5_Rank | 10 | - |
| H5_Contig | NOT RUN | - |  | - | 10 | - |
| H5_CycleTime | NOT RUN | - |  | - | 4 | - |
| H5_CycleTD | NOT RUN | - |  | - | 4 | - |
| H5_CycleIc | PROVED | verified | 142 | f_H5_CycleIc | 4 | - |
| H5_UsedSnapshotUnique | PROVED | verified | 48 | f_H5_UsedSnapshotUnique | 12 | - |
| H5_IcSnapshot | PROVED | verified | 5 | f_H5_IcSnapshot | 5 | - |
| H5_Pass2 | NOT RUN | - |  | - | 4 | - |
| H5_ExpireChecked | NOT RUN | - |  | - | 6 | H5_CycleTime, H5_CycleTD |
| H5_InstallResolved | NOT RUN | - |  | - | 5 | H5_Pass2 |
| H5_DistributeResolved | NOT RUN | - |  | - | 4 | - |
| H5_DirectorAuthorized | NOT RUN | - |  | - | 12 | - |
| H5_DirectorAuthorized_Dist | NOT RUN | - |  | - | 12 | - |
| H5_ImageAuthorized | NOT RUN | - |  | - | 14 | H1_KU_DelegKey |
| H4_RcOwn | NOT RUN | - |  | - | 8 | H0_Fun_RcOwn |
| H4_DirRootVer | PROVED | verified | 97 | f_H4_DirRootVer | 8 | - |
| H4_ImgRootVer | PROVED | verified | 70 | f_H4_ImgRootVer | 8 | - |
| H4_ImgTgVer | NOT RUN | - |  | - | 8 | H0_Fun_ImgTgVer |
| H4_DelAVer | NOT RUN | - |  | - | 8 | H0_Fun_DelAVer |
| H4_DelBVer | NOT RUN | - |  | - | 8 | H0_Fun_DelBVer |
| H4_DirTsSn | NOT RUN | - |  | - | 8 | H0_Fun_DirTsSn |
| H4_ImgTsSn | NOT RUN | - |  | - | 8 | H0_Fun_ImgTsSn |
| H5_DtvSetWrites | NOT RUN | - |  | - | 4 | - |
| H5_DtgNoWrite | NOT RUN | - |  | - | 12 | H5_Contig |
| H5_DirTgVerStable | NOT RUN | - |  | - | 17 | H0_Fun_DirTgVer, H5_CycleTD, H5_DtvSetWrites, H5_DtgNoWrite, H5_Contig |
| H5_PImgOrigin | NOT RUN | - |  | - | 4 | - |
| H5_DtgNoWritePartial | NOT RUN | - |  | - | 12 | H5_Contig |
| H5_DirTgVerStablePartial | NOT RUN | - |  | - | 16 | H0_Fun_DirTgVer, H5_PImgOrigin, H5_DtgNoWritePartial, H5_Contig |
| H4_DirTgVerStep | NOT RUN | - |  | - | 21 | H5_DirTgVerStable, H0_Fun_DirTgVer, H5_CycleTD, H5_DtvSetWrites, H5_DtgNoWrite, H5_Contig, H5_DirTgVerStablePartial, H5_PImgOrigin and 1 more |
| H4_DirTgVer | NOT RUN | - |  | - | 22 | H0_Fun_DirTgVer, H4_DirTgVerStep, H5_DirTgVerStable, H5_CycleTD, H5_DtvSetWrites, H5_DtgNoWrite, H5_Contig, H5_DirTgVerStablePartial and 2 more |
| H6_OwnReportStore | NOT RUN | - |  | - | 5 | - |
| H6_ReadOwnReport | NOT RUN | - |  | - | 6 | H6_OwnReportStore |
| H6_PeerReportStore | NOT RUN | - |  | - | 5 | - |
| H6_ReadPeerReport | NOT RUN | - |  | - | 6 | H6_PeerReportStore |
| H1_Sig_Report | NOT RUN | - |  | - | 10 | H6_ReadOwnReport, H6_OwnReportStore, H6_ReadPeerReport, H6_PeerReportStore |
| I3_FullPhases | PROVED | verified | 136 | f_I3_FullPhases | 5 | - |
| I3_PartialPhases | PROVED | verified | 16 | f_I3_PartialPhases | 5 | - |
| F4_ClockOrigin | NOT RUN | - |  | - | 4 | - |
| F4_ClockUnique | NOT RUN | - |  | - | 4 | - |
| F4_Fun_Clock | NOT RUN | - |  | - | 4 | - |
| F4_ClockMonotonic | NOT RUN | - |  | - | 7 | F4_ClockOrigin, F4_ClockUnique, F4_Fun_Clock |
| I1_PcSingle | PROVED | verified | 4 | f_I1_PcSingle | 5 | - |
| I1_StoresSingle | PROVED | verified | 45 | f_I1_StoresSingle | 18 | - |
| I2_NatStores | PROVED | verified | 128 | f_I2_NatStores | 4 | - |
| I3_DtgIsFull | PROVED | verified | 16 | f_I3_DtgIsFull | 6 | - |
| I3_PtgIsPartial | PROVED | verified | 5 | f_I3_PtgIsPartial | 6 | - |

## uptane_2_1_0_fidelity_fixed.spthy  with -D FRESH_TIME_ATTESTATION

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 23 | H0_AuthorizedVin, H5_InstallResolved, H5_Pass2, H5_DirectorAuthorized, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys and 10 more |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 23 | H0_AuthorizedVin, H5_InstallResolved, H5_Pass2, H5_DirectorAuthorized, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys and 10 more |
| Sec_NoRollback | NOT RUN | - |  | - | 45 | H0_UniqueHandle, H0_EcuOrigin, H4_DirRootVer, H0_CreatedOnce, H0_Link_DirRoot, H0_Fun_DirRoot, H4_ImgRootVer, H0_Link_ImgRoot and 32 more |
| Sec_NoImageRollback | NOT RUN | - |  | - | 10 | H0_UniqueHandle, H0_EcuOrigin, H4_RcOwn, H0_CreatedOnce, H0_Link_RcOwn, H0_Fun_RcOwn |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | - |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 8 | - |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 26 | H0_UniqueHandle, H0_EcuOrigin, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot and 14 more |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 13 | H0_AuthorizedVin, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot, H0_Link_DirRoot and 1 more |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 39 | H0_UniqueHandle, H0_EcuOrigin, H3_RootVersionUnique, H3_RepoUnique, H3_RootKeys, H3_RootReleaseStrict, H3_RepoKeysPrev, H3_Fun_RepoKeys and 27 more |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | - |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 12 | H1_KU_EcuKey, H1_Sig_Report, H6_ReadOwnReport, H0_Link_OwnReport, H6_OwnReportStore, H6_ReadPeerReport, H0_Link_PeerReport, H6_PeerReportStore |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 22 | H0_AuthorizedVin, H5_DistributeResolved, H5_DirectorAuthorized_Dist, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce and 9 more |
| Sec_DirectorTargetsVehicleBinding | NOT RUN | - |  | - | 12 | H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot, H0_Link_DirRoot, H2_DirRootStore |
| Sec_DirectorEmptyTargetsVehicleBinding | NOT RUN | - |  | - | 12 | H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot, H0_Link_DirRoot, H2_DirRootStore |
| Sec_NoMixAndMatch_JointTargets | NOT RUN | - |  | - | 15 | H0_UniqueHandle, H0_EcuOrigin, H5_CycleIc, H5_UsedSnapshotUnique, H5_Rank, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc and 3 more |
| Sec_NoFreeze_WallClock | PROVED | verified | 35 | fF_Sec_NoFreeze_WallClock | 15 | - |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | PROVED | verified | 2 | fF_Aux_TimeKeySecrecy | 0 |  |
| Aux_RepoKeySecrecy | PROVED | verified | 28 | fF_Aux_RepoKeySecrecy | 1 | - |
| Aux_DelegKeySecrecy | PROVED | verified | 8 | fF_Aux_DelegKeySecrecy | 2 | - |
| Aux_EcuKeySecrecy | PROVED | verified | 34 | fF_Aux_EcuKeySecrecy | 3 | - |
| H0_EcuOrigin | NOT RUN | - |  | - | 4 | - |
| H0_CreatedOnce | NOT RUN | - |  | - | 4 | - |
| H0_UniqueHandle | NOT RUN | - |  | - | 5 | H0_EcuOrigin |
| H0_AuthorizedVin | NOT RUN | - |  | - | 4 | - |
| H0_Link_Pc | NOT RUN | - |  | - | 4 | - |
| H0_Link_DirRoot | NOT RUN | - |  | - | 4 | - |
| H0_Link_ImgRoot | NOT RUN | - |  | - | 4 | - |
| H0_Link_DirTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Link_ImgTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Link_DirTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_ImgTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_DelAVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_DelBVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_RcOwn | NOT RUN | - |  | - | 4 | - |
| H0_Link_OwnReport | NOT RUN | - |  | - | 4 | - |
| H0_Link_PeerReport | NOT RUN | - |  | - | 4 | - |
| H0_Link_Time | NOT RUN | - |  | - | 4 | - |
| H0_Link_Image | NOT RUN | - |  | - | 4 | - |
| H0_Link_RcPeer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_Pc | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirRoot | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgRoot | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DelAVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DelBVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_RcOwn | NOT RUN | - |  | - | 4 | - |
| H1_KU_TimeKey | PROVED | verified | 2 | fF_H1_KU_TimeKey | 4 | - |
| H1_KU_RepoKey | NOT RUN | - |  | - | 4 | - |
| H1_KU_DelegKey | NOT RUN | - |  | - | 4 | - |
| H1_KU_EcuKey | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Root | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Targets | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Snapshot | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Timestamp | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Time | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Manifest | NOT RUN | - |  | - | 4 | - |
| H3_RepoKeysPrev | NOT RUN | - |  | - | 4 | - |
| H3_Fun_RepoKeys | NOT RUN | - |  | - | 4 | - |
| H3_RepoOrigin | NOT RUN | - |  | - | 5 | H3_RepoKeysPrev |
| H3_RepoUnique | NOT RUN | - |  | - | 4 | - |
| H3_RepoKeysOrigin | NOT RUN | - |  | - | 5 | H3_RepoKeysPrev |
| H3_RootKeys | NOT RUN | - |  | - | 4 | - |
| H3_RepoVersion | NOT RUN | - |  | - | 8 | H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_RootReleaseStrict | NOT RUN | - |  | - | 9 | H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin, H3_RepoUnique |
| H3_KeyCreatedOnce | NOT RUN | - |  | - | 4 | - |
| H3_TsKeyHistory | NOT RUN | - |  | - | 8 | H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_TsKeyCreated | NOT RUN | - |  | - | 5 | H3_RepoKeysPrev |
| H3_TsKeyCreatedBefore | NOT RUN | - |  | - | 7 | H3_KeyCreatedOnce, H3_TsKeyCreated, H3_RepoKeysPrev |
| H3_SnKeyHistory | NOT RUN | - |  | - | 8 | H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_SnKeyCreated | NOT RUN | - |  | - | 5 | H3_RepoKeysPrev |
| H3_SnKeyCreatedBefore | NOT RUN | - |  | - | 7 | H3_KeyCreatedOnce, H3_SnKeyCreated, H3_RepoKeysPrev |
| H3_RepoKeysInit | NOT RUN | - |  | - | 6 | H3_RepoOrigin, H3_RepoKeysPrev |
| H3_RepoHandleUnique | NOT RUN | - |  | - | 8 | H3_RepoUnique, H3_RepoKeysInit, H3_RepoOrigin, H3_RepoKeysPrev |
| H3_RootVersionUnique | NOT RUN | - |  | - | 13 | H3_RepoUnique, H3_RootKeys, H3_RootReleaseStrict, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin, H3_RepoKeysInit and 1 more |
| H3_RootOrder | NOT RUN | - |  | - | 12 | H3_RootKeys, H3_RepoVersion, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_RepoHandleUnique, H3_RepoKeysInit |
| H3_NoOldRootTsKey | NOT RUN | - |  | - | 17 | H3_RootKeys, H3_TsKeyHistory, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_TsKeyCreatedBefore, H3_KeyCreatedOnce and 5 more |
| H3_NoOldRootSnKey | NOT RUN | - |  | - | 17 | H3_RootKeys, H3_SnKeyHistory, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_SnKeyCreatedBefore, H3_KeyCreatedOnce and 5 more |
| H2_DirRootStore | NOT RUN | - |  | - | 10 | H0_Link_DirRoot, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce |
| H2_ReadDirRoot | NOT RUN | - |  | - | 11 | H0_Link_DirRoot, H2_DirRootStore, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce |
| H2_ImgRootStore | NOT RUN | - |  | - | 10 | H0_Link_ImgRoot, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce |
| H2_ReadImgRoot | NOT RUN | - |  | - | 11 | H0_Link_ImgRoot, H2_ImgRootStore, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce |
| H2_ImgSnapshotStore | NOT RUN | - |  | - | 13 | H0_Link_ImgTsSn, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadImgRoot, H0_Link_ImgRoot and 1 more |
| H2_ReadImgSnapshot | NOT RUN | - |  | - | 14 | H0_Link_ImgTsSn, H2_ImgSnapshotStore, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadImgRoot and 2 more |
| H5_CycleOrigin | NOT RUN | - |  | - | 4 | - |
| H5_CycleStartOnce | NOT RUN | - |  | - | 4 | - |
| H5_AcceptTimeUnique | PROVED | verified | 64 | fF_H5_AcceptTimeUnique | 4 | - |
| H5_Rank | NOT RUN | - |  | - | 10 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_Contig | NOT RUN | - |  | - | 10 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_CycleTime | PROVED | verified | 47 | fF_H5_CycleTime | 4 | - |
| H5_CycleTD | PROVED | verified | 178 | fF_H5_CycleTD | 4 | - |
| H5_CycleIc | NOT RUN | - |  | - | 4 | - |
| H5_UsedSnapshotUnique | NOT RUN | - |  | - | 12 | H0_UniqueHandle, H0_EcuOrigin, H5_Rank, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_IcSnapshot | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| H5_Pass2 | NOT RUN | - |  | - | 4 | - |
| H5_ExpireChecked | PROVED | verified | 129 | fF_H5_ExpireChecked | 6 | - |
| H5_InstallResolved | NOT RUN | - |  | - | 5 | H5_Pass2 |
| H5_DistributeResolved | NOT RUN | - |  | - | 4 | - |
| H5_DirectorAuthorized | NOT RUN | - |  | - | 12 | H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot, H0_Link_DirRoot, H2_DirRootStore |
| H5_DirectorAuthorized_Dist | NOT RUN | - |  | - | 12 | H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot, H0_Link_DirRoot, H2_DirRootStore |
| H5_ImageAuthorized | NOT RUN | - |  | - | 14 | H1_KU_RepoKey, H1_KU_DelegKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadImgRoot, H0_Link_ImgRoot and 2 more |
| H4_RcOwn | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_RcOwn, H0_Fun_RcOwn |
| H4_DirRootVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirRoot, H0_Fun_DirRoot |
| H4_ImgRootVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgRoot, H0_Fun_ImgRoot |
| H4_ImgTgVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTgVer, H0_Fun_ImgTgVer |
| H4_DelAVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelAVer, H0_Fun_DelAVer |
| H4_DelBVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelBVer, H0_Fun_DelBVer |
| H4_DirTsSn | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTsSn, H0_Fun_DirTsSn |
| H4_ImgTsSn | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTsSn, H0_Fun_ImgTsSn |
| H5_DtvSetWrites | NOT RUN | - |  | - | 4 | - |
| H5_DtgNoWrite | NOT RUN | - |  | - | 12 | H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce, H5_Contig |
| H5_DirTgVerStable | NOT RUN | - |  | - | 17 | H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_DtvSetWrites, H5_DtgNoWrite, H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc and 4 more |
| H5_PImgOrigin | NOT RUN | - |  | - | 4 | - |
| H5_DtgNoWritePartial | NOT RUN | - |  | - | 12 | H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce, H5_Contig |
| H5_DirTgVerStablePartial | NOT RUN | - |  | - | 16 | H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_PImgOrigin, H5_DtgNoWritePartial, H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc and 4 more |
| H4_DirTgVerStep | NOT RUN | - |  | - | 21 | H5_DirTgVerStable, H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_DtvSetWrites, H5_DtgNoWrite, H0_EcuOrigin, H0_CreatedOnce, H5_Rank and 8 more |
| H4_DirTgVer | NOT RUN | - |  | - | 22 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTgVer, H0_Fun_DirTgVer, H4_DirTgVerStep, H5_DirTgVerStable, H5_DtvSetWrites, H5_DtgNoWrite and 9 more |
| H6_OwnReportStore | NOT RUN | - |  | - | 5 | H0_Link_OwnReport |
| H6_ReadOwnReport | NOT RUN | - |  | - | 6 | H0_Link_OwnReport, H6_OwnReportStore |
| H6_PeerReportStore | NOT RUN | - |  | - | 5 | H0_Link_PeerReport |
| H6_ReadPeerReport | NOT RUN | - |  | - | 6 | H0_Link_PeerReport, H6_PeerReportStore |
| H1_Sig_Report | NOT RUN | - |  | - | 10 | H6_ReadOwnReport, H0_Link_OwnReport, H6_OwnReportStore, H6_ReadPeerReport, H0_Link_PeerReport, H6_PeerReportStore |
| I3_FullPhases | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| I3_PartialPhases | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| F4_ClockOrigin | PROVED | verified | 13 | fF_F4_ClockOrigin | 4 | - |
| F4_ClockUnique | PROVED | verified | 2 | fF_F4_ClockUnique | 4 | - |
| F4_Fun_Clock | PROVED | verified | 8 | fF_F4_Fun_Clock | 4 | - |
| F4_ClockMonotonic | PROVED | verified | 86 | fF_F4_ClockMonotonic | 7 | - |
| I1_PcSingle | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| I1_StoresSingle | NOT RUN | - |  | - | 18 | H0_Link_DirRoot, H0_Link_ImgRoot, H0_Link_DirTsSn, H0_Link_ImgTsSn, H0_Link_DirTgVer, H0_Link_ImgTgVer, H0_Link_DelAVer, H0_Link_DelBVer and 6 more |
| I2_NatStores | NOT RUN | - |  | - | 4 | - |
| I3_DtgIsFull | NOT RUN | - |  | - | 6 | I3_FullPhases, H0_Link_Pc |
| I3_PtgIsPartial | NOT RUN | - |  | - | 6 | I3_PartialPhases, H0_Link_Pc |
| F4_TokenFresh | PROVED | verified | 6 | fF_F4_TokenFresh | 4 | - |
| F4_AcceptedTimeAttested | PROVED | verified | 28 | fF_F4_AcceptedTimeAttested | 6 | - |

## uptane_2_1_0_fidelity_fixed.spthy  with -D SEPARATE_SUPPLIER_COMPROMISE

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 23 | - |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 23 | - |
| Sec_NoRollback | NOT RUN | - |  | - | 45 | H0_UniqueHandle, H0_EcuOrigin, H4_DirRootVer, H0_CreatedOnce, H0_Fun_DirRoot, H4_ImgRootVer, H0_Fun_ImgRoot, H4_ImgTgVer and 30 more |
| Sec_NoImageRollback | NOT RUN | - |  | - | 10 | H0_UniqueHandle, H0_EcuOrigin, H4_RcOwn, H0_CreatedOnce, H0_Link_RcOwn, H0_Fun_RcOwn |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | - |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 8 | H5_AcceptTimeUnique, H5_ExpireChecked, H5_CycleTime |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 26 | H0_UniqueHandle, H0_EcuOrigin, H2_ReadImgSnapshot, H0_Link_ImgTsSn, H2_ImgSnapshotStore, H5_Rank, H0_CreatedOnce, H0_Link_Pc and 3 more |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | - |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 13 | - |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 39 | H0_UniqueHandle, H0_EcuOrigin, H3_RootVersionUnique, H3_RepoUnique, H3_RootReleaseStrict, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin and 16 more |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | - |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 12 | H1_KU_EcuKey, H1_Sig_Report, H6_ReadOwnReport, H0_Link_OwnReport, H6_OwnReportStore, H6_ReadPeerReport, H0_Link_PeerReport, H6_PeerReportStore |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 22 | H5_DistributeResolved, H5_DirectorAuthorized_Dist |
| Sec_DirectorTargetsVehicleBinding | NOT RUN | - |  | - | 12 | - |
| Sec_DirectorEmptyTargetsVehicleBinding | NOT RUN | - |  | - | 12 | - |
| Sec_NoMixAndMatch_JointTargets | NOT RUN | - |  | - | 15 | H0_UniqueHandle, H0_EcuOrigin, H5_UsedSnapshotUnique, H5_Rank, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin and 2 more |
| Obs_NoFreeze_WallClock | NOT RUN | - |  | - | 4 | - |
| Sec_CompromiseResilience_TopLevelOrDisjointSupplier | PROVED | verified | 35 | fS_Sec_CompromiseResilience_TopLevelOrDisjointSupplier | 23 | - |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | PROVED | verified | 2 | fS_Aux_TimeKeySecrecy | 0 |  |
| Aux_RepoKeySecrecy | PROVED | verified | 28 | fS_Aux_RepoKeySecrecy | 1 | - |
| Aux_DelegKeySecrecy | PROVED | verified | 8 | fS_Aux_DelegKeySecrecy | 2 | - |
| Aux_EcuKeySecrecy | PROVED | verified | 34 | fS_Aux_EcuKeySecrecy | 3 | - |
| H0_EcuOrigin | NOT RUN | - |  | - | 4 | - |
| H0_CreatedOnce | NOT RUN | - |  | - | 4 | - |
| H0_UniqueHandle | NOT RUN | - |  | - | 5 | H0_EcuOrigin |
| H0_AuthorizedVin | PROVED | verified | 70 | fS_H0_AuthorizedVin | 4 | - |
| H0_Link_Pc | NOT RUN | - |  | - | 4 | - |
| H0_Link_DirRoot | PROVED | verified | 2000 | fS_H0_Link_DirRoot | 4 | - |
| H0_Link_ImgRoot | PROVED | verified | 737 | fS_H0_Link_ImgRoot | 4 | - |
| H0_Link_DirTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Link_ImgTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Link_DirTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_ImgTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_DelAVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_DelBVer | NOT RUN | - |  | - | 4 | - |
| H0_Link_RcOwn | NOT RUN | - |  | - | 4 | - |
| H0_Link_OwnReport | NOT RUN | - |  | - | 4 | - |
| H0_Link_PeerReport | NOT RUN | - |  | - | 4 | - |
| H0_Link_Time | NOT RUN | - |  | - | 4 | - |
| H0_Link_Image | NOT RUN | - |  | - | 4 | - |
| H0_Link_RcPeer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_Pc | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirRoot | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgRoot | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgTsSn | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DirTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_ImgTgVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DelAVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_DelBVer | NOT RUN | - |  | - | 4 | - |
| H0_Fun_RcOwn | NOT RUN | - |  | - | 4 | - |
| H1_KU_TimeKey | NOT RUN | - |  | - | 4 | - |
| H1_KU_RepoKey | PROVED | verified | 28 | fS_H1_KU_RepoKey | 4 | - |
| H1_KU_DelegKey | PROVED | verified | 8 | fS_H1_KU_DelegKey | 4 | - |
| H1_KU_EcuKey | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Root | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Targets | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Snapshot | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Timestamp | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Time | NOT RUN | - |  | - | 4 | - |
| H1_Sig_Manifest | NOT RUN | - |  | - | 4 | - |
| H3_RepoKeysPrev | PROVED | verified | 1180 | fS_H3_RepoKeysPrev | 4 | - |
| H3_Fun_RepoKeys | NOT RUN | - |  | - | 4 | - |
| H3_RepoOrigin | NOT RUN | - |  | - | 5 | - |
| H3_RepoUnique | NOT RUN | - |  | - | 4 | - |
| H3_RepoKeysOrigin | PROVED | verified | 61 | fS_H3_RepoKeysOrigin | 5 | - |
| H3_RootKeys | PROVED | verified | 6 | fS_H3_RootKeys | 4 | - |
| H3_RepoVersion | NOT RUN | - |  | - | 8 | H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_RootReleaseStrict | NOT RUN | - |  | - | 9 | H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin, H3_RepoUnique |
| H3_KeyCreatedOnce | PROVED | verified | 111 | fS_H3_KeyCreatedOnce | 4 | - |
| H3_TsKeyHistory | NOT RUN | - |  | - | 8 | H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_TsKeyCreated | NOT RUN | - |  | - | 5 | - |
| H3_TsKeyCreatedBefore | NOT RUN | - |  | - | 7 | H3_TsKeyCreated |
| H3_SnKeyHistory | NOT RUN | - |  | - | 8 | H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_SnKeyCreated | NOT RUN | - |  | - | 5 | - |
| H3_SnKeyCreatedBefore | NOT RUN | - |  | - | 7 | H3_SnKeyCreated |
| H3_RepoKeysInit | NOT RUN | - |  | - | 6 | H3_RepoOrigin |
| H3_RepoHandleUnique | NOT RUN | - |  | - | 8 | H3_RepoUnique, H3_RepoKeysInit, H3_RepoOrigin |
| H3_RootVersionUnique | NOT RUN | - |  | - | 13 | H3_RepoUnique, H3_RootReleaseStrict, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin, H3_RepoKeysInit, H3_RepoHandleUnique |
| H3_RootOrder | NOT RUN | - |  | - | 12 | H3_RepoVersion, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_RepoHandleUnique, H3_RepoKeysInit |
| H3_NoOldRootTsKey | NOT RUN | - |  | - | 17 | H3_TsKeyHistory, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_TsKeyCreatedBefore, H3_TsKeyCreated, H3_RepoHandleUnique, H3_RepoKeysInit and 2 more |
| H3_NoOldRootSnKey | NOT RUN | - |  | - | 17 | H3_SnKeyHistory, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique, H3_SnKeyCreatedBefore, H3_SnKeyCreated, H3_RepoHandleUnique, H3_RepoKeysInit and 2 more |
| H2_DirRootStore | PROVED | verified | 63 | fS_H2_DirRootStore | 10 | - |
| H2_ReadDirRoot | PROVED | verified | 4 | fS_H2_ReadDirRoot | 11 | - |
| H2_ImgRootStore | PROVED | verified | 73 | fS_H2_ImgRootStore | 10 | - |
| H2_ReadImgRoot | PROVED | verified | 4 | fS_H2_ReadImgRoot | 11 | - |
| H2_ImgSnapshotStore | NOT RUN | - |  | - | 13 | H0_Link_ImgTsSn |
| H2_ReadImgSnapshot | NOT RUN | - |  | - | 14 | H0_Link_ImgTsSn, H2_ImgSnapshotStore |
| H5_CycleOrigin | NOT RUN | - |  | - | 4 | - |
| H5_CycleStartOnce | NOT RUN | - |  | - | 4 | - |
| H5_AcceptTimeUnique | NOT RUN | - |  | - | 4 | - |
| H5_Rank | NOT RUN | - |  | - | 10 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_Contig | NOT RUN | - |  | - | 10 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_CycleTime | NOT RUN | - |  | - | 4 | - |
| H5_CycleTD | PROVED | verified | 178 | fS_H5_CycleTD | 4 | - |
| H5_CycleIc | PROVED | verified | 142 | fS_H5_CycleIc | 4 | - |
| H5_UsedSnapshotUnique | NOT RUN | - |  | - | 12 | H0_UniqueHandle, H0_EcuOrigin, H5_Rank, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce |
| H5_IcSnapshot | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| H5_Pass2 | PROVED | verified | 108 | fS_H5_Pass2 | 4 | - |
| H5_ExpireChecked | NOT RUN | - |  | - | 6 | H5_CycleTime |
| H5_InstallResolved | PROVED | verified | 575 | fS_H5_InstallResolved | 5 | - |
| H5_DistributeResolved | NOT RUN | - |  | - | 4 | - |
| H5_DirectorAuthorized | PROVED | verified | 148 | fS_H5_DirectorAuthorized | 12 | - |
| H5_DirectorAuthorized_Dist | NOT RUN | - |  | - | 12 | - |
| H5_ImageAuthorized | PROVED | verified | 22763 | fS_H5_ImageAuthorized | 14 | - |
| H4_RcOwn | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_RcOwn, H0_Fun_RcOwn |
| H4_DirRootVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Fun_DirRoot |
| H4_ImgRootVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Fun_ImgRoot |
| H4_ImgTgVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTgVer, H0_Fun_ImgTgVer |
| H4_DelAVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelAVer, H0_Fun_DelAVer |
| H4_DelBVer | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelBVer, H0_Fun_DelBVer |
| H4_DirTsSn | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTsSn, H0_Fun_DirTsSn |
| H4_ImgTsSn | NOT RUN | - |  | - | 8 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTsSn, H0_Fun_ImgTsSn |
| H5_DtvSetWrites | NOT RUN | - |  | - | 4 | - |
| H5_DtgNoWrite | NOT RUN | - |  | - | 12 | H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce, H5_Contig |
| H5_DirTgVerStable | NOT RUN | - |  | - | 17 | H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_DtvSetWrites, H5_DtgNoWrite, H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc and 4 more |
| H5_PImgOrigin | NOT RUN | - |  | - | 4 | - |
| H5_DtgNoWritePartial | NOT RUN | - |  | - | 12 | H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce, H5_Contig |
| H5_DirTgVerStablePartial | NOT RUN | - |  | - | 16 | H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_PImgOrigin, H5_DtgNoWritePartial, H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc and 4 more |
| H4_DirTgVerStep | NOT RUN | - |  | - | 21 | H5_DirTgVerStable, H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_DtvSetWrites, H5_DtgNoWrite, H0_EcuOrigin, H0_CreatedOnce, H5_Rank and 8 more |
| H4_DirTgVer | NOT RUN | - |  | - | 22 | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTgVer, H0_Fun_DirTgVer, H4_DirTgVerStep, H5_DirTgVerStable, H5_DtvSetWrites, H5_DtgNoWrite and 9 more |
| H6_OwnReportStore | NOT RUN | - |  | - | 5 | H0_Link_OwnReport |
| H6_ReadOwnReport | NOT RUN | - |  | - | 6 | H0_Link_OwnReport, H6_OwnReportStore |
| H6_PeerReportStore | NOT RUN | - |  | - | 5 | H0_Link_PeerReport |
| H6_ReadPeerReport | NOT RUN | - |  | - | 6 | H0_Link_PeerReport, H6_PeerReportStore |
| H1_Sig_Report | NOT RUN | - |  | - | 10 | H6_ReadOwnReport, H0_Link_OwnReport, H6_OwnReportStore, H6_ReadPeerReport, H0_Link_PeerReport, H6_PeerReportStore |
| I3_FullPhases | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| I3_PartialPhases | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| F4_ClockOrigin | NOT RUN | - |  | - | 4 | - |
| F4_ClockUnique | NOT RUN | - |  | - | 4 | - |
| F4_Fun_Clock | NOT RUN | - |  | - | 4 | - |
| F4_ClockMonotonic | NOT RUN | - |  | - | 7 | F4_ClockOrigin, F4_ClockUnique, F4_Fun_Clock |
| I1_PcSingle | NOT RUN | - |  | - | 5 | H0_Link_Pc |
| I1_StoresSingle | NOT RUN | - |  | - | 18 | H0_Link_DirTsSn, H0_Link_ImgTsSn, H0_Link_DirTgVer, H0_Link_ImgTgVer, H0_Link_DelAVer, H0_Link_DelBVer, H0_Link_RcOwn, H0_Link_OwnReport and 4 more |
| I2_NatStores | NOT RUN | - |  | - | 4 | - |
| I3_DtgIsFull | NOT RUN | - |  | - | 6 | I3_FullPhases, H0_Link_Pc |
| I3_PtgIsPartial | NOT RUN | - |  | - | 6 | I3_PartialPhases, H0_Link_Pc |

## uptane_2_1_0_fidelity_fixed.spthy  with -D OMIT_MANIFEST_NONCE_CHECK

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 23 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_AuthorizedVin, H5_CycleTD, H5_InstallResolved, H5_Pass2 and 15 more |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 23 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_AuthorizedVin, H5_CycleTD, H5_InstallResolved, H5_Pass2 and 15 more |
| Sec_NoRollback | NOT RUN | - |  | - | 45 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H4_DirRootVer, H0_CreatedOnce and 37 more |
| Sec_NoImageRollback | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H4_RcOwn, H0_CreatedOnce and 2 more |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H5_AcceptTimeUnique, H5_ExpireChecked, H5_CycleTime, H5_CycleTD |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 26 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H1_KU_RepoKey, H3_RepoKeysPrev and 18 more |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 13 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_AuthorizedVin, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin and 5 more |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 39 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H3_RootVersionUnique, H3_RepoUnique and 31 more |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_EcuKey, H1_Sig_Report, H6_ReadOwnReport, H0_Link_OwnReport and 4 more |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 22 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_AuthorizedVin, H5_CycleTD, H5_DistributeResolved, H5_DirectorAuthorized_Dist and 14 more |
| Sec_DirectorTargetsVehicleBinding | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys and 4 more |
| Sec_DirectorEmptyTargetsVehicleBinding | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys and 4 more |
| Sec_NoMixAndMatch_JointTargets | NOT RUN | - |  | - | 15 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H5_CycleIc, H5_UsedSnapshotUnique and 7 more |
| Obs_NoFreeze_WallClock | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | NOT RUN | - |  | - | 0 |  |
| Aux_RepoKeySecrecy | NOT RUN | - |  | - | 1 | Aux_TimeKeySecrecy |
| Aux_DelegKeySecrecy | NOT RUN | - |  | - | 2 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy |
| Aux_EcuKeySecrecy | NOT RUN | - |  | - | 3 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy |
| H0_EcuOrigin | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_CreatedOnce | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_UniqueHandle | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin |
| H0_AuthorizedVin | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_Pc | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_DirRoot | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_ImgRoot | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_DirTsSn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_ImgTsSn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_DirTgVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_ImgTgVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_DelAVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_DelBVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_RcOwn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_OwnReport | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_PeerReport | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_Time | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_Image | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_RcPeer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_Pc | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_DirRoot | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_ImgRoot | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_DirTsSn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_ImgTsSn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_DirTgVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_ImgTgVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_DelAVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_DelBVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_RcOwn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_KU_TimeKey | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_KU_RepoKey | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_KU_DelegKey | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_KU_EcuKey | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Root | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Targets | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Snapshot | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Timestamp | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Time | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Manifest | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_RepoKeysPrev | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_Fun_RepoKeys | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_RepoOrigin | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev |
| H3_RepoUnique | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_RepoKeysOrigin | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev |
| H3_RootKeys | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_RepoVersion | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_RootReleaseStrict | NOT RUN | - |  | - | 9 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin and 1 more |
| H3_KeyCreatedOnce | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_TsKeyHistory | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_TsKeyCreated | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev |
| H3_TsKeyCreatedBefore | NOT RUN | - |  | - | 7 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_KeyCreatedOnce, H3_TsKeyCreated, H3_RepoKeysPrev |
| H3_SnKeyHistory | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_SnKeyCreated | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev |
| H3_SnKeyCreatedBefore | NOT RUN | - |  | - | 7 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_KeyCreatedOnce, H3_SnKeyCreated, H3_RepoKeysPrev |
| H3_RepoKeysInit | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoOrigin, H3_RepoKeysPrev |
| H3_RepoHandleUnique | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoUnique, H3_RepoKeysInit, H3_RepoOrigin, H3_RepoKeysPrev |
| H3_RootVersionUnique | NOT RUN | - |  | - | 13 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoUnique, H3_RootKeys, H3_RootReleaseStrict, H3_RepoKeysPrev and 5 more |
| H3_RootOrder | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RootKeys, H3_RepoVersion, H3_RepoKeysPrev, H3_Fun_RepoKeys and 4 more |
| H3_NoOldRootTsKey | NOT RUN | - |  | - | 17 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RootKeys, H3_TsKeyHistory, H3_RepoKeysPrev, H3_Fun_RepoKeys and 9 more |
| H3_NoOldRootSnKey | NOT RUN | - |  | - | 17 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RootKeys, H3_SnKeyHistory, H3_RepoKeysPrev, H3_Fun_RepoKeys and 9 more |
| H2_DirRootStore | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_DirRoot, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin and 2 more |
| H2_ReadDirRoot | NOT RUN | - |  | - | 11 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_DirRoot, H2_DirRootStore, H1_KU_RepoKey, H3_RepoKeysPrev and 3 more |
| H2_ImgRootStore | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_ImgRoot, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin and 2 more |
| H2_ReadImgRoot | NOT RUN | - |  | - | 11 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_ImgRoot, H2_ImgRootStore, H1_KU_RepoKey, H3_RepoKeysPrev and 3 more |
| H2_ImgSnapshotStore | NOT RUN | - |  | - | 13 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_ImgTsSn, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin and 5 more |
| H2_ReadImgSnapshot | NOT RUN | - |  | - | 14 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_ImgTsSn, H2_ImgSnapshotStore, H1_KU_RepoKey, H3_RepoKeysPrev and 6 more |
| H5_CycleOrigin | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_CycleStartOnce | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_AcceptTimeUnique | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_Rank | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc and 2 more |
| H5_Contig | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc and 2 more |
| H5_CycleTime | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_CycleTD | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_CycleIc | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_UsedSnapshotUnique | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H5_Rank, H0_CreatedOnce and 4 more |
| H5_IcSnapshot | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_Pc |
| H5_Pass2 | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_ExpireChecked | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H5_CycleTime, H5_CycleTD |
| H5_InstallResolved | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H5_Pass2 |
| H5_DistributeResolved | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_DirectorAuthorized | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys and 4 more |
| H5_DirectorAuthorized_Dist | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys and 4 more |
| H5_ImageAuthorized | NOT RUN | - |  | - | 14 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_RepoKey, H1_KU_DelegKey, H3_RepoKeysPrev, H3_RepoKeysOrigin and 6 more |
| H4_RcOwn | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_RcOwn, H0_Fun_RcOwn |
| H4_DirRootVer | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirRoot, H0_Fun_DirRoot |
| H4_ImgRootVer | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgRoot, H0_Fun_ImgRoot |
| H4_ImgTgVer | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTgVer, H0_Fun_ImgTgVer |
| H4_DelAVer | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelAVer, H0_Fun_DelAVer |
| H4_DelBVer | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelBVer, H0_Fun_DelBVer |
| H4_DirTsSn | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTsSn, H0_Fun_DirTsSn |
| H4_ImgTsSn | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTsSn, H0_Fun_ImgTsSn |
| H5_DtvSetWrites | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_DtgNoWrite | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc and 4 more |
| H5_DirTgVerStable | NOT RUN | - |  | - | 17 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_CycleTD, H5_DtvSetWrites and 9 more |
| H5_PImgOrigin | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_DtgNoWritePartial | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc and 4 more |
| H5_DirTgVerStablePartial | NOT RUN | - |  | - | 16 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_PImgOrigin, H5_DtgNoWritePartial and 8 more |
| H4_DirTgVerStep | NOT RUN | - |  | - | 21 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H5_DirTgVerStable, H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_CycleTD and 13 more |
| H4_DirTgVer | NOT RUN | - |  | - | 22 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTgVer, H0_Fun_DirTgVer and 14 more |
| H6_OwnReportStore | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_OwnReport |
| H6_ReadOwnReport | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_OwnReport, H6_OwnReportStore |
| H6_PeerReportStore | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_PeerReport |
| H6_ReadPeerReport | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_PeerReport, H6_PeerReportStore |
| H1_Sig_Report | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H6_ReadOwnReport, H0_Link_OwnReport, H6_OwnReportStore, H6_ReadPeerReport and 2 more |
| I3_FullPhases | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_Pc |
| I3_PartialPhases | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_Pc |
| F4_ClockOrigin | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| F4_ClockUnique | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| F4_Fun_Clock | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| F4_ClockMonotonic | NOT RUN | - |  | - | 7 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, F4_ClockOrigin, F4_ClockUnique, F4_Fun_Clock |
| I1_PcSingle | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_Pc |
| I1_StoresSingle | NOT RUN | - |  | - | 18 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_DirRoot, H0_Link_ImgRoot, H0_Link_DirTsSn, H0_Link_ImgTsSn and 10 more |
| I2_NatStores | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| I3_DtgIsFull | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, I3_FullPhases, H0_Link_Pc |
| I3_PtgIsPartial | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, I3_PartialPhases, H0_Link_Pc |

## uptane_2_1_0_fidelity_fixed.spthy  with -D OMIT_RELEASE_COUNTER_CHECK

### Security and observation lemmas

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Sec_InstallIntegrity | NOT RUN | - |  | - | 23 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_AuthorizedVin, H5_CycleTD, H5_InstallResolved, H5_Pass2 and 15 more |
| Sec_CompromiseResilience | NOT RUN | - |  | - | 23 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_AuthorizedVin, H5_CycleTD, H5_InstallResolved, H5_Pass2 and 15 more |
| Sec_NoRollback | NOT RUN | - |  | - | 45 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H4_DirRootVer, H0_CreatedOnce and 37 more |
| Sec_NoImageRollback | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H4_RcOwn, H0_CreatedOnce and 2 more |
| Sec_NoFreeze | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_NoFreeze_CheckedInCycle | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H5_AcceptTimeUnique, H5_ExpireChecked, H5_CycleTime, H5_CycleTD |
| Sec_NoMixAndMatch | NOT RUN | - |  | - | 26 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H1_KU_RepoKey, H3_RepoKeysPrev and 18 more |
| Obs_DirectorSnapshotVehicleBinding | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_DirectorControlsPartial | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_DirectorControlsPartial_HonestDirector | NOT RUN | - |  | - | 13 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_AuthorizedVin, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin and 5 more |
| Sec_FastForwardRecovery | NOT RUN | - |  | - | 39 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H3_RootVersionUnique, H3_RepoUnique and 31 more |
| Sec_ImageConfidentiality | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| Sec_VersionReportAuthenticity | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_EcuKey, H1_Sig_Report, H6_ReadOwnReport, H0_Link_OwnReport and 4 more |
| Sec_PrimaryForwardIntegrity | NOT RUN | - |  | - | 22 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_AuthorizedVin, H5_CycleTD, H5_DistributeResolved, H5_DirectorAuthorized_Dist and 14 more |
| Sec_DirectorTargetsVehicleBinding | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys and 4 more |
| Sec_DirectorEmptyTargetsVehicleBinding | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys and 4 more |
| Sec_NoMixAndMatch_JointTargets | NOT RUN | - |  | - | 15 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H5_CycleIc, H5_UsedSnapshotUnique and 7 more |
| Obs_NoFreeze_WallClock | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |

### Helper lemmas (`[reuse]`) and invariants

| lemma | status | Tamarin verdict | steps | run_id | rests on | not PROVED among them |
| --- | --- | --- | ---: | --- | ---: | --- |
| Aux_TimeKeySecrecy | NOT RUN | - |  | - | 0 |  |
| Aux_RepoKeySecrecy | NOT RUN | - |  | - | 1 | Aux_TimeKeySecrecy |
| Aux_DelegKeySecrecy | NOT RUN | - |  | - | 2 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy |
| Aux_EcuKeySecrecy | NOT RUN | - |  | - | 3 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy |
| H0_EcuOrigin | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_CreatedOnce | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_UniqueHandle | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin |
| H0_AuthorizedVin | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_Pc | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_DirRoot | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_ImgRoot | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_DirTsSn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_ImgTsSn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_DirTgVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_ImgTgVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_DelAVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_DelBVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_RcOwn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_OwnReport | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_PeerReport | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_Time | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_Image | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Link_RcPeer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_Pc | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_DirRoot | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_ImgRoot | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_DirTsSn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_ImgTsSn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_DirTgVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_ImgTgVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_DelAVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_DelBVer | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H0_Fun_RcOwn | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_KU_TimeKey | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_KU_RepoKey | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_KU_DelegKey | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_KU_EcuKey | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Root | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Targets | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Snapshot | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Timestamp | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Time | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H1_Sig_Manifest | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_RepoKeysPrev | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_Fun_RepoKeys | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_RepoOrigin | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev |
| H3_RepoUnique | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_RepoKeysOrigin | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev |
| H3_RootKeys | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_RepoVersion | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_RootReleaseStrict | NOT RUN | - |  | - | 9 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoVersion, H3_RepoOrigin and 1 more |
| H3_KeyCreatedOnce | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H3_TsKeyHistory | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_TsKeyCreated | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev |
| H3_TsKeyCreatedBefore | NOT RUN | - |  | - | 7 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_KeyCreatedOnce, H3_TsKeyCreated, H3_RepoKeysPrev |
| H3_SnKeyHistory | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique |
| H3_SnKeyCreated | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoKeysPrev |
| H3_SnKeyCreatedBefore | NOT RUN | - |  | - | 7 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_KeyCreatedOnce, H3_SnKeyCreated, H3_RepoKeysPrev |
| H3_RepoKeysInit | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoOrigin, H3_RepoKeysPrev |
| H3_RepoHandleUnique | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoUnique, H3_RepoKeysInit, H3_RepoOrigin, H3_RepoKeysPrev |
| H3_RootVersionUnique | NOT RUN | - |  | - | 13 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RepoUnique, H3_RootKeys, H3_RootReleaseStrict, H3_RepoKeysPrev and 5 more |
| H3_RootOrder | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RootKeys, H3_RepoVersion, H3_RepoKeysPrev, H3_Fun_RepoKeys and 4 more |
| H3_NoOldRootTsKey | NOT RUN | - |  | - | 17 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RootKeys, H3_TsKeyHistory, H3_RepoKeysPrev, H3_Fun_RepoKeys and 9 more |
| H3_NoOldRootSnKey | NOT RUN | - |  | - | 17 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H3_RootKeys, H3_SnKeyHistory, H3_RepoKeysPrev, H3_Fun_RepoKeys and 9 more |
| H2_DirRootStore | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_DirRoot, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin and 2 more |
| H2_ReadDirRoot | NOT RUN | - |  | - | 11 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_DirRoot, H2_DirRootStore, H1_KU_RepoKey, H3_RepoKeysPrev and 3 more |
| H2_ImgRootStore | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_ImgRoot, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin and 2 more |
| H2_ReadImgRoot | NOT RUN | - |  | - | 11 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_ImgRoot, H2_ImgRootStore, H1_KU_RepoKey, H3_RepoKeysPrev and 3 more |
| H2_ImgSnapshotStore | NOT RUN | - |  | - | 13 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_ImgTsSn, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin and 5 more |
| H2_ReadImgSnapshot | NOT RUN | - |  | - | 14 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_ImgTsSn, H2_ImgSnapshotStore, H1_KU_RepoKey, H3_RepoKeysPrev and 6 more |
| H5_CycleOrigin | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_CycleStartOnce | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_AcceptTimeUnique | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_Rank | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc and 2 more |
| H5_Contig | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc and 2 more |
| H5_CycleTime | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_CycleTD | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_CycleIc | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_UsedSnapshotUnique | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_UniqueHandle, H0_EcuOrigin, H5_Rank, H0_CreatedOnce and 4 more |
| H5_IcSnapshot | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_Pc |
| H5_Pass2 | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_ExpireChecked | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H5_CycleTime, H5_CycleTD |
| H5_InstallResolved | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H5_Pass2 |
| H5_DistributeResolved | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_DirectorAuthorized | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys and 4 more |
| H5_DirectorAuthorized_Dist | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys and 4 more |
| H5_ImageAuthorized | NOT RUN | - |  | - | 14 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H1_KU_RepoKey, H1_KU_DelegKey, H3_RepoKeysPrev, H3_RepoKeysOrigin and 6 more |
| H4_RcOwn | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_RcOwn, H0_Fun_RcOwn |
| H4_DirRootVer | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirRoot, H0_Fun_DirRoot |
| H4_ImgRootVer | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgRoot, H0_Fun_ImgRoot |
| H4_ImgTgVer | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTgVer, H0_Fun_ImgTgVer |
| H4_DelAVer | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelAVer, H0_Fun_DelAVer |
| H4_DelBVer | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelBVer, H0_Fun_DelBVer |
| H4_DirTsSn | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTsSn, H0_Fun_DirTsSn |
| H4_ImgTsSn | NOT RUN | - |  | - | 8 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTsSn, H0_Fun_ImgTsSn |
| H5_DtvSetWrites | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_DtgNoWrite | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc and 4 more |
| H5_DirTgVerStable | NOT RUN | - |  | - | 17 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_CycleTD, H5_DtvSetWrites and 9 more |
| H5_PImgOrigin | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| H5_DtgNoWritePartial | NOT RUN | - |  | - | 12 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H0_Link_Pc and 4 more |
| H5_DirTgVerStablePartial | NOT RUN | - |  | - | 16 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_PImgOrigin, H5_DtgNoWritePartial and 8 more |
| H4_DirTgVerStep | NOT RUN | - |  | - | 21 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H5_DirTgVerStable, H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_CycleTD and 13 more |
| H4_DirTgVer | NOT RUN | - |  | - | 22 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTgVer, H0_Fun_DirTgVer and 14 more |
| H6_OwnReportStore | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_OwnReport |
| H6_ReadOwnReport | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_OwnReport, H6_OwnReportStore |
| H6_PeerReportStore | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_PeerReport |
| H6_ReadPeerReport | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_PeerReport, H6_PeerReportStore |
| H1_Sig_Report | NOT RUN | - |  | - | 10 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H6_ReadOwnReport, H0_Link_OwnReport, H6_OwnReportStore, H6_ReadPeerReport and 2 more |
| I3_FullPhases | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_Pc |
| I3_PartialPhases | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_Pc |
| F4_ClockOrigin | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| F4_ClockUnique | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| F4_Fun_Clock | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| F4_ClockMonotonic | NOT RUN | - |  | - | 7 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, F4_ClockOrigin, F4_ClockUnique, F4_Fun_Clock |
| I1_PcSingle | NOT RUN | - |  | - | 5 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_Pc |
| I1_StoresSingle | NOT RUN | - |  | - | 18 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, H0_Link_DirRoot, H0_Link_ImgRoot, H0_Link_DirTsSn, H0_Link_ImgTsSn and 10 more |
| I2_NatStores | NOT RUN | - |  | - | 4 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy |
| I3_DtgIsFull | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, I3_FullPhases, H0_Link_Pc |
| I3_PtgIsPartial | NOT RUN | - |  | - | 6 | Aux_TimeKeySecrecy, Aux_RepoKeySecrecy, Aux_DelegKeySecrecy, Aux_EcuKeySecrecy, I3_PartialPhases, H0_Link_Pc |

