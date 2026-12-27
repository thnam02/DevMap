#!/bin/bash
# b3_mapcommit_run.sh (user, 2026-12-18, option a): Track C's B3 items again at the instance map's own commit for the
# rows whose stored base commit differs from it only in tool cache files (results/audit/b3_mapcommit.json):
#   1. the rows of Track C's sample (their earlier records kept in v26eval/b3/superseded-20261218/), into Track C's folder;
#   2. all such rows (31), into v26eval_mapcommit/ (V26_B3_MAPCOMMIT=1), for their identity check.
# Main slice, as Track C's items (v26c_main.sh item(): MemoryMax 6G, no swap, CPUQuota 100%, nice 19, idle IO), after
# MemAvailable >= 8 GB. Never kills anything.
W=$HOME/proviso-work/v2; WT=$HOME/devmap-v26; PY=$HOME/proviso-work/venv-v26/bin/python
L=$HOME/proviso-logs/v26eval.log; A=$HOME/proviso-logs/nightwatch.alerts; RES=$HOME/proviso-dev/research/v2/results
say() { echo "$(date -u +%FT%TZ) B3MC: $*" | tee -a $A >> $L; }
mem() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }
run() {   # unit, extra -E options...
  local u=$1; shift
  while [ "$(mem)" -lt 8000 ]; do sleep 60; done
  systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% \
    -p Nice=19 -p CPUWeight=1 -p IOSchedulingClass=idle -p OOMScoreAdjust=1000 -p LimitNOFILE=65536 \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$WT/research/v2 \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin "$@" $PY v26_eval.py select b3
  echo $?
}
SUP=$W/v26eval/b3/superseded-20261218; mkdir -p $SUP
n=0
for id in $(python3 -c "
import json
s=json.load(open('$RES/v26/b3_sample.json')); want=set(s['incomplete'])|set(s['complete_sample'])
for x in json.load(open('$RES/audit/b3_mapcommit.json')):
    if x['verdict']=='passes':
        for i in x['rows']:
            if i in want: print(i)"); do
  f=$W/v26eval/b3/$(echo "$id" | sed 's/[^A-Za-z0-9_.-]\+/_/g').json
  [ -f "$f" ] && mv "$f" $SUP/ && n=$((n + 1))
done
say "sample rows on a re-recorded instance map: $n earlier records kept in $SUP; Track C's B3 items again at the map's own commit"
rc=$(run v26c-b3-mapcommit-sample)
say "sample rows done (exit $rc)"
mkdir -p $W/v26eval_mapcommit
rc=$(run v26c-b3-mapcommit-all -E V26_OUT=$W/v26eval_mapcommit -E V26_B3_MAPCOMMIT=1)
say "all 31 rows done (exit $rc): v26eval_mapcommit/b3"
