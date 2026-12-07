"""Small parsing helpers for the Uptane .spthy rule format (used by the model generators).

The base model writes every rule as

    rule NAME [attrs]:
        let a = term
            b = term
        in
        [ premises ]
      --[ actions ]->
        [ conclusions ]

with no comments inside a rule body.  These helpers split a rule into its parts and work on
term text (tuples in angle brackets, function applications, sorted variables, quoted constants).
"""
import re
from collections import OrderedDict

TOKEN = re.compile(r"'[^']*'|%[0-9]+|[~$%#]?[A-Za-z_][A-Za-z0-9_]*|%\+|[<>(),\[\]]|\s+|.")


def tokens(s):
    return [t for t in TOKEN.findall(s)]


def norm(s):
    """Normalise white space in a term or fact."""
    s = " ".join(s.split())
    s = s.replace("< ", "<").replace(" >", ">").replace("( ", "(").replace(" )", ")")
    return s


def split_top(s):
    """Split at commas that are not nested in <>, () or []."""
    out, depth, cur = [], 0, []
    for t in tokens(s):
        if t in "<([":
            depth += 1
        elif t in ">)]":
            depth -= 1
        if t == "," and depth == 0:
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(t)
    last = "".join(cur).strip()
    if last:
        out.append(last)
    return out


def tuple_parts(term):
    """Components of <a, b, c> (None when the term is not a tuple)."""
    t = term.strip()
    if not (t.startswith("<") and t.endswith(">")):
        return None
    depth = 0
    toks = tokens(t)
    for n, tok in enumerate(toks):
        if tok == "<":
            depth += 1
        elif tok == ">":
            depth -= 1
            if depth == 0 and n != len(toks) - 1:
                return None
    return split_top(t[1:-1])


def right_flat(term, n):
    """First n components of a right-nested tuple: <a, b, c, d> with n = 2 gives [a, b]."""
    parts = tuple_parts(term)
    if parts is None or len(parts) < n:
        return None
    return parts[:n]


def expand(term, lets, only=None):
    """Replace let-bound names by their definitions (recursively).
    only: optional set of names that may be expanded."""
    toks = tokens(term)
    out = []
    for n, t in enumerate(toks):
        if t in lets and (only is None or t in only):
            nxt = next((x for x in toks[n + 1:] if not x.isspace()), "")
            if nxt != "(":
                out.append(expand(lets[t], lets, only))
                continue
        out.append(t)
    return "".join(out)


def variables(term):
    """Variable tokens of a term (sorted variables keep their prefix)."""
    toks = [t for t in tokens(term) if not t.isspace()]
    vs = set()
    for n, t in enumerate(toks):
        if re.fullmatch(r"[~$%#]?[A-Za-z_][A-Za-z0-9_]*", t):
            if n + 1 < len(toks) and toks[n + 1] == "(":
                continue                                  # function or fact symbol
            vs.add(t)
    return vs


def names_used(text):
    return set(t for t in tokens(text) if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", t))


class Rule:
    def __init__(self, name, attrs, lets, prems, acts, concs):
        self.name, self.attrs, self.lets = name, attrs, lets
        self.prems, self.acts, self.concs = prems, acts, concs

    def render(self):
        out = ["rule %s%s:" % (self.name, (" " + self.attrs) if self.attrs else "")]
        used = names_used(" ".join(self.prems + self.acts + self.concs))
        lets = OrderedDict(self.lets)
        # drop bindings that nothing refers to any more (repeat: bindings refer to each other)
        changed = True
        while changed:
            changed = False
            for k in list(lets):
                others = " ".join(v for kk, v in lets.items() if kk != k)
                if k not in used and k not in names_used(others):
                    del lets[k]
                    changed = True
        if lets:
            w = max(len(k) for k in lets)
            first = True
            for k, v in lets.items():
                out.append("    %s %s = %s" % ("let" if first else "   ", k.ljust(w), v))
                first = False
            out.append("    in")
        out.append("    [ " + ",\n      ".join(self.prems) + " ]")
        if self.acts:
            out.append("  --[ " + ",\n      ".join(self.acts) + " ]->")
        else:
            out.append("  -->")
        out.append("    [ " + ",\n      ".join(self.concs) + " ]")
        return "\n".join(out)


def _bracket_block(text, start):
    """text[start] == '[' ; return (inner, index after the matching ']')."""
    assert text[start] == "[", text[start:start + 30]
    depth = 0
    for n in range(start, len(text)):
        if text[n] == "[":
            depth += 1
        elif text[n] == "]":
            depth -= 1
            if depth == 0:
                return text[start + 1:n], n + 1
    raise ValueError("unbalanced brackets")


def parse_rule(text):
    m = re.match(r"rule\s+(\w+)\s*(\[[^\]]*\])?\s*:", text)
    name, attrs = m.group(1), m.group(2) or ""
    body = text[m.end():]
    lets = OrderedDict()
    mm = re.match(r"\s*let\b", body)
    if mm:
        idx = re.search(r"\n[ \t]*in[ \t]*\n", body)
        let_text = body[mm.end():idx.start()]
        body = body[idx.end():]
        cur = None
        for line in let_text.split("\n"):
            b = re.match(r"^\s*([A-Za-z_]\w*)\s+=\s+(.*)$", line)
            if b:
                cur = b.group(1)
                lets[cur] = b.group(2).strip()
            elif line.strip():
                lets[cur] += " " + line.strip()
        for k in lets:
            lets[k] = norm(lets[k])
    p0 = body.index("[")
    prem_text, after = _bracket_block(body, p0)
    rest = body[after:]
    a = re.match(r"\s*--\[", rest)
    if a:
        act_text, after2 = _bracket_block(rest, a.end() - 1)
        rest2 = rest[after2:]
        assert rest2.lstrip().startswith("->"), rest2[:20]
        rest2 = rest2.lstrip()[2:]
        acts = [norm(x) for x in split_top(act_text)]
    else:
        b = re.match(r"\s*-->", rest)
        assert b, rest[:30]
        rest2 = rest[b.end():]
        acts = []
    c0 = rest2.index("[")
    conc_text, _ = _bracket_block(rest2, c0)
    prems = [norm(x) for x in split_top(prem_text)]
    concs = [norm(x) for x in split_top(conc_text)]
    return Rule(name, attrs, lets, prems, acts, concs)


def rule_spans(lines):
    """(name, first line index, last line index) of every rule in a list of source lines."""
    spans, i = [], 0
    while i < len(lines):
        m = re.match(r"^rule (\w+)", lines[i])
        if not m:
            i += 1
            continue
        j = i
        while not re.search(r"\]->|-->", lines[j]):
            j += 1
        depth, k = 0, j
        seg = lines[j].split("->", 1)[1]
        while True:
            depth += seg.count("[") - seg.count("]")
            if depth == 0 and "]" in seg:
                break
            k += 1
            seg = lines[k]
        spans.append((m.group(1), i, k))
        i = k + 1
    return spans


def fact_args(fact):
    """('Name', [args], annotation) of  Name(a, b)[ann]."""
    m = re.match(r"^(!?\w+)\((.*)\)(\[[^\]]*\])?$", fact, re.S)
    if not m:
        return None
    return m.group(1), split_top(m.group(2)), m.group(3) or ""
