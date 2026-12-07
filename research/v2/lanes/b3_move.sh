#!/bin/bash
# b3_move.sh (user, 2026-12-07): B3 worker 0 leaves sqlalchemy's physical cores. It runs on CPUs 2,4 (cores 1 and 2,
# inside sqlalchemy's set 0-5; their siblings 3 and 5 are sqlalchemy's too). It moves to CPUs 10,11 (physical core 5):
# two idle CPUs of the held-out lane's set (its 1 worker's binding 6-8,10,11 is left as it is), not TDAD's core 8
# (CPUs 8,9), and outside the side lanes' 6-8. sqlalchemy's own binding (0-5) and its pair in progress are not touched.
# Between two B3 cases only: overnight/b3.stop (b3.py checks it between cases), never forced; worker 0 then starts
# again at once with b3_start.py's command (b3_run.sh 0), b3_unit.sh reading overnight/b3.cpus.b3. Lines: "B3 MOVE".
W=$HOME/proviso-work/v2; OV=$W/overnight; LG=$HOME/proviso-logs; ON=$LG/overnight.log
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $LG/resume.log >> $ON; }
NEW=${B3_MOVE_CPUS:-10,11}
cpus_now() { taskset -cp $(systemctl --user show b3 -p MainPID --value) 2>/dev/null | awk -F': ' '{print $2}'; }
OLD=$(cpus_now)
echo "$NEW" > $OV/b3.cpus.b3.new && mv $OV/b3.cpus.b3.new $OV/b3.cpus.b3
say "B3 MOVE: worker 0 on CPUs ${OLD:-?} shares physical cores 1 and 2 with sqlalchemy (0-5); it moves to CPUs $NEW (core 5: idle CPUs of the held-out lane's set; held-out worker, TDAD's core 8 and sqlalchemy untouched) at its next case boundary (overnight/b3.stop; never forced) (user, 2026-12-07)"
touch $OV/b3.stop
while tmux has-session -t =b3 2>/dev/null; do sleep 20; done
rm -f $OV/b3.stop
if [ -f $OV/b3.stopped ] || [ -f $OV/b3.done ] || [ -f $OV/b3.phase1.w0 ]; then
  say "B3 MOVE: B3 ended, but not for the move ($(cat $OV/b3.stopped 2>/dev/null; ls $OV | grep -E '^b3\.(done|phase1\.w0)$' | tr '\n' ' ')): not restarted; waiting for the user"; exit 1
fi
systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s b3 "bash $HOME/proviso-logs/bin/b3_run.sh 0 >> $HOME/proviso-logs/b3_lane.log 2>&1"
for i in $(seq 1 30); do systemctl --user is-active -q b3 && break; sleep 10; done
now=$(cpus_now)
say "B3 MOVE: worker 0 stopped between two cases and started again on CPUs ${now:-? (unit not active yet)} (wanted $NEW)"
