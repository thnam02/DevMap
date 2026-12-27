#!/bin/bash
# One-off (user, 2026-12-06; reused for the causal rule, 87bf625): worker 0 stops at its next instance boundary (overnight/b3.stop touched while the last
# case of its instance runs), the rows written before the collection-failure rule are reclassified (b3.py
# collect-reclassify --write, old rows to superseded.jsonl), both files committed alone, and worker 0 starts again on
# the new b3.py (b3_unit.sh rsyncs research/v2 into the worktree at its start).
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; R=research/v2/results/b3
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
V=$HOME/proviso-work/venv/bin/python
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $HOME/proviso-logs/resume.log >> $HOME/proviso-logs/overnight.log; }
cd $DEV/research/v2
LAST=$($V - <<'EOF'
import json, sys
sys.path.insert(0, ".")
import b3
out = {}
for x, cs in b3.cases():
    out[x["instance"]] = cs[-1]["id"]
print(json.dumps(out))
EOF
)
echo "$(date -u +%FT%TZ) waiting for the last case of worker 0's current instance"
while true; do
  ip=$(cat $DEV/$R/inprogress.json 2>/dev/null)
  if [ -n "$ip" ] && LAST="$LAST" IP="$ip" python3 -c "
import json, os, sys
ip = json.loads(os.environ['IP']); last = json.loads(os.environ['LAST'])
sys.exit(0 if ip.get('step') == 'case' and last.get(ip['instance']) == ip['id'] else 1)"; then
    touch $OV/b3.stop
    say "B3: worker 0 stops at the next instance boundary for the causal collection-failure rule (b3.py); last case of its instance in progress: $(echo "$ip" | python3 -c 'import json,sys;print(json.load(sys.stdin)["id"])')"
    break
  fi
  sleep 15
done
while tmux has-session -t =b3 2>/dev/null; do sleep 15; done
echo "$(date -u +%FT%TZ) worker 0 ended"
tail -3 $HOME/proviso-logs/overnight.log
if [ -f $DEV/$R/inprogress.json ]; then say "B3 swap: inprogress.json still there after the stop; not reclassifying, not restarting"; exit 1; fi
cd $DEV/research/v2 && $V b3.py collect-reclassify --write 2>&1 | grep -v '^    {' | cut -c1-300
cd $DEV
git add -- $R/superseded.jsonl && $G commit -q -m "B3 superseded.jsonl: rows reclassified by the causal collection-failure rule (user, 2026-12-06)" -- $R/superseded.jsonl
git add -- $R/rows.w0.jsonl && $G commit -q -m "B3 rows.w0.jsonl: session and no-outcome rows reclassified by the causal collection-failure rule" -- $R/rows.w0.jsonl
git log --oneline -3 | cat
rm -f $OV/b3.stop
systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s b3 "bash $HOME/proviso-logs/bin/b3_run.sh 0 >> $HOME/proviso-logs/b3_lane.log 2>&1"
sleep 20
tmux has-session -t =b3 && say "B3: worker 0 started again on b3.py $(git -C $DEV log -1 --format=%h -- research/v2/b3.py) (causal collection-failure rule); rows reclassified" || say "B3 swap: worker 0 did not start again"
tail -4 $HOME/proviso-logs/b3.log 2>/dev/null | cut -c1-200
