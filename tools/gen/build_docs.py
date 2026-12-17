#!/usr/bin/env python3
"""build_docs.py <package root> [--results <archive root>]  -- write the generated documents of the package:
     README.md                          (tools/gen/doc_readme.md with the counts of the plan)
     DOCS/AUDIT_TRACEABILITY_MATRIX.md  (tools/gen/doc_matrix.md; the Outcome column is filled from the
                                         verdicts under <archive root>/by_lemma when --results is given)
     DOCS/REFACTORING_EQUIVALENCE.md    (hand-written text + the per-rule table of gen_split.py)
     DOCS/LEMMA_DEPENDENCIES.md         (helper lemmas, invariants, observer actions, what each lemma rests on)
     DOCS/ATTACK_IMPLICATIONS.md, DOCS/MODELLING_NOTES.md, DOCS/ABSTRACTION_REGISTER.md
                                        (tools/gen/doc_*.md; run ids checked against the plan)
Everything that can be read from the models, the lemma tables or the verdicts is read from them, not typed.
The output depends only on these inputs (no time stamps), so tools/gen/regenerate_models.sh can compare it."""
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
root = os.path.abspath(sys.argv[1])
RESULTS = os.path.abspath(sys.argv[sys.argv.index("--results") + 1]) if "--results" in sys.argv else None
if RESULTS and not any(os.path.isfile(os.path.join(RESULTS, "by_lemma", d, "verdict.txt"))
                       for d in (os.listdir(os.path.join(RESULTS, "by_lemma"))
                                 if os.path.isdir(os.path.join(RESULTS, "by_lemma")) else [])):
    RESULTS = None              # an archive without any verdict: the documents of a package that has not run
sys.path.insert(0, os.path.join(root, "tools"))
import model_info as MI          # noqa: E402
import gen_split as GS           # noqa: E402
import split_lemmas as SL        # noqa: E402
import fidelity_lemmas as FL     # noqa: E402

M = os.path.join(root, "models")


def read(name):
    return open(os.path.join(M, name), encoding="utf-8").read()


# --------------------------------------------------------------------------- REFACTORING_EQUIVALENCE.md
base = read("uptane_2_1_0_base.spthy")
res, table, nrules = GS.build(base, "Uptane_2_1_0_SplitEcu")
n_ecu = sum(1 for t in table if not t[0].startswith("D"))
n_other = nrules - n_ecu - 2
ecu_names = set(t[0] for t in table)
n_other_obs = sum(1 for k in GS.EXTRA_ACTIONS if k not in ecu_names)
n_tm = sum(1 for t in table if any("time: base pattern `%tm`" in d for d in t[4]))
n_whole = sum(1 for t in table if any(d.startswith("whole state") for d in t[4]))
assert n_ecu == 47 and nrules == 76
for t in table:                                  # the three kinds named in the text are the only ones
    for d in t[4]:
        assert ("(shape only)" in d and "`%tm`" in d) or "matched by variables only" in d \
            or d.startswith("whole state"), (t[0], d)
head = open(os.path.join(HERE, "doc_refactoring_head.md"), encoding="utf-8").read()
for k, v in (("{{N_OTHER}}", n_other), ("{{N_OTHER_OBS}}", n_other_obs), ("{{N_TM}}", n_tm), ("{{N_WHOLE}}", n_whole)):
    assert k in head, k
    head = head.replace(k, str(v))
rows = ["| Rule | Phase in | Phase out | Stores read (r) / written (w) | What the original pattern required of the other state |",
        "|---|---|---|---|---|"]
for name, pin, pout, touched, dropped in table:
    st = ", ".join("%s %s" % (k, v) for k, v in touched.items()) or "none"
    if name.startswith("D"):
        st = "creates the program counter and every store of both ECUs"
        pin = "-"
    rows.append("| %s | %s | %s | %s | %s |" % (name, pin, pout, st, "; ".join(dropped) or "nothing"))
open(os.path.join(root, "DOCS", "REFACTORING_EQUIVALENCE.md"), "w", encoding="utf-8", newline="\n").write(
    head + "\n".join(rows) + "\n")

# --------------------------------------------------------------------------- README.md, documents with counts
def load_psv(name):
    path = os.path.join(root, "tools", name)
    if not os.path.exists(path):
        return []
    return [l.rstrip("\n").split("|") for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]


