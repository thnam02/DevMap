#!/bin/bash
# cloud/slot.sh RESERVE_GIB CPUS KIND KEY (cloud, user 2026-12-20): wait for room for one job on the cloud machine:
#   CPUs   the running jobs' declared CPUs (/tmp/cloudjobs/<key>: "cpus reserve_gib start") + CPUS <= 16; an equivalence
#          check not registered (started before this rule) counts 1
#   memory MemAvailable, less the reserve of jobs started in the last 10 minutes (not yet grown), >= 15 GiB + RESERVE_GIB
#   order  the trace first (user, 2026-12-20): a job that is not KIND trace also waits while any trace job waits
# The lock (/tmp/cloudslot.lock) is held only while checking, never while waiting, so a trace job arriving later is
# never stuck behind a waiting job. On return the job is registered; the caller removes /tmp/cloudjobs/KEY at its end.
res=$1; cpus=$2; kind=$3; key=$4
mkdir -p /tmp/cloudjobs /tmp/cloudwait
[ "$kind" = trace ] && echo $cpus > /tmp/cloudwait/$key
while true; do
  (
    flock 9
    now=$(date +%s); used=0; young=0
    for f in /tmp/cloudjobs/*; do [ -e "$f" ] || continue
      read c r t < $f; used=$(( used + c )); [ -n "$t" ] && [ $(( now - t )) -lt 600 ] && young=$(( young + r )); done
    ne=$(pgrep -fc "cloud/equiv.py run"); nr=$(ls /tmp/cloudjobs | grep -c '^equiv-'); [ $ne -gt $nr ] && used=$(( used + ne - nr ))
    m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
    tw=$(ls /tmp/cloudwait | grep -vxc "$key")
    if [ $(( used + cpus )) -le 16 ] && [ $(( m - young )) -ge $(( 15 + res )) ] && { [ "$kind" = trace ] || [ $tw = 0 ]; }; then
      echo "$cpus $res $now" > /tmp/cloudjobs/$key; rm -f /tmp/cloudwait/$key; exit 0
    fi
    exit 1
  ) 9>/tmp/cloudslot.lock && exit 0
  sleep 20
done
