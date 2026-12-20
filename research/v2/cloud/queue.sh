#!/bin/bash
# cloud/queue.sh (cloud, user 2026-12-20): the cloud queue. A project whose equivalence check passed (and whose PC unit
# in progress finished) is marked ~/cloud-queue/ready/<bench>-<name> by the PC's lanes/cloud_handover.sh. For each,
# once: its trace rows (cloud/trace_cloud.sh; B1 large projects in 3 chunks), started at once: trace jobs get CPUs
# first (cloud/slot.sh). B1 sqlglot first runs the 3-row identity check (cloud/trace_identity.sh) against the PC's rows.
# NameRTS isolation is started by the PC's watcher (cloud/nriso_cloud.sh) and takes the CPUs the trace leaves.
H=/home/thnam; V=$H/proviso-dev/research/v2; Q=$H/cloud-queue; L=$H/cloud-logs/queue.log
mkdir -p $Q/ready $Q/started
log() { echo "$(date -u +%FT%TZ) queue: $*" >> $L; }
units() {   # the trace units of a ready project
  case $1 in
    b1-sympy|b1-dask|b1-xarray|b1-sqlalchemy) echo "b1 ${1#b1-} 3" ;;
    b1-*) echo "b1 ${1#b1-} 1" ;;
    b1b-*) echo "b1b ${1#b1b-} 1"; echo "b3 ${1#b1b-} 1" ;;
  esac
}
log "start"
while true; do
  for f in $(ls $Q/ready 2>/dev/null); do
    [ -e $Q/started/$f ] && continue
    touch $Q/started/$f
    while read -r b p n; do
      [ -z "$b" ] && continue
      [ "$b $p" = "b1 sqlglot" ] && { log "b1 sqlglot: PC-traced (52 pairs): only the 3-row identity check"; tmux new-session -d -s trid "bash $V/cloud/trace_identity.sh"; continue; }
      tmux new-session -d -s tr-$b-$p "bash $V/cloud/trace_cloud.sh $b $p $n"
      log "$f: trace $b $p started ($n process(es))"
    done <<< "$(units $f)"
  done
  sleep 30
done
