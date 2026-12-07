#!/bin/bash
# b1_lanepause_test.sh (user, 2026-12-07): a one-pair test. When B1 sqlalchemy's current pair (ad395ad4998d) has written
# its row, B3 pauses between cases (overnight/b3.pause) and the held-out lane stops at its pair boundary
# (<work>/boto3/b1-stop-boto3: the worker writes its row and the lane exits with heldout.paused), each at its own boundary.
# sqlalchemy's next pair starts without waiting for them (a lane not yet at its boundary is noted). Both stay paused for
# exactly that next pair ("test: other lanes paused"); when its row is written both are resumed, whatever the result:
# b3.pause removed; the held-out lane restarted with resume_all.sh's tsess command (or, if it never reached its boundary,
# its stop file removed). xarray is not paused. Nothing is killed. Lines: overnight.log "B1 TEST"; pressure (PSI totals
# and avg60/avg300 of unit b1 and the machine) every 30 s in ~/proviso-logs/b1test_pressure.log.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; O=$HOME/proviso-logs/overnight.log
ROWS=$HOME/proviso-dev/research/v2/results/b1/sqlalchemy/rows.w0.jsonl
PLOG=$HOME/proviso-logs/b1test_pressure.log; ST=$OV/b1test.state
HSTOP=$W/boto3/b1-stop-boto3
CG=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice
PREV=ad395ad4998d
say() { echo "$(date -u +%FT%TZ) B1 TEST: $*" >> $O; echo "$(date -u +%FT%TZ) $*" >> $ST; }
rows() { grep -c . $ROWS 2>/dev/null || echo 0; }
newest() { local d; d=$(ls -td $W/sqlalchemy/b1/*/ 2>/dev/null | head -1); basename "${d%/}"; }
psi() {   # one line: file:some_avg60,some_avg300,some_total,full_avg60,full_avg300,full_total
  awk -v n="$2" '{for(i=2;i<=NF;i++){split($i,a,"="); v[$1 a[1]]=a[2]}} END{printf " %s=%s,%s,%s,%s,%s,%s", n, v["someavg60"],v["someavg300"],v["sometotal"],v["fullavg60"],v["fullavg300"],v["fulltotal"]}' "$1"
}
sample() {
  local l="$(date -u +%FT%TZ) $(date +%s) $1"
  for k in cpu io memory; do l="$l$(psi $CG/b1.service/$k.pressure b1_$k)"; done
  for k in cpu io memory; do l="$l$(psi /proc/pressure/$k sys_$k)"; done
  echo "$l load=$(cut -d' ' -f1-3 /proc/loadavg | tr ' ' ,)" >> $PLOG
}
b3pid() { pgrep -f "research/v2/b3.py run 0" | head -1; }
b3_idle() {   # B3 waits between cases: no child process and under 0.2 s of CPU in its unit over 20 s
  local p u1 u2; p=$(b3pid); [ -n "$p" ] || return 2
  u1=$(awk '$1=="usage_usec"{print $2}' $CG/b3.service/cpu.stat); sleep 20
  u2=$(awk '$1=="usage_usec"{print $2}' $CG/b3.service/cpu.stat)
  [ -z "$(pgrep -P $p)" ] && [ $(( u2 - u1 )) -lt 200000 ]
}

say "armed: waits for sqlalchemy pair $PREV's row; then B3 pauses between cases and the held-out lane stops at its pair boundary, for exactly the next sqlalchemy pair (user, 2026-12-07)"
n0=$(rows)
until [ "$(rows)" -gt "$n0" ]; do sample before; sleep 30; done
id=$(tail -n 1 $ROWS | python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["id"][:12])')
touch $OV/b3.pause; mkdir -p $W/boto3; touch $HSTOP
say "pair $id's row written: B3 pause requested (overnight/b3.pause, between cases) and the held-out lane's stop requested (boto3/b1-stop-boto3, at its pair boundary)"

# the next sqlalchemy pair: the newest pair folder that is not $id
T=""; b3t=""; hot=""
while true; do
  d=$(newest)
  if [ -n "$d" ] && [ "$d" != "$id" ] && [ "$d" != "$PREV" ]; then T=$d; break; fi
  if [ -z "$b3t" ] && b3_idle; then b3t=$(date -u +%FT%TZ); say "B3 paused between cases"; fi
  if [ -z "$hot" ] && [ -f $OV/heldout.paused ]; then hot=$(date -u +%FT%TZ); say "the held-out lane stopped at its pair boundary"; fi
  sleep 5
done
TS=$(date -u +%FT%TZ)
echo "$T $TS" > $OV/b1test.pair
say "test pair $T started (~$TS): B3 $( [ -n "$b3t" ] && echo "already paused ($b3t)" || echo "not yet at a case boundary")); held-out $( [ -n "$hot" ] && echo "already stopped ($hot)" || echo "not yet at its pair boundary"); sqlalchemy was not held for them"
n1=$(rows)
while [ "$(rows)" -le "$n1" ]; do
  sample test
  if [ -z "$b3t" ] && b3_idle; then b3t=$(date -u +%FT%TZ); say "B3 paused between cases (during test pair $T)"; fi
  if [ -z "$hot" ] && [ -f $OV/heldout.paused ]; then hot=$(date -u +%FT%TZ); say "the held-out lane stopped at its pair boundary (during test pair $T)"; fi
  sleep 25
done
sample after
say "test pair $T's row written: resuming B3 and the held-out lane"
rm -f $OV/b3.pause
say "B3 resumed (overnight/b3.pause removed)"
if [ -f $OV/heldout.paused ] || ! tmux has-session -t =heldout 2>/dev/null; then
  for i in $(seq 1 30); do tmux has-session -t =heldout 2>/dev/null || break; sleep 10; done
  rm -f $HSTOP
  systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s heldout "bash ~/proviso-logs/bin/heldout_lane.sh beside"
  sleep 2; tmux has-session -t =heldout 2>/dev/null && say "held-out lane restarted (resume_all's tsess command)" || say "held-out lane FAILED to restart; needs a look"
else
  rm -f $HSTOP
  say "held-out never reached its pair boundary during the test: its stop file removed, it goes on"
  sleep 120
  if [ -f $OV/heldout.paused ] && ! tmux has-session -t =heldout 2>/dev/null; then
    systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s heldout "bash ~/proviso-logs/bin/heldout_lane.sh beside"
    sleep 2; say "held-out had stopped as the stop file was removed: lane restarted"
  fi
fi
say "done (test pair $T; B3 paused ${b3t:-never}; held-out stopped ${hot:-never})"
