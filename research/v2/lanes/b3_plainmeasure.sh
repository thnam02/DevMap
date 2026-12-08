#!/bin/bash
# (user, 2026-12-08) B3 sympy plain-run-only measurement: the first instance of each sympy version in SYMPY_ORDER.json
# (sympy 1.9's, sympy-22005, was measured already: over 3600 s), install plus the plain run at the base, 3600 s limit,
# nothing else. Up to three at a time on the idle CPUs 9, 10, 11, one CPU each; a unit per run (MemoryMax 4 GB, no swap,
# OOMScoreAdjust 800 as B3, nice 10). A run starts only when B3's fit rule allows it (b3_start.py, user 2026-12-06:
# MemAvailable above 8192 MB at three checks in a row a minute apart) and b3.Guard lets it (checked in the script). Rows: results/b3/measure_sympy/plain.jsonl (not the report's).
exec </dev/null
DEV=~/proviso-dev; W=~/proviso-work/v2; WT=~/devmap-v251-b3; LOG=~/proviso-logs/b3_plainmeasure.log
OL=~/proviso-logs/overnight.log
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin   # as resume_all.sh (uv is in ~/.local/bin)
say() { echo "$(date -u +%FT%TZ) B3 SYMPY PLAIN: $*" | tee -a $OL >> $LOG; }
rsync -a --exclude results/ --exclude __pycache__/ $DEV/research/v2/ $WT/research/v2/
cd $WT
# (user, 2026-12-08, second decision) with argument "noslow": every version's first instance (1.9 included), plain run
# with B1's noslow setting; without it (the first measurement), the full suite for every version but 1.9.
SET=${1:-full}
if [ "$SET" = noslow ]; then F='{print $2}'; else F='$1 != "1.9" {print $2}'; fi
mapfile -t Q < <(RESCORE_RESULTS=$DEV/research/v2/results PROVISO_WORK=$W $W/../venv/bin/python research/v2/b3_plain_measure.py versions | awk "$F")
say "start ($SET): ${#Q[@]} instances (${Q[*]}) on CPUs 9,10,11"
lanes_mb() {
  local b=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service s=0 v
  for sl in app.slice app-side.slice; do v=$(cat $b/$sl/memory.current 2>/dev/null || echo 0); s=$((s + v)); done
  echo $((s / 1048576))
}
avail() { awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo; }
fits() { local k; for k in 1 2 3; do [ $(avail) -gt 8192 ] || return 1; [ $k = 3 ] || sleep 60; done; }
declare -A PID
start_one() {   # CPU INSTANCE
  local cpu=$1 inst=$2
  ( systemd-run --user --wait --collect --unit=b3pm-$cpu --slice=app.slice -p MemoryMax=4G -p MemorySwapMax=0 \
      -p CPUQuota=100% -p Nice=10 -p OOMScoreAdjust=800 -p OOMPolicy=continue -p LimitNOFILE=65536 \
      -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$WT -E PROVISO_WORK=$W -E RESCORE_RESULTS=$DEV/research/v2/results \
      -E PROVISO_TEST_TIMEOUT=3600 -E HOME=$HOME -E "PATH=$PATH" \
      /usr/bin/taskset -c $cpu $W/../venv/bin/python -u research/v2/b3_plain_measure.py run $inst $cpu $SET >> $LOG 2>&1
    echo "$(date -u +%FT%TZ) B3 SYMPY PLAIN: unit b3pm-$cpu ($inst) ended, exit $?" | tee -a $OL >> $LOG ) &
  PID[$cpu]=$!
  say "$inst ($SET) started on CPU $cpu (lanes $(lanes_mb) MB, MemAvailable $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) MB)"
}
i=0
while [ $i -lt ${#Q[@]} ] || [ -n "$(jobs -rp)" ]; do
  for cpu in 9 10 11; do
    [ $i -lt ${#Q[@]} ] || break
    if [ -z "${PID[$cpu]:-}" ] || ! kill -0 ${PID[$cpu]} 2>/dev/null; then
      if fits; then start_one $cpu ${Q[$i]}; i=$((i + 1)); HELD=; sleep 20
      else [ -n "$HELD" ] || say "fit check holds the next start (MemAvailable $(avail) MB, not above 8192 MB at 3 checks a minute apart); waiting"; HELD=1; fi
    fi
  done
  sleep 30
done
wait
say "all done ($SET)"
