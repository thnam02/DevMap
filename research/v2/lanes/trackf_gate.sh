#!/bin/bash
# trackf_gate.sh (user, 2026-12-19): Track F after Track E's every-switch-off check, by the user's classes.
# after_tag.sh (running since 12-18, its file read as it was) holds Track F when any check row differs from the stored
# v2.5.1 entry: it removes overnight/main.window and exits 3. The user decided on 2026-12-19: start Track F without
# holding for the check rows when every differing row is in one of these classes (v26_report.py, which lists every
# differing row with its class in V26_RESULTS.md):
#   (a) identical after the tree-path rename; (b) identical selection, another field differs; (c) selection differs
#   by at most 1% of the universe with the same verdict under both rules.
# A row outside them, or any changed verdict, holds Track F and goes to the user. Any other failure of after_tag.sh
# (after_tag.failed not empty, rows missing, a loop not paused) is left as after_tag.sh left it, for the user.
# So that nothing takes the main slice between after_tag.sh's end and Track F: this lane holds main_rerun.lock from its
# start (NameRTS's isolation queue and the B3 testmon rerun take it only after main.window is gone and check the window
# again under it; Track E does not take it) and puts main.window back within a second of its removal on the held path.
# Then Track F as after_tag.sh would have run it (its part b, copied unchanged), the loops continued, main.window
# removed and overnight/after_tag.done made.
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; V=$DEV/research/v2; B=$HOME/proviso-logs
L=$B/after_tag.log; O=$B/overnight.log; A=$B/nightwatch.alerts; E=$B/bin/v26e.sh; EL=$B/v26rerun.log
PY=$HOME/proviso-work/venv-v26/bin/python; WE=$HOME/devmap-v26/research/v2
MAINQ=$OV/after_tag.mainq; FAILED=$OV/after_tag.failed; PAUSED=$OV/after_tag.paused
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
mavail() { awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo; }
nunits() { systemctl --user list-units --state=active --no-legend "$@" 2>/dev/null | grep -c . ; }
say() { echo "$(date -u +%FT%TZ) trackf_gate: $*" | tee -a $L >> $O; }
alert() { say "$*"; echo "$(date -u +%FT%TZ) AFTER TAG: $*" >> $A; }
WIN="Track F after Track E's check classes (user, 2026-12-19; lanes/trackf_gate.sh)"
START=$(wc -l < $L)
exec 7>>$OV/main_rerun.lock
flock 7
say "holding main_rerun.lock until Track F's first block; waiting for after_tag.sh to end"
put=0
while pgrep -f '^bash .*/lanes/after_tag.sh$' > /dev/null; do
  if tail -n +$((START + 1)) $L | grep -q 'go file made'; then
    say "after_tag.sh started Track F itself (no differing check): lock released, nothing else to do"; flock -u 7; exit 0
  fi
  if [ ! -e $OV/main.window ] && tail -n +$((START + 1)) $L | grep -q 'a differing check: Track F NOT started'; then
    echo "$WIN" > $OV/main.window; put=1
  fi
  sleep 1
done
NEW=$(tail -n +$((START + 1)) $L)
if ! echo "$NEW" | grep -q 'a differing check: Track F NOT started' || [ -s $FAILED ]; then
  [ $put = 1 ] && rm -f $OV/main.window
  say "after_tag.sh ended otherwise (failures: $(paste -sd';' $FAILED 2>/dev/null)): left for the user; lock released"
  flock -u 7; exit 3
fi
[ -e $OV/main.window ] || echo "$WIN" > $OV/main.window
say "after_tag.sh held Track F for differing check rows; main.window kept ($WIN); classifying"
CL=$(cd $WE && PROVISO_WORK=$W $PY v26_report.py classes 2>&1); rc=$?
echo "$CL" | sed 's/^/    /' >> $L
if [ $rc != 0 ]; then
  alert "Track E check rows outside classes (a)-(c) or with a changed verdict: Track F held, for the user ($(echo "$CL" | tail -1))"
  rm -f $OV/main.window; flock -u 7; exit 3
