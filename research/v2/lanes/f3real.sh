#!/bin/bash
# f3real.sh (user, 2026-12-18, item 2b): after the explain pairs, f3real.py on dask and sphinx pairs, one 6 GB unit each
L=$HOME/proviso-logs/v26eval.log; A=$HOME/proviso-logs/nightwatch.alerts; O=$HOME/proviso-work/v2/v26eval/f3real.jsonl
say() { echo "$(date -u +%FT%TZ) F3REAL: $*" | tee -a $A >> $L; }
mem() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }
until grep -q 'EXPLAIN PAIRS FINISHED' $L; do sleep 60; done
for pc in dask:035e05a330e7 dask:14f5a90e5628 sphinx:245dea0911d5 sphinx:ad3f3cc062ed; do
  p=${pc%%:*}; c=${pc##*:}; u=f3real-$p-$c
  while [ "$(mem)" -lt 8192 ]; do sleep 60; done
  systemctl --user reset-failed $u 2>/dev/null
  say "$u starts (MemAvailable $(mem) MB)"
  systemd-run --user --wait --collect --quiet --unit=$u -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% -p Nice=19 \
    -p IOSchedulingClass=idle -p OOMScoreAdjust=1000 -p StandardOutput=append:$O -p StandardError=append:$O.err \
    -p WorkingDirectory=$HOME/devmap-v26/research/v2 -E PROVISO_WORK=$HOME/proviso-work/v2 -E HOME=$HOME \
    -E PATH=/usr/local/bin:/usr/bin:/bin $HOME/proviso-work/venv-v26/bin/python $HOME/proviso-dev/research/v2/f3real.py $p $c
  say "$u exit $?"
done
say "F3REAL FINISHED ($O)"
