"""Helper-lemma hierarchy H0-H6 for the split-ECU model, and the scoping of the original lemmas.

One table drives three things:
  * the helper lemmas inserted into the model (section 10d),
  * the [hide_lemma=...] attributes: a lemma sees exactly the helpers listed in its 'uses',
  * tools/gen/lemma_deps_split.tsv (a listing; the final report reads the dependencies from the model
    itself, see tools/model_info.py).

Conventions.  Every helper is an all-traces lemma.  'ind' marks [use_induction].  Lemmas over a store
chain follow the pattern of the Tamarin book's Yubikey example: no order in the premise, and a
conclusion of the form  (#i < #j & relation) | #j < #i | #i = #j,  so that the induction hypothesis
itself supplies the case split and "a third step strictly between two linked steps of one injective
fact" closes by Tamarin's built-in reasoning.
"""
import re
from collections import OrderedDict

H = []          # helper lemmas in file order


def helper(name, formula, uses=(), ind=False, group="", why=""):
    H.append(dict(name=name, formula=formula.strip(), uses=list(uses), ind=ind, group=group, why=why))


def le(a, b):
    return "(%s = %s | %s << %s)" % (a, b, a, b)


def chain(action, args1, args2, rel, extra=""):
    """Yubikey-style statement over two occurrences of one store observer."""
    v1 = " ".join(a for a in args1 if a != "eh")
    v2 = " ".join(a for a in args2 if a != "eh")
    return ('"All eh %s %s #i #j.\n       %s(%s) @ #i & %s(%s) @ #j\n     ==> (#i < #j & %s%s) | #j < #i | #i = #j"'
            % (v1, v2, action, ", ".join(args1), action, ", ".join(args2), rel, extra))


# ------------------------------------------------------------------------------------------ H0
helper("H0_EcuOrigin", '''
  "All eh x #i. Obs_Ecu(eh, x) @ #i ==> Ex vin #p. Obs_EcuCreated(eh, x, vin) @ #p & #p < #i"''',
       ind=True, group="H0",
       why="Every step of an ECU handle is preceded by the provisioning of that handle.")
helper("H0_CreatedOnce", '''
  "All eh x1 v1 x2 v2 #i #j. Obs_EcuCreated(eh, x1, v1) @ #i & Obs_EcuCreated(eh, x2, v2) @ #j
     ==> #i = #j & x1 = x2 & v1 = v2"''',
       group="H0", why="A handle is created by one provisioning step, for one ECU identifier and one vehicle.  "
                       "Together with H0_EcuOrigin: all steps of a handle carry the same ECU identifier.")
helper("H0_UniqueHandle", '''
  "All eh1 eh2 x #i #j. Obs_Ecu(eh1, x) @ #i & Obs_Ecu(eh2, x) @ #j ==> eh1 = eh2"''',
       uses=["H0_EcuOrigin"], group="H0",
       why="One handle per ECU identifier (Unique ecu_id at provisioning). The original lemmas speak "
           "about identifiers; the stores are keyed by handles.")
helper("H0_AuthorizedVin", '''
  "All eh x vin vin2 rec #i #j.
       Obs_EcuCreated(eh, x, vin) @ #i & AuthorizeImage('Director', vin2, x, rec) @ #j ==> vin2 = vin"''',
       group="H0",
       why="The Director authorises an ECU identifier only for the vehicle that owns it.")

# Link lemmas: the content a step consumes was produced by ONE earlier step of the same handle, and no
# other step of that chain lies between the two.  With these, no later lemma has to resolve a store
# premise (one case per producing rule) or the rule of a third step.
LINK = '''
  "All eh %(a)s #j. %(read)s(eh, %(ac)s) @ #j
     ==> Ex %(ex)s#p. %(store)s(eh, %(pc)s) @ #p & #p < #j
           & not (Ex %(b)s #i. %(store)s(eh, %(bc)s) @ #i & #p < #i & #i < #j)"'''
helper("H0_Link_Pc", LINK % dict(a="x c ph d", ac="x, c, ph, d", read="Obs_PcIn", store="Obs_PcOut", ex="o ",
                                 pc="x, c, ph, d, o", b="x2 c2 ph2 d2 o2", bc="x2, c2, ph2, d2, o2"),
       group="H0",
       why="Program counter: the phase and data a step consumes were produced by the previous step of "
           "that ECU, and no other step of that ECU lies between.")
LINKED = [("DirRoot", 6), ("ImgRoot", 6), ("DirTsSn", 4), ("ImgTsSn", 4), ("DirTgVer", 1), ("ImgTgVer", 1),
          ("DelAVer", 1), ("DelBVer", 2), ("RcOwn", 1), ("OwnReport", 1), ("PeerReport", 1)]
for st, n in LINKED:
    av = ["a%d" % k for k in range(1, n + 1)]
    bv = ["b%d" % k for k in range(1, n + 1)]
    helper("H0_Link_" + st, LINK % dict(a=" ".join(av), ac=", ".join(av), read="Obs_Read" + st,
                                        store="Obs_%sStore" % st, ex="", pc=", ".join(av),
                                        b=" ".join(bv), bc=", ".join(bv)), group="H0",
           why="Store %s: what a step reads was written (or left unchanged) by the previous step that "
               "touched this store, and no other such step lies between." % st)

# Round 4: link lemmas for the three stores that had none (Time, Image, RcPeer).  Together with the eleven
# above and H0_Link_Pc they let the I1 lemmas state "one fact per store and handle at any time".
LINKED_R4 = [("Time", 1), ("Image", 1), ("RcPeer", 1)]
for st, n in LINKED_R4:
    helper("H0_Link_" + st, LINK % dict(a="a1", ac="a1", read="Obs_Read" + st, store="Obs_%sStore" % st, ex="",
                                        pc="a1", b="b1", bc="b1"), group="H0",
           why="Store %s (round 4, for invariant I1): what a step reads was written (or left unchanged) by the "
               "previous step that touched this store, and no other such step lies between." % st)

# Functionality lemmas: one step produces ONE content per handle.  When the induction hypothesis says
# that two steps coincide, these give the equality of their contents at once (otherwise the rule of
# the step would have to be resolved, one case per rule).
FUN = '''
  "All %(k)s %(a)s %(b)s #i. %(obs)s(%(k)s, %(ac)s) @ #i & %(obs)s(%(k)s, %(bc)s) @ #i
     ==> %(eq)s"'''


def fun_lemma(name, obs, n, key="eh", group="H0"):
    av = ["a%d" % k for k in range(1, n + 1)]
    bv = ["b%d" % k for k in range(1, n + 1)]
    helper(name, FUN % dict(k=key, a=" ".join(av), b=" ".join(bv), obs=obs, ac=", ".join(av), bc=", ".join(bv),
                            eq=" & ".join("%s = %s" % (x, y) for x, y in zip(av, bv))), group=group,
           why="A step emits %s once per %s." % (obs, "handle" if key == "eh" else "repository"))


fun_lemma("H0_Fun_Pc", "Obs_PcOut", 5)
for st, n in LINKED:
    if st not in ("OwnReport", "PeerReport"):
        fun_lemma("H0_Fun_" + st, "Obs_%sStore" % st, n)

# ------------------------------------------------------------------------------------------ H1 keys
helper("H1_KU_TimeKey", '''
  "All k #i #j. TimeKeyCreated(k) @ #i & KU(k) @ #j ==> F"''', group="H1",
       why="Aux_TimeKeySecrecy with a KU guard, so that it fires on open adversary-knowledge goals.")
helper("H1_KU_RepoKey", '''
  "All r ro k #i #j. RepoKeyCreated(r, ro, k) @ #i & KU(k) @ #j
     ==> Ex #c. CompromiseKey(r, ro, pk(k)) @ #c & #c < #j"''', group="H1",
       why="Aux_RepoKeySecrecy with a KU guard.")
helper("H1_KU_DelegKey", '''
  "All r k #i #j. DelegKeyCreated(r, k) @ #i & KU(k) @ #j
     ==> Ex #c. CompromiseKey('Image', r, pk(k)) @ #c & #c < #j"''', group="H1",
       why="Aux_DelegKeySecrecy with a KU guard.")
helper("H1_KU_EcuKey", '''
  "All x v k #i #j. EcuKeyCreated(x, v, k) @ #i & KU(k) @ #j
     ==> Ex ro #c. CompromiseECU(v, x, ro) @ #c & #c < #j"''', group="H1",
       why="Aux_EcuKeySecrecy with a KU guard.")

# ------------------------------------------------------------------------------------------ H1 signatures
SIG = '''
  "All %(vars)s k #i. KU(sign(%(m)s, k)) @ #i
     ==> (Ex #s. Obs_Signed(%(m)s, k) @ #s & #s < #i)
       | (Ex #l. KU(k) @ #l & #l < #i)"'''
