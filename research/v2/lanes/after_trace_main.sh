#!/bin/bash
# after_trace_main.sh (user, 2026-12-21): once the PC's main trace units (trace_pc_rest.sh main) have finished, so the
# block is quiet: (1) datasette's plain suite recorded again in one quiet block (trackf_rerec.sh, LimitNOFILE=65536
# since 0c6b66a6; the earlier suite stopped at 1024 open files; the two valid recordings of that block are kept);
# (2) the testmon count audit (trackf_tm_audit.py run) in a unit at the blocks' limit 1024, one project at a time,
# 16G, after the block. Tmux aftertrmain; log ~/proviso-logs/trackf.log.
W=$HOME/proviso-work/v2; V=$HOME/proviso-dev/research/v2; OV=$W/overnight; L=$HOME/proviso-logs/trackf.log
NW="bash $V/lanes/nw_note.sh"; PY=$HOME/proviso-work/venv-v26/bin/python
say() { echo "$(date -u +%FT%TZ) after_trace_main: $*" >> $L; }
say "waiting for the PC's main trace units"
until grep -q 'trace_pc_rest: main finished' <(grep "$(date -u +%Y-%m-%d)\|$(date -u -d yesterday +%Y-%m-%d)" $HOME/proviso-logs/trace10.log | awk '$0 > "2026-12-20T16:45"'); do sleep 120; done
while systemctl --user list-units --state=active --no-legend 'trpc-b1-*' | grep -q .; do sleep 60; done
if [ ! -e $OV/datasette_suite_rerec.done ]; then
  say "datasette suite: quiet block"
  bash $V/lanes/trackf_rerec.sh --reason "the suite of R20261220T115631Z stopped at the 1024 open-file limit (pytest INTERNALERROR, 832 of 2,798); LimitNOFILE=65536 now, as B1 (user, 2026-12-21)" b1/datasette:suite
  touch $OV/datasette_suite_rerec.done
  $NW "datasette suite re-recorded (quiet block); see recordings.jsonl"
fi
if [ ! -e $OV/tm_audit.done ]; then
  say "testmon count audit"
  systemctl --user reset-failed tmaudit 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=tmaudit --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 \
    -p LimitNOFILE=1024:524288 -p WorkingDirectory=$V -p StandardOutput=append:$L -p StandardError=append:$L \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $PY -u trackf_tm_audit.py run
  rc=$?; say "testmon count audit exit $rc"
  cd ~/proviso-dev; git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "trackf/tm_audit.jsonl: Track F testmon recordings counted again at their commit and limit (trackf_tm_audit.py)" -- research/v2/results/trackf/tm_audit.jsonl
  timeout 90 git push -q origin eval-pc 2>/dev/null
  $NW "testmon count audit exit $rc; tm_audit.jsonl committed"
  touch $OV/tm_audit.done
fi
say "finished"
