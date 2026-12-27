#!/bin/bash
# cloud/wb_cloud_moved.sh (user 2026-12-21 ~11:00Z: "move any PC job that writes heavily to the cloud"): the rest of the
# PC's warm-base replay lane (lanes/wb_pc.sh wrote ~105 MB/min to the WSL disk on C:), as cloud jobs of kind audit, one
# unit per project, same script and branch src as cloud/wb_cloud.sh. B1 seaborn: only the pairs without a PC row
# (WB_IDS, 12-character ids, from the PC). Held-out stays on the PC (its selections run in the PC's network namespace).
# B1b and B3 units run in the environment copy root. Never the same pair in both places.
H=/home/thnam; V=$H/proviso-dev/research/v2; W=$H/proviso-work/v2; T=$V/results/cloud/warm_base
PY=$H/proviso-work/venv-v26/bin/python; SC=${WARM_SRC_COMMIT:?}; SEABORN_IDS=${SEABORN_IDS:?}
UNITS="b1:seaborn b1:sphinx b1:pylint b1b:pylint-dev__pylint b3:pylint-dev__pylint b1b:pallets__flask b3:pallets__flask"
for u in $UNITS; do b=${u%%:*}; p=${u#*:}; key=wb-$b-$p; out=$T/$b-$p; mkdir -p $out
  wk=; [ $b != b1 ] && wk=PROVISO_WORK=$H/proviso-work/v2-swecopy2
  ids=; [ $u = b1:seaborn ] && ids=WB_IDS=$SEABORN_IDS
  bash $V/cloud/cjob.sh $key 4 2 audit /usr/bin/env $wk $ids WB_OUT=$out WB_TREE=wbc WARM_SRC=$H/proviso-warm/src \
    WARM_SRC_COMMIT=$SC V26E_TEST_OUT=$W/warm_base/te-test-out-$b-$p RESCORE_RESULTS=$V/results \
    $PY -u $V/warm_replay.py $b $p &
  sleep 20
done
wait
