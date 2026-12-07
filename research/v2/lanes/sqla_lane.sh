#!/bin/bash
# sqla_lane.sh (user, 2026-12-03; rule changed 2026-12-07): B1 sqlalchemy's lane with its restart rule, then its
# suite-limit reruns, then overnight/sqla.done.
# Restart rule (user, 2026-12-07, this lane only; replaces the 9 GB threshold of 2026-12-03): from the end of pair
# 529fa3520bcc on, the worker stops after every pair, whatever its memory, and the lane is relaunched, so each pair runs
# in a fresh process, on CPUs 0-5 with the same setup (capped.sh b1, 1 worker, 4 recording processes, v2.5.1). No pair
# in progress is interrupted.
#   How: b1.py reads its stop file (<work>/sqlalchemy/b1-stop-sqlalchemy) before it starts each pair. The stop file is
#   set as soon as the worker has started its pair (a pair folder modified since the worker started) and stays set, so
#   the worker writes that pair's row and stops; it is removed just before the lane is relaunched. The worker's RSS is
#   still logged (sqla_rss.log; every 2 s in the pair's last phase, whose last reading is the "before" figure).
#   Each row: a "B1 SQLALCHEMY PAIR" line in overnight.log (its time, the worker's RSS at its start). The first pair on
#   a fresh worker under this rule is set against 8,209 and 8,231 s ("B1 SQLALCHEMY FRESH WORKER"); if it runs past
#   11,000 s, MemAvailable, swap and each lane's memory are written at that moment, and again at its row.
# Suite limit (user, 2026-12-07, later): from the pair after b4e04dc28f8e on, each relaunch runs at 3600 s from the start
#   (PROVISO_TEST_TIMEOUT=3600, rows marked suite_limit_s); such rows are not rerun. The earlier pairs that hit 1800 s
#   stay in the rerun queue below.
# Limit reruns (user, 2026-12-07): after the 50 pairs, each pair in which a suite run hit 1800 s is rerun once, whole, at
#   3600 s (the existing rule: research/v2/b1_limit_rerun.py via b1_limit_rerun.sh), one pair per process (a fresh
#   worker), one at a time, in unit b1 on CPUs 0-5 with 4 recording processes, before sqla.done, so everything that
#   waits for sqlalchemy (after_sqla4.sh's windows, TDAD's sqlalchemy run) comes after them; b1v251_queue.sh's own limit
#   step for sqlalchemy is then marked done. A rerun that leaves its row unreplaced stops here (sqla.done not written).
# overnight/sqla.done stays a directory until the real end (every waiter tests it with [ -f ]); this script replaces it
# by the file. Resumable: started again with 50 ok rows, it waits for unit b1 to end and goes on with the limit reruns.
set -u
W=$HOME/proviso-work/v2; B=$HOME/proviso-logs/bin; RES=$HOME/proviso-dev/research/v2/results; ROWS=$RES/b1/sqlalchemy
L=$HOME/proviso-logs/resume.log; O=$HOME/proviso-logs/overnight.log; BL=$HOME/proviso-logs/b1.log
RL=$HOME/proviso-logs/sqla_restarts.log; RSSLOG=$HOME/proviso-logs/sqla_rss.log
APP=/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice
STOP=$W/sqlalchemy/b1-stop-sqlalchemy; MARK=$W/overnight/sqla.launch; Q=$W/overnight/queue
FIRST=$W/overnight/sqla_fresh.first; FIRSTREP=$W/overnight/sqla_fresh.reported; RULEON=$W/overnight/sqla_everypair.on
log() { echo "$(date -u +%FT%TZ) sqla_lane: $*" >> $L; }
say() { echo "$(date -u +%FT%TZ) $*" >> $O; }
rows() { cat $ROWS/rows.w*.jsonl 2>/dev/null | grep -c .; }
okrows() { python3 -c "import json,glob;print(sum(json.loads(l).get('status')=='ok' for f in glob.glob('$ROWS/rows.w*.jsonl') for l in open(f) if l.strip()))"; }
wpid() { local p; for p in $(cat $APP/b1.service/cgroup.procs 2>/dev/null); do
           tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -q 'research/v2/b1.py sqlalchemy ' && { echo $p; return; }; done; }