plan = load_psv("campaign_plan.psv")
optional = load_psv("campaign_plan_optional.psv")
by_track = collections.Counter(p[1] for p in plan)


def phase_of(p):
    target = p[2] == "prove" and p[6] == "all-traces" and p[5].startswith(("Sec_", "Obs_")) and not p[0].startswith("h")
    return 0 if not target else (1 if p[8] == "verified" else 2)


ph = collections.Counter(phase_of(p) for p in plan)
COUNTS = {"N_TOTAL": len(plan), "N_T1": by_track["01_hygiene"], "N_T2": by_track["02_rule_witnesses"],
          "N_T3": by_track["03_attacks"], "N_T4": by_track["04_split_ecu_safety"], "N_T5": by_track["05_fidelity_fixes"],
          "N_HELPERS": len(SL.H), "N_PH0": ph[0], "N_PH1": ph[1], "N_OPT": len(optional),
          "N_INV": len(SL.INV_NAMES), "N_SW": sum(1 for p in plan if p[0].startswith("sw_")),
          "N_FW": sum(1 for p in plan if p[0].startswith("f_Exec_")),
          "N_NRB": sum(1 for p in plan if p[0].startswith("sNRB_")),
          "N_TB": sum(1 for p in plan if p[0].startswith("sTB_"))}
ALL_IDS = [p[0] for p in plan + optional]
SHORT = collections.defaultdict(list)
for _i in ALL_IDS:
    SHORT[_i.split("_")[0]].append(_i)
ID_TOKEN = re.compile(r"`((?:[hwas]\d+[a-z]?|f[FSNR]?_[A-Za-z0-9_*]+|s(?:[hiw]|NRB|TB)_[A-Za-z0-9_*]+))`")


def check_ids(src, t):
    """Every run id a document names (in backticks) must exist in the active or the optional plan."""
    for tok in ID_TOKEN.findall(t):
        if tok.endswith("*"):
            assert any(i.startswith(tok[:-1]) for i in ALL_IDS), (src, tok)
        else:
            assert tok in ALL_IDS or tok in SHORT, (src, tok)


# ---- outcomes (only with --results): verdicts and proof status read from the archive
VERDICT, STATUS = {}, {}
if RESULTS:
    import build_final_reports as BFR          # noqa: E402  (tools/ of the package)
    _recs = BFR.load_records(RESULTS)
    for _r in _recs:
        VERDICT[_r.get("run_id")] = _r
    for _cfg in BFR.proof_status(RESULTS, _recs):
        for _row in _cfg["rows"]:
            if _row["run_id"] not in ("-", None):
                STATUS[_row["run_id"]] = _row["status"]


def expand_ids(cell):
    """Run ids named in a table row: exact ids, short ids (s202), ranges (s200-s203) and prefixes (sh_*)."""
    out = []
    toks = ID_TOKEN.findall(cell)
    for m in re.finditer(r"`([hwas])(\d+)`-`[hwas](\d+)`", cell):
        for n in range(int(m.group(2)), int(m.group(3)) + 1):
            for i in SHORT.get("%s%d" % (m.group(1), n), []) + SHORT.get("%s%02d" % (m.group(1), n), []):
                if i not in out:
                    out.append(i)
    for tok in toks:
        cand = [i for i in ALL_IDS if i.startswith(tok[:-1])] if tok.endswith("*") else \
            ([tok] if tok in ALL_IDS else SHORT.get(tok, []))
        for i in cand:
            if i not in out:
                out.append(i)
    return out


def outcome(cell):
    ids = expand_ids(cell)
    if not ids:
        return "-"
    if not RESULTS:
        return "not run yet"
    cnt = collections.Counter()
    open_ids = []
    for i in ids:
        r = VERDICT.get(i)
        if r is None:
            st = "not run" + (" (optional)" if i in set(p[0] for p in optional) else "")
        else:
            v = r.get("verdict", "?")
            st = STATUS.get(i) if STATUS.get(i) in ("PROVED", "CONDITIONAL", "VOID") else \
                ("no verdict" if v.startswith("no verdict") else v)
        cnt[st] += 1
        if st not in ("verified", "falsified", "PROVED", "wf_ok", "wf_warnings") and not st.startswith(("precomputed", "not run (optional)")):
            open_ids.append(i.split("_")[0] if len(SHORT.get(i.split("_")[0], [])) == 1 else i)
    if len(ids) == 1:
        return next(iter(cnt))
    txt = ", ".join("%d %s" % (n, k) for k, n in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0])))
    if open_ids:
        txt += " (open: %s)" % ", ".join("`%s`" % x for x in open_ids[:6]) + (" and %d more" % (len(open_ids) - 6)
                                                                          if len(open_ids) > 6 else "")
    return txt


