#!/bin/bash
# after_sqla4.sh (user, 2026-12-07): the queue after B1 sqlalchemy, replacing after_sqla3.sh, so the held-out lane and
# the B3 lane are never parked. Resumable (done markers), tmux aftersqla4 (resume_all.sh starts it again).
#  1. When sqlalchemy really ends (overnight/sqla.done a file, no sqlalchemy lane): SQLALCHEMY_OOM.md and sqlalchemy's
#     timing notes, as after_sqla3.sh step 1.
#  2. The dask window: dask's 3 pairs alone on the main slice with dask's normal setup (3 workers, 12 recording
#     processes, as its other 47 pairs), every other lane paused at its boundary for that time (window_open:
#     overnight/main.window - the held-out lane waits at its pair boundary and starts nothing new; overnight/b3.pause -
#     B3 waits between cases; overnight/side.hold kept and the side units frozen once idle). B1 xarray stops at its own
#     pair boundary (beside3.sh, as before). dask starts once every lane is at its boundary. If B1 xarray has not
#     finished, its rest runs in this window too, as after_sqla3.sh had it (3 workers, CPUs 9-11, alone).
#     Estimate: up to about 1 h for the lanes to reach their boundaries, then about 2 h for dask's 3 pairs (its pairs
#     took 7,061 s median, 7,981 s max with 3 at once).
#  3. The window closes: the held-out lane and B3 go on with their workers by the existing rules (held-out: each
#     project's check-pair peak, a third worker after xarray by third_worker(); B3: a second worker once xarray has
#     finished, b3_start.py); the side lanes are released (side.hold removed) and the B1b redo resumes, as after_sqla3.sh
#     step 1; B1 sqlalchemy's tool rerun (sqla_rerun.sh, waiting for dask3.done) starts by itself.
#  4. NameRTS's isolation measurement, pilot and dask registry-keyword rerun (nriso_main.sh, tmux nrisomain) beside
#     them under its 16 GB cap, each run only when MemAvailable is at least 18 GB; its set-up times are marked
#     "ran beside" (NRISO_TIMING_NOTE). It stops before the full NameRTS rerun, which waits for the user.
#  5. The quiet-machine window: main-slice TOOL_COST (toolcost_main.sh), then the real end-to-end timing (e2e_main.sh),
#     the other lanes paused at their boundaries as in 2; B1 sqlalchemy's tool rerun is frozen between its tool runs
#     (main_rerun.lock), NameRTS's isolation runs wait before their next unit. Starts as overnight/quiet_window.at says
#     (proposal: when the held-out lane is done and B3's non-sympy phase is done, or at its "latest" time).
#     Estimate: about 15-18 h (TOOL_COST about 8.6 h from one pair's time per project, the end-to-end timing about
#     6-7 h from the plain-run times, up to 1 h to reach the boundaries).
#  6. b1v251_queue.sh last (limit reruns, B1b sympy, sympy redo), once the held-out lane and B3 have ended.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; RES=$HOME/proviso-dev/research/v2/results; L=$HOME/proviso-logs/resume.log
B=$HOME/proviso-logs/bin; DEV=$HOME/proviso-dev; SQ=$HOME/proviso-work/venv/bin/python; Q=$OV/queue
O=$HOME/proviso-logs/overnight.log; A=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
log() { echo "$(date -u +%FT%TZ) after_sqla4: $*" >> $L; }
say() { echo "$(date -u +%FT%TZ) $*" >> $O; log "$*"; }
commit_rows() {
  cd $DEV
  for f in research/v2/results/b1/$1/rows.w*.jsonl research/v2/results/b1/$1/timing_overlap.json; do
    [ -e $f ] || continue; git add -- $f; git diff --cached --quiet -- $f && continue
    $G commit -q -m "B1 $1 $(basename $f): $2" -- $f
  done
  GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'
}
okrows() { python3 -c "import json,glob;print(sum(1 for f in glob.glob('$RES/b1/$1/rows.w*.jsonl') for l in open(f) if l.strip() and json.loads(l).get('format','').endswith('/2.5.1') and json.loads(l).get('status') in ('ok','skip')))"; }
tsess() {   # as resume_all.sh: a tmux session in a scope of its own
  tmux has-session -t "=$1" 2>/dev/null && return 0
  systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s "$1" "$2"
}
ucg() { local d; for d in $A/$1.service $A/app-side.slice/$1.service; do [ -d $d ] && { echo $d; return; }; done; }
cpu_s() { awk '/^usage_usec/{print int($2/1000000)}' $1/cpu.stat 2>/dev/null || echo 0; }
idle60() {   # idle60 UNIT...: 0 when each unit used under 2 s of CPU over 60 s, or is not running
  local u c a=() b=() k=0
  for u in "$@"; do c=$(ucg $u); a+=("$([ -n "$c" ] && cpu_s $c || echo 0)"); done
  sleep 60
  for u in "$@"; do c=$(ucg $u); b=$([ -n "$c" ] && cpu_s $c || echo 0); [ $((b - ${a[$k]})) -lt 2 ] || return 1; k=$((k + 1)); done
  return 0
}
active() { systemctl --user list-units --type=service --state=active --no-legend "$@" 2>/dev/null | awk '{print $1}' | sed 's/\.service$//'; }
side_units() { local d; for d in $A/app-side.slice/*.service; do [ -d "$d" ] && basename $d .service; done; }
is_frozen() { grep -q '^frozen 1' $(ucg $1)/cgroup.events 2>/dev/null; }

idle_of() {   # idle_of UNIT...: prints the units that used under 2 s of CPU over 60 s (or are not running)
  local u c a=() b k=0
  for u in "$@"; do c=$(ucg $u); a+=("$([ -n "$c" ] && cpu_s $c || echo 0)"); done
  sleep 60
  for u in "$@"; do c=$(ucg $u); b=$([ -n "$c" ] && cpu_s $c || echo 0); [ $((b - ${a[$k]})) -lt 2 ] && echo $u; k=$((k + 1)); done
}
lane_name() { case $1 in b1h) echo "the held-out lane ($(cat $OV/heldout.current 2>/dev/null))" ;; b3) echo "B3 worker 0" ;;
                         b3-w*) echo "B3 worker ${1#b3-w}" ;; *) echo "$1" ;; esac; }

# window_open WHAT (user, 2026-12-07): every other lane pauses at its boundary, never forced. Each lane is reported
# (overnight.log, MAIN WINDOW lines) when it reaches its boundary: the held-out lane when no check step runs and its
# workers use no CPU (waiting between pairs), each B3 worker when it uses no CPU (waiting between cases), NameRTS's
# isolation runs when none is in flight, a side unit when it is idle at its gate (then frozen; thawed by window_close).
# A lane not at its boundary after 90 min is reported once and waited for. Returns once every lane is at its boundary.
window_open() {
  local what=$1 t0=$(date +%s) k=0 busy u units idle min late=0
  local -A AT=()
  echo "$what" > $OV/main.window.tmp && mv $OV/main.window.tmp $OV/main.window
  touch $OV/b3.pause $OV/side.hold
  say "MAIN WINDOW opens: $what; the held-out lane, B3, NameRTS's isolation runs and the side lanes pause at their boundaries (never forced; a lane not there after 90 min is reported and waited for)"
  while true; do
    busy=""
    units="$(active 'b1h.service' 'b3.service' 'b3-w*.service' | tr '\n' ' ')"
    for u in $(side_units); do systemctl --user is-active -q $u && ! is_frozen $u && units="$units $u"; done
    idle=" $(idle_of $units | tr '\n' ' ') "
    min=$(( ($(date +%s) - t0) / 60 ))
    if systemctl --user is-active -q b1h-chk; then busy="$busy held-out check step (b1h-chk);"; unset 'AT[b1h]'
    elif [[ " $units " != *" b1h "* ]] && [ -z "${AT[b1h]:-}" ]; then
      AT[b1h]=1
      if tmux has-session -t =heldout 2>/dev/null; then say "MAIN WINDOW: the held-out lane is at its boundary after $min min (no pair or check step in flight)"
      else say "MAIN WINDOW: the held-out lane is not running"; fi
    fi
    if [ -n "$(active 'nrisom-*' 'nrisop-*' 'nrisok-*')" ]; then busy="$busy NameRTS isolation run $(active 'nrisom-*' 'nrisop-*' 'nrisok-*' | tr '\n' ' ');"; unset 'AT[nriso]'
    elif tmux has-session -t =nrisomain 2>/dev/null && [ -z "${AT[nriso]:-}" ]; then
      AT[nriso]=1; say "MAIN WINDOW: NameRTS's isolation runs are at their boundary after $min min (no run in flight)"
    fi
    for u in $units; do
      if [[ "$idle" == *" $u "* ]]; then
        case $u in
          b1h|b3|b3-w*) if [ -z "${AT[$u]:-}" ]; then AT[$u]=1
                          say "MAIN WINDOW: $(lane_name $u) is at its boundary after $min min ($([ $u = b1h ] && echo 'its workers wait between pairs' || echo 'waiting between cases'))"; fi ;;
          *) systemctl --user freeze $u && echo $u >> $OV/main.window.frozen && \
               say "MAIN WINDOW: side unit $u is idle at its gate after $min min: frozen for the window" ;;
        esac
      else
        busy="$busy $(lane_name $u);"; unset "AT[$u]"
      fi
    done
    [ -z "$busy" ] && break
    if [ $min -ge 90 ] && [ $late = 0 ]; then
      late=1; say "MAIN WINDOW: not at their boundary after 90 min:$busy not forced; waiting (user, 2026-12-07)"
    fi
    k=$((k + 1)); [ $((k % 15)) = 1 ] && log "window ($what): waiting for:$busy"
  done
  ( while [ -f $OV/main.window ]; do   # keeper: side units the held-out lane thaws are frozen again while it lasts
      for u in $(side_units); do
        systemctl --user is-active -q $u && ! is_frozen $u && idle60 $u && [ -f $OV/main.window ] && \
          systemctl --user freeze $u && echo $u >> $OV/main.window.frozen
      done
      sleep 60
    done ) & KEEP=$!
  say "MAIN WINDOW: every other lane is at its boundary after $(( ($(date +%s) - t0) / 60 )) min; $what starts"
}
window_close() {   # window_close WHAT RELEASE(0|1): the lanes go on; RELEASE=1 also removes side.hold
  kill ${KEEP:-0} 2>/dev/null
  rm -f $OV/main.window $OV/b3.pause
  local thawed=""
  for u in $(sort -u $OV/main.window.frozen 2>/dev/null); do is_frozen $u && systemctl --user thaw $u && thawed="$thawed $u"; done
  rm -f $OV/main.window.frozen
  [ "$2" = 1 ] && rm -f $OV/side.hold
  say "MAIN WINDOW closes: $1 done; the held-out lane, B3 and the side lanes go on (thawed:${thawed:- none})"
  resume_report "$1" &
}
resume_report() {   # (user, 2026-12-07) whether each lane resumed: at 5 min after the window closed, again at 15 if not
  local t u idle p left
  for t in 5 15; do
    sleep $([ $t = 5 ] && echo 240 || echo 540)   # (idle_of adds 60 s)
    left=""
    u="$(active 'b1h.service' 'b1h-chk.service' 'b3.service' 'b3-w*.service' 'nrisom-*' 'nrisop-*' 'nrisok-*' | tr '\n' ' ')"
    idle=" $(idle_of $u | tr '\n' ' ') "
    p=$(cat $OV/heldout.current 2>/dev/null)
    msg=""
    if ! tmux has-session -t =heldout 2>/dev/null; then msg="$msg held-out lane: not running;"
    elif [[ " $u " == *" b1h-chk "* ]] || { [[ " $u " == *" b1h "* ]] && [[ "$idle" != *" b1h "* ]]; }; then msg="$msg held-out ($p): resumed;"
    elif [ -n "$p" ] && [ -f $OV/b1-pause-$p ]; then msg="$msg held-out ($p): still paused by the memory guard (MemAvailable $(awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo) MB);"
    else msg="$msg held-out ($p): not resumed yet;"; left=1; fi
    for v in $(echo $u | tr ' ' '\n' | grep -E '^b3(-w[0-9]+)?$'); do
      if [[ "$idle" != *" $v "* ]]; then msg="$msg $(lane_name $v): resumed;"; else msg="$msg $(lane_name $v): not resumed yet;"; left=1; fi
    done
    for v in $(side_units); do systemctl --user is-active -q $v && { is_frozen $v && { msg="$msg side unit $v: still frozen;"; left=1; } || msg="$msg side unit $v: running;"; }; done
    say "MAIN WINDOW after $1, $t min after it closed:$msg"
    [ -z "$left" ] && break
  done
}
# (user, 2026-12-07) dask's pairs in overnight.log as they start (a new pair folder) and end (its row line in b1.log)
dask_relay() {
  local seen=" $(ls $W/dask/b1/ 2>/dev/null | tr '\n' ' ') " n0 n d
  n0=$(wc -l < $HOME/proviso-logs/b1.log)
  while true; do
    for d in $(ls $W/dask/b1/ 2>/dev/null); do
      [[ $d =~ ^[0-9a-f]{12}$ ]] || continue
      [[ "$seen" == *" $d "* ]] && continue
      seen="$seen$d "; say "B1 DASK: pair $d started"
    done
    n=$(wc -l < $HOME/proviso-logs/b1.log)
    if [ $n -gt $n0 ]; then
      sed -n "$((n0 + 1)),${n}p" $HOME/proviso-logs/b1.log | grep -E '^[0-9:]+ dask \[[0-9]+\]|^== B1 dask' | while read -r l; do say "B1 DASK: $l"; done
      n0=$n
    fi
    sleep 30
  done
}

log "start: waiting for sqla.done"
until [ -f $OV/sqla.done ]; do sleep 120; done
until ! tmux ls -F '#S' 2>/dev/null | grep -qE '^(sqlaside|sqlalane[0-9]*)$'; do sleep 60; done
# 1.
if [ ! -f $OV/aftersqla.step1.done ]; then
  cd $DEV/research/v2 && PROVISO_WORK=$W python3 sqla_oom.py >> $L 2>&1
  cd $DEV; f=research/v2/results/b1/SQLALCHEMY_OOM.md; git diff --quiet -- $f || $G commit -q -m "b1/SQLALCHEMY_OOM.md: per-pair memory and map size of the whole run" -- $f
  cd $DEV/research/v2 && PROVISO_WORK=$W python3 overlap_note.py check sqlalchemy >> $L 2>&1 && PROVISO_WORK=$W python3 overlap_note.py mark sqlalchemy >> $L 2>&1
  commit_rows sqlalchemy "timing_note_beside for the pairs run beside B1 dask / B1 xarray / the held-out lane / B3"
  touch $OV/aftersqla.step1.done
fi
# 2. the dask window
if [ ! -f $OV/dask3.done ] || { [ -f $OV/main.window ] && [ ! -f $OV/dask_window.done ]; }; then
  window_open "dask's 3 pairs alone on the main slice (user, 2026-12-07)"
  t1=$(date +%s); xl=0
  until [ -f $OV/beside.end ]; do   # B1 xarray stopped at its pair boundary (beside3.sh)
    sleep 60
    [ $xl = 0 ] && [ $(( $(date +%s) - t1 )) -ge 5400 ] && { xl=1; say "MAIN WINDOW: B1 xarray has not stopped at its pair boundary after 90 min (no beside.end); not forced; waiting"; }
  done
  say "MAIN WINDOW: B1 xarray is stopped (beside.end; xarray ok rows $(okrows xarray) of 50)"
  sleep 20; rm -f $OV/b1-pause-xarray $OV/b1-pause-dask   # the beside guard's pause, if left
  if [ ! -f $OV/dask3.done ]; then
    log "2. dask: its 3 pairs run after sqlalchemy, alone on the main slice, 3 workers and 12 recording processes as its other 47"
    echo "$(date -u +%FT%TZ) B1 DASK: 3 pairs rerun (c68e71d204b3, bd14af0a9757, 46751674abfc), dask's normal setup; old rows superseded now" >> $O
    if [ ! -f $OV/dask3.superseded ]; then
      ids=$(python3 -c "import json,glob;print(','.join(json.loads(l)['id'] for f in glob.glob('$RES/b1/dask/rows.w*.jsonl') for l in open(f) if l.strip() and json.loads(l)['id'][:12] in ('c68e71d204b3','bd14af0a9757','46751674abfc')))")
      $SQ $DEV/research/v2/supersede_rows.py $RES/b1/dask/superseded.jsonl "run again under the plain-run retry rule (2026-12-03): c68e71d204b3's plain run gave no outcomes; bd14af0a9757's and 46751674abfc's scenario F gave no outcomes (SCENARIO_AUDIT.md)" "$ids" $RES/b1/dask/rows.w0.jsonl $RES/b1/dask/rows.w1.jsonl $RES/b1/dask/rows.w2.jsonl >> $L 2>&1
      for id in c68e71d204b3 bd14af0a9757 46751674abfc; do [ -d $W/dask/b1/$id ] && mv $W/dask/b1/$id $W/dask/b1/$id.superseded-20261203; done
      touch $OV/dask3.superseded
    fi
    dask_relay & DR=$!
    bash $B/capped.sh b1 $HOME/proviso-logs/b1.log /usr/bin/env B1_WORKERS_dask=3 B1_VER=2.5.1 /bin/bash $B/b1run_v25.sh 50 dask
    rc=$?; sleep 35; kill $DR 2>/dev/null
    say "B1 DASK: the run ended (exit $rc); ok rows $(okrows dask) of 50"; touch $OV/dask3.done
  fi
  if [ -f $OV/xarray_beside.stopped ]; then
    log "2. B1 xarray not restarted: stopped after its first pair beside sqlalchemy ($(cat $OV/xarray_beside.stopped)); waits for the user"
    echo "$(date -u +%FT%TZ) B1 XARRAY: not restarted ($(cat $OV/xarray_beside.stopped)); waits for the user" >> $O
  elif [ "$(okrows xarray)" -lt 50 ] && [ -f $OV/xarray_bind.ok ]; then
    if [ ! -f $OV/xarray.superseded ]; then
      $SQ $DEV/research/v2/supersede_rows.py $RES/b1/xarray/superseded.jsonl "the 2026-12-01 run: every plain run crashed (SIGSEGV in netCDF4 writes under dask threads, XARRAY_SEGFAULT.md); run again with each worker bound to one CPU" "$(python3 -c "import json,glob;print(','.join(json.loads(l)['id'] for f in glob.glob('$RES/b1/xarray/rows.w*.jsonl') for l in open(f) if l.strip()))")" $RES/b1/xarray/rows.w0.jsonl $RES/b1/xarray/rows.w1.jsonl $RES/b1/xarray/rows.w2.jsonl >> $L 2>&1
      touch $OV/xarray.superseded
    fi
    rm -f $W/xarray/b1-stop-xarray
    log "2. B1 xarray: the rest ($(okrows xarray) of 50 done) with 3 workers, each bound to one of CPUs 9-11, in the dask window"
    echo "$(date -u +%FT%TZ) B1 XARRAY: the rest runs with 3 workers, one CPU each, in the window after dask (sqlalchemy done)" >> $O
    bash $B/capped.sh b1 $HOME/proviso-logs/b1.log /usr/bin/taskset -c 9-11 /usr/bin/env B1_WORKERS_xarray=3 B1_BIND_xarray=1 B1_VER=2.5.1 /bin/bash $B/b1run_v25.sh 50 xarray
    log "xarray exit $?"
  fi
  cd $DEV/research/v2 && PROVISO_WORK=$W python3 overlap_note.py check xarray >> $L 2>&1 && PROVISO_WORK=$W python3 overlap_note.py mark xarray >> $L 2>&1
  commit_rows xarray "timing_note_beside for the pairs run beside B1 sqlalchemy"
  # 3.
  window_close "dask's 3 pairs" 1
  touch $OV/dask_window.done
  log "3. side lanes released (side.hold removed); deferred: $(cat $OV/sqla_deferred.txt 2>/dev/null | tr '\n' ' ')"
  echo "$(date -u +%FT%TZ) SIDE: B1 sqlalchemy done and dask's 3 pairs done; side lanes released" >> $O
  tsess redorest "REDO_IDS=pytest-dev__pytest-8428,pytest-dev__pytest-11143,pytest-dev__pytest-11148,pytest-dev__pytest-11160,pytest-dev__pytest-11178,pytest-dev__pytest-11217 bash $B/b1b_redo_resume.sh; bash $B/b1b_redo_resume.sh"
  log "B1b redo: the 6 deferred pytest instances first, then the rest (tmux redorest)"
  # (user, 2026-12-07) MISS_CAUSES comes back after sqlalchemy, at the lowest priority: each of its items waits in
  # heldout_select._turn while the B1b redo (tmux redorest) or another higher side job runs
  rm -f $OV/misscause.after-sqla
  if tmux has-session -t =misscause 2>/dev/null; then log "MISS_CAUSES: tmux misscause already runs"
  else tsess misscause "bash ~/proviso-logs/bin/miss_causes_run.sh; echo '[miss_causes_run finished]'; sleep infinity"
    echo "$(date -u +%FT%TZ) SIDE: MISS_CAUSES back (tmux misscause), lowest priority, behind the B1b redo (user, 2026-12-07)" >> $O; fi
fi
# 4. NameRTS's isolation runs beside the lanes
if [ ! -f $OV/nriso_main.done ]; then
  tsess nrisomain "bash $B/nriso_main.sh"
  log "4. NameRTS isolation measurement, pilot and dask registry-keyword rerun beside the lanes (tmux nrisomain, 16 GB cap, MemAvailable >= 18 GB per run)"
fi
# 5. the quiet-machine window
if [ ! -f $OV/quiet_window.at ]; then
  cat > $OV/quiet_window.at <<'EOF'
latest 2026-12-13T00:00:00Z
# The quiet-machine window (main-slice TOOL_COST, then the end-to-end timing) starts when the held-out lane is done
# (overnight/heldout.done) and B3's non-sympy phase is done (b3.phase1.w0, and b3.phase1.w1 if worker 1 ran), or at the
# "latest" time above, whichever comes first (proposal, 2026-12-07; change the "latest" line to move it, or write
# "now" on its own line to start it at once).
EOF
fi
b3_phase1_done() {
  [ -f $OV/b3.done ] && return 0
  [ -f $OV/b3.phase1.w0 ] || return 1
  if [ -f $RES/b3/rows.w1.jsonl ] || tmux has-session -t =b3-w1 2>/dev/null; then [ -f $OV/b3.phase1.w1 ] || return 1; fi
  return 0
}
quiet_due() {
  local latest
  grep -qx 'now' $OV/quiet_window.at && { WHY="started by overnight/quiet_window.at (now)"; return 0; }
  latest=$(awk '$1=="latest"{print $2; exit}' $OV/quiet_window.at)
  if [ -n "$latest" ] && [ $(date +%s) -ge $(date -d "$latest" +%s 2>/dev/null || echo 9999999999) ]; then
    WHY="its latest start ($latest) reached"; return 0
  fi
  [ -f $OV/heldout.done ] && b3_phase1_done && { WHY="the held-out lane and B3's non-sympy phase are done"; return 0; }
  return 1
}
if [ ! -f $OV/quiet.done ]; then
  until quiet_due; do sleep 300; done
  say "QUIET WINDOW due: $WHY"
  window_open "the quiet-machine window: main-slice TOOL_COST, then the end-to-end timing (user, 2026-12-07)"
  # no tool run of B1 sqlalchemy's rerun and no NameRTS unit in flight (main_rerun.lock), then the rerun is frozen
  exec 9>>$OV/main_rerun.lock; flock 9
  if systemctl --user is-active -q sqlarerun && ! is_frozen sqlarerun; then
    systemctl --user freeze sqlarerun && echo sqlarerun >> $OV/main.window.frozen && log "5. sqlarerun frozen for the window"
  fi
  flock -u 9; exec 9>&-
  if [ ! -f $OV/toolcost_main.done ]; then
    log "5. TOOL_COST main-slice runs (toolcost_main.sh), one project at a time"
    echo "$(date -u +%FT%TZ) TOOL_COST: main-slice memory runs start (sqlalchemy, xarray, dask, sympy, and the side-lane projects killed at 2 GB), one at a time, in the quiet window" >> $O
    bash $B/toolcost_main.sh
    log "TOOL_COST main exit $? ($(grep 'toolcost_main:' $L | grep -cE 'status (killed|error|running)') not done)"
    touch $OV/toolcost_main.done
  fi
  [ -f $OV/e2e_main.done ] || { log "5. end-to-end timing (e2e_main.sh)"; bash $B/e2e_main.sh; log "e2e_main exit $?"; }
  window_close "the quiet-machine window" 0
  touch $OV/quiet.done
fi
# 6.
until [ -f $OV/heldout.done ] && ! tmux has-session -t =b3 2>/dev/null && ! tmux has-session -t =b3-w1 2>/dev/null; do sleep 300; done
touch $Q/b1v25-full.done
log "6. b1v251_queue.sh (limit reruns, B1b sympy, sympy redo)"
bash $B/b1v251_queue.sh
log "done"
echo "$(date -u +%FT%TZ) QUEUE: after_sqla4 done" >> $O
