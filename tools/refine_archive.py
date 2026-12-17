#!/usr/bin/env python3
"""refine_archive.py -- a shareable copy of a campaign archive (round 5, review finding C7).

usage: refine_archive.py <raw archive> <output directory> [--zip <file.zip>]

The copy is the raw archive with one change: the oracle-call dumps (the blocks between
">>>>>>>>>>>>>>>>>>>>>>>> START INPUT" and ">>>>>>>>>>>>>>>>>>>>>>>> END Oracle call") are removed from the
stderr logs of runs that HAVE a verdict (verified / falsified / wf / precomputed).  Runs without a verdict
keep their complete logs: they are the evidence for why a run failed.  Each stripped log starts with a
line that names the number of removed calls and the SHA-256 of the original file; REFINEMENT_MANIFEST.txt
lists every stripped file.

Everything else is copied byte for byte with its file mode (executable bits included) and time stamps.
Not copied: .campaign.lock, .git directories/files, __pycache__ directories, *.tmp files.  campaign.log is copied, and
CAMPAIGN_LOG_SNAPSHOT.txt is (re)written from it.  The copy gets its own SHA256SUMS over every file,
campaign.log and the snapshot included (the campaign has ended, so the log no longer changes).  With
--zip the copy is also packed into a zip file that records the Unix file modes.

The raw archive is only read.  The output directory must not exist or must be empty.
Python >= 3.8, standard library only.
"""
import hashlib
import os
import shutil
import sys
import zipfile

