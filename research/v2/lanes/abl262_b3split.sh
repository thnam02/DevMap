#!/bin/bash
# abl262_b3split.sh (user, 2026-12-26): B3's remaining sympy cases split by whole instance (abl262_b3split.py,
# ABLATION_V262_PLAN.md section 6). Steps: (1) the test: abl262_b3split.py check on one finished sympy case in a lane,
# compared with the single lane's record (clock fields ignored); differ -> the split is dropped, the single lane goes on
# untouched; (2) the test's result and time appended to the plan and committed, before any new lane; (3) the single lane
# held at its gate (side.hold), the queue written, the lane stopped there and restarted by abl262_lanes.sh (its one
# restart) in split mode (it claims from the front, in its order); (4) up to 6 part lanes, claiming from the back, one
# at a time, each only with the memory guard's room: no side.pause, no timing block, MemAvailable >= 11.5 GiB (the 6
# GiB floor plus one lane's peak, 5.4 GiB measured on the single lane), 10 min apart; once MemAvailable is seen under 6
# GiB, no further lane. Each part lane: one CPU, nice 19, idle I/O, MemoryMax 14G, no swap, restarted once, its tree
# deleted at its end, then done-K or failed-K. The single lane merges at its end. Unit names by number.
V=$HOME/proviso-dev/research/v2; W=$HOME/proviso-work/v2; L=$HOME/proviso-logs/v262.log
PY=$HOME/proviso-work/venv-v26/bin/python
P=$W/abl262parts; Q=$P/b3q; HOLD=$W/overnight/side.hold; GITLOCK=/tmp/abl262-git.lock
T=$W/b3-sympy__sympy/trees
TEST=${TEST:?}
PLAN=results/ABLATION_V262_PLAN.md
mkdir -p $Q
log() { echo "$(date -u +%FT%TZ) abl262_b3split: $*" >> $L; }
memavail() { awk '/MemAvailable/ {printf "%.1f", $2/1048576}' /proc/meminfo; }
timing() { (cd $V && env PROVISO_WORK=$W $PY -c "import v262_rerun as G; print(' '.join(G._timing_blocks()))" 2>/dev/null); }
commit() {
  ( flock 9
    (cd $V && git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "$1: $2" -- "$1") >> $L 2>&1 &&
      log "committed $1 $(cd $V && git rev-parse --short HEAD)" || log "commit FAILED $1"
    (cd $V && timeout 150 git push -q origin eval-pc) >> $L 2>&1 || log "push failed: commits kept local" ) 9>$GITLOCK
}
inlane() {   # inlane UNIT ARGS...
  local u=$1; shift
  (cd $V && systemd-run --user --scope --quiet --unit=$u-$$ -p MemoryMax=14G -p MemorySwapMax=0 -p CPUQuota=100% \
     nice -n 19 ionice -c3 env PROVISO_WORK=$W V262_LOG=$L $PY abl262_b3split.py "$@" >> $L 2>&1)
}
mainpid() { pgrep -f 'python abl262.py b3$' | head -1; }
floor_seen=0
room() {
  local t ma
  [ -e $W/overnight/side.pause ] && { echo "memory guard pause"; return 1; }
  t=$(timing); [ -n "$t" ] && { echo "timing block $t"; return 1; }
  ma=$(memavail)
  awk -v m=$ma 'BEGIN {exit !(m < 6)}' && { echo "MemAvailable $ma GiB, under 6"; return 2; }
  awk -v m=$ma 'BEGIN {exit !(m >= 11.5)}' && return 0
  echo "MemAvailable $ma GiB"; return 1
}
partlane() {   # partlane K
  local k=$1 try rc
  for try in 1 2; do
    log "part lane $k start (try $try; MemAvailable $(memavail) GiB)"
    inlane abl262lane-s$k-$try run $k; rc=$?
    rm -rf $T/abl262s$k $T/.abl262s$k-v26caches
    log "part lane $k exit $rc (try $try; $(grep -c . $P/b3-lane$k.jsonl 2>/dev/null) records)"
    [ $rc -eq 0 ] && { touch $Q/done-$k; return 0; }
    [ $try -eq 1 ] && log "part lane $k failed: restarted once (cases with a record are skipped)"
  done
  log "part lane $k failed again: left (records kept)"; touch $Q/failed-$k
}

