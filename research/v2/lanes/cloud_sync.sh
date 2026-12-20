#!/bin/bash
# cloud_sync.sh (user, 2026-12-20): copy paths (relative to $HOME) from the PC to the cloud machine (`ssh cloud`, whose
# /home/thnam points to its own home, so every path is the same on both). Never during a timing block: before each
# path it waits while a trackf-* unit is active, and a transfer running when one starts is stopped (rsync --partial
# resumes it after). Low priority on the PC (nice 19, idle IO). Logs and NameRTS run logs are not copied.
#   cloud_sync.sh PATH ...            -> ~/proviso-logs/cloud_sync.log
L=$HOME/proviso-logs/cloud_sync.log
busy() { systemctl --user list-units --type=service --state=active --no-legend 'trackf-*' | grep -q .; }
log() { echo "$(date -u +%FT%TZ) cloud_sync: $*" >> $L; }
cd $HOME
for p in "$@"; do
  while true; do
    while busy; do sleep 30; done
    s=$(date +%s)
    nice -n 19 ionice -c3 rsync -a --partial --relative --delete \
      --exclude 'nr-logs/' --exclude '*.log' --exclude '*.log.gz' --exclude '__pycache__/' --exclude '.pytest_cache/' \
      "$p" cloud: &
    r=$!; stopped=0
    while kill -0 $r 2>/dev/null; do
      if busy; then kill $r; stopped=1; log "$p: stopped for a timing block"; fi
      sleep 5
    done
    wait $r; rc=$?
    [ $stopped = 1 ] && continue
    log "$p: rsync exit $rc in $(( $(date +%s) - s )) s"
    [ $rc = 0 ] && break
    sleep 60
  done
done
log "done: $*"
