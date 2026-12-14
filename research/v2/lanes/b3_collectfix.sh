#!/bin/bash
# b3_collectfix.sh (user, 2026-12-14): after B3's last case, fix b3.collect_text, selftest it, and rerun the B3 sympy
# cases its bug made status "harness" (b3_collectfix.py select), before the second window, which stays held (frozen:
# overnight/second_window.held_scope) until this ends. Tmux b3collectfix; log ~/proviso-logs/b3_collectfix.log; alerts
# "B3 COLLECTFIX: ..." in nightwatch.alerts.
#  0. Waits for B3's normal end: overnight/b3.done and no tmux b3, b3-w1, b3-w2. B3 ending otherwise: alert, waits.
#  1. The fix, two commits of b3.py, nothing else in it (mkfix.py replaces collect_text only, asserting its old text):
#     the plugin folder on the collect-only check's path; then the check raises when pytest ends before collecting.
#     (user, 2026-12-14) A third commit: collect_stage knows a traceback by its frame lines when the kept last 50 lines
#     start below its "Traceback" header (b3.fix3.py, the file collect_stage_check.py was run on: results/b3/
#     collect_stage_check.json, 2 of 40 stored outputs change, the 2 sphinx rows; a counted start-up case the same).
#  2. Selftest (b3_collect_check.py, a unit like B3's: CPUs 10,11, MemoryMax of the sympy phase): the collect-only check
#     alone on the fastest hit case and on one counted non-sympy file-level case, with the fail-loud test. Gate: sympy
#     collects after the fix (a pytest collection summary, nothing raised) and the old call ends on the noslow error;
#     non-sympy gives the same files before and after; both fail-loud tests raise. Else: alert, stop.
#  3. Fit: now + 14 h (the estimate at stored times + 60%, 3 workers) must be before 2026-12-18T00:00Z. Else: alert, stop.
#  4. The hit rows to results/b3/superseded.jsonl (each verbatim, "superseded" added), off rows.w*.jsonl; then the
#     start-up rows (b3_collectfix.py select-startup: sphinx-9602 mini-gemini-2.5-pro, sphinx-10757 sweagent-claude3.5).
#  5. Worker 0 first reruns the start-up rows as the non-sympy phase ran them (1800 s limit, MemoryMax 4G, no
#     deadline), then joins the sympy reruns. The reruns: workers 0, 1, 2 (units b3, b3-w1, b3-w2, b3_unit.sh: their CPUs, MemoryMax of the sympy phase, 3600 s
#     limit, B3_DEADLINE, guards), B3_ONLY = the hit ids: b3.py's fixed order, env locks, noslow and every other rule.
#  6. Rows committed (one file per commit), report.md regenerated (b3.py report), verify. Not every id with a new row:
#     alert, the hold stays for the user.
#  7. (user, 2026-12-14) MISS_CAUSES, before the v2.5.1 ablation (mc_side.sh): miss_causes.py's _pytest fix (plugin
#     folder on its path; raises when pytest ends before collecting), one commit, also into the v2.5 and v2.5.1
#     checkouts' copies; the 3 B1 sympy records hit by the noslow error to sympy/misscause/superseded.jsonl; then
#     regenerated (unit mc-sympy as miss_causes_run.sh runs it: side slice, 2G) and MISS_CAUSES.md written and committed.
#     The second window waits for this at most 45 min, then is thawed; the rest goes on at side priority.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; B=$HOME/proviso-logs; DEV=$HOME/proviso-dev; WT=$HOME/devmap-v251-b3
V=$DEV/research/v2; R=research/v2/results/b3; CF=$B/bin/collectfix; LOG=$B/b3_collectfix.log; A=$B/nightwatch.alerts
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
DEADLINE=2026-12-18T00:00:00Z; FIT_S=$((15 * 3600))
SYMPY_CASE="sympy__sympy-20801::verified/20250627_agentless_MCTS-Refine-7B"
OTHER_CASE="sphinx-doc__sphinx-10451::lite/20240725_opendevin_codeact_v1.8_claude35sonnet"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
say() { echo "$(date -u +%FT%TZ) $*" >> $LOG; echo "$(date -u +%FT%TZ) B3 COLLECTFIX: $*" >> $B/overnight.log; }
alert() { say "$*"; echo "$(date -u +%FT%TZ) B3 COLLECTFIX: $*" >> $A; }
gc() { cd $DEV; git add -- "$1"; git diff --cached --quiet -- "$1" && return 0
       for k in 1 2 3 4 5 6; do $G commit -q -m "$2" -- "$1" && return 0; sleep 20; done; return 1; }
