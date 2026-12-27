#!/bin/bash
# part8_run.sh (user, 2026-12-19): PLAN.md section 8 (stored data only) on the side slice, after Track F ends
# (after_tag.done, no trackf unit): Part 3, Part 2, then Part 1's fair recomputation and every write. Never during a
# Track F block: each step waits for one to end. No tool or test runs.
LOG=$HOME/proviso-logs/part8.log
OV=$HOME/proviso-work/v2/overnight
PY=$HOME/proviso-work/venv-stats/bin/python
say() { echo "$(date -u +%FT%TZ) $*" >> $LOG; }
trackf_busy() { systemctl --user list-units --type=service --state=active --no-legend 'trackf-*' | grep -q trackf-; }
say "part8 waiting for Track F to end (after_tag.done)"
while [ ! -e $OV/after_tag.done ] || trackf_busy; do sleep 120; done
step() {
  while trackf_busy; do sleep 120; done
  say "step $1 start"
  systemctl --user reset-failed part8-$1 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=part8-$1 --slice=app-side.slice -p MemoryMax=2G -p AllowedCPUs=5 \
    -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p MemorySwapMax=0 -p CPUQuota=100% \
    -p WorkingDirectory=$HOME/proviso-dev/research/v2 -E PROVISO_WORK=$HOME/proviso-work/v2 -E HOME=$HOME \
    -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -p StandardOutput=append:$LOG -p StandardError=append:$LOG \
    $PY "${@:2}"
  say "step $1 exit $?"
}
step nrpub-run stats_nrpub.py run
step nrpub-write stats_nrpub.py write
step causes-run stats_causes.py run
step causes-write stats_causes.py write
step affected-fair stats_affected.py fair
step affected-write stats_affected.py write
say "PART8 DONE"
