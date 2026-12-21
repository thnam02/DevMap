#!/bin/bash
# cloud/sympy_next.sh (cloud, user 2026-12-21 ~03:50Z: "Start sympy's NameRTS (B1 and SWE) now, or tell me what blocks
# it. It is the longest job and must not wait at the back"). Tmux sympynext. B1 sympy is not started: NameRTS's init
# keeps one process per test file (610 x ~320 MB, ~195 GB per pair) and the machine has 125 GiB. The SWE jobs run first
# among NameRTS jobs, one at a time (each held 65 GiB after its init on 12-20, with 0 records):
#   1. ~/cloud-queue/nriso-first lists the job (cloud/slot.sh: while prio.hold exists only listed NameRTS jobs start;
#      cloud/loadguard.sh keeps prio.hold while this file is not empty, so no other NameRTS job starts and memory frees
#      as the running ones finish); ~/cloud-queue/memlast/UNIT: cloud/memguard.sh freezes it only when no other
#      NameRTS unit runs
#   2. the job starts (cloud/nriso_cloud.sh) when no audit job waits and MemAvailable is at least 80 GiB (65 + the 15
#      GiB kept free)
#   3. at its end the next one; when both have ended the file is emptied
# B1b sympy's record of 12-20 (stopped, 0 records) is set aside by nriso_cloud.sh's own rule for a stopped job's record.
H=/home/thnam; V=$H/proviso-dev/research/v2; Q=$H/cloud-queue; L=$H/cloud-logs/sympynext.log
log() { echo "$(date -u +%FT%TZ) sympynext: $*" >> $L; }
exec 9>/tmp/sympynext.lock; flock -n 9 || exit 0
mkdir -p $Q/memlast
log start
for job in "b1b sympy__sympy" "b3 sympy__sympy"; do
  set -- $job; key=nriso-$1-$2
  if [ -f $V/results/cloud/jobs/$key-c0.json ] && grep -q '"exit": 0,' $V/results/cloud/jobs/$key-c0.json; then log "$key done before"; continue; fi
  echo $key > $Q/nriso-first; touch $Q/memlast/cj-$key-c0
  log "$key first among NameRTS jobs; waiting for no audit job waiting and 80 GiB available"
  while true; do
    m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
    w=$(pgrep -af 'cloud/slot.sh [0-9]+ [0-9]+ (audit|order) ' | grep -vc '^$')
    [ $w = 0 ] && [ $m -ge 80 ] && break
    sleep 60
  done
  [ -e $Q/$key.stopped ] && mv $Q/$key.stopped $Q/$key.stopped-20261220
  # the 12-20 record of the stopped job (exit 9) is kept beside, as nriso_cloud.sh does for a requeued job
  [ -f $V/results/cloud/jobs/$key-c0.json ] && mv $V/results/cloud/jobs/$key-c0.json $V/results/cloud/jobs/$key.aside-stopped-20261220-c0.json
  log "$key started: MemAvailable $m GiB"
  tmux new-session -d -s $key "bash $V/cloud/nriso_cloud.sh $1 $2"
  sleep 60
  while tmux has-session -t "=$key" 2>/dev/null; do sleep 60; done
  log "$key ended: $(cat $V/results/cloud/jobs/$key-c0.json 2>/dev/null | tr -d '\n' | cut -c1-200)"
  rm -f $Q/memlast/cj-$key-c0
done
: > $Q/nriso-first
log "done"
