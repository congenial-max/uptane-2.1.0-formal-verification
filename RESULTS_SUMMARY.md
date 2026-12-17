# Results of the campaign (round 5)

Generated 2026-12-06 22:49:36 UTC by `tools/build_final_reports.py` from `by_lemma/*/verdict.txt`, the plan and the models.
Nothing here is typed by hand. Details: `PROOF_STATUS.md` (every lemma and configuration), `VERDICTS_TABLE.md`
(every run), `RECHECK_RESOURCE_TABLE.md` (per-proof re-check memory tiers), `DOCS/AUDIT_TRACEABILITY_MATRIX.md`
(findings and their outcome).

## Runs

Active plan: 441 runs, 441 with a record (falsified 1, precomputed (deconstructions complete) 12, verified 410, wf_ok 14, wf_warnings 4). Optional plan: 11 runs, 0 with a record.
Deviations from the recorded expectation: 0.

## Security and observation theorems (separated by model & threat scope)

Standard-faithful Uptane 2.1.0 results, unbounded (`-D=NO_REPO_BOUND`) per-repository results, and
hardened/fidelity-model results are reported separately and never lumped into a single count (R4-M2).

### A. Standard-faithful Uptane 2.1.0 model (under §4.2 adversary bounds) (14 distinct theorems PROVED; 15 PROVED rows of 16 listed)

Rules faithful to Uptane Standard 2.1.0 (`uptane_2_1_0_base.spthy`, its split-ECU refactoring `uptane_2_1_0_split_ecu.spthy`, and companion `uptane_2_1_0_split_ecu_targets_binding.spthy` adding `Sec_DirectorTargetsVehicleBinding` on byte-identical Standard-faithful rules [R5-m4]; default configuration with `Bound_OneRepository` and `Bound_OneECUPerVehicle`; no F4/F7 hardening and no N1-N3 changes).

| model | configuration | lemma | status | run |
| --- | --- | --- | --- | --- |
| uptane_2_1_0_base.spthy | default | `Sec_DirectorControlsPartial` | FALSIFIED (bounded SEQDFS counterexample; only the `falsified` verdict is claimed) | `h70_bound22_seqdfs_Sec_DirectorControlsPartial` |
| uptane_2_1_0_base.spthy | default | `Sec_ImageConfidentiality` | PROVED | `h60_Sec_ImageConfidentiality` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_InstallIntegrity` | PROVED | `s200_Sec_InstallIntegrity` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_CompromiseResilience` | PROVED | `s201_Sec_CompromiseResilience` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_NoRollback` | PROVED | `s202_Sec_NoRollback` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_NoImageRollback` | PROVED | `s203_Sec_NoImageRollback` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_NoFreeze_CheckedInCycle` | PROVED | `s205_Sec_NoFreeze_CheckedInCycle` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_NoMixAndMatch` | PROVED | `s206_Sec_NoMixAndMatch` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_DirectorControlsPartial_HonestDirector` | PROVED | `s209_Sec_DirectorControlsPartial_HonestDirector` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_FastForwardRecovery` | PROVED | `s210_Sec_FastForwardRecovery` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_ImageConfidentiality` | PROVED | `s211_Sec_ImageConfidentiality` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_VersionReportAuthenticity` | PROVED | `s212_Sec_VersionReportAuthenticity` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_PrimaryForwardIntegrity` | PROVED | `s213_Sec_PrimaryForwardIntegrity` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_NoMixAndMatch_JointTargets` | PROVED | `s214_Sec_NoMixAndMatch_JointTargets` |
| uptane_2_1_0_split_ecu.spthy | default | `Sec_FastForwardRecovery_RootKeyOnly` | PROVED | `s215_Sec_FastForwardRecovery_RootKeyOnly` |
| uptane_2_1_0_split_ecu_targets_binding.spthy | default | `Sec_DirectorTargetsVehicleBinding` | PROVED | `sTB_Sec_DirectorTargetsVehicleBinding` |

### B. Standard-faithful model without `Bound_OneRepository` (`-D=NO_REPO_BOUND`) (5 distinct theorems PROVED; 5 PROVED rows of 5 listed)

