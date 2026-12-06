#!/bin/bash
# guardpause.sh (user, overnight 2026-12-05/06): "If memory guards pause lanes more than twice in an hour, drop the side
# lane first and report." Every 60 s, counts memory-guard pause events of the last 3600 s:
#   overnight.log  "GUARD EVENT" lines that pause or hold a lane (sidewatch2 b1 > 18 GB, disk; beside3 xarray wait;
#                  heldout_lane held-out wait), not the "lifted" lines;
#   sidewatch.log  "side lanes paused between items" (MemAvailable pause, logged there only) and "LAST RESORT froze".
# Lines with the same timestamp (one event logged in both files) count once.
# On a third event within an hour the side lane is dropped:
#   1. overnight/nrchain_f.stop: the chain starts no further job, and boot resume does not restart nrdask46 or nrchainf;
#   2. a running side-* unit (the NameRTS reruns, resumable per pair) is stopped right after its next pair is written;
#   3. the MISS_CAUSES runner (tmux misscause) is stopped between items (when no mc-* unit runs).
# Then "SIDE DROPPED" goes to overnight.log and the script exits (the session watching it reports to the user).
W=$HOME/proviso-work/v2; O=$W/overnight; LG=$HOME/proviso-logs; ON=$LG/overnight.log; SW=$LG/sidewatch.log
say() { echo "$(date -u +%FT%TZ) $*" | tee -a $ON; }
events() {   # timestamps (to the second) of pause events since $1 (epoch)
  { grep 'GUARD EVENT' $ON | grep -iE 'pause|wait|froze' | grep -viE 'lifted|resumed'
    grep -E 'side lanes paused between items|LAST RESORT froze' $SW | grep -v 'GUARD EVENT'; } 2>/dev/null |
    cut -c1-20 | grep -E '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]{8}Z' | sort -u |
    while read t; do s=$(date -u -d "$t" +%s 2>/dev/null) && [ "$s" -ge "$1" ] && echo "$t"; done
}
echo "$(date -u +%FT%TZ) guardpause: watching (events in the last hour now: $(events $(( $(date +%s) - 3600 )) | wc -l))"
while true; do
  ev=$(events $(( $(date +%s) - 3600 ))); n=$(echo -n "$ev" | grep -c .)
  if [ "$n" -gt 2 ]; then
    say "GUARD PAUSES: $n memory-guard pause events within the last hour ($(echo $ev | tr '\n' ' ')): dropping the side lane (user rule)"
    touch $O/nrchain_f.stop
    for u in $(systemctl --user list-units --type=service --state=active --no-legend 'side-*' | awk '{print $1}'); do
      name=${u#side-}; name=${name%.service}; lf=$LG/side_$name.log; c0=$(grep -cE '^[0-9:]{8} [a-z]+ [0-9]+ [0-9a-f]{12} ' $lf 2>/dev/null)
      say "SIDE DROP: $u runs; stopping it after its next pair is written (pairs written so far: $c0)"
      while systemctl --user is-active -q $u; do
        c=$(grep -cE '^[0-9:]{8} [a-z]+ [0-9]+ [0-9a-f]{12} ' $lf 2>/dev/null)
        [ "$c" -gt "$c0" ] && { systemctl --user stop $u; say "SIDE DROP: $u stopped after pair $c (resumable per pair)"; break; }
        sleep 2
      done
    done
    if tmux has-session -t misscause 2>/dev/null; then
      while systemctl --user list-units --type=service --state=active --no-legend 'mc-*' | grep -q .; do sleep 2; done
      tmux kill-session -t misscause; say "SIDE DROP: MISS_CAUSES runner (tmux misscause) stopped between items"
    fi
    say "SIDE DROPPED: side lane off (nrchain_f.stop; NameRTS reruns and MISS_CAUSES stopped at boundaries). Main lanes and held-out lane untouched. Boot resume would restart tmux misscause: remove it there by hand if the side lane must stay off after a restart"
    exit 0
  fi
  sleep 60
done
