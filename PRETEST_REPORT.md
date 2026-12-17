> **HISTORICAL RECORD (ROUND 3, 2026-11-17; SUPERSEDED BY ROUND 5):** This report preserves the original Round 3 pre-campaign check (5 models, 87 helper lemmas) for archival traceability. Current Round 5 verification logs (9 models, 106 split-ECU helpers, 441 uniform-ceiling runs) live in `00_preflight/prechecks_r5/` and `RESULTS_SUMMARY.md`.

# Pre-test report

What was checked prior to launching the Round 3 campaign, with recorded metrics. Everything in this file
was produced during preliminary pre-testing on 2026-11-17 and is superseded by the full campaign runs.

## 1. Summary

* **Syntax and well-formedness.** All five models parse. The three new models were checked in every `-D`
  configuration (10 configurations) on the files as shipped: no well-formedness warning. In these runs the derivation check
  was off. The full check, with the derivation check, also passed for the split-ECU model and for the fidelity
  model in its default and `FRESH_TIME_ATTESTATION` configurations (section 8); the other configurations are
  left to plan runs `h04`-`h15`.
* **Precomputation.** Complete (no partial deconstructions) for all 10 configurations of the new models.
* **Executability.** The 6 original `Exec_*` lemmas verify on the base model with the step counts of round 1.
  19 of the 21 new `Exec_Witness_*` lemmas verify. On the final build of the split-ECU model 1 of the 6 `Exec_*`
  lemmas was verified here (`Exec_FastForwardRecovery`); section 4 says why the others were not.
* **Attack traces.** 3 of the 6 `Attack_*` lemmas of track 3 and 3 of the 4 of track 5 were verified here. The
  four that were not are named in section 9; three of them were deferred to the full campaign host.
* **Helper lemmas.** 66 of the 87 helper lemmas of the split-ECU model verify here, 2 ended without a verdict under
  the pre-test caps, 0 were falsified, 19 were not run.
* **Security theorems.** See section 6. The resource-constrained pre-test environment is too small to
  decide the full security theorems, which require the dedicated campaign host.
* **Harness.** Runner, parser and reports pass their self-tests, a replay against the real outputs of rounds 1
  and 2, and an end-to-end run with the real prover on nine plan entries.

## 2. Pre-test environment and resource constraints

Ubuntu 24.04 Linux environment with tight CPU and memory limits, without `systemd --user` or `/usr/bin/time`
(a small shim with the same output format was used). tamarin-prover 1.12.0 (git revision 82780bba, the
revision recorded in rounds 1 and 2) and Maude 3.5.1.

Consequences:

* Every run here used one thread (`-N1`) and a GHC heap limit between 1.3 and 3.6 GiB. Times are therefore
  several times longer than on the dedicated 16-vCPU / 125 GiB campaign host, and memory is the binding limit, not time.
* `systemd-run`, the cgroup record and GNU time could not be exercised directly (section 8).
* Two environment interruptions stopped active jobs during pre-testing, and several proofs were terminated
  by the kernel when concurrent Tamarin processes hit the pre-test memory limit (exit 137, out of memory).
  Both are artifacts of the constrained pre-test environment. Affected runs
  were repeated where time allowed; those not repeated are listed as not verified.
* Step counts do not depend on the machine: with `--stop-on-trace=SEQDFS` and the oracle, or in a completed
  all-traces proof, campaign runs reproduce the exact step counts in the tables below.

## 3. Static checks, well-formedness, precomputation

`python3 tools/pretest/pretest_models.py .` (no Tamarin needed) passes all its checks on the shipped files:
the base text is unchanged around the inserted lemma block of the attacks-and-witnesses model; the split-ECU and
fidelity models have the same 76 rule names, identical restrictions and identical statements of the 24 original
lemmas; every rule keeps its original actions in order and adds only `Obs_` actions; premises and conclusions
other than the ECU state facts are unchanged (two intended exceptions in the fidelity model); the oracle's
tables match the models; every planned lemma exists with the recorded quantifier in its configuration; every
lemma a planned theorem rests on is planned in the same configuration; no reuse lemma is in scope of an
exists-trace lemma. `tools/gen/regenerate_models.sh` reproduces every generated file byte for byte.

Well-formedness of the shipped files (`--derivcheck-timeout=0`), each about 3 s: `aw_NRB`, `aw_default`, `fid_FRESH`, `fid_NONCE`, `fid_NRB`, `fid_RC`, `fid_SUPPLIER`, `fid_default`, `split_NRB`, `split_default`.
Result: no warning in any of them.

Precomputation (`--precompute-only --open-chains=20`). It was run before the last lemmas were added; it depends
on rules and restrictions only, and those are unchanged since (checked by fingerprint and, per run, in section 10):