for nm, vs, m in [("Root", "e v b", "<'Root', e, v, b>"), ("Targets", "e v b", "<'Targets', e, v, b>"),
                  ("Snapshot", "e v b", "<'Snapshot', e, v, b>"), ("Timestamp", "e v b", "<'Timestamp', e, v, b>"),
                  ("Time", "t", "<'time_attestation', t>"), ("Manifest", "v p b", "<'vehicle_manifest', v, p, b>")]:
    helper("H1_Sig_" + nm, SIG % dict(vars=vs, m=m), group="H1",
           why="Signature origin for %s payloads: a signature the adversary knows was produced by a signing "
               "rule, or the adversary knew the key before.  Documents the signing discipline; no other "
               "lemma of this campaign depends on it (they resolve the signature's sources directly)." % nm)

# ------------------------------------------------------------------------------------------ H3 repository history
RK = "rh, R, v, kR, kT, kS, kTs"
helper("H3_RepoKeysPrev", '''
  "All rh R v kR kT kS kTs #j. Obs_RepoKeysPrev(%s) @ #j
     ==> Ex #p. Obs_RepoKeys(%s) @ #p & #p < #j
           & not (Ex R2 v2 a2 b2 c2 d2 #i. Obs_RepoKeys(rh, R2, v2, a2, b2, c2, d2) @ #i
                    & #p < #i & #i < #j)"''' % (RK, RK), group="H3",
       why="Link lemma for a repository's key set: the key set a repository rule consumes was produced by "
           "the previous rule of that repository, and no other one lies between.")
fun_lemma("H3_Fun_RepoKeys", "Obs_RepoKeys", 6, key="rh", group="H3")
helper("H3_RepoOrigin", '''
  "All rh R v kR kT kS kTs #i. Obs_RepoKeysPrev(%s) @ #i
     ==> Ex #b. Obs_RepoInit(rh, R) @ #b & #b < #i"''' % RK, uses=["H3_RepoKeysPrev"], ind=True, group="H3",
       why="Every rule that consumes a repository's key set comes after the initialisation of that "
           "repository.")
helper("H3_RepoUnique", '''
  "All rh1 rh2 R #i #j. Obs_RepoInit(rh1, R) @ #i & Obs_RepoInit(rh2, R) @ #j ==> #i = #j"''', group="H3",
       why="One key-set chain per repository name (OnlyOnce at initialisation).")
helper("H3_RepoKeysOrigin", '''
  "All rh R v kR kT kS kTs #i. Obs_RepoKeys(%s) @ #i
     ==> (Ex #a. RepoKeyCreated(R, 'Root', kR) @ #a)
       & (Ex #a. RepoKeyCreated(R, 'Targets', kT) @ #a)
       & (Ex #a. RepoKeyCreated(R, 'Snapshot', kS) @ #a)
       & (Ex #a. RepoKeyCreated(R, 'Timestamp', kTs) @ #a)"''' % RK, uses=["H3_RepoKeysPrev"], ind=True,
       group="H3", why="The four keys a repository signs with are keys created for that repository and role.")
helper("H3_RootKeys", '''
  "All R v e pkR pkT pkS pkTs #r. RootReleased(R, v, <'Root', e, v, <pkR, pkT, pkS, pkTs>>) @ #r
     ==> Ex rh kR kT kS kTs. Obs_RepoKeys(rh, R, v, kR, kT, kS, kTs) @ #r
           & pkR = pk(kR) & pkT = pk(kT) & pkS = pk(kS) & pkTs = pk(kTs)"''', group="H3",
       why="An honestly released Root lists exactly the repository's current public keys.")
helper("H3_RepoVersion", '''
  "All rh R v1 a1 b1 c1 d1 v2 a2 b2 c2 d2 #i #j.
       Obs_RepoKeys(rh, R, v1, a1, b1, c1, d1) @ #i & Obs_RepoKeys(rh, R, v2, a2, b2, c2, d2) @ #j
     ==> (#i < #j & (v1 = v2 | v1 << v2)) | #j < #i | #i = #j"''',
       uses=["H3_RepoKeysPrev", "H3_Fun_RepoKeys", "H3_RepoOrigin", "H3_RepoUnique"], ind=True, group="H3",
       why="The Root version of a repository never decreases.")
helper("H3_RootReleaseStrict", '''
  "All rh R v1 vp a1 b1 c1 d1 a2 b2 c2 d2 #i #j.
       Obs_RepoKeys(rh, R, v1, a1, b1, c1, d1) @ #i & Obs_RepoKeysPrev(rh, R, vp, a2, b2, c2, d2) @ #j
     & #i < #j
     ==> (v1 = vp | v1 << vp)"''', uses=["H3_RepoKeysPrev", "H3_Fun_RepoKeys", "H3_RepoVersion"], group="H3",
       why="Any earlier state has a version not above the version a later rule starts from; with "
           "Eq(v2, vp + 1) at a rotation this makes Root releases strictly increasing.")
helper("H3_KeyCreatedOnce", '''
  "All R1 ro1 R2 ro2 k #i #j. RepoKeyCreated(R1, ro1, k) @ #i & RepoKeyCreated(R2, ro2, k) @ #j
     ==> #i = #j & R1 = R2 & ro1 = ro2"''',
       uses=[], group="H3",
       why="A repository key is created by one step, for one repository and one role (it is a fresh value). "
           "This is what identifies the repository of a rotation step whose Root key an ECU already trusts.")
for nm, pos, role in [("Ts", "d", "Timestamp"), ("Sn", "c", "Snapshot")]:
    helper("H3_%sKeyHistory" % nm, '''
  "All rh R v1 a1 b1 c1 d1 v2 a2 b2 c2 d2 #i #j.
       Obs_RepoKeys(rh, R, v1, a1, b1, c1, d1) @ #i & Obs_RepoKeys(rh, R, v2, a2, b2, c2, d2) @ #j
     ==> (#i < #j & (%(p)s1 = %(p)s2 | (Ex #c. RepoKeyCreated(R, '%(role)s', %(p)s2) @ #c & #i < #c)))
       | #j < #i | #i = #j"''' % dict(p=pos, role=role),
           uses=["H3_RepoKeysPrev", "H3_Fun_RepoKeys", "H3_RepoOrigin", "H3_RepoUnique"], ind=True, group="H3",
           why="If the %s key of a repository differs between two states, the later key was created "
               "after the earlier state: a rotated-out key never comes back." % role)
    helper("H3_%sKeyCreated" % nm, '''
  "All rh R v a b c d #i. Obs_RepoKeys(rh, R, v, a, b, c, d) @ #i
     ==> Ex #k. RepoKeyCreated(R, '%(role)s', %(p)s) @ #k & (#k < #i | #k = #i)"''' % dict(p=pos, role=role),
           uses=["H3_RepoKeysPrev"], ind=True, group="H3",
           why="Every %s key in a repository's key set was created at that step or earlier.  Induction along "
               "the key state: a step either creates the key or inherits it from the previous state." % role)
    # The universal form below is what Sec_FastForwardRecovery uses.  It is NOT proved by induction: when the
    # creation step #k is the last step of the trace the induction hypothesis says nothing about it, and the
    # proof would walk back along the key state for ever.  It follows without any case split from the
    # existential form above and from H3_KeyCreatedOnce.
    helper("H3_%sKeyCreatedBefore" % nm, '''
  "All rh R v a b c d #i #k. Obs_RepoKeys(rh, R, v, a, b, c, d) @ #i & RepoKeyCreated(R, '%(role)s', %(p)s) @ #k
     ==> (#k < #i | #k = #i)"''' % dict(p=pos, role=role),
           uses=["H3_%sKeyCreated" % nm, "H3_KeyCreatedOnce"], ind=False, group="H3",
           why="A %s key in a repository's key set was created no later than that key set "
               "(corollary of H3_%sKeyCreated and H3_KeyCreatedOnce)." % (role, nm))

helper("H3_RepoKeysInit", '''
  "All rh R v a b c d #i. Obs_RepoKeys(rh, R, v, a, b, c, d) @ #i
     ==> Ex #b. Obs_RepoInit(rh, R) @ #b & (#b < #i | #b = #i)"''',
       uses=["H3_RepoOrigin"], group="H3",
       why="Every key state of a repository handle is at or after the initialisation of that handle.")
helper("H3_RepoHandleUnique", '''
  "All rh1 rh2 R v1 a1 b1 c1 d1 v2 a2 b2 c2 d2 #i #j.
       Obs_RepoKeys(rh1, R, v1, a1, b1, c1, d1) @ #i & Obs_RepoKeys(rh2, R, v2, a2, b2, c2, d2) @ #j
     ==> rh1 = rh2"''',
       uses=["H3_RepoKeysInit", "H3_RepoUnique"], group="H3",
       why="All key states of one repository share its single handle (corollary of H3_RepoKeysInit and H3_RepoUnique).")
