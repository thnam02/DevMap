#!/bin/bash
# cloud/fillband.sh (user, 2026-12-23 ~18:40Z, B1C_PREREG.md "Filling the machine"): keep the load between 28 and 34.
# Every minute the 1-minute load is read.
#  - above 40 for 5 minutes: the lowest tier is stopped first: tier 4 (held-out NameRTS isolation units cj-nriso-*) - the
#    youngest unit is stopped and requeued (stop marker first, as cloud/memguard.sh's nrstop; it runs again later from
#    where its chunk starts) and ~/cloud-queue/fill.hold4 keeps new tier-4 jobs from starting (cloud/slot.sh); with no
#    tier-4 unit left, tier 3: the "nrek" round is taken out of ~/cloud-queue/b1ct.rounds (no new NameRTS/EkstaP run
#    starts; running ones finish) and ~/cloud-queue/fill.hold3 marks it. Tiers 1 and 2 are never stopped.
#  - under 28 for 3 minutes with nothing of tier 1 waiting for a place (no slot.sh waiter for a dask, sympy or lane
#    rerun key): the next lower tier is allowed again, tier 3 first (nrek put back), then tier 4 (fill.hold4 removed).
# At most one action per 5 minutes. Log: ~/cloud-logs/fillband.log. DRY=1: print the decision once and exit.
Q=/home/thnam/cloud-queue; L=/home/thnam/cloud-logs/fillband.log; HI=${FILL_HI:-40}; LO=${FILL_LO:-28}
export XDG_RUNTIME_DIR=/run/user/$(id -u)
log() { echo "$(date -u +%FT%TZ) fillband: $*" >> $L; [ -n "$DRY" ] && echo "$*"; }
exec 9>/tmp/fillband.lock; [ -n "$DRY" ] || flock -n 9 || exit 0
t1wait() { pgrep -af 'cloud/slot.sh' | awk '{print $NF}' | grep -E '^b1ct-(dask|sympy)-r|-vr11-' | sort -u; }
nrunits() { systemctl --user list-units 'cj-nriso-*' --no-legend --state=active | awk '{print $1}' | sed 's/\.service$//'; }
youngest() { local y= yt=0 t; for u in $(nrunits); do t=$(systemctl --user show -p ActiveEnterTimestampMonotonic --value $u.service); [ "${t:-0}" -gt $yt ] && { yt=$t; y=$u; }; done; echo $y; }
hi=0; lo=0; last=0
while true; do
  l=$(cut -d' ' -f1 /proc/loadavg); now=$(date +%s)
  if awk -v l=$l -v m=$HI 'BEGIN{exit !(l > m)}'; then hi=$((hi + 1)); else hi=0; fi
  if awk -v l=$l -v m=$LO 'BEGIN{exit !(l < m)}'; then lo=$((lo + 1)); else lo=0; fi
  [ -n "$DRY" ] && { hi=5; lo=3; last=0; echo "load $l; tier-4 units: $(nrunits | tr '\n' ' '); tier-1 waiting: $(t1wait | tr '\n' ' '); rounds: $(tr '\n' ' ' < $Q/b1ct.rounds)"; }
  if [ $((now - last)) -ge 300 ]; then
    if [ $hi -ge 5 ]; then
      u=$(youngest)
      if [ -n "$u" ]; then
        if [ -n "$DRY" ]; then echo "DRY: would stop and requeue $u (tier 4), hold tier 4"; else
          mkdir -p $Q/requeue $Q/stopped; touch $Q/fill.hold4 $Q/requeue/${u#cj-}; date -u +%FT%TZ > $Q/stopped/${u#cj-}
          rm -f $Q/loadpause/$u; systemctl --user thaw $u.service 2>/dev/null; systemctl --user stop $u.service
          log "load $l above $HI for 5 min: $u (tier 4) stopped and requeued; new tier-4 jobs held"; fi
        last=$now; hi=0
      elif grep -qx nrek $Q/b1ct.rounds; then
        if [ -n "$DRY" ]; then echo "DRY: would take nrek out of the rounds (tier 3)"; else
          grep -vx nrek $Q/b1ct.rounds > $Q/b1ct.rounds.new; mv $Q/b1ct.rounds.new $Q/b1ct.rounds; touch $Q/fill.hold3 $Q/fill.hold4
          log "load $l above $HI for 5 min, no tier-4 unit: tier 3 (nrek) holds new runs"; fi
        last=$now; hi=0
      fi
    elif [ $lo -ge 3 ] && [ -z "$(t1wait)" ]; then
      if [ -e $Q/fill.hold3 ]; then
        if [ -n "$DRY" ]; then echo "DRY: would put nrek back (tier 3)"; else
          grep -qx nrek $Q/b1ct.rounds || { cat $Q/b1ct.rounds > $Q/b1ct.rounds.new; echo nrek >> $Q/b1ct.rounds.new; mv $Q/b1ct.rounds.new $Q/b1ct.rounds; }
          rm -f $Q/fill.hold3; log "load $l under $LO for 3 min, tier 1 not waiting: tier 3 (nrek) allowed again"; fi
        last=$now; lo=0
      elif [ -e $Q/fill.hold4 ]; then
        if [ -n "$DRY" ]; then echo "DRY: would allow tier 4 again"; else
          rm -f $Q/fill.hold4; log "load $l under $LO for 3 min, tier 1 not waiting: tier 4 allowed again"; fi
        last=$now; lo=0
      fi
    fi
  fi
  [ -n "$DRY" ] && exit 0
  [ $(( now / 60 % 30 )) -eq 0 ] && log "load $l (above $HI: $hi min, under $LO: $lo min); holds: $(ls $Q/fill.hold* 2>/dev/null | xargs -n1 basename 2>/dev/null | tr '\n' ' ')"
  sleep 60
done
