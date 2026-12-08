#!/bin/bash
# b3_memwatch.sh [UNIT] (user, 2026-12-08): read-only memory sampler beside a B3 unit (default b3), every 10 s while it
# is active: the unit's cgroup memory.current and memory.peak, its anonymous memory, the largest process's RSS, and the
# last line of b3.log (the step that last finished). Lines go to ~/proviso-logs/b3_memwatch.<UNIT>.log, so the peaks a
# step reached are known even when a memory kill stops the unit before b3.py writes its row. Changes nothing.
U=${1:-b3}; L=$HOME/proviso-logs/b3_memwatch.$U.log
while true; do
  if systemctl --user is-active -q $U; then
    cg=/sys/fs/cgroup$(systemctl --user show $U -p ControlGroup --value)
    cur=$(( $(cat $cg/memory.current 2>/dev/null || echo 0) / 1048576 ))
    pk=$(( $(cat $cg/memory.peak 2>/dev/null || echo 0) / 1048576 ))
    anon=$(( $(awk '$1=="anon"{print $2}' $cg/memory.stat 2>/dev/null || echo 0) / 1048576 ))
    top=$(for p in $(cat $cg/cgroup.procs 2>/dev/null; find $cg -mindepth 2 -name cgroup.procs -exec cat {} + 2>/dev/null); do
            awk -v p=$p '/^VmRSS/{print $2, p}' /proc/$p/status 2>/dev/null; done | sort -n | tail -1)
    comm=$(ps -o comm= -p ${top#* } 2>/dev/null)
    echo "$(date -u +%FT%TZ) $U current_mb $cur peak_mb $pk anon_mb $anon top_rss_mb $(( ${top% *} / 1024 )) ($comm) | $(tail -1 $HOME/proviso-logs/b3.log | cut -c1-120)" >> $L
  fi
  sleep 10
done
