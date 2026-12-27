#!/bin/bash
# v26e.sh SLICE ARGS...: one Track E run (v26_rerun.py ARGS) from the tagged worktree, logged to v26rerun.log.
# SLICE side: CPU 5, 2G, idle (as Track C); main: 6G (the approved cap), one CPU, normal priority.
S=$1; shift
L=~/proviso-logs/v26rerun.log; u=v26e-$(echo "$*" | tr ' ' '-'); t0=$(date -u '+%F %T')
case $S in
  side) P="--slice=app-side.slice -p MemoryMax=2G -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle" ;;
  main) P="-p MemoryMax=6G" ;;
  *) echo "v26e.sh: side or main"; exit 2 ;;
esac
systemctl --user reset-failed $u 2>/dev/null
echo "$(date -u +%FT%TZ) v26e $S $* start" >> $L
systemd-run --user --wait --collect --quiet --unit=$u $P -p MemorySwapMax=0 -p CPUQuota=100% \
  -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$HOME/devmap-v26/research/v2 \
  -E PROVISO_WORK=$HOME/proviso-work/v2 -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
  $HOME/proviso-work/venv-v26/bin/python v26_rerun.py "$@"
rc=$?; k=$(journalctl --user -u $u --since "$t0" --no-pager 2>/dev/null | grep -cE 'oom-kill|code=killed')
echo "$(date -u +%FT%TZ) v26e $S $* exit $rc kill $k" >> $L
exit $rc
