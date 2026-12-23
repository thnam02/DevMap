#!/bin/bash
# cloud/equiv_one.sh BENCH PROJECT (cloud, user 2026-12-20): one equivalence check in a job slot (cloud/slot.sh: 8 jobs,
# 15 GiB free + 8 GiB for the check). Held-out: the offline namespaces are probed first (cloud/netns_probe.py); if
# either reaches the network the check does not run. Writes ~/cloud-logs/equiv-BENCH-PROJECT.{log,exit}.
b=$1; p=$2; H=/home/thnam; V=$H/proviso-dev/research/v2; L=$H/cloud-logs; PY=$H/proviso-work/venv-v26/bin/python
export PROVISO_TEST_TIMEOUT=${PROVISO_TEST_TIMEOUT:-3600} HOME=$H PROVISO_WORK=$H/proviso-work/v2 PROVISO_MACHINE=cloud PATH=$H/.local/bin:/usr/local/bin:/usr/bin:/bin
mkdir -p $L; rm -f $L/equiv-$b-$p.exit
# (user, 2026-12-21) the open-file limit of the PC's B1 units (the 1024 default stopped datasette's suite)
ulimit -n 65536
# (user, 2026-12-21) per-project Python overrides (PROVISO_PY_<PROJECT>: the PC's build in a copy of a shared venv)
[ -f /home/thnam/cloud-queue/py_override.env ] && set -a && . /home/thnam/cloud-queue/py_override.env && set +a
cd $V
if [ $b = heldout ] && ! $PY cloud/netns_probe.py > $L/netns_probe-$b-$p.log 2>&1; then
  echo "netns" > $L/equiv-$b-$p.exit; exit 1
fi
bash $V/cloud/slot.sh 8 ${EQUIV_CPUS:-1} equiv equiv-$b-$p;   # EQUIV_CPUS (2026-12-21): CPUs declared (dask: alone)
  trap "rm -f /tmp/cloudjobs/equiv-$b-$p" EXIT
# (2026-12-20) B1 xarray runs with B1_BIND_CORE on the PC (each worker and its pytest on one CPU); unbound, its suite
# crashed in libhdf5 (SIGSEGV, 0 outcomes) on the cloud. EQUIV_CPU=N runs the check on CPU N, as the PC's B1 run does.
if [ -n "${EQUIV_CPU:-}" ]; then taskset -c $EQUIV_CPU $PY cloud/equiv.py run $b $p > $L/equiv-$b-$p.log 2>&1 &
elif [ -s $H/cloud-queue/unit_props/$p ]; then   # (2026-12-20) the project's unit properties (sqlglot: PC CPUs, memory)
  # (2026-12-23, user: dask's check on the c2d machine) EQUIV_AFFINITY=LIST replaces the props file's CPUAffinity: its 0-11
  # are now cores of the long step-4 runs; 12 CPUs of the shared zone give the PC's CPU count (TOOL_ADJUSTMENTS.md)
  PROPS=$(cat $H/cloud-queue/unit_props/$p); [ -n "${EQUIV_AFFINITY:-}" ] && PROPS=$(sed "s/CPUAffinity=[^ ]*/CPUAffinity=$EQUIV_AFFINITY/" <<< "$PROPS")
  systemd-run --user --wait --pipe --quiet --collect $PROPS -p LimitNOFILE=65536 -p WorkingDirectory=$V \
    -E HOME=$H -E PATH=$PATH -E PROVISO_WORK=$PROVISO_WORK -E PROVISO_MACHINE=cloud -E PROVISO_TEST_TIMEOUT=$PROVISO_TEST_TIMEOUT \
    $PY cloud/equiv.py run $b $p > $L/equiv-$b-$p.log 2>&1 &
else $PY cloud/equiv.py run $b $p > $L/equiv-$b-$p.log 2>&1 &
fi
r=$!
wait $r; echo $? > $L/equiv-$b-$p.exit
