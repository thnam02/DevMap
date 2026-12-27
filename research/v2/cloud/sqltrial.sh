#!/bin/bash
# cloud/sqltrial.sh (user, 2026-12-23 ~15:10Z; B1C_PREREG.md): the sqlalchemy trial, ValueRTS only, 11 workers, one
# pair at a time (rank 31 then rank 3), on logical CPUs 30,31 which no other job shares (~/cloud-queue/b1ct.reserved_cpus,
# kept free by cloud/b1ct_sched.py). Room: tier 3 (the "nrek" round) off, tier 4 launchers and pytest-impacted frozen
# (systemd scope, nothing killed), the step-4 cap lowered by one (cloud/slot.sh counts 16 declared CPUs); all restored
# at the end. Load average logged at the start and end of each run. Keys b1ct-sqlalchemy-rN-trial-a1 (outside the
# scheduler's key pattern: it never adopts or re-pins them); rows land in results/b1c/sqlalchemy/tools.jsonl (tools_on []).
H=/home/thnam; V=$H/proviso-dev/research/v2; Q=$H/cloud-queue; LOG=$H/cloud-logs/sqltrial.log; RANKS=${SQLTRIAL_RANKS:-"31 3"}
export XDG_RUNTIME_DIR=/run/user/$(id -u)
log() { echo "$(date -u +%FT%TZ) $*" >> $LOG; }
# job wrappers (cjob.sh, its slot.sh waiter and the job) are left out: a frozen slot.sh waiter holds /tmp/cloudslot.lock
# and blocks every job start (15:16-15:22Z on 23 Dec)
desc() { local p=$1; grep -q cjob.sh /proc/$p/cmdline 2>/dev/null && return; echo $p; for c in $(pgrep -P $p); do desc $c; done; }
cp $Q/b1c.cap $Q/b1c.cap.before-trial; cp $Q/b1ct.rounds $Q/b1ct.rounds.before-trial
echo 30,31 > $Q/b1ct.reserved_cpus
grep -vx nrek $Q/b1ct.rounds.before-trial > $Q/b1ct.rounds.new; mv $Q/b1ct.rounds.new $Q/b1ct.rounds
c=$(awk '{print $1}' $Q/b1c.cap.before-trial); echo $((c - 1)) > $Q/b1c.cap.new; mv $Q/b1c.cap.new $Q/b1c.cap
pids=""
for s in nrfill impall $(tmux ls -F '#{session_name}' | grep '^nriso-heldout-'); do
  pp=$(tmux list-panes -t $s -F '#{pane_pid}' 2>/dev/null | head -1); [ -n "$pp" ] && pids="$pids $(desc $pp | tr '\n' ' ')"
done
live=""; for p in $pids; do [ -d /proc/$p ] && live="$live $p"; done; pids=$live   # a pid that has exited makes busctl fail
n=$(echo $pids | wc -w)
busctl --user call org.freedesktop.systemd1 /org/freedesktop/systemd1 org.freedesktop.systemd1.Manager StartTransientUnit \
  "ssa(sv)a(sa(sv))" sqltrial-pause.scope fail 1 PIDs au $n $pids 0 && sleep 2 && systemctl --user freeze sqltrial-pause.scope
log "PAUSE tier 3 (rounds: $(tr '\n' ' ' < $Q/b1ct.rounds)), tier 4 + pytest-impacted frozen ($n processes, $(systemctl --user show -p FreezerState --value sqltrial-pause.scope)); cap $(cat $Q/b1c.cap); reserved 30,31"
for rk in $RANKS; do
  key=b1ct-sqlalchemy-r$rk-trial-a1
  log "START $key load $(cut -d' ' -f1-3 /proc/loadavg)"
  bash $V/cloud/cjob.sh $key 3 1 audit /usr/bin/env B1C_MACHINE=cloud PROVISO_TEST_TIMEOUT=3600 B1C_TOOLS= PROVISO_WORKERS=11 \
    B1C_CPUS=30,31 /home/thnam/proviso-work/v2/nrbench-venvs/sqlalchemy/bin/python -u $V/b1c_tools.py pair sqlalchemy $rk \
    >> $H/cloud-logs/b1ct-cjob.log 2>&1
  log "END $key rc $? load $(cut -d' ' -f1-3 /proc/loadavg) record $(grep -o '"exit": [-0-9]*' $V/results/cloud/jobs/$key.json 2>/dev/null)"
done
systemctl --user thaw sqltrial-pause.scope
cp $Q/b1ct.rounds.before-trial $Q/b1ct.rounds.new; mv $Q/b1ct.rounds.new $Q/b1ct.rounds
cp $Q/b1c.cap.before-trial $Q/b1c.cap.new; mv $Q/b1c.cap.new $Q/b1c.cap
rm -f $Q/b1ct.reserved_cpus
log "RESUME tier 3 + 4 + pytest-impacted (rounds $(tr '\n' ' ' < $Q/b1ct.rounds), cap $(cat $Q/b1c.cap)); trial done"