| model, configuration | raw sources | refined sources | wall s | peak RSS MiB |
| --- | --- | --- | ---: | ---: |
| base (earlier pre-test run) | 31, complete | 31, complete | 22 | 632 |
| split_ecu | 45, complete | 45, complete | 44 | 895 |
| split_ecu, `NO_REPO_BOUND` | 45, complete | 45, complete | 44 | 920 |
| fidelity_fixed | 45, complete | 45, complete | 47 | 999 |
| fidelity_fixed, `FRESH_TIME_ATTESTATION` | 45, complete | 45, complete | 46 | 992 |
| fidelity_fixed, `SEPARATE_SUPPLIER_COMPROMISE` | 45, complete | 45, complete | 45 | 850 |
| fidelity_fixed, `OMIT_MANIFEST_NONCE_CHECK` | 45, complete | 45, complete | 46 | 985 |
| fidelity_fixed, `OMIT_RELEASE_COUNTER_CHECK` | 45, complete | 45, complete | 44 | 997 |
| fidelity_fixed, `NO_REPO_BOUND` | 45, complete | 45, complete | 44 | 973 |
| attacks_and_witnesses | 31, complete | 31, complete | 34 | 708 |
| attacks_and_witnesses, `NO_REPO_BOUND` | 31, complete | 31, complete | 32 | 616 |

## 4. Exists-trace lemmas verified here

All with the campaign's flags `--stop-on-trace=SEQDFS --heuristic=O --oraclename=oracle.py`.

**Base model, the six original lemmas.**

| lemma | result here | steps | wall s | peak RSS MiB | steps in round 1 |
| --- | --- | ---: | ---: | ---: | --- |
| `Exec_FullUpdate` | verified | 113 | 1077 | 2529 | 113 |
| `Exec_PartialUpdate` | verified | 93 | 571 | 2370 | 93 |
| `Exec_Delegation` | verified | 97 | 817 | 2158 | 97 |
| `Exec_MultiRoleDelegation` | verified | 105 | 1151 | 2315 | 105 |
| `Exec_Encrypted` | verified | 94 | 774 | 2487 | 94 |
| `Exec_FastForwardRecovery` | verified | 71 | 182 | 1796 | 71 |

**Attacks-and-witnesses model, rule witnesses (19 of 21 verified).**

| lemma | result here | steps | wall s | peak RSS MiB | witness for rule |
| --- | --- | ---: | ---: | ---: | --- |
| `Exec_Witness_A1_ClockTick` | verified | 4 | 47 | 717 | A1 |
| `Exec_Witness_X0_RootRotationKeepTsSn` | verified | 5 | 45 | 752 | X0 |
| `Exec_Witness_E2_DelegationsOnlyTargets` | verified | 7 | 42 | 688 | E2 |
| `Exec_Witness_Y1_DelegatedKeyCompromise` | verified | 5 | 48 | 672 | Y1 |
| `Exec_Witness_Y2_ImageRepoStorageLeak` | verified | 6 | 42 | 665 | Y2 |
| `Exec_Witness_Y3_DirectorStorageLeak` | verified | 6 | 48 | 630 | Y3 |
| `Exec_Witness_Y4_EcuCompromise` | verified | 5 | 45 | 750 | Y4 |
| `Exec_Witness_G0_PrimaryStoresReport` | verified | 7 | 47 | 759 | G0 |
| `Exec_Witness_K10_SecondaryReport` | verified | 10 | 56 | 836 | K10 |
| `Exec_Witness_H03_DirRootUpdateKeepTsSn` | verified | 17 | 58 | 1102 | H03 |
| `Exec_Witness_H10_EmptyDirectorTargets` | verified | 37 | 91 | 1151 | H10 |
| `Exec_Witness_H12_ImgRootUpdateKeepTsSn` | verified | 49 | 224 | 1943 | H12 |
| `Exec_Witness_H13_ImgRootUpdateRotateTsSn` | verified | 49 | 299 | 2067 | H13 |
| `Exec_Witness_J07_DelegationMissNonTerminating` | verified | 84 | 567 | 2216 | J07 |
| `Exec_Witness_J08_DelegationMissTerminating` | verified | 83 | 606 | 2225 | J08 |
| `Exec_Witness_J10_MultiRoleThr1FirstRole` | verified | 91 | 682 | 2159 | J10 |
| `Exec_Witness_J11_MultiRoleThr1SecondRole` | verified | 98 | 1165 | 2525 | J11 |
| `Exec_Witness_K05_FullSecondaryEncryptedInstall` | verified | 81 | 1073 | 2717 | K05 |
| `Exec_Witness_H07_DirectorSnapshotUnchanged` | verified | 49 | 104 | 1171 | H07 |

