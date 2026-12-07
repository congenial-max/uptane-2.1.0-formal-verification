"""Lemmas of the fidelity-fixed model (Track 5): the split model's helper hierarchy, the helpers for
the wall-clock property, and the new security / attack lemmas, with the same scoping machinery."""
import re
from collections import OrderedDict
import split_lemmas as SL
import lemmas_aw as AW

BAR = "=" * 93


def cj(*keys):
    return AW.keys(*keys)


# ------------------------------------------------------------------ exists-trace lemmas (no helper is visible)
def render_exists(name, ex, core, conj, comment):
    l = dict(name=name, ex=ex, core=core, conj=conj, comment=comment)
    out = ["/* %s */" % comment, 'lemma %s [heuristic=O "oracle.py"]:' % name, "  exists-trace", '  "Ex %s.' % ex]
    items = list(core) + [(c[1] if isinstance(c, tuple) else AW.C[c]) for c in conj]
    for n, it in enumerate(items):
        out.append(("       " if n == 0 else "     & ") + it)
    out[-1] += '"'
    return "\n".join(out)


ONLY = AW.only

STALE = render_exists(
    "Attack_WallClock_StaleAttestation",
    "vin s c rec tOld tNow v e #at #d #k #st #a #x #i",
    ["TimeAttested(tOld) @ #at", "TargetsReleased('Director', vin, v) @ #d", "ClockTick(tNow) @ #k",
     "CycleStart(s, c) @ #st", "AcceptTime(s, c, tOld) @ #a",
     "Expire(s, c, 'Director', 'Targets', v, e) @ #x", "Install(vin, s, 'partial', c, rec) @ #i",
     "#at < #k & #d < #k & #k < #st & #st < #a & #a < #x & #x < #i", "tOld << e & e << tNow"],
    cj(ONLY("ClockTick", ["qt"], ["k"]), 'oneAttest', 'noCompRepo', 'noCompEcu', 'oneVehicle', 'oneCycle',
       'targetsOnce', 'snapshotOnce', 'timestampOnce', 'imageOnce', 'rootV1', 'noRootTrust',
       ONLY("Install", ["qv", "qy", "qm", "qc", "qr"], ["i"]), 'noStoredReport', 'noAbort', 'noNoNew',
       'noCycleEnd', 'noImgTargets', 'noImgSnapshot', 'noImgTimestamp'),
    "Refutes Obs_NoFreeze_WallClock (finding F4) with ZERO compromises: the clock passes the expiry e of\n"
    "   the Director Targets file BEFORE the Secondary starts its cycle; the Secondary is given the old\n"
    "   attestation tOld < e, accepts it, passes the expiry check and installs.")

SUPPLIER = render_exists(
    "Attack_DirectorPlusApplicableSupplier",
    "vin x c rec kd rA pkA #cd #cs #r #i",
    ["CompromiseKey('Director', 'Targets', kd) @ #cd", "CompromiseSupplier(rA, pkA) @ #cs",
     "ImageMetadataResolved(x, c, x, rec, rA) @ #r", "Install(vin, x, 'full', c, rec) @ #i",
     "ImageMetadataMatched(x, c, x, rec) @ #i",
     "#cd < #i & #cs < #r & #r < #i",
     "not (Ex qr qn qe qrec #qa. AuthorizeImage(qr, qn, qe, qrec) @ #qa)",
     "not (Ex #qk. CompromiseRepo('Image') @ #qk)"],
    cj("(All qr qp #qi. CompromiseSupplier(qr, qp) @ #qi ==> #qi = #cs)",
       "(All qr qro qk #qi. CompromiseKey(qr, qro, qk) @ #qi ==> (qr = 'Director' | #qi = #cs))",
       'noStorageLeak', 'noCompEcu', 'oneVehicle',
       "(All qy qc #qi. CycleStart(qy, qc) @ #qi ==> qy = x)", 'oneCycle',
       "not (Ex qp qs qc qr #qi. PrimarySendImage(qp, qs, qc, qr) @ #qi)",
       ONLY("Install", ["qv", "qy", "qm", "qc", "qr"], ["i"]), 'resolveOnce', 'delegOnce', 'noImages',
       "not (Ex qn qw #qi. TargetsReleased('Director', qn, qw) @ #qi)",
       'imgTargetsOnce', 'imgSnapOnce', 'imgTsOnce', 'imgOrderTS', 'imgOrderST', 'rootV1', 'noRootTrust',
       'oneAttest', 'noTick', 'noStoredReport', 'noAbort', 'noNoNew', 'noCycleEnd', 'noDelegTerm'),
    "Finding F8, run with -D=SEPARATE_SUPPLIER_COMPROMISE.  The Director's online keys and ONE delegated\n"
    "   (supplier) key are leaked; the top-level Image roles are intact.  A full-verification ECU installs\n"
    "   an image record that no role of either repository authorised, resolved through the leaked\n"
    "   supplier's delegation.  In the original model this combination is excluded only because Y1 counts\n"
    "   a supplier key as 'the Image repository' and Bound_OneRepository then forbids it.")

