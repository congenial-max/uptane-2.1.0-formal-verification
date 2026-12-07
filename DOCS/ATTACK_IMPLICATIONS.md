# Why a verified attack lemma refutes the all-traces lemma

This file is generated (`tools/gen/build_docs.py` from `tools/gen/doc_attack_implications.md`).

Every `Attack_*` lemma is an `exists-trace` lemma. If Tamarin reports `verified`, it has built one
trace of the model that satisfies the lemma's formula. This note shows, lemma by lemma, that such a
trace is a counterexample to a named all-traces lemma: it satisfies that lemma's premises and
contradicts its conclusion. The argument uses only the two formulas, so it can be checked by
reading them side by side.

Two facts about the term order are used. For natural numbers `a << b` means "a is smaller than b",
so `a << b` and `b << a` cannot both hold, and `a << a` never holds.

The attack lemmas carry extra conjuncts ("only these cycle starts", "no compromise", and so on).
These only shape the trace that the search builds. They never remove behaviour from the model, and
several of them (zero compromises, nothing released for a vehicle) are part of the claim.

## Attacks on the unmodified rules (model `uptane_2_1_0_attacks_and_witnesses.spthy`)

The rules and restrictions of this model are byte-identical to `uptane_2_1_0_base.spthy`
(`tools/pretest/pretest_models.py` checks this). The same three lemmas marked (S) are also in the
split-ECU model, where they show the counterexamples on the refactored rules.

### 1. `Attack_Freeze_CachedImageSnapshot` refutes `Sec_NoFreeze` (S)

`Sec_NoFreeze`, second conjunct: for all values, `Install(vin, x, m, c, rec) @ i`,
`ExpireNotRechecked(x, c, repo, role, v, e) @ u` and `AcceptTime(x, c, t) @ a` imply `t << e`.

The attack trace contains `Install(vin, p, 'full', c2, rec)`,
`ExpireNotRechecked(p, c2, 'Image', 'Snapshot', snv, e)` and `AcceptTime(p, c2, t2)`, and it
satisfies `e = t2 | e << t2`. Take `x = p`, `m = 'full'`, `c = c2`, `repo = 'Image'`,
`role = 'Snapshot'`, `v = snv`, `t = t2`. All three premises hold. The conclusion would be
`t2 << e`. With `e = t2` that is `t2 << t2`; with `e << t2` it contradicts asymmetry. So the
conjunct is false in this trace.

The trace has no `CompromiseRepo` and no `CompromiseECU` action, and exactly one `ClockTick`: the
clock really advances past the expiry of the cached Image Snapshot, and in cycle `c2` the ECU accepts
the true time `t2` while trusting the same honest Image Timestamp (still unexpired at `t2` and still
listing the cached Snapshot whose expiry `e <= t2` is never re-checked on the `H17` cached-Snapshot
branch; review finding R4-e2).

**Round 4: the guided form.** In round 3 neither `a01` (original rules) nor `s10` (split-ECU rules)
found this trace within 6 h. Round 4 runs `Attack_Freeze_CachedImageSnapshot_Guided` instead: `a01g` on
`uptane_2_1_0_guided_traces.spthy` (the original rules, byte-identical to the base model) and `s10g` on
the split-ECU model. Its formula is the formula of `Attack_Freeze_CachedImageSnapshot` with more
existential variables and more conjuncts: which Director Targets file each cycle uses, when the Image
repository releases its Targets, Snapshot and Timestamp files, and when the two time attestations
happen. Write the original as `Ex X. Phi` and the guided form as `Ex X Y. Phi & Psi`.
`tools/gen/lemmas_r4.py` checks, when it builds the guided statement, that every variable of `X` and
every conjunct of `Phi` is kept unchanged. A trace with values for `X` and `Y` that make `Phi & Psi`
true makes `Phi` true with the same values for `X`, so a verified guided lemma is a trace of the
original lemma, and the argument above applies to it word for word: `a01g` refutes `Sec_NoFreeze` on
the original rules, `s10g` on the split-ECU rules. The pins only tell the search which trace to build.

**Three different freeze statements.** The models contain three properties with "freeze" in their
name, and they must not be confused (review finding C3):

| lemma | compares the expiry `e` with | which metadata | result |
| --- | --- | --- | --- |
| `Sec_NoFreeze_CheckedInCycle` | the time the ECU accepted in the cycle | metadata whose expiry the cycle checked (`Expire`) | proved in round 3 (`s205`). It restates the check `LessThan(%t, %e)` of the rules that emit `Expire`; it says nothing about metadata the cycle did not check |
| `Sec_NoFreeze`, conjunct 2 | the time the ECU accepted in the cycle | metadata the cycle used from a cache without checking its expiry again (`ExpireNotRechecked`: an unchanged Image Snapshot) | false: `a01g`, `s10g` |
| `Obs_NoFreeze_WallClock` / `Sec_NoFreeze_WallClock` | the time source's clock before the cycle started | metadata the cycle checked | false with the time protocol of the original model (section 7); proved with the token-bound attestation of `-D=FRESH_TIME_ATTESTATION`, which is a proposed hardening, not part of Uptane 2.1.0 |

