#!/bin/bash
# cloud/equiv_one.sh BENCH PROJECT (cloud, user 2026-12-20): one equivalence check in a job slot (cloud/slot.sh: 8 jobs,
# 15 GiB free + 8 GiB for the check). Held-out: the offline namespaces are probed first (cloud/netns_probe.py); if
# either reaches the network the check does not run. Writes ~/cloud-logs/equiv-BENCH-PROJECT.{log,exit}.
b=$1; p=$2; H=/home/thnam; V=$H/proviso-dev/research/v2; L=$H/cloud-logs; PY=$H/proviso-work/venv-v26/bin/python
export HOME=$H PROVISO_WORK=$H/proviso-work/v2 PROVISO_MACHINE=cloud PATH=$H/.local/bin:/usr/local/bin:/usr/bin:/bin
mkdir -p $L; rm -f $L/equiv-$b-$p.exit
cd $V
if [ $b = heldout ] && ! $PY cloud/netns_probe.py > $L/netns_probe-$b-$p.log 2>&1; then
  echo "netns" > $L/equiv-$b-$p.exit; exit 1
fi
exec 9>/tmp/cloudslot.lock; flock 9
bash $V/cloud/slot.sh 8 1 equiv equiv-$b-$p; trap "rm -f /tmp/cloudjobs/equiv-$b-$p" EXIT
$PY cloud/equiv.py run $b $p > $L/equiv-$b-$p.log 2>&1 &
r=$!; sleep 10; flock -u 9; exec 9>&-
wait $r; echo $? > $L/equiv-$b-$p.exit
