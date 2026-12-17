# Modeling notes

This file is generated (`tools/gen/build_docs.py` from `tools/gen/doc_modelling_notes.md`).

Observations made while writing this package. Section 1 lists three corners of the original model
that the audit report does not mention. Section 2 says what was taken from the Tamarin book and
source. Section 3 records design decisions a reader of the new models may ask about.

## 1. Three corners of the original model (not in the audit report)

None of them is changed in this package: the rules and the 24 lemma statements of the original
model were to stay as they are. Each entry says what the corner is, what it affects, and a
one-line fix for a later revision.

### N1. The empty-slot placeholder can be "resolved"

`<'none','none'>` marks an empty slot in a Targets file. Rule J03 (and J02) compares the record the
Director listed with a slot of the Image repository's top-level Targets by plain equality. A
compromised Director can list `<'none','none'>` as the record for an ECU; J03 then matches it
against an empty slot of an honest Image Targets file and emits
`ImageMetadataResolved(x, c, tgt, <'none','none'>, 'targets_file')`, although no Image role ever
authorized such a record.

* Effect on the security lemmas: none found. An install needs a record of the form
  `<name, h(image), <hardware, counter>>`, and the placeholder does not have that form.
* Effect on helper lemmas: "a resolved record was authorized by the Image repository" is false as
  a general statement. `H5_ImageAuthorized` is therefore stated for proper records only.
* Fix: require a proper record where the Director Targets file is accepted (H08, H09), or add
  `Neq(recD, <'none','none'>)` to J02 and J03.
* **Status (round 4): closed in the fidelity model** (F9): J02 and J03 carry
  `Neq(recD, <'none', 'none'>)`. The delegation hits (J05, J09-J11) match a record of the form
  `<fn, hh, <hw, rcx>>` and cannot match the placeholder. The base and split-ECU models keep the
  artifact, because they must stay equivalent to the model of rounds 1 and 2.

### N2. Delegated role names can collide with top-level role names

Rule B1 lets the environment choose the names of the three delegated roles (`$rA`, `$rB1`, `$rB2`).
They must differ from each other and from `'targets_file'`; nothing keeps them apart from
`'Root'`, `'Targets'`, `'Snapshot'` and `'Timestamp'`.

* Y1 (compromise of a delegated key) emits `CompromiseKey('Image', $r, pk(~k))`. With `$r = 'Root'`
  this is indistinguishable, in a lemma, from a compromise of the Image Root key. Every lemma
  with an exception "unless the Root key of the repository was compromised" (for example
  `Sec_FastForwardRecovery`) then says nothing about traces in which a delegated role is called
  `'Root'` and its key leaks, even though the real Root key is safe.
* Actions that carry a role name, such as `Expire(x, c, 'Image', role, v, e)`, can likewise be
  produced for a delegated role called `'Targets'` or `'Snapshot'`.
* The helper lemmas avoid the collision: their compromise alternative names a key created as a
  repository Root key (`RepoKeyCreated(R, 'Root', k)` together with `CompromiseKey(R, 'Root', pk(k))`).
* Fix: twelve `Neq` actions in B1 (three role names against four reserved names), or tag
  delegated roles in actions as `<'delegated', $r>`.
* **Status (rounds 4-5): closed in the fidelity model (F9) AND closed for `Sec_FastForwardRecovery`
  (R4-m10).** B1 in `fidelity_fixed` carries the twelve `Neq` actions, and round 5 proves the verbatim
  original `Sec_FastForwardRecovery` on `fidelity_fixed` default (`f_Sec_FastForwardRecovery`). In
  addition, on the Standard-faithful `split_ecu` model (which keeps N1-N3 to stay faithful to `base`),
  round 5 proves `s215_Sec_FastForwardRecovery_RootKeyOnly`, whose exemption requires a genuine repository
  Root key (`RepoKeyCreated(r, 'Root', rk) & CompromiseKey(r, 'Root', pk(rk))`), making it immune to N2
  even on the unmodified Standard rules.

### N3. A cycle identifier can be the idle marker

G1 and G2 start a cycle with a public name `$c`. The idle state carries the constant `'none'` in
the same position, and nothing prevents `$c = 'none'` (once per ECU, because of
`Unique(<'nonce', x, c>)`).

* Effect: none found. The phase field separates idle from in-cycle states, and the helper lemmas
  of layer H5 do not assume `c` differs from `'none'`.
* Fix: `Neq($c, 'none')` in G1 and G2.
* **Status (round 4): closed in the fidelity model** (F9): G1 and G2 carry `Neq($c, 'none')`. The base
  and split-ECU models keep the artifact; `H5_Rank` and `H5_Contig` hold there with a cycle named
  `'none'` too.

## 2. What was taken from the Tamarin book and source

The modeling and proof design draw primarily on the following sections of the Tamarin book (draft 0.9.5):
6.4.3 (goal annotations, loop breakers), 6.6 (heuristics), 7.2.5 (natural numbers, counters), 8.1
(precomputation, `no_precomp`), chapter 9 (induction, `reuse`, `hide_lemma`), 10.1.3 to 10.1.7 (state
facts, injective facts), 10.2 and 11.2, 11.6 (termination, auxiliary lemmas), and 16.4 (oracles),
together with the reference examples `Preprocessor.spthy`, `Yubikey_nat.spthy`, and `naturals.spthy`.

