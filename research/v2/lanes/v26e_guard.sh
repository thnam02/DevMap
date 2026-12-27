#!/bin/bash
# lanes/v26e_guard.sh (user, 2026-12-18): beside lanes/after_tag.sh, whose running copy cannot be changed. Every Track E
# item that exits 0 (a "v26e SLICE ITEM exit 0" line in v26rerun.log) is checked: rows planned against rows written
# (research/v2/v26e_guard.py). Fewer written than planned: an alert ("AFTER TAG: ... rows short") and the item is
# appended to overnight/after_tag.failed, which after_tag.sh reads before Track F: Track F is then not started and the
# user decides. Items that ended before this guard started are checked once at its start. Ends with after_tag.sh.
# tmux te-guard; log ~/proviso-logs/after_tag.log.
W=$HOME/proviso-work/v2; OV=$W/overnight; B=$HOME/proviso-logs; EL=$B/v26rerun.log; L=$B/after_tag.log
A=$B/nightwatch.alerts; PY=$HOME/proviso-work/venv-v26/bin/python; G=$HOME/proviso-dev/research/v2/v26e_guard.py
say() { echo "$(date -u +%FT%TZ) v26e_guard: $*" >> $L; }
check() {   # SLICE ITEM...
  local s=$1; shift
  local out rc
  out=$(PROVISO_WORK=$W timeout 1800 $PY $G "$@" 2>&1); rc=$?
  out=$(echo "$out" | tail -3 | tr '\n' ' ')
  say "$s $*: $out"
  if [ "$rc" = 4 ]; then
    echo "short $s $*" >> $OV/after_tag.failed
    echo "$(date -u +%FT%TZ) AFTER TAG: Track E $s $* exited 0 with rows short: $out (Track F will not start; for the user)" >> $A
  elif [ "$rc" != 0 ]; then
    echo "$(date -u +%FT%TZ) AFTER TAG: Track E guard could not check $s $* (exit $rc): $out" >> $A
  fi
}
say "start"
grep -E 'v26e (side|main) .* exit 0 kill 0$' $EL | sed -E 's/^[^ ]+ v26e (side|main) (.*) exit 0 kill 0$/\1 \2/' | sort -u |
  while read -r s item; do check $s $item; done
tail -n0 -F $EL | while read -r line; do
  if [[ "$line" =~ v26e\ (side|main)\ (.*)\ exit\ 0\ kill\ 0$ ]]; then
    check "${BASH_REMATCH[1]}" ${BASH_REMATCH[2]}
  fi
  if [ -f $OV/after_tag.done ] || ! pgrep -f 'lanes/after_tag.sh' > /dev/null; then say "after_tag.sh ended: guard ends"; break; fi
done
