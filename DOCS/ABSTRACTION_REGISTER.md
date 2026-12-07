# Abstraction register

This file is generated (`tools/gen/build_docs.py` from `tools/gen/doc_abstraction_register.md`); round 4
review finding C10, expanded in rounds 5–6 for review findings R4-m1, R4-m4, R4-m5, R5-m6, R6-m1, R6-m5 and R6-m8.

Every place where the models are narrower or different from Uptane Standard 2.1.0, with the clause of the
Standard it concerns, where it sits in the model, and what it means for the results. Quotations are from
the official Uptane Standard 2.1.0 specification (`https://uptane.org/papers/uptane-standard.2.1.0.pdf`,
also shipped as `uptane-standard.2.1.0.pdf` in the archive root and verified by `SHA256SUMS`; R6-m5). "Base" is `uptane_2_1_0_base.spthy` and every model with its
rules (`attacks_and_witnesses`, `guided_traces`, and by the forward-simulation argument of
`REFACTORING_EQUIVALENCE.md` the split-ECU model); "fidelity" is `uptane_2_1_0_fidelity_fixed.spthy`.

Kinds: **abstraction** (the model is smaller than the Standard; results say nothing about what is left
out), **bound** (a restriction that excludes adversaries the Standard also excludes), **hardening** (a
change in the fidelity model that the Standard does not require; it is a proposal, never a SHALL),
**ablation** (a switch that removes a check on purpose), **artefact** (a corner of the model that the
Standard does not have).

## 1. Adversary (Standard 4.2)

4.2 assumes an attacker who can intercept and modify network traffic outside and inside the vehicle,
can "compromise and control either a Director repository or Image repository server, and any keys
stored on that repository, but not both", and can "compromise either a Primary ECU or a Secondary ECU,
but not both in the same vehicle".

**Theorem scope (R4-m1).** Every default-configuration theorem on `base`, `split_ecu` and `fidelity_fixed`
is proved under both §4.2 bounds (`Bound_OneRepository` and `Bound_OneECUPerVehicle`). In round 5, five
per-repository theorems (`Sec_InstallIntegrity`, `Sec_NoImageRollback`,
`Sec_DirectorControlsPartial_HonestDirector`, `Sec_VersionReportAuthenticity`, and
`Sec_PrimaryForwardIntegrity`) are additionally proved on `split_ecu` with `-D=NO_REPO_BOUND` (`sNRB_*`),
establishing that they hold even when both repositories are compromised (`Bound_OneECUPerVehicle` remains
active in every configuration, so the untouched round-1 comment "whatever is compromised" on
`Sec_NoImageRollback` in `uptane_2_1_0_base.spthy` is scoped to `Bound_OneECUPerVehicle` and `Aux_TimeKeySecrecy`).
`Sec_CompromiseResilience` strictly requires `Bound_OneRepository`, as confirmed by `a03`.

| # | kind | in the model | effect on results |
| --- | --- | --- | --- |
| A1 | faithful | every message goes over `In`/`Out` (Dolev-Yao): outside and inside the vehicle alike | none |
| A2 | bound | restriction `Bound_OneRepository`: no trace has both `CompromiseRepo('Director')` and `CompromiseRepo('Image')` | the 4.2 bound. `-D=NO_REPO_BOUND` drops it: `a03` refutes `Sec_CompromiseResilience`, whereas `sNRB_*` prove five per-repository theorems without it (R4-m1) |
| A3 | bound | restriction `Bound_OneECUPerVehicle`: no trace compromises the Primary and the Secondary of one vehicle | the 4.2 bound; active in every configuration |
| A4 | abstraction | a storage leak of a repository (Y2, Y3) and, in the base model, the leak of a delegated (supplier) key (Y1) emit `CompromiseRepo(..)` | a supplier key leak counts as an Image repository compromise; `Bound_OneRepository` then forbids "Director plus supplier" adversaries. The fidelity switch `-D=SEPARATE_SUPPLIER_COMPROMISE` (F8) separates them: `fS_Attack_DirectorPlusApplicableSupplier`, `fS_Sec_CompromiseResilience_TopLevelOrDisjointSupplier` |
| A5 | abstraction | the time source's signing key is never leaked (`Aux_TimeKeySecrecy`) | no result covers a compromised time server |
| A6 | abstraction | ECU compromise (Y4, round 5 / R4-m5) leaks the ECU's private signing and decryption keys (`!EcuSigKey`, `!EcuEncKey` -> `Out(<~k, ~ek>)`) and emits `CompromiseECU`, while honest protocol rules for that ECU handle remain enabled and state memory is not arbitrarily rewritten | models key compromise / message forgery on behalf of a compromised ECU (and enables decrypting confidential images addressed to it), not arbitrary replacement of ECU firmware or bypassing of an honest ECU's own verification state machine |