Not verified here: `Exec_Witness_H17_ImageSnapshotUnchanged`, `Exec_Witness_H16_ImageSnapshotReplaced`.

**Attacks-and-witnesses model, attack traces (3 of 6 verified).**

| lemma | configuration | result here | steps | wall s | peak RSS MiB |
| --- | --- | --- | ---: | ---: | ---: |
| `Attack_CrossVehicle_DirectorSnapshot` | default | no verdict | - | 1132 | 2305 |
| `Attack_StaleTime_Freeze` | default | verified | 47 | 270 | 576 |
| `Attack_CrossVehicle_EmptyDirectorTargets` | default | verified | 70 | 738 | 1664 |
| `Attack_PartialInstall_DirectorCompromise` | default | verified | 19 | 139 | 451 |

Not verified here: `Attack_Freeze_CachedImageSnapshot`, `Attack_CrossVehicle_DirectorSnapshot`, `Attack_BothRepositories`.

**Split-ECU model.**

| lemma | result here | steps | wall s | peak RSS MiB |
| --- | --- | ---: | ---: | ---: |
| `Exec_FastForwardRecovery` | verified | 106 | 431 | 1177 |

Not verified here: `Exec_FullUpdate`, `Exec_PartialUpdate`, `Exec_Delegation`, `Exec_MultiRoleDelegation`, `Exec_Encrypted`, `Attack_Freeze_CachedImageSnapshot`, `Attack_CrossVehicle_DirectorSnapshot`, `Attack_PartialInstall_DirectorCompromise`. `Exec_FullUpdate` and `Exec_PartialUpdate` were started more than once on the final build and stopped under the pre-test resource limits rather than failing on the lemma: `Exec_FullUpdate` was at oracle step 302 with 21 goals left after 44 minutes when the job was interrupted; `Exec_PartialUpdate` was terminated by the kernel at the pre-test memory limit, and its last attempt was stopped with the remaining runs when pre-testing concluded. `Exec_FastForwardRecovery` was run once more, alone, after all other pre-test jobs had ended, and verifies on the final build (106 steps; the base model needs 71). The other lemmas in this list were not started on the final build. The three `Attack_*` lemmas have the same statements as in the attacks-and-witnesses model, where `Attack_PartialInstall_DirectorCompromise` verifies (19 steps).

**Fidelity model.**

| lemma | configuration | result here | steps | wall s | peak RSS MiB |
| --- | --- | --- | ---: | ---: | ---: |
| `Attack_WallClock_StaleAttestation` | default | verified | 59 | 501 | 741 |
| `Attack_ManifestReplay_NoNonceCheck` | `-D=OMIT_MANIFEST_NONCE_CHECK` | verified | 20 | 247 | 624 |
| `Attack_SameMetadata_ImageRollback_NoReleaseCounter` | `-D=OMIT_RELEASE_COUNTER_CHECK` | verified | 116 | 2143 | 1676 |

Not verified here: `Exec_PartialUpdate`, `Exec_FullUpdate`, `Exec_PartialUpdate_FreshTime` (`-D=FRESH_TIME_ATTESTATION`), `Exec_FullUpdate_FreshTime` (`-D=FRESH_TIME_ATTESTATION`), `Attack_DirectorPlusApplicableSupplier` (`-D=SEPARATE_SUPPLIER_COMPROMISE`).

## 5. Helper lemmas of the split-ECU model

Flags `--heuristic=O --oraclename=oracle.py`, 420 s and 2 GiB heap per lemma. Each run includes about 45 s of
precomputation. A verified helper here is a real proof of that helper on the shipped model (given the helpers it
rests on, see `DOCS/LEMMA_DEPENDENCIES.md`).

