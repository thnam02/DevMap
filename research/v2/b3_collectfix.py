"""b3_collectfix.py (user, 2026-12-14): the B3 rows hit by the collect-only check bug, and their supersession.

The bug: b3.collect_text (the second attempt of a file-level collection failure, CAUSAL_RULE) ran pytest with
`-p noslow` (sympy, from 2026-12-08) but without the plugin folder on its path, so pytest stopped at start-up
(ImportError: Error importing plugin "noslow") and every file was read as collected on the second attempt. Twice so,
the case became status "harness" ("collection failure transient twice") and was not counted.

  python research/v2/b3_collectfix.py select            # the ids hit (one per line); other transient rows to stderr
  python research/v2/b3_collectfix.py select-startup    # the harness rows whose start-up error collect_stage missed
  python research/v2/b3_collectfix.py move IDS_FILE REASON [startup]   # those rows to results/b3/superseded.jsonl
  python research/v2/b3_collectfix.py verify IDS_FILE   # after the reruns: each id's new row, one line each

A row is hit only when it has status "harness", harness "collection failure transient twice", and both of its runs'
second-attempt output (transient[k].tail or first_attempt.tail) ends on the noslow import error. `move` keeps each row
verbatim with one key added, "superseded" (time and reason), as results/b1/dask/superseded.jsonl does; no row is edited
in place: the rows files are rewritten without those lines (atomic replace), and nothing else in them changes.

(user, 2026-12-14) The start-up kind: a row with status "harness", "patched run produced no outcomes", that
results/b3/collect_stage_check.json (collect_stage_check.py, b3.py before and after the change to collect_stage) lists
as classified differently, the new answer being a start-up collection failure caused by the patch: collect_stage
needed the "Traceback" header, which fell outside the last 50 lines kept, so the run was "not a collection failure".
"""
from __future__ import annotations

import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("B3_OUT") or os.path.join(os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results"), "b3")
SIG = 'Error importing plugin "noslow"'
SUP = os.path.join(OUT, "superseded.jsonl")


def _tails(r):
    for t in r.get("transient") or []:
        t = t or {}
        yield "\n".join((t.get("tail") or []) + ((t.get("first_attempt") or {}).get("tail") or []))


def hit(r):
    if r.get("status") != "harness" or r.get("harness") != "collection failure transient twice":
        return False
    ts = list(_tails(r))
    return len(ts) == 2 and all(SIG in t for t in ts)


def startup_ids():
    d = json.load(open(os.path.join(OUT, "collect_stage_check.json")))
    return {e["case"] for e in d["changed"] if e["new"]["caused"] and not e["old"]["caused"]
            and all(s_ == "start-up" for s_ in e["new"]["stages"])}


def hit_startup(r, ids):
    return r.get("status") == "harness" and r.get("harness") == "patched run produced no outcomes" and r["id"] in ids


def rows_files():
    return sorted(glob.glob(os.path.join(OUT, "rows.w*.jsonl")))


def select():
    ids = []
    for f in rows_files():
        for line in open(f):
            if not line.strip():
                continue
            r = json.loads(line)
            if hit(r):
                ids.append(r["id"])
            elif r.get("harness") == "collection failure transient twice":
                print(f"NOT HIT (transient twice without the noslow error in both runs): {r['id']}", file=sys.stderr)
    for i in ids:
        print(i)


def select_startup():
    ids = startup_ids()
    for f in rows_files():
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                if hit_startup(r, ids):
                    print(r["id"])


def move(ids_file, reason, kind="noslow"):
    ids = {l.strip() for l in open(ids_file) if l.strip()}
    ok = (lambda r: hit_startup(r, startup_ids())) if kind == "startup" else hit
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    moved, per = [], {}
    for f in rows_files():
        keep, out = [], []
        for line in open(f):
            r = json.loads(line) if line.strip() else None
            if r is not None and r.get("id") in ids and ok(r):
                out.append(r)
            else:
                keep.append(line)
        if out:
            with open(SUP, "a") as fh:
                for r in out:
                    fh.write(json.dumps({"superseded": f"superseded {stamp}: {reason}", **r}) + "\n")
                fh.flush()
                os.fsync(fh.fileno())
            with open(f + ".new", "w") as fh:
                fh.writelines(keep)
            os.replace(f + ".new", f)
            moved += [r["id"] for r in out]
            per[os.path.basename(f)] = len(out)
    missing = sorted(ids - set(moved))
    print(json.dumps({"moved": len(moved), "per_file": per, "not_found": missing}))
    if missing:
        sys.exit(2)


def verify(ids_file):
    ids = [l.strip() for l in open(ids_file) if l.strip()]
    new = {}
    for f in rows_files():
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                if r["id"] in ids:
                    new[r["id"]] = (os.path.basename(f), r)
    done = 0
    for i in ids:
        if i not in new:
            print(f"NO ROW  {i}")
            continue
        done += 1
        f, r = new[i]
        cc = r.get("collect_check") or {}
        print(f"{f}  {i}: status {r.get('status')}, reproduced {r.get('reproduced')}"
              + (f", collect_failure {r.get('collect_failure')}" if r.get("collect_failure") else "")
              + (f", {cc.get('second_attempt')}" if cc.get("second_attempt") else "")
              + (f", why: {r.get('not_reproduced_why')}" if r.get("not_reproduced_why") else "")
              + (f", harness: {r.get('harness')}" if r.get("harness") else "")
              + (f", error: {str(r.get('error'))[:160]}" if r.get("error") else ""))
    print(f"{done} of {len(ids)} have a new row")
    sys.exit(0 if done == len(ids) else 3)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["select"]:
        select()
    elif a[:1] == ["select-startup"]:
        select_startup()
    elif a[:1] == ["move"] and len(a) in (3, 4) and a[3:] in ([], ["startup"]):
        move(a[1], a[2], *a[3:])
    elif a[:1] == ["verify"] and len(a) == 2:
        verify(a[1])
    else:
        sys.exit(__doc__)
