#!/bin/bash
# regen_lane.sh (user, 2026-12-18): the audit's regeneration (research/v2/regen_run.py) on the side slice, one pair per
# unit (CPU 5, SCHED_IDLE, nice 19, idle IO, MemoryMax 2G, no swap), so fix-round jobs come first.
#   trial    3 targets: one ValueRTS replay as stage 1 runs it, one testmon (B1b, environment copy) and one NameRTS,
#            both with every tool, as stage 2 runs them. Then, if no verdict disagrees and C: lost under 0.5 GB over the
#            trial, stage 1 starts by itself (user, 2026-12-18).
#   stage1   only the ValueRTS v2.5.1 replays whose map is on disk (238 targets): no environment copy, no NameRTS or
#            other tool run (REGEN_RUN_TOOLS empty), no recording.
#   stage2   the testmon and NameRTS targets and the 57 re-recorded maps: started by hand only, after B1b sympy has
#            ended and its logs are compressed, and only if the projection leaves 12 GB free on C: (user).
#   stage2auto (user, 2026-12-18) stage 2 by itself once Track F has begun (overnight/trackf.go) and its disk condition
#            holds: no B1b sympy log left to compress (nrlog_compress.py plan b1b-sympy: 0 candidates) and at least
#            12 GB projected free on C:. Projection: every stage-2 target counted at the most one pair of its kind left
#            in the trial and retrial (testmon 173 MB, NameRTS 106 MB, a re-recorded map 68 MB, stage 1's largest), the
#            sum less the space free inside the virtual disk (its size less ext4's use), taken from C:'s free space.
#            Checked every 30 minutes until it holds.
#   deferred (user, 2026-12-18) the B1 pairs stage 1 left at the 2 GB side cap (regen_deferred.txt, "killed at the 2 GB
#            side cap"), as stage 1 runs them, on the main slice (MemoryMax 6G, one CPU, nice 19, idle IO), one at a
#            time under overnight/main_rerun.lock, after Track F (after_tag.done) and NameRTS's isolation queue
#            (nriso_full.done) and stage 2 (never beside it); a kill at 6 GB is reported (regen_deferred_main.txt), not retried.
# (user, 2026-12-18) Every mode waits before each pair while a Track F block is open or settling (trackf_block.sh
# running): the lane runs between Track F's blocks only, as the other background jobs.
# Before each pair: C: under 6 GB pauses the lane until 8 GB (as B1b); MemAvailable under 3 GB waits; the redo itself
# waits at the side gate (side.hold / side.pause). After each pair: the NameRTS/EkstaP logs it wrote (born during the
# pair, naming a regen tree) are compressed with gzip -9 and checked (gzip -t), each listed in
# results/audit/regen_nrlogs.jsonl with its sha256 and size; nothing else is deleted. The B1b environment copy is removed
# by regen_run.py after its instance; the redo trees of a project are removed when the lane leaves the project.
# Every pair's C: free space, virtual disk size and ext4 use before and after, and the bytes it left, go to
# results/audit/regen_disk.jsonl (C: and the virtual disk also move with other jobs: both are logged as measured).
# Stop rule: regen_run.py exit 3 (a verdict disagrees) stops the lane and alerts; nothing is corrected. A unit killed at
# the 2 GB cap (OOM) is listed in results/audit/regen_deferred.txt (deferred to the main slice after the fix-round and
# isolation queues) and the lane goes on; three failures in a row that are not OOM kills stop the lane.
set -u
DEV=$HOME/proviso-dev/research/v2
W=$HOME/proviso-work/v2
ROOT=$W/regen-root/research/v2
AUD=$DEV/results/audit
L=$HOME/proviso-logs/regen.log
A=$HOME/proviso-logs/nightwatch.alerts
DISK=$AUD/regen_disk.jsonl
SKIP=$AUD/regen_deferred.txt
NRL=$AUD/regen_nrlogs.jsonl
VHDX=$(ls /mnt/c/Users/Admin/AppData/Local/wsl/*/ext4.vhdx | head -1)
PY=$HOME/proviso-work/venv/bin/python
NB=$W/nrbench-venvs
GiB=1073741824
# (2026-12-18) each pair in the environment its benchmark ran in, as lane251b.sh (B1 redo) and b1b_run_v25.sh (B1b):
# B1 sqlglot, pygments, datasette: the B1 venv; other B1 projects: $NB/<project> with NameRTS deps 3.13 (sqlalchemy
# without); B1b: the B1 venv (b1b.configure switches to the instance's SWE environment) with NameRTS deps 3.12.
COMMON=(NAMERTS_HOME=$W/NameRTS TDAD_SRC=$W/TDAD/tdad/src NAMERTS_WORKERS=1 RESCORE_RESULTS=$DEV/results
        B1_OUT=$DEV/results/b1 PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin)
N=0; FAILS=0; LASTPROJ=""; ST=""; NLOG=0; GZB=0
say() { echo "$(date -u +%FT%TZ) regen: $*" | tee -a $L; }
alert() { echo "$(date -u +%FT%TZ) REGEN: $*" | tee -a $A >> $L; }
cfree() { df -B1 --output=avail /mnt/c | tail -1 | tr -d ' '; }
vsize() { stat -c %s "$VHDX"; }
eused() { df -B1 --output=used / | tail -1 | tr -d ' '; }

OV=$W/overnight
MAINMODE=0
UNITP=(--slice=app-side.slice -p MemoryMax=2G -p MemorySwapMax=0 -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle
       -p IOSchedulingClass=idle)
trackf_open() { pgrep -f 'lanes/trackf_block.sh' > /dev/null || [ -n "$(systemctl --user list-units --state=active --no-legend 'trackf-*' 2>/dev/null)" ]; }
wait_ok() {
  if trackf_open; then
    say "a Track F block is open: waiting"
    while trackf_open; do sleep 60; done
    say "Track F block closed: going on"
  fi
  if [ $MAINMODE = 1 ]; then
    while [ -e $OV/main.window ] || [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -lt 8000 ]; do sleep 120; done
  fi
  if [ "$(cfree)" -lt $((6 * GiB)) ]; then
    say "C: free $(( $(cfree) / 1048576 )) MB, under 6 GB: paused"
    while [ "$(cfree)" -lt $((8 * GiB)) ]; do sleep 60; done
    say "C: free back at 8 GB: resumed"
  fi
  while [ "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" -lt 3145728 ]; do sleep 60; done
}

compress_logs() {   # $1 = marker file (pair start); sets NLOG and GZB (bytes of the .gz files)
  local f
  NLOG=0; GZB=0
  for f in $(find $W/*/nr-logs -type f -name '*.log' -newer "$1" 2>/dev/null); do
    grep -qa -- "-regen-" "$f" || continue
    if ls -l /proc/[0-9]*/fd 2>/dev/null | grep -qF -- "$f"; then say "log still open, left: $f"; continue; fi
    local sz=$(stat -c %s "$f") sha=$(sha256sum "$f" | cut -d' ' -f1)
    gzip -9 "$f" && gzip -t "$f.gz" || { alert "gzip failed on $f"; continue; }
    printf '{"log": "%s", "size": %s, "sha256": "%s", "gz_size": %s, "at": "%s"}\n' "$f.gz" "$sz" "$sha" \
      "$(stat -c %s "$f.gz")" "$(date -u +%FT%TZ)" >> $NRL
    NLOG=$((NLOG + 1)); GZB=$((GZB + $(stat -c %s "$f.gz")))
  done
}