def split_md_row(line):
    """Split a Markdown table row on unescaped '|' characters outside backtick code spans."""
    s = line.strip()
    assert s.startswith("|") and s.endswith("|"), line
    body = s[1:-1]
    cells, cur, in_code, esc = [], [], False, False
    for ch in body:
        if esc:
            cur.append(ch)
            esc = False
        elif ch == "\\" and not in_code:
            cur.append(ch)
            esc = True
        elif ch == "`":
            in_code = not in_code
            cur.append(ch)
        elif ch == "|" and not in_code:
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    cells.append("".join(cur).strip())
    return cells


def fill_outcomes(t):
    """Fill {{OUTCOME}} cells using ONLY the table's Runs / This campaign column (R6-m2)."""
    lines = []
    run_col, n_cols = None, None
    for line in t.split("\n"):
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = split_md_row(stripped)
            if any(c.lower() in ("runs", "this campaign") for c in cells) and any("outcome" in c.lower() for c in cells):
                run_col = next(i for i, c in enumerate(cells) if c.lower() in ("runs", "this campaign"))
                n_cols = len(cells)
            elif "{{OUTCOME}}" in line:
                assert run_col is not None and len(cells) == n_cols, ("column mismatch for row", len(cells), n_cols, line)
                line = line.replace("{{OUTCOME}}", outcome(cells[run_col]))
        else:
            run_col, n_cols = None, None
        lines.append(line)
    return "\n".join(lines)


GENERATED = [("doc_readme.md", "README.md"),
             ("doc_matrix.md", os.path.join("DOCS", "AUDIT_TRACEABILITY_MATRIX.md")),
             ("doc_attack_implications.md", os.path.join("DOCS", "ATTACK_IMPLICATIONS.md")),
             ("doc_modelling_notes.md", os.path.join("DOCS", "MODELLING_NOTES.md")),
             ("doc_abstraction_register.md", os.path.join("DOCS", "ABSTRACTION_REGISTER.md"))]
for src, dst in GENERATED:
    t = open(os.path.join(HERE, src), encoding="utf-8").read()
    for k, v in COUNTS.items():
        t = t.replace("{{%s}}" % k, str(v))
    t = t.replace("{{OUTCOME_HEADER}}", "Outcome (round 5%s)" % ("" if RESULTS else ": not run yet"))
    t = fill_outcomes(t)
    assert "{{" not in t, (src, re.findall(r"\{\{\w+\}\}", t))
    check_ids(src, t)
    open(os.path.join(root, dst), "w", encoding="utf-8", newline="\n").write(t)

# --------------------------------------------------------------------------- LEMMA_DEPENDENCIES.md
split = read("uptane_2_1_0_split_ecu.spthy")
fid = read("uptane_2_1_0_fidelity_fixed.spthy")


def emitters(text, defs=()):
    tt = MI.strip_comments(MI.preprocess(text, defs))
    cnt = collections.OrderedDict()
    for r in re.finditer(r"^rule\s+(\w+)[^:]*:(.*?)(?=^rule\s|^restriction\s|^lemma\s|\Z)", tt, re.M | re.S):
        for a in sorted(set(re.findall(r"\b(Obs_\w+)\(", r.group(2)))):
            cnt.setdefault(a, []).append(r.group(1).split("_")[0])
    return cnt


em = emitters(split)
emf = emitters(fid, ("FRESH_TIME_ATTESTATION",))


def who(a, table_=None):
    t = (table_ or em).get(a, [])
    return "%d: %s" % (len(t), " ".join(t)) if len(t) <= 12 else "%d rules" % len(t)


