"""Witness and attack lemmas for uptane_2_1_0_attacks_and_witnesses.spthy (rules untouched).

Every lemma is exists-trace.  A lemma is a core (the event that must occur) plus canonical-run
conjuncts.  Conjuncts only strengthen the existential claim: they never remove behaviour from the
model, they tell the search which run to build.
"""

C = {
 'noCompRepo':     "not (Ex qr #qk. CompromiseRepo(qr) @ #qk)",
 'noCompEcu':      "not (Ex qv qe qr #qk. CompromiseECU(qv, qe, qr) @ #qk)",
 'oneVehicle':     "(All qv1 qp1 qs1 qm1 qv2 qp2 qs2 qm2 #qi #qj. VehicleProvisioned(qv1, qp1, qs1, qm1) @ #qi\n          & VehicleProvisioned(qv2, qp2, qs2, qm2) @ #qj ==> #qi = #qj)",
 'oneCycle':       "(All qx qc1 qc2 #qi #qj. CycleStart(qx, qc1) @ #qi & CycleStart(qx, qc2) @ #qj ==> #qi = #qj)",
 'endAfterStart':  "(All qx qc1 qc2 #qi #qj. CycleEnd(qx, qc1) @ #qi & CycleStart(qx, qc2) @ #qj ==> #qj < #qi)",
 'resolveOnce':    "(All qx qcy qtg qr1 qr2 qo1 qo2 #qi #qj. ImageMetadataResolved(qx, qcy, qtg, qr1, qo1) @ #qi\n          & ImageMetadataResolved(qx, qcy, qtg, qr2, qo2) @ #qj ==> #qi = #qj)",
 'delegOnce':      "(All qx qcy qtg qr1 qr2 qk1 qk2 #qi #qj. ResolvedViaDelegation(qx, qcy, qtg, qr1, qk1) @ #qi\n          & ResolvedViaDelegation(qx, qcy, qtg, qr2, qk2) @ #qj ==> #qi = #qj)",
 'targetsOnce':    "(All qr qn qv1 qv2 #qi #qj. TargetsReleased(qr, qn, qv1) @ #qi & TargetsReleased(qr, qn, qv2) @ #qj\n          ==> #qi = #qj)",
 'snapshotOnce':   "(All qr qn qv1 qv2 ql1 ql2 #qi #qj. SnapshotReleased(qr, qn, qv1, ql1) @ #qi\n          & SnapshotReleased(qr, qn, qv2, ql2) @ #qj ==> #qi = #qj)",
 'timestampOnce':  "(All qr qn qv1 qv2 qs1 qs2 #qi #qj. TimestampReleased(qr, qn, qv1, qs1) @ #qi\n          & TimestampReleased(qr, qn, qv2, qs2) @ #qj ==> #qi = #qj)",
 'imageOnce':      "(All qf qb1 qb2 qh1 qh2 qr1 qr2 qc1 qc2 #qi #qj. ImageReleased(qf, qb1, qh1, qr1, qc1) @ #qi\n          & ImageReleased(qf, qb2, qh2, qr2, qc2) @ #qj ==> #qi = #qj)",
 'rootV1':         "(All qr qv qrp #qi. RootReleased(qr, qv, qrp) @ #qi ==> qv = %1)",
 'rootOncePerVer': "(All qr qv qrp1 qrp2 #qi #qj. RootReleased(qr, qv, qrp1) @ #qi & RootReleased(qr, qv, qrp2) @ #qj\n          ==> #qi = #qj)",
 'imgOrderTS':     "(All qro qw1 qw2 qls #qi #qj. TargetsReleased('Image', qro, qw1) @ #qi\n          & SnapshotReleased('Image', 'all_vehicles', qw2, qls) @ #qj ==> #qi < #qj)",
 'imgOrderST':     "(All qw1 qw2 qls qsn #qi #qj. SnapshotReleased('Image', 'all_vehicles', qw1, qls) @ #qi\n          & TimestampReleased('Image', 'all_vehicles', qw2, qsn) @ #qj ==> #qi < #qj)",
 'noRootTrust':    "not (Ex qx qr qv qk #qi. TrustMetadata(qx, qr, 'Root', qv, qk) @ #qi)",
 'oneAttest':      "(All qt1 qt2 #qi #qj. TimeAttested(qt1) @ #qi & TimeAttested(qt2) @ #qj ==> #qi = #qj)",
 'noAttest':       "not (Ex qt #qi. TimeAttested(qt) @ #qi)",
 'noTick':         "not (Ex qt #qi. ClockTick(qt) @ #qi)",
 'noStoredReport': "not (Ex qx qsx qn #qi. PrimaryStoredReport(qx, qsx, qn) @ #qi)",
 'noAbort':        "not (Ex qx qc qph #qi. Abort(qx, qc, qph) @ #qi)",
 'noNoNew':        "not (Ex qx qc qwhy #qi. NoNewUpdates(qx, qc, qwhy) @ #qi)",
 'noCycleStart':   "not (Ex qy qc #qi. CycleStart(qy, qc) @ #qi)",
 'noCycleEnd':     "not (Ex qy qc #qi. CycleEnd(qy, qc) @ #qi)",
 'noInstall':      "not (Ex qv qy qm qc qr #qi. Install(qv, qy, qm, qc, qr) @ #qi)",
 'noDelegTerm':    "not (Ex qy qc qt qr #qi. DelegationTerminated(qy, qc, qt, qr) @ #qi)",
 'noDelegResolve': "not (Ex qx qc qtg qrec qkind #qi. ResolvedViaDelegation(qx, qc, qtg, qrec, qkind) @ #qi)",
 'noDelegConflict':"not (Ex qf qw qp qh #qi #qj. DelegationApplies(qf, qw, qp, qh) @ #qi\n          & DelegationNotApplies(qf, qw, qp, qh) @ #qj)",
 'noTsSnRotation': "not (Ex qx qr qa qb qc qd #qi. TsSnRotation(qx, qr, qa, qb, qc, qd) @ #qi)",
 'noAnyTargets':   "not (Ex qr qn qw #qi. TargetsReleased(qr, qn, qw) @ #qi)",
 'noAnySnapshot':  "not (Ex qr qn qw ql #qi. SnapshotReleased(qr, qn, qw, ql) @ #qi)",
 'noAnyTimestamp': "not (Ex qr qn qw qs #qi. TimestampReleased(qr, qn, qw, qs) @ #qi)",
 'noImgTargets':   "not (Ex qn qw #qi. TargetsReleased('Image', qn, qw) @ #qi)",
 'noImgSnapshot':  "not (Ex qn qw ql #qi. SnapshotReleased('Image', qn, qw, ql) @ #qi)",
 'noImgTimestamp': "not (Ex qn qw qs #qi. TimestampReleased('Image', qn, qw, qs) @ #qi)",
 'noImages':       "not (Ex qf qb qh qr qcf #qi. ImageReleased(qf, qb, qh, qr, qcf) @ #qi)",
 'noStorageLeak':  "not (Ex qr qb #qi. RepositoryStorageLeak(qr, qb) @ #qi)",
 'imgSnapOnce':    "(All qw1 qw2 ql1 ql2 #qi #qj. SnapshotReleased('Image', 'all_vehicles', qw1, ql1) @ #qi\n          & SnapshotReleased('Image', 'all_vehicles', qw2, ql2) @ #qj ==> #qi = #qj)",
 'imgTsOnce':      "(All qw1 qw2 qs1 qs2 #qi #qj. TimestampReleased('Image', 'all_vehicles', qw1, qs1) @ #qi\n          & TimestampReleased('Image', 'all_vehicles', qw2, qs2) @ #qj ==> #qi = #qj)",
 'imgTargetsOnce': "(All qn qw1 qw2 #qi #qj. TargetsReleased('Image', qn, qw1) @ #qi & TargetsReleased('Image', qn, qw2) @ #qj\n          ==> #qi = #qj)",
}

