#!/bin/bash
# cloud/slot.sh RESERVE_GIB CPUS KIND KEY (cloud, user 2026-12-20): wait for room for one job on the cloud machine:
#   CPUs   the jobs' declared CPUs (each running job: /tmp/cloudjobs/<key>, its CPUs inside) + CPUS <= 16
#   memory MemAvailable >= 15 GiB kept free + RESERVE_GIB for the new job
#   order  the trace first (user, 2026-12-20): a job that is not KIND trace also waits while any trace job waits
# Call with the slot lock held (flock /tmp/cloudslot.lock); on return the job is registered (/tmp/cloudjobs/KEY);
# the caller removes the file when the job ends. A waiting trace job shows as /tmp/cloudwait/KEY.
res=$1; cpus=$2; kind=$3; key=$4
mkdir -p /tmp/cloudjobs /tmp/cloudwait
need=$(( 15 + res ))
[ "$kind" = trace ] && echo $cpus > /tmp/cloudwait/$key
while true; do
  used=0; for f in /tmp/cloudjobs/*; do [ -e "$f" ] && used=$(( used + $(cat $f) )); done
  m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
  tw=$(ls /tmp/cloudwait 2>/dev/null | grep -v "^$key$" | wc -l)
  if [ $(( used + cpus )) -le 16 ] && [ $m -ge $need ] && { [ "$kind" = trace ] || [ $tw = 0 ]; }; then
    echo $cpus > /tmp/cloudjobs/$key; rm -f /tmp/cloudwait/$key; exit 0
  fi
  sleep 20
done