Per-repository theorems re-proved on `uptane_2_1_0_split_ecu.spthy` with `-D=NO_REPO_BOUND` (dropping the §4.2 one-repository bound; `Bound_OneECUPerVehicle` remains active; review finding R4-m1).

| model | configuration | lemma | status | run |
| --- | --- | --- | --- | --- |
| uptane_2_1_0_split_ecu.spthy | NO_REPO_BOUND | `Sec_InstallIntegrity` | PROVED | `sNRB_Sec_InstallIntegrity` |
| uptane_2_1_0_split_ecu.spthy | NO_REPO_BOUND | `Sec_NoImageRollback` | PROVED | `sNRB_Sec_NoImageRollback` |
| uptane_2_1_0_split_ecu.spthy | NO_REPO_BOUND | `Sec_DirectorControlsPartial_HonestDirector` | PROVED | `sNRB_Sec_DirectorControlsPartial_HonestDirector` |
| uptane_2_1_0_split_ecu.spthy | NO_REPO_BOUND | `Sec_VersionReportAuthenticity` | PROVED | `sNRB_Sec_VersionReportAuthenticity` |
| uptane_2_1_0_split_ecu.spthy | NO_REPO_BOUND | `Sec_PrimaryForwardIntegrity` | PROVED | `sNRB_Sec_PrimaryForwardIntegrity` |

### C. Hardened / fidelity-model theorems (`uptane_2_1_0_fidelity_fixed.spthy`) (6 distinct theorems PROVED; 6 PROVED rows of 6 listed)

Results on `uptane_2_1_0_fidelity_fixed.spthy`, which adds proposed hardening (F7 always on; F4 behind `-D=FRESH_TIME_ATTESTATION`), N1-N3 hygiene (F9 always on), and supplier-compromise separation (F8 behind `-D=SEPARATE_SUPPLIER_COMPROMISE`). These are NOT claims about unmodified Uptane 2.1.0.

| model | configuration | lemma | status | run |
| --- | --- | --- | --- | --- |
| uptane_2_1_0_fidelity_fixed.spthy | default | `Sec_FastForwardRecovery` | PROVED | `f_Sec_FastForwardRecovery` |
| uptane_2_1_0_fidelity_fixed.spthy | default | `Sec_DirectorTargetsVehicleBinding` | PROVED | `f_Sec_DirectorTargetsVehicleBinding` |
| uptane_2_1_0_fidelity_fixed.spthy | default | `Sec_DirectorEmptyTargetsVehicleBinding` | PROVED | `f_Sec_DirectorEmptyTargetsVehicleBinding` |
| uptane_2_1_0_fidelity_fixed.spthy | default | `Sec_NoMixAndMatch_JointTargets` | PROVED | `f_Sec_NoMixAndMatch_JointTargets` |
| uptane_2_1_0_fidelity_fixed.spthy | FRESH_TIME_ATTESTATION | `Sec_NoFreeze_WallClock` | PROVED | `fF_Sec_NoFreeze_WallClock` |
| uptane_2_1_0_fidelity_fixed.spthy | SEPARATE_SUPPLIER_COMPROMISE | `Sec_CompromiseResilience_TopLevelOrDisjointSupplier` | PROVED | `fS_Sec_CompromiseResilience_TopLevelOrDisjointSupplier` |

## Traces (exists-trace lemmas: attacks, witnesses, non-vacuity)

