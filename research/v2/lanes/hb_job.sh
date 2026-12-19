#!/bin/bash
# hb_job.sh (user, 2026-12-19, night watch): every 30 minutes (offset from heartbeat.sh by 15), one line in
# results/HEARTBEAT.txt with the current job and project: Track F's project and its done/total, the open trackf unit,
# the night queue's step, and the active main/side units. Committed on its own (heartbeat.sh pushes).
DEV=$HOME/proviso-dev; V=$DEV/research/v2; W=$HOME/proviso-work/v2; OV=$W/overnight; F=research/v2/results/HEARTBEAT.txt
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
# heartbeat.sh rewrites the file (one line) every 30 minutes: the job line is added right after each rewrite and
# pushed (a rejected push is left to heartbeat.sh's next round), so the file shows both lines between rewrites.
mt() { stat -c %Y $DEV/$F 2>/dev/null || echo 0; }
last=$(mt)
while true; do
  while [ "$(mt)" = "$last" ]; do sleep 30; done
  sleep 60; last=$(mt)
  tf=$(grep -E 'trackf_gate: (Track F block|testmon pre-check|Track F .* complete)' $HOME/proviso-logs/after_tag.log | tail -1 | cut -d' ' -f3-)
  st=$(cd $V && PROVISO_WORK=$W timeout 120 $HOME/proviso-work/venv-v26/bin/python trackf.py status 2>/dev/null | awk '$3+0<$5+0 && $5+0>0 {printf "%s %s/%s; ", $2, $3, $5}')
  units=$(systemctl --user list-units --type=service --state=active --no-legend 'trackf*' 'nriso*' 'b3tm*' 'nq-*' 'side-*' 'mc-*' 'trace*' 2>/dev/null | awk '{print $1}' | sed 's/\.service//' | tr '\n' ' ')
  nq=$(cat $OV/current_job.txt 2>/dev/null || echo "night queue waiting for Track F")
  echo "$(date -u +%FT%TZ) job: Track F gate: ${tf:-?}; projects left: ${st:-none}; units: ${units:-none}; night queue: $nq" >> $DEV/$F
  (cd $DEV && $G commit -q -m "HEARTBEAT.txt: current job (hb_job.sh)" -- $F 2>/dev/null || { sleep 20; $G commit -q -m "HEARTBEAT.txt: current job (hb_job.sh)" -- $F; })
  (cd $DEV && GIT_TERMINAL_PROMPT=0 timeout 120 git push -q origin eval-pc 2>/dev/null)
  last=$(mt)
done
