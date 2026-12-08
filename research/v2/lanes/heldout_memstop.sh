#!/bin/bash
# heldout_memstop.sh (user, 2026-12-08): the held-out lane keeps its earlier b1.py, whose tool_run_interrupted reads a
# tool run log whole (B1 sqlalchemy and B3 read it line by line from dd7d46e). If a held-out harness process (heldout_b1.py,
# or b1.py's --worker processes it starts; units b1h*) is ever killed for memory, the lane stops: the project's workers
# stop at their next pair boundary (b1-stop-<p>; heldout_lane.sh then pauses the lane, heldout.paused, restarted by hand),
# overnight/heldout.memkill says what was killed, and a "HELDOUT STOP" line goes to overnight.log; then the user decides.
# A kill of a tool's or the plain run's own process (pytest) is not this; those are recorded by b1.py as before.
# Runs in tmux heldoutmemstop (resume_all.sh). Reads the kernel log as it is written (journalctl -k -f).
exec </dev/null
W=${HMS_W:-$HOME/proviso-work/v2}; OV=$W/overnight; L=${HMS_LOG:-$HOME/proviso-logs/overnight.log}   # HMS_*: dry run only
PIDS=$OV/heldout-harness-pids
APP=${HMS_APP:-/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice}
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $L; }
track() {   # every 2 s: the held-out units' harness processes (pid unit command), kept after they end
  while true; do
    for cg in $APP/b1h*.service; do
      [ -f $cg/cgroup.procs ] || continue
      u=$(basename $cg .service)
      while read -r pid; do
        grep -q "^$pid " $PIDS 2>/dev/null && continue
        c=$(tr '\0' ' ' < /proc/$pid/cmdline 2>/dev/null)
        case "$c" in *heldout_b1.py*|*research/v2/b1.py*) echo "$pid $u $c" >> $PIDS ;; esac
      done < $cg/cgroup.procs
    done
    sleep 2
  done
}
track & TR=$!
trap 'kill $TR 2>/dev/null' EXIT
echo "$(date -u +%FT%TZ) heldout_memstop: watching held-out harness processes for kills for memory"
feed() { if [ -n "$HMS_FEED" ]; then tail -n 0 -f "$HMS_FEED"; else journalctl -k -f -n 0 -o short-unix --no-pager; fi; }
feed | while read -r line; do
  case "$line" in *oom-kill:*) ;; *) continue ;; esac
  pid=$(grep -oP '\bpid=\K\d+' <<< "$line" | head -1)
  [ -n "$pid" ] || continue
  hit=$(grep "^$pid " $PIDS 2>/dev/null | tail -1)
  [ -n "$hit" ] || continue
  p=$(cat $OV/heldout.current 2>/dev/null)
  [ -n "$p" ] && { mkdir -p $W/$p; touch $W/$p/b1-stop-$p; }
  { echo "time $(date -u +%FT%TZ)"; echo "project ${p:-?}"; echo "process $hit"; echo "kernel $line"; } > $OV/heldout.memkill
  say "HELDOUT STOP (user, 2026-12-08): a held-out harness process was killed for memory (pid $pid, unit $(awk '{print $2}' <<< "$hit"), project ${p:-?}); ${p:-the project} stops at its next pair boundary (b1-stop-${p:-?}), the lane pauses (heldout.paused) and waits for the user; overnight/heldout.memkill"
done