push() { cd $DEV; GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc >/dev/null 2>&1 || say "push failed: kept local"; }
sess() { tmux has-session -t =b3 2>/dev/null || tmux has-session -t =b3-w1 2>/dev/null || tmux has-session -t =b3-w2 2>/dev/null; }
exec 9>$OV/b3_collectfix.lock; flock -n 9 || { say "already running"; exit 0; }

# 0.
say "armed: waiting for B3's normal end (overnight/b3.done, no tmux b3, b3-w1, b3-w2)"
told=0
while true; do
  if ! sess; then
    [ -f $OV/b3.done ] && break
    [ $told = 0 ] && { sleep 1800; sess || [ -f $OV/b3.done ] || { alert "B3's workers are gone but overnight/b3.done is missing (stopped, not ended): nothing done; waiting for the user or b3.done"; told=1; }; }
  fi
  sleep 120
done
say "B3 has ended (b3.done $(date -u -r $OV/b3.done +%FT%TZ))"

# 1. (2026-12-14 16:38Z: the first run committed fix 1 only, then wrote fixes 2 and 3 to a stray ~/proviso-dev/b3.py
#    because gc left the shell in $DEV and the copies used a relative path; every path here is absolute, each commit is
#    checked to have changed b3.py, and the step goes on from whichever fix b3.py already holds.)
BP=$V/b3.py
state() { local h; h=$(sha256sum $BP | cut -c1-64)
  for k in 3 2 1; do [ "$h" = "$(sha256sum $CF/b3.fix$k.py | cut -c1-64)" ] && { echo $k; return; }; done
  [ "$h" = "$(cat $CF/base.sha256)" ] && { echo 0; return; }; echo x; }
fixcommit() {   # fixcommit K MESSAGE: b3.py from fix K-1 to fix K, one commit that changes b3.py
  local before; before=$(git -C $DEV log -1 --format=%H -- research/v2/b3.py)
  cp $CF/b3.fix$1.py $BP.new && mv $BP.new $BP
  gc research/v2/b3.py "$2" || return 1
  [ "$(git -C $DEV log -1 --format=%H -- research/v2/b3.py)" != "$before" ] && git -C $DEV diff --quiet HEAD -- research/v2/b3.py
}
python3 $CF/mkfix3.py $CF/b3.fix2.py /tmp/b3.fix3.check.py && cmp -s /tmp/b3.fix3.check.py $CF/b3.fix3.py \
  || { alert "STOP: the prepared collect_stage change does not follow from fix 2; nothing applied"; exit 3; }
S0=$(state)
case $S0 in
  0) python3 $CF/mkfix.py $BP $CF/b3.fix1.py $CF/b3.fix2.py >> $LOG 2>&1 || { alert "STOP: b3.py's collect_text is not the expected text; no fix applied"; exit 3; } ;;
  1|2|3) say "b3.py already holds fix $S0" ;;
  *) alert "STOP: b3.py is neither the base nor one of the prepared fixes; nothing applied"; exit 3 ;;
