# Rounds 3–6: diagnosis of open runs and change log

Updated through 2026-12-03 (Round 6). Sections 1–11 preserve the historical round-3→4 diagnosis written
with the round-4 patch as of 2026-11-24 (before the round-4 host run); sections 12–16 record the actual
outcomes and subsequent peer-review resolutions across rounds 4a, 4b, 5, 5b and 6. Current campaign
outcomes are in `RESULTS_SUMMARY.md`, `PROOF_STATUS.md` and the outcome column of
`DOCS/AUDIT_TRACEABILITY_MATRIX.md`.

**Inputs (round-3→4 diagnosis, §§1–11).** The raw logs of the 26 round-3 runs without verdict and of 6 reference runs (`diagnosis.zip`,
SHA-256 `60a51663…6e6d`, 193 files, all hashes verified), the round-3 package `3rd_run_100gb_6h`, the
peer review of the refined archive (findings C1-C10, C22, N1-N3 and the minor items), and the
Uptane Standard 2.1.0 PDF (`uptane-standard.2.1.0.pdf`, shipped in the archive root and verified by `SHA256SUMS`).

**Method (§§1–11).** Tamarin calls `models/oracle.py` at every proof step with the list of open goals and solves
the first goal of the answer. The `.err` log of every round-3 run that used the oracle holds every call
(input goals and answer). For each run I counted which kind of goal was chosen first, how the goal lists
grew, how often a goal list repeated, and where a failing run left the path of a successful twin. Given
the oracle's answers, Tamarin's search is deterministic, so replaying the recorded calls through another
oracle shows exactly where its proof search would differ. No Tamarin proof was run while authoring the
round-4 patch (the request ruled that out); those historical authoring checks are listed in section 11
(original round-4 patch log `4th_run_patch/PRECHECK_SUMMARY.md`, superseded in rounds 5–6 by
`00_preflight/prechecks_r5/`).

## 1. The 26 runs without verdict

17 stopped at the 6 h time-out, 9 at GHC's heap limit (`-M90G`). "Ceiling" is the kernel's
`memory.events` counter `max`: how often the run's cgroup reached `MemoryMax=100G`.

| run | stop | wall s | oracle calls | ceiling | dominant first choices |
| --- | --- | ---: | ---: | ---: | --- |
| `sh_H5_Rank` | heap | 8,143 | 16,009 | 2,354 | actions of second-generation predecessor steps deferred (section 2) |
| `sh_H5_Contig` | heap | 13,515 | 25,404 | 9,027 | the same |
| `f_H5_Rank` | heap | 10,073 | 17,124 | 5,543 | the same; `RelCtr` 6,536, `ImgRepo` 1,837 |
| `sh_H5_DirTgVerStable` | heap | 4,973 | 46,020 | 0 | order disjunctions 33,180; `Obs_DirTgVerStore` 9,003; `Obs_DtvSet` 3,493 |
| `sh_H4_DirTgVerStep` | heap | 2,701 | 66,492 | 0 | order disjunctions 48,655; `Obs_DirTgVerStore` 8,613 |
| `fS_H5_ImageAuthorized` | heap | 14,575 | 24,090 | 6,036 | `RepoKeyCreated` 11,900; `Obs_RepoKeys` 8,381 |
| `s200_Sec_InstallIntegrity` | time-out | 21,605 | 14,292 | 600 | adversary knowledge 10,552 (74 %); `EcuPc` 2,151 |
| `s201_Sec_CompromiseResilience` | time-out | 21,605 | 19,976 | 0 | adversary knowledge 10,898; `EcuPc` 6,836 |
| `s206_Sec_NoMixAndMatch` | heap | 7,759 | 87,538 | 0 | `RepoKeyCreated` 86,197 (98 %) |
| `s209_Sec_DirectorControlsPartial_HonestDirector` | time-out | 21,604 | 12,700 | 0 | `Obs_RepoKeys` 8,235; `RepoKeyCreated` 3,711 |
| `s210_Sec_FastForwardRecovery` | heap | 5,198 | 39,526 | 0 | content disjunctions 14,877; order disjunctions 10,079; `RepoKeyCreated` 5,496 |
| `s212_Sec_VersionReportAuthenticity` | time-out | 21,605 | 15,326 | 0 | adversary knowledge 8,490; `EcuSentReport` 2,879 |
| `s213_Sec_PrimaryForwardIntegrity` | time-out | 21,605 | 67,653 | 0 | `AuthorizeImage` 25,783; content disjunctions 24,377; `Obs_DtvSet` 12,701 |
| `f_Sec_DirectorEmptyTargetsVehicleBinding` | time-out | 21,605 | 62,653 | 3,078 | `RepoKeyCreated` 55,977; `Obs_RepoKeys` 5,734 |
| `f_Sec_NoMixAndMatch_JointTargets` | heap | 19,838 | 41,630 | 13,384 | adversary knowledge 17,353; content disjunctions 13,585; `EcuPc` 10,383 |
| `fS_Sec_CompromiseResilience_TopLevelOrDisjointSupplier` | time-out | 21,605 | 21,000 | 2,034 | adversary knowledge 11,526; `EcuPc` 7,205 |
| `a01_Attack_Freeze_CachedImageSnapshot` | time-out | 21,602 | 1,027 | 0 | linear repository state 893 (`DirVeh` 396, `RepoKeys` 284, `RelCtr` 198) |
| `s10_Attack_Freeze_CachedImageSnapshot` | time-out | 21,600 | 908 | 0 | `EcuPc` 335; `DirVeh` 202; `RepoKeys` 147 |
| `w29_Exec_Witness_H16_ImageSnapshotReplaced` | time-out | 21,603 | 688 | 0 | linear repository state 576 (`DirVeh` 285, `RepoKeys` 165, `ImgRepo` 78) |
| `a10`, `a11`, `a12` (direct searches) | time-out | 21,601-21,603 | 0 | 0 | run without the oracle (`--stop-on-trace=SEQDFS --bound=60`) |
| `s204`, `s207`, `s208`, `f_Obs_NoFreeze_WallClock` (direct searches) | time-out | 21,601-21,604 | 1,393-14,291 | 0 | counterexample searches; their `Attack_*` lemma is the evidence |

## 2. `H5_Rank`, `H5_Contig` and the oracle's predecessor test (C1, C9)