# the canonical block of the original Exec_FullUpdate lemma, in its order
FULL = ['noCompRepo', 'noCompEcu', 'oneVehicle', 'oneCycle', 'endAfterStart', 'resolveOnce', 'delegOnce',
        'targetsOnce', 'snapshotOnce', 'timestampOnce', 'imageOnce', 'rootV1', 'imgOrderTS', 'imgOrderST',
        'noRootTrust', 'oneAttest', 'noTick', 'noStoredReport', 'noAbort', 'noNoNew']


def only(action, args, points):
    """(All args #qi. action(args) @ #qi ==> (#qi = #p1 | #qi = #p2 ...))"""
    rhs = " | ".join("#qi = #%s" % p for p in points)
    if len(points) > 1:
        rhs = "(" + rhs + ")"
    return "(All %s #qi. %s(%s) @ #qi ==> %s)" % (" ".join(args), action, ", ".join(args), rhs)


LEMMAS = []


def lemma(name, rule, ex, core, conj, comment, defines=None):
    LEMMAS.append(dict(name=name, rule=rule, ex=ex, core=core, conj=conj, comment=comment, defines=defines))


def keys(*ks, minus=()):
    out = []
    for k in ks:
        if isinstance(k, list):
            out += [x for x in k if x not in minus]
        elif k in C:
            if k not in minus:
                out.append(k)
        else:
            out.append(('raw', k))
    return out


# ------------------------------------------------------------------ shallow witnesses
lemma("Exec_Witness_A1_ClockTick", "A1",
      "t #i", ["ClockTick(t) @ #i"],
      keys(only("ClockTick", ["qt"], ["i"]), 'noAttest'),
      "A1_TimeSource_Tick: the clock advances once.")

