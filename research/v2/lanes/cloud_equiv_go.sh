#!/bin/bash
# cloud_equiv_go.sh (PC, user 2026-12-20): after the environment copy (cloud_sync.sh's first list), copy the checkout
# again, each project's source repo and the stored outcomes of its 2 check pairs, then start the equivalence checks on
# the cloud in tmux (B1 projects; held-out ones wait for the user: offline namespaces). Never during a timing block
# (cloud_sync.sh waits).
V=$HOME/proviso-dev/research/v2; L=$HOME/proviso-logs/cloud_sync.log
until grep -q 'cloud_sync: done: proviso-work/venv ' $L; do sleep 60; done
bash $V/lanes/cloud_sync.sh proviso-dev $(grep -v '^proviso-work/v2/\(boto3\|fsspec\|networkx\|packaging\|s3transfer\|urllib3\)/' $1)
ssh -o BatchMode=yes cloud "cd proviso-dev && git config --unset credential.helper; git remote remove origin 2>/dev/null; true"
ssh -o BatchMode=yes cloud "tmux new-session -d -s equiv 'bash /home/thnam/proviso-dev/research/v2/cloud/equiv_all.sh b1:sqlalchemy b1:sympy b1:dask b1:xarray b1:sphinx b1:pylint b1:seaborn b1:pvlib b1:datasette b1:loguru b1:pygments b1:sqlglot; exec bash'"
echo "$(date -u +%FT%TZ) cloud_equiv_go: equivalence checks started on the cloud (12 B1 projects)" >> $L
