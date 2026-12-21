#!/bin/bash
# cloud/remerge.sh BENCH NAME SESSION... (2026-12-21 06:50Z): NameRTS chunks retried outside nriso_cloud.sh's loop (after a
# machine-wide oom-kill) are not in the merge that loop makes when its own chunks end. Waits until every given tmux
# session (the project's nriso session and the retry sessions) has ended, then merges the chunk files again exactly as
# nriso_cloud.sh does (pairs by key, cloud rows only; job record from every chunk record).
b=$1; n=$2; shift 2
V=/home/thnam/proviso-dev/research/v2; O=$V/results/cloud/nriso; J=$V/results/cloud/jobs; L=/home/thnam/cloud-logs/retries.log
for s in "$@"; do while tmux has-session -t "=$s" 2>/dev/null; do sleep 60; done; done
job=$J/nriso-$b-$n.json
start=$(python3 -c "import json;print(json.load(open('$job'))['start'])" 2>/dev/null || date -u +%FT%TZ)
s0=$(date -d "$start" +%s)
python3 - $O/$b-$n.json $job "$start" $s0 $O/$b-$n-c*.json <<'X'
import glob, json, os, sys, time
out, job, start, s0, *parts = sys.argv[1:]
res = json.load(open(out)) if os.path.exists(out) else {"pairs": {}}
for p in parts:
    for k, v in json.load(open(p)).get("pairs", {}).items():
        if v.get("machine") == "cloud":
            res["pairs"][k] = v
json.dump(res, open(out + ".new", "w"), indent=1, default=str); os.replace(out + ".new", out)
cj = [json.load(open(f)) for f in sorted(glob.glob(os.path.dirname(job) + "/" + os.path.basename(job)[:-5] + "-c*.json"))]
json.dump({"key": os.path.basename(job)[:-5], "machine": "cloud", "exit": max([j["exit"] for j in cj] or [-1]),
           "start": start, "end": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "hours": round((time.time() - int(s0)) / 3600, 2), "peak_gib": max([j["peak_gib"] for j in cj] or [0]),
           "chunks": cj, "note": "cloud figures: for the user's report only, not for any timing table; merged again "
           "after chunk retries (cloud/remerge.sh)"}, open(job, "w"), indent=1)
X
echo "$(date -u +%FT%TZ) remerge $b $n: merged again after $*" >> $L
