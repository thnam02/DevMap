#!/bin/bash
# cloud/trace_split.sh BENCH REPO N (cloud, night watch 2026-12-20): a SWE trace job running as one process (B3 sympy:
# 340 s a row, 123 rows, ~11.6 h) split into N chunks. The running job (trace-BENCH-REPO-c0) is stopped right after it
# writes a row (between rows: at most seconds of the next row are lost, never a written row); its rows stay in its own
# folder. The rows not yet traced go round-robin to N new chunk jobs (trace-BENCH-REPO-sK), each its own tree, rows
# file and work folder, as cloud/trace_cloud.sh's B1 chunks. The B3 trace reads trees only (no install).
b=$1; p=$2; n=$3; H=/home/thnam; V=$H/proviso-dev/research/v2; W=$H/proviso-work/v2; T=$V/results/cloud/trace10
PY=$H/proviso-work/venv-v26/bin/python; L=$H/cloud-logs/trace_split-$b-$p.log
log() { echo "$(date -u +%FT%TZ) trace_split: $*" >> $L; }
R0=$T/$b-$p-c0/results/rows-$b.jsonl
n0=$(cat $R0 2>/dev/null | wc -l); log "waiting for c0's next row (now $n0)"
while [ "$(cat $R0 2>/dev/null | wc -l)" = "$n0" ]; do
  systemctl --user is-active -q cj-trace-$b-$p-c0.service || { log "c0 not running"; break; }; sleep 2; done
systemctl --user stop cj-trace-$b-$p-c0.service; n0=$(cat $R0 | wc -l)
echo "stopped by trace_split.sh after $n0 rows (between rows): split into $n chunks; its rows are kept" > $T/$b-$p-c0/STOPPED_SPLIT
log "c0 stopped after $n0 rows"
case $b in b3) src=$V/results/b3/rerun-v2.6.0/rows.jsonl ;; b1b) src=$V/results/b1b/rerun-v2.6.0/rows.jsonl ;; esac
mapfile -t ids < <(python3 - "$src" "$R0" "$p" <<'X'
import json, sys
src, done, p = sys.argv[1:]
d = {json.loads(l)["id"] for l in open(done)}
print("\n".join(sorted({json.loads(l)["id"] for l in open(src) if l.strip() and json.loads(l).get("repo") == p} - d)))
X
)
log "${#ids[@]} rows left"
for k in $(seq 1 $n); do
  sel=$(for i in "${!ids[@]}"; do [ $((i % n)) = $((k - 1)) ] && echo -n "${ids[$i]},"; done); [ -n "$sel" ] || continue
  key=trace-$b-$p-s$k; out=$T/$b-$p-s$k; mkdir -p $out
  bash $V/cloud/cjob.sh $key 6 1 trace /usr/bin/env TRACE10_OUT=$out TRACE10_IDS=$sel TRACE10_TREE=tr10s$k \
    V26E_TEST_OUT=$W/trace10/te-test-out-$b-$p-s$k RESCORE_RESULTS=$V/results $PY -u $V/trace10.py $b $p &
  log "chunk s$k started"; sleep 20
done
wait; log "all chunks ended"