helper("H3_RootVersionUnique", '''
  "All R v e1 a1 e2 a2 #ra #rb.
       RootReleased(R, v, <'Root', e1, v, a1>) @ #ra & RootReleased(R, v, <'Root', e2, v, a2>) @ #rb
     ==> #ra = #rb & a1 = a2"''',
       uses=["H3_RootKeys", "H3_RepoKeysInit", "H3_RepoHandleUnique", "H3_RepoUnique", "H3_RootReleaseStrict"],
       group="H3",
       why="A repository releases each Root version at most once, with one key tuple.")
helper("H3_RootOrder", '''
  "All R v1 e1 a1 v2 e2 a2 #ra #rb.
       RootReleased(R, v1, <'Root', e1, v1, a1>) @ #ra & RootReleased(R, v2, <'Root', e2, v2, a2>) @ #rb
     & v1 << v2
     ==> #ra < #rb"''',
       uses=["H3_RootKeys", "H3_RepoHandleUnique", "H3_RepoVersion"], group="H3",
       why="Strictly higher Root versions of a repository are released strictly later.")
for nm, pos, role in [("Ts", "ts", "Timestamp"), ("Sn", "s", "Snapshot")]:
    helper("H3_NoOldRoot%sKey" % nm, '''
  "All R v1 e1 r1 t1 s1 ts1 v2 e2 r2 t2 s2 ts2 v3 e3 r3 t3 s3 ts3 #ra #rb #rc.
       RootReleased(R, v1, <'Root', e1, v1, <r1, t1, s1, ts1>>) @ #ra
     & RootReleased(R, v2, <'Root', e2, v2, <r2, t2, s2, ts2>>) @ #rb
     & RootReleased(R, v3, <'Root', e3, v3, <r3, t3, s3, ts3>>) @ #rc
     & v1 << v2 & v2 << v3 & %(p)s3 = %(p)s1
     ==> %(p)s1 = %(p)s2"''' % dict(p=pos),
           uses=["H3_RootKeys", "H3_RepoHandleUnique", "H3_RootOrder",
                 "H3_%sKeyHistory" % nm, "H3_%sKeyCreatedBefore" % nm], group="H3",
           why="Once a repository rotates its %s key between Root versions v1 and v2, no later Root version "
               "v3 ever lists the rotated-out key again." % role)

# ------------------------------------------------------------------------------------------ H2 trusted Root stores
ROOT_USES = ["H1_KU_RepoKey", "H3_RootKeys", "H3_RepoKeysOrigin", "H3_RepoKeysPrev", "H3_KeyCreatedOnce"]
for repo, st in [("Director", "DirRoot"), ("Image", "ImgRoot")]:
    body = '''
  "All eh v pkR pkT pkS pkTs e #i. %%s(eh, v, pkR, pkT, pkS, pkTs, e) @ #i
     ==> (Ex #r. RootReleased('%(repo)s', v, <'Root', e, v, <pkR, pkT, pkS, pkTs>>) @ #r & #r < #i)
       | (Ex k #a #c. RepoKeyCreated('%(repo)s', 'Root', k) @ #a
                    & CompromiseKey('%(repo)s', 'Root', pk(k)) @ #c & #c < #i)"''' % dict(repo=repo)
    helper("H2_%sStore" % st, body % ("Obs_%sStore" % st), uses=["H0_Link_" + st] + ROOT_USES, ind=True,
           group="H2",
           why="Store-write invariant: the trusted %s Root of an ECU is an honestly released Root, unless a "
               "%s Root key was compromised before." % (repo, repo))
    helper("H2_Read%s" % st, body % ("Obs_Read%s" % st), uses=["H0_Link_" + st, "H2_%sStore" % st], group="H2",
           why="Store-read corollary of H2_%sStore (via the link lemma; never applies to provisioning)." % st)
SNAP = '''
  "All eh tsv snv sv hsn se lst #i. %s(eh, tsv, snv, <sv, hsn, se>, lst) @ #i
     ==> (Ex #s. SnapshotReleased('Image', 'all_vehicles', sv, lst) @ #s & #s < #i)
       | (Ex #k. CompromiseRepo('Image') @ #k & #k < #i)"'''
helper("H2_ImgSnapshotStore", SNAP % "Obs_ImgTsSnStore",
       uses=["H0_Link_ImgTsSn", "H2_ReadImgRoot"] + ROOT_USES, ind=True, group="H2",
       why="Store-write invariant: a cached Image Snapshot was released by the Image repository, unless the "
           "Image repository was compromised before.")
helper("H2_ReadImgSnapshot", SNAP % "Obs_ReadImgTsSn", uses=["H0_Link_ImgTsSn", "H2_ImgSnapshotStore"],
       group="H2", why="Store-read corollary of H2_ImgSnapshotStore (used by the cached-Snapshot rule H17).")

# ------------------------------------------------------------------------------------------ H5 inside one cycle
helper("H5_CycleOrigin", '''
  "All eh x c #i. Obs_InCycle(eh, x, c) @ #i ==> Ex #s. CycleStart(x, c) @ #s & #s < #i"''',
       ind=True, group="H5", why="Every step of a cycle is preceded by the start of that cycle.")
helper("H5_CycleStartOnce", '''
  "All x c #i #j. CycleStart(x, c) @ #i & CycleStart(x, c) @ #j ==> #i = #j"''', group="H5",
       why="An ECU starts a cycle with a given identifier once (restriction Unique on the cycle nonce).  With this "
           "lemma a proof can use the start of a cycle without resolving which rule started it.")
helper("H5_AcceptTimeUnique", '''
  "All x c t1 t2 #i #j. AcceptTime(x, c, t1) @ #i & AcceptTime(x, c, t2) @ #j ==> #i = #j"''', group="H5",
       why="An ECU accepts exactly one time per cycle.")
helper("H5_Rank", '''
  "All eh x c ph d o n #i #j. Obs_PcOut(eh, x, c, ph, d, o) @ #i & Obs_RankIn(eh, c, n) @ #j
     ==> (#i < #j & (o = n | o << n)) | #j < #i | #i = #j"''',
       uses=["H0_Link_Pc", "H0_Fun_Pc", "H5_CycleOrigin", "H5_CycleStartOnce", "H0_EcuOrigin", "H0_CreatedOnce"],
       ind=True, group="H5",
       why="Inside one cycle the phases of an ECU only move forward: a step that leaves the ECU at rank o "
           "precedes only steps that start at rank o or higher.")
helper("H5_Contig", '''
  "All eh x c x2 c2 ph2 d2 o2 #a #w #i.
       Obs_InCycle(eh, x, c) @ #a & Obs_PcOut(eh, x2, c2, ph2, d2, o2) @ #w & Obs_InCycle(eh, x, c) @ #i
     ==> c2 = c | #w < #a | #w = #a | #i < #w | #i = #w"''',
       uses=["H0_Link_Pc", "H0_Fun_Pc", "H5_CycleOrigin", "H5_CycleStartOnce", "H0_EcuOrigin", "H0_CreatedOnce"],
       ind=True, group="H5",
       why="Cycles of one ECU do not interleave: a step strictly between two steps of a cycle leaves the "
           "ECU in that cycle.")
helper("H5_CycleTime", '''
  "All eh x c t #i. Obs_CycleTime(eh, x, c, t) @ #i ==> Ex #a. AcceptTime(x, c, t) @ #a & #a < #i"''',
       ind=True, group="H5",
       why="The time a Director-phase step compares against is the time accepted in this cycle.")
helper("H5_CycleTD", '''
  "All eh x c td #i. Obs_CycleTD(eh, x, c, td) @ #i ==> Ex #a. Obs_DtvSet(eh, x, c, td) @ #a & #a < #i"''',
       ind=True, group="H5",
       why="The time and the Director Targets view an Image-phase step works with were fixed by the "
           "Director Targets check of this cycle.")
helper("H5_CycleIc", '''
  "All eh x c ic #i. Obs_CycleIc(eh, x, c, ic) @ #i
     ==> Ex td #a. Obs_IcSet(eh, x, c, td, ic) @ #a & #a < #i"''', ind=True, group="H5",
       why="The Image metadata view a resolution step works with was fixed by the top-level Targets check "
           "of this cycle.")
helper("H5_UsedSnapshotUnique", '''
  "All x c sv1 lst1 sv2 lst2 #u #w.
       UsedSnapshot(x, c, 'Image', 'all_vehicles', sv1, lst1) @ #u
     & UsedSnapshot(x, c, 'Image', 'all_vehicles', sv2, lst2) @ #w
     ==> #u = #w & lst1 = lst2"''', uses=["H0_UniqueHandle", "H5_Rank"], group="H5",
       why="An ECU accepts at most one Image Snapshot per update cycle, with one metadata-version list.")
helper("H5_IcSnapshot", '''
  "All eh x c td lst top delA delB #a.
       Obs_IcSet(eh, x, c, td, <lst, top, delA, delB>) @ #a
     ==> Ex sv #u. UsedSnapshot(x, c, 'Image', 'all_vehicles', sv, lst) @ #u & #u < #a"''',
       uses=["H0_Link_Pc"], group="H5",
       why="The Snapshot version list fixed at Image top-level Targets verification (H18) is the one accepted "
           "by the Image Snapshot step of the same cycle.")
