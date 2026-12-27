#!/bin/bash
# nriso_full.sh (user, 2026-12-17): NameRTS's full isolation rerun, after the fix-round queues (Track C's last step
# writes "V26C: end" to v26eval.log), on the main slice, one unit per run (MemoryMax 16 GB, as the measurement; no
# limit or environment change: B3 and B1b work on copies of the SWE environments only where an install is needed).
# Stored rows are NOT replaced: the one-process rows stay, and NAMERTS_ISOLATION_FULL.md sets both side by side. The
# main tables use NameRTS's own setting, and one process for sympy, dask, xarray and sqlalchemy (user).
#  0. xarray memory check: NameRTS's set-up on xarray's measurement pair at n = 2, then 4, at 16 GB (namerts_isolation.py
#     measure, a second key beside the 12-07 measurement, whose n = 2 was killed for memory). xarray is run in
#     isolation below only if two isolated set-ups complete (fit-n > 0); its main-table rows stay one process.
#  1. B1: datasette, loguru, pvlib, pygments, seaborn, sphinx, sqlglot (+ xarray if it fits): every pair where
#     NameRTS's stored entry ran, pool = fit-n (NameRTS's own n where it fits 16 GB: 60, 40, 30, 60, 30, 30, 51).
#     pylint: NameRTS's own n is 1, as stored (no rerun). sympy, dask, sqlalchemy: no isolated run fits.
#     -> NAMERTS_ISOLATION_FULL.md, sent to the user as soon as B1 is done ("NRISO FULL B1" alert).
#  2. B1b: seaborn (pool of B1 seaborn), sphinx (of B1 sphinx), flask (2: never measured; the smallest pool that
#     isolates, recorded), xarray only if it fits. pylint as stored (n = 1); pytest none (NameRTS recorded nothing).
#  3. B3: sphinx, seaborn, flask with the same pools; xarray only if it fits; sympy stays one process.
#  Held-out: waits for the user. Each run waits for MemAvailable >= 18 GB, no main-slice window, and
#  overnight/main_rerun.lock (held per run). Resumable (results kept per pair). Each file committed on its own.
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; V=$DEV/research/v2; RES=$V/results; B=$HOME/proviso-logs
O=$B/overnight.log; LOG=$B/nriso_full.log; OV=$W/overnight; A=$B/nightwatch.alerts
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"; SQ=$HOME/proviso-work/venv/bin/python
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
export NRISO_OUT=$RES/namerts_isolation_full.json NRISO_MD=$RES/NAMERTS_ISOLATION_FULL.md
log() { echo "$(date -u +%FT%TZ) nriso_full: $*" >> $LOG; }
say() { echo "$(date -u +%FT%TZ) $*" >> $O; log "$*"; }
alert() { say "$*"; echo "$(date -u +%FT%TZ) $*" >> $A; }
[ -f $OV/nriso_full.done ] && { log "already done"; exit 0; }
commit() { cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }
           GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; cd $V; }
pyenv() {   # as nriso_main.sh
  case $1 in
    datasette) mkdir -p /dev/shm/proviso-tmp-datasette
               echo "/usr/bin/env -u NAMERTS_DEPS TMPDIR=/dev/shm/proviso-tmp-datasette NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $HOME/proviso-work/venv/bin/python" ;;
    sqlglot|pygments) echo "/usr/bin/env -u NAMERTS_DEPS NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $HOME/proviso-work/venv/bin/python" ;;
    b1b|b3) echo "/usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.12 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $HOME/proviso-work/venv/bin/python" ;;
    *) echo "/usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.13 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/nrbench-venvs/$1/bin/python" ;;
  esac
}
NOTE="full isolation rerun after the fix-round queues (user, 2026-12-17); what ran beside it: the run's log line"
unit() {   # unit NAME CMD...: one run on the main slice, 16 GB; releases main_rerun.lock after
  local u=$1; shift
  systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 \
    -p CPUQuota=1200% -p Nice=10 -p OOMScoreAdjust=950 -p OOMPolicy=continue -p LimitNOFILE=65536 \
    -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E HOME=$HOME -E PATH=$PATH -E PROVISO_TAG=proviso-v2.5.1 \
    -E "NRISO_TIMING_NOTE=$NOTE" "$@"
  local rc=$?; flock -u 8; log "$u exit $rc"; return $rc
}
gate() {   # gate UNIT: no main-slice window, MemAvailable >= 18 GB, C: >= 10 GB free, then main_rerun.lock
  local said=0 av c
  while true; do
    av=$(awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo)
    c=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
    if [ -f $OV/main.window ]; then w="the main-slice window ($(cat $OV/main.window))"
    elif [ $av -lt 18432 ]; then w="memory (MemAvailable $av MB, under 18 GB)"
    elif [ "${c:-0}" -lt 10 ]; then w="disk (C: ${c} GB free, under 10 GB)"
    else break; fi
    [ $said = 0 ] && log "$1 waits for $w" && said=1
    sleep 120
  done
  flock 8
  [ -f $OV/main.window ] && { flock -u 8; gate "$1"; return; }
  log "$1 starts (MemAvailable $av MB; beside: $(systemctl --user list-units --type=service --state=active --no-legend | awk '{print $1}' | grep -vE 'keepalive|resume|dbus' | paste -sd' '))"
}
fitn() { (cd $V && PROVISO_WORK=$W $SQ namerts_isolation.py fit-n $1 2>>$LOG | tail -1); }
report() { (cd $V && NRISO_FULL=1 PROVISO_WORK=$W $SQ namerts_isolation.py report) >> $LOG 2>&1
           commit research/v2/results/NAMERTS_ISOLATION_FULL.md "NAMERTS_ISOLATION_FULL.md: NameRTS isolated beside its stored one-process rows ($1)"; }

