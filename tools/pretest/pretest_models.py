#!/usr/bin/env python3
"""Static consistency checks of the shipped models, the oracle and the campaign plans (round 5).
No Tamarin is needed.  usage: pretest_models.py <package root>

 1. attacks_and_witnesses = base + one inserted block (rules, restrictions, original lemmas untouched)
 2. split_ecu and fidelity_fixed versus base:
      - same 76 rule names; restrictions identical; the 24 original lemma formulas identical
      - every rule keeps its original actions, in order; every added action is an observer (Obs_*)
      - rules outside the ECU block keep premises and conclusions (fidelity: listed, intended changes)
      - no Ecu( fact is left
 1b. guided_traces = base + one inserted block; every guided lemma keeps every existential variable
     and every conjunct of the lemma it is named after (so its trace is a trace of that lemma)
 3. models/oracle.py is exactly what tools/gen/gen_oracle_tables.py generates from the models
 4. every run of both plans names an existing model, and its lemma exists in that configuration;
    every lemma a planned theorem rests on is planned in the same configuration
 5. tools/gen/lemma_deps_*.tsv (the lemma tables): the helpers visible in each proof, read from the
    model, are exactly the helpers the table lists for that lemma
 6. invariant I2 holds by construction: every store write at a natural-number position is a natural
    number term or a copy of the same position of the store fact the rule consumed
"""
import os
import re
import sys

root = os.path.abspath(sys.argv[1])
M = os.path.join(root, "models")
FAIL = 0


def ok(cond, text):
    global FAIL
    if not cond:
        FAIL += 1
    print("  %s  %s" % ("ok  " if cond else "FAIL", text))


def read(name):
    return open(os.path.join(M, name), encoding="utf-8").read()


def strip_comments(t):
    return re.sub(r"/\*.*?\*/", "", t, flags=re.S)


def preprocess(text, defines):
    """Apply #ifdef NAME / #else / #endif for the given set of names (the model uses nothing else)."""
    out, stack = [], []
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("#ifdef"):
            stack.append(s.split()[1] in defines)
            continue
        if s == "#else":
            stack[-1] = not stack[-1]
            continue
        if s == "#endif":
            stack.pop()
            continue
        if all(stack):
            out.append(line)
    return "\n".join(out)


def rules(text):
    """name -> (premises, actions, conclusions) as normalised strings (comments removed)."""
    t = strip_comments(text)
    res = {}
    for m in re.finditer(r"^rule\s+(\w+)[^:]*:(.*?)(?=^rule\s|^restriction\s|^lemma\s|^#|\Z)", t, re.M | re.S):
        body = m.group(2)
        k = body.find("\n    in\n")
        lets = {}
        if k >= 0:
            for b in re.finditer(r"^\s*(?:let\s+)?(\w+)\s+=\s+(.*(?:\n(?!\s*\w+\s+=\s)(?!\s*in\s*$).*)*)", body[:k], re.M):
                lets[b.group(1)] = " ".join(b.group(2).split())
            body = body[k + 8:]
        mm = re.search(r"\[(.*?)\]\s*--\[(.*)\]->\s*\[(.*)\]\s*$", body.strip(), re.S) or \
            re.search(r"\[(.*?)\]\s*(-->)\s*\[(.*)\]\s*$", body.strip(), re.S)
        if not mm:
            continue
        acts = "" if mm.group(2) == "-->" else mm.group(2)
        res[m.group(1)] = (norm(mm.group(1)), split_top(acts), norm(mm.group(3)), lets,
                           split_top(mm.group(1)), split_top(mm.group(3)))
    return res


STATE_FACT = re.compile(r"^Ecu[A-Za-z]*\(")          # Ecu(, EcuPc( and the store facts; not !EcuInfo(


def strip_ann(f):
    return re.sub(r"\[no_precomp\]$", "", f)


def other_facts(facts):
    return [strip_ann(f) for f in facts if not STATE_FACT.match(f)]


def norm(s):
    return re.sub(r"\s+", "", s)


