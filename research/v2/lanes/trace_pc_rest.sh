#!/bin/bash
# trace_pc_rest.sh side|main (user, 2026-12-20: projects whose cloud check did not pass stay on the PC): the shared
# trace's units that the PC still owes, as trace10_run.sh runs them (side: CPU 5, idle, 2G; main: 6G), one at a time
# per slice. side: B1b and B3 flask and pylint (the side step of 10:23Z failed for every B1b/B3 unit: trace10.py could
# not import cloud_moved; fixed since). main: B1 dask (its cloud check timed out at 3,600 s) and B1 sqlalchemy (its
# check differed: SQLite 3.54.1 on the PC, 3.55.0 on the cloud). B1 xarray is not here: its check runs again on the
# cloud (bound to one CPU); it is traced where that check sends it. trace10.py skips a project moved to the cloud.
W=$HOME/proviso-work/v2; V=$HOME/proviso-dev/research/v2; L=$HOME/proviso-logs/trace10.log
PY=$HOME/proviso-work/venv-v26/bin/python; NW="bash $V/lanes/nw_note.sh"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
say() { echo "$(date -u +%FT%TZ) trace_pc_rest: $*" >> $L; }
unit() {   # unit WHERE NAME ARGS...
  local where=$1 u=$2; shift 2
  local P="--slice=app-side.slice -p MemoryMax=2G -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle"
  [ $where = main ] && P="-p MemoryMax=6G"
  while systemctl --user list-units --type=service --state=active --no-legend 'trackf-*' 'trackfchk-*' | grep -q .; do sleep 120; done
  systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u $P -p MemorySwapMax=0 -p CPUQuota=100% \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$PATH "$@"
}
case $1 in
  side) units="b1b pallets__flask|b1b pylint-dev__pylint|b3 pallets__flask|b3 pylint-dev__pylint" ;;
  main) units="b1 dask|b1 sqlalchemy" ;;
  *) echo "side|main"; exit 2 ;;
esac
IFS='|' read -r -a list <<< "$units"   # (the loop body runs with the default IFS: the unit's properties are split on spaces)
for x in "${list[@]}"; do
  read -r b p <<< "$x"
  [ -e $W/overnight/trace10.$b.$p.done ] && { say "$1 unit $b $p: done before"; continue; }
  say "$1 unit $b $p"
  unit $1 trpc-$b-${p%%_*} $PY -u trace10.py $b $p; rc=$?
  say "$1 unit $b $p exit $rc"; $NW "trace_pc_rest $1 unit $b $p exit $rc"
  [ $rc = 0 ] && touch $W/overnight/trace10.$b.$p.done
done
say "$1 finished"
