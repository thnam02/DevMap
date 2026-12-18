#!/bin/bash
# gate_final_after_freeze.sh (user, 2026-12-18): once the three disk-freeze B1b sympy reruns land
# (overnight/b1b_freeze_rerun.done, written by b1b_freeze_rerun.sh with "done"), Track C's B1b sympy pass is run again
# (main slice, as v26c_main.sh's items: 6G, OOMScoreAdjust 1000), so the rerun rows are selected, then the gate table
# is rewritten (v26_write.py: final when nothing is pending). The near-final table is kept first as
# results/V26_GATE.near-final.md and results/v26/gate.near-final.json; the cell-level diff goes to
# results/v26/gate_final_diff.txt. Nothing is committed here; alerts "GATE FINAL" for the session to check and commit.
W=$HOME/proviso-work/v2; WT=$HOME/devmap-v26; PY=$HOME/proviso-work/venv-v26/bin/python; V=$HOME/proviso-dev/research/v2
L=$HOME/proviso-logs/v26eval.log; A=$HOME/proviso-logs/nightwatch.alerts
say() { echo "$(date -u +%FT%TZ) GATE FINAL: $*" | tee -a $A >> $L; }
say "waits for the three disk-freeze reruns (overnight/b1b_freeze_rerun.done) and V26_GATE.md"
until [ -f $W/overnight/b1b_freeze_rerun.done ] && [ -f $V/results/V26_GATE.md ]; do sleep 300; done
while [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -lt 7500 ]; do sleep 60; done
cp -p $V/results/V26_GATE.md $V/results/V26_GATE.near-final.md
cp -p $V/results/v26/gate.json $V/results/v26/gate.near-final.json
run() {   # unit and arguments, as v26c_main.sh's item()
  local u=$1; shift
  systemctl --user reset-failed $u 2>/dev/null
  say "$u starts: $*"
  systemd-run --user --wait --collect --quiet --unit=$u -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% \
    -p Nice=19 -p CPUWeight=1 -p IOSchedulingClass=idle -p OOMScoreAdjust=1000 -p LimitNOFILE=65536 \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$WT/research/v2 \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin $PY "$@"
  local rc=$?; say "$u exit $rc"; return $rc
}
run v26c-b1b-sympy-final v26_eval.py select b1b sympy__sympy || { say "Track C's B1b sympy pass failed: table not rewritten, waiting"; exit 1; }
n=$(grep -l '"pending"' $W/v26eval/b1b/sympy__sympy-*.json 2>/dev/null | wc -l)
[ "$n" != 0 ] && { say "$n B1b sympy records still pending after the pass: table not rewritten, waiting"; exit 1; }
run v26c-write-final v26_write.py || { say "v26_write.py failed: see v26eval.log, waiting"; exit 1; }
cd $V && $PY - > results/v26/gate_final_diff.txt 2>&1 <<'P'
# cell-level diff of the near-final and final gate tables (markdown table rows matched by their first cell)
import re
def tables(path):
    out, sec = {}, ""
    for line in open(path):
        line = line.rstrip("\n")
        if line.startswith("#"):
            sec = line.strip("# ")
        elif line.startswith("|") and not re.match(r"^\|[-| ]+\|$", line):
            cells = [c.strip() for c in line.strip("|").split("|")]
            out.setdefault((sec, cells[0]), cells)
    return out
a, b = tables("results/V26_GATE.near-final.md"), tables("results/V26_GATE.md")
hdr = {}
for (sec, k), cells in b.items():
    if k in ("Row", "Benchmark", "Configuration", "Scenario", "Project", "Case"):
        hdr[sec] = cells
n = 0
for key in sorted(set(a) | set(b)):
    x, y = a.get(key), b.get(key)
    if x == y:
        continue
    if x is None or y is None:
        print(f"[{key[0]}] row {key[1]!r}: {'added' if x is None else 'removed'}"); n += 1; continue
    for j in range(max(len(x), len(y))):
        cx, cy = (x[j] if j < len(x) else ""), (y[j] if j < len(y) else "")
        if cx != cy:
            col = (hdr.get(key[0]) or [])[j] if j < len(hdr.get(key[0]) or []) else f"column {j + 1}"
            print(f"[{key[0]}] {key[1]} / {col}: {cx} -> {cy}"); n += 1
print(f"{n} cells changed")
P
say "final table written; $(tail -1 results/v26/gate_final_diff.txt) (results/v26/gate_final_diff.txt): ready to check and commit"
