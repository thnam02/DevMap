#!/bin/bash
# miss_causes_run.sh (user, 2026-12-01): results/b1/MISS_CAUSES.md, read-only, side slice, lowest priority (each pair
# waits in heldout_select._turn behind the v2.5.1 validation and the ValueRTS-only redo, and takes the side lock).
# Every 2 hours: each finished B1 project and B1b (records are per pair, so only new pairs run), from the checkout whose
# Proviso wrote the rows; then the report, committed when it changed.
W=$HOME/proviso-work/v2; B=$HOME/proviso-logs/bin; L=$HOME/proviso-logs/resume.log; LOG=$HOME/proviso-logs/misscause.log
DEV=$HOME/proviso-dev; SQ=$HOME/proviso-work/venv/bin/python; NB=$W/nrbench-venvs; RES=$DEV/research/v2/results
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
pyof() { case $1 in sqlglot|pygments|datasette|b1b) echo $SQ ;; sqlalchemy) echo $NB/sqlalchemy/bin/python ;; *) echo $NB/$1/bin/python ;; esac; }
envof() { case $1 in datasette) echo "TMPDIR=/dev/shm/proviso-tmp-datasette" ;; sqlglot|pygments|b1b|sqlalchemy) echo "" ;; *) echo "NAMERTS_DEPS=$W/nr-deps-3.13" ;; esac; }
checkout() {   # the checkout whose Proviso version wrote these rows
  case $1 in 2.3*) echo $DEV ;; 2.5) echo $HOME/devmap-tag-v2.5 ;; 2.5.1) echo $HOME/devmap-v251-6de5486 ;; *) echo "" ;; esac; }
run() {   # run UNIT DIR "ENV" PY ARGS...
  local u=$1 dir=$2 envs=$3 py=$4; shift 4
  local E=""; for e in $envs; do E="$E -E $e"; done
  systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --unit=$u --slice=app-side.slice -p Nice=19 -p CPUWeight=1 -p IOWeight=1 \
    -p OOMScoreAdjust=900 -p LimitNOFILE=65536 -p MemoryMax=2G -p MemorySwapMax=0 -p CPUQuota=100% \
    -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$dir \
    -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 -E HOME=$HOME \
    -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $E $py "$@" > /dev/null
  echo "$(date -u +%FT%TZ) miss_causes_run: $u $* exit $?" >> $L
}
gate() {   # (user, 2026-12-21) never hold a unit while waiting: a unit that would wait inside miss_causes.py (heldout_select
  # ._busy: the v2.5.1 ablation, the v2.5.1 validation, the redos) or would run during a Track F timing block is not
  # started this pass; the loop tries it again every 2 hours, so the skipped cases run once nothing blocks them (records
  # are per pair: only the cases not yet done run)
  local why
  why=$(cd $DEV/research/v2 && PROVISO_WORK=$W $SQ -c "import heldout_select as H; print(H._busy() or '')" 2>/dev/null)
  [ -z "$why" ] && systemctl --user list-units --state=active,activating --no-legend 'trackf-*' | grep -q . && why="a Track F timing block"
  [ -z "$why" ] && return 0
  echo "$(date -u +%FT%TZ) miss_causes_run: $1 skipped this pass: it would wait for $why (tried again in 2 h)" >> $L
  return 1
}
mkdir -p /dev/shm/proviso-tmp-datasette
while true; do
  for p in $(cd $DEV/research/v2 && PROVISO_WORK=$W $SQ -c "import miss_causes as M; print(' '.join(M.finished_b1()))" 2>/dev/null); do
    for v in $(python3 -c "
import json, glob
vs = set()
for f in glob.glob('$RES/b1/$p/rows.w*.jsonl'):
    for l in open(f):
        r = json.loads(l)
        vs.add(str(r.get('format', '')).split('/', 1)[-1])
print(' '.join(sorted(vs)))"); do
      dir=$(checkout $v); [ -n "$dir" ] || continue
      gate mc-$p && run mc-$p $dir "$(envof $p)" $(pyof $p) research/v2/miss_causes.py run b1 $p
    done
  done
  for v in 2.3 2.5 2.5.1; do
    dir=$(checkout $v); [ -d "$dir" ] || continue
    gate mc-b1b-${v//./} && run mc-b1b-${v//./} $dir "" $SQ research/v2/miss_causes.py run b1b
  done
  (cd $DEV/research/v2 && PROVISO_WORK=$W $SQ miss_causes.py write >> $LOG 2>&1)
  cd $DEV
  f=research/v2/results/b1/MISS_CAUSES.md
  git add -- $f 2>/dev/null
  if ! git diff --cached --quiet -- $f; then
    n=$(grep -m1 '^B1 pairs:' $f)
    for k in 1 2 3 4 5; do $G commit -q -m "MISS_CAUSES.md: failure messages, collection and ValueRTS's report for the NameRTS/testmon/EkstaP misses ($n)" -- $f && break; sleep 15; done
    GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'
    echo "$(date -u +%FT%TZ) miss_causes_run: MISS_CAUSES.md committed ($n)" >> $L
  fi
  sleep 7200
done
