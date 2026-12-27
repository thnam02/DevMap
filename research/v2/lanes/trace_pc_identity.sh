#!/bin/bash
# trace_pc_identity.sh PROJECT (user, 2026-12-21): a B1 project's trace may run on the cloud before its check passes;
# if the PC has traced none of its rows, the PC traces 3 (the first 3 Track E pairs by id) as trace10_run.sh's main
# unit does (6G), so the cloud can trace the same 3 and compare (cloud/trace_identity.sh). Then the PC's rows file goes
# to the cloud and the project is marked for the early trace there (~/cloud-queue/trace-early/b1-PROJECT, COND).
P=$1; COND=${2:-any}
W=$HOME/proviso-work/v2; V=$HOME/proviso-dev/research/v2; L=$HOME/proviso-logs/trace10.log
PY=$HOME/proviso-work/venv-v26/bin/python; NW="bash $V/lanes/nw_note.sh"
say() { echo "$(date -u +%FT%TZ) trace_pc_identity: $*" >> $L; }
ids=$(python3 -c "import json;rs=[json.loads(l) for l in open('$V/results/b1/$P/rerun-v2.6.0/rows.jsonl') if l.strip()];print(','.join(sorted({r['id'][:12] for r in rs})[:3]))")
have=$(python3 -c "import json;print(sum(1 for l in open('$V/results/trace10/rows-b1.jsonl') if json.loads(l)['project']=='$P'))")
if [ "$have" = 0 ]; then
  say "b1 $P: 3 rows on the PC ($ids)"
  systemctl --user reset-failed trpc-id-$P 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=trpc-id-$P -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -E TRACE10_IDS=$ids \
    $PY -u trace10.py b1 $P
  rc=$?; say "b1 $P: 3 rows exit $rc"; [ $rc = 0 ] || { $NW "trace_pc_identity $P: PC rows failed (exit $rc)"; exit 1; }
fi
rsync -a $V/results/trace10/rows-b1.jsonl cloud:/home/thnam/proviso-dev/research/v2/results/trace10/rows-b1.jsonl
a=$(sha256sum $V/results/trace10/rows-b1.jsonl | cut -d' ' -f1); b=$(ssh -o BatchMode=yes cloud "sha256sum /home/thnam/proviso-dev/research/v2/results/trace10/rows-b1.jsonl" | cut -d' ' -f1)
[ "$a" = "$b" ] || { say "rows-b1.jsonl copy differs"; exit 1; }
ssh -o BatchMode=yes cloud "mkdir -p /home/thnam/cloud-queue/trace-early && echo cond=$COND > /home/thnam/cloud-queue/trace-early/b1-$P"
say "b1 $P: PC rows on the cloud; early trace marked (cond=$COND)"; $NW "trace_pc_identity $P: early trace marked on the cloud (cond=$COND)"
cd ~/proviso-dev; git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "trace10/rows-b1.jsonl: 3 B1 $P rows traced on the PC for the cloud identity check" -- research/v2/results/trace10/rows-b1.jsonl
timeout 90 git push -q origin eval-pc 2>/dev/null; true
