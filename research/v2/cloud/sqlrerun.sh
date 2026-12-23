#!/bin/bash
# cloud/sqlrerun.sh (user, 2026-12-23 ~18:50Z; B1C_PREREG.md): sqlalchemy ValueRTS-only rerun of the 54 pairs other
# than the trial's (3, 31), 11 workers, one pair at a time on logical CPUs 30,31 which no other job shares
# (~/cloud-queue/b1ct.reserved_cpus, kept free by cloud/b1ct_sched.py), tier 1: the step-4 cap is lowered by one while it
# runs so that its place is never taken by a later round (tier rule); nothing is paused. The scheduler never launches
# sqlalchemy itself (all ranks in b1ct.rerun_hold.json). Keys b1ct-sqlalchemy-rN-vr11-aK (outside the scheduler's key
# pattern). Load average logged at the start and end of each pair; a pair whose job ends without exit 0 is tried once more.
H=/home/thnam; V=$H/proviso-dev/research/v2; Q=$H/cloud-queue; LOG=$H/cloud-logs/sqlrerun.log
PY=$H/proviso-work/v2/nrbench-venvs/sqlalchemy/bin/python
RANKS=${SQLRERUN_RANKS:-$(python3 -c "
import json; print(' '.join(str(r) for r in sorted({json.loads(l)['rank'] for l in open('$V/results/b1c/sqlalchemy/tools.jsonl')}) if r not in (3, 31)))")}
log() { echo "$(date -u +%FT%TZ) $*" >> $LOG; }
exec 9>/tmp/sqlrerun.lock; flock -n 9 || { echo "already running"; exit 1; }
echo 30,31 > $Q/b1ct.reserved_cpus
[ -e $Q/b1c.cap.before-sqlrerun ] || cp $Q/b1c.cap $Q/b1c.cap.before-sqlrerun
c=$(awk '{print $1}' $Q/b1c.cap.before-sqlrerun); echo $((c - 1)) > $Q/b1c.cap.new; mv $Q/b1c.cap.new $Q/b1c.cap
log "BEGIN ranks: $RANKS ($(echo $RANKS | wc -w) pairs); cap $(cat $Q/b1c.cap); reserved 30,31"
done_ok() { grep -q '"exit": 0' $V/results/cloud/jobs/$1.json 2>/dev/null; }
for rk in $RANKS; do
  for a in 1 2; do
    key=b1ct-sqlalchemy-r$rk-vr11-a$a
    if done_ok $key; then break; fi
    log "START $key load $(cut -d' ' -f1-3 /proc/loadavg)"
    bash $V/cloud/cjob.sh $key 3 1 audit /usr/bin/env B1C_MACHINE=cloud PROVISO_TEST_TIMEOUT=3600 B1C_TOOLS= PROVISO_WORKERS=11 \
      B1C_CPUS=30,31 $PY -u $V/b1c_tools.py pair sqlalchemy $rk >> $H/cloud-logs/b1ct-cjob.log 2>&1
    log "END $key rc $? load $(cut -d' ' -f1-3 /proc/loadavg) record $(grep -o '"exit": [-0-9]*' $V/results/cloud/jobs/$key.json 2>/dev/null)"
    done_ok $key && break
    [ $a = 2 ] && log "FAULT $key: two runs without exit 0; left aside"
  done
done
cp $Q/b1c.cap.before-sqlrerun $Q/b1c.cap.new; mv $Q/b1c.cap.new $Q/b1c.cap; rm -f $Q/b1c.cap.before-sqlrerun $Q/b1ct.reserved_cpus
log "DONE (cap $(cat $Q/b1c.cap))"