| run | lemma | model | verdict |
| --- | --- | --- | --- |
| `a02_Attack_CrossVehicle_DirectorSnapshot` | `Attack_CrossVehicle_DirectorSnapshot` | uptane_2_1_0_attacks_and_witnesses.spthy | verified |
| `a03_Attack_BothRepositories` | `Attack_BothRepositories` | uptane_2_1_0_attacks_and_witnesses.spthy | verified |
| `a04_Attack_StaleTime_Freeze` | `Attack_StaleTime_Freeze` | uptane_2_1_0_attacks_and_witnesses.spthy | verified |
| `a05_Attack_CrossVehicle_EmptyDirectorTargets` | `Attack_CrossVehicle_EmptyDirectorTargets` | uptane_2_1_0_attacks_and_witnesses.spthy | verified |
| `a06_Attack_PartialInstall_DirectorCompromise` | `Attack_PartialInstall_DirectorCompromise` | uptane_2_1_0_attacks_and_witnesses.spthy | verified |
| `a01g_Attack_Freeze_CachedImageSnapshot_Guided` | `Attack_Freeze_CachedImageSnapshot_Guided` | uptane_2_1_0_guided_traces.spthy | verified |
| `s11_Attack_CrossVehicle_DirectorSnapshot` | `Attack_CrossVehicle_DirectorSnapshot` | uptane_2_1_0_split_ecu.spthy | verified |
| `s12_Attack_PartialInstall_DirectorCompromise` | `Attack_PartialInstall_DirectorCompromise` | uptane_2_1_0_split_ecu.spthy | verified |
| `s10g_Attack_Freeze_CachedImageSnapshot_Guided` | `Attack_Freeze_CachedImageSnapshot_Guided` | uptane_2_1_0_split_ecu.spthy | verified |
| `s13_Attack_CrossVehicle_EmptyDirectorTargets_SameVersion` | `Attack_CrossVehicle_EmptyDirectorTargets_SameVersion` | uptane_2_1_0_split_ecu.spthy | verified |
| `f_Attack_WallClock_StaleAttestation` | `Attack_WallClock_StaleAttestation` | uptane_2_1_0_fidelity_fixed.spthy | verified |
| `fS_Attack_DirectorPlusApplicableSupplier` | `Attack_DirectorPlusApplicableSupplier` | uptane_2_1_0_fidelity_fixed.spthy | verified |
| `fN_Attack_ManifestReplay_NoNonceCheck` | `Attack_ManifestReplay_NoNonceCheck` | uptane_2_1_0_fidelity_fixed.spthy | verified |
| `fR_Attack_SameMetadata_ImageRollback_NoReleaseCounter` | `Attack_SameMetadata_ImageRollback_NoReleaseCounter` | uptane_2_1_0_fidelity_fixed.spthy | verified |

Witness and executability lemmas: 91 of 91 verified.

## Refactoring invariants I1-I3

- `sh_I3_FullPhases` (uptane_2_1_0_split_ecu.spthy): PROVED
- `sh_I3_PartialPhases` (uptane_2_1_0_split_ecu.spthy): PROVED
- `si_I1_PcSingle` (uptane_2_1_0_split_ecu.spthy): PROVED
- `si_I1_StoresSingle` (uptane_2_1_0_split_ecu.spthy): PROVED
- `si_I3_DtgIsFull` (uptane_2_1_0_split_ecu.spthy): PROVED
- `si_I3_PtgIsPartial` (uptane_2_1_0_split_ecu.spthy): PROVED
- `si_I2_NatStores` (uptane_2_1_0_split_ecu.spthy): PROVED
- `f_I3_FullPhases` (uptane_2_1_0_fidelity_fixed.spthy): PROVED
- `f_I3_PartialPhases` (uptane_2_1_0_fidelity_fixed.spthy): PROVED
- `f_I1_PcSingle` (uptane_2_1_0_fidelity_fixed.spthy): PROVED
- `f_I1_StoresSingle` (uptane_2_1_0_fidelity_fixed.spthy): PROVED
- `f_I3_DtgIsFull` (uptane_2_1_0_fidelity_fixed.spthy): PROVED
- `f_I3_PtgIsPartial` (uptane_2_1_0_fidelity_fixed.spthy): PROVED
- `f_I2_NatStores` (uptane_2_1_0_fidelity_fixed.spthy): PROVED

## Rule coverage (default configurations; see `RULE_COVERAGE_FIDELITY_MODEL.txt` for `-D` switches)

- uptane_2_1_0_base.spthy            rule coverage: 76 of 76 witnessed -> RULE_COVERAGE_REPORT.txt
- uptane_2_1_0_split_ecu.spthy       rule coverage: 76 of 76 witnessed -> RULE_COVERAGE_SPLIT_MODEL.txt
- uptane_2_1_0_fidelity_fixed.spthy  rule coverage: 76 of 76 witnessed -> RULE_COVERAGE_FIDELITY_MODEL.txt

## Runs without a verdict (0)

none

