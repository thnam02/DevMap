#!/bin/bash
# lanes/part2_smoke.sh (user, 2026-12-18): Part 2 smoke cases outside the 76-case sample, each in a throwaway
# PART2_HOME under $W/tri, removed after (log kept in ~/proviso-logs/part2-smoke-<case>.log); output discarded.
#  1. held-out packaging f4c6fa75, now, side slice;
#  2. B1b pallets__flask-5014 and 3. B3 pallets__flask-4045::lite/20250207_aegis_o3mini, after Track E and Track F
#     (overnight/after_tag.done): a side-slice unit would slow Track E's side queue (CPU 5) and delay a Track F block's
#     quiet start, so they wait until both are over. Each SWE environment is a copy taken under the live lock.
# A step pauses during a Track F block (part2_run.py smoke). Alerts "PART 2 SMOKE:".
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; V=$HOME/proviso-dev/research/v2; PY=$HOME/proviso-work/venv/bin/python
L=$HOME/proviso-logs/part2.log
say() { echo "$(date -u +%FT%TZ) PART 2 SMOKE: $*" | tee -a $L >> $HOME/proviso-logs/nightwatch.alerts; }
one() {   # BENCH ID TAG
  local T=$W/tri/p2smoke-$3; rm -rf $T
  say "$1 $2 starts (throwaway $T)"
  (cd $V && PART2_HOME=$T $PY part2_run.py smoke "$1" "$2") > $HOME/proviso-logs/part2-smoke-$3.out 2>&1
  local rc=$?
  cat $T/part2.log $T/part2.log.9 >> $HOME/proviso-logs/part2-smoke-$3.log 2>/dev/null
  say "$1 $2 ended (exit $rc): $(grep -E '^smoke (S|F|R|A) ' $HOME/proviso-logs/part2-smoke-$3.out | tr '\n' ' ')"
  for r in root-v251 root-v260 root-v251h; do [ -d $T/$r ] && git -C $HOME/proviso-dev worktree remove --force $T/$r; done
  rm -rf $T; rm -f $OV/b3.rundone.w19
}
one B1-H packaging/f4c6fa754a59f757492d13caab039dc7b0b006fb heldout-packaging
say "B1b and B3 wait for Track E and Track F (after_tag.done)"
until [ -f $OV/after_tag.done ]; do sleep 600; done
one B1b pallets__flask-5014 b1b-flask5014
one B3 pallets__flask-4045::lite/20250207_aegis_o3mini b3-flask4045
say "all three smoke cases done"
