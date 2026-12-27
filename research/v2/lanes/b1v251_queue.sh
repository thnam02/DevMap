#!/bin/bash
# b1v251_queue.sh (user, 2026-12-01: v2.5.1 for everything): main slice, tmux b1v251; replaces b1v25_queue.sh from its
# step 2 on. B1 sphinx, xarray, dask, sqlalchemy run on v2.5.1 in unit b1 (started 04:59Z by b1v25_queue.sh; left to
# finish). Then:
#  1. per project, its pairs that hit the 1800 s limit rerun once with 3600 s (v2.5.1 worktree);
#  2. B1b sympy: the first 25 of its 85 sampled instances in the stored sample order, on v2.5.1, suite limit 3600 s;
#  3. the ValueRTS-only redo for sympy on v2.5.1, main slice (its rows' timing usable: no side-slice note), recorded with
#     v2.5.1 (sympy has no v2.5 redo map), after any RQ2 ablation on sympy; then sympy's post step (whole-file re-score
#     of its stored rows, reports, commits).
W=$HOME/proviso-work/v2; B=$HOME/proviso-logs/bin; Q=$W/overnight/queue; L=$HOME/proviso-logs/resume.log
WT=$HOME/devmap-v251-6de5486; RES=$HOME/proviso-dev/research/v2/results; TAG=v2.5.1
log() { echo "$(date -u +%FT%TZ) b1v251_queue: $*" >> $L; }
[ "$(git -C $WT describe --tags --exact-match 2>/dev/null)" = proviso-$TAG ] || { log "STOP: $WT is not at proviso-$TAG"; exit 1; }
if [ ! -f $Q/b1v25-full.done ]; then
  log "waiting for B1 sphinx xarray dask sqlalchemy (v2.5.1, unit b1) to finish"
  until [ "$(systemctl --user is-active b1)" != active ] && grep -q 'B1RUN FINISHED sphinx xarray dask sqlalchemy' $HOME/proviso-logs/b1.log; do
    if [ "$(systemctl --user is-active b1)" != active ] && ! grep -q 'B1RUN FINISHED sphinx xarray dask sqlalchemy' $HOME/proviso-logs/b1.log; then
      log "STOP: unit b1 is not running and b1.log has no B1RUN FINISHED for the four; see b1.log"; exit 1
    fi
    sleep 300
  done
  log "B1 sphinx xarray dask sqlalchemy (v2.5.1) finished"; touch $Q/b1v25-full.done
fi
for p in sphinx xarray dask sqlalchemy; do
  [ -f $Q/b1v25-limit-$p.done ] && continue
  log "B1 $p (v2.5.1): rerun once with 3600 s any pair that hit the 1800 s limit"
  bash $B/capped.sh b1-limit $HOME/proviso-logs/b1.log /bin/bash $B/b1_limit_rerun.sh $p v2.5.1
  log "b1_limit_rerun $p v2.5.1 exit $?"; touch $Q/b1v25-limit-$p.done
done
if [ ! -f $Q/b1b-sympy25.done ]; then
  log "start: B1b sympy, first 25 in the stored sample order, on proviso-v2.5.1, suite limit 3600 s"
  echo "$(date -u +%FT%TZ) PHASE 2: B1b sympy (25 of 85, stored sample order) start on v2.5.1 (main slice, 3 workers, suite limit 3600 s)" >> $HOME/proviso-logs/overnight.log
  bash $B/capped.sh b1b-v251 $HOME/proviso-logs/b1b.log /usr/bin/env B1B_VER=2.5.1 PROVISO_TEST_TIMEOUT=3600 B1B_WORKERS=3 /bin/bash $B/b1b_run_v25.sh sympy__sympy
  rc=$?
  # (user, 2026-12-16) a run that writes no rows is never marked done (12-15: start-up crash, 0 rows, marked done)
  nr=$(python3 -c "import json,glob;print(sum(1 for f in glob.glob('$RES/b1b/rows.w*.jsonl') for l in open(f) if l.strip() and json.loads(l).get('repo')=='sympy__sympy' and str(json.loads(l).get('format','')).endswith('/2.5.1')))")
  log "b1b_run_v25 (v2.5.1) exit $rc, B1b sympy v2.5.1 rows: $nr"
  if [ "${nr:-0}" -gt 0 ]; then touch $Q/b1b-sympy25.done
  else echo "$(date -u +%FT%TZ) B1B SYMPY: the v2.5.1 run wrote no rows (exit $rc): not marked done; waiting for the user" | tee -a $HOME/proviso-logs/nightwatch.alerts >> $HOME/proviso-logs/overnight.log; fi
fi
if [ ! -f $Q/vo251-sympy.done ]; then
  while systemctl --user is-active -q ablation && grep -q ' sympy' /proc/$(systemctl --user show -p MainPID --value ablation)/cmdline 2>/dev/null; do
    [ -z "${said:-}" ] && { log "sympy redo waits for the RQ2 ablation on sympy (same environment)"; said=1; }; sleep 300
  done
  log "sympy ValueRTS-only redo on v2.5.1 (main slice)"
  u=vo-sympy-main
  systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --unit=$u -p CPUQuota=1200% -p MemoryMax=24G -p Nice=10 -p LimitNOFILE=65536 \
    -p StandardOutput=append:$HOME/proviso-logs/vo.log -p StandardError=append:$HOME/proviso-logs/vo.log \
    -p WorkingDirectory=$WT -E PROVISO_WORK=$W -E NAMERTS_HOME=$W/NameRTS -E TDAD_SRC=$W/TDAD/tdad/src -E NAMERTS_WORKERS=1 \
    -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 -E PROVISO_WORKERS=12 -E PROVISO_TAG=proviso-$TAG -E NAMERTS_DEPS=$W/nr-deps-3.13 \
    -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $W/nrbench-venvs/sympy/bin/python research/v2/valuerts_only.py b1 sympy --tag $TAG > /dev/null
  log "$u exit $?"
  mkdir -p $W/vo; (cd $WT && PROVISO_WORK=$W B1_OUT=$RES/b1 $W/nrbench-venvs/sympy/bin/python research/v2/valuerts_only.py compare b1 sympy --tag $TAG > $W/vo/compare-sympy-v251.txt 2>&1)
  python3 - <<'EOF' | while read -r line; do grep -qF "$line" $HOME/proviso-logs/overnight.log || echo "$(date -u +%FT%TZ) $line" >> $HOME/proviso-logs/overnight.log; done
import json, os
f = os.path.expanduser("~/proviso-dev/research/v2/results/b1/sympy/valuerts-v2.5.1/rows.jsonl")
for l in (open(f) if os.path.exists(f) else []):
    r = json.loads(l)
    for sc in ("S", "F"):
        m = ((r.get(sc) or {}).get("tools") or {}).get("proviso", {}).get("missed") or []
        if m:
            print(f"V25 MISS: sympy {r['id'][:12]} {sc}: ValueRTS v2.5.1 misses {len(m)} failing test(s): {', '.join(m)[:400]}")
EOF
  flock $W/overnight/side.lock $B/vo_post.sh sympy $TAG wf >> $L 2>&1; log "post sympy $TAG wf exit $?"
  touch $Q/vo251-sympy.done
fi
log "end"