REPLAY = render_exists(
    "Attack_ManifestReplay_NoNonceCheck",
    "vin p s c n inst ind #sent #m1 #m2",
    ["ManifestSent(vin, p, c) @ #sent", "ManifestAccepted(vin, p, s) @ #m1", "ManifestAccepted(vin, p, s) @ #m2",
     "DirectorAcceptReport(vin, p, n, inst, ind) @ #m1", "DirectorAcceptReport(vin, p, n, inst, ind) @ #m2",
     "#sent < #m1 & #m1 < #m2"],
    cj(ONLY("ManifestSent", ["qv", "qp", "qc"], ["sent"]), ONLY("ManifestAccepted", ["qv", "qp", "qs"], ["m1", "m2"]),
       ONLY("CycleStart", ["qy", "qc"], ["sent"]), 'noCompRepo', 'noCompEcu', 'oneVehicle', 'noStoredReport',
       'noCycleEnd', 'noAbort', 'noAnyTargets', 'noAnySnapshot', 'noAnyTimestamp', 'noImages', 'rootV1',
       'noAttest', 'noTick'),
    "Ablation (finding F6), run with -D=OMIT_MANIFEST_NONCE_CHECK.  Without the Director's nonce check\n"
    "   (Standard 5.3.2.1 step 4, a SHOULD) one manifest, sent once, is accepted twice.  With the check in place this\n"
    "   trace does not exist (restriction Director_NonceUsedOnce).")

AT_MOST_2 = lambda act, args: (
    "(All %s #qi #qj #qk. %s @ #qi & %s @ #qj & %s @ #qk ==> (#qi = #qj | #qi = #qk | #qj = #qk))"
    % (" ".join(sorted(set(v for a in args for v in a))), *["%s(%s)" % (act, ", ".join(a)) for a in args]))

