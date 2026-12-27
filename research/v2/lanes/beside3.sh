#!/bin/bash
# beside3.sh (2026-12-03, WSL restart): B1 xarray beside B1 sqlalchemy after the restart, as beside2.sh ran it before:
# 1 worker on CPU 9, 4 recording processes, v2.5.1, unit b1x MemoryMax 5632 MB (the user's limit from 12:25Z), no swap.
# Guard as before: unit b1 + b1x (anon) above 19 GB: xarray waits between pairs (overnight/b1-pause-xarray); below 18 GB
# lifted; sqlalchemy is never paused. When sqlalchemy really ends (overnight/sqla.done as a file), xarray stops at its
# next pair boundary (b1-stop-xarray) and beside.end is written for after_sqla3.sh.
W=$HOME/proviso-work/v2; RES=$HOME/proviso-dev/research/v2/results; B=$HOME/proviso-logs/bin; L=$HOME/proviso-logs/resume.log
O=$HOME/proviso-logs/overnight.log; DEV=$HOME/proviso-dev
APP=/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice
MEMLOG=$HOME/proviso-logs/b1xmem.log; CAP=5632
log() { echo "$(date -u +%FT%TZ) beside3: $*" >> $L; }
say() { echo "$(date -u +%FT%TZ) $*" >> $O; }
mb() { local f=$APP/$1.service/memory.current; [ -f $f ] && echo $(( $(cat $f) / 1048576 )) || echo 0; }
anon() { local f=$APP/$1.service/memory.stat; [ -f $f ] && awk '/^(anon|shmem) /{s+=$2} END{print int(s/1048576)}' $f || echo 0; }
rows() { cat $RES/b1/$1/rows.w*.jsonl 2>/dev/null | grep -c .; }
[ -f $W/overnight/sqla.done ] && { log "sqlalchemy already finished: nothing to do"; touch $W/overnight/beside.end; exit 0; }
[ -f $W/overnight/beside.end ] && { log "beside.end exists: not starting (remove it only if xarray beside sqlalchemy should run)"; exit 1; }
( while [ ! -f $W/overnight/beside.end ]; do
    a=$(mb b1); xc=$(mb b1x); x=$(anon b1x); echo "$(date -u +%FT%TZ) $a $x $xc $(anon b1)" >> $MEMLOG
    if [ $(( a + x )) -gt 19456 ] && [ ! -f $W/overnight/b1-pause-xarray ]; then
      touch $W/overnight/b1-pause-xarray
      echo "$(date -u +%FT%TZ) b1 $a MB + b1x $x MB > 19 GB: xarray workers paused between pairs" >> $HOME/proviso-logs/sidewatch.log
      say "GUARD EVENT: unit b1 $a MB + unit b1x $x MB above 19 GB: xarray workers wait between pairs (sqlalchemy not paused)"
    elif [ $(( a + x )) -lt 18432 ] && [ -f $W/overnight/b1-pause-xarray ]; then
      rm -f $W/overnight/b1-pause-xarray
      echo "$(date -u +%FT%TZ) b1 $a MB + b1x $x MB < 18 GB: xarray pause lifted" >> $HOME/proviso-logs/sidewatch.log
    fi
    sleep 5
  done ) &
GUARD=$!
rm -f $W/xarray/b1-stop-xarray
log "xarray goes on after the WSL restart: 1 worker on CPU 9, MemoryMax $CAP MB, rows so far $(rows xarray)"
say "B1 XARRAY: resumes beside sqlalchemy after the WSL restart (1 worker on CPU 9, MemoryMax $CAP MB, rows so far $(rows xarray))"
systemctl --user reset-failed b1x 2>/dev/null
systemd-run --user --wait --collect --unit=b1x -p MemoryMax=${CAP}M -p MemorySwapMax=0 -p OOMScoreAdjust=500 \
  -p Nice=10 -p LimitNOFILE=65536 -p StandardOutput=append:$HOME/proviso-logs/b1x.log \
  -p StandardError=append:$HOME/proviso-logs/b1x.log -p WorkingDirectory=$DEV \
  /usr/bin/taskset -c 9 /usr/bin/env B1_WORKERS_xarray=1 PW_xarray=4 B1_BIND_xarray=1 B1_VER=2.5.1 /bin/bash $B/b1run_v25.sh 50 xarray > /tmp/beside3.out 2>&1 &
XP=$!
until ! kill -0 $XP 2>/dev/null || [ -f $W/overnight/sqla.done ]; do sleep 30; done
if kill -0 $XP 2>/dev/null; then
  touch $W/xarray/b1-stop-xarray
  log "sqlalchemy finished: xarray stops at its worker's next pair boundary; after_sqla3.sh runs the rest"
  wait $XP
fi
res=$(grep -o 'Finished with result: [a-z-]*' /tmp/beside3.out | awk '{print $4}')
log "xarray beside sqlalchemy ended: unit ${res:-?}, rows $(rows xarray)"
[ "$res" = "oom-kill" ] && say "B1 XARRAY: beside sqlalchemy it needed more than $CAP MB (oom-kill); the rest runs after sqlalchemy"
touch $W/overnight/beside.end
wait $GUARD
rm -f $W/overnight/b1-pause-xarray
log "done"
