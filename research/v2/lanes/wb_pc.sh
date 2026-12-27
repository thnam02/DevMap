#!/bin/bash
# lanes/wb_pc.sh (PC, user 2026-12-21, tool freeze lifted for one round, ITEM 1): evidence for branch perf/warm-base.
# First alone (its seconds are evidence d): one pair per project recorded afresh with the branch (warm_replay.py rec):
# the 12 B1 projects and the 6 held-out projects. Then the replay (evidence c) of the projects whose design audit ran on
# the PC: B1 datasette, loguru, pvlib, pygments, pylint, seaborn, sphinx, sqlglot; B1b and B3 pylint and flask; held-out.
# The other projects replay on the cloud (cloud/wb_cloud.sh). Log: ~/proviso-logs/warm_base.log
V=$HOME/proviso-dev/research/v2; PY=$HOME/proviso-work/venv-v26/bin/python; L=$HOME/proviso-logs/warm_base.log
log() { echo "$(date -u +%FT%TZ) wb_pc: $*" >> $L; }
cd $V
B1="pvlib loguru datasette pygments sqlglot seaborn sphinx pylint xarray dask sqlalchemy sympy"
HO="networkx boto3 fsspec packaging s3transfer urllib3"
for p in $B1; do nice -n 5 $PY -u warm_replay.py rec $p >> $L 2>&1; log "rec b1 $p exit $?"; done
for p in $HO; do nice -n 5 $PY -u warm_replay.py rec $p --heldout >> $L 2>&1; log "rec heldout $p exit $?"; done
log "rec done"
for p in pvlib loguru datasette pygments sqlglot seaborn sphinx pylint; do nice -n 5 $PY -u warm_replay.py b1 $p >> $L 2>&1; log "replay b1 $p exit $?"; done
for b in b1b b3; do for r in pylint-dev__pylint pallets__flask; do nice -n 5 $PY -u warm_replay.py $b $r >> $L 2>&1; log "replay $b $r exit $?"; done; done
for p in $HO; do nice -n 5 $PY -u warm_replay.py heldout $p >> $L 2>&1; log "replay heldout $p exit $?"; done
log "finished"
