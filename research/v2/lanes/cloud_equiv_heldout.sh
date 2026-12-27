#!/bin/bash
# cloud_equiv_heldout.sh (PC, user 2026-12-20): after cloud_equiv_go.sh has started the B1 checks, copy the held-out
# projects' source repos and stored outcomes of their 2 check pairs (cloud_sync.sh: outside timing blocks), confirm the
# offline namespaces again (cloud/netns_probe.py; stop if not offline), then start their equivalence checks on the
# cloud in tmux `equivho` (the 8-job limit is shared with the B1 checks).
V=$HOME/proviso-dev/research/v2; L=$HOME/proviso-logs/cloud_sync.log
until grep -q 'cloud_equiv_go: equivalence checks started' $L; do sleep 60; done
bash $V/lanes/cloud_sync.sh $(grep '^proviso-work/v2/\(boto3\|fsspec\|networkx\|packaging\|s3transfer\|urllib3\)/' $1)
if ! ssh -o BatchMode=yes cloud 'cd /home/thnam/proviso-dev/research/v2 && HOME=/home/thnam /home/thnam/proviso-work/venv-v26/bin/python cloud/netns_probe.py >/dev/null'; then
  echo "$(date -u +%FT%TZ) cloud_equiv_heldout: STOPPED: an offline namespace reaches the network on the cloud; no held-out check started" >> $L
  exit 1
fi
ssh -o BatchMode=yes cloud "tmux new-session -d -s equivho 'bash /home/thnam/proviso-dev/research/v2/cloud/equiv_all.sh heldout:packaging heldout:urllib3 heldout:s3transfer heldout:fsspec heldout:networkx heldout:boto3; exec bash'"
echo "$(date -u +%FT%TZ) cloud_equiv_heldout: offline namespaces confirmed; held-out equivalence checks started on the cloud (6)" >> $L
