#!/bin/bash
# rescore_reports_base.sh (user, 2026-12-18): which differences in the regenerated reports come from the pylint
# re-score. The same generators as rescore_reports.sh, run on a scratch copy of research/ (src linked, read only) whose
# results hold the B1 pylint valuerts-v2.5.1 rows as they were before the re-score (the copy saved by the apply step,
# /tmp/pylint_v251_rows.before.jsonl, checked against superseded.jsonl first); every output compared with the
# regenerated one, timestamps blanked -> results/audit/rescore_reports_effect.txt. Nothing in the repository is changed
# but that file; the scratch copy is removed at the end.
V=$HOME/proviso-dev/research/v2; W=$HOME/proviso-work/v2; S=/tmp/rsbase
O=$HOME/proviso-logs/rescore_reports.log; A=$HOME/proviso-logs/nightwatch.alerts; E=$V/results/audit/rescore_reports_effect.txt
PY=$HOME/proviso-work/venv/bin/python; PS=$HOME/proviso-work/venv-stats/bin/python
say() { echo "$(date -u +%FT%TZ) RESCORE REPORTS BASE: $*" | tee -a $A >> $O; }
OUTS="b1/VALUERTS_V25.md stats/STATS.md stats/stats.json COMMON_SET.md b1/IMPORT_TIME_SPLIT.md b1/import_time_split.json
b1/IMPORT_TIME_SAMPLE.csv b1/ABLATION_V251.md SCORING_VISIBLE.md audit/part1.json"
# the saved copy must be the stored rows: its changed rows equal to superseded.jsonl's, the others to rows.jsonl's
python3 - <<'P' || { say "the saved pre-re-score rows do not match superseded.jsonl; nothing run"; exit 1; }
import json, os, sys
d = os.path.expanduser("~/proviso-dev/research/v2/results/b1/pylint/valuerts-v2.5.1")
old = {json.loads(l)["id"]: json.loads(l) for l in open("/tmp/pylint_v251_rows.before.jsonl") if l.strip()}
sup = {}
for l in open(f"{d}/superseded.jsonl"):
    r = json.loads(l); r.pop("superseded"); sup[r["id"]] = r
cur = {json.loads(l)["id"]: json.loads(l) for l in open(f"{d}/rows.jsonl") if l.strip()}
ok = all(old[i] == sup[i] for i in sup) and all(old[i] == cur[i] for i in cur if i not in sup) and set(old) == set(cur)
print("saved copy matches:", ok, len(old), len(sup)); sys.exit(0 if ok else 1)
P
rm -rf $S; mkdir -p $S
cp -a $HOME/proviso-dev/research $S/research
ln -s $HOME/proviso-dev/src $S/src
cp /tmp/pylint_v251_rows.before.jsonl $S/research/v2/results/b1/pylint/valuerts-v2.5.1/rows.jsonl
n=0
gen() {
  local py=$1; shift; n=$((n + 1))
  systemctl --user reset-failed rsbase-$n 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=rsbase-$n --slice=app-side.slice -p MemoryMax=2G -p MemorySwapMax=0 \
    -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p WorkingDirectory=$S/research/v2 \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin \
    -p StandardOutput=append:$O -p StandardError=append:$O $py "$@"
  say "$* exit $?"
}
say "start"
gen $PY vo_report.py
gen $PS stats_ab.py a
gen $PS stats_explore.py write
gen $PY common_set.py
gen $PY import_split.py
gen $PY abl251.py write
gen $PY visible.py write
gen $PY audit_part1.py
blank() { sed -E 's/[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}(:[0-9]{2})?Z?/<time>/g; s/"at": "[^"]*"/"at": "<time>"/g' "$1"; }
{ echo "Differences the pylint re-score makes in each regenerated report (research/v2/lanes/rescore_reports_base.sh,"
  echo "$(date -u +%FT%TZ)): '<' the same generator on today's data with the pre-re-score pylint rows, '>' the regenerated"
  echo "report (re-scored rows). Timestamps blanked. An output with no lines here is not changed by the re-score."
  for f in $OUTS; do
    echo; echo "=== results/$f"
    diff <(blank $S/research/v2/results/$f) <(blank $V/results/$f) | grep '^[<>]' | cut -c1-400
  done; } > $E
say "end: $(grep -c '^[<>]' $E) differing lines in $(grep -c '^===' $E) outputs (rescore_reports_effect.txt)"
rm -rf $S