ROLLBACK = render_exists(
    "Attack_SameMetadata_ImageRollback_NoReleaseCounter",
    "vin p s f h1 h2 w1 w2 r1 r2 cp1 cp2 cs1 cs2 #sp1 #ma1 #ab #ep1 #ss1 #i1 #es1 #g0 #sp2 #ma2 #ss2 #i2",
    ["ManifestSent(vin, p, cp1) @ #sp1", "ManifestAccepted(vin, p, s) @ #ma1",
     "Abort(p, cp1, 'time') @ #ab", "CycleEnd(p, cp1) @ #ep1",
     "CycleStart(s, cs1) @ #ss1", "Install(vin, s, 'partial', cs1, <f, h1, <w1, r1>>) @ #i1",
     "CycleEnd(s, cs1) @ #es1", "PrimaryStoredReport(p, s, cs1) @ #g0",
     "ManifestSent(vin, p, cp2) @ #sp2", "ManifestAccepted(vin, p, s) @ #ma2",
     "CycleStart(s, cs2) @ #ss2", "Install(vin, s, 'partial', cs2, <f, h2, <w2, r2>>) @ #i2",
     "#sp1 < #ma1 & #ma1 < #i1 & #sp1 < #ab & #ab < #ep1 & #ep1 < #g0",
     "#ss1 < #i1 & #i1 < #es1 & #es1 < #g0 & #g0 < #sp2 & #sp2 < #ma2 & #ma2 < #i2 & #es1 < #ss2 & #ss2 < #i2",
     "r2 << r1"],
    cj(ONLY("CycleStart", ["qy", "qc"], ["sp1", "sp2", "ss1", "ss2"]), ONLY("CycleEnd", ["qy", "qc"], ["ep1", "es1"]),
       ONLY("Abort", ["qy", "qc", "qph"], ["ab"]), ONLY("PrimaryStoredReport", ["qx", "qsx", "qn"], ["g0"]),
       ONLY("ManifestAccepted", ["qv", "qp", "qs"], ["ma1", "ma2"]),
       ONLY("Install", ["qv", "qy", "qm", "qc", "qr"], ["i1", "i2"]),
       AT_MOST_2("TargetsReleased", [["'Director'", "qn", "qw1"], ["'Director'", "qn", "qw2"], ["'Director'", "qn", "qw3"]])
       .replace("'Director' ", "", 1),
       AT_MOST_2("ImageReleased", [["qf", "qb1", "qh1", "qr1", "qc1"], ["qf", "qb2", "qh2", "qr2", "qc2"],
                                   ["qf", "qb3", "qh3", "qr3", "qc3"]]),
       'noCompRepo', 'noCompEcu', 'oneVehicle', 'noImgTargets', 'noImgSnapshot', 'noImgTimestamp', 'noNoNew',
       'noDelegTerm', 'rootV1', 'noRootTrust', 'oneAttest', 'noTick'),
    "Ablation (finding F6), run with -D=OMIT_RELEASE_COUNTER_CHECK, ZERO compromises.  The Director's\n"
    "   metadata is fresh and its versions only increase, but the second Targets file names an OLDER image\n"
    "   of the same file name (release counter r2 < r1).  Without the release-counter comparison\n"
    "   (Standard 5.4.3.4 step 5) the partial-verification Secondary installs it.  With the comparison this\n"
    "   trace does not exist (lemma Sec_NoImageRollback).")

EXISTS_BLOCK = "\n".join([
    "/* " + BAR,
    " *  10b. ATTACK WITNESSES OF THE FIDELITY MODEL  (exists-trace; each one exists in ONE configuration)",
    " * " + BAR + " */", "",
    "#ifdef FRESH_TIME_ATTESTATION", "#else", STALE, "#endif", "",
    "#ifdef SEPARATE_SUPPLIER_COMPROMISE", SUPPLIER, "#endif", "",
    "#ifdef OMIT_MANIFEST_NONCE_CHECK", REPLAY, "#endif", "",
    "#ifdef OMIT_RELEASE_COUNTER_CHECK", ROLLBACK, "#endif", "", ""])

# ------------------------------------------------------------------ helpers
H = [dict(h) for h in SL.H]


def helper(name, formula, uses=(), ind=False, group="F4", why="", ifdef=None, after=None):
    h = dict(name=name, formula=formula.strip(), uses=list(uses), ind=ind, group=group, why=why, ifdef=ifdef)
    if after:
        H.insert([x["name"] for x in H].index(after) + 1, h)
    else:
        H.append(h)


# H5_ImageAuthorized has a second form when a supplier key leak is not a repository compromise
for h in H:
    if h["name"] == "H5_ImageAuthorized":
        h["alt"] = ("SEPARATE_SUPPLIER_COMPROMISE", '''
  "All x c tgt fn hh hw rc role #r. ImageMetadataResolved(x, c, tgt, <fn, hh, <hw, rc>>, role) @ #r
     ==> (Ex ro #b. AuthorizeImage('Image', ro, 'any_ecu', <fn, hh, <hw, rc>>) @ #b & #b < #r)
       | (Ex #k. CompromiseRepo('Image') @ #k & #k < #r)
       | (Ex pkS #s. CompromiseSupplier(role, pkS) @ #s & #s < #r)"'''.strip())

