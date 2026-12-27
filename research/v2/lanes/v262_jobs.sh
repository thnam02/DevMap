#!/bin/bash
# v262_jobs.sh (user, 2026-12-23): two replays for the idle PC with the final tool proviso-v2.6.2, stored recordings
# only, lowest priority (nice 19, idle I/O, one CPU, MemoryMax 14G, no swap), tmux v262jobs, log ~/proviso-logs/v262.log.
#   1. order-in-file (v262_rerun.py) on B1, held-out, B1b, B3; then orderinfile_cmp.py
#   2. the ablation (abl262.py) on B1, B1b, B3; then abl262.py write
# Before every item the scripts' gate waits while a timing block runs (tmux session / active systemd user unit named
# *trackf*, *timing*, *slot*, *b1b* that runs something) or C: has 12.5 GiB free or less (then this job's own trees
# are deleted first; one alert line). Each item's tree is deleted when its row is written. Rows, then reports, are
# committed one file per commit (path-scoped, thnam02, no trailers) when a part has finished; push tried, failure kept
# local. ONLY=order|ablation runs one part.
V=$HOME/proviso-dev/research/v2; W=$HOME/proviso-work/v2; L=$HOME/proviso-logs/v262.log
PY=$HOME/proviso-work/venv-v26/bin/python
B1="pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy"
HO="boto3 fsspec networkx packaging s3transfer urllib3"
log() { echo "$(date -u +%FT%TZ) v262_jobs: $*" >> $L; }
own_trees() { find $W -mindepth 3 -maxdepth 3 -path '*/trees/*' \( -name v262o -o -name abl262 -o -name .v262o-v26caches -o -name .abl262-v26caches \) 2>/dev/null; }
run() {   # run SCRIPT ARGS...
  N=$((N + 1)); local u=v262job-$N   # (no argument in the name: "b1b" in it would read as a timing block)
  log "start $*"
  (cd $V && systemd-run --user --scope --quiet --unit=$u-$$ -p MemoryMax=14G -p MemorySwapMax=0 -p CPUQuota=100% \
     nice -n 19 ionice -c3 env PROVISO_WORK=$W V262_LOG=$L $PY "$@" >> $L 2>&1)
  local rc=$?
  for d in $(own_trees); do rm -rf "$d"; done
  log "exit $rc $* (C: $(df -B1 --output=avail /mnt/c | tail -1 | awk '{printf "%.2f", $1/1073741824}') GiB)"
  return $rc
}
commit() {   # commit PATH REASON
  local p=$1 r=$2 k
  [ -e "$V/$p" ] || { log "commit: $p absent"; return 0; }
  for k in 1 2 3 4 5; do
    (cd $V && git add -- "$p" && git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "$p: $r" -- "$p") >> $L 2>&1 && {
      log "committed $p $(cd $V && git rev-parse --short HEAD)"; return 0; }
    [ -z "$(cd $V && git status --porcelain -- "$p")" ] && { log "commit: $p unchanged"; return 0; }
    sleep 20
  done
  log "commit FAILED $p"
}
push() { (cd $V && timeout 150 git push -q origin eval-pc) >> $L 2>&1 && log "pushed" || log "push failed: commits kept local"; }

N=0
log "start (ONLY=${ONLY:-both})"
(cd $V && exec nice -n 19 env PROVISO_WORK=$W $PY v262_rerun.py watch >> $L 2>&1) & WPID=$!   # for the held-out namespace
trap 'kill $WPID 2>/dev/null; rm -f $W/overnight/v262.timingblock $W/overnight/v262.timingblock.new' EXIT
if [ "${ONLY:-order}" = order ]; then
  for p in $B1; do run v262_rerun.py b1 $p; done
  for p in $HO; do run v262_rerun.py heldout $p; done
  run v262_rerun.py b1b; run v262_rerun.py b3
  for p in $B1; do commit results/b1/$p/orderinfile-v2.6.2/rows.jsonl "order-in-file rows with proviso-v2.6.2 (v262_rerun.py), as written"; done
  for p in $HO; do commit results/heldout/b1/$p/orderinfile-v2.6.2/rows.jsonl "order-in-file rows with proviso-v2.6.2 (v262_rerun.py), as written"; done
  for b in b1b b3; do commit results/$b/orderinfile-v2.6.2/rows.jsonl "order-in-file rows with proviso-v2.6.2 (v262_rerun.py), as written"; done
  (cd $V && env PROVISO_WORK=$W nice -n 19 $PY orderinfile_cmp.py >> $L 2>&1)
  commit results/stats/orderinfile_v262.json "order-in-file v2.6.2 against stored v2.6.0+order rows (orderinfile_cmp.py)"
  commit results/ORDERINFILE_V262.md "order-in-file v2.6.2 against stored v2.6.0+order rows (orderinfile_cmp.py)"
  push
  log "order-in-file part done"
fi
if [ "${ONLY:-ablation}" = ablation ]; then
  for p in $B1; do run abl262.py b1 $p; done
  run abl262.py b1b; run abl262.py b3
  for p in $B1; do commit results/b1/$p/ablation-v2.6.2.jsonl "ablation records with proviso-v2.6.2 (abl262.py), as written"; done
  for b in b1b b3; do commit results/$b/ablation-v2.6.2.jsonl "ablation records with proviso-v2.6.2 (abl262.py), as written"; done
  (cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262.py write >> $L 2>&1)
  commit results/ABLATION_V262.md "RQ2 ablation on proviso-v2.6.2, old v2.5.1 figures beside (abl262.py write)"
  push
  log "ablation part done"
fi
log "end"
