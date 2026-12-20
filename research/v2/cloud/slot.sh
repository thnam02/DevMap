#!/bin/bash
# cloud/slot.sh RESERVE_GIB (cloud, user 2026-12-20): wait for a job slot on the cloud machine: fewer than 8 jobs
# (cloud job units cj-* and equivalence checks) and MemAvailable >= 15 GiB kept free + RESERVE_GIB for the new job.
# Call with the slot lock held (flock on /tmp/cloudslot.lock) and start the job before releasing it.
export XDG_RUNTIME_DIR=/run/user/$(id -u)
need=$(( 15 + ${1:-8} ))
while true; do
  j=$(( $(systemctl --user list-units --type=service --state=activating,active --no-legend 'cj-*' | wc -l) + $(pgrep -fc 'cloud/equiv.py run') ))
  m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
  [ $j -lt 8 ] && [ $m -ge $need ] && exit 0
  sleep 30
done
