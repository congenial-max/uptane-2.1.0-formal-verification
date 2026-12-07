"""Round-4 exists-trace lemmas: rule witnesses for the split and fidelity models, non-vacuity
witnesses (review finding C22) and guided versions of the two-cycle traces that had no verdict in
round 3 (a01/s10 Attack_Freeze_CachedImageSnapshot, w29 Exec_Witness_H16_ImageSnapshotReplaced).

Every lemma here is exists-trace.  Conjuncts only strengthen an existential claim: they never remove
behaviour from the model, they tell the search which run to build.  A guided lemma keeps EVERY
conjunct of the lemma it guides, verbatim, and adds pins; so a trace of the guided lemma is a trace
of the original one.  guided() checks this when the module is imported.
"""
import lemmas_aw as AW

C, only = AW.C, AW.only


def _items(l):
    return list(l["core"]) + [(c[1] if isinstance(c, tuple) else C[c]) for c in l["conj"]]


def find(table, name):
    for l in table:
        if l["name"] == name:
            return l
    raise KeyError(name)


def render(l, attrs='heuristic=O "oracle.py"'):
    out = ["/* %s */" % l["comment"], "lemma %s [%s]:" % (l["name"], attrs), "  exists-trace", '  "Ex %s.' % l["ex"]]
    for n, it in enumerate(_items(l)):
        out.append(("       " if n == 0 else "     & ") + it)
    out[-1] += '"'
    return "\n".join(out)


def guided(base, name, extra_ex, extra_core, extra_conj, note):
    g = dict(name=name, rule=base.get("rule", "-"), ex=base["ex"] + " " + extra_ex,
             core=list(base["core"]) + list(extra_core), conj=list(base["conj"]) + AW.keys(*extra_conj),
             comment=("GUIDED version of %s (round 4).  It keeps every conjunct of %s verbatim and adds the\n"
                      "   pins below, so a trace of this lemma is a trace of %s.  %s"
                      % (base["name"], base["name"], base["name"], note)),
             defines=base.get("defines"), guides=base["name"])
    orig = _items(base)
    new = _items(g)
    assert all(x in new for x in orig), name            # implication by inclusion of conjuncts
    assert set(base["ex"].split()) <= set(g["ex"].split()), name
    return g


# ------------------------------------------------------------------ pins shared by the guided traces
DIR_TWO = ["TargetsReleased('Director', vin, dtv1) @ #dt1", "TargetsReleased('Director', vin, dtv2) @ #dt2",
           "#ma1 < #dt1 & #dt1 < #ab1 & #ma2 < #dt2"]
IMG_FIRST = ["SnapshotReleased('Image', 'all_vehicles', snv, lst) @ #isi",
             "TimestampReleased('Image', 'all_vehicles', itsv, snv) @ #itsi",
             "#isi < #itsi & #itsi < #u1"]
IMG_TARGETS = ["TargetsReleased('Image', 'targets_file', itv) @ #iti", "#iti < #isi"]

FREEZE = find(AW.ATTACKS, "Attack_Freeze_CachedImageSnapshot")
FREEZE_G = guided(
    FREEZE, "Attack_Freeze_CachedImageSnapshot_Guided",
    "dtv1 dtv2 itv itsv t1 #dt1 #dt2 #iti #isi #itsi #at1 #at2 #a1",
    DIR_TWO + ["#dt2 < #cch"] + IMG_TARGETS + IMG_FIRST + [
        "TimeAttested(t1) @ #at1", "TimeAttested(t2) @ #at2", "AcceptTime(p, c1, t1) @ #a1",
        "#at1 < #a1 & #a1 < #u1 & #at1 < #k & #k < #at2 & #at2 < #a2"],
    ['imgTsOnce'],
    "The Image repository releases ONE Targets file, ONE Snapshot and ONE Timestamp\n"
    "   (long-lived), in this order, before cycle c1 uses the Snapshot; the Director releases one Targets file per\n"
    "   manifest; the time source attests t1 before and t2 after the single clock tick.  In round 3 the\n"
    "   unguided search backtracked over the producers of the repository state facts (DIAGNOSIS_AND_CHANGELOG.md).")