helper("H5_Pass2", '''
  "All eh x c td rec tgt #i. Obs_Res(eh, x, c, td, rec, 'ret_P2', tgt) @ #i
     ==> Ex #m. Obs_Pass2Start(eh, x, c, td) @ #m & #m < #i"''', ind=True, group="H5",
       why="The Primary resolves the Secondary's image only after it matched its own image.")
helper("H5_ExpireChecked", '''
  "All x c repo role v e #u. Expire(x, c, repo, role, v, e) @ #u
     ==> Ex t #a. AcceptTime(x, c, t) @ #a & #a < #u & t << e"''', uses=["H5_CycleTime", "H5_CycleTD"], group="H5",
       why="Every expiry check of a cycle compares against the time accepted in that cycle.")
helper("H5_InstallResolved", '''
  "All vin x c rec #i. Install(vin, x, 'full', c, rec) @ #i
     ==> Ex tgt role #r. ImageMetadataResolved(x, c, tgt, rec, role) @ #r & #r < #i"''', uses=["H5_Pass2"],
       group="H5", why="A full-verification install is preceded by the resolution of that image record.")
helper("H5_DistributeResolved", '''
  "All vin p s rec #i. PrimaryDistributeImage(vin, p, s, rec) @ #i
     ==> Ex c role fn hh hw rc #r. rec = <fn, hh, <hw, rc>>
       & ImageMetadataResolved(p, c, s, <fn, hh, <hw, rc>>, role) @ #r & #r < #i"''', group="H5",
       why="The Primary distributes only a proper image record <name, hash, <hardware, counter>> it resolved.")
AUTH_USES = ["H3_RootKeys", "H3_RepoKeysOrigin", "H3_RepoKeysPrev", "H1_KU_RepoKey", "H3_KeyCreatedOnce"]
helper("H5_DirectorAuthorized", '''
  "All eh x c t ltv pkT rP eP encP rS eS encS #a.
       Obs_DtvSet(eh, x, c, <t, ltv, pkT, <rP, <eP, encP>>, <rS, <eS, encS>>>) @ #a
     ==> (Ex vin #p #q. AuthorizeImage('Director', vin, eP, rP) @ #p & #p < #a
                      & AuthorizeImage('Director', vin, eS, rS) @ #q & #q < #a)
       | (Ex #k. CompromiseRepo('Director') @ #k & #k < #a)"''', uses=["H2_ReadDirRoot"] + AUTH_USES, group="H5",
       why="The Director Targets view accepted by a full-verification ECU lists two records the Director "
           "authorised for one vehicle, unless the Director was compromised before.")
helper("H5_DirectorAuthorized_Dist", '''
  "All eh x c t ltv pkT slotP rS eS encS #a.
       Obs_DtvSet(eh, x, c, <t, ltv, pkT, slotP, <rS, <eS, encS>>>) @ #a
     ==> (Ex vin rX #p #q. AuthorizeImage('Director', vin, x, rX) @ #p & #p < #a
                        & AuthorizeImage('Director', vin, eS, rS) @ #q & #q < #a)
       | (Ex #k. CompromiseRepo('Director') @ #k & #k < #a)"''', uses=["H2_ReadDirRoot"] + AUTH_USES, group="H5",
       why="Form of H5_DirectorAuthorized with an unexpanded Primary slot, matching K02_Primary_SendToSecondary "
           "for Sec_PrimaryForwardIntegrity.")
helper("H5_ImageAuthorized", '''
  "All x c tgt fn hh hw rc role #r. ImageMetadataResolved(x, c, tgt, <fn, hh, <hw, rc>>, role) @ #r
     ==> (Ex ro #b. AuthorizeImage('Image', ro, 'any_ecu', <fn, hh, <hw, rc>>) @ #b & #b < #r)
       | (Ex #k. CompromiseRepo('Image') @ #k & #k < #r)"''',
       uses=["H5_CycleIc", "H2_ReadImgRoot", "H1_KU_DelegKey"] + AUTH_USES, group="H5",
       why="A resolved image record (a proper record <name, hash, <hardware, counter>>) was authorised by a "
           "role of the Image repository, unless the Image repository was compromised before.  The "
           "restriction to proper records matters: a compromised Director can list the placeholder "
           "<'none','none'>, which J03 'resolves' against the empty slot of an honest top-level Targets file.")

# ------------------------------------------------------------------------------------------ H4 store monotonicity
BASE = ["H0_EcuOrigin", "H0_CreatedOnce"]
helper("H4_RcOwn", chain("Obs_RcOwnStore", ["eh", "o1"], ["eh", "o2"], le("o1", "o2")),
       uses=["H0_Link_RcOwn", "H0_Fun_RcOwn"] + BASE, ind=True, group="H4",
       why="The own release-counter floor of an ECU never decreases.")
RA = ["eh", "v1", "a1", "b1", "c1", "d1", "e1"]
RB = ["eh", "v2", "a2", "b2", "c2", "d2", "e2"]
helper("H4_DirRootVer", chain("Obs_DirRootStore", RA, RB, le("v1", "v2")), uses=["H0_Link_DirRoot", "H0_Fun_DirRoot"] + BASE,
       ind=True, group="H4", why="The trusted Director Root version of an ECU never decreases.")
helper("H4_ImgRootVer", chain("Obs_ImgRootStore", RA, RB, le("v1", "v2")), uses=["H0_Link_ImgRoot", "H0_Fun_ImgRoot"] + BASE,
       ind=True, group="H4", why="The trusted Image Root version of an ECU never decreases.")
helper("H4_ImgTgVer", chain("Obs_ImgTgVerStore", ["eh", "v1"], ["eh", "v2"], le("v1", "v2")),
       uses=["H0_Link_ImgTgVer", "H0_Fun_ImgTgVer"] + BASE, ind=True, group="H4",
       why="The Image top-level Targets baseline never decreases.")
helper("H4_DelAVer", chain("Obs_DelAVerStore", ["eh", "v1"], ["eh", "v2"], le("v1", "v2")),
       uses=["H0_Link_DelAVer", "H0_Fun_DelAVer"] + BASE, ind=True, group="H4", why="The delegated role A baseline never decreases.")
helper("H4_DelBVer", chain("Obs_DelBVerStore", ["eh", "v1", "w1"], ["eh", "v2", "w2"],
                           "%s & %s" % (le("v1", "v2"), le("w1", "w2"))),
       uses=["H0_Link_DelBVer", "H0_Fun_DelBVer"] + BASE, ind=True, group="H4",
       why="The delegated role B1 and B2 baselines never decrease.")
for repo, st in [("Director", "DirTsSn"), ("Image", "ImgTsSn")]:
    helper("H4_%s" % st, '''
  "All eh t1 s1 n1 l1 t2 s2 n2 l2 #i #j.
       Obs_%(st)sStore(eh, t1, s1, n1, l1) @ #i & Obs_%(st)sStore(eh, t2, s2, n2, l2) @ #j
     ==> (#i < #j & ( (%(t)s & %(s)s)
                    | (Ex #d. Obs_TsSnReset(eh, '%(repo)s') @ #d & #i < #d & (#d < #j | #d = #j)) ))
       | #j < #i | #i = #j"''' % dict(st=st, repo=repo, t=le("t1", "t2"), s=le("s1", "s2")),
           uses=["H0_Link_" + st, "H0_Fun_" + st] + BASE, ind=True, group="H4",
           why="The %s Timestamp and Snapshot baselines never decrease, except across a Root update that "
               "rotates the Timestamp or Snapshot key (which resets them, Standard 5.4.4.3 step 4)." % repo)
# Round 4 (review finding C2).  The Director Targets version is checked in phase 'dTg' (H08/H09) or 'pTg' (K06)
# and written at install (K03-K05, K07, K08).  Round 3 proved the stability in between in ONE lemma that saw
# the link lemma at every read; its search walked back through the whole write history of the store
# (DIAGNOSIS_AND_CHANGELOG.md).  The argument is split here so that no proof needs more than one link step:
#   H5_DtvSetWrites      the check step itself writes the baseline unchanged, and the baseline <= checked version;
#   H5_DtgNoWrite        no step strictly between the check and a later step of the same cycle writes it
#                        (H5_Contig puts such a step into the cycle, H5_Rank then excludes every writing rule);
#   H5_DirTgVerStable    the value read at install was written at the check step or strictly after it (link
#                        lemma at the install only), so it is the checked baseline;
#   the same three for the partial-verification Secondary, whose check (K06) is the step right before the install.
helper("H5_DtvSetWrites", '''
  "All eh x c t ltv r #a. Obs_DtvSet(eh, x, c, <t, ltv, r>) @ #a
     ==> Ex tgv. Obs_DirTgVerStore(eh, tgv) @ #a & (tgv = ltv | tgv << ltv)"''', group="H5",
       why="The Director Targets check of a cycle leaves the baseline unchanged, and the baseline is not above "
           "the version it accepted (the check's own LessEq).")
