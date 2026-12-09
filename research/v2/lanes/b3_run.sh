#!/bin/bash
# b3_run.sh [WORKER] (user, 2026-12-06): the B3 lane, worker WORKER (0 default; 1 = the second worker, started after B1
# xarray finished if it fits). research/v2/b3.py run WORKER through b3_unit.sh (unit b3 or b3-w<WORKER>: 1 worker,
# MemoryMax 4 GB, OOMScoreAdjust 800, nice 10, the least busy CPUs). b3.py takes an instance only when no other worker
# claims it and its SWE environment lock is free at once, so two workers always use different SWE environments.
# Phase 1: every non-sympy case (suite limit 1800 s), in the sample's stored order, grouped by instance.
# Phase 2 (sympy, 3600 s) runs only after the user's go after the sympy measurement (overnight/b3.sympy-go), with
# B3_DEADLINE=2026-12-18T00:00:00Z: sympy's instances in SYMPY_ORDER.json's order until the deadline, then stopped at
# an instance boundary (cutoff.w<WORKER>.json). Without the go, the lane ends after phase 1 (overnight/b3.phase1.w<N>).
# b3.py applies the lane rules between cases (memory guard on MemAvailable: pause below 5 GB, resume above 7 GB, stop
# after a pause of over 30 min; stop when another lane loses a process to memory; a case killed for memory retried once later, never
# recorded as a result; overnight/b3.pause, overnight/b3.stop). Patch rule: install-step hunks removed, forward only.
# One lane per worker (overnight/b3.lane.lock, b3.lane.w<N>.lock). Rows: results/b3/rows.w<N>.jsonl, committed after
# each worker exit. Done: overnight/b3.done (worker 0, after phase 2).
# (user, 2026-12-08) After a memory kill (b3_unit.sh exit 4, overnight/b3.memkill.<UNIT>) the worker stops for good: no
# automatic restart, and the lane does not start again while that file exists (only the user removes it). A worker
# whose unit was stopped by hand (exit 0 with overnight/b3.stopped) is reported as stopped, not done. The sympy phase
# runs at the cap in overnight/b3.memmax.sympy (B3_MEMMAX; 4G when the file is missing).
set -u
I=${1:-0}
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; B=$HOME/proviso-logs; R=research/v2/results/b3
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
UNIT=b3; LOCK=$OV/b3.lane.lock
[ "$I" != 0 ] && { UNIT=b3-w$I; LOCK=$OV/b3.lane.w$I.lock; }
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $B/resume.log >> $B/overnight.log; }
commit() { cd $DEV && for f in $R/rows.w$I.jsonl $R/killed.jsonl $R/cutoff.w$I.json; do
             [ -f $f ] && git add -- $f && { git diff --cached --quiet -- $f || $G commit -q -m "B3 $(basename $f): $1" -- $f; }; done
           GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; }
nrows() { python3 -c "import json;print(sum(1 for l in open('$DEV/$R/rows.w$I.jsonl') if l.strip()))" 2>/dev/null || echo 0; }
[ -f $OV/b3.done ] && { say "B3: already done"; exit 0; }
exec 7>$LOCK
flock -n 7 || { say "B3: worker $I's lane already runs ($(basename $LOCK)); not started twice"; exit 0; }
if [ -f $OV/b3.memkill.$UNIT ]; then
  say "B3 LANE worker $I not started: overnight/b3.memkill.$UNIT exists ($(head -c 300 $OV/b3.memkill.$UNIT)); stopped for good after a memory kill; waiting for the user"; exit 4
