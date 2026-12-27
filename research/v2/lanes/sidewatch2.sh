#!/bin/bash
# side-job guard: every side unit (side-*, v25b-*) at most 2 CPUs. The frozen runs (b1, b1b, ablation) are never touched.
# Measure (2026-11-29, user): MemAvailable from /proc/meminfo, memory that is really available. The earlier measure,
# app.slice memory.current, counts reclaimable page cache, which paused and froze the side lanes without real pressure.
#   available < 4 GB: pause side lanes between items (overnight/side.pause; each lane waits at its gate before the next
#                     item and lets the current one finish); removed when available > 6 GB.
#   available < 2 GB: last resort, freeze the side units; every item in flight (overnight/inflight/<unit>.json, state
#                     running, or a unit without a gate) is written to overnight/frozen_items.jsonl as "frozen during
#                     run", to be rerun. Thawed when available > 4 GB (the pause still holds the next items).
# Each event line gives both measures.
# (2026-12-01, user) disk: /dev/shm, /tmp and the results disk (~/proviso-dev). Any above 80% full: lanes pause between
# items (overnight/disk.pause for the main slice's B1 and B1b, which wait on it between pairs; overnight/side.pause for the
# side lanes) and an event goes to overnight.log; the disk pause is lifted when every one is below 75%.
S=/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice
O=$HOME/proviso-work/v2/overnight
PAUSE=$O/side.pause
DPAUSE=$O/disk.pause
DISK_PAUSE_PCT=${DISK_PAUSE_PCT:-80}; DISK_RESUME_PCT=${DISK_RESUME_PCT:-75}
disk_use() { for m in /dev/shm /tmp $HOME/proviso-dev; do echo "$m $(df -P $m | awk 'NR==2{gsub("%","",$5); print $5}')"; done; }
event() { echo "$(date -u +%FT%TZ) $*"; echo "$(date -u +%FT%TZ) GUARD EVENT: $*" >> $HOME/proviso-logs/overnight.log; }
PAUSE_MB=${AVAIL_PAUSE_MB:-4096}; RESUME_MB=${AVAIL_RESUME_MB:-6144}; FREEZE_MB=${AVAIL_FREEZE_MB:-2048}; THAW_MB=${AVAIL_THAW_MB:-4096}
G() { awk -v m=$1 'BEGIN{printf "%.1f GB", m/1024}'; }
avail_mb() { awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo; }
both() { echo "MemAvailable $(avail_mb) MB (app.slice memory.current $(( $(cat $S/memory.current) / 1048576 )) MB)"; }
echo "$(date -u +%FT%TZ) guard start (MemAvailable): pause < $(G $PAUSE_MB), resume > $(G $RESUME_MB), freeze < $(G $FREEZE_MB), thaw > $(G $THAW_MB); now $(both)"
frozen=0
side_units() { systemctl --user list-units --type=service --state=active --no-legend 'side-*' 'v25b-*' 'v25*' 2>/dev/null | awk '{print $1}'; }
inflight() {   # inflight UNIT.service -> JSON line for frozen_items.jsonl
  u=${1%.service}; f=$O/inflight/$u.json
  python3 - "$u" "$f" <<'EOF'
import json, os, sys, time
u, f = sys.argv[1], sys.argv[2]
rec = {"unit": u, "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "status": "frozen during run"}
st = None
if os.path.exists(f):
    st = json.load(open(f))
    try:
        alive = u in open(f"/proc/{st['pid']}/cgroup").read()
    except OSError:
        alive = False
    if not alive:
        st = None
if st is None:
    rec.update(item=None, note="no gate state for this unit (lane without the gate, or between runs): see its log")
elif st["state"] == "waiting":
    rec = None   # waiting at the gate: nothing in flight
else:
    rec.update(item=st["item"], started=st["at"])
if rec:
    print(json.dumps(rec))
EOF
}
# units left frozen by an earlier guard: their items are frozen during run too; thawed by the rule below
for u in $(systemctl --user list-units --type=service --no-legend 'side-*' 'v25b-*' 'v25*' 2>/dev/null | awk '{print $1}'); do
  if [ "$(systemctl --user show -p FreezerState --value $u)" = frozen ]; then
    inflight $u >> $O/frozen_items.jsonl; frozen=1
    echo "$(date -u +%FT%TZ) start: $u was left frozen by the previous guard (in frozen_items.jsonl)"
  fi
done
while true; do
  units=$(side_units)
  for u in $units; do
    q=$(systemctl --user show -p CPUQuotaPerSecUSec --value $u)
    # (2026-12-03) only a unit with no quota gets 2 CPUs; a lower quota (1 CPU while B1 sqlalchemy records) is kept
    [ "$q" = "infinity" ] && systemctl --user set-property --runtime $u CPUQuota=200% 2>/dev/null
  done
  # (2026-12-03, user) unit b1 above 18 GB: side lanes pause between items (side.pause, flagged b1.mempause), lifted
  # when b1 is below 16 GB and memory is otherwise fine
  b1m=$(( $(systemctl --user show -p MemoryCurrent --value b1 2>/dev/null | grep -E '^[0-9]+$' || echo 0) / 1048576 ))
  if [ $b1m -gt 18432 ] && [ ! -f $O/b1.mempause ]; then
    touch $O/b1.mempause $PAUSE; event "unit b1 at $b1m MB (> 18 GB): side lanes paused between items"
  elif [ -f $O/b1.mempause ] && [ $b1m -lt 16384 ]; then
    rm -f $O/b1.mempause; echo "$(date -u +%FT%TZ) unit b1 at $b1m MB (< 16 GB): b1 memory pause lifted"
  fi
  du_=$(disk_use); hi=$(echo "$du_" | awk -v p=$DISK_PAUSE_PCT '$2>p{print $1" "$2"%"}' | tr '\n' ' ')
  lo=$(echo "$du_" | awk -v p=$DISK_RESUME_PCT 'BEGIN{ok=1} $2>=p{ok=0} END{print ok}')
  if [ -n "$hi" ] && [ ! -f $DPAUSE ]; then
    touch $DPAUSE $PAUSE; event "disk above ${DISK_PAUSE_PCT}%: $hi- lanes paused between items (disk.pause, side.pause)"
  elif [ -f $DPAUSE ] && [ "$lo" = 1 ]; then
    rm -f $DPAUSE; event "disk below ${DISK_RESUME_PCT}% everywhere ($(echo "$du_" | tr '\n' ' ')): disk pause lifted"
  fi
  av=$(avail_mb)
  if [ ! -f $PAUSE ] && [ $av -lt $PAUSE_MB ]; then
    touch $PAUSE; echo "$(date -u +%FT%TZ) $(both) < $(G $PAUSE_MB): side lanes paused between items"
  elif [ -f $PAUSE ] && [ $frozen = 0 ] && [ $av -gt $RESUME_MB ] && [ ! -f $DPAUSE ] && [ ! -f $O/b1.mempause ]; then
    rm -f $PAUSE; echo "$(date -u +%FT%TZ) $(both) > $(G $RESUME_MB): side lanes resumed"
  fi
  if [ $frozen = 0 ] && [ $av -lt $FREEZE_MB ]; then
    for u in $units; do inflight $u >> $O/frozen_items.jsonl; systemctl --user freeze $u 2>/dev/null; done
    frozen=1; echo "$(date -u +%FT%TZ) $(both) < $(G $FREEZE_MB): LAST RESORT froze $(echo $units | tr '\n' ' ')(in-flight items in frozen_items.jsonl)"
  elif [ $frozen = 1 ] && [ $av -gt $THAW_MB ]; then
    for u in $(systemctl --user list-units --type=service --no-legend 'side-*' 'v25b-*' 'v25*' 2>/dev/null | awk '{print $1}'); do
      systemctl --user thaw $u 2>/dev/null
    done
    frozen=0; echo "$(date -u +%FT%TZ) $(both) > $(G $THAW_MB): thawed (pause holds the next items until > $(G $RESUME_MB))"
  fi
  sleep 20
done
