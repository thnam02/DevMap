#!/bin/bash
# cloud/queue.sh (cloud, user 2026-12-20): the cloud queue. A project whose equivalence check passed (and whose PC unit
# in progress finished) is marked ~/cloud-queue/ready/<bench>-<name> by the PC's lanes/cloud_handover.sh. For each,
# once: its trace rows (cloud/trace_cloud.sh; B1 large projects in 3 chunks; B1b then B3 per repository), started at once: trace jobs get CPUs
# first (cloud/slot.sh). B1 pvlib runs the 3-row identity check (cloud/trace_identity.sh) against the PC's rows.
# NameRTS isolation is started by the PC's watcher (cloud/nriso_cloud.sh) and takes the CPUs the trace leaves.
H=/home/thnam; V=$H/proviso-dev/research/v2; Q=$H/cloud-queue; L=$H/cloud-logs/queue.log
mkdir -p $Q/ready $Q/started
log() { echo "$(date -u +%FT%TZ) queue: $*" >> $L; }
units() {   # the trace units of a ready project
  case $1 in
    b1-sympy|b1-dask|b1-xarray|b1-sqlalchemy) echo "b1 ${1#b1-} 3" ;;
    b1-pvlib) echo "b1 pvlib 1" ;;       # traced on the PC: the identity check only (sqlglot, first chosen, stays on the PC)
    b1-*) ;;                              # the other B1 projects: every scenario traced on the PC (12-19/20)
    b1b-*) echo "b1b+b3 ${1#b1b-} 1" ;;   # B1b then B3 of the repository, one after the other (same SWE environment)
  esac
}
log "start"
while true; do
  for f in $(ls $Q/ready 2>/dev/null); do
    [ -e $Q/started/$f ] && continue
    touch $Q/started/$f
    while read -r b p n; do
      [ -z "$b" ] && continue
      # (user, 2026-12-21) a project whose trace the PC runs (it did not pass its check when its PC trace started)
      if [ -e $Q/pc-owns/$f.trace ]; then log "$f: trace owned by the PC (pc-owns/$f.trace): not started here"; continue; fi
      [ "$b $p" = "b1 pvlib" ] && { log "b1 pvlib: PC-traced (50 pairs): only the 3-row identity check"; tmux new-session -d -s trid "bash $V/cloud/trace_identity.sh"; continue; }
      if [ $b = b1b+b3 ]; then tmux new-session -d -s tr-swe-$p "bash $V/cloud/trace_cloud.sh b1b $p 1; bash $V/cloud/trace_cloud.sh b3 $p 1"
      else tmux new-session -d -s tr-$b-$p "bash $V/cloud/trace_cloud.sh $b $p $n"; fi
      log "$f: trace $b $p started ($n process(es))"
    done <<< "$(units $f)"
  done
  sleep 30
done
