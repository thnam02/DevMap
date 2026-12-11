#!/bin/bash
# toolcost_main.sh (user, 2026-12-03): TOOL_COST's memory runs on the main slice, for sqlalchemy, xarray, dask and
# sympy and every side-lane project killed at 2 GB (results/toolcost/<p>.json status "killed") or with a step that
# failed there without a kill (datasette: plain run hit the pipeline's 1,800 s timeout), one project at a time,
# after B1 sqlalchemy and xarray have ended. One unit per project (main slice settings of capped.sh: 12 CPUs, nice 10,
# MemoryMax 24G, i.e. no limit below the guard), OOMPolicy=continue; the 1 CPU of the side lane does not apply, and
# times are not measured here either. From the worktree at proviso-v2.5.1. After each project: its JSON and
# TOOL_COST.md, each committed on its own, push. NOT ARMED: when it runs relative to the rest of the main-slice queue
# (b1v251_queue.sh, held-out) is the user's decision.
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results; WT=$HOME/devmap-v251-6de5486
SQ=$HOME/proviso-work/venv/bin/python; NB=$W/nrbench-venvs; L=$HOME/proviso-logs/resume.log
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
log() { echo "$(date -u +%FT%TZ) toolcost_main: $*" >> $L; }
pyof() { case $1 in sqlglot|pygments|datasette) echo $SQ ;; *) echo $NB/$1/bin/python ;; esac; }
depsof() { case $1 in sqlglot|pygments|datasette|sqlalchemy) echo "" ;; *) echo "-E NAMERTS_DEPS=$W/nr-deps-3.13" ;; esac; }
killed=$(python3 -c "
import json,glob,os
print(' '.join(os.path.basename(f)[:-5] for f in sorted(glob.glob('$RES/toolcost/*.json')) if f.count('.')==1 if json.load(open(f)).get('status')=='killed' or (json.load(open(f)).get('status')=='done' and 'side lane' in str(json.load(open(f)).get('where')) and any(isinstance(x,dict) and x.get('ok') is False and x.get('error') for x in json.load(open(f)).get('steps',{}).values()))))")
list="${TC_LIST:-sqlalchemy xarray dask sympy $killed}"   # (2026-12-11) the second quiet window passes its own list
# (2026-12-11, user) xarray on one CPU, as B1 ran it (results/b1/XARRAY_SEGFAULT.md); the worktree runs this harness's tool_cost.py
bindof() { [ "$1" = xarray ] && echo "/usr/bin/taskset -c 11"; }
cmp -s $DEV/research/v2/tool_cost.py $WT/research/v2/tool_cost.py || cp $DEV/research/v2/tool_cost.py $WT/research/v2/tool_cost.py
log "start: $list"
# (2026-12-06, user) B1 sqlalchemy's NameRTS/EkstaP rerun (sqla_rerun.sh, CPUs 0-5) holds overnight/main_rerun.lock during
# each tool run. TOOL_COST waits for the run in flight and holds the lock to its end, so nothing of that rerun runs beside it.
exec 8>>$W/overnight/main_rerun.lock
log "waiting for main_rerun.lock (B1 sqlalchemy's tool rerun)"; flock 8; log "main_rerun.lock held"
for p in $list; do
  st=$(python3 -c "import json,os;f='$RES/toolcost/$p.json';d=json.load(open(f)) if os.path.exists(f) else {};print(d.get('status','-'), 'main' if 'main slice' in str(d.get('where')) else 'side')")
  case "$st" in "done main"|"killed main") log "$p: already $st, skipped"; continue ;; esac
  if [ "${st% *}" = killed ]; then   # the side lane's record stays beside, under another name
    mv $RES/toolcost/$p.json $RES/toolcost/$p.side-killed.json
  elif [ "$st" = "done side" ]; then   # a side-lane step that failed without a kill (e.g. datasette's plain run, 1,800 s timeout)
    mv $RES/toolcost/$p.json $RES/toolcost/$p.side-error.json
  fi
  # (2026-12-11, user) SIDE_HOLD_EXEMPT=1: this unit is the quiet window's own step; the window's side.hold (which keeps
  # every side lane held) stopped tool_cost.py at its first sidegate.gate from 00:50Z. side.pause (the memory guard) still applies.
  u=toolcost-$p; systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --unit=$u -p CPUQuota=1200% -p MemoryMax=24G -p Nice=10 -p OOMPolicy=continue \
    -p LimitNOFILE=65536 -p StandardOutput=append:$HOME/proviso-logs/toolcost.out -p StandardError=append:$HOME/proviso-logs/toolcost.out \
    -p WorkingDirectory=$WT -E PROVISO_WORK=$W -E NAMERTS_HOME=$W/NameRTS -E TDAD_SRC=$W/TDAD/tdad/src -E NAMERTS_WORKERS=1 \
    -E PROVISO_TAG=proviso-v2.5.1 -E PROVISO_WORKERS=4 -E B1_PAIR_WORKERS=1 -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 \
    -E SIDE_HOLD_EXEMPT=1 -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $(depsof $p) \
    $(bindof $p) $(pyof $p) research/v2/tool_cost.py measure $p --where "main slice (no limit below the guard)" > /dev/null
  rc=$?
  st=$(python3 -c "import json,os;f='$RES/toolcost/$p.json';print(json.load(open(f)).get('status') if os.path.exists(f) else '-')")
  log "$p: unit exit $rc, status $st"
  ( cd $DEV/research/v2 && python3 tool_cost.py write > /dev/null 2>&1 )
  cd $DEV
  for f in research/v2/results/toolcost/$p.json research/v2/results/toolcost/$p.side-killed.json research/v2/results/toolcost/$p.side-error.json research/v2/results/TOOL_COST.md; do
    [ -e "$f" ] || continue
    git add -- "$f"; git diff --cached --quiet -- "$f" && continue
    case $f in
      *side-killed.json) m="toolcost/$p.side-killed.json: the side lane's run of B1 $p, killed at 2 GB, kept beside the main slice's" ;;
      *side-error.json) m="toolcost/$p.side-error.json: the side lane's run of B1 $p, a step failed there without a kill, kept beside the main slice's" ;;
      *.json) m="toolcost/$p.json: TOOL_COST memory run, B1 $p, first ok pair, scenario S, main slice, proviso-v2.5.1 ($st)" ;;
      *) m="TOOL_COST.md: B1 $p's main-slice memory run added ($st)" ;;
    esac
    for k in 1 2 3 4 5; do $G commit -q -m "$m" -- "$f" && break; sleep 15; done
  done
  GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'
done
log "main list finished"
