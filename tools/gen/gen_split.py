"""Build the split-ECU model from the base model.

usage: gen_split.py <base.spthy> <out.spthy> [--report <equivalence_table.md>] [--lemmas <module>]

What changes (and nothing else):
  * Ecu(~eh, x, c, phase, data, St) becomes EcuPc(~eh, x, c, phase, data) plus one linear fact per
    store, keyed by the same fresh handle ~eh.  A rule keeps exactly the stores it reads or writes.
  * observer actions (Obs_*) are added to rules; no original action is removed or changed.
  * rules outside the ECU block are textually unchanged except for added observer actions.
Restrictions and the 24 original lemma statements are copied verbatim.
"""
import re
import sys
import os
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spthy_tools as T

# store name, fact symbol, St component index, sub-component selector
#   'whole'            : the component itself is the single argument
#   ('sub', n, idxs)   : component is an n-tuple; arguments are the listed sub-components
STORES = [
    ("Time",       "EcuTime",       0, "whole"),
    ("Image",      "EcuImage",      1, "whole"),
    ("RcOwn",      "EcuRcOwn",      2, ("sub", 2, [0])),
    ("RcPeer",     "EcuRcPeer",     2, ("sub", 2, [1])),
    ("DirRoot",    "EcuDirRoot",    3, ("sub", 6, [0, 1, 2, 3, 4, 5])),
    ("DirTsSn",    "EcuDirTsSn",    4, ("sub", 5, [0, 1, 2, 3])),
    ("DirTgVer",   "EcuDirTgVer",   4, ("sub", 5, [4])),
    ("ImgRoot",    "EcuImgRoot",    5, ("sub", 6, [0, 1, 2, 3, 4, 5])),
    ("ImgTsSn",    "EcuImgTsSn",    6, ("sub", 8, [0, 1, 2, 3])),
    ("ImgTgVer",   "EcuImgTgVer",   6, ("sub", 8, [4])),
    ("DelAVer",    "EcuDelAVer",    6, ("sub", 8, [5])),
    ("DelBVer",    "EcuDelBVer",    6, ("sub", 8, [6, 7])),
    ("OwnReport",  "EcuOwnReport",  7, ("sub", 2, [0])),
    ("PeerReport", "EcuPeerReport", 7, ("sub", 2, [1])),
]
COMP_NAMES = ["time", "installed image", "release counters", "Director Root", "Director metadata",
              "Image Root", "Image metadata", "version reports"]

# rank of a phase inside one cycle (a rule never moves an ECU to a lower rank; lemma H5_Rank).
# 1 is the idle phase in which a cycle starts; all four resolution phases share one rank.
RANK = {"idle": 1, "time": 2, "dRoot": 3, "dTs": 4, "dSn": 5, "dTg": 6, "iRoot": 7, "iTs": 8, "iSn": 9,
        "iTg": 10, "match": 11, "res_top": 12, "res_found": 12, "res_delA": 12, "res_delB": 12,
        "dist": 13, "inst_P": 14, "pTg": 3, "pImg": 4, "report": 15}
TIME_PHASES = {"dRoot", "dTs", "dSn", "dTg", "pTg", "pImg"}
IMAGE_PHASES = {"iRoot", "iTs", "iSn", "iTg", "match", "res_top", "res_found", "res_delA", "res_delB",
                "dist", "inst_P"}
RES_PHASES = {"match", "res_top", "res_found", "res_delA", "res_delB"}
RES_TRIPLE = {"res_top", "res_found", "res_delA", "res_delB"}


def nat(n):
    return "%+".join(["%1"] * n)


def const(s):
    s = s.strip()
    return s[1:-1] if s.startswith("'") and s.endswith("'") else None


def st_components(st_text, lets):
    """Expand the state term structurally: returns (components, None) or (None, variable)."""
    t = st_text.strip()
    while t in lets:
        t = lets[t]
    parts = T.tuple_parts(t)
    if parts is None:
        return None, t
    assert len(parts) == 8, (st_text, parts)
    comps = []
    for p in parts:
        p = p.strip()
        while p in lets:
            p = lets[p]
        comps.append(p)
    return comps, None


