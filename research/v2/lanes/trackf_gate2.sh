#!/bin/bash
# trackf_gate2.sh (user, 2026-12-19, testmon on pygments/sqlglot): takes over from trackf_gate.sh at a project
# boundary. It waits until the old gate's next block is waiting in overnight/trackf.hold (no trackf unit, nothing
# inside a block, no lock held), stops the old gate and that waiting block script, removes the hold, and goes on with
# the projects not complete, as trackf_gate.sh part b did (3 tries, then stop for the user), with one addition: before
# each project's block, outside any block, `trackf.py tmcheck PROJECT` checks that its testmon database is valid in the
# environment the block uses (one row). A project that fails is not started (said, and the next one goes), except
# pygments and sqlglot, whose testmon is not timed (trackf.TM_NOT_TIMED). At the end: loops continued from
# after_tag.paused, main.window removed, after_tag.done made, as before.
W=$HOME/proviso-work/v2; OV=$W/overnight; V=$HOME/proviso-dev/research/v2; B=$HOME/proviso-logs
L=$B/after_tag.log; O=$B/overnight.log; A=$B/nightwatch.alerts; PY=$HOME/proviso-work/venv-v26/bin/python
PAUSED=$OV/after_tag.paused; OLD=$1
say() { echo "$(date -u +%FT%TZ) trackf_gate: $*" | tee -a $L >> $O; }
alert() { say "$*"; echo "$(date -u +%FT%TZ) AFTER TAG: $*" >> $A; }
busy() { systemctl --user list-units --type=service --state=active --no-legend 'trackf-*' 'trackfchk-*' | grep -q .; }
continue_loops() {
  [ -s $PAUSED ] || return 0
  while read -r pid name; do kill -CONT $pid 2>/dev/null && say "loop $name (pid $pid) continued"; done < $PAUSED
  : > $PAUSED
}
complete() { (cd $V && PROVISO_WORK=$W $PY -c "
import sys, trackf
p = sys.argv[1]
done = trackf.done_keys()
mine = [f'{b}/{q}/{i}/{sc}' for b, q, i, sc, *_ in trackf.items() if q == p]
print('yes' if all(k in done for k in mine) else f'no {sum(k in done for k in mine)}/{len(mine)}')" "$1"); }
# --- handover
say "gate2: waiting for the old gate (pid $OLD) to be held before a block"
until [ -e $OV/trackf.hold ] && ! busy && tail -n 2 $B/trackf.log | grep -q 'held before block'; do sleep 10; done
blk=$(pgrep -P $OLD -f trackf_block.sh)
kill -KILL $OLD; [ -n "$blk" ] && kill -KILL $blk
sleep 1
pgrep -f '^bash .*/lanes/trackf_gate.sh$' > /dev/null && { alert "gate2: old gate still running: nothing started"; exit 3; }
say "gate2: old gate (pid $OLD) and its waiting block script ($blk) stopped while held before a block; hold removed"
rm -f $OV/trackf.hold
# --- the projects not complete
PROJ=$(cd $V && PROVISO_WORK=$W $PY -c "
import trackf
seen = []
for b, p, *_ in trackf.items():
    if p not in seen: seen.append(p)
print(' '.join(seen))")
skipped=""
for p in $PROJ; do
  [ "$(complete $p)" = yes ] && continue
  u=trackfchk-$p; systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 -p LimitNOFILE=65536 \
    -p WorkingDirectory=$V -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -E PROVISO_WORK=$W \
    $PY $V/trackf.py tmcheck $p >> $B/trackf.log 2>&1
  rc=$?
  last=$(tail -1 $V/results/trackf/tmcheck.jsonl 2>/dev/null)
  if [ $rc != 0 ]; then
    if echo "$last" | grep -q "\"project\": \"$p\".*\"timing_planned\": false"; then
      say "testmon pre-check $p: not valid (expected: testmon not timed there); block goes on"
    else
      alert "Track F $p NOT started: testmon pre-check failed (exit $rc): $(echo "$last" | sed -n 's/.*"why": \("[^"]*"\).*/\1/p' | cut -c1-300); next project"
      skipped="$skipped $p"; continue
    fi
  else
    say "testmon pre-check $p: valid"
  fi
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
alert "Track F done; not started for a failed testmon pre-check:${skipped:- none}; loops continued, main.window removed"
touch $OV/after_tag.done
