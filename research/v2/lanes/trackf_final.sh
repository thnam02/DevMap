#!/bin/bash
# lanes/trackf_final.sh (PC, user 2026-12-22): one more quiet block after the PC's B1c walks end: the final tool's
# selection (proviso-v2.6.2) on every item Track F timed, all 18 projects, Track F's rules, selections only
# (trackf.py final; rows results/trackf/rows_v262.jsonl, report V262.md). Waits until the PC's B1c walks (dask, sympy)
# are complete and no b1c-pc run is in flight; overnight/b1c_pc.hold is set for the block all the same. A discarded
# block is tried again (kept rows are not redone), 3 tries. Log ~/proviso-logs/trackf.log
W=$HOME/proviso-work/v2; V=$HOME/proviso-dev/research/v2; OV=$W/overnight; B=$HOME/proviso-logs; LOG=$B/trackf.log
PY=$HOME/proviso-work/venv-v26/bin/python; G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
P="pvlib loguru datasette pygments sqlglot seaborn sphinx pylint xarray dask sqlalchemy sympy networkx boto3 fsspec packaging s3transfer urllib3"
say() { echo "$(date -u +%FT%TZ) trackf_final: $*" | tee -a $LOG >> $B/overnight.log; }
say "waiting for the PC's B1c walks (dask, sympy) to end"
until (cd $V && $PY -c "
import sys, b1c as C
sys.exit(0 if all(C.state(p)['done'] for p in ('dask', 'sympy')) else 1)") && \
      ! systemctl --user list-units 'b1c-pc-*' --state=active,activating --no-legend | grep -q .; do sleep 60; done
echo "trackf_final.sh $(date -u +%FT%TZ): the final tool's Track F block" > $OV/b1c_pc.hold
trap 'rm -f $OV/b1c_pc.hold' EXIT
exec 8>>$OV/main_rerun.lock; say "walks complete; waiting for main_rerun.lock"; flock 8
for try in 1 2 3; do
  u=trackf-v262-$(date -u +%Y%m%dT%H%M%S); say "block (try $try): $u"
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 -p LimitNOFILE=65536 \
    -p WorkingDirectory=$V -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $PY $V/trackf.py final $P >> $LOG 2>&1
  rc=$?; disc=$(grep '"final": true' $V/results/trackf/blocks.jsonl | tail -1 | $PY -c 'import json,sys; r=json.load(sys.stdin); print(r.get("discarded"), sorted(r.get("others_seen") or {})[:5])')
  say "block exit $rc; discarded, others seen: $disc"
  [ "$rc" = 0 ] && [ "${disc%% *}" = False ] && break
done
flock -u 8; rm -f $OV/b1c_pc.hold
cd $V; $PY trackf.py final-report >> $LOG 2>&1
for f in rows_v262.jsonl blocks.jsonl V262.md; do
  git -C $HOME/proviso-dev add -- research/v2/results/trackf/$f; $G -C $HOME/proviso-dev commit -q -m "trackf/$f: the final tool's selection on Track F's items (proviso-v2.6.2), quiet block" -- research/v2/results/trackf/$f
done
timeout 150 git -C $HOME/proviso-dev push -q origin eval-pc 2>/dev/null; say "REPORT final-tool block finished: exit $rc, discarded $disc, push exit $?"
