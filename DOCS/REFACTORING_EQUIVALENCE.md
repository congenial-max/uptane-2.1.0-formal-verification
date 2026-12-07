# Split-ECU refactoring: why the two models have the same traces

`models/uptane_2_1_0_split_ecu.spthy` is generated from `models/uptane_2_1_0_base.spthy` by
`tools/gen/gen_split.py`. This note states exactly what changed, what is checked by a program, and
what is argued on paper. It ends with the per-rule table the generator produced.

**Status of the claim (updated round 5, review finding R4-m6).** The two directions of trace inclusion
between `base` and `split_ecu` have different logical requirements:

* **Universal safety transfer (`split_ecu` → `base`, forward simulation):** To transfer any `all-traces`
  security theorem proved on `split_ecu` back to `base`, it suffices that every trace of `base` is
  (after adding `Obs_` actions) a trace of `split_ecu` (`Traces(base) ⊆ π(Traces(split_ecu))`). This
  forward simulation (section 4, first direction) holds **directly by rule relaxation** because every
  split ECU rule consumes a strict subset of the state patterns of the corresponding `base` rule; it
  **does not require invariants `I1`–`I3`**.
* **Backward direction (`base` ← `split_ecu`) and full trace equivalence:** To move an `exists-trace`
  witness or attack found on `split_ecu` back to `base` (and to establish equality of trace sets,
  `Traces(base) = π(Traces(split_ecu))`), the backward simulation (section 4, second direction) uses
  invariants `I1`–`I3`. Tamarin proves `I1`–`I3` on both `split_ecu` and `fidelity_fixed` (section 3).
  Section 6 lists the evidence that does not rely on the paper argument at all.

The simulation argument itself is argued on paper and backed by mechanical checks of its premises
(`tools/pretest/pretest_models.py`, `tools/gen/gen_split.py`, and Tamarin well-formedness); it is not
formalised inside a meta-level proof assistant.

## 1. What changed

Original model: the whole state of one ECU is one linear fact

    Ecu(~eh, ecuId, cycle, phase, data, St)
    St = <%tm, inst, <%rcOwn, %rcPeer>, dR, dM, iR, iM, reps>

Split model: the same information in one program-counter fact and up to 14 store facts, all keyed
by the same fresh handle `~eh`:

| fact | content | component of `St` |
| --- | --- | --- |
| `EcuPc(~eh, ecuId, cycle, phase, data)` | program counter | (the first five arguments of `Ecu`) |
| `EcuTime(~eh, %tm)` | last accepted time | 1 |
| `EcuImage(~eh, inst)` | installed image and its record | 2 |
| `EcuRcOwn(~eh, %rc)`, `EcuRcPeer(~eh, %rc)` | release-counter floors | 3 |
| `EcuDirRoot(~eh, %rv, pkR, pkT, pkS, pkTs, %re)` | trusted Director Root | 4 (`dR`) |
| `EcuDirTsSn(~eh, %tsv, %snv, snInfo, %ltv)` | Director Timestamp and Snapshot baselines | 5 (`dM`, fields 1-4) |
| `EcuDirTgVer(~eh, %tgv)` | Director Targets version baseline | 5 (`dM`, field 5; or `<'tgp', %tgv>`) |
| `EcuImgRoot(~eh, ...)` | trusted Image Root | 6 (`iR`) |
| `EcuImgTsSn(~eh, %tsv, %snv, snInfo, lst)` | Image Timestamp and Snapshot baselines | 7 (`iM`, fields 1-4) |
| `EcuImgTgVer(~eh, %tv)` | Image top-level Targets baseline | 7 (`iM`, field 5) |
| `EcuDelAVer(~eh, %va)`, `EcuDelBVer(~eh, %vb1, %vb2)` | delegated Targets baselines | 7 (`iM`, fields 6-8) |
| `EcuOwnReport(~eh, rep)`, `EcuPeerReport(~eh, rep)` | stored version reports | 8 (`reps`) |

Which ECU owns which stores follows the original initial states in D0 and D1:

| ECU kind | `St` in the original | stores in the split model |
| --- | --- | --- |
| Primary | all eight components | all 14 |
| full-verification Secondary | `reps = 'na'` | 12 (no report stores) |
| partial-verification Secondary | `dM = <'tgp', %v>`, `iR = iM = reps = 'na'` | 6: Time, Image, RcOwn, RcPeer, DirRoot, DirTgVer |

Every one of the 47 ECU rules (G0-G2, H00-H18, J00-J12, K00-K10, Z0) had exactly one `Ecu` premise
and one `Ecu` conclusion with the same handle. The generator replaces them as follows.

* `EcuPc` always replaces the first five arguments, as premise and as conclusion.
* A store is kept as premise and conclusion (**w**) when its content in the conclusion differs
  from the premise.
* A store is kept as premise and conclusion with the same content (**r**) when one of its
  variables is used anywhere else in the rule (another premise, an action, a conclusion, the
  program counter) or is shared with another store's pattern.
* Every other store is not mentioned by the rule.

All other premises, all conclusions other than `Ecu`, and all actions are copied unchanged. New
actions are appended; every new action name starts with `Obs_`, and no restriction mentions an
`Obs_` action. D0 and D1 create the stores instead of the two `Ecu` facts. The 27 other
rules are copied; 16 of them get `Obs_` actions appended (signing and key-state
observers).

## 2. What a program checks

Checked on the shipped files by `tools/pretest/pretest_models.py` (run it at any time with
`python3 tools/pretest/pretest_models.py .`; it compares the split model with the base model):

1. Both models have the same 76 rule names.
2. The 11 restrictions are textually identical (default configuration and `-D=NO_REPO_BOUND`).
3. The 24 original lemma statements are textually identical.
4. In every rule the original actions are present, in the original order, and every added action
   starts with `Obs_`.
5. Every rule outside the ECU block has the original premises and conclusions.
6. In every ECU rule and in D0/D1, the premises and conclusions other than `Ecu` / `EcuPc` / store
   facts are the original ones.
7. Each of the 47 ECU rules consumes exactly one `EcuPc`; no `Ecu(` fact is left.
8. **Forward-simulation side condition (rounds 5b–6, review findings R5-m3, R6-m3):** across all 47 ECU rules, every
   mention of a kind-specific store (`DirTsSn`, `ImgRoot`, `ImgTsSn`, `ImgTgVer`, `DelAVer`, `DelBVer`,
   `OwnReport`, `PeerReport` — 27 occurrences in total) syntactically excludes every ECU kind that omits
   that store: for `DirTsSn` (4 occurrences: `H04`–`H07`), a partial-verification Secondary holds the
   2-tuple `<'tgp', %v>` in `dM` (not `'na'`), whereas every `base` rule mentioning `DirTsSn` matches
   `dM` as a 5-tuple `<%tsv, %snv, snInfo, %ltv, %tgv>`, which cannot unify with `<'tgp', %v>` by arity
   mismatch; for the other 7 kind-specific stores (23 occurrences), the omitted ECU kind holds `'na'`,
   whereas every `base` rule matches the component with a tuple pattern `<...>` (cannot unify with
   `'na'`), never a bare variable. Hence a `base` rule can fire only on an ECU kind that owns every store
   the split rule requires.

Checked when the model is generated (`tools/gen/gen_split.py` refuses to write the model
otherwise; `tools/gen/regenerate_models.sh` re-runs it and compares the result with the shipped
file byte for byte):

9. Each ECU rule had exactly one `Ecu` premise and one `Ecu` conclusion, with handle `~eh` and the
   same ECU identifier, and its `St` patterns have the eight-component layout of section 1.
10. A store the split rule does not mention was matched, in the original rule, by single variables
    only: no constant and no nested pattern is ever dropped.

Checked by Tamarin (plan runs `h06`, `h07`):

11. The well-formedness check reports no warning for the split model. In particular every
    variable of an action or conclusion is bound by a premise, so no rule lost a binding when a
    store was dropped.

## 3. Invariants of the original model that the argument uses