def split_top(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "<([":
            depth += 1
        elif ch in ">)]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(norm(cur))
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(norm(cur))
    return out


def restrictions(text):
    t = strip_comments(text)
    return [norm(m.group(0)) for m in re.finditer(r'^restriction\s+\w+:\s*"[^"]*"', t, re.M)]


def lemmas(text):
    t = strip_comments(text)
    res = {}
    for m in re.finditer(r'^lemma\s+(\w+)(\s*\[[^\]]*\])?\s*:\s*(exists-trace|all-traces)?\s*"([^"]*)"', t, re.M):
        res[m.group(1)] = (m.group(3) or "all-traces", norm(m.group(4)))
    return res


base = read("uptane_2_1_0_base.spthy")
ORIG = lemmas(base)
print("1. attacks_and_witnesses versus base")
aw = read("uptane_2_1_0_attacks_and_witnesses.spthy")
a = aw.find("/* " + "=" * 93 + "\n *  10b. RULE WITNESSES")
b = aw.find("/* " + "=" * 93 + "\n *  11. SECURITY LEMMAS")
ok(a > 0 and b > a and aw[:a] + aw[b:] == base, "base text is unchanged around one inserted block of lemmas")
awl = lemmas(preprocess(aw, {"NO_REPO_BOUND"}))
ok(all(awl.get(k) == v for k, v in ORIG.items()), "the 24 original lemmas are present and identical")
new_aw = [k for k in awl if k not in ORIG]
ok(all(awl[k][0] == "exists-trace" for k in new_aw), "%d added lemmas, all exists-trace" % len(new_aw))

print("1b. guided_traces versus base")
gt = read("uptane_2_1_0_guided_traces.spthy")
a = gt.find("/* " + "=" * 93 + "\n *  10e. GUIDED TRACES")
b = gt.find("/* " + "=" * 93 + "\n *  11. SECURITY LEMMAS")
ok(a > 0 and b > a and gt[:a] + gt[b:] == base, "base text is unchanged around one inserted block of lemmas")
gtl = lemmas(preprocess(gt, {"NO_REPO_BOUND"}))
ok(all(gtl.get(k) == v for k, v in ORIG.items()), "the 24 original lemmas are present and identical")


def ex_parts(formula):
    """(existential variables, top-level conjuncts) of an exists-trace formula 'Ex v1 v2 #t. A & B & ..'."""
    f = formula.strip()
    m = re.match(r"Ex(.*?)\.(.*)$", f, re.S)
    if not m:
        return None, None
    vs = set(m.group(1).replace("#", " #").split())
    conj, depth, cur = [], 0, ""
    body = m.group(2).replace("==>", " IMPLIES ")
    body = re.sub(r"\s<<\s", " SUBTERM ", body)
    body = re.sub(r"\s<\s", " BEFORE ", body)          # timepoint order, not a tuple bracket
    for ch in body:
        if ch in "(<":
            depth += 1
        elif ch in ")>":
            depth -= 1
        if ch == "&" and depth == 0:
            conj.append(norm(cur))
            cur = ""
        else:
            cur += ch
    conj.append(norm(cur))
    return vs, conj


def raw_lemma(text, name):
    m = re.search(r'^lemma\s+%s\s*\[[^\]]*\]:\s*exists-trace\s*"([^"]*)"' % re.escape(name), strip_comments(text), re.M)
    return m.group(1) if m else None


for guided, orig, src in (("Attack_Freeze_CachedImageSnapshot_Guided", "Attack_Freeze_CachedImageSnapshot", aw),
                          ("Exec_Witness_H16_ImageSnapshotReplaced_Guided", "Exec_Witness_H16_ImageSnapshotReplaced", aw)):
    go, oo = raw_lemma(gt, guided), raw_lemma(src, orig)
    gv, gc = ex_parts(go or "")
    ov, oc = ex_parts(oo or "")
    ok(gv is not None and ov is not None and ov <= gv and all(c in gc for c in oc),
       "%s keeps the %d existential variables and %d conjuncts of %s" % (guided, len(ov or ()), len(oc or ()), orig))
    for other in ("uptane_2_1_0_split_ecu.spthy", "uptane_2_1_0_fidelity_fixed.spthy"):
        t = read(other)
        r = raw_lemma(t, guided)
        if r is not None:
            ok(norm(r) == norm(go), "%s: %s has the same statement as in guided_traces" % (other, guided))

ECU = re.compile(r"^(G\d|H\d\d|J\d\d|K\d\d|Z0|D[01])_")
for num, name, ecu_extra in [("2a", "uptane_2_1_0_split_ecu.spthy", set()),
                             ("2b", "uptane_2_1_0_fidelity_fixed.spthy", {"H10", "K06"})]:
    print("%s. %s versus base" % (num, name))
    text = read(name)
    cur = preprocess(text, set())
    rb, rn = rules(base), rules(cur)
    ok(len(rb) == 76 and set(rb) == set(rn), "same 76 rule names (%d parsed)" % len(rn))
    ok(restrictions(preprocess(base, set())) == restrictions(cur), "restrictions identical (default configuration)")
    ok(restrictions(preprocess(base, {"NO_REPO_BOUND"})) == restrictions(preprocess(text, {"NO_REPO_BOUND"})),
       "restrictions identical (-D=NO_REPO_BOUND)")
    cl = lemmas(cur)
    ok(all(cl.get(k) == v for k, v in ORIG.items()), "the 24 original lemma statements are identical")
    bad_act, bad_io = [], []
    for r in rb:
        if r not in rn:
            continue
        pb, ab, cb = rb[r][:3]
        pn, an, cn = rn[r][:3]
        if an[:len(ab)] != ab or any(not x.startswith("Obs_") for x in an[len(ab):]):
            bad_act.append(r)
        if not ECU.match(r) and (pb != pn or cb != cn):
            bad_io.append(r)
    if num == "2b":
        # F9 (round 4): the N1-N3 fixes add Neq actions to exactly these rules
        f9 = sorted(r.split("_")[0] for r in bad_act
                    if all(x.startswith(("Obs_", "Neq(")) for x in rn[r][1][len(rb[r][1]):]))
        bad_act = [r for r in bad_act if r.split("_")[0] not in f9]
        ok(f9 == ["B1", "G1", "G2", "J02", "J03"], "F9: Neq actions added in exactly B1 G1 G2 J02 J03 (%s)" % " ".join(f9))
    ok(not bad_act, "every rule keeps its original actions in order; added actions are Obs_* only %s" % (bad_act or ""))
    ok(not bad_io, "rules outside the ECU block keep premises and conclusions %s" % (bad_io or ""))
    # ECU rules: everything except the state facts must be the original premises and conclusions
    bad_ecu, extra_prem = [], {}
    for r in rb:
        if r not in rn or not ECU.match(r):
            continue
        pb, cb = other_facts(rb[r][4]), other_facts(rb[r][5])
        pn, cn = other_facts(rn[r][4]), other_facts(rn[r][5])
        if cb != cn:
            bad_ecu.append(r + " (conclusions)")
        if pb != pn:
            added = [f for f in pn if f not in pb]
            if [f for f in pn if f in pb] == pb and r.split("_")[0] in ecu_extra and \
                    all(f.startswith("!EcuInfo(") for f in added):
                extra_prem[r.split("_")[0]] = added
            else:
                bad_ecu.append(r + " (premises)")
    ok(not bad_ecu, "ECU rules keep every premise and conclusion that is not a state fact %s" % (bad_ecu or ""))
    if ecu_extra:
        ok(set(extra_prem) == ecu_extra, "intended extra premise (F7: the ECU's own !EcuInfo) in exactly %s"
           % ", ".join(sorted(ecu_extra)))
    n_ecu = sum(1 for r in rn if ECU.match(r))
    ok(n_ecu == 49 and all(len([f for f in rn[r][4] if f.startswith("EcuPc(")]) == (0 if r.startswith("D") else 1)
                           for r in rn if ECU.match(r)),
       "47 ECU rules consume exactly one EcuPc; D0 and D1 consume none (%d rules in the ECU block)" % n_ecu)
    ok(not re.search(r"(?<![A-Za-z_!])Ecu\(", strip_comments(text)), "no Ecu( fact is left")
    if num == "2b":
        for flag in ("FRESH_TIME_ATTESTATION", "SEPARATE_SUPPLIER_COMPROMISE", "OMIT_MANIFEST_NONCE_CHECK",
                     "OMIT_RELEASE_COUNTER_CHECK"):
            rf = rules(preprocess(text, {flag}))
            diff = sorted(r for r in rn if rf.get(r, (0, 0, 0))[:3] != rn[r][:3]
                          or rf[r][3] != rn[r][3])
            print("        -D=%s changes rules: %s" % (flag, ", ".join(d.split("_")[0] for d in diff)))
        sp = rules(preprocess(read("uptane_2_1_0_split_ecu.spthy"), set()))
        diff = sorted(r for r in rn if sp.get(r, (0, 0, 0, 0))[:3] != rn[r][:3] or sp[r][3].get("tp") != rn[r][3].get("tp"))
        print("        default configuration differs from the split model in rules: %s"
              % ", ".join(d.split("_")[0] for d in diff))
        diff_act = sorted(r for r in rn if r in sp and sp[r][1] != rn[r][1])
        print("        default configuration differs from the split model in actions of: %s"
              % ", ".join(d.split("_")[0] for d in diff_act))
        ok({d.split("_")[0] for d in diff} == {"A0", "A1", "A2", "H08", "H09", "H10", "K06", "B1", "G1", "G2", "J02", "J03"},
           "the only rule differences to the split model are F7 (H08 H09 H10 K06), clock observers (A0 A1 A2) "
           "and F9 (B1 G1 G2 J02 J03)")

print("2c. no_derivcheck variants (round 5, R4-m4)")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(root, "tools", "gen"))
import gen_no_derivcheck as GND  # noqa: E402
for parent, nd in (("uptane_2_1_0_base.spthy", "uptane_2_1_0_no_derivcheck.spthy"),
                   ("uptane_2_1_0_split_ecu.spthy", "uptane_2_1_0_split_ecu_no_derivcheck.spthy"),
                   ("uptane_2_1_0_fidelity_fixed.spthy", "uptane_2_1_0_fidelity_fixed_no_derivcheck.spthy")):
    want_nd, cnt = GND.strip_no_derivcheck(read(parent))
    ok(read(nd) == want_nd, "%s strips [no_derivcheck] from exactly E0 E1 E2 G0 G1 of %s (%d rule header(s))"
       % (nd, parent, cnt))