H16 = find(AW.LEMMAS, "Exec_Witness_H16_ImageSnapshotReplaced")
H16_G = guided(
    H16, "Exec_Witness_H16_ImageSnapshotReplaced_Guided",
    "dtv1 dtv2 itsv itsv2 #dt1 #dt2 #isi #itsi #isi2 #itsi2",
    DIR_TWO + ["#dt2 < #u2"] + IMG_FIRST + [
        "SnapshotReleased('Image', 'all_vehicles', snv2, lst2) @ #isi2",
        "TimestampReleased('Image', 'all_vehicles', itsv2, snv2) @ #itsi2",
        "#e1 < #isi2 & #isi2 < #itsi2 & #itsi2 < #u2"],
    ["(All qw ql #qi. SnapshotReleased('Image', 'all_vehicles', qw, ql) @ #qi ==> (#qi = #isi | #qi = #isi2))",
     "(All qw qs #qi. TimestampReleased('Image', 'all_vehicles', qw, qs) @ #qi ==> (#qi = #itsi | #qi = #itsi2))"],
    "The Image repository releases no Targets file (as in the original lemma), Snapshot and\n"
    "   Timestamp version 1 before cycle c1 and Snapshot and Timestamp version 2 between the two cycles; cycle c2 replaces\n"
    "   the cached Snapshot (rule H16).")

# ------------------------------------------------------------------ non-vacuity (finding C22)
ROLLBACK_SHAPE = dict(
    ex="vin p s f h1 h2 w1 w2 r1 r2 cp1 cp2 cs1 cs2 #sp1 #ma1 #ab #ep1 #ss1 #i1 #es1 #g0 #sp2 #ma2 #ss2 #i2",
    core=["ManifestSent(vin, p, cp1) @ #sp1", "ManifestAccepted(vin, p, s) @ #ma1",
          "Abort(p, cp1, 'time') @ #ab", "CycleEnd(p, cp1) @ #ep1",
          "CycleStart(s, cs1) @ #ss1", "Install(vin, s, 'partial', cs1, <f, h1, <w1, r1>>) @ #i1",
          "CycleEnd(s, cs1) @ #es1", "PrimaryStoredReport(p, s, cs1) @ #g0",
          "ManifestSent(vin, p, cp2) @ #sp2", "ManifestAccepted(vin, p, s) @ #ma2",
          "CycleStart(s, cs2) @ #ss2", "Install(vin, s, 'partial', cs2, <f, h2, <w2, r2>>) @ #i2",
          "#sp1 < #ma1 & #ma1 < #i1 & #sp1 < #ab & #ab < #ep1 & #ep1 < #g0",
          "#ss1 < #i1 & #i1 < #es1 & #es1 < #g0 & #g0 < #sp2 & #sp2 < #ma2 & #ma2 < #i2 & #es1 < #ss2 & #ss2 < #i2",
          "(r1 = r2 | r1 << r2)"])
AT_MOST_2_DIR_TARGETS = ("(All qn qw1 qw2 qw3 #qi #qj #qk. TargetsReleased('Director', qn, qw1) @ #qi"
                         " & TargetsReleased('Director', qn, qw2) @ #qj\n"
                         "          & TargetsReleased('Director', qn, qw3) @ #qk ==> (#qi = #qj | #qi = #qk | #qj = #qk))")
AT_MOST_2_IMAGES = ("(All qf qb1 qb2 qb3 qh1 qh2 qh3 qr1 qr2 qr3 qc1 qc2 qc3 #qi #qj #qk. ImageReleased(qf, qb1, qh1, qr1, qc1) @ #qi\n"
                    "          & ImageReleased(qf, qb2, qh2, qr2, qc2) @ #qj & ImageReleased(qf, qb3, qh3, qr3, qc3) @ #qk\n"
                    "          ==> (#qi = #qj | #qi = #qk | #qj = #qk))")
TWO_INSTALLS = dict(
    name="Exec_Witness_TwoInstallsSameEcu", rule="-", ex=ROLLBACK_SHAPE["ex"], core=ROLLBACK_SHAPE["core"],
    conj=AW.keys(only("CycleStart", ["qy", "qc"], ["sp1", "sp2", "ss1", "ss2"]), only("CycleEnd", ["qy", "qc"], ["ep1", "es1"]),
          only("Abort", ["qy", "qc", "qph"], ["ab"]), only("PrimaryStoredReport", ["qx", "qsx", "qn"], ["g0"]),
          only("ManifestAccepted", ["qv", "qp", "qs"], ["ma1", "ma2"]),
          only("Install", ["qv", "qy", "qm", "qc", "qr"], ["i1", "i2"]),
          AT_MOST_2_DIR_TARGETS, AT_MOST_2_IMAGES,
          'noCompRepo', 'noCompEcu', 'oneVehicle', 'noImgTargets', 'noImgSnapshot', 'noImgTimestamp', 'noNoNew',
          'noDelegTerm', 'rootV1', 'noRootTrust', 'oneAttest', 'noTick'),
    comment=("Non-vacuity of the rollback theorems (review finding C22), in the UNABLATED configuration and\n"
             "   with ZERO compromises: the same partial-verification Secondary installs twice, in two update\n"
             "   cycles, with release counters r1 <= r2.  The shape is that of the ablation trace\n"
             "   Attack_SameMetadata_ImageRollback_NoReleaseCounter (-D=OMIT_RELEASE_COUNTER_CHECK, r2 < r1),\n"
             "   so Sec_NoImageRollback, Sec_NoRollback and H4_RcOwn speak about runs that exist."))

