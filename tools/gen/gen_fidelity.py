"""Build models/uptane_2_1_0_fidelity_fixed.spthy (third campaign, Track 5) on the split-ECU
architecture.

usage: gen_fidelity.py <base.spthy> <out.spthy> [--deps <tsv>]

Changes on top of the split-ECU model (see the banner written into the file):
  F9  unconditional  (round 4) the modelling artefacts N1-N3 are closed by Neq actions in J02, J03, B1, G1, G2
  F7  unconditional  vinF in H08, H09, H10, K06 is the ECU's provisioned vehicle identifier
  F4  -D=FRESH_TIME_ATTESTATION        time attestations carry a fresh token of the cycle
  F8  -D=SEPARATE_SUPPLIER_COMPROMISE  a delegated key leak is no longer an Image repository compromise
  F6  -D=OMIT_MANIFEST_NONCE_CHECK     ablation: Director does not reject replayed report nonces
      -D=OMIT_RELEASE_COUNTER_CHECK    ablation: ECUs do not compare release counters
"""
import re
import sys
import os
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spthy_tools as T
import gen_split as G
import split_lemmas as SL
import lemmas_aw as AW
import fidelity_lemmas as FL


def clone(r):
    return T.Rule(r.name, r.attrs, OrderedDict(r.lets), list(r.prems), list(r.acts), list(r.concs))


def ifdef(flag, yes, no):
    return "#ifdef %s\n%s\n#else\n%s\n#endif" % (flag, yes.render(), no.render())


def sub_fact(facts, prefix, fn):
    out, hit = [], 0
    for f in facts:
        if f.startswith(prefix):
            out.append(fn(f))
            hit += 1
        else:
            out.append(f)
    assert hit == 1, (prefix, hit)
    return out


# F9 (always, round 4): the three modelling artefacts N1-N3 of DOCS/MODELLING_NOTES.md, closed by
# disequality actions (restriction Neq of the original model).  Applied before every other change.
F9 = [("J02_", ["Neq(recD, <'none', 'none'>)"]),                       # N1: the empty-slot placeholder
      ("J03_", ["Neq(recD, <'none', 'none'>)"]),                       #     is never a resolved record
      ("B1_", ["Neq(%s, '%s')" % (r, w) for r in ("$rA", "$rB1", "$rB2")  # N2: delegated role names differ
               for w in ("Root", "Targets", "Snapshot", "Timestamp")]),   #     from the top-level role names
      ("G1_", ["Neq($c, 'none')"]),                                     # N3: a cycle name is never the
      ("G2_", ["Neq($c, 'none')"])]                                     #     idle marker


def f9(name, r):
    for prefix, acts in F9:
        if name.startswith(prefix):
            r = clone(r)
            r.acts = list(r.acts) + acts
            return r, True
    return r, False


def hook(name, r, kind):
    r, changed = f9(name, r)
    out = hook_f(name, r, kind)
    if out is None and changed:
        return r.render()
    return out


def hook_f(name, r, kind):
    # ---------------------------------------------------------------- F7 (always)
    if name.startswith(("H08_", "H09_", "H10_", "K06_")):
        r = clone(r)
        assert "vinF" in r.lets["tp"]
        r.lets["tp"] = r.lets["tp"].replace("vinF", "vin")
        if name.startswith("H10_"):
            r.prems.append("!EcuInfo(~eh, x, vin, role, mode, hw, peer)")
        if name.startswith("K06_"):
            r.prems.append("!EcuInfo(~eh, x, vin, 'secondary', 'partial', hw, p)")
        assert any(f.startswith("!EcuInfo(~eh, x, vin,") for f in r.prems), name
        return r.render()
    # ---------------------------------------------------------------- F4 clock observers + fresh token
    if name.startswith("A0_"):
        r = clone(r)
        r.acts += ["Obs_ClockInit(~ck)", "Obs_Clock(~ck, %1)"]
        return r.render()
    if name.startswith("A1_"):
        r = clone(r)
        r.acts += ["Obs_ClockStep(~ck)", "Obs_Clock(~ck, %t2)"]
        return r.render()
    if name.startswith("A2_"):
        no = clone(r)
        no.acts += ["Obs_ClockStep(~ck)", "Obs_Clock(~ck, %t)"]
        yes = clone(no)
        yes.lets["tp"] = "<'time_attestation', %t, ~tok>"
        yes.prems.append("In(~tok)")
        yes.acts.append("Obs_TimeAttestedFor(%t, ~tok)")
        return ifdef("FRESH_TIME_ATTESTATION", yes, no)
    if name.startswith(("G1_", "G2_")):
        yes = clone(r)
        yes.prems.append("Fr(~tok)")
        x = T.fact_args(r.prems[0])[1][1]
        c = T.fact_args(r.concs[0])[1][2]
        yes.concs = sub_fact(yes.concs, "EcuPc(", lambda f: f.replace("'time', 'nil')", "'time', ~tok)"))
        assert "~tok" in yes.concs[0]
        yes.concs.append("Out(~tok)")
        yes.acts.append("Obs_TimeToken(~eh, %s, %s, ~tok)" % (x, c))
        return ifdef("FRESH_TIME_ATTESTATION", yes, r)
    if name.startswith(("H00_", "H01_")):
        yes = clone(r)
        yes.lets["tp"] = "<'time_attestation', %t, tok>"
        yes.prems = sub_fact(yes.prems, "EcuPc(", lambda f: f.replace("'time', 'nil')", "'time', tok)"))
        assert "tok)" in yes.prems[0]
        return ifdef("FRESH_TIME_ATTESTATION", yes, r)
    # ---------------------------------------------------------------- F8
    if name.startswith("Y1_"):
        yes = clone(r)
        assert yes.acts[0] == "CompromiseRepo('Image')"
        yes.acts = ["CompromiseSupplier($r, pk(~k))"] + yes.acts[1:]
        return ifdef("SEPARATE_SUPPLIER_COMPROMISE", yes, r)
    # ---------------------------------------------------------------- F6 ablations
    if name.startswith("F0_"):
        yes = clone(r)
        yes.acts = [a for a in yes.acts if not a.startswith("UseNonce(")]
        assert len(yes.acts) == len(r.acts) - 2
        return ifdef("OMIT_MANIFEST_NONCE_CHECK", yes, r)
    if name.startswith(("J12_", "K00_", "K01_", "K03_", "K04_", "K05_", "K07_", "K08_")):
        yes = clone(r)
        yes.acts = [a for a in yes.acts if not a.startswith("LessEq(%rc")]
        assert len(yes.acts) == len(r.acts) - 1, name
        return ifdef("OMIT_RELEASE_COUNTER_CHECK", yes, r)
    return None


