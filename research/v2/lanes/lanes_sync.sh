#!/bin/bash
# lanes_sync.sh [once] (user, 2026-12-06): keep research/v2/lanes/ in step with the lane scripts and guards in
# ~/proviso-logs/bin, which produce the results but live outside git. A file that differs from its copy is copied and
# committed alone ("lanes/<file>: in step with ~/proviso-logs/bin (changed <mtime>)"). Every 10 minutes in tmux
# lanes-sync (resume_all.sh starts it again after a restart); "once" runs one pass. Never commits a file that looks like
# it holds a secret (token, password, private key): it logs that instead.
set -u
B=$HOME/proviso-logs/bin; DEV=$HOME/proviso-dev; L=research/v2/lanes
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
FILES="b3_plainmeasure.sh b3_w1wait.py b3_memwatch.sh b3_run.sh b3_unit.sh b3_start.py b3_daily.sh resume_all.sh heldout_lane.sh heldout_switch.sh sidewatch2.sh beside3.sh guardpause.sh sqla_lane.sh heartbeat.sh lanes_sync.sh after_sqla4.sh nriso_main.sh coremon.sh b3_rebind.sh b3_orderdep.sh b3_missdiag.sh misswatch.sh b3_odredo.sh b3_fdiag.sh tdadcap.sh tdadcap_sqla.sh b3_move.sh b1_lanepause_test.sh heldout_memstop.sh"   # after_sqla4.sh, nriso_main.sh: 2026-12-07
pass() {
  mkdir -p $DEV/$L
  for f in $FILES; do
    [ -f $B/$f ] || continue
    if cmp -s $B/$f $DEV/$L/$f; then continue; fi
    if [ $f != lanes_sync.sh ] && grep -qiE 'ghp_[A-Za-z0-9]|github_pat_|BEGIN [A-Z ]*PRIVATE KEY|password=|api[_-]?key=|secret=' $B/$f; then   # (this file holds the pattern itself)
      echo "$(date -u +%FT%TZ) lanes_sync: $f NOT copied: it looks like it holds a secret"; continue; fi
    cp $B/$f $DEV/$L/$f.new && mv $DEV/$L/$f.new $DEV/$L/$f
    (cd $DEV && git add -- $L/$f && $G commit -q -m "lanes/$f: in step with ~/proviso-logs/bin (changed $(date -u -r $B/$f +%FT%TZ))" -- $L/$f \
      && echo "$(date -u +%FT%TZ) lanes_sync: committed $L/$f")
  done
}
if [ "${1:-}" = once ]; then pass; exit 0; fi
while true; do pass; sleep 600; done
