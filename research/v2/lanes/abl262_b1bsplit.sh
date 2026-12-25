#!/bin/bash
# abl262_b1bsplit.sh (user, 2026-12-25): B1b of the RQ2 ablation split by repository (abl262_part.py); B3 stays one
# lane. Steps: (1) wait until a B1 lane has ended; (2) the test: abl262_part.py check pallets__flask (a small repository
# the single lane has finished) in a lane, compared with the single lane's records; differ -> the split is dropped and
# the single lane goes on untouched; (3) claim whole repositories from the end of the B1b order, sphinx first, only those
# the single lane has no record of and is not on; (4) the single lane is stopped at an item boundary (side.hold makes
# every lane wait at its next gate; the single lane's python, waiting there, is stopped; the hold is removed) and
# abl262_lanes.sh restarts it (its one restart), skipping the claimed repositories and, at its end, waiting for the
# parts and merging them; (5) one part lane per claimed repository, each only after a further B1 lane has ended, with
# the memory guard's room (no side.pause, MemAvailable >= 4 GiB), 4 idle CPUs, under 8 lanes, never beside a timing
# block. Each part lane: one CPU, nice 19, idle I/O, MemoryMax 14G, no swap, restarted once, its own tree deleted at the
# end, then done-REPO or failed-REPO. Unit names by number (no timing word in them).
V=$HOME/proviso-dev/research/v2; W=$HOME/proviso-work/v2; L=$HOME/proviso-logs/v262.log
PY=$HOME/proviso-work/venv-v26/bin/python
P=$W/abl262parts; HOLD=$W/overnight/side.hold; GITLOCK=/tmp/abl262-git.lock
MAIN=results/b1b/ablation-v2.6.2.jsonl
ORDER_END="sphinx-doc__sphinx sympy__sympy"   # from the end of the B1b order, sphinx first
TEST=pallets__flask
mkdir -p $P
log() { echo "$(date -u +%FT%TZ) abl262_split: $*" >> $L; }
cfree() { df -B1 --output=avail /mnt/c | tail -1 | awk '{printf "%.2f", $1/1073741824}'; }
memavail() { awk '/MemAvailable/ {printf "%.1f", $2/1048576}' /proc/meminfo; }
idlecpus() { local a b; a=($(head -1 /proc/stat)); sleep 10; b=($(head -1 /proc/stat));
  local it=$(( (b[4]+b[5]) - (a[4]+a[5]) )) tot=0 i; for i in 1 2 3 4 5 6 7 8; do tot=$((tot + b[i] - a[i])); done
  awk -v i=$it -v t=$tot -v n=$(nproc) 'BEGIN {printf "%.1f", n*i/t}'; }
timing() { (cd $V && env PROVISO_WORK=$W $PY -c "import v262_rerun as G; print(' '.join(G._timing_blocks()))" 2>/dev/null); }
b1ends() { grep -cE 'abl262_lanes: lane b1:[a-z]+ exit 0' $L; }
lanes() { echo $(( $(systemctl --user list-units 'abl262lane-*' --no-legend --plain --state=active | wc -l) \
  + $(pgrep -f 'abl262.py b1 sympy' >/dev/null && echo 1 || echo 0) )); }
mainpid() { pgrep -f 'python abl262.py b1b$' | head -1; }
room() {   # the gate for a new lane; prints why not
  local t n ic ma
  [ -e $W/overnight/side.pause ] && { echo "memory guard pause"; return 1; }
  t=$(timing); [ -n "$t" ] && { echo "timing block $t"; return 1; }
  n=$(lanes); ic=$(idlecpus); ma=$(memavail)
  awk -v n=$n -v i=$ic -v m=$ma 'BEGIN {exit !(n < 8 && i >= 4 && m >= 4)}' && return 0
  echo "lanes $n, idle CPUs $ic, MemAvailable $ma GiB"; return 1
}
waitroom() { local why; while ! why=$(room); do log "$1 waits ($why)"; sleep 120; done; }
commit() {
  ( flock 9
    (cd $V && git add -- "$1" && git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "$1: $2" -- "$1") >> $L 2>&1 &&
      log "committed $1 $(cd $V && git rev-parse --short HEAD)" || log "commit FAILED $1"
    (cd $V && timeout 150 git push -q origin eval-pc) >> $L 2>&1 || log "push failed: commits kept local" ) 9>$GITLOCK
}
inlane() {   # inlane UNIT ARGS...: one lane run of abl262_part.py, exit code returned
  local u=$1; shift
  (cd $V && systemd-run --user --scope --quiet --unit=$u-$$ -p MemoryMax=14G -p MemorySwapMax=0 -p CPUQuota=100% \
     nice -n 19 ionice -c3 env PROVISO_WORK=$W V262_LOG=$L $PY abl262_part.py "$@" >> $L 2>&1)
}
rmtree() { rm -rf "$W/b1b-$1/trees/abl262p" "$W/b1b-$1/trees/.abl262p-v26caches"; }
partlane() {   # partlane REPO K
  local repo=$1 k=$2 try rc
  for try in 1 2; do
    log "part lane $repo start (try $try; idle CPUs $(idlecpus), MemAvailable $(memavail) GiB, C: $(cfree) GiB)"
    inlane abl262lane-p$k-$try run $repo; rc=$?
    rmtree $repo
    log "part lane $repo exit $rc (try $try; $(grep -c . $P/b1b-$repo.jsonl 2>/dev/null) records; C: $(cfree) GiB)"
    [ $rc -eq 0 ] && { touch $P/done-$repo; return 0; }
    [ $try -eq 1 ] && log "part lane $repo failed: restarted once (items with a record are skipped)"
  done
  log "part lane $repo failed again: left (records kept)"; touch $P/failed-$repo
}

