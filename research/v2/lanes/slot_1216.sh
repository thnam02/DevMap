#!/bin/bash
# slot_1216.sh (user, 2026-12-16): after the sqlalchemy tool rerun (sqla_rerun1p.done) and the sympy ValueRTS-only
# redo (queue/vo251-sympy.done) end, in a quiet slot with about 14 GB free (MemAvailable >= 14336 MB, no main.window):
#  1. ValueRTS's own memory on 5 seeded sqlalchemy pairs (valuerts_memory.py measure, worktree proviso-v2.5.1, unit
#     vrmem, main slice as tool_cost's main runs, MemoryMax 14G). A selection that differs from the stored one stops
#     items 1 and 3 (exit 3) and waits for the user.
#  2. Sqlalchemy's part of the v2.5.1 ablation, once (abl251.py run sqlalchemy, unit abl251x-sqlalchemy): one-off
#     exception, MemoryMax 14G (its 6G run was killed 2026-12-15 17:23Z), one CPU (CPUQuota 100%), otherwise as
#     after_window_side.sh ran it (side slice settings, side.lock). A kill is reported, not retried.
#  3. B1b sympy, 25 instances, v2.5.1, main slice (capped.sh, 3 workers, suite limit 3600 s, noslow, the guards), from
#     its own worktree at proviso-v2.5.1 (~/devmap-v251-b1b) with eval-pc's research/v2 harness (as b3_unit.sh for B3;
#     results/ is a link to eval-pc's, as in ~/devmap-v251-6de5486). The 12-15 marker queue/b1b-sympy25.done stays,
#     with its reason beside it. A run that writes no rows alerts and is not marked done.
# NameRTS isolation keeps its own memory gate. Each result file committed on its own; alerts "SLOT 1216:". Tmux slot1216.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; Q=$OV/queue; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results
WT=$HOME/devmap-v251-6de5486; WB=$HOME/devmap-v251-b1b; B=$HOME/proviso-logs/bin; NB=$W/nrbench-venvs
SQ=$HOME/proviso-work/venv/bin/python; LOCK=$OV/side.lock; PEND=$OV/abl251.pending
L=$HOME/proviso-logs/resume.log; O=$HOME/proviso-logs/overnight.log; A=$HOME/proviso-logs/nightwatch.alerts
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
log() { echo "$(date -u +%FT%TZ) slot_1216: $*" >> $L; }
say() { echo "$(date -u +%FT%TZ) SLOT 1216: $*" | tee -a $A >> $O; log "$*"; }
c() { cd $DEV && git add -- "$1" 2>/dev/null && { git diff --cached --quiet -- "$1" || for i in 1 2 3 4 5; do $G commit -q -m "$2" -- "$1" && break; sleep 15; done; }; }   # (12-16) i, not k: k is the kill count
push() { cd $DEV && GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>/dev/null || log "push failed (heartbeat retries)"; }
killed() { journalctl --user -u $1 --since "$2" --no-pager 2>/dev/null | grep -cE 'oom-kill|code=killed|OOM killer'; }
mavail() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }
beside() { systemctl --user list-units --type=service --state=running --no-legend | awk '{print $1}' | grep -vE '^(dbus|wsl-keepalive)' | tr '\n' ' '; }
quiet() {   # $1: what waits
  local said=""
  until [ ! -f $OV/main.window ] && [ "$(mavail)" -ge 14336 ]; do
    [ -z "$said" ] && { log "$1 waits for the quiet slot (MemAvailable $(mavail) MB; beside: $(beside))"; said=1; }; sleep 120
  done
  log "$1 starts (MemAvailable $(mavail) MB; beside: $(beside))"
}

log "waiting for the sqlalchemy tool rerun and the sympy redo to finish"
until [ -f $OV/sqla_rerun1p.done ] && ! systemctl --user is-active -q sqlarerun1p && [ -f $Q/vo251-sympy.done ]; do sleep 300; done
say "the sqlalchemy tool rerun and the sympy redo have finished"