The review found the cause and tested the remedy; the patch adopts it. `models/oracle.py` of round 3
(line 419) deferred, for the two program-counter lemmas, every action goal at a node whose name has a
numeric suffix. The intent: solve the actions of the ONE predecessor step that produced the induction
step's program counter, and leave every older step alone. It assumed that predecessor is always named
`#p`. When another helper had already taken the name, Tamarin called it `#p.1`, the decisive goal was
deferred behind message derivations, and the heap filled.

Round 4: the predecessor is recognised by content. An `Obs_PcOut(..)` goal whose first five arguments
equal the program counter that the lemma's own step still has open (an `EcuPc` premise at one of the
lemma's own timepoints), except the idle counter, is solved normally, whatever its node is called. This
is the rule of the review's counterfactual runs, which verified `H5_Rank` on the split-ECU model in 1,661
steps (143 s), `H5_Contig` in 417 steps (95 s) and `H5_Rank` on the fidelity model in 1,650 steps (194 s),
on the unchanged round-3 statements. The round-4 oracle gives the same first goal at all 1,468 recorded
calls of those three proofs (`tools/pretest/data/`, checked by `tools/pretest/pretest_oracle_replay.py`),
so it reproduces them.

What is left of the name test: which helper-introduced steps are candidates for deferral is still read
from Tamarin's renaming (a `.N` suffix means a helper was instantiated again on a step a helper
introduced). A purely content-based candidate set was tried; it changed 61 of 664 choices of the verified
`H5_Rank` proof (it also deferred the creation step that `H0_EcuOrigin` introduces), so it was not adopted
without a Tamarin run to show it terminates.

## 3. `H5_DirTgVerStable` and `H4_DirTgVerStep`: why `Sec_NoRollback` stayed conditional (C2)

**The model.** The Director Targets version is checked in phase `'dTg'` by H08/H09
(`LessEq(%tgvP, %ltv)`; the store is read and written back unchanged) and by K06 for the
partial-verification Secondary (phase `'pTg'`), and it is written only at install time: K03-K05 write
`%ltv` from the program counter, K07/K08 write `%v`, without comparing again. H10 checks and writes in
one step. Every other version store is guarded in the rule that writes it. So "no rollback of the
Director Targets version" needs: between the check and the install of the same cycle nothing writes the
store.

**Round 3.** `H5_DirTgVerStable` stated exactly that, with the link lemma of the store, `H5_Contig`,
`H5_Rank`, `H5_CycleTD` and the creation lemmas in scope, and `H4_DirTgVerStep` built on it. The recorded
search shows what happened: 33,180 of 46,019 first choices were case splits on the order of timepoints
(48,655 of 66,491 for `H4_DirTgVerStep`), the link lemma was applied again to each new write (predecessor
generations up to 12), and 15,625 goal lists repeated. At call 30,000, three `!EcuInfo` premises of one
handle (a Primary, a full Secondary, a partial Secondary) were still open: the search was inside cases
that cannot happen. GHC: 89.4 GB maximum residency, 2,389 s of 4,970 s in garbage collection.

**Round 4: the same statement, proved in steps that each need one application of the link lemma**
(rules unchanged):

| helper | statement | why it holds |
| --- | --- | --- |
| `H5_DtvSetWrites` | the Director Targets check step writes the baseline back, and the baseline is not above the accepted version | the check's own `LessEq` (H08, H09) |
| `H5_DtgNoWrite` | no step strictly between the check of a cycle and the install of the same cycle writes the baseline | such a step is a step of this cycle (`H5_Contig`); every rule that writes the baseline has a phase rank that `H5_Rank` excludes there (H08/H09 start at rank 6 after the check produced rank 7; installs and H10 produce rank 15, after which no install starts) |
| `H5_DirTgVerStable` | at a full-verification install the baseline read is at most the version the check accepted | the link lemma gives the last write before the install; it is the check step (`H5_DtvSetWrites`), not a later step (`H5_DtgNoWrite`), not an earlier one (the check would lie between) |
| `H5_PImgOrigin` | the program counter of a partial Secondary's install was produced by K06, which wrote the baseline back, at most the accepted version | K06 is the only rule that produces phase `'pImg'` |
| `H5_DtgNoWritePartial`, `H5_DirTgVerStablePartial` | the same two steps for the partial Secondary | as above |
| `H4_DirTgVerStep` | no step lowers the baseline | check steps write it back, H10 checks in the same step, installs write what the two stability lemmas bound |

`H5_DtgNoWrite` names the install step by the two actions only K03-K05 carry together, so its proof
case-splits over 3 rules there instead of 25. The oracle profile of these lemmas solves identity
conflicts between configuration premises first (`identity_first`: two `!EcuInfo` premises of one handle
are merged or closed at once) and leaves the actions at helper-introduced steps for last
(`own_steps_only`). `Sec_NoRollback` rests on 41 lemmas (`DOCS/LEMMA_DEPENDENCIES.md`); it becomes PROVED
when all 41 verify in round 4 (`PROOF_STATUS.md` decides).

## 4. `fS_H5_ImageAuthorized` versus `sh_H5_ImageAuthorized`

`sh_H5_ImageAuthorized` (split-ECU model) verified in round 3: 4,447 steps, 1,896 oracle calls.
`fS_H5_ImageAuthorized` is the same helper on the fidelity model with `-D=SEPARATE_SUPPLIER_COMPROMISE`.
There the statement has a third alternative (the record was resolved through a delegated role whose key
leaked), because rule Y1 emits `CompromiseSupplier(role, pk)` instead of `CompromiseRepo('Image')`: the
case "a delegated key leaked" is no longer closed by the Image-compromise alternative. In that case the
round-3 oracle chose key-history actions first: `RepoKeyCreated` 11,900 and `Obs_RepoKeys` 8,381 of
24,089 first choices, each instance of `H3_RepoKeysOrigin` leading to the previous key state of the
repository. The successful split run never chose these goals first. The run reached the cgroup ceiling
(6,036 events) and then GHC's limit.

