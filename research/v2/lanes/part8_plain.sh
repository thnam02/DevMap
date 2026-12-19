#!/bin/bash
# part8_plain.sh (user, 2026-12-19): in a Track F hold between projects (overnight/trackf.hold, trackf_block.sh),
# Part 1 with the plain reference only (PART8_PLAIN=1), then Part 2, on the side slice, stored rows only. At most 60
# minutes from the hold taking effect: then this lane stops its own unit and removes the hold, so Track F resumes.
LOG=$HOME/proviso-logs/part8.log
OV=$HOME/proviso-work/v2/overnight
PY=$HOME/proviso-work/venv-stats/bin/python
say() { echo "$(date -u +%FT%TZ) part8_plain: $*" >> $LOG; }
trackf_busy() { systemctl --user list-units --type=service --state=active --no-legend 'trackf-*' | grep -q trackf-; }
say "waiting for the hold to take effect (block end, no trackf unit)"
until [ -e $OV/trackf.hold ] && ! trackf_busy && tail -n 3 $HOME/proviso-logs/trackf.log | grep -q 'held before block'; do
  [ -e $OV/trackf.hold ] || { say "hold removed before it took effect: nothing run"; exit 1; }
  sleep 15
done
T0=$(date +%s); DL=$((T0 + 3600))
say "hold in effect; deadline $(date -u -d @$DL +%H:%MZ)"
step() {
  local left=$((DL - $(date +%s)))
  [ $left -gt 30 ] || { say "step $1 skipped: deadline"; return 1; }
  say "step $1 start (${left}s left)"
  systemctl --user reset-failed part8-$1 2>/dev/null
  timeout $left systemd-run --user --wait --collect --quiet --unit=part8-$1 --slice=app-side.slice -p MemoryMax=2G \
    -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p MemorySwapMax=0 -p CPUQuota=100% \
    -p WorkingDirectory=$HOME/proviso-dev/research/v2 -E PROVISO_WORK=$HOME/proviso-work/v2 -E HOME=$HOME -E PART8_PLAIN=1 \
    -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -p StandardOutput=append:$LOG -p StandardError=append:$LOG \
    $PY "${@:2}"
  local rc=$?
  if systemctl --user is-active -q part8-$1; then systemctl --user stop part8-$1; say "step $1 stopped at the deadline"; fi
  say "step $1 exit $rc"
}
step plain-affected stats_affected.py write
step plain-causes-run stats_causes.py run
step plain-causes-write stats_causes.py write
step plain-affected2 stats_affected.py write
for u in $(systemctl --user list-units --state=active --no-legend 'part8-*' | awk '{print $1}'); do systemctl --user stop $u; done
rm -f $OV/trackf.hold
say "PART8 PLAIN DONE; hold removed, Track F resumes"
