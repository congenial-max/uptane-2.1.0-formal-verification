#!/usr/bin/env python3
"""
gnu_time_shim.py -- stand-in for '/usr/bin/time -v -o FILE command...' on hosts without GNU time.

The runner uses the real /usr/bin/time whenever it exists.  This shim writes the same field labels
(GNU time 1.9 verbose format) from wait4(2) resource usage, so the telemetry parser works unchanged:
  - first line 'Command terminated by signal N' or 'Command exited with non-zero status N'
  - 'Maximum resident set size (kbytes)' is ru_maxrss of the command and its waited-for children
  - exit status: the command's status, or 128+N when it died from signal N

Usage: gnu_time_shim.py -v -o FILE command [args...]
"""
import os
import signal
import sys
import time


def fmt_elapsed(sec):
    if sec >= 3600:
        h = int(sec // 3600)
        m = int((sec - h * 3600) // 60)
        s = int(sec - h * 3600 - m * 60)
        return "%d:%02d:%02d" % (h, m, s)
    m = int(sec // 60)
    return "%d:%05.2f" % (m, sec - m * 60)


def main():
    args = sys.argv[1:]
    out_file = None
    while args and args[0].startswith("-"):
        opt = args.pop(0)
        if opt == "-v":
            continue
        if opt == "-o":
            out_file = args.pop(0)
            continue
        if opt == "--":
            break
        sys.stderr.write("gnu_time_shim: unsupported option %s\n" % opt)
        return 125
    if not args or out_file is None:
        sys.stderr.write("usage: gnu_time_shim.py -v -o FILE command [args...]\n")
        return 125

    t0 = time.monotonic()
    try:
        pid = os.fork()
    except OSError as exc:
        sys.stderr.write("gnu_time_shim: fork failed: %s\n" % exc)
        return 125
    if pid == 0:
        try:
            os.execvp(args[0], args)
        except OSError as exc:
            sys.stderr.write("gnu_time_shim: cannot run %s: %s\n" % (args[0], exc))
            os._exit(127 if isinstance(exc, FileNotFoundError) else 126)
    # like GNU time: do not die from the terminal's interrupt while the child is running
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    signal.signal(signal.SIGQUIT, signal.SIG_IGN)
    while True:
        try:
            _, status, ru = os.wait4(pid, 0)
            break
        except InterruptedError:
            continue
    wall = time.monotonic() - t0

    lines = []
    if os.WIFSIGNALED(status):
        sig = os.WTERMSIG(status)
        lines.append("Command terminated by signal %d" % sig)
        code, shown = 128 + sig, 0
    else:
        code = os.WEXITSTATUS(status)
        shown = code
        if code != 0:
            lines.append("Command exited with non-zero status %d" % code)
    cpu = ru.ru_utime + ru.ru_stime
    pct = int(100.0 * cpu / wall) if wall > 0 else 0
    cmd = " ".join(args)
    lines += [
        '\tCommand being timed: "%s"' % cmd,
        "\tUser time (seconds): %.2f" % ru.ru_utime,
        "\tSystem time (seconds): %.2f" % ru.ru_stime,
        "\tPercent of CPU this job got: %d%%" % pct,
        "\tElapsed (wall clock) time (h:mm:ss or m:ss): %s" % fmt_elapsed(wall),
        "\tAverage shared text size (kbytes): 0",
        "\tAverage unshared data size (kbytes): 0",
        "\tAverage stack size (kbytes): 0",
        "\tAverage total size (kbytes): 0",
        "\tMaximum resident set size (kbytes): %d" % ru.ru_maxrss,
        "\tAverage resident set size (kbytes): 0",
        "\tMajor (requiring I/O) page faults: %d" % ru.ru_majflt,
        "\tMinor (reclaiming a frame) page faults: %d" % ru.ru_minflt,
        "\tVoluntary context switches: %d" % ru.ru_nvcsw,
        "\tInvoluntary context switches: %d" % ru.ru_nivcsw,
        "\tSwaps: %d" % ru.ru_nswap,
        "\tFile system inputs: %d" % ru.ru_inblock,
        "\tFile system outputs: %d" % ru.ru_oublock,
        "\tSocket messages sent: %d" % ru.ru_msgsnd,
        "\tSocket messages received: %d" % ru.ru_msgrcv,
        "\tSignals delivered: %d" % ru.ru_nsignals,
        "\tPage size (bytes): %d" % os.sysconf("SC_PAGE_SIZE"),
        "\tExit status: %d" % shown,
        "\tTimed by: gnu_time_shim.py (GNU time not installed)",
    ]
    try:
        with open(out_file, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    except OSError as exc:
        sys.stderr.write("gnu_time_shim: cannot write %s: %s\n" % (out_file, exc))
    return code


if __name__ == "__main__":
    sys.exit(main())
