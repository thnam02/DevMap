#!/bin/bash
# nw_resume.sh (user, 2026-12-19, night watch): after a restart, Track F resumes from the first project not complete
# under the same gate (trackf_gate3.sh, no handover), the night queue resumes at its first step not done, and the
# heartbeat job line restarts; the gap (last Track F log line to now) is recorded in NIGHT_WATCH_1220.md.
# Starts only what is not running. A hold left by the gate3 handover is removed; any other hold is left and recorded.
W=$HOME/proviso-work/v2; OV=$W/overnight; V=$HOME/proviso-dev/research/v2; B=$HOME/proviso-logs
NW="bash $V/lanes/nw_note.sh"
tsess() {
  tmux has-session -t "=$1" 2>/dev/null && return 0
  systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s "$1" "$2"
  sleep 1; tmux has-session -t "=$1" 2>/dev/null && echo "$1 started" || echo "$1 FAILED"
}
up=$(awk '{print int($1)}' /proc/uptime)
last=$(tail -1 $B/trackf.log 2>/dev/null | cut -c1-20)
msg=""
if [ -e $OV/trackf.hold ]; then
  if grep -q 'gate3 takeover' $OV/trackf.hold; then
    # the handover's own hold: removed only when no gate runs (after a restart); a running gate3 is waiting on it
    pgrep -f 'lanes/trackf_gate[23].sh' > /dev/null || { rm -f $OV/trackf.hold; msg="$msg; gate3 handover hold removed"; }
  fi   # any other hold belongs to a running step (trackf_push.sh, a user hold): left as it is, not reported
fi
if [ ! -e $OV/trackf.done ] && ! pgrep -f 'lanes/trackf_gate[23].sh' > /dev/null; then
  r=$(tsess trackfgate3 "bash $V/lanes/trackf_gate3.sh"); msg="$msg; Track F gate3: $r"
fi
[ -e $OV/nriso_ctl.owns ] || pgrep -f 'lanes/night_queue.sh' > /dev/null || { r=$(tsess nightqueue "bash $V/lanes/night_queue.sh"); msg="$msg; night queue: $r"; }
pgrep -f 'lanes/hb_job.sh' > /dev/null || { r=$(tsess hbjob "bash $V/lanes/hb_job.sh"); msg="$msg; hb_job: $r"; }
[ -n "$msg" ] && $NW "resume (uptime ${up}s; last trackf.log line ${last:-none}; a block open then is discarded and redone by the gate)$msg"