def store_args(comps):
    """dict store -> list of argument texts, or None when the component is opaque/absent."""
    res = OrderedDict()
    for sname, fact, ci, sel in STORES:
        comp = comps[ci]
        if sel == "whole":
            res[sname] = None if comp == "'na'" else [comp]
            continue
        _, n, idxs = sel
        parts = T.tuple_parts(comp)
        if parts is None:
            res[sname] = None                       # opaque variable, or 'na'
        elif ci == 4 and len(parts) == 2 and parts[0] == "'tgp'":
            res[sname] = [parts[1]] if sname == "DirTgVer" else None    # partial Secondary
        else:
            assert len(parts) == n, (sname, comp)
            res[sname] = [parts[i] for i in idxs]
    return res


SINGLE_VAR = re.compile(r"[%~$]?[A-Za-z_]\w*")     # one variable, possibly with a sort prefix; no constant, no tuple


def comp_is_var(comp):
    return re.fullmatch(r"[A-Za-z_]\w*", comp) is not None


class Split:
    def __init__(self):
        self.table = []          # per rule: (name, phase_in, phase_out, {store: 'r'|'w'}, dropped shapes)

    # ------------------------------------------------------------------ ordinary ECU rule
    def ecu_rule(self, r):
        lets = r.lets
        pi = [n for n, f in enumerate(r.prems) if f.startswith("Ecu(")]
        ci = [n for n, f in enumerate(r.concs) if f.startswith("Ecu(")]
        assert len(pi) == 1 and len(ci) == 1, r.name
        pname, pargs, pann = T.fact_args(r.prems[pi[0]])
        cname, cargs, cann = T.fact_args(r.concs[ci[0]])
        assert len(pargs) == 6 and len(cargs) == 6 and pann == "[no_precomp]"
        eh, x, cyc_in, ph_in, data_in, st_in = pargs
        eh2, x2, cyc_out, ph_out, data_out, st_out = cargs
        assert eh == eh2 == "~eh" and x == x2, r.name

        pc, pv = st_components(st_in, lets)
        qc, qv = st_components(st_out, lets)
        touched = OrderedDict()
        dropped = []
        if pc is None:
            assert qc is None and pv == qv, r.name            # opaque state, passed on unchanged
            dropped.append("whole state `%s` passed on unchanged" % pv)
            P = Q = None
        else:
            assert qc is not None, r.name
            P, Q = store_args(pc), store_args(qc)
            # variables used anywhere outside the state terms (fully expanded)
            other = [T.expand(a, lets) for a in pargs[:5] + cargs[:5]]
            other += [T.expand(f, lets) for n, f in enumerate(r.prems) if n != pi[0]]
            other += [T.expand(f, lets) for n, f in enumerate(r.concs) if n != ci[0]]
            other += [T.expand(f, lets) for f in r.acts]
            elsewhere = set()
            for o in other:
                elsewhere |= T.variables(o)
            pvars = {s: (set().union(*[T.variables(T.expand(a, lets)) for a in P[s]]) if P[s] else set())
                     for s in P}
            qvars = {s: (set().union(*[T.variables(T.expand(a, lets)) for a in Q[s]]) if Q[s] else set())
                     for s in Q}
            for sname, fact, cidx, sel in STORES:
                if P[sname] is None and Q[sname] is None:
                    continue
                assert P[sname] is not None and Q[sname] is not None, (r.name, sname)
                changed = [T.norm(a) for a in P[sname]] != [T.norm(a) for a in Q[sname]]
                used = bool((pvars[sname] | qvars[sname]) & elsewhere)
                shared = any((pvars[sname] | qvars[sname]) & (pvars[o] | qvars[o])
                             for o in P if o != sname and P[o] is not None)
                if changed:
                    touched[sname] = "w"
                elif used or shared:
                    touched[sname] = "r"
            # what the base pattern demanded of the stores this rule no longer mentions
            for cidx in range(8):
                names = [s for s, f, c2, sel in STORES if c2 == cidx]
                if any(n in touched for n in names):
                    untouched = [n for n in names if n not in touched and P[n] is not None]
                    if untouched:
                        # a store may be left out only if the original pattern put no condition on it
                        # beyond its arity and sorts: every field must be a single variable
                        for n in untouched:
                            for arg in P[n]:
                                assert SINGLE_VAR.fullmatch(arg.strip()), (r.name, n, arg)
                        dropped.append("%s: sub-stores %s matched by variables only" %
                                       (COMP_NAMES[cidx], ", ".join(untouched)))
                    continue
                if comp_is_var(pc[cidx]):
                    continue
                assert SINGLE_VAR.fullmatch(pc[cidx].strip()), (r.name, cidx, pc[cidx])   # e.g. %tm: a sort, no constant
                dropped.append("%s: base pattern `%s` (shape only)" % (COMP_NAMES[cidx], pc[cidx]))

        facts = dict((s, f) for s, f, c2, sel in STORES)
        new_prems = ["EcuPc(~eh, %s, %s, %s, %s)[no_precomp]" % (x, cyc_in, ph_in, data_in)]
        new_concs = ["EcuPc(~eh, %s, %s, %s, %s)" % (x, cyc_out, ph_out, data_out)]
        obs = []
        for sname in touched:
            new_prems.append("%s(~eh, %s)[no_precomp]" % (facts[sname], ", ".join(P[sname])))
            new_concs.append("%s(~eh, %s)" % (facts[sname], ", ".join(Q[sname])))
            obs.append("Obs_Read%s(~eh, %s)" % (sname, ", ".join(P[sname])))
            obs.append("Obs_%sStore(~eh, %s)" % (sname, ", ".join(Q[sname])))
        prems = new_prems + [f for n, f in enumerate(r.prems) if n != pi[0]]
        concs = new_concs + [f for n, f in enumerate(r.concs) if n != ci[0]]

        # ---- cycle observers
        pin, pout = const(ph_in), const(ph_out)
        cyc = [("Obs_Ecu(~eh, %s)" % x)]
        if pin != "idle":
            cyc.append("Obs_InCycle(~eh, %s, %s)" % (x, cyc_in))
        # program-counter content consumed and produced (the produced one carries the rank of its phase)
        cyc.append("Obs_PcIn(~eh, %s, %s, %s, %s)" % (x, cyc_in, ph_in, data_in))
        cyc.append("Obs_PcOut(~eh, %s, %s, %s, %s, %s)" % (x, cyc_out, ph_out, data_out, nat(RANK[pout])))
        starts = (pin == "idle" and pout == "time")                    # G1, G2: a cycle starts
        if starts:
            cyc.append("Obs_RankIn(~eh, %s, %s)" % (cyc_out, nat(RANK["idle"])))
        elif pin is not None and pin not in ("idle", "report"):
            cyc.append("Obs_RankIn(~eh, %s, %s)" % (cyc_in, nat(RANK[pin])))
        if r.name.startswith("H04_"):
            cyc.append("Obs_TsSnReset(~eh, 'Director')")
        if r.name.startswith("H13_"):
            cyc.append("Obs_TsSnReset(~eh, 'Image')")
        din = T.tuple_parts(data_in)
        dout = T.tuple_parts(data_out)
        if pin in TIME_PHASES:
            cyc.append("Obs_CycleTime(~eh, %s, %s, %s)" % (x, cyc_in, din[0] if din else data_in))
        if r.name.startswith("H08_") or r.name.startswith("H09_"):
            assert dout and len(dout) == 2
            cyc.append("Obs_DtvSet(~eh, %s, %s, %s)" % (x, cyc_out, data_out))
        if pin in IMAGE_PHASES:
            if din is None or len(din) == 2:
                td = data_in
            else:
                td = "<%s, %s>" % (din[0], din[1])
            cyc.append("Obs_CycleTD(~eh, %s, %s, %s)" % (x, cyc_in, td))
        if r.name.startswith("H18_"):
            cyc.append("Obs_IcSet(~eh, %s, %s, <%s, %s>, %s)" % (x, cyc_out, dout[0], dout[1], dout[2]))
        if pin in RES_PHASES:
            cyc.append("Obs_CycleIc(~eh, %s, %s, %s)" % (x, cyc_in, din[2]))
        if pin in RES_TRIPLE:
            trip = T.tuple_parts(din[3])
            assert trip and len(trip) == 3, (r.name, din)
            cyc.append("Obs_Res(~eh, %s, %s, <%s, %s>, %s, %s, %s)" %
                       (x, cyc_in, din[0], din[1], trip[0], trip[1], trip[2]))
        if r.name.startswith("J12_"):
            cyc.append("Obs_Pass2Start(~eh, %s, %s, <%s, %s>)" % (x, cyc_in, din[0], din[1]))

        acts = list(r.acts) + EXTRA_ACTIONS.get(r.name, []) + cyc + obs
        self.table.append((r.name, ph_in, ph_out, touched, dropped))
        return T.Rule(r.name, r.attrs, OrderedDict(lets), prems, acts, concs)

    # ------------------------------------------------------------------ provisioning (D0, D1)
    def provision_rule(self, r):
        lets = r.lets
        concs, obs = [], []
        info = []
        for f in r.concs:
            if not f.startswith("Ecu("):
                concs.append(f)
                continue
            _, args, _ = T.fact_args(f)
            eh, x, cyc, ph, data, st = args
            comps, v = st_components(st, lets)
            assert comps is not None
            S = store_args(comps)
            facts = dict((s, fct) for s, fct, c2, sel in STORES)
            concs.append("EcuPc(%s, %s, %s, %s, %s)" % (eh, x, cyc, ph, data))
            obs.append("Obs_EcuCreated(%s, %s, $vin)" % (eh, x))
            obs.append("Obs_PcOut(%s, %s, %s, %s, %s, %s)" % (eh, x, cyc, ph, data, nat(RANK["idle"])))
            have = []
            for sname in S:
                if S[sname] is None:
                    continue
                concs.append("%s(%s, %s)" % (facts[sname], eh, ", ".join(S[sname])))
                obs.append("Obs_%sStore(%s, %s)" % (sname, eh, ", ".join(S[sname])))
                have.append(sname)
            info.append((eh, have))
        acts = list(r.acts) + EXTRA_ACTIONS.get(r.name, []) + obs
        self.table.append((r.name, "-", "'idle'", OrderedDict((("%s: %s" % (e, ", ".join(h))), "init")
                                                              for e, h in info), []))
        return T.Rule(r.name, r.attrs, OrderedDict(lets), list(r.prems), acts, concs)