SI = ">>>>>>>>>>>>>>>>>>>>>>>> START INPUT"
EN = ">>>>>>>>>>>>>>>>>>>>>>>> END Oracle call"
SKIP_NAMES = {".campaign.lock", ".git"}
SKIP_DIRS = {"__pycache__", ".git"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def read_kv(path):
    rec = {}
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if ":" in line:
                k, v = line.split(":", 1)
                rec[k.strip()] = v.strip()
    return rec


def has_verdict(v):
    return v in ("verified", "falsified") or v.startswith(("wf_", "precomputed"))


def strip_calls(src, dst):
    """Copy src to dst without the oracle-call blocks; returns the number of removed blocks."""
    n = 0
    with open(src, "r", encoding="utf-8", errors="surrogateescape", newline="") as fi:
        text = fi.read()
    out, pos = [], 0
    while True:
        a = text.find(SI, pos)
        if a < 0:
            out.append(text[pos:])
            break
        b = text.find(EN, a)
        if b < 0:                       # an unterminated block (run killed mid-call): keep it
            out.append(text[pos:])
            break
        out.append(text[pos:a])
        n += 1
        pos = b + len(EN)
        if text.startswith("\n", pos):
            pos += 1
    head = ("[refine_archive] %d oracle calls removed from this log; original SHA-256 %s\n"
            % (n, sha256_file(src)))
    with open(dst, "w", encoding="utf-8", errors="surrogateescape", newline="") as fo:
        fo.write(head + "".join(out))
    shutil.copystat(src, dst)
    return n


def main(argv):
    if len(argv) < 2:
        sys.stderr.write(__doc__)
        return 2
    raw, out = os.path.abspath(argv[0]), os.path.abspath(argv[1])
    zip_path = None
    if "--zip" in argv:
        zi = argv.index("--zip")
        if zi + 1 >= len(argv):
            sys.stderr.write("refine_archive: --zip requires a file path\n")
            return 2
        zip_path = os.path.abspath(argv[zi + 1])
    if not os.path.isdir(os.path.join(raw, "by_lemma")):
        sys.stderr.write("refine_archive: %s has no by_lemma/; not a campaign archive\n" % raw)
        return 2
    if os.path.commonpath([raw, out]) == raw:
        sys.stderr.write("refine_archive: the output directory must not be inside the raw archive\n")
        return 2
    if zip_path and (os.path.commonpath([raw, zip_path]) == raw or os.path.commonpath([out, zip_path]) == out):
        sys.stderr.write("refine_archive: the zip file must not be inside the raw archive or output directory\n")
        return 2
    if os.path.exists(out) and os.listdir(out):
        sys.stderr.write("refine_archive: %s exists and is not empty\n" % out)
        return 2
    strip_err = set()
    for d in sorted(os.listdir(os.path.join(raw, "by_lemma"))):
        v = os.path.join(raw, "by_lemma", d, "verdict.txt")
        if os.path.isfile(v):
            r = read_kv(v)
            if has_verdict(r.get("verdict", "")) and r.get("err") not in (None, "", "NA"):
                strip_err.add(os.path.normpath(r["err"]))
    manifest, nfiles, ncalls = [], 0, 0
    for dirpath, dirnames, filenames in os.walk(raw):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        rel_dir = os.path.relpath(dirpath, raw)
        os.makedirs(os.path.join(out, rel_dir), exist_ok=True)
        shutil.copystat(dirpath, os.path.join(out, rel_dir))
        for fn in sorted(filenames):
            if fn in SKIP_NAMES or fn.endswith(".tmp"):
                continue
            src = os.path.join(dirpath, fn)
            if os.path.islink(src) or not os.path.isfile(src):
                continue
            rel = os.path.normpath(os.path.join(rel_dir, fn))
            dst = os.path.join(out, rel)
            if rel in strip_err:
                k = strip_calls(src, dst)
                ncalls += k
                manifest.append("%s\t%d\t%s\t%d" % (rel, os.path.getsize(src), sha256_file(src), k))
            else:
                shutil.copy2(src, dst)
            nfiles += 1
    log = os.path.join(out, "campaign.log")
    snap_src = os.path.join(raw, "CAMPAIGN_LOG_SNAPSHOT.txt")
    snap_dst = os.path.join(out, "CAMPAIGN_LOG_SNAPSHOT.txt")
    snap_note = []
    if os.path.isfile(log):
        old_snap_sha = sha256_file(snap_src) if os.path.isfile(snap_src) else "absent"
        old_snap_sz = os.path.getsize(snap_src) if os.path.isfile(snap_src) else 0
        shutil.copy2(log, snap_dst)
        new_snap_sha = sha256_file(snap_dst)
        if new_snap_sha != old_snap_sha:
            snap_note.append("CAMPAIGN_LOG_SNAPSHOT.txt\t%d\t%s\trefreshed-from-campaign.log (new SHA-256 %s)"
                             % (old_snap_sz, old_snap_sha, new_snap_sha))
    with open(os.path.join(out, "REFINEMENT_MANIFEST.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# Refinement manifest (tools/refine_archive.py; round 5 / R4-e1)\n")
        fh.write("# Every modified file is listed below: stderr logs stripped of oracle-call dumps (for runs with\n")
        fh.write("# a verdict) and CAMPAIGN_LOG_SNAPSHOT.txt if refreshed from the final campaign.log.\n")
        fh.write("# path\toriginal size (bytes)\toriginal SHA-256\tchange\n")
        fh.write("\n".join(manifest + snap_note) + ("\n" if (manifest or snap_note) else ""))
    entries = []
    for dirpath, dirnames, filenames in os.walk(out):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            if fn == "SHA256SUMS" or fn in SKIP_NAMES or fn.endswith(".tmp"):
                continue
            full = os.path.join(dirpath, fn)
            if os.path.islink(full) or not os.path.isfile(full):
                continue
            entries.append((os.path.relpath(full, out), full))
    with open(os.path.join(out, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as fh:
        for rel, full in sorted(entries):
            fh.write("%s  %s\n" % (sha256_file(full), rel))
    print("refined copy: %d files, %d logs stripped (%d oracle calls), SHA256SUMS over %d files"
          % (nfiles, len(manifest), ncalls, len(entries)))
    if zip_path:
        top = os.path.basename(out.rstrip("/"))
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as z:
            for dirpath, dirnames, filenames in os.walk(out):
                dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
                for fn in sorted(filenames):
                    if fn in SKIP_NAMES or fn.endswith(".tmp"):
                        continue
                    full = os.path.join(dirpath, fn)
                    if os.path.islink(full) or not os.path.isfile(full):
                        continue
                    arc = os.path.join(top, os.path.relpath(full, out))
                    z.write(full, arc)          # streams; ZipInfo.from_file records st_mode (0755 kept)
        print("zip written: %s" % zip_path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