| lemma | result here | steps | wall s | peak RSS MiB |
| --- | --- | ---: | ---: | ---: |
| `H0_EcuOrigin` | verified | 350 | 62 | 1439 |
| `H0_CreatedOnce` | verified | 39 | 90 | 1020 |
| `H0_UniqueHandle` | verified | 14 | 46 | 1007 |
| `H0_AuthorizedVin` | verified | 70 | 51 | 1177 |
| `H0_Link_Pc` | no verdict | - | 343 | 2263 |
| `H0_Link_DirRoot` | verified | 1757 | 115 | 2086 |
| `H0_Link_ImgRoot` | verified | 737 | 66 | 1821 |
| `H0_Link_DirTsSn` | verified | 220 | 53 | 1373 |
| `H0_Link_ImgTsSn` | verified | 250 | 50 | 1185 |
| `H0_Link_DirTgVer` | verified | 1550 | 96 | 1925 |
| `H0_Link_ImgTgVer` | verified | 16 | 44 | 921 |
| `H0_Link_DelAVer` | verified | 1319 | 143 | 1673 |
| `H0_Link_DelBVer` | verified | 1319 | 205 | 1832 |
| `H0_Link_RcOwn` | verified | 554 | 119 | 1450 |
| `H0_Link_OwnReport` | verified | 52 | 45 | 983 |
| `H0_Link_PeerReport` | verified | 52 | 44 | 976 |
| `H0_Fun_Pc` | verified | 802 | 56 | 1236 |
| `H0_Fun_DirRoot` | verified | 164 | 45 | 957 |
| `H0_Fun_ImgRoot` | verified | 128 | 86 | 1002 |
| `H0_Fun_DirTsSn` | verified | 62 | 88 | 974 |
| `H0_Fun_ImgTsSn` | verified | 70 | 95 | 1071 |
| `H0_Fun_DirTgVer` | verified | 28 | 108 | 945 |
| `H0_Fun_ImgTgVer` | verified | 10 | 42 | 992 |
| `H0_Fun_DelAVer` | verified | 41 | 53 | 1007 |
| `H0_Fun_DelBVer` | verified | 82 | 96 | 972 |
| `H0_Fun_RcOwn` | verified | 22 | 87 | 941 |
| `H1_KU_TimeKey` | verified | 2 | 85 | 1013 |
| `H1_KU_RepoKey` | verified | 28 | 106 | 1391 |
| `H1_KU_DelegKey` | verified | 8 | 124 | 1071 |
| `H1_KU_EcuKey` | verified | 18 | 135 | 1338 |
| `H1_Sig_Root` | verified | 9 | 108 | 1019 |
| `H1_Sig_Targets` | verified | 22 | 93 | 1089 |
| `H1_Sig_Snapshot` | verified | 10 | 87 | 1026 |
| `H1_Sig_Timestamp` | verified | 10 | 79 | 964 |
| `H1_Sig_Time` | verified | 4 | 87 | 939 |
| `H1_Sig_Manifest` | verified | 5 | 79 | 1020 |
| `H3_RepoKeysPrev` | verified | 1180 | 110 | 1740 |
| `H3_Fun_RepoKeys` | verified | 152 | 66 | 1009 |
| `H3_RepoOrigin` | verified | 97 | 71 | 1129 |
| `H3_RepoUnique` | verified | 12 | 106 | 962 |
| `H3_RepoKeysOrigin` | verified | 61 | 115 | 1105 |
| `H3_RootKeys` | verified | 6 | 114 | 1052 |
| `H3_RepoVersion` | verified | 74 | 91 | 998 |
| `H3_RootReleaseStrict` | verified | 6 | 89 | 951 |
| `H3_KeyCreatedOnce` | verified | 111 | 95 | 989 |
| `H3_TsKeyHistory` | verified | 67 | 114 | 1055 |
| `H3_TsKeyCreated` | verified | 19 | 84 | 957 |
| `H3_TsKeyCreatedBefore` | verified | 4 | 69 | 921 |
| `H3_SnKeyHistory` | verified | 67 | 111 | 998 |
| `H3_SnKeyCreated` | verified | 19 | 88 | 1053 |
| `H3_SnKeyCreatedBefore` | verified | 4 | 81 | 990 |
| `H2_DirRootStore` | verified | 63 | 96 | 1154 |
| `H2_ReadDirRoot` | verified | 4 | 87 | 998 |
| `H2_ImgRootStore` | verified | 73 | 91 | 1133 |
| `H2_ReadImgRoot` | verified | 4 | 78 | 903 |
| `H2_ImgSnapshotStore` | verified | 169 | 152 | 1525 |
| `H2_ReadImgSnapshot` | verified | 4 | 81 | 968 |
| `H5_CycleOrigin` | verified | 317 | 96 | 1469 |
| `H5_CycleStartOnce` | verified | 12 | 88 | 1013 |
| `H5_AcceptTimeUnique` | verified | 64 | 80 | 1274 |
| `H5_Rank` | no verdict | - | 480 | 2432 |
| `H5_CycleTime` | verified | 47 | 92 | 1176 |
| `H5_CycleTD` | verified | 178 | 90 | 1234 |
| `H5_CycleIc` | verified | 142 | 98 | 1254 |
| `H5_Pass2` | verified | 108 | 81 | 1133 |
| `H5_ExpireChecked` | verified | 129 | 97 | 1039 |
| `H5_InstallResolved` | verified | 575 | 186 | 1699 |
| `H4_RcOwn` | verified | 70 | 47 | 951 |

