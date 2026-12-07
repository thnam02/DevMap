#!/bin/bash
# b3_odredo.sh (user, 2026-12-07): reruns, alone at the base, the pylint files whose B3 broken tests were "not run alone"
# (parametrised ids holding the tree path; orderdep.py _tree_norm), as one b3-orderdep unit like b3_orderdep.sh, then
# orderdep.py write. Lines: overnight.log "B3 ORDERDEP".
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results; WT=$HOME/devmap-v251-b3; LG=$HOME/proviso-logs
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $LG/resume.log >> $LG/overnight.log; }
cpus() { local b; b=$(cat $W/overnight/b3.cpus.b3 2>/dev/null || echo 3,6); echo 0,1,2,3,4,5 | tr ',' '\n' | grep -vxF -f <(echo $b | tr ',' '\n') | paste -sd,; }
rsync -a --exclude results/ --exclude __pycache__/ $DEV/research/v2/ $WT/research/v2/
repo=pylint-dev__pylint; u=b3-orderdep; systemctl --user reset-failed $u 2>/dev/null; c=$(cpus); t0=$(date +%s)
say "B3 ORDERDEP redo starts: $repo files with tests not run alone (tree path in the ids), on CPUs $c"
systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=3G -p MemorySwapMax=0 \
  -p CPUQuota=100% -p Nice=15 -p OOMScoreAdjust=850 -p OOMPolicy=continue -p LimitNOFILE=65536 \
  -p StandardOutput=append:$LG/b3_orderdep.log -p StandardError=append:$LG/b3_orderdep.log -p WorkingDirectory=$WT \
  -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E B3_OUT=$RES/b3 -E SIDE_HOLD_EXEMPT=1 -E PROVISO_TEST_TIMEOUT=1800 \
  -E PROVISO_TAG=proviso-v2.5.1 -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
  /usr/bin/taskset -c $c $W/../venv/bin/python -u research/v2/orderdep.py redo b3 $repo
rc=$?
left=$(grep -c 'not run alone' $W/orderdep/b3-$repo.jsonl)
say "B3 ORDERDEP redo: $repo exit $rc, $(( ($(date +%s) - t0) / 60 )) min; records with tests still not run alone: $left"
[ $rc = 0 ] || exit 1
cd $WT && RESCORE_RESULTS=$RES PROVISO_WORK=$W $W/../venv/bin/python research/v2/orderdep.py write >> $LG/b3_orderdep.log 2>&1
say "B3 ORDERDEP redo done: results/ORDER_DEPENDENT.md and order_dependent.json rewritten"
