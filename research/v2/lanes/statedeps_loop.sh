#!/bin/bash
# statedeps_loop.sh smoke|all|overhead|variants|profile (user, 2026-12-21; PLAN.md 12): the shared-state prototype's cases, one unit per
# case (statedeps_run.py one STAGE CASE), on the side slice (CPU 5, idle, nice 19, 2G, as the side trace units). Before
# each unit it waits while a timing block runs or waits to start (trackf-*/trackfchk-* active, or main_rerun.lock held)
# and while a PC trace unit runs (trpc-*: the trace comes first). A unit in progress is not stopped. The PC only; never
# the cloud. overhead: statedeps_run.py overhead for B1 sphinx, sphinx-doc__sphinx, sympy__sympy, one unit each.
W=$HOME/proviso-work/v2; V=$HOME/proviso-dev/research/v2; OV=$W/overnight; L=$HOME/proviso-logs/statedeps.log
PY=$HOME/proviso-work/venv-v26/bin/python; NW="bash $V/lanes/nw_note.sh"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
say() { echo "$(date -u +%FT%TZ) statedeps_loop: $*" >> $L; }
quiet() {
  # (2026-12-20 17:35Z) a Track F lane that is pausing loops before its block (the lock not yet taken) counts too
  pgrep -f 'lanes/trackf_(rerec|block|gate2|gate3)\.sh' >/dev/null && return 1
  systemctl --user list-units --type=service --state=active,activating --no-legend 'trackf-*' 'trackfchk-*' 'trpc-*' | grep -q . && return 1
  ( flock -n 9 ) 9>>$OV/main_rerun.lock || return 1
  return 0
}
unit() {   # unit NAME ARGS...
  local u=$1; shift
  local said=
  until quiet; do [ -z "$said" ] && { say "waiting: timing block or PC trace unit"; said=1; }; sleep 120; done
  systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app-side.slice -p MemoryMax=2G -p MemorySwapMax=0 \
    -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p LimitNOFILE=65536 \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$PATH "$@"
}
stage=$1; n=0
say "start $stage"
if [ "$stage" = variants ]; then
  # (user, 2026-12-21; PLAN.md 12a) diagnostic and variants V1-V4 from the smoke recordings: no test run
  unit sd-variants $PY -u statedeps_variants.py; rc=$?; say "variants exit $rc"; $NW "statedeps variants exit $rc"; exit $rc
fi
if [ "$stage" = profile ]; then
  # (user, 2026-12-21; PLAN.md 12a D) one profiling run of smoke case 2: recorder alone, then touched with sdprof.py
  unit sd-profile $PY -u statedeps_profile.py; rc=$?; say "profile exit $rc"; $NW "statedeps profile exit $rc"; exit $rc
fi
if [ "$stage" = overhead ]; then
  for p in sphinx sphinx-doc__sphinx sympy__sympy; do
    unit sd-overhead-$p $PY -u statedeps_run.py overhead $p; say "overhead $p exit $?"
  done
else
  for c in $(cd $V && $PY statedeps_run.py list $stage); do
    n=$((n + 1)); unit sd-$stage-$n $PY -u statedeps_run.py one $stage "$c"; rc=$?
    say "case $c exit $rc"; [ $rc = 0 ] || $NW "statedeps $stage: case $c exit $rc"
  done
fi
say "finished $stage"; $NW "statedeps $stage finished (results/statedeps/rows.jsonl)"
