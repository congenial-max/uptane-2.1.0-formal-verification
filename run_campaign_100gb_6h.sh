#!/usr/bin/env bash
# =============================================================================================
#  run_campaign_100gb_6h.sh -- Uptane 2.1.0 Tamarin campaign (round 5), turnkey runner
#
#  Usage:   ./run_campaign_100gb_6h.sh            run (or resume) the whole campaign
#           ./run_campaign_100gb_6h.sh --include-optional   the same, then the optional plan
#                                                 (tools/campaign_plan_optional.psv)
#           ./run_campaign_100gb_6h.sh --list     print the run plan and exit (with --include-optional:
#                                                 both plans)
#           ./run_campaign_100gb_6h.sh --preflight-only
#           ./run_campaign_100gb_6h.sh --reports-only
#           ./run_campaign_100gb_6h.sh --selftest plumbing test with a FAKE prover (no Tamarin)
#
#  Every Tamarin run executes as
#     systemd-run --user --wait --collect --unit=<unique> -p MemoryMax=100G -p MemorySwapMax=0
#        tools/unit_exec.sh <out> <err> <cgroup record> --      (redirects output, see below)
#        /usr/bin/time -v -o logs/<run_id>.time
#        timeout --signal=TERM --kill-after=60 21600
#        tamarin-prover ... +RTS -N4 -A64m -qn2 -M80G -s -RTS
#  with the working directory set to models/ (so that oracle.py is always found).
#  GNU time runs INSIDE the unit: a transient service is not a child of systemd-run, so timing
#  systemd-run itself would measure nothing.  systemd-run's own stderr (Finished with result,
#  Memory peak, ...) goes to logs/<run_id>.systemd; the kernel's own cgroup counters (memory.peak,
#  memory.events) go to logs/<run_id>.cgroup.  RemainAfterExit is never set.
#
#  Environment knobs (defaults):
#     MEM_MAX=100G  SWAP_MAX=0  TIMEOUT_SEC=21600  KILL_AFTER_SEC=60
#     THREADS=4  GHC_HEAP=80G  GHC_ALLOC_AREA=64m  GHC_GC_THREADS=2
#                          GHC_HEAP must stay at or below 80 % of MEM_MAX (round 4, finding C6): GHC's
#                          heap is only part of the process's memory, and with -M close to MemoryMax
#                          the cgroup ceiling throttles the run before GHC's own limit stops it
#     SKIP_DONE=1          skip runs that already have a verified/falsified result
#     RETRY_NO_VERDICT=0   1 = run again the runs that were capped under the same limits
#     PLAN_FILE=tools/campaign_plan.psv   the run plan, one run per line, executed top to bottom
#     OPTIONAL_PLAN_FILE=tools/campaign_plan_optional.psv   appended with --include-optional
#     TRACKS=all           e.g. TRACKS="01 02"
#     ONLY=                extended regex on run_id, e.g. ONLY='^h1'
#     USE_SYSTEMD=auto     0 = never use systemd-run (no cgroup limit; GHC -M is the only guard)
#     STRICT_PREFLIGHT=0   1 = abort when a preflight smoke check fails
#     WF_DERIVCHECK_SEC=3600  OPEN_CHAINS=20  DOT_MAX_KB=500  DOT_TIMEOUT_SEC=300
#
#  A run without a verdict is neither a proof nor an attack.  Verdicts come only from Tamarin's
#  own summary line; exit codes and memory figures are telemetry.
# =============================================================================================
set -u
set -o pipefail
umask 022
export PYTHONDONTWRITEBYTECODE=1

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
MODELS_DIR="$ROOT_DIR/models"
TOOLS_DIR="$ROOT_DIR/tools"
PRE_DIR="$ROOT_DIR/00_preflight"
PARSER="$TOOLS_DIR/parse_verdict_and_telemetry.py"
SUMMARY="$ROOT_DIR/SUMMARY.txt"
CAMPAIGN_LOG="$ROOT_DIR/campaign.log"
PACKAGE_ID="Uptane 2.1.0 Tamarin campaign, round 5 (100 GiB / 6 h per run, tracks 0-5)"
PLAN_FILE="${PLAN_FILE:-$TOOLS_DIR/campaign_plan.psv}"
OPTIONAL_PLAN_FILE="${OPTIONAL_PLAN_FILE:-$TOOLS_DIR/campaign_plan_optional.psv}"
INCLUDE_OPTIONAL=0

