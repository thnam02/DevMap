#!/bin/bash
# b3_swap.sh (user, 2026-12-09): each running B3 worker (0: tmux b3, unit b3; 1: tmux b3-w1, unit b3-w1) whose lane
# script started before the current b3_run.sh was installed (overnight/b3_run.installed) is started again at its next
# instance boundary, so it runs the current b3_run.sh (an exit 0 counts as the end of a phase only with b3.py's
# rundone file) and b3.py (worker 1 also gets 1f80bf2's claim re-check). Boundary: no in-progress file for the worker
# at three checks 30 s apart and its b3.py sleeping (a lock wait, the claim poll or a guard pause): no case, no set-up
# in flight. Order: the lane script's tmux session first (so the unit's stop is not read by it), then the unit, then
# b3_run.sh N in the same tmux session. Ends when no worker is left to switch (switched, or its unit not running).
set -u
OV=$HOME/proviso-work/v2/overnight; R=$HOME/proviso-dev/research/v2/results/b3
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $HOME/proviso-logs/resume.log >> $HOME/proviso-logs/overnight.log; }
INST=$(date -ud "$(cat $OV/b3_run.installed)" +%s)
declare -A TM=([0]=b3 [1]=b3-w1) UN=([0]=b3 [1]=b3-w1) IP=([0]=inprogress.json [1]=inprogress.w1.json) SEEN=([0]=0 [1]=0)
LEFT=()
for w in 0 1; do
  c=$(tmux list-sessions -F '#{session_name} #{session_created}' 2>/dev/null | awk -v n="${TM[$w]}" '$1 == n {print $2}')
  c=${c:-0}
  if [ "$c" != 0 ] && [ "$c" -lt "$INST" ] && systemctl --user is-active -q ${UN[$w]}; then LEFT+=($w); fi
done
say "B3 SWAP waits: worker(s) ${LEFT[*]:-none} switch to the current b3_run.sh and b3.py at their next instance boundary (never mid-case or mid-set-up)"
while [ ${#LEFT[@]} -gt 0 ]; do
  next=()
  for w in "${LEFT[@]}"; do
    pid=$(systemctl --user show ${UN[$w]} -p MainPID --value)
    if [ "$pid" = 0 ] || ! systemctl --user is-active -q ${UN[$w]}; then say "B3 SWAP: worker $w's unit is not running; not switched"; continue; fi
    wc=$(cat /proc/$pid/wchan 2>/dev/null)
    if [ ! -f $R/${IP[$w]} ] && [[ "$wc" =~ ^(locks_lock_inode_wait|hrtimer_nanosleep|do_nanosleep)$ ]]; then
      SEEN[$w]=$(( ${SEEN[$w]} + 1 ))
    else SEEN[$w]=0; fi
    if [ ${SEEN[$w]} -ge 3 ]; then
      say "B3 SWAP: worker $w (pid $pid, $wc, nothing in flight) at an instance boundary: lane script ended (tmux ${TM[$w]}), unit ${UN[$w]} stopped, b3_run.sh $w started again"
      tmux kill-session -t "=${TM[$w]}"; sleep 2
      systemctl --user stop ${UN[$w]}; sleep 3
      systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s ${TM[$w]} "bash $HOME/proviso-logs/bin/b3_run.sh $w >> $HOME/proviso-logs/b3_lane.log 2>&1"
      sleep 2
      tmux has-session -t "=${TM[$w]}" && say "B3 SWAP: worker $w started again (tmux ${TM[$w]})" || say "B3 SWAP: worker $w FAILED to start again"
    else next+=($w); fi
  done
  LEFT=("${next[@]}")
  [ ${#LEFT[@]} -gt 0 ] && sleep 30
done
say "B3 SWAP: done"
