#!/bin/bash
# b1b_run_v25.sh REPO[,REPO]: B1b instances on the tagged v2.5 (user, 2026-11-30: sympy's fixed-order subset of 25, suite
# limit 3600 s via PROVISO_TEST_TIMEOUT; b1b.py runs only the instances whose repository's limit is the run's), from the
# worktree at proviso-v2.5, P's plain-run universe (b1b.MAP_UNIVERSE empty). Then the B1b report and the phase 2 report,
# any failing test v2.5 misses written to overnight.log at once, each file committed on its own from the eval-pc
# checkout, push. Run under capped.sh (main slice).
set -u
# B1B_VER=2.5.1 (2026-12-01, user: v2.5.1 for everything): the v2.5.1 worktree and tag.
VER=${B1B_VER:-2.5}
# B1B_WT (user, 2026-12-16): B1b sympy v2.5.1 runs from its own worktree at the tag with eval-pc's harness (slot_1216.sh)
case $VER in 2.5) WT=$HOME/devmap-tag-v2.5 ;; 2.5.1) WT=${B1B_WT:-$HOME/devmap-v251-6de5486} ;; *) echo "== STOP: unknown B1B_VER $VER"; exit 1 ;; esac
DEV=$HOME/proviso-dev
export PATH=$HOME/.local/bin:$PATH PROVISO_WORK=$HOME/proviso-work/v2 NAMERTS_WORKERS=1 PROVISO_TAG=proviso-v$VER
export PROVISO_WORKERS=${PROVISO_WORKERS:-4}
export NAMERTS_HOME=$PROVISO_WORK/NameRTS NAMERTS_DEPS=$PROVISO_WORK/nr-deps-3.12 TDAD_SRC=$PROVISO_WORK/TDAD/tdad/src
repos=$1
W=${B1B_WORKERS:-3}
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
cd $WT
[ "$(git describe --tags --exact-match 2>/dev/null)" = proviso-v$VER ] || { echo "== STOP: $WT is not at proviso-v$VER"; exit 1; }
[ -n "$(git status --porcelain -- src)" ] && { echo "== STOP: $WT src/ has local changes"; exit 1; }
echo "== B1b v$VER $repos start $(date -u +%FT%TZ) workers=$W PROVISO_WORKERS=$PROVISO_WORKERS limit=${PROVISO_TEST_TIMEOUT:-1800} (worktree $WT)"
"$HOME/proviso-work/venv/bin/python" research/v2/b1b.py 437 --workers "$W" --repos "$repos"
echo "== B1b v$VER exit $? $(date -u +%FT%TZ)"
cd $DEV
PROVISO_WORK=$PROVISO_WORK "$HOME/proviso-work/venv/bin/python" research/v2/b1b.py report > /dev/null 2>&1 || echo "== report failed"
RESCORE_RESULTS=$DEV/research/v2/results python3 research/v2/vo_report.py > /dev/null 2>&1 || echo "== vo_report failed"
python3 - "$repos" "$VER" <<'EOF' | while read -r line; do echo "$(date -u +%FT%TZ) $line" >> $HOME/proviso-logs/overnight.log; echo "== $line"; done
import json, glob, sys
repos = set(sys.argv[1].split(",")); ver = sys.argv[2]
for f in glob.glob("research/v2/results/b1b/rows.w*.jsonl"):
    for l in open(f):
        r = json.loads(l)
        if r.get("repo") not in repos or not str(r.get("format", "")).endswith("/" + ver) or r.get("status") != "ok":
            continue
        m = ((r.get("R") or {}).get("tools") or {}).get("proviso", {}).get("missed") or []
        if m:
            inc = (r.get("inclusion") or {}).get("included")
            print(f"V25 MISS: b1b {r['id']} R: ValueRTS v{ver} misses {len(m)} failing test(s)"
                  f"{'' if inc else ' (instance excluded by the inclusion rule)'}: {', '.join(m)[:400]}")
EOF
ok=$(python3 -c "import json,glob;rs=[json.loads(l) for f in glob.glob('research/v2/results/b1b/rows.w*.jsonl') for l in open(f) if l.strip()];rs=[r for r in rs if r.get('repo') in set('$repos'.split(',')) and str(r.get('format','')).endswith('/$VER')];print(len(rs),'v$VER rows:',sum(r.get('status')=='ok' for r in rs),'ok,',sum(r.get('status')=='skip' for r in rs),'skip,',sum(r.get('status')=='error' for r in rs),'error')")
for f in research/v2/results/b1b/rows.w*.jsonl research/v2/results/b1b/report.md research/v2/results/b1/VALUERTS_V25.md; do
  [ -e "$f" ] || continue
  git add -- "$f"; git diff --cached --quiet -- "$f" && continue
  case $f in
    */report.md) m="B1b report.md: $repos added (Proviso v$VER)" ;;
    */VALUERTS_V25.md) m="VALUERTS_V25.md: phase 2 report, B1b $repos (run in full on v$VER) added" ;;
    *) m="B1b $(basename $f): $repos on the PC (WSL2, 80% cap, proviso-v$VER, suite limit ${PROVISO_TEST_TIMEOUT:-1800} s): $ok" ;;
  esac
  for k in 1 2 3 4 5; do $G commit -q -m "$m" -- "$f" && break; sleep 15; done
done
GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; echo "== committed B1b $repos ($ok); push status: $(git status -sb | head -1)"
echo "== B1B V25 FINISHED $repos $(date -u +%FT%TZ)"
