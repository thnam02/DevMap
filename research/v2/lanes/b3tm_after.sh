#!/bin/bash
# b3tm_after.sh (user, 2026-12-17): the B3 testmon-only rerun (b3_testmon_rerun.py) for pydata__xarray-6744 (4 cases)
# and sphinx-doc__sphinx-9602/-10757, after the fix-round queues, as the B1b freeze rerun waits:
#   1. Track C's last step (v26c_main.sh writes "V26C: end" in v26eval.log);
#   2. overnight/main_rerun.lock (held by the freeze reruns and NameRTS's isolation runs, so none runs beside another),
#      no overnight/main.window, MemAvailable >= 8,000 MB.
# Then `run` in one unit (app.slice, MemoryMax 4G as B3's lane, no swap, nice 10): each instance's SWE environment is
# copied (under its lock), the copy alone is installed into; no live environment changes. `apply` follows only if the
# run succeeded (it refuses itself if a package check is not 'same' or a B3 worker is active). Each written file is
# committed on its own. Alerts "B3 TESTMON RERUN" in nightwatch.alerts either way. Never kills anything.
W=$HOME/proviso-work/v2; L=$HOME/proviso-logs/b3tm.log; A=$HOME/proviso-logs/nightwatch.alerts; DEV=$HOME/proviso-dev
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
log() { echo "$(date -u +%FT%TZ) b3tm: $*" | tee -a $L; }
alert() { log "$*"; echo "$(date -u +%FT%TZ) B3 TESTMON RERUN: $*" >> $A; }
log "waiting for Track C's last step (V26C: end)"
until grep -q 'V26C: end' $HOME/proviso-logs/v26eval.log; do sleep 300; done
# (2026-12-18) the window and memory are checked before the lock is taken and again after, so this lane never holds
# main_rerun.lock while it waits (Track F's blocks take the same lock)
exec 9>$W/overnight/main_rerun.lock
log "waiting for no overnight/main.window, MemAvailable >= 8,000 MB, then overnight/main_rerun.lock"
mok() { [ ! -e $W/overnight/main.window ] && [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -ge 8000 ]; }
while true; do
  until mok; do sleep 120; done
  flock 9
  mok && break
  flock -u 9
done
log "start"
cd $DEV/research/v2 || exit 1
U="systemd-run --user --wait --collect --quiet --slice=app.slice -p MemoryMax=4G -p MemorySwapMax=0 -p Nice=10
   -p WorkingDirectory=$DEV/research/v2 -p StandardOutput=append:$L -p StandardError=append:$L -E HOME=$HOME
   -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -E PROVISO_WORK=$W -E PYTHONDONTWRITEBYTECODE=1
   -E NAMERTS_HOME=$W/NameRTS"
R="$HOME/proviso-work/venv/bin/python b3_testmon_rerun.py"
# (2026-12-18) --unit goes to systemd-run, before the command (it reached b3_testmon_rerun.py as its argument)
$U --unit=b3tm-run $R run; rc=$?   # (word splitting of $U and $R is intended)
if [ $rc -ne 0 ]; then alert "run exited $rc; nothing applied (log $L)"; exit 1; fi
$G -C $DEV add research/v2/results/b3/testmon_rerun.jsonl
$G -C $DEV commit -q -m "b3/testmon_rerun.jsonl: B3 testmon rerun rows (xarray-6744 x4, sphinx-9602, sphinx-10757), package check first" -- research/v2/results/b3/testmon_rerun.jsonl
$U --unit=b3tm-apply $R apply; rc=$?
if [ $rc -ne 0 ]; then alert "run done, apply refused or failed (exit $rc); rows unchanged (log $L)"; exit 1; fi
for f in $(cd $DEV && git status --porcelain -- research/v2/results/b3/rows.w*.jsonl | awk '{print $2}'); do
  $G -C $DEV commit -q -m "$(basename $f): testmon entries replaced by b3_testmon_rerun.py (old rows in b3/superseded.jsonl)" -- $f
done
$G -C $DEV add research/v2/results/b3/superseded.jsonl
$G -C $DEV commit -q -m "b3/superseded.jsonl: the B3 rows whose testmon entry was rerun (b3_testmon_rerun.py)" -- research/v2/results/b3/superseded.jsonl
$G -C $DEV push -q 2>>$L
alert "done: run and apply finished, committed (log $L)"
