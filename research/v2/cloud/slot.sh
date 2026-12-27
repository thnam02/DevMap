#!/bin/bash
# cloud/slot.sh RESERVE_GIB CPUS KIND KEY (cloud, user 2026-12-20): wait for room for one job on the cloud machine:
#   CPUs   the running jobs' declared CPUs (/tmp/cloudjobs/<key>: "cpus reserve_gib start") + CPUS <= 16; an equivalence
#          check not registered (started before this rule) counts 1
#   memory MemAvailable, less the reserve of jobs started in the last 10 minutes (not yet grown), >= 15 GiB + RESERVE_GIB
#   order  the trace first (user, 2026-12-20): a job that is not KIND trace also waits while any trace job waits
# The lock (/tmp/cloudslot.lock) is held only while checking, never while waiting, so a trace job arriving later is
# never stuck behind a waiting job. On return the job is registered; the caller removes /tmp/cloudjobs/KEY at its end.
res=$1; cpus=$2; kind=$3; key=$4
mkdir -p /tmp/cloudjobs /tmp/cloudwait
[ "$kind" = trace ] && echo $cpus > /tmp/cloudwait/$key
# (user, 2026-12-21) "use all 16 CPUs: trace first, NameRTS with the rest": a trace job or a check may also start when the
# 1-minute load plus the CPUs of jobs started in the last 2 minutes plus its own CPUs stays within 16 (declared CPUs of
# NameRTS chunks run above their real use); NameRTS (and every other kind) also waits while a check waits.
mkdir -p /tmp/cloudwait-eq; [ "$kind" = equiv ] && echo $cpus > /tmp/cloudwait-eq/$key
while true; do
  (
    flock 9
    now=$(date +%s); used=0; young=0
    for f in /tmp/cloudjobs/*; do [ -e "$f" ] || continue
      read c r t < $f; used=$(( used + c )); [ -n "$t" ] && [ $(( now - t )) -lt 600 ] && young=$(( young + r )); done
    ne=$(pgrep -fc "cloud/equiv.py run"); nr=$(ls /tmp/cloudjobs | grep -c '^equiv-'); [ $ne -gt $nr ] && used=$(( used + ne - nr ))
    m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
    tw=$(ls /tmp/cloudwait | grep -vxc "$key"); te=$(ls /tmp/cloudwait-eq | grep -vxc "$key")
    # (2026-12-21 ~03:55Z) CPU demand, not the load average: the load average also counts tasks waiting for the disk
    # (03:50Z: load 17.6 with 12 of 16 CPUs busy, audit jobs waiting with CPUs idle). load = tasks running or ready
    # to run (/proc/stat procs_running, less this check's own), the mean of 5 samples over 2 s, rounded up
    load=$(for i in 1 2 3 4 5; do awk '/^procs_running/{print $2 - 1}' /proc/stat; sleep 0.4; done | awk '{s += $1} END {print int(s / NR + 0.999)}'); fresh=0
    for f in /tmp/cloudjobs/*; do [ -e "$f" ] || continue; read c r t < $f; [ -n "$t" ] && [ $(( now - t )) -lt 120 ] && fresh=$(( fresh + c )); done
    room=0; [ $(( used + cpus )) -le 16 ] && room=1
    { [ "$kind" = trace ] || [ "$kind" = equiv ]; } && [ $(( load + fresh + cpus )) -le 16 ] && room=1
    # (2026-12-20 night watch) declared CPUs over-count (a check declares 4, uses ~1 most of the time): other kinds
    # (NameRTS) may also start by load, with 2 CPUs kept free for the trace and the checks
    [ "$kind" != trace ] && [ "$kind" != equiv ] && [ $(( load + fresh + cpus )) -le 14 ] && room=1
    # (user, 2026-12-21 ~03:40Z) "Keep the load at or below 16" and the audit before NameRTS: no job starts when the
    # 1-minute load plus the CPUs of jobs started in the last 2 minutes plus its own CPUs exceed 16; NameRTS does not
    # start while ~/cloud-queue/prio.hold exists (cloud/loadguard.sh: an audit or ordering job waits)
    [ $(( load + fresh + cpus )) -le 16 ] || room=0
    # (2026-12-21 ~03:50Z) except a NameRTS job cloud/sympy_next.sh lists first (~/cloud-queue/nriso-first)
    # (user, 2026-12-23 ~18:40Z) cloud/fillband.sh: load above 40 for 5 minutes stops tier 4 first and holds new tier-4 jobs
    [ -e /home/thnam/cloud-queue/fill.hold4 ] && [ "$kind" = nriso ] && room=0
    [ -e /home/thnam/cloud-queue/prio.hold ] && [ "$kind" = nriso ] && ! grep -qx "${key%-c*}" /home/thnam/cloud-queue/nriso-first 2>/dev/null && room=0
    # (user, 2026-12-21) disk: while the root filesystem has under 25 GB free (cloud/diskgrow.sh writes
    # ~/cloud-queue/disk.hold), log-heavy jobs (NameRTS, which writes nr-logs) do not start; the trace and checks may
    # (2026-12-21 05:50Z) except the job ~/cloud-queue/nriso-first lists while the hold is only loadguard's mirror of
    # prio.hold (disk.hold.by = prio): the mirror holds the waiters started before the prio rule, not the job listed first
    [ -e /home/thnam/cloud-queue/disk.hold ] && [ "$kind" = nriso ] && \
      ! { [ "$(cat /home/thnam/cloud-queue/disk.hold.by 2>/dev/null)" = prio ] && grep -qx "${key%-c*}" /home/thnam/cloud-queue/nriso-first 2>/dev/null; } && room=0
    # (user, 2026-12-21 ~11:55Z) until B1c's plain runs end (cloud/b1c_sched.py running): NameRTS gets only what is left
    # after the B1c runs and the warm-base replays: it starts only when none of them waits for a slot, and only with
    # 25 GiB kept free (MemAvailable less young reserves >= 25 + its reserve)
    if [ "$kind" = nriso ] && pgrep -f 'cloud/(b1c|b1ct|wr2)_sched.py' > /dev/null; then
      # (user, 2026-12-21 ~18:40Z) NameRTS takes the cores B1c's plain runs (and the round-2 replay) leave free of the 16:
      # by declared CPUs only (B1c run 1, replay unit 2, NameRTS job 3), not by the load
      # (user, 2026-12-22) B1c back to 24: by logical CPUs of 32, B1c's from b1c.state, NameRTS's declared; not the load
      bc=$(sed -n 's/.* cpus \([0-9]*\).*/\1/p' /home/thnam/cloud-queue/b1c.state 2>/dev/null); bc=${bc:-32}
      nc=$(cat /tmp/cloudjobs/nriso-* 2>/dev/null | awk '{s += $1} END {print s + 0}')
      # (22 Dec 07:45Z) a NameRTS chunk starts only with 2 logical CPUs to spare (a long B1c run's handover briefly
      # holds one more core); memguard still stops one only past 32
      room=0; [ $(( bc + nc + cpus )) -le 30 ] && room=1
      # the holds above still apply (prio.hold, disk.hold), as written there
      [ -e /home/thnam/cloud-queue/prio.hold ] && ! grep -qx "${key%-c*}" /home/thnam/cloud-queue/nriso-first 2>/dev/null && room=0
      [ -e /home/thnam/cloud-queue/disk.hold ] && \
        ! { [ "$(cat /home/thnam/cloud-queue/disk.hold.by 2>/dev/null)" = prio ] && grep -qx "${key%-c*}" /home/thnam/cloud-queue/nriso-first 2>/dev/null; } && room=0
      pgrep -af 'cloud/slot.sh [0-9]+ [0-9]+ [a-z]+ (b1c|b1ct|wb|wr2|smk)-' | awk '$3 ~ /cloud\/slot\.sh$/' | grep -q . && room=0
      [ $(( m - young )) -ge $(( 25 + res )) ] || room=0
    fi
    # (user, 2026-12-21 ~13:00Z) "NameRTS stays held on the cloud until the replays and B1c's plain runs no longer need
    # the cores": no NameRTS job starts while the B1c scheduler runs or any warm-base replay runs or waits
    # (superseded for B1c and the round-2 replay by the user's rule of ~18:40Z above; round 1's replays are done)
    if [ "$kind" = nriso ] && { ls /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice | grep -q '^cj-wb-' || \
         pgrep -af 'cloud/slot.sh [0-9]+ [0-9]+ [a-z]+ wb-' | grep -q .; }; then room=0; fi
    # (user, 2026-12-21 ~18:40Z) a B1c run: up to ~/cloud-queue/b1c.cap runs (24 or 16, set by cloud/b1c_sched.py), CPU
    # demand within the same number; beside NameRTS only while all declared CPUs stay within 16, else it waits and
    # cloud/memguard.sh stops NameRTS
    # (2026-12-22) step 4's tool runs (b1ct-) count as B1c runs
    case $key in b1c-*|b1ct-*)
      top=$(cat /home/thnam/cloud-queue/b1c.cap 2>/dev/null); top=${top:-16}
      nb=$(ls /tmp/cloudjobs | grep -cE '^b1ct?-'); nn=$(ls /tmp/cloudjobs | grep -c '^nriso-')
      # (22:15Z) no CPU-demand test: places are bounded by cores and placement (cloud/b1c_sched.py); demand peaks of
      # 22-35 with the replay running held starts for one to two minutes each
      # (user, 2026-12-22) B1c never waits for NameRTS: cloud/memguard.sh stops NameRTS when the two pass 32
      room=0; [ $(( nb + cpus )) -le $top ] && room=1 ;;
    esac
    # (2026-12-22) B1c's smoke tests of the other tools (keys smk-*; user 12:25Z, item B): B1c work, ahead of NameRTS on
    # the old benchmarks; within the 32 logical CPUs with B1c's (b1c.state) and NameRTS's declared
    # CPUs (cloud/memguard.sh stops the youngest NameRTS job while one waits, as for a B1c run)
    case $key in smk-*)
      bc=$(sed -n 's/.* cpus \([0-9]*\).*/\1/p' /home/thnam/cloud-queue/b1c.state 2>/dev/null); bc=${bc:-32}
      nc=$(cat /tmp/cloudjobs/nriso-* /tmp/cloudjobs/smk-* 2>/dev/null | awk '{s += $1} END {print s + 0}')
      # (13:09Z) no count limit: a waiter held by a count could not be helped by stopping NameRTS, and memguard stopped
      # three NameRTS jobs for one such waiter (13:07-13:08Z); a smoke test waits only for CPUs
      room=0; [ $(( bc + nc + cpus )) -le 32 ] && room=1 ;;
    esac
    # (user, 2026-12-21 ~18:52Z) the warm-base round-2 work runs on four cores of its own (cloud/b1c_sched.py): memory only
    case $key in wr2-*|wp2-*) room=1 ;; esac
    # NameRTS only when neither a B1c candidate nor a replay unit waits
    if [ "$kind" = nriso ]; then
      [ "$(cut -d' ' -f1 /home/thnam/cloud-queue/b1c.state 2>/dev/null)" = 0 ] || room=0
      grep -q waiting /home/thnam/cloud-queue/wr2.state 2>/dev/null && room=0
    fi
    order=0; [ "$kind" = trace ] && order=1; [ "$kind" = equiv ] && [ $tw = 0 ] && order=1; [ $tw = 0 ] && [ $te = 0 ] && order=1
    if [ $room = 1 ] && [ $(( m - young )) -ge $(( 15 + res )) ] && [ $order = 1 ]; then
      echo "$cpus $res $now" > /tmp/cloudjobs/$key; rm -f /tmp/cloudwait/$key /tmp/cloudwait-eq/$key; exit 0
    fi
    exit 1
  ) 9>/tmp/cloudslot.lock && exit 0
  sleep 20
done