print("2d. forward-simulation side condition (rounds 5b-6, R5-m3, R6-m3)")
# Whenever a base ECU rule fires, the matched ECU kind must own every store mentioned by the split rule.
# Stores not owned by every ECU kind (Primary=all 14, Full Secondary=no OwnReport/PeerReport,
# Partial Secondary=no DirTsSn/ImgRoot/ImgTsSn/ImgTgVer/DelAVer/DelBVer/OwnReport/PeerReport):
#   - For DirTsSn: partial Secondary holds the 2-tuple <'tgp', %v> in dM (not 'na'), so base must match a 5-tuple.
#   - For the other 7 kind-specific stores: omitted ECU kinds hold 'na', so base must match a <...> tuple.
COMP_OF = {"Time": 0, "Image": 1, "RcOwn": 2, "RcPeer": 2, "DirRoot": 3, "DirTsSn": 4, "DirTgVer": 4,
           "ImgRoot": 5, "ImgTsSn": 6, "ImgTgVer": 6, "DelAVer": 6, "DelBVer": 6, "OwnReport": 7, "PeerReport": 7}
KIND_SPECIFIC = {"DirTsSn", "ImgRoot", "ImgTsSn", "ImgTgVer", "DelAVer", "DelBVer", "OwnReport", "PeerReport"}
rb_fwd = rules(base)
rs_fwd = rules(preprocess(read("uptane_2_1_0_split_ecu.spthy"), set()))
fwd_mentions, dir_tssn_mentions, fwd_bad = 0, 0, []
for rname in sorted(rs_fwd):
    if not any(f.startswith("EcuPc(") for f in rs_fwd[rname][4]):
        continue
    stores = sorted(set(
        m.group(1) for f in rs_fwd[rname][4]
        for m in [re.match(r"^Ecu(Time|Image|RcOwn|RcPeer|DirRoot|DirTsSn|DirTgVer|ImgRoot|ImgTsSn|ImgTgVer|DelAVer|DelBVer|OwnReport|PeerReport)\(", f)]
        if m
    ))
    ecu_prems = [f for f in rb_fwd[rname][4] if f.startswith("Ecu(")]
    if len(ecu_prems) != 1:
        fwd_bad.append("%s: %d Ecu premises" % (rname, len(ecu_prems)))
        continue
    ecu_args = split_top(strip_ann(ecu_prems[0])[4:-1])
    st = ecu_args[5]
    lets_b = rb_fwd[rname][3]
    for _ in range(5):
        if re.fullmatch(r"[A-Za-z_]\w*", st) and st in lets_b:
            st = norm(lets_b[st])
        else:
            break
    comps = split_top(st[1:-1]) if st.startswith("<") and st.endswith(">") else None
    if comps:
        comps = [norm(lets_b[c]) if re.fullmatch(r"[A-Za-z_]\w*", c) and c in lets_b else c for c in comps]
    for s in stores:
        if s not in KIND_SPECIFIC:
            continue
        fwd_mentions += 1
        pat = comps[COMP_OF[s]] if comps and len(comps) == 8 else st
        is_tuple = pat.startswith("<") and pat.endswith(">")
        arity = len(split_top(pat[1:-1])) if is_tuple else 0
        if s == "DirTsSn":
            dir_tssn_mentions += 1
            if not (is_tuple and arity == 5):
                fwd_bad.append("%s:%s=%s(arity=%d!=5)" % (rname, s, pat, arity))
        elif not (is_tuple and arity >= 2):
            fwd_bad.append("%s:%s=%s" % (rname, s, pat))