Round 4: `H5_ImageAuthorized` gets `identity_first` and `defer_history` (key creation and key-state
provenance actions at a helper's step are solved last). Replayed on the verified split run, the new
profile gives the same first goal at all 1,896 calls, so that proof is unchanged.

## 5. The ten open theorems

| theorem | model | what the search did |
| --- | --- | --- |
| `Sec_InstallIntegrity` (`s200`) | split | 74 % of first choices were adversary-knowledge goals; at the end the open goals included `!EcuInfo` and `!EcuSigKey` premises that give one handle two roles |
| `Sec_CompromiseResilience` (`s201`) | split | adversary knowledge 10,898 and program-counter premises 6,836 before the configuration premises |
| `Sec_NoMixAndMatch` (`s206`) | split | 86,197 of 87,537 first choices `RepoKeyCreated`: the repository key history, backwards |
| `Sec_DirectorControlsPartial_HonestDirector` (`s209`) | split | `Obs_RepoKeys` 8,235 and `RepoKeyCreated` 3,711 of 12,699 |
| `Sec_FastForwardRecovery` (`s210`) | split | disjunctions 24,956 and `RepoKeyCreated` 5,496 of 39,525 |
| `Sec_VersionReportAuthenticity` (`s212`) | split | adversary knowledge 8,490; phantom two-role states as in `s200` |
| `Sec_PrimaryForwardIntegrity` (`s213`) | split | `AuthorizeImage` 25,783, disjunctions 24,377, `Obs_DtvSet` 12,701; phantom two-role states |
| `Sec_DirectorEmptyTargetsVehicleBinding` | fidelity | see below |
| `Sec_NoMixAndMatch_JointTargets` | fidelity | adversary knowledge 17,353; disjunctions 13,585; program counter 10,383 |
| `Sec_CompromiseResilience_TopLevelOrDisjointSupplier` | fidelity, SUPPLIER | adversary knowledge 11,526; program counter 7,205 |

Two patterns explain all ten. (a) Key-history regress: an instance of `H3_RepoKeysOrigin` or
`H3_RepoKeysPrev` introduces a `RepoKeyCreated` or `Obs_RepoKeys` action at a new step; its fan-out is
small (4 and 12 rules), so the round-3 ranking (`96 - fan-out/10`) put it above almost everything, and
solving it introduces the next one. (b) The theorem's own configuration premises (`!EcuInfo`,
`!EcuSigKey` at the lemma's step) were ranked 85, below adversary knowledge and helper actions, so the
search explored states in which one handle belongs to two ECUs or two roles before it bound the ECU
identity that closes them.

**`Sec_DirectorEmptyTargetsVehicleBinding` versus its twin `Sec_DirectorTargetsVehicleBinding`.** Same
model, same helpers, same shape; the twin verified in 855 oracle calls. The two searches are identical up
to call 19. At call 20 (the honest-Director case F3, 35 open goals) the round-3 oracle chose
`RepoKeyCreated`; the decisive goal, the premise `!EcuInfo(~eh, $ecuP, $vin, ...) ▶ #n` of the theorem's
own step, had rank 85. From there the goal lists recur (calls 14, 23, 37 and 51 have the same list) and
the run used 55,977 of 62,652 first choices on `RepoKeyCreated`.

Round 4: the ten theorems get three profile flags. `bind_first` solves a configuration premise
(`CONFIG_FACTS`: the persistent facts the provisioning rules create) at the theorem's own step before
helper actions; `identity_first` solves two open premises of one persistent fact that agree on an
identity argument (`IDENTITY_POS`, derived from the rules) first; `defer_history` puts key-history actions
at helper steps last. None of the lemmas proved in round 3 has these flags; replayed on 7,373 recorded
calls of successful runs (6 host runs, 65 authoring-sandbox runs), the round-4 oracle makes the same first
choice every time. On the ten failing runs it leaves the round-3 path early (`s213` at call 1, `s201` and
`fS_Sec_CompromiseResilience_...` at 2, `s209` and `s212` at 2, `s200` at 4, `f_Sec_DirectorEmpty...` and
`s206` at 14, `f_Sec_NoMixAndMatch_JointTargets` at 21, `s210` at 56; `fS_H5_ImageAuthorized` at 11). Whether the new paths end in a
proof only the host run can show.

## 6. `a01`, `s10` and `w29` versus `a02` and `w28`

`a02` (cross-vehicle Director Snapshot, 656 calls) and `w28` (Image Snapshot unchanged, 199 calls)
verified; their traces need one release of each kind (in `w28` one time attestation serves both cycles).
`a01` and `w29` need two releases of the Image Snapshot and Timestamp and two Director Targets files in a
two-cycle run, all threaded through the linear repository facts `ImgRepo`, `RepoKeys`, `DirVeh`,
`RelCtr`. The exists-trace ranking gives every such premise the same rank and takes them in list order:
87 % of `a01`'s first choices (893 of 1,026) and 84 % of `w29`'s were these premises, the search
backtracked chronologically over their producers, and 6 h passed. `s10` is the same on the split rules
(two "Simplifier iteration" messages). `a10`-`a12` ran without the oracle.

Round 4 does not change the exists-trace ranking (it is what every verified trace of rounds 1 to 3 used).
Instead the two lemmas are stated in guided form: every conjunct and every existential variable of the
round-3 lemma is kept, and conjuncts are added that name the releases and their order (which Director
Targets file each cycle uses, when the Image Snapshot and Timestamp versions are released, when the time
attestations happen). Action goals rank above state premises, so the pinned releases are solved first and
fix the chain of repository states. A trace of the guided lemma is a trace of the original lemma
(`DOCS/ATTACK_IMPLICATIONS.md`; `tools/pretest/pretest_models.py` checks the inclusion statically), so a
verified `a01g` refutes `Sec_NoFreeze` on the original rules and `s10g` on the split rules. The guided H16
witness keeps the original's "no Image Targets release" (an earlier draft that pinned one was
unsatisfiable and was corrected).

## 7. The cgroup ceiling and `-M80G` (C6)

Eight runs reached `MemoryMax=100G` (`memory.events` `max` > 0) while GHC's limit was `-M90G`; three of
them ended as "timeout" (`s200`, `f_Sec_DirectorEmptyTargetsVehicleBinding`,
`fS_Sec_CompromiseResilience_...`). GHC's `-M` bounds the Haskell heap only; the copying collector, the
RTS and Maude need memory beyond it, so the process reached the cgroup ceiling first. The kernel then
reclaims and throttles, and the run spends its remaining time in garbage collection. Round 4: `GHC_HEAP`
defaults to `80G` (80 % of `MemoryMax`); the runner refuses a larger value unless
`ALLOW_HEAP_ABOVE_80PCT=1`. `tools/unit_exec.sh` writes the four counters `max`, `high`, `oom`, `oom_kill`
and `cgroup_ceiling_reached`; every `verdict.txt` carries `cgroup_events_*` and `cgroup_throttled`;
`VERDICTS_TABLE.md` has a "cgroup ceiling" column.