own_bytes() {   # bytes in files the pair wrote or changed (outputs, saved selections, maps, logs, trees left)
  find $W/*/b1/*/valuerts-*regen-* $W/*/b1b/*/valuerts-*regen-* $DEV/results/b1/*/valuerts-*regen-* \
       $DEV/results/b1b/valuerts-*regen-* $W/*/trees/vo*-regen-* $W/regen-envs \
       -type f -newer "$1" -printf '%s\n' 2>/dev/null | awk '{s+=$1} END{print s+0}'
}

clean_trees() {   # $1 = project work folder name
  [ -n "$1" ] || return
  local d
  for d in $W/$1/trees/vo*-regen-*; do [ -d "$d" ] && rm -rf "$d"; done
  say "redo trees of $1 removed"
}

# one SRC ENV [VAR=VALUE ...]: run the next pending pair; sets ST to its status (called directly, never in a subshell)
one() {
  local src=$1 env=$2; shift 2
  wait_ok
  N=$((N + 1))
  local mark=$(mktemp /tmp/regen-mark.XXXXXX) out=$HOME/proviso-logs/regen.pair.out unit=regen-$(date +%s)-$N
  local c0=$(cfree) v0=$(vsize) e0=$(eused) t0=$(date +%s) envargs=() py=$PY wd=$ROOT nx kind np extra=()
  [ $src = v2.3.2 ] && wd=$DEV
  nx=$(cd $wd && env "$@" REGEN_SKIP=$SKIP $PY regen_run.py next $src $env 2>>$L)
  if [ -z "$nx" ]; then ST=empty; rm -f $mark; return; fi
  kind=${nx%% *}; np=$(echo "$nx" | awk '{print $2}')
  if [ "$kind" = b1b ]; then extra=(NAMERTS_DEPS=$W/nr-deps-3.12)
  else case $np in
      sqlglot|pygments|datasette) ;;
      sqlalchemy) py=$NB/sqlalchemy/bin/python ;;
      *) py=$NB/$np/bin/python; extra=(NAMERTS_DEPS=$W/nr-deps-3.13) ;;
    esac
  fi
  [ "$env" = b1-nohttpx ] && py=$W/regen-envs/venv-nohttpx/bin/python
  for kv in "${COMMON[@]}" PROVISO_TAG=proviso-$src "${extra[@]}" "$@"; do envargs+=(-E "$kv"); done
  : > $out
  local r0=$(cat $AUD/regen_rows.jsonl $AUD/regen_rescore.jsonl 2>/dev/null | wc -l)   # rows before the pair
  local LOCKC=(); [ $MAINMODE = 1 ] && LOCKC=(flock $OV/main_rerun.lock)
  "${LOCKC[@]}" systemd-run --user --wait --collect --quiet --unit=$unit "${UNITP[@]}" -p WorkingDirectory=$wd \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PROVISO_WORKERS=1 \
    -E REGEN_SKIP=$SKIP "${envargs[@]}" -p StandardOutput=file:$out -p StandardError=file:$out \
    $py regen_run.py run $src $env 1
  local rc=$? line proj rid status pw
  cat $out >> $L
  line=$(grep -m1 ' regen b1' $out)
  proj=$(echo "$line" | awk '{print $4}'); rid=$(echo "$line" | awk '{print $5}')
  if grep -q 'pending 0 pairs' $out; then status=empty
  elif [ $rc = 3 ] || grep -q 'REGEN STOP' $out; then status=stop
  elif [ $rc = 0 ] && [ "$(cat $AUD/regen_rows.jsonl $AUD/regen_rescore.jsonl 2>/dev/null | wc -l)" -le "$r0" ]; then
    status=failed; say "pair $proj $rid exited 0 but wrote no row (user, 2026-12-18: rows planned against written)"
  elif [ $rc = 0 ]; then status=ok
  elif journalctl --user -u $unit --since "@$t0" 2>/dev/null | grep -qi 'oom'; then status=oom
  else status=failed; fi
  compress_logs $mark
  local own=$(( $(own_bytes $mark) + GZB ))
  pw=$proj; [ "${line#* regen b1b}" != "$line" ] && pw=b1b-$proj
  printf '{"at": "%s", "stage": "%s", "src": "%s", "env": "%s", "unit": "%s", "pair": "%s %s", "status": "%s", "rc": %s, "secs": %s, "c_free_before": %s, "c_free_after": %s, "vhdx_before": %s, "vhdx_after": %s, "ext4_used_before": %s, "ext4_used_after": %s, "own_bytes": %s, "logs_compressed": %s}\n' \
    "$(date -u +%FT%TZ)" "$STAGE" "$src" "$env" "$unit" "$proj" "$rid" "$status" "$rc" $(( $(date +%s) - t0 )) \
    "$c0" "$(cfree)" "$v0" "$(vsize)" "$e0" "$(eused)" "$own" "$NLOG" >> $DISK
  rm -f $mark
  if [ "$status" = oom ] && [ $MAINMODE = 1 ]; then
    echo "$rid $proj killed at 6 GB on the main slice $(date -u +%FT%TZ): not retried" | tee -a $AUD/regen_deferred_main.txt >> $SKIP
    alert "pair $proj $rid killed at 6 GB on the main slice (over 6 GB: for the user)"
  elif [ "$status" = oom ]; then echo "$rid $proj killed at the 2 GB side cap $(date -u +%FT%TZ): deferred to the main slice" >> $SKIP; alert "pair $proj $rid killed at the 2 GB cap: deferred"; fi
  if [ "$status" = failed ]; then FAILS=$((FAILS + 1)); echo "$rid $proj failed rc $rc $(date -u +%FT%TZ): left for review" >> $SKIP; alert "pair $proj $rid failed (rc $rc), see regen.log"; else FAILS=0; fi
  if [ -n "$proj" ] && [ -n "$LASTPROJ" ] && [ "$pw" != "$LASTPROJ" ]; then clean_trees "$LASTPROJ"; fi
  [ -n "$proj" ] && LASTPROJ=$pw
  [ $FAILS -ge 3 ] && status=stop3
  ST=$status
}

