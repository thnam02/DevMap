#!/bin/bash
# nriso_hold.sh (user, 2026-12-19, urgent): in a Track F hold between projects (overnight/trackf.hold), NameRTS's
# isolation rerun for B1 sphinx, then B1 sqlglot, exactly as nriso_full.sh builds it (own pool, main slice 16 GB, full
# selected sets stored, one-process rows kept). Nothing else runs in the hold. After each project: commit the
# isolation file, nriso_quick.py's report for it. sphinx not done 3.5 h after the hold starts: said, and it goes on.
# sqlglot is skipped if it would take the hold past 5 h (its estimate: 52 pairs x 135 s, the 12-07 measurement's
# wall time per pair). Then the pooled B1 figures (stored rows), and the hold is removed.
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; V=$DEV/research/v2; RES=$V/results; B=$HOME/proviso-logs
LOG=$B/nriso_hold.log; OV=$W/overnight; SQ=$HOME/proviso-work/venv/bin/python; PS=$HOME/proviso-work/venv-stats/bin/python
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
export NRISO_OUT=$RES/namerts_isolation_full.json NRISO_MD=$RES/NAMERTS_ISOLATION_FULL.md
say() { echo "$(date -u +%FT%TZ) nriso_hold: $*" >> $LOG; }
trackf_busy() { systemctl --user list-units --type=service --state=active --no-legend 'trackf-*' | grep -q trackf-; }
pyenv() {   # as nriso_full.sh
  case $1 in
    sqlglot|pygments) echo "/usr/bin/env -u NAMERTS_DEPS NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $HOME/proviso-work/venv/bin/python" ;;
    *) echo "/usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.13 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/nrbench-venvs/$1/bin/python" ;;
  esac
}
NOTE="full isolation rerun in a Track F hold (user, 2026-12-19, urgent); nothing else ran in the hold"
commit() { cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }; cd $V; }
side() {   # side UNIT ARGS: a stored-data step on the side slice
  systemctl --user reset-failed $1 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$1 --slice=app-side.slice -p MemoryMax=2G -p AllowedCPUs=5 \
    -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p MemorySwapMax=0 \
    -p WorkingDirectory=$V -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$PATH \
    -p StandardOutput=append:$LOG -p StandardError=append:$LOG $PS "${@:2}"
  say "$1 exit $?"
}
say "waiting for the hold to take effect"
until [ -e $OV/trackf.hold ] && ! trackf_busy && tail -n 3 $B/trackf.log | grep -q 'held before block'; do
  [ -e $OV/trackf.hold ] || { say "hold removed before it took effect: nothing run"; exit 1; }
  sleep 15
done
T0=$(date +%s)
say "NRISO HOLD: hold in effect; 3.5 h mark $(date -u -d @$((T0 + 12600)) +%H:%MZ), 5 h mark $(date -u -d @$((T0 + 18000)) +%H:%MZ)"
( sleep 12600; systemctl --user is-active -q nrisoh-sphinx && say "NRISO HOLD: sphinx not finished 3.5 h after the hold started; it goes on" ) &
exec 8>>$OV/main_rerun.lock
cd $V
done_p=""
for p in sphinx sqlglot; do
  el=$(( $(date +%s) - T0 ))
  if [ $p = sqlglot ] && [ $((el + 52 * 135)) -gt 18000 ]; then
    say "NRISO HOLD: sqlglot skipped: $((el / 60)) min elapsed + about $((52 * 135 / 60)) min would pass 5 h"; continue
  fi
  n=$(cd $V && PROVISO_WORK=$W $SQ namerts_isolation.py fit-n $p 2>>$LOG | tail -1)
  [ -n "$n" ] && [ "$n" != 0 ] || { say "NRISO HOLD: $p: no pool fits; skipped"; continue; }
  while [ $(awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo) -lt 18432 ]; do sleep 30; done
  flock 8
  say "NRISO HOLD: $p starts (pool $n; MemAvailable $(awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo) MB)"
  systemctl --user reset-failed nrisoh-$p 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=nrisoh-$p --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 \
    -p CPUQuota=1200% -p Nice=10 -p OOMScoreAdjust=950 -p OOMPolicy=continue -p LimitNOFILE=65536 \
    -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E HOME=$HOME -E PATH=$PATH -E PROVISO_TAG=proviso-v2.5.1 \
    -E "NRISO_TIMING_NOTE=$NOTE" /usr/bin/env NRISO_FULL=1 NRISO_POOL=$n NRISO_OUT=$NRISO_OUT NRISO_MD=$NRISO_MD \
    $(pyenv $p) -u namerts_isolation.py b1 $p
  rc=$?; flock -u 8
  say "NRISO HOLD: $p exit $rc after $(( ($(date +%s) - T0) / 60 )) min of the hold"
  commit research/v2/results/namerts_isolation_full.json "namerts_isolation_full.json: NameRTS isolated, B1 $p, every pair (pool $n; in a Track F hold)"
  side nrisoq-$p nriso_quick.py project $p
  P=$(echo $p | tr a-z A-Z)
  commit research/v2/results/stats/nriso_$p.json "nriso_$p.json: NameRTS isolated against one process, B1 $p"
  commit research/v2/results/stats/NRISO_$P.md "NRISO_$P.md: NameRTS isolated against one process, B1 $p"
  say "NRISO HOLD REPORT $p ready: results/stats/NRISO_$P.md"
  done_p="$done_p $p"
done
side nrisoq-pooled nriso_quick.py pooled datasette loguru pvlib $done_p
commit research/v2/results/stats/nriso_pooled.json "nriso_pooled.json: B1 pooled NameRTS, isolated rows for datasette loguru pvlib$done_p"
commit research/v2/results/stats/NRISO_POOLED.md "NRISO_POOLED.md: B1 pooled NameRTS, partly isolated"
rm -f $OV/trackf.hold
say "NRISO HOLD DONE: hold removed after $(( ($(date +%s) - T0) / 60 )) min; Track F resumes (isolated:$done_p)"