OBS = [
    ("Obs_EcuCreated(eh, id, vin)", "the handle `eh` is provisioned for ECU `id` of vehicle `vin`"),
    ("Obs_Ecu(eh, id)", "a step of the ECU with handle `eh` and identifier `id`"),
    ("Obs_InCycle(eh, id, c)", "a step inside update cycle `c` (every step that does not start in phase `'idle'`)"),
    ("Obs_PcIn(eh, id, c, phase, data)", "program-counter content the step consumes"),
    ("Obs_PcOut(eh, id, c, phase, data, rank)", "program-counter content the step produces; `rank` is the position "
     "of the produced phase in the cycle, as a natural number"),
    ("Obs_RankIn(eh, c, rank)", "rank of the phase the step starts from (cycle-start steps: rank of `'idle'` with the new cycle)"),
    ("Obs_TsSnReset(eh, repo)", "a Root update that resets the Timestamp/Snapshot baselines (H04, H13)"),
    ("Obs_CycleTime(eh, id, c, t)", "the cycle's accepted time as carried in the program counter of a Director-phase step"),
    ("Obs_DtvSet(eh, id, c, d)", "the Director Targets check fixes the cycle's time and Director Targets view"),
    ("Obs_CycleTD(eh, id, c, d)", "that view as carried by an Image-phase step"),
    ("Obs_IcSet(eh, id, c, d, ic)", "the Image top-level Targets check fixes the Image metadata view `ic`"),
    ("Obs_CycleIc(eh, id, c, ic)", "that view as carried by a resolution step"),
    ("Obs_Res(eh, id, c, d, tgt, rec, role)", "the record a resolution step currently holds for target ECU `tgt`"),
    ("Obs_Pass2Start(eh, id, c, d)", "the Primary starts resolving the Secondary's image (J12)"),
    ("Obs_Read<S>(eh, fields)", "content of store `<S>` the step consumes"),
    ("Obs_<S>Store(eh, fields)", "content of store `<S>` the step produces (also emitted by D0/D1)"),
    ("Obs_Signed(m, k)", "an honest rule signs payload `m` with key `k`"),
    ("Obs_DirTargetsReleased(vin, v, tp)", "Director releases signed Targets payload `tp` (version `v`) for vehicle `vin` (F1-F3; round 5, R4-M1)"),
    ("Obs_DirTargetsAccepted(x, c, tp)", "ECU `x` in cycle `c` accepts non-empty Director Targets payload `tp` (H08, H09, K06; round 5, R4-M1)"),
    ("Obs_DirEmptyTargetsAccepted(x, c, tp)", "ECU `x` in cycle `c` accepts empty Director Targets payload `tp` (H10; round 5, R4-M1)"),
    ("Obs_RepoInit(rh, R)", "repository `R` is set up with key-state handle `rh`"),
    ("Obs_RepoKeysPrev(rh, R, v, kR, kT, kS, kTs)", "key state of repository `R` (Root version `v`) a signing or rotation step consumes"),
    ("Obs_RepoKeys(rh, R, v, kR, kT, kS, kTs)", "key state it produces"),
]
OBS_F = [
    ("Obs_ClockInit(ck)", "the time source's clock is created"),
    ("Obs_ClockStep(ck)", "a step that consumes the clock (tick or attestation)"),
    ("Obs_Clock(ck, t)", "clock value a step produces"),
    ("Obs_TimeToken(eh, id, c, tok)", "with `-D=FRESH_TIME_ATTESTATION`: the fresh token the ECU creates at cycle start"),
    ("Obs_TimeAttestedFor(t, tok)", "with `-D=FRESH_TIME_ATTESTATION`: the time source attests time `t` for token `tok`"),
]


def obs_rows(lst, table_):
    out = ["| action | meaning | emitted by |", "| --- | --- | --- |"]
    for sig, meaning in lst:
        name = sig.split("(")[0]
        if "<S>" in name:
            pre, post = name.split("<S>")
            names = sorted(a for a in table_ if a.startswith(pre) and a.endswith(post) and a != "Obs_PcOut"
                           and (post or a not in ("Obs_ReadImage",) or True)
                           and (pre == "Obs_Read" or a.endswith("Store")))
            names = [a for a in names if a not in ("Obs_RepoKeys", "Obs_RepoKeysPrev")]
            emit = "%d actions, one per store" % len(names)
        else:
            emit = who(name, table_)
        out.append("| `%s` | %s | %s |" % (sig, meaning, emit))
    return out


