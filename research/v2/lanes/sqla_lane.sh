#!/bin/bash
# sqla_lane.sh OLD_PID (user, 2026-12-03): B1 sqlalchemy's lane with the restart rule. The worker (one process for all
# pairs) keeps memory between pairs. When a pair ends with the worker's resident memory above 9 GB, the worker stops at
# that pair boundary and the lane is relaunched, so the next pair runs in a fresh process, still on CPUs 0-5. No pair in
# progress is interrupted.
#   How: b1.py checks its stop file (<work>/sqlalchemy/b1-stop-sqlalchemy, the one xarray's lane uses) right after it
#   writes a row, before the next pair starts, so the decision must be in place before the row is written. In the pair's
#   last phase (plain run F, then scoring: the worker itself is idle, waiting on the test run), the worker's RSS is read
#   every 2 s; the stop file is present while the latest reading is above 9 GB and removed if it drops below. The last
#   reading before the row is the "before" figure; the fresh worker's RSS when its first pair starts is the "after".
#   The lane is relaunched as before (capped.sh b1, 1 worker, 4 recording processes, v2.5.1), under taskset 0-5.
#   sqla_mem.sh (OLD_PID) waits on the unit and touches overnight/sqla.done when it ends, a restart included. It cannot
#   be frozen (tmux resumes a stopped pane process) nor killed (its pane's hang-up would reach the unit's systemd-run
#   client). So overnight/sqla.done is made a directory: its touch then creates nothing, and every waiter tests it
#   with [ -f ] (after_sqla2, beside2, lane2, sidebind), so none moves. At the real end this script replaces the
#   directory by the file.
set -u
W=$HOME/proviso-work/v2; B=$HOME/proviso-logs/bin; RES=$HOME/proviso-dev/research/v2/results
L=$HOME/proviso-logs/resume.log; O=$HOME/proviso-logs/overnight.log; BL=$HOME/proviso-logs/b1.log
RL=$HOME/proviso-logs/sqla_restarts.log; RSSLOG=$HOME/proviso-logs/sqla_rss.log
APP=/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice
STOP=$W/sqlalchemy/b1-stop-sqlalchemy; MARK=$W/overnight/sqla.launch
LIM=9216; OLD=${1:-}
log() { echo "$(date -u +%FT%TZ) sqla_lane: $*" >> $L; }
say() { echo "$(date -u +%FT%TZ) $*" >> $O; }
rows() { cat $RES/b1/sqlalchemy/rows.w*.jsonl 2>/dev/null | grep -c .; }
okrows() { python3 -c "import json,glob;print(sum(json.loads(l).get('status')=='ok' for f in glob.glob('$RES/b1/sqlalchemy/rows.w*.jsonl') for l in open(f) if l.strip()))"; }
wpid() { local p; for p in $(cat $APP/b1.service/cgroup.procs 2>/dev/null); do
           tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -q 'research/v2/b1.py sqlalchemy ' && { echo $p; return; }; done; }