ok(fwd_mentions == 27 and dir_tssn_mentions == 4 and not fwd_bad,
   "all %d mentions of kind-specific stores exclude omitted ECU kinds (%d DirTsSn 5-tuples cannot unify with <'tgp',%%v>; %d other tuples cannot unify with 'na') %s"
   % (fwd_mentions, dir_tssn_mentions, fwd_mentions - dir_tssn_mentions, fwd_bad[:4] or ""))

print("2e. split_ecu_targets_binding companion theory (round 5b, R5-m4)")
import gen_split_targets_binding as GSTB  # noqa: E402
split_raw = read("uptane_2_1_0_split_ecu.spthy")
tb_raw = read("uptane_2_1_0_split_ecu_targets_binding.spthy")
ok(tb_raw == GSTB.build_text(split_raw),
   "uptane_2_1_0_split_ecu_targets_binding.spthy matches gen_split_targets_binding.py byte-for-byte")
tb_cut = tb_raw.find("\n/* " + "=" * 93 + "\n *  11b. STANDARD-FAITHFUL IMAGE-BEARING TARGETS BINDING")
tb_end = tb_raw.rfind("\nend")
split_lemmas = lemmas(preprocess(split_raw, set()))
ok(tb_cut > 0 and tb_end > tb_cut and (tb_raw[:tb_cut] + tb_raw[tb_end:]) == split_raw,
   "split_ecu rules, restrictions and all %d earlier lemmas are byte-identical around the single appended theorem"
   % len(split_lemmas))
