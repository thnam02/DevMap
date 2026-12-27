#!/bin/bash
# nriso_main.sh (user, 2026-12-06): NameRTS's isolation measurement and pilot, and dask's registry-keyword rerun, on the
# main slice after B1 sqlalchemy, dask's 3 pairs and the main-slice TOOL_COST (heldout_b1.sh, after_sqla3.sh's step 4,
# calls it before the held-out lane goes on), with nothing timed beside it: it holds overnight/main_rerun.lock for its
# whole run, as TOOL_COST does, so B1 sqlalchemy's tool rerun waits, and the held-out lane resumes only after it. The
# B1b redo may run on the side slice (nice 19, CPU weight 1; not timed). Each run is a unit of its own: MemoryMax 16 GB,
# no swap, 12 CPUs, nice 10, OOMPolicy=continue. Nothing is applied to stored rows.
#  1. Measure, per project, on one pair (its first ok pair): NameRTS's set-up at n = 1 (one process, as stored: the time
#     base) and n = 2, 4, 8 (`pytest -n N --dist=isolation`): peak memory, time, kills for memory
#     (namerts_isolation.py measure). A larger n is skipped once a smaller one did not complete. -> NAMERTS_ISOMEASURE.md
#  2. The pilot pairs (namerts_isolation.py b1 P) with NRISO_POOL = the largest n that completed for P (none: P skipped);
#     then the B1b sphinx instances with B1 sphinx's pool. -> namerts_isolation_main.json, NAMERTS_ISOLATION_MAIN.md
#  3. dask with NameRTS's own registry keywords {"register"}, one process as stored (namerts_setting_rerun.py; the side
#     lane's file, invalid, moved aside first). Not applied.
#  Then it stops: the multiplier and the plan go to the user before the full rerun ("NRISO MAIN" lines in overnight.log).
# Resumable (each step keeps its results per pair); done: overnight/nriso_main.done. Each file committed on its own.
# (user, 2026-12-07) Now beside the held-out and B3 lanes after B1 sqlalchemy (after_sqla4.sh step 4), since its
# selections do not depend on timing: each run starts only when MemAvailable is at least 18 GB (its 16 GB cap fits)
# and no main-slice window is open (overnight/main.window); main_rerun.lock is held per run, not for the whole script;
# every record carries NRISO_TIMING_NOTE ("ran beside"), and the reports say so. OOMScoreAdjust 950: the first the
# kernel kills, before the lanes.
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; V=$DEV/research/v2; RES=$V/results; B=$HOME/proviso-logs
L=$B/resume.log; O=$B/overnight.log; LOG=$B/nriso_main.log; OV=$W/overnight
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"; SQ=$HOME/proviso-work/venv/bin/python
PROJECTS="loguru pvlib seaborn sphinx sympy dask xarray datasette pygments sqlglot sqlalchemy"   # pylint: NameRTS's own n = 1
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
log() { echo "$(date -u +%FT%TZ) nriso_main: $*" | tee -a $L >> $LOG; }
say() { echo "$(date -u +%FT%TZ) $*" >> $O; log "$*"; }
[ -f $OV/nriso_main.done ] && { log "already done"; exit 0; }
window() {   # window open|close TEXT
  python3 - "$1" "$2" <<'EOF'
import json, os, sys, time
p = os.path.expanduser("~/proviso-work/v2/overnight/main_overlap.json")
d = json.load(open(p))
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
if sys.argv[1] == "open":
    d.append([now, None, sys.argv[2]])
else:
    for w in reversed(d):
        if w[1] is None and w[2] == sys.argv[2]:
            w[1] = now
            break
json.dump(d, open(p + ".new", "w"), indent=1)
os.replace(p + ".new", p)
EOF
}
commit() { cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }
           GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; cd $V; }
