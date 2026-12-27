"""B1: a pair that hit the suite limit is rerun once with a longer limit (user decision, 2026-11-30: first B1 sympy,
then every B1 project on any tool version).

The B1 limit stays 1800 s (PROVISO_TEST_TIMEOUT). After a project's run, every pair whose row shows that a suite run hit
the limit (the plain run at P: status skip "the suite timed out at the parent"; a scenario's run: S or F "timeout";
any other suite run, e.g. a confirmation re-run: status error TimeoutExpired) is rerun once, whole, with the limit at
B1_LIMIT_RERUN_S (3600 s). The new row replaces the old one in place and says so ("limit_rerun": the limit used, the
first limit, what hit it); the old row goes to the project's superseded.jsonl. The pair is neither recorded as an error
nor dropped: whatever the rerun gives (also a second timeout) is its row. A row that already has "limit_rerun" is not
rerun again. Run it from the checkout whose Proviso wrote the project's rows (it reruns only rows of that checkout's
row format, i.e. its tool version, and lists hits in rows of another version, to be rerun from that version's
checkout), after the project's b1.py run (it takes the same lock).
B1_LIMIT_RERUN_ONLY (ids or id prefixes, comma-separated; user, 2026-12-07, B1 sqlalchemy): rerun only those pairs, so
that a caller can run each pair in a fresh process, one at a time.

Usage: python research/v2/b1_limit_rerun.py PROJECT [--check]"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FIRST = int(os.environ.get("PROVISO_TEST_TIMEOUT", "1800"))
LIMIT = int(os.environ.get("B1_LIMIT_RERUN_S", "3600"))
ONLY = [x for x in os.environ.get("B1_LIMIT_RERUN_ONLY", "").split(",") if x]
os.environ["PROVISO_TEST_TIMEOUT"] = str(LIMIT)   # before pipeline is imported: run_tests' default limit
import b1  # noqa: E402
import pipeline as PL  # noqa: E402

REASON = (f"superseded {time.strftime('%Y-%m-%d')}: a suite run hit the {FIRST} s limit; the pair was rerun once with "
          f"{LIMIT} s (user decision, every B1 project, any tool version) and the new row replaces this one")


def hit(r: dict) -> str | None:
    if "limit_rerun" in r:
        return None
    if r.get("suite_limit_s", 0) >= LIMIT:   # (user, 2026-12-07, sqlalchemy) ran at the rerun limit from the start
        return None
    if r.get("status") == "skip" and "timed out" in (r.get("why") or ""):
        return "the plain run at P"
    if r.get("status") == "error" and str(r.get("error", "")).startswith("TimeoutExpired"):
        return "a suite run (" + str(r["error"])[:120] + ")"
    for sc in ("S", "F"):
        if (r.get(sc) or {}).get("timeout"):
            return f"scenario {sc}'s run"
    return None


def main():
    name = sys.argv[1]
    check = "--check" in sys.argv
    b1.use(name)
    found = []   # (file, line index, row, what)
    other = []   # hits in rows another tool version wrote: rerun from that version's checkout
    for path in sorted(os.path.join(b1.res(), f) for f in os.listdir(b1.res()) if f.startswith("rows.w")):
        for k, line in enumerate(open(path)):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if hit(r) and (not ONLY or any(r.get("id", "").startswith(x) for x in ONLY)):
                (found if r.get("format") == PL.ROW_FORMAT else other).append((path, k, r, hit(r)))
    print(f"{name}: {len(found)} pair(s) of row format {PL.ROW_FORMAT} hit the {FIRST} s limit"
          + "".join(f"\n  {r['id'][:12]}: {w}" for _, _, r, w in found))
    if other:
        print(f"{name}: {len(other)} pair(s) of another row format hit it; rerun them from that version's checkout"
              + "".join(f"\n  {r['id'][:12]} ({r.get('format')}): {w}" for _, _, r, w in other))
    if check or not found:
        return
    import fcntl
    lock = open(os.path.join(PL.WORK, "b1.lock"), "w")
    try:   # the project's trees (b1-w<i>) are shared with b1.py runs
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit(f"a b1.py run on {name} is active (lock {lock.name})")
    PL.require_importable() if PL.CFG.get("commit") else None
    cands = b1.candidates(max(r.get("rank", 0) for _, _, r, _ in found) + 1)
    tmp = b1._worker_tmpdir(0)
    for path, k, old, what in found:
        p, c, info = cands[old["rank"]]
        assert c == old["id"] and p == old["parent"], (c, old["id"])
        t = time.time()
        try:
            r = b1.run_pair(p, c, info, 0)
        except Exception as e:  # noqa: BLE001
            r = {"status": "error", "error": repr(e)[:500]}
        secs = round(time.time() - t, 1)
        r["cleanup"] = b1.cleanup_after_pair(0, tmp)
        new = {"id": c, "parent": p, "rank": old["rank"],
               **{kk: v for kk, v in info.items() if not kk.startswith("namerts_")}, **r, "secs": secs,
               "format": PL.ROW_FORMAT, "env": b1.fingerprint(), "proviso": b1.proviso_version(),
               "limit_rerun": {"limit_s": LIMIT, "first_limit_s": FIRST, "first_hit": what, "first_status": old.get("status"),
                               "first_secs": old.get("secs"), "note": f"rerun once with a {LIMIT} s suite limit after "
                                                                     f"{what} hit {FIRST} s; not an error, not dropped"}}
        lines = open(path).readlines()
        assert json.loads(lines[k])["id"] == c
        lines[k] = json.dumps(new) + "\n"
        open(path + ".tmp", "w").writelines(lines)
        os.replace(path + ".tmp", path)
        with open(os.path.join(b1.res(), "superseded.jsonl"), "a") as fh:
            fh.write(json.dumps({"superseded": REASON, **old}) + "\n")
        b1.log(f"[{old['rank']}] {c[:10]} limit rerun ({LIMIT} s): {new['status']}", new.get("why") or new.get("error") or
               f"timeouts {[sc for sc in ('S', 'F') if (new.get(sc) or {}).get('timeout')]} ({secs} s)")


if __name__ == "__main__":
    main()
