#!/bin/bash
# (2026-12-21) disk.hold is not lifted while ~/cloud-queue/prio.hold exists (cloud/loadguard.sh).
# cloud/diskgrow.sh (user, 2026-12-21): the user enlarges the cloud disk to 500 GB in the console. Every minute:
#   - when the disk (lsblk) is larger than the root partition by more than 10 GiB: grow the partition and the
#     filesystem online (growpart DISK 1, resize2fs PART), confirm with df, log, and stop growing (once);
#   - while the root filesystem has under 25 GB free: ~/cloud-queue/disk.hold (cloud/slot.sh starts no new NameRTS
#     job) and finished NameRTS logs are compressed (gzip of nr-logs files not written for 30 minutes); the hold is
#     lifted at 30 GB or more. Nothing is deleted. Log: ~/cloud-logs/diskgrow.log (lines with DISK).
L=/home/thnam/cloud-logs/diskgrow.log; Q=/home/thnam/cloud-queue; NR=/home/thnam/proviso-work/v2/nr-logs
log() { echo "$(date -u +%FT%TZ) diskgrow: DISK $*" >> $L; }
grown=0; log "start: $(lsblk -bdno SIZE /dev/sda | awk '{printf "%.0f GiB disk", $1/2^30}'), $(df -BG --output=avail / | tail -1 | tr -d ' ') free"
while true; do
  if [ $grown = 0 ]; then
    d=$(lsblk -bdno SIZE /dev/sda); p=$(lsblk -bno SIZE /dev/sda1)
    if [ $(( d - p )) -gt $(( 10 * 1073741824 )) ]; then
      log "disk now $((d / 1073741824)) GiB, partition $((p / 1073741824)) GiB: growing online"
      out=$(sudo -n growpart /dev/sda 1 2>&1); log "growpart: $(echo "$out" | tr '\n' ' ')"
      out=$(sudo -n resize2fs /dev/sda1 2>&1); log "resize2fs: $(echo "$out" | tr '\n' ' ' | cut -c1-300)"
      log "df: $(df -h / | tail -1)"; grown=1
    fi
  fi
  f=$(df -BG --output=avail / | tail -1 | tr -dc 0-9)
  if [ $f -lt 25 ]; then
    [ -e $Q/disk.hold ] || { touch $Q/disk.hold; log "free ${f} GB (under 25): new NameRTS jobs held; compressing finished logs"; }
    find $NR -type f ! -name '*.gz' -mmin +30 -size +1M 2>/dev/null | while read -r x; do gzip -q "$x"; done
  elif [ $f -ge 30 ] && [ -e $Q/disk.hold ] && [ ! -e $Q/prio.hold ]; then rm -f $Q/disk.hold; log "free ${f} GB: hold lifted"; fi
  sleep 60
done
