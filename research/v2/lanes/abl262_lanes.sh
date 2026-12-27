#!/bin/bash
# abl262_lanes.sh (user, 2026-12-25): the rest of the RQ2 ablation (abl262.py) in parallel lanes, one project per lane,
# up to 8 lanes in all (the sympy lane of v262_jobs3.sh, left running, counts as one). Lanes: pvlib's check
# (abl262_check.py: a finished project rerun beside the others, records outside the repo, compared with the committed
# serial ones; differ -> every lane stopped and the user told), sqlalchemy, dask, xarray, sphinx, B3, B1b (B1b and B3 one
# lane each: each writes one records file). A lane starts only with 4 or more CPUs idle (3 kept free after it) and
# MemAvailable 4 GiB or more; lanes start 5 min apart so the gate sees each lane's use. Each lane: one CPU, nice 19,
# idle I/O, MemoryMax 14G, no swap; on exit its own tree only is deleted; a lane that fails is restarted once (items with
# a record are skipped), a second failure is left and logged. Each project's records are committed when its lane ends.
# When every lane and the sympy process have ended: abl262.py status and write, ABLATION_V262.md and
# abl262_summary_1225.py's summary committed, pushed; then the resume marker wait and the rest of the order-in-file
# replay exactly as v262_jobs3.sh step 3.
V=$HOME/proviso-dev/research/v2; W=$HOME/proviso-work/v2; L=$HOME/proviso-logs/v262.log
PY=$HOME/proviso-work/venv-v26/bin/python; SPY=$HOME/proviso-work/venv-stats/bin/python
SYMPY_PID=${SYMPY_PID:-3777998}
MAXL=8; GITLOCK=/tmp/abl262-git.lock
REST="sphinx xarray dask sqlalchemy"
HO="boto3 fsspec networkx packaging s3transfer urllib3"
log() { echo "$(date -u +%FT%TZ) abl262_lanes: $*" >> $L; }
cfree() { df -B1 --output=avail /mnt/c | tail -1 | awk '{printf "%.2f", $1/1073741824}'; }
memavail() { awk '/MemAvailable/ {printf "%.1f", $2/1048576}' /proc/meminfo; }
idlecpus() { local a b; a=($(head -1 /proc/stat)); sleep 10; b=($(head -1 /proc/stat));
  local it=$(( (b[4]+b[5]) - (a[4]+a[5]) )) tot=0 i; for i in 1 2 3 4 5 6 7 8; do tot=$((tot + b[i] - a[i])); done
  awk -v i=$it -v t=$tot -v n=$(nproc) 'BEGIN {printf "%.1f", n*i/t}'; }
commit() {
  local p=$1 r=$2 k
  [ -e "$V/$p" ] || { log "commit: $p absent"; return 0; }
  ( flock 9
    for k in 1 2 3 4 5; do
      (cd $V && git add -- "$p" && git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "$p: $r" -- "$p") >> $L 2>&1 && {
        log "committed $p $(cd $V && git rev-parse --short HEAD)"; exit 0; }
      [ -z "$(cd $V && git status --porcelain -- "$p")" ] && { log "commit: $p unchanged"; exit 0; }
      sleep 20
    done
    log "commit FAILED $p" ) 9>$GITLOCK
}
push() { ( flock 9; (cd $V && timeout 150 git push -q origin eval-pc) >> $L 2>&1 && log "pushed" || log "push failed: commits kept local" ) 9>$GITLOCK; }
AR="ablation records with proviso-v2.6.2 (abl262.py), as written"
OR="order-in-file rows with proviso-v2.6.2 (v262_rerun.py), as written"
tree_of() {   # the lane's own tree (and its caches folder) only
  case $1 in
    b1:*) echo "$W/${1#b1:}/trees/abl262 $W/${1#b1:}/trees/.abl262-v26caches" ;;
    check:*) echo "$W/${1#check:}/trees/abl262 $W/${1#check:}/trees/.abl262-v26caches" ;;
    b1b) ls -d $W/b1b-*/trees/abl262 $W/b1b-*/trees/.abl262-v26caches 2>/dev/null ;;
    b3) ls -d $W/b3-*/trees/abl262 $W/b3-*/trees/.abl262-v26caches 2>/dev/null ;;
  esac
}
cmd_of() { case $1 in b1:*) echo "abl262.py b1 ${1#b1:}";; check:*) echo "abl262_check.py run ${1#check:}";;
  b1b) echo "abl262.py b1b";; b3) echo "abl262.py b3";; esac; }
out_of() { case $1 in b1:*) echo "results/b1/${1#b1:}/ablation-v2.6.2.jsonl";; b1b) echo "results/b1b/ablation-v2.6.2.jsonl";;
  b3) echo "results/b3/ablation-v2.6.2.jsonl";; *) echo "";; esac; }