rss() { awk '/VmRSS/{print int($2/1024)}' /proc/$1/status 2>/dev/null || echo 0; }
umb() { local f=$APP/b1.service/memory.current; [ -f $f ] && echo $(( $(cat $f) / 1048576 )) || echo 0; }
uanon() { local f=$APP/b1.service/memory.stat; [ -f $f ] && awk '/^(anon|shmem) /{s+=$2} END{print int(s/1048576)}' $f || echo 0; }
curpair() { local d; d=$(ls -td $W/sqlalchemy/b1/*/ 2>/dev/null | head -1); basename "${d%/}"; }
[ -f $W/overnight/sqla.done ] && { log "sqlalchemy already finished: nothing to do"; exit 0; }
kill -CONT $OLD 2>/dev/null
mkdir -p $W/overnight/sqla.done && log "overnight/sqla.done made a directory: sqla_mem.sh ($OLD) cannot signal the end at a restart; this script writes the file at the real end"
until systemctl --user is-active -q b1; do sleep 5; done
log "watching B1 sqlalchemy: restart rule at pair boundaries (worker RSS > $LIM MB)"
nrs=0; launched=0; rows_at_launch=$(rows)
while true; do
  armed=0; n0=$(rows); donepair=""; lr=0; lu=0; la=0; lpair=""; w=""; t=0
  while systemctl --user is-active -q b1; do
    w=$(wpid)
    if [ -z "$w" ]; then sleep 2; continue; fi   # b1run_v25.sh's report and commit steps after b1.py ended
    r=$(rss $w); d=$(curpair); now=$(date +%s)
    n=$(rows)
    if [ "$n" -gt "$n0" ]; then   # a row was written and the worker went on to its next pair
      [ $armed = 0 ] && log "row $n ($lpair) written: worker $w goes on (last reading $lr MB, not above $LIM MB)"
      [ $armed = 1 ] && log "row $n ($lpair) written with the stop file set (last reading $lr MB)"
      n0=$n; donepair=$lpair
    fi
    if [ -f $W/sqlalchemy/b1/$d/F_selections.json ] && [ "$d" != "$donepair" ]; then
      lr=$r; lu=$(umb); la=$(uanon); lpair=$d
      echo "$(date -u +%FT%TZ) $w $r $lu $d F" >> $RSSLOG
      if [ $r -gt $LIM ] && [ $armed = 0 ]; then
        touch $STOP; armed=1; log "pair $d in its last phase: worker $w RSS $r MB > $LIM MB: stop file set (stops after this pair's row)"
      elif [ $r -le $LIM ] && [ $armed = 1 ]; then
        rm -f $STOP; armed=0; log "pair $d: worker RSS back to $r MB: stop file removed"
      fi
      sleep 2
    else
      [ $(( now - t )) -ge 10 ] && { echo "$(date -u +%FT%TZ) $w $r $(umb) $d" >> $RSSLOG; t=$now; }
      sleep 2
    fi
  done
  nok=$(okrows)
  if [ $armed = 1 ] && [ -f $STOP ] && [ "$nok" -lt 50 ]; then
    nrs=$(( nrs + 1 ))
    grep -q "stopped: the project's first pairs" <(tail -100 $BL) || log "WARNING: no stop line in b1.log's tail"
    touch $MARK; launched=$(date +%s); rows_at_launch=$(rows)
    rm -f $STOP
    systemctl --user reset-failed b1 2>/dev/null
    tmux new-session -d -s sqlalane$nrs "bash $B/capped.sh b1 $BL /usr/bin/taskset -c 0-5 /usr/bin/env B1_WORKERS_sqlalchemy=1 PW_sqlalchemy=4 B1_VER=2.5.1 /bin/bash $B/b1run_v25.sh 50 sqlalchemy"
    log "restart $nrs: worker stopped after row $(rows) ($lpair; last reading $lr MB, unit b1 $lu MB, $la MB without page cache); lane relaunched (tmux sqlalane$nrs)"
    np=""; r2=0; u2=0; w2=""
    for k in $(seq 1 600); do   # up to 20 min for the fresh worker to start its first pair
      sleep 2
      w2=$(wpid); [ -z "$w2" ] && continue
      np=$(find $W/sqlalchemy/b1 -mindepth 1 -maxdepth 1 -type d -newer $MARK -printf '%f\n' | head -1)
      [ -n "$np" ] && { r2=$(rss $w2); u2=$(umb); break; }
    done
    a2=$(uanon); cpus=$( [ -n "$w2" ] && taskset -cp $w2 2>/dev/null | awk '{print $NF}')
    echo -e "$(date -u +%FT%TZ)\trestart $nrs\tafter_row $rows_at_launch\tstopped_after $lpair\tbefore_rss_mb $lr\tbefore_unit_mb $lu\tbefore_unit_anon_mb $la\tnext_pair $np\tafter_rss_mb $r2\tafter_unit_mb $u2\tafter_unit_anon_mb $a2\tcpus $cpus" >> $RL
    say "B1 SQLALCHEMY RESTART $nrs: after row $rows_at_launch ($lpair) the worker's RSS was $lr MB (> 9 GB; unit b1 $lu MB, $la MB without page cache): stopped at that pair boundary (stop file), lane relaunched; fresh worker on CPUs ${cpus:-?} starts pair ${np:-?} at RSS $r2 MB (unit b1 $u2 MB)"
    [ -z "$np" ] && { say "B1 SQLALCHEMY RESTART $nrs: the fresh worker did not start a pair within 20 min: look at b1.log"; log "restart $nrs: no new pair within 20 min"; }
    tmux has-session -t =stallwatch 2>/dev/null || tmux new-session -d -s stallwatch "bash $B/stallwatch.sh sqlalchemy"
    if [ -n "$OLD" ] && [ -f $L ] && awk -v t="$(date -u -d @$launched +%FT%TZ)" '$1>=t' $O | grep -q 'B1 SQLALCHEMY: finished with 1 worker'; then
      say "B1 SQLALCHEMY: the 'finished with 1 worker' line above is from sqla_mem.sh, which saw the unit end for restart $nrs; sqlalchemy is not finished (sqla.done is written by sqla_lane.sh at the real end)"
      OLD=""
    fi
    continue
  fi
  rm -f $STOP
  ex=$(grep '== B1 sqlalchemy exit' $BL | tail -1)
  if [ $nrs -gt 0 ] && [ "$(rows)" -le "$rows_at_launch" ] && [ "$nok" -lt 50 ]; then
    say "B1 SQLALCHEMY: the lane relaunched after restart $nrs ended with no new row ($ex): sqla.done NOT written; needs a look"
    log "relaunched lane ended with no new row ($ex): stopping here, sqla.done not written"
    exit 1
  fi
  log "b1run_v25 sqlalchemy (1 worker) ended: $ex; $nok ok rows; $nrs restarts"
  say "B1 SQLALCHEMY: finished with 1 worker ($ex; $nok ok rows; $nrs restarts at pair boundaries)"
  [ -d $W/overnight/sqla.done ] && rmdir $W/overnight/sqla.done
  touch $W/overnight/sqla.done
  exit 0
done
