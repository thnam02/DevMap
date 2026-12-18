#!/bin/bash
# pylint_rescore.sh (user, 2026-12-18): pylint_rescore.py run, then check, in the regen root (src proviso-v2.5.1) on
# the side slice, in the environment the B1 pylint redo ran in (as regen_lane.sh: $NB/pylint with NameRTS deps 3.13;
# no other tool is run). Alerts "PYLINT RESCORE" with the check's result; apply is not run here.
W=$HOME/proviso-work/v2; ROOT=$W/regen-root/research/v2; DEV=$HOME/proviso-dev/research/v2
A=$HOME/proviso-logs/nightwatch.alerts; O=$HOME/proviso-logs/pylint_rescore.log
say() { echo "$(date -u +%FT%TZ) PYLINT RESCORE: $*" | tee -a $A >> $O; }
run() {   # unit, step
  systemctl --user reset-failed $1 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$1 --slice=app-side.slice -p MemoryMax=2G -p MemorySwapMax=0 \
    -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p WorkingDirectory=$ROOT \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PROVISO_WORKERS=1 -E PROVISO_TAG=proviso-v2.5.1 \
    -E NAMERTS_HOME=$W/NameRTS -E TDAD_SRC=$W/TDAD/tdad/src -E NAMERTS_WORKERS=1 -E NAMERTS_DEPS=$W/nr-deps-3.13 \
    -E RESCORE_RESULTS=$DEV/results -E B1_OUT=$DEV/results/b1 -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
    -p StandardOutput=append:$O -p StandardError=append:$O $W/nrbench-venvs/pylint/bin/python pylint_rescore.py $2
}
say "run starts"
run pylint-rescore-run run; rc=$?
[ $rc = 0 ] || { say "run exit $rc; check not run"; exit 1; }
run pylint-rescore-check check; rc=$?
say "check done (exit $rc): $(grep -E '^rows [0-9]+ entries' $O | tail -1)"