MEM_MAX="${MEM_MAX:-100G}"
SWAP_MAX="${SWAP_MAX:-0}"
TIMEOUT_SEC="${TIMEOUT_SEC:-21600}"
KILL_AFTER_SEC="${KILL_AFTER_SEC:-60}"
THREADS="${THREADS:-4}"
GHC_HEAP="${GHC_HEAP:-80G}"
GHC_ALLOC_AREA="${GHC_ALLOC_AREA:-64m}"
GHC_GC_THREADS="${GHC_GC_THREADS:-2}"
SKIP_DONE="${SKIP_DONE:-1}"
RETRY_NO_VERDICT="${RETRY_NO_VERDICT:-0}"
TRACKS="${TRACKS:-all}"
ONLY="${ONLY:-}"
USE_SYSTEMD="${USE_SYSTEMD:-auto}"
STRICT_PREFLIGHT="${STRICT_PREFLIGHT:-0}"
WF_DERIVCHECK_SEC="${WF_DERIVCHECK_SEC:-3600}"
OPEN_CHAINS="${OPEN_CHAINS:-20}"
DOT_MAX_KB="${DOT_MAX_KB:-500}"
DOT_TIMEOUT_SEC="${DOT_TIMEOUT_SEC:-300}"
SMOKE_TIMEOUT_SEC="${SMOKE_TIMEOUT_SEC:-600}"

MODE="direct"            # set by probe_systemd: systemd | direct
SYSTEMD_NOTE=""
CURRENT_UNIT=""
CURRENT_PID=""
WARNINGS=()

# ----------------------------------------------------------------------------- helpers
utc_now() { date -u +%Y-%m-%dT%H:%M:%SZ; }
log()     { printf '[%s] %s\n' "$(utc_now)" "$*" | tee -a "$CAMPAIGN_LOG"; }
warn()    { WARNINGS+=("$*"); log "WARNING: $*"; }
die()     { log "FATAL: $*"; exit 2; }

usage() { awk 'NR > 1 { if ($0 !~ /^#/) exit; sub(/^# ?/, ""); print }' "${BASH_SOURCE[0]}"; }

# The run plan.  One record per line:
#   run_id|track|kind|model|defines|lemma|quantifier|extra tamarin flags|expect|expected (free text)
# kind:   wf = well-formedness + derivation check, pre = --precompute-only, prove = --prove=<lemma>
# expect: machine-readable hypothesis (verified, falsified, wf_ok, wf_derivcheck_only:<rules>,
#         complete, any).  It is compared with the verdict afterwards; it never influences it.
campaign_plan() {
  # The plan is data: tools/campaign_plan.psv, one run per line (generated from the lemma tables).
  # With --include-optional the optional plan follows it.
  grep -v -e '^[[:space:]]*#' -e '^[[:space:]]*$' "$PLAN_FILE"
  if [ "$INCLUDE_OPTIONAL" = "1" ] && [ -f "$OPTIONAL_PLAN_FILE" ]; then
    grep -v -e '^[[:space:]]*#' -e '^[[:space:]]*$' "$OPTIONAL_PLAN_FILE"
  fi
}

check_heap_ratio() {   # round 4, finding C6: GHC -M at most 80 % of the cgroup ceiling
  local mem heap
  mem="$(to_bytes "$MEM_MAX")"; heap="$(to_bytes "$GHC_HEAP")"
  case "$mem$heap" in *[!0-9]*) warn "cannot compare GHC_HEAP=$GHC_HEAP with MEM_MAX=$MEM_MAX"; return 0 ;; esac
  if [ "$((heap * 5))" -gt "$((mem * 4))" ]; then
    if [ "${ALLOW_HEAP_ABOVE_80PCT:-0}" = "1" ]; then
      warn "GHC_HEAP=$GHC_HEAP is above 80 % of MEM_MAX=$MEM_MAX (ALLOW_HEAP_ABOVE_80PCT=1)"
    else
      die "GHC_HEAP=$GHC_HEAP is above 80 % of MEM_MAX=$MEM_MAX; the cgroup ceiling would throttle runs before GHC's heap limit stops them (review finding C6). Lower GHC_HEAP, or set ALLOW_HEAP_ABOVE_80PCT=1."
    fi
  fi
}

plan_count() { campaign_plan | grep -c '|'; }

track_selected() {   # $1 = track name such as 01_hygiene
  [ "$TRACKS" = "all" ] && return 0
  local t
  for t in $TRACKS; do
    case "$1" in "$t"|"$t"_*|0"$t"_*) return 0 ;; esac
  done
  return 1
}

run_selected() {     # $1 = run_id
  [ -z "$ONLY" ] && return 0
  [[ "$1" =~ $ONLY ]]
}

to_bytes() {         # 100G -> bytes (binary multiples, as systemd reads them)
  local v="$1" n u
  n="${v%[KMGTkmgt]}"; u="${v#"$n"}"
  case "$u" in
    K|k) echo $((n * 1024)) ;;
    M|m) echo $((n * 1024 * 1024)) ;;
    G|g) echo $((n * 1024 * 1024 * 1024)) ;;
    T|t) echo $((n * 1024 * 1024 * 1024 * 1024)) ;;
    *)   echo "$v" ;;
  esac
}

