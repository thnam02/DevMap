#!/bin/bash
# cloud/loadwatch.sh (user, 2026-12-23 ~13:50Z): if the 1-minute load stays above 80 for 15 minutes (15 samples a
# minute apart), write 3 to ~/cloud-queue/b1c.moved_max: cloud/b1ct_sched.py then starts at most 3 dask/sympy
# recordings per CPU set (6 instead of 8). Nothing running is stopped; the limit is not raised again by this script.
F=~/cloud-queue/b1c.moved_max; LOG=~/cloud-logs/loadwatch.log; LIM=${LOADWATCH_LIMIT:-80}; n=0
while true; do
  l=$(cut -d' ' -f1 /proc/loadavg)
  if awk -v l="$l" -v m="$LIM" 'BEGIN{exit !(l > m)}'; then n=$((n+1)); else n=0; fi
  if [ "$n" -ge 15 ] && [ "$(cat $F 2>/dev/null)" != 3 ]; then
    echo 3 > $F.new && mv $F.new $F
    echo "$(date -u +%FT%TZ) ALERT load above $LIM for 15 min (now $l): b1c.moved_max = 3 (6 dask/sympy recordings at once)" >> $LOG
  fi
  [ $(( $(date +%s) / 60 % 30 )) -eq 0 ] && echo "$(date -u +%FT%TZ) load $l above-limit run $n" >> $LOG
  sleep 60
done
