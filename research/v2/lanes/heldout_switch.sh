#!/bin/bash
# heldout_switch.sh (user, 2026-12-06): move the running held-out lane (old script, 1 worker) onto the new heldout_lane.sh
# (workers by memory) at boto3's next pair boundary. The old lane finishes boto3's checks and offline confirmation; when
# its boto3 result run starts (unit b1h), b1-stop-boto3 is set at once, so its worker leaves before its first pair (or,
# if that pair already started, right after it); the old lane then exits (its wording: "stopped at ... (sqlalchemy
# ended)" and "lane paused ... (heldout.paused)" - both mean this switch). The new lane is then started in tmux heldout.
# If the old lane stops for another reason before boto3's result run, nothing is restarted.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; B=$HOME/proviso-logs; O=$B/overnight.log
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $B/resume.log >> $O; }
say "HELDOUT SWITCH armed: at boto3's next pair boundary the lane restarts on its new script (2 workers for boto3 by its check pair's 2324 MB pair peak; user, 2026-12-06). The old lane's 'skip alarm', 'stopped ... (sqlalchemy ended)' and 'lane paused ... (heldout.paused)' lines at that moment are this switch"
set_stop=0
while tmux has-session -t heldout 2>/dev/null; do
  if systemctl --user is-active -q b1h && [ "$(cat $OV/heldout.current 2>/dev/null)" = boto3 ]; then
    mkdir -p $W/boto3; touch $W/boto3/b1-stop-boto3; set_stop=1
    say "HELDOUT SWITCH: boto3's result run started under the old script: stop file set ($W/boto3/b1-stop-boto3); its worker leaves at its pair boundary"
    break
  fi
  sleep 1
done
while tmux has-session -t heldout 2>/dev/null; do sleep 5; done
if [ $set_stop = 1 ]; then
  rm -f $OV/heldout.paused $W/boto3/b1-stop-boto3
  tmux new-session -d -s heldout "bash ~/proviso-logs/bin/heldout_lane.sh beside"
  say "HELDOUT SWITCH: the old lane exited at boto3's pair boundary; the lane restarted on its new script (tmux heldout, beside)"
else
  say "HELDOUT SWITCH not applied: the old lane ended before boto3's result run (see heldout_lane.log); the new script starts with the lane's next start"
fi
