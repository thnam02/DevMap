"""abl262_part.py (user, 2026-12-25): B1b of the RQ2 ablation (abl262.py) split by repository. A part lane runs whole
repositories claimed from the end of the B1b order (claims: <PROVISO_WORK>/abl262parts/claimed, one repository per
line); it writes its records to its own part file (<PROVISO_WORK>/abl262parts/b1b-<repo>.jsonl) and works in its own
tree (trees/abl262p, so the single lane's tree clean-up never touches it). The single lane (abl262.py b1b) skips the
claimed repositories and, after its own items, waits for every claimed part to end and merges the part files into
results/b1b/ablation-v2.6.2.jsonl in the serial order (repository, then id), refusing an instance found in two sources.

  abl262_part.py run REPO       a part lane: REPO's items without a record in the part file or the single lane's file
  abl262_part.py check REPO     REPO run again in full, records to abl262parts/check-REPO.jsonl, side files to
                                abl262side-partcheck (the test of the part runner on a repository already finished)
  abl262_part.py compare REPO   the check records against the single lane's records of REPO, clock fields ignored;
                                prints EQUAL (exit 0) or the differences (exit 1)
  abl262_part.py merge [--dry]  the merge (also run by abl262.py b1b at its end); --dry prints the counts only
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WORK = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
PARTS = os.path.join(WORK, "abl262parts")
CLAIMS = os.path.join(PARTS, "claimed")
MAIN = os.path.join(HERE, "results", "b1b", "ablation-v2.6.2.jsonl")
TREE = "abl262p"


def claimed():
    if not os.path.exists(CLAIMS):
        return []
    return [x.strip() for x in open(CLAIMS) if x.strip()]


def part_file(repo):
    return os.path.join(PARTS, f"b1b-{repo}.jsonl")


def check_file(repo):
    return os.path.join(PARTS, f"check-{repo}.jsonl")


def lines_of(p):
    """[(id, line, record)] in file order."""
    out = []
    if os.path.exists(p):
        for l in open(p):
            if l.strip():
                r = json.loads(l)
                out.append((r["id"], l if l.endswith("\n") else l + "\n", r))
    return out


def ok_ids(p):
    return {i for i, _, r in lines_of(p) if "error" not in r or r.get("timed_out")}   # timed out: done, no second try (ABLATION_V262_PLAN.md)


def _setup_part(out, side, done):
    import abl262 as A
    orig = A.G.setup
    A.G.setup = lambda confs, tree_name, side_root: orig(confs, TREE, side or side_root)
    A.out_path = lambda bench, proj: out
    A.done_ids = lambda bench, proj: done()
    return A


def run(repo, check=False):
    os.makedirs(PARTS, exist_ok=True)
    if check:
        out = check_file(repo)
        A = _setup_part(out, "abl262side-partcheck", lambda: ok_ids(out))
    else:
        out = part_file(repo)
        A = _setup_part(out, None, lambda: ok_ids(out) | ok_ids(MAIN))
    sys.argv = [sys.argv[0], "b1b", repo]
    A.main()


def compare(repo):
    import abl262_check as C
    ser = {i: r for i, _, r in lines_of(MAIN) if r.get("repo") == repo}
    chk = {i: r for i, _, r in lines_of(check_file(repo))}
    bad = []
    for k in sorted(set(ser) | set(chk)):
        if k not in ser or k not in chk:
            bad.append(f"{k}: only in {'single lane' if k in ser else 'check'}")
            continue
        bad += [f"{k} {x}" for x in C.diff(C.strip(ser[k]), C.strip(chk[k]))]
    print(f"{repo}: items single lane {len(ser)} check {len(chk)}; clock fields ignored: {sorted(C.CLOCK)}")
    if bad or not ser:
        print("DIFFER"); print("\n".join(bad[:200])); return 1
    print("EQUAL")
    return 0


def merge(dry=False, main=MAIN, parts=None, rows=None):
    """Main file's lines and the part files' lines, ordered by (repository, id) as the single lane runs them; an
    instance with records in two sources is refused (nothing written)."""
    if rows is None:
        import v26_rerun as R
        rows = {k: v[1]["repo"] for k, v in R.b1b_rows().items()}
    parts = parts if parts is not None else [part_file(r) for r in claimed()]
    src = {}
    lines = []
    for p in [main] + parts:
        for i, l, r in lines_of(p):
            if src.setdefault(i, p) != p:
                raise SystemExit(f"merge refused: {i} has records in {src[i]} and {p}")
            lines.append((i, l, r))
    order = {i: k for k, i in enumerate(sorted(rows, key=lambda i: (rows[i], i)))}
    unknown = sorted({i for i, _, _ in lines if i not in order})
    if unknown:
        raise SystemExit(f"merge refused: ids not among the B1b rows: {unknown[:5]}")
    lines.sort(key=lambda x: order[x[0]])        # stable: an id's own records keep their order
    ok = {i for i, _, r in lines if "error" not in r}
    missing = sorted(set(rows) - ok)
    by = {}
    for i in missing:
        by[rows[i]] = by.get(rows[i], 0) + 1
    print(f"merge: {len(lines)} records, {len(ok)} of {len(rows)} instances with a record, no instance in two "
          f"sources; from parts: {sum(len(lines_of(p)) for p in parts)}; missing by repository: {by or 'none'}")
    if dry:
        return ok, missing
    os.makedirs(PARTS, exist_ok=True)
    if os.path.exists(main):
        shutil.copy2(main, os.path.join(PARTS, "single-lane.pre-merge.jsonl"))
    with open(main + ".new", "w") as fh:
        fh.writelines(l for _, l, _ in lines)
    os.replace(main + ".new", main)
    open(os.path.join(PARTS, "merged"), "w").write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")
    return ok, missing


def wait_parts():
    """The single lane's end: every claimed part ended (done-REPO or failed-REPO written by the part lane)."""
    for repo in claimed():
        while not any(os.path.exists(os.path.join(PARTS, f"{m}-{repo}")) for m in ("done", "failed")):
            time.sleep(60)


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("run", "check", "compare", "merge"):
        sys.exit(__doc__)
    if a[0] == "run":
        run(a[1])
    elif a[0] == "check":
        run(a[1], check=True)
    elif a[0] == "compare":
        sys.exit(compare(a[1]))
    else:
        merge(dry="--dry" in a)


if __name__ == "__main__":
    main()