A rule of the split model does not mention the stores it neither reads nor writes. The original
rule did mention them, inside `St`. Section 7 lists, per rule, everything the original pattern
required of the state the split rule no longer mentions. There are exactly three kinds:

* (a) the time component is a natural number (pattern `%tm`), in 34 rules;
* (b) the other fields of a partly used tuple component are matched by variables, some of sort
  natural number; this fixes the arity of that component;
* (c) the whole state is one variable and is passed on unchanged (9 rules): nothing is
  required.

No dropped pattern contains a constant (check 10). For (a) and (b) to be harmless the following
must hold in every reachable state of the original model.

**I1, one state per handle.** For every handle `~eh` created by D0 or D1 there is exactly one
`Ecu(~eh, ...)` fact at any time. Reason: D0/D1 create it together with `Fr(~eh)`; each of the 47
ECU rules consumes one and produces one with the same handle; no other rule mentions `Ecu`.

**I2, shape.** The state of a Primary is always
`<%tm, inst, <%a, %b>, <%rv, pkR, pkT, pkS, pkTs, %re>, <%1, %2, s, %3, %4>, <...>, <%5, %6, s', l, %7, %8, %9, %10>, <r1, r2>>`
with natural numbers at the `%` positions; a full-verification Secondary has the same with
`reps = 'na'`; a partial-verification Secondary has `dM = <'tgp', %v>` and `iR = iM = reps = 'na'`.
Reason: D0/D1 create exactly these shapes, and every rule builds the new state from the old one
by replacing fields with terms of the same form (a natural-number variable or sum, or a tuple of
the same arity). The generator relies on this layout for every rule (check 9).

**I3, kind.** The kind of an ECU never changes, and the phase tells the kind where it matters:
only a partial-verification Secondary is ever in phase `'pTg'` or `'pImg'`, and it is never in any
of the full-verification phases (`'dRoot'` ... `'inst_P'`). Reason: the kind is recorded in the
persistent fact `!EcuInfo(~eh, id, vin, role, mode, ...)`, created once per handle. Phase `'time'`
is left only by H00 (premise `!EcuInfo(..., 'full', ...)`, to `'dRoot'`) or H01 (premise
`!EcuInfo(..., 'secondary', 'partial', ...)`, to `'pTg'`), and every later phase is reachable only
through the phase before it. The rules of the shared phases `'idle'` and `'report'` (G0, G1, G2,
K09, K10) each carry an `!EcuInfo` premise that fixes the role. Z0 keeps the handle and the state.

I1-I3 are properties of the original rules, read off the rule text. The same three properties
hold for the split model, for the same reasons, with "store facts of `~eh`" in place of
"components of `St`".

**Rounds 4–5: I1–I3 as Tamarin lemmas (review findings C5, R4-m6).** For the split stores the three
invariants are stated as all-traces lemmas and are part of the plan, on the split-ECU model (`si_*`) and
on the fidelity model (`f_I1_PcSingle` and the other `f_I*` runs). The five top-level invariant targets
(`I1_PcSingle`, `I1_StoresSingle`, `I2_NatStores`, `I3_DtgIsFull`, `I3_PtgIsPartial`) do NOT carry
`[reuse]` — no security theorem rests on them. The two inductive phase helpers (`I3_FullPhases` and
`I3_PartialPhases`) carry `[reuse]` solely so `I3_DtgIsFull` and `I3_PtgIsPartial` can invoke them; they
are hidden (`[hide_lemma=...]`) from every security theorem.

| invariant | lemma | statement | rests on |
| --- | --- | --- | --- |
| I1 (program counter) | `I1_PcSingle` | the program counter a step consumes was produced no earlier than every program counter of the same handle produced before that step: one live `EcuPc` fact per handle | `H0_Link_Pc` |
| I1 (stores) | `I1_StoresSingle` | the same for each of the 14 stores: one live store fact per store and handle | the 14 link lemmas `H0_Link_<S>` (three of them, `Time`, `Image`, `RcPeer`, new in round 4) |
| I2 (shape) | `I2_NatStores` | every value a step writes at a store position that some rule reads with a natural-number pattern is a natural number (positions generated from the rules) | induction only |
| I3 (kind, full) | `I3_FullPhases`, `I3_DtgIsFull` | an ECU in a full-verification phase, in particular at the Director Targets check that H10 takes over, was provisioned as a Primary or a full-verification Secondary | induction (`I3_FullPhases`, `[reuse]`) |
| I3 (kind, partial) | `I3_PartialPhases`, `I3_PtgIsPartial` | an ECU in phase `'pTg'` or `'pImg'`, in particular at the check of K06, was provisioned as a partial-verification Secondary | induction (`I3_PartialPhases`, `[reuse]`) |

