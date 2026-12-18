#!/bin/bash
# share_scan.sh (user, 2026-12-18): research/v2/share_scan.py over B1 (development projects), B1b and B3 on the side
# slice (CPU 5, SCHED_IDLE, nice 19, idle IO, MemoryMax 2G, no swap), one unit per project; a unit killed at the cap
# is listed, not retried. Then the report.
W=$HOME/proviso-work/v2; ROOT=$W/regen-root/research/v2; RES=$HOME/proviso-dev/research/v2/results
PY=$HOME/proviso-work/venv-v26/bin/python; L=$HOME/proviso-logs/share_scan.log; A=$HOME/proviso-logs/nightwatch.alerts
say() { echo "$(date -u +%FT%TZ) share_scan: $*" | tee -a $L; }
one() {   # bench name
  local unit=shs-$1-$(echo $2 | tr -c 'A-Za-z0-9\n' '-' | cut -c1-40)-$(date +%s) t0=$(date +%s)
  systemd-run --user --wait --collect --quiet --unit=$unit --slice=app-side.slice -p MemoryMax=2G -p MemorySwapMax=0 \
    -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p WorkingDirectory=$ROOT \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -E RESCORE_RESULTS=$RES \
    -p StandardOutput=append:$L -p StandardError=append:$L $PY share_scan.py run $1 $2
  local rc=$?
  if [ $rc != 0 ]; then
    if journalctl --user -u $unit --since "@$t0" 2>/dev/null | grep -qi oom; then say "$1 $2 killed at the 2 GB cap (listed)"
    else say "$1 $2 exit $rc"; fi
    echo "$1 $2 rc $rc" >> $W/share_scan/failed.txt
  else say "$1 $2 done"; fi
}
mkdir -p $W/share_scan
say "start"
for p in pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy; do one b1 $p; done
# B1b: the counted instances Track C reads (v2.5.1 redo rows), sympy last (its own v2.5.1 run, rows so far)
for r in mwaskom__seaborn pydata__xarray pylint-dev__pylint pytest-dev__pytest sphinx-doc__sphinx sympy__sympy; do one b1b $r; done
for r in $(python3 -c "
import json,glob
ids=set()
for f in glob.glob('$RES/b3/rows.w*.jsonl'):
    for l in open(f):
        if l.strip():
            x=json.loads(l)
            if x.get('status')=='ok': ids.add(x['repo'])
print(' '.join(sorted(ids)))"); do one b3 $r; done
cd $ROOT && RESCORE_RESULTS=$RES PROVISO_WORK=$W $PY share_scan.py report >> $L 2>&1
echo "$(date -u +%FT%TZ) SHARE SCAN: done (results/audit/share_scan.md; failed units: $(cat $W/share_scan/failed.txt 2>/dev/null | wc -l))" >> $A
say "end"
