"""abl262_b3split.py (user, 2026-12-26): B3 of the RQ2 ablation (abl262.py b3), its remaining sympy cases split by whole
instance (ABLATION_V262_PLAN.md section 6). The queue (abl262parts/b3q/queue) lists the remaining sympy instances in the
serial order; claims (b3q/claims, "INSTANCE LANE" per line) are made under a lock. The single lane (abl262.py b3, with
the queue present) claims from the front, so it keeps its order; a part lane claims from the back. A lane first finishes
an instance it has claimed already (after a restart), then claims the next; it ends when nothing is left to claim. Each
part lane writes its own part file (abl262parts/b3-lane<K>.jsonl) and works in its own tree (trees/abl262s<K>); a case
is skipped if it has a record (done, or timed out) in its part file or in the single lane's file. The single lane, at
its end, waits for every registered part lane to end and merges the part files into results/b3/ablation-v2.6.2.jsonl
in the serial order (repository, instance, id), refusing a case found in two sources.

  abl262_b3split.py queue              write the queue (sympy instances with a case not done), unless it exists
  abl262_b3split.py run K              part lane K
  abl262_b3split.py check CASE         the test: CASE (finished) run again by the part runner, records to
                                       abl262parts/b3check.jsonl, side files to abl262side-b3check, tree abl262s0
  abl262_b3split.py compare CASE       the check record against the single lane's record, clock fields ignored
  abl262_b3split.py register K         register part lane K (exit 1 if nothing is left to claim)
  abl262_b3split.py merge [--dry]      the merge (also run by abl262.py b3 at its end)
"""
from __future__ import annotations

import fcntl
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WORK = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
PARTS = os.path.join(WORK, "abl262parts")
Q = os.path.join(PARTS, "b3q")
QUEUE = os.path.join(Q, "queue")
CLAIMS = os.path.join(Q, "claims")
LANES = os.path.join(Q, "lanes")
LOCK = os.path.join(Q, "lock")
MERGED = os.path.join(Q, "merged")
MAIN = os.path.join(HERE, "results", "b3", "ablation-v2.6.2.jsonl")
CHECK = os.path.join(PARTS, "b3check.jsonl")
REPO = "sympy__sympy"
CLOCK3 = {"e2e_pct", "selection_cold_s", "e2e_cold_pct"}   # clock fields beside at and selection_s (plan section 6, 2026-12-26)


def part_file(k):
    return os.path.join(PARTS, f"b3-lane{k}.jsonl")


def lines_of(p):
    out = []
    if os.path.exists(p):
        for l in open(p):
            if l.strip():
                r = json.loads(l)
                out.append((r["id"], l if l.endswith("\n") else l + "\n", r))
    return out


def ok_ids(p):
    return {i for i, _, r in lines_of(p) if "error" not in r or r.get("timed_out")}


def _read(p):
    return [x.split() for x in open(p) if x.strip()] if os.path.exists(p) else []


def lanes():
    return [x[0] for x in _read(LANES)]


def _rows():
    import v26_rerun as R
    return R.b3_rows()


def cases_of(inst, rows=None):
    rows = rows or _rows()
    return {k for k, (_, r) in rows.items() if r["instance"] == inst}


def done_all():
    d = ok_ids(MAIN)
    for k in lanes():
        d |= ok_ids(part_file(k))
    return d


def write_queue():
    os.makedirs(Q, exist_ok=True)
    if os.path.exists(QUEUE):
        print("queue exists"); return
    rows = _rows()
    done = ok_ids(MAIN)
    left = sorted({r["instance"] for k, (_, r) in rows.items() if r["repo"] == REPO and k not in done})
    open(QUEUE + ".new", "w").write("".join(i + "\n" for i in left))
    os.replace(QUEUE + ".new", QUEUE)
    print(f"queue: {len(left)} sympy instances")


