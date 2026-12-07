#!/usr/bin/env python3
"""
fake_tamarin.py -- a FAKE 'tamarin-prover' for testing the campaign plumbing only.

It proves nothing.  It imitates the files and messages of Tamarin 1.12.0 batch mode closely enough
to exercise the runner, the telemetry parser, the resume logic and the report tools without
spending hours of proof search.  It is used only by tools/selftest/selftest.sh, which puts it on
PATH inside a throw-away copy of the package.  The real campaign never touches it.

Behaviour is chosen per lemma from 'fake_behaviour.txt' next to this script (or from the file
named by FAKE_TAMARIN_BEHAVIOR), lines of the form
    <lemma>[@<substring of the command line>]=<behaviour>
with behaviours: verified, falsified, incomplete, timeout, heap, sigkill, crash.
Default: 'verified'.
"""
import os
import signal
import sys
import time

BANNER = """tamarin-prover 1.12.0, (C) David Basin, Cas Cremers, Jannik Dreier, Simon Meier, Ralf Sasse, Benedikt Schmidt, 2010-2023

This program comes with ABSOLUTELY NO WARRANTY. It is free software, and you
are welcome to redistribute it according to its LICENSE, see
'https://github.com/tamarin-prover/tamarin-prover/blob/master/LICENSE'.

Generated from:
Tamarin version 1.12.0
Maude version 3.5.1
Git revision: FAKE-PROVER-FOR-SELFTEST, branch: none
Compiled at: never (tools/selftest/fake_tamarin.py)
"""

FOOTER = """/*
Generated from:
Tamarin version 1.12.0
Maude version 3.5.1
Git revision: FAKE-PROVER-FOR-SELFTEST, branch: none
Compiled at: never (tools/selftest/fake_tamarin.py)
*/

end
"""

# a few real rule names per executability lemma, so that the coverage tool has something to count
FAKE_TRACE_RULES = {
    "Exec_FullUpdate": ["A0_TimeSource_Init", "B0_DirectorRepo_Init", "D0_Provision_FullSecondary",
                        "H00_ECU_AcceptTime_Full", "H00_ECU_AcceptTime_Full"],
    "Exec_PartialUpdate": ["D1_Provision_PartialSecondary", "H01_ECU_AcceptTime_Partial",
                           "K06_PartialSecondary_DirTargets", "K07_PartialSecondary_Install_Plain"],
    "Exec_Delegation": ["B0_DirectorRepo_Init", "K02_Primary_SendToSecondary"],
    "Exec_MultiRoleDelegation": ["A0_TimeSource_Init"],
    "Sec_DirectorControlsPartial": ["Y0_Compromise_RepoRoleKey", "K07_PartialSecondary_Install_Plain"],
}

GHC_STATS = """   1,234,567,890 bytes allocated in the heap
     123,456,789 bytes copied during GC
      52,428,800 bytes maximum residency (7 sample(s))
       1,048,576 bytes maximum slop
             150 MiB total memory in use (0 MB lost due to fragmentation)

  INIT    time    0.001s  (  0.001s elapsed)
  MUT     time    0.500s  (  0.400s elapsed)
  GC      time    0.250s  (  0.125s elapsed)
  EXIT    time    0.001s  (  0.001s elapsed)
  Total   time    0.752s  (  0.527s elapsed)

  Productivity  66.5% of total user, 75.9% of total elapsed
"""