## 8. Change log by finding

| finding | change |
| --- | --- |
| C1, C9 | `models/oracle.py` is generated (`tools/gen/gen_oracle_tables.py`): header, derived tables (`FANOUT`, `MAIN_NODES`, `KEY_NAMES`, `IDENTITY_POS`, `CONFIG_FACTS`, `HISTORY_ACTIONS`, `LEMMA_PROFILE`) and the ranking code `tools/gen/oracle_core.py`, which names no lemma. Quantifier read from the statement; each lemma's strategy declared in the `ORACLE` tables of the lemma generators. Predecessor test by content (section 2); new profile flags for the open lemmas (sections 3 to 5). The exists-trace ranking and the ranking of every lemma proved in round 3 are unchanged (replay) |
| C2 | Director Targets stability split into the helpers of section 3; `H4_DirTgVerStep` rests on the two stability lemmas; rules unchanged |
| C3 | `Attack_Freeze_CachedImageSnapshot_Guided` on the original rules (`a01g`, new model `uptane_2_1_0_guided_traces.spthy`) and on the split rules (`s10g`); implication and the three freeze statements in `DOCS/ATTACK_IMPLICATIONS.md` |
| C4 | profile flags for `Sec_DirectorEmptyTargetsVehicleBinding` (section 5); F4 and F7 described as proposed hardening, not SHALLs, with 5.2.3.1, 5.4.2.2 and 5.4.4.6 quoted (fidelity banner, `DOCS/ATTACK_IMPLICATIONS.md`, `DOCS/ABSTRACTION_REGISTER.md`) |
| C5 | invariants I1-I3 as Tamarin lemmas on the split-ECU and fidelity models (`I1_PcSingle`, `I1_StoresSingle`, `I2_NatStores`, `I3_DtgIsFull`, `I3_PtgIsPartial`, with the induction helpers `I3_FullPhases`, `I3_PartialPhases` and three new link lemmas); `DOCS/REFACTORING_EQUIVALENCE.md` updated; rule witnesses on both refactored models (`sw_*`, `f_Exec_*`); `w29g` for H16; `RULE_COVERAGE_FIDELITY_MODEL.txt` |
| C6 | section 7 |
| C7 | `tools/refine_archive.py`: a copy without the oracle dumps of runs WITH a verdict (runs without verdict keep theirs), file modes kept, its own `SHA256SUMS`, optional zip with Unix modes. `build_final_reports.py` writes `CAMPAIGN_LOG_SNAPSHOT.txt` (in `SHA256SUMS`) |
| C8 | `RESULTS_SUMMARY.md` (post-run, from the records) and an outcome column in `DOCS/AUDIT_TRACEABILITY_MATRIX.md` (filled from the verdicts whenever the reports are built) |
| C10 | `DOCS/ABSTRACTION_REGISTER.md`, anchored to 4.2, 5.2.3.1, 5.3.2.1, 5.4.2.2, 5.4.3.4, 5.4.4.2 and 5.4.4.6 |
| C22 | `Exec_Witness_TwoInstallsSameEcu` (two installs on one ECU, no compromise, no ablation) on the original, split and fidelity rules; `Exec_PartialUpdate_FreshTime_ClockTick` (`-D=FRESH_TIME_ATTESTATION`, one clock tick before the install) |
| N1-N3 | closed in the fidelity model by F9: `Neq(recD, <'none','none'>)` in J02/J03, twelve `Neq` in B1, `Neq($c, 'none')` in G1/G2; base and split models unchanged (they must stay equivalent to rounds 1-2) |
| minor | `PROOF_STATUS.md` lists every (lemma, configuration) pair, bounded searches as NO VERDICT with the bound; `Sec_NoImageRollback_SameFilename` dropped (implied by `Sec_NoImageRollback`), with the two fidelity helpers only it used; `h71` and the seven direct searches moved to `tools/campaign_plan_optional.psv` (`--include-optional`), together with the unguided `a01`, `w29`, `s10` |
| hygiene | `00_preflight/environment.prev-*.txt` and `__pycache__` removed; the runner keeps earlier environment records in `00_preflight/history/`; every generator and check runs without writing byte code |

Every generated file (four generated models in round 4 — expanded to eight generated models in rounds
5–5b — the oracle, both plans, the two dependency tables, `README.md` and the six generated documents in
`DOCS/`, i.e. seven generated Markdown documents in total) is written by `tools/gen/`, and
`tools/gen/regenerate_models.sh` reproduces each of them byte for byte.

## 9. Models and runs

| model | round 4 | its round-3 runs |
| --- | --- | --- |
| `uptane_2_1_0_base.spthy` | unchanged | kept |
| `uptane_2_1_0_no_derivcheck.spthy` | unchanged | kept |
| `uptane_2_1_0_attacks_and_witnesses.spthy` | unchanged | kept (except `a01`, `w29`: retired, outputs in `99_retired_round3/`) |
| `uptane_2_1_0_guided_traces.spthy` | new | - |
| `uptane_2_1_0_split_ecu.spthy` | changed (lemmas only; rules unchanged) | outputs deleted, run again |
| `uptane_2_1_0_fidelity_fixed.spthy` | changed (lemmas; F9 in five rules) | outputs deleted, run again |
| `oracle.py` | changed | does not invalidate runs (unchanged ranking for every lemma proved in round 3) |

Of the 262 round-3 runs, 49 are kept (unchanged model, same plan row, verdict kept), 202 are invalidated
(199 run again; `f_Sec_NoImageRollback_SameFilename`, `f_H0_Fun_RcOwn` and `f_H4_RcOwn` leave the plan)
and 11 are retired to the optional plan (6 on unchanged models moved to `99_retired_round3/`, 5 on
changed models deleted). Round 4 adds 83 runs. Active plan in round 4: 331 runs (282 to run); optional
plan: 11. Exact round-4 patch lists were recorded in the historical `4th_run_patch/manifest/` directory
(superseded by the clean round-5 archive plan of 441 active runs).

## 10. Runtime estimate (16 vCPU, 125 GiB; one run at a time, 4 threads, 100 GiB)

