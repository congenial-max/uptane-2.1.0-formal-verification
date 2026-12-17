"""Build models/uptane_2_1_0_attacks_and_witnesses.spthy from the base model.
The base text is copied unchanged; one block of exists-trace lemmas is inserted between the
original Exec_* lemmas and section 11, so no new lemma sees the [reuse] Aux_* lemmas.
usage: gen_aw.py <base.spthy> <out.spthy>
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lemmas_aw as L

def render(l):
    out = ["/* %s */" % l["comment"]]
    out.append('lemma %s [heuristic=O "oracle.py"]:' % l["name"])
    out.append("  exists-trace")
    out.append('  "Ex %s.' % l["ex"])
    items = list(l["core"])
    for c in l["conj"]:
        items.append(c[1] if isinstance(c, tuple) else L.C[c])
    for n, it in enumerate(items):
        out.append(("       " if n == 0 else "     & ") + it)
    out[-1] += '"'
    txt = "\n".join(out)
    if l.get("defines"):
        txt = "#ifdef %s\n%s\n#endif" % (l["defines"], txt)
    return txt

base = open(sys.argv[1], encoding="utf-8").read()
marker = " *  11. SECURITY LEMMAS"
idx = base.index(marker)
cut = base.rfind("\n/* ====", 0, idx) + 1
head, tail = base[:cut], base[cut:]
bar = "=" * 93
block = []
block.append("/* " + bar)
block.append(" *  10b. RULE WITNESSES  (exists-trace; audit finding F10, roadmap 5.1 item 5)")
block.append(" *  One lemma per rule that no trace of Rounds 1 and 2 contained.  Rules and restrictions of this")
block.append(" *  file are byte-identical to uptane_2_1_0.spthy; these lemmas only add proof obligations.")
block.append(" *  Like the Exec_* lemmas above they are non-vacuity evidence, not security properties.")
block.append(" * " + bar + " */")
block.append("")
for l in L.LEMMAS:
    block.append(render(l)); block.append("")
block.append("/* " + bar)
block.append(" *  10c. ATTACK WITNESSES  (exists-trace; roadmap 5.2, findings F4 and F7)")
block.append(" *  A verified lemma here is a concrete trace of the UNMODIFIED rules.  DOCS/ATTACK_IMPLICATIONS.md")
block.append(" *  shows that the first three imply the negation of the corresponding all-traces lemma.")
block.append(" * " + bar + " */")
block.append("")
for l in L.ATTACKS:
    block.append(render(l)); block.append("")
block.append("")
out = head + "\n".join(block) + tail
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(out)
# the original text must survive untouched on both sides of the inserted block
assert out.startswith(head) and out.endswith(tail) and head + tail == base
print("witness lemmas: %d, attack lemmas: %d, lines: %d" % (len(L.LEMMAS), len(L.ATTACKS), out.count("\n")))