pyenv() {   # the project's Python and environment, as the pilot (nrchain_f.sh) and b1run_v25.sh choose them
  case $1 in
    sqlalchemy) echo "/usr/bin/env -u NAMERTS_DEPS NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/nrbench-venvs/sqlalchemy/bin/python" ;;
    datasette) mkdir -p /dev/shm/proviso-tmp-datasette
               echo "/usr/bin/env -u NAMERTS_DEPS TMPDIR=/dev/shm/proviso-tmp-datasette NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $HOME/proviso-work/venv/bin/python" ;;
    sqlglot|pygments) echo "/usr/bin/env -u NAMERTS_DEPS NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $HOME/proviso-work/venv/bin/python" ;;
    b1b) echo "/usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.12 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $HOME/proviso-work/venv/bin/python" ;;
    *) echo "/usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.13 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/nrbench-venvs/$1/bin/python" ;;
  esac
}
unit() {   # unit NAME CMD...: one run on the main slice, 16 GB
  local u=$1; shift
  systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 \
    -p CPUQuota=1200% -p Nice=10 -p OOMScoreAdjust=950 -p OOMPolicy=continue -p LimitNOFILE=65536 \
    -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E HOME=$HOME -E PATH=$PATH -E PROVISO_TAG=proviso-v2.5.1     -E "NRISO_TIMING_NOTE=$NOTE" "$@"
  local rc=$?; flock -u 8; log "$u exit $rc"; return $rc
}
gate() {   # gate UNIT: no main-slice window, MemAvailable >= 18 GB, then main_rerun.lock (released by unit())
  local said=0 av
  while true; do
    av=$(awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo)
    if [ -f $OV/main.window ]; then w="the main-slice window ($(cat $OV/main.window))"
    elif [ $av -lt 18432 ]; then w="memory (MemAvailable $av MB, under 18 GB)"
    else break; fi
    [ $said = 0 ] && log "$1 waits for $w" && said=1
    sleep 120
  done
  flock 8
  # the window may have opened while it waited for the lock
  [ -f $OV/main.window ] && { flock -u 8; gate "$1"; return; }
  log "$1 starts (MemAvailable $av MB; beside: $(systemctl --user list-units --type=service --state=active --no-legend | awk '{print $1}' | grep -vE 'keepalive|resume|dbus' | paste -sd' '))"
}

exec 8>>$OV/main_rerun.lock   # held per run (gate, unit)
NOTE="ran beside: NameRTS's isolation run shared the machine with the held-out and B3 lanes (user, 2026-12-07); its set-up times are not comparable with a run alone; what ran beside it: overnight/main_overlap.json and the run's log line"
TEXT="NameRTS isolation measurement, pilot and dask registry-keyword rerun (nriso_main.sh, user 2026-12-06/07): one unit per run, MemoryMax 16 GB, 12 CPUs, nice 10, beside the held-out and B3 lanes (ran beside: its set-up times are marked)"
window open "$TEXT"
log "running beside it: $(systemctl --user list-units --type=service --state=active --no-legend | awk '{print $1}' | grep -vE 'keepalive|resume|dbus' | paste -sd' ')"
trap 'window close "$TEXT"' EXIT
cd $V

# 1. measure
if [ ! -f $OV/nriso_measure.done ]; then
  say "NRISO MAIN: measuring NameRTS's set-up at n = 1, 2, 4, 8 on one pair per project ($PROJECTS), 16 GB per run"
  for p in $PROJECTS; do
    for n in 1 2 4 8; do
      gate nrisom-$p-$n; unit nrisom-$p-$n $(pyenv $p) -u namerts_isolation.py measure $p $n
      ok=$(python3 -c "import json;r=json.load(open('$RES/namerts_isomeasure.json'))['runs'].get('B1/$p/n$n') or {};print(1 if r.get('complete') else 0)" 2>/dev/null || echo 0)
      if [ "$ok" != 1 ]; then log "$p: n=$n did not complete; larger n skipped"; break; fi
    done
    commit research/v2/results/namerts_isomeasure.json "namerts_isomeasure.json: NameRTS's set-up at n = 1, 2, 4, 8 on one $p pair (main slice, 16 GB)"
  done
  ( cd $V && PROVISO_WORK=$W $SQ namerts_isolation.py measure-report ) >> $LOG 2>&1
  commit research/v2/results/NAMERTS_ISOMEASURE.md "NAMERTS_ISOMEASURE.md: NameRTS's isolated set-up, memory and time per pool size, one pair per project"
  touch $OV/nriso_measure.done
  say "NRISO MAIN: measurement done (results/NAMERTS_ISOMEASURE.md); pilot pairs next"