Verified: 66. No verdict under the pre-test caps: 2 (`H0_Link_Pc`, `H5_Rank`). Falsified: 0. Not run: 19 (`H5_Contig`, `H5_DistributeResolved`, `H5_DirectorAuthorized`, `H5_ImageAuthorized`, `H4_DirRootVer`, `H4_ImgRootVer`, `H4_ImgTgVer`, `H4_DelAVer`, `H4_DelBVer`, `H4_DirTsSn`, `H4_ImgTsSn`, `H5_DirTgVerStable`, `H4_DirTgVerStep`, `H4_DirTgVer`, `H6_OwnReportStore`, `H6_ReadOwnReport`, `H6_PeerReportStore`, `H6_ReadPeerReport`, `H1_Sig_Report`).

* `H0_Link_Pc`: no verdict here (GHC heap limit of the pre-test run after 343 s at 2263 MiB). The proof is about 6,600 small cases (47 reading rules, the producers of each phase, 49 rules that could lie between). It had closed 227 of an estimated 340 case groups when the 2 GiB heap was full, and every other link lemma verifies. Expected to verify on the campaign host with additional memory headroom.
* `H5_Rank`: no verdict here (stopped manually after 450 s at 4094 MiB). Three attempts. The first two walked back through earlier cycles without end; the repairs listed below stop that, and in the third attempt (3.6 GiB heap, 709 oracle calls in 7 minutes) the proof advanced through the phases of a cycle in order and was half way through its second pass when it was stopped. It is a large proof whose closure is left to the full campaign run; note that `H5_DirTgVerStable`, `Sec_NoMixAndMatch`, `Sec_NoRollback` and `Sec_NoMixAndMatch_JointTargets` rest on it.
* Not run here for lack of time: `H5_Contig`, `H5_DistributeResolved`, `H5_DirectorAuthorized`, `H5_ImageAuthorized`, `H4_DirRootVer`, `H4_ImgRootVer`, `H4_ImgTgVer`, `H4_DelAVer`, `H4_DelBVer`, `H4_DirTsSn`, `H4_ImgTsSn`, `H5_DirTgVerStable`, `H4_DirTgVerStep`, `H4_DirTgVer`, `H6_OwnReportStore`, `H6_ReadOwnReport`, `H6_PeerReportStore`, `H6_ReadPeerReport`, `H1_Sig_Report`.

Helper statements corrected because of these runs (details in `DOCS/MODELLING_NOTES.md`, section 3):

* `H2_DirRootStore` did not finish in 420 s until `H3_KeyCreatedOnce` was added and made visible to it; then 63 steps.
* `H3_TsKeyCreatedBefore` and `H3_SnKeyCreatedBefore` could not be proved by induction and were killed at 1.7 to 1.9 GiB. They are now corollaries (4 steps each) of two new inductive lemmas.
* `H5_Rank` and `H5_Contig` walked back through all earlier cycles. `H5_CycleStartOnce`, a stronger `H0_CreatedOnce` (one handle, one ECU identifier) and one oracle rule (`NO_REGRESS`) stop that. `H4_RcOwn` was proved again after this change.

The four original `Aux_*` lemmas on the split-ECU model (default heuristic, as planned):

| lemma | result here | steps | wall s | peak RSS MiB |
| --- | --- | ---: | ---: | ---: |
| `Aux_TimeKeySecrecy` | verified | 2 | 105 | 1050 |
| `Aux_RepoKeySecrecy` | verified | 28 | 137 | 1277 |
| `Aux_DelegKeySecrecy` | verified | 8 | 110 | 1096 |
| `Aux_EcuKeySecrecy` | verified | 34 | 109 | 1249 |

Helpers of the fidelity model that differ from the split-ECU model:

| lemma | configuration | result here | steps | wall s | peak RSS MiB |
| --- | --- | --- | ---: | ---: | ---: |
| `F4_ClockMonotonic` | default | verified | 86 | 250 | 1140 |
| `F4_ClockOrigin` | default | verified | 13 | 86 | 1001 |
| `F4_ClockUnique` | default | verified | 2 | 6 | 152 |
| `F4_Fun_Clock` | default | verified | 8 | 121 | 929 |
| `F4_AcceptedTimeAttested` | `-D=FRESH_TIME_ATTESTATION` | verified | 28 | 120 | 1143 |
| `F4_TokenFresh` | `-D=FRESH_TIME_ATTESTATION` | verified | 6 | 126 | 1080 |

## 6. Security theorems

Tried here with the helper flags and the pre-test caps:

| lemma | result here | steps | wall s | peak RSS MiB |
| --- | --- | ---: | ---: | ---: |
| `Sec_NoImageRollback` | verified | 38 | 112 | 952 |
| `Sec_ImageConfidentiality` | verified | 10 | 114 | 1253 |

* `Sec_NoImageRollback`: verified here (38 steps), and so are all 10 lemmas it rests on. On the split-ECU model this lemma is therefore proved; for the original model the equivalence argument is needed as well.
* `Sec_ImageConfidentiality`: verified here (10 steps), and so are all 4 lemmas it rests on. On the split-ECU model this lemma is therefore proved; for the original model the equivalence argument is needed as well.

