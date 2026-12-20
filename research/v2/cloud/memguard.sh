#!/bin/bash
# cloud/memguard.sh (night watch 2026-12-20; user: "keep 15 GiB free", trace first): every 20 s, while MemAvailable is
# under 15 GiB, the largest NameRTS unit (cj-nriso-*) is frozen (systemctl freeze: nothing killed, it continues where
# it stopped); a frozen unit is thawed when MemAvailable exceeds 15 GiB + 10 GiB margin. Trace jobs and checks are never
# frozen. A unit frozen for more than 2 h is reported in the log as stuck (the night watch decides).
L=/home/thnam/cloud-logs/memguard.log
C=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice
log() { echo "$(date -u +%FT%TZ) memguard: $*" >> $L; }
exec 9>/tmp/memguard.lock; flock -n 9 || exit 0
log start
declare -A since
while true; do
  m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
  if [ $m -lt 15 ]; then
    big=; bm=0
    for d in $C/cj-nriso-*.service; do [ -d $d ] || continue
      u=$(basename $d .service); [ "$(systemctl --user show -p FreezerState --value $u.service)" = running ] || continue
      x=$(( $(cat $d/memory.current) / 1073741824 )); [ $x -gt $bm ] && { bm=$x; big=$u; }
    done
    [ -n "$big" ] && { systemctl --user freeze $big.service; since[$big]=$(date +%s); log "MemAvailable ${m} GiB: $big (${bm} GiB) frozen"; }
  elif [ $m -gt 25 ]; then
    for u in "${!since[@]}"; do
      systemctl --user thaw $u.service 2>/dev/null; log "MemAvailable ${m} GiB: $u thawed"; unset since[$u]; break
    done
  fi
  for u in "${!since[@]}"; do [ $(( $(date +%s) - since[$u] )) -gt 7200 ] && { log "STUCK: $u frozen over 2 h"; since[$u]=$(date +%s); }; done
  sleep 20
done