# ----------------------------------------------------------------------------- tool discovery
discover_tools() {
  case ":$PATH:" in
    *":$HOME/.local/bin:"*) ;;
    *) [ -d "$HOME/.local/bin" ] && PATH="$HOME/.local/bin:$PATH" ;;
  esac
  export PATH

  PYTHON="$(command -v python3 || true)"
  [ -n "$PYTHON" ] || { echo "FATAL: python3 not found" >&2; exit 2; }
  TP="${TP:-$(command -v tamarin-prover || true)}"
  MAUDE_BIN="$(command -v maude || true)"
  DOT_BIN="$(command -v dot || true)"
  TIMEOUT_BIN="$(command -v timeout || true)"
  SHA_BIN="$(command -v sha256sum || true)"

  if [ -z "${MAUDE_LIB:-}" ] && [ -f "$HOME/.local/opt/maude-3.5.1/prelude.maude" ]; then
    export MAUDE_LIB="$HOME/.local/opt/maude-3.5.1"
  fi

  if [ -x /usr/bin/time ]; then
    TIME_CMD=(/usr/bin/time)
    TIME_KIND="/usr/bin/time (GNU time)"
  else
    TIME_CMD=("$PYTHON" -B "$TOOLS_DIR/gnu_time_shim.py")
    TIME_KIND="tools/gnu_time_shim.py (GNU time not installed)"
  fi

  # a UTF-8 locale is required: Tamarin prints non-ASCII symbols and GHC follows the locale
  RUN_LOCALE="C.UTF-8"
  local v
  for v in "${LC_ALL:-}" "${LANG:-}"; do
    case "$v" in *[Uu][Tt][Ff]-8*|*[Uu][Tt][Ff]8*) RUN_LOCALE="$v"; break ;; esac
  done

  local gc="$GHC_GC_THREADS"
  [ "$gc" -gt "$THREADS" ] 2>/dev/null && gc="$THREADS"
  RTS_FLAGS=(+RTS "-N$THREADS" "-A$GHC_ALLOC_AREA")
  [ "$THREADS" -gt 1 ] 2>/dev/null && RTS_FLAGS+=("-qn$gc")
  RTS_FLAGS+=("-M$GHC_HEAP" -s -RTS)

  SD_EXPAND=()
  if command -v systemd-run >/dev/null 2>&1 && systemd-run --help 2>/dev/null | grep -q -- '--expand-environment'; then
    SD_EXPAND=(--expand-environment=no)
  fi
}

require_tools() {
  [ -n "$TP" ] && [ -x "$TP" ] || die "tamarin-prover not found on PATH or in \$HOME/.local/bin (set TP=/path/to/tamarin-prover)"
  [ -n "$MAUDE_BIN" ] || die "maude not found on PATH or in \$HOME/.local/bin"
  [ -n "$TIMEOUT_BIN" ] || die "GNU timeout not found"
  [ -n "$SHA_BIN" ] || die "sha256sum not found"
  [ -f "$MODELS_DIR/oracle.py" ] && [ -x "$MODELS_DIR/oracle.py" ] || die "models/oracle.py missing or not executable"
  case "$ROOT_DIR" in
    *[[:space:]]*|*%*|*\$*|*\\*) die "the package path must not contain spaces, %, \$ or backslashes: $ROOT_DIR" ;;
  esac
  local m
  for m in $(campaign_plan | cut -d'|' -f4 | sort -u); do
    [ -f "$MODELS_DIR/$m" ] || die "model file missing: models/$m"
  done
}

# ----------------------------------------------------------------------------- systemd probe
probe_systemd() {
  MODE="direct"
  if [ "$USE_SYSTEMD" = "0" ]; then
    SYSTEMD_NOTE="disabled by USE_SYSTEMD=0"; return
  fi
  if ! command -v systemd-run >/dev/null 2>&1; then
    SYSTEMD_NOTE="systemd-run not installed"; return
  fi
  local unit="uptane5-probe-$$-$(date +%s)"
  local out="$PRE_DIR/systemd_probe.out" sys="$PRE_DIR/systemd_probe.systemd" rc
  : > "$out"; : > "$sys"
  systemd-run --user --wait --collect --unit="$unit" \
      -p MemoryMax="$MEM_MAX" -p MemorySwapMax="$SWAP_MAX" \
      "${SD_EXPAND[@]}" \
      /bin/bash "$TOOLS_DIR/unit_exec.sh" "$out" "$out" "$PRE_DIR/systemd_probe.cgroup" -- \
      /bin/bash "$TOOLS_DIR/cgroup_probe.sh" 1 < /dev/null 2> "$sys"
  rc=$?
  if [ "$rc" -ne 0 ] || ! grep -q '^memory.max=' "$out"; then
    SYSTEMD_NOTE="1-second probe failed (exit $rc): $(tr '\n' ' ' < "$sys" | cut -c1-300)"
    return
  fi
  MODE="systemd"
  local want got
  want="$(to_bytes "$MEM_MAX")"
  got="$(sed -n 's/^memory.max=//p' "$out" | head -n1)"
  if [ "$got" = "$want" ]; then
    SYSTEMD_NOTE="probe ok: memory.max=$got memory.swap.max=$(sed -n 's/^memory.swap.max=//p' "$out" | head -n1)"
  else
    SYSTEMD_NOTE="probe ran, but the unit's memory.max is '$got' instead of $want"
    warn "cgroup memory limit not confirmed inside the unit (memory.max=$got, wanted $want). Is the memory controller delegated to the user manager? GHC -M$GHC_HEAP remains the backstop."
  fi
}