The other theorems were not tried. They rest on between 8 and 40 lemmas each, and whether Tamarin closes them with these helpers is the open question of Track 4. Nothing in this package shows that it does.

## 7. Quality control of the oracle and the heuristics

**Oracle, exists-trace part.**

* All 698 oracle calls logged by the six round 1 `Exec_*` runs were replayed through the shipped `oracle.py`,
  started the way Tamarin starts it. 0 mismatches. The replay was repeated after every change to the oracle.
* The six original `Exec_*` lemmas, proved here on the base model, need exactly the step counts of round 1
  (table in section 4).
* On the split-ECU model a rule has up to five state premises instead of one. The ranking used is "program
  counter first, then stores, newest step first". Measured on three witnesses on an earlier build of the split
  rules: `K10` 12 steps (10 on the base model), `H03` 21 (17), `H10` 59 (37). A second design (follow the store
  chains first) was not pursued once this one worked.
* One witness lemma (`H03`) first ran out of memory: the sequential search took a rule that can fire again and
  again (the Image repository re-signing its Snapshot) and followed it forever. Two conjuncts that bound those
  rules fixed it. Every witness and attack lemma was then checked for a bound on every looping rule.
* Tamarin's default heuristic (`--heuristic=s`) against the oracle on two short witnesses (attacks-and-witnesses model, `--stop-on-trace=SEQDFS`, 150 s cap, of which about 35 s are precomputation): `K10`: 10 steps in 45 s with the default heuristic, 10 steps in 56 s with the oracle; `H03`: 17 steps in 100 s with the default heuristic, 17 steps in 58 s with the oracle. The `Exec_*` and `Exec_Witness_*` lemmas carry the attribute `[heuristic=O "oracle.py"]`, so a run without `--heuristic` on the command line still uses the oracle; the plan passes the flag explicitly anyway. On short traces the two heuristics do equally well. The oracle is kept for all trace lemmas because the long update-cycle traces of round 1 were found with it and reproduce step for step (previous items).

**Oracle, all-traces part (helper lemmas).**

* Every oracle call logged by every pre-test run in this report was replayed through the shipped `oracle.py`: runs replayed: 110, oracle calls: 5717, mismatches: 0. A run that an earlier version of the oracle produced is therefore also what the shipped version produces.
* Oracle against Tamarin's default heuristic on the same lemma. On an earlier build of the split-ECU model, `H0_UniqueHandle` did not finish in 300 s (1.7 GiB) with the default heuristic; with the oracle it takes 14 steps. `H0_EcuOrigin` verifies either way, with 350 steps. On the shipped model, with a 200 s cap for the default heuristic (each run includes about 45 s of precomputation): `H4_RcOwn`: oracle 70 steps; default heuristic: no result within 200 s. `H3_RepoVersion`: oracle 74 steps; default heuristic: verified, 1206 steps, 89 s. `H2_DirRootStore`: oracle 63 steps; default heuristic: no result within 200 s.
* The four `Aux_*` lemmas are run with the default heuristic, as in rounds 1 and 2. On the split-ECU model they need exactly the round 1 step counts of the base model (2, 28, 8, 34).
* What the oracle ranks first in an all-traces proof was changed three times after a failed proof: adversary-knowledge goals that a source case drags along are ranked last in lemmas about state structure (`H3_RepoKeysPrev` then verified, 1180 steps); the lemma's own action at the earlier of two steps is deferred (`H3_RepoVersion`: 74 steps); goals at second-generation predecessor steps are left alone in the two program-counter lemmas.
* GHC option `-c` (compacting collection) cut the resident memory of exists-trace runs here to less than half (`Attack_PartialInstall_DirectorCompromise`: 451 MiB). It is not in the runner's flags, because memory is not the primary constraint on the 125 GiB campaign host and compaction adds runtime overhead. If a campaign run ends with `ghc-heap-limit`, `GHC_HEAP` is the knob.

**Helper statements changed because a proof attempt failed or a review found a counterexample.**

* `H3_RepoVersion` timed out three times in its first form. Cause: the contradiction "a third step lies between a
  producer and its consumer" needs the rule of the earlier step, and the proof enumerated all pairs of rules. The
  link lemmas (section 3 of `DOCS/LEMMA_DEPENDENCIES.md`) were introduced for this. With them: 74 steps.
* The first form of the link lemmas had four position alternatives in the conclusion and was too slow. Restated
  with a negated existential.
* `H5_ImageAuthorized` was false as first written (note N1 in `DOCS/MODELLING_NOTES.md`); it is now stated for
  proper image records.
* The compromise alternative of the `H2_*` lemmas was tightened to a key created as a repository Root key (note N2).