### 2. `Attack_CrossVehicle_DirectorSnapshot` refutes `Obs_DirectorSnapshotVehicleBinding` (S)

The lemma: `Install(vin, x, m, c, rec) @ i` and `UsedSnapshot(x, c, 'Director', vin, sv, lst) @ u`
imply that `SnapshotReleased('Director', vin, sv, lst)` happened before `i`, or that
`CompromiseRepo('Director')` happened before `i`.

The attack trace contains `Install(vinA, sA, 'full', c, rec)` and
`UsedSnapshot(sA, c, 'Director', vinA, sv, lst)`. It states that there is no
`SnapshotReleased('Director', vinA, sv, lst)` at any time and no `CompromiseRepo` at any time.
With `vin = vinA`, `x = sA`, `m = 'full'` the premises hold and both disjuncts of the conclusion
are false.

### 3. `Attack_BothRepositories` (with `-D=NO_REPO_BOUND`) refutes `Sec_CompromiseResilience`

The lemma: `Install(vin, x, 'full', c, rec) @ i` implies an earlier
`AuthorizeImage('Director', vin, x, rec)` or an earlier `AuthorizeImage('Image', role, 'any_ecu', rec)`.

The attack trace contains `Install(vin, x, 'full', c, rec)` and states that there is no
`AuthorizeImage` action of any kind at any time. Both disjuncts are false.

The trace leaks one Director key and one Image key, so it has both `CompromiseRepo('Director')` and
`CompromiseRepo('Image')`. The restriction `Bound_OneRepository` forbids exactly this, which is why
the lemma must be run with `-D=NO_REPO_BOUND`. The result says: `Sec_CompromiseResilience` depends
on the bound, as intended; it does not say the bounded lemma is false.

### 4. `Attack_PartialInstall_DirectorCompromise` refutes `Sec_DirectorControlsPartial` (S)

The lemma: `Install(vin, x, 'partial', c, rec) @ i` implies an earlier
`AuthorizeImage('Director', vin, x, rec)`.

The attack trace contains `Install(vin, s, 'partial', c, rec)` and no `AuthorizeImage` action at
all. The conclusion is false. The trace has one `CompromiseKey('Director', 'Targets', kd)`. The
companion lemma `Sec_DirectorControlsPartial_HonestDirector` adds "or the Director was compromised
before" and is expected to hold.

### 5. `Attack_StaleTime_Freeze` (audit finding F4)

No lemma of the original model states the property this trace violates; that gap is the finding.
The trace contains `TargetsReleased('Director', vin, v)`, then `ClockTick(tNow)`, then
`AcceptTime(s, c, tOld)`, `Expire(s, c, 'Director', 'Targets', v, e)` and
`Install(vin, s, 'partial', c, rec)`, with `tOld << e` and `e << tNow`, and no compromise.
So the Secondary installs from a Director Targets file whose expiry `e` the time source's clock had
already passed (`e << tNow`) before the Secondary accepted a time. `Sec_NoFreeze` and
`Sec_NoFreeze_CheckedInCycle` hold in this trace, because they compare `e` with the accepted time
`tOld`, and `tOld << e`.