rm -f $Q/split_dropped
log "start (test on $TEST${COMPARE_ONLY:+, compare only})"
while [ -e $W/overnight/side.pause ] || awk -v m=$(memavail) 'BEGIN {exit !(m < 11.5)}'; do log "test lane waits (MemAvailable $(memavail) GiB)"; sleep 120; done
t0=$(date -u +%FT%TZ)
if [ -n "$COMPARE_ONLY" ]; then   # (user, 2026-12-26) the 21:02Z test run compared again with e2e_pct a clock field
  rc=0; log "compare only: the test run's record of 21:02Z-21:16Z, clock fields at, selection_s, e2e_pct"
else
rm -f $P/b3check.jsonl
inlane abl262lane-s0 check "$TEST"; rc=$?
rm -rf $T/abl262s0 $T/.abl262s0-v26caches
fi
out=$(cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262_b3split.py compare "$TEST" 2>&1); cmp=$?
echo "$out" >> $L
t1=$(date -u +%FT%TZ)
if [ $rc -ne 0 ] || [ $cmp -ne 0 ]; then
  res="DIFFER (run exit $rc, compare exit $cmp): split dropped, the single lane kept"
else
  res="EQUAL (record identical to the single lane's, clock fields ignored)"
fi
[ -n "$COMPARE_ONLY" ] || ( flock 9; cd $V
  printf '\n- Test (%s to %s): `%s` run again by the part runner (abl262_b3split.py check, tree abl262s0): %s.\n' \
    "$t0" "$t1" "$TEST" "$res" >> $PLAN ) 9>$GITLOCK
[ -n "$COMPARE_ONLY" ] || commit $PLAN "section 6, the B3 split test's result and time"
[ $cmp -eq 0 ] && [ $rc -eq 0 ] || { log "SPLIT DROPPED: $res"; touch $Q/split_dropped; exit 0; }
log "TEST EQUAL"
# hold the single lane at its gate, write the queue, stop it there
M=$(mainpid)
[ -e $HOLD ] && { log "side.hold already present: split dropped"; exit 0; }
touch $HOLD; trap 'rm -f $HOLD' EXIT
log "side.hold set: waiting for the single lane (pid $M) to reach its gate"
ok=0
for i in $(seq 1 90); do
  st=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['state'])" $W/overnight/inflight/pid$M.json 2>/dev/null)
  [ "$st" = waiting ] && { ok=1; break; }
  sleep 20
done
if [ $ok -ne 1 ]; then rm -f $HOLD; log "the single lane did not reach its gate in 30 min: split dropped"; exit 0; fi
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262_b3split.py queue >> $L 2>&1)
kill -TERM $M; sleep 5; rm -f $HOLD
log "single lane stopped at its gate (pid $M); side.hold removed; abl262_lanes.sh restarts it in split mode"
for i in $(seq 1 30); do grep -q 'b3: split by instance' <(tail -n 400 $L) && break; sleep 20; done
log "single lane restarted: $(grep 'b3: split by instance' $L | tail -1 | cut -c1-90)"
for k in 1 2 3 4 5 6; do
  while true; do
    why=$(room); r=$?
    [ $r -eq 0 ] && break
    [ $r -eq 2 ] && { floor_seen=1; break; }
    log "part lane $k waits ($why)"; sleep 120
  done
  [ $floor_seen -eq 1 ] && { log "MemAvailable seen under 6 GiB: no further lane ($((k - 1)) started)"; break; }
  (cd $V && env PROVISO_WORK=$W $PY abl262_b3split.py register $k >> $L 2>&1) || { log "nothing left to claim: $((k - 1)) part lanes"; break; }
  partlane $k &
  sleep 600
done
wait
log "every part lane ended"
log "end"