# ----------------------------------------------------------------------------- one command under the caps
# run_capped <cwd> <cap_sec> <out> <err> <time> <systemd> <cgroup> <unit-tag> -- command...
run_capped() {
  local cwd="$1" cap="$2" out="$3" err="$4" timef="$5" sysf="$6" cgf="$7" tag="$8"; shift 9
  local rc
  : > "$out"; : > "$err"; rm -f "$timef" "$cgf"
  {
    echo "runner_mode: $MODE"
    echo "runner_started_utc: $(utc_now)"
    echo "runner_limits: MemoryMax=$MEM_MAX MemorySwapMax=$SWAP_MAX timeout=${cap}s kill-after=${KILL_AFTER_SEC}s"
    echo "runner_cwd: $cwd"
    echo "runner_timer: $TIME_KIND"
    echo "runner_command: $*"
  } > "$sysf"

  if [ "$MODE" = "systemd" ]; then
    local unit="uptane5-${tag//[^A-Za-z0-9_]/_}-$$-$(date +%s)"
    local envs=(-E "PATH=$PATH" -E "HOME=$HOME" -E "LANG=$RUN_LOCALE" -E "LC_ALL=$RUN_LOCALE" -E "PYTHONDONTWRITEBYTECODE=1")
    [ -n "${MAUDE_LIB:-}" ] && envs+=(-E "MAUDE_LIB=$MAUDE_LIB")
    echo "runner_unit: $unit.service" >> "$sysf"
    CURRENT_UNIT="$unit.service"
    systemd-run --user --wait --collect --unit="$unit" \
        --description="uptane5 $tag" \
        -p MemoryMax="$MEM_MAX" -p MemorySwapMax="$SWAP_MAX" \
        -p RuntimeMaxSec="$((cap + KILL_AFTER_SEC + 120))" \
        --working-directory="$cwd" \
        "${envs[@]}" "${SD_EXPAND[@]}" \
        /bin/bash "$TOOLS_DIR/unit_exec.sh" "$out" "$err" "$cgf" -- \
        "${TIME_CMD[@]}" -v -o "$timef" \
        "$TIMEOUT_BIN" --signal=TERM --kill-after="$KILL_AFTER_SEC" "$cap" \
        "$@" < /dev/null 2>> "$sysf" &
    CURRENT_PID=$!
    wait "$CURRENT_PID"
    rc=$?
    CURRENT_PID=""
    CURRENT_UNIT=""
  else
    {
      echo "WARNING: systemd-run --user is not usable here ($SYSTEMD_NOTE)."
      echo "WARNING: no cgroup memory limit is enforced; GHC -M$GHC_HEAP is the only memory guard."
    } >> "$sysf"
    (
      cd "$cwd" || exit 125
      [ -n "${MAUDE_LIB:-}" ] && export MAUDE_LIB
      LANG="$RUN_LOCALE" LC_ALL="$RUN_LOCALE" \
        exec "${TIME_CMD[@]}" -v -o "$timef" \
        "$TIMEOUT_BIN" --signal=TERM --kill-after="$KILL_AFTER_SEC" "$cap" "$@" < /dev/null > "$out" 2> "$err"
    ) &
    CURRENT_PID=$!
    wait "$CURRENT_PID"
    rc=$?
    CURRENT_PID=""
  fi
  echo "runner_finished_utc: $(utc_now)" >> "$sysf"
  echo "runner_exit_code: $rc" >> "$sysf"
  return "$rc"
}

on_interrupt() {
  log "interrupted: stopping the current run; it will be run again on the next invocation"
  if [ -n "$CURRENT_UNIT" ]; then
    systemctl --user stop "$CURRENT_UNIT" >/dev/null 2>&1 || true
  fi
  if [ -n "$CURRENT_PID" ]; then
    pkill -TERM -P "$CURRENT_PID" >/dev/null 2>&1 || true
    kill -TERM "$CURRENT_PID" >/dev/null 2>&1 || true
  fi
  exit 130
}

# ----------------------------------------------------------------------------- preflight (track 0)
sha_of() { [ -e "$1" ] && "$SHA_BIN" "$(readlink -f "$1")" 2>&1 || echo "missing: $1"; }