| part | runs | estimate |
| --- | ---: | --- |
| runs that completed in round 3 on the changed models, again | 183 | 9 h (round 3: 4.8 h split, 4.0 h fidelity) |
| new exists-trace lemmas on the refactored models (`sw_*`, new `f_Exec_*`, `fF_Exec_PartialUpdate_FreshTime_ClockTick`; includes the guided H16 and the two-install witness) | 44 | 8-12 h (round 3: 21 witnesses on the original rules took 2.6 h; split runs took about twice as long) |
| guided model and guided freeze (`h08`, `a01g`, `w29g`, `w31`, `s10g`) | 5 | unknown: minutes if the pins work, 6 h each if not |
| new helpers and invariants (`sh_*`, `si_*`, `f_*`) | 34 | under 2 h if they behave like the round-3 link lemmas; up to 6 h each if not |
| the 16 lemmas that failed in round 3 and run again (6 helpers, 10 theorems) | 16 | 3 min (the counterfactuals of `H5_Rank`, `H5_Contig`) to 6 h each |

Lower bound about 25-30 h; if every theorem, guided trace and new Director Targets helper uses its full
6 h, about 190 h (8 days). The optional plan adds up to about 60 h.

## 11. What was checked while writing the round-4 patch, and what was not (historical)

Checked at round-4 patch authoring time (historical log in `4th_run_patch/PRECHECK_SUMMARY.md`; fresh
round-5/6 post-campaign verification logs are in `00_preflight/prechecks_r5/`): `tools/gen/regenerate_models.sh` reproduces every
generated file; `tamarin-prover --parse-only` and the well-formedness check of Tamarin 1.12.0 (same binary
as the host) on every model in every `-D` configuration, with no warning; `pretest_models.py`; the oracle
replay; the fake-prover self-test (86 checks); `bash -n`, Python compilation, LF line endings; dry run and
apply-only on a mock archive built from the diagnosis logs.

Not checked: no new or changed lemma was proved or searched with Tamarin, as the request required. The
helpers of sections 3, the profile flags of sections 4 and 5, the invariants and the guided traces are
reasoned and statically checked, and their first decisions are replayed, but whether each proof or trace
search terminates within 6 h and 100 GiB is decided by the host run.


---

## 12. Round 4a outcome (2026-11-24 to 2026-11-28): the 9 runs without verdict (`R4-M3`, corrected in round 5b / `R5-m1`)

Applying `4th_run_patch` on top of the round-3 archive executed 331 planned runs under `MemoryMax=100G / GHC_HEAP=80G / TIMEOUT_SEC=21600`. **322 of 331 runs completed with their expected verdict** (including `s206_Sec_NoMixAndMatch`, `si_I3_DtgIsFull`, `si_I3_PtgIsPartial`, `f_I3_DtgIsFull`, `f_I3_PtgIsPartial`, all guided traces `a01g`/`s10g`/`w29g`, all `C22` witnesses, and 13 of 16 headline theorems). Exactly **9 runs** ended without a verdict (time-out or GHC heap limit):

| run(s) in round 4a | failure mode | root cause diagnosed from `.err` logs |
| --- | --- | --- |
| `si_I1_StoresSingle`, `f_I1_StoresSingle` | heap limit | `last(#j)` goal from `I1_StoresSingle` was chosen before discharging the 14 per-store `H0_Link_<S>` contradictions, expanding the store chain backward instead of closing immediately |
| `sh_I3_FullPhases`, `sh_I3_PartialPhases`, `f_I3_FullPhases`, `f_I3_PartialPhases` | time-out | The inductive phase helpers existed in round 4a without `H0_Link_Pc` in `uses` and without `pc_regress=True` in their oracle profile, causing backward expansion over raw `EcuPc` premises |
| `s210_Sec_FastForwardRecovery` | time-out | Without explicit Root-rotation order and key-separation helpers (`H3_RepoKeysInit`, `H3_RepoHandleUnique`, `H3_RootVersionUnique`, `H3_RootOrder`, `H3_NoOldRootTsKey`, `H3_NoOldRootSnKey`), proving that rotated Timestamp/Snapshot keys were never reused across Root versions looped over `RepoKeys` transitions and expanded helper-introduced nodes |
| `s213_Sec_PrimaryForwardIntegrity` | time-out | `H5_DirectorAuthorized` expanded the Primary image slot even though `K02_Primary_SendToSecondary` leaves it opaque, and `H5_DistributeResolved` did not fix `rec = <fn, hh, <hw, rc>>`, causing open record-shape case splits |
| `f_Sec_NoMixAndMatch_JointTargets` | heap limit | Needed `H5_UsedSnapshotUnique` and `H5_IcSnapshot` to connect `UsedSnapshot` to the Image Targets view `ic`, and needed `defer_neg_disj` in the oracle so negated-equality disjunctions did not split before resolving `Obs_CycleIc` |

## 13. Round 4b resolution (2026-11-28 to 2026-11-30): 342/342 closure (`R4-M3`, corrected in round 5b / `R5-m1`)

Round 4b closed all 9 open round-4a runs (adding 11 new runs: 9 `[reuse]` helpers + 2 fidelity rule witnesses `f_Exec_Witness_E2_DelegationsOnlyTargets` and `f_Exec_Witness_Y1_DelegatedKeyCompromise`, bringing the plan from 331 to 342) without weakening any theorem statement or altering any protocol rule:

* **Added `[reuse]` helpers (9):**
  * `H3_RepoKeysInit`, `H3_RepoHandleUnique`, `H3_RootVersionUnique`, `H3_RootOrder`, `H3_NoOldRootTsKey`, `H3_NoOldRootSnKey` (6 repository Root-rotation order and key-separation helpers for `Sec_FastForwardRecovery`).
  * `H5_DirectorAuthorized_Dist` (1 helper matching `K02_Primary_SendToSecondary` with an unexpanded Primary slot for `Sec_PrimaryForwardIntegrity`).
  * `H5_UsedSnapshotUnique`, `H5_IcSnapshot` (2 cycle-Snapshot uniqueness and Image-targets Snapshot binding helpers for `Sec_NoMixAndMatch_JointTargets`).
