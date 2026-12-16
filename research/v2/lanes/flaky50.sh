#!/bin/bash
# flaky50.sh (user, 2026-12-16): the two intermittent tests, 50 runs each with every switch off (PROVISO_FIX="") and
# 50 with the default set (PROVISO_FIX unset), alternating off/default each round, on the v26-default code
# (~/devmap-v26d, cff3f9e9), side slice. One line per run to ~/proviso-logs/v26-flaky.log.
cd ~/devmap-v26d; V=~/proviso-work/venv-v26/bin/python; L=~/proviso-logs/v26-flaky.log
export PYTHONPATH=$HOME/devmap-v26d/src
T1=tests/test_record_speed.py::RecordSpeedTest::test_fork_server_handles_timeouts_like_subprocesses
T2=tests/test_incremental.py::UpdateTest::test_matches_a_fresh_recording_and_keeps_unaffected_files
echo "== $(date -u +%FT%TZ) start head=$(git rev-parse --short HEAD) dirty=$(git status --short -- src tests | wc -l)" >> $L
for k in $(seq 1 50); do
  for t in T1 T2; do
    for cfg in off default; do
      tid=${!t}
      if [ $cfg = off ]; then out=$(PROVISO_FIX= $V -m pytest -q -p no:cacheprovider $tid 2>&1 | tail -1)
      else out=$(env -u PROVISO_FIX $V -m pytest -q -p no:cacheprovider $tid 2>&1 | tail -1); fi
      case "$out" in *failed*|*error*) r=FAIL;; *passed*) r=pass;; *) r="?";; esac
      echo "$(date -u +%FT%TZ) $k $t $cfg $r $out" >> $L
    done
  done
done
echo "== $(date -u +%FT%TZ) done" >> $L