items_s = MI.lemma_items(split)
full_s = MI.rests_on(items_s)
vis_s = MI.visible_reuse(items_s)
by_name = dict((h["name"], h) for h in SL.H)
AUX = ["Aux_TimeKeySecrecy", "Aux_RepoKeySecrecy", "Aux_DelegKeySecrecy", "Aux_EcuKeySecrecy"]
LAYERS = [
    ("H0", "State structure of one ECU", "handles, links between consecutive steps on a store, one content per step"),
    ("H1", "Keys and signatures", "the four `Aux_*` secrecy lemmas restated so that they fire on open adversary-knowledge goals"),
    ("H3", "Repository key state", "how a repository's keys evolve across Root rotations"),
    ("H2", "Trusted Root and Snapshot contents of an ECU", "what an ECU's Root store can hold: a released Root, or the key was compromised"),
    ("H5", "One update cycle", "what a step of a cycle knows was checked earlier in the same cycle"),
    ("H4", "Monotone baselines", "versions and counters stored by an ECU never decrease"),
    ("H6", "Version reports", "where stored and relayed reports come from"),
    ("I3", "Phase invariant (round 4)", "which kind of ECU can be in which phase; the induction lemmas behind invariant I3"),
]

L = []
L.append("# Helper lemmas and what each result rests on")
L.append("")
L.append("This file is generated (`tools/gen/build_docs.py`) from the lemma tables and from the shipped models.")
L.append("")
L.append("## 1. How to read a result")
L.append("")
L.append("Tamarin assumes every visible `[reuse]` lemma when it proves a later lemma, and it does not check that")
L.append("the reused lemma was proved. In the split-ECU and fidelity models each lemma hides, with")
L.append("`[hide_lemma=...]`, every helper it is not meant to use. So the set of lemmas a proof may rely on is")
L.append("written in the model, and `tools/model_info.py` reads it back from there.")
L.append("")
L.append("- `verified` for a lemma is a proof only if every lemma it rests on (last column of the tables below,")
L.append("  transitively) is `verified` in the same model with the same `-D` flags.")
L.append("- After a campaign, `PROOF_STATUS.md` reports exactly this: PROVED, CONDITIONAL (a lemma it rests on is")
L.append("  still open) or VOID (a lemma it rests on is falsified).")
L.append("- `falsified` needs no helper: the counterexample is a trace of the model.")
L.append("- The four original `Aux_*` lemmas are `[reuse]` and are not hidden anywhere, as in the original model.")
L.append("  Every all-traces lemma after them therefore rests on them too. They are counted in the tables.")
L.append("- Exists-trace lemmas (`Exec_*`, `Attack_*`) are placed before all reuse lemmas. No helper is in scope")
L.append("  for them, and a trace they find is a trace whatever the helpers say.")
L.append("")
L.append("## 2. Observer actions")
L.append("")
L.append("All actions named `Obs_` were added by the refactoring. No restriction mentions them, so they do not")
L.append("change which traces exist; they only give lemmas something to refer to. `<S>` ranges over the stores.")
L.append("")
L += obs_rows(OBS, em)
L.append("")
L.append("Additional observers of the fidelity model:")
L.append("")
L += obs_rows(OBS_F, emf)
L.append("")
L.append("## 3. Three lemma shapes that keep the proofs small")
L.append("")
L.append("A monotonicity property of a store (\"the trusted Root version never decreases\") is an induction over the")
L.append("steps that touch the store. Stated naively, Tamarin must resolve where the store fact of the earlier step")
L.append("came from, for every pair of rules, and the proof does not finish. Three shapes avoid this.")
L.append("")
L.append("**Link lemma** (`H0_Link_<S>`, `H0_Link_Pc`, `H3_RepoKeysPrev`, `F4_ClockOrigin`). What a step reads was")
L.append("produced by an earlier step, and no step that produces the same store lies between:")
L.append("")
L.append("    All eh v #j. Obs_ReadRcOwn(eh, v) @ #j")
L.append("      ==> Ex #p. Obs_RcOwnStore(eh, v) @ #p & #p < #j")
L.append("            & not (Ex w #i. Obs_RcOwnStore(eh, w) @ #i & #p < #i & #i < #j)")
L.append("")
L.append("It is proved once per store, directly from the fact that the store is an injective fact (created once")
L.append("with a fresh handle, then only consumed and re-produced). No induction is needed.")
L.append("")
L.append("**Functionality lemma** (`H0_Fun_<S>`, `H0_Fun_Pc`, `H3_Fun_RepoKeys`, `F4_Fun_Clock`). One step produces")
L.append("one content per handle: two `Obs_<S>Store(eh, ...)` actions at the same step have equal arguments.")
L.append("")
L.append("**Chain lemma in three-way form** (`H4_*`, `H3_RepoVersion`, `H5_Rank`, `F4_ClockMonotonic`), as in the")
L.append("Yubikey example of the Tamarin book:")
L.append("")
L.append("    All eh v w #i #j. Obs_RcOwnStore(eh, v) @ #i & Obs_RcOwnStore(eh, w) @ #j")
L.append("      ==> (#i < #j & (v = w | v << w)) | #j < #i | #i = #j")
L.append("")
L.append("It is proved by induction with the link and functionality lemmas in scope. The link lemma gives the")
L.append("predecessor `#p` of `#j`; either `#i` is `#p` (functionality makes the contents equal, and the rule at `#j`")
L.append("relates what it read to what it wrote) or `#i` lies before `#p` (induction hypothesis). The proof never")
L.append("resolves a store premise and never looks at the rule of the earlier step.")
L.append("")
L.append("## 4. Helper lemmas of the split-ECU model (%d)" % len(SL.H))
L.append("")
L.append("\"uses\" = helpers visible in its proof (everything else is hidden). \"rests on\" = number of lemmas the")
L.append("result depends on transitively, including the `Aux_*` lemmas.")
for g, title, blurb in LAYERS:
    hs = [h for h in SL.H if h["group"] == g]
    if not hs:
        continue
    L.append("")
    L.append("### %s. %s" % (g, title))
    L.append("")
    L.append(blurb[0].upper() + blurb[1:] + ".")
    L.append("")
    L.append("| lemma | induction | uses | rests on | statement in words |")
    L.append("| --- | --- | --- | ---: | --- |")
    for h in hs:
        uses = [u for u in vis_s[h["name"]] if u not in AUX]
        assert sorted(uses) == sorted(h["uses"]), (h["name"], uses, h["uses"])
        L.append("| `%s` | %s | %s | %d | %s |" % (h["name"], "yes" if h["ind"] else "no",
                                                 ", ".join(uses) or "-", len(full_s[h["name"]]),
                                                 " ".join(h["why"].split())))
