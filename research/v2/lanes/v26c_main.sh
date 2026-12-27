#!/bin/bash
# v26c_main.sh (user, 2026-12-16, option C): Track C's main-slice items. B1b sympy keeps its three workers and is never
# touched (no restart, no pause, no freeze). The items start when B1b's worker 2 has finished its last group (its
# process exits), in the memory that frees, one at a time:
#   1. v26_eval.py select b1 sympy        2. v26_eval.py select b1 sqlalchemy
#   3. v26_f6mem.py measure (F6 before and after, sqlalchemy's interpreter)
#   4. v26_eval.py select b3 sympy__sympy
#   5. after the side queue is done (v26queue2's "side done" line): v26_eval.py select b1b sympy__sympy, again every
#      30 min while B1b sympy runs (each run takes the instances whose v2.5.1 rows exist), and once after it ends
#   5b. (user, 2026-12-17) the items in $W/overnight/v26c_extra.list, one per line "UNIT ARGS...", each run once
#      with V26_MEMPEAK=1 (v26_eval.py records each configuration's peak memory of the selection step): Track C's
#      side items killed at the side slice's 2 GB, moved here after the other main-slice items. The list holds
#      v26c-b1-dask (user decision 1); another line is added only on the user's go.
#   6. v26_explain.py pick and run (all development projects), then v26_write.py (the final table; it refuses until
#      every counted row is measured)
# The sqlalchemy ablation is not here: it goes last, after this (user).
# Second version (2026-12-17): it takes over from the first one, which ran items 1-4 and 5-6 without 5b. On start it
# adopts a Track C unit that is already running (guards it, waits for it, logs its exit from the journal), and skips
# items 1-4 whose exit is already logged since the queue's start; nothing is rerun.
# Memory guard (user: "a Track C item pauses first if memory gets tight, never B1b"):
#   - an item starts only with MemAvailable >= 7,500 MB (its cap is 6G);
#   - while it runs, every 5 s: MemAvailable < 2,500 MB -> the item's unit is frozen (cgroup freezer; logged as a
#     GUARD EVENT); thawed when MemAvailable >= 4,500 MB;
#   - each item's unit has OOMScoreAdjust=1000, so if the kernel must kill, it takes the Track C item first.
# Units: MemoryMax=6G, no swap, CPUQuota=100%, Nice=19, CPUWeight=1, idle IO (B1b's timed tests come first).
# A killed or failed item is reported (nightwatch.alerts) and the next item goes on; nothing is retried by itself.
L=$HOME/proviso-logs/v26eval.log; ON=$HOME/proviso-logs/overnight.log; A=$HOME/proviso-logs/nightwatch.alerts
W=$HOME/proviso-work/v2; WT=$HOME/devmap-v26; PY=$HOME/proviso-work/venv-v26/bin/python; NB=$W/nrbench-venvs
EXTRA=$W/overnight/v26c_extra.list
START_MB=7500; FREEZE_MB=2500; THAW_MB=4500
say() { echo "$(date -u +%FT%TZ) V26C: $*" | tee -a $L >> $ON; }
alert() { say "$*"; echo "$(date -u +%FT%TZ) V26C: $*" >> $A; }
mem() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }
b1b_on() { systemctl --user is-active -q b1b-v251; }
# an item's exit already logged since the queue's first start (the first version's start line)
logged() { awk -v u="V26C: $1 exit" '/V26C: start \(option C\)/{f=1} f && index($0, u){n=1} END{exit !n}' $L; }

guard() {   # guard UNIT: freeze/thaw the running unit under the memory guard until it is no longer active
  local u=$1 frozen=0 m
  [ "$(systemctl --user show -p FreezerState --value $u 2>/dev/null)" = frozen ] && frozen=1
  while systemctl --user is-active -q $u; do
    m=$(mem)
    if [ $frozen = 0 ] && [ "$m" -lt $FREEZE_MB ]; then
      systemctl --user freeze $u 2>/dev/null && frozen=1 && \
        echo "$(date -u +%FT%TZ) GUARD EVENT v26c: MemAvailable $m MB < $FREEZE_MB MB: Track C item $u paused (frozen); B1b untouched" | tee -a $L >> $ON
    elif [ $frozen = 1 ] && [ "$m" -ge $THAW_MB ]; then
      systemctl --user thaw $u 2>/dev/null && frozen=0 && say "MemAvailable $m MB: $u resumed (thawed)"
    fi
    sleep 5
  done
}