fi

# 2. pilot
if [ ! -f $OV/nriso_pilot.done ]; then
  export NRISO_OUT=$RES/namerts_isolation_main.json NRISO_MD=$RES/NAMERTS_ISOLATION_MAIN.md
  for p in $PROJECTS; do
    n=$(PROVISO_WORK=$W $SQ namerts_isolation.py chosen-n $p 2>>$LOG | tail -1); [ -n "$n" ] || n=0
    if [ "$n" = 0 ]; then log "pilot $p: skipped (no isolated set-up completed in the measurement)"; continue; fi
    log "pilot $p: pool n=$n"
    gate nrisop-$p; unit nrisop-$p /usr/bin/env NRISO_POOL=$n NRISO_OUT=$NRISO_OUT NRISO_MD=$NRISO_MD $(pyenv $p) -u namerts_isolation.py b1 $p
    commit research/v2/results/namerts_isolation_main.json "namerts_isolation_main.json: isolation pilot on the main slice, B1 $p (pool $n)"
  done
  n=$(PROVISO_WORK=$W $SQ namerts_isolation.py chosen-n sphinx 2>>$LOG | tail -1); [ -n "$n" ] || n=0
  if [ "$n" != 0 ]; then
    gate nrisop-b1b; unit nrisop-b1b /usr/bin/env NRISO_POOL=$n NRISO_OUT=$NRISO_OUT NRISO_MD=$NRISO_MD $(pyenv b1b) -u namerts_isolation.py b1b
    commit research/v2/results/namerts_isolation_main.json "namerts_isolation_main.json: isolation pilot on the main slice, B1b sphinx (pool $n)"
  else
    log "pilot B1b sphinx: skipped (no isolated set-up of B1 sphinx completed)"
  fi
  ( cd $V && PROVISO_WORK=$W NRISO_OUT=$NRISO_OUT NRISO_MD=$NRISO_MD $SQ namerts_isolation.py report ) >> $LOG 2>&1
  commit research/v2/results/NAMERTS_ISOLATION_MAIN.md "NAMERTS_ISOLATION_MAIN.md: NameRTS isolation pilot on the main slice (16 GB), against the stored one-process rows"
  touch $OV/nriso_pilot.done
  say "NRISO MAIN: pilot done (results/NAMERTS_ISOLATION_MAIN.md); dask's registry-keyword rerun next"
fi

# 3. dask, NameRTS's own registry keywords, one process
if [ ! -f $OV/nriso_dask.done ]; then
  f=$RES/b1/dask/namerts_kwregister.json
  [ -f $f ] && [ ! -f $OV/nriso_dask.moved ] && mv $f $RES/b1/dask/namerts_kwregister.side2g-invalid.json && touch $OV/nriso_dask.moved
  gate nrisok-dask; unit nrisok-dask $(pyenv dask) -u namerts_setting_rerun.py run dask kwregister NAMERTS_REGISTRY_KEYWORDS=register --check 1 \
    --skip c68e71d204b3,bd14af0a9757,46751674abfc
  commit research/v2/results/b1/dask/namerts_kwregister.json "dask namerts_kwregister.json: NameRTS with its own registry keywords, main slice (16 GB), one process; not applied"
  touch $OV/nriso_dask.done
  say "NRISO MAIN: dask registry-keyword rerun done (results/b1/dask/namerts_kwregister.json; not applied)"
fi
touch $OV/nriso_main.done
say "NRISO MAIN: done; the multiplier and the plan go to the user before the full NameRTS rerun"
