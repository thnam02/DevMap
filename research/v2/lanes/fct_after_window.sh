#!/bin/bash
# fct_after_window.sh (user, 2026-12-13): once the second window has closed, regenerate results/b3/FINISH_CHECK_TIME.md
# on the final B3 rows from stored data only (finish_check_time.py: each figure states its clock, W / ‡ / R). The
# earlier file is kept beside as FINISH_CHECK_TIME.<date of its last commit>.md, committed alone first. Side rules:
# CPU 5, idle CPU and IO, MemoryMax 2G, waits at side.hold / side.pause. One file per commit, as thnam02, no trailers;
# push, else stay local. Alerts: nightwatch.alerts ("FCT: ..."). Tmux fctwait.
set -u
DEV=$HOME/proviso-dev; R=$DEV/research/v2/results/b3; OV=$HOME/proviso-work/v2/overnight
A=$HOME/proviso-logs/nightwatch.alerts; LOG=$HOME/proviso-logs/fct_after_window.log
say() { echo "$(date -u +%FT%TZ) $*" >> $LOG; }
alert() { echo "$(date -u +%FT%TZ) FCT: $*" >> $A; say "$*"; }
gc() { cd $DEV; git add -- "$1" || return 1; git diff --cached --quiet -- "$1" && return 0   # (2026-12-15) a new file needs git add first
      for i in 1 2 3 4 5 6; do git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "$2" -- "$1" && return 0; sleep 20; done; return 1; }
push() { cd $DEV; git push -q origin eval-pc >/dev/null 2>&1 || say "push failed: kept local"; }
side_wait() { while [ -e $OV/side.hold ] || [ -e $OV/side.pause ]; do sleep 60; done; }
exec 9>$OV/fct_after_window.lock; flock -n 9 || { say "already running"; exit 0; }

say "waiting for overnight/second_window.closed"
until [ -e $OV/second_window.closed ]; do sleep 300; done
while tmux has-session -t =b3 2>/dev/null || tmux has-session -t =b3-w1 2>/dev/null || tmux has-session -t =b3-w2 2>/dev/null; do sleep 300; done
# the final rows committed by their own lane first (up to 3 h), else go on and say so
n=0; while [ -n "$(cd $DEV && git status --porcelain -- research/v2/results/b3/rows.w*.jsonl)" ] && [ $n -lt 36 ]; do n=$((n + 1)); sleep 300; done
U=$(cd $DEV && git status --porcelain -- research/v2/results/b3/rows.w*.jsonl | awk '{print $2}' | xargs -r -n1 basename | paste -sd' ')
[ -n "$U" ] && alert "B3 rows not committed after 3 h ($U): FINISH_CHECK_TIME is regenerated on them as they are on disk"
cd $DEV
if ! git diff --quiet HEAD -- research/v2/finish_check_time.py; then
  alert "finish_check_time.py has uncommitted changes: not run (a script is committed before its numbers)"; exit 3
fi
SC=$(git log -1 --format=%h -- research/v2/finish_check_time.py)
side_wait
alert "window closed; regenerating FINISH_CHECK_TIME.md on the final B3 rows (finish_check_time.py $SC, stored data only)"

# 1. the earlier file kept beside, committed alone
EC=$(git log -1 --format=%h -- research/v2/results/b3/FINISH_CHECK_TIME.md)
ED=$(git log -1 --format=%cd --date=format-local:%Y-%m-%d -- research/v2/results/b3/FINISH_CHECK_TIME.md)
K=research/v2/results/b3/FINISH_CHECK_TIME.$ED.md
if ! git -C $DEV ls-files --error-unmatch $K >/dev/null 2>&1; then   # (2026-12-15) also when an earlier try wrote it but did not commit it
  git show $EC:research/v2/results/b3/FINISH_CHECK_TIME.md > $DEV/$K.tmp && mv $DEV/$K.tmp $DEV/$K
  gc $K "FINISH_CHECK_TIME.$ED.md: the earlier file ($EC) kept beside before its regeneration on the final B3 rows (user, 2026-12-13)" \
    || { alert "commit of the kept file failed: stopped"; exit 3; }
fi
KC=$(git log -1 --format=%h -- $K)

# 2. the regeneration, read-only, side rules
side_wait
systemd-run --user --wait --collect --quiet --unit=fct-regen --slice=app-side.slice -p AllowedCPUs=5 -p Nice=19 -p CPUWeight=1 \
  -p IOWeight=1 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p MemoryMax=2G -p MemorySwapMax=0 \
  -p WorkingDirectory=$DEV -p StandardOutput=append:$HOME/proviso-logs/fct_regen.out -p StandardError=append:$LOG -E HOME=$HOME \
  $HOME/proviso-work/venv/bin/python research/v2/finish_check_time.py
rc=$?
if [ $rc -ne 0 ]; then alert "finish_check_time.py exit $rc: nothing committed but the kept file ($KC); see $LOG"; exit 3; fi

# 3. the numbers, one file per commit
gc research/v2/results/b3/FINISH_CHECK_TIME.md "FINISH_CHECK_TIME.md: regenerated on the final B3 rows, each figure's clock stated (finish_check_time.py $SC; user, 2026-12-13)" \
  || { alert "commit of FINISH_CHECK_TIME.md failed"; exit 3; }
MC=$(git log -1 --format=%h -- research/v2/results/b3/FINISH_CHECK_TIME.md)
gc research/v2/results/b3/finish_check_time.json "finish_check_time.json: the data behind FINISH_CHECK_TIME.md $MC (final B3 rows)" \
  || alert "commit of finish_check_time.json failed"
JC=$(git log -1 --format=%h -- research/v2/results/b3/finish_check_time.json)
push
alert "FINISH_CHECK_TIME.md regenerated: $MC (data $JC, kept file $KC FINISH_CHECK_TIME.$ED.md, script $SC)"
