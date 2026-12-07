#!/usr/bin/env bash
# cgroup_probe.sh -- print the memory limits the kernel applies to THIS process, then sleep.
# The runner starts it inside a transient systemd user unit during preflight, to confirm that
# MemoryMax / MemorySwapMax really reach the cgroup (kernel-side evidence, audit finding F12).
set -u
cg="$(awk -F: '$1 == "0" { print $3 }' /proc/self/cgroup 2>/dev/null)"
base="/sys/fs/cgroup${cg}"
echo "cgroup=${cg:-unknown}"
for f in memory.max memory.swap.max memory.high memory.peak memory.oom.group; do
  if [ -r "$base/$f" ]; then
    echo "$f=$(tr '\n' ' ' < "$base/$f" | sed 's/ *$//')"
  else
    echo "$f=unreadable"
  fi
done
if [ -r "$base/memory.events" ]; then
  echo "memory.events: $(tr '\n' ' ' < "$base/memory.events" | sed 's/ *$//')"
fi
sleep "${1:-1}"
exit 0