helper("H5_DtgNoWrite", '''
  "All eh x c dd b ie vv #a #w #i.
       Obs_DtvSet(eh, x, c, dd) @ #a & Obs_DirTgVerStore(eh, b) @ #w
     & Obs_CycleTD(eh, x, c, ie) @ #i & Obs_ReadDirTgVer(eh, vv) @ #i
     & #a < #w & #w < #i
     ==> F"''', uses=["H5_Contig", "H5_Rank"] + BASE, group="H5",
       why="Between the Director Targets check of a cycle and the install of the same cycle (the only steps "
           "with an Image-phase view that read the baseline) no step touches the Director Targets baseline: such a "
           "step is a step of this cycle (H5_Contig), and every rule that touches the baseline has a phase rank "
           "that contradicts H5_Rank.")
helper("H5_DirTgVerStable", '''
  "All eh x c t ltv pkT sP sS v #i.
       Obs_CycleTD(eh, x, c, <t, ltv, pkT, sP, sS>) @ #i & Obs_ReadDirTgVer(eh, v) @ #i
     ==> (v = ltv | v << ltv)"''',
       uses=["H5_CycleTD", "H5_DtvSetWrites", "H5_DtgNoWrite", "H0_Link_DirTgVer", "H0_Fun_DirTgVer"], group="H5",
       why="When a full-verification ECU installs, the Director Targets baseline is still the one the "
           "Director Targets check of this cycle compared against (nothing writes it in between).")
helper("H5_PImgOrigin", '''
  "All eh x c t v pkT r #i. Obs_PcIn(eh, x, c, 'pImg', <t, v, pkT, r>) @ #i
     ==> Ex vP o #a. Obs_PcOut(eh, x, c, 'pImg', <t, v, pkT, r>, o) @ #a & Obs_DirTgVerStore(eh, vP) @ #a
                   & (vP = v | vP << v) & #a < #i"''', group="H5",
       why="A partial-verification Secondary's image step comes after the Director Targets check that produced its "
           "program counter (K06, the only rule that outputs phase 'pImg'); that check left the baseline unchanged "
           "and not above the accepted version.")
helper("H5_DtgNoWritePartial", '''
  "All eh x c d o b d2 vP #a #w #i.
       Obs_PcOut(eh, x, c, 'pImg', d, o) @ #a & Obs_DirTgVerStore(eh, b) @ #w
     & Obs_PcIn(eh, x, c, 'pImg', d2) @ #i & Obs_ReadDirTgVer(eh, vP) @ #i
     & #a < #w & #w < #i
     ==> F"''', uses=["H5_Contig", "H5_Rank"] + BASE, group="H5",
       why="Between the partial Secondary's Director Targets check and its install no step touches the baseline.")
helper("H5_DirTgVerStablePartial", '''
  "All eh x c t v pkT r o #i.
       Obs_PcIn(eh, x, c, 'pImg', <t, v, pkT, r>) @ #i & Obs_ReadDirTgVer(eh, o) @ #i
     ==> (o = v | o << v)"''',
       uses=["H5_PImgOrigin", "H5_DtgNoWritePartial", "H0_Link_DirTgVer", "H0_Fun_DirTgVer"], group="H5",
       why="When a partial-verification Secondary installs, the baseline is still the one its Director Targets "
           "check compared against.")
helper("H4_DirTgVerStep", '''
  "All eh o n #i. Obs_ReadDirTgVer(eh, o) @ #i & Obs_DirTgVerStore(eh, n) @ #i ==> (o = n | o << n)"''',
       uses=["H5_DirTgVerStable", "H5_DirTgVerStablePartial"], group="H4",
       why="No single step lowers the Director Targets baseline (the check steps leave it unchanged, H10 checks "
           "and writes in one step, the installs write the version the stability lemmas bound).")
helper("H4_DirTgVer", chain("Obs_DirTgVerStore", ["eh", "v1"], ["eh", "v2"], le("v1", "v2")),
       uses=["H4_DirTgVerStep", "H0_Link_DirTgVer", "H0_Fun_DirTgVer"] + BASE, ind=True, group="H4",
       why="The Director Targets baseline never decreases.")

# ------------------------------------------------------------------------------------------ H6 version reports
RP = "<'ecu_version_report', x, inst, ind, t, n>"
REP = "<%s, <pk(k), sign(%s, k)>>" % (RP, RP)
OWN = '''
  "All eh x inst ind t n k #i. %s(eh, %s) @ #i
     ==> Ex #s. EcuSentReport(x, n, inst, ind) @ #s & %s"'''
PEER = '''
  "All eh x inst ind t n k #i. %s(eh, %s) @ #i
     ==> (Ex #s. EcuSentReport(x, n, inst, ind) @ #s & %s)
       | (Ex #l. KU(sign(%s, k)) @ #l & #l < #i)"'''
helper("H6_OwnReportStore", OWN % ("Obs_OwnReportStore", REP, "(#s < #i | #s = #i)"), uses=["H0_Link_OwnReport"],
       ind=True, group="H6",
       why="Store-write invariant: the Primary's stored own report was produced by a report step.")
helper("H6_ReadOwnReport", OWN % ("Obs_ReadOwnReport", REP, "#s < #i"),
       uses=["H0_Link_OwnReport", "H6_OwnReportStore"], group="H6",
       why="Store-read corollary of H6_OwnReportStore.")
helper("H6_PeerReportStore", PEER % ("Obs_PeerReportStore", REP, "(#s < #i | #s = #i)", RP),
       uses=["H0_Link_PeerReport"], ind=True, group="H6",
       why="Store-write invariant: the stored Secondary report was produced by a report step, or the "
           "adversary knew its signature before the Primary stored it.")
helper("H6_ReadPeerReport", PEER % ("Obs_ReadPeerReport", REP, "#s < #i", RP),
       uses=["H0_Link_PeerReport", "H6_PeerReportStore"], group="H6",
       why="Store-read corollary of H6_PeerReportStore.")
helper("H1_Sig_Report", '''
  "All x inst ind t n k #i. KU(sign(%s, k)) @ #i
     ==> (Ex #s. EcuSentReport(x, n, inst, ind) @ #s & #s < #i)
       | (Ex #l. KU(k) @ #l & #l < #i)"''' % RP, uses=["H6_ReadOwnReport", "H6_ReadPeerReport"], ind=True,
       group="H6",
       why="Signature origin for ECU version reports, including the reports a Primary relays in its "
           "manifest.")

# ------------------------------------------------------------------------------------------ I3 (round 4, finding C5)
# The phase invariant the refactoring argument relies on for H10 and K06 (DOCS/REFACTORING_EQUIVALENCE.md,
# invariant I3): only an ECU created as a partial-verification Secondary is ever in phase 'pTg' or 'pImg',
# and only an ECU created as a Primary or a full-verification Secondary is ever in a full-verification phase.
FULL_PHASES = ["dRoot", "dTs", "dSn", "dTg", "iRoot", "iTs", "iSn", "iTg", "match", "res_top", "res_found",
               "res_delA", "res_delB", "dist", "inst_P"]
PARTIAL_PHASES = ["pTg", "pImg"]
FULL_KIND = ("(Ex vin p m #k. Obs_EcuCreated(eh, x, vin) @ #k & VehicleProvisioned(vin, x, p, m) @ #k)\n"
             "     | (Ex vin p #k. Obs_EcuCreated(eh, x, vin) @ #k & VehicleProvisioned(vin, p, x, 'full') @ #k)")
PARTIAL_KIND = "(Ex vin p #k. Obs_EcuCreated(eh, x, vin) @ #k & VehicleProvisioned(vin, p, x, 'partial') @ #k)"


def phase_set(ph):
    return "(" + " | ".join("ph = '%s'" % p for p in ph) + ")"


helper("I3_FullPhases", '''
  "All eh x c ph d o #i. Obs_PcOut(eh, x, c, ph, d, o) @ #i & %s
     ==> %s"''' % (phase_set(FULL_PHASES), FULL_KIND), uses=["H0_Link_Pc"], ind=True, group="I3",
       why="Invariant I3, full side: an ECU in a full-verification phase was provisioned as a Primary or as a "
           "full-verification Secondary.")
helper("I3_PartialPhases", '''
  "All eh x c ph d o #i. Obs_PcOut(eh, x, c, ph, d, o) @ #i & %s
     ==> %s"''' % (phase_set(PARTIAL_PHASES), PARTIAL_KIND), uses=["H0_Link_Pc"], ind=True, group="I3",
       why="Invariant I3, partial side: an ECU in phase 'pTg' or 'pImg' was provisioned as a partial-verification "
           "Secondary.")

HELPER_NAMES = [h["name"] for h in H]