BANNER = G.BANNER.replace("SPLIT-ECU REFACTORING  (third campaign, Track 4; audit roadmap 5.3)",
                          "FIDELITY-FIXED MODEL ON THE SPLIT-ECU ARCHITECTURE  (third campaign, Track 5; roadmap 5.4)") \
    .replace(" *  This file is GENERATED from uptane_2_1_0.spthy by tools/gen/gen_split.py.  Differences to the original:",
             """ *  This file is GENERATED from uptane_2_1_0.spthy by tools/gen/gen_fidelity.py.  It contains the
 *  split-ECU refactoring (items 1 and 2 below, identical to uptane_2_1_0_split_ecu.spthy) and,
 *  UNLIKE that file, it changes rules:
 *
 *   F7 (always)  PROPOSED HARDENING, NOT A REQUIREMENT OF UPTANE 2.1.0.  H08, H09, H10 and K06 require
 *                the vehicle identifier in the Director Targets file to be the identifier the ECU was
 *                provisioned with.  Standard 5.2.3.1 requires the Director to put the identifier into
 *                Targets metadata WITHOUT images "in order to avoid a replay attack"; the ECU-side
 *                checking procedure 5.4.4.6 (eight checks) names no step that compares it, and the
 *                original model leaves it unconstrained (variable vinF).  For Targets WITH images (H08,
 *                H09, K06) the comparison goes beyond anything the Standard's text asks for.
 *   F4 (-D=FRESH_TIME_ATTESTATION)  PROPOSED HARDENING, NOT A REQUIREMENT OF UPTANE 2.1.0.  An ECU creates
 *                a fresh token when it starts a cycle, the time source signs the token together with
 *                the time, and the ECU accepts only an attestation that carries its token.  2.1.0 only
 *                requires the current time from "a secure source" (5.4.2.2; 5.4.3.1 for Secondaries)
 *                and names no protocol.  The switch models one way to make an attestation fresh, to show
 *                that the wall-clock property then holds.
 *   F9 (always, round 4)  closes the modelling artefacts N1-N3 of DOCS/MODELLING_NOTES.md: J02 and J03
 *                never resolve the empty-slot placeholder <'none','none'> (N1); B1 keeps the three
 *                delegated role names apart from 'Root', 'Targets', 'Snapshot', 'Timestamp' (N2); G1
 *                and G2 never name a cycle 'none', the idle marker (N3).  Model hygiene only: none of
 *                the three is a property of the Standard.
 *   F8 (-D=SEPARATE_SUPPLIER_COMPROMISE)  Y1 emits CompromiseSupplier(role, key) instead of
 *                CompromiseRepo('Image'): a leaked delegated key is not a repository compromise.
 *   F6 (-D=OMIT_MANIFEST_NONCE_CHECK, -D=OMIT_RELEASE_COUNTER_CHECK)  ablations that REMOVE one check
 *                each, to show by an attack trace that the check is what prevents the attack.
 *
 *  Without any -D flag only F7 and F9 are active.  The refactoring items inherited from the split model:""")


def main():
    base_path, out_path = sys.argv[1], sys.argv[2]
    deps = sys.argv[sys.argv.index("--deps") + 1] if "--deps" in sys.argv else None
    text = open(base_path, encoding="utf-8").read()
    res, table, nrules = G.build(text, "Uptane_2_1_0_FidelityFixed", hook=hook, banner=BANNER)
    res = FL.insert_all(res)
    G.check_no_ecu_fact(res)
    open(out_path, "w", encoding="utf-8", newline="\n").write(res)
    if deps:
        open(deps, "w", encoding="utf-8").write(FL.deps_tsv())
    print("fidelity model: %d rules, %d lemmas (all configurations), %d lines"
          % (nrules, len(re.findall(r"^lemma ", res, re.M)), res.count("\n")))


if __name__ == "__main__":
    main()