esac
[ $S0 -lt 1 ] && { fixcommit 1 "b3.py: collect_text puts the plugin folder on its path, as every test run has it (sympy's -p noslow stopped its collect-only run at start-up; user, 2026-12-14)" || { alert "STOP: the first b3.py fix did not commit"; exit 3; }; }
F1=$(git -C $DEV log --format=%h -1 --grep='collect_text puts the plugin folder' -- research/v2/b3.py)
[ $S0 -lt 2 ] && { fixcommit 2 "b3.py: collect_text raises when pytest ends before collecting, so a start-up error is never read as collected (user, 2026-12-14)" || { alert "STOP: the second b3.py fix did not commit"; exit 3; }; }
F2=$(git -C $DEV log --format=%h -1 --grep='collect_text raises when pytest ends' -- research/v2/b3.py)
[ $S0 -lt 3 ] && { fixcommit 3 "b3.py: collect_stage knows a start-up traceback by its frame lines when the kept 50 lines start below its header (sphinx-9602, sphinx-10757; user, 2026-12-14)" || { alert "STOP: the collect_stage change did not commit"; exit 3; }; }
F3=$(git -C $DEV log --format=%h -1 --grep='collect_stage knows a start-up traceback' -- research/v2/b3.py)
[ "$(state)" = 3 ] || { alert "STOP: the committed b3.py is not the file the stage selftest ran on"; exit 3; }
[ -n "$F1" ] && [ -n "$F2" ] && [ -n "$F3" ] && [ "$F1" != "$F2" ] && [ "$F2" != "$F3" ] || { alert "STOP: the three b3.py commits are not all there ($F1 $F2 $F3)"; exit 3; }
push
rsync -a --exclude results/ --exclude __pycache__/ $V/ $WT/research/v2/
cmp -s $V/b3.py $WT/research/v2/b3.py || { alert "STOP: B3's tree did not take the fixed b3.py"; exit 3; }
alert "b3.py fixed: $F1 (plugin folder on the collect-only check's path), $F2 (the check raises when pytest ends before collecting), $F3 (collect_stage: a start-up traceback known by its frame lines)"

# 2.
CAP=$(cat $OV/b3.memmax.sympy)
systemctl --user reset-failed b3-collectcheck 2>/dev/null
systemd-run --user --wait --collect --quiet --unit=b3-collectcheck --slice=app.slice -p MemoryMax=$CAP -p MemorySwapMax=0 \
  -p CPUQuota=200% -p Nice=10 -p OOMScoreAdjust=800 -p WorkingDirectory=$WT \
  -p StandardOutput=append:$LOG -p StandardError=append:$LOG \
  -E "PROVISO_WORK=$W" -E "RESCORE_RESULTS=$V/results" -E "B3_OUT=$V/results/b3" -E PROVISO_TEST_TIMEOUT=3600 \
  -E NAMERTS_WORKERS=1 -E NAMERTS_HOME=$W/NameRTS -E NAMERTS_DEPS=$W/nr-deps-3.12 -E TDAD_SRC=$W/TDAD/tdad/src \
  -E PROVISO_TAG=proviso-v2.5.1 -E HOME=$HOME -E PATH=$PATH \
  /usr/bin/taskset -c $(head -1 $OV/b3.cpus.b3) $W/../venv/bin/python -u research/v2/b3_collect_check.py "$SYMPY_CASE" "$OTHER_CASE" --loud
rc=$?
gate=$(python3 - "$V/results/b3/collect_check" "$SYMPY_CASE" "$OTHER_CASE" <<'PY'
import json, os, re, sys
d, s, o = sys.argv[1:]
f = lambda c: json.load(open(os.path.join(d, re.sub(r"[^A-Za-z0-9_.-]+", "_", c) + ".json")))
try:
    a, b = f(s), f(o)
except (OSError, ValueError) as e:
    print("FAIL no selftest output: " + str(e)); sys.exit()
bad = []
if a["after_fix"].get("raised") or not a["after_fix"].get("summary"):
    bad.append("sympy: the fixed check did not collect")
if 'noslow' not in a["before_fix"].get("last_line", ""):
    bad.append("sympy: the old call did not end on the noslow error")
if not b.get("same_answer"):
    bad.append("non-sympy: answers differ before and after the fix")
for x, n in ((a, "sympy"), (b, "non-sympy")):
    if not str(x.get("fail_loud", "")).startswith("raised"):
        bad.append(n + ": fail-loud test did not raise")
print(("FAIL " + "; ".join(bad)) if bad else "OK")
PY
)
for c in "$SYMPY_CASE" "$OTHER_CASE"; do
  j=$R/collect_check/$(echo "$c" | sed 's/[^A-Za-z0-9_.-]\+/_/g').json
  [ -f $DEV/$j ] && gc $j "collect_check/$(basename $j): the collect-only check alone on $c, before and after the collect_text fix (b3_collect_check.py; user, 2026-12-14)"