helper("F4_ClockOrigin", '''
  "All ck #i. Obs_ClockStep(ck) @ #i ==> Ex #b. Obs_ClockInit(ck) @ #b & #b < #i"''', ind=True,
       why="Every step of the clock comes after the initialisation of the time source.")
helper("F4_ClockUnique", '''
  "All ck1 ck2 #i #j. Obs_ClockInit(ck1) @ #i & Obs_ClockInit(ck2) @ #j ==> #i = #j"''',
       why="There is one clock (OnlyOnce at initialisation).")
helper("F4_Fun_Clock", '''
  "All ck t1 t2 #i. Obs_Clock(ck, t1) @ #i & Obs_Clock(ck, t2) @ #i ==> t1 = t2"''',
       why="A time-source step leaves the clock at one value.")
helper("F4_ClockMonotonic", '''
  "All ck t1 t2 #i #j. Obs_Clock(ck, t1) @ #i & Obs_Clock(ck, t2) @ #j
     ==> (#i < #j & (t1 = t2 | t1 << t2)) | #j < #i | #i = #j"''', uses=["F4_ClockOrigin", "F4_Fun_Clock", "F4_ClockUnique"], ind=True,
       why="The clock never runs backwards.")
helper("F4_TokenFresh", '''
  "All eh x c tok t #s #q. Obs_TimeToken(eh, x, c, tok) @ #s & Obs_TimeAttestedFor(t, tok) @ #q ==> #s < #q"''',
       ifdef="FRESH_TIME_ATTESTATION",
       why="A time attestation for a token is produced after the ECU created that token.")
helper("F4_AcceptedTimeAttested", '''
  "All x c t #a. AcceptTime(x, c, t) @ #a
     ==> Ex eh tok #s #q. Obs_TimeToken(eh, x, c, tok) @ #s & Obs_TimeAttestedFor(t, tok) @ #q
           & #s < #q & #q < #a"''', uses=["H1_KU_TimeKey", "F4_TokenFresh"], ifdef="FRESH_TIME_ATTESTATION",
       why="The time an ECU accepts in a cycle was attested by the time source after that cycle started.")

HELPER_NAMES = [h["name"] for h in H]

# ------------------------------------------------------------------ new security lemmas
VB = '''
  "(All vin p s m c tp #pv #n.
       VehicleProvisioned(vin, p, s, m) @ #pv & %(ev_p)s
     ==> (Ex v #r. Obs_DirTargetsReleased(vin, v, tp) @ #r & #r < #n)
       | (Ex #q. CompromiseRepo('Director') @ #q & #q < #n))
 & (All vin p s m c tp #pv #n.
       VehicleProvisioned(vin, p, s, m) @ #pv & %(ev_s)s
     ==> (Ex v #r. Obs_DirTargetsReleased(vin, v, tp) @ #r & #r < #n)
       | (Ex #q. CompromiseRepo('Director') @ #q & #q < #n))"'''
WALL = '''
  "All vin x m c rec repo role v e tc #i #u #s #k.
       Install(vin, x, m, c, rec) @ #i
     & Expire(x, c, repo, role, v, e) @ #u
     & CycleStart(x, c) @ #s
     & ClockTick(tc) @ #k & #k < #s
     ==> tc << e"'''
NEW = OrderedDict()
NEW["Sec_DirectorTargetsVehicleBinding"] = dict(
    formula=VB % dict(ev_p="Obs_DirTargetsAccepted(p, c, tp) @ #n",
                      ev_s="Obs_DirTargetsAccepted(s, c, tp) @ #n"),
    uses=["H2_ReadDirRoot"] + SL.AUTH_USES, expect="verified", ifdef=None,
    why="F7 repaired: a Director Targets file an ECU accepts was released for the ECU's own vehicle\n"
        "   (the comparison the fix adds; Standard 5.2.3.1 requires the identifier only in Targets without\n"
        "   images), unless the Director was compromised before.")