What changed in the models because of it:

* **Injective facts.** A fact is treated as injective when every rule that produces it either has
  `Fr` of its first argument or consumes exactly one fact with the same name and first argument.
  All 15 ECU facts of the split model and the repository key state satisfy this. It is what makes
  the link lemmas provable without induction.
* **Three-way form of chain lemmas**, as in the book's Yubikey counter lemma: the conclusion is
  `(#i < #j & relation) | #j < #i | #i = #j`. The Yubikey lemma was re-proved here first (32 steps)
  to confirm the pattern on this Tamarin version.
* **`[reuse]` is assumed, not checked**, and `hide_lemma=` takes one name at a time with no
  "hide everything except" form. Hence the generated scoping lists and `PROOF_STATUS.md`.
* **Induction lemmas are stated over an action every step emits** (`Obs_Ecu`, `Obs_InCycle`, the
  store observers), as the book recommends for loops.
* **Natural numbers.** Phase ranks are written as sums `%1 %+ %1 ...` so that the builtin order can
  compare them; no user-defined order is introduced.

From the Tamarin 1.12.0 implementation: how the solver uses injective facts
(a node carrying the same fact between a producer and its consumer is a contradiction, but only
once the rule of that node is known), that reuse lemmas whose premise is a `KU` fact fire on open
adversary-knowledge goals (the reason for the `H1_KU_*` twins of the `Aux_*` lemmas), and the
exact text an oracle receives.

## 3. Design decisions

* **Why observers instead of new restrictions.** A restriction removes traces; an observer does
  not. Everything added to rules is an `Obs_` action that no restriction mentions, so the trace
  set is untouched and the equivalence argument stays simple.
* **Why the original `Aux_*` lemmas are not hidden.** They are part of the original model's
  trusted base and are re-proved on every model and configuration. Hiding them would change
  which proofs the original lemma statements get.
* **Why exists-trace lemmas come before all reuse lemmas.** So that no helper can influence the
  search for a trace, and the result needs no dependency bookkeeping.
* **Why every witness and attack lemma has a long list of "nothing else happens" conjuncts.**
  With `--stop-on-trace=SEQDFS` Tamarin follows the first open branch to the end. Any rule that
  can loop (release another Targets file, tick the clock, attest time again, rotate a Root)
  gives it an infinite branch unless the lemma bounds that rule. One witness lemma initially diverged
  during pre-testing for this reason before two bounding conjuncts were added.
* **Why the fidelity model applies the F7 fix unconditionally and the others behind switches.**
  F7 is a missing check with one obvious repair. F4 and F8 change what the model assumes about
  the time source and about suppliers; they are alternatives to compare, so each has a switch and
  the default configuration keeps the original assumption. The two F6 switches remove a check
  and exist only to show a trace that the check prevents.
* **Executability under `-D=FRESH_TIME_ATTESTATION` needs its own lemmas.** The original `Exec_*`
  statements allow one time attestation in the whole trace; the Primary and the Secondary both use
  it. With token-bound attestations each cycle needs its own, so the original statements have no
  trace in that configuration. `Exec_PartialUpdate_FreshTime` and `Exec_FullUpdate_FreshTime` are
  the original statements with that one conjunct replaced by "at most two attestations". They are
  generated from the original text, so nothing else can differ.
* **Tokens are fresh values.** With `-D=FRESH_TIME_ATTESTATION` the time source answers a request
  that carries a fresh value (`In(~tok)`). An untyped token would also let the adversary obtain
  attestations over arbitrary terms; no ECU accepts those, because each ECU compares with the
  token it created. The token-bound protocol is not in the Standard, which only requires a secure
  source of time (5.4.2.2, 5.4.3.1); the switch shows one sufficient repair, not the only one.
* **A key is created once, for one repository and one role (`H3_KeyCreatedOnce`).** Obvious, and
  the Root-store lemmas did not finish without it. When an ECU accepts a new Root, the proof meets
  a rotation step of "some repository `$R`" whose old Root key is the one the ECU trusts. Only the
  fact that this key was created once, for the Director, identifies `$R`. Without the lemma
  Tamarin enumerated creation rules for sixteen key atoms (no result in 420 s); with it
  `H2_DirRootStore` takes 63 steps.
* **A statement about "any later event" cannot be proved by induction over that event.**
  `H3_TsKeyCreatedBefore` says that a key in a key set was created no later than the key set. When
  the creation step is the last step of the trace, the induction hypothesis is silent about it,
  and the proof walked back along the key state without end. The lemma is now a two-line
  corollary of an existential lemma that does go through by induction (`H3_TsKeyCreated`: the key
  was created at this step or earlier) and of `H3_KeyCreatedOnce`.
* **`H0_Link_Pc` is the one expensive helper.** The program counter is consumed by 47 rules and
  produced by 49. Its link lemma has about 6,600 cases (every reading rule, times every producer
  of that phase, times every rule that could lie between). Each case closes immediately, but the
  proof needs a few GiB. See `PRETEST_REPORT.md`.