## 2. Metadata, thresholds and keys (Standard 5.2.3.1, 5.4.4.6 step 3)

| # | kind | in the model | effect on results |
| --- | --- | --- | --- |
| M1 | abstraction | one key per top-level role of each repository: every signature threshold of Root, Targets, Snapshot and Timestamp is 1 (5.4.4.6 step 3 checks "the threshold of unique keys specified in the relevant metadata file") | a single leaked key compromises its role. No result says anything about thresholds above 1 |
| M2 | abstraction | delegations are fixed at repository set-up (B1): one single-role delegation A and one multi-role delegation B with agreement threshold 1 or 2 (5.4.4.8) | no result about other delegation trees, terminating flags beyond the modelled ones, or path patterns beyond `DelegationApplies` |
| M3 | abstraction | keys are revoked only by Root rotation (X0 keeps, X1 rotates the Timestamp and Snapshot keys; Root N+1 signed by the Root keys of N and N+1). Honest `X0` rotates `(kR, kT)` together and `X1` rotates `(kR, kS, kTs)` together (R6-m8) | no result about revoking a single key without a Root rotation, standalone `kTs` rotation, or Root version increments that keep `kR` fixed |
| M4 | abstraction | one hash function, perfect hashing and signatures; an image is `h(~b)`; length is not modelled separately from the hash. `In(~b)` in `K00`–`K08` (and `In(~tok)` in `A2` under `-D=FRESH_TIME_ATTESTATION`) are fresh-atom input patterns (R6-m8) | as usual for symbolic models; fresh-atom input patterns exclude structured tuples as image binaries or time tokens without restricting the Dolev-Yao adversary's ability to generate fresh atoms |
| M5 | faithful / hardening | 5.2.3.1: "If there are no images included in the Targets metadata from the Director repository, then the metadata SHALL include a vehicle identifier in order to avoid a replay attack." The Director's empty Targets carry the vehicle identifier in every model. Base: no ECU compares it (`vinF` free in H08, H09, H10, K06), see `a05` and `s13`. Fidelity F7 adds the comparison in H08, H09, H10 and K06. Note that partial-verification Secondaries (`K06`–`K08`) do not process empty Director Targets (`H10` requires full-verification phase `'dTg'`) or Director Root rotation/expiry checks (R6-m8) | F7 is **hardening**: no step of 5.4.4.6 compares the vehicle identifier, so the base model is the conforming one. Round 5b (R5-m4) proves that **image-bearing** Director Targets are already payload-bound to the vehicle on the unhardened Standard-faithful rules (`sTB_Sec_DirectorTargetsVehicleBinding`) because H08, H09 and K06 match the recipient ECU ID and `Unique(<'ecu_id', ...>)` (V5) plus `!Inventory` uniquely bind each ECU ID to its vehicle. Thus the F7 cross-vehicle replay gap is strictly the **empty-Targets case (H10)** (`a05`, `s13`), closed by F7 (`f_Sec_DirectorEmptyTargetsVehicleBinding`) |
| M6 | artefact | the empty-slot placeholder `<'none','none'>` can be "resolved" by J02/J03 (N1); delegated role names can equal `'Root'`, `'Targets'`, `'Snapshot'`, `'Timestamp'` (N2); a cycle can be named `'none'` (N3) | closed in the fidelity model by F9 (`DOCS/MODELLING_NOTES.md`). In round 5 (R4-m10), `Sec_FastForwardRecovery` is proved both on N2-closed `fidelity_fixed` (`f_Sec_FastForwardRecovery`) and with a Root-key-only exemption on `split_ecu` (`s215`). The base and split rules keep N1–N3 so they stay faithful to rounds 1–2 |
| M7 | abstraction | OEM image release (C0–C2, round 5 / R4-m5) is trusted: rules `C0`, `C1`, `C2` create fresh image bytes `~b` with monotone release counters and publish `!Released($fn, ~b, $hw, %rc, class)` | models an honest OEM build/release pipeline supplying well-formed public or confidential images; compromise of the OEM build system prior to repository signing is outside the Uptane §4.2 threat model |
| M8 | abstraction | `[no_derivcheck]` typing assumptions J3/J4 on five rules (`E0`–`E2`, `G0`, `G1`; rounds 5/5b / R4-m4, R4-m5, R5-m7): `E0`–`E2` match delegation public keys `pk(~kA)`, `pk(~kB1)`, `pk(~kB2)`; `G0` and `G1` match incoming/stored Secondary version reports with typed shape `In(<RP, <pk(~kx), sign(RP, ~kx)>>)` and image hash `h(~bx)` so precomputation finishes without partial deconstructions | `E0`–`E2` read internal `!ImgDelegations` configuration only. In `G0`, the pattern restricts what a Primary stores from the network to structurally valid `<pk(~kx), sign(RP, ~kx)>` reports with hashed image digests (rather than arbitrary malformed garbage bytes), even though the Primary does not verify the signature against an inventory key before forwarding to the Director (who verifies in `F0`). Track 1 runs `h03`, `h03b`, `h03c` and `h03d` (`-D=FRESH_TIME_ATTESTATION`) strip `[no_derivcheck]` across `base`, `split_ecu` and `fidelity_fixed` and confirm Tamarin flags ONLY `E0, E1, E2, G0, G1` and zero other rules |
| M9 | abstraction | image encryption (Standard 5.2.3, 5.4.4.6; round 5b / R5-m6): confidential images use symbolic hybrid encryption (`senc(~bS, ~kk)` with `aenc(~kk, pkEncS)` wrapped inside `<'enc', h(ct), ...>`) with a fresh symmetric key `~kk` per Director release (`F2`), decrypted in `K05` (full Secondary) and `K08` (partial Secondary); only the Secondary image slot is encrypted. `K05` and `K08` verify the post-decryption plaintext hash `h(~bS)` rather than the ciphertext hash `hC` (whereas the Primary checks `h(ct)` in `K01`; R6-m8) | models confidentiality of Secondary firmware images against network/Image-repository eavesdroppers (`Sec_ImageConfidentiality`, `h60`, `s211`); does not model symmetric cipher modes, padding/malleability, Secondary-side ciphertext-hash verification, key reuse across releases, or encrypted Primary images |

