#!/usr/bin/env python3
"""
model_info.py -- read lemma lists and reuse dependencies straight from a .spthy model.

Used by build_final_reports.py (which results rest on which helper lemmas), by
check_rule_coverage.py (which models have the same rules) and by the pre-tests.
Nothing here runs Tamarin.  Python >= 3.8, standard library only.

What Tamarin does with a [reuse] lemma (tamarin-prover 1.12.0):
  an all-traces lemma marked [reuse] is assumed in the proof of every lemma that follows it in the
  file, unless that later lemma lists it with hide_lemma=<name>.  Tamarin does not check whether
  the reused lemma has been proved.  So 'verified' for lemma L means 'L follows from the model and
  the reuse lemmas visible to L'.  rests_on() computes that set transitively.
"""
import hashlib
import re

RE_LEMMA = re.compile(
    r'^lemma\s+(\w+)\s*(?:\[([^\]]*)\])?\s*:\s*(exists-trace|all-traces)?\s*"([^"]*)"', re.M)


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def preprocess(text, defines):
    """Apply #ifdef NAME / #else / #endif (the only directives the models use)."""
    defines = set(defines)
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


def norm(s):
    return re.sub(r"\s+", "", s)


def lemma_items(text, defines=()):
    """Lemmas of one configuration, in file order:
    [{'name', 'attrs': [..], 'quantifier', 'formula' (whitespace removed), 'reuse': bool, 'hides': set}]"""
    t = strip_comments(preprocess(text, defines))
    items = []
    for m in RE_LEMMA.finditer(t):
        attrs = [a.strip() for a in (m.group(2) or "").split(",") if a.strip()]
        items.append({
            "name": m.group(1),
            "attrs": attrs,
            "quantifier": m.group(3) or "all-traces",
            "formula": norm(m.group(4)),
            "reuse": "reuse" in attrs,
            "hides": set(a[len("hide_lemma="):].strip() for a in attrs if a.startswith("hide_lemma=")),
        })
    return items


def visible_reuse(items):
    """name -> list of reuse lemmas that Tamarin assumes in the proof of that lemma (direct only)."""
    vis, earlier = {}, []
    for it in items:
        vis[it["name"]] = [n for n in earlier if n not in it["hides"]]
        if it["reuse"] and it["quantifier"] == "all-traces":
            earlier.append(it["name"])
    return vis


def rests_on(items):
    """name -> ordered list of every reuse lemma the result for that lemma depends on (transitive)."""
    vis = visible_reuse(items)
    full = {}
    for it in items:                       # file order: everything a lemma can see is already done
        seen, order = set(), []
        for d in vis[it["name"]]:
            for x in [d] + full.get(d, []):
                if x not in seen:
                    seen.add(x)
                    order.append(x)
        full[it["name"]] = order
    return full


def rules_fingerprint(text, defines=()):
    """sha256 of the rules and restrictions of one configuration (comments, lemmas and layout ignored).
    Two models with the same fingerprint have the same rules, so a trace of one is a trace of the other."""
    t = strip_comments(preprocess(text, defines))
    t = re.sub(r'^lemma\s.*?(?=^rule\s|^restriction\s|^lemma\s|^end\b|\Z)', "", t, flags=re.M | re.S)
    t = re.sub(r"^theory\s+\w+", "theory T", t, flags=re.M)
    return hashlib.sha256(norm(t).encode("utf-8")).hexdigest()


def rule_names(text, defines=()):
    t = strip_comments(preprocess(text, defines))
    seen, out = set(), []
    for n in re.findall(r"^rule\s+([A-Za-z0-9_]+)", t, re.M):
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        sys.exit("usage: model_info.py <model.spthy> [DEFINE ...]   (prints lemma, quantifier, what it rests on)")
    txt = open(sys.argv[1], encoding="utf-8").read()
    its = lemma_items(txt, sys.argv[2:])
    full = rests_on(its)
    print("# rules fingerprint: %s  (%d rules)" % (rules_fingerprint(txt, sys.argv[2:])[:16], len(rule_names(txt, sys.argv[2:]))))
    for it in its:
        deps = full[it["name"]] if it["quantifier"] == "all-traces" else []
        print("%s\t%s\t%s\t%s" % (it["name"], it["quantifier"], "reuse" if it["reuse"] else "-", ",".join(deps) or "-"))