done
push
alert "selftest (exit $rc): $gate; $(grep -E '^(sympy|sphinx)' $LOG | tail -2 | cut -c1-600 | paste -sd'|')"
case "$gate" in OK) ;; *) alert "STOP: the selftest gate failed; no rerun; the second window stays held"; exit 3;; esac

# 3.
now=$(date +%s); dl=$(date -d $DEADLINE +%s)
if [ $((now + FIT_S)) -ge $dl ]; then alert "STOP: the reruns would not fit before $DEADLINE (now + 14 h); nothing moved; waiting for the user"; exit 3; fi

# 4.
IDS=$OV/collectfix.ids
python3 $V/b3_collectfix.py select > $IDS.new 2>> $LOG && mv $IDS.new $IDS
N=$(grep -c . $IDS)
[ "$N" -gt 0 ] || { alert "no hit rows found: nothing to rerun"; exit 3; }
python3 $V/b3_collectfix.py move $IDS "run again after the collect_text fix ($F1, $F2): its second-attempt collect-only run ended at start-up on the noslow plugin import error and the files were read as collected (user, 2026-12-14)" >> $LOG 2>&1 \
  || { alert "STOP: moving the rows failed (see $LOG); check results/b3 by hand"; exit 3; }
gc $R/superseded.jsonl "B3 superseded.jsonl: $N sympy rows hit by the collect-only check bug, kept verbatim before their rerun (user, 2026-12-14)"
for f in $DEV/$R/rows.w*.jsonl; do
  gc $R/$(basename $f) "B3 $(basename $f): the sympy rows hit by the collect-only check bug moved to superseded.jsonl before their rerun (user, 2026-12-14)"
done
IDS2=$OV/collectfix.startup.ids
python3 $V/b3_collectfix.py select-startup > $IDS2.new 2>> $LOG && mv $IDS2.new $IDS2
N2=$(grep -c . $IDS2)
if [ "$N2" -gt 0 ]; then
  python3 $V/b3_collectfix.py move $IDS2 "run again after the collect_stage change ($F3): the patched run stopped pytest at start-up with a traceback whose header fell outside the 50 lines kept, so it was read as not a collection failure; this reverses the 2026-12-06 harness status for this row only (user, 2026-12-14)" startup >> $LOG 2>&1 \
    || { alert "STOP: moving the start-up rows failed (see $LOG); check results/b3 by hand"; exit 3; }
  gc $R/superseded.jsonl "B3 superseded.jsonl: $N2 sphinx rows whose patch-caused start-up error collect_stage missed, kept verbatim before their rerun (user, 2026-12-14)"
  for f in $DEV/$R/rows.w*.jsonl; do
    gc $R/$(basename $f) "B3 $(basename $f): the sphinx rows whose start-up error collect_stage missed moved to superseded.jsonl before their rerun (user, 2026-12-14)"
  done
fi
push
alert "$N noslow rows and $N2 start-up rows superseded; reruns start: $(cat $IDS $IDS2 | paste -sd' ' | cut -c1-1100)"

