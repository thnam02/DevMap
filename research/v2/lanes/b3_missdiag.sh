#!/bin/bash
# b3_missdiag.sh (user, 2026-12-07): b3_missdiag.py run for every B3 case where ValueRTS did not select every broken
# test (the missed tests once on the patched tree, for their failure messages), then write. One unit per case on
# app.slice, as b3_orderdep.sh (MemoryMax 3 GB, OOMScoreAdjust 850, nice 15, CPUQuota 100%, cores 0-5 except B3's,
# SIDE_HOLD_EXEMPT=1, the SWE environment's lock). Lines: overnight.log "B3 MISSDIAG".
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results; WT=$HOME/devmap-v251-b3; LG=$HOME/proviso-logs
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $LG/resume.log >> $LG/overnight.log; }
cpus() { local b; b=$(cat $W/overnight/b3.cpus.b3 2>/dev/null || echo 3,6); echo 0,1,2,3,4,5 | tr ',' '\n' | grep -vxF -f <(echo $b | tr ',' '\n') | paste -sd,; }
PYV=$W/../venv/bin/python
rsync -a --exclude results/ --exclude __pycache__/ $DEV/research/v2/ $WT/research/v2/
cd $WT && mapfile -t CASES < <(RESCORE_RESULTS=$RES B3_OUT=$RES/b3 PROVISO_WORK=$W $PYV research/v2/b3_missdiag.py cases)
for cid in "${CASES[@]}"; do
  f=$W/b3missdiag/$(echo "$cid" | sed 's/[^A-Za-z0-9_.-]\+/_/g').json
  [ -f "$f" ] && continue
  u=b3-missdiag; systemctl --user reset-failed $u 2>/dev/null; c=$(cpus)
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=3G -p MemorySwapMax=0 \
    -p CPUQuota=100% -p Nice=15 -p OOMScoreAdjust=850 -p OOMPolicy=continue -p LimitNOFILE=65536 \
    -p StandardOutput=append:$LG/b3_missdiag.log -p StandardError=append:$LG/b3_missdiag.log -p WorkingDirectory=$WT \
    -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E B3_OUT=$RES/b3 -E SIDE_HOLD_EXEMPT=1 -E PROVISO_TAG=proviso-v2.5.1 \
    -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
    /usr/bin/taskset -c $c $PYV -u research/v2/b3_missdiag.py run "$cid"
  rc=$?; say "B3 MISSDIAG: $cid run exit $rc on CPUs $c"
done
cd $WT && RESCORE_RESULTS=$RES B3_OUT=$RES/b3 PROVISO_WORK=$W $PYV research/v2/b3_missdiag.py write >> $LG/b3_missdiag.log 2>&1
say "B3 MISSDIAG: results/b3/MISS_DIAGNOSIS_B3.md written"