fi
say "Track E check: $(echo "$CL" | tail -1): every differing row in (a)-(c), no verdict changed: Track F starts (user, 2026-12-19)"

# ------------------------------------------------------------------------------------------------ b. Track F
PROJ=$(cd $V && PROVISO_WORK=$W $PY -c "
import trackf
seen = []
for b, p, *_ in trackf.items():
    if p not in seen: seen.append(p)
print(' '.join(seen))")
miss=""
for p in $PROJ; do
  [ -s $V/results/b1/$p/rerun-v2.6.0/rows.jsonl ] || [ -s $V/results/heldout/b1/$p/rerun-v2.6.0/rows.jsonl ] || miss="$miss $p"
done
if [ -n "$miss" ]; then alert "Track E rows missing for:$miss: Track F not started"; rm -f $OV/main.window; exit 3; fi
echo "made by after_tag.sh $(date -u +%FT%TZ): user's go of 2026-12-18 (allowed once Track E's rows for the project exist; they exist for all 18)" > $OV/trackf.go
say "go file made; Track F projects: $PROJ"

pause_loop() {   # pause_loop SCRIPT UNITGLOB: SIGSTOP the loop while it holds no unit; verified
  local pid st i
  pid=$(pgrep -f "^bash $B/bin/$1\$" | head -1)
  [ -n "$pid" ] || { say "loop $1 not running: nothing to pause"; return 0; }
  for i in $(seq 1 120); do
    if [ "$(nunits "$2")" = 0 ]; then
      kill -STOP $pid; sleep 2
      st=$(awk '{print $3}' /proc/$pid/stat)
      if [ "$(nunits "$2")" = 0 ] && [ "$st" = T ]; then echo "$pid $1" >> $PAUSED; say "loop $1 (pid $pid) paused (state $st)"; return 0; fi
      kill -CONT $pid
    fi
    sleep 30
  done
  alert "could not pause $1 between its units"; return 1
}
continue_loops() {
  [ -s $PAUSED ] || return 0
  while read -r pid name; do kill -CONT $pid 2>/dev/null && say "loop $name (pid $pid) continued"; done < $PAUSED
  : > $PAUSED
}
: > $PAUSED
pause_loop miss_causes_run.sh 'mc-*' && pause_loop nrlog_sweep.sh 'nrlog-*' || { continue_loops; rm -f $OV/main.window; exit 3; }

complete() { (cd $V && PROVISO_WORK=$W $PY -c "
import trackf, sys
p = sys.argv[1]
done = trackf.done_keys()
mine = [f'{b}/{q}/{i}/{sc}' for b, q, i, sc, *_ in trackf.items() if q == p]
print('yes' if all(k in done for k in mine) else f'no {sum(k in done for k in mine)}/{len(mine)}')" "$1"); }
flock -u 7; say "main_rerun.lock released for the blocks (main.window stays)"
for p in $PROJ; do
  for try in 1 2 3; do
    c=$(complete $p); [ "$c" = yes ] && break
    say "Track F block $p (try $try; $c)"
    bash $V/lanes/trackf_block.sh $p; rc=$?
    c=$(complete $p)
    [ "$c" = yes ] && { say "Track F $p complete (exit $rc)"; break; }
    say "Track F $p not complete after try $try (exit $rc; $c)"
  done
  if [ "$(complete $p)" != yes ]; then
    alert "Track F $p incomplete after 3 tries: Track F stopped, for the user"
    continue_loops; rm -f $OV/main.window; exit 3
  fi
done
continue_loops
rm -f $OV/main.window
alert "Track F done (18 projects); loops continued, main.window removed: NameRTS isolation and the B3 testmon rerun go on their own gates"
touch $OV/after_tag.done
