

# =============================================================================================
#  Everything below is hand-written.  No lemma name appears in it: what a lemma needs is read from
#  LEMMA_PROFILE, which tools/gen/gen_oracle_tables.py derives from the lemma tables and the models.
# =============================================================================================
import re
import sys

KU_ANY = re.compile(r"^\s*!KU\(")
KU_FRESH = re.compile(r"^\s*!KU\(\s*~([A-Za-z][A-Za-z0-9_]*)(?:\.[0-9]+)?\s*\)")
KU_CRYPTO = re.compile(r"^\s*!KU\(\s*(sign|senc|aenc)\(")
KU_SIGN = re.compile(r"^\s*!KU\(\s*sign\(")
KU_SIGN_KNOWN_KEY = re.compile(r",\s*~[A-Za-z][A-Za-z0-9_.]*\s*\)\s*\)\s*@\s*#")  # sign(m, ~k)
KU_HASH = re.compile(r"^\s*!KU\(\s*h\(")
KU_REPORT_SIG = re.compile(r"^\s*!KU\(\s*sign\(\s*<\s*'(ecu_version_report|vehicle_manifest)'")
ECU = re.compile(r"^\s*Ecu\(")
ECUPC = re.compile(r"^\s*EcuPc\(")
STORE = re.compile(r"^\s*Ecu(Time|Image|RcOwn|RcPeer|DirRoot|DirTsSn|DirTgVer|ImgRoot|ImgTsSn|ImgTgVer|"
                   r"DelAVer|DelBVer|OwnReport|PeerReport)\(")
