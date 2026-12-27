#!/bin/bash
# after_tag.sh (user, 2026-12-18): the queue after proviso-v2.6.0, in the user's order, each step on its own gates.
#  0. Track E's preflight (the tag, the worktree's HEAD, a clean src/). overnight/main.window is opened ("Track E and
#     Track F"): NameRTS's isolation queue (nriso_full.sh) starts no new run while it exists, so it gives way to Track E
#     and Track F on the main slice (user); its run in progress finishes, nothing is killed.
#  a. Track E (v26_rerun.py through ~/proviso-logs/bin/v26e.sh), two queues at once:
#     side  B1 pvlib pygments loguru datasette sqlglot pylint seaborn sphinx; held-out (6); B1b and B3 without sympy.
#           B1 xarray and dask go to the main slice: Track C's selections of both were killed at the side 2 GB cap.
#           An item killed for memory on the side slice is queued on the main slice (rows already written are kept:
#           v26_rerun resumes); any other failure stops before Track F.
#     main  once no NameRTS isolation unit runs and MemAvailable >= 8,000 MB, one item at a time at the approved 6 GB:
#           B1 sympy, sqlalchemy, dask, xarray, B3 sympy, B1b sympy, then the side queue's memory kills; then
#           v26_report.py (results/V26_RESULTS.md, committed).
#     A main item killed at 6 GB stops before Track F (over 6 GB: for the user).
#     Then every Track E row's every-switch-off check: a check that differs from the stored v2.5.1 entry (rows on a
#     re-recorded B3 map are compared with their own off entry instead, user 2026-12-18) stops before Track F.
#  b. Track F (trackf.py through lanes/trackf_block.sh), when Track E's rows exist for all 18 projects: the go file
#     overnight/trackf.go is made (user, 2026-12-18: allowed once Track E's rows for the project exist). The two loops
#     that start side units on their own timers, miss_causes_run.sh (every 2 h) and nrlog_sweep.sh (every 30 min), are
#     paused with SIGSTOP between their units for the whole of Track F and continued after it, so that they do not void
#     a block; they hold no unit while paused (checked). One block per project in Track F's own order. A block that is
#     discarded (another unit ran) or leaves rows undone is run again whole, twice at most; then the queue stops.
#  c. The loops are continued and main.window removed: NameRTS's isolation queue resumes on its own gate, and the B3
#     testmon rerun (b3tm_after.sh, waiting on main_rerun.lock and main.window) on its own.
#  Regeneration stage 2, the deferred pairs, the audit's Part 2 and the ablation are not started here.
# Alerts in ~/proviso-logs/nightwatch.alerts ("AFTER TAG: ..."); log ~/proviso-logs/after_tag.log.
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; V=$DEV/research/v2; B=$HOME/proviso-logs
L=$B/after_tag.log; O=$B/overnight.log; A=$B/nightwatch.alerts; E=$B/bin/v26e.sh; EL=$B/v26rerun.log
PY=$HOME/proviso-work/venv-v26/bin/python; WE=$HOME/devmap-v26/research/v2
MAINQ=$OV/after_tag.mainq; FAILED=$OV/after_tag.failed; PAUSED=$OV/after_tag.paused
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
say() { echo "$(date -u +%FT%TZ) after_tag: $*" | tee -a $L >> $O; }
alert() { say "$*"; echo "$(date -u +%FT%TZ) AFTER TAG: $*" >> $A; }
mavail() { awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo; }
nunits() { systemctl --user list-units --state=active --no-legend "$@" 2>/dev/null | grep -c . ; }
lastkill() { grep "v26e $1 ${*:2} exit" $EL | tail -1 | sed -n 's/.* kill \([0-9]*\)$/\1/p'; }

# ------------------------------------------------------------------------------------------------ 0
cd $WE || exit 1
$PY v26_rerun.py preflight >> $EL 2>&1 || { alert "Track E preflight failed: nothing started"; exit 1; }
if [ -e $OV/main.window ]; then alert "main.window exists ($(cat $OV/main.window)): nothing started"; exit 1; fi
echo "Track E and Track F after proviso-v2.6.0 (user, 2026-12-18; lanes/after_tag.sh)" > $OV/main.window
: > $MAINQ; : > $FAILED
say "start; main.window opened: NameRTS's isolation queue starts no new run (its run in progress finishes)"

