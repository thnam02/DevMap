#!/bin/bash
# b3_orderdep.sh (user, 2026-12-07): the order-dependence check on B3 as on B1 and B1b (orderdep.py run b3 REPO): each
# broken test's file alone at the instance's base, one repository at a time (sphinx and pylint first: the ValueRTS
# misses), then orderdep.py write and the B3 report (its order-dependent column). Each repository is one unit on
# app.slice: MemoryMax 3 GB, OOMScoreAdjust 850 (after the side lane, before B3), nice 15, CPUQuota 100%, on sqlalchemy's
# cores 0-5 except B3's (overnight/b3.cpus.b3). It waits behind the memory guard's side.pause (side.hold does not hold
# it: SIDE_HOLD_EXEMPT=1, a B3 step) and takes each SWE environment's lock, so it runs between B3's instances.
# Rerun on new B3 rows: the records are per case and file, so only new ones run. Lines: overnight.log "B3 ORDERDEP".
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results; WT=$HOME/devmap-v251-b3; LG=$HOME/proviso-logs
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $LG/resume.log >> $LG/overnight.log; }
cpus() { local b; b=$(cat $W/overnight/b3.cpus.b3 2>/dev/null || echo 3,6); echo 0,1,2,3,4,5 | tr ',' '\n' | grep -vxF -f <(echo $b | tr ',' '\n') | paste -sd,; }
rsync -a --exclude results/ --exclude __pycache__/ $DEV/research/v2/ $WT/research/v2/
say "B3 ORDERDEP starts: each broken test's file alone at the instance's base (orderdep.py run b3), sphinx and pylint first"
for repo in sphinx-doc__sphinx pylint-dev__pylint pallets__flask pytest-dev__pytest mwaskom__seaborn pydata__xarray; do
  u=b3-orderdep; systemctl --user reset-failed $u 2>/dev/null; c=$(cpus)
  t0=$(date +%s)
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=3G -p MemorySwapMax=0 \
    -p CPUQuota=100% -p Nice=15 -p OOMScoreAdjust=850 -p OOMPolicy=continue -p LimitNOFILE=65536 \
    -p StandardOutput=append:$LG/b3_orderdep.log -p StandardError=append:$LG/b3_orderdep.log -p WorkingDirectory=$WT \
    -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E B3_OUT=$RES/b3 -E SIDE_HOLD_EXEMPT=1 -E PROVISO_TEST_TIMEOUT=1800 \
    -E PROVISO_TAG=proviso-v2.5.1 -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
    /usr/bin/taskset -c $c $W/../venv/bin/python -u research/v2/orderdep.py run b3 $repo
  rc=$?
  n=$(grep -c . $W/orderdep/b3-$repo.jsonl 2>/dev/null || echo 0)
  say "B3 ORDERDEP: $repo exit $rc on CPUs $c, $(( ($(date +%s) - t0) / 60 )) min; $n records"
  [ $rc = 0 ] || { say "B3 ORDERDEP STOP: $repo exit $rc (see b3_orderdep.log); not written; waiting"; exit 1; }
done
cd $WT && RESCORE_RESULTS=$RES PROVISO_WORK=$W $W/../venv/bin/python research/v2/orderdep.py write >> $LG/b3_orderdep.log 2>&1
say "B3 ORDERDEP done: results/ORDER_DEPENDENT.md and order_dependent.json rewritten (B3 included)"
touch $W/overnight/b3_orderdep.done