PREMISE = re.compile(r"▶\s*([₀-₉]+)\s*#([A-Za-z_]+)(?:\.([0-9]+))?")
NODE_EQ_DISJ = re.compile(r"^\s*\(?\s*#[\w.]+\s*=\s*#[\w.]+\s*\)?(\s*(∥|\|\|)\s*\(?\s*#[\w.]+\s*=\s*#[\w.]+\s*\)?)+\s*$")
SUBSCRIPT = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
PERSISTENT = re.compile(r"^\s*!(?!KU|KD)[A-Za-z]+\(")
STATE = re.compile(r"^\s*(DirPending|DirVeh|ImgRepo|RepoKeys|RelCtr|Clock)\(")
ACTION = re.compile(r"^\s*([A-Za-z_]+)\(.*@\s*#")          # "Fact( ... ) @ #t" (non-KU action goals)
DISJ = re.compile(r"∥|\|\|")
SUBTERM = re.compile(r"⊏|<<")
LAST = re.compile(r"last\(")
ANY_ACTION = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\(.*@\s*#([A-Za-z_]+)(\.[0-9]+)?\s*$")
PREMISE_FACT = re.compile(r"^\s*(!?[A-Za-z_][A-Za-z0-9_]*)\(")
LOOPING = re.compile(r"^\s*(RepoKeys|ImgRepo|DirVeh|RelCtr|Clock|DirPending)\(")
IDLE_PC = re.compile(r"^\s*EcuPc\([^,]*,[^,]*,\s*'none'\s*,\s*'idle'")
PURE_ORDER_DISJ = re.compile(r"^\s*\(?\s*#[\w.]+\s*(<|=)\s*#[\w.]+\s*\)?(\s*(∥|\|\|)\s*\(?\s*#[\w.]+\s*(<|=)\s*#[\w.]+\s*\)?)+\s*$")
NEG_EQ_DISJ = re.compile(r"^\s*\(\s*¬\([^()]+\)\s*\)(?:\s*(?:∥|\|\|)\s*\(\s*¬\([^()]+\)\s*\))+\s*$")
NAT_DISJ = re.compile(r"^\s*\(?\s*[%\w.+() ]+(=|⊏)\s*[%\w.+() ]+\)?(\s*(∥|\|\|)\s*\(?\s*[%\w.+() ]+(=|⊏)\s*[%\w.+() ]+\)?)+\s*$")

# exists-trace ranking: action goals by the number of rules that carry them (fewer first)
ACTION_RANK = {
    "InstalledFromEncrypted": 102, "Install": 101,
    "PrimarySendImage": 96, "ManifestAccepted": 96, "ManifestSent": 96,
    "DirectorEncryptedFor": 96, "CompromiseKey": 96,
    "TsSnRotation": 96, "Abort": 96, "CycleEnd": 96, "CycleStart": 95,
    "AuthorizeImage": 94, "TrustMetadata": 94,
    "ResolvedViaDelegation": 100, "ImageMetadataResolved": 91,
}
DEFAULT_PROFILE = None      # a lemma without a profile gets no ranking (Tamarin's own order)


def args_of(text):
    """Top-level arguments of the first fact in a goal, as normalised strings."""
    a = text.find("(")
    if a < 0:
        return []
    depth, out, cur = 0, [], []
    for ch in text[a + 1:]:
        if ch in "(<":
            depth += 1
        elif ch in ")>":
            if depth == 0:
                break
            depth -= 1
        if ch == "," and depth == 0:
            out.append(" ".join("".join(cur).split()))
            cur = []
        else:
            cur.append(ch)
    out.append(" ".join("".join(cur).split()))
    return out


def node_name(m):
    """Full name of the node of a PREMISE match ('p' or 'p.1')."""
    return m.group(2) + ("." + m.group(3) if m.group(3) else "")


def action_node(m):
    """Full name of the node of an ANY_ACTION match."""
    return m.group(2) + (m.group(3) or "")


def premise_of(goal):
    """(premise index, node number) of a premise goal; nodes named in the lemma count as oldest."""
    m = PREMISE.search(goal)
    if not m:
        return (0, -1)
    return (int(m.group(1).translate(SUBSCRIPT)), int(m.group(3)) if m.group(3) else -1)


class Ctx:
    """What a ranking needs to know about one oracle call."""

    def __init__(self, lemma, lines):
        self.lemma = lemma
        self.lines = lines
        self.p = LEMMA_PROFILE.get(lemma, DEFAULT_PROFILE)
        p = self.p or {}
        texts = [l.split(":", 1)[-1] for l in lines]
        self.split_model = any(ECUPC.search(g) or STORE.search(g) for g in texts)
        self.main = set(MAIN_NODES.get(lemma, ()))        # the lemma's own timepoint variables
        self.defer = set(p.get("defer", ()))
        self.helper = bool(p.get("helper"))
        self.struct = self.helper and not p.get("crypto")
        self.report = bool(p.get("report"))
        self.deleg = bool(p.get("deleg"))
        self.pc_regress = bool(p.get("pc_regress"))
        self.target = p.get("target")
        self.own_steps_only = bool(p.get("own_steps_only"))
        self.no_last = bool(p.get("no_last"))
        self.defer_neg_disj = bool(p.get("defer_neg_disj"))
        self.own_base_only = bool(p.get("own_base_only"))
        # (1) program-counter content of the lemma's own steps that is still open.  The step that
        #     produced exactly this content is the "first generation" predecessor, whatever name Tamarin
        #     gave its node (round 3 decided this by the node's name, and two helper proofs failed).
        #     The idle counter is the same in every cycle and never identifies a predecessor.
        self.open_pc = set()
        if self.pc_regress:
            ind = self.main - self.defer
            for g in texts:
                if ECUPC.search(g) and "▶" in g:
                    n = PREMISE.search(g)
                    if n and node_name(n) in ind:
                        a = tuple(args_of(g)[:5])
                        if len(a) == 5 and a[3] != "'idle'":
                            self.open_pc.add(a)
        # (2) identity conflicts: two open premises of the same persistent fact that agree on an
        #     identity argument (IDENTITY_POS: a fresh value or a Unique(..) term of every rule that
        #     creates the fact) but are not identical.  Both come from one creation step, so solving
        #     either merges the two premises or closes the branch at once.
        self.conflict = set()
        self.defer_history = bool(p.get("defer_history"))
        self.bind_first = bool(p.get("bind_first")) and not self.helper     # configuration premises: CONFIG_FACTS
        if p.get("identity_first"):
            groups = {}
            for g in texts:
                if "▶" in g and PERSISTENT.search(g):
                    name = PREMISE_FACT.search(g).group(1)
                    if name in IDENTITY_POS:
                        groups.setdefault(name, []).append(g)
            for name, gs in groups.items():
                if len(gs) < 2:
                    continue
                keys = IDENTITY_POS[name]
                parsed = [(g, args_of(g)) for g in gs]
                for i in range(len(parsed)):
                    for j in range(i + 1, len(parsed)):
                        a, b = parsed[i][1], parsed[j][1]
                        if a == b or len(a) != len(b):
                            continue
                        if any(k < len(a) and a[k] == b[k] and a[k][:1] in ("~", "$") for k in keys):
                            self.conflict.add(parsed[i][0].strip())
                            self.conflict.add(parsed[j][0].strip())

    def is_key(self, goal):
        m = KU_FRESH.search(goal)
        return bool(m and m.group(1) in KEY_NAMES)


# ---------------------------------------------------------------------------------- exists-trace
def rank_exists(c, goal):
    m = ACTION.search(goal)
    if m and m.group(1) in ("InstalledFromEncrypted", "Install", "ResolvedViaDelegation"):
        return ACTION_RANK[m.group(1)]
    if c.is_key(goal):
        return 100
    if KU_ANY.search(goal):
        if KU_CRYPTO.search(goal):
            if c.deleg and KU_SIGN.search(goal) and KU_SIGN_KNOWN_KEY.search(goal):
                return 89
            return 88
        if KU_HASH.search(goal):
            return 45
        return 40
    if PERSISTENT.search(goal):
        return 99
    if ECU.search(goal):
        return 98
    if c.split_model:
        if NODE_EQ_DISJ.search(goal):
            return 98.5          # "this cycle start is one of the lemma's cycle starts": merge at once
        if ECUPC.search(goal):
            return 98            # program-counter chain of an ECU, back to provisioning
        if STORE.search(goal):
            return 89.5          # stores: after every chain exists, before signatures
    m = ACTION.search(goal)
    if m:
        return ACTION_RANK.get(m.group(1), 90)
    if STATE.search(goal):
        return 85
    if DISJ.search(goal):
        return 20
    if SUBTERM.search(goal):
        return 10
    return 30


def tie(c, goal, position):
    """Order inside one class.  Store goals: the most recently created node first (the search builds
    chains backwards, so this is the EARLIEST step of the run whose store is still unconnected), then
    by premise position.  Everything else keeps the order in which Tamarin lists the goals."""
    if c.split_model and STORE.search(goal):
        pidx, node = premise_of(goal)
        return (-node, pidx, position)
    return (0, 0, position)


# ---------------------------------------------------------------------------------- all-traces
def first_generation(c, g):
    if not g.lstrip().startswith("Obs_PcOut("):
        return False
    return tuple(args_of(g)[:5]) in c.open_pc


def rank_all(c, goal):
    """Helper lemmas and security lemmas.
     0. an identity conflict between two persistent premises (round 4);
     1. induction: a disjunction that mentions last(..);
     2. knowledge of a fresh key; 3. a signature under a known fresh key;
     4. disjunctions that carry content, then cheap two- to four-way splits on numbers and positions;
     5. action goals, fewest producing rules first; for a link lemma or a single-step program-counter
        lemma the premise that exposes the previous step;
     6. signature and ciphertext knowledge; 7. the lemma's action at a deferred step;
     8. for the security lemmas the program counter of an ECU inside a cycle, then persistent facts;
     9. the other stores, looping repository state, remaining adversary knowledge, nat order."""
    g = goal.rstrip("\n")
    if c.conflict and g.strip() in c.conflict:
        return 99.5
    if LAST.search(g):
        return 2 if c.no_last else 100
    if KU_ANY.search(g):
        if c.struct or (KU_REPORT_SIG.search(g) and not c.report):
            return 15
        if c.is_key(g):
            return 99
        if KU_SIGN.search(g) and KU_SIGN_KNOWN_KEY.search(g):
            return 98
        if KU_CRYPTO.search(g):
            return 91
        return 45 if KU_HASH.search(g) else 40
    if DISJ.search(g):
        if c.defer_neg_disj and NEG_EQ_DISJ.search(g):
            return 65
        if PURE_ORDER_DISJ.search(g):
            return 96.3
        if NAT_DISJ.search(g):
            return 96.5
        return 97
    m = ANY_ACTION.search(g)
    if m and "▶" not in g:
        fan = FANOUT.get(m.group(1), 20)
        node = action_node(m)
        named = node in c.main
        if named and node in c.defer:
            return 70
        if c.pc_regress and not named and (m.group(1) == "CycleStart" or "." in node):
            # A cycle start a helper introduced, or an action at a node whose variable Tamarin had to rename
            # (".N": a helper instantiated again on a step a helper introduced).  Resolving these walks back
            # through every earlier step and cycle.  Exception, decided by CONTENT: the Obs_PcOut goal that
            # produced exactly the program counter the lemma's own step still has open (the predecessor
            # step; round 3 assumed it was always named '#p' and deferred it when it was '#p.1').
            if not first_generation(c, g):
                return 5
        if c.own_steps_only and not named:
            return 5              # the helpers' conclusions are used as facts; their steps are never needed
        if c.own_base_only and node.split(".")[0] not in c.main:
            return 5              # like own_steps_only, preserving lemma timepoints alpha-renamed by Tamarin
        if c.defer_history and not named and m.group(1) in HISTORY_ACTIONS:
            return 20             # key creation / key-state provenance at a helper's node: walks back
                                  # through the repository's key history; never the decisive step
        return 96 - min(fan, 59) / 10.0 + (0.04 if named else 0.0)
    if "▶" in g:
        pm = PREMISE_FACT.search(g)
        name = pm.group(1) if pm else ""
        node = PREMISE.search(g)
        named = bool(node and node_name(node) in c.main)
        if c.target and name == c.target:
            return 95.5 if (named and node_name(node) not in c.defer) else 62
        if name == "EcuPc":
            if c.pc_regress:
                return 4          # the link lemma already supplies the predecessor
            if c.helper:
                return 45
            return 88 if not IDLE_PC.search(g) else 84
        if name.startswith("!") and not KU_ANY.search(g):
            if c.pc_regress:
                return 4          # which vehicle or ECU kind a step belongs to plays no part in these lemmas
            if c.bind_first and named and name in CONFIG_FACTS:
                return 97.2       # the theorem's own step: its configuration premise binds the vehicle
                                  # and ECU identities that the conclusion speaks about
            return 60 if c.helper else 85
        if STORE.search(g):
            return 4 if c.pc_regress else 30
        if LOOPING.search(g):
            return 25
        return 50
    if SUBTERM.search(g):
        return 10
    return 35


def order(lemma, lines):
    """The oracle's answer for one call: goal indices in the order in which they should be solved."""
    c = Ctx(lemma, lines)
    if c.p is None:
        return []
    fn = rank_exists if c.p.get("q") == "exists" else rank_all
    ranked = []
    for position, line in enumerate(lines):
        if ":" not in line:
            continue
        index, goal = line.split(":", 1)
        index = index.strip()
        if not index.isdigit():
            continue
        ranked.append((-fn(c, goal), tie(c, goal, position), index))
    return [index for _, _, index in sorted(ranked)]


def main():
    lemma = sys.argv[1] if len(sys.argv) > 1 else ""
    for index in order(lemma, sys.stdin.readlines()):
        print(index)


if __name__ == "__main__":
    main()
