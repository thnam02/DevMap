#!/bin/bash
# v26_explain_pairs.sh (user, 2026-12-18): the gate table's unexplained picks, one pair per process and per systemd unit
# (6 GB, main slice, as Track C's items), in v26_explain.py queue's order (F3 / default picks first, then F2's), with the
# compact map loader. Not more memory: a pair killed at 6 GB is reported ("EXPLAIN PAIR ... over 6 GB") and the next
# goes on. Then v26_write.py rewrites the gate table (its explanation section) and the cell changes are listed.
W=$HOME/proviso-work/v2; WT=$HOME/devmap-v26; PY=$HOME/proviso-work/venv-v26/bin/python
L=$HOME/proviso-logs/v26eval.log; A=$HOME/proviso-logs/nightwatch.alerts
say() { echo "$(date -u +%FT%TZ) V26X: $*" | tee -a $A >> $L; }
mem() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }
cd $WT/research/v2
mapfile -t Q < <(PROVISO_WORK=$W $PY v26_explain.py queue)
say "explain pairs start: ${#Q[@]} pairs (${Q[*]})"
n=0
for q in "${Q[@]}"; do
  set -- $q; n=$((n + 1)); u=v26x-$2-$3
  w=0; while [ "$(mem)" -lt 8192 ]; do [ $w = 0 ] && say "$u waits: MemAvailable $(mem) MB < 8192 MB" && w=1; sleep 60; done
  systemctl --user reset-failed $u 2>/dev/null
  say "$u starts ($n of ${#Q[@]}, MemAvailable $(mem) MB): v26_explain.py run-pair $q"
  systemd-run --user --wait --collect --quiet --unit=$u -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% \
    -p Nice=19 -p CPUWeight=1 -p IOSchedulingClass=idle -p OOMScoreAdjust=1000 -p LimitNOFILE=65536 \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$WT/research/v2 \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin $PY v26_explain.py run-pair $q
  rc=$?
  pk=$(journalctl --user -u $u --since "-6h" --no-pager -o cat | grep -o '[0-9.]*[GM] memory peak' | tail -1)
  if journalctl --user -u $u --since "-6h" --no-pager -o cat | grep -q 'oom-kill\|OOM killer'; then
    say "EXPLAIN PAIR $q over 6 GB: killed by the OOM killer at its 6 GB limit (${pk:-peak not logged}); not retried"
  else
    say "$u exit $rc (${pk:-peak not logged})"
  fi
done
say "explain pairs end; v26-write-explain starts"
systemd-run --user --wait --collect --quiet --unit=v26x-write -p MemoryMax=6G -p MemorySwapMax=0 \
  -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$WT/research/v2 \
  -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin $PY v26_write.py
say "EXPLAIN PAIRS FINISHED: v26_write.py exit $? (results/V26_GATE.md rewritten; not committed)"