# observer actions for rules whose text is otherwise untouched (terms use the rules' own let names)
EXTRA_ACTIONS = {
    "A2_TimeSource_Attest": ["Obs_Signed(tp, ~kTime)"],
    "B0_DirectorRepo_Init": ["Obs_Signed(rootP, ~kR)", "Obs_RepoInit(~rh, 'Director')",
                             "Obs_RepoKeys(~rh, 'Director', %1, ~kR, ~kT, ~kS, ~kTs)"],
    "B1_ImageRepo_Init": ["Obs_Signed(rootP, ~kR)", "Obs_RepoInit(~rh, 'Image')",
                          "Obs_RepoKeys(~rh, 'Image', %1, ~kR, ~kT, ~kS, ~kTs)"],
    "X0_Repo_RotateRoot_KeepTsSn": ["Obs_Signed(rp, ~kR)", "Obs_Signed(rp, ~kR2)",
                                    "Obs_RepoKeysPrev(~rh, $R, %rv, ~kR, ~kT, ~kS, ~kTs)",
                                    "Obs_RepoKeys(~rh, $R, %rv2, ~kR2, ~kT2, ~kS, ~kTs)"],
    "X1_Repo_RotateRoot_RotateTsSn": ["Obs_Signed(rp, ~kR)", "Obs_Signed(rp, ~kR2)",
                                      "Obs_RepoKeysPrev(~rh, $R, %rv, ~kR, ~kT, ~kS, ~kTs)",
                                      "Obs_RepoKeys(~rh, $R, %rv2, ~kR2, ~kT, ~kS2, ~kTs2)"],
    "E0_ImageRepo_SignTopTargets_OneImage": ["Obs_Signed(tp, ~kT)", "Obs_RepoKeysPrev(~rh, 'Image', %rv, ~kR, ~kT, ~kS, ~kTs)", "Obs_RepoKeys(~rh, 'Image', %rv, ~kR, ~kT, ~kS, ~kTs)"],
    "E1_ImageRepo_SignTopTargets_TwoImages": ["Obs_Signed(tp, ~kT)", "Obs_RepoKeysPrev(~rh, 'Image', %rv, ~kR, ~kT, ~kS, ~kTs)", "Obs_RepoKeys(~rh, 'Image', %rv, ~kR, ~kT, ~kS, ~kTs)"],
    "E2_ImageRepo_SignTopTargets_DelegationsOnly": ["Obs_Signed(tp, ~kT)", "Obs_RepoKeysPrev(~rh, 'Image', %rv, ~kR, ~kT, ~kS, ~kTs)", "Obs_RepoKeys(~rh, 'Image', %rv, ~kR, ~kT, ~kS, ~kTs)"],
    "E3_ImageRepo_SignSnapshot": ["Obs_Signed(sp, ~kS)", "Obs_RepoKeysPrev(~rh, 'Image', %rv, ~kR, ~kT, ~kS, ~kTs)", "Obs_RepoKeys(~rh, 'Image', %rv, ~kR, ~kT, ~kS, ~kTs)"],
    "E4_ImageRepo_SignTimestamp": ["Obs_Signed(tsp, ~kTs)", "Obs_RepoKeysPrev(~rh, 'Image', %rv, ~kR, ~kT, ~kS, ~kTs)", "Obs_RepoKeys(~rh, 'Image', %rv, ~kR, ~kT, ~kS, ~kTs)"],
    "E5_DelegatedRoleA_Sign": ["Obs_Signed(tp, ~kA)"],
    "E6_DelegatedRoleB1_Sign": ["Obs_Signed(tp, ~kB1)"],
    "E7_DelegatedRoleB2_Sign": ["Obs_Signed(tp, ~kB2)"],
    "F1_Director_Direct_BothPlain": ["Obs_Signed(tp, ~kT)", "Obs_DirTargetsReleased($vin, %tv2, tp)", "Obs_Signed(sp, ~kS)", "Obs_Signed(tsp, ~kTs)", "Obs_RepoKeysPrev(~rh, 'Director', %rv, ~kR, ~kT, ~kS, ~kTs)", "Obs_RepoKeys(~rh, 'Director', %rv, ~kR, ~kT, ~kS, ~kTs)"],
    "F2_Director_Direct_EncryptedSecondary": ["Obs_Signed(tp, ~kT)", "Obs_DirTargetsReleased($vin, %tv2, tp)", "Obs_Signed(sp, ~kS)", "Obs_Signed(tsp, ~kTs)", "Obs_RepoKeysPrev(~rh, 'Director', %rv, ~kR, ~kT, ~kS, ~kTs)", "Obs_RepoKeys(~rh, 'Director', %rv, ~kR, ~kT, ~kS, ~kTs)"],
    "F3_Director_Direct_NoUpdate": ["Obs_Signed(tp, ~kT)", "Obs_DirTargetsReleased($vin, %tv2, tp)", "Obs_Signed(sp, ~kS)", "Obs_Signed(tsp, ~kTs)", "Obs_RepoKeysPrev(~rh, 'Director', %rv, ~kR, ~kT, ~kS, ~kTs)", "Obs_RepoKeys(~rh, 'Director', %rv, ~kR, ~kT, ~kS, ~kTs)"],
    "D0_Provision_FullSecondary": ["Obs_Signed(RPp, ~kP)", "Obs_Signed(RPs, ~kS)"],
    "D1_Provision_PartialSecondary": ["Obs_Signed(RPp, ~kP)", "Obs_Signed(RPs, ~kS)"],
    "G1_Primary_SendManifest": ["Obs_Signed(MP, ~k)"],
    "K09_Primary_SaveVersionReport": ["Obs_Signed(RP, ~k)"],
    "K10_Secondary_SendVersionReport": ["Obs_Signed(RP, ~k)"],
    "H08_Primary_DirTargets_Images": ["Obs_DirTargetsAccepted(x, c, tp)"],
    "H09_FullSecondary_DirTargets": ["Obs_DirTargetsAccepted(x, c, tp)"],
    "K06_PartialSecondary_DirTargets": ["Obs_DirTargetsAccepted(x, c, tp)"],
    "H10_ECU_DirTargets_NoImages": ["Obs_DirEmptyTargetsAccepted(x, c, tp)"],
}

