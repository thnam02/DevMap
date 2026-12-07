#!/bin/bash
# b1_lanepause_test.sh (user, 2026-12-07; hold added the same day; re-armed after the WSL restart): a one-pair test of
# sqlalchemy with B3 and the held-out lane stopped. First run: the pauses were requested at 12:59Z; pair b4e04dc28f8e
# ran with them only partly paused; WSL was stopped by the user at about 13:52Z, cutting b4e04dc28f8e (plain run about
# 1,609 s), xarray's and the held-out lane's pairs. Re-armed after the boot at 15:40Z ("continue", user): the hold
# (overnight/b1-pause-sqlalchemy) and overnight/b3.pause stayed on disk; the held-out lane restarted its cut pair
# (heldout_lane.sh clears b1-stop-boto3 at a run's start), so its stop file was set again at 15:41:58Z and it stops at
# that pair's end. The test pair is sqlalchemy's next pair (the rerun of b4e04dc28f8e, its cut folder moved aside by
# resume_all.sh). It is held until both lanes have stopped, at most 75 minutes from the re-arm; a lane not stopped by
# then is noted and the pair starts anyway. xarray keeps running. Both lanes resume as soon as the test pair's plain
# run at P has ended, whatever the result (b3.pause removed; the held-out lane restarted with resume_all's tsess
# command, or its stop file removed if it never stopped); sampling goes on until the test pair's row. Nothing is killed.
# Every 30 s (~/proviso-logs/b1test_pressure.log): PSI of unit b1 and the machine, runnable and blocked tasks
# (/proc/stat procs_running, procs_blocked), load average. Lines: overnight.log "B1 TEST".
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; O=$HOME/proviso-logs/overnight.log
ROWS=$HOME/proviso-dev/research/v2/results/b1/sqlalchemy/rows.w0.jsonl
PLOG=$HOME/proviso-logs/b1test_pressure.log; ST=$OV/b1test.state
HSTOP=$W/boto3/b1-stop-boto3; HOLD=$OV/b1-pause-sqlalchemy; MAXHOLD=4500
CG=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice
say() { echo "$(date -u +%FT%TZ) B1 TEST: $*" >> $O; echo "$(date -u +%FT%TZ) $*" >> $ST; }
rows() { grep -c . $ROWS 2>/dev/null || echo 0; }
pairdirs() { ls -d $W/sqlalchemy/b1/*/ 2>/dev/null | xargs -n1 basename | grep -E '^[0-9a-f]{12}$' | sort; }
psi() {
  [ -f "$1" ] || { printf " %s=-" "$2"; return; }
  awk -v n="$2" '{for(i=2;i<=NF;i++){split($i,a,"="); v[$1 a[1]]=a[2]}} END{printf " %s=%s,%s,%s,%s,%s,%s", n, v["someavg60"],v["someavg300"],v["sometotal"],v["fullavg60"],v["fullavg300"],v["fulltotal"]}' "$1"
}
sample() {
  local l="$(date -u +%FT%TZ) $(date +%s) $1"
  for k in cpu io memory; do l="$l$(psi $CG/b1.service/$k.pressure b1_$k)"; done
  for k in cpu io memory; do l="$l$(psi /proc/pressure/$k sys_$k)"; done
  l="$l run=$(awk '$1=="procs_running"{print $2}' /proc/stat) blocked=$(awk '$1=="procs_blocked"{print $2}' /proc/stat)"
  echo "$l load=$(cut -d' ' -f1-3 /proc/loadavg | tr ' ' ,)" >> $PLOG
}
b3pid() { pgrep -f "^[^ ]*python[^ ]* -u research/v2/b3.py run 0" | head -1; }
b3_idle() {   # B3 not started, or waiting between cases: under 0.2 s of CPU in its unit over 20 s, and no child process
  local p u1 u2 f=$CG/b3.service/cpu.stat; p=$(b3pid)
  [ -f $f ] || { sleep 20; [ -z "$(b3pid)" ]; return; }
  u1=$(awk '$1=="usage_usec"{print $2}' $f); sleep 20
  u2=$(awk '$1=="usage_usec"{print $2}' $f 2>/dev/null || echo $u1)
  { [ -z "$p" ] || [ -z "$(pgrep -P $p)" ]; } && [ $(( ${u2:-0} - ${u1:-0} )) -lt 200000 ]
}
b3t=""; hot=""
check() {
  if [ -z "$b3t" ] && [ -f $OV/b3.pause ] && b3_idle; then b3t=$(date -u +%FT%TZ); say "B3 paused between cases or not started ($1)"; fi
  if [ -z "$hot" ] && [ -f $OV/heldout.paused ]; then hot=$(date -u +%FT%TZ); say "the held-out lane stopped at its pair boundary ($1)"; fi
}

touch $HOLD
before=$(pairdirs | tr '\n' ' ')
TR=$(date +%s)
say "re-armed after the WSL restart (user: continue): b4e04dc28f8e was cut by the shutdown (no row); held-out restarted its cut pair and stops at its end (stop file set again 15:41:58Z); B3 has b3.pause; sqlalchemy's next pair is the test pair, held ($HOLD) until both have stopped, at most 75 min from now; both resume when its plain run at P ends; xarray keeps running"
while { [ -z "$b3t" ] || [ -z "$hot" ]; } && [ $(( $(date +%s) - TR )) -lt $MAXHOLD ]; do sample hold; check "hold"; sleep 10; done
rm -f $HOLD
w=$(( $(date +%s) - TR ))
say "hold released after $w s: B3 $( [ -n "$b3t" ] && echo "paused since $b3t" || echo "NOT at a case boundary (75 min reached)"); held-out $( [ -n "$hot" ] && echo "stopped since $hot" || echo "NOT stopped (75 min reached): the pair starts anyway")"
while true; do
  T=$(comm -13 <(echo "$before" | tr ' ' '\n' | grep . | sort) <(pairdirs) | head -1)
  [ -n "$T" ] && break; sample hold; sleep 5
done
echo "$T $(date -u +%FT%TZ)" > $OV/b1test.pair
say "test pair $T started: test: other lanes paused (B3 ${b3t:-not paused}; held-out ${hot:-not stopped}); xarray running; both resume when its plain run at P ends (user)"
n1=$(rows)
TD=$W/sqlalchemy/b1/$T
while [ ! -f $TD/base_outcomes.json ] && [ "$(rows)" -le "$n1" ]; do sample test-plain; check "during test pair $T"; sleep 30; done
sample test-plain
pr=$(( $(stat -c %Y $TD/base_outcomes.json 2>/dev/null || date +%s) - $(stat -c %W $TD) ))
say "test pair $T's plain run at P ended (~$pr s from its pair folder; base_s comes with the row): resuming B3 and the held-out lane"
rm -f $OV/b3.pause
say "B3 resumed (overnight/b3.pause removed)"
if [ -f $OV/heldout.paused ] || ! tmux has-session -t =heldout 2>/dev/null; then
  for i in $(seq 1 30); do tmux has-session -t =heldout 2>/dev/null || break; sleep 10; done
  rm -f $HSTOP
  systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s heldout "bash ~/proviso-logs/bin/heldout_lane.sh beside"
  sleep 2; tmux has-session -t =heldout 2>/dev/null && say "held-out lane restarted (resume_all's tsess command)" || say "held-out lane FAILED to restart; needs a look"
else
  rm -f $HSTOP
  say "held-out never reached its pair boundary: its stop file removed, it goes on"
  sleep 120
  if [ -f $OV/heldout.paused ] && ! tmux has-session -t =heldout 2>/dev/null; then
    systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s heldout "bash ~/proviso-logs/bin/heldout_lane.sh beside"
    sleep 2; say "held-out had stopped as the stop file was removed: lane restarted"
  fi
fi
say "lanes resumed after test pair $T's plain run (B3 paused since ${b3t:-never}; held-out stopped since ${hot:-never}; hold $w s); sampling until its row"
while [ "$(rows)" -le "$n1" ]; do sample test-rest; sleep 30; done
sample after
say "done: test pair $T's row written"