# ------------------------------------------------------------------------------------------ invariants (round 4)
# Machine-checked forms of the invariants I1-I3 of DOCS/REFACTORING_EQUIVALENCE.md.  Not [reuse]: nothing
# depends on them; they are verification targets of their own (plan ids si_*/fi_*).
INV = OrderedDict()


def invariant(name, formula, uses=(), why=""):
    INV[name] = dict(name=name, formula=formula.strip(), uses=list(uses), why=why)


LINK_STORES = [st for st, n in LINKED] + [st for st, n in LINKED_R4]
STORE_ARITY = dict(LINKED + LINKED_R4)
invariant("I1_PcSingle", '''
  "All eh x c ph d x2 c2 ph2 d2 o2 #j #k.
       Obs_PcIn(eh, x, c, ph, d) @ #j & Obs_PcOut(eh, x2, c2, ph2, d2, o2) @ #k & #k < #j
     ==> Ex o #p. Obs_PcOut(eh, x, c, ph, d, o) @ #p & (#k < #p | #k = #p) & #p < #j"''',
          uses=["H0_Link_Pc"],
          why="I1 for the program counter: the counter a step consumes was produced no earlier than any counter "
              "of the same ECU produced before that step.  So at any time an ECU has one live EcuPc fact.")


def _store_single(st, n):
    a = " ".join("a%d" % k for k in range(1, n + 1)); b = " ".join("b%d" % k for k in range(1, n + 1))
    ac = ", ".join("a%d" % k for k in range(1, n + 1)); bc = ", ".join("b%d" % k for k in range(1, n + 1))
    return ("(All eh %s %s #j #k. Obs_Read%s(eh, %s) @ #j & Obs_%sStore(eh, %s) @ #k & #k < #j\n"
            "      ==> Ex #p. Obs_%sStore(eh, %s) @ #p & (#k < #p | #k = #p) & #p < #j)" % (a, b, st, ac, st, bc, st, ac))


invariant("I1_StoresSingle", '\n  "' + "\n & ".join(_store_single(st, STORE_ARITY[st]) for st in LINK_STORES) + '"',
          uses=["H0_Link_" + st for st in LINK_STORES],
          why="I1 for the %d stores: what a step reads from a store was written no earlier than any earlier write "
              "of that store of the same ECU.  So at any time an ECU has one live fact per store." % len(LINK_STORES))
invariant("I3_DtgIsFull", '''
  "All eh x c d #i. Obs_PcIn(eh, x, c, 'dTg', d) @ #i
     ==> %s"''' % FULL_KIND, uses=["I3_FullPhases"],
          why="The case of I3 that rule H10 relies on: only a Primary or a full-verification Secondary reaches the "
              "Director Targets check of the full verification.")
invariant("I3_PtgIsPartial", '''
  "All eh x c d #i. Obs_PcIn(eh, x, c, 'pTg', d) @ #i
     ==> %s"''' % PARTIAL_KIND, uses=["I3_PartialPhases"],
          why="The case of I3 that rule K06 relies on: only a partial-verification Secondary reaches phase 'pTg'.")
# I2 (natural-number positions of every store) is generated from the rules in insert_lemmas()

# ------------------------------------------------------------------------------------------ original lemmas
INSTALL = ["H5_CycleTD", "H5_DirectorAuthorized", "H0_AuthorizedVin", "H5_InstallResolved", "H5_ImageAuthorized"]
TARGETS = OrderedDict([
    ("Sec_InstallIntegrity", dict(uses=INSTALL, expect="verified")),
    ("Sec_CompromiseResilience", dict(uses=INSTALL, expect="verified")),
    ("Sec_NoRollback", dict(uses=["H0_UniqueHandle", "H4_DirRootVer", "H4_ImgRootVer", "H4_DirTsSn", "H4_ImgTsSn",
                                  "H4_DirTgVer", "H4_ImgTgVer", "H4_DelAVer", "H4_DelBVer"], expect="verified")),
    ("Sec_NoImageRollback", dict(uses=["H0_UniqueHandle", "H4_RcOwn"], expect="verified")),
    ("Sec_NoFreeze", dict(uses=[], expect="falsified")),
    ("Sec_NoFreeze_CheckedInCycle", dict(uses=["H5_ExpireChecked", "H5_AcceptTimeUnique"], expect="verified")),
    ("Sec_NoMixAndMatch", dict(uses=["H0_UniqueHandle", "H5_Rank", "H2_ReadImgRoot", "H2_ReadDirRoot",
                                     "H2_ReadImgSnapshot", "H3_RootKeys", "H3_RepoKeysOrigin", "H3_RepoKeysPrev",
                                     "H1_KU_RepoKey", "H3_KeyCreatedOnce"], expect="verified")),
    ("Obs_DirectorSnapshotVehicleBinding", dict(uses=[], expect="falsified")),
    ("Sec_DirectorControlsPartial", dict(uses=[], expect="falsified")),
    ("Sec_DirectorControlsPartial_HonestDirector",
     dict(uses=["H2_ReadDirRoot", "H0_AuthorizedVin"] + AUTH_USES, expect="verified")),
    ("Sec_FastForwardRecovery", dict(uses=["H0_UniqueHandle", "H2_ReadDirRoot", "H2_DirRootStore", "H2_ReadImgRoot",
                                           "H2_ImgRootStore", "H4_DirRootVer", "H4_ImgRootVer", "H3_RootVersionUnique",
                                           "H3_NoOldRootTsKey", "H3_NoOldRootSnKey"],
                                     expect="verified")),
    ("Sec_ImageConfidentiality", dict(uses=[], expect="verified")),
    ("Sec_VersionReportAuthenticity", dict(uses=["H1_Sig_Report", "H1_KU_EcuKey"], expect="verified")),
    ("Sec_PrimaryForwardIntegrity", dict(uses=["H5_CycleTD", "H5_DirectorAuthorized_Dist", "H0_AuthorizedVin",
                                               "H5_DistributeResolved", "H5_ImageAuthorized"], expect="verified")),
])



# Round 5 additional security theorems on the Standard-faithful split-ECU model (R4-M2, R4-m10):
# appended after the 24 original lemmas (which stay character-identical to base).
SPLIT_NEW = OrderedDict([
    ("Sec_NoMixAndMatch_JointTargets", dict(formula='''
  "All vin x m c rec sv tv rA va rB1 vb1 rB2 vb2 role v e #i #u #t.
       Install(vin, x, m, c, rec) @ #i
     & UsedSnapshot(x, c, 'Image', 'all_vehicles', sv, <<'targets_file', tv>, <rA, va>, <rB1, vb1>, <rB2, vb2>>) @ #u
     & Expire(x, c, 'Image', role, v, e) @ #t
     ==> role = 'Root' | role = 'Timestamp' | role = 'Snapshot'
       | (role = 'Targets' & v = tv) | (role = rA & v = va) | (role = rB1 & v = vb1) | (role = rB2 & v = vb2)"''',
        uses=["H0_UniqueHandle", "H5_UsedSnapshotUnique", "H5_IcSnapshot", "H5_CycleIc"], expect="verified",
        why="Finding F5 / R4-M2 on the Standard-faithful split-ECU model: every Image Targets file checked in an "
            "installing cycle has the exact version listed by that cycle's Snapshot.")),
    ("Sec_FastForwardRecovery_RootKeyOnly", dict(formula='''
  "(All x r tsO tsN snO snN v #rot #t.
       TsSnRotation(x, r, tsO, tsN, snO, snN) @ #rot
     & TrustMetadata(x, r, 'Timestamp', v, tsO) @ #t
     & #rot < #t & not (tsO = tsN)
     ==> (Ex rk #a #c. RepoKeyCreated(r, 'Root', rk) @ #a & CompromiseKey(r, 'Root', pk(rk)) @ #c & #c < #t))
 & (All x r tsO tsN snO snN v #rot #t.
       TsSnRotation(x, r, tsO, tsN, snO, snN) @ #rot
     & TrustMetadata(x, r, 'Snapshot', v, snO) @ #t
     & #rot < #t & not (snO = snN)
     ==> (Ex rk #a #c. RepoKeyCreated(r, 'Root', rk) @ #a & CompromiseKey(r, 'Root', pk(rk)) @ #c & #c < #t))"''',
        uses=["H0_UniqueHandle", "H2_ReadDirRoot", "H2_DirRootStore", "H2_ReadImgRoot", "H2_ImgRootStore",
              "H4_DirRootVer", "H4_ImgRootVer", "H3_RootVersionUnique", "H3_NoOldRootTsKey", "H3_NoOldRootSnKey"],
        expect="verified",
        why="Round 5 (review finding R4-m10): N2-immune form of Sec_FastForwardRecovery on the Standard-faithful "
            "split-ECU model, restricting the exemption to genuine Root keys (RepoKeyCreated(r, 'Root', rk)) so "
            "a delegated role accidentally named 'Root' cannot satisfy the exemption.")),
])