def claim(lane, front):
    """The next instance for this lane: one it claimed already with a case not done, else a new one (front: the
    first unclaimed in the serial order; back: the last); None when nothing is left."""
    rows = _rows()
    with open(LOCK, "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        q = [x[0] for x in _read(QUEUE)]
        cl = {x[0]: x[1] for x in _read(CLAIMS)}
        done = done_all()
        for i in q:
            if cl.get(i) == lane and cases_of(i, rows) - done:
                return i
        free = [i for i in q if i not in cl]
        if not free:
            return None
        i = free[0] if front else free[-1]
        with open(CLAIMS, "a") as fh:
            fh.write(f"{i} {lane}\n")
        return i


def register(k):
    with open(LOCK, "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        q = [x[0] for x in _read(QUEUE)]
        cl = {x[0] for x in _read(CLAIMS)}
        if not [i for i in q if i not in cl]:
            print("nothing left to claim"); return 1
        if str(k) not in lanes():
            with open(LANES, "a") as fh:
                fh.write(f"{k}\n")
        print(f"part lane {k} registered"); return 0


def _loop(R, lane, front):
    n = 0
    while True:
        i = claim(lane, front)
        if i is None:
            break
        print(f"b3 split: lane {lane} on {i}", flush=True)
        R.rerun_b3(None, cases_of(i))
        n += 1
    print(f"b3 split: lane {lane} ended ({n} instance runs)", flush=True)


def main_lane(R):
    """abl262.py b3 with the queue present: the cases outside the queue (rerun_b3 as before, the queue's instances
    skipped), then the queue from the front, then every registered part lane's end, then the merge."""
    own = R.done_ids
    q = {x[0] for x in _read(QUEUE)}
    rows = _rows()
    skip = {k for k, (_, r) in rows.items() if r["instance"] in q}
    R.done_ids = lambda bench, proj: own(bench, proj) | (skip if bench == "b3" else set())
    print(f"b3: split by instance, {len(q)} sympy instances in the queue (abl262_b3split.py)", flush=True)
    R.rerun_b3()
    R.done_ids = lambda bench, proj: own(bench, proj) | ({i for k in lanes() for i in ok_ids(part_file(k))}
                                                         if bench == "b3" else set())
    _loop(R, "main", True)
    for k in lanes():
        while not any(os.path.exists(os.path.join(Q, f"{m}-{k}")) for m in ("done", "failed")):
            time.sleep(60)
    merge()


def _setup(out, side, tree, done):
    import abl262 as A
    orig = A.G.setup
    A.G.setup = lambda confs, tree_name, side_root: orig(confs, tree, side or side_root)
    A.out_path = lambda bench, proj: out
    A.done_ids = lambda bench, proj: done()
    A.setup()
    return A.R


def run(k):
    out = part_file(k)
    R = _setup(out, None, f"abl262s{k}", lambda: ok_ids(out) | ok_ids(MAIN))
    _loop(R, str(k), False)


def check(case):
    R = _setup(CHECK, "abl262side-b3check", "abl262s0", lambda: ok_ids(CHECK))
    R.rerun_b3(None, {case})


def compare(case):
    import abl262_check as C
    ser = {i: r for i, _, r in lines_of(MAIN) if i == case}
    chk = {i: r for i, _, r in lines_of(CHECK) if i == case}
    if not ser or not chk:
        print(f"DIFFER: {case} only in {'single lane' if ser else 'check' if chk else 'neither'}"); return 1
    clock = set(C.CLOCK) | CLOCK3

    def strip(x):
        if isinstance(x, dict):
            return {k: strip(v) for k, v in x.items() if k not in clock}
        if isinstance(x, list):
            return [strip(v) for v in x]
        return x
    bad = C.diff(strip(ser[case]), strip(chk[case]))
    print(f"{case}: clock fields ignored: {sorted(clock)}")
    if bad:
        print("DIFFER"); print("\n".join(bad[:200])); return 1
    print("EQUAL"); return 0


def merge(dry=False):
    rows = _rows()
    order = {k: n for n, k in enumerate(sorted(rows, key=lambda k: (rows[k][1]["repo"], rows[k][1]["instance"], k)))}
    parts = [part_file(k) for k in lanes()]
    src, lines = {}, []
    for p in [MAIN] + parts:
        for i, l, r in lines_of(p):
            if src.setdefault(i, p) != p:
                raise SystemExit(f"merge refused: {i} has records in {src[i]} and {p}")
            lines.append((i, l, r))
    unknown = sorted({i for i, _, _ in lines if i not in order})
    if unknown:
        raise SystemExit(f"merge refused: ids not among the B3 rows: {unknown[:5]}")
    lines.sort(key=lambda x: order[x[0]])
    ok = {i for i, _, r in lines if "error" not in r or r.get("timed_out")}
    print(f"b3 merge: {len(lines)} records, {len(ok)} of {len(rows)} cases with a record, no case in two sources; "
          f"from parts: {sum(len(lines_of(p)) for p in parts)}")
    if dry:
        return ok
    shutil.copy2(MAIN, os.path.join(PARTS, "b3-single-lane.pre-merge.jsonl"))
    with open(MAIN + ".new", "w") as fh:
        fh.writelines(l for _, l, _ in lines)
    os.replace(MAIN + ".new", MAIN)
    open(MERGED, "w").write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")
    return ok


def merge_check():
    """(ok, message): no case with two records, every part record in the merged file."""
    if not os.path.exists(QUEUE):
        return True, "B3 not split"
    if not os.path.exists(MERGED):
        return False, "B3 parts not merged"
    main = lines_of(MAIN)
    ids = [i for i, _, _ in main]
    have = {l for _, l, _ in main}
    dup = sorted({i for i in ids if ids.count(i) > 1 and sum(1 for j, _, r in main if j == i and "error" not in r) > 1})
    miss = [(k, i) for k in lanes() for i, l, _ in lines_of(part_file(k)) if l not in have]
    ok = not dup and not miss
    return ok, (f"B3 split: {len(lanes())} part lanes, {sum(len(lines_of(part_file(k))) for k in lanes())} part "
                f"records, all in the merged file" if ok else
                f"B3 split: {len(dup)} cases with two records {dup[:3]}; {len(miss)} part records not merged {miss[:3]}")


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("queue", "run", "check", "compare", "register", "merge"):
        sys.exit(__doc__)
    if a[0] == "queue":
        write_queue()
    elif a[0] == "run":
        run(a[1])
    elif a[0] == "check":
        check(a[1])
    elif a[0] == "compare":
        sys.exit(compare(a[1]))
    elif a[0] == "register":
        sys.exit(register(a[1]))
    else:
        merge(dry="--dry" in a)


if __name__ == "__main__":
    main()
