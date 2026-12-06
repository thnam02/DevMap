#!/bin/bash
# Kill-order test on a throwaway slice (b3killtest.slice, MemoryMax 1500M, no swap). Not a real lane.
set -u
S=/mnt/c/Users/Admin/AppData/Local/Temp/claude/s/442122176974/scratchpad/killtest
D=$HOME/killtest-b3-$(date +%s); mkdir -p $D; cp $S/alloc.py $S/harness.py $D/
SL=b3killtest.slice
CG=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/$SL
PY=/usr/bin/python3
run_unit() {  # NAME OOMADJ ARGS...
  local n=$1 adj=$2; shift 2
  systemd-run --user --quiet --collect --unit=$n --slice=$SL -p OOMScoreAdjust=$adj -p OOMPolicy=continue \
    -p MemorySwapMax=0 -p WorkingDirectory=$D "$@"
}
echo "test dir $D"
run_unit kt-xarray 500 $PY $D/alloc.py 150 xarray $D
sleep 1
systemctl --user set-property --runtime $SL MemoryMax=1500M MemorySwapMax=0
echo "slice memory.max $(cat $CG/memory.max) swap.max $(cat $CG/memory.swap.max)"
run_unit kt-sqla 200 $PY $D/alloc.py 100 sqla $D 700
run_unit kt-heldout 700 $PY $D/alloc.py 250 heldout $D
run_unit kt-side 900 $PY $D/alloc.py 250 side $D
# B3's unit as b3_unit.sh makes it (MemoryMax 4G, no swap, OOMScoreAdjust 800, OOMPolicy=continue), real b3.run loop
run_unit kt-b3 800 -p MemoryMax=4G -E PROVISO_WORK=$HOME/proviso-work/v2 -E PROVISO_TEST_TIMEOUT=1800 \
  $HOME/proviso-work/v2/../venv/bin/python -u $D/harness.py $D
for f in xarray sqla heldout side b3case; do
  for k in $(seq 1 120); do [ -f $D/$f.ready ] && break; sleep 0.5; done
done
ls $D/*.ready | xargs -n1 basename | tr '\n' ' '; echo
echo "slice memory.current before the peak: $(( $(cat $CG/memory.current) / 1048576 )) MB"
declare -A seen
oomk() { awk '/^oom_kill /{print $2}' $CG/$1.service/memory.events 2>/dev/null || echo gone; }
st() { systemctl --user show $1 -p ActiveState --value 2>/dev/null; }
for u in kt-side kt-b3 kt-heldout kt-xarray kt-sqla; do seen[$u]=$(oomk $u); done
touch $D/peak; t0=$(date +%s.%N); echo "$(date -u +%T.%N | cut -c1-12) sqlalchemy stand-in peaks (+700 MB in 50 MB steps)"
for k in $(seq 1 300); do
  for u in kt-side kt-b3 kt-heldout kt-xarray kt-sqla; do
    v=$(oomk $u)
    if [ "$v" != "${seen[$u]}" ]; then
      echo "$(date -u +%T.%N | cut -c1-12) +$(awk -v a=$(date +%s.%N) -v b=$t0 'BEGIN{printf "%.1f", a-b}')s $u: oom_kill ${seen[$u]} -> $v (unit $(st $u))"
      seen[$u]=$v
    fi
  done
  [ -f $D/sqla.peaked ] && [ -z "${said:-}" ] && { echo "$(date -u +%T.%N | cut -c1-12) sqlalchemy stand-in reached its peak and holds 10 s (unit $(st kt-sqla))"; said=1; }
  [ "$(st kt-b3)" != active ] && break
  sleep 0.2
done
echo "unit states: side $(st kt-side), b3 $(st kt-b3), heldout $(st kt-heldout), xarray $(st kt-xarray), sqla $(st kt-sqla)"
echo "===== harness log (B3's own lines)"; cat $D/harness.log
echo "===== killed.jsonl"; cat $D/out/killed.jsonl 2>/dev/null
echo "===== rows.w7.jsonl (id, status, attempt, reproduced)"
python3 -c "
import json
for l in open('$D/out/rows.w7.jsonl'):
    r = json.loads(l); print(r['id'], r['status'], 'attempt', r['attempt'], 'reproduced', r['reproduced'])"
touch $D/release; sleep 2
for u in kt-side kt-b3 kt-heldout kt-xarray kt-sqla; do systemctl --user stop $u 2>/dev/null; systemctl --user reset-failed $u 2>/dev/null; done
echo "test dir kept: $D"
