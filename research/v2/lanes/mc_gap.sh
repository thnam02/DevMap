#!/bin/bash
# mc_gap.sh (user, 2026-12-15): two one-off MISS_CAUSES jobs after the second window, before the v2.5.1 ablation goes
# on. The ablation had started (xarray, 13:17Z) before the user's message, so they run in the gap between its xarray
# and sqlalchemy parts. after_window_side.sh holds the side lock for a whole part (flock), and on Linux >= 4.20 the
# waiters of an exclusive flock are queued in order, so the jobs queue for the lock before xarray's part ends and the
# ablation's next flock comes after them:
#   1. B1 sympy 8fcd3ac17435 with MemoryMax 4G (one-off exception: killed at 2 GB; user, 2026-12-15). It is the
#      loop's own waiting unit mc-sympy (miss_causes_run.sh), its limit raised to 4G for the rest of its run (this
#      one pair is left); abl251.pending is moved aside only until it has passed the side gate, then put back.
#   2. The 3 B1b pytest records of 2026-12-14 12:22Z, kept as superseded and redone (miss_causes.py b7257400 places
#      pytest's generated _version.py) by mc_held_turn.py, while this script holds the side lock.
#   3. MISS_CAUSES.md regenerated and committed.
# Side slice, Nice 19, the memory guard (sidegate) as every side job. Tmux mcgap.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results
SQ=$HOME/proviso-work/venv/bin/python; LOCK=$OV/side.lock; PEND=$OV/abl251.pending; AS=$PEND.aside-for-mc4g
L=$HOME/proviso-logs/resume.log; A=$HOME/proviso-logs/nightwatch.alerts; LOG=$HOME/proviso-logs/misscause.log
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
MC=$W/swe/misscause; IDS="pytest-dev__pytest-11148 pytest-dev__pytest-11178 pytest-dev__pytest-8428"
SY=$W/sympy/misscause/8fcd3ac17435.json
log() { echo "$(date -u +%FT%TZ) mc_gap: $*" >> $L; }
say() { echo "$(date -u +%FT%TZ) mc_gap: $*" | tee -a $L >> $A; }
putback() { if [ -e $AS ]; then if [ -e $PEND ]; then rm -f $AS; else mv $AS $PEND; fi; log "abl251.pending put back"; fi; }
stop() { putback; say "$*: stopped"; exit 3; }
trap putback EXIT
killed() { journalctl --user -u $1 --since "$2" --no-pager 2>/dev/null | grep -cE 'oom-kill|code=killed|OOM killer'; }
c() { cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }; }
exec 7>$OV/mc_gap.lock; flock -n 7 || exit 0

# 0. where things stand
[ -e $OV/second_window.closed ] && [ ! -e $OV/side.hold ] || stop "the second window is not closed"
systemctl --user is-active -q abl251-xarray || stop "abl251-xarray is not running: the gap is not ahead"
pid=$(systemctl --user show mc-sympy -p MainPID --value)
[ "${pid:-0}" -gt 0 ] || stop "mc-sympy is not running"
[ -e $SY ] && stop "8fcd3ac17435's record exists already"
grep -a 'sympy' $LOG | tail -1 | grep -q 'waiting for the v2.5.1 ablation before miss_causes sympy 8fcd3ac174' \
  || stop "mc-sympy is not waiting before 8fcd3ac174"
ino=$(stat -c %i $LOCK)
say "start: MISS_CAUSES B1 sympy 8fcd3ac17435 (4G, one-off) and the 3 B1b pytest records, in the gap after the ablation's xarray part"

# 1. B1 sympy at 4G: mc-sympy queues for the side lock behind xarray's part
systemctl --user set-property --runtime mc-sympy MemoryMax=4G MemorySwapMax=0
[ "$(systemctl --user show mc-sympy -p MemoryMax --value)" = 4294967296 ] || stop "mc-sympy MemoryMax not raised"
log "mc-sympy MemoryMax 4G (one-off, user 2026-12-15)"
[ -e $PEND ] && mv $PEND $AS && log "abl251.pending moved aside until mc-sympy passes the side gate"
for k in $(seq 450); do   # its gate looks every 300 s
  grep -qE "^[0-9]+: -> FLOCK +ADVISORY +WRITE +$pid [0-9a-f:]+:$ino " /proc/locks && break
  ls -l /proc/$pid/fd 2>/dev/null | grep -q 'side.lock' && ! systemctl --user is-active -q abl251-xarray && break
  systemctl --user is-active -q mc-sympy || stop "mc-sympy ended before it queued for the side lock"
  sleep 2
done
putback
grep -qE "^[0-9]+: -> FLOCK +ADVISORY +WRITE +$pid [0-9a-f:]+:$ino " /proc/locks \
  || ls -l /proc/$pid/fd 2>/dev/null | grep -q 'side.lock' || stop "mc-sympy did not queue for the side lock in 15 min"
