#!/bin/bash
# lanes/ho_migrate.sh (user, 2026-12-21 ~05:55Z: held-out trace rows in their own folder, marked heldout, never read by
# the cost audit): after the held-out O2 run (lanes/da_pc.sh heldout:...) ends, the rows and side files it wrote under
# the audit's folders before design_audit.py 53d3c731 move to results/ordering_heldout and ~/proviso-work/v2/ordering_heldout
# (rows marked "heldout": true, side paths rewritten). Nothing is deleted: the old row file is kept beside as .moved.
V=/home/thnam/proviso-dev/research/v2; W=/home/thnam/proviso-work/v2; L=/home/thnam/proviso-logs/design_audit.log
while pgrep -f 'lanes/da_pc.sh heldout' >/dev/null; do sleep 60; done
old=$V/results/design_audit/o2-heldout.jsonl; new=$V/results/ordering_heldout/o2-heldout.jsonl
mkdir -p $V/results/ordering_heldout $W/ordering_heldout/heldout
if [ -s $old ]; then
  python3 - $old $new <<'P'
import json, sys
old, new = sys.argv[1:]
have = set()
try:
    have = {(json.loads(l)["id"], json.loads(l)["sc"]) for l in open(new) if l.strip()}
except FileNotFoundError:
    pass
rows = [json.loads(l) for l in open(old) if l.strip()]
with open(new, "a") as fh:
    for r in rows:
        if (r["id"], r["sc"]) in have:
            continue
        r["heldout"] = True
        r["side"] = r["side"].replace("design_audit/heldout/", "ordering_heldout/heldout/", 1)
        fh.write(json.dumps(r) + "\n")
print(len(rows), "rows moved")
P
  mv $old $old.moved
fi
if [ -d $W/design_audit/heldout ]; then
  cp -a $W/design_audit/heldout/. $W/ordering_heldout/heldout/ && mv $W/design_audit/heldout $W/design_audit/heldout.moved
fi
echo "$(date -u +%FT%TZ) ho_migrate: held-out O2 rows and side files now under ordering_heldout ($(wc -l < $new) rows)" >> $L