lemma("Exec_Witness_X0_RootRotationKeepTsSn", "X0",
      "r v rp k #i", ["RootReleased(r, v, rp) @ #i", "RepoKeyCreated(r, 'Targets', k) @ #i", "not (v = %1)"],
      keys("(All qr qv qrp #qi. RootReleased(qr, qv, qrp) @ #qi ==> (qv = %1 | #qi = #i))", 'noCompRepo'),
      "X0_Repo_RotateRoot_KeepTsSn: a Root release above version 1 that creates a new Targets key\n   (X1 creates Snapshot and Timestamp keys instead, B0 and B1 release version 1).")

lemma("Exec_Witness_E2_DelegationsOnlyTargets", "E2",
      "v #i", ["TargetsReleased('Image', 'targets_file', v) @ #i"],
      keys("not (Ex qro qe qrec #qi. AuthorizeImage('Image', qro, qe, qrec) @ #qi)", 'targetsOnce', 'rootV1', 'noCompRepo'),
      "E2_ImageRepo_SignTopTargets_DelegationsOnly: a top-level Image Targets release in a run\n   where no Image role ever authorises an image (E0 and E1 authorise one).")

lemma("Exec_Witness_Y1_DelegatedKeyCompromise", "Y1",
      "r k #c #i", ["DelegKeyCreated(r, k) @ #c", "CompromiseKey('Image', r, pk(k)) @ #i"],
      keys(only("CompromiseKey", ["qr", "qro", "qk"], ["i"]), 'noCompEcu', 'noStorageLeak', 'rootV1'),
      "Y1_Compromise_DelegatedKey: the leaked key is a delegated (supplier) key.")

lemma("Exec_Witness_Y2_ImageRepoStorageLeak", "Y2",
      "b #i", ["RepositoryStorageLeak('Image', b) @ #i"],
      keys(only("CompromiseRepo", ["qr"], ["i"]), 'imageOnce', 'noCompEcu', 'rootV1'),
      "Y2_Compromise_ImageRepoStorage: a confidential image leaks from the Image repository.")

lemma("Exec_Witness_Y3_DirectorStorageLeak", "Y3",
      "b #i", ["RepositoryStorageLeak('Director', b) @ #i"],
      keys(only("CompromiseRepo", ["qr"], ["i"]), 'imageOnce', 'noCompEcu', 'rootV1'),
      "Y3_Compromise_DirectorStorage: a confidential image leaks from the Director repository.")

lemma("Exec_Witness_Y4_EcuCompromise", "Y4",
      "v x r #i", ["CompromiseECU(v, x, r) @ #i"],
      keys(only("CompromiseECU", ["qv", "qx", "qr"], ["i"]), 'noCompRepo', 'oneVehicle', 'rootV1', 'noCycleStart', 'noStoredReport'),
      "Y4_Compromise_ECU: one ECU's keys leak.")

lemma("Exec_Witness_G0_PrimaryStoresReport", "G0",
      "x sx n #i", ["PrimaryStoredReport(x, sx, n) @ #i"],
      keys(only("PrimaryStoredReport", ["qx", "qsx", "qn"], ["i"]), 'noCompRepo', 'noCompEcu', 'oneVehicle', 'rootV1', 'noCycleStart'),
      "G0_Primary_ReceiveVersionReport: the idle Primary stores the Secondary's provisioned report.")

lemma("Exec_Witness_K10_SecondaryReport", "K10",
      "v p s m c #pv #st #ab #e",
      ["VehicleProvisioned(v, p, s, m) @ #pv", "CycleStart(s, c) @ #st", "Abort(s, c, 'time') @ #ab",
       "CycleEnd(s, c) @ #e", "#st < #ab & #ab < #e"],
      keys(only("CycleStart", ["qy", "qc"], ["st"]), only("Abort", ["qy", "qc", "qph"], ["ab"]),
           'noCompRepo', 'noCompEcu', 'oneVehicle', 'rootV1', 'noNoNew', 'noInstall', 'noDelegTerm',
           'noStoredReport', 'noTick', 'noAttest'),
      "K10_Secondary_SendVersionReport: a Secondary starts a cycle, aborts it and reports.\n   s is the Secondary of the provisioned vehicle, so the cycle end cannot be the Primary's K09.")

lemma("Exec_Witness_H03_DirRootUpdateKeepTsSn", "H03",
      "x v k #i", ["TrustMetadata(x, 'Director', 'Root', v, k) @ #i"],
      keys('noTsSnRotation', "(All qx qr qv qk #qi. TrustMetadata(qx, qr, 'Root', qv, qk) @ #qi ==> #qi = #i)",
           "(All qr qv qrp #qi. RootReleased(qr, qv, qrp) @ #qi ==> (qv = %1 | (qr = 'Director' & qv = %1 %+ %1)))",
           'rootOncePerVer', 'noCompRepo', 'noCompEcu', 'oneVehicle', 'oneCycle', 'oneAttest', 'noTick',
           'noStoredReport', 'noAbort', 'noNoNew', 'noCycleEnd', 'noInstall', 'noAnyTargets', 'noAnySnapshot',
           'noAnyTimestamp', 'noImages'),
      "H03_ECU_DirRoot_Update_TsSnKept: an ECU accepts Director Root version 2, which keeps the\n   Timestamp and Snapshot keys (no TsSnRotation anywhere in the run).")

