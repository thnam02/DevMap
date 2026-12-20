#!/bin/bash
# after_trace_main.sh (user, 2026-12-21): once the PC's main trace units (trace_pc_rest.sh main) have finished, so the
# block is quiet: (1) datasette's plain suite recorded again in one quiet block (trackf_rerec.sh, LimitNOFILE=65536
# since 0c6b66a6; the earlier suite stopped at 1024 open files; the two valid recordings of that block are kept);
# (2) the testmon count audit: moved to the cloud (2026-12-21). Tmux aftertrmain; log ~/proviso-logs/trackf.log.
W=$HOME/proviso-work/v2; V=$HOME/proviso-dev/research/v2; OV=$W/overnight; L=$HOME/proviso-logs/trackf.log
NW="bash $V/lanes/nw_note.sh"; PY=$HOME/proviso-work/venv-v26/bin/python
say() { echo "$(date -u +%FT%TZ) after_trace_main: $*" >> $L; }
say "waiting for the PC's trace units (trpc-*: B1 dask, then the 3 sqlalchemy identity rows)"
# (user, 2026-12-21) the PC's main trace loop was stopped after B1 dask: the rest of the trace runs on the cloud
sleep 300
while systemctl --user list-units --state=active,activating --no-legend 'trpc-*' | grep -q .; do sleep 60; done
if [ ! -e $OV/datasette_suite_rerec.done ]; then
  say "datasette suite: quiet block"
  bash $V/lanes/trackf_rerec.sh --reason "the suite of R20261220T115631Z stopped at the 1024 open-file limit (pytest INTERNALERROR, 832 of 2,798); LimitNOFILE=65536 now, as B1 (user, 2026-12-21)" b1/datasette:suite
  touch $OV/datasette_suite_rerec.done
  $NW "datasette suite re-recorded (quiet block); see recordings.jsonl"
fi
# (user, 2026-12-21) the testmon count audit runs on the cloud (the PC keeps timing blocks, pulling, pushing)
say "finished"
