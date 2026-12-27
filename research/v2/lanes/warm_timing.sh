#!/bin/bash
# lanes/warm_timing.sh (PC, user 2026-12-21): the quiet block for ValueRTS's recording and first-selection times with
# proviso-v2.6.2 (warm_timing.py; user 2026-12-22), at the first gap in the PC's B1c work. The gap is made at run boundaries: overnight/
# b1c_pc.hold stops b1c_pc.py from starting runs, the runs in flight end by themselves (a run frozen in the middle would
# carry the pause in its duration), then the block runs as a trackf-* unit (every other lane waits on those). A
# discarded block is tried again, 3 tries. The hold is lifted at the end whatever happens. Log ~/proviso-logs/trackf.log
W=$HOME/proviso-work/v2; V=$HOME/proviso-dev/research/v2; OV=$W/overnight; B=$HOME/proviso-logs; LOG=$B/trackf.log
PY=$HOME/proviso-work/venv-v26/bin/python; G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
say() { echo "$(date -u +%FT%TZ) warm_timing: $*" | tee -a $LOG >> $B/overnight.log; }
echo "warm_timing.sh $(date -u +%FT%TZ): no new B1c run until the timing block is over" > $OV/b1c_pc.hold
trap 'rm -f $OV/b1c_pc.hold' EXIT
say "hold set; waiting for the B1c runs in flight"
while systemctl --user list-units 'b1c-pc-*' --state=active,activating --no-legend | grep -q .; do sleep 15; done
exec 8>>$OV/main_rerun.lock; say "no B1c run in flight; waiting for main_rerun.lock"; flock 8
for try in 1 2 3; do
  u=trackf-warm-$(date -u +%Y%m%dT%H%M%S); say "block (try $try): $u"
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 -p LimitNOFILE=65536 \
    -p WorkingDirectory=$V -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $PY $V/warm_timing.py block >> $LOG 2>&1
  rc=$?; disc=$(tail -1 $V/results/warm_base2/timing_blocks.jsonl | $PY -c 'import json,sys; r=json.load(sys.stdin); print(r.get("discarded"), sorted(r.get("others_seen") or {})[:5], r.get("failed"))')
  say "block exit $rc; discarded, others seen, failed: $disc"
  [ "${disc%% *}" = False ] && break
done
flock -u 8; rm -f $OV/b1c_pc.hold; say "hold lifted: B1c starts runs again"
cd $V; $PY warm_timing.py report >> $LOG 2>&1
for f in timing.jsonl timing_blocks.jsonl TIMING.md; do
  git -C $HOME/proviso-dev add -- research/v2/results/warm_base2/$f; $G -C $HOME/proviso-dev commit -q -m "warm_base2/$f: recording and first-selection times with proviso-v2.6.2, quiet block" -- research/v2/results/warm_base2/$f
done
timeout 150 git -C $HOME/proviso-dev push -q origin eval-pc 2>/dev/null; say "REPORT timing block finished: exit $rc, discarded $disc, push exit $?"