# 5.
ONLY=$(paste -sd, $IDS)
ONLY2=$(paste -sd, $IDS2)
for spec in "b3 0" "b3-w1 1" "b3-w2 2"; do
  set -- $spec
  rm -f $OV/collectfix.rc.w$2 $OV/collectfix.rc1800.w$2   # b3.rundone.w<N> stays: night watch reads it as the normal end
  ( if [ $2 = 0 ] && [ -n "$ONLY2" ]; then
      B3_ONLY=$ONLY2 B3_MEMMAX=4G PROVISO_TEST_TIMEOUT=1800 B3_LAST_RESULT="collectfix rerun" \
        bash $B/bin/b3_unit.sh $1 "B3 lane worker $2 (suite limit 1800 s; reruns after the collect_stage change)" run $2
      echo $? > $OV/collectfix.rc1800.w$2
    fi
    B3_ONLY=$ONLY B3_DEADLINE=$DEADLINE B3_MEMMAX=$CAP PROVISO_TEST_TIMEOUT=3600 B3_LAST_RESULT="collectfix rerun" \
      bash $B/bin/b3_unit.sh $1 "B3 lane worker $2 (suite limit 3600 s; reruns after the collect_text fix)" run $2
    echo $? > $OV/collectfix.rc.w$2 ) &
  sleep 30
done
wait
say "reruns ended: exits $(cat $OV/collectfix.rc1800.w0 $OV/collectfix.rc.w0 $OV/collectfix.rc.w1 $OV/collectfix.rc.w2 2>/dev/null | paste -sd' ')"

# 6.
for f in $DEV/$R/rows.w*.jsonl $DEV/$R/killed.jsonl; do
  gc $R/$(basename $f) "B3 $(basename $f): reruns of the sympy cases hit by the collect-only check bug (user, 2026-12-14)"
done
cd $WT && RESCORE_RESULTS=$V/results B3_OUT=$V/results/b3 PROVISO_WORK=$W $W/../venv/bin/python research/v2/b3.py report >> $LOG 2>&1 \
  && gc $R/report.md "B3 report.md: regenerated after the reruns of the sympy cases hit by the collect-only check bug (user, 2026-12-14)"
push
cat $IDS $IDS2 > $OV/collectfix.all.ids
python3 $V/b3_collectfix.py verify $OV/collectfix.all.ids > $OV/collectfix.verify.txt 2>&1; vrc=$?
cat $OV/collectfix.verify.txt >> $LOG
if [ $vrc != 0 ] || ls $OV/b3.memkill.b3 $OV/b3.memkill.b3-w1 $OV/b3.memkill.b3-w2 >/dev/null 2>&1; then
  alert "reruns ended but not every case has a row or a worker stopped ($(tail -1 $OV/collectfix.verify.txt)); the second window stays held; waiting for the user"
  exit 3
fi
alert "reruns checked: $(tail -1 $OV/collectfix.verify.txt)"