NEW["Sec_DirectorEmptyTargetsVehicleBinding"] = dict(
    formula=VB % dict(ev_p="Obs_DirEmptyTargetsAccepted(p, c, tp) @ #n",
                      ev_s="Obs_DirEmptyTargetsAccepted(s, c, tp) @ #n"),
    uses=["H2_ReadDirRoot"] + SL.AUTH_USES, expect="verified", ifdef=None,
    why="F7 repaired: an EMPTY Director Targets file that ends a cycle with 'no new updates' was released\n"
        "   for the ECU's own vehicle.  In the original model Attack_CrossVehicle_EmptyDirectorTargets shows\n"
        "   the opposite.")
NEW["Sec_NoMixAndMatch_JointTargets"] = dict(formula='''
  "All vin x m c rec sv tv rA va rB1 vb1 rB2 vb2 role v e #i #u #t.
       Install(vin, x, m, c, rec) @ #i
     & UsedSnapshot(x, c, 'Image', 'all_vehicles', sv, <<'targets_file', tv>, <rA, va>, <rB1, vb1>, <rB2, vb2>>) @ #u
     & Expire(x, c, 'Image', role, v, e) @ #t
     ==> role = 'Root' | role = 'Timestamp' | role = 'Snapshot'
       | (role = 'Targets' & v = tv) | (role = rA & v = va) | (role = rB1 & v = vb1) | (role = rB2 & v = vb2)"''',
    uses=["H0_UniqueHandle", "H5_UsedSnapshotUnique", "H5_IcSnapshot", "H5_CycleIc"], expect="verified", ifdef=None,
    why="Finding F5: every Image Targets file checked in a cycle that installs has exactly the version\n"
        "   that the Snapshot used in the same cycle lists for its role (Standard 5.4.4.6 step 2).  The\n"
        "   original Sec_NoMixAndMatch only says that the Snapshot itself was released.")
# Round 4: Sec_NoImageRollback_SameFilename (round 3) is dropped.  It is implied by Sec_NoImageRollback, which
# compares installs of any two file names on one ECU (review, minor finding); the plan proves that lemma.
NEW["Obs_NoFreeze_WallClock"] = dict(
    formula=WALL, uses=[], expect="falsified", ifdef="!FRESH_TIME_ATTESTATION",
    why="F4, original time protocol: the same statement as Sec_NoFreeze_WallClock.  EXPECTED FALSIFIED:\n"
        "   Attack_WallClock_StaleAttestation is a counterexample (a replayed attestation).")
NEW["Sec_CompromiseResilience_TopLevelOrDisjointSupplier"] = dict(formula='''
  "All vin x c rec #i.
       Install(vin, x, 'full', c, rec) @ #i
     ==> (Ex #a. AuthorizeImage('Director', vin, x, rec) @ #a & #a < #i)
       | (Ex role #b. AuthorizeImage('Image', role, 'any_ecu', rec) @ #b & #b < #i)
       | (Ex tgt role pkS #r #s. ImageMetadataResolved(x, c, tgt, rec, role) @ #r & #r < #i
                               & CompromiseSupplier(role, pkS) @ #s & #s < #i)"''',
    uses=SL.INSTALL, expect="verified", ifdef="SEPARATE_SUPPLIER_COMPROMISE",
    why="F8 repaired (-D=SEPARATE_SUPPLIER_COMPROMISE): a full-verification install is authorised by the\n"
        "   Director or by an Image role, unless the record was resolved through a delegated role whose\n"
        "   key was leaked.  Compromise of top-level roles of one repository, or of a supplier whose\n"
        "   delegation the record does not use, does not break the property.")
