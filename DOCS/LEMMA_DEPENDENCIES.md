# Helper lemmas and what each result rests on

This file is generated (`tools/gen/build_docs.py`) from the lemma tables and from the shipped models.

## 1. How to read a result

Tamarin assumes every visible `[reuse]` lemma when it proves a later lemma, and it does not check that
the reused lemma was proved. In the split-ECU and fidelity models each lemma hides, with
`[hide_lemma=...]`, every helper it is not meant to use. So the set of lemmas a proof may rely on is
written in the model, and `tools/model_info.py` reads it back from there.

- `verified` for a lemma is a proof only if every lemma it rests on (last column of the tables below,
  transitively) is `verified` in the same model with the same `-D` flags.
- After a campaign, `PROOF_STATUS.md` reports exactly this: PROVED, CONDITIONAL (a lemma it rests on is
  still open) or VOID (a lemma it rests on is falsified).
- `falsified` needs no helper: the counterexample is a trace of the model.
- The four original `Aux_*` lemmas are `[reuse]` and are not hidden anywhere, as in the original model.
  Every all-traces lemma after them therefore rests on them too. They are counted in the tables.
- Exists-trace lemmas (`Exec_*`, `Attack_*`) are placed before all reuse lemmas. No helper is in scope
  for them, and a trace they find is a trace whatever the helpers say.

## 2. Observer actions

All actions named `Obs_` were added by the refactoring. No restriction mentions them, so they do not
change which traces exist; they only give lemmas something to refer to. `<S>` ranges over the stores.

| action | meaning | emitted by |
| --- | --- | --- |
| `Obs_EcuCreated(eh, id, vin)` | the handle `eh` is provisioned for ECU `id` of vehicle `vin` | 2: D0 D1 |
| `Obs_Ecu(eh, id)` | a step of the ECU with handle `eh` and identifier `id` | 47 rules |
| `Obs_InCycle(eh, id, c)` | a step inside update cycle `c` (every step that does not start in phase `'idle'`) | 44 rules |
| `Obs_PcIn(eh, id, c, phase, data)` | program-counter content the step consumes | 47 rules |
| `Obs_PcOut(eh, id, c, phase, data, rank)` | program-counter content the step produces; `rank` is the position of the produced phase in the cycle, as a natural number | 49 rules |
| `Obs_RankIn(eh, c, rank)` | rank of the phase the step starts from (cycle-start steps: rank of `'idle'` with the new cycle) | 43 rules |
| `Obs_TsSnReset(eh, repo)` | a Root update that resets the Timestamp/Snapshot baselines (H04, H13) | 2: H04 H13 |
| `Obs_CycleTime(eh, id, c, t)` | the cycle's accepted time as carried in the program counter of a Director-phase step | 12: H02 H03 H04 H05 H06 H07 H08 H09 H10 K06 K07 K08 |
| `Obs_DtvSet(eh, id, c, d)` | the Director Targets check fixes the cycle's time and Director Targets view | 2: H08 H09 |
| `Obs_CycleTD(eh, id, c, d)` | that view as carried by an Image-phase step | 27 rules |
| `Obs_IcSet(eh, id, c, d, ic)` | the Image top-level Targets check fixes the Image metadata view `ic` | 1: H18 |
| `Obs_CycleIc(eh, id, c, ic)` | that view as carried by a resolution step | 17 rules |
| `Obs_Res(eh, id, c, d, tgt, rec, role)` | the record a resolution step currently holds for target ECU `tgt` | 15 rules |
| `Obs_Pass2Start(eh, id, c, d)` | the Primary starts resolving the Secondary's image (J12) | 1: J12 |
| `Obs_Read<S>(eh, fields)` | content of store `<S>` the step consumes | 14 actions, one per store |
| `Obs_<S>Store(eh, fields)` | content of store `<S>` the step produces (also emitted by D0/D1) | 14 actions, one per store |
| `Obs_Signed(m, k)` | an honest rule signs payload `m` with key `k` | 21 rules |
| `Obs_DirTargetsReleased(vin, v, tp)` | Director releases signed Targets payload `tp` (version `v`) for vehicle `vin` (F1-F3; round 5, R4-M1) | 3: F1 F2 F3 |
| `Obs_DirTargetsAccepted(x, c, tp)` | ECU `x` in cycle `c` accepts non-empty Director Targets payload `tp` (H08, H09, K06; round 5, R4-M1) | 3: H08 H09 K06 |
| `Obs_DirEmptyTargetsAccepted(x, c, tp)` | ECU `x` in cycle `c` accepts empty Director Targets payload `tp` (H10; round 5, R4-M1) | 1: H10 |
| `Obs_RepoInit(rh, R)` | repository `R` is set up with key-state handle `rh` | 2: B0 B1 |
| `Obs_RepoKeysPrev(rh, R, v, kR, kT, kS, kTs)` | key state of repository `R` (Root version `v`) a signing or rotation step consumes | 10: X0 X1 E0 E1 E2 E3 E4 F1 F2 F3 |
| `Obs_RepoKeys(rh, R, v, kR, kT, kS, kTs)` | key state it produces | 12: B0 B1 X0 X1 E0 E1 E2 E3 E4 F1 F2 F3 |

