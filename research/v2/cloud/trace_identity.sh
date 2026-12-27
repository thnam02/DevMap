#!/bin/bash
# cloud/trace_identity.sh (cloud, user 2026-12-20): before cloud trace rows are mixed with the PC's: 3 rows the PC
# traced (B1 pvlib, the first 3 pairs; sqlglot, first chosen, stays on the PC) traced again on the cloud and compared field by field with the PC's rows
# (fields that are times are left out). Writes results/cloud/trace10/identity-pvlib.json: identical or not.
# (user, 2026-12-21) trace_identity.sh [PROJECT]: any B1 project (default pvlib), before its trace runs on the cloud
P=${1:-pvlib}
H=/home/thnam; V=$H/proviso-dev/research/v2; W=$H/proviso-work/v2; T=$V/results/cloud/trace10/identity-$P
PY=$H/proviso-work/venv-v26/bin/python; mkdir -p $T
ids=$(python3 -c "import json;rs=[json.loads(l) for l in open('$V/results/trace10/rows-b1.jsonl')];print(','.join(sorted({r['id'][:12] for r in rs if r['project']=='$P'})[:3]))")
bash $V/cloud/cjob.sh trace-identity-$P 2 1 trace /usr/bin/env TRACE10_OUT=$T TRACE10_IDS=$ids TRACE10_TREE=tr10id \
  V26E_TEST_OUT=$W/trace10/te-test-out-identity RESCORE_RESULTS=$V/results $PY -u $V/trace10.py b1 $P
python3 - "$V/results/trace10/rows-b1.jsonl" "$T/results/rows-b1.jsonl" "$V/results/cloud/trace10/identity-$P.json" "$ids" "$P" <<'X'
import json, sys
pc_f, cl_f, out, ids, proj = sys.argv[1:]
ids = set(ids.split(","))
def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if not (k.endswith("_s") or k in ("s", "secs", "seconds", "at", "time", "wall", "elapsed", "machine", "side"))}
    if isinstance(o, list):
        return [strip(x) for x in o]
    return o
key = lambda r: (r["id"], r.get("sc"))
pc = {key(r): r for r in map(json.loads, open(pc_f)) if r["project"] == proj and r["id"][:12] in ids}
cl = {key(r): r for r in map(json.loads, open(cl_f))}
res = {"machine": "cloud", "rows_pc": len(pc), "rows_cloud": len(cl), "compared": [], "identical": True}
for k in sorted(pc):
    a, b = strip(pc[k]), strip(cl.get(k, {}))
    diff = sorted(f for f in set(a) | set(b) if a.get(f) != b.get(f))
    res["compared"].append({"id": k[0], "sc": k[1], "identical": not diff, "fields_differ": diff})
    res["identical"] &= not diff
res["identical"] &= len(pc) == len(cl) and len(pc) > 0
json.dump(res, open(out, "w"), indent=1)
print("identical" if res["identical"] else "DIFFERS", [(c["id"][:10], c["sc"], c["fields_differ"][:5]) for c in res["compared"]])
X
