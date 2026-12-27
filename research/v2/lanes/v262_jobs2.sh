#!/bin/bash
# v262_jobs2.sh (user, 2026-12-24 ~18:50Z): v262_jobs.sh's two replays in the user's new order. v262_jobs.sh's loop was
# stopped during b1 sympy (its process ran on). This runner: waits for that sympy process to end; commits the
# order-in-file rows of the 8 B1 projects done (one commit per project); runs the ablation (abl262.py) on all 12 B1
# projects, B1b, B3, committing each part's records when it ends, then abl262.py write; then waits for the marker
# ~/proviso-work/v2/overnight/v262.resume (made when the ablation table has been sent to the user); then the rest of the
# order-in-file replay, committing after each project, then orderinfile_cmp.py. Same limits as v262_jobs.sh (nice 19,
# idle I/O, one CPU, MemoryMax 14G, no swap; the scripts' gate waits for timing blocks and C: space per item).
V=$HOME/proviso-dev/research/v2; W=$HOME/proviso-work/v2; L=$HOME/proviso-logs/v262.log
PY=$HOME/proviso-work/venv-v26/bin/python
B1="pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy"
DONE8="pvlib pygments loguru datasette sqlglot pylint seaborn sympy"
REST="sphinx xarray dask sqlalchemy"
HO="boto3 fsspec networkx packaging s3transfer urllib3"
SYMPY_PID=${SYMPY_PID:-2032894}; OLD_WATCH=${OLD_WATCH:-3364105}
log() { echo "$(date -u +%FT%TZ) v262_jobs2: $*" >> $L; }
own_trees() { find $W -mindepth 3 -maxdepth 3 -path '*/trees/*' \( -name v262o -o -name abl262 -o -name .v262o-v26caches -o -name .abl262-v26caches \) 2>/dev/null; }
N=100
run() {
  N=$((N + 1)); local u=v262job-$N
  log "start $*"
  (cd $V && systemd-run --user --scope --quiet --unit=$u-$$ -p MemoryMax=14G -p MemorySwapMax=0 -p CPUQuota=100% \
     nice -n 19 ionice -c3 env PROVISO_WORK=$W V262_LOG=$L $PY "$@" >> $L 2>&1)
  local rc=$?
  for d in $(own_trees); do rm -rf "$d"; done
  log "exit $rc $* (C: $(df -B1 --output=avail /mnt/c | tail -1 | awk '{printf "%.2f", $1/1073741824}') GiB)"
  return $rc
}
commit() {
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
OR="order-in-file rows with proviso-v2.6.2 (v262_rerun.py), as written"
AR="ablation records with proviso-v2.6.2 (abl262.py), as written"
log "start (sympy pid $SYMPY_PID)"
# 1. the sympy process of the stopped loop
while kill -0 $SYMPY_PID 2>/dev/null; do sleep 30; done
for d in $(own_trees); do rm -rf "$d"; done
kill $OLD_WATCH 2>/dev/null; rm -f $W/overnight/v262.timingblock $W/overnight/v262.timingblock.new   # as v262_jobs.sh's trap
log "b1 sympy process ended: $(grep -c . $V/results/b1/sympy/orderinfile-v2.6.2/rows.jsonl 2>/dev/null) rows"
for p in $DONE8; do commit results/b1/$p/orderinfile-v2.6.2/rows.jsonl "$OR"; done
push
# 2. the ablation
for p in $B1; do run abl262.py b1 $p; commit results/b1/$p/ablation-v2.6.2.jsonl "$AR"; done
run abl262.py b1b; commit results/b1b/ablation-v2.6.2.jsonl "$AR"
run abl262.py b3; commit results/b3/ablation-v2.6.2.jsonl "$AR"
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262.py status >> $L 2>&1)
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262.py write >> $L 2>&1)
commit results/ABLATION_V262.md "RQ2 ablation on proviso-v2.6.2, old v2.5.1 figures beside (abl262.py write)"
push
log "ablation part done; waiting for $W/overnight/v262.resume"
while [ ! -e $W/overnight/v262.resume ]; do sleep 60; done
log "resume marker found"
# 3. the rest of the order-in-file replay, committed after each project
(cd $V && exec nice -n 19 env PROVISO_WORK=$W $PY v262_rerun.py watch >> $L 2>&1) & WPID=$!
trap 'kill $WPID 2>/dev/null; rm -f $W/overnight/v262.timingblock $W/overnight/v262.timingblock.new' EXIT
for p in $REST; do run v262_rerun.py b1 $p; commit results/b1/$p/orderinfile-v2.6.2/rows.jsonl "$OR"; push; done
for p in $HO; do run v262_rerun.py heldout $p; commit results/heldout/b1/$p/orderinfile-v2.6.2/rows.jsonl "$OR"; push; done
for b in b1b b3; do run v262_rerun.py $b; commit results/$b/orderinfile-v2.6.2/rows.jsonl "$OR"; push; done
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY orderinfile_cmp.py >> $L 2>&1)
commit results/stats/orderinfile_v262.json "order-in-file v2.6.2 against stored v2.6.0+order rows (orderinfile_cmp.py)"
commit results/ORDERINFILE_V262.md "order-in-file v2.6.2 against stored v2.6.0+order rows (orderinfile_cmp.py)"
push
log "end"