## 8. Harness tests

| # | Test | Result |
| --- | --- | --- |
| 1 | `bash -n` on the runner and all shell scripts; `python3 -m py_compile` on all Python files | no error |
| 2 | Static model checks, `tools/pretest/pretest_models.py` | all checks pass (section 3) |
| 3 | `tools/gen/regenerate_models.sh` | every generated file reproduced byte for byte |
| 4 | Parser against real Tamarin output: all 43 runs of rounds 1 and 2 (`tools/pretest/pretest_real_outputs.py`) | 0 mismatches in verdict, steps, exit code, peak RSS, wall time, stop reason |
| 5 | Coverage tool on the real trace graphs of rounds 1 and 2 | 55 of 76 rules; the 21 missing rules are exactly the 21 for which this package adds witnesses |
| 6 | Proof-status report on the records of rounds 1 and 2 | reproduces the audit's table: 5 lemmas PROVED (4 `Aux_*`, `Sec_ImageConfidentiality`), 1 FALSIFIED, 12 NO VERDICT |
| 7 | Oracle replay (`tools/pretest/pretest_oracle_replay.py`) | 698 calls, 0 mismatches; unknown lemma names get an empty ranking; all-traces lemma names get a complete ranking |
| 8 | Runner self-test with a fake prover, direct mode (`./run_campaign_100gb_6h.sh --selftest`) | 78 of 78 checks pass |
| 9 | The same through a mock `systemd-run` (clean environment, summary lines printed) | 79 checks pass; 3 checks that read the unit's real cgroup cannot pass with a mock and are expected to pass on a systemd-enabled host |
| 10 | Interrupts (`tools/pretest/pretest_interrupt.sh`): SIGINT and SIGTERM during a run | exit 130, no process left, no record written, the run is repeated on resume; a second runner in the same folder is refused (exit 3) |
| 11 | End to end with the real prover: the real runner on a copy of the package, nine plan entries, direct mode | see below |
| 12 | Archive round trip: unzip into an empty directory, then tests 1, 2, 3 and 8 again | passed; the unpacked tree is identical to the packed one |

The self-test covers: verified, falsified, analysis incomplete, time-out (exit 124), GHC heap limit (exit 251),
SIGKILL (exit 137), prover error, well-formedness success and findings, precomputation, `-D` flags, resume,
`RETRY_NO_VERDICT`, `ONLY`, and the three proof-status cases PROVED, CONDITIONAL and VOID.

Test 11, the rows the runner wrote to `SUMMARY.txt` (run on a copy with `GHC_HEAP=1500M THREADS=1 TIMEOUT_SEC=400`):

| run | track | verdict | steps | wall s | peak RSS MiB | GHC max residency MiB |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `h06_wf_split_ecu` | 01_hygiene | wf_ok |  | 249.01 | 187.0 | 48.1 |
| `h23_pre_split_ecu` | 01_hygiene | precomputed (deconstructions complete) |  | 61.67 | 837.8 | 296.2 |
| `h40_Aux_TimeKeySecrecy` | 01_hygiene | verified | 2 | 55.06 | 750.3 | 256.0 |
| `w10_Exec_Witness_A1_ClockTick` | 02_rule_witnesses | verified | 4 | 75.05 | 646.5 | 212.2 |
| `w18_Exec_Witness_K10_SecondaryReport` | 02_rule_witnesses | verified | 10 | 84.26 | 713.6 | 241.4 |
| `a04_Attack_StaleTime_Freeze` | 03_attacks | verified | 47 | 206.3 | 987.8 | 309.5 |
| `s20_Aux_TimeKeySecrecy` | 04_split_ecu_safety | verified | 2 | 158.16 | 864.4 | 302.7 |
| `s101_H0_CreatedOnce` | 04_split_ecu_safety | verified | 20 | 126.13 | 938.4 | 326.9 |
| `s203_Sec_NoImageRollback` | 04_split_ecu_safety | verified | 38 | 129.52 | 849.3 | 290.6 |

The preflight of that run passed both smoke checks with the real Tamarin and Maude. This test ran before two
later changes: helper run ids now carry the lemma name (`s101_H0_CreatedOnce` is `sh_H0_CreatedOnce`), and
`H0_CreatedOnce` was strengthened (39 steps now). The runner itself did not change afterwards; the report
builder did, and tests 4, 6, 8 and 9 were repeated after that.

`h06` is the only full well-formedness run with the derivation check that was done through the runner. Two
more configurations were checked with the same flags outside the runner. All three were made before the last
lemmas were added; the derivation check examines rules, and the rules did not change.