# ------------------------------------------------------------------ one-cycle witnesses
lemma("Exec_Witness_H10_EmptyDirectorTargets", "H10",
      "vin p s x c #m #nn",
      ["ManifestAccepted(vin, p, s) @ #m", "NoNewUpdates(x, c, 'Director_Targets_empty') @ #nn", "#m < #nn"],
      keys(FULL, only("NoNewUpdates", ["qx", "qc", "qwhy"], ["nn"]), 'noCycleEnd', 'noInstall', 'noImages',
           'noImgTargets', 'noImgSnapshot', 'noImgTimestamp', 'noDelegTerm', minus=('noNoNew',)),
      "H10_ECU_DirTargets_NoImages: the Director answers a manifest with empty Targets and an\n   ECU ends its cycle on it.")

lemma("Exec_Witness_H12_ImgRootUpdateKeepTsSn", "H12",
      "x v k #i", ["TrustMetadata(x, 'Image', 'Root', v, k) @ #i"],
      keys('noTsSnRotation', "(All qx qr qv qk #qi. TrustMetadata(qx, qr, 'Root', qv, qk) @ #qi ==> #qi = #i)",
           "(All qr qv qrp #qi. RootReleased(qr, qv, qrp) @ #qi ==> (qv = %1 | (qr = 'Image' & qv = %1 %+ %1)))",
           'rootOncePerVer', 'noCompRepo', 'noCompEcu', 'oneVehicle', 'oneCycle', 'targetsOnce', 'snapshotOnce',
           'timestampOnce', 'imageOnce', 'oneAttest', 'noTick', 'noStoredReport', 'noAbort', 'noNoNew',
           'noCycleEnd', 'noInstall', 'noImgTargets', 'noImgSnapshot', 'noImgTimestamp'),
      "H12_ECU_ImgRoot_Update_TsSnKept: after checking Director Targets that list images, an ECU\n   accepts Image Root version 2, which keeps the Timestamp and Snapshot keys.")

lemma("Exec_Witness_H13_ImgRootUpdateRotateTsSn", "H13",
      "x a b c2 d #i", ["TsSnRotation(x, 'Image', a, b, c2, d) @ #i"],
      keys("(All qx qr qv qk #qi. TrustMetadata(qx, qr, 'Root', qv, qk) @ #qi ==> #qi = #i)",
           "(All qr qv qrp #qi. RootReleased(qr, qv, qrp) @ #qi ==> (qv = %1 | (qr = 'Image' & qv = %1 %+ %1)))",
           'rootOncePerVer', 'noCompRepo', 'noCompEcu', 'oneVehicle', 'oneCycle', 'targetsOnce', 'snapshotOnce',
           'timestampOnce', 'imageOnce', 'oneAttest', 'noTick', 'noStoredReport', 'noAbort', 'noNoNew',
           'noCycleEnd', 'noInstall', 'noImgTargets', 'noImgSnapshot', 'noImgTimestamp'),
      "H13_ECU_ImgRoot_Update_TsSnRotated: as H12, with an Image Root that rotates the Timestamp\n   and Snapshot keys.")

J_BASE = keys(FULL, 'noCycleEnd', 'noInstall', 'noDelegConflict')

lemma("Exec_Witness_J07_DelegationMissNonTerminating", "J07",
      "vin p c v k #m #t",
      ["ManifestSent(vin, p, c) @ #m", "TrustMetadata(p, 'Image', 'Delegated_A', v, k) @ #t", "#m < #t"],
      keys('noDelegResolve', 'noDelegTerm') + J_BASE,
      "J07_Res_DelA_MissNonTerminating: role A's Targets file is trusted, does not list the\n   searched image, and the delegation is not terminating (no resolution, no termination).")

lemma("Exec_Witness_J08_DelegationMissTerminating", "J08",
      "vin p c tg r #m #t",
      ["ManifestSent(vin, p, c) @ #m", "DelegationTerminated(p, c, tg, r) @ #t", "#m < #t"],
      keys('noDelegResolve') + J_BASE,
      "J08_Res_DelA_MissTerminating: a terminating delegation to role A ends the search.")