Additional observers of the fidelity model:

| action | meaning | emitted by |
| --- | --- | --- |
| `Obs_ClockInit(ck)` | the time source's clock is created | 1: A0 |
| `Obs_ClockStep(ck)` | a step that consumes the clock (tick or attestation) | 2: A1 A2 |
| `Obs_Clock(ck, t)` | clock value a step produces | 3: A0 A1 A2 |
| `Obs_TimeToken(eh, id, c, tok)` | with `-D=FRESH_TIME_ATTESTATION`: the fresh token the ECU creates at cycle start | 2: G1 G2 |
| `Obs_TimeAttestedFor(t, tok)` | with `-D=FRESH_TIME_ATTESTATION`: the time source attests time `t` for token `tok` | 1: A2 |

## 3. Three lemma shapes that keep the proofs small

A monotonicity property of a store ("the trusted Root version never decreases") is an induction over the
steps that touch the store. Stated naively, Tamarin must resolve where the store fact of the earlier step
came from, for every pair of rules, and the proof does not finish. Three shapes avoid this.

**Link lemma** (`H0_Link_<S>`, `H0_Link_Pc`, `H3_RepoKeysPrev`, `F4_ClockOrigin`). What a step reads was
produced by an earlier step, and no step that produces the same store lies between:

    All eh v #j. Obs_ReadRcOwn(eh, v) @ #j
      ==> Ex #p. Obs_RcOwnStore(eh, v) @ #p & #p < #j
            & not (Ex w #i. Obs_RcOwnStore(eh, w) @ #i & #p < #i & #i < #j)

It is proved once per store, directly from the fact that the store is an injective fact (created once
with a fresh handle, then only consumed and re-produced). No induction is needed.

**Functionality lemma** (`H0_Fun_<S>`, `H0_Fun_Pc`, `H3_Fun_RepoKeys`, `F4_Fun_Clock`). One step produces
one content per handle: two `Obs_<S>Store(eh, ...)` actions at the same step have equal arguments.

**Chain lemma in three-way form** (`H4_*`, `H3_RepoVersion`, `H5_Rank`, `F4_ClockMonotonic`), as in the
Yubikey example of the Tamarin book:

    All eh v w #i #j. Obs_RcOwnStore(eh, v) @ #i & Obs_RcOwnStore(eh, w) @ #j
      ==> (#i < #j & (v = w | v << w)) | #j < #i | #i = #j

It is proved by induction with the link and functionality lemmas in scope. The link lemma gives the
predecessor `#p` of `#j`; either `#i` is `#p` (functionality makes the contents equal, and the rule at `#j`
relates what it read to what it wrote) or `#i` lies before `#p` (induction hypothesis). The proof never
resolves a store premise and never looks at the rule of the earlier step.

## 4. Helper lemmas of the split-ECU model (106)

"uses" = helpers visible in its proof (everything else is hidden). "rests on" = number of lemmas the
result depends on transitively, including the `Aux_*` lemmas.

### H0. State structure of one ECU

Handles, links between consecutive steps on a store, one content per step.

| lemma | induction | uses | rests on | statement in words |
| --- | --- | --- | ---: | --- |
| `H0_EcuOrigin` | yes | - | 4 | Every step of an ECU handle is preceded by the provisioning of that handle. |
| `H0_CreatedOnce` | no | - | 4 | A handle is created by one provisioning step, for one ECU identifier and one vehicle. Together with H0_EcuOrigin: all steps of a handle carry the same ECU identifier. |
| `H0_UniqueHandle` | no | H0_EcuOrigin | 5 | One handle per ECU identifier (Unique ecu_id at provisioning). The original lemmas speak about identifiers; the stores are keyed by handles. |
| `H0_AuthorizedVin` | no | - | 4 | The Director authorises an ECU identifier only for the vehicle that owns it. |
| `H0_Link_Pc` | no | - | 4 | Program counter: the phase and data a step consumes were produced by the previous step of that ECU, and no other step of that ECU lies between. |
| `H0_Link_DirRoot` | no | - | 4 | Store DirRoot: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_ImgRoot` | no | - | 4 | Store ImgRoot: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_DirTsSn` | no | - | 4 | Store DirTsSn: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_ImgTsSn` | no | - | 4 | Store ImgTsSn: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_DirTgVer` | no | - | 4 | Store DirTgVer: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_ImgTgVer` | no | - | 4 | Store ImgTgVer: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_DelAVer` | no | - | 4 | Store DelAVer: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_DelBVer` | no | - | 4 | Store DelBVer: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_RcOwn` | no | - | 4 | Store RcOwn: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_OwnReport` | no | - | 4 | Store OwnReport: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_PeerReport` | no | - | 4 | Store PeerReport: what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_Time` | no | - | 4 | Store Time (round 4, for invariant I1): what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_Image` | no | - | 4 | Store Image (round 4, for invariant I1): what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Link_RcPeer` | no | - | 4 | Store RcPeer (round 4, for invariant I1): what a step reads was written (or left unchanged) by the previous step that touched this store, and no other such step lies between. |
| `H0_Fun_Pc` | no | - | 4 | A step emits Obs_PcOut once per handle. |
| `H0_Fun_DirRoot` | no | - | 4 | A step emits Obs_DirRootStore once per handle. |
| `H0_Fun_ImgRoot` | no | - | 4 | A step emits Obs_ImgRootStore once per handle. |
| `H0_Fun_DirTsSn` | no | - | 4 | A step emits Obs_DirTsSnStore once per handle. |
| `H0_Fun_ImgTsSn` | no | - | 4 | A step emits Obs_ImgTsSnStore once per handle. |
| `H0_Fun_DirTgVer` | no | - | 4 | A step emits Obs_DirTgVerStore once per handle. |
| `H0_Fun_ImgTgVer` | no | - | 4 | A step emits Obs_ImgTgVerStore once per handle. |
| `H0_Fun_DelAVer` | no | - | 4 | A step emits Obs_DelAVerStore once per handle. |
| `H0_Fun_DelBVer` | no | - | 4 | A step emits Obs_DelBVerStore once per handle. |
| `H0_Fun_RcOwn` | no | - | 4 | A step emits Obs_RcOwnStore once per handle. |

### H1. Keys and signatures

The four `Aux_*` secrecy lemmas restated so that they fire on open adversary-knowledge goals.

| lemma | induction | uses | rests on | statement in words |
| --- | --- | --- | ---: | --- |
| `H1_KU_TimeKey` | no | - | 4 | Aux_TimeKeySecrecy with a KU guard, so that it fires on open adversary-knowledge goals. |
| `H1_KU_RepoKey` | no | - | 4 | Aux_RepoKeySecrecy with a KU guard. |
| `H1_KU_DelegKey` | no | - | 4 | Aux_DelegKeySecrecy with a KU guard. |
| `H1_KU_EcuKey` | no | - | 4 | Aux_EcuKeySecrecy with a KU guard. |
| `H1_Sig_Root` | no | - | 4 | Signature origin for Root payloads: a signature the adversary knows was produced by a signing rule, or the adversary knew the key before. Documents the signing discipline; no other lemma of this campaign depends on it (they resolve the signature's sources directly). |
| `H1_Sig_Targets` | no | - | 4 | Signature origin for Targets payloads: a signature the adversary knows was produced by a signing rule, or the adversary knew the key before. Documents the signing discipline; no other lemma of this campaign depends on it (they resolve the signature's sources directly). |
| `H1_Sig_Snapshot` | no | - | 4 | Signature origin for Snapshot payloads: a signature the adversary knows was produced by a signing rule, or the adversary knew the key before. Documents the signing discipline; no other lemma of this campaign depends on it (they resolve the signature's sources directly). |
| `H1_Sig_Timestamp` | no | - | 4 | Signature origin for Timestamp payloads: a signature the adversary knows was produced by a signing rule, or the adversary knew the key before. Documents the signing discipline; no other lemma of this campaign depends on it (they resolve the signature's sources directly). |
| `H1_Sig_Time` | no | - | 4 | Signature origin for Time payloads: a signature the adversary knows was produced by a signing rule, or the adversary knew the key before. Documents the signing discipline; no other lemma of this campaign depends on it (they resolve the signature's sources directly). |
| `H1_Sig_Manifest` | no | - | 4 | Signature origin for Manifest payloads: a signature the adversary knows was produced by a signing rule, or the adversary knew the key before. Documents the signing discipline; no other lemma of this campaign depends on it (they resolve the signature's sources directly). |

### H3. Repository key state

How a repository's keys evolve across Root rotations.

| lemma | induction | uses | rests on | statement in words |
| --- | --- | --- | ---: | --- |
| `H3_RepoKeysPrev` | no | - | 4 | Link lemma for a repository's key set: the key set a repository rule consumes was produced by the previous rule of that repository, and no other one lies between. |
| `H3_Fun_RepoKeys` | no | - | 4 | A step emits Obs_RepoKeys once per repository. |
| `H3_RepoOrigin` | yes | H3_RepoKeysPrev | 5 | Every rule that consumes a repository's key set comes after the initialisation of that repository. |
| `H3_RepoUnique` | no | - | 4 | One key-set chain per repository name (OnlyOnce at initialisation). |
| `H3_RepoKeysOrigin` | yes | H3_RepoKeysPrev | 5 | The four keys a repository signs with are keys created for that repository and role. |
| `H3_RootKeys` | no | - | 4 | An honestly released Root lists exactly the repository's current public keys. |
| `H3_RepoVersion` | yes | H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique | 8 | The Root version of a repository never decreases. |
| `H3_RootReleaseStrict` | no | H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoVersion | 9 | Any earlier state has a version not above the version a later rule starts from; with Eq(v2, vp + 1) at a rotation this makes Root releases strictly increasing. |
| `H3_KeyCreatedOnce` | no | - | 4 | A repository key is created by one step, for one repository and one role (it is a fresh value). This is what identifies the repository of a rotation step whose Root key an ECU already trusts. |
| `H3_TsKeyHistory` | yes | H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique | 8 | If the Timestamp key of a repository differs between two states, the later key was created after the earlier state: a rotated-out key never comes back. |
| `H3_TsKeyCreated` | yes | H3_RepoKeysPrev | 5 | Every Timestamp key in a repository's key set was created at that step or earlier. Induction along the key state: a step either creates the key or inherits it from the previous state. |
| `H3_TsKeyCreatedBefore` | no | H3_KeyCreatedOnce, H3_TsKeyCreated | 7 | A Timestamp key in a repository's key set was created no later than that key set (corollary of H3_TsKeyCreated and H3_KeyCreatedOnce). |
| `H3_SnKeyHistory` | yes | H3_RepoKeysPrev, H3_Fun_RepoKeys, H3_RepoOrigin, H3_RepoUnique | 8 | If the Snapshot key of a repository differs between two states, the later key was created after the earlier state: a rotated-out key never comes back. |
| `H3_SnKeyCreated` | yes | H3_RepoKeysPrev | 5 | Every Snapshot key in a repository's key set was created at that step or earlier. Induction along the key state: a step either creates the key or inherits it from the previous state. |
| `H3_SnKeyCreatedBefore` | no | H3_KeyCreatedOnce, H3_SnKeyCreated | 7 | A Snapshot key in a repository's key set was created no later than that key set (corollary of H3_SnKeyCreated and H3_KeyCreatedOnce). |
| `H3_RepoKeysInit` | no | H3_RepoOrigin | 6 | Every key state of a repository handle is at or after the initialisation of that handle. |
| `H3_RepoHandleUnique` | no | H3_RepoUnique, H3_RepoKeysInit | 8 | All key states of one repository share its single handle (corollary of H3_RepoKeysInit and H3_RepoUnique). |
| `H3_RootVersionUnique` | no | H3_RepoUnique, H3_RootKeys, H3_RootReleaseStrict, H3_RepoKeysInit, H3_RepoHandleUnique | 13 | A repository releases each Root version at most once, with one key tuple. |
| `H3_RootOrder` | no | H3_RootKeys, H3_RepoVersion, H3_RepoHandleUnique | 12 | Strictly higher Root versions of a repository are released strictly later. |
| `H3_NoOldRootTsKey` | no | H3_RootKeys, H3_TsKeyHistory, H3_TsKeyCreatedBefore, H3_RepoHandleUnique, H3_RootOrder | 17 | Once a repository rotates its Timestamp key between Root versions v1 and v2, no later Root version v3 ever lists the rotated-out key again. |
| `H3_NoOldRootSnKey` | no | H3_RootKeys, H3_SnKeyHistory, H3_SnKeyCreatedBefore, H3_RepoHandleUnique, H3_RootOrder | 17 | Once a repository rotates its Snapshot key between Root versions v1 and v2, no later Root version v3 ever lists the rotated-out key again. |

### H2. Trusted Root and Snapshot contents of an ECU

What an ECU's Root store can hold: a released Root, or the key was compromised.

| lemma | induction | uses | rests on | statement in words |
| --- | --- | --- | ---: | --- |
| `H2_DirRootStore` | yes | H0_Link_DirRoot, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce | 10 | Store-write invariant: the trusted Director Root of an ECU is an honestly released Root, unless a Director Root key was compromised before. |
| `H2_ReadDirRoot` | no | H0_Link_DirRoot, H2_DirRootStore | 11 | Store-read corollary of H2_DirRootStore (via the link lemma; never applies to provisioning). |
| `H2_ImgRootStore` | yes | H0_Link_ImgRoot, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce | 10 | Store-write invariant: the trusted Image Root of an ECU is an honestly released Root, unless a Image Root key was compromised before. |
| `H2_ReadImgRoot` | no | H0_Link_ImgRoot, H2_ImgRootStore | 11 | Store-read corollary of H2_ImgRootStore (via the link lemma; never applies to provisioning). |
| `H2_ImgSnapshotStore` | yes | H0_Link_ImgTsSn, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadImgRoot | 13 | Store-write invariant: a cached Image Snapshot was released by the Image repository, unless the Image repository was compromised before. |
| `H2_ReadImgSnapshot` | no | H0_Link_ImgTsSn, H2_ImgSnapshotStore | 14 | Store-read corollary of H2_ImgSnapshotStore (used by the cached-Snapshot rule H17). |

### H5. One update cycle

What a step of a cycle knows was checked earlier in the same cycle.

| lemma | induction | uses | rests on | statement in words |
| --- | --- | --- | ---: | --- |
| `H5_CycleOrigin` | yes | - | 4 | Every step of a cycle is preceded by the start of that cycle. |
| `H5_CycleStartOnce` | no | - | 4 | An ECU starts a cycle with a given identifier once (restriction Unique on the cycle nonce). With this lemma a proof can use the start of a cycle without resolving which rule started it. |
| `H5_AcceptTimeUnique` | no | - | 4 | An ECU accepts exactly one time per cycle. |
| `H5_Rank` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce | 10 | Inside one cycle the phases of an ECU only move forward: a step that leaves the ECU at rank o precedes only steps that start at rank o or higher. |
| `H5_Contig` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_Pc, H0_Fun_Pc, H5_CycleOrigin, H5_CycleStartOnce | 10 | Cycles of one ECU do not interleave: a step strictly between two steps of a cycle leaves the ECU in that cycle. |
| `H5_CycleTime` | yes | - | 4 | The time a Director-phase step compares against is the time accepted in this cycle. |
| `H5_CycleTD` | yes | - | 4 | The time and the Director Targets view an Image-phase step works with were fixed by the Director Targets check of this cycle. |
| `H5_CycleIc` | yes | - | 4 | The Image metadata view a resolution step works with was fixed by the top-level Targets check of this cycle. |
| `H5_UsedSnapshotUnique` | no | H0_UniqueHandle, H5_Rank | 12 | An ECU accepts at most one Image Snapshot per update cycle, with one metadata-version list. |
| `H5_IcSnapshot` | no | H0_Link_Pc | 5 | The Snapshot version list fixed at Image top-level Targets verification (H18) is the one accepted by the Image Snapshot step of the same cycle. |
| `H5_Pass2` | yes | - | 4 | The Primary resolves the Secondary's image only after it matched its own image. |
| `H5_ExpireChecked` | no | H5_CycleTime, H5_CycleTD | 6 | Every expiry check of a cycle compares against the time accepted in that cycle. |
| `H5_InstallResolved` | no | H5_Pass2 | 5 | A full-verification install is preceded by the resolution of that image record. |
| `H5_DistributeResolved` | no | - | 4 | The Primary distributes only a proper image record <name, hash, <hardware, counter>> it resolved. |
| `H5_DirectorAuthorized` | no | H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot | 12 | The Director Targets view accepted by a full-verification ECU lists two records the Director authorised for one vehicle, unless the Director was compromised before. |
| `H5_DirectorAuthorized_Dist` | no | H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot | 12 | Form of H5_DirectorAuthorized with an unexpanded Primary slot, matching K02_Primary_SendToSecondary for Sec_PrimaryForwardIntegrity. |
| `H5_ImageAuthorized` | no | H1_KU_RepoKey, H1_KU_DelegKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadImgRoot, H5_CycleIc | 14 | A resolved image record (a proper record <name, hash, <hardware, counter>>) was authorised by a role of the Image repository, unless the Image repository was compromised before. The restriction to proper records matters: a compromised Director can list the placeholder <'none','none'>, which J03 'resolves' against the empty slot of an honest top-level Targets file. |
| `H5_DtvSetWrites` | no | - | 4 | The Director Targets check of a cycle leaves the baseline unchanged, and the baseline is not above the version it accepted (the check's own LessEq). |
| `H5_DtgNoWrite` | no | H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H5_Contig | 12 | Between the Director Targets check of a cycle and the install of the same cycle (the only steps with an Image-phase view that read the baseline) no step touches the Director Targets baseline: such a step is a step of this cycle (H5_Contig), and every rule that touches the baseline has a phase rank that contradicts H5_Rank. |
| `H5_DirTgVerStable` | no | H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_CycleTD, H5_DtvSetWrites, H5_DtgNoWrite | 17 | When a full-verification ECU installs, the Director Targets baseline is still the one the Director Targets check of this cycle compared against (nothing writes it in between). |
| `H5_PImgOrigin` | no | - | 4 | A partial-verification Secondary's image step comes after the Director Targets check that produced its program counter (K06, the only rule that outputs phase 'pImg'); that check left the baseline unchanged and not above the accepted version. |
| `H5_DtgNoWritePartial` | no | H0_EcuOrigin, H0_CreatedOnce, H5_Rank, H5_Contig | 12 | Between the partial Secondary's Director Targets check and its install no step touches the baseline. |
| `H5_DirTgVerStablePartial` | no | H0_Link_DirTgVer, H0_Fun_DirTgVer, H5_PImgOrigin, H5_DtgNoWritePartial | 16 | When a partial-verification Secondary installs, the baseline is still the one its Director Targets check compared against. |

### H4. Monotone baselines

Versions and counters stored by an ECU never decrease.

| lemma | induction | uses | rests on | statement in words |
| --- | --- | --- | ---: | --- |
| `H4_RcOwn` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_RcOwn, H0_Fun_RcOwn | 8 | The own release-counter floor of an ECU never decreases. |
| `H4_DirRootVer` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirRoot, H0_Fun_DirRoot | 8 | The trusted Director Root version of an ECU never decreases. |
| `H4_ImgRootVer` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgRoot, H0_Fun_ImgRoot | 8 | The trusted Image Root version of an ECU never decreases. |
| `H4_ImgTgVer` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTgVer, H0_Fun_ImgTgVer | 8 | The Image top-level Targets baseline never decreases. |
| `H4_DelAVer` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelAVer, H0_Fun_DelAVer | 8 | The delegated role A baseline never decreases. |
| `H4_DelBVer` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DelBVer, H0_Fun_DelBVer | 8 | The delegated role B1 and B2 baselines never decrease. |
| `H4_DirTsSn` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTsSn, H0_Fun_DirTsSn | 8 | The Director Timestamp and Snapshot baselines never decrease, except across a Root update that rotates the Timestamp or Snapshot key (which resets them, Standard 5.4.4.3 step 4). |
| `H4_ImgTsSn` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_ImgTsSn, H0_Fun_ImgTsSn | 8 | The Image Timestamp and Snapshot baselines never decrease, except across a Root update that rotates the Timestamp or Snapshot key (which resets them, Standard 5.4.4.3 step 4). |
| `H4_DirTgVerStep` | no | H5_DirTgVerStable, H5_DirTgVerStablePartial | 21 | No single step lowers the Director Targets baseline (the check steps leave it unchanged, H10 checks and writes in one step, the installs write the version the stability lemmas bound). |
| `H4_DirTgVer` | yes | H0_EcuOrigin, H0_CreatedOnce, H0_Link_DirTgVer, H0_Fun_DirTgVer, H4_DirTgVerStep | 22 | The Director Targets baseline never decreases. |

### H6. Version reports

Where stored and relayed reports come from.

| lemma | induction | uses | rests on | statement in words |
| --- | --- | --- | ---: | --- |
| `H6_OwnReportStore` | yes | H0_Link_OwnReport | 5 | Store-write invariant: the Primary's stored own report was produced by a report step. |
| `H6_ReadOwnReport` | no | H0_Link_OwnReport, H6_OwnReportStore | 6 | Store-read corollary of H6_OwnReportStore. |
| `H6_PeerReportStore` | yes | H0_Link_PeerReport | 5 | Store-write invariant: the stored Secondary report was produced by a report step, or the adversary knew its signature before the Primary stored it. |
| `H6_ReadPeerReport` | no | H0_Link_PeerReport, H6_PeerReportStore | 6 | Store-read corollary of H6_PeerReportStore. |
| `H1_Sig_Report` | yes | H6_ReadOwnReport, H6_ReadPeerReport | 10 | Signature origin for ECU version reports, including the reports a Primary relays in its manifest. |

### I3. Phase invariant (round 4)

Which kind of ECU can be in which phase; the induction lemmas behind invariant I3.

| lemma | induction | uses | rests on | statement in words |
| --- | --- | --- | ---: | --- |
| `I3_FullPhases` | yes | H0_Link_Pc | 5 | Invariant I3, full side: an ECU in a full-verification phase was provisioned as a Primary or as a full-verification Secondary. |
| `I3_PartialPhases` | yes | H0_Link_Pc | 5 | Invariant I3, partial side: an ECU in phase 'pTg' or 'pImg' was provisioned as a partial-verification Secondary. |

### Refactoring invariants I1-I3 (round 4)

Machine-checked forms of the invariants of `DOCS/REFACTORING_EQUIVALENCE.md`, section 3. They are
all-traces lemmas without `[reuse]`: nothing rests on them; each is a verification target of its own
(`si_*` on the split-ECU model, `f_I*` on the fidelity model).

| lemma | uses | rests on | statement in words |
| --- | --- | ---: | --- |
| `I1_PcSingle` | H0_Link_Pc | 5 | I1 for the program counter: the counter a step consumes was produced no earlier than any counter of the same ECU produced before that step. So at any time an ECU has one live EcuPc fact. |
| `I1_StoresSingle` | H0_Link_DirRoot, H0_Link_ImgRoot, H0_Link_DirTsSn, H0_Link_ImgTsSn, H0_Link_DirTgVer, H0_Link_ImgTgVer, H0_Link_DelAVer, H0_Link_DelBVer, H0_Link_RcOwn, H0_Link_OwnReport, H0_Link_PeerReport, H0_Link_Time, H0_Link_Image, H0_Link_RcPeer | 18 | I1 for the 14 stores: what a step reads from a store was written no earlier than any earlier write of that store of the same ECU. So at any time an ECU has one live fact per store. |
| `I3_DtgIsFull` | I3_FullPhases | 6 | The case of I3 that rule H10 relies on: only a Primary or a full-verification Secondary reaches the Director Targets check of the full verification. |
| `I3_PtgIsPartial` | I3_PartialPhases | 6 | The case of I3 that rule K06 relies on: only a partial-verification Secondary reaches phase 'pTg'. |
| `I2_NatStores` | - | 4 | I2 (generated from the rules): every value written to a store position that some rule reads as a natural number is one. |

## 5. Security and observation lemmas of the split-ECU model

The 14 original security/observation statements are unchanged; round 5 adds `Sec_NoMixAndMatch_JointTargets` (F5, R4-M2) and `Sec_FastForwardRecovery_RootKeyOnly` (N2-immune FFR exemption, R4-m10) directly on the Standard-faithful split-ECU model. "expected" is the hypothesis recorded in the plan.

| lemma | expected | helpers visible in its proof | rests on |
| --- | --- | --- | ---: |
| `Sec_InstallIntegrity` | verified | H0_AuthorizedVin, H5_CycleTD, H5_InstallResolved, H5_DirectorAuthorized, H5_ImageAuthorized | 23 |
| `Sec_CompromiseResilience` | verified | H0_AuthorizedVin, H5_CycleTD, H5_InstallResolved, H5_DirectorAuthorized, H5_ImageAuthorized | 23 |
| `Sec_NoRollback` | verified | H0_UniqueHandle, H4_DirRootVer, H4_ImgRootVer, H4_ImgTgVer, H4_DelAVer, H4_DelBVer, H4_DirTsSn, H4_ImgTsSn, H4_DirTgVer | 45 |
| `Sec_NoImageRollback` | verified | H0_UniqueHandle, H4_RcOwn | 10 |
| `Sec_NoFreeze` | falsified | none (only `Aux_*`) | 4 |
| `Sec_NoFreeze_CheckedInCycle` | verified | H5_AcceptTimeUnique, H5_ExpireChecked | 8 |
| `Sec_NoMixAndMatch` | verified | H0_UniqueHandle, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot, H2_ReadImgRoot, H2_ReadImgSnapshot, H5_Rank | 26 |
| `Obs_DirectorSnapshotVehicleBinding` | falsified | none (only `Aux_*`) | 4 |
| `Sec_DirectorControlsPartial` | falsified | none (only `Aux_*`) | 4 |
| `Sec_DirectorControlsPartial_HonestDirector` | verified | H0_AuthorizedVin, H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot | 13 |
| `Sec_FastForwardRecovery` | verified | H0_UniqueHandle, H3_RootVersionUnique, H3_NoOldRootTsKey, H3_NoOldRootSnKey, H2_DirRootStore, H2_ReadDirRoot, H2_ImgRootStore, H2_ReadImgRoot, H4_DirRootVer, H4_ImgRootVer | 39 |
| `Sec_ImageConfidentiality` | verified | none (only `Aux_*`) | 4 |
| `Sec_VersionReportAuthenticity` | verified | H1_KU_EcuKey, H1_Sig_Report | 12 |
| `Sec_PrimaryForwardIntegrity` | verified | H0_AuthorizedVin, H5_CycleTD, H5_DistributeResolved, H5_DirectorAuthorized_Dist, H5_ImageAuthorized | 22 |
| `Sec_NoMixAndMatch_JointTargets` | verified | H0_UniqueHandle, H5_CycleIc, H5_UsedSnapshotUnique, H5_IcSnapshot | 15 |
| `Sec_FastForwardRecovery_RootKeyOnly` | verified | H0_UniqueHandle, H3_RootVersionUnique, H3_NoOldRootTsKey, H3_NoOldRootSnKey, H2_DirRootStore, H2_ReadDirRoot, H2_ImgRootStore, H2_ReadImgRoot, H4_DirRootVer, H4_ImgRootVer | 39 |

The three lemmas expected to be falsified hide every helper, so the search for their counterexample
is not narrowed by anything except the `Aux_*` lemmas.

Round 5b (review finding R5-m4) additionally proves the verbatim payload-level
`Sec_DirectorTargetsVehicleBinding` theorem on the unhardened Standard-faithful split-ECU rules via the
companion theory `uptane_2_1_0_split_ecu_targets_binding.spthy` (`sTB_Sec_DirectorTargetsVehicleBinding`,
together with all 13 of its transitive dependencies `sTB_Aux_*` and `sTB_H*` in the same theory; visible
helpers: `H2_ReadDirRoot`, `H0_AuthorizedVin`, `H1_KU_RepoKey`, `H3_RepoKeysPrev`, `H3_RepoKeysOrigin`,
`H3_RootKeys`, `H3_KeyCreatedOnce`).

## 6. Fidelity model

`uptane_2_1_0_fidelity_fixed.spthy` contains all helpers of the split-ECU model with the same statements
(one exception below) and the same scoping, plus the clock helpers and the new lemmas. A helper must be
proved again in every configuration in which it is used: the plan repeats the helper runs per `-D` flag.

| lemma | configuration | kind | helpers visible in its proof (without `Aux_*`) | rests on |
| --- | --- | --- | --- | ---: |
| `F4_ClockOrigin` | every configuration | helper | none | 4 |
| `F4_ClockUnique` | every configuration | helper | none | 4 |
| `F4_Fun_Clock` | every configuration | helper | none | 4 |
| `F4_ClockMonotonic` | every configuration | helper | F4_ClockOrigin, F4_ClockUnique, F4_Fun_Clock | 7 |
| `Sec_DirectorTargetsVehicleBinding` | every configuration | security / observation | H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot | 12 |
| `Sec_DirectorEmptyTargetsVehicleBinding` | every configuration | security / observation | H1_KU_RepoKey, H3_RepoKeysPrev, H3_RepoKeysOrigin, H3_RootKeys, H3_KeyCreatedOnce, H2_ReadDirRoot | 12 |
| `Obs_NoFreeze_WallClock` | without `-D=FRESH_TIME_ATTESTATION` | security / observation | none | 4 |
| `F4_TokenFresh` | `-D=FRESH_TIME_ATTESTATION` | helper | none | 4 |
| `F4_AcceptedTimeAttested` | `-D=FRESH_TIME_ATTESTATION` | helper | H1_KU_TimeKey, F4_TokenFresh | 6 |
| `Sec_NoFreeze_WallClock` | `-D=FRESH_TIME_ATTESTATION` | security / observation | H5_AcceptTimeUnique, H5_ExpireChecked, F4_ClockOrigin, F4_ClockUnique, F4_ClockMonotonic, F4_AcceptedTimeAttested | 15 |
| `Sec_CompromiseResilience_TopLevelOrDisjointSupplier` | `-D=SEPARATE_SUPPLIER_COMPROMISE` | security / observation | H0_AuthorizedVin, H5_CycleTD, H5_InstallResolved, H5_DirectorAuthorized, H5_ImageAuthorized | 23 |

Statement that differs from the split-ECU model: with `-D=SEPARATE_SUPPLIER_COMPROMISE`, the helper
`H5_ImageAuthorized` has a third alternative (the record was resolved through a delegated role whose key was
compromised), because in that configuration a compromised supplier key no longer counts as a compromise of
the Image repository.

With `-D=OMIT_MANIFEST_NONCE_CHECK` and `-D=OMIT_RELEASE_COUNTER_CHECK` only the two `Attack_*` lemmas are
planned. These configurations remove a check on purpose; no security lemma is claimed for them.