# 1. ValueRTS's own memory
go3=1
if [ ! -f $OV/vrmem.done ]; then
  quiet "ValueRTS memory (sqlalchemy)"
  cmp -s $DEV/research/v2/valuerts_memory.py $WT/research/v2/valuerts_memory.py || cp $DEV/research/v2/valuerts_memory.py $WT/research/v2/valuerts_memory.py
  say "ValueRTS memory run starts: 5 seeded sqlalchemy pairs, S and F, one fresh process each (unit vrmem, 14G)"
  t0=$(date -u '+%F %T'); systemctl --user reset-failed vrmem 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=vrmem -p CPUQuota=1200% -p MemoryMax=14G -p MemorySwapMax=0 \
    -p Nice=10 -p OOMPolicy=continue -p LimitNOFILE=65536 \
    -p StandardOutput=append:$HOME/proviso-logs/vrmem.log -p StandardError=append:$HOME/proviso-logs/vrmem.log \
    -p WorkingDirectory=$WT -E PROVISO_WORK=$W -E NAMERTS_HOME=$W/NameRTS -E TDAD_SRC=$W/TDAD/tdad/src -E NAMERTS_WORKERS=1 \
    -E PROVISO_TAG=proviso-v2.5.1 -E PROVISO_WORKERS=4 -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 -E HOME=$HOME \
    -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $NB/sqlalchemy/bin/python research/v2/valuerts_memory.py measure
  rc=$?; k=$(killed vrmem "$t0"); log "vrmem exit $rc, kill lines $k"
  c research/v2/results/valuerts_memory/sqlalchemy.json "valuerts_memory/sqlalchemy.json: ValueRTS v2.5.1 selection alone, 5 seeded pairs, S and F (exit $rc)"
  push
  if [ "$k" != 0 ]; then say "ValueRTS memory run was killed (14G): not a result, not retried; waiting for the user"; go3=0
  elif [ $rc = 3 ]; then say "ValueRTS memory run STOPPED: a selection differs from the stored v2.5.1 one (results/valuerts_memory/sqlalchemy.json); items 1 and 3 wait for the user"; go3=0
  elif [ $rc != 0 ]; then say "ValueRTS memory run ended with exit $rc (no kill, no difference); see vrmem.log; the ablation goes on; waiting for the user on item 1"
  else touch $OV/vrmem.done; say "ValueRTS memory run done"; fi
fi

# 2. sqlalchemy's part of the v2.5.1 ablation, once, 14G, one CPU
left() { (cd $WT && PROVISO_WORK=$W RESCORE_RESULTS=$RES $SQ research/v2/abl251.py todo $1 2>/dev/null | awk '{print $2}'); }
if [ $go3 = 1 ] && [ ! -f $OV/abl251x-sqlalchemy.tried ]; then
  n=$(left sqlalchemy)
  if [ -n "$n" ] && [ "$n" -gt 0 ]; then
    quiet "ablation sqlalchemy (14G one-off)"
    touch $PEND $OV/abl251x-sqlalchemy.tried
    NOTE="one-off 14G run in a quiet slot (user 2026-12-16), side slice settings, one CPU: record_s, secs and selection times are not used for overhead"
    say "v2.5.1 ablation sqlalchemy: $n pairs, one-off MemoryMax 14G, one CPU (CPUQuota 100%)"
    t0=$(date -u '+%F %T'); systemctl --user reset-failed abl251x-sqlalchemy 2>/dev/null
    flock $LOCK systemd-run --user --wait --collect --quiet --unit=abl251x-sqlalchemy --slice=app-side.slice -p Nice=19 -p CPUWeight=1 \
      -p IOWeight=1 -p OOMScoreAdjust=900 -p LimitNOFILE=65536 -p MemoryMax=14G -p MemorySwapMax=0 -p CPUQuota=100% \
      -p StandardOutput=append:$HOME/proviso-logs/vo.log -p StandardError=append:$HOME/proviso-logs/vo.log \
      -p WorkingDirectory=$WT -E PROVISO_WORK=$W -E NAMERTS_HOME=$W/NameRTS -E TDAD_SRC=$W/TDAD/tdad/src \
      -E NAMERTS_WORKERS=1 -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 -E "VO_TIMING_NOTE=$NOTE" -E PROVISO_TAG=proviso-v2.5.1 \
      -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $NB/sqlalchemy/bin/python research/v2/abl251.py run sqlalchemy
    rc=$?; k=$(killed abl251x-sqlalchemy "$t0"); log "abl251x-sqlalchemy exit $rc, kill lines $k"
    (cd $WT && RESCORE_RESULTS=$RES PROVISO_WORK=$W $SQ research/v2/abl251.py write >> $HOME/proviso-logs/vo.log 2>&1)
    m=$(python3 -c "import json;rs=[json.loads(l) for l in open('$RES/b1/sqlalchemy/ablation-v2.5.1.jsonl')];print(len({r['id'] for r in rs if 'error' not in r}))" 2>/dev/null)
    c research/v2/results/b1/sqlalchemy/ablation-v2.5.1.jsonl "B1 sqlalchemy: RQ2 ablation on v2.5.1 from the v2.5.1 maps, one part off at a time ($m pairs; one-off 14G run)"
    c research/v2/results/b1/ABLATION_V251.md "ABLATION_V251.md: RQ2 ablation on v2.5.1, sqlalchemy (one-off 14G run)"
    push
    if [ "$k" != 0 ]; then say "v2.5.1 ablation sqlalchemy was KILLED at 14G ($m pairs written): not a result, not retried; it does not fit in 14 GB; waiting for the user"
    else say "v2.5.1 ablation sqlalchemy: exit $rc, $m pairs written, $(left sqlalchemy) left"; fi
    rest=0; for p in pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy; do
      x=$(left $p); [ -n "$x" ] && rest=$((rest + x)); done
    [ $rest = 0 ] && rm -f $PEND && log "no ablation pair left: abl251.pending removed"
    log "ablation pairs left in all: $rest"
  fi