The kind is read from the provisioning step (`Obs_EcuCreated` and `VehicleProvisioned` of D0/D1), not
from a new action. What these lemmas do not prove is the relation between the two models itself
(section 4); that step stays on paper.

## 4. The relation between the two models

Let a state be the multiset of facts plus the adversary's knowledge. Relate an original state `S`
and a split state `T` when

* every fact other than `Ecu` / `EcuPc` / store facts occurs equally often in both, and
* for every handle `~eh`: `S` contains `Ecu(~eh, x, c, ph, d, St)` exactly when `T` contains
  `EcuPc(~eh, x, c, ph, d)` together with, for this ECU's kind, exactly one store fact per row of
  the table in section 1, holding the corresponding fields of `St`.

For a partial-verification Secondary the correspondence is `dM = <'tgp', %v>` with
`EcuDirTgVer(~eh, %v)`; the components that are `'na'` have no store.

The initial states are related (both empty). The claim is that the relation is preserved by every
step in both directions, with the same rule name and the same actions except those named `Obs_`.

**A step of the original model can be followed by the split model (forward simulation — sufficient for
all-traces safety theorems, needs NO `I1`–`I3`; R4-m6, R5-m3, R6-m3).** Take a rule instance of the original
model. Rules without `Ecu` are identical in both models. For an ECU rule, the split rule needs
`EcuPc(~eh, ...)` and the stores it mentions. Because ECU kinds own different subsets of the 14 stores
(section 1), this requires the **side condition** that whenever a `base` ECU rule matches `Ecu(~eh, ..., St)`,
the matched ECU kind owns every store mentioned by the corresponding split rule. That side condition holds
syntactically on the shipped models without invoking `I1`–`I3`: for `DirTsSn` (4 occurrences: `H04`–`H07`),
a partial-verification Secondary stores the 2-tuple `<'tgp', %v>` in `dM` (not `'na'`), whereas every `base`
rule mentioning `DirTsSn` matches `dM` as a 5-tuple `<%tsv, %snv, snInfo, %ltv, %tgv>`, which cannot unify
with `<'tgp', %v>` because of the arity mismatch; for the remaining 7 kind-specific stores (`ImgRoot`,
`ImgTsSn`, `ImgTgVer`, `DelAVer`, `DelBVer`, `OwnReport`, `PeerReport` — 23 occurrences), the omitted ECU
kind stores `'na'`, whereas every `base` rule matches that component with a tuple pattern `<...>` (which
cannot unify with `'na'`). Check `2d` in `tools/pretest/pretest_models.py` enforces both conditions
mechanically across all 27 mentions (4/4 `DirTsSn` 5-tuples and 23/23 other kind-specific tuples, 0 bare
variables). Therefore, by the relation, every store mentioned by the split rule exists in `T` and holds
the fields the original pattern matched, so the same substitution instantiates the split rule. The stores
the rule writes get the fields of the new `St`; the others are untouched, as are the unchanged components
of `St`. D0 and D1 create related states by construction. Hence every trace of `base` lifts to a trace of
`split_ecu` with identical non-`Obs_` actions, so any `all-traces` property proved on `split_ecu` that
mentions no `Obs_` action holds on `base` unconditionally. Similarly, `sTB_Sec_DirectorTargetsVehicleBinding`
(`uptane_2_1_0_split_ecu_targets_binding.spthy`) uses only pure payload observers
(`Obs_DirTargetsReleased` and `Obs_DirTargetsAccepted`, which appear in no restriction and change no
trace) and therefore transfers by the same forward simulation to `base` labelled with those exact same
payload observers (R6-m8).