lane() {   # one lane, in the background: run, restart once on failure, delete its own tree, commit
  local name=$1 u=abl262lane-$2 try rc   # unit names by number: no timing word (trackf/timing/slot/b1b) in them
  for try in 1 2; do
    log "lane $name start (try $try; idle CPUs $(idlecpus), MemAvailable $(memavail) GiB, C: $(cfree) GiB)"
    (cd $V && systemd-run --user --scope --quiet --unit=$u-$try-$$ -p MemoryMax=14G -p MemorySwapMax=0 -p CPUQuota=100% \
       nice -n 19 ionice -c3 env PROVISO_WORK=$W V262_LOG=$L $PY $(cmd_of $name) >> $L 2>&1)
    rc=$?
    for d in $(tree_of $name); do rm -rf "$d"; done
    log "lane $name exit $rc (try $try; C: $(cfree) GiB)"
    [ $rc -eq 0 ] && break
    [ $try -eq 1 ] && log "lane $name failed: restarted once (items with a record are skipped)"
    [ $try -eq 2 ] && log "lane $name failed again: left (records kept)"
  done
  local o=$(out_of $name); [ -n "$o" ] && { commit $o "$AR"; push; }
  if [ "${name%%:*}" = check ]; then
    (cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262_check.py compare ${name#check:} >> $L 2>&1)
    if [ $? -eq 0 ]; then log "CHECK EQUAL: ${name#check:} lane records equal the committed serial ones"
    else log "CHECK DIFFER: ${name#check:} lane records differ from the serial ones: stopping every lane"
      touch $W/overnight/abl262.check_differ
      systemctl --user list-units 'abl262lane-*' --no-legend --plain | awk '{print $1}' | xargs -r systemctl --user stop
    fi
  fi
  return 0
}
running() { systemctl --user list-units 'abl262lane-*' --no-legend --plain --state=active | wc -l; }
log "start (sympy pid $SYMPY_PID left running as one lane; up to $MAXL lanes)"
QUEUE="check:pvlib b1:sqlalchemy b1:dask b1:xarray b1:sphinx b3 b1b"
k=0
for q in $QUEUE; do
  k=$((k + 1))
  while true; do
    [ -e $W/overnight/abl262.check_differ ] && { log "check differed: no further lane started"; break 2; }
    n=$(( $(running) + $(kill -0 $SYMPY_PID 2>/dev/null && echo 1 || echo 0) ))
    ic=$(idlecpus); ma=$(memavail)
    if [ $n -lt $MAXL ] && awk -v i=$ic -v m=$ma 'BEGIN {exit !(i >= 4 && m >= 4)}'; then break; fi
    log "lane $q waits (lanes $n, idle CPUs $ic, MemAvailable $ma GiB)"; sleep 60
  done
  lane $q $k & sleep 300
done
wait
while kill -0 $SYMPY_PID 2>/dev/null; do sleep 60; done
for d in $(tree_of b1:sympy); do rm -rf "$d"; done
commit results/b1/sympy/ablation-v2.6.2.jsonl "$AR"; push
[ -e $W/overnight/abl262.check_differ ] && { log "end: check differed, nothing written"; exit 1; }
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262.py status >> $L 2>&1)
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY abl262.py write >> $L 2>&1)
commit results/ABLATION_V262.md "RQ2 ablation on proviso-v2.6.2, old v2.5.1 figures beside (abl262.py write)"
(cd $V && nice -n 19 $SPY abl262_summary_1225.py write >> $L 2>&1)
commit results/stats/ablation_v262_summary.json "abl262_summary_1225.py write: the numbers behind ABLATION_V262_SUMMARY.md"
commit results/ABLATION_V262_SUMMARY.md "abl262_summary_1225.py write: RQ2 ablation summary with the final tool, old figures beside"
push
log "ablation part done; waiting for $W/overnight/v262.resume"
while [ ! -e $W/overnight/v262.resume ]; do sleep 60; done
log "resume marker found"
(cd $V && exec nice -n 19 env PROVISO_WORK=$W $PY v262_rerun.py watch >> $L 2>&1) & WPID=$!
trap 'kill $WPID 2>/dev/null; rm -f $W/overnight/v262.timingblock $W/overnight/v262.timingblock.new' EXIT
N=200
run() {
  N=$((N + 1)); local u=v262job-$N
  log "start $*"
  (cd $V && systemd-run --user --scope --quiet --unit=$u-$$ -p MemoryMax=14G -p MemorySwapMax=0 -p CPUQuota=100% \
     nice -n 19 ionice -c3 env PROVISO_WORK=$W V262_LOG=$L $PY "$@" >> $L 2>&1)
  local rc=$?
  find $W -mindepth 3 -maxdepth 3 -path '*/trees/*' \( -name v262o -o -name .v262o-v26caches \) -exec rm -rf {} + 2>/dev/null
  log "exit $rc $* (C: $(cfree) GiB)"
}
for p in $REST; do run v262_rerun.py b1 $p; commit results/b1/$p/orderinfile-v2.6.2/rows.jsonl "$OR"; push; done
for p in $HO; do run v262_rerun.py heldout $p; commit results/heldout/b1/$p/orderinfile-v2.6.2/rows.jsonl "$OR"; push; done
for b in b1b b3; do run v262_rerun.py $b; commit results/$b/orderinfile-v2.6.2/rows.jsonl "$OR"; push; done
(cd $V && env PROVISO_WORK=$W nice -n 19 $PY orderinfile_cmp.py >> $L 2>&1)
commit results/stats/orderinfile_v262.json "order-in-file v2.6.2 against stored v2.6.0+order rows (orderinfile_cmp.py)"
commit results/ORDERINFILE_V262.md "order-in-file v2.6.2 against stored v2.6.0+order rows (orderinfile_cmp.py)"
push
log "end"
