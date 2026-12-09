#!/bin/bash
# heartbeat.sh (user, 2026-12-05): every 30 minutes, research/v2/results/HEARTBEAT.txt = one line (time, runs alive,
# ok rows per B1 project; the held-out lane and its ok rows per project), committed on its own and pushed, so a stop is visible from outside the PC.
# (user, 2026-12-07) and "waiting:": a lane step (a service under app.slice) with no CPU for 30 minutes and no guard
# pausing it, reported as waiting on what holds it (research/v2/stallcheck.py, which also writes LANE WAITING lines to
# overnight.log when a wait starts, changes or ends).
DEV=$HOME/proviso-dev; F=research/v2/results/HEARTBEAT.txt
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"

# (user, 2026-12-06) pull_rebase: what `git pull --rebase` does, without touching the working tree's uncommitted files
# (running lanes append to rows files there; git's own rebase refuses a dirty tree, and --autostash would move those
# files while a lane may write them). This clone's unpushed commits are replayed onto origin/eval-pc in a throwaway
# worktree (cherry-pick, the original authors kept), the branch moves there only if no other commit landed meanwhile
# (update-ref with the old value), the index follows, and only the files the remote changed are refreshed in the
# working tree, and only if none of them has uncommitted changes (else nothing moves; the next push tries again).
pull_rebase() {
  local old n up dirty T
  cd $DEV || return 1
  GIT_TERMINAL_PROMPT=0 git fetch -q origin eval-pc 2>/dev/null || { echo "heartbeat: fetch failed"; return 1; }
  old=$(git rev-parse HEAD)
  git merge-base --is-ancestor origin/eval-pc $old && return 0          # nothing new on the remote
  up=$(git diff --name-only $old...origin/eval-pc)
  dirty=$(git status --porcelain --untracked-files=no | cut -c4-)
  if [ -n "$(comm -12 <(echo "$up" | sort -u) <(echo "$dirty" | sort -u) | grep .)" ]; then
    echo "heartbeat: rebase skipped: the remote changed files with uncommitted changes here"; return 1
  fi
  T=$(mktemp -d /tmp/hb-rebase.XXXX)
  git worktree add -q --detach $T origin/eval-pc || { rm -rf $T; return 1; }
  if [ -z "$(git rev-list origin/eval-pc..$old)" ] || $G -C $T cherry-pick --allow-empty --keep-redundant-commits origin/eval-pc..$old >/dev/null 2>&1; then
    n=$(git -C $T rev-parse HEAD)
    if git update-ref -m "heartbeat: pull --rebase onto origin/eval-pc" refs/heads/eval-pc $n $old; then
      git read-tree $n
      [ -n "$up" ] && echo "$up" | xargs -r git checkout $n -- 2>/dev/null
      echo "heartbeat: rebased $(git rev-list --count origin/eval-pc..$n) local commit(s) onto origin/eval-pc"
    else echo "heartbeat: rebase dropped: another commit landed meanwhile"; fi
  else
    git -C $T cherry-pick --abort 2>/dev/null; echo "heartbeat: rebase failed (conflict); local commits kept"
  fi
  git worktree remove --force $T 2>/dev/null; rm -rf $T
}
while true; do
  alive=$(for u in b1 b1x b1b; do systemctl --user is-active -q $u && echo -n "$u "; done)
  side=$(systemctl --user list-units --type=service --state=active --no-legend 'side-*' 'mc-*' 2>/dev/null | awk '{print $1}' | sed 's/\.service//' | tr '\n' ' ')
  rows=$(python3 - <<'EOF'
import json, glob, os
R = os.path.expanduser("~/proviso-dev/research/v2/results/b1")
out = []
for d in sorted(os.listdir(R)):
    fs = glob.glob(os.path.join(R, d, "rows.w*.jsonl"))
    if not fs:
        continue
    n = sum(1 for f in fs for l in open(f) if l.strip() and json.loads(l).get("status") == "ok")
    out.append(f"{d} {n}")
print(", ".join(out))
EOF
)
  # (user, 2026-12-06) the held-out lane (unit b1h) and its ok rows per project, the six frozen ones in their order
  if systemctl --user is-active -q b1h; then
    hp=$(systemctl --user show b1h -p Description --value | grep -oE 'heldout_b1\.py [a-z0-9_]+' | cut -d' ' -f2)
    hlane="active (b1h, ${hp:-?})"
  elif systemctl --user is-active -q b1h-chk; then   # (2026-12-06) the lane's checks before a project's timed run
    hlane="checks (b1h-chk, $(cat $HOME/proviso-work/v2/overnight/heldout.current 2>/dev/null || echo ?))"
  elif tmux has-session -t heldout 2>/dev/null; then hlane="lane script running, no unit between steps"
  else hlane="not running"; fi
  hrows=$(python3 - <<'EOF'
import json, glob, os
R = os.path.expanduser("~/proviso-dev/research/v2/results/heldout/b1")
out = []
for d in ("networkx", "boto3", "packaging", "urllib3", "s3transfer", "fsspec"):
    fs = glob.glob(os.path.join(R, d, "rows.w*.jsonl"))
    n = sum(1 for f in fs for l in open(f) if l.strip() and json.loads(l).get("status") == "ok")
    out.append(f"{d} {n}")
print(", ".join(out))
EOF
)
  # (user, 2026-12-06) the B3 lane (unit b3, b3_run.sh) and its rows: of the 449 cases, rows written, ok and reproduced
  if systemctl --user is-active -q b3; then b3lane="active (b3)"
  elif [ -f $HOME/proviso-work/v2/overnight/b3.done ]; then b3lane="done"
  elif [ -f $HOME/proviso-work/v2/overnight/b3.stopped ]; then b3lane="stopped (overnight/b3.stopped)"
  else b3lane="not running"; fi
  b3rows=$(python3 - <<'EOF'
import json, os, glob
# (2026-12-09) every worker's rows (rows.w0 and rows.w1), and the sympy phase apart; the count was rows.w0 only
rs = [json.loads(l) for p in sorted(glob.glob(os.path.expanduser("~/proviso-dev/research/v2/results/b3/rows.w*.jsonl")))
      for l in open(p) if l.strip()]
sy = [r for r in rs if r.get("instance", "").startswith("sympy__")]
print(f"{len(rs)} of 449 (ok {sum(r.get('status') == 'ok' for r in rs)}, reproduced {sum(bool(r.get('reproduced')) for r in rs)}); "
      f"sympy {len(sy)} of 140 (reproduced {sum(bool(r.get('reproduced')) for r in sy)}, "
      f"suite timed out after the patch {sum(r.get('not_reproduced_why') == 'the suite timed out after the patch' for r in sy)})")
EOF
)
  waiting=$(cd $DEV/research/v2 && timeout 120 python3 stallcheck.py 2>/dev/null) || waiting="waiting: check failed"
  line="$(date -u +%FT%TZ) alive: ${alive:-none}; side: ${side:-none}; B1 ok rows: $rows; held-out lane: $hlane; held-out ok rows: $hrows; B3 lane: $b3lane; B3 rows: $b3rows; $waiting"
  cd $DEV && echo "$line" > $F
  git add -- $F
  for k in 1 2 3 4 5; do
    git diff --cached --quiet -- $F && break
    $G commit -q -m "HEARTBEAT.txt: $(date -u +%FT%H:%MZ)" -- $F && break
    sleep 15
  done
  for k in 1 2 3; do   # another loop (progress) may push at the same moment: retry
    GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>/tmp/hb-push.err && break
    grep -vE 'moved|new location|DevMap' /tmp/hb-push.err | head -2
    # (user, 2026-12-06) a rejected push (the remote has commits this clone lacks): pull with rebase, then retry
    grep -qE 'rejected|non-fast-forward|fetch first' /tmp/hb-push.err && pull_rebase
    sleep 30
  done
  echo "$line"
  sleep 1800
done
