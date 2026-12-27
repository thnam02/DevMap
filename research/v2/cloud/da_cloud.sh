#!/bin/bash
# cloud/da_cloud.sh BENCH PROJECT [CHUNKS] (cloud, user 2026-12-21; PLAN.md 9f): the design audit's traced pass
# (design_audit.py) of the projects whose trace ran on the cloud (results/trace10/MACHINES.md; dask and all of sqlalchemy
# too), as jobs beside NameRTS (cloud/cjob.sh, kind audit: waits behind any trace or check). Never the same project on
# the PC. Output: results/cloud/design_audit/BENCH-PROJECT-cK/{results,work}, pulled to the PC and merged.
# (2026-12-21) DA_WORK: run in a copy work root (cloud/envcopy.sh) for the SWE environments
b=$1; p=$2; n=${3:-1}; H=/home/thnam; V=$H/proviso-dev/research/v2; W=$H/proviso-work/v2; T=$V/results/cloud/design_audit
PY=$H/proviso-work/venv-v26/bin/python
case "$b $p" in "b1 sympy"|"b1 sqlalchemy"|"b1 dask"|"b1 xarray"|"b1b sympy__sympy"|"b3 sympy__sympy") res=6;; *) res=2;; esac
if [ $b = b1 ] && [ $n -gt 1 ]; then
  ids=($(python3 -c "
import json
print(' '.join(sorted({json.loads(l)['id'][:12] for l in open('$V/results/b1/$p/rerun-v2.6.0/rows.jsonl') if l.strip()})))"))
else ids=(); n=1; fi
for k in $(seq 0 $((n - 1))); do
  # (2026-12-21) DA_ONLY=K: launch chunk K only (a waiting unit started again)
  [ -n "$DA_ONLY" ] && [ $k != $DA_ONLY ] && continue
  sel=""; if [ $n -gt 1 ]; then sel=$(for i in "${!ids[@]}"; do [ $((i % n)) = $k ] && echo -n "${ids[$i]},"; done); fi
  key=da-$b-$p-c$k; out=$T/$b-$p-c$k; mkdir -p $out
  bash $V/cloud/cjob.sh $key $res 1 audit /usr/bin/env ${DA_WORK:+PROVISO_WORK=$DA_WORK} DA_OUT=$out TRACE10_IDS=$sel DA_TREE=dac$k \
    V26E_TEST_OUT=$W/design_audit/te-test-out-$b-$p-c$k RESCORE_RESULTS=$V/results $PY -u $V/design_audit.py $b $p &
  sleep 30
done
wait