**A step of the split model can be followed by the original model (backward simulation — uses `I1`–`I3`).** Take an instance of a split
ECU rule for handle `~eh`. By the relation there is one `Ecu(~eh, x, c, ph, d, St)`. The original
rule's pattern for `St` consists of (i) the patterns of the stores the split rule mentions, which
match because the split rule matched them, and (ii) requirements of kinds (a)-(c) on the rest.
(a) holds by I2. (b) requires a tuple of the right arity with natural numbers at some positions.
By I2 this holds whenever the ECU has the kind the rule is written for, and by I3 the phase in
`EcuPc` (or the rule's `!EcuInfo` premise) guarantees that kind. The one place where the original
pattern separates the kinds by a constant is `<'tgp', %vP>` in K06-K08; the split rules K06-K08
mention `EcuDirTgVer`, the constant is implied by phase `'pTg'` / `'pImg'` (I3), and no full ECU
reaches these phases. So the original rule fires with the same substitution and produces the
related state.

**No new interleavings.** Every ECU rule consumes `EcuPc(~eh, ...)`, and there is one such fact
per handle. So two rule instances of the same ECU can never both be enabled on disjoint stores:
the split model has no concurrency inside one ECU that the original lacks.

**Adversary.** `In`, `Out`, `Fr` and all persistent facts are unchanged, so both models give the
adversary the same messages at corresponding steps.

Consequences. Every trace of one model is, after deleting the `Obs_` actions, a trace of the
other. So each of the 24 original lemmas, and every lemma that mentions no `Obs_` action, holds in
one model exactly when it holds in the other. Lemmas that mention `Obs_` actions (the helper
lemmas H0-H6) exist only in the split model; they are used to prove lemmas of the first kind.

## 5. What the observer actions record

They are documented where they are produced, in `tools/gen/gen_split.py`, and summarised in
`DOCS/LEMMA_DEPENDENCIES.md`. The ones that carry state content are generated from the same
pattern text as the fact they describe, so an observer cannot disagree with the fact:
`Obs_Read<Store>(~eh, fields)` is the content of the consumed store, `Obs_<Store>Store(~eh, fields)`
the content of the produced one, `Obs_PcIn` / `Obs_PcOut` the same for the program counter. D0 and
D1 emit the `...Store` and `Obs_PcOut` observers for the stores they create.

## 6. Evidence that does not rest on the argument

* The six original executability lemmas are restated unchanged in the split model and are part of
  the plan (`s01`-`s06`). They show that the honest runs of the original model still exist.
* Three counterexample traces of the original model are searched again on the split rules
  (`Attack_*`, `s10g`, `s11`, `s12`; the freeze trace in its guided form since round 4).
* Round 4: the rule witnesses of the original model are run on the split rules (`sw_*`), so
  `RULE_COVERAGE_SPLIT_MODEL.txt` can reach every rule.
* The four `Aux_*` lemmas are restated unchanged and re-proved on the split model (`s20`-`s23`).
* `RULE_COVERAGE_SPLIT_MODEL.txt` lists which split rules occur in traces Tamarin found.
* `PRETEST_REPORT.md` records which of these were already run while the package was written.

If any of these runs deviates from the corresponding run on the original model, the refactoring
is wrong and no result on the split model should be used.

## 7. Per-rule table (generated)

"What the original pattern required of the other state" is everything the original `Ecu` pattern
constrained that the split rule does not mention; see section 3 for why each kind is harmless.

| Rule | Phase in | Phase out | Stores read (r) / written (w) | What the original pattern required of the other state |
|---|---|---|---|---|
| D0_Provision_FullSecondary | - | 'idle' | creates the program counter and every store of both ECUs | nothing |
| D1_Provision_PartialSecondary | - | 'idle' | creates the program counter and every store of both ECUs | nothing |
| G0_Primary_ReceiveVersionReport | 'idle' | 'idle' | PeerReport w | time: base pattern `%tm` (shape only); version reports: sub-stores OwnReport matched by variables only |
| G1_Primary_SendManifest | 'idle' | 'time' | OwnReport r, PeerReport r | time: base pattern `%tm` (shape only) |
| G2_Secondary_StartCycle | 'idle' | 'time' | none | whole state `St` passed on unchanged |
| H00_ECU_AcceptTime_Full | 'time' | 'dRoot' | Time w | nothing |
| H01_ECU_AcceptTime_Partial | 'time' | 'pTg' | Time w | nothing |
| H02_ECU_DirRoot_Done | 'dRoot' | 'dTs' | DirRoot r | time: base pattern `%tm` (shape only) |
| H03_ECU_DirRoot_Update_TsSnKept | 'dRoot' | 'dRoot' | DirRoot w | time: base pattern `%tm` (shape only) |
| H04_ECU_DirRoot_Update_TsSnRotated | 'dRoot' | 'dRoot' | DirRoot w, DirTsSn w | time: base pattern `%tm` (shape only); Director metadata: sub-stores DirTgVer matched by variables only |
| H05_ECU_DirTimestamp | 'dTs' | 'dSn' | DirRoot r, DirTsSn w | time: base pattern `%tm` (shape only); Director metadata: sub-stores DirTgVer matched by variables only |
| H06_ECU_DirSnapshot_New | 'dSn' | 'dTg' | DirRoot r, DirTsSn w | time: base pattern `%tm` (shape only); Director metadata: sub-stores DirTgVer matched by variables only |
| H07_ECU_DirSnapshot_Unchanged | 'dSn' | 'report' | DirTsSn r | time: base pattern `%tm` (shape only); Director metadata: sub-stores DirTgVer matched by variables only |
| H08_Primary_DirTargets_Images | 'dTg' | 'iRoot' | DirRoot r, DirTgVer r | time: base pattern `%tm` (shape only); Director metadata: sub-stores DirTsSn matched by variables only |
| H09_FullSecondary_DirTargets | 'dTg' | 'iRoot' | DirRoot r, DirTgVer r | time: base pattern `%tm` (shape only); Director metadata: sub-stores DirTsSn matched by variables only |
| H10_ECU_DirTargets_NoImages | 'dTg' | 'report' | DirRoot r, DirTgVer w | time: base pattern `%tm` (shape only); Director metadata: sub-stores DirTsSn matched by variables only |
| H11_ECU_ImgRoot_Done | 'iRoot' | 'iTs' | ImgRoot r | time: base pattern `%tm` (shape only) |
| H12_ECU_ImgRoot_Update_TsSnKept | 'iRoot' | 'iRoot' | ImgRoot w | time: base pattern `%tm` (shape only) |
| H13_ECU_ImgRoot_Update_TsSnRotated | 'iRoot' | 'iRoot' | ImgRoot w, ImgTsSn w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTgVer, DelAVer, DelBVer matched by variables only |
| H14_ECU_ImgTimestamp | 'iTs' | 'iSn' | ImgRoot r, ImgTsSn w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTgVer, DelAVer, DelBVer matched by variables only |
| H15_ECU_ImgSnapshot_New_NoPrevious | 'iSn' | 'iTg' | ImgRoot r, ImgTsSn w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTgVer, DelAVer, DelBVer matched by variables only |
| H16_ECU_ImgSnapshot_New_WithPrevious | 'iSn' | 'iTg' | ImgRoot r, ImgTsSn w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTgVer, DelAVer, DelBVer matched by variables only |
| H17_ECU_ImgSnapshot_Unchanged | 'iSn' | 'iTg' | ImgTsSn r | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTgVer, DelAVer, DelBVer matched by variables only |
| H18_ECU_ImgTopTargets | 'iTg' | 'match' | ImgRoot r, ImgTgVer w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTsSn, DelAVer, DelBVer matched by variables only |
| J00_Primary_Match_Start | 'match' | 'res_top' | none | whole state `St` passed on unchanged |
| J01_FullSecondary_Match_Start | 'match' | 'res_top' | none | whole state `St` passed on unchanged |
| J02_Res_TopHit_Slot1 | 'res_top' | 'res_found' | none | whole state `St` passed on unchanged |
| J03_Res_TopHit_Slot2 | 'res_top' | 'res_found' | none | whole state `St` passed on unchanged |
| J04_Res_TopMiss | 'res_top' | 'res_delA' | none | whole state `St` passed on unchanged |
| J05_Res_DelA_Hit | 'res_delA' | 'res_found' | DelAVer w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTsSn, ImgTgVer, DelBVer matched by variables only |
| J06_Res_DelA_NotApplicable | 'res_delA' | 'res_delB' | none | whole state `St` passed on unchanged |
| J07_Res_DelA_MissNonTerminating | 'res_delA' | 'res_delB' | DelAVer w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTsSn, ImgTgVer, DelBVer matched by variables only |
| J08_Res_DelA_MissTerminating | 'res_delA' | 'report' | DelAVer w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTsSn, ImgTgVer, DelBVer matched by variables only |
| J09_Res_DelB_Thr2_Hit | 'res_delB' | 'res_found' | DelBVer w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTsSn, ImgTgVer, DelAVer matched by variables only |
| J10_Res_DelB_Thr1_FirstRole | 'res_delB' | 'res_found' | DelBVer w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTsSn, ImgTgVer, DelAVer matched by variables only |
| J11_Res_DelB_Thr1_SecondRole | 'res_delB' | 'res_found' | DelBVer w | time: base pattern `%tm` (shape only); Image metadata: sub-stores ImgTsSn, ImgTgVer, DelAVer matched by variables only |
| J12_Primary_Match_Secondary | 'res_found' | 'res_top' | RcOwn r | time: base pattern `%tm` (shape only); release counters: sub-stores RcPeer matched by variables only |
| K00_Primary_VerifyImages_Plain | 'res_found' | 'dist' | RcPeer r | time: base pattern `%tm` (shape only); release counters: sub-stores RcOwn matched by variables only |
| K01_Primary_VerifyImages_EncryptedSecondary | 'res_found' | 'dist' | RcPeer r | time: base pattern `%tm` (shape only); release counters: sub-stores RcOwn matched by variables only |
| K02_Primary_SendToSecondary | 'dist' | 'inst_P' | none | whole state `St` passed on unchanged |
| K03_Primary_Install | 'inst_P' | 'report' | Image w, RcOwn w, RcPeer w, DirTgVer w | time: base pattern `%tm` (shape only); Director metadata: sub-stores DirTsSn matched by variables only |
| K04_FullSecondary_Install_Plain | 'res_found' | 'report' | Image w, RcOwn w, DirTgVer w | time: base pattern `%tm` (shape only); release counters: sub-stores RcPeer matched by variables only; Director metadata: sub-stores DirTsSn matched by variables only |
| K05_FullSecondary_Install_Encrypted | 'res_found' | 'report' | Image w, RcOwn w, DirTgVer w | time: base pattern `%tm` (shape only); release counters: sub-stores RcPeer matched by variables only; Director metadata: sub-stores DirTsSn matched by variables only |
| K06_PartialSecondary_DirTargets | 'pTg' | 'pImg' | DirRoot r, DirTgVer r | time: base pattern `%tm` (shape only) |
| K07_PartialSecondary_Install_Plain | 'pImg' | 'report' | Image w, RcOwn w, DirTgVer w | time: base pattern `%tm` (shape only); release counters: sub-stores RcPeer matched by variables only |
| K08_PartialSecondary_Install_Encrypted | 'pImg' | 'report' | Image w, RcOwn w, DirTgVer w | time: base pattern `%tm` (shape only); release counters: sub-stores RcPeer matched by variables only |
| K09_Primary_SaveVersionReport | 'report' | 'idle' | Time r, Image r, OwnReport w | version reports: sub-stores PeerReport matched by variables only |
| K10_Secondary_SendVersionReport | 'report' | 'idle' | Time r, Image r | nothing |
| Z0_ECU_Abort | phase | 'report' | none | whole state `St` passed on unchanged |