log "mc-sympy queued for the side lock (pid $pid)"
sleep 5
# 2. this script queues next (behind mc-sympy), before the ablation's next part
systemctl --user is-active -q abl251-sqlalchemy && stop "the ablation's sqlalchemy part started first"
log "queued for the side lock behind mc-sympy"
exec 8>>$LOCK; flock 8
log "holds the side lock"
t0=$(systemctl --user show mc-sympy -p ActiveEnterTimestamp --value)
while systemctl --user is-active -q mc-sympy; do sleep 10; done
k=$(killed mc-sympy "$(date -u -d "$t0" '+%F %T')")
if [ -e $SY ] && python3 -c "import json,sys; sys.exit(1 if json.load(open('$SY')).get('error') else 0)"; then say "B1 sympy 8fcd3ac17435 written at 4G ($(grep -a '8fcd3ac174' $LOG | tail -1))"
else say "B1 sympy 8fcd3ac17435 not written (kill lines $k; see misscause.log): not a result, not retried"; fi
systemctl --user is-active -q abl251-sqlalchemy && stop "abl251-sqlalchemy runs while this script holds the lock?"

# 3. the 3 B1b pytest records: superseded, then redone with the lock held
now=$(date -u +%FT%TZ)
for i in $IDS; do
  f=$MC/$i.json; [ -e $f ] || continue
  python3 -c "
import json, sys
r = json.load(open(sys.argv[1]))
print(json.dumps({'superseded': 'superseded $now: pytest stopped at start-up in the miss_causes tree (no src/_pytest/_version.py), read as fails to collect; redone with miss_causes.py b7257400 (user, 2026-12-15)', **r}))" $f >> $MC/superseded.jsonl \
    || stop "could not keep $i as superseded"
  mkdir -p $MC/superseded-files; mv $f $MC/superseded-files/$i.json
  [ -e $MC/$i-rerun.xml ] && mv $MC/$i-rerun.xml $MC/superseded-files/$i-rerun.xml
done
log "3 B1b pytest records kept as superseded (swe/misscause/superseded.jsonl)"
t1=$(date -u '+%F %T'); systemctl --user reset-failed mcgap-b1b23 2>/dev/null
systemd-run --user --wait --collect --quiet --unit=mcgap-b1b23 --slice=app-side.slice -p Nice=19 -p CPUWeight=1 -p IOWeight=1 \
  -p OOMScoreAdjust=900 -p LimitNOFILE=65536 -p MemoryMax=2G -p MemorySwapMax=0 -p CPUQuota=100% \
  -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$DEV \
  -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 -E HOME=$HOME \
  -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $SQ research/v2/mc_held_turn.py run b1b
rc=$?; k=$(killed mcgap-b1b23 "$t1"); log "mcgap-b1b23 exit $rc, kill lines $k"
exec 8>&-
log "side lock released"
bad=""
for i in $IDS; do
  f=$MC/$i.json
  ok=$(python3 -c "
import json, sys
r = json.load(open(sys.argv[1]))
rr = r.get('rerun') or {}
# a start-up error raises in miss_causes._pytest and lands in the record's 'error'; the old symptom must be gone
ok = (not r.get('error') and r.get('generated') and rr.get('files') is not None
      and '_pytest._version' not in json.dumps(r))
print('ok' if ok else 'bad')" $f 2>/dev/null)
  if [ "$ok" != ok ]; then
    bad="$bad $i"
    if [ -e $f ]; then mkdir -p $MC/failed; mv $f $MC/failed/$i.$(date -u +%Y%m%dT%H%M).json; fi
  fi
done
[ $rc = 0 ] && [ -z "$bad" ] || stop "B1b pytest redo failed (exit $rc, kill lines $k, not written or start-up error:$bad; set aside in swe/misscause/failed): MISS_CAUSES.md not regenerated"
say "3 B1b pytest records redone ($(for i in $IDS; do python3 -c "import json;r=json.load(open('$MC/$i.json'));print(r['id'].split('-')[-1]+':', r['generated']['version'], end=' ')"; done))"

# 4. the report
(cd $DEV/research/v2 && PROVISO_WORK=$W $SQ miss_causes.py write >> $LOG 2>&1) || stop "miss_causes.py write failed"
f=research/v2/results/b1/MISS_CAUSES.md
n=$(grep -m1 '^B1 pairs:' $DEV/$f)
c $f "MISS_CAUSES.md: B1 sympy 8fcd3ac174 (one 4G side run) and the 3 B1b pytest records redone (user, 2026-12-15; $n)" \
  || stop "commit of MISS_CAUSES.md failed"
(cd $DEV && GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap')
say "MISS_CAUSES.md regenerated: $(cd $DEV && git log -1 --format=%h -- $f) ($n)"