report() {   # report UNIT RC SINCE: the exit line and the alerts, as the first version wrote them
  local u=$1 rc=$2 t0=$3
  local k=$(journalctl --user -u $u --since "$t0" --no-pager 2>/dev/null | grep -cE 'oom-kill|code=killed')
  say "$u exit $rc kill $k"
  [ "$k" != 0 ] && alert "Track C item $u was killed (exit $rc): not retried; the next item goes on"
  [ "$k" = 0 ] && [ $rc != 0 ] && alert "Track C item $u ended with exit $rc: see v26eval.log; the next item goes on"
  [ $u = v26c-f6mem ] && [ $rc = 3 ] && \
    alert "F6 before/after STOPPED: a selection differs from the stored v2.5.1 one (results/valuerts_memory/sqlalchemy-f6.json)"
  return $rc
}

adopt() {   # a Track C unit the first version started: guard it, wait, and log its exit from the journal
  local u
  for u in $(systemctl --user list-units 'v26c-*' --state=active,activating --no-legend --plain | awk '{print $1}' | sed 's/\.service$//'); do
    local t0=$(date -u -d "$(systemctl --user show -p ActiveEnterTimestamp --value $u)" '+%F %T' 2>/dev/null)
    [ -z "$t0" ] && t0=$(date -u -d '-12 hours' '+%F %T')
    say "takes over the running item $u (started $t0 UTC by the first version)"
    guard $u
    local j=$(journalctl --user -u $u --since "$t0" --no-pager 2>/dev/null) rc=0
    if echo "$j" | grep -q 'code=killed'; then rc=137
    elif echo "$j" | grep -q 'Failed with result'; then
      rc=$(echo "$j" | grep -o 'code=exited, status=[0-9]*' | tail -n 1 | grep -o '[0-9]*$'); rc=${rc:-1}
    fi
    report $u $rc "$t0"
  done
}

item() {   # item UNIT PYTHON ARGS...: one unit under the memory guard; returns its exit code. IENV: extra -E options
  local u=$1 py=$2; shift 2
  local m=$(mem) w=0
  while [ "$m" -lt $START_MB ]; do
    [ $w = 0 ] && say "$u waits: MemAvailable $m MB < $START_MB MB" && w=1
    sleep 60; m=$(mem)
  done
  systemctl --user reset-failed $u 2>/dev/null
  local t0=$(date -u '+%F %T')
  say "$u starts (MemAvailable $m MB): $* ${IENV}"
  systemd-run --user --wait --collect --quiet --unit=$u -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% \
    -p Nice=19 -p CPUWeight=1 -p IOSchedulingClass=idle -p OOMScoreAdjust=1000 -p LimitNOFILE=65536 \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$WT/research/v2 \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin ${IENV} $py "$@" &
  local sp=$!
  sleep 3
  guard $u
  wait $sp; local rc=$?
  report $u $rc "$t0"
}

once() {   # once UNIT PYTHON ARGS...: items 1-4, skipped when the first version already logged their exit
  if logged $1; then say "$1 already ran (exit logged): skipped"; return 0; fi
  item "$@"
}

say "second version starts (adds the extra list before explain; pid $$)"
adopt
if ! grep -q 'V26C: B1b worker 2 has finished' $L; then
  say "start (option C): waiting for B1b sympy worker 2 to finish its last group"
  while pgrep -f 'b1b.py --worker 2 3 437' >/dev/null; do sleep 60; done
  say "B1b worker 2 has finished (B1b active: $(b1b_on && echo yes || echo no)); MemAvailable $(mem) MB"
fi
once v26c-b1-sympy $PY v26_eval.py select b1 sympy
once v26c-b1-sqlalchemy $PY v26_eval.py select b1 sqlalchemy
once v26c-f6mem $NB/sqlalchemy/bin/python v26_f6mem.py measure
once v26c-b3-sympy $PY v26_eval.py select b3 sympy__sympy
say "items 1-4 done; B1b sympy's Track C waits for the side queue to finish"
until grep -q 'v26queue2 side done' $L; do sleep 300; done
item v26c-b1b-sympy $PY v26_eval.py select b1b sympy__sympy
while b1b_on; do sleep 1800; item v26c-b1b-sympy $PY v26_eval.py select b1b sympy__sympy; done
item v26c-b1b-sympy $PY v26_eval.py select b1b sympy__sympy
if [ -f $EXTRA ]; then
  while read -r u args <&3; do
    [ -z "$u" ] || [ "${u:0:1}" = "#" ] && continue
    if logged $u; then say "$u already ran (exit logged): skipped"; continue; fi
    IENV="-E V26_MEMPEAK=1" item $u $PY $args
  done 3< <(grep -v '^\s*$' $EXTRA)
fi
item v26c-explain-pick $PY v26_explain.py pick
item v26c-explain-run $PY v26_explain.py run
item v26c-write $PY v26_write.py
if [ $? = 0 ]; then alert "final gate table written (results/V26_GATE.md): ready to commit and send"
else alert "final gate table not written (v26_write.py refused or failed): see v26eval.log"; fi
say "end"
