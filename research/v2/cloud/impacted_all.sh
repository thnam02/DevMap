#!/bin/bash
# cloud/impacted_all.sh (user, 2026-12-23 ~05:30Z: "pytest-impacted on the four existing benchmarks", started together
# with dask's and sympy's tools once their plain runs are compared): impacted.py run BENCH PROJECT --config CFG for
# every counted project of B1, held-out, B1b and B3, both configurations (PLAN.md 11, 11a: default primary), one job at
# a time (selection only: it reads source and the stored maps, runs no test), each a cloud/cjob.sh unit
# cj-imp_BENCH_PROJECT_CFG (underscores: no unit_props/PROJECT applies; b1c_sched.enforce keeps it on the shared CPUs,
# off the long runs' cores). A job recorded with exit 0 is not run again (cjob.sh); a job that stops (the changed-files
# check on the first 3 pairs of a benchmark, or an error) is logged and the next one runs. B1b and B3 run only once
# impacted.py has their unstaged mode (IMPACTED_SWE=1). Log: ~/cloud-logs/impacted_all.log. Rows:
# results/impacted/rows.jsonl (machine="cloud").
# (user, 2026-12-23 ~18:40Z, tier 2: "up to 3 jobs at a time"; no timing is taken on the cloud) several copies of this
# script may run (IMPACTED_WORKER=N): each job is claimed once (mkdir ~/cloud-queue/imp-claim/KEY) and run by the copy
# that claimed it; the stop file of the claiming copies is ~/cloud-queue/impacted_all.v2.stop.
H=/home/thnam; V=$H/proviso-dev/research/v2; L=$H/cloud-logs/impacted_all.log; PY=$H/proviso-work/venv-v26/bin/python
say() { echo "$(date -u +%FT%TZ) $*" >> $L; }
B1="dask datasette loguru pvlib pygments pylint seaborn sphinx sqlalchemy sqlglot sympy xarray"
HO="boto3 fsspec networkx packaging s3transfer urllib3"
SWE="mwaskom__seaborn pallets__flask pydata__xarray pylint-dev__pylint pytest-dev__pytest sphinx-doc__sphinx sympy__sympy"
jobs=()
for cfg in default no-dep-files; do
  for p in $B1; do jobs+=("b1 $p $cfg"); done
  for p in $HO; do jobs+=("heldout $p $cfg"); done
  if [ "${IMPACTED_SWE:-0}" = 1 ]; then
    for p in $SWE; do jobs+=("b1b $p $cfg"); done
    for p in $SWE; do jobs+=("b3 $p $cfg"); done
  fi
done
say "start: ${#jobs[@]} jobs"
for j in "${jobs[@]}"; do
  set -- $j; b=$1; p=$2; cfg=$3; key="imp_${b}_${p}_${cfg}"
  if [ -n "$IMPACTED_WORKER" ]; then
    [ -e $H/cloud-queue/impacted_all.v2.stop ] && { say "w$IMPACTED_WORKER: stop file: ending before $key"; exit 0; }
    mkdir -p $H/cloud-queue/imp-claim; mkdir $H/cloud-queue/imp-claim/$key 2>/dev/null || continue
    grep -q "^$key: exit 0" $H/cloud-logs/imp-cjob.log 2>/dev/null && continue
  else
    [ -e $H/cloud-queue/impacted_all.stop ] && { say "stop file: ending before $key"; exit 0; }
  fi
  say "run $key${IMPACTED_WORKER:+ (w$IMPACTED_WORKER)}"
  ( cd $V && bash $V/cloud/cjob.sh $key 2 1 audit /usr/bin/env B1C_MACHINE=cloud $PY -u $V/impacted.py run $b $p --config $cfg ) \
    >> $H/cloud-logs/imp-cjob.log 2>&1
  say "end $key: $(tail -n 1 $H/cloud-logs/imp-cjob.log)"
done
say "done"