log "waiting for the fix-round queues (V26C: end)"
until grep -q 'V26C: end' $B/v26eval.log; do sleep 300; done
say "NRISO FULL: starts after the fix-round queues"
exec 8>>$OV/main_rerun.lock
cd $V

# 0. xarray memory check
if [ ! -f $OV/nriso_full_xacheck.done ]; then
  for n in 2 4; do
    gate nrisoxa-$n
    unit nrisoxa-$n /usr/bin/env NRISO_MEAS_SUFFIX=/recheck-20261217 $(pyenv xarray) -u namerts_isolation.py measure xarray $n
    ok=$(python3 -c "import json;r=json.load(open('$RES/namerts_isomeasure.json'))['runs'].get('B1/xarray/n$n/recheck-20261217') or {};print(1 if r.get('complete') else 0)" 2>/dev/null || echo 0)
    commit research/v2/results/namerts_isomeasure.json "namerts_isomeasure.json: xarray memory check before the full isolation rerun, n = $n (16 GB)"
    [ "$ok" = 1 ] || { log "xarray: n=$n did not complete at 16 GB"; break; }
  done
  (cd $V && PROVISO_WORK=$W $SQ namerts_isolation.py measure-report) >> $LOG 2>&1
  commit research/v2/results/NAMERTS_ISOMEASURE.md "NAMERTS_ISOMEASURE.md: with the xarray memory check (2026-12-17)"
  touch $OV/nriso_full_xacheck.done
fi
XA=$(fitn xarray); [ -n "$XA" ] || XA=0
say "NRISO FULL: xarray memory check: pool that fits $XA (0: xarray stays one process everywhere)"

# 1. B1
if [ ! -f $OV/nriso_full_b1.done ]; then
  P1="datasette loguru pvlib pygments seaborn sphinx sqlglot"; [ "$XA" != 0 ] && P1="$P1 xarray"
  for p in $P1; do
    n=$(fitn $p); [ -n "$n" ] && [ "$n" != 0 ] || { log "B1 $p: no pool fits; skipped"; continue; }
    gate nrisof-$p
    unit nrisof-$p /usr/bin/env NRISO_FULL=1 NRISO_POOL=$n NRISO_OUT=$NRISO_OUT NRISO_MD=$NRISO_MD $(pyenv $p) -u namerts_isolation.py b1 $p
    commit research/v2/results/namerts_isolation_full.json "namerts_isolation_full.json: NameRTS isolated, B1 $p, every pair (pool $n)"
  done
  report "B1"
  touch $OV/nriso_full_b1.done
  alert "NRISO FULL B1: done; results/NAMERTS_ISOLATION_FULL.md (B1 isolated beside the stored one-process rows): send to the user"
fi

# 2. B1b
if [ ! -f $OV/nriso_full_b1b.done ]; then
  for rp in mwaskom__seaborn:seaborn sphinx-doc__sphinx:sphinx pallets__flask:- pydata__xarray:xarray; do
    r=${rp%%:*}; b=${rp##*:}
    if [ "$b" = - ]; then n=2; else n=$(fitn $b); fi
    [ -n "$n" ] && [ "$n" != 0 ] || { log "B1b $r: no pool fits; one process stays"; continue; }
    gate nrisofb-$b
    unit nrisofb-${r%%__*} /usr/bin/env NRISO_FULL=1 NRISO_POOL=$n NRISO_REPOS=$r NRISO_OUT=$NRISO_OUT NRISO_MD=$NRISO_MD $(pyenv b1b) -u namerts_isolation.py b1b
    commit research/v2/results/namerts_isolation_full.json "namerts_isolation_full.json: NameRTS isolated, B1b $r (pool $n)"
  done
  report "B1 and B1b"
  touch $OV/nriso_full_b1b.done
fi

# 3. B3
if [ ! -f $OV/nriso_full_b3.done ]; then
  for rp in sphinx-doc__sphinx:sphinx mwaskom__seaborn:seaborn pallets__flask:- pydata__xarray:xarray; do
    r=${rp%%:*}; b=${rp##*:}
    if [ "$b" = - ]; then n=2; else n=$(fitn $b); fi
    [ -n "$n" ] && [ "$n" != 0 ] || { log "B3 $r: no pool fits; one process stays"; continue; }
    gate nrisof3-${r%%__*}
    unit nrisof3-${r%%__*} /usr/bin/env NRISO_FULL=1 NRISO_POOL=$n NRISO_OUT=$NRISO_OUT NRISO_MD=$NRISO_MD $(pyenv b3) -u namerts_isolation.py b3 $r
    commit research/v2/results/namerts_isolation_full.json "namerts_isolation_full.json: NameRTS isolated, B3 $r (pool $n)"
  done
  report "B1, B1b and B3"
  touch $OV/nriso_full_b3.done
fi
touch $OV/nriso_full.done
alert "NRISO FULL: done (B1, B1b, B3); held-out waits for the user; results/NAMERTS_ISOLATION_FULL.md"
