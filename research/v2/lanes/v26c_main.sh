#!/bin/bash
# v26c_main.sh (user, 2026-12-16, option C): Track C's main-slice items. B1b sympy keeps its three workers and is never
# touched (no restart, no pause, no freeze). The items start when B1b's worker 2 has finished its last group (its
# process exits), in the memory that frees, one at a time:
#   1. v26_eval.py select b1 sympy        2. v26_eval.py select b1 sqlalchemy
#   3. v26_f6mem.py measure (F6 before and after, sqlalchemy's interpreter)
#   4. v26_eval.py select b3 sympy__sympy
#   5. after the side queue is done (v26queue2's "side done" line): v26_eval.py select b1b sympy__sympy, again every
#      30 min while B1b sympy runs (each run takes the instances whose v2.5.1 rows exist), and once after it ends
#   6. v26_explain.py pick and run (all development projects), then v26_write.py (the final table; it refuses until
#      every counted row is measured)
# The sqlalchemy ablation is not here: it goes last, after this (user).
# Memory guard (user: "a Track C item pauses first if memory gets tight, never B1b"):
#   - an item starts only with MemAvailable >= 7,500 MB (its cap is 6G);
#   - while it runs, every 5 s: MemAvailable < 2,500 MB -> the item's unit is frozen (cgroup freezer; logged as a
#     GUARD EVENT); thawed when MemAvailable >= 4,500 MB;
#   - each item's unit has OOMScoreAdjust=1000, so if the kernel must kill, it takes the Track C item first.
# Units: MemoryMax=6G, no swap, CPUQuota=100%, Nice=19, CPUWeight=1, idle IO (B1b's timed tests come first).
# A killed or failed item is reported (nightwatch.alerts) and the next item goes on; nothing is retried by itself.
L=$HOME/proviso-logs/v26eval.log; ON=$HOME/proviso-logs/overnight.log; A=$HOME/proviso-logs/nightwatch.alerts
W=$HOME/proviso-work/v2; WT=$HOME/devmap-v26; PY=$HOME/proviso-work/venv-v26/bin/python; NB=$W/nrbench-venvs
START_MB=7500; FREEZE_MB=2500; THAW_MB=4500
say() { echo "$(date -u +%FT%TZ) V26C: $*" | tee -a $L >> $ON; }
alert() { say "$*"; echo "$(date -u +%FT%TZ) V26C: $*" >> $A; }
mem() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }
b1b_on() { systemctl --user is-active -q b1b-v251; }

item() {   # item UNIT PYTHON ARGS...: one unit under the memory guard; returns its exit code
  local u=$1 py=$2; shift 2
  local m=$(mem) w=0
  while [ "$m" -lt $START_MB ]; do
    [ $w = 0 ] && say "$u waits: MemAvailable $m MB < $START_MB MB" && w=1
    sleep 60; m=$(mem)
  done
  systemctl --user reset-failed $u 2>/dev/null
  local t0=$(date -u '+%F %T')
  say "$u starts (MemAvailable $m MB): $*"
  systemd-run --user --wait --collect --quiet --unit=$u -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% \
    -p Nice=19 -p CPUWeight=1 -p IOSchedulingClass=idle -p OOMScoreAdjust=1000 -p LimitNOFILE=65536 \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$WT/research/v2 \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin $py "$@" &
  local sp=$! frozen=0
  sleep 3
  while kill -0 $sp 2>/dev/null; do
    m=$(mem)
    if [ $frozen = 0 ] && [ "$m" -lt $FREEZE_MB ]; then
      systemctl --user freeze $u 2>/dev/null && frozen=1 && \
        echo "$(date -u +%FT%TZ) GUARD EVENT v26c: MemAvailable $m MB < $FREEZE_MB MB: Track C item $u paused (frozen); B1b untouched" | tee -a $L >> $ON
    elif [ $frozen = 1 ] && [ "$m" -ge $THAW_MB ]; then
      systemctl --user thaw $u 2>/dev/null && frozen=0 && say "MemAvailable $m MB: $u resumed (thawed)"
    fi
    sleep 5
  done
  wait $sp; local rc=$?
  local k=$(journalctl --user -u $u --since "$t0" --no-pager 2>/dev/null | grep -cE 'oom-kill|code=killed')
  say "$u exit $rc kill $k"
  [ "$k" != 0 ] && alert "Track C item $u was killed (exit $rc): not retried; the next item goes on"
  [ "$k" = 0 ] && [ $rc != 0 ] && alert "Track C item $u ended with exit $rc: see v26eval.log; the next item goes on"
  return $rc
}

say "start (option C): waiting for B1b sympy worker 2 to finish its last group"
while pgrep -f 'b1b.py --worker 2 3 437' >/dev/null; do sleep 60; done
say "B1b worker 2 has finished (B1b active: $(b1b_on && echo yes || echo no)); MemAvailable $(mem) MB"
item v26c-b1-sympy $PY v26_eval.py select b1 sympy
item v26c-b1-sqlalchemy $PY v26_eval.py select b1 sqlalchemy
item v26c-f6mem $NB/sqlalchemy/bin/python v26_f6mem.py measure
[ $? = 3 ] && alert "F6 before/after STOPPED: a selection differs from the stored v2.5.1 one (results/valuerts_memory/sqlalchemy-f6.json)"
item v26c-b3-sympy $PY v26_eval.py select b3 sympy__sympy
say "items 1-4 done; B1b sympy's Track C waits for the side queue to finish"
until grep -q 'v26queue2 side done' $L; do sleep 300; done
item v26c-b1b-sympy $PY v26_eval.py select b1b sympy__sympy
while b1b_on; do sleep 1800; item v26c-b1b-sympy $PY v26_eval.py select b1b sympy__sympy; done
item v26c-b1b-sympy $PY v26_eval.py select b1b sympy__sympy
item v26c-explain-pick $PY v26_explain.py pick
item v26c-explain-run $PY v26_explain.py run
item v26c-write $PY v26_write.py
if [ $? = 0 ]; then alert "final gate table written (results/V26_GATE.md): ready to commit and send"
else alert "final gate table not written (v26_write.py refused or failed): see v26eval.log"; fi
say "end"
