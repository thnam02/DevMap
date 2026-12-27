#!/bin/bash
# b1b_freeze_rerun.sh (user, 2026-12-17): the three B1b sympy v2.5.1 instances that ran through the disk freeze
# (2026-12-16T20:35:27Z to 2026-12-17T02:24:48Z) each had a tool hit its time limit inside it (24152 EkstaP init, 23117
# NameRTS init, 20428 testmon recording): run again after B1b ends, both rows kept (results/disk_freeze_20261216.json).
# Nothing here goes ahead of the fix-round queues (user), so it waits for:
#   1. B1b sympy v2.5.1 to end (unit b1b-v251 inactive, queue/b1b-sympy25.v251.done from slot_1216.sh);
#   2. Track C's last step (v26c_main.sh says "end" in v26eval.log: its final B1b sympy selection and the gate table);
#   3. a quiet slot as slot_1216.sh's (no overnight/main.window, MemAvailable >= 14 GB), no b1b.pause, and
#      overnight/main_rerun.lock (held for the rerun, so nothing else of the reruns is timed beside it: dask's
#      freeze rerun and NameRTS's isolation runs take the same lock).
# Then:
#   4. each of the three live rows is checked to be the freeze row (its secs as recorded); it is moved to
#      results/b1b/superseded.jsonl with the reason (the freeze row is kept there; the rerun row goes to rows.w*.jsonl),
#      and the instance's work folder is renamed <id>.freeze-20261216 (kept; the rerun starts clean). Each rows file and
#      superseded.jsonl committed on its own;
#   5. b1b_run_v25.sh runs the three (B1B_IDS) exactly as B1b sympy ran (slot_1216.sh item 3): worktree ~/devmap-v251-b1b
#      at proviso-v2.5.1 with its harness as it is (not re-synced), capped.sh main slice, 3 workers, suite limit 3600 s;
#      it writes, reports and commits as it does after every B1b run;
#   6. each instance must then have a new row (secs not the freeze row's); alerts "B1B FREEZE RERUN".
# Never kills anything; a row that is not the recorded freeze row stops the step before anything moves.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; Q=$OV/queue; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results
WB=$HOME/devmap-v251-b1b; B=$HOME/proviso-logs/bin; I=$W/b1b-sympy__sympy/b1b
L=$HOME/proviso-logs/resume.log; O=$HOME/proviso-logs/overnight.log; A=$HOME/proviso-logs/nightwatch.alerts
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
IDS="sympy__sympy-20428,sympy__sympy-23117,sympy__sympy-24152"
log() { echo "$(date -u +%FT%TZ) b1b_freeze_rerun: $*" >> $L; }
say() { echo "$(date -u +%FT%TZ) B1B FREEZE RERUN: $*" | tee -a $A >> $O; log "$*"; }
mavail() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }
c() { cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || for i in 1 2 3 4 5; do $G commit -q -m "$2" -- "$1" && break; sleep 15; done; }; }
push() { cd $DEV && GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>/dev/null || log "push failed (heartbeat retries)"; }

[ -f $OV/b1b_freeze_rerun.done ] && { log "already done"; exit 0; }
log "waiting for B1b sympy v2.5.1 to end"
until [ -f $Q/b1b-sympy25.v251.done ] && ! systemctl --user is-active -q b1b-v251; do sleep 300; done
log "B1b sympy v2.5.1 has ended; waiting for Track C's last step (V26C: end)"
until grep -q 'V26C: end' $HOME/proviso-logs/v26eval.log; do sleep 300; done
exec 8>>$OV/main_rerun.lock
said=""
while true; do
  if [ ! -f $OV/main.window ] && [ ! -f $W/swe/b1b.pause ] && [ "$(mavail)" -ge 14336 ]; then
    flock 8; [ -f $OV/main.window ] || [ "$(mavail)" -lt 14336 ] && { flock -u 8; sleep 120; continue; }; break
  fi
  [ -z "$said" ] && { log "waits for the quiet slot (MemAvailable $(mavail) MB)"; said=1; }; sleep 120
done
pgrep -f 'b1b.py' >/dev/null && { say "another b1b.py runs; not started, waiting for the user"; exit 1; }
say "starts: $IDS (MemAvailable $(mavail) MB)"

