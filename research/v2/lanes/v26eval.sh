#!/bin/bash
# v26eval.sh ARGS...: one v26_eval.py run on the side slice (CPU 5, 2G, idle), logged to v26eval.log
L=~/proviso-logs/v26eval.log; u=v26eval-$(echo "$*" | tr ' ' '-'); t0=$(date -u '+%F %T')
systemctl --user reset-failed $u 2>/dev/null
echo "$(date -u +%FT%TZ) v26eval $* start" >> $L
systemd-run --user --wait --collect --quiet --unit=$u --slice=app-side.slice -p MemoryMax=2G -p MemorySwapMax=0 \
  -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p CPUQuota=100% \
  -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$HOME/devmap-v26/research/v2 \
  -E PROVISO_WORK=$HOME/proviso-work/v2 -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin \
  $HOME/proviso-work/venv-v26/bin/python v26_eval.py "$@"
rc=$?; k=$(journalctl --user -u $u --since "$t0" --no-pager 2>/dev/null | grep -cE 'oom-kill|code=killed')
echo "$(date -u +%FT%TZ) v26eval $* exit $rc kill $k" >> $L