ECU_RULE = re.compile(r"^(G\d|H\d\d|J\d\d|K\d\d|Z0)_")
PROVISION = re.compile(r"^D[01]_")

BANNER = """/* =============================================================================================
 *  SPLIT-ECU REFACTORING  (third campaign, Track 4; audit roadmap 5.3)
 *
 *  This file is GENERATED from uptane_2_1_0.spthy by tools/gen/gen_split.py.  Differences to the original:
 *
 *   1. ECU state layout.  The single fact  Ecu(~eh, x, c, phase, data, St)  is split into
 *          EcuPc(~eh, x, c, phase, data)                      program counter of one ECU
 *          EcuTime(~eh, %tm)                                  last accepted time
 *          EcuImage(~eh, <~b, irec>)                          installed image and its record
 *          EcuRcOwn(~eh, %rc)   EcuRcPeer(~eh, %rc)           release-counter floors
 *          EcuDirRoot(~eh, %rv, pkR, pkT, pkS, pkTs, %re)     trusted Director Root
 *          EcuDirTsSn(~eh, %tsv, %snv, snInfo, %ltv)          Director Timestamp/Snapshot baselines
 *          EcuDirTgVer(~eh, %tgv)                             Director Targets version baseline
 *          EcuImgRoot(~eh, %rv, pkR, pkT, pkS, pkTs, %re)     trusted Image Root
 *          EcuImgTsSn(~eh, %tsv, %snv, snInfo, lst)           Image Timestamp/Snapshot baselines
 *          EcuImgTgVer(~eh, %tv)                              Image top-level Targets baseline
 *          EcuDelAVer(~eh, %va)   EcuDelBVer(~eh, %vb1, %vb2) delegated Targets baselines
 *          EcuOwnReport(~eh, rep)  EcuPeerReport(~eh, rep)    stored version reports (Primary only)
 *      Every store is created once per ECU by D0/D1 (premise Fr(~eh)) and afterwards only consumed
 *      and re-produced by the same rule instance, so Tamarin treats all of them as injective facts.
 *      A rule mentions exactly the stores it reads or writes.  A partial-verification Secondary owns
 *      EcuTime, EcuImage, EcuRcOwn, EcuRcPeer, EcuDirRoot and EcuDirTgVer only.
 *
 *   2. Observer actions.  Actions whose name starts with Obs_ are new.  They restrict nothing: no
 *      restriction mentions them.  They are the vocabulary of the helper lemmas of section 10d.
 *
 *  Rule names, restrictions, all original actions and the 24 original lemma statements are unchanged
 *  (checked mechanically by the generator).  DOCS/REFACTORING_EQUIVALENCE.md gives the simulation
 *  argument and the per-rule table of stores.
 * ============================================================================================= */
"""