# Placed last so that the FRESH_TIME_ATTESTATION-only helpers F4_TokenFresh and F4_AcceptedTimeAttested are
# emitted after every other lemma in the theory, eliminating stale hide_lemma=F4_* names in all non-FRESH
# configurations and keeping combined-flag scoping clean (round 5, review finding R4-e4).
NEW["Sec_NoFreeze_WallClock"] = dict(
    formula=WALL, uses=["H5_ExpireChecked", "H5_AcceptTimeUnique", "F4_AcceptedTimeAttested", "F4_ClockMonotonic",
                        "F4_ClockOrigin", "F4_ClockUnique"],
    expect="verified", ifdef="FRESH_TIME_ATTESTATION",
    why="F4 repaired (-D=FRESH_TIME_ATTESTATION): metadata an installing cycle checked had not expired on\n"
        "   the time source's clock when that cycle started.")


def wrap_cfg(text, cfg):
    if not cfg:
        return text
    if cfg.startswith("!"):
        return "#ifdef %s\n#else\n%s\n#endif" % (cfg[1:], text)
    return "#ifdef %s\n%s\n#endif" % (cfg, text)


ONE_ATTEST = ("     & (All t1 t2 #i #j. TimeAttested(t1) @ #i & TimeAttested(t2) @ #j ==> #i = #j)\n")
TWO_ATTEST = ("     & (All t1 t2 t3 #i #j #k. TimeAttested(t1) @ #i & TimeAttested(t2) @ #j & TimeAttested(t3) @ #k\n"
              "          ==> (#i = #j | #i = #k | #j = #k))\n")
FRESH_EXEC = ["Exec_PartialUpdate", "Exec_FullUpdate"]


def fresh_exec_block(res):
    """Executability under -D=FRESH_TIME_ATTESTATION.  The original Exec_ lemmas allow ONE time attestation
    in the whole trace, which both ECUs then use.  With token-bound attestations each cycle needs its own,
    so the original statements have no trace in that configuration.  The lemmas below are the original
    statements with that one conjunct replaced by 'at most two attestations'; nothing else differs
    (derived from the text of the original lemma, checked here)."""
    out = ["#ifdef FRESH_TIME_ATTESTATION"]
    for name in FRESH_EXEC:
        m = re.search(r'^lemma %s \[heuristic=O "oracle.py"\]:\n  exists-trace\n  "(.*?)"\n' % name, res, re.M | re.S)
        assert m, name
        body = m.group(1)
        assert body.count(ONE_ATTEST) == 1, name
        body = body.replace(ONE_ATTEST, TWO_ATTEST)
        out.append("/* %s_FreshTime: the statement of %s with the conjunct 'one time attestation in the\n"
                   "   trace' replaced by 'at most two'.  With token-bound attestations the Primary and the Secondary each\n"
                   "   need their own.  Shows that the token-bound time protocol can run and that an install is reachable,\n"
                   "   so Sec_NoFreeze_WallClock is not vacuous.  (The original %s has no trace in this\n"
                   "   configuration and is not part of the plan for it.) */" % (name, name, name))
        out.append('lemma %s_FreshTime [heuristic=O "oracle.py"]:\n  exists-trace\n  "%s"\n' % (name, body))
    out.append("#endif")
    return "\n".join(out) + "\n\n"


def r4_exists_block():
    """Round 4: rule witnesses on the fidelity rules (finding C5), two installs on one ECU without ablation and
    the guided H16 witness (findings C22(a), C5), all in the default configuration."""
    import lemmas_r4 as R
    return R.witness_block(R.FIDELITY_WITNESSES,
                           "10c'. RULE WITNESSES AND NON-VACUITY ON THE FIDELITY RULES  (round 4; exists-trace)",
                           [R.H16_G, R.TWO_INSTALLS, R.UPGRADE_SAME_ECU, R.H04_HONEST])


