#!/bin/bash
# nw_note.sh TEXT: one decision line in results/NIGHT_WATCH_1220.md (time first), committed on its own (user, 2026-12-19).
F=$HOME/proviso-dev/research/v2/results/NIGHT_WATCH_1220.md
exec 9>>/tmp/nw_note.lock; flock 9
echo "- $(date -u +%FT%H:%MZ) $*" >> $F
cd $HOME/proviso-dev && git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "NIGHT_WATCH_1220.md: $(echo "$*" | cut -c1-80)" -- research/v2/results/NIGHT_WATCH_1220.md
echo "$(date -u +%FT%TZ) NIGHT WATCH: $*" >> $HOME/proviso-logs/nightwatch.alerts
