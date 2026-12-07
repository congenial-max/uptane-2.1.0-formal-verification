#!/usr/bin/env bash
# Interrupt test: SIGINT / SIGTERM to the runner while a (fake) proof is running.
set -u
PKG="$1"; WORK="$(mktemp -d "$2/uptane5-int.XXXXXX")"; T="$WORK/pkg"
mkdir -p "$T/tools/selftest" "$T/models" "$T/00_preflight/inputs" "$WORK/bin"
cp "$PKG/run_campaign_100gb_6h.sh" "$T/"; cp "$PKG"/tools/*.py "$PKG"/tools/*.sh "$T/tools/"
cp "$PKG"/models/* "$T/models/"; cp "$PKG"/00_preflight/inputs/* "$T/00_preflight/inputs/"
cp "$PKG/tools/selftest/selftest_plan.psv" "$T/tools/campaign_plan.psv"     # the small plan of the self-test (h10, h11 are in it)
cp "$PKG/tools/selftest/fake_tamarin.py" "$WORK/bin/tamarin-prover"; cp "$PKG/tools/selftest/fake_maude.sh" "$WORK/bin/maude"
chmod 0755 "$WORK/bin/"*
echo "Aux_RepoKeySecrecy=timeout" > "$WORK/bin/fake_behaviour.txt"
for SIG in INT TERM; do
  ( cd "$T" && exec env PATH="$WORK/bin:$PATH" TP="$WORK/bin/tamarin-prover" TIMEOUT_SEC=120 ONLY='^h1[01]_' ./run_campaign_100gb_6h.sh ) > "$WORK/run_$SIG.log" 2>&1 &
  pid=$!
  for i in $(seq 1 60); do grep -q "RUN  h11_Aux_RepoKeySecrecy" "$WORK/run_$SIG.log" 2>/dev/null && break; sleep 0.5; done
  sleep 1
  kill -"$SIG" "$pid"; wait "$pid"; rc=$?
  sleep 1
  left="$(pgrep -f "$WORK/bin/tamarin-prover" | wc -l | tr -d ' ')"
  echo "signal=$SIG runner_exit=$rc lingering_prover_processes=$left h10_verdict=$( [ -f "$T/by_lemma/h10_Aux_TimeKeySecrecy/verdict.txt" ] && echo yes || echo no ) h11_verdict=$( [ -f "$T/by_lemma/h11_Aux_RepoKeySecrecy/verdict.txt" ] && echo yes || echo no )"
  grep -c "interrupted: stopping the current run" "$WORK/run_$SIG.log" | sed 's/^/  interrupt message lines: /'
done
echo "Aux_RepoKeySecrecy=verified" > "$WORK/bin/fake_behaviour.txt"
( cd "$T" && env PATH="$WORK/bin:$PATH" TP="$WORK/bin/tamarin-prover" TIMEOUT_SEC=120 ONLY='^h1[01]_' ./run_campaign_100gb_6h.sh ) > "$WORK/run_resume.log" 2>&1
echo "resume exit=$? ; $(grep -c 'SKIP h10' "$WORK/run_resume.log") skip(h10) ; $(grep -c 'RUN  h11' "$WORK/run_resume.log") run(h11) ; h11 verdict: $(sed -n 's/^verdict: //p' "$T/by_lemma/h11_Aux_RepoKeySecrecy/verdict.txt")"
# a second instance must refuse to start while one is running
echo "Aux_RepoKeySecrecy=timeout" > "$WORK/bin/fake_behaviour.txt"
( cd "$T" && exec env PATH="$WORK/bin:$PATH" TP="$WORK/bin/tamarin-prover" TIMEOUT_SEC=6 KILL_AFTER_SEC=1 RETRY_NO_VERDICT=1 SKIP_DONE=0 ONLY='^h11_' ./run_campaign_100gb_6h.sh ) > "$WORK/run_a.log" 2>&1 &
pa=$!; sleep 3
( cd "$T" && env PATH="$WORK/bin:$PATH" TP="$WORK/bin/tamarin-prover" ./run_campaign_100gb_6h.sh ) > "$WORK/run_b.log" 2>&1; echo "second instance exit=$? : $(head -n1 "$WORK/run_b.log")"
wait "$pa"; echo "first instance exit=$? ; h11 verdict: $(sed -n 's/^verdict: //p' "$T/by_lemma/h11_Aux_RepoKeySecrecy/verdict.txt") exit_code: $(sed -n 's/^exit_code: //p' "$T/by_lemma/h11_Aux_RepoKeySecrecy/verdict.txt") wall: $(sed -n 's/^wall_sec: //p' "$T/by_lemma/h11_Aux_RepoKeySecrecy/verdict.txt")"
rm -rf "$WORK"