fid_lemmas = lemmas(preprocess(read("uptane_2_1_0_fidelity_fixed.spthy"), set()))
tb_lemmas = lemmas(preprocess(tb_raw, set()))
ok(tb_lemmas.get("Sec_DirectorTargetsVehicleBinding") == fid_lemmas.get("Sec_DirectorTargetsVehicleBinding"),
   "Sec_DirectorTargetsVehicleBinding statement is identical to uptane_2_1_0_fidelity_fixed.spthy")

print("3. oracle")
import importlib.util
spec = importlib.util.spec_from_file_location("gen_oracle_tables", os.path.join(root, "tools", "gen", "gen_oracle_tables.py"))
got = importlib.util.module_from_spec(spec)
spec.loader.exec_module(got)
src = open(os.path.join(M, "oracle.py"), encoding="utf-8").read()
want = got.oracle_text([os.path.join(M, n) for n in ("uptane_2_1_0_split_ecu.spthy", "uptane_2_1_0_fidelity_fixed.spthy",
                                                     "uptane_2_1_0_attacks_and_witnesses.spthy",
                                                     "uptane_2_1_0_guided_traces.spthy")])
ok(src == want, "models/oracle.py is exactly the generator's output (tables from the models and lemma tables, core)")
core = src[src.index("# END GENERATED TABLES"):]
all_lemmas = set()
for n in os.listdir(M):
    if n.endswith(".spthy"):
        all_lemmas |= set(re.findall(r"^lemma\s+(\w+)", read(n), re.M))
