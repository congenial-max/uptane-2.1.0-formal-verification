"""Generate tools/campaign_plan.psv (one campaign run per line) and DOCS tables from the lemma tables.

usage: gen_plan.py <out.psv> [--optional <optional.psv>] [--pretest <pretest_results.tsv>]

Round 4: runs of phase 2 (optional direct searches, a duplicate, and the unguided forms of the three
lemmas that now have guided forms) are written to the optional plan, which the runner executes only with
--include-optional.  Their round-3 outputs are moved out of the active archive by the round-4 patch.

Line format (the runner's native format):
    run_id|track|kind|model|defines|lemma|quantifier|extra tamarin flags|expect|expected text
kind: wf (well-formedness + derivation check), pre (precompute only), prove (one lemma).
defines: space separated -D names.  expect: verified | falsified | wf_ok | wf_derivcheck_only:<rules> | complete.
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lemmas_aw as AW
import split_lemmas as SL
import fidelity_lemmas as FL
import lemmas_r4 as R

B = "uptane_2_1_0_base.spthy"
N = "uptane_2_1_0_no_derivcheck.spthy"
NS = "uptane_2_1_0_split_ecu_no_derivcheck.spthy"
NF = "uptane_2_1_0_fidelity_fixed_no_derivcheck.spthy"
A = "uptane_2_1_0_attacks_and_witnesses.spthy"
S = "uptane_2_1_0_split_ecu.spthy"
STB = "uptane_2_1_0_split_ecu_targets_binding.spthy"
F = "uptane_2_1_0_fidelity_fixed.spthy"
G = "uptane_2_1_0_guided_traces.spthy"
EX = "--stop-on-trace=SEQDFS --heuristic=O --oraclename=oracle.py"
AT = "--heuristic=O --oraclename=oracle.py"

PRE = {}


def load_pretest(path):
    if not path or not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f = line.rstrip("\n").split("\t")
        PRE[(f[0], f[1], f[2])] = f          # model, defines, lemma


# lemmas whose statement or helper set changed in rounds 4-5: a round-3 sandbox note would describe another lemma
CHANGED_R4 = {"H5_DirTgVerStable", "H4_DirTgVerStep", "Sec_DirectorTargetsVehicleBinding",
              "Sec_DirectorEmptyTargetsVehicleBinding", "Sec_NoMixAndMatch_JointTargets"}


def note(model, defines, lemma, text):
    if lemma in CHANGED_R4:
        return text + " [statement or helpers added/revised in rounds 4-5; not run in the round-3 authoring sandbox]"
    f = PRE.get((model, defines, lemma))
    if not f:
        return text + " [not run in the authoring sandbox]"
    if f[3] == "no verdict":
        return ("%s [authoring sandbox: no verdict under its caps (2 CPUs, 6 GiB), stopped after %s s at %s MiB; "
                "says nothing about the lemma]" % (text, f[5], f[6]))
    return "%s [authoring sandbox: %s, %s steps, %s s, %s MiB]" % (text, f[3], f[4], f[5], f[6])


rows = []
PHASE = {}          # run_id -> 0 decisive and usually short, 1 security theorems, 2 optional (opt-in plan)
OPTIONAL = {        # round 4: phase 2, with the reason (RESULTS_SUMMARY.md and the patch manifest cite it)
    "h71_bound22_dfs_Sec_DirectorControlsPartial": "duplicate of h70 (same lemma, same bound, default search)",
    "a10_direct_Sec_NoFreeze": "direct counterexample search; the attack lemma is the evidence",
    "a11_direct_Obs_DirectorSnapshotVehicleBinding": "direct counterexample search; the attack lemma is the evidence",
    "a12_direct_Sec_CompromiseResilience_NO_REPO_BOUND": "direct counterexample search; the attack lemma is the evidence",
    "s204_Sec_NoFreeze": "direct counterexample search on the split model; s10g is the evidence",
    "s207_Obs_DirectorSnapshotVehicleBinding": "direct counterexample search on the split model; s11 is the evidence",
    "s208_Sec_DirectorControlsPartial": "direct counterexample search on the split model; s12 is the evidence",
    "f_Obs_NoFreeze_WallClock": "direct counterexample search; f_Attack_WallClock_StaleAttestation is the evidence",
    "a01_Attack_Freeze_CachedImageSnapshot": "superseded by a01g (guided form; its trace is a trace of this lemma)",
    "w29_Exec_Witness_H16_ImageSnapshotReplaced": "superseded by w29g (guided form; its trace is a trace of this lemma)",
    "s10_Attack_Freeze_CachedImageSnapshot": "superseded by s10g (guided form; its trace is a trace of this lemma)",
}


def row(rid, track, kind, model, defines, lemma, quant, flags, expect, text, phase=0):
    assert "|" not in text and re.fullmatch(r"[A-Za-z0-9_]+", rid), rid
    assert rid not in [r[0] for r in rows], "duplicate run id " + rid
    if rid in OPTIONAL:
        phase = 2
        text = "OPTIONAL (--include-optional): %s. %s" % (OPTIONAL[rid], text)
    rows.append([rid, track, kind, model, defines, lemma, quant, flags, expect, text])
    PHASE[rid] = phase


def prove(rid, track, model, defines, lemma, quant, flags, expect, text, phase=None):
    if phase is None:
        # an all-traces Sec_/Obs_ lemma expected to hold is a theorem (phase 1); a search for a
        # counterexample of an all-traces lemma without a hand-written trace lemma is optional (phase 2)
        target = quant == "all-traces" and lemma.startswith(("Sec_", "Obs_"))
        phase = 0 if not target else (1 if expect == "verified" else 2)
        if rid.startswith("h"):
            phase = 0                       # the hygiene items of Track 1 stay where the audit put them
    row(rid, track, "prove", model, defines, lemma, quant, flags, expect, note(model, defines, lemma, text), phase)


T1, T2, T3, T4, T5 = "01_hygiene", "02_rule_witnesses", "03_attacks", "04_split_ecu_safety", "05_fidelity_fixes"

# ------------------------------------------------------------------------------------------- Track 1
row("h01_wf_base", T1, "wf", B, "", "-", "-", "", "wf_ok", "no warning (Round 1: all checks successful, 648 s)")
row("h02_wf_base_NO_REPO_BOUND", T1, "wf", B, "NO_REPO_BOUND", "-", "-", "", "wf_ok", "no warning (never run before)")
row("h03_wf_no_derivcheck", T1, "wf", N, "", "-", "-", "", "wf_derivcheck_only:E0,E1,E2,G0,G1",
    "derivation-check findings only for E0 E1 E2 G0 G1, the rules that carried no_derivcheck; any other finding is new")
row("h03b_wf_split_no_derivcheck", T1, "wf", NS, "", "-", "-", "", "wf_derivcheck_only:E0,E1,E2,G0,G1",
    "round 5 (R4-m4): derivation-check on split_ecu with [no_derivcheck] stripped; findings only for E0 E1 E2 G0 G1")
row("h03c_wf_fidelity_no_derivcheck", T1, "wf", NF, "", "-", "-", "", "wf_derivcheck_only:E0,E1,E2,G0,G1",
    "round 5 (R4-m4): derivation-check on fidelity_fixed with [no_derivcheck] stripped; findings only for E0 E1 E2 G0 G1")
row("h03d_wf_fidelity_no_derivcheck_FRESH_TIME_ATTESTATION", T1, "wf", NF, "FRESH_TIME_ATTESTATION", "-", "-", "",
    "wf_derivcheck_only:E0,E1,E2,G0,G1",
    "round 5b (R5-m7): derivation-check on fidelity_fixed -D=FRESH_TIME_ATTESTATION with [no_derivcheck] stripped; findings only for E0 E1 E2 G0 G1")
row("h04_wf_attacks_and_witnesses", T1, "wf", A, "", "-", "-", "", "wf_ok", "no warning (rules identical to the base model)")
row("h05_wf_attacks_and_witnesses_NO_REPO_BOUND", T1, "wf", A, "NO_REPO_BOUND", "-", "-", "", "wf_ok", "no warning")
row("h06_wf_split_ecu", T1, "wf", S, "", "-", "-", "", "wf_ok", "no warning")
row("h06b_wf_split_ecu_targets_binding", T1, "wf", STB, "", "-", "-", "", "wf_ok",
    "round 5b (R5-m4): no warning (rules and restrictions identical to split_ecu)")
row("h08_wf_guided_traces", T1, "wf", G, "", "-", "-", "", "wf_ok",
    "no warning (round 4; rules identical to the base model)")
row("h07_wf_split_ecu_NO_REPO_BOUND", T1, "wf", S, "NO_REPO_BOUND", "-", "-", "", "wf_ok", "no warning")
FID_CFG = ["", "FRESH_TIME_ATTESTATION", "SEPARATE_SUPPLIER_COMPROMISE", "OMIT_MANIFEST_NONCE_CHECK",
           "OMIT_RELEASE_COUNTER_CHECK", "NO_REPO_BOUND"]
for n, d in enumerate(FID_CFG):
    row("h1%d_wf_fidelity%s" % (n, ("_" + d) if d else ""), T1, "wf", F, d, "-", "-", "", "wf_ok", "no warning")
k = 20
for m, tag, cfgs, txt in [(B, "base", ["", "NO_REPO_BOUND"], "31 raw and 31 refined sources, deconstructions complete (Round 1; authoring sandbox: 22 s, 632 MiB)"),
                          (A, "attacks_and_witnesses", [""], "31 raw and 31 refined sources, deconstructions complete"),
                          (S, "split_ecu", ["", "NO_REPO_BOUND"], "45 raw and 45 refined sources, deconstructions complete (authoring sandbox: 44 s, 0.9 GiB)"),
                          (F, "fidelity", FID_CFG, "45 raw and 45 refined sources, deconstructions complete (authoring sandbox: about 60 s, 0.9 GiB)")]:
    for d in cfgs:
        row("h%d_pre_%s%s" % (k, tag, ("_" + d) if d else ""), T1, "pre", m, d, "-", "-", "", "complete", txt)
        k += 1
row("h23b_pre_split_ecu_targets_binding", T1, "pre", STB, "", "-", "-", "", "complete",
    "round 5b (R5-m4): 45 raw and 45 refined sources, deconstructions complete (rules identical to split_ecu)")
for n, (l, st) in enumerate([("Aux_TimeKeySecrecy", 2), ("Aux_RepoKeySecrecy", 28), ("Aux_DelegKeySecrecy", 8),
                             ("Aux_EcuKeySecrecy", 34)]):
    row("h4%d_%s" % (n, l), T1, "prove", B, "", l, "all-traces", "", "verified", "verified (Round 1: %d steps)" % st)
    row("h5%d_%s_NO_REPO_BOUND" % (n, l), T1, "prove", B, "NO_REPO_BOUND", l, "all-traces", "", "verified",
        "verified; closes audit finding F9 (never run before)")
row("h60_Sec_ImageConfidentiality", T1, "prove", B, "", "Sec_ImageConfidentiality", "all-traces", "", "verified",
    "verified (Round 1: 10 steps)")
row("h70_bound22_seqdfs_Sec_DirectorControlsPartial", T1, "prove", B, "", "Sec_DirectorControlsPartial", "all-traces",
    "--bound=22 --stop-on-trace=SEQDFS", "falsified",
    "falsified; Round 2 found the 22-step trace only at 82.69 GiB, this bounded sequential search should need far less")
row("h71_bound22_dfs_Sec_DirectorControlsPartial", T1, "prove", B, "", "Sec_DirectorControlsPartial", "all-traces",
    "--bound=22", "falsified", "falsified; same hypothesis with the default iterative-deepening search")

# ------------------------------------------------------------------------------------------- Track 2
R1 = {"Exec_FullUpdate": 113, "Exec_PartialUpdate": 93, "Exec_Delegation": 97, "Exec_MultiRoleDelegation": 105,
      "Exec_Encrypted": 94, "Exec_FastForwardRecovery": 71}
for n, l in enumerate(R1):
    prove("w0%d_%s" % (n + 1, l), T2, B, "", l, "exists-trace", EX, "verified", "verified (Round 1: %d steps)" % R1[l])
for n, l in enumerate(AW.LEMMAS):
    prove("w%d_%s" % (n + 10, l["name"]), T2, A, "", l["name"], "exists-trace", EX, "verified",
          "verified: witness for rule %s" % l["rule"])
prove("w29g_" + R.H16_G["name"], T2, G, "", R.H16_G["name"], "exists-trace", EX, "verified",
      "verified: witness for rule H16 on the original rules (round 4; guided form of w29, whose trace it implies)")
prove("w31_" + R.TWO_INSTALLS["name"], T2, G, "", R.TWO_INSTALLS["name"], "exists-trace", EX, "verified",
      "verified: two installs on one ECU, original rules, no compromise, no ablation (round 4, finding C22)")
prove("w32_" + R.UPGRADE_SAME_ECU["name"], T2, G, "", R.UPGRADE_SAME_ECU["name"], "exists-trace", EX, "verified",
      "verified: strict upgrade (r1 << r2, h1 != h2) on one ECU, original rules, no compromise, no ablation (round 5, R4-m2)")
prove("w33_" + R.H04_HONEST["name"], T2, G, "", R.H04_HONEST["name"], "exists-trace", EX, "verified",
      "verified: compromise-free witness for rule H04 (honest Director Root rotation with Ts/Sn key rotation; round 5, R4-m2)")

# ------------------------------------------------------------------------------------------- Track 3
REFUTES = {"Attack_Freeze_CachedImageSnapshot": "refutes Sec_NoFreeze (conjunct 2)",
           "Attack_CrossVehicle_DirectorSnapshot": "refutes Obs_DirectorSnapshotVehicleBinding",
           "Attack_BothRepositories": "refutes Sec_CompromiseResilience without Bound_OneRepository",
           "Attack_StaleTime_Freeze": "audit finding F4 (stale time attestation)",
           "Attack_CrossVehicle_EmptyDirectorTargets": "audit finding F7 (empty Director Targets of another vehicle)",
           "Attack_PartialInstall_DirectorCompromise": "refutes Sec_DirectorControlsPartial"}
for n, l in enumerate(AW.ATTACKS):
    d = l.get("defines") or ""
    prove("a0%d_%s" % (n + 1, l["name"]), T3, A, d, l["name"], "exists-trace", EX, "verified",
          "verified: " + REFUTES[l["name"]])
prove("a01g_" + R.FREEZE_G["name"], T3, G, "", R.FREEZE_G["name"], "exists-trace", EX, "verified",
      "verified: refutes Sec_NoFreeze (conjunct 2) on the original rules (round 4; guided form of a01, whose trace "
      "it implies; DOCS/ATTACK_IMPLICATIONS.md)")
DIRECT = "--stop-on-trace=SEQDFS --bound=60"
prove("a10_direct_Sec_NoFreeze", T3, B, "", "Sec_NoFreeze", "all-traces", DIRECT, "falsified",
      "optional direct search; falsified if the search finds the trace within the caps (Rounds 1 and 2 did not); the Attack_ lemma is the evidence either way")
prove("a11_direct_Obs_DirectorSnapshotVehicleBinding", T3, B, "", "Obs_DirectorSnapshotVehicleBinding", "all-traces",
      DIRECT, "falsified", "optional direct search; see a10")
prove("a12_direct_Sec_CompromiseResilience_NO_REPO_BOUND", T3, B, "NO_REPO_BOUND", "Sec_CompromiseResilience",
      "all-traces", DIRECT, "falsified", "optional direct search; see a10")

# ------------------------------------------------------------------------------------------- Track 4
for n, l in enumerate(R1):
    prove("s0%d_%s" % (n + 1, l), T4, S, "", l, "exists-trace", EX, "verified",
          "verified: regression of the refactoring (same statement as on the original model)")
for n, l in enumerate(SL.SPLIT_ATTACKS):
    prove("s1%d_%s" % (n, l), T4, S, "", l, "exists-trace", EX, "verified",
          "verified: " + REFUTES[l] + ", on the split-ECU rules")
prove("s10g_" + R.FREEZE_G["name"], T4, S, "", R.FREEZE_G["name"], "exists-trace", EX, "verified",
      "verified: refutes Sec_NoFreeze (conjunct 2) on the split-ECU rules (round 4; guided form of s10)")
prove("s13_" + R.CROSS_VEH_SAME_VER["name"], T4, S, "", R.CROSS_VEH_SAME_VER["name"], "exists-trace", EX, "verified",
      "verified: payload-level F7 negative control on the UNHARDENED split-ECU rules with coinciding version number v (round 5, R4-M1)")
for l in R.SPLIT_WITNESSES + [R.H16_G["name"], R.TWO_INSTALLS["name"], R.UPGRADE_SAME_ECU["name"],
                              R.H04_HONEST["name"], R.FFR_EXEMPTION["name"]]:
    prove("sw_" + l, T4, S, "", l, "exists-trace", EX, "verified",
          "verified: rule witness / non-vacuity on the split-ECU rules (rounds 4-5)")
for n, l in enumerate(["Aux_TimeKeySecrecy", "Aux_RepoKeySecrecy", "Aux_DelegKeySecrecy", "Aux_EcuKeySecrecy"]):
    prove("s2%d_%s" % (n, l), T4, S, "", l, "all-traces", "", "verified", "verified: regression of the refactoring")
for h in SL.H:                      # ids carry the lemma name, so they do not shift when a helper is added
    prove("sh_%s" % h["name"], T4, S, "", h["name"], "all-traces", AT, "verified",
          "verified: helper (%s)" % h["group"])
for name in SL.INV_NAMES:
    prove("si_%s" % name, T4, S, "", name, "all-traces", AT, "verified",
          "verified: refactoring invariant %s, proved for the split-ECU stores (round 4, finding C5)" % name[:2])
n = 200
for name, t in SL.TARGETS.items():
    flags = AT if t["expect"] == "verified" else (AT + " --stop-on-trace=SEQDFS --bound=60")
    txt = ("verified: security theorem; a proof only together with every lemma it rests on (PROOF_STATUS.md)" if t["expect"] == "verified"
           else "falsified if the search finds the trace within the caps; the matching Attack_ lemma (s10-s12) is the evidence either way")
    prove("s%d_%s" % (n, name), T4, S, "", name, "all-traces", flags, t["expect"], txt)
    n += 1
for name, t in SL.SPLIT_NEW.items():
    prove("s%d_%s" % (n, name), T4, S, "", name, "all-traces", AT, t["expect"],
          "verified: round-5 Standard-model theorem (%s); a proof only together with every lemma it rests on (PROOF_STATUS.md)"
          % ("F5 without N1-N3/F7, R4-M2" if "MixAndMatch" in name else "N2-immune FFR exemption, R4-m10"))
    n += 1

# Round 5 (R4-m1): per-repository security theorems proved WITHOUT Bound_OneRepository (-D=NO_REPO_BOUND)
NRB_TARGETS = [
    "Sec_InstallIntegrity",
    "Sec_NoImageRollback",
    "Sec_DirectorControlsPartial_HonestDirector",
    "Sec_VersionReportAuthenticity",
    "Sec_PrimaryForwardIntegrity",
]
def split_helpers(targets):
    need = []
    for t in targets:
        for h in SL.transitive(t):
            if h not in need:
                need.append(h)
    order = [h["name"] for h in SL.H]
    return [h for h in order if h in need]

for l in ("Aux_TimeKeySecrecy", "Aux_RepoKeySecrecy", "Aux_DelegKeySecrecy", "Aux_EcuKeySecrecy"):
    prove("sNRB_" + l, T4, S, "NO_REPO_BOUND", l, "all-traces", "", "verified",
          "verified: original reuse lemma under -D=NO_REPO_BOUND (round 5, R4-m1)")
for h in split_helpers(NRB_TARGETS):
    prove("sNRB_" + h, T4, S, "NO_REPO_BOUND", h, "all-traces", AT, "verified",
          "verified: helper under -D=NO_REPO_BOUND (round 5, R4-m1)")
for name in NRB_TARGETS:
    prove("sNRB_" + name, T4, S, "NO_REPO_BOUND", name, "all-traces", AT, "verified",
          "verified: per-repository security theorem WITHOUT Bound_OneRepository (-D=NO_REPO_BOUND; round 5, R4-m1); "
          "a proof only together with every lemma it rests on (PROOF_STATUS.md)")

# Round 5b (R5-m4): Sec_DirectorTargetsVehicleBinding on the unhardened Standard-faithful split-ECU rules
# (companion theory uptane_2_1_0_split_ecu_targets_binding.spthy with full reuse closure in the same theory)
TB_DIRECT = ["H2_ReadDirRoot", "H0_AuthorizedVin"] + SL.AUTH_USES
def split_helpers_from(direct):
    need = []
    for h in direct:
        for d in [h] + SL.transitive(h):
            if d not in need:
                need.append(d)
    order = [h["name"] for h in SL.H]
    return [h for h in order if h in need]

for l in ("Aux_TimeKeySecrecy", "Aux_RepoKeySecrecy", "Aux_DelegKeySecrecy", "Aux_EcuKeySecrecy"):
    prove("sTB_" + l, T4, STB, "", l, "all-traces", "", "verified",
          "verified: original reuse lemma on split_ecu_targets_binding (round 5b, R5-m4)")
for h in split_helpers_from(TB_DIRECT):
    prove("sTB_" + h, T4, STB, "", h, "all-traces", AT, "verified",
          "verified: transitive helper for Sec_DirectorTargetsVehicleBinding on Standard-faithful split-ECU rules (round 5b, R5-m4)")
prove("sTB_Sec_DirectorTargetsVehicleBinding", T4, STB, "", "Sec_DirectorTargetsVehicleBinding", "all-traces", AT, "verified",
      "verified: Standard-faithful image-bearing Director Targets vehicle binding (round 5b, R5-m4; ECU-ID matching "
      "in H08/H09/K06 plus Unique(<'ecu_id', ...>) already binds image-bearing Targets without F7 hardening); "
      "a proof only together with every lemma it rests on (PROOF_STATUS.md)")

# ------------------------------------------------------------------------------------------- Track 5
def fid_helpers(targets):
    need = []
    for t in targets:
        for h in FL.transitive(t):
            if h not in need:
                need.append(h)
    order = [h["name"] for h in FL.H]
    return [h for h in order if h in need]


CODE = {"": "f_", "FRESH": "fF_", "SUPPLIER": "fS_", "NONCE": "fN_", "RC": "fR_"}   # one prefix per configuration


def f(prefix, defines, lemma, quant, flags, expect, text):
    prove(CODE[prefix] + lemma, T5, F, defines, lemma, quant, flags, expect, text)


# default configuration (F7 only)
for l in ("Exec_PartialUpdate", "Exec_FullUpdate"):
    f("", "", l, "exists-trace", EX, "verified", "verified: the F7 fix keeps the honest run executable")
f("", "", "Attack_WallClock_StaleAttestation", "exists-trace", EX, "verified", "verified: refutes Obs_NoFreeze_WallClock")
f("", "", "Obs_NoFreeze_WallClock", "all-traces", AT + " --stop-on-trace=SEQDFS --bound=60", "falsified",
  "falsified if the search finds the trace within the caps; Attack_WallClock_StaleAttestation is the evidence either way")
for l in R.FIDELITY_EXTRA_ORIGINAL_EXEC:
    f("", "", l, "exists-trace", EX, "verified", "verified: original executability lemma on the fidelity rules (round 4)")
for l in R.FIDELITY_WITNESSES + [R.H16_G["name"], R.TWO_INSTALLS["name"],
                                 R.UPGRADE_SAME_ECU["name"], R.H04_HONEST["name"]]:
    f("", "", l, "exists-trace", EX, "verified", "verified: rule witness / non-vacuity on the fidelity rules (rounds 4-5)")
DEF_T = ["Sec_DirectorTargetsVehicleBinding", "Sec_DirectorEmptyTargetsVehicleBinding",
         "Sec_NoMixAndMatch_JointTargets", "Sec_FastForwardRecovery"]
AUX = ["Aux_TimeKeySecrecy", "Aux_RepoKeySecrecy", "Aux_DelegKeySecrecy", "Aux_EcuKeySecrecy"]
AUX_TXT = "verified: original reuse lemma; every all-traces proof of this configuration assumes it"
for h in AUX:
    f("", "", h, "all-traces", "", "verified", AUX_TXT)
for h in fid_helpers(DEF_T + SL.INV_NAMES):
    f("", "", h, "all-traces", AT, "verified", "verified: helper, re-proved on the fidelity model")
for t in DEF_T:
    f("", "", t, "all-traces", AT, "verified", "verified: a proof only together with every lemma it rests on (PROOF_STATUS.md)")
for t in SL.INV_NAMES:
    f("", "", t, "all-traces", AT, "verified",
      "verified: refactoring invariant %s, proved for the fidelity model's stores (round 4, finding C5)" % t[:2])
# FRESH_TIME_ATTESTATION
D = "FRESH_TIME_ATTESTATION"
for l in ("Exec_PartialUpdate_FreshTime", "Exec_FullUpdate_FreshTime"):
    f("FRESH", D, l, "exists-trace", EX, "verified",
      "verified: the token-bound time protocol is executable (original statement with 'at most two attestations')")
f("FRESH", D, "Exec_PartialUpdate_FreshTime_ClockTick", "exists-trace", EX, "verified",
  "verified: the token-bound time protocol with one clock tick before the install (round 4, finding C22)")
for h in AUX:
    f("FRESH", D, h, "all-traces", "", "verified", AUX_TXT)
for h in fid_helpers(["Sec_NoFreeze_WallClock"]):
    f("FRESH", D, h, "all-traces", AT, "verified", "verified: helper, proved in this configuration")
f("FRESH", D, "Sec_NoFreeze_WallClock", "all-traces", AT, "verified", "verified: F4 repaired; a proof only together with every lemma it rests on (PROOF_STATUS.md)")
# SEPARATE_SUPPLIER_COMPROMISE
D = "SEPARATE_SUPPLIER_COMPROMISE"
f("SUPPLIER", D, "Attack_DirectorPlusApplicableSupplier", "exists-trace", EX, "verified", "verified: finding F8")
T8 = "Sec_CompromiseResilience_TopLevelOrDisjointSupplier"
for h in AUX:
    f("SUPPLIER", D, h, "all-traces", "", "verified", AUX_TXT)
for h in fid_helpers([T8]):
    f("SUPPLIER", D, h, "all-traces", AT, "verified", "verified: helper, proved in this configuration")
f("SUPPLIER", D, T8, "all-traces", AT, "verified", "verified: F8 repaired; a proof only together with every lemma it rests on (PROOF_STATUS.md)")
# ablations
f("NONCE", "OMIT_MANIFEST_NONCE_CHECK", "Attack_ManifestReplay_NoNonceCheck", "exists-trace", EX, "verified",
  "verified: without the nonce check a manifest is accepted twice")
f("RC", "OMIT_RELEASE_COUNTER_CHECK", "Attack_SameMetadata_ImageRollback_NoReleaseCounter", "exists-trace", EX, "verified",
  "verified: without the release-counter check an older image of the same file name is installed")

if __name__ == "__main__":
    out = sys.argv[1]
    load_pretest(sys.argv[sys.argv.index("--pretest") + 1] if "--pretest" in sys.argv else None)
    # notes are computed at row creation; re-create rows after loading the pre-test table
    if PRE:
        rows.clear()
        src = open(os.path.abspath(__file__), encoding="utf-8").read()
        body = src[src.index("T1, T2, T3, T4, T5 ="):src.index('if __name__ == "__main__":')]
        exec(body, globals())
    rows.sort(key=lambda r: PHASE[r[0]])            # stable: the track order is kept inside a phase
    assert set(OPTIONAL) <= set(r[0] for r in rows), sorted(set(OPTIONAL) - set(r[0] for r in rows))
    opt_out = sys.argv[sys.argv.index("--optional") + 1] if "--optional" in sys.argv else None
    active = [r for r in rows if PHASE[r[0]] < 2]
    optional = [r for r in rows if PHASE[r[0]] == 2]
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# Run plan of the Uptane 2.1.0 campaign, round 5.  One run per line, executed top to bottom:\n")
        fh.write("#   run_id|track|kind|model|defines|lemma|quantifier|extra tamarin flags|expect|expected (free text)\n")
        fh.write("# Order: (1) hygiene, witnesses, attack traces, regressions, invariants and helper lemmas of all\n")
        fh.write("#        tracks; (2) the security theorems.  Optional runs: tools/campaign_plan_optional.psv\n")
        fh.write("#        (run_campaign_100gb_6h.sh --include-optional).\n")
        fh.write("# Generated by tools/gen/gen_plan.py from the lemma tables; do not edit by hand.\n")
        for r in active:
            fh.write("|".join(r) + "\n")
    if opt_out:
        with open(opt_out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# OPTIONAL runs of the Uptane 2.1.0 campaign, round 5 (same format as campaign_plan.psv).\n")
            fh.write("# Executed after the active plan only with run_campaign_100gb_6h.sh --include-optional.\n")
            fh.write("# Generated by tools/gen/gen_plan.py from the lemma tables; do not edit by hand.\n")
            for r in optional:
                fh.write("|".join(r) + "\n")
    by = {}
    for r in active:
        by[r[1]] = by.get(r[1], 0) + 1
    ph = [sum(1 for r in rows if PHASE[r[0]] == k) for k in (0, 1, 2)]
    print("%d active runs: %s; phases: %d decisive, %d theorems; %d optional runs"
          % (len(active), ", ".join("%s %d" % kv for kv in sorted(by.items())), ph[0], ph[1], ph[2]))
