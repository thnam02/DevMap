#!/bin/bash
# equiv_all.sh (cloud, user 2026-12-20): every project's equivalence check (cloud/equiv.py run), up to 8 at a time,
# counted across every equiv_all.sh run on the machine; each started only while MemAvailable stays above 15 GiB + 8 GiB. In tmux; one log per project.
V=$HOME/proviso-dev/research/v2; L=$HOME/cloud-logs; mkdir -p $L
PY=$HOME/proviso-work/venv-v26/bin/python
export PROVISO_WORK=$HOME/proviso-work/v2 HOME=/home/thnam PATH=/home/thnam/.local/bin:/usr/local/bin:/usr/bin:/bin
memok() { [ $(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo) -ge 23 ]; }
for bp in "$@"; do
  while [ $(pgrep -fc "cloud/equiv.py run") -ge 8 ] || ! memok; do sleep 20; done   # 8 across every equiv_all.sh run
  b=${bp%%:*}; p=${bp##*:}
  ( cd $V && $PY cloud/equiv.py run $b $p > $L/equiv-$b-$p.log 2>&1; echo "$(date -u +%FT%TZ) $b $p exit $?" >> $L/equiv.done ) &
  sleep 5
done
wait
echo "$(date -u +%FT%TZ) all done" >> $L/equiv.done