def attrs(uses, earlier, base=()):
    a = list(base)
    for n in earlier:
        if n not in uses:
            a.append("hide_lemma=" + n)
    return a


def render_helper(h, earlier):
    for u in h["uses"]:
        assert u in earlier, "%s uses %s, which is not defined before it" % (h["name"], u)
    a = attrs(h["uses"], earlier, ["reuse"] + (["use_induction"] if h["ind"] else []))
    out = ["/* %s: %s" % (h["name"], h["why"])]
    out.append("   Uses: %s. */" % (", ".join(h["uses"]) or "no helper"))
    head = "lemma %s [%s]:" % (h["name"], ", ".join(a))
    out.append(wrap_head(head))
    out.append("  " + h["formula"])
    return "\n".join(out)


def wrap_head(head, width=110):
    if len(head) <= width:
        return head
    name, rest = head.split(" [", 1)
    items = rest[:-2].split(", ")
    lines, cur = [], name + " ["
    for n, it in enumerate(items):
        piece = it + (", " if n < len(items) - 1 else "]:")
        if len(cur) + len(piece) > width:
            lines.append(cur.rstrip())
            cur = "      " + piece
        else:
            cur += piece
    lines.append(cur)
    return "\n".join(lines)


def nat_positions(res):
    """store -> argument positions (1-based, after the handle) that some rule reads with a natural-number
    pattern.  A write of anything else there would make that read impossible; I2 states that no write does."""
    import spthy_tools as T
    pos = OrderedDict()
    lines = res.split("\n")
    for name, a, b in T.rule_spans(lines):
        r = T.parse_rule("\n".join(lines[a:b + 1]))
        for f in r.prems:
            fa = T.fact_args(T.expand(f, r.lets))
            if not fa or not fa[0].startswith("Ecu") or fa[0] in ("EcuPc",):
                continue
            st = fa[0][3:]
            if st not in STORE_ARITY:
                continue
            for k, arg in enumerate(fa[1][1:], 1):
                if arg.strip().startswith("%"):
                    pos.setdefault(st, set()).add(k)
    return OrderedDict((st, sorted(pos[st])) for st in LINK_STORES if st in pos)


def invariant_i2(res):
    parts = []
    for st, ks in nat_positions(res).items():
        n = STORE_ARITY[st]
        a = ["a%d" % k for k in range(1, n + 1)]
        b = [("%%n%d" % k) if k in ks else "a%d" % k for k in range(1, n + 1)]
        parts.append("(All eh %s #i. Obs_%sStore(eh, %s) @ #i\n      ==> Ex %s. Obs_%sStore(eh, %s) @ #i)"
                     % (" ".join(a), st, ", ".join(a), " ".join("%%n%d" % k for k in ks), st, ", ".join(b)))
    return dict(name="I2_NatStores", formula='"' + "\n & ".join(parts) + '"', uses=[], ind=True,
                why="I2: every value a step writes to a store position that some rule reads with a natural-number pattern "
                    "is a natural number (positions generated from the rules: %s)." % "; ".join(
                        "%s %s" % (st, ",".join(map(str, ks))) for st, ks in nat_positions(res).items()))


def invariant_block(res, helper_names):
    out = ["/* " + BAR,
           " *  10e. REFACTORING INVARIANTS I1-I3  (round 4, review finding C5; all-traces, not [reuse])",
           " *  DOCS/REFACTORING_EQUIVALENCE.md section 3 states I1-I3 for the original model and argues that the",
           " *  same properties of the split stores carry over.  These lemmas prove them for THIS model's stores.",
           " * " + BAR + " */", ""]
    items = list(INV.values())
    items.insert(2, invariant_i2(res))
    for t in items:
        for u in t["uses"]:
            assert u in helper_names, (t["name"], u)
        a = attrs(t["uses"], helper_names, ["use_induction"] if t.get("ind") else [])
        head = wrap_head("lemma %s%s:" % (t["name"], (" [%s]" % ", ".join(a)) if a else ""))
        out.append("/* %s: %s\n   Uses: %s. */\n%s\n  %s" % (t["name"], t["why"], ", ".join(t["uses"]) or "no helper",
                                                          head, t["formula"].strip()))
        out.append("")
    return "\n".join(out) + "\n"


INV_NAMES = list(INV) + ["I2_NatStores"]


def transitive(name):
    table = dict((h["name"], h["uses"]) for h in H)
    table.update((k, v["uses"]) for k, v in TARGETS.items())
    table.update((k, v["uses"]) for k, v in SPLIT_NEW.items())
    table.update((k, v["uses"]) for k, v in INV.items())
    seen, todo = [], list(table.get(name, []))
    while todo:
        n = todo.pop(0)
        if n not in seen:
            seen.append(n)
            todo.extend(table.get(n, []))
    return seen


def deps_tsv():
    rows = ["# lemma\tkind\texpect\tdirect helpers (visible in its proof)\tall helpers it rests on"]
    for h in H:
        rows.append("%s\thelper\tverified\t%s\t%s" % (h["name"], ",".join(h["uses"]) or "-",
                                                      ",".join(transitive(h["name"])) or "-"))
    for k, v in list(TARGETS.items()) + list(SPLIT_NEW.items()):
        rows.append("%s\ttarget\t%s\t%s\t%s" % (k, v["expect"], ",".join(v["uses"]) or "-",
                                                ",".join(transitive(k)) or "-"))
    for k in INV_NAMES:
        u = INV[k]["uses"] if k in INV else []
        rows.append("%s\tinvariant\tverified\t%s\t%s" % (k, ",".join(u) or "-", ",".join(transitive(k)) or "-"))
    return "\n".join(rows) + "\n"


BAR = "=" * 93


SPLIT_ATTACKS = ["Attack_Freeze_CachedImageSnapshot", "Attack_CrossVehicle_DirectorSnapshot",
                 "Attack_PartialInstall_DirectorCompromise"]


def r4_exists_block():
    """Round-4 exists-trace lemmas of the split model: rule witnesses (finding C5), the two-install witness
    (finding C22) and the guided freeze and H16 traces (findings C3, C5)."""
    import lemmas_r4 as R
    return R.witness_block(R.SPLIT_WITNESSES,
                           "10c'. RULE WITNESSES AND NON-VACUITY ON THE SPLIT RULES  (round 4; exists-trace)",
                           [R.H16_G, R.TWO_INSTALLS, R.UPGRADE_SAME_ECU, R.H04_HONEST, R.FFR_EXEMPTION, R.CROSS_VEH_SAME_VER, R.FREEZE_G])


SPLIT_R4_EXISTS = None      # filled below (names, for the plan)


def attack_block():
    """The three counterexample traces for the lemmas that are expected to be falsified, as
    exists-trace lemmas (placed before every [reuse] lemma, so none is visible to them)."""
    import lemmas_aw as AW
    out = ["/* " + BAR,
           " *  10c. COUNTEREXAMPLES AS TRACES  (exists-trace; same statements as in",
           " *  uptane_2_1_0_attacks_and_witnesses.spthy, here on the split-ECU rules).  They refute",
           " *  Sec_NoFreeze (conjunct 2), Obs_DirectorSnapshotVehicleBinding and Sec_DirectorControlsPartial.",
           " * " + BAR + " */", ""]
    for l in AW.ATTACKS:
        if l["name"] in SPLIT_ATTACKS:
            items = list(l["core"]) + [(c[1] if isinstance(c, tuple) else AW.C[c]) for c in l["conj"]]
            txt = ["/* %s */" % l["comment"], 'lemma %s [heuristic=O "oracle.py"]:' % l["name"], "  exists-trace",
                   '  "Ex %s.' % l["ex"]]
            for n, it in enumerate(items):
                txt.append(("       " if n == 0 else "     & ") + it)
            txt[-1] += '"'
            out.append("\n".join(txt))
            out.append("")
    return "\n".join(out) + "\n"


