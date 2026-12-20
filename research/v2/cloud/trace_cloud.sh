#!/bin/bash
# cloud/trace_cloud.sh BENCH PROJECT [CHUNKS] (cloud, user 2026-12-20): the shared trace (trace10.py, as on the PC) of
# one project's rows on the cloud machine. B1: its rows split into CHUNKS processes side by side (each its own tree,
# rows file and work folder); B1b and B3: one process per repository (they install into the SWE environments).
# Output: results/cloud/trace10/BENCH-PROJECT-cK/results/rows-BENCH.jsonl (+ work files), merged after the
# 3-row identity check (user, 2026-12-20). Memory reserved per process: 6 GiB for the main-slice projects (the PC's
# cap), else 2 GiB. Jobs are KIND trace: they get CPUs first.
b=$1; p=$2; n=${3:-1}; H=/home/thnam; V=$H/proviso-dev/research/v2; W=$H/proviso-work/v2; T=$V/results/cloud/trace10
PY=$H/proviso-work/venv-v26/bin/python
case "$b $p" in "b1 sympy"|"b1 sqlalchemy"|"b1 dask"|"b1 xarray"|"b1b sympy__sympy"|"b3 sympy__sympy") res=6;; *) res=2;; esac
if [ $b = b1 ]; then
  # (2026-12-20 night watch) pairs the PC already traced (results/trace10/rows-b1.jsonl, e.g. sqlalchemy's 3 identity
  # pairs) are left out: never the same unit in both places
  ids=($(python3 -c "
import json, os
pc = {(r['project'], r['id'][:12]) for r in map(json.loads, open('$V/results/trace10/rows-b1.jsonl')) if 1} if os.path.exists('$V/results/trace10/rows-b1.jsonl') else set()
print(' '.join(sorted({json.loads(l)['id'][:12] for l in open('$V/results/b1/$p/rerun-v2.6.0/rows.jsonl') if l.strip()} - {i for q, i in pc if q == '$p'})))"))
else ids=(); n=1; fi
for k in $(seq 0 $((n - 1))); do
  sel=""; if [ $n -gt 1 ]; then sel=$(for i in "${!ids[@]}"; do [ $((i % n)) = $k ] && echo -n "${ids[$i]},"; done); fi
  key=trace-$b-$p-c$k; out=$T/$b-$p-c$k; mkdir -p $out
  bash $V/cloud/cjob.sh $key $res 1 trace /usr/bin/env TRACE10_OUT=$out TRACE10_IDS=$sel TRACE10_TREE=tr10c$k \
    V26E_TEST_OUT=$W/trace10/te-test-out-$b-$p-c$k RESCORE_RESULTS=$V/results $PY -u $V/trace10.py $b $p &
  sleep 30
done
wait