# 7.
MC=$W/sympy/misscause; MLOG=$B/misscause.log; NB=$W/nrbench-venvs; SQ=$W/../venv/bin/python
MCIDS="4a092029634b 8fcd3ac17435 d5d4d8e4ddf2"
mc_finish() {   # after unit mc-sympy: check the 3 records, write MISS_CAUSES.md, commit
  while systemctl --user is-active -q mc-sympy; do sleep 30; done
  local bad=""
  for k in $MCIDS; do
    [ -s $MC/$k.json ] || { bad="$bad $k:missing"; continue; }
    grep -q 'Error importing plugin' $MC/$k.json && bad="$bad $k:plugin-error"
  done
  (cd $V && PROVISO_WORK=$W $SQ miss_causes.py write >> $MLOG 2>&1)
  gc research/v2/results/b1/MISS_CAUSES.md "MISS_CAUSES.md: the 3 B1 sympy records regenerated after the miss_causes.py plugin-path fix (user, 2026-12-14)"
  push
  local got; got=$(for k in $MCIDS; do [ -s $MC/$k.json ] && python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(sys.argv[2], {f: v['failed_to_collect'] for f, v in d['rerun']['files'].items()}, {t: v['rerun'] for t, v in d['rerun']['tests'].items()})" $MC/$k.json $k; done | paste -sd'|')
  if [ -z "$bad" ]; then alert "MISS_CAUSES: the 3 B1 sympy records regenerated, MISS_CAUSES.md committed: $got"
  else alert "MISS_CAUSES: regeneration not complete ($bad); MISS_CAUSES.md written from what exists: $got"; fi
}
if [ "$(sha256sum $V/miss_causes.py | cut -c1-64)" != "$(cat $CF/miss_causes.base.sha256)" ]; then
  alert "MISS_CAUSES: miss_causes.py changed since the fix was prepared: fix not applied, records not touched; waiting for the user"
  MCJOB=""
else
  cp $CF/miss_causes.fix.py $V/miss_causes.py.new && mv $V/miss_causes.py.new $V/miss_causes.py
  gc research/v2/miss_causes.py "miss_causes.py: _pytest puts the plugin folder on its path and raises when pytest ends before collecting (sympy's -p noslow was read as files failing to collect; user, 2026-12-14)" \
    || { alert "STOP: commit of the miss_causes.py fix failed"; exit 3; }
  push
  for d in $HOME/devmap-tag-v2.5 $HOME/devmap-v251-6de5486; do
    m=$d/research/v2/miss_causes.py
    if python3 $CF/mcfix.py $m $m.new && python3 -m py_compile $m.new; then mv $m.new $m; say "miss_causes.py fix copied into $d"
    else rm -f $m.new; alert "MISS_CAUSES: the fix does not apply to $m: that checkout keeps the old _pytest (no B1b sympy row may be run there until fixed)"; fi
  done
  python3 - "$MC" "$MCIDS" <<'PY' >> $LOG 2>&1 || alert "MISS_CAUSES: superseding the 3 records failed"
import json, os, sys, time
d, ids = sys.argv[1], sys.argv[2].split()
stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
why = ("superseded " + stamp + ": its file reruns stopped at start-up on the noslow plugin import error (miss_causes.py "
       "ran pytest without the plugin folder on its path) and were read as files failing to collect; regenerated after "
       "the fix (user, 2026-12-14)")
with open(os.path.join(d, "superseded.jsonl"), "a") as fh:
    for k in ids:
        p = os.path.join(d, k + ".json")
        r = json.load(open(p))
        fh.write(json.dumps({"superseded": why, "file": k + ".json", **r}) + "\n")
    fh.flush(); os.fsync(fh.fileno())
for k in ids:
    os.remove(os.path.join(d, k + ".json"))
print("superseded", ids)
PY
  systemctl --user reset-failed mc-sympy 2>/dev/null
  if systemd-run --user --collect --quiet --unit=mc-sympy --slice=app-side.slice -p Nice=19 -p CPUWeight=1 -p IOWeight=1 \
       -p OOMScoreAdjust=900 -p LimitNOFILE=65536 -p MemoryMax=2G -p MemorySwapMax=0 -p CPUQuota=100% \
       -p StandardOutput=append:$MLOG -p StandardError=append:$MLOG -p WorkingDirectory=$DEV \
       -E PROVISO_WORK=$W -E RESCORE_RESULTS=$V/results -E B1_OUT=$V/results/b1 -E HOME=$HOME \
       -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -E NAMERTS_DEPS=$W/nr-deps-3.13 \
       $NB/sympy/bin/python research/v2/miss_causes.py run b1 sympy; then
    say "MISS_CAUSES: unit mc-sympy started (the 3 B1 sympy records)"
  elif systemctl --user is-active -q mc-sympy; then say "MISS_CAUSES: miss_causes_run.sh's own mc-sympy runs: it regenerates the records"
  else alert "MISS_CAUSES: unit mc-sympy did not start; the loop (miss_causes_run.sh) regenerates the records at its next turn"; fi
  mc_finish & MCJOB=$!
  for k in $(seq 1 90); do kill -0 $MCJOB 2>/dev/null || break; sleep 30; done
  kill -0 $MCJOB 2>/dev/null && say "MISS_CAUSES: still running after 45 min: the second window is released; it goes on at side priority"
fi

SC=$(cat $OV/second_window.held_scope)
if systemctl --user thaw "$SC"; then
  alert "done: $(tail -1 $OV/collectfix.verify.txt); the second window is released (thawed $SC)"
else alert "done: $(tail -1 $OV/collectfix.verify.txt); THAW FAILED for $SC: the second window is still held"; fi
[ -n "$MCJOB" ] && wait $MCJOB