* **Strengthened helper conclusion & updated `uses` scoping:**
  * `H5_DistributeResolved`: strengthened conclusion to fix `rec = <fn, hh, <hw, rc>>`.
  * `I3_FullPhases` / `I3_PartialPhases`: added `H0_Link_Pc` to `uses` (and `pc_regress=True, identity_first=True` to their oracle profile; dead `bind_first` later removed in round 5 / `R4-m3`).
  * `Sec_FastForwardRecovery` (`s210`): replaced 14 low-level `H3_*` dependencies with `H3_RootVersionUnique`, `H3_NoOldRootTsKey`, `H3_NoOldRootSnKey`.
  * `Sec_PrimaryForwardIntegrity` (`s213`): switched from `H5_DirectorAuthorized` to `H5_DirectorAuthorized_Dist`.
  * `Sec_NoMixAndMatch_JointTargets` (`f_Sec_NoMixAndMatch_JointTargets`): replaced `H5_Rank` with `H5_UsedSnapshotUnique` and `H5_IcSnapshot`.
* **Added three general oracle profile flags in `tools/gen/oracle_core.py`:**
  * `no_last`: defers `last(#...)` goals (`I1_StoresSingle`, `Sec_FastForwardRecovery`).
  * `defer_neg_disj`: ranks negated-equality disjunctions low (`Sec_NoMixAndMatch_JointTargets`).
  * `own_base_only`: defers goals at nodes whose base timepoint name is not in `MAIN_NODES` (`Sec_FastForwardRecovery`).
* **Round 4b outcome:** 342 / 342 active runs completed with `as-expected=342`, `DEVIATES=0`, `NO VERDICT=0`, `CONDITIONAL=0`, `VOID=0`, `0` cgroup throttles/OOMs, peak `65.69 GiB`.

## 14. Round 5 — single-host, uniform-ceilings campaign (424 Round 5a + 17 Round 5b runs): resolution of all 18 round-4 review findings

The round-4 adversarial peer review (2026-11-30; 0 critical, 3 major `R4-M1`–`R4-M3`, 10 minor `R4-m1`–`R4-m10`, 5 editorial `R4-e1`–`R4-e5`) independently re-checked 176/220 all-traces proofs without `oracle.py` (0 invalid steps) and identified 18 refinements. Round 5 resolves **every single one** in a fresh `5th_run/` single-host, uniform-ceilings campaign (424 Round 5a + 17 Round 5b runs) under uniform `MemoryMax=100G / MemorySwapMax=0 / GHC_HEAP=80G / TIMEOUT_SEC=21600` ceilings (zero leftover round-3 90G records, zero `99_retired_round3/` clutter):

