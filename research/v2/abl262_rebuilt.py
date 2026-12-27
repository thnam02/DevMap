"""abl262_rebuilt.py (user, 2026-12-25): the B1b instances of ABLATION_V262_PLAN.md section 3 whose worker trees are
gone and whose rebuilt fixed commit has the map's own commit id (the stored callfail replay's 22: seaborn 6, xarray
16). Each is run by abl262.py's own B1b code in its own tree (trees/abl262r), the fixed commit rebuilt by
rescore_v232._fixed_commit and used only if its commit id equals the map's. The default selection (the all-on
`proviso` variant, the first of each item's variants) is kept raw beside the records. `admit` then admits a record only
if that default selection equals the stored default row (Track E, rerun-v2.6.0): the same selected set as Track E's
stored R selection (v26rerun/b1b/-/<id>/R_selections.json, "v2.6.0") and the same verdict (missed, missed_visible);
admitted records go to abl262parts/b1b-rebuilt.jsonl for the merge, the others stay in the run file and enter no table.

  abl262_rebuilt.py ids                  the 22 ids (from <PROVISO_WORK>/cfareplay/b1b.jsonl, rebuilt and equal)
  abl262_rebuilt.py run REPO             REPO's ids among the 22 -> abl262parts/rebuilt-REPO.jsonl (+ raw default)
  abl262_rebuilt.py test ID              the same code on an instance whose worker tree is there (the test before use):
                                         record and raw default to abl262parts/rebuilttest-*, then admit's check on it
  abl262_rebuilt.py admit [--dry]        the check for every run record; admitted -> abl262parts/b1b-rebuilt.jsonl
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WORK = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
PARTS = os.path.join(WORK, "abl262parts")
TREE = "abl262r"
CUR = {}


def ids():
    out = []
    for l in open(os.path.join(WORK, "cfareplay", "b1b.jsonl")):
        if l.strip():
            r = json.loads(l)
            if (r.get("fixed_commit_rebuilt") or {}).get("equal"):
                out.append(r["id"])
    return out


def run_file(tag):
    return os.path.join(PARTS, f"rebuilt-{tag}.jsonl")


def raw_file(tag):
    return os.path.join(PARTS, f"rebuilt-{tag}.raw.jsonl")


def _run(repo, only, tag, rebuild=True):
    os.makedirs(PARTS, exist_ok=True)
    import abl262 as A
    import abl262_part as P
    out = run_file(tag)
    orig = A.G.setup
    A.G.setup = lambda confs, tree_name, side_root: orig(confs, TREE, side_root)
    A.out_path = lambda bench, proj: out
    A.done_ids = lambda bench, proj: P.ok_ids(out)
    A.setup()
    R = A.R
    import rescore_v232 as RS
    import swe_probe as SP
    import visible
    meta = SP.load_instances()
    gate = R.V.gate

    def gate2(item=""):
        gate(item)
        CUR["id"] = item.split()[-1]
        CUR["first"] = True
    R.V.gate = gate2
    fetch = RS._fetch_commit

    def fetch2(tree, src, want):
        got = fetch(tree, src, want)
        if got or not rebuild or not want:
            return got
        fc = RS._fixed_commit(tree, src, meta[CUR["id"]])
        CUR["rebuilt"] = {"commit": fc, "map_commit": want, "equal": fc == want}
        return fc if fc == want else ""
    RS._fetch_commit = fetch2
    ann = visible.annotate_sc

    def ann2(vs, fn):
        if CUR.get("first"):   # the item's first variant: the all-on default ("proviso")
            CUR["first"] = False
            raw = fn(None).get("proviso")
            with open(raw_file(tag), "a") as fh:
                fh.write(json.dumps({"id": CUR["id"], "raw": raw, "rebuilt": CUR.pop("rebuilt", None)}) + "\n")
        return ann(vs, fn)
    visible.annotate_sc = ann2
    first = [v for v, _ in A.VARIANTS][0]
    assert first == "proviso", first
    sys.argv = [sys.argv[0], "b1b", repo, "--ids", ",".join(only)]
    R.main()


def _stored(rid):
    sel = json.load(open(os.path.join(WORK, "v26rerun", "b1b", "-", rid, "R_selections.json")))["v2.6.0"]
    import abl262 as A
    te = A.track_e_entry("b1b", None, rid, "R")
    return sel, te


def check(rec, raw):
    """(admitted, why) for one run record and its raw default selection."""
    rid = rec["id"]
    if "error" in rec:
        return False, f"run error: {rec['error'][:120]}"
    sel, te = _stored(rid)
    mine = rec["R"]["proviso"]
    why = []
    if sel is None or raw is None:   # None: the selection was the full suite
        if (sel is None) != (raw is None):
            why.append(f"full suite {'here' if raw is None else 'in the stored row'} only")
    elif sorted(raw) != sorted(sel):
        why.append(f"selected set differs ({len(raw)} vs stored {len(sel)}; "
                   f"{len(set(raw) - set(sel))} only here, {len(set(sel) - set(raw))} only stored)")
    for k in ("missed", "missed_visible"):
        a, b = mine.get(k), (te or {}).get(k)
        if (sorted(a) if isinstance(a, list) else a) != (sorted(b) if isinstance(b, list) else b):
            why.append(f"{k} differs")
    return not why, "; ".join(why) or "equal"


def admit(dry=False, tags=("mwaskom__seaborn", "pydata__xarray")):
    import abl262_part as P
    adm, rows = [], []
    for tag in tags:
        raws = {}
        for _, _, r in P.lines_of(raw_file(tag)):
            raws[r["id"]] = r
        for i, l, r in P.lines_of(run_file(tag)):
            rr = raws.get(i) or {}
            ok, why = check(r, rr.get("raw"))
            reb = rr.get("rebuilt")
            rows.append((i, ok, why, reb))
            if ok:
                r = dict(r)
                r["fixed_commit_rebuilt"] = reb or {"note": "fetched from a worker tree"}
                r["admitted"] = {"rule": "ABLATION_V262_PLAN.md section 3 (2026-12-25)", "default_vs_stored": "equal"}
                adm.append(json.dumps(r) + "\n")
    for i, ok, why, reb in rows:
        print(f"{i}: {'ADMITTED' if ok else 'NOT ADMITTED'} ({why}); rebuilt {json.dumps(reb)}")
    print(f"admitted {len(adm)} of {len(rows)}")
    if not dry and tags != ("test",):
        with open(os.path.join(PARTS, "b1b-rebuilt.jsonl.new"), "w") as fh:
            fh.writelines(adm)
        os.replace(os.path.join(PARTS, "b1b-rebuilt.jsonl.new"), os.path.join(PARTS, "b1b-rebuilt.jsonl"))
    return rows


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("ids", "run", "test", "admit"):
        sys.exit(__doc__)
    if a[0] == "ids":
        print("\n".join(ids()))
    elif a[0] == "run":
        _run(a[1], [i for i in ids() if i.rsplit("-", 1)[0] == a[1]], a[1])
    elif a[0] == "test":
        for f in (run_file("test"), raw_file("test")):
            if os.path.exists(f):
                os.remove(f)
        _run(a[1].rsplit("-", 1)[0], [a[1]], "test", rebuild=False)
        rows = admit(dry=True, tags=("test",))
        sys.exit(0 if rows and all(ok for _, ok, _, _ in rows) else 1)
    else:
        admit(dry="--dry" in a)


if __name__ == "__main__":
    main()