# ------------------------------------------------------------------ rule witnesses for the split and fidelity models
SPLIT_WITNESSES = ["Exec_Witness_A1_ClockTick", "Exec_Witness_X0_RootRotationKeepTsSn",
                   "Exec_Witness_E2_DelegationsOnlyTargets", "Exec_Witness_Y1_DelegatedKeyCompromise",
                   "Exec_Witness_Y2_ImageRepoStorageLeak", "Exec_Witness_Y3_DirectorStorageLeak",
                   "Exec_Witness_Y4_EcuCompromise", "Exec_Witness_G0_PrimaryStoresReport",
                   "Exec_Witness_K10_SecondaryReport", "Exec_Witness_H03_DirRootUpdateKeepTsSn",
                   "Exec_Witness_H10_EmptyDirectorTargets", "Exec_Witness_H12_ImgRootUpdateKeepTsSn",
                   "Exec_Witness_H13_ImgRootUpdateRotateTsSn", "Exec_Witness_J07_DelegationMissNonTerminating",
                   "Exec_Witness_J08_DelegationMissTerminating", "Exec_Witness_J10_MultiRoleThr1FirstRole",
                   "Exec_Witness_J11_MultiRoleThr1SecondRole", "Exec_Witness_K05_FullSecondaryEncryptedInstall",
                   "Exec_Witness_H17_ImageSnapshotUnchanged", "Exec_Witness_H07_DirectorSnapshotUnchanged"]
# the fidelity model also runs the four original Exec_ lemmas it did not run in round 3 (they cover
# C2 E0 E5 E6 E7 F2 F3 H04 J06 J09 K01 K08 X1); these witnesses cover the rest
FIDELITY_WITNESSES = ["Exec_Witness_X0_RootRotationKeepTsSn", "Exec_Witness_E2_DelegationsOnlyTargets",
                      "Exec_Witness_Y1_DelegatedKeyCompromise", "Exec_Witness_Y2_ImageRepoStorageLeak",
                      "Exec_Witness_Y3_DirectorStorageLeak", "Exec_Witness_Y4_EcuCompromise",
                      "Exec_Witness_H03_DirRootUpdateKeepTsSn", "Exec_Witness_H10_EmptyDirectorTargets",
                      "Exec_Witness_H12_ImgRootUpdateKeepTsSn", "Exec_Witness_H13_ImgRootUpdateRotateTsSn",
                      "Exec_Witness_J07_DelegationMissNonTerminating", "Exec_Witness_J08_DelegationMissTerminating",
                      "Exec_Witness_J10_MultiRoleThr1FirstRole", "Exec_Witness_J11_MultiRoleThr1SecondRole",
                      "Exec_Witness_K05_FullSecondaryEncryptedInstall", "Exec_Witness_H17_ImageSnapshotUnchanged",
                      "Exec_Witness_H07_DirectorSnapshotUnchanged"]
FIDELITY_EXTRA_ORIGINAL_EXEC = ["Exec_Delegation", "Exec_MultiRoleDelegation", "Exec_Encrypted",
                                "Exec_FastForwardRecovery"]


def witness_block(names, title, extra):
    bar = "=" * 93
    out = ["/* " + bar, " *  %s" % title,
           " *  Statements copied verbatim from tools/gen/lemmas_aw.py (they mention only actions of the original",
           " *  rules), so a verified lemma shows the rule in a trace of THIS model.  Placed before every [reuse]",
           " *  lemma: no helper is visible to them.",
           " * " + bar + " */", ""]
    for n in names:
        out.append(render(find(AW.LEMMAS, n)))
        out.append("")
    for l in extra:
        out.append(render(l))
        out.append("")
    return "\n".join(out) + "\n"


