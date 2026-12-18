#!/bin/bash
# rescore_reports.sh (user, 2026-12-18): the reports and STATS.md that read the B1 v2.5.1 rows, regenerated after the
# pylint re-score (pylint_rescore.py). Each generator as it was last run, on the side slice; every output is compared
# with its committed version with timestamps blanked: unchanged -> the committed file is put back; changed -> the old
# version is kept as NAME.<its commit date>.EXT beside the new one. Nothing is committed here; the summary goes to
# ~/proviso-logs/rescore_reports.log and alerts "RESCORE REPORTS".
V=$HOME/proviso-dev/research/v2; W=$HOME/proviso-work/v2; R=$V/results
O=$HOME/proviso-logs/rescore_reports.log; A=$HOME/proviso-logs/nightwatch.alerts
PY=$HOME/proviso-work/venv/bin/python; PS=$HOME/proviso-work/venv-stats/bin/python
B=/tmp/rescore-reports-before; rm -rf $B; mkdir -p $B
say() { echo "$(date -u +%FT%TZ) RESCORE REPORTS: $*" | tee -a $A >> $O; }
OUTS="b1/VALUERTS_V25.md stats/STATS.md stats/stats.json COMMON_SET.md b1/IMPORT_TIME_SPLIT.md b1/import_time_split.json
b1/IMPORT_TIME_SAMPLE.csv b1/ABLATION_V251.md SCORING_VISIBLE.md audit/part1.json stats/explore_x59.json"
for f in $OUTS; do mkdir -p $B/$(dirname $f); cp -p $R/$f $B/$f; done
n=0
gen() {   # python, script and arguments
  local py=$1; shift; n=$((n + 1))
  systemctl --user reset-failed rsrep-$n 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=rsrep-$n --slice=app-side.slice -p MemoryMax=2G -p MemorySwapMax=0 \
    -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin \
    -p StandardOutput=append:$O -p StandardError=append:$O $py "$@"
  local rc=$?; say "$* exit $rc"
}
say "start"
gen $PY vo_report.py
gen $PS stats_ab.py a
gen $PS stats_explore.py write
gen $PS stats_x59.py all   # (2026-12-18) stats_explore's write drops every section after its marker; X5-X9 recomputed and written back
gen $PY common_set.py
gen $PY import_split.py
gen $PY abl251.py write
gen $PY visible.py write
gen $PY audit_part1.py
blank() { sed -E 's/[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}(:[0-9]{2})?Z?/<time>/g; s/"at": "[^"]*"/"at": "<time>"/g' "$1"; }
for f in $OUTS; do
  if cmp -s <(blank $B/$f) <(blank $R/$f); then
    cp -p $B/$f $R/$f; say "$f unchanged (committed file kept)"
  else
    d=$(cd $V && git log -1 --format=%ad --date=format:%Y-%m-%d -- results/$f)
    base=${f%.*}; ext=${f##*.}; k=$R/$base.$d.$ext
    for x in b c d e f g h; do [ -e $k ] || break; k=$R/$base.$d-$x.$ext; done   # never overwrite a kept copy
    cp -p $B/$f $k
    say "$f changed: $(diff <(blank $B/$f) <(blank $R/$f) | grep -c '^[<>]') lines differ; old kept as ${k#$R/}"
  fi
done
say "end"
