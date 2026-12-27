"""abl262_b3rebuilt.py (user, 2026-12-26): the 5 B3 pytest cases of ABLATION_V262_PLAN.md section 5, whose base tree
(b3.base_tree's commit: SWE base commit + reference test patch, committed with the base commit's date) is in no B3
worker tree. Each is run by abl262.py's own B3 code in a new worker tree (trees/abl262b3r); where no worker tree has
the case's base commit, the tree is rebuilt as b3.base_tree builds it (no install) and used only if the rebuilt commit
id equals the case's base commit. The default selection (the all-on `proviso` variant, each item's first) is kept raw.
`admit` admits a record only if that selection equals the stored default row (Track E rerun-v2.6.0: Track E's stored
A selection, and the same missed and missed_visible lists). Admitted records -> abl262parts/b3-rebuilt.jsonl, merged
into results/b3/ablation-v2.6.2.jsonl by `merge` after the B3 lane has ended (unless the finisher has closed this lane).

  abl262_b3rebuilt.py cases            the 5 case ids (B3 rows of the 5 instances' agents above)
  abl262_b3rebuilt.py run [CASE...]    the cases (default: all 5) -> abl262parts/b3rebuilt.jsonl (+ .raw, .why)
  abl262_b3rebuilt.py admit [--dry]    the both-conditions check; admitted -> abl262parts/b3-rebuilt.jsonl
  abl262_b3rebuilt.py merge            admitted records into the B3 records file in the serial order, under the lock
"""
from __future__ import annotations

import fcntl
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WORK = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
PARTS = os.path.join(WORK, "abl262parts")
TREE = "abl262b3r"
OUT = os.path.join(PARTS, "b3rebuilt.jsonl")
RAW = os.path.join(PARTS, "b3rebuilt.raw.jsonl")
WHY = os.path.join(PARTS, "b3rebuilt.why.jsonl")
ADM = os.path.join(PARTS, "b3-rebuilt.jsonl")
CLOSED = os.path.join(PARTS, "b3rebuilt.closed")
MERGED = os.path.join(PARTS, "b3rebuilt.merged")
LOCK = os.path.join(PARTS, "b3rebuilt.lock")
B3MAIN = os.path.join(HERE, "results", "b3", "ablation-v2.6.2.jsonl")
CASES = [("pytest-dev__pytest-11143", "lite/20250515_codartai"),
         ("pytest-dev__pytest-11160", "test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022"),
         ("pytest-dev__pytest-11178", "test/20240728_sweagent_gpt4o"),
         ("pytest-dev__pytest-11217", "test/20240820_honeycomb"),
         ("pytest-dev__pytest-8428", "test/20240820_honeycomb")]
CUR = {}


def cases():
    return [f"{i}::{a}" for i, a in CASES]


def _jl(p):
    out = []
    if os.path.exists(p):
        for l in open(p):
            if l.strip():
                out.append(json.loads(l))
    return out


def _append(p, rec):
    with open(p, "a") as fh:
        fh.write(json.dumps(rec) + "\n")


def run(only):
    os.makedirs(PARTS, exist_ok=True)
    import abl262 as A
    orig = A.G.setup
    A.G.setup = lambda confs, tree_name, side_root: orig(confs, TREE, side_root)
    A.out_path = lambda bench, proj: OUT
    A.done_ids = lambda bench, proj: {r["id"] for r in _jl(OUT) if "error" not in r or r.get("timed_out")}
    A.setup()
    R = A.R
    import b1b
    import pipeline as PL
    import rescore_v232 as RS
    import swe_probe as SP
    import b3_missdiag as MD
    import visible
    gate = R.V.gate

    def gate2(item=""):
        gate(item)
        pre = item.split(" ", 2)[-1]
        CUR["id"] = next((c for c in only if c.startswith(pre)), pre)
        CUR["first"] = True
    R.V.gate = gate2
    fetch = RS._fetch_commit

    def fetch2(tree, src, want):
        got = fetch(tree, src, want)
        if got or not want:
            return got
        x = SP.load_instances()[MD.case_of(CUR["id"])[0]["instance"]]   # the SWE instance, as b3.base_tree's x
        clone = SP.repo_clone(x["instance_id"].rsplit("-", 1)[0])
        b1b.git(tree, "fetch", "-q", clone, x["base_commit"], check=False)
        PL.plain_checkout(tree, x["base_commit"])
        b1b.git(tree, "checkout", "-q", "-f", x["base_commit"])
        b1b.git(tree, "clean", "-q", "-fdx", "-e", ".dc-engine")
        if x.get("test_patch"):
            tp = x["test_patch"]
            b1b.git(tree, "apply", "-", inp=tp if tp.endswith("\n") else tp + "\n")
        b1b.git(tree, "add", "-A")
        when = b1b.git(tree, "log", "-1", "--format=%cI", x["base_commit"]).strip()
        env0 = dict(os.environ)
        os.environ.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
        try:
            b1b.git(tree, "commit", "-q", "--allow-empty", "-m", f"{x['instance_id']}: base with the reference tests")
        finally:
            os.environ.clear()
            os.environ.update(env0)
        fc = b1b.git(tree, "rev-parse", "HEAD").strip()
        CUR["rebuilt"] = {"commit": fc, "map_commit": want, "equal": fc == want}
        _append(WHY, {"id": CUR["id"], "rebuilt": CUR["rebuilt"]})
        return fc if fc == want else ""
    RS._fetch_commit = fetch2
    ann = visible.annotate_sc

    def ann2(vs, fn):
        if CUR.get("first"):
            CUR["first"] = False
            _append(RAW, {"id": CUR["id"], "raw": fn(None).get("proviso"), "rebuilt": CUR.get("rebuilt")})
        return ann(vs, fn)
    visible.annotate_sc = ann2
    assert [v for v, _ in A.VARIANTS][0] == "proviso"
    sys.argv = [sys.argv[0], "b3", "pytest-dev__pytest", "--ids", ",".join(only)]
    R.main()