def build(text, theory, hook=None, banner=BANNER):
    """Split the base model text.  hook(name, rule, kind) may return replacement text for a rule
    (kind is 'ecu', 'provision', 'observed' or 'plain'); None keeps the default rendering."""
    lines = text.split("\n")
    spans = T.rule_spans(lines)
    sp = Split()
    out, pos = [], 0
    base_actions, new_actions = {}, {}
    for name, a, b in spans:
        out.extend(lines[pos:a])
        r = T.parse_rule("\n".join(lines[a:b + 1]))
        base_actions[name] = list(r.acts)
        default = None
        if ECU_RULE.match(name):
            nr, kind = sp.ecu_rule(r), "ecu"
        elif PROVISION.match(name):
            nr, kind = sp.provision_rule(r), "provision"
        elif name in EXTRA_ACTIONS:
            nr, kind = T.Rule(r.name, r.attrs, r.lets, r.prems, r.acts + EXTRA_ACTIONS[name], r.concs), "observed"
            assert nr.prems == r.prems and nr.concs == r.concs
        else:
            nr, kind = r, "plain"
            default = "\n".join(lines[a:b + 1])        # untouched rule: copy the original text
        custom = hook(name, nr, kind) if hook else None
        if custom is not None:
            out.append(custom)
        elif default is not None:
            out.append(default)
        else:
            out.append(nr.render())
        new_actions[name] = list(nr.acts)
        pos = b + 1
    out.extend(lines[pos:])
    res = "\n".join(out)

    # every original action is still there, in order, and every added action is an observer
    for name in base_actions:
        n = len(base_actions[name])
        assert new_actions[name][:n] == base_actions[name], name
        for extra in new_actions[name][n:]:
            assert extra.startswith("Obs_"), (name, extra)

    m = re.search(r"^theory\s+(\w+)\s+begin", res, re.M)
    assert m, "theory header not found"
    res = res[:m.start()] + "theory %s begin" % theory + res[m.end():]
    bi = res.index("\nbuiltins:")
    res = res[:bi + 1] + "\n" + banner + "\n" + res[bi + 1:]
    return res, sp.table, len(spans)


