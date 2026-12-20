#!/bin/bash
# trackf_gate3.sh (user, 2026-12-19, night watch): takes over from trackf_gate2.sh at a project boundary (the same
# handover: the old gate held before its next block, stopped there, hold removed) and runs Track F to the end with the
# night watch's defaults, recorded in results/NIGHT_WATCH_1220.md (lanes/nw_note.sh):
#  - testmon pre-check fails: the project's three ValueRTS settings are timed, testmon is "not timed" with the reason
#    (overnight/trackf_tm_not_timed.json, read by trackf.py) and the project is added to overnight/makeup_projects;
#  - a block fails three times: the project is recorded as not timed (overnight/trackf_not_timed.txt), Track F goes on;
#  - at the end overnight/trackf.done is made; main.window, after_tag.done and the paused loops are left to
#    lanes/night_queue.sh (the make-up block comes before anything else).
W=$HOME/proviso-work/v2; OV=$W/overnight; V=$HOME/proviso-dev/research/v2; B=$HOME/proviso-logs
L=$B/after_tag.log; O=$B/overnight.log; PY=$HOME/proviso-work/venv-v26/bin/python; OLD=$1
NW="bash $V/lanes/nw_note.sh"
say() { echo "$(date -u +%FT%TZ) trackf_gate: $*" | tee -a $L >> $O; }
busy() { systemctl --user list-units --type=service --state=active --no-legend 'trackf-*' 'trackfchk-*' | grep -q .; }
complete() { (cd $V && PROVISO_WORK=$W $PY -c "
import sys, trackf
p = sys.argv[1]
done = trackf.done_keys()
mine = [f'{b}/{q}/{i}/{sc}' for b, q, i, sc, *_ in trackf.items() if q == p]
print('yes' if all(k in done for k in mine) else f'no {sum(k in done for k in mine)}/{len(mine)}')" "$1"); }
if [ -n "$OLD" ]; then
  say "gate3: waiting for the old gate (pid $OLD) to be held before a block"
  until [ -e $OV/trackf.hold ] && ! busy && tail -n 2 $B/trackf.log | grep -q 'held before block'; do sleep 10; done
  blk=$(pgrep -P $OLD -f trackf_block.sh)
  kill -KILL $OLD; [ -n "$blk" ] && kill -KILL $blk
  sleep 1
  pgrep -f '^bash .*/lanes/trackf_gate2.sh' > /dev/null && { say "gate3: old gate still running: nothing started"; exit 3; }
  say "gate3: old gate (pid $OLD) and its waiting block script ($blk) stopped while held before a block; hold removed"
  rm -f $OV/trackf.hold
fi
[ -s $OV/makeup_projects ] || printf 'pygments\nsqlglot\n' > $OV/makeup_projects
PROJ=$(cd $V && PROVISO_WORK=$W $PY -c "
import trackf
seen = []
for b, p, *_ in trackf.items():
    if p not in seen: seen.append(p)
print(' '.join(seen))")
for p in $PROJ; do
  [ "$(complete $p)" = yes ] && continue
  grep -qx "$p" $OV/trackf_not_timed.txt 2>/dev/null && continue
  u=trackfchk-$p; systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 -p LimitNOFILE=65536 \
    -p WorkingDirectory=$V -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -E PROVISO_WORK=$W \
    $PY $V/trackf.py tmcheck $p >> $B/trackf.log 2>&1
  rc=$?
  if [ $rc = 0 ]; then
    say "testmon pre-check $p: valid"
  else
    why=$(tail -1 $V/results/trackf/tmcheck.jsonl 2>/dev/null | $PY -c "import json,sys;d=json.loads(sys.stdin.read());print((d.get('why') or 'exit $rc')[:300])" 2>/dev/null)
    if $PY -c "import sys,trackf;sys.exit(0 if sys.argv[1] in trackf.tm_not_timed() else 1)" $p 2>/dev/null; then
      say "testmon pre-check $p: not valid (already not timed there); block goes on"
    else
      $PY - "$p" "not timed: testmon pre-check failed ($why)" <<'PYX'
import json, os, sys
f = os.path.expanduser("~/proviso-work/v2/overnight/trackf_tm_not_timed.json")
d = json.load(open(f)) if os.path.exists(f) else {}
d[sys.argv[1]] = sys.argv[2]
json.dump(d, open(f + ".new", "w"), indent=1); os.replace(f + ".new", f)
PYX
      grep -qx "$p" $OV/makeup_projects || echo $p >> $OV/makeup_projects
      $NW "Track F $p: testmon pre-check failed ($why); default: three ValueRTS settings timed, testmon not timed, $p added to the make-up list"
    fi
  fi
  for try in 1 2 3; do
    c=$(complete $p); [ "$c" = yes ] && break
    say "Track F block $p (try $try; $c)"
    (cd $V && bash $V/lanes/trackf_block.sh $p); rc=$?
    c=$(complete $p)
    [ "$c" = yes ] && { say "Track F $p complete (exit $rc)"; break; }
    say "Track F $p not complete after try $try (exit $rc; $c)"
  done
  if [ "$(complete $p)" != yes ]; then
    echo $p >> $OV/trackf_not_timed.txt
    $NW "Track F $p: incomplete after 3 tries ($(complete $p), last exit $rc); default: recorded as not timed, Track F goes on"
  fi
done
touch $OV/trackf.done
$NW "Track F ended: every project done or recorded (not timed: $(paste -sd' ' $OV/trackf_not_timed.txt 2>/dev/null || echo none)); main.window, after_tag.done and the paused loops left to night_queue.sh"