The fidelity model states the missing property as `Obs_NoFreeze_WallClock`; see section 7.
Uptane 2.1.0 requires only that the current time come from "a secure source" (5.4.2.2; 5.4 says "ECUs
SHALL have a secure source of time") and names no protocol. The trace is therefore not a violation of a
SHALL; it shows what a time source without request binding allows. The token-bound attestation of the
fidelity model (F4) is a proposed hardening.

### 6. `Attack_CrossVehicle_EmptyDirectorTargets` (audit finding F7)

The trace contains two provisioned vehicles with `vinA != vinB`, a
`TargetsReleased('Director', vinB, v)`, and for the Secondary `sA` of vehicle A the two actions
`NoNewUpdates(sA, c, 'Director_Targets_empty')` and `TrustMetadata(sA, 'Director', 'Targets', v, k)`
at the same step. It states that there is no `TargetsReleased('Director', vinA, w)` for any `w` and
no compromise. So an ECU of vehicle A accepted, and committed the version of, a Director Targets
file although the Director never released any Targets file for vehicle A.

The fidelity model states the violated property as `Sec_DirectorEmptyTargetsVehicleBinding`
(second conjunct, with `s = sA`, `vin = vinA`): since round 5 (R4-M1), both F7 binding theorems
bind the full signed Director Targets payload `tp` via `Obs_DirTargetsReleased(vin, v, tp)` and
`Obs_DirTargetsAccepted(x, c, tp)` / `Obs_DirEmptyTargetsAccepted(x, c, tp)` rather than only the
version number `v`. Notably, round 5b (review finding R5-m4) establishes that **image-bearing**
Director Targets are already payload-bound to the vehicle on the unhardened Standard-faithful rules
(`sTB_Sec_DirectorTargetsVehicleBinding`, because H08, H09 and K06 match the recipient ECU ID and
`Unique(<'ecu_id', ...>)` plus `!Inventory` uniquely determine the vehicle). Both `a05` and the
stronger same-version negative control below (`s13`) show that **empty** Director Targets (H10,
which carry no ECU identifiers) fail vehicle binding on the unhardened rules; in the fidelity model
H08, H09, H10 and K06 compare the vehicle identifier, closing the empty-Targets gap
(`f_Sec_DirectorEmptyTargetsVehicleBinding`).

Standard 5.2.3.1 requires the Director to put a vehicle identifier into Targets metadata without images
"in order to avoid a replay attack". None of the eight steps of 5.4.4.6 makes an ECU compare it, so the
original model, which does not compare it either, follows the text. The comparison of the fidelity model
(F7, in H08, H09, H10 and K06) is a proposed hardening that closes the empty-Targets replay 5.2.3.1
names; it is not an existing SHALL. For Targets files with images it checks more than 5.2.3.1 asks for
(and is redundant under globally unique ECU identifiers, R5-m4).

### 6b. `Attack_CrossVehicle_EmptyDirectorTargets_SameVersion` (`s13`, round 5 / R4-M1)

A stronger negative control on the UNHARDENED split-ECU rules with ZERO compromises: the Director
honestly releases empty Targets `tpA` (version `v`) for vehicle A AND empty Targets `tpB` (the exact
same version `v`, with `tpA != tpB` because the payloads embed `vinA != vinB`) for vehicle B.
Vehicle A's Primary `pA` accepts vehicle B's payload `tpB` at rule H10
(`Obs_DirEmptyTargetsAccepted(pA, cA, tpB)`, `TrustMetadata(pA, 'Director', 'Targets', v, pkT)` and
`NoNewUpdates(pA, cA, 'Director_Targets_empty')`).

A version-only binding statement (`TargetsReleased('Director', vinA, v)`) was spuriously satisfied by
this trace (both vehicles had a version-`v` release, even though `pA` accepted vehicle B's payload
`tpB` rather than `tpA`; wording fixed in R5-e3); the round-5 payload-level theorem
`Sec_DirectorEmptyTargetsVehicleBinding` (first conjunct, for `p = pA`) detects and prevents it
(requiring `Obs_DirTargetsReleased(vinA, v, tpB)`, which never occurs).

## Attacks in the fidelity model (`uptane_2_1_0_fidelity_fixed.spthy`)

### 7. `Attack_WallClock_StaleAttestation` refutes `Obs_NoFreeze_WallClock` (default configuration)

`Obs_NoFreeze_WallClock`: `Install(vin, x, m, c, rec) @ i`, `Expire(x, c, repo, role, v, e) @ u`,
`CycleStart(x, c) @ s`, `ClockTick(tc) @ k` and `k < s` imply `tc << e`.

The attack trace contains `Install(vin, s, 'partial', c, rec)`,
`Expire(s, c, 'Director', 'Targets', v, e)`, `CycleStart(s, c) @ st`, `ClockTick(tNow) @ k` with
`k < st`, and `e << tNow`. The premises hold with `tc = tNow`; the conclusion `tNow << e`
contradicts `e << tNow`.

With `-D=FRESH_TIME_ATTESTATION` the same statement is named `Sec_NoFreeze_WallClock` and is
expected to hold: an attestation then carries a token the ECU created when it started the cycle,
so it cannot predate the cycle.

### 8. `Attack_DirectorPlusApplicableSupplier` (with `-D=SEPARATE_SUPPLIER_COMPROMISE`, finding F8)

The trace contains `Install(vin, x, 'full', c, rec)`, no `AuthorizeImage` action at all and no
`CompromiseRepo('Image')`. It therefore refutes, in that configuration, both
`Sec_CompromiseResilience` (neither authorisation exists) and the Image conjunct of
`Sec_InstallIntegrity` (no Image authorisation and no Image repository compromise).

The compromises in the trace are Director keys and one delegated key
(`CompromiseSupplier(rA, pkA)`), and the record was resolved through that supplier's role
(`ImageMetadataResolved(x, c, x, rec, rA)`). The repaired statement
`Sec_CompromiseResilience_TopLevelOrDisjointSupplier` has a third disjunct for exactly this case
and is expected to hold.

In the original model this trace does not exist: rule Y1 emits `CompromiseRepo('Image')` for a
delegated key, and `Bound_OneRepository` then forbids combining it with a Director key.

### 9. `Attack_ManifestReplay_NoNonceCheck` (with `-D=OMIT_MANIFEST_NONCE_CHECK`, finding F6)

The trace has one `ManifestSent(vin, p, c)` and two different steps with
`ManifestAccepted(vin, p, s)` that both carry `DirectorAcceptReport(vin, p, n, inst, ind)` for the
same nonce `n`. In the unablated model both steps would carry `UseNonce(p, n)`, and the
restriction `Director_NonceUsedOnce` makes two such steps equal. So the trace exists only because
the check was removed: the check is what prevents the replay.

### 10. `Attack_SameMetadata_ImageRollback_NoReleaseCounter` (with `-D=OMIT_RELEASE_COUNTER_CHECK`, finding F6)

The trace contains `Install(vin, s, 'partial', cs1, <f, h1, <w1, r1>>) @ i1` and
`Install(vin, s, 'partial', cs2, <f, h2, <w2, r2>>) @ i2` with `i1 < i2` and `r2 << r1`, and no
compromise. `Sec_NoImageRollback` requires `r1 = r2 | r1 << r2` for such a pair; `r2 << r1`
contradicts both alternatives. So without the release-counter comparison the lemma is false; with it it
holds (proved in round 3 on the split-ECU model, `s203`). Round 3 also stated
`Sec_NoImageRollback_SameFilename` (the same pair with one file name); it is implied by
`Sec_NoImageRollback` and was dropped in round 4.

## What a missing result means

If an `Attack_*` run ends without a verdict (time or memory cap), nothing follows: the
counterexample was not built, and the all-traces lemma is neither refuted nor proved. The direct
searches (`a10`-`a12`, `s204`, `s207`, `s208`, `f_Obs_NoFreeze_WallClock`) ask Tamarin to find a
counterexample to the all-traces lemma without help. In round 4 they are in the optional plan
(`./run_campaign_100gb_6h.sh --include-optional`), together with the unguided `a01`, `w29` and `s10`
that the guided forms replace. A `falsified` there agrees with the attack lemma; no verdict there is
expected for the deep traces and changes nothing.

## Guided witnesses and non-vacuity (rounds 4–5)

The same construction as above gives witnesses whose trace is a trace of a round-3 lemma:
`Exec_Witness_H16_ImageSnapshotReplaced_Guided` (`w29g` on the original rules, `sw_*` and `f_*` runs on
the refactored ones) keeps every conjunct of `Exec_Witness_H16_ImageSnapshotReplaced`, including that
the Image repository releases no Targets file, and pins the Snapshot and Timestamp releases of the two
cycles. `Exec_Witness_TwoInstallsSameEcu` (`w31`, and on the refactored models) shows two installs on
one ECU with equal release counters (`r1 = r2`), no compromise, no ablation (`C22`).

Round 5 (review finding R4-m2) adds three further non-vacuity and tightness witnesses:

* `Exec_Witness_UpgradeSameEcu` (`w32`, `sw_Exec_Witness_UpgradeSameEcu`, `f_Exec_Witness_UpgradeSameEcu`):
  two installs on a **partial-verification Secondary** (`K07_PartialSecondary_Install_Plain`) with strictly
  increasing release counter (`r1 << r2`) and distinct image hashes (`not (h1 = h2)`), zero compromise,
  and no ablation — establishing non-vacuity of the strict-upgrade branch of `Sec_NoImageRollback` and
  `Sec_NoRollback` (scope note, R5-m5: witnesses a partial-verification Secondary upgrade only, not a
  full-verification ECU upgrade).
* `Exec_Witness_H04_DirRootUpdateRotateTsSn_Honest` (`w33`, `sw_Exec_Witness_H04_DirRootUpdateRotateTsSn_Honest`,
  `f_Exec_Witness_H04_DirRootUpdateRotateTsSn_Honest`): a compromise-free execution of rule `H04`
  (honest Director Root rotation from v1 to v2 rotating the Timestamp and Snapshot keys).
* `Exec_Witness_FastForwardRecovery_RootCompromise` (`sw_Exec_Witness_FastForwardRecovery_RootCompromise`):
  tightness witness showing that once the initial Director Root key is compromised (`Y0`), an adversary
  can use the leaked Root key to forge both Root rotations (`H04` v1→v2 and v2→v3, without an honest `X1`
  rotation; scope note, R5-m5) and re-enable an old Timestamp key, exercising the Root-compromise
  exemption of `Sec_FastForwardRecovery` / `Sec_FastForwardRecovery_RootKeyOnly`.

`Exec_PartialUpdate_FreshTime_ClockTick` (`fF_Exec_PartialUpdate_FreshTime_ClockTick`) is a run of the
token-bound time protocol in which the clock has advanced once before the install.