## 3. Director (Standard 5.3.2.1)

| # | kind | in the model | effect on results |
| --- | --- | --- | --- |
| D1 | faithful | 5.3.2.1 step 3: the Director checks the manifest signature against the Primary's ECU key and each Secondary's report against that Secondary's key (rule F0) | none |
| D2 | faithful / ablation | 5.3.2.1 step 4 (a SHOULD): the Director drops a report whose nonce was used before (`UseNonce`, restriction `Director_NonceUsedOnce`). `-D=OMIT_MANIFEST_NONCE_CHECK` removes the check | `fN_Attack_ManifestReplay_NoNonceCheck` shows the replay the check prevents |
| D3 | abstraction | 5.3.2.1 step 5: dependency resolution is out of scope of the Standard; the Director releases any record the environment chooses | no result about which images a correct Director should choose |

## 4. Time (Standard 5.4, 5.4.2.2, 5.4.4.2 step 1)

5.4: "ECUs SHALL have a secure source of time. An OEM/Uptane implementer can use any external source
of time that is demonstrably secure." 5.4.2.2: "The Primary SHALL load the current time from a secure
source." Neither names a protocol.

| # | kind | in the model | effect on results |
| --- | --- | --- | --- |
| T1 | abstraction | one time source with a monotone clock (A0, A1) that signs attestations `<'time_attestation', t>` on request (A2); an attestation is not bound to a request, so it can be replayed later | the freeze lemmas of the original model compare expiry with the ACCEPTED time. `a04` (stale attestation) and `f_Attack_WallClock_StaleAttestation` show that the wall-clock property fails with this time protocol |
| T2 | hardening | fidelity `-D=FRESH_TIME_ATTESTATION` (F4): the ECU creates a fresh token per cycle, the time source signs it with the time (`A2` matches fresh-atom input `In(~tok)`, excluding structured tuples as tokens without constraining adversary `Fr` generation; R6-m8), and the ECU accepts only its own token | **hardening**, not a requirement of 2.1.0. `fF_Sec_NoFreeze_WallClock` is the wall-clock property under it (clock ticks before `CycleStart`; ticks mid-cycle are not constrained); `fF_Exec_PartialUpdate_FreshTime_ClockTick` shows a run in which the clock has advanced |
| T3 | abstraction | every ECU is time-capable (the 5.4.3 step 1 exemption is not modelled) and never moves its clock backwards | no result about ECUs without a clock |