log "start (test on $TEST, then claims from: $ORDER_END)"
B0=$(b1ends)
while [ $(b1ends) -lt 1 ]; do sleep 60; done
log "a B1 lane has ended ($(b1ends) so far)"
waitroom "test lane"
log "test lane $TEST start (abl262_part.py check; idle CPUs $(idlecpus), MemAvailable $(memavail) GiB)"
rm -f $P/check-$TEST.jsonl
inlane abl262lane-p0 check $TEST; rc=$?
rmtree $TEST
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262_part.py compare $TEST >> $L 2>&1); cmp=$?
if [ $rc -ne 0 ] || [ $cmp -ne 0 ]; then
  log "SPLIT DROPPED: the test on $TEST did not give identical records (run exit $rc, compare exit $cmp); single lane kept"
  touch $P/split_dropped; exit 0
fi
log "TEST EQUAL: $TEST part-runner records identical to the single lane's"
# claims: repositories the single lane has no record of and is not on now
M=$(mainpid)
cur=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1])).get('item',''))" $W/overnight/inflight/pid$M.json 2>/dev/null)
: > $P/claimed.new
for r in $ORDER_END; do
  n=$(grep -c "\"repo\": \"$r\"" $V/$MAIN)
  if [ "$n" -eq 0 ] && [[ "$cur" != *" $r-"* ]]; then echo $r >> $P/claimed.new; else log "not claimed: $r ($n records, single lane on '$cur')"; fi
done
[ -s $P/claimed.new ] || { log "nothing left to claim: single lane kept"; rm -f $P/claimed.new; exit 0; }
mv $P/claimed.new $P/claimed
log "claimed: $(tr '\n' ' ' < $P/claimed)"
# stop the single lane at an item boundary
[ -e $HOLD ] && { log "side.hold already present: split dropped, claims removed"; rm -f $P/claimed; exit 0; }
touch $HOLD; trap 'rm -f $HOLD' EXIT
log "side.hold set: waiting for the single lane (pid $M) to reach its gate"
ok=0
for i in $(seq 1 60); do
  st=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['state'])" $W/overnight/inflight/pid$M.json 2>/dev/null)
  [ "$st" = waiting ] && { ok=1; break; }
  sleep 30
done
if [ $ok -ne 1 ]; then rm -f $HOLD $P/claimed; log "the single lane did not reach its gate in 30 min: split dropped"; exit 0; fi
kill -TERM $M; sleep 5; rm -f $HOLD
log "single lane stopped at its gate (pid $M); side.hold removed; abl262_lanes.sh restarts it with the claims"
for i in $(seq 1 30); do grep -q 'b1b: repositories claimed by part lanes' <(tail -n 400 $L) && break; sleep 20; done
log "single lane restarted: $(grep 'b1b all .* to do' $L | tail -1 | cut -c1-60)"
k=0
for r in $(cat $P/claimed); do
  k=$((k + 1))
  while [ $(b1ends) -lt $k ]; do sleep 60; done
  waitroom "part lane $r"
  partlane $r $k &
  sleep 300
done
wait
log "every part lane ended"
while [ -n "$(mainpid)" ]; do sleep 60; done
if [ ! -e $P/merged ]; then
  log "the single lane ended without merging: merging here"
  (cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262_part.py merge >> $L 2>&1) && \
    commit $MAIN "ablation records with proviso-v2.6.2 (abl262.py), single lane and part lanes merged (abl262_part.py)"
fi
log "end"
