#!/bin/bash
# cloud/cmp40wait.sh (tier 1 d; priorities of 23 Dec ~18:40Z: "the 40-pair comparison ... started when a) has fewer runs
# than its places"): waits until dask's and sympy's ValueRTS + testmon pairs not yet done (results/b1c/progress-tools.json)
# are fewer than their places (MOVED_MAX 4 on each of sets A and B: 8). Then one pair alone on lane A (CPU 28) as the
# test of the new round (B1C_RECORD_AGAIN; rule of 23 Dec: a harness change is tested on one pair first), compared by
# cloud/cmp40_compare.py; only if that pair ends with exit 0 and its comparison gives a verdict, the other 39 pairs go
# to lanes A (CPU 28) and B (CPU 29), alternately in the order of cmp40.json. A failed test stops here (logged).
H=/home/thnam; V=$H/proviso-dev/research/v2; LOG=$H/cloud-logs/cmp40wait.log; PLACES=${CMP40_PLACES:-8}
log() { echo "$(date -u +%FT%TZ) $*" >> $LOG; }
exec 9>/tmp/cmp40wait.lock; flock -n 9 || { echo "already running"; exit 1; }
left() { python3 -c "
import json; d=json.load(open('$V/results/b1c/progress-tools.json'))['projects']
print(sum(d[p]['pairs'] - d[p]['done_valuerts_testmon'] for p in ('dask', 'sympy')))"; }
log "BEGIN waiting: a) left $(left), places $PLACES"
while [ "$(left)" -ge "$PLACES" ]; do sleep 300; done
log "a) left $(left) < $PLACES: starting the test pair"
read -r -a ALL <<< "$(python3 -c "
import json; d=json.load(open('$V/results/b1c/loadcheck/kinds-20261223/cmp40.json'))
print(' '.join(f'{p}:{x[\"rank\"]}' for p, xs in d.items() for x in xs))")"
TEST=${CMP40_TEST:-loguru:0}
bash $V/cloud/cmp40lane.sh A 28 $TEST
p=${TEST%%:*}; rk=${TEST##*:}
if ! grep -q '"exit": 0' $V/results/cloud/jobs/b1ct-$p-r$rk-cmp40-a1.json $V/results/cloud/jobs/b1ct-$p-r$rk-cmp40-a2.json 2>/dev/null; then
  log "STOP test pair $TEST without exit 0: the other 39 not started"; exit 1; fi
out=$(python3 $V/cloud/cmp40_compare.py 2>&1); log "test compare: $(echo "$out" | tr '\n' ' ' | cut -c1-400)"
v=$(python3 -c "
import json
for l in open('$V/results/b1c/loadcheck/cmp40/compare.jsonl'):
    r=json.loads(l)
    if r['project']=='$p' and r['rank']==$rk: print(r['verdict'])")
case "$v" in identical|"map differs"|"selection differs"|"map and selection differ") ;;
  *) log "STOP test pair $TEST: comparison gave '$v': the other 39 not started"; exit 1 ;; esac
log "test pair $TEST: $v; starting the other pairs on lanes A and B"
A=(); B=(); i=0
for x in "${ALL[@]}"; do [ "$x" = "$TEST" ] && continue; if [ $((i % 2)) = 0 ]; then A+=("$x"); else B+=("$x"); fi; i=$((i + 1)); done
tmux new-session -d -s cmp40A "bash $V/cloud/cmp40lane.sh A 28 ${A[*]}"
tmux new-session -d -s cmp40B "bash $V/cloud/cmp40lane.sh B 29 ${B[*]}"
log "lanes started: A ${#A[@]} pairs, B ${#B[@]} pairs"