def fresh_tick(exec_body):
    """C22(b): the statement of Exec_PartialUpdate_FreshTime with 'no clock tick' replaced by 'one clock tick,
    before the Secondary installs' (the original body is passed in, checked here)."""
    no_tick = "     & not (Ex t #i. ClockTick(t) @ #i)\n"
    assert exec_body.count(no_tick) == 1
    one_tick = ("     & (Ex tk #k. ClockTick(tk) @ #k & #k < #is)\n"
                "     & (All t1 t2 #i #j. ClockTick(t1) @ #i & ClockTick(t2) @ #j ==> #i = #j)\n")
    return exec_body.replace(no_tick, one_tick)


# oracle strategy of the round-4 exists-trace lemmas: none beyond the quantifier (the exists-trace ranking of
# round 3 applies)

# ------------------------------------------------------------------ Round 5 non-vacuity & negative controls
# R4-m2: genuine strict upgrade on one ECU (r1 << r2, distinct image hashes, zero compromise, unablated)
# Uses the exact shape of TWO_INSTALLS with r1 << r2 & not (h1 = h2) and explicit nat counters %1+%1 < %1+%1+%1.
UPGRADE_SAME_ECU = dict(
    name="Exec_Witness_UpgradeSameEcu", rule="-",
    ex=ROLLBACK_SHAPE["ex"],
    core=list(ROLLBACK_SHAPE["core"][:-1]) + ["r1 << r2 & not (h1 = h2)"],
    conj=list(TWO_INSTALLS["conj"]),
    comment=("Non-vacuity of the STRICT branch of the rollback theorems (round 5, review finding R4-m2), in the\n"
             "   UNABLATED configuration and with ZERO compromises: the same partial-verification Secondary installs\n"
             "   two distinct images (not (h1 = h2)) with strictly increasing release counters r1 << r2."))

# R4-m2: compromise-free witness for H04_ECU_DirRoot_Update_TsSnRotated
H04_HONEST = dict(
    name="Exec_Witness_H04_DirRootUpdateRotateTsSn_Honest", rule="H04",
    ex="x a b c2 d #i",
    core=["TsSnRotation(x, 'Director', a, b, c2, d) @ #i"],
    conj=AW.keys(
        "(All qx qr qv qk #qi. TrustMetadata(qx, qr, 'Root', qv, qk) @ #qi ==> #qi = #i)",
        "(All qr qv qrp #qi. RootReleased(qr, qv, qrp) @ #qi ==> (qv = %1 | (qr = 'Director' & qv = %1 %+ %1)))",
        'rootOncePerVer', 'noCompRepo', 'noCompEcu', 'oneVehicle', 'oneCycle', 'oneAttest', 'noTick',
        'noStoredReport', 'noAbort', 'noNoNew', 'noCycleEnd', 'noInstall', 'noAnyTargets',
        'noAnySnapshot', 'noAnyTimestamp', 'noImages'),
    comment=("Compromise-free witness for H04_ECU_DirRoot_Update_TsSnRotated (round 5, review finding R4-m2):\n"
             "   an ECU accepts an honest Director Root rotation that rotates Timestamp and Snapshot keys, with\n"
             "   ZERO compromises (previously H04 appeared only in the compromised Exec_FastForwardRecovery trace)."))