assert sum(len([h for h in SL.H if h["group"] == g]) for g, _, _ in LAYERS) == len(SL.H)

L.append("")
L.append("### Refactoring invariants I1-I3 (round 4)")
L.append("")
L.append("Machine-checked forms of the invariants of `DOCS/REFACTORING_EQUIVALENCE.md`, section 3. They are")
L.append("all-traces lemmas without `[reuse]`: nothing rests on them; each is a verification target of its own")
L.append("(`si_*` on the split-ECU model, `f_I*` on the fidelity model).")
L.append("")
L.append("| lemma | uses | rests on | statement in words |")
L.append("| --- | --- | ---: | --- |")
for name in SL.INV_NAMES:
    t_ = SL.INV.get(name) or {"uses": [], "why": "I2 (generated from the rules): every value written to a store "
                                               "position that some rule reads as a natural number is one."}
    uses = [u for u in vis_s[name] if u not in AUX]
    assert sorted(uses) == sorted(t_["uses"]), (name, uses, t_["uses"])
    L.append("| `%s` | %s | %d | %s |" % (name, ", ".join(uses) or "-", len(full_s[name]), " ".join(t_["why"].split())))
L.append("")
L.append("## 5. Security and observation lemmas of the split-ECU model")
L.append("")
L.append("The 14 original security/observation statements are unchanged; round 5 adds `Sec_NoMixAndMatch_JointTargets` (F5, R4-M2) and `Sec_FastForwardRecovery_RootKeyOnly` (N2-immune FFR exemption, R4-m10) directly on the Standard-faithful split-ECU model. \"expected\" is the hypothesis recorded in the plan.")
L.append("")
L.append("| lemma | expected | helpers visible in its proof | rests on |")
L.append("| --- | --- | --- | ---: |")
for name, t in list(SL.TARGETS.items()) + list(SL.SPLIT_NEW.items()):
    uses = [u for u in vis_s[name] if u not in AUX]
    assert sorted(uses) == sorted(t["uses"]), (name, uses, t["uses"])
    L.append("| `%s` | %s | %s | %d |" % (name, t["expect"], ", ".join(uses) or "none (only `Aux_*`)", len(full_s[name])))