preflight() {
  mkdir -p "$PRE_DIR"
  local env="$PRE_DIR/environment.txt"
  # round 4: earlier records go to 00_preflight/history/ (round 3 left environment.prev-*.txt next to it)
  if [ -f "$env" ]; then
    mkdir -p "$PRE_DIR/history"
    mv -f "$env" "$PRE_DIR/history/environment-$(date -u +%Y%m%dT%H%M%SZ).txt"
  fi
  probe_systemd
  {
    echo "=== CAMPAIGN ==="
    echo "package:        $PACKAGE_ID"
    echo "generated_utc:  $(utc_now)"
    echo "root:           $ROOT_DIR"
    echo "limits:         MemoryMax=$MEM_MAX MemorySwapMax=$SWAP_MAX timeout=${TIMEOUT_SEC}s kill-after=${KILL_AFTER_SEC}s"
    echo "ghc_rts:        ${RTS_FLAGS[*]}"
    echo "run_mode:       $MODE"
    echo "systemd_note:   $SYSTEMD_NOTE"
    echo "timer:          $TIME_KIND"
    echo "locale_in_runs: $RUN_LOCALE"
    echo "planned_runs:   $(plan_count)"
    if [ "$MODE" != "systemd" ]; then
      echo
      echo "WARNING: systemd-run --user is NOT in use ($SYSTEMD_NOTE)."
      echo "WARNING: runs have NO cgroup memory ceiling and NO kernel-side Result/MemoryPeak record."
      echo "WARNING: the only memory guard is the GHC heap limit -M$GHC_HEAP."
    fi
    echo
    echo "=== UNAME ===";            uname -a 2>&1
    echo "=== OS RELEASE ===";       cat /etc/os-release 2>&1 | head -n 6
    echo "=== LSCPU ===";            lscpu 2>&1
    echo "=== NUMA ==="
    if command -v numactl >/dev/null 2>&1; then numactl --hardware 2>&1; else
      echo "numactl not installed; nodes: $(ls -d /sys/devices/system/node/node* 2>/dev/null | wc -l)"
      lscpu 2>/dev/null | grep -i numa
    fi
    echo "=== TRANSPARENT HUGEPAGES ==="
    echo "enabled: $(cat /sys/kernel/mm/transparent_hugepage/enabled 2>&1)"
    echo "defrag:  $(cat /sys/kernel/mm/transparent_hugepage/defrag 2>&1)"
    echo "=== MEMORY ===";           free -h 2>&1; (swapon --show 2>/dev/null || true)
    echo "=== DISK ===";             df -h "$ROOT_DIR" 2>&1
    echo "=== TOOL PATHS ==="
    echo "tamarin-prover: $TP"
    echo "maude:          $MAUDE_BIN"
    echo "dot:            ${DOT_BIN:-not found (trace graphs will not be rendered)}"
    echo "timeout:        $TIMEOUT_BIN"
    echo "time:           $TIME_KIND"
    echo "systemd-run:    $(command -v systemd-run || echo 'not found')"
    echo "python3:        $PYTHON"
    echo "MAUDE_LIB:      ${MAUDE_LIB:-unset}"
    echo "=== TAMARIN VERSION ===";  "$TP" --version 2>&1
    echo "=== MAUDE VERSION ===";    "$MAUDE_BIN" --version 2>&1
    echo "=== OTHER VERSIONS ==="
    [ -n "$DOT_BIN" ] && "$DOT_BIN" -V 2>&1
    "$TIMEOUT_BIN" --version 2>&1 | head -n1
    [ -x /usr/bin/time ] && /usr/bin/time --version 2>&1 | head -n1
    (systemd-run --version 2>&1 | head -n1) || true
    "$PYTHON" --version 2>&1
    echo "bash $BASH_VERSION"
    if [ -n "${MAUDE_LIB:-}" ]; then echo "=== MAUDE_LIB CONTENTS ==="; ls -la "$MAUDE_LIB" 2>&1; fi
    echo "=== SHA256 OF BINARIES ==="
    sha_of "$TP"; sha_of "$MAUDE_BIN"
    # If MAUDE_BIN is a shell wrapper script pointing at $MAUDE_LIB/maude, also hash the underlying ELF binary (R5-m2)
    if [ -n "${MAUDE_LIB:-}" ] && [ -f "$MAUDE_LIB/maude" ] && [ "$(readlink -f "$MAUDE_LIB/maude")" != "$(readlink -f "$MAUDE_BIN")" ]; then
      sha_of "$MAUDE_LIB/maude"
    fi
    echo "=== UPSTREAM BINARY PROVENANCE (R4-m9) ==="
    echo "tamarin_upstream_url: https://github.com/tamarin-prover/tamarin-prover/releases/download/1.12.0/tamarin-prover-1.12.0-linux64-ubuntu.tar.gz"
    echo "note: official unmodified upstream 1.12.0 Ubuntu release tarball; upstream release CI stamps '(with uncommited changes)' during packaging (zero local diff)."
    for tb in "$HOME/.local/opt/downloads/tamarin-prover-1.12.0-linux64-ubuntu.tar.gz" "$HOME/.local/opt/downloads/Maude-3.5.1-linux-x86_64.zip"; do
      [ -f "$tb" ] && sha_of "$tb"
    done
    echo "=== SHA256 OF INPUTS ==="
    ( cd "$ROOT_DIR" && "$SHA_BIN" models/*.spthy models/oracle.py tools/*.py tools/*.sh tools/*.psv \
        run_campaign_100gb_6h.sh 00_preflight/inputs/*.spthy 2>&1
      if [ -d tools/gen ]; then find tools/gen -maxdepth 1 -type f | LC_ALL=C sort | xargs -r "$SHA_BIN" 2>&1; fi )
    echo "=== SYSTEMD PROBE (1 s, MemoryMax=$MEM_MAX, MemorySwapMax=$SWAP_MAX) ==="
    echo "mode: $MODE"; echo "note: $SYSTEMD_NOTE"
    echo "--- inside the unit ---";  cat "$PRE_DIR/systemd_probe.out" 2>/dev/null
    echo "--- systemd-run said ---"; cat "$PRE_DIR/systemd_probe.systemd" 2>/dev/null
  } > "$env" 2>&1

  local tv mv
  # stdout only: with 2>&1 the Maude check on stderr can land on the same line as the banner
  tv="$("$TP" --version 2>/dev/null | sed -n 's/^.*tamarin-prover \([0-9][0-9.]*\),.*/\1/p' | head -n1)"
  mv="$("$MAUDE_BIN" --version 2>&1 | head -n1)"
  [ "$tv" = "1.12.0" ] || warn "tamarin-prover reports version '${tv:-unknown}', the campaign was written for 1.12.0"
  [ "$mv" = "3.5.1" ]  || warn "maude reports version '${mv:-unknown}', the campaign was written for 3.5.1"
  [ "$MODE" = "systemd" ] || warn "systemd-run --user not usable ($SYSTEMD_NOTE): no cgroup memory ceiling, GHC -M$GHC_HEAP is the only guard"
  local free_kb
  free_kb="$(df -Pk "$ROOT_DIR" 2>/dev/null | awk 'NR==2{print $4}')"
  [ -n "$free_kb" ] && [ "$free_kb" -lt $((50 * 1024 * 1024)) ] && warn "less than 50 GiB free under $ROOT_DIR"

  smoke_check symenc   smoke_symenc.spthy        "Smoke_Secrecy=verified"
  smoke_check naturals smoke_naturals_book.spthy "increasing=verified decreasing=falsified no_duplicates=verified"

  {
    echo "=== SMOKE CHECKS (Tamarin + Maude end to end) ==="
    cat "$PRE_DIR/smoke_results.txt" 2>/dev/null
    echo "=== WARNINGS ==="
    if [ "${#WARNINGS[@]}" -eq 0 ]; then echo "none"; else printf '%s\n' "${WARNINGS[@]}"; fi
  } >> "$env"
  cp -f "$env" "$ROOT_DIR/environment.txt"
  log "preflight done: mode=$MODE, warnings=${#WARNINGS[@]} (see 00_preflight/environment.txt)"
}

# smoke_check <name> <theory in 00_preflight/inputs> "<lemma>=<verified|falsified> ..."
smoke_check() {
  local name="$1" thy="$2" want="$3" base="$PRE_DIR/smoke_$1" rc ok=1 pair lem exp got
  [ "$name" = "symenc" ] && : > "$PRE_DIR/smoke_results.txt"
  run_capped "$PRE_DIR/inputs" "$SMOKE_TIMEOUT_SEC" "$base.out" "$base.err" "$base.time" "$base.systemd" "$base.cgroup" "smoke_$name" -- \
      "$TP" --prove --derivcheck-timeout=0 --output="${base}_analyzed.spthy" "$thy" +RTS -N2 -RTS
  rc=$?
  for pair in $want; do
    lem="${pair%%=*}"; exp="${pair##*=}"
    got="$(grep -E "^[[:space:]]*$lem \((all-traces|exists-trace)\):" "$base.out" | head -n1 | sed 's/^[[:space:]]*//')"
    case "$got" in
      *": $exp"*) ;;
      *) ok=0 ;;
    esac
    echo "smoke_$name: $lem expected=$exp got='${got:-no summary line}'" >> "$PRE_DIR/smoke_results.txt"
  done
  if grep -q "WARNING" "$base.out" 2>/dev/null; then
    echo "smoke_$name: note: Tamarin printed a WARNING, see 00_preflight/smoke_$name.out" >> "$PRE_DIR/smoke_results.txt"
  fi
  if [ "$ok" -eq 1 ]; then
    echo "smoke_$name: PASS (exit $rc)" >> "$PRE_DIR/smoke_results.txt"
  else
    echo "smoke_$name: FAIL (exit $rc)" >> "$PRE_DIR/smoke_results.txt"
    warn "preflight smoke check '$name' did not give the expected results (see 00_preflight/smoke_$name.out and .err)"
    [ "$STRICT_PREFLIGHT" = "1" ] && die "STRICT_PREFLIGHT=1 and smoke check '$name' failed"
  fi
}

