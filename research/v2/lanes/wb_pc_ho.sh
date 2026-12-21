#!/bin/bash
# lanes/wb_pc_ho.sh (PC, user 2026-12-21 ~11:00Z: the PC's warm-base replay moved to the cloud, cloud/wb_cloud_moved.sh,
# except held-out, whose selections run in the PC's network namespace): the held-out part of lanes/wb_pc.sh, unchanged.
V=$HOME/proviso-dev/research/v2; PY=$HOME/proviso-work/venv-v26/bin/python; L=$HOME/proviso-logs/warm_base.log
log() { echo "$(date -u +%FT%TZ) wb_pc: $*" >> $L; }
cd $V
HO="networkx boto3 fsspec packaging s3transfer urllib3"
for p in $HO; do nice -n 5 $PY -u warm_replay.py heldout $p >> $L 2>&1; log "replay heldout $p exit $?"; done
log "held-out finished"
