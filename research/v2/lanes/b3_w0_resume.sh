#!/bin/bash
# b3_w0_resume.sh (user, 2026-12-12): B3 worker 0 again after its memory stop at 01:03:15Z, under the usual unit, cap
# (overnight/b3.memmax.sympy), CPUs, guards and deadline. First the 2 cases left of sympy__sympy-24562, the instance it
# holds (B3_ONLY): the case not yet started in b3.py's attempt 1, then the case cut by the memory kill, which has no row
# (only its killed.jsonl entry) and runs again from the start in b3.py's attempt 2. Then b3_run.sh 0: the fixed order.
# The memory-stop records are kept beside, with the time: b3.memkill.b3 -> b3.memkill.b3.20261212T010315Z, b3.stopped ->
# b3.stopped.20261212T010315Z (b3_run.sh would remove b3.stopped). If the first run stops again, nothing goes on.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; B=$HOME/proviso-logs; DEV=$HOME/proviso-dev; R=research/v2/results/b3
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $B/resume.log >> $B/overnight.log; }
nrows() { python3 -c "import json;print(sum(1 for l in open('$DEV/$R/rows.w0.jsonl') if l.strip()))" 2>/dev/null || echo 0; }
commit() { cd $DEV && for f in $R/rows.w0.jsonl $R/killed.jsonl; do
             git add -- $f && { git diff --cached --quiet -- $f || $G commit -q -m "B3 $(basename $f): $1" -- $f; }; done
           GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; }
ONLY="sympy__sympy-24562::verified/20250806_SWE-Exp_DeepSeek-V3,sympy__sympy-24562::verified/20250726_mini-v1.0.0_gemini-2.5-pro"
exec 7>$OV/b3.lane.lock
flock -n 7 || { say "B3 W0 RESUME: worker 0's lane already runs; not started twice"; exit 0; }
[ -f $OV/b3.memkill.b3 ] && mv $OV/b3.memkill.b3 $OV/b3.memkill.b3.20261212T010315Z
[ -f $OV/b3.stopped ] && mv $OV/b3.stopped $OV/b3.stopped.20261212T010315Z
say "B3 W0 RESUME (user, 2026-12-12): worker 0 starts again: first sympy__sympy-24562's 2 cases left (SWE-Exp_DeepSeek-V3, then mini-v1.0.0_gemini-2.5-pro again from the start), cap $(cat $OV/b3.memmax.sympy), 3600 s limit, deadline 2026-12-18T00:00Z; then the fixed order (b3_run.sh 0)"
rm -f $OV/b3.rundone.w0
B3_ONLY=$ONLY B3_DEADLINE=2026-12-18T00:00:00Z B3_MEMMAX=$(cat $OV/b3.memmax.sympy) PROVISO_TEST_TIMEOUT=3600 \
  bash $B/bin/b3_unit.sh b3 "B3 lane worker 0 (suite limit 3600 s; sympy-24562's cases left after the memory stop)" run 0
rc=$?
commit "$(nrows) rows (worker 0, sympy-24562's cases left after the memory stop, exit $rc)"
if [ $rc != 0 ] || [ ! -f $OV/b3.rundone.w0 ] || [ -f $OV/b3.memkill.b3 ] || [ -f $OV/b3.stopped ] || [ -f $OV/b3.stop ]; then
  say "B3 W0 RESUME: the run of sympy-24562's cases ended with exit $rc ($(cat $OV/b3.stopped 2>/dev/null | head -c 300)); worker 0 does not go on; waiting for the user"; exit 3
fi
say "B3 W0 RESUME: sympy-24562's cases done ($(nrows) rows in rows.w0); worker 0 goes on in the fixed order (b3_run.sh 0)"
exec 7>&-
exec bash $B/bin/b3_run.sh 0