named = sorted(l for l in all_lemmas if re.search(r"\b%s\b" % re.escape(l), core))
ok(not named, "the ranking code (below the tables) names none of the %d lemmas of the models %s"
   % (len(all_lemmas), named[:4] or ""))
ok(os.access(os.path.join(M, "oracle.py"), os.X_OK), "models/oracle.py is executable")

print("4. campaign plans")
plan = [l.rstrip("\n").split("|") for l in open(os.path.join(root, "tools", "campaign_plan.psv"), encoding="utf-8")
        if l.strip() and not l.startswith("#")]
optplan = [l.rstrip("\n").split("|") for l in open(os.path.join(root, "tools", "campaign_plan_optional.psv"),
                                                    encoding="utf-8") if l.strip() and not l.startswith("#")]
ids = [p[0] for p in plan + optplan]
ok(len(ids) == len(set(ids)), "%d active + %d optional runs, run ids unique over both plans" % (len(plan), len(optplan)))
missing, wrongq = [], []
cache = {}
for p in plan + optplan:
    rid, track, kind, model, defines, lemma, quant = p[:7]
    if not os.path.exists(os.path.join(M, model)):
        missing.append(rid + ": no model " + model)
        continue
    if kind != "prove":
        continue
    key = (model, defines)
    if key not in cache:
        cache[key] = lemmas(preprocess(read(model), set(defines.split())))
    if lemma not in cache[key]:
        missing.append("%s: lemma %s not in %s %s" % (rid, lemma, model, defines))
    elif cache[key][lemma][0] != quant:
        wrongq.append(rid)
ok(not missing, "every planned lemma exists in its model and configuration %s" % (missing[:3] or ""))
ok(not wrongq, "the quantifier recorded in the plan matches the lemma %s" % (wrongq[:3] or ""))

# 4b. closure: a planned theorem is useless if a lemma it rests on is not planned in the same configuration
sys.path.insert(0, os.path.join(root, "tools"))
import model_info as MI  # noqa: E402
by_cfg = {}
for p in plan:
    if p[2] == "prove" and "--bound" not in p[7]:
        by_cfg.setdefault((p[3], " ".join(sorted(p[4].split()))), {})[p[5]] = p
lack_all = []
for (model, defs), runs in sorted(by_cfg.items()):
    items = MI.lemma_items(read(model), defs.split())
    full = MI.rests_on(items)
    quant = dict((i["name"], i["quantifier"]) for i in items)
    need = set()
    for lemma, p in runs.items():
        if quant.get(lemma) == "all-traces" and p[8] == "verified":
            need |= set(full[lemma])
    lack_all += ["%s[%s]:%s" % (model, defs, x) for x in sorted(need - set(runs))]
