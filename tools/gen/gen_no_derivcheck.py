"""Strip [no_derivcheck] from the five annotated protocol rules (E0, E1, E2, G0, G1) of a model,
to run Tamarin's derivation check without the annotation (Track 1; round 5, review finding R4-m4).

usage: gen_no_derivcheck.py <in.spthy> <out.spthy>
"""
import re
import sys

EXPECTED_RULES = [
    "E0_ImageRepo_SignTopTargets_OneImage",
    "E1_ImageRepo_SignTopTargets_TwoImages",
    "E2_ImageRepo_SignTopTargets_DelegationsOnly",
    "G0_Primary_ReceiveVersionReport",
    "G1_Primary_SendManifest",
]
RE_RULE = re.compile(r"^(rule\s+(\w+))\s+\[no_derivcheck\]:", re.M)


def strip_no_derivcheck(text):
    seen = []

    def repl(m):
        seen.append(m.group(2))
        return m.group(1) + ":"

    out = RE_RULE.sub(repl, text)
    assert sorted(set(seen)) == EXPECTED_RULES, (
        "unexpected rules carrying [no_derivcheck]: %s (expected %s)" % (sorted(set(seen)), EXPECTED_RULES)
    )
    assert "[no_derivcheck]" not in re.sub(r"/\*.*?\*/", "", out, flags=re.S), "stray [no_derivcheck] remains"
    return out, len(seen)


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    text = open(src, encoding="utf-8").read()
    out, count = strip_no_derivcheck(text)
    open(dst, "w", encoding="utf-8", newline="\n").write(out)
    print("no_derivcheck: stripped %d [no_derivcheck] annotation(s) across %d rules -> %s"
          % (count, len(EXPECTED_RULES), dst))