def insert_lemmas(res, extra_targets=None):
    """Insert the helper block before the first original security lemma and scope the originals."""
    m0 = re.search(r"^lemma Aux_TimeKeySecrecy\b", res, re.M)
    cut0 = res.rfind("\n/* ====", 0, m0.start()) + 1
    res = res[:cut0] + attack_block() + r4_exists_block() + res[cut0:]
    targets = OrderedDict(TARGETS)
    if extra_targets:
        targets.update(extra_targets)
    blk = ["/* " + BAR,
           " *  10d. HELPER LEMMAS H0-H6  (all-traces, [reuse]; third campaign, Track 4)",
           " *  Every lemma states its purpose and the helpers it may use.  All other helpers are hidden from",
           " *  its proof by [hide_lemma=...], so a proof never depends on a lemma that is not listed.",
           " *  A [reuse] lemma is assumed by later proofs whether or not it has been proved: a result for a",
           " *  security lemma counts only together with 'verified' for every helper it rests on",
           " *  (DOCS/LEMMA_DEPENDENCIES.md lists them; PROOF_STATUS.md checks this after a campaign).",
           " * " + BAR + " */", ""]
    earlier = []
    for h in H:
        blk.append(render_helper(h, earlier))
        blk.append("")
        earlier.append(h["name"])
    block = "\n".join(blk) + "\n"

    m = re.search(r"^lemma Sec_InstallIntegrity\b", res, re.M)
    assert m
    cut = res.rfind("\n/*", 0, m.start()) + 1          # keep the lemma's own comment with the lemma
    res = res[:cut] + block + invariant_block(res, HELPER_NAMES) + res[cut:]

    for name, t in targets.items():
        mm = re.search(r"^lemma %s( \[[^\]]*\])?:" % re.escape(name), res, re.M)
        assert mm, name
        old = mm.group(1)
        base = [x.strip() for x in old.strip()[1:-1].split(",")] if old else []
        for u in t["uses"]:
            assert u in HELPER_NAMES, (name, u)
        a = attrs(t["uses"], HELPER_NAMES, base)
        head = "lemma %s%s:" % (name, (" [%s]" % ", ".join(a)) if a else "")
        res = res[:mm.start()] + wrap_head(head) + res[mm.end():]
    if not extra_targets:
        sblk = ["/* " + BAR,
                " *  11b. ADDITIONAL STANDARD-MODEL THEOREMS  (round 5, review findings R4-M2 and R4-m10)",
                " * " + BAR + " */", ""]
        for name, t_ in SPLIT_NEW.items():
            for u in t_["uses"]:
                assert u in HELPER_NAMES, (name, u)
            a = attrs(t_["uses"], HELPER_NAMES)
            head = wrap_head("lemma %s%s:" % (name, (" [%s]" % ", ".join(a)) if a else ""))
            sblk.append("/* %s: %s\n   Uses: %s. */\n%s\n%s" % (name, t_["why"], ", ".join(t_["uses"]) or "no helper", head, t_["formula"].strip("\n")))
            sblk.append("")
        end = res.rstrip().rfind("\nend")
        assert res.rstrip().endswith("end")
        res = res[:end] + "\n" + "\n".join(sblk) + "\nend\n"
    return res


# ------------------------------------------------------------------------------------------ oracle strategy
# What a lemma's proof needs from models/oracle.py.  tools/gen/gen_oracle_tables.py turns this table, the
# lemma's quantifier and whether it is a helper into the oracle's LEMMA_PROFILE table; the oracle code itself
# names no lemma (review finding C9).
#   defer        timepoints whose action is needed only as a fact: it is not resolved early
#   pc_regress   program-counter lemma: an action at a step a helper introduced is left alone unless that step
#                produced exactly the program counter the lemma's own step consumes (round 4: decided by
#                content; round 3 decided it by the node's name and lost H5_Rank and H5_Contig)
#   crypto       a helper whose argument is about keys and signatures
#   target       the fact whose premise at the lemma's own step is resolved first
#   report       signatures of ECU reports and manifests matter to this lemma
#   identity_first  two open premises of one persistent fact that agree on an identity argument are solved first
#   defer_history   key-creation and key-state provenance actions at a helper's step are solved last
#   bind_first      a security theorem's own configuration premises (ECU, vehicle) are solved before helper actions
#   own_steps_only  an action at a step no part of the statement names is solved last (it is never needed)
# The round-4 flags are set only for the lemmas that had no verdict in round 3 and for new lemmas.  Every lemma
# proved in round 3 keeps its round-3 ranking (tools/pretest/pretest_oracle_replay.py checks this on the
# recorded proof searches).
ORACLE = {}
for _n in ("H3_RepoVersion", "H3_TsKeyHistory", "H3_SnKeyHistory", "H3_RootReleaseStrict", "H4_RcOwn", "H4_DirRootVer",
           "H4_ImgRootVer", "H4_ImgTgVer", "H4_DelAVer", "H4_DelBVer", "H4_DirTsSn", "H4_ImgTsSn", "H4_DirTgVer"):
    ORACLE[_n] = dict(defer=("i",))
ORACLE["H5_Rank"] = dict(defer=("i",), pc_regress=True)
ORACLE["H5_Contig"] = dict(defer=("a", "w"), pc_regress=True)
for _n in ("H3_TsKeyCreatedBefore", "H3_SnKeyCreatedBefore"):
    ORACLE[_n] = dict(defer=("k",))
for _n in ("H2_DirRootStore", "H2_ImgRootStore", "H2_ImgSnapshotStore", "H5_DirectorAuthorized",
           "H5_DirectorAuthorized_Dist", "H5_ImageAuthorized", "H1_Sig_Report"):
    ORACLE.setdefault(_n, {})["crypto"] = True
for _h in H:
    if _h["name"].startswith("H1_"):
        ORACLE.setdefault(_h["name"], {})["crypto"] = True
ORACLE["H0_Link_Pc"] = dict(target="EcuPc")
ORACLE["H3_RepoKeysPrev"] = dict(target="RepoKeys")
for _st, _n in LINKED + LINKED_R4:
    ORACLE.setdefault("H0_Link_" + _st, {})["target"] = "Ecu" + _st
for _n in ("H0_EcuOrigin", "H5_CycleOrigin", "H5_CycleTime", "H5_CycleTD", "H5_CycleIc", "H5_Pass2", "H5_ExpireChecked",
           "H5_InstallResolved", "H5_DistributeResolved", "H5_AcceptTimeUnique"):
    ORACLE.setdefault(_n, {})["target"] = "EcuPc"
ORACLE["H1_Sig_Report"]["report"] = True
ORACLE["H1_Sig_Manifest"]["report"] = True
ORACLE["Sec_VersionReportAuthenticity"] = dict(report=True)
# round 4: helpers without a verdict in round 3, and the new ones
ORACLE["H5_ImageAuthorized"].update(identity_first=True, defer_history=True)
ORACLE["H5_DtvSetWrites"] = dict()
ORACLE["H5_DtgNoWrite"] = dict(identity_first=True, own_steps_only=True)
ORACLE["H5_DirTgVerStable"] = dict(identity_first=True, own_steps_only=True)
ORACLE["H5_PImgOrigin"] = dict(target="EcuPc")
ORACLE["H5_DtgNoWritePartial"] = dict(identity_first=True, own_steps_only=True)
ORACLE["H5_DirTgVerStablePartial"] = dict(identity_first=True, own_steps_only=True)
ORACLE["H4_DirTgVerStep"] = dict(identity_first=True)
for _n in ("H3_RepoKeysInit", "H3_RootVersionUnique", "H3_RootOrder", "H3_NoOldRootTsKey", "H3_NoOldRootSnKey"):
    ORACLE[_n] = dict(own_steps_only=True)
for _n in ("I3_FullPhases", "I3_PartialPhases"):
    ORACLE[_n] = dict(pc_regress=True, identity_first=True)
for _n in ("I3_DtgIsFull", "I3_PtgIsPartial"):
    ORACLE[_n] = dict(target="EcuPc", identity_first=True)
for _n in ("I1_PcSingle", "I2_NatStores"):
    ORACLE[_n] = dict(own_steps_only=True)
ORACLE["I1_StoresSingle"] = dict(own_steps_only=True, no_last=True)
# security theorems without a verdict in round 3
for _n in ("Sec_InstallIntegrity", "Sec_CompromiseResilience", "Sec_NoMixAndMatch",
           "Sec_DirectorControlsPartial_HonestDirector", "Sec_FastForwardRecovery", "Sec_VersionReportAuthenticity",
           "Sec_PrimaryForwardIntegrity"):
    ORACLE.setdefault(_n, {}).update(identity_first=True, defer_history=True, bind_first=True)
ORACLE["Sec_FastForwardRecovery"].update(no_last=True, own_base_only=True)
ORACLE["Sec_FastForwardRecovery_RootKeyOnly"] = dict(identity_first=True, defer_history=True, bind_first=True, no_last=True, own_base_only=True)
ORACLE["H5_UsedSnapshotUnique"] = dict(own_steps_only=True)
ORACLE["H5_IcSnapshot"] = dict(target="EcuPc", pc_regress=True)
ORACLE["Sec_NoMixAndMatch_JointTargets"] = dict(identity_first=True, defer_history=True, bind_first=True, own_steps_only=True, defer=("i", "u"), defer_neg_disj=True)
# exists-trace lemmas whose trace uses a delegated role: a signature under a known fresh key is solved early
for _n in ("Exec_Delegation", "Exec_MultiRoleDelegation"):
    ORACLE[_n] = dict(deleg=True)
# lemmas the oracle treats as helpers (structure-only adversary goals): every helper plus the invariants
HELPER_LIKE = set(HELPER_NAMES) | set(INV_NAMES)
# actions that record the history of a repository's keys (creation, key-set state); 'defer_history'
HISTORY_ACTIONS = ["RepoKeyCreated", "Obs_RepoKeys", "Obs_RepoInit"]