# ----------------------------------------------------------------------------- one campaign run
render_dot() {
  local dot="$1" size
  [ -n "$DOT_BIN" ] || return 0
  [ -s "$dot" ] || return 0
  size="$(wc -c < "$dot")"
  if [ "$size" -gt $((DOT_MAX_KB * 1024)) ]; then
    log "  trace graph is $((size / 1024)) KB (> ${DOT_MAX_KB} KB): not rendered"
    return 0
  fi
  "$TIMEOUT_BIN" "$DOT_TIMEOUT_SEC" "$DOT_BIN" -Tsvg -o "${dot%.dot}.svg" "$dot" >/dev/null 2>&1 \
    || { log "  dot -Tsvg failed or timed out (ignored)"; rm -f "${dot%.dot}.svg"; }
  "$TIMEOUT_BIN" "$DOT_TIMEOUT_SEC" "$DOT_BIN" -Tpng -o "${dot%.dot}.png" "$dot" >/dev/null 2>&1 \
    || { log "  dot -Tpng failed or timed out (ignored)"; rm -f "${dot%.dot}.png"; }
  return 0
}

capped_before() {    # $1 = verdict.txt : true if this run hit a cap earlier under the same limits
  local v="$1"
  [ -f "$v" ] || return 1
  grep -qE '^termination: (timeout|cgroup-oom-kill|ghc-heap-limit)$' "$v" || return 1
  grep -qE '^verdict: no verdict' "$v" || return 1
  grep -qx "mem_max: $MEM_MAX" "$v" && grep -qx "timeout_sec: $TIMEOUT_SEC" "$v" && grep -qx "ghc_heap: $GHC_HEAP" "$v"
}

