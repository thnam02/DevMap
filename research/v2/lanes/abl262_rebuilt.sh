#!/bin/bash
# abl262_rebuilt.sh (user, 2026-12-25): the 22 B1b instances of ABLATION_V262_PLAN.md section 3 (rebuilt fixed commit
# with the map's commit id) in one lane: seaborn, then xarray (abl262_rebuilt.py run; restart once each), the lane's
# own tree deleted after each; then abl262_rebuilt.py admit (default selection against the stored default row); then,
# once the single B1b lane has merged its parts (abl262parts/merged), the admitted records merged into
# results/b1b/ablation-v2.6.2.jsonl in the serial order (abl262_part.merge, an instance in two sources refused) and
# committed. Same lane limits: one CPU, nice 19, idle I/O, MemoryMax 14G, no swap; the 2 h item limit applies
# (abl262_itemlimit.py). Unit names by number (no timing word).
V=$HOME/proviso-dev/research/v2; W=$HOME/proviso-work/v2; L=$HOME/proviso-logs/v262.log
PY=$HOME/proviso-work/venv-v26/bin/python; P=$W/abl262parts; GITLOCK=/tmp/abl262-git.lock
MAIN=results/b1b/ablation-v2.6.2.jsonl
log() { echo "$(date -u +%FT%TZ) abl262_rebuilt: $*" >> $L; }
memavail() { awk '/MemAvailable/ {printf "%.1f", $2/1048576}' /proc/meminfo; }
log "start (22 instances: seaborn 6, xarray 16)"
k=0
for repo in mwaskom__seaborn pydata__xarray; do
  for try in 1 2; do
    k=$((k + 1))
    while [ -e $W/overnight/side.pause ] || awk -v m=$(memavail) 'BEGIN {exit !(m < 4)}'; do sleep 120; done
    log "$repo start (try $try; MemAvailable $(memavail) GiB)"
    (cd $V && systemd-run --user --scope --quiet --unit=abl262lane-r$k-$$ -p MemoryMax=14G -p MemorySwapMax=0 \
       -p CPUQuota=100% nice -n 19 ionice -c3 env PROVISO_WORK=$W V262_LOG=$L $PY abl262_rebuilt.py run $repo >> $L 2>&1)
    rc=$?
    rm -rf $W/b1b-$repo/trees/abl262r $W/b1b-$repo/trees/.abl262r-v26caches
    log "$repo exit $rc (try $try; $(grep -c . $P/rebuilt-$repo.jsonl 2>/dev/null) records)"
    [ $rc -eq 0 ] && break
  done
done
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262_rebuilt.py admit >> $L 2>&1)
log "admit done: $(grep -c . $P/b1b-rebuilt.jsonl 2>/dev/null) admitted; waiting for the single lane's merge"
while [ ! -e $P/merged ]; do sleep 120; done
while pgrep -f 'python abl262.py b1b$' >/dev/null; do sleep 60; done   # its commit made
[ -e $P/single-lane.pre-merge.jsonl ] && mv $P/single-lane.pre-merge.jsonl $P/single-lane.pre-merge.parts.jsonl
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY -c "
import abl262_part as P
P.merge(parts=[P.os.path.join(P.PARTS, 'b1b-rebuilt.jsonl')])" >> $L 2>&1) && {
  ( flock 9
    (cd $V && git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "$MAIN: the admitted rebuilt B1b instances merged (abl262_rebuilt.py, ABLATION_V262_PLAN.md section 3)" -- $MAIN) >> $L 2>&1 &&
      log "committed $MAIN $(cd $V && git rev-parse --short HEAD)" || log "commit FAILED $MAIN"
    (cd $V && timeout 150 git push -q origin eval-pc) >> $L 2>&1 || log "push failed: commits kept local" ) 9>$GITLOCK
} || log "merge of the rebuilt records FAILED (nothing written)"
log "end"
