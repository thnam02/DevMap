#!/bin/bash
# b3_mapcommit_rest.sh (user, 2026-12-18, second answer): the 25 B3 rows on a re-recorded instance map that are not
# in Track C's sample, selected as Track C does (every configuration) at the map's own commit, into v26eval_mapcommit;
# main slice as Track C's items, after MemAvailable >= 8 GB. Then b3_mapcommit_identity.py over all 31 (stop rule:
# a verdict change or a selected difference above 1% of the universe; alert "B3MC STOP"). Never kills anything.
W=$HOME/proviso-work/v2; WT=$HOME/devmap-v26; PY=$HOME/proviso-work/venv-v26/bin/python
L=$HOME/proviso-logs/v26eval.log; A=$HOME/proviso-logs/nightwatch.alerts; V=$HOME/proviso-dev/research/v2
say() { echo "$(date -u +%FT%TZ) B3MC: $*" | tee -a $A >> $L; }
while [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -lt 8000 ]; do sleep 60; done
mkdir -p $W/v26eval_mapcommit
say "the other 25 rows start (map's own commit, into v26eval_mapcommit)"
systemctl --user reset-failed v26c-b3-mapcommit-rest 2>/dev/null
systemd-run --user --wait --collect --quiet --unit=v26c-b3-mapcommit-rest -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% \
  -p Nice=19 -p CPUWeight=1 -p IOSchedulingClass=idle -p OOMScoreAdjust=1000 -p LimitNOFILE=65536 \
  -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$WT/research/v2 \
  -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin \
  -E V26_OUT=$W/v26eval_mapcommit -E V26_B3_MAPCOMMIT=1 $PY v26_eval.py select b3
say "the other 25 rows done (exit $?)"
cd $V && out=$(PROVISO_WORK=$W $PY b3_mapcommit_identity.py 2>&1); rc=$?
echo "$out" >> $L
[ $rc = 3 ] && say "STOP (user's rule): $(echo "$out" | grep '^STOP' | head -5 | tr '\n' ' ')"
say "identity over the 31: $(echo "$out" | head -1) (exit $rc)"