* **`R4-M1` (F7 payload-level vehicle binding):** Added trace-preserving payload observers `Obs_DirTargetsReleased(vin, v, tp)` (F1–F3), `Obs_DirTargetsAccepted(x, c, tp)` (H08, H09, K06) and `Obs_DirEmptyTargetsAccepted(x, c, tp)` (H10). Restated `Sec_DirectorTargetsVehicleBinding` and `Sec_DirectorEmptyTargetsVehicleBinding` over the full signed payload `tp` rather than version number `v`. Added negative control `s13_Attack_CrossVehicle_EmptyDirectorTargets_SameVersion` on unhardened `split_ecu`, where both vehicles receive coinciding version `v` (`tpA != tpB`) yet `pA` accepts `tpB`.
* **`R4-M2` (Standard vs. hardened separation & F5 on Standard model):** Added `H5_UsedSnapshotUnique`, `H5_IcSnapshot` and `s214_Sec_NoMixAndMatch_JointTargets` directly to the Standard-faithful `uptane_2_1_0_split_ecu.spthy` (zero dependence on N1–N3 or F7). Rewrote `RESULTS_SUMMARY.md` in `tools/build_final_reports.py` to report Standard-faithful (§4.2), unbounded (`-D=NO_REPO_BOUND`), and hardened/fidelity theorems in strictly separate tables.
* **`R4-M3` (Provenance, changelog, fresh prechecks):** Documented rounds 4a, 4b and 5 above; removed `4th_run_patch` instructions from `README.md`; executed all post-campaign consistency checks (`check_theory_consistency.py`, `regenerate_models.sh`, `pretest_models.py`, `pretest_oracle_replay.py`, `recheck_proofs.py`) into `00_preflight/prechecks_r5/` prior to finalizing `SHA256SUMS`.
* **`R4-m1` (§4.2 bounds & `-D=NO_REPO_BOUND` proofs):** Explicitly scoped every default theorem to §4.2 bounds in `RESULTS_SUMMARY.md` and `DOCS/ABSTRACTION_REGISTER.md`, and added `sNRB_*` in Track 4 proving all five per-repository theorems (`Sec_InstallIntegrity`, `Sec_NoImageRollback`, `Sec_DirectorControlsPartial_HonestDirector`, `Sec_VersionReportAuthenticity`, `Sec_PrimaryForwardIntegrity`) together with all 35 transitive helpers and 4 `Aux_*` lemmas under `-D=NO_REPO_BOUND`.
* **`R4-m2` (Non-vacuity & tightness witnesses):** Added `Exec_Witness_UpgradeSameEcu` (`r1 << r2`, `h1 != h2`, zero compromise, unablated; partial-verification Secondary `K07`) on `guided_traces`, `split_ecu` and `fidelity_fixed`; compromise-free `Exec_Witness_H04_DirRootUpdateRotateTsSn_Honest` on all three; and `Exec_Witness_FastForwardRecovery_RootCompromise` on `split_ecu` (initial Root key leak `Y0` forging both rotations via `H04`).
* **`R4-m3` (Oracle wording, dead flag, replay fixtures):** Corrected C9 wording (`oracle_core.py` names no lemma; generated `MAIN_NODES`/`LEMMA_PROFILE` tables are keyed by lemma name); removed dead `bind_first` from `I3_FullPhases`/`I3_PartialPhases`; added compressed round-5 oracle replay vectors in `tools/pretest/data/`.
* **`R4-m4` (`[no_derivcheck]` validation on all 3 rule sets):** Added `tools/gen/gen_no_derivcheck.py`, `uptane_2_1_0_split_ecu_no_derivcheck.spthy`, `uptane_2_1_0_fidelity_fixed_no_derivcheck.spthy`, `pretest_models.py` check `2c`, and Track 1 runs `h03b` and `h03c` confirming only `E0, E1, E2, G0, G1` are flagged.
* **`R4-m5` (Abstraction register completeness & Standard citation):** Added rows `A6` (`Y4` ECU key-leak only), `M7` (`C0`–`C2` honest OEM release) and `M8` (`J3`/`J4` typing assumptions including `G0`'s structural signature check) to `DOCS/ABSTRACTION_REGISTER.md`, citing `https://uptane.org/papers/uptane-standard.2.1.0.pdf`.
* **`R4-m6` (Forward simulation & `I3` `[reuse]` fix):** Restated universal safety transfer (`split_ecu` → `base`) as forward simulation requiring no `I1`–`I3`, placed `I1`–`I3` on the backward direction, and resolved the §3 `[reuse]` wording contradiction in `DOCS/REFACTORING_EQUIVALENCE.md`.
* **`R4-m7` (Proof re-checker & memory tiers):** Added standalone oracle-free `tools/recheck_proofs.py` and auto-generated `RECHECK_RESOURCE_TABLE.md`.
* **`R4-m8` (Coverage scope):** Added default-configuration scope header and `--switch-summary` per-`-D` table in `tools/check_rule_coverage.py` and `RULE_COVERAGE_FIDELITY_MODEL.txt`.
* **`R4-m9` (Upstream binary provenance):** Verified the host `tamarin-prover` binary matches the official unmodified upstream Tamarin 1.12.0 Ubuntu release tarball (`SHA-256 201be06f...`) and recorded URL + hashes authoritatively in `00_preflight/environment.txt` (and in the round-5/6 pre-unification long-form `README.md`). (The round-5 reviewer independently verified upstream tarball and binary hashes and retracted `R4-m9`.)
* **`R4-m10` (N2 closure on `Sec_FastForwardRecovery`):** Proved BOTH `s215_Sec_FastForwardRecovery_RootKeyOnly` (narrowed Root-key-only exemption on Standard-faithful `split_ecu`) AND `f_Sec_FastForwardRecovery` (original verbatim statement on N2-closed `fidelity_fixed` default).
* **`R4-e1`–`R4-e5` (Editorial & hygiene):** Transparent `CAMPAIGN_LOG_SNAPSHOT.txt` tracking in `tools/refine_archive.py` (`R4-e1`); corrected `a01g`/`s10g` narrative (`R4-e2`); fixed missing `|` in `doc_matrix.md` (`R4-e3`); moved `F4_TokenFresh`/`F4_AcceptedTimeAttested`/`Sec_NoFreeze_WallClock` to the end of `fidelity_lemmas.py` eliminating stale `hide_lemma=F4_*` (`R4-e4`); reported `h70` verdict-only without claiming SEQDFS step stability (`R4-e5`).

## 15. Round 5b (2026-12-02): closure of all 12 round-5 peer-review findings (`R5-m1`–`R5-m8`, `R5-e1`–`R5-e4`)

The round-5 adversarial peer review (2026-12-02; **0 critical, 0 major**, 8 minor `R5-m1`–`R5-m8`, 4 editorial `R5-e1`–`R5-e4`; 16/18 round-4 findings closed, 2 partial, 0 open; 291/292 all-traces proofs independently oracle-free re-checked with 0 differences) confirmed that no theorem or attack was affected and required no full re-run. Round 5b resolves **all 12 findings** (all 5 required file edits + editorial cleanups + the 2 optional host runs `R5-m4` and `R5-m7`), keeping every original model (`base`, `attacks_and_witnesses`, `guided_traces`, `split_ecu`, `fidelity_fixed`, `*_no_derivcheck`, and `oracle.py`) byte-for-byte unchanged so all 424 existing runs remain 100% consistent:

* **`R5-m1` (Changelog §§12–13 accuracy):** Corrected the 5 misnamed round-4a open runs (`sh_I3_FullPhases`, `sh_I3_PartialPhases`, `f_I3_FullPhases`, `f_I3_PartialPhases`, `s213_Sec_PrimaryForwardIntegrity`) and exact 11 round-4b additions directly from `4th_run/campaign.log` and the 4a→4b generator diff.
* **`R5-m2` (Maude ELF binary hash):** Updated `run_campaign_100gb_6h.sh` `preflight()` to hash `$MAUDE_LIB/maude` (`9dd4044e693944aae97ad72086bc70275fa34bf635f9b377a5b2100bf3ed8655`) alongside wrapper `~/.local/bin/maude`, recording the ELF SHA-256 authoritatively in `00_preflight/environment.txt` (and in the pre-unification `README.md`).
* **`R5-m3` (Forward-simulation side condition):** Stated the kind-ownership side condition explicitly in `DOCS/REFACTORING_EQUIVALENCE.md` §§2 and 4 and added mechanical check `2d` in `tools/pretest/pretest_models.py` confirming all 27/27 mentions of kind-specific stores use tuple patterns in `base` `St` (0 bare variables).
* **`R5-m4` (Standard-faithful image-bearing Targets binding):** Added `tools/gen/gen_split_targets_binding.py` generating companion theory `models/uptane_2_1_0_split_ecu_targets_binding.spthy` (byte-identical to `split_ecu` + single appended `Sec_DirectorTargetsVehicleBinding`), verified by `pretest_models.py` check `2e` and `regenerate_models.sh`, and executed Track 1 `h06b`/`h23b` plus Track 4 `sTB_*` (all 13 transitive helpers + `sTB_Sec_DirectorTargetsVehicleBinding`) under uniform `100G / 80G / 6h` ceilings — establishing 14 Standard-faithful §4.2 theorems and sharpening F7 strictly to empty Director Targets (`H10`).
* **`R5-m5` (Witness scopes):** Documented exact scopes of `Exec_Witness_UpgradeSameEcu` (partial-verification Secondary `K07` only) and `Exec_Witness_FastForwardRecovery_RootCompromise` (initial Root key leak `Y0` forging both `H04` rotations without `X1`) authoritatively in `DOCS/ATTACK_IMPLICATIONS.md` and §14 above (with `w32`'s partial-Secondary scope also noted in the pre-unification `README.md`).
* **`R5-m6` (Abstraction register completeness):** Added rows `M9` (image encryption `senc`/`aenc`), `V4` (trusted offline provisioning `D0`/`D1`), and `V5` (`Unique`/`OnlyOnce` restrictions including `Unique(<'ecu_id', ...>)`) to `DOCS/ABSTRACTION_REGISTER.md`.
* **`R5-m7` (`-D=FRESH_TIME_ATTESTATION` stripped derivation check):** Added and ran Track 1 `h03d_wf_fidelity_no_derivcheck_FRESH_TIME_ATTESTATION` under uniform `100G / 80G / 6h` ceilings, confirming only `E0, E1, E2, G0, G1` are flagged.
* **`R5-m8` & `R5-e4` (`tools/recheck_proofs.py` repairs):** Fixed `summary_verdict()` to accept `falsified - found trace (N steps)` so `h70` passes cleanly; subtracted reload-inserted `by sorry` leaves for `--include-exists` `exists-trace` verification; resolved `--open-chains` from `verdict.txt` (`open_chains` recorded by `run_campaign_100gb_6h.sh`) or `.systemd` `runner_command` rather than an unset flag in `tamarin_flags`.
* **`R5-e1`–`R5-e3` (Editorial cleanups):** Restored missing final digit `6` of the Tamarin tarball SHA-256 in the round-5b pre-unification `README.md` (`R5-e1`; upstream binary and tarball hashes now live authoritatively in `00_preflight/environment.txt`); corrected `tools/pretest/data/README.md` step count (`47` in round 4b fixture / `45` in round 5), file count (`seven`), and pre-campaign extraction note (`R5-e2`); cleaned all 6 stale labels (phase-order description in the pre-unification `README.md`, `gen_plan.py` `CHANGED_R4` note, `"spuriously satisfied"` in `DOCS/ATTACK_IMPLICATIONS.md`, changelog title, duplicated `SUMMARY.txt` header) and removed unused `tools/rebuild_summary.py` (`R5-e3`).

## 16. Round 6 (2026-12-03): hygiene, verification tooling and documentation closure (`R6-m1`–`R6-m9`, `R6-e1`–`R6-e5`)

The round-6 adversarial review identified 9 minor (`R6-m1`–`R6-m9`) and 5 editorial (`R6-e1`–`R6-e5`) issues in documentation, verifier scripts and archive hygiene, with **zero** issues affecting any `.spthy` model, proof, trace or verdict. Round 6 resolves all 14 items while keeping all 9 `models/*.spthy` files, `models/oracle.py`, `tools/campaign_plan*.psv`, all 441 `by_lemma/*/verdict.txt` records and all Track 1–5 proof/trace/log outputs **100% byte-identical** (zero Tamarin proof re-runs required):

* **`R6-m1` (`F6` / `E1` release-counter conformance alignment):** Aligned `DOCS/AUDIT_TRACEABILITY_MATRIX.md` (`F6`) and `DOCS/ABSTRACTION_REGISTER.md` (`E1`) on Uptane Standard 2.1.0 §5.2.3.1.1 (`SHOULD` include a release counter in metadata) vs. §5.4.3.4 step 5 (`SHALL ... if it exists` — verify it when present).
* **`R6-m2` (`build_docs.py` column-scoped `fill_outcomes()`):** Restricted `fill_outcomes()` in `tools/gen/build_docs.py` to scan only each table's `Runs` / `This campaign` column rather than full rows, fixing `R5-m8` from 17 runs to its exact 4 runs (`2 verified, 1 PROVED, 1 falsified`) with zero unintended changes to other rows.
* **`R6-m3` (Forward-simulation `DirTsSn` 5-tuple check):** Clarified in `DOCS/REFACTORING_EQUIVALENCE.md` (§2 item 8, §4) that a partial-verification Secondary holds `<'tgp', %v>` (2-tuple, not `'na'`) in `dM` while `H04`–`H07` match `dM` as a 5-tuple, and enforced exact 5-tuple arity for `DirTsSn` plus tuple-only (non-`'na'`) for the other 7 kind-specific stores in `tools/pretest/pretest_models.py` check `2d`.
* **`R6-m4` (Bytecode hygiene & `environment.txt`):** Exported `PYTHONDONTWRITEBYTECODE=1` and passed `-B` across `run_campaign_100gb_6h.sh` and `tools/build_final_reports.py`; restricted `tools/gen` hashing in `preflight()` to regular files only; removed all `__pycache__`/`.pyc` files; and refreshed `00_preflight/environment.txt` and `environment.txt` cleanly via `--preflight-only`.
* **`R6-m5` (`uptane-standard.2.1.0.pdf` tracking):** Retained `uptane-standard.2.1.0.pdf` in the archive root, included it in `SHA256SUMS`, and updated `DOCS/ABSTRACTION_REGISTER.md` to cite both the official URL and the archived copy.
* **`R6-m6` (`check_theory_consistency.py` header declarations):** Extended `parts()` to compare normalized theory header declarations (`builtins:`, `functions:`, `equations:`, `predicates:`, `macros:`, `heuristic:`, `tactic:`); confirmed `411/411` solved theories match with `0` mismatches.
* **`R6-m7` (`pretest_oracle_replay.py` strict default):** Made strict zero-difference replay the default for every archive run and moved legacy round-3 `ROUND4_FLAGS` tolerance behind an explicit `--allow-round4-diff` flag.
* **`R6-m8` (Six abstraction/equivalence clarifications):** Documented per-filename OEM `RelCtr` vs. ECU scalar floor (`E1`), partial-Secondary omission of `H10`/Director Root rotation (`V3`/`M5`), `K05`/`K08` plaintext hash `h(~bS)` vs. `K01` ciphertext hash `h(ct)` (`M9`), coupled key rotation in `X0`/`X1` (`M3`), fresh-atom input patterns `In(~tok)`/`In(~b)` (`T2`/`M4`), and pure-observer forward-simulation transfer of `sTB_Sec_DirectorTargetsVehicleBinding` (`REFACTORING_EQUIVALENCE.md` §4).
* **`R6-m9` (`RESULTS_SUMMARY.md` `I1`–`I3` status & `syntax_checks_post.log`):** Printed dependency-checked `PROVED`/`CONDITIONAL`/`VOID` status from `proof_status` for all `I1`–`I3` invariants in `RESULTS_SUMMARY.md` and recorded post-fix shell/Python syntax checks in `00_preflight/prechecks_r5/syntax_checks_post.log`.
* **`R6-e1`–`R6-e5` (Editorial fixes):** Corrected shifted `(check 9)/(check 10)` references in `doc_refactoring_head.md`; updated `tools/gen/README.md` to `"eight generated models"` + `gen_split_targets_binding.py`; updated historical framing in `DIAGNOSIS_AND_CHANGELOG.md`; fixed `207` count in `gen_split_targets_binding.py`, `#` comments in `lemmas_r4.py` and `gen_plan.py`, and `uptane_2_1_0_base.spthy` in `doc_attack_implications.md`; and updated the pre-unification `doc_readme.md` to `"single-host, uniform-ceilings campaign (424 Round 5a runs + 17 Round 5b runs)"` (aligned with §14 above after concise-README unification).