def _sel_file(rid):
    return os.path.join(WORK, "v26rerun", "b3", "-", re.sub(r"[^A-Za-z0-9_.-]+", "_", rid), "A_selections.json")


def check(rec, raw):
    import abl262 as A
    sel = json.load(open(_sel_file(rec["id"])))["v2.6.0"]
    te = A.track_e_entry("b3", None, rec["id"], "A")
    mine = rec["A"]["proviso"]
    why = []
    if sel is None or raw is None:
        if (sel is None) != (raw is None):
            why.append(f"full suite {'here' if raw is None else 'in the stored row'} only")
    elif sorted(raw) != sorted(sel):
        why.append(f"selected set differs ({len(raw)} vs stored {len(sel)})")
    for k in ("missed", "missed_visible"):
        a, b = mine.get(k), (te or {}).get(k)
        if (sorted(a) if isinstance(a, list) else a) != (sorted(b) if isinstance(b, list) else b):
            why.append(f"{k} differs")
    return not why, "; ".join(why) or "equal"


def states():
    """{case: (state, reason)}: admitted / not reproducible (commit id differs, default selection differs) / pending."""
    recs = {r["id"]: r for r in _jl(OUT)}
    raws = {r["id"]: r for r in _jl(RAW)}
    whys = {r["id"]: r["rebuilt"] for r in _jl(WHY)}
    out = {}
    for c in cases():
        reb = whys.get(c)
        if reb is not None and not reb.get("equal"):
            out[c] = ("not reproducible", "not reproducible: the rebuilt commit id differs from the case's base commit")
        elif c in recs and "error" not in recs[c]:
            ok, why = check(recs[c], (raws.get(c) or {}).get("raw"))
            out[c] = ("admitted", why) if ok else \
                ("not reproducible", f"not reproducible: default selection differs ({why})")
        elif c in recs and recs[c].get("timed_out"):
            out[c] = ("timed out", recs[c]["error"])
        else:
            out[c] = ("pending", "")
    return out


def admit(dry=False):
    st = states()
    recs = {r["id"]: r for r in _jl(OUT)}
    adm = []
    for c, (s, why) in st.items():
        print(f"{c}: {s} ({why})")
        if s == "admitted":
            r = dict(recs[c])
            r["base_tree_rebuilt"] = next((x["rebuilt"] for x in _jl(WHY) if x["id"] == c), None)
            r["admitted"] = {"rule": "ABLATION_V262_PLAN.md section 5 (2026-12-26)", "default_vs_stored": "equal"}
            adm.append(json.dumps(r) + "\n")
    if not dry:
        with open(ADM + ".new", "w") as fh:
            fh.writelines(adm)
        os.replace(ADM + ".new", ADM)
    return st


def merge():
    """Admitted records into the B3 records file, serial order (repository, instance, id); refused if closed, or if a
    case already has a record there."""
    import abl262 as A
    import abl262_part as P
    with open(LOCK, "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        if os.path.exists(CLOSED):
            print("closed by the finisher: not merged"); return 1
        main = P.lines_of(B3MAIN)
        add = P.lines_of(ADM)
        have = {i for i, _, _ in main}
        dup = [i for i, _, _ in add if i in have]
        if dup:
            print(f"merge refused: already recorded {dup}"); return 1
        rows = {k: r for k, (_, r) in A.R.b3_rows().items()}
        order = {k: n for n, k in enumerate(sorted(rows, key=lambda k: (rows[k]["repo"], rows[k]["instance"], k)))}
        lines = sorted(main + add, key=lambda x: order[x[0]])
        import shutil
        shutil.copy2(B3MAIN, os.path.join(PARTS, "b3.pre-merge.jsonl"))
        with open(B3MAIN + ".new", "w") as fh:
            fh.writelines(l for _, l, _ in lines)
        os.replace(B3MAIN + ".new", B3MAIN)
        open(MERGED, "w").write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + f" {len(add)} merged\n")
        print(f"merged {len(add)} admitted records; B3 file {len(lines)} records")
        return 0


def close():
    """The finisher's time bound: no merge after this."""
    with open(LOCK, "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        if os.path.exists(MERGED):
            return False
        open(CLOSED, "w").write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")
        return True


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("cases", "run", "admit", "merge"):
        sys.exit(__doc__)
    if a[0] == "cases":
        print("\n".join(cases()))
    elif a[0] == "run":
        run(a[1:] or cases())
    elif a[0] == "admit":
        admit(dry="--dry" in a)
    else:
        sys.exit(merge())


if __name__ == "__main__":
    main()