| model, configuration | result | wall s | peak RSS MiB |
| --- | --- | ---: | ---: |
| split_ecu (through the runner, `h06`) | no warning, derivation check completed | 249 | 187 |
| fidelity_fixed | no warning, derivation check completed | 697 | 160 |
| fidelity_fixed, `FRESH_TIME_ATTESTATION` | no warning, derivation check completed | 625 | 149 |

## 9. Not tested here

* **Real `systemd-run --user`, the kernel cgroup record, GNU time inside a unit.** The pre-test environment has no user service
  manager. Running `./run_campaign_100gb_6h.sh --selftest` on the campaign host exercises the real cgroup path with
  the fake prover in about a minute and fails loudly if an option, environment handoff, or output
  capture does not work there.
* **The RTS flags `-N4 -A64m -qn2 -M90G`.** Runs here used `-N1` and small heaps.
* **`h70`, `h71`** (`Sec_DirectorControlsPartial` with `--bound=22`): the round 2 trace needed 82.69 GiB.
* **The optional direct searches** (`a10`-`a12`, `s204`, `s207`, `s208`, `f_Obs_NoFreeze_WallClock`).
* **Plan entries without a result here: 132 of the 238 prove runs** (01_hygiene: 11, 02_rule_witnesses: 2, 03_attacks: 6, 04_split_ecu_safety: 41, 05_fidelity_fixes: 72).
* **Exists-trace lemmas among them** (a trace lemma that was never run can be unsatisfiable by mistake; these are the entries to watch): `w28_Exec_Witness_H17_ImageSnapshotUnchanged`, `w29_Exec_Witness_H16_ImageSnapshotReplaced`, `a01_Attack_Freeze_CachedImageSnapshot`, `a02_Attack_CrossVehicle_DirectorSnapshot`, `a03_Attack_BothRepositories`, `s01_Exec_FullUpdate`, `s02_Exec_PartialUpdate`, `s03_Exec_Delegation`, `s04_Exec_MultiRoleDelegation`, `s05_Exec_Encrypted`, `s10_Attack_Freeze_CachedImageSnapshot`, `s11_Attack_CrossVehicle_DirectorSnapshot`, `s12_Attack_PartialInstall_DirectorCompromise`, `f_Exec_PartialUpdate`, `f_Exec_FullUpdate`, `fF_Exec_PartialUpdate_FreshTime`, `fF_Exec_FullUpdate_FreshTime`, `fS_Attack_DirectorPlusApplicableSupplier`.
* **The derivation check** for the configurations of the new models other than the three in section 8.
* **Trace lemmas that were started here and did not finish.** `Attack_Freeze_CachedImageSnapshot` was stopped at 167 oracle steps with 66 goals open after 66 minutes; its search was not backtracking, it is simply a long two-cycle trace (`Exec_Witness_H17_ImageSnapshotUnchanged` builds a prefix of the same trace and was at 161 steps with 37 goals open when it was stopped). `Attack_CrossVehicle_DirectorSnapshot` was terminated twice by the pre-test memory limit, the second time after 19 minutes and 569 oracle calls. `Attack_BothRepositories` was stopped after 15 minutes and 653 oracle calls. `Attack_DirectorPlusApplicableSupplier` was stopped after 17 minutes. In the last three the search was backtracking: the lemma leaves the sequential search more choice than the witnesses do. They may still verify within six hours on the campaign host. If one ends without a verdict, the remedy is to add intermediate actions of the intended trace to the lemma in `tools/gen/lemmas_aw.py` or `fidelity_lemmas.py`, as the witnesses do, not to raise the cap.
* **`Exec_PartialUpdate_FreshTime` and `Exec_FullUpdate_FreshTime`** (`-D=FRESH_TIME_ATTESTATION`) are new and were not run. The helper lemmas of that configuration that are specific to it do verify here (section 5).

Every row of `tools/campaign_plan.psv` records the pre-test outcome for that lemma or
`[not run in pre-test]`.

## 10. The tested build and the shipped build

Lemmas were corrected and added during pre-testing (sections 5, 7 and 9), so the model files changed
several times. A result obtained on an earlier file counts only if nothing that the proof depends on changed.
This was checked per run, not assumed:

* For every result in this report, the theory Tamarin had loaded for that run (its `--output` file) was compared
  with a Tamarin rendering of the shipped model in the same `-D` configuration: the rules, the lemma's formula
  and quantifier, its induction flag, and the ordered list of reuse lemmas visible to it together with their
  formulas. Result: 110 of 110 identical.
* Every oracle call logged by those runs was replayed through the shipped `oracle.py` (section 7).
* Results for a lemma whose statement or visible helpers changed later were discarded and the lemma was run
  again, or it is listed as not run.

Tamarin is deterministic for these runs, so campaign runs reproduce the step counts in this report. Any
differing step count indicates either a different binary (compare the SHA-256 in
`00_preflight/environment.txt` against the Round 1 record) or a modified input file.
