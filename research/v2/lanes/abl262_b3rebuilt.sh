#!/bin/bash
# abl262_b3rebuilt.sh (user, 2026-12-26): the 5 B3 pytest cases of ABLATION_V262_PLAN.md section 5 in one lane, lowest
# priority: first one case (the test of the harness change: the rebuild runs and gives a commit id, and a record where
# the id is equal), then the other 4 (restart once); its own tree deleted after each run; admit (both conditions);
# after the B3 lane has ended, the admitted records merged into results/b3/ablation-v2.6.2.jsonl in the serial order
# and committed, unless the finisher has closed this lane (time bound). Lane limits: one CPU, nice 19, idle I/O,
# MemoryMax 14G, no swap; the 2 h item limit applies (abl262_itemlimit.py). Unit names by number (no timing word).
V=$HOME/proviso-dev/research/v2; W=$HOME/proviso-work/v2; L=$HOME/proviso-logs/v262.log
PY=$HOME/proviso-work/venv-v26/bin/python; P=$W/abl262parts; GITLOCK=/tmp/abl262-git.lock
MAIN=results/b3/ablation-v2.6.2.jsonl
T=$W/b3-pytest-dev__pytest/trees
log() { echo "$(date -u +%FT%TZ) abl262_b3rebuilt: $*" >> $L; }
memavail() { awk '/MemAvailable/ {printf "%.1f", $2/1048576}' /proc/meminfo; }
inlane() {   # inlane K CASES...
  local k=$1; shift
  while [ -e $W/overnight/side.pause ] || awk -v m=$(memavail) 'BEGIN {exit !(m < 4)}'; do sleep 120; done
  (cd $V && systemd-run --user --scope --quiet --unit=abl262lane-t$k-$$ -p MemoryMax=14G -p MemorySwapMax=0 \
     -p CPUQuota=100% nice -n 19 ionice -c3 env PROVISO_WORK=$W V262_LOG=$L $PY abl262_b3rebuilt.py run "$@" >> $L 2>&1)
  local rc=$?
  rm -rf $T/abl262b3r $T/.abl262b3r-v26caches
  return $rc
}
mapfile -t C < <(cd $V && env PROVISO_WORK=$W $PY abl262_b3rebuilt.py cases)
log "start (${#C[@]} cases; test on ${C[0]})"
inlane 0 "${C[0]}"; rc=$?
st=$(cd $V && env PROVISO_WORK=$W $PY abl262_b3rebuilt.py admit --dry 2>/dev/null | grep -F "${C[0]}:")
log "test exit $rc: $st"
if [ $rc -ne 0 ] || [ -z "$st" ] || [[ "$st" == *"pending"* ]]; then
  log "TEST FAILED: no further case run; the 5 stay without a record (listed as not run by the time bound)"; exit 0
fi
log "TEST PASSED (the rebuild ran and the case has a state)"
for try in 1 2; do
  inlane $try "${C[@]:1}"; rc=$?
  log "cases 2-5 exit $rc (try $try)"
  [ $rc -eq 0 ] && break
done
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262_b3rebuilt.py admit >> $L 2>&1)
log "admit: $(grep -c . $P/b3-rebuilt.jsonl 2>/dev/null) admitted; waiting for the B3 lane to end"
until grep -q 'abl262_lanes: lane b3 exit' $L && ! pgrep -f 'python abl262.py b3$' >/dev/null; do sleep 120; done
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262_b3rebuilt.py merge >> $L 2>&1) && {
  ( flock 9
    (cd $V && git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "$MAIN: the admitted rebuilt B3 pytest cases merged (abl262_b3rebuilt.py, ABLATION_V262_PLAN.md section 5)" -- $MAIN) >> $L 2>&1 &&
      log "committed $MAIN $(cd $V && git rev-parse --short HEAD)" || log "commit FAILED $MAIN"
    (cd $V && timeout 150 git push -q origin eval-pc) >> $L 2>&1 || log "push failed: commits kept local" ) 9>$GITLOCK
} || log "not merged (closed by the time bound, or refused)"
log "end"
