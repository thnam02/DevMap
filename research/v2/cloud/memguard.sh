#!/bin/bash
# cloud/memguard.sh (night watch 2026-12-20; user: "keep 15 GiB free", trace first): every 20 s, while MemAvailable is
# under 15 GiB, the largest NameRTS unit (cj-nriso-*) is frozen (systemctl freeze: nothing killed, it continues where
# it stopped); a frozen unit is thawed when MemAvailable exceeds 15 GiB + 10 GiB margin. Trace jobs and checks are never
# frozen. (2026-12-21) A unit paused by cloud/loadguard.sh (~/cloud-queue/loadpause/UNIT) is left to it.
# A unit frozen for more than 2 h is reported in the log as stuck (the night watch decides).
L=/home/thnam/cloud-logs/memguard.log
C=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice
log() { echo "$(date -u +%FT%TZ) memguard: $*" >> $L; }
exec 9>/tmp/memguard.lock; flock -n 9 || exit 0
log start
declare -A since; dl=
# (user, 2026-12-22) "any NameRTS isolation job that the memory guard has stopped three times is left out": recorded as
# "isolation not run (cost)" with its peak memory and the number of stops (results/cloud/nriso_memory/JOB.json, read by
# nriso_compare.py; its pairs take the stored single-process rows, labelled), and not requeued. Its chunks that run go
# on. A job's stops: this log's memguard stop lines for any of its chunks, made from 2026-12-22T11:19:09Z (when the rule
# took effect; earlier stops, the 21 December deadlocks among them, were harness stalls and do not count: user,
# 2026-12-22), hand stops by the night watch not counted. A job left out keeps its pairs finished in isolation; only its
# unfinished pairs take the single-process rows (nriso_compare.py).
leftout() {   # $1 unit about to be stopped, $2 why; returns 0 when the job is left out (then no requeue)
  local u=$1 why=$2 k job n pk since=2026-12-22T11:19:09Z sf t
  k=${u#cj-nriso-}; job=${k%-c*}
  # (user, 2026-12-23: a left-out job rerun "under the three-stop rule counting from now") ~/cloud-queue/stopcount.since/JOB
  # (one ISO time, e.g. 2026-12-23T11:30:00Z): the job's stops count from max(2026-12-22T11:19:09Z, that time)
  sf=/home/thnam/cloud-queue/stopcount.since/$job
  if [ -s $sf ]; then t=$(head -1 $sf | tr -d ' \r\n'); [[ "$t" > "$since" ]] && since=$t; fi
  # (2026-12-22 12:55Z; user decided ~16:00Z: stops for a step-4 core or slot never count) only MEMORY stops count: B1C RULE stops made only to free a slot for
  # step 4 while memory was ample (MemAvailable >= 25 GiB in the line) are not counted; they are logged as before
  n=$(awk -v s="$since" '$1 >= s' /home/thnam/cloud-logs/memguard.log | grep -v 'NIGHT WATCH' | grep -E "cj-nriso-${job}-c[0-9]+ (\(youngest\) )?(stopped and requeued|stopped, LEFT OUT)" \
      | awk '!/B1C RULE/ {c++; next} { if (match($0, /MemAvailable [0-9]+ GiB/)) { v = substr($0, RSTART+13, RLENGTH-17) + 0; if (v < 25) c++ } } END {print c+0}')
  n=$(( n + 1 )); [ $n -ge 3 ] || return 1
  pk=$(cat $C/$u.service/memory.peak 2>/dev/null || cat $C/$u.service/memory.current 2>/dev/null || echo 0)
  python3 - "$job" "$n" "$pk" "$u" "$why" "$since" <<'PY'
import json, os, sys, time
job, n, pk, unit, why = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
since = sys.argv[6]
f = f"/home/thnam/proviso-dev/research/v2/results/cloud/nriso_memory/{job}.json"
b, p = job.split("-", 1)
# (user, 2026-12-23) held-out jobs (heldout-PROJECT): bench "held-out", as the stats' cases
d = json.load(open(f)) if os.path.exists(f) else {"bench": "held-out" if b == "heldout" else b.upper().replace("B1B", "B1b"), "project": p, "chunk": "all",
     "pair_ids": "all", "status": "isolation not run (cost)", "decided": "user, 2026-12-22: a NameRTS isolation job the "
     "memory guard has stopped three times is left out, recorded with its peak memory and the number of stops; the "
     "stored single-process rows for its pairs, labelled", "machine": "cloud", "stops_detail": []}
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
# (user, 2026-12-23) a job left out before and rerun with stops counted from a later time: the earlier record is kept
# (stops_detail goes on; its count, peak and why under "earlier_counts"), "count_from" names the time of the new count
if since != "2026-12-22T11:19:09Z" and d.get("count_from") != since:
    d.setdefault("earlier_counts", []).append({"count_from": d.get("count_from", "2026-12-22T11:19:09Z"),
                                               **{k: d[k] for k in ("stops", "peak_mib_seen", "peak_gib_seen", "why",
                                                                    "counted_stops_detail") if k in d}})
    d["count_from"] = since
    d["peak_mib_seen"] = 0
d["stops_detail"].append(f"{now} {unit}: {why}")
d["stops"] = n
d["peak_mib_seen"] = max(d.get("peak_mib_seen", 0), pk // 1048576)
d["peak_gib_seen"] = round(d["peak_mib_seen"] / 1024, 1)
d["why"] = (f"peak {d['peak_gib_seen']} GiB measured before its last stop, of 125 GiB on the machine; it was stopped by "
            f"the memory guard {n} times; running it alone would have held up the other jobs")
os.makedirs(os.path.dirname(f), exist_ok=True)
open(f + ".new", "w").write(json.dumps(d, indent=1) + "\n"); os.replace(f + ".new", f)
PY
  log "LEFT OUT (cost): $u stopped, not requeued: memory guard stop $n of job $job (rule: 3), peak $(( pk / 1073741824 )) GiB; $why"
  return 0
}
nrstop() {   # stop and requeue one NameRTS unit: the stop marker first, so cjob.sh records it as stopped, not a success
  local u=$1 why=$2
  mkdir -p /home/thnam/cloud-queue/requeue /home/thnam/cloud-queue/stopped
  local lo=0 ma
  ma=$(sed -n 's/.*MemAvailable \([0-9]*\) GiB.*/\1/p' <<< "$why")
  if [ -n "$ma" ] && [ "$ma" -lt 25 ]; then leftout $u "B1C RULE: $why" && lo=1; fi
  [ $lo = 1 ] || touch /home/thnam/cloud-queue/requeue/${u#cj-}; date -u +%FT%TZ > /home/thnam/cloud-queue/stopped/${u#cj-}
  rm -f /home/thnam/cloud-queue/loadpause/$u
  systemctl --user thaw $u.service 2>/dev/null; systemctl --user stop $u.service; unset since[$u]
  [ $lo = 1 ] || log "B1C RULE: $u stopped and requeued: $why"
}
while true; do
  # (user, 2026-12-21 ~11:55Z) until B1c's plain runs end (cloud/b1c_sched.py running): no NameRTS unit is frozen to
  # wait; the youngest NameRTS unit is stopped and requeued at once (its pair in flight reruns later) when a B1c run or a
  # warm-base replay waits for a slot, or when MemAvailable is under 25 GiB. One stop per 30 s, so a stop's memory is
  # seen before the next. The rules below apply again once B1c's plain runs end.
  # (user, 2026-12-21 ~18:40Z) also while the round-2 replay runs (cloud/wr2_sched.py); looked at every 5 s
  if pgrep -f 'cloud/(b1c|b1ct|wr2)_sched.py' > /dev/null; then
    m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
    # a waiter counts after 5 s: slot.sh's first check takes 2 s, so it found no room (user: "the moment a B1c run waits")
    # (2026-12-22) smk-: B1c's smoke tests of the other tools (b1c_smoke.py, b1c_more.py): B1c work, before NameRTS
    bw=$(pgrep -af 'cloud/slot.sh [0-9]+ [0-9]+ [a-z]+ (b1c|b1ct|wb|wr2|smk)-' | awk '$3 ~ /cloud\/slot\.sh$/ {print $1, $7}' | \
         while read p k; do [ "$(ps -o etimes= -p $p 2>/dev/null | tr -d ' ')" -ge 5 ] 2>/dev/null && echo $k; done | head -1)
    why=; [ -n "$bw" ] && why="$bw waits for a slot (MemAvailable $m GiB)"; [ -z "$why" ] && [ $m -lt 25 ] && why="MemAvailable $m GiB, under 25"
    # (user, 2026-12-21 ~18:40Z) NameRTS runs on what B1c leaves of the 16 cores: stopped too when the declared CPUs pass 16
    used=$(cat /tmp/cloudjobs/* 2>/dev/null | awk '{s += $1} END {print s + 0}')
    # (user, 2026-12-22) B1c back to 24 runs: NameRTS on the logical CPUs B1c leaves of 32 (b1c.state "cpus C")
    bc=$(sed -n 's/.* cpus \([0-9]*\).*/\1/p' /home/thnam/cloud-queue/b1c.state 2>/dev/null); bc=${bc:-32}
    bc=$(( bc + $(cat /tmp/cloudjobs/smk-* 2>/dev/null | awk '{s += $1} END {print s + 0}') ))
    nc=$(cat /tmp/cloudjobs/nriso-* 2>/dev/null | awk '{s += $1} END {print s + 0}')
    [ -z "$why" ] && [ $(( bc + nc )) -gt 32 ] && why="B1c holds $bc logical CPUs, NameRTS declares $nc: over 32"
    bs=$(cut -d' ' -f1 /home/thnam/cloud-queue/b1c.state 2>/dev/null)
    [ -z "$why" ] && [ "${bs:-0}" != 0 ] && why="$bs B1c candidates wait for a place"
    [ -z "$why" ] && grep -q waiting /home/thnam/cloud-queue/wr2.state 2>/dev/null && why="a replay unit waits"
    if [ -n "$why" ]; then
      young=; yt=0
      for d in $C/cj-nriso-*.service; do [ -d $d ] || continue; u=$(basename $d .service)
        t=$(systemctl --user show -p ActiveEnterTimestampMonotonic --value $u.service); [ "${t:-0}" -gt $yt ] && { yt=$t; young=$u; }
      done
      [ -n "$young" ] && { nrstop $young "$why"; sleep 25; continue; }
    fi
    sleep 5; continue
  fi
  m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
  # (night watch 2026-12-21 09:30Z / 09:50Z; user: audit before NameRTS) while an audit or order job waits in slot.sh,
  # no NameRTS job is thawed (09:39Z: a thaw took the memory the waiting audits needed), and the line for the deadlock
  # stop is 15 GiB + the smallest waiting job's reserve, not 16
  aw=$(pgrep -af 'cloud/slot.sh [0-9]+ [0-9]+ (audit|order) ' | awk '$3 ~ /cloud\/slot\.sh$/ {print $4}' | sort -n | head -1)
  line=16; [ -n "$aw" ] && [ $(( 15 + aw )) -gt 16 ] && line=$(( 15 + aw ))
  if [ $m -lt 15 ]; then
    big=; bm=0
    for d in $C/cj-nriso-*.service; do [ -d $d ] || continue
      u=$(basename $d .service); [ -e /home/thnam/cloud-queue/loadpause/$u ] && continue; [ "$(systemctl --user show -p FreezerState --value $u.service)" = running ] || continue
      x=$(( $(cat $d/memory.current) / 1073741824 )); [ $x -gt $bm ] && { bm=$x; big=$u; }
    done
    # (2026-12-21 ~03:50Z) a unit in ~/cloud-queue/memlast/ (cloud/sympy_next.sh) is frozen only when no other runs
    if [ -n "$big" ] && [ -e /home/thnam/cloud-queue/memlast/$big ]; then
      alt=; am=0
      for d in $C/cj-nriso-*.service; do [ -d $d ] || continue; u=$(basename $d .service); [ "$u" = "$big" ] && continue
        [ -e /home/thnam/cloud-queue/loadpause/$u ] && continue
        [ "$(systemctl --user show -p FreezerState --value $u.service)" = running ] || continue
        x=$(( $(cat $d/memory.current) / 1073741824 )); [ $x -ge $am ] && { am=$x; alt=$u; }
      done
      [ -n "$alt" ] && { big=$alt; bm=$am; }
    fi
    [ -n "$big" ] && { systemctl --user freeze $big.service; since[$big]=$(date +%s); log "MemAvailable ${m} GiB: $big (${bm} GiB) frozen"; }
  elif [ $m -gt 25 ] && [ -z "$aw" ]; then
    # frozen units found from systemd (not only this run's list: a restart of memguard forgets it)
    for d in $C/cj-nriso-*.service; do [ -d $d ] || continue; u=$(basename $d .service); [ -e /home/thnam/cloud-queue/loadpause/$u ] && continue
      [ "$(systemctl --user show -p FreezerState --value $u.service)" = frozen ] || continue
      systemctl --user thaw $u.service 2>/dev/null; log "MemAvailable ${m} GiB: $u thawed"; unset since[$u]; break
    done
  fi
  # (2026-12-20 21:45Z) frozen jobs keep their memory: when every NameRTS job is frozen (none running) and at least
  # 16 GiB is free, the smallest frozen one is thawed, so one job at a time goes on (a finished pair frees its memory);
  # the 15 GiB floor and the freezing above are unchanged
  nrun=0; small=; sm=999999
  for d in $C/cj-nriso-*.service; do [ -d $d ] || continue
    u=$(basename $d .service); [ -e /home/thnam/cloud-queue/loadpause/$u ] && continue; x=$(( $(cat $d/memory.current) / 1073741824 ))
    if [ "$(systemctl --user show -p FreezerState --value $u.service)" = running ]; then nrun=$((nrun + 1))
    elif [ $x -lt $sm ]; then sm=$x; small=$u; fi
  done
  m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
  if [ $nrun = 0 ] && [ -n "$small" ] && [ $m -ge $line ] && [ -z "$aw" ]; then
    systemctl --user thaw $small.service; unset since[$small]; log "all NameRTS jobs frozen, MemAvailable ${m} GiB: $small (${sm} GiB) thawed alone"
  fi
  # (user, 2026-12-21) deadlock: every NameRTS job frozen and none can be thawed (under 16 GiB free) for 10 minutes:
  # the youngest frozen job is stopped and requeued (~/cloud-queue/requeue/KEY: cloud/nriso_cloud.sh runs it again; its
  # unfinished pair reruns), instead of leaving all of them frozen
  if [ $nrun = 0 ] && [ -n "$small" ] && [ $m -lt $line ]; then
    [ -n "$dl" ] || dl=$(date +%s)
    if [ $(( $(date +%s) - dl )) -ge 600 ]; then
      # (night watch 2026-12-21 09:25Z) the youngest frozen job WHOSE MEMORY reaches the 16 GiB line when released;
      # the sympy job listed first (~/cloud-queue/nriso-first) is passed over while another can go; if none is large
      # enough, the youngest as before. (09:15Z: the youngest held 1 GiB at 4 GiB free: stopping it freed nothing.)
      need=$(( line - m )); first=cj-$(cat /home/thnam/cloud-queue/nriso-first 2>/dev/null)-c0
      young=; yt=0; any=; at=0
      for d in $C/cj-nriso-*.service; do [ -d $d ] || continue; u=$(basename $d .service); [ -e /home/thnam/cloud-queue/loadpause/$u ] && continue
        [ "$(systemctl --user show -p FreezerState --value $u.service)" = frozen ] || continue
        t=$(systemctl --user show -p ActiveEnterTimestampMonotonic --value $u.service); [ "$t" -gt $at ] && { at=$t; any=$u; }
        [ "$u" = "$first" ] && continue
        x=$(( $(cat $d/memory.current) / 1073741824 )); [ $x -ge $need ] || continue
        [ "$t" -gt $yt ] && { yt=$t; young=$u; }
      done
      [ -n "$young" ] || young=$any
      if [ -n "$young" ]; then
        lo=0; leftout $young "DEADLOCK: every NameRTS job frozen, MemAvailable ${m} GiB (line ${line}) for 10 min" && lo=1
        mkdir -p /home/thnam/cloud-queue/requeue; [ $lo = 1 ] || touch /home/thnam/cloud-queue/requeue/${young#cj-}
        mkdir -p /home/thnam/cloud-queue/stopped; date -u +%FT%TZ > /home/thnam/cloud-queue/stopped/${young#cj-}   # cjob.sh records it
        systemctl --user thaw $young.service; systemctl --user stop $young.service; unset since[$young]
        [ $lo = 1 ] || log "DEADLOCK: every NameRTS job frozen, MemAvailable ${m} GiB (line ${line}) for 10 min: $young stopped and requeued"
      fi
      dl=
    fi
  else dl=; fi
  for u in "${!since[@]}"; do [ $(( $(date +%s) - since[$u] )) -gt 7200 ] && { log "STUCK: $u frozen over 2 h"; since[$u]=$(date +%s); }; done
  sleep 20
done