# ------------------------------------------------------------------------------------------------ a. Track E
runside() {
  bash $E side "$@"; local rc=$?
  [ $rc = 0 ] && return 0
  local k; k=$(lastkill side "$@")
  if [ "${k:-0}" -gt 0 ]; then say "Track E side $* killed for memory (exit $rc): queued on the main slice"; echo "$*" >> $MAINQ
  else alert "Track E side $* exit $rc (not a memory kill)"; echo "side $*" >> $FAILED; fi
}
(
  for p in pvlib pygments loguru datasette sqlglot pylint seaborn sphinx; do runside b1 $p; done
  for p in networkx boto3 packaging s3transfer urllib3 fsspec; do runside heldout $p; done
  for r in mwaskom__seaborn pallets__flask pydata__xarray pylint-dev__pylint pytest-dev__pytest sphinx-doc__sphinx; do runside b1b $r; done
  for r in mwaskom__seaborn pydata__xarray pylint-dev__pylint pytest-dev__pytest sphinx-doc__sphinx; do runside b3 $r; done
  echo "$(date -u +%FT%TZ) after_tag: Track E side queue done" >> $EL
  touch $OV/after_tag.side.done
) &
SIDE=$!
say "Track E side queue started (pid $SIDE)"

said=0
while [ "$(nunits 'nrisof-*' 'nriso-*')" -gt 0 ] || [ "$(mavail)" -lt 8000 ]; do
  [ $said = 0 ] && say "Track E main waits for the NameRTS isolation run in progress / MemAvailable >= 8,000 MB" && said=1
  sleep 120
done
runmain() {
  while [ "$(mavail)" -lt 8000 ]; do sleep 120; done
  bash $E main "$@"; local rc=$?
  [ $rc = 0 ] && return 0
  local k; k=$(lastkill main "$@")
  if [ "${k:-0}" -gt 0 ]; then alert "Track E main $* killed at 6 GB (over 6 GB: for the user)"; echo "main-oom $*" >> $FAILED
  else alert "Track E main $* exit $rc"; echo "main $*" >> $FAILED; fi
}
say "Track E main queue starts"
for it in "b1 sympy" "b1 sqlalchemy" "b1 dask" "b1 xarray" "b3 sympy__sympy" "b1b sympy__sympy"; do runmain $it; done
wait $SIDE
while read -r it; do [ -n "$it" ] && runmain $it; done < $MAINQ
cd $WE && $PY v26_report.py >> $EL 2>&1 || { alert "v26_report.py failed"; echo "report" >> $FAILED; }
cd $DEV && for f in research/v2/results/V26_RESULTS.md research/v2/results/v26/results.json; do
  [ -e $f ] || continue; git add -- $f; git diff --cached --quiet -- $f || $G commit -q -m "$(basename $f): Track E, v2.5.1 against v2.6.0 and v2.6.0 + order-in-file on the same rows (v26_report.py)" -- $f
done
GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'
(cd $WE && $PY v26_rerun.py status >> $L 2>&1)

# the every-switch-off check over every Track E row
CHK=$(cd $V && $PY - <<'PYEOF'
import glob, json
bad, n, nv, rr = [], 0, 0, 0
for f in glob.glob("results/**/rerun-v2.6.0/rows.jsonl", recursive=True):
    for l in open(f):
        r = json.loads(l); n += 1
        if r.get("status") == "not valid":
            nv += 1
        if r.get("map_rerecorded"):
            rr += 1; continue
        for sc, c in ((r.get("rerun") or {}).get("check") or {}).items():
            if not c.get("equal"):
                bad.append(f"{f.split('/')[1]} {r.get('id')} {sc} {json.dumps(c.get('differs'))[:120]}")
print(f"rows {n}, not valid {nv}, on a re-recorded B3 map {rr}, check differs {len(bad)}")
for b in bad[:40]:
    print("  " + b)
PYEOF
)
say "Track E check: $CHK"
if [ -s $FAILED ] || ! echo "$CHK" | head -1 | grep -q 'check differs 0$'; then
  alert "Track E ended with a failure or a differing check: Track F NOT started, for the user (log $L; failures: $(paste -sd';' $FAILED))"
  rm -f $OV/main.window; say "main.window removed"; exit 3
fi
alert "Track E done: $(echo "$CHK" | head -1)"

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