# 4. the freeze rows to superseded.jsonl (checked first), the work folders renamed
cd $DEV/research/v2
out=$(python3 - "$RES" <<'P'
import glob, json, os, sys
R = os.path.join(sys.argv[1], "b1b")
fz = json.load(open(os.path.join(sys.argv[1], "disk_freeze_20261216.json")))["b1b_sympy_v251_in_flight"]
live = {}
for f in sorted(glob.glob(f"{R}/rows.w*.jsonl")):
    for l in open(f):
        if l.strip():
            r = json.loads(l)
            if r["id"] in fz:
                live[r["id"]] = (f, r)
bad = [i for i in fz if i not in live or abs((live[i][1].get("secs") or 0) - fz[i]["row_secs"]) >= 0.05]
if bad:
    print("STOP not the recorded freeze row:", " ".join(bad)); sys.exit(0)
moved = []
for f in sorted({v[0] for v in live.values()}):
    keep = []
    for l in open(f):
        r = json.loads(l) if l.strip() else None
        if r and r["id"] in fz and abs((r.get("secs") or 0) - fz[r["id"]]["row_secs"]) < 0.05:
            moved.append({"superseded": "superseded 2026-12-17: ran through the disk freeze of 2026-12-16 (a tool hit its "
                          "time limit inside it); run again after B1b, both rows kept (results/disk_freeze_20261216.json)", **r})
        elif l.strip():
            keep.append(l if l.endswith("\n") else l + "\n")
    open(f + ".tmp", "w").writelines(keep)
    os.replace(f + ".tmp", f)
with open(f"{R}/superseded.jsonl", "a") as fh:
    for r in moved:
        fh.write(json.dumps(r) + "\n")
print("moved", " ".join(r["id"] for r in moved), "files", " ".join(sorted({os.path.basename(v[0]) for v in live.values()})))
P
)
log "$out"
case "$out" in STOP*) say "$out; nothing moved, waiting for the user"; exit 1 ;; esac
for f in $(echo "$out" | sed 's/.* files //'); do
  c research/v2/results/b1b/$f "B1b $f: the three disk-freeze rows moved to superseded.jsonl before their rerun (user 2026-12-17)"
done
c research/v2/results/b1b/superseded.jsonl "B1b superseded.jsonl: the three disk-freeze rows (sympy 20428, 23117, 24152) kept before their rerun"
push
for id in ${IDS//,/ }; do
  [ -d $I/$id ] && mv $I/$id $I/$id.freeze-20261216 && log "work folder $id renamed $id.freeze-20261216"
done

# 5. the rerun, as B1b sympy ran
[ "$(git -C $WB describe --tags --exact-match 2>/dev/null)" = proviso-v2.5.1 ] && [ -z "$(git -C $WB status --porcelain -- src)" ] \
  || { say "$WB is not at proviso-v2.5.1 or its src/ differs; rows moved, rerun not started, waiting for the user"; exit 1; }
echo "$(date -u +%FT%TZ) PHASE 2: B1b sympy disk-freeze rerun start ($IDS; main slice, 3 workers, suite limit 3600 s)" >> $O
bash $B/capped.sh b1b-freeze $HOME/proviso-logs/b1b.log /usr/bin/env B1B_VER=2.5.1 B1B_WT=$WB PROVISO_TEST_TIMEOUT=3600 \
  B1B_WORKERS=3 B1B_IDS=$IDS /bin/bash $B/b1b_run_v25.sh sympy__sympy
rc=$?; flock -u 8

# 6. a new row per instance
res=$(python3 - "$RES" <<'P'
import glob, json, os, sys
R = os.path.join(sys.argv[1], "b1b")
fz = json.load(open(os.path.join(sys.argv[1], "disk_freeze_20261216.json")))["b1b_sympy_v251_in_flight"]
live = {}
for f in sorted(glob.glob(f"{R}/rows.w*.jsonl")):
    for l in open(f):
        if l.strip():
            r = json.loads(l)
            if r["id"] in fz:
                live[r["id"]] = r
for i in fz:
    r = live.get(i)
    bad = [t for t, e in ((r or {}).get("R") or {}).get("tools", {}).items() if isinstance(e, dict) and e.get("error") and t != "tdad"]
    print(i, "no row" if not r else f"{r.get('status')} secs {r.get('secs')}" + (f" tool errors: {', '.join(bad)}" if bad else ""))
P
)
log "rerun exit $rc: $res"
if echo "$res" | grep -q 'no row'; then say "rerun exit $rc, not every instance has a row: $res; waiting for the user"
else touch $OV/b1b_freeze_rerun.done; say "done (exit $rc): $(echo $res | tr '\n' ';')"; fi
log "end"