# R4-m2: tightness witness for Sec_FastForwardRecovery Root-compromise exemption (split model)
# Cycle 1: p sends manifest -> Director releases Timestamp signed by tsO; Y0 leaks the initial Director Root v1 key
# (no X1 rotation occurs); using the leaked Root key, p runs forged H04 (v1->v2, TsSnRotation tsO->tsN) and forged
# H04 (v2->v3, reinstating tsO), then H02->H05 trusting the Timestamp signed by tsO.
FFR_EXEMPTION = dict(
    name="Exec_Witness_FastForwardRecovery_RootCompromise", rule="-",
    ex="vin p s c tsO tsN snO snN rk pkR3 v1 v2 #pv #sp #ma #d #rot #ck #rot2 #t",
    core=["VehicleProvisioned(vin, p, s, 'full') @ #pv",
          "ManifestSent(vin, p, c) @ #sp",
          "ManifestAccepted(vin, p, s) @ #ma",
          "TargetsReleased('Director', vin, v1) @ #d",
          "TsSnRotation(p, 'Director', tsO, tsN, snO, snN) @ #rot",
          "TrustMetadata(p, 'Director', 'Root', %1 %+ %1, rk) @ #rot",
          "not (tsO = tsN)",
          "CompromiseKey('Director', 'Root', rk) @ #ck",
          "TsSnRotation(p, 'Director', tsN, tsO, snN, snO) @ #rot2",
          "TrustMetadata(p, 'Director', 'Root', %1 %+ %1 %+ %1, pkR3) @ #rot2",
          "TrustMetadata(p, 'Director', 'Timestamp', v2, tsO) @ #t",
          "#sp < #ma & #ma < #d & #d < #rot & #rot < #rot2 & #ck < #rot2 & #rot2 < #t"],
    conj=AW.keys(
        "(All qr qro qk #qi. CompromiseKey(qr, qro, qk) @ #qi ==> #qi = #ck)",
        'noStorageLeak', 'noCompEcu', 'oneVehicle',
        only("CycleStart", ["qy", "qc"], ["sp"]),
        only("ManifestAccepted", ["qv", "qp", "qs"], ["ma"]),
        "(All qx qr qv qk #qi. TrustMetadata(qx, qr, 'Root', qv, qk) @ #qi ==> (#qi = #rot | #qi = #rot2))",
        "(All qr qv qrp #qi. RootReleased(qr, qv, qrp) @ #qi ==> (qv = %1 | (qr = 'Director' & qv = %1 %+ %1)))",
        'rootOncePerVer', 'targetsOnce', 'snapshotOnce', 'timestampOnce',
        'oneAttest', 'noTick', 'noStoredReport', 'noAbort', 'noNoNew', 'noCycleEnd',
        'noInstall', 'noImages', 'noImgTargets', 'noImgSnapshot', 'noImgTimestamp'),
    comment=("Tightness witness for Sec_FastForwardRecovery (round 5, review finding R4-m2): with ONLY a Director\n"
             "   Root key compromise, an ECU that rotated away from Timestamp key tsO can subsequently be made to\n"
             "   trust a Timestamp signed by the old key tsO (showing the Root-compromise exemption is reachable)."))

# R4-M1: negative control on split_ecu with COINCIDING version numbers (%1+%1) across two vehicles
CROSS_VEH_SAME_VER = dict(
    name="Attack_CrossVehicle_EmptyDirectorTargets_SameVersion", rule="-",
    ex="vinA pA sA vinB pB sB cA v tpA tpB pkT #pa #pb #dA #dB #nn",
    core=["VehicleProvisioned(vinA, pA, sA, 'full') @ #pa",
          "VehicleProvisioned(vinB, pB, sB, 'full') @ #pb",
          "not (vinA = vinB)",
          "TargetsReleased('Director', vinA, v) @ #dA",
          "Obs_DirTargetsReleased(vinA, v, tpA) @ #dA",
          "TargetsReleased('Director', vinB, v) @ #dB",
          "Obs_DirTargetsReleased(vinB, v, tpB) @ #dB",
          "not (tpA = tpB)",
          "NoNewUpdates(pA, cA, 'Director_Targets_empty') @ #nn",
          "TrustMetadata(pA, 'Director', 'Targets', v, pkT) @ #nn",
          "Obs_DirEmptyTargetsAccepted(pA, cA, tpB) @ #nn",
          "#dA < #dB & #dB < #nn"],
    conj=AW.keys(
        "(All qv qp qs qm #qi. VehicleProvisioned(qv, qp, qs, qm) @ #qi ==> (#qi = #pa | #qi = #pb))",
        "(All qy qc #qi. CycleStart(qy, qc) @ #qi ==> (qy = pA | qy = pB))",
        'oneCycle',
        "(All qn qw #qi. TargetsReleased('Director', qn, qw) @ #qi ==> (#qi = #dA | #qi = #dB))",
        "(All qn qw ql #qi. SnapshotReleased('Director', qn, qw, ql) @ #qi ==> (#qi = #dA | #qi = #dB))",
        "(All qn qw qs #qi. TimestampReleased('Director', qn, qw, qs) @ #qi ==> (#qi = #dA | #qi = #dB))",
        "(All qy qc qwhy #qi. NoNewUpdates(qy, qc, qwhy) @ #qi ==> #qi = #nn)",
        'rootV1', 'noRootTrust', 'oneAttest', 'noTick', 'noStoredReport', 'noAbort', 'noCycleEnd',
        'noInstall', 'noImages', 'noImgTargets', 'noImgSnapshot', 'noImgTimestamp', 'noCompRepo', 'noCompEcu'),
    comment=("Negative control for payload-level F7 binding (round 5, review finding R4-M1) on the UNHARDENED\n"
             "   split-ECU rules with ZERO compromises: both vinA and vinB receive Director Targets with the SAME\n"
             "   version number v (tpA != tpB), yet vinA's Primary pA accepts vinB's empty Targets file tpB.\n"
             "   The old version-only F7 lemma could not detect this replay; the restated payload-level F7 lemma does."))
ORACLE = {}