run_one() {
  local run_id="$1" track="$2" kind="$3" model="$4" defines="$5" lemma="$6" quant="$7" flags="$8" expect="$9" expected="${10}"
  local tdir="$ROOT_DIR/$track"
  local spthy="$tdir/spthy/$run_id.spthy" dot="$tdir/dot/$run_id.dot" json="$tdir/json/$run_id.json"
  local out="$tdir/logs/$run_id.out" err="$tdir/logs/$run_id.err" timef="$tdir/logs/$run_id.time" sysf="$tdir/logs/$run_id.systemd"
  local cgf="$tdir/logs/$run_id.cgroup"
  local vfile="$ROOT_DIR/by_lemma/$run_id/verdict.txt"
  mkdir -p "$tdir/spthy" "$tdir/dot" "$tdir/json" "$tdir/logs" "$ROOT_DIR/by_lemma/$run_id"

  if [ "$SKIP_DONE" = "1" ] && "$PYTHON" -B "$PARSER" is-done "--root=$ROOT_DIR" "--run-id=$run_id" "--track=$track" "--kind=$kind" "--lemma=$lemma"; then
    log "SKIP $run_id (already has a completed result)"
    [ -f "$vfile" ] || write_verdict "$@" "" "" "" ""
    return 0
  fi
  if [ "$RETRY_NO_VERDICT" != "1" ] && capped_before "$vfile"; then
    log "SKIP $run_id (hit a cap earlier under the same limits; RETRY_NO_VERDICT=1 runs it again)"
    return 0
  fi

  rm -f "$spthy" "$dot" "$json" "${dot%.dot}.svg" "${dot%.dot}.png" "$out" "$err" "$timef" "$sysf" "$cgf" "$vfile"

  local args=() d
  case "$kind" in
    wf)    args+=("--derivcheck-timeout=$WF_DERIVCHECK_SEC" "--open-chains=$OPEN_CHAINS") ;;
    pre)   args+=(--precompute-only "--open-chains=$OPEN_CHAINS" --derivcheck-timeout=0) ;;
    prove) args+=("--prove=$lemma" --derivcheck-timeout=0 "--open-chains=$OPEN_CHAINS") ;;
    *)     die "unknown kind '$kind' for $run_id" ;;
  esac
  # shellcheck disable=SC2206
  [ -n "$flags" ] && args+=($flags)
  for d in $defines; do args+=("-D=$d"); done
  case "$kind" in
    wf)    args+=("--output=$spthy") ;;
    prove) args+=("--output=$spthy" "--output-dot=$dot" "--output-json=$json") ;;
  esac
  args+=("$model")

  log "RUN  $run_id  [$kind] ${lemma/#-/} ${defines:+-D $defines }on $model"
  local started finished t0 t1 rc
  started="$(utc_now)"; t0="$(date +%s)"
  run_capped "$MODELS_DIR" "$TIMEOUT_SEC" "$out" "$err" "$timef" "$sysf" "$cgf" "$run_id" -- "$TP" "${args[@]}" "${RTS_FLAGS[@]}"
  rc=$?
  finished="$(utc_now)"; t1="$(date +%s)"
  [ "$kind" = "prove" ] && render_dot "$dot"
  write_verdict "$@" "$started" "$finished" "$rc" "$((t1 - t0))"
}

