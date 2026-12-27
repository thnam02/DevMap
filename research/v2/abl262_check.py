"""abl262_check.py (user, 2026-12-25): the parallel lanes' check. Runs abl262.py's ablation for one finished B1 project
beside the lanes, writing its records outside the repo (<PROVISO_WORK>/abl262check/<project>.jsonl) and its side files
to <PROVISO_WORK>/abl262side-check, so the committed serial records and their side files are untouched; then
`compare` checks the two record sets item by item, ignoring only the fields that hold clock times.

  abl262_check.py run PROJECT
  abl262_check.py compare PROJECT     prints EQUAL or the differing items and fields; exit 0 equal, 1 differ
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WORK = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
OUTD = os.path.join(WORK, "abl262check")
CLOCK = {"at", "selection_s"}   # clock readings: when the record was written, the selection's wall time


def out_file(p):
    return os.path.join(OUTD, f"{p}.jsonl")


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in CLOCK}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


def diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: only in {'check' if k not in a else 'serial'}")
            else:
                out += diff(a[k], b[k], f"{path}/{k}")
        return out
    return [] if a == b else [f"{path}: serial {json.dumps(a)[:80]} | check {json.dumps(b)[:80]}"]


def main():
    a = sys.argv[1:]
    if len(a) != 2 or a[0] not in ("run", "compare"):
        sys.exit(__doc__)
    p = a[1]
    if a[0] == "run":
        os.makedirs(OUTD, exist_ok=True)
        import abl262 as A
        orig = A.G.setup
        A.G.setup = lambda confs, tree_name, side_root: orig(confs, tree_name, "abl262side-check")
        A.out_path = lambda bench, proj: out_file(proj)
        sys.argv = [sys.argv[0], "b1", p]
        A.main()
        return
    ser = {}
    for l in open(os.path.join(HERE, "results", "b1", p, "ablation-v2.6.2.jsonl")):
        if l.strip():
            r = json.loads(l)
            ser[r["id"]] = r          # the last record per item, as the summary reads them
    chk = {}
    for l in open(out_file(p)):
        if l.strip():
            r = json.loads(l)
            chk[r["id"]] = r
    bad = []
    for k in sorted(set(ser) | set(chk)):
        if k not in ser or k not in chk:
            bad.append(f"{k[:10]}: only in {'serial' if k in ser else 'check'}")
            continue
        d = diff(strip(ser[k]), strip(chk[k]))
        bad += [f"{k[:10]} {x}" for x in d]
    print(f"items serial {len(ser)} check {len(chk)}; clock fields ignored: {sorted(CLOCK)}")
    if bad:
        print("DIFFER"); print("\n".join(bad[:200])); sys.exit(1)
    print("EQUAL")


if __name__ == "__main__":
    main()