def lemma_names(theory_path):
    names = []
    try:
        with open(theory_path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.startswith("lemma "):
                    name = line[6:].split("[")[0].split(":")[0].strip()
                    if name:
                        names.append(name)
    except OSError:
        pass
    return names


def quantifier(name):
    return "exists-trace" if name.startswith("Exec_") else "all-traces"


def behaviour_for(lemma, cmdline):
    # A transient systemd unit does not inherit the caller's environment, so the default is a
    # file next to this script; FAKE_TAMARIN_BEHAVIOR overrides it where the environment survives.
    path = os.environ.get("FAKE_TAMARIN_BEHAVIOR", "") or os.path.join(
        os.path.dirname(os.path.realpath(sys.argv[0])), "fake_behaviour.txt")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, beh = line.rsplit("=", 1)
                name, _, needle = key.partition("@")
                if name == lemma and (not needle or needle in cmdline):
                    return beh.strip()
    except OSError:
        pass
    return "verified"


def main():
    argv = sys.argv[1:]
    cmdline = " ".join(argv)
    if "--version" in argv:
        sys.stdout.write(BANNER)
        sys.stderr.write("maude tool: 'maude'\n checking version: 3.5.1. OK.\n checking installation: OK.\n")
        return 0

    rts, plain, in_rts = [], [], False
    for a in argv:
        if a == "+RTS":
            in_rts = True
        elif a == "-RTS":
            in_rts = False
        elif in_rts:
            rts.append(a)
        else:
            plain.append(a)
    opts = {}
    theory = None
    for a in plain:
        if a.startswith("-"):
            k, _, v = a.partition("=")
            opts.setdefault(k, []).append(v)
        else:
            theory = a
    if theory is None:
        sys.stderr.write("fake tamarin-prover: no theory file given\n")
        return 1
    if not os.path.isfile(theory):
        sys.stderr.write("fake tamarin-prover: %s: openFile: does not exist\n" % theory)
        return 1

    sys.stderr.write("maude tool: 'maude'\n checking version: 3.5.1. OK.\n checking installation: OK.\n")
    sys.stderr.write("[Theory Fake] Theory loaded\n[Theory Fake] Theory closed\n")

    def finish(code):
        if "-s" in rts:
            sys.stderr.write(GHC_STATS)
        sys.stderr.flush()
        sys.stdout.flush()
        return code

    names = lemma_names(theory)
    out_file = (opts.get("--output") or [""])[0]
    dot_file = (opts.get("--output-dot") or [""])[0]
    json_file = (opts.get("--output-json") or [""])[0]

    # ---- --precompute-only
    if "--precompute-only" in opts:
        sys.stdout.write("\nMultiset rewriting rules and restrictions: 78\n"
                         "Raw sources: 31 cases, deconstructions complete\n"
                         "Refined sources: 31 cases, deconstructions complete\n")
        return finish(0)

    prove = [v for v in opts.get("--prove", [])]
    target = prove[0] if prove and prove[0] else None
    prove_all = bool(prove) and not target

    results = {}
    wf_block = "/* All wellformedness checks were successful. */\n\n"
    wf_warn = 0
    if not prove and "no_derivcheck" in os.path.basename(theory):
        wf_warn = 1
        wf_block = ("/*\nWARNING: the following wellformedness checks failed!\n\n"
                    "Message Derivation Checks\n=========================\n\n"
                    "  The variables of the following rule(s) are not derivable from their premises, "
                    "you may be performing unintended pattern matching.\n\n"
                    "Rule E0_ImageRepo_SignTopTargets_OneImage: \nFailed to derive Variable(s): ~k\n\n"
                    "Rule G0_Primary_ReceiveVersionReport: \nFailed to derive Variable(s): ~k\n*/\n\n")

    behaviour = "verified"
    if target:
        if target not in names:
            sys.stderr.write("fake tamarin-prover: lemma %s not found\n" % target)
            return 1
        behaviour = behaviour_for(target, cmdline)
        if behaviour == "timeout":
            time.sleep(3600)
            return 1
        if behaviour == "heap":
            sys.stderr.write("tamarin-prover: Heap exhausted;\n"
                             "tamarin-prover: Current maximum heap size is 96636764160 bytes (92160 MB).\n"
                             "tamarin-prover: Use `+RTS -M<size>' to increase it.\n")
            return finish(251)
        if behaviour == "sigkill":
            sys.stderr.flush()
            os.kill(os.getpid(), signal.SIGKILL)
        if behaviour == "crash":
            sys.stderr.write("tamarin-prover: fake internal error\n")
            return 1
        q = quantifier(target)
        if behaviour == "incomplete":
            results[target] = ("analysis incomplete", 7)
        elif behaviour == "falsified":
            results[target] = ("falsified - found trace" if q == "all-traces"
                               else "falsified - no trace found", 22)
        else:
            results[target] = ("verified", 9)
    elif prove_all:
        for n in names:
            results[n] = ("falsified - found trace" if n == "decreasing" else "verified", 3)

    trace_found = False
    if target and target in results:
        status = results[target][0]
        q = quantifier(target)
        trace_found = (q == "exists-trace" and status == "verified") or \
                      (q == "all-traces" and status.startswith("falsified"))

    if out_file:
        with open(out_file, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("theory Fake begin\n\n")
            for n in names:
                fh.write("lemma %s:\n  %s\n  \"T\"\n" % (n, quantifier(n)))
                if n in results and not results[n][0].startswith("analysis"):
                    if n == target and trace_found:
                        for r in FAKE_TRACE_RULES.get(n, []):
                            fh.write("solve( Fake( ) ▶₀ #i )\n  case %s\n" % r)
                        fh.write("  SOLVED // trace found\n\n")
                    else:
                        fh.write("simplify\nby contradiction /* from formulas */\n\n")
                else:
                    fh.write("by sorry\n\n")
            fh.write(wf_block)
            fh.write(FOOTER)
    if dot_file:
        with open(dot_file, "w", encoding="utf-8", newline="\n") as fh:
            if trace_found:
                fh.write("digraph G {\n")
                for i, r in enumerate(FAKE_TRACE_RULES.get(target, [])):
                    fh.write('  n%d [shape=record, label="{#vr.%d : %s[Fake( )]}"];\n' % (i, i, r))
                fh.write("}\n")
    if json_file:
        with open(json_file, "w", encoding="utf-8", newline="\n") as fh:
            if trace_found:
                rules = FAKE_TRACE_RULES.get(target, [])
                fh.write('{"graphs":[{"jgNodes":[%s]}]}\n'
                         % ",".join('{"jgnLabel":"%s"}' % r for r in rules))
            else:
                fh.write('{"graphs":[]}\n')

    bar = "=" * 78
    sys.stdout.write("\n%s\nsummary of summaries:\n\nanalyzed: %s\n\n" % (bar, theory))
    sys.stdout.write("  output:          %s\n  processing time: 0.42s\n  \n" % (out_file or "<none>"))
    if wf_warn:
        sys.stdout.write("  WARNING: %d wellformedness check failed!\n"
                         "           The analysis results might be wrong!\n  \n" % wf_warn)
    for n in names:
        status, steps = results.get(n, ("analysis incomplete", 1))
        sys.stdout.write("  %s (%s): %s (%d steps)\n" % (n, quantifier(n), status, steps))
    sys.stdout.write("\n%s\n" % bar)
    return finish(0)


if __name__ == "__main__":
    sys.exit(main())
