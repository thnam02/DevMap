#!/bin/bash
# mc_bypass.sh (user, 2026-12-11): MISS_CAUSES for B1 sqlalchemy goes before the v2.5.1 ablation (a change of the 1 Dec
# order for this job only). heldout_select._busy() makes every side job yield while overnight/abl251.pending exists; the
# ablation lane (lane251b.sh) left that flag at 3 Dec 07:28Z and is not running. The flag is moved aside while the
# mc-sqlalchemy unit(s) of miss_causes_run.sh run and put back the moment any other mc-* unit starts or no mc-sqlalchemy
# unit has run for 10 minutes, so every other side job still yields to the ablation. Side priority and the memory
# guard are unchanged (the unit's own limits; sidegate in _turn). Tmux mcbypass.
OV=$HOME/proviso-work/v2/overnight; F=$OV/abl251.pending; H=$OV/abl251.pending.aside-for-mc-sqlalchemy
L=$HOME/proviso-logs/resume.log
log() { echo "$(date -u +%FT%TZ) mc_bypass: $*" >> $L; }
restore() { [ -e $H ] && mv $H $F && log "abl251.pending put back ($1)"; }
trap 'restore "bypass ended"' EXIT
[ -e $F ] || { log "abl251.pending absent: nothing to bypass"; exit 0; }
mv $F $H && log "abl251.pending moved aside: MISS_CAUSES for sqlalchemy goes before the v2.5.1 ablation (user, 2026-12-11)"
idle=0
while true; do
  act=$(systemctl --user list-units --state=active --no-legend 'mc-*' 2>/dev/null | awk '{print $1}')
  other=$(echo "$act" | grep -v '^mc-sqlalchemy.service$' | grep . || true)
  [ -n "$other" ] && { restore "another MISS_CAUSES unit started: $other"; exit 0; }
  if echo "$act" | grep -q '^mc-sqlalchemy.service$'; then idle=0; else idle=$((idle + 1)); fi
  [ $idle -ge 600 ] && { restore "no mc-sqlalchemy unit for 10 min"; exit 0; }
  sleep 1
done