L.append("")
L.append("The three lemmas expected to be falsified hide every helper, so the search for their counterexample")
L.append("is not narrowed by anything except the `Aux_*` lemmas.")
L.append("")
L.append("Round 5b (review finding R5-m4) additionally proves the verbatim payload-level")
L.append("`Sec_DirectorTargetsVehicleBinding` theorem on the unhardened Standard-faithful split-ECU rules via the")
L.append("companion theory `uptane_2_1_0_split_ecu_targets_binding.spthy` (`sTB_Sec_DirectorTargetsVehicleBinding`,")
L.append("together with all 13 of its transitive dependencies `sTB_Aux_*` and `sTB_H*` in the same theory; visible")
L.append("helpers: `H2_ReadDirRoot`, `H0_AuthorizedVin`, `H1_KU_RepoKey`, `H3_RepoKeysPrev`, `H3_RepoKeysOrigin`,")
L.append("`H3_RootKeys`, `H3_KeyCreatedOnce`).")

L.append("")
L.append("## 6. Fidelity model")
L.append("")
L.append("`uptane_2_1_0_fidelity_fixed.spthy` contains all helpers of the split-ECU model with the same statements")
L.append("(one exception below) and the same scoping, plus the clock helpers and the new lemmas. A helper must be")
L.append("proved again in every configuration in which it is used: the plan repeats the helper runs per `-D` flag.")
L.append("")
CFGS = [("default", ()), ("FRESH_TIME_ATTESTATION", ("FRESH_TIME_ATTESTATION",)),
        ("SEPARATE_SUPPLIER_COMPROMISE", ("SEPARATE_SUPPLIER_COMPROMISE",))]
split_names = set(i["name"] for i in items_s)
seen = set()
L.append("| lemma | configuration | kind | helpers visible in its proof (without `Aux_*`) | rests on |")
L.append("| --- | --- | --- | --- | ---: |")
for cname, defs in CFGS:
    its = MI.lemma_items(fid, defs)
    full = MI.rests_on(its)
    vis = MI.visible_reuse(its)
    for it in its:
        n = it["name"]
        if it["quantifier"] != "all-traces" or n in split_names:
            continue
        key = (n, tuple(vis[n]))
        if key in seen:
            continue
        seen.add(key)
        other = [c for c, d in CFGS if c != cname and any(i["name"] == n for i in MI.lemma_items(fid, d))]
        where = "every configuration" if len(other) == len(CFGS) - 1 else \
            ("`-D=%s`" % cname if cname != "default" else "without `-D=FRESH_TIME_ATTESTATION`"
             if n == "Obs_NoFreeze_WallClock" else "default")
        uses = [u for u in vis[n] if u not in AUX]
        L.append("| `%s` | %s | %s | %s | %d |" % (n, where, "helper" if it["reuse"] else "security / observation",
                                                 ", ".join(uses) or "none", len(full[n])))
L.append("")
L.append("Statement that differs from the split-ECU model: with `-D=SEPARATE_SUPPLIER_COMPROMISE`, the helper")
L.append("`H5_ImageAuthorized` has a third alternative (the record was resolved through a delegated role whose key was")
L.append("compromised), because in that configuration a compromised supplier key no longer counts as a compromise of")
L.append("the Image repository.")
L.append("")
L.append("With `-D=OMIT_MANIFEST_NONCE_CHECK` and `-D=OMIT_RELEASE_COUNTER_CHECK` only the two `Attack_*` lemmas are")
L.append("planned. These configurations remove a check on purpose; no security lemma is claimed for them.")
open(os.path.join(root, "DOCS", "LEMMA_DEPENDENCIES.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print("wrote DOCS/REFACTORING_EQUIVALENCE.md (%d rule rows) and DOCS/LEMMA_DEPENDENCIES.md (%d helpers)"
      % (len(table), len(SL.H)))