fi
rm -f $OV/b3.stopped
say "B3 LANE worker $I starts: non-sympy cases first (1800 s limit), in the sample's stored order; sympy only after the user's go (deadline 2026-12-18T00:00Z); unit $UNIT, MemoryMax 4 GB (sympy phase: $(cat $OV/b3.memmax.sympy 2>/dev/null || echo 4G)); patch rule: install-step hunks removed, forward only"
for limit in 1800 3600; do
  if [ $limit = 3600 ]; then
    touch $OV/b3.phase1.w$I
    if [ ! -f $OV/b3.sympy-go ]; then
      say "B3 LANE worker $I: every non-sympy case it could take is done ($(nrows) rows in rows.w$I); sympy waits for its measurement and the user's go"
      exit 0
    fi
    export B3_DEADLINE=2026-12-18T00:00:00Z
    export B3_MEMMAX=$(cat $OV/b3.memmax.sympy 2>/dev/null || echo 4G)
  fi
  last=""
  for k in 1 2 3 4 5; do   # a worker that ended mid-case (its unit killed) starts again; that case is logged, not a row
    rm -f $OV/b3.rundone.w$I
    B3_LAST_RESULT=$last PROVISO_TEST_TIMEOUT=$limit bash $B/bin/b3_unit.sh $UNIT "B3 lane worker $I (suite limit $limit s)" run $I
    rc=$?
    # (user, 2026-12-09) an exit 0 is the end of the phase only when b3.py reached its own end (overnight/b3.rundone.wN,
    # b3.py 2026-12-09): systemd counts a unit stopped from outside (SIGTERM) as exit 0, which made this script write
    # b3.done while the sympy phase was running (12:06Z). Without the file the worker stops here, as for a stop.
    if [ $rc = 0 ] && [ ! -f $OV/b3.rundone.w$I ]; then
      commit "$(nrows) rows (worker $I, suite limit $limit s phase, unit stopped from outside)"
      say "B3 LANE worker $I stopped: unit $UNIT ended with exit 0 but b3.py did not reach its end (no overnight/b3.rundone.w$I): stopped from outside, not the end of the phase; nothing marked done; $(nrows) rows; waiting for the user"; exit 3
    fi
    n=$(nrows)
    commit "$n rows (worker $I, suite limit $limit s phase, worker exit $rc)"
    if [ $rc = 4 ] || [ -f $OV/b3.memkill.$UNIT ]; then
      say "B3 LANE worker $I stopped for good after a memory kill ($(head -c 300 $OV/b3.memkill.$UNIT 2>/dev/null)); $n rows; no automatic restart; waiting for the user"; exit 4
    fi
    if [ $rc = 3 ] || [ -f $OV/b3.stopped ] || [ -f $OV/b3.stop ]; then
      say "B3 LANE worker $I stopped ($(cat $OV/b3.stopped 2>/dev/null || echo 'overnight/b3.stop')); $n rows; waiting for the user"; exit 3
    fi
    [ $rc = 0 ] && break
    last="worker exit $rc"; say "B3: worker $I ended with exit $rc during the $limit s phase; starting it again ($k of 5)"
  done
  [ $rc = 0 ] || { say "B3 LANE worker $I: failed 5 times in the $limit s phase; stopped, waiting for the user"; exit 1; }
done
[ "$I" = 0 ] || { say "B3 LANE worker $I: done ($(nrows) rows)"; exit 0; }
# (user, 2026-12-09) worker 0 ends the lane (report.md, b3.done) only after every other worker's lane script has ended:
# its instances left may be claimed by a worker that is still running them
for k in $(seq 1 100000); do
  busy=""
  for lk in $OV/b3.lane.w*.lock; do [ -e "$lk" ] && ! flock -n "$lk" true && busy="$busy $(basename $lk)"; done
  [ -z "$busy" ] && break
  [ $k = 1 ] && say "B3 LANE worker 0: its own cases are done; waiting for the other workers' lanes to end ($busy) before report.md and b3.done"
  sleep 300
done
(cd $HOME/devmap-v251-b3 && RESCORE_RESULTS=$DEV/research/v2/results B3_OUT=$DEV/$R $W/../venv/bin/python research/v2/b3.py report > /dev/null 2>&1)
cd $DEV && git add -- $R/report.md && $G commit -q -m "B3 report.md: every case run (sympy to the deadline)" -- $R/report.md
touch $OV/b3.done
say "B3 LANE: done ($(nrows) rows in rows.w0; results/b3/report.md)"
