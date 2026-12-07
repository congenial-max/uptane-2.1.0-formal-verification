#!/usr/bin/env bash
# unit_exec.sh -- first process inside the transient systemd unit of one campaign run.
#
#   unit_exec.sh <stdout file> <stderr file> <cgroup record file> -- command [args...]
#
# It redirects the command's output itself, so the runner does not depend on the
# StandardOutput=file: unit property, and after the command ends it records what the KERNEL says
# about this unit's cgroup: memory.max, memory.swap.max, memory.peak, memory.swap.peak and
# memory.events (max, high, oom, oom_kill).  That record does not depend on the systemd version.
out="$1"; err="$2"; cgf="$3"; shift 3
[ "${1:-}" = "--" ] && shift

snapshot() {
  local cg base f
  cg="$(awk -F: '$1 == "0" { print $3 }' /proc/self/cgroup 2>/dev/null)"
  base="/sys/fs/cgroup${cg}"
  {
    echo "cgroup=${cg:-unknown}"
    for f in memory.max memory.swap.max memory.peak memory.swap.peak memory.current; do
      [ -r "$base/$f" ] && echo "$f=$(tr '\n' ' ' < "$base/$f" | sed 's/ *$//')"
    done
    [ -r "$base/memory.events" ] && sed 's/^/memory.events./; s/ /=/' "$base/memory.events"
    # round 4 (review finding C6): the four counters that tell whether the run reached the ceiling
    #   max: usage hit memory.max (the kernel reclaimed and throttled); high: the same for memory.high;
    #   oom: OOM situations; oom_kill: processes the OOM killer ended
    if [ -r "$base/memory.events" ]; then
      awk '{ v[$1] = $2 } END {
             printf "memory.events.summary=max:%d high:%d oom:%d oom_kill:%d\n", v["max"], v["high"], v["oom"], v["oom_kill"]
             printf "cgroup_ceiling_reached=%s\n", ((v["max"] + v["high"]) > 0 ? "yes" : "no") }' "$base/memory.events"
    fi
  } > "$cgf" 2>/dev/null
}

# systemd stops the unit with SIGTERM after an OOM kill or at RuntimeMaxSec: survive it long
# enough to write the record (the command receives its own SIGTERM from systemd).
trap ':' TERM
if [ "$out" = "$err" ]; then
  "$@" < /dev/null > "$out" 2>&1
else
  "$@" < /dev/null > "$out" 2> "$err"
fi
rc=$?
snapshot
exit "$rc"
