#!/bin/bash
# trackf_block.sh (user, 2026-12-17; V26_ROUND.md "Track F, changed plan"): one Track F block, whole projects, on the
# main slice: `trackf_block.sh PROJECT [PROJECT ...]`. Written 2026-12-18, before the tag; not started by any queue.
# It runs only after the tag and on the user's go (trackf.py preflight: the tag, release.json, the worktrees at both
# tags with their harness files, and $W/overnight/trackf.go made by hand). Same unit settings as the quiet windows
# (e2e_main.sh, second_window.sh): app.slice, MemoryMax 16G, no swap; no limit raised. It holds main_rerun.lock for the
# block and marks the main-slice window in main_overlap.json. trackf.py waits for 5 quiet minutes before the block's
# first step and marks the block discarded if any other unit ran during it.
W=$HOME/proviso-work/v2; V=$HOME/proviso-dev/research/v2; OV=$W/overnight
B=$HOME/proviso-logs; LOG=$B/trackf.log; O=$B/overnight.log
PY=$HOME/proviso-work/venv-v26/bin/python
[ $# -ge 1 ] || { echo "usage: trackf_block.sh PROJECT [PROJECT ...]"; exit 2; }
say() { echo "$(date -u +%FT%TZ) trackf: $*" | tee -a $LOG >> $O; }
[ -f $OV/trackf.go ] || { say "not started: no go file ($OV/trackf.go)"; exit 3; }
# (user, 2026-12-19) a hold between projects: while overnight/trackf.hold exists, wait before the block starts
# (never inside a block); the gate calls this script afresh for every project.
if [ -e $OV/trackf.hold ]; then
  say "held before block: $* ($(cat $OV/trackf.hold))"
  while [ -e $OV/trackf.hold ]; do sleep 15; done
  say "hold lifted: $*"
fi
exec 8>>$OV/main_rerun.lock
say "waiting for main_rerun.lock: $*"
flock 8
say "block start: $*"
u=trackf-$(date -u +%Y%m%dT%H%M%S)
systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 -p LimitNOFILE=65536 \
  -p WorkingDirectory=$V -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
  $PY $V/trackf.py block "$@" >> $LOG 2>&1
rc=$?
say "block end: $* (exit $rc; trackf.py status follows)"
$PY $V/trackf.py status >> $LOG 2>&1
flock -u 8
exit $rc
