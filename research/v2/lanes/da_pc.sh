#!/bin/bash
# lanes/da_pc.sh (user, 2026-12-21; PLAN.md 9f): the design audit's traced pass (design_audit.py) of the projects whose
# trace ran on the PC, one unit per bench and project, on the side slice (CPU 5, idle, nice 19, 2G) between timing
# blocks: before each unit it waits while a timing block runs or waits to start (as lanes/statedeps_loop.sh). The
# user's order: datasette, sqlglot, loguru, pylint (B1b, B3), flask (B1b, B3) first, then the rest.
W=$HOME/proviso-work/v2; V=$HOME/proviso-dev/research/v2; OV=$W/overnight; L=$HOME/proviso-logs/design_audit.log
PY=$HOME/proviso-work/venv-v26/bin/python; NW="bash $V/lanes/nw_note.sh"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
say() { echo "$(date -u +%FT%TZ) da_pc: $*" >> $L; }
quiet() {
  pgrep -f 'lanes/trackf_(rerec|block|gate2|gate3)\.sh' >/dev/null && return 1
  systemctl --user list-units --type=service --state=active,activating --no-legend 'trackf-*' 'trackfchk-*' 'trpc-*' | grep -q . && return 1
  ( flock -n 9 ) 9>>$OV/main_rerun.lock || return 1
  return 0
}
UNITS=${*:-"b1:datasette b1:sqlglot b1:loguru b1b:pylint-dev__pylint b3:pylint-dev__pylint b1b:pallets__flask b3:pallets__flask b1:pvlib b1:pygments b1:pylint b1:seaborn b1:sphinx"}
say "start: $UNITS"
for x in $UNITS; do
  b=${x%%:*}; p=${x#*:}; u=da-$b-$(echo $p | tr '_.' '--')
  said=; until quiet; do [ -z "$said" ] && { say "waiting: timing block"; said=1; }; sleep 120; done
  systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app-side.slice -p MemoryMax=2G -p MemorySwapMax=0 \
    -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p LimitNOFILE=65536 \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$PATH -E DA_TREE=dapc $PY -u design_audit.py $b $p
  rc=$?; say "$b $p exit $rc"; [ $rc = 0 ] || $NW "design_audit $b $p exit $rc"
done
say "finished"; $NW "design_audit PC units finished"