write_verdict() {
  local run_id="$1" track="$2" kind="$3" model="$4" defines="$5" lemma="$6" quant="$7" flags="$8" expect="$9" expected="${10}"
  local started="${11}" finished="${12}" rc="${13}" wall="${14}" row
  local extra=()
  [ -n "$rc" ]   && extra+=("--runner-rc=$rc")
  [ -n "$wall" ] && extra+=("--runner-wall=$wall")
  [ "$lemma" = "-" ] && lemma=""
  [ "$quant" = "-" ] && quant=""
  # --key=value form throughout: a value such as "--bound=22" must not be read as an option
  row="$("$PYTHON" -B "$PARSER" write "--root=$ROOT_DIR" "--run-id=$run_id" "--track=$track" "--kind=$kind" \
        "--model=$model" "--defines=$defines" "--lemma=$lemma" "--quant=$quant" "--flags=$flags" \
        "--expected=$expected" "--expect=$expect" "--mode=$MODE" "--started=$started" "--finished=$finished" \
        "--mem-max=$MEM_MAX" "--timeout-sec=$TIMEOUT_SEC" "--ghc-heap=$GHC_HEAP" "--threads=$THREADS" \
        "--open-chains=$OPEN_CHAINS" "${extra[@]}")" || { log "  parser failed for $run_id"; return 1; }
  printf '%s\n' "$row" >> "$SUMMARY"
  log "  -> $(printf '%s' "$row" | tr -s ' ')"
}

start_summary() {
  if [ ! -s "$SUMMARY" ]; then
    {
      echo "$PACKAGE_ID"
      echo "A verdict is Tamarin's own summary line. 'no verdict (...)' is neither a proof nor an attack."
      echo
    } > "$SUMMARY"
  else
    # drop a FINAL REPORT block from an earlier invocation; it is rebuilt at the end
    local n
    n="$(grep -n '^=== FINAL REPORT' "$SUMMARY" | head -n1 | cut -d: -f1)"
    if [ -n "$n" ]; then head -n "$((n - 1))" "$SUMMARY" > "$SUMMARY.tmp" && mv -f "$SUMMARY.tmp" "$SUMMARY"; fi
  fi
  {
    echo "=== invocation $(utc_now) | mode=$MODE | MemoryMax=$MEM_MAX swap=$SWAP_MAX timeout=${TIMEOUT_SEC}s | ${RTS_FLAGS[*]} ==="
    "$TP" --version 2>/dev/null | grep -E "tamarin-prover [0-9]|Maude version|Git revision" | sed 's/^/    /'
    "$PYTHON" -B "$PARSER" header
  } >> "$SUMMARY"
}

final_reports() {
  log "building final reports"
  "$PYTHON" -B "$TOOLS_DIR/build_final_reports.py" --root "$ROOT_DIR" --plan-count "$(plan_count)" 2>&1 | tee -a "$CAMPAIGN_LOG"
}

# ----------------------------------------------------------------------------- main
main() {
  local action="run" arg
  for arg in "$@"; do
    case "$arg" in
      --include-optional) INCLUDE_OPTIONAL=1 ;;
      --list)           action="list" ;;
      --preflight-only) action="preflight" ;;
      --reports-only)   action="reports" ;;
      --selftest)       exec /bin/bash "$TOOLS_DIR/selftest/selftest.sh" ;;
      -h|--help)        usage; exit 0 ;;
      *)                echo "unknown option: $arg" >&2; usage >&2; exit 1 ;;
    esac
  done

  if [ "$action" = "list" ]; then
    printf '%-46s %-18s %-6s %-34s %-14s %s\n' RUN_ID TRACK KIND MODEL DEFINES "LEMMA / FLAGS"
    campaign_plan | while IFS='|' read -r run_id track kind model defines lemma quant flags expect expected; do
      printf '%-46s %-18s %-6s %-34s %-14s %s %s\n' "$run_id" "$track" "$kind" "$model" "${defines:--}" "$lemma" "$flags"
    done
    exit 0
  fi

  discover_tools
  cd "$ROOT_DIR" || exit 2
  if command -v flock >/dev/null 2>&1; then
    exec 9> "$ROOT_DIR/.campaign.lock"
    flock -n 9 || { echo "another campaign instance is already running in $ROOT_DIR" >&2; exit 3; }
  fi

  if [ "$action" = "reports" ]; then final_reports; exit 0; fi

  require_tools
  check_heap_ratio
  trap on_interrupt INT TERM
  log "=== campaign start: $PACKAGE_ID$([ "$INCLUDE_OPTIONAL" = "1" ] && echo ' (with the optional plan)') ==="
  preflight
  [ "$action" = "preflight" ] && exit 0

  start_summary
  local run_id track kind model defines lemma quant flags expect expected n=0 total
  total="$(plan_count)"
  while IFS='|' read -r run_id track kind model defines lemma quant flags expect expected <&3; do
    [ -n "$run_id" ] || continue
    n=$((n + 1))
    track_selected "$track" || continue
    run_selected "$run_id"  || continue
    log "--- [$n/$total] $track / $run_id"
    run_one "$run_id" "$track" "$kind" "$model" "$defines" "$lemma" "$quant" "$flags" "$expect" "$expected"
  done 3< <(campaign_plan)

  final_reports
  log "=== campaign finished: see SUMMARY.txt and VERDICTS_TABLE.md ==="
  exit 0
}

main "$@"