fi

# 3. B1b sympy, 25 instances, v2.5.1
if [ ! -f $Q/b1b-sympy25.v251.done ]; then
  [ -f $Q/b1b-sympy25.done ] && [ ! -f $Q/b1b-sympy25.done.reason ] && echo "12-15 13:12Z: the run crashed at start-up (b1.skip_alarm, PL.WORK None) and wrote 0 rows; it was marked done by mistake. Kept; the rerun of 2026-12-16 (slot_1216.sh) marks queue/b1b-sympy25.v251.done." > $Q/b1b-sympy25.done.reason
  if [ ! -d $WB ]; then
    git -C $DEV worktree add -q --no-checkout --detach $WB proviso-v2.5.1 && git -C $WB reset -q \
      && git -C $WB checkout -q HEAD -- . ':(exclude)research/v2/results' && ln -s $RES $WB/research/v2/results \
      || { say "B1b sympy: could not make the worktree $WB; waiting for the user"; exit 1; }
    log "worktree $WB made at proviso-v2.5.1 (results/ links to eval-pc's)"
  fi
  [ "$(git -C $WB describe --tags --exact-match 2>/dev/null)" = proviso-v2.5.1 ] && [ -z "$(git -C $WB status --porcelain -- src)" ] \
    || { say "B1b sympy: $WB is not at proviso-v2.5.1 or its src/ differs; waiting for the user"; exit 1; }
  rsync -a --exclude results/ --exclude __pycache__/ $DEV/research/v2/ $WB/research/v2/
  log "B1b harness: $WB/research/v2 in step with eval-pc $(git -C $DEV rev-parse --short HEAD)"
  say "B1b sympy (25 of 85, stored sample order) starts on v2.5.1: main slice, 3 workers, suite limit 3600 s, worktree $WB"
  echo "$(date -u +%FT%TZ) PHASE 2: B1b sympy (25 of 85, stored sample order) start on v2.5.1 (main slice, 3 workers, suite limit 3600 s; rerun after the 12-15 start-up crash)" >> $O
  bash $B/capped.sh b1b-v251 $HOME/proviso-logs/b1b.log /usr/bin/env B1B_VER=2.5.1 B1B_WT=$WB PROVISO_TEST_TIMEOUT=3600 B1B_WORKERS=3 /bin/bash $B/b1b_run_v25.sh sympy__sympy
  rc=$?
  nr=$(python3 -c "import json,glob;print(sum(1 for f in glob.glob('$RES/b1b/rows.w*.jsonl') for l in open(f) if l.strip() and json.loads(l).get('repo')=='sympy__sympy' and str(json.loads(l).get('format','')).endswith('/2.5.1')))")
  log "b1b_run_v25 (v2.5.1, $WB) exit $rc, B1b sympy v2.5.1 rows: $nr"
  if [ "${nr:-0}" -gt 0 ]; then touch $Q/b1b-sympy25.v251.done; say "B1b sympy v2.5.1 finished: $nr rows (exit $rc)"
  else say "B1b sympy v2.5.1 wrote no rows (exit $rc): not marked done; waiting for the user"; fi
fi
log "end"