def check_no_ecu_fact(res):
    assert not re.search(r"(?<![A-Za-z_!])Ecu\(", re.sub(r"/\*.*?\*/", "", res, flags=re.S)), \
        "an Ecu( fact survived outside comments"


def write_table(table, report):
    rows = ["| Rule | Phase in | Phase out | Stores read (r) / written (w) | What the base pattern required of the other state |",
            "|---|---|---|---|---|"]
    for name, pin, pout, touched, dropped in table:
        st = ", ".join("%s %s" % (k, v) for k, v in touched.items()) or "none"
        rows.append("| %s | %s | %s | %s | %s |" % (name, pin, pout, st, "; ".join(dropped) or "nothing"))
    open(report, "w", encoding="utf-8").write("\n".join(rows) + "\n")


def main():
    base_path, out_path = sys.argv[1], sys.argv[2]
    report = sys.argv[sys.argv.index("--report") + 1] if "--report" in sys.argv else None
    lemmod = sys.argv[sys.argv.index("--lemmas") + 1] if "--lemmas" in sys.argv else None
    deps = sys.argv[sys.argv.index("--deps") + 1] if "--deps" in sys.argv else None
    theory = sys.argv[sys.argv.index("--theory") + 1] if "--theory" in sys.argv else "Uptane_2_1_0_SplitEcu"
    text = open(base_path, encoding="utf-8").read()
    res, table, nrules = build(text, theory)
    if lemmod:
        mod = __import__(lemmod)
        res = mod.insert_lemmas(res)
        if deps:
            open(deps, "w", encoding="utf-8").write(mod.deps_tsv())
    check_no_ecu_fact(res)
    open(out_path, "w", encoding="utf-8", newline="\n").write(res)
    if report:
        write_table(table, report)
    n_ecu = sum(1 for t in table if not t[0].startswith("D"))
    print("rules: %d total, %d ECU rules refactored, 2 provisioning rules; output lines: %d"
          % (nrules, n_ecu, res.count("\n")))
    if "--verbose" in sys.argv:
        for name, pin, pout, touched, dropped in table:
            print("  %-44s %-12s %s" % (name, pin, " ".join("%s:%s" % (k, v) for k, v in touched.items())))


if __name__ == "__main__":
    main()