lemma("Exec_Witness_J10_MultiRoleThr1FirstRole", "J10",
      "vin p c tg rec #m #r",
      ["ManifestSent(vin, p, c) @ #m", "ResolvedViaDelegation(p, c, tg, rec, 'multi_role_thr1') @ #r", "#m < #r"],
      keys("not (Ex qx qv qk #qi. TrustMetadata(qx, 'Image', 'Delegated_B2', qv, qk) @ #qi)",
           "not (Ex qx qv qk #qi. TrustMetadata(qx, 'Image', 'Delegated_A', qv, qk) @ #qi)", 'noDelegTerm') + J_BASE,
      "J10_Res_DelB_Thr1_FirstRole: threshold-1 multi-role delegation resolved by role B1 alone.")

lemma("Exec_Witness_J11_MultiRoleThr1SecondRole", "J11",
      "vin p c tg rec v k #m #r",
      ["ManifestSent(vin, p, c) @ #m", "ResolvedViaDelegation(p, c, tg, rec, 'multi_role_thr1') @ #r",
       "TrustMetadata(p, 'Image', 'Delegated_B2', v, k) @ #r", "#m < #r"],
      keys("not (Ex qx qv qk #qi. TrustMetadata(qx, 'Image', 'Delegated_A', qv, qk) @ #qi)", 'noDelegTerm') + J_BASE,
      "J11_Res_DelB_Thr1_SecondRole: role B1's file misses the image and role B2's file lists it.")

lemma("Exec_Witness_K05_FullSecondaryEncryptedInstall", "K05",
      "vin s c rec b #e #i",
      ["DirectorEncryptedFor(vin, s, b) @ #e", "Install(vin, s, 'full', c, rec) @ #i",
       "InstalledFromEncrypted(s, c, b) @ #i", "#e < #i"],
      keys(FULL, 'noCycleEnd', only("Install", ["qv", "qy", "qm", "qc", "qr"], ["i"])),
      "K05_FullSecondary_Install_Encrypted: a full-verification Secondary decrypts and installs\n   an image the Director encrypted for it.")

# ------------------------------------------------------------------ two-cycle witnesses
TWO_CYCLE_EX = "vin p s c1 c2 cs snv lst #s1 #ma1 #u1 #ab1 #e1 #ss #abS #eS #g0 #s2 #ma2"
TWO_CYCLE_CORE = [
    "ManifestSent(vin, p, c1) @ #s1", "ManifestAccepted(vin, p, s) @ #ma1",
    "UsedSnapshot(p, c1, 'Image', 'all_vehicles', snv, lst) @ #u1",
    "Abort(p, c1, 'iTg') @ #ab1", "CycleEnd(p, c1) @ #e1",
    "CycleStart(s, cs) @ #ss", "Abort(s, cs, 'time') @ #abS", "CycleEnd(s, cs) @ #eS",
    "PrimaryStoredReport(p, s, cs) @ #g0",
    "ManifestSent(vin, p, c2) @ #s2", "ManifestAccepted(vin, p, s) @ #ma2",
    "#s1 < #ma1 & #ma1 < #u1 & #u1 < #ab1 & #ab1 < #e1 & #e1 < #g0",
    "#ss < #abS & #abS < #eS & #eS < #g0 & #g0 < #s2 & #s2 < #ma2",
]
TWO_CYCLE_SHAPE = [
    only("CycleStart", ["qy", "qc"], ["s1", "s2", "ss"]),
    only("CycleEnd", ["qy", "qc"], ["e1", "eS"]),
    only("Abort", ["qy", "qc", "qph"], ["ab1", "abS"]),
    only("PrimaryStoredReport", ["qx", "qsx", "qn"], ["g0"]),
    only("ManifestAccepted", ["qv", "qp", "qs"], ["ma1", "ma2"]),
    "(All qn qw1 qw2 qw3 #qi #qj #qk. TargetsReleased('Director', qn, qw1) @ #qi & TargetsReleased('Director', qn, qw2) @ #qj\n          & TargetsReleased('Director', qn, qw3) @ #qk ==> (#qi = #qj | #qi = #qk | #qj = #qk))",
]

lemma("Exec_Witness_H17_ImageSnapshotUnchanged", "H17",
      TWO_CYCLE_EX + " #cch",
      TWO_CYCLE_CORE + ["ImageSnapshotCached(p, c2, snv) @ #cch", "#ma2 < #cch"],
      keys(*TWO_CYCLE_SHAPE, 'imgSnapOnce', 'imgTsOnce', 'noImgTargets', 'imageOnce', 'noInstall', 'noNoNew',
           'noDelegTerm', 'rootV1', 'noRootTrust', 'oneAttest', 'noTick', 'noCompRepo', 'noCompEcu', 'oneVehicle'),
      "H17_ECU_ImgSnapshot_Unchanged: the Primary caches the Image Snapshot in cycle c1 (aborted\n   after the Snapshot check), and in cycle c2 the Image Timestamp still lists that Snapshot,\n   so the cached copy is used.  Cycle c2 needs fresh Director metadata, hence a second\n   manifest with a fresh Secondary report (Secondary cycle cs, stored by G0).")

