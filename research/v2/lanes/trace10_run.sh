#!/bin/bash
# trace10_run.sh side|main|sim (user, 2026-12-19; PLAN.md 10c/10d; night watch): the shared trace (trace10.py) one unit
# per project or repository, as Track E ran it: side slice (CPU 5, idle, 2G) for the side rows, the main slice at 6G
# (main_rerun.lock) for B1 sympy, sqlalchemy, dask, xarray and B1b/B3 sympy. Never beside a Track F or make-up block
# (waits while a trackf-* unit is active). A smoke test (one loguru row, output apart) comes first; if it fails the
# trace is not started (recorded). After each unit: more than 1% of traced scenarios not reproduced stops the trace
# (overnight/trace10.stop, recorded). A unit killed at its memory cap: its untraced rows are recorded as not traced.
# side ends with the partial safety tables (sim10.py safety --partial); sim writes the safety tables, then the reports.
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; V=$DEV/research/v2; B=$HOME/proviso-logs
L=$B/trace10.log; PY=$HOME/proviso-work/venv-v26/bin/python; PS=$HOME/proviso-work/venv-stats/bin/python
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"; NW="bash $V/lanes/nw_note.sh"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
say() { echo "$(date -u +%FT%TZ) trace10: $*" >> $L; echo "$(date -u +%FT%H:%MZ) trace10 $*" > $OV/current_job.txt; }
tf_busy() { systemctl --user list-units --type=service --state=active --no-legend 'trackf-*' 'trackfchk-*' | grep -q .; }
commit() { (cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }); }
unit() {   # unit WHERE NAME ARGS...
  local where=$1 u=$2; shift 2
  local P="--slice=app-side.slice -p MemoryMax=2G -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle"
  [ $where = main ] && P="-p MemoryMax=6G"
  while tf_busy; do sleep 120; done
  systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u $P -p MemorySwapMax=0 -p CPUQuota=100% \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$PATH "$@"
}
rate_ok() {
  $PS - <<'PYX'
import json, os, sys
n = bad = 0
for b in ("b1", "b1b", "b3"):
    p = os.path.expanduser(f"~/proviso-dev/research/v2/results/trace10/rows-{b}.jsonl")
    if os.path.exists(p):
        for l in open(p):
            r = json.loads(l); n += 1
            bad += (r.get("reproduced") is not True)
print(f"{bad} of {n}")
sys.exit(1 if n and bad / n > 0.01 else 0)
PYX
}
mode=$1
[ -e $OV/trace10.stop ] && { say "stopped earlier (trace10.stop): nothing run"; exit 3; }
if [ $mode = side ] && [ ! -e $OV/trace10.smoke.ok ]; then
  S=$W/trace10/smoke; rm -rf $S; mkdir -p $S
  id=$($PS -c "import json;print(json.loads(open('$V/results/b1/loguru/rerun-v2.6.0/rows.jsonl').readline())['id'][:12])")
  say "smoke test: b1 loguru $id"
  unit side tr10-smoke env TRACE10_OUT=$S TRACE10_IDS=$id $PY $V/trace10.py b1 loguru
  ok=$($PS -c "
import json,glob
rs=[json.loads(l) for f in glob.glob('$S/results/rows-*.jsonl') for l in open(f)]
print('ok' if rs and all(r.get('reproduced') and r.get('recon_equal') is not False and not r.get('error') for r in rs) else
      'FAIL ' + json.dumps([{k: r.get(k) for k in ('sc','reproduced','recon_equal','error')} for r in rs])[:400])" 2>&1)
  if [ "${ok%% *}" != ok ]; then
    touch $OV/trace10.stop
    $NW "trace smoke test failed (${ok:-no rows; see trace10.log}); default: the trace is skipped, recorded for the user"
    exit 2
  fi
  touch $OV/trace10.smoke.ok; say "smoke test ok"
fi
case $mode in
  side|main)
    for u in $(cd $V && PROVISO_WORK=$W $PY trace10.py units $mode | tr ' ' ':'); do
      b=${u%%:*}; p=${u#*:}
      [ -e $OV/trace10.$b.$p.done ] && continue
      say "$mode unit $b $p"
      [ $mode = main ] && { exec 8>>$OV/main_rerun.lock; flock 8; }
      unit $mode tr10-$b-$(echo $p | tr -c 'A-Za-z0-9\n' '-' | cut -c1-40) $PY $V/trace10.py $b $p; rc=$?
      [ $mode = main ] && flock -u 8
      if [ $rc != 0 ]; then
        $NW "trace unit $b $p exit $rc (a kill at the ${mode} cap or an error): rows written so far kept, the rest recorded as not traced"
      fi
      # (2026-12-20) done only on exit 0: at 10:23Z every B1b/B3 unit failed at import and was marked done
      [ $rc = 0 ] && touch $OV/trace10.$b.$p.done
      commit research/v2/results/trace10/rows-$b.jsonl "trace10/rows-$b.jsonl: traced scenarios to $b $p"
      r=$(rate_ok); if [ $? != 0 ]; then
        touch $OV/trace10.stop
        $NW "trace: $r scenarios not reproduced (> 1%): trace stopped (10c point 1), nothing computed; for the user"
        exit 3
      fi
      say "not reproduced so far: $r"
    done
    if [ $mode = side ]; then
      (cd $V && $PS sim10.py safety --partial) >> $L 2>&1
      for f in PRECISE_READERS_SAFETY_PARTIAL.md LINE_LEVEL_SAFETY_PARTIAL.md; do
        commit research/v2/results/stats/$f "stats/$f: section 10 safety tables, side-slice rows (partial, large projects pending)"
      done
      touch $OV/trace10.partial_safety
      $NW "trace side rows done: partial safety tables written (PRECISE_READERS_SAFETY_PARTIAL.md, LINE_LEVEL_SAFETY_PARTIAL.md), to send to the user"
    fi ;;
  sim)
    (cd $V && $PS sim10.py safety && $PS sim10.py report) >> $L 2>&1; rc=$?
    for f in PRECISE_READERS_SAFETY.md LINE_LEVEL_SAFETY.md PRECISE_READERS.md LINE_LEVEL_ESTIMATE.md sim10.json; do
      commit research/v2/results/stats/$f "stats/$f: section 10 simulations (sim10.py), every traced row"
    done
    $NW "section 10 simulations written (exit $rc): safety tables first, then the reports" ;;
esac