## 5. Vehicle topology and repositories (Standard 5.4.2, 5.4.4.2)

| # | kind | in the model | effect on results |
| --- | --- | --- | --- |
| V1 | abstraction | a vehicle is one Primary and one Secondary (D0: full-verification Secondary, D1: partial verification). 5.4.2 allows several Primaries and any number of Secondaries | no result about vehicles with more ECUs; the Director Targets file has exactly two image slots |
| V2 | abstraction | 5.4.4.2 "assumes the basic Uptane case: there are only two repositories (Director and Image)". So does the model; repository mapping metadata is not modelled | as in the Standard's own procedure |
| V3 | faithful | 5.4.4.2: full verification by the Primary (SHALL) and, optionally, a Secondary; partial verification (5.4.4.1) by the other Secondary kind. A partial-verification Secondary (`K06`–`K08`) does not process empty Director Targets (`H10` requires full-verification phase `'dTg'`) and does not run Director Root rotation or Director Root expiry checks (R6-m8) | none for full-verification ECUs; results on empty Director Targets (`H10`) and Director Root rotation apply to full-verification ECUs only |
| V4 | abstraction | trusted offline vehicle provisioning (Standard 5.4.1, 5.4.2; round 5b / R5-m6): rules `D0` and `D1` provision each vehicle atomically with fresh handles, initial Root v1 metadata for both repositories, authentic ECU signing/decryption keys, initial firmware (`%1`) and the Director's persistent `!Inventory` entry | assumes out-of-band factory provisioning succeeds without adversary interference; provisioning-time key substitution or rogue ECU registration is outside scope |
| V5 | abstraction | global uniqueness and singleton restrictions (`Unique`, `OnlyOnce`; round 5b / R5-m6): `OnlyOnce` enforces single initialization of Time Source (`A0`), Director (`B0`), and Image Repository (`B1`); `Unique` enforces globally unique VINs (`<'vin', $vin>`), globally unique ECU identifiers across all vehicles (`<'ecu_id', $ecuP>`, `<'ecu_id', $ecuS>`), unique cycle/report nonces (`<'nonce', x, c>`), and unique per-filename release counters (`C0`, `<'release_counter', $fn>`) | excludes duplicate VINs or shared ECU identifiers across distinct vehicles (matching Standard Section 5.3.2.2 (Inventory Database), which requires unique vehicle and ECU identifiers; `uptane_2_1_0_base.spthy:1412`); notably, `Unique(<'ecu_id', ...>)` is the assumption under which image-bearing Director Targets are already vehicle-bound on the unhardened Standard-faithful rules (`sTB_Sec_DirectorTargetsVehicleBinding`, R5-m4) |

## 6. ECU checks (Standard 5.4.3.4, 5.4.4.2, 5.4.4.3, 5.4.4.6)