def fresh_tick_block(res):
    """C22(b): a FRESH_TIME_ATTESTATION trace in which the time source's clock advances once."""
    import lemmas_r4 as R
    m = re.search(r'^lemma Exec_PartialUpdate \[heuristic=O "oracle.py"\]:\n  exists-trace\n  "(.*?)"\n', res, re.M | re.S)
    body = m.group(1)
    assert body.count(ONE_ATTEST) == 1
    body = R.fresh_tick(body.replace(ONE_ATTEST, TWO_ATTEST))
    return ("#ifdef FRESH_TIME_ATTESTATION\n"
            "/* Exec_PartialUpdate_FreshTime_ClockTick (round 4, finding C22(b)): the statement of\n"
            "   Exec_PartialUpdate_FreshTime with the conjunct 'no clock tick' replaced by 'exactly one clock tick,\n"
            "   before the Secondary installs'.  Shows that the token-bound time protocol works when the time\n"
            "   source's clock has advanced, which is the case Sec_NoFreeze_WallClock is about. */\n"
            'lemma Exec_PartialUpdate_FreshTime_ClockTick [heuristic=O "oracle.py"]:\n  exists-trace\n  "%s"\n'
            "#endif\n\n" % body)


def insert_all(res):
    # 1. exists-trace block: before the first Aux lemma (so no reuse lemma is visible to it)
    m = re.search(r"^lemma Aux_TimeKeySecrecy\b", res, re.M)
    cut = res.rfind("\n/* ====", 0, m.start()) + 1
    res = res[:cut] + EXISTS_BLOCK + fresh_exec_block(res) + fresh_tick_block(res) + r4_exists_block() + res[cut:]

    # 2. helper block (all unconditional helpers; FRESH-only helpers follow in section 12 right before
    #    Sec_NoFreeze_WallClock so non-FRESH configurations never carry stale hide_lemma names -- R4-e4)
    H_UNCOND = [h for h in H if not h.get("ifdef")]
    H_CFG = [h for h in H if h.get("ifdef")]
    UNCOND_NAMES = [h["name"] for h in H_UNCOND]
    blk = ["/* " + BAR,
           " *  10d. HELPER LEMMAS H0-H6 and F4  (all-traces, [reuse]; identical to the split model's helpers",
           " *  except where a configuration flag changes a statement).  Scoping as in the split model.",
           " *  A helper must be proved IN THE SAME CONFIGURATION (-D flags) as the lemma that uses it.",
           " * " + BAR + " */", ""]
    earlier = []
    for h in H_UNCOND:
        if h.get("alt"):
            flag, alt = h["alt"]
            a = dict(h)
            a["formula"] = alt
            blk.append("#ifdef %s\n%s\n#else\n%s\n#endif" % (flag, SL.render_helper(a, earlier),
                                                           SL.render_helper(h, earlier)))
        else:
            blk.append(SL.render_helper(h, earlier))
        blk.append("")
        earlier.append(h["name"])
    block = "\n".join(blk) + "\n"
    m = re.search(r"^lemma Sec_InstallIntegrity\b", res, re.M)
    cut = res.rfind("\n/*", 0, m.start()) + 1
    res = res[:cut] + block + SL.invariant_block(res, UNCOND_NAMES) + res[cut:]

    # 3. scope the original lemmas (none of them uses a FRESH-only helper)
    for name, t in SL.TARGETS.items():
        mm = re.search(r"^lemma %s( \[[^\]]*\])?:" % re.escape(name), res, re.M)
        assert mm, name
        base = [x.strip() for x in mm.group(1).strip()[1:-1].split(",")] if mm.group(1) else []
        a = SL.attrs(t["uses"], UNCOND_NAMES, base)
        head = "lemma %s%s:" % (name, (" [%s]" % ", ".join(a)) if a else "")
        res = res[:mm.start()] + SL.wrap_head(head) + res[mm.end():]

    # 4. new security lemmas at the end; FRESH-only helpers appear inside #ifdef FRESH_TIME_ATTESTATION
    #    immediately before Sec_NoFreeze_WallClock (the only lemma that uses them)
    blk = ["/* " + BAR,
           " *  12. LEMMAS OF THE FIDELITY FIXES  (Tracks 5 / Round 5)",
           " * " + BAR + " */", ""]
    fresh_emitted = False
    fresh_earlier = list(UNCOND_NAMES)
    for name, t in NEW.items():
        if t["ifdef"] == "FRESH_TIME_ATTESTATION" and not fresh_emitted:
            for h in H_CFG:
                assert h["ifdef"] == "FRESH_TIME_ATTESTATION"
                blk.append(wrap_cfg(SL.render_helper(h, fresh_earlier), h["ifdef"]))
                blk.append("")
                fresh_earlier.append(h["name"])
            fresh_emitted = True
        avail = fresh_earlier if t["ifdef"] == "FRESH_TIME_ATTESTATION" else UNCOND_NAMES
        for u in t["uses"]:
            assert u in avail, (name, u)
        a = SL.attrs(t["uses"], avail)
        head = SL.wrap_head("lemma %s%s:" % (name, (" [%s]" % ", ".join(a)) if a else ""))
        txt = "/* %s: %s\n   Uses: %s. */\n%s\n%s" % (name, t["why"], ", ".join(t["uses"]) or "no helper", head,
                                                   t["formula"].strip("\n"))
        blk.append(wrap_cfg(txt, t["ifdef"]))
        blk.append("")
    end = res.rstrip().rfind("\nend")
    assert res.rstrip().endswith("end")
    res = res[:end] + "\n" + "\n".join(blk) + "\nend\n"
    return res


