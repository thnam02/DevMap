#!/bin/bash
# cloud/loadguard.sh (user, 2026-12-21 ~03:40Z): "the cost audit and the ordering analysis come BEFORE NameRTS ...
# Reserve 6 CPUs for them ... If nothing finishes within 30 minutes, pause the youngest NameRTS job (it resumes
# afterwards). Keep the load at or below 16 on the 16 CPUs." Every 60 s, at most one action per 4 minutes:
#   hold    while any audit (or ordering) job waits for a slot: ~/cloud-queue/prio.hold, so no new NameRTS job starts
#           (cloud/slot.sh); disk.hold is set beside it for NameRTS waiters that run the slot.sh of before this rule
#           (cloud/diskgrow.sh does not lift disk.hold while prio.hold exists). Lifted when no audit job waits.
#   pause   the youngest running NameRTS unit (cj-nriso-*) is frozen (systemctl freeze: nothing killed, it continues
#           where it stopped; ~/cloud-queue/loadpause/UNIT marks it, cloud/memguard.sh leaves it alone) when
#           (a) the 1- and 5-minute CPU demand (tasks running or ready) are both over 16, or
#           (b) an audit job has waited 30 minutes with no NameRTS job finished in that time, and the 1-minute load
#               leaves the audit jobs no room (over 13: a waiting job needs load + its CPUs within 14 or 16)
#   resume  the earliest paused unit is thawed when no audit job waits and the 1- and 5-minute load are at most 12
#           (a NameRTS job adds about 4).
# Timing measured on the cloud enters no timing table; a pause shows in the job's wall time only.
Q=/home/thnam/cloud-queue; LP=$Q/loadpause; L=/home/thnam/cloud-logs/loadguard.log
C=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice
mkdir -p $LP
log() { echo "$(date -u +%FT%TZ) loadguard: $*" >> $L; }
exec 9>/tmp/loadguard.lock; flock -n 9 || exit 0
log start
last=$(date +%s); wsince=; nr_prev=$(ls $C | grep -c '^cj-nriso-.*\.service$'); fin=$(date +%s)
while true; do
  # (2026-12-21 ~03:55Z) l1: tasks running or ready to run (procs_running), mean over the last minute (12 samples);
  # l5: the mean of the last 5 such minutes. The load average also counts tasks waiting for the disk.
  now=$(date +%s); l1=$(awk '{s += $1} END {print int(s / NR + 0.5)}' /tmp/loadguard.samples 2>/dev/null || echo 0)
  echo $l1 >> /tmp/loadguard.minutes; tail -n 5 /tmp/loadguard.minutes > /tmp/loadguard.m5; mv /tmp/loadguard.m5 /tmp/loadguard.minutes
  l5=$(awk '{s += $1} END {print int(s / NR + 0.5)}' /tmp/loadguard.minutes); : > /tmp/loadguard.samples
  # (05:55Z) real slot.sh processes only, one per key (a command line that merely mentions slot.sh is not a waiter)
  w=$(pgrep -af 'cloud/slot.sh [0-9]+ [0-9]+ (audit|order) ' | awk '$3 ~ /cloud\/slot\.sh$/ && !seen[$7]++' | wc -l)
  # (05:55Z) the job listed first holds the others only until its unit runs (B1b sympy waited 05:20-05:46Z, then the
  # hold would have kept every other NameRTS job back for its whole run)
  pf=0; [ -s $Q/nriso-first ] && ! systemctl --user is-active -q cj-$(cat $Q/nriso-first)-c0.service && pf=1
  nr=$(ls $C | grep -c '^cj-nriso-.*\.service$'); [ $nr -lt $nr_prev ] && fin=$now; nr_prev=$nr
  # (user, 2026-12-21 ~03:50Z) also while cloud/sympy_next.sh lists a sympy NameRTS job first (~/cloud-queue/nriso-first)
  if [ $w -gt 0 ] || [ $pf = 1 ]; then
    # (05:55Z) rule (b) times audit waits only, not a job listed first
    if [ $w -gt 0 ]; then [ -n "$wsince" ] || wsince=$now; else wsince=; fi
    [ -e $Q/prio.hold ] || { echo "$(date -u +%FT%TZ) $w audit jobs waiting; first: $(cat $Q/nriso-first 2>/dev/null)" > $Q/prio.hold; log "hold: $w audit jobs waiting, first: $(cat $Q/nriso-first 2>/dev/null); no other new NameRTS job"; }
    [ -e $Q/disk.hold ] || { touch $Q/disk.hold; echo prio > $Q/disk.hold.by; }
  else
    wsince=
    if [ -e $Q/prio.hold ]; then rm -f $Q/prio.hold; log "hold lifted: no audit job waits, no NameRTS job listed first waiting"
      [ "$(cat $Q/disk.hold.by 2>/dev/null)" = prio ] && rm -f $Q/disk.hold $Q/disk.hold.by; fi
  fi
  if [ $(( now - last )) -ge 240 ]; then
    why=
    [ $l1 -gt 16 ] && [ $l5 -gt 16 ] && why="load $l1/$l5 over 16"
    [ -z "$why" ] && [ -n "$wsince" ] && [ $(( now - wsince )) -ge 1800 ] && [ $(( now - fin )) -ge 1800 ] && [ $l1 -gt 13 ] && \
      why="audit jobs waiting 30 min, no NameRTS job finished, load $l1"
    # (user, 2026-12-21 ~11:55Z) until B1c's plain runs end, no unit is frozen to wait: cloud/memguard.sh stops and
    # requeues NameRTS instead, and NameRTS starts only after the B1c runs and warm-base replays (cloud/slot.sh)
    pgrep -f 'cloud/(b1c|b1ct|wr2)_sched.py' > /dev/null && why=
    if [ -n "$why" ]; then
      young=; yt=0
      # (2026-12-21 ~04:00Z) when every NameRTS unit is paused and the demand still exceeds 16 (an audit unit declares 1
      # CPU and uses about 3), the youngest audit unit (cj-da-*) is paused instead, by rule (a) only
      pat=cj-nriso-; nn=0
      for d in $C/cj-nriso-*.service; do [ -d $d ] || continue; u=$(basename $d .service)
        [ "$(systemctl --user show -p FreezerState --value $u.service)" = running ] && nn=$((nn + 1)); done
      [ $nn = 0 ] && case "$why" in load*) pat=cj-da- ;; esac
      for d in $C/$pat*.service; do [ -d $d ] || continue; u=$(basename $d .service)
        [ "$(systemctl --user show -p FreezerState --value $u.service)" = running ] || continue
        # (06:45Z) never the NameRTS job listed first (user: sympy "must not wait at the back"; paused 06:40Z as youngest)
        [ -s $Q/nriso-first ] && [ "$u" = "cj-$(cat $Q/nriso-first)-c0" ] && continue
        t=$(systemctl --user show -p ActiveEnterTimestampMonotonic --value $u.service); [ "$t" -gt $yt ] && { yt=$t; young=$u; }
      done
      if [ -n "$young" ]; then
        systemctl --user freeze $young.service && { date -u +%FT%TZ > $LP/$young; log "PAUSE $young (youngest ${pat%-}): $why"; last=$now; }
      fi
    # (04:45Z) a paused audit unit resumes on the last minute's demand alone (the 5-minute mean lags: 9.5 of 16 CPUs
    # were busy with 7 audit units paused)
    elif [ $l1 -le 12 ] && ls $LP | grep -q '^cj-da-'; then
      first=$(ls -tr $LP | grep '^cj-da-' | head -1)
      systemctl --user thaw $first.service 2>/dev/null; rm -f $LP/$first; log "RESUME $first (audit first): load $l1/$l5"; last=$now
    # (2026-12-21 04:05Z, user: "never leave a slot empty while work is queued") also when audit jobs wait but memory,
    # not CPU, holds them (MemAvailable under 15 GiB + an audit unit's 6): a paused unit keeps its memory, so resuming it
    # takes none from them and uses the idle CPUs
    elif { [ $w = 0 ] || [ $(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo) -lt 21 ] || \
           [ $(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo) -lt $(( 21 + $(cat /tmp/cloudjobs/da-* 2>/dev/null | awk -v n=$(date +%s) '$3 && n - $3 < 600 {s += $2} END {print s + 0}') )) ]; } && \
         [ $l1 -le 12 ] && [ $l5 -le 12 ]; then
      first=$(ls -tr $LP 2>/dev/null | head -1)
      if [ -n "$first" ]; then
        systemctl --user thaw $first.service 2>/dev/null; rm -f $LP/$first; log "RESUME $first: no audit job waits, load $l1/$l5"; last=$now
      fi
    fi
  fi
  # a paused unit that ended (stopped from outside) is forgotten
  for f in $LP/*; do [ -e "$f" ] || continue; [ -d $C/$(basename $f).service ] || { rm -f $f; log "$(basename $f) ended while paused"; }; done
  for i in $(seq 12); do awk '/^procs_running/{print $2 - 1}' /proc/stat >> /tmp/loadguard.samples; sleep 5; done
done