lemma("Exec_Witness_H16_ImageSnapshotReplaced", "H16",
      TWO_CYCLE_EX + " snv2 lst2 #u2",
      TWO_CYCLE_CORE + ["UsedSnapshot(p, c2, 'Image', 'all_vehicles', snv2, lst2) @ #u2", "#ma2 < #u2"],
      keys(*TWO_CYCLE_SHAPE,
           "not (Ex qx qc qv #qi. ImageSnapshotCached(qx, qc, qv) @ #qi)",
           "(All qw1 qw2 qw3 ql1 ql2 ql3 #qi #qj #qk. SnapshotReleased('Image', 'all_vehicles', qw1, ql1) @ #qi\n          & SnapshotReleased('Image', 'all_vehicles', qw2, ql2) @ #qj & SnapshotReleased('Image', 'all_vehicles', qw3, ql3) @ #qk\n          ==> (#qi = #qj | #qi = #qk | #qj = #qk))",
           "(All qw1 qw2 qw3 qs1 qs2 qs3 #qi #qj #qk. TimestampReleased('Image', 'all_vehicles', qw1, qs1) @ #qi\n          & TimestampReleased('Image', 'all_vehicles', qw2, qs2) @ #qj & TimestampReleased('Image', 'all_vehicles', qw3, qs3) @ #qk\n          ==> (#qi = #qj | #qi = #qk | #qj = #qk))",
           'noImgTargets', 'imageOnce', 'noInstall', 'noNoNew', 'noDelegTerm', 'rootV1', 'noRootTrust',
           'oneAttest', 'noTick', 'noCompRepo', 'noCompEcu', 'oneVehicle'),
      "H16_ECU_ImgSnapshot_New_WithPrevious: as H17, but the Image repository releases a second\n   Snapshot and Timestamp, so cycle c2 replaces the cached Snapshot (no cached use anywhere).")

lemma("Exec_Witness_H07_DirectorSnapshotUnchanged", "H07",
      "x c1 c2 #s1 #ab #e1 #s2 #nn",
      ["CycleStart(x, c1) @ #s1", "Abort(x, c1, 'dTg') @ #ab", "CycleEnd(x, c1) @ #e1", "CycleStart(x, c2) @ #s2",
       "NoNewUpdates(x, c2, 'Director_Snapshot_unchanged') @ #nn",
       "#s1 < #ab & #ab < #e1 & #e1 < #s2 & #s2 < #nn"],
      keys(only("CycleStart", ["qy", "qc"], ["s1", "s2"]), only("CycleEnd", ["qy", "qc"], ["e1"]),
           only("Abort", ["qy", "qc", "qph"], ["ab"]), only("NoNewUpdates", ["qy", "qc", "qwhy"], ["nn"]),
           'noInstall', 'noDelegTerm', 'noImages', 'noImgTargets', 'noImgSnapshot', 'noImgTimestamp',
           'targetsOnce', 'snapshotOnce', 'timestampOnce', 'noCompRepo', 'noCompEcu', 'oneVehicle', 'rootV1',
           'noRootTrust', 'oneAttest', 'noTick', 'noStoredReport'),
      "H07_ECU_DirSnapshot_Unchanged: cycle c1 stores the Director Snapshot and aborts; cycle c2\n   sees the same Snapshot again and stops with 'no new updates'.")


# ------------------------------------------------------------------ attack lemmas (Track 3)
ATTACKS = []


def attack(name, ex, core, conj, comment, defines=None):
    ATTACKS.append(dict(name=name, rule="-", ex=ex, core=core, conj=conj, comment=comment, defines=defines))


TWO_VEH = [
    "(All qv qp qs qm #qi. VehicleProvisioned(qv, qp, qs, qm) @ #qi ==> (#qi = #pa | #qi = #pb))",
]
ATMOST2_ATTEST = ("(All qt1 qt2 qt3 #qi #qj #qk. TimeAttested(qt1) @ #qi & TimeAttested(qt2) @ #qj & TimeAttested(qt3) @ #qk\n"
                  "          ==> (#qi = #qj | #qi = #qk | #qj = #qk))")
ATMOST2_IMGTS = ("(All qw1 qw2 qw3 qs1 qs2 qs3 #qi #qj #qk. TimestampReleased('Image', 'all_vehicles', qw1, qs1) @ #qi\n"
                 "          & TimestampReleased('Image', 'all_vehicles', qw2, qs2) @ #qj & TimestampReleased('Image', 'all_vehicles', qw3, qs3) @ #qk\n"
                 "          ==> (#qi = #qj | #qi = #qk | #qj = #qk))")

