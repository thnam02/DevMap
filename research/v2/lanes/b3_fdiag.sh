#!/bin/bash
# b3_fdiag.sh (user, 2026-12-07, MISS_DIAGNOSIS_B3 section F): the two unresolved lingma tests of sphinx-9698 traced
# (b3_missdiag.py trace) inside the B3 lane: worker 0 is stopped at its next case boundary (overnight/b3.stop, never
# forced), the trace runs as one unit on B3's cores (overnight/b3.cpus.b3) under B3's memory cap (MemoryMax 4 GB,
# OOMScoreAdjust 800), then worker 0 starts again with b3_start.py's command. Lines: overnight.log "B3 FDIAG".
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results; WT=$HOME/devmap-v251-b3; LG=$HOME/proviso-logs; OV=$W/overnight
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $LG/resume.log >> $LG/overnight.log; }
CASE='sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_lingma-swe-gpt-7b'
say "B3 FDIAG: asking B3 worker 0 to stop at its next case boundary for section F's trace (2 tests, a few minutes)"
touch $OV/b3.stop
while tmux has-session -t =b3 2>/dev/null; do sleep 20; done
rm -f $OV/b3.stop
restart=1
if [ -f $OV/b3.stopped ] || [ -f $OV/b3.done ] || [ -f $OV/b3.phase1.w0 ]; then restart=0; fi
C=$(cat $OV/b3.cpus.b3); t0=$(date +%s)
say "B3 FDIAG: B3 stopped at its case boundary; trace runs on CPUs $C, MemoryMax 4 GB"
rsync -a --exclude results/ --exclude __pycache__/ $DEV/research/v2/ $WT/research/v2/
systemctl --user reset-failed b3-fdiag 2>/dev/null
systemd-run --user --wait --collect --quiet --unit=b3-fdiag --slice=app.slice -p MemoryMax=4G -p MemorySwapMax=0 \
  -p OOMScoreAdjust=800 -p Nice=10 -p OOMPolicy=continue -p LimitNOFILE=65536 \
  -p StandardOutput=append:$LG/b3_fdiag.log -p StandardError=append:$LG/b3_fdiag.log -p WorkingDirectory=$WT \
  -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E B3_OUT=$RES/b3 -E SIDE_HOLD_EXEMPT=1 -E PROVISO_TAG=proviso-v2.5.1 \
  -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
  /usr/bin/taskset -c $C $W/../venv/bin/python -u research/v2/b3_missdiag.py trace "$CASE" sphinx/domains/python.py \
  get_index_text tests/test_ext_apidoc.py::test_simple tests/test_ext_apidoc.py::test_multibyte_parameters
rc=$?
say "B3 FDIAG: trace exit $rc, $(( $(date +%s) - t0 )) s"
if [ $restart = 1 ]; then
  systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s b3 "bash $HOME/proviso-logs/bin/b3_run.sh 0 >> $HOME/proviso-logs/b3_lane.log 2>&1"
  for i in $(seq 1 30); do systemctl --user is-active -q b3 && break; sleep 10; done
  say "B3 FDIAG: worker 0 started again on CPUs $(taskset -cp $(systemctl --user show b3 -p MainPID --value) 2>/dev/null | awk -F': ' '{print $2}')"
else
  say "B3 FDIAG: B3 ended for another reason ($(ls $OV | grep -E '^b3\.(stopped|done|phase1\.w0)$' | tr '\n' ' ')): not restarted; waiting for the user"
fi
