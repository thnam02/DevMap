#!/bin/bash
# cloud/wb_cloud.sh (cloud, user 2026-12-21, tool freeze lifted for one round, ITEM 1): the replay (evidence c) of branch
# perf/warm-base on the projects whose design audit ran on the cloud, as jobs of kind audit (cloud/cjob.sh), one unit per
# project. The branch's src is rsynced from the PC to $H/proviso-warm/src (WARM_SRC). Output:
# results/cloud/warm_base/BENCH-PROJECT/{results,work}, pulled to the PC. Never the same project on the PC.
H=/home/thnam; V=$H/proviso-dev/research/v2; W=$H/proviso-work/v2; T=$V/results/cloud/warm_base
PY=$H/proviso-work/venv-v26/bin/python; SC=${WARM_SRC_COMMIT:?}
UNITS="b1:sympy b1:xarray b1:dask b1:sqlalchemy b1b:pydata__xarray b3:pydata__xarray b1b:sympy__sympy b3:sympy__sympy
b1b:sphinx-doc__sphinx b3:sphinx-doc__sphinx b1b:mwaskom__seaborn b3:mwaskom__seaborn b1b:pytest-dev__pytest b3:pytest-dev__pytest"
for u in $UNITS; do b=${u%%:*}; p=${u#*:}; key=wb-$b-$p; out=$T/$b-$p; mkdir -p $out
  case "$p" in sympy|sympy__sympy|xarray|pydata__xarray|dask|sqlalchemy) res=8;; *) res=4;; esac
  # SWE environments: every B1b and B3 unit runs in the copy root (cloud/envcopy.sh). (2026-12-21 10:50Z) a NameRTS job
  # frozen by memguard keeps its environment's lock in the first root: wb-b1b-sphinx waited on it from 10:12Z
  wk=; [ $b != b1 ] && [ -d $H/proviso-work/v2-swecopy2 ] && wk=PROVISO_WORK=$H/proviso-work/v2-swecopy2
  [ -n "${WB_ONLY:-}" ] && { case " $WB_ONLY " in *" $b:$p "*) ;; *) continue;; esac; }
  bash $V/cloud/cjob.sh $key $res 2 audit /usr/bin/env $wk WB_OUT=$out WB_TREE=wbc WARM_SRC=$H/proviso-warm/src \
    WARM_SRC_COMMIT=$SC V26E_TEST_OUT=$W/warm_base/te-test-out-$b-$p RESCORE_RESULTS=$V/results \
    $PY -u $V/warm_replay.py $b $p &
  sleep 20
done
wait