ok(not lack_all, "every lemma a planned theorem rests on is planned in the same model and -D configuration %s"
   % (lack_all[:4] or ""))
# exists-trace lemmas must not have any reuse lemma in scope (their result must not depend on helpers)
scoped = []
for model in sorted(set(p[3] for p in plan)):
    items = MI.lemma_items(read(model), ())
    vis = MI.visible_reuse(items)
    scoped += [i["name"] for i in items if i["quantifier"] == "exists-trace" and vis[i["name"]]]
ok(not scoped, "no reuse lemma is in scope of any exists-trace lemma %s" % (scoped[:3] or ""))

print("5. helper scoping")
for tsv, model in [("lemma_deps_split.tsv", "uptane_2_1_0_split_ecu.spthy"),
                   ("lemma_deps_fidelity.tsv", "uptane_2_1_0_fidelity_fixed.spthy")]:
    text = strip_comments(read(model))
    heads = {}
    for m in re.finditer(r"^lemma\s+(\w+)\s*\[([^\]]*)\]", text, re.M):
        heads.setdefault(m.group(1), set()).update(x.strip()[len("hide_lemma="):] for x in m.group(2).split(",")
                                                   if x.strip().startswith("hide_lemma="))
    order = [m.group(1) for m in re.finditer(r"^lemma\s+(\w+)", text, re.M)]
    reuse = set(m.group(1) for m in re.finditer(r"^lemma\s+(\w+)\s*\[[^\]]*\breuse\b", text, re.M))
    bad = []
    n = 0
    for line in open(os.path.join(root, "tools", "gen", tsv), encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f = line.rstrip("\n").split("\t")
        name, direct = f[0], ([] if f[3] == "-" else f[3].split(","))
        n += 1
        earlier = [x for x in order[:order.index(name)] if x in reuse and not x.startswith("Aux_")]
        visible = set(earlier) - heads.get(name, set())
        if visible != set(direct):
            bad.append("%s: visible %s, listed %s" % (name, sorted(visible - set(direct)), sorted(set(direct) - visible)))
    ok(not bad, "%s: for %d lemmas the visible helpers are exactly the listed ones %s" % (model, n, bad[:2] or ""))

print("6. invariant I2 by construction")
import split_lemmas as SL                     # noqa: E402  (tools/gen)
import spthy_tools as T                       # noqa: E402
for model in ("uptane_2_1_0_split_ecu.spthy", "uptane_2_1_0_fidelity_fixed.spthy"):
    res = read(model)
    pos = SL.nat_positions(res)
    lines = res.split("\n")
    bad = []
    for name, a0, b0 in T.rule_spans(lines):
        r = T.parse_rule("\n".join(lines[a0:b0 + 1]))
        prem = {}
        for f in r.prems:
            fa = T.fact_args(T.expand(f, r.lets))
            if fa and fa[0].startswith("Ecu"):
                prem[fa[0]] = fa[1]
        for f in r.concs:
            fa = T.fact_args(T.expand(f, r.lets))
            if not fa or not fa[0].startswith("Ecu") or fa[0][3:] not in pos:
                continue
            for k in pos[fa[0][3:]]:
                arg = fa[1][k].strip()
                nat = re.fullmatch(r"(%[A-Za-z_0-9]+|%1)(\s*%\+\s*(%[A-Za-z_0-9]+|%1))*", arg)
                if not nat and not (fa[0] in prem and prem[fa[0]][k].strip() == arg):
                    bad.append("%s %s.%d=%s" % (name.split("_")[0], fa[0], k, arg))
    ok(not bad, "%s: every write at the %d natural-number store positions is a nat term or a copy %s"
       % (model, sum(len(v) for v in pos.values()), bad[:3] or ""))

print("RESULT: %s" % ("all checks passed" if FAIL == 0 else "%d CHECK(S) FAILED" % FAIL))
sys.exit(1 if FAIL else 0)