def transitive(name):
    table = dict((h["name"], h["uses"]) for h in H)
    table.update((k, v["uses"]) for k, v in SL.TARGETS.items())
    table.update((k, v["uses"]) for k, v in NEW.items())
    table.update((k, v["uses"]) for k, v in SL.INV.items())
    seen, todo = [], list(table.get(name, []))
    while todo:
        n = todo.pop(0)
        if n not in seen:
            seen.append(n)
            todo.extend(table.get(n, []))
    return seen


def deps_tsv():
    rows = ["# lemma\tkind\texpect\tdirect helpers (visible in its proof)\tall helpers it rests on\tconfiguration"]
    for h in H:
        cfg = h.get("ifdef") or ("any (statement differs under %s)" % h["alt"][0] if h.get("alt") else "any")
        rows.append("%s\thelper\tverified\t%s\t%s\t%s" % (h["name"], ",".join(h["uses"]) or "-",
                                                          ",".join(transitive(h["name"])) or "-", cfg))
    for k, v in list(SL.TARGETS.items()):
        rows.append("%s\ttarget\t%s\t%s\t%s\tany" % (k, v["expect"], ",".join(v["uses"]) or "-",
                                                    ",".join(transitive(k)) or "-"))
    for k, v in NEW.items():
        rows.append("%s\ttarget\t%s\t%s\t%s\t%s" % (k, v["expect"], ",".join(v["uses"]) or "-",
                                                   ",".join(transitive(k)) or "-", v["ifdef"] or "any"))
    for k in SL.INV_NAMES:
        u = SL.INV[k]["uses"] if k in SL.INV else []
        rows.append("%s\tinvariant\tverified\t%s\t%s\tany" % (k, ",".join(u) or "-", ",".join(transitive(k)) or "-"))
    return "\n".join(rows) + "\n"


# oracle strategy of the lemmas that exist only in the fidelity model (the shared ones are in SL.ORACLE)
ORACLE = {"F4_ClockOrigin": dict(target="Clock"), "F4_ClockMonotonic": dict(target="Clock", defer=("i",)),
          "F4_TokenFresh": dict(crypto=True), "F4_AcceptedTimeAttested": dict(crypto=True)}
for _n in ("Sec_NoFreeze_WallClock", "Obs_NoFreeze_WallClock"):
    ORACLE[_n] = {}
# round 4/5: the theorem's own configuration premises first, key history last
for _n in ("Sec_DirectorTargetsVehicleBinding", "Sec_DirectorEmptyTargetsVehicleBinding",
           "Sec_CompromiseResilience_TopLevelOrDisjointSupplier"):
    ORACLE[_n] = dict(identity_first=True, defer_history=True, bind_first=True)
