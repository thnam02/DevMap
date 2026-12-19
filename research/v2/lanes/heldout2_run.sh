#!/bin/bash
# heldout2_run.sh (user, 2026-12-19): heldout2_select.py walk on the side slice, after stats_profile.py, giving way to
# every other side job (heldout2_select._busy2) and never during a Track F block. Preparation only: no tool runs.
LOG=$HOME/proviso-logs/heldout2.log
while tmux has-session -t =profile 2>/dev/null || systemctl --user is-active -q v26-profile; do sleep 60; done
while pgrep -f trackf_block.sh > /dev/null; do sleep 60; done
echo "$(date -u +%FT%TZ) heldout2 walk start" >> $LOG
systemctl --user reset-failed heldout2-probe 2>/dev/null
systemd-run --user --wait --collect --quiet --unit=heldout2-probe --slice=app-side.slice -p MemoryMax=2G -p AllowedCPUs=5 \
  -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p MemorySwapMax=0 -p CPUQuota=100% \
  -p WorkingDirectory=$HOME/proviso-dev/research/v2 -E PROVISO_WORK=$HOME/proviso-work/v2 -E HOME=$HOME \
  -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -p StandardOutput=append:$LOG -p StandardError=append:$LOG \
  /usr/bin/python3 heldout2_select.py walk
echo "$(date -u +%FT%TZ) heldout2 walk exit $?" >> $LOG
