#!/bin/bash
# v26e_queue.sh: Track E (v26_rerun.py) on the side slice, once proviso-v2.6.0 exists and results/v26/release.json
# names it: every benchmark item but sympy's and sqlalchemy's (v26e_main.sh), dask last. Stops at once if the preflight
# fails (the tag, its commit, the worktree's HEAD and a clean src/).
E=~/proviso-logs/bin/v26e.sh; L=~/proviso-logs/v26rerun.log
cd $HOME/devmap-v26/research/v2 || exit 1
$HOME/proviso-work/venv-v26/bin/python v26_rerun.py preflight >> $L 2>&1 || { echo "$(date -u +%FT%TZ) v26e_queue: preflight failed, nothing run" >> $L; exit 1; }
echo "$(date -u +%FT%TZ) v26e_queue start" >> $L
for p in pvlib pygments loguru datasette sqlglot pylint seaborn sphinx xarray; do $E side b1 $p; done
for p in networkx boto3 packaging s3transfer urllib3 fsspec; do $E side heldout $p; done
for r in mwaskom__seaborn pallets__flask pydata__xarray pylint-dev__pylint pytest-dev__pytest sphinx-doc__sphinx; do $E side b1b $r; done
for r in mwaskom__seaborn pydata__xarray pylint-dev__pylint pytest-dev__pytest sphinx-doc__sphinx; do $E side b3 $r; done
$E side b1 dask
echo "$(date -u +%FT%TZ) v26e_queue side done (v26e_main.sh: b1 sympy, b1 sqlalchemy, b3 sympy, b1b sympy)" >> $L