| # | kind | in the model | effect on results |
| --- | --- | --- | --- |
| E1 | faithful / ablation | 5.2.3.1.1 (SHOULD: include a release counter in image metadata) and 5.4.3.4 step 5 (SHALL: "Check that the release counter of the image in the previous metadata, if it exists, is less than or equal to the release counter in the latest metadata"). The model gives every image a release counter and always compares (J12, K00, K01, K03-K05, K07, K08); OEM rules `C0`–`C2` track counters per filename (`RelCtr`), whereas each ECU maintains a single global scalar floor (`%rcOwn`/`%rcPeer`) and allows replacing an image with a different hash (`h1 != h2`) at an equal counter (`r1 = r2`; R6-m8). `-D=OMIT_RELEASE_COUNTER_CHECK` removes the ECU comparison while release counters remain in metadata | two distinct conformance cases (R6-m1): an implementation that omits release counters from metadata altogether conforms to 5.2.3.1.1 (SHOULD) and is vulnerable to the rollback of `fR_Attack_SameMetadata_ImageRollback_NoReleaseCounter`; omitting the ECU comparison while release counters exist in metadata (`-D=OMIT_RELEASE_COUNTER_CHECK`) violates 5.4.3.4 step 5 ("SHALL ... if it exists"). The ablation separates the two cases to measure the guarantee provided by the ECU check |
| E2 | faithful | 5.4.4.2 steps 4 and 8: Timestamp/Snapshot unchanged, so the ECU skips the download (H07, H17) | witnessed by `w28` and the `Exec_Witness_H07_*`/`H17_*` runs |
| E3 | faithful | 5.4.4.6 steps 2, 4, 5, 6, 7: version equals the Snapshot's (Image Targets, full verification), no rollback of the version, expiry later than the accepted time, no delegations in Director Targets, every ECU identifier once (two slots) | step 5 compares with the accepted time (T1) |
| E4 | abstraction | 5.4.4.6 step 1 (download at most Z bytes) and step 8 (listed ECU identifiers present in the vehicle) are given by the model's structure (fixed message shapes, two slots) | endless-data attacks are outside the model |
| E5 | faithful | 5.4.4.6 has no step that compares the vehicle identifier of Director Targets (see M5) | finding F7: image-bearing Targets are already vehicle-bound via ECU-ID uniqueness (`sTB_Sec_DirectorTargetsVehicleBinding`, R5-m4); the gap is strictly empty Director Targets (`H10`, `a05`, `s13`), where the fidelity check is proposed hardening |
| E6 | artefact | 5.4.4.3 step-ordering divergence (`H04_ECU_DirRoot_Update_TsSnRotated`, `uptane_2_1_0_base.spthy:756–771`; `H13_ECU_ImgRoot_Update_TsSnRotated`, `uptane_2_1_0_base.spthy:896–911`): Uptane 2.1.0 §5.4.4.3 executes step 3 (check expiration of the latest Root metadata) before step 4 (delete cached Timestamp and Snapshot metadata if Timestamp and/or Snapshot keys rotated). The model instead resets the cached Timestamp/Snapshot store and emits `DeleteTsSn` inside the Root-update loop (`H04`, `H13`) before exiting the loop for the final Root expiry check (`H02_ECU_DirRoot_Done`, `H11_ECU_ImgRoot_Done`) | preserves safety soundness: on every cycle with a net Timestamp/Snapshot key rotation (including all honest-Root rotations) whose final Root passes `H02`/`H11`, the ECU enters the Timestamp/Snapshot phase with the same post-step-4 state as strict §5.4.4.3 ordering; if the cycle aborts before `H02`/`H11` (e.g., an expired final Root triggering `Z0_ECU_Abort`), no image is installed, Targets version floors (`%tgvP`, `%tgvT`, `%pvA`, `%pvB1`, `%pvB2`) and release-counter floors (`%rcOwn`, `%rcPeer`) remain intact, and eager deletion forces fresh Timestamp/Snapshot download and re-verification under the rotated keys (while relaxing Timestamp/Snapshot version baselines to `%1`, consistent with `DeleteTsSn` in `Sec_NoRollback`) rather than weakening any safety check. Post-abort cached state differs from strict §5.4.4.3 ordering in leaving cached Timestamp and Snapshot already cleared (`'nosnap'`, `'nolist'` for Image Snapshot listings, and `%tsvP`/`%snvP`, plus Director `%ltvP`, reset to `%1`) after a step-3 abort, whereas strict §5.4.4.3 aborts at step 3 prior to step-4 deletion |

## 7. Availability and progress

| # | kind | in the model | effect on results |
| --- | --- | --- | --- |
| P1 | abstraction | all lemmas are trace properties. The adversary can always drop or delay a message; nothing forces a cycle to finish | no result about denial of service, slow-retrieval detection (5.4: "All ECUs SHALL monitor the download speed") or liveness. The `Exec_*` and witness lemmas only show that runs exist |
| P2 | abstraction | at most the bounded numbers of cycles, releases and rotations that a lemma's trace needs; universal lemmas hold for traces of any length | none for the universal lemmas |