attack("Attack_Freeze_CachedImageSnapshot",
       TWO_CYCLE_EX + " rec e t2 #k #a2 #cch #inst",
       TWO_CYCLE_CORE + [
           "ClockTick(t2) @ #k",
           "AcceptTime(p, c2, t2) @ #a2",
           "ImageSnapshotCached(p, c2, snv) @ #cch",
           "ExpireNotRechecked(p, c2, 'Image', 'Snapshot', snv, e) @ #cch",
           "Install(vin, p, 'full', c2, rec) @ #inst",
           "#e1 < #k & #k < #a2 & #s2 < #a2 & #a2 < #cch & #cch < #inst",
           "(e = t2 | e << t2)"],
       keys(*TWO_CYCLE_SHAPE, only("ClockTick", ["qt"], ["k"]), ATMOST2_ATTEST, 'imgSnapOnce', ATMOST2_IMGTS,
            'imgTargetsOnce', 'imgOrderTS', 'imageOnce', only("Install", ["qv", "qy", "qm", "qc", "qr"], ["inst"]),
            'noNoNew', 'noDelegTerm', 'noDelegResolve', 'resolveOnce', 'rootV1', 'noRootTrust',
            'noCompRepo', 'noCompEcu', 'oneVehicle'),
       "Refutes Sec_NoFreeze (conjunct 2, Standard 5.4.4.2 step 8) with ZERO compromises.\n"
       "   Cycle c1 caches the Image Snapshot (expiry e).  The clock really advances to t2 with e <= t2,\n"
       "   the honest Image Timestamp role signs a new Timestamp over the same Snapshot, and in cycle c2\n"
       "   the Primary accepts the true time t2, takes the cached-Snapshot branch (H17), whose expiry is\n"
       "   not re-checked, and installs.")

attack("Attack_CrossVehicle_DirectorSnapshot",
       "vinA pA sA mA vinB pB sB mB c rec sv lst #pa #pb #s #u #i",
       ["VehicleProvisioned(vinA, pA, sA, mA) @ #pa", "VehicleProvisioned(vinB, pB, sB, mB) @ #pb",
        "not (vinA = vinB)",
        "SnapshotReleased('Director', vinB, sv, lst) @ #s",
        "UsedSnapshot(sA, c, 'Director', vinA, sv, lst) @ #u",
        "Install(vinA, sA, 'full', c, rec) @ #i",
        "ImageMetadataMatched(sA, c, sA, rec) @ #i",
        "#s < #u & #u < #i",
        "not (Ex #qs. SnapshotReleased('Director', vinA, sv, lst) @ #qs)"],
       keys(*TWO_VEH, "(All qy qc #qi. CycleStart(qy, qc) @ #qi ==> (qy = pA | qy = pB | qy = sA))", 'oneCycle',
            'targetsOnce', 'snapshotOnce', 'timestampOnce', 'imageOnce', 'imgOrderTS', 'imgOrderST',
            only("Install", ["qv", "qy", "qm", "qc", "qr"], ["i"]), 'resolveOnce', 'noDelegResolve', 'rootV1',
            'noRootTrust', 'oneAttest', 'noTick', 'noStoredReport', 'noAbort', 'noNoNew', 'noCycleEnd',
            'noCompRepo', 'noCompEcu'),
       "Refutes Obs_DirectorSnapshotVehicleBinding with ZERO compromises.  The full-verification\n"
       "   Secondary of vehicle A installs after using a Director Snapshot (version sv, listing lst)\n"
       "   that the Director released for vehicle B only: never for vehicle A.")

attack("Attack_BothRepositories",
       "vin x c rec kd ki #cd #ci #i",
       ["CompromiseKey('Director', 'Targets', kd) @ #cd", "CompromiseKey('Image', 'Targets', ki) @ #ci",
        "Install(vin, x, 'full', c, rec) @ #i", "ImageMetadataMatched(x, c, x, rec) @ #i", "#cd < #i & #ci < #i",
        "not (Ex qr qn qe qrec #qa. AuthorizeImage(qr, qn, qe, qrec) @ #qa)"],
       keys(only("CompromiseKey", ["qr", "qro", "qk"], ["cd", "ci"]), 'noStorageLeak', 'noCompEcu', 'oneVehicle',
            'oneCycle', 'noImages', 'noImgTargets', 'targetsOnce', 'snapshotOnce', 'timestampOnce', 'imgOrderST',
            only("Install", ["qv", "qy", "qm", "qc", "qr"], ["i"]), 'resolveOnce', 'noDelegResolve', 'rootV1',
            'noRootTrust', 'oneAttest', 'noTick', 'noStoredReport', 'noAbort', 'noNoNew', 'noCycleEnd'),
       "Run with -D=NO_REPO_BOUND.  Refutes Sec_CompromiseResilience once Bound_OneRepository is\n"
       "   dropped: with the Director Targets key and the Image Targets key leaked, a full-verification\n"
       "   ECU installs an image record that NO role of either repository ever authorised.\n"
       "   (ImageMetadataMatched at the install step names the installing rule, K04: the full-verification\n"
       "   Secondary installing a plain image.  It only guides the search.)",
       defines="NO_REPO_BOUND")

