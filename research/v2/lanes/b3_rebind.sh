#!/bin/bash
# b3_rebind.sh (user, 2026-12-07): B3 worker 0 moves to the two least used of sqlalchemy's cores (0-5).
#  1. waits for an hour of coremon.sh lines (cores.log, one a minute) and reports per-core use for 0-11 over that hour;
#  2. writes overnight/b3.cpus.b3 (read by b3_unit.sh); worker 1 gets core 9 from b3.cpus.b3-w1 (when B1 xarray is done);
#  3. B3 stops at its next case boundary (overnight/b3.stop; b3.py checks it between cases), the lane exits, and
#     worker 0 starts again at once with the same command as b3_start.py (b3_run.sh 0), now on the new cores;
#  4. reports sqlalchemy's next pairs against the 8,209 and 8,231 s it had before B3 and boto3's 2 workers.
# Never forced: a case in flight finishes first. Lines go to overnight.log ("B3 REBIND").
W=$HOME/proviso-work/v2; OV=$W/overnight; LG=$HOME/proviso-logs; ON=$LG/overnight.log; C=$LG/cores.log
RES=$HOME/proviso-dev/research/v2/results; SQ=$RES/b1/sqlalchemy/rows.w0.jsonl
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $LG/resume.log >> $ON; }
T0=${T0:-2026-12-07T01:44:00Z}
until [ "$(awk -v t=$T0 '$1>=t && $2=="cores"' $C | wc -l)" -ge 60 ]; do sleep 60; done
read -r PICK REPORT <<< "$(tail -n 60 $C | python3 -c '
import sys, collections
cs, us, n, t = collections.defaultdict(float), collections.defaultdict(float), 0, []
for l in sys.stdin:
    a, b = l.split("|")
    t.append(a.split()[0]); n += 1
    for x in a.split()[2:]:
        c, v = x.split(":"); cs[int(c)] += float(v)
    for x in b.split()[1:]:
        u, v = x.split(":"); us[u] += float(v)
avg = {c: cs[c] / n for c in cs}
pick = sorted(range(6), key=lambda c: (avg[c], c))[:2]
rep = f"per-core busy, {t[0]} to {t[-1]} ({n} min): " + " ".join(f"{c}:{avg[c]:.0f}%" for c in sorted(avg)) + \
      "; lane units (cores used, mean): " + " ".join(f"{u}:{us[u] / n:.2f}" for u in sorted(us, key=lambda u: -us[u]))
print(",".join(map(str, sorted(pick))), rep)')"
echo "$PICK" > $OV/b3.cpus.b3
say "B3 REBIND: $REPORT"
say "B3 REBIND: B3 was on CPUs $(taskset -cp $(systemctl --user show b3 -p MainPID --value) 2>/dev/null | awk -F': ' '{print $2}'); the two least used of sqlalchemy's cores 0-5 are $PICK: worker 0 moves there at its next case boundary (overnight/b3.stop; never forced); worker 1 gets core 9 when B1 xarray is done (user, 2026-12-07)"
touch $OV/b3.stop
while tmux has-session -t =b3 2>/dev/null; do sleep 20; done
rm -f $OV/b3.stop
if [ -f $OV/b3.stopped ] || [ -f $OV/b3.done ] || [ -f $OV/b3.phase1.w0 ]; then
  say "B3 REBIND: B3 ended, but not for the move ($(cat $OV/b3.stopped 2>/dev/null; ls $OV | grep -E '^b3\.(done|phase1\.w0)$' | tr '\n' ' ')): not restarted; waiting for the user"; exit 1
fi
MOVED=$(date +%s)
systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s b3 "bash $HOME/proviso-logs/bin/b3_run.sh 0 >> $HOME/proviso-logs/b3_lane.log 2>&1"
for i in $(seq 1 30); do systemctl --user is-active -q b3 && break; sleep 10; done
now=$(taskset -cp $(systemctl --user show b3 -p MainPID --value) 2>/dev/null | awk -F': ' '{print $2}')
say "B3 REBIND: worker 0 stopped at its case boundary and started again on CPUs ${now:-? (unit not active yet)} (wanted $PICK)"
# sqlalchemy's next pairs, against 8,209 and 8,231 s before
n0=$(grep -c . $SQ); after=0
while [ $after -lt 2 ]; do
  sleep 120
  n=$(grep -c . $SQ); [ $n -gt $n0 ] || continue
  tail -n $((n - n0)) $SQ | python3 -c '
import json, sys, time
moved = int(sys.argv[1])
for l in sys.stdin:
    r = json.loads(l); s = r.get("secs") or 0
    start = time.time() - s
    print(r.get("status"), r["id"][:12], s, "after" if start >= moved - 120 else "before")' $MOVED | while read st id s when; do
    say "B3 REBIND CHECK: sqlalchemy pair $id ($st): $s s, started $when B3's move (before the move: 8,209 and 8,231 s; the two slow ones: 10,898 and 12,818 s)"
  done
  after=$(( after + $(tail -n $((n - n0)) $SQ | python3 -c '
import json, sys, time
moved = int(sys.argv[1]); print(sum(1 for l in sys.stdin if time.time() - (json.loads(l).get("secs") or 0) >= moved - 120 and json.loads(l).get("status") == "ok"))' $MOVED) ))
  n0=$n
done
say "B3 REBIND CHECK: two sqlalchemy pairs done since B3's move"