run_all() {   # SRC ENV VARS...: every pending pair of this selection
  while true; do
    one "$@"
    case $ST in
      empty) return 0 ;;
      stop) alert "REGEN STOP: a regenerated entry disagrees with its stored verdict ($STAGE); nothing goes on until the user decides"; exit 3 ;;
      stop3) alert "three failures in a row ($STAGE): lane stopped"; exit 4 ;;
    esac
  done
}

S1=(REGEN_TARGET_TOOLS=proviso REGEN_MAPS=on-disk REGEN_RUN_TOOLS= REGEN_TAG_SUFFIX=-s1)
STAGE=${1:-}
case $STAGE in
  trial)
    T1=$(python3 -c "import json;t=[x for x in json.load(open('$AUD/regen_plan.json'))['targets'] if x['status']=='to run' and x['tool']=='proviso' and x['src']=='v2.5.1' and x['env']=='as-is' and x['map_from']=='v2.5.1' and x['project']=='pydata__xarray'];print(t[0]['full_id'])")
    T2=$(python3 -c "import json;t=[x for x in json.load(open('$AUD/regen_plan.json'))['targets'] if x['status']=='to run' and x['tool']=='testmon' and x['src']=='v2.5.1' and x['env']=='swe-copy-installed'];print(t[0]['full_id'])")
    T3=$(python3 -c "import json;t=[x for x in json.load(open('$AUD/regen_plan.json'))['targets'] if x['status']=='to run' and x['tool']=='namerts' and x['src']=='v2.5.1' and x['kind']=='b1b'];print(t[0]['full_id'])")
    say "trial: ValueRTS $T1, testmon $T2, NameRTS $T3"
    C0=$(cfree); V0=$(vsize)
    one v2.5.1 as-is "${S1[@]}" REGEN_IDS=$T1; s1=$ST
    [ "$s1" = stop ] && { alert "REGEN STOP in the trial (ValueRTS)"; exit 3; }
    one v2.5.1 swe-copy-installed REGEN_TARGET_TOOLS=testmon REGEN_TAG_SUFFIX=-s2 REGEN_IDS=$T2; s2=$ST
    [ "$s2" = stop ] && { alert "REGEN STOP in the trial (testmon)"; exit 3; }
    one v2.5.1 as-is REGEN_TARGET_TOOLS=namerts REGEN_TAG_SUFFIX=-s2 REGEN_IDS=$T3; s3=$ST
    [ "$s3" = stop ] && { alert "REGEN STOP in the trial (NameRTS)"; exit 3; }
    clean_trees "$LASTPROJ"
    C1=$(cfree); V1=$(vsize)
    lost=$((C0 - C1))
    printf '{"at": "%s", "targets": {"proviso": "%s", "testmon": "%s", "namerts": "%s"}, "status": ["%s", "%s", "%s"], "c_free_before": %s, "c_free_after": %s, "c_lost": %s, "vhdx_before": %s, "vhdx_after": %s}\n' \
      "$(date -u +%FT%TZ)" "$T1" "$T2" "$T3" "$s1" "$s2" "$s3" "$C0" "$C1" "$lost" "$V0" "$V1" > $AUD/regen_trial.json
    alert "trial done: $s1 $s2 $s3; C: lost $((lost / 1048576)) MB, virtual disk grew $(( (V1 - V0) / 1048576 )) MB (results/audit/regen_trial.json)"
    if [ $lost -lt $((GiB / 2)) ]; then
      say "trial: no disagreement and C: lost under 0.5 GB: stage 1 starts"
      exec bash $0 stage1
    fi
    alert "trial: C: lost $((lost / 1048576)) MB (0.5 GB or more): stage 1 waits for the user"
    ;;
  retrial)
    # (2026-12-18) the trial's testmon and NameRTS targets failed on the lane's environment (uv, NameRTS deps): run
    # again, beside their first rows; the C: rule of the trial applies to this run
    C0=$(cfree); V0=$(vsize); B=$(date -u +%FT%TZ)
    T2=$(python3 -c "import json;print(json.load(open('$AUD/regen_trial.json'))['targets']['testmon'])")
    T3=$(python3 -c "import json;print(json.load(open('$AUD/regen_trial.json'))['targets']['namerts'])")
    one v2.5.1 swe-copy-installed REGEN_TARGET_TOOLS=testmon REGEN_TAG_SUFFIX=-s2r REGEN_IDS=$T2 REGEN_RETRY=$T2 REGEN_RETRY_BEFORE=$B; s2=$ST
    [ "$s2" = stop ] && { alert "REGEN STOP in the retrial (testmon)"; exit 3; }
    one v2.5.1 as-is REGEN_TARGET_TOOLS=namerts REGEN_TAG_SUFFIX=-s2r REGEN_IDS=$T3 REGEN_RETRY=$T3 REGEN_RETRY_BEFORE=$B; s3=$ST
    [ "$s3" = stop ] && { alert "REGEN STOP in the retrial (NameRTS)"; exit 3; }
    clean_trees "$LASTPROJ"
    C1=$(cfree); V1=$(vsize); lost=$((C0 - C1))
    printf '{"at": "%s", "retrial": true, "targets": {"testmon": "%s", "namerts": "%s"}, "status": ["%s", "%s"], "c_free_before": %s, "c_free_after": %s, "c_lost": %s, "vhdx_before": %s, "vhdx_after": %s}\n' \
      "$(date -u +%FT%TZ)" "$T2" "$T3" "$s2" "$s3" "$C0" "$C1" "$lost" "$V0" "$V1" > $AUD/regen_retrial.json
    alert "retrial done: $s2 $s3; C: lost $((lost / 1048576)) MB, virtual disk grew $(( (V1 - V0) / 1048576 )) MB (results/audit/regen_retrial.json)"
    if [ $lost -lt $((GiB / 2)) ]; then exec bash $0 stage1; fi
    alert "retrial: C: lost $((lost / 1048576)) MB (0.5 GB or more): stage 1 waits for the user"
    ;;
  stage1)
    say "stage 1 start"
    # (2026-12-18) B1 pvlib b4916e11 and loguru dcf42d96 first ran in the B1 venv, not their project environments: again
    run_all v2.5.1 as-is "${S1[@]:0:3}" REGEN_TAG_SUFFIX=-s1r REGEN_IDS=b4916e11dd9a,dcf42d962567 \
      REGEN_RETRY=b4916e11dd9a,dcf42d962567 REGEN_RETRY_BEFORE=2026-12-17T19:05:00Z
    run_all v2.5.1 as-is "${S1[@]}"
    clean_trees "$LASTPROJ"
    alert "stage 1 done (results/audit/regen_disk.jsonl, regen_rows.jsonl)"
    ;;
  stage2)
    say "stage 2 start"
    run_all v2.5.1 as-is REGEN_TARGET_TOOLS=testmon,namerts REGEN_TAG_SUFFIX=-s2
    run_all v2.5.1 swe-copy-installed REGEN_TARGET_TOOLS=testmon REGEN_TAG_SUFFIX=-s2
    run_all v2.3.2 as-is REGEN_TARGET_TOOLS=testmon,namerts REGEN_TAG_SUFFIX=-s2
    run_all v2.3.2 swe-copy-installed REGEN_TARGET_TOOLS=testmon REGEN_TAG_SUFFIX=-s2
    run_all v2.3.2 b1-nohttpx REGEN_TARGET_TOOLS=testmon REGEN_TAG_SUFFIX=-s2
    rm -rf $W/regen-envs/venv-nohttpx && say "venv copy without httpx removed"
    run_all v2.5.1 as-is REGEN_TARGET_TOOLS=proviso REGEN_TAG_SUFFIX=-s2
    clean_trees "$LASTPROJ"
    alert "stage 2 done"
    ;;
  rescore)
    # (user, 2026-12-18) the stored redo's tree paths renamed too (regen_run.py): pylint-4175 re-scored first from its
    # regenerated selection; if it agrees, every other agreeing ValueRTS target the same way; if none changes, stage 1
    # resumes. Any other outcome stops here for the user.
    say "re-score start: pylint-dev__pylint-4175 first"
    RS=(REGEN_RESCORE=1 REGEN_RUN_TOOLS= REGEN_TAG_SUFFIX=-s1rs)
    one v2.5.1 as-is "${RS[@]}" REGEN_IDS=pylint-dev__pylint-4175
    r4175=$(python3 -c "import json;r=[json.loads(l) for l in open('$AUD/regen_rescore.jsonl') if 'pylint-4175' in l];print(r[-1]['result'] if r else 'none')")
    if [ "$r4175" != agrees ]; then
      alert "re-score: pylint-4175 still $r4175 after the path rename: stopped for the user"; exit 3
    fi
    alert "re-score: pylint-4175 agrees after the path rename (the path-id artifact); the other agreeing targets next"
    while true; do
      one v2.5.1 as-is "${RS[@]}"
      case $ST in empty) break ;; stop3) alert "re-score: three failures in a row: stopped"; exit 4 ;; esac
    done
    clean_trees "$LASTPROJ"
    ch=$(python3 -c "import json;print(sum(1 for l in open('$AUD/regen_rescore.jsonl') if json.loads(l).get('result')!='agrees'))")
    n=$(grep -c . $AUD/regen_rescore.jsonl)
    if [ "$ch" != 0 ]; then
      alert "re-score: $ch of $n targets changed (results/audit/regen_rescore.jsonl): stage 1 not resumed, stopped for the user"; exit 3
    fi
    alert "re-score: $n of $n agree after the path rename (none changed): stage 1 resumes"
    exec bash $0 stage1
    ;;
  stage2auto)
    say "stage 2 (auto): waiting for Track F to begin and for the disk condition"
    until [ -e $OV/trackf.go ]; do sleep 300; done
    while [ -e $OV/regen_deferred.running ]; do sleep 300; done   # never beside the deferred pairs (shared pair output, tree cleaning)
    while true; do
      cand=$(cd $DEV && timeout 600 $PY nrlog_compress.py plan b1b-sympy 2>/dev/null | python3 -c "import json,sys;print(json.load(sys.stdin)['candidates'])" 2>/dev/null)
      proj=$(python3 - "$AUD/regen_plan.json" "$VHDX" <<'PYEOF'
import json, os, subprocess, sys
MB = 1048576
per = {"testmon": 173 * MB, "namerts": 106 * MB, "proviso": 68 * MB}   # the most one pair of each kind left (trial, retrial, stage 1)
t = json.load(open(sys.argv[1]))["targets"]
n = {"testmon": 0, "namerts": 0, "proviso": 0}
for x in t:
    if x.get("status") != "to run":
        continue
    if x["tool"] in ("testmon", "namerts"):
        n[x["tool"]] += 1
    elif x["tool"] == "proviso" and x.get("map_from") not in ("v2.5.1", "stored"):
        n["proviso"] += 1   # the 57 whose map is not on disk: recorded anew
need = sum(per[k] * n[k] for k in n)
st = os.statvfs("/")
used = (st.f_blocks - st.f_bfree) * st.f_frsize
slack = max(0, os.stat(sys.argv[2]).st_size - used)
cfree = int(subprocess.run(["df", "-B1", "--output=avail", "/mnt/c"], capture_output=True, text=True).stdout.split()[-1])
print(cfree - max(0, need - slack), json.dumps(n), need, slack, cfree)
PYEOF
)
      pf=${proj%% *}
      say "stage 2 condition: B1b sympy logs left to compress ${cand:-?}; projection (bytes free on C:, counts, need, slack in the virtual disk, C: free) $proj"
      if [ "${cand:-1}" = 0 ] && [ "${pf:-0}" -ge $((12 * GiB)) ]; then break; fi
      sleep 1800
    done
    alert "stage 2 starts (auto): B1b sympy logs compressed, $((pf / GiB)) GB projected free on C:"
    exec bash $0 stage2
    ;;
  deferred)
    say "deferred pairs: waiting for Track F (after_tag.done), NameRTS isolation (nriso_full.done), no main.window, stage 2 not running"
    until [ -e $OV/after_tag.done ] && [ -e $OV/nriso_full.done ] && [ ! -e $OV/main.window ]; do sleep 300; done
    while pgrep -f 'regen_lane.sh stage2' > /dev/null; do sleep 300; done   # after stage 2 (shared pair output, tree cleaning)
    echo "$$ $(date -u +%FT%TZ)" > $OV/regen_deferred.running; trap 'rm -f $OV/regen_deferred.running' EXIT
    IDS=$(grep 'killed at the 2 GB side cap' $SKIP | awk '{print $1}' | sort -u | paste -sd,)
    [ -n "$IDS" ] || { say "deferred: none"; exit 0; }
    MAINMODE=1; SKIP=$AUD/regen_deferred_main.skip; touch $SKIP
    UNITP=(--slice=app.slice -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% -p Nice=19 -p CPUWeight=1
           -p IOSchedulingClass=idle -p OOMScoreAdjust=1000)
    say "deferred: $(echo $IDS | tr ',' '\n' | grep -c .) pairs on the main slice (6 GB)"
    STAGE=deferred
    run_all v2.5.1 as-is REGEN_TARGET_TOOLS=proviso REGEN_MAPS=on-disk REGEN_RUN_TOOLS= REGEN_TAG_SUFFIX=-s1d REGEN_IDS=$IDS
    clean_trees "$LASTPROJ"
    alert "deferred pairs done (main slice; results/audit/regen_rows.jsonl)"
    ;;
  *) echo "usage: regen_lane.sh trial|retrial|stage1|stage2|stage2auto|deferred|rescore"; exit 2 ;;
esac
