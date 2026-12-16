#!/bin/bash
# v26queue2.sh: Track C on the side slice after fe4f780c/d89f7eb3 (B1 in the project's interpreter, B1b's tree as the
# redo built it), one run at a time (v26eval.sh). pvlib and pygments again first (their earlier records are kept apart).
# sympy, sqlalchemy and B3's sympy cases wait for the main slice.
B=~/proviso-logs/bin/v26eval.sh; L=~/proviso-logs/v26eval.log
echo "$(date -u +%FT%TZ) v26queue2 start" >> $L
for p in pvlib pygments loguru datasette sqlglot pylint seaborn sphinx xarray; do $B select b1 $p; done
$B select b1b
$HOME/proviso-work/venv-v26/bin/python - <<'P' > /tmp/v26_b3_repos.txt
import sys, json
sys.path.insert(0, "/home/thnam/devmap-v26/research/v2")
import v26_eval as V
s = json.load(open(V.os.path.join(V.OUTR, "b3_sample.json")))
want = set(s["incomplete"]) | set(s["complete_sample"])
print("\n".join(sorted({r["repo"] for r in V.b3_rows() if r["id"] in want} - {"sympy__sympy"})))
P
for repo in $(cat /tmp/v26_b3_repos.txt); do $B select b3 $repo; done
$B select b1 dask
echo "$(date -u +%FT%TZ) v26queue2 side done (main-slice items left: b1 sympy, b1 sqlalchemy, b3 sympy__sympy)" >> $L