rss() { awk '/VmRSS/{print int($2/1024)}' /proc/$1/status 2>/dev/null || echo 0; }
umb() { local f=$APP/b1.service/memory.current; [ -f $f ] && echo $(( $(cat $f) / 1048576 )) || echo 0; }
uanon() { local f=$APP/b1.service/memory.stat; [ -f $f ] && awk '/^(anon|shmem) /{s+=$2} END{print int(s/1048576)}' $f || echo 0; }
curpair() { local d; d=$(ls -td $W/sqlalchemy/b1/*/ 2>/dev/null | head -1); basename "${d%/}"; }
memavail() { awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo; }
swapused() { awk '/^SwapTotal:/{t=$2} /^SwapFree:/{f=$2} END{print int((t-f)/1024)}' /proc/meminfo; }
pairstart() {   # the pair worker $1 is on: the newest pair folder modified since the worker started
  local et; et=$(ps -o etimes= -p $1 2>/dev/null | tr -d ' '); [ -n "$et" ] || return 0
  find $W/sqlalchemy/b1 -mindepth 1 -maxdepth 1 -type d -regextype egrep -regex '.*/[0-9a-f]{12}' \
    -newermt "@$(( $(date +%s) - et ))" -printf '%T@ %f\n' 2>/dev/null | sort -n | tail -1 | awk '{print $2}'
}
startrss() { awk -v p=$1 '$5==p{print $3; exit}' $RSSLOG; }   # the worker's first RSS reading on pair $1
rowinfo() {   # rowinfo ID12: "secs status timeouts limit_rerun(0/1)" of its row, or nothing
  python3 - "$ROWS" "$1" <<'PY'
import glob, json, os, sys
for f in glob.glob(os.path.join(sys.argv[1], "rows.w*.jsonl")):
    for l in open(f):
        if l.strip():
            r = json.loads(l)
            if r["id"].startswith(sys.argv[2]):
                print(r.get("secs"), r.get("status"), "".join(s for s in "SF" if (r.get(s) or {}).get("timeout")) or "-",
                      int("limit_rerun" in r))
PY
}
limit_ids() {   # the pairs the existing suite-limit rule reruns (b1_limit_rerun.py's hit(), v2.5.1 rows)
  python3 - "$ROWS" <<'PY'
import glob, json, os, sys
for f in sorted(glob.glob(os.path.join(sys.argv[1], "rows.w*.jsonl"))):
    for l in open(f):
        if not l.strip():
            continue
        r = json.loads(l)
        if "limit_rerun" in r or r.get("suite_limit_s", 0) >= 3600 or not str(r.get("format", "")).endswith("/2.5.1"):
            continue
        if (r.get("status") == "skip" and "timed out" in (r.get("why") or "")) or \
           (r.get("status") == "error" and str(r.get("error", "")).startswith("TimeoutExpired")) or \
           any((r.get(s) or {}).get("timeout") for s in ("S", "F")):
            print(r["id"])
PY
}
snap() {   # MemAvailable, swap and each lane unit's memory (MB: memory.current / without page cache)
  local s d n
  s="MemAvailable $(memavail) MB, swap in use $(swapused) MB; units (MB with/without page cache):"
  for d in $APP/*.service $APP/app-side.slice/*.service; do
    [ -f $d/memory.current ] || continue; n=$(basename $d .service)
    s="$s $n $(( $(cat $d/memory.current) / 1048576 ))/$(awk '/^(anon|shmem) /{x+=$2} END{print int(x/1048576)}' $d/memory.stat);"
  done
  echo "$s"
}

row_written() {   # row_written PAIR12 RSS_AT_START LAST_READING
  local id=$1 info secs over=""
  info=$(rowinfo $id); secs=$(echo "$info" | awk '{print $1}')
  say "B1 SQLALCHEMY PAIR: row $(rows) ($id): $(echo "$info" | awk '{print $1" s, "$2", suite limit hit: "$3}'); worker RSS at its start ${2:-?} MB, last reading before its row ${3:-?} MB"
  if [ -f $FIRST ] && [ ! -f $FIRSTREP ] && [ "$(awk '{print $1}' $FIRST)" = "$id" ]; then
    awk -v s="${secs:-0}" 'BEGIN{exit !(s > 11000)}' && over="; above 11,000 s: at its row: $(snap)"
    say "B1 SQLALCHEMY FRESH WORKER: $id, the first pair on a fresh worker under the every-pair rule: ${secs:-?} s (before B3's move: 8,209 and 8,231 s; the four before it: 10,898, 12,818, 12,471, 14,822.5 s); RSS at its start ${2:-?} MB$over"
    touch $FIRSTREP
  fi
}

limit_reruns() {
  [ -f $Q/b1v25-limit-sqlalchemy.done ] && { log "limit reruns: already done"; return 0; }
  local ids n id k=0 t0 rc info full ma0 sw0 bad="" SP
  ids=$(limit_ids); n=$(echo $ids | wc -w)
  say "B1 SQLALCHEMY LIMIT RERUNS: $n pair(s) in which a suite run hit 1800 s ($(for id in $ids; do echo -n "${id:0:12} "; done)): each rerun once, whole, at 3600 s (existing rule), in a fresh process, one at a time, unit b1 on CPUs 0-5, 4 recording processes, before sqla.done (user, 2026-12-07)"
  for id in $ids; do
    k=$((k + 1)); t0=$(date +%s); ma0=$(memavail); sw0=$(swapused)
    rm -f $W/overnight/sqla_limit.full
    ( f=$APP/b1.service/memory.pressure
      while true; do
        [ -f $f ] && awk '/^full/{for(i=2;i<=NF;i++) if($i ~ /^total=/){sub("total=","",$i); print $i}}' $f > $W/overnight/sqla_limit.full.tmp \
          && mv $W/overnight/sqla_limit.full.tmp $W/overnight/sqla_limit.full
        sleep 10
      done ) & SP=$!
    systemctl --user reset-failed b1 2>/dev/null
    log "limit rerun $k/$n: ${id:0:12} starts (MemAvailable $ma0 MB, swap in use $sw0 MB)"
    bash $B/capped.sh b1 $BL /usr/bin/taskset -c 0-5 /usr/bin/env PW_sqlalchemy=4 B1_LIMIT_RERUN_ONLY=$id /bin/bash $B/b1_limit_rerun.sh sqlalchemy v2.5.1
    rc=$?; kill $SP 2>/dev/null; wait $SP 2>/dev/null
    full=$(cat $W/overnight/sqla_limit.full 2>/dev/null); full=${full:-0}
    info=$(rowinfo ${id:0:12})
    if [ "$(echo "$info" | awk '{print $4}')" = 1 ]; then
      say "B1 SQLALCHEMY LIMIT RERUN $k/$n: ${id:0:12} rerun at 3600 s: $(echo "$info" | awk '{print $1" s, "$2", limit hit again: "$3}') (exit $rc; unit b1 full memory stall $(awk -v x=$full 'BEGIN{printf "%.2f", x/1e6}') s; at its start MemAvailable $ma0 MB, swap in use $sw0 MB)"
    else
      bad="$bad ${id:0:12}"
      say "B1 SQLALCHEMY LIMIT RERUN $k/$n: ${id:0:12}: its row was NOT replaced (exit $rc, $(( $(date +%s) - t0 )) s; see b1.log)"
    fi
  done
  if [ -n "$bad" ]; then
    say "B1 SQLALCHEMY LIMIT RERUNS: row not replaced for$bad: sqla.done NOT written; needs a look"
    log "limit reruns: not replaced:$bad; stopping here"; return 1
  fi
  mkdir -p $Q; touch $Q/b1v25-limit-sqlalchemy.done
  log "limit reruns done ($n); b1v251_queue.sh's limit step for sqlalchemy marked done"
  return 0
}

finish() {   # finish OK_ROWS RESTARTS
  rm -f $STOP
  local ex; ex=$(grep '== B1 sqlalchemy exit' $BL | tail -1)
  log "b1run_v25 sqlalchemy (1 worker) ended: $ex; $1 ok rows; $2 restarts in this watcher"
  say "B1 SQLALCHEMY: its 50 pairs are done ($ex; $1 ok rows); the suite-limit reruns next, then sqla.done"
  limit_reruns || exit 1
  say "B1 SQLALCHEMY: finished, 50 pairs and their suite-limit reruns ($(okrows) ok rows): sqla.done written"
  [ -d $W/overnight/sqla.done ] && rmdir $W/overnight/sqla.done
  touch $W/overnight/sqla.done
  exit 0
}

[ -f $W/overnight/sqla.done ] && { log "sqlalchemy already finished: nothing to do"; exit 0; }
[ -d $W/overnight/sqla.done ] || { mkdir -p $W/overnight/sqla.done; log "overnight/sqla.done made a directory (the file is written at the real end)"; }
if [ "$(okrows)" -ge 50 ]; then
  while systemctl --user is-active -q b1; do sleep 30; done
  finish "$(okrows)" 0
fi
until systemctl --user is-active -q b1; do sleep 5; done
log "watching B1 sqlalchemy: restart after every pair, whatever its memory (user, 2026-12-07; replaces the 9 GB rule for this lane)"
nrs=$(cat $RL 2>/dev/null | grep -c .)   # restart numbers go on from sqla_restarts.log (tmux sqlalane<n> names stay unique)
run=0; rows_at_launch=$(rows)
fresh_pair=""; fresh_t0=0; snapped=0
if [ -f $FIRST ] && [ ! -f $FIRSTREP ]; then read -r fresh_pair fresh_t0 < $FIRST; fi
while true; do
  n0=$(rows); lr=0; lu=0; la=0; lpair=""; w=""; t=0; setfor=""; prss=""
  while systemctl --user is-active -q b1; do
    now=$(date +%s); n=$(rows)
    if [ "$n" -gt "$n0" ]; then row_written "${setfor:-$lpair}" "$prss" "$lr"; n0=$n; fi
    w=$(wpid)
    if [ -z "$w" ]; then sleep 2; continue; fi   # b1run_v25.sh's report and commit steps after b1.py ended
    r=$(rss $w); d=$(curpair)
    if [ -z "$setfor" ]; then
      p=$(pairstart $w)
      if [ -n "$p" ]; then
        touch $STOP; setfor=$p; prss=$(startrss $p); prss=${prss:-$r}
        log "worker $w is on pair $p (RSS at its start $prss MB): stop file set, the worker stops after this pair's row"
        [ -f $RULEON ] || { touch $RULEON; say "B1 SQLALCHEMY RESTART RULE: from the end of pair $p on, the worker restarts after every pair, whatever its memory (user, 2026-12-07; replaces the 9 GB threshold, this lane only)"; }
      fi
    fi
    if [ -f $W/sqlalchemy/b1/$d/F_selections.json ]; then
      lr=$r; lu=$(umb); la=$(uanon); lpair=$d
      echo "$(date -u +%FT%TZ) $w $r $lu $d F" >> $RSSLOG
    elif [ $(( now - t )) -ge 10 ]; then
      echo "$(date -u +%FT%TZ) $w $r $(umb) $d" >> $RSSLOG; t=$now
    fi
    if [ -n "$fresh_pair" ] && [ $snapped = 0 ] && [ "$setfor" = "$fresh_pair" ] && [ $(( now - fresh_t0 )) -ge 11000 ]; then
      snapped=1; say "B1 SQLALCHEMY FRESH WORKER: pair $fresh_pair still running after $(( now - fresh_t0 )) s (over 11,000 s): $(snap)"
    fi
    sleep 2
  done
  n=$(rows); [ "$n" -gt "$n0" ] && { row_written "${setfor:-$lpair}" "$prss" "$lr"; n0=$n; }
  nok=$(okrows)
  [ "$nok" -ge 50 ] && finish "$nok" "$run"
  ex=$(grep '== B1 sqlalchemy exit' $BL | tail -1)
  if [ "$(rows)" -le "$rows_at_launch" ]; then
    say "B1 SQLALCHEMY: the lane ended with no new row ($ex; $nok ok rows): sqla.done NOT written, not relaunched; needs a look"
    log "lane ended with no new row ($ex): stopping here"; exit 1
  fi
  if [ ! -f $STOP ]; then
    say "B1 SQLALCHEMY: the lane ended without the stop file and under 50 ok rows ($ex; $nok ok rows): sqla.done NOT written, not relaunched; needs a look"
    log "lane ended without the stop file ($ex): stopping here"; exit 1
  fi
  nrs=$(( nrs + 1 )); run=$(( run + 1 ))
  grep -q "stopped: the project's first pairs" <(tail -100 $BL) || log "WARNING: no stop line in b1.log's tail"
  touch $MARK; rows_at_launch=$(rows)
  rm -f $STOP
  systemctl --user reset-failed b1 2>/dev/null
  # (user, 2026-12-07) 3600 s from the start for every suite run of every tool, rows marked suite_limit_s (sqlalchemy only)
  tmux new-session -d -s sqlalane$nrs "bash $B/capped.sh b1 $BL /usr/bin/taskset -c 0-5 /usr/bin/env B1_WORKERS_sqlalchemy=1 PW_sqlalchemy=4 B1_VER=2.5.1 PROVISO_TEST_TIMEOUT=3600 B1_MARK_SUITE_LIMIT=1 /bin/bash $B/b1run_v25.sh 50 sqlalchemy"
  log "restart $nrs (every-pair rule): worker stopped after row $rows_at_launch ($lpair; last reading $lr MB, unit b1 $lu MB, $la MB without page cache); lane relaunched (tmux sqlalane$nrs)"
  np=""; r2=0; u2=0; w2=""
  for k in $(seq 1 600); do   # up to 20 min for the fresh worker to start its first pair
    sleep 2
    w2=$(wpid); [ -z "$w2" ] && continue
    np=$(find $W/sqlalchemy/b1 -mindepth 1 -maxdepth 1 -type d -newer $MARK -printf '%f\n' | head -1)
    [ -n "$np" ] && { r2=$(rss $w2); u2=$(umb); break; }
  done
  a2=$(uanon); cpus=$( [ -n "$w2" ] && taskset -cp $w2 2>/dev/null | awk '{print $NF}')
  echo -e "$(date -u +%FT%TZ)\trestart $nrs\tafter_row $rows_at_launch\tstopped_after $lpair\tbefore_rss_mb $lr\tbefore_unit_mb $lu\tbefore_unit_anon_mb $la\tnext_pair $np\tafter_rss_mb $r2\tafter_unit_mb $u2\tafter_unit_anon_mb $a2\tcpus $cpus\trule every_pair" >> $RL
  say "B1 SQLALCHEMY RESTART $nrs (every pair): after row $rows_at_launch ($lpair) the worker's RSS was $lr MB (unit b1 $lu MB, $la MB without page cache): stopped at that pair boundary, lane relaunched; fresh worker on CPUs ${cpus:-?} starts pair ${np:-?} at RSS $r2 MB (unit b1 $u2 MB)"
  [ -z "$np" ] && { say "B1 SQLALCHEMY RESTART $nrs: the fresh worker did not start a pair within 20 min: look at b1.log"; log "restart $nrs: no new pair within 20 min"; }
  if [ -n "$np" ] && [ ! -f $FIRST ]; then
    fresh_pair=$np; fresh_t0=$(date +%s); snapped=0; echo "$fresh_pair $fresh_t0" > $FIRST
  fi
  tmux has-session -t =stallwatch 2>/dev/null || tmux new-session -d -s stallwatch "bash $B/stallwatch.sh sqlalchemy"
done
