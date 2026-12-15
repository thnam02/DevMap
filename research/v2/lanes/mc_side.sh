#!/bin/bash
# mc_side.sh (user, 2026-12-14): MISS_CAUSES jobs that fit the 2 GB side limit no longer wait for the v2.5.1 ablation
# (a change of the 1 Dec side order; mc_bypass.sh did this for sqlalchemy only on 11 Dec). heldout_select._busy() in
# every checkout (dev, v2.5, v2.5.1) makes a side turn wait while overnight/abl251.pending exists. This watcher moves
# the flag aside (abl251.pending.aside-for-mc) while a miss_causes unit (mc-*, side slice) with MemoryMax <= 2G is
# active and no other side unit is, and puts it back the moment another side unit is active (the ablation's own units
# included) or no mc-* unit has been active for 10 minutes. An mc-* unit above 2 GB (after_window_side.sh's 6G
# sqlalchemy run) moves the flag itself, as before: it neither moves the flag here nor makes the watcher put it back.
# The ablation keeps its place after the second window. Side priority, the 2 GB limit, the memory guard (sidegate) and
# the second window's side.hold are unchanged. Only heldout_select's side turn reads the flag: miss_causes, and the
# held-out walk and precheck, which are not running. Tmux mcside; log ~/proviso-logs/resume.log.
# (user, 2026-12-14: "if it would need more than 2 GB, leave it waiting") A unit listed in overnight/mc_side.over2g
# (one name per line, with the reason in mc_side.over2g.why) was killed at its 2 GB limit: it does not fit, so it is
# never released, and the flag is put back while it is active (it waits for the ablation as before).
set -u
OV=$HOME/proviso-work/v2/overnight; F=$OV/abl251.pending; H=$OV/abl251.pending.aside-for-mc; X=$OV/mc_side.over2g
L=$HOME/proviso-logs/resume.log; LIM=$((2 * 1024 * 1024 * 1024))
log() { echo "$(date -u +%FT%TZ) mc_side: $*" >> $L; }
exec 9>$OV/mc_side.lock; flock -n 9 || exit 0
side_units() { systemctl --user list-units --type=service --state=active --no-legend 2>/dev/null | awk '{print $1}' | \
               while read -r u; do [[ "$(systemctl --user show $u -p Slice --value)" == app-side.slice ]] && echo ${u%.service}; done; }
fits() { local m; m=$(systemctl --user show $1 -p MemoryMax --value); [[ "$m" =~ ^[0-9]+$ ]] && [ "$m" -le $LIM ]; }
ASIDE_AT=""
restore() {
  [ -e $H ] || return 0
  if [ -e $F ]; then rm -f $H; log "abl251.pending already back ($1): aside copy dropped"
  elif [ -n "$ASIDE_AT" ] && awk -v t="$ASIDE_AT" '$1 > t && /no ablation pair left: abl251.pending removed/ {f=1} END {exit !f}' $L; then
    rm -f $H; log "the ablation ended while the flag was aside: not put back ($1)"
  else mv $H $F && log "abl251.pending put back ($1)"; fi
  ASIDE_AT=""
}
trap 'restore "watcher ended"' EXIT
log "started (user, 2026-12-14): MISS_CAUSES within 2 GB goes before the v2.5.1 ablation"
idle=0
while true; do
  fit=""; big=""; other=""; over=""
  for u in $(side_units); do
    case $u in
      mc-*) if grep -qx "$u" $X 2>/dev/null; then over="$over $u"; elif fits $u; then fit="$fit $u"; else big="$big $u"; fi ;;
      *) other="$other $u" ;;
    esac
  done
  if [ -n "$other" ]; then restore "side unit(s) active:$other"; idle=0
  elif [ -n "$over" ]; then restore "MISS_CAUSES unit(s) shown not to fit 2 GB:$over (mc_side.over2g): they wait"; idle=0
  elif [ -n "$fit" ]; then
    idle=0
    if [ -e $F ] && [ -z "$big" ]; then mv $F $H && ASIDE_AT=$(date -u +%FT%TZ) && log "abl251.pending moved aside for$fit (2 GB side limit)"; fi
  elif [ -n "$big" ]; then idle=0
  else idle=$((idle + 10)); [ $idle -ge 600 ] && [ -e $H ] && restore "no MISS_CAUSES unit for 10 min"
  fi
  sleep 10
done