attack("Attack_StaleTime_Freeze",
       "vin s c rec tOld tNow v e #at #d #k #a #x #i",
       ["TimeAttested(tOld) @ #at", "TargetsReleased('Director', vin, v) @ #d", "ClockTick(tNow) @ #k",
        "AcceptTime(s, c, tOld) @ #a", "Expire(s, c, 'Director', 'Targets', v, e) @ #x",
        "Install(vin, s, 'partial', c, rec) @ #i",
        "#at < #k & #d < #k & #k < #a & #a < #x & #x < #i",
        "tOld << e & e << tNow"],
       keys(only("ClockTick", ["qt"], ["k"]), 'oneAttest', 'noCompRepo', 'noCompEcu', 'oneVehicle', 'oneCycle',
            'targetsOnce', 'snapshotOnce', 'timestampOnce', 'imageOnce', 'rootV1', 'noRootTrust',
            only("Install", ["qv", "qy", "qm", "qc", "qr"], ["i"]), 'noStoredReport', 'noAbort', 'noNoNew',
            'noCycleEnd', 'noImgTargets', 'noImgSnapshot', 'noImgTimestamp'),
       "Audit finding F4 with ZERO compromises.  The Director's Targets file (expiry e) is released,\n"
       "   then the clock advances to tNow with e < tNow.  A partial-verification Secondary is then\n"
       "   given the OLD time attestation tOld < e, accepts it, passes the expiry check and installs.\n"
       "   Sec_NoFreeze and Sec_NoFreeze_CheckedInCycle cannot see this: they compare e with the\n"
       "   accepted time, not with the clock.")

attack("Attack_CrossVehicle_EmptyDirectorTargets",
       "vinA pA sA mA vinB pB sB mB c v k #pa #pb #d #st #nn",
       ["VehicleProvisioned(vinA, pA, sA, mA) @ #pa", "VehicleProvisioned(vinB, pB, sB, mB) @ #pb",
        "not (vinA = vinB)",
        "TargetsReleased('Director', vinB, v) @ #d",
        "CycleStart(sA, c) @ #st",
        "NoNewUpdates(sA, c, 'Director_Targets_empty') @ #nn",
        "TrustMetadata(sA, 'Director', 'Targets', v, k) @ #nn",
        "#d < #nn & #st < #nn",
        "not (Ex qw #qi. TargetsReleased('Director', vinA, qw) @ #qi)"],
       keys(*TWO_VEH, "(All qy qc #qi. CycleStart(qy, qc) @ #qi ==> (qy = sA | qy = pB))", 'oneCycle',
            'targetsOnce', 'snapshotOnce', 'timestampOnce', only("NoNewUpdates", ["qy", "qc", "qwhy"], ["nn"]),
            'rootV1', 'noRootTrust', 'oneAttest', 'noTick', 'noStoredReport', 'noAbort', 'noCycleEnd', 'noInstall',
            'noImages', 'noImgTargets', 'noImgSnapshot', 'noImgTimestamp', 'noCompRepo', 'noCompEcu'),
       "Audit finding F7 with ZERO compromises.  The Director never releases anything for vehicle A.\n"
       "   It releases empty Targets for vehicle B.  The Secondary of vehicle A accepts that file,\n"
       "   commits its version and ends its cycle with 'no new updates': the vehicle identifier in\n"
       "   the file (required by Standard 5.2.3.1 for Targets without images, 'in order to avoid a\n"
       "   replay attack') is never compared (vinF is unconstrained in H10).")


attack("Attack_PartialInstall_DirectorCompromise",
       "vin s c rec kd #cd #i",
       ["CompromiseKey('Director', 'Targets', kd) @ #cd", "Install(vin, s, 'partial', c, rec) @ #i", "#cd < #i",
        "not (Ex qr qn qe qrec #qa. AuthorizeImage(qr, qn, qe, qrec) @ #qa)"],
       keys(only("CompromiseKey", ["qr", "qro", "qk"], ["cd"]), 'noStorageLeak', 'noCompEcu', 'oneVehicle',
            "(All qy qc #qi. CycleStart(qy, qc) @ #qi ==> qy = s)", 'oneCycle',
            only("Install", ["qv", "qy", "qm", "qc", "qr"], ["i"]), 'noAnyTargets', 'noAnySnapshot',
            'noAnyTimestamp', 'noImages', 'rootV1', 'noRootTrust', 'oneAttest', 'noTick', 'noStoredReport',
            'noAbort', 'noNoNew', 'noCycleEnd'),
       "Refutes Sec_DirectorControlsPartial (which has no compromise disjunct): with the Director Targets\n"
       "   key leaked, a partial-verification Secondary installs an image record the Director never\n"
       "   authorised.  Sec_DirectorControlsPartial_HonestDirector is the statement that is expected to hold.")
