#!/bin/bash
# trackf_rerec.sh (user, 2026-12-20): Track F's three failed recordings (pvlib v2.5.1 and testmon, xarray testmon) and
# datasette's ValueRTS recording (1,431 s against a 119 s suite, for its per-file times) timed again in one quiet block
# after the paper checks. Every other lane holds at its next boundary, never mid-case: main.window (B3 testmon reruns,
# NameRTS isolation), the side loops paused between their units as after_tag.sh did, the trace starts no unit while a
# trackf-* unit is active. trackf.py rerecord waits for 5 quiet minutes and marks the block discarded if another unit
# ran; a discarded or failed block is tried again, 3 tries. Rows go to recordings.jsonl (rerecord, both kept).
W=$HOME/proviso-work/v2; V=$HOME/proviso-dev/research/v2; OV=$W/overnight
B=$HOME/proviso-logs; LOG=$B/trackf.log; O=$B/overnight.log
PY=$HOME/proviso-work/venv-v26/bin/python
NW="bash $V/lanes/nw_note.sh"
PAUSED=$OV/rerec.paused
# (2026-12-20, second use) specs and reason may be given: trackf_rerec.sh [--reason TEXT] SPEC ...
REASON=""; if [ "${1:-}" = --reason ]; then REASON=$2; shift 2; fi
SPECS="${*:-b1/pvlib:v2.5.1,testmon b1/xarray:testmon b1/datasette:v2.5.1}"
say() { echo "$(date -u +%FT%TZ) trackf_rerec: $*" | tee -a $LOG >> $O; }
nunits() { systemctl --user list-units --state=active --no-legend "$@" 2>/dev/null | grep -c . ; }
pause_loop() {
  local pid st i
  pid=$(pgrep -f "^bash $B/bin/$1\$" | head -1)
  [ -n "$pid" ] || { say "loop $1 not running: nothing to pause"; return 0; }
  for i in $(seq 1 240); do
    if [ "$(nunits "$2")" = 0 ]; then
      kill -STOP $pid; sleep 2
      st=$(awk '{print $3}' /proc/$pid/stat)
      if [ "$(nunits "$2")" = 0 ] && [ "$st" = T ]; then echo "$pid $1" >> $PAUSED; say "loop $1 (pid $pid) paused"; return 0; fi
      kill -CONT $pid
    fi
    sleep 30
  done
  say "could not pause $1 between its units"; return 1
}
continue_loops() {
  [ -s $PAUSED ] || return 0
  while read -r pid name; do kill -CONT $pid 2>/dev/null && say "loop $name (pid $pid) continued"; done < $PAUSED
  : > $PAUSED
}
made_window=0
if [ ! -e $OV/main.window ]; then
  echo "trackf_rerec.sh $(date -u +%FT%TZ): Track F recordings timed again (user, 2026-12-20)" > $OV/main.window; made_window=1
fi
: > $PAUSED
pause_loop miss_causes_run.sh 'mc-*'; pause_loop nrlog_sweep.sh 'nrlog-*'
exec 8>>$OV/main_rerun.lock
say "waiting for main_rerun.lock: $SPECS"
flock 8
rc=1
for try in 1 2 3; do
  u=trackf-rerec-$(date -u +%Y%m%dT%H%M%S)
  say "rerecord block (try $try): $u"
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 -p LimitNOFILE=65536 \
    -p WorkingDirectory=$V -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
    $PY $V/trackf.py rerecord ${REASON:+--reason "$REASON"} $SPECS >> $LOG 2>&1
  rc=$?
  disc=$(tail -1 $V/results/trackf/blocks.jsonl | $PY -c 'import json,sys; r=json.load(sys.stdin); print(r.get("discarded"), r.get("why"))')
  say "rerecord block exit $rc; discarded: $disc"
  [ $rc = 0 ] && [ "${disc%% *}" = False ] && break
done
flock -u 8
continue_loops
[ $made_window = 1 ] && rm -f $OV/main.window && say "main.window removed"
cd ~/proviso-dev
for f in recordings.jsonl blocks.jsonl; do
  git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "trackf/$f: Track F recordings timed again ($SPECS), as written" -- research/v2/results/trackf/$f
done
timeout 90 git push -q origin eval-pc 2>/dev/null; p=$?
$NW "Track F recordings timed again ($SPECS): exit $rc, discarded $disc; recordings.jsonl committed, push exit $p; loops continued, other lanes released"
touch $OV/trackf_rerec.done; date -u +%FT%TZ > $OV/trackf_rerec.last
