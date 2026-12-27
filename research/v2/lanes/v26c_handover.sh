#!/bin/bash
# v26c_handover.sh (user, 2026-12-17, decision 1): hand Track C's main-slice queue from the first v26c_main.sh to the
# second (which adds the extra list: B1 dask on the main slice, before explain and the final table). The first
# version's bash is stopped only while one of its items is running (its unit keeps running; nothing mid-item is
# killed), then the second version is started in the same tmux session (v26c) and takes that unit over.
OLD=$1; L=$HOME/proviso-logs/v26eval.log
[ -n "$OLD" ] && grep -q 'v26c_main.sh' /proc/$OLD/cmdline 2>/dev/null || { echo "no first version at pid $OLD"; exit 1; }
for i in $(seq 1 3600); do
  kids=$(ps -o comm= --ppid $OLD | sort | tr '\n' ' ')
  act=$(systemctl --user list-units 'v26c-*' --state=active --no-legend --plain | awk '{print $1}')
  if [ -n "$act" ] && echo "$kids" | grep -q systemd-run && echo "$kids" | grep -q sleep; then
    kill -9 $OLD && echo "$(date -u +%FT%TZ) V26C: handover: first version (pid $OLD) stopped while $act runs (unit untouched)" | tee -a $L
    sleep 1
    tmux send-keys -t v26c "bash ~/proviso-logs/bin/v26c_main.sh" Enter
    exit 0
  fi
  sleep 1
done
echo "no safe moment in an hour"; exit 1
