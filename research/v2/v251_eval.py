"""v251_eval.py (user, 2026-12-01): v2.5.1 (6de5486, one selection change: an imported test helper's own names are not
reads of the package; PROVISO_OFF=helpernames restores 2.5) against v2.5 (91cdb64) and v2.3.2, selection only.

Maps: a B1 pair's v2.5 redo map (valuerts-v2.5/covmap.json) where the ValueRTS-only redo has a row for the pair, else
its stored map; a B1b instance's stored map. Both commits select on the same map, from their own checkout (pipeline.py
puts that checkout's src first) and their own tree (trees/rs-<tag>: its own base snapshot and name caches). No
environment is synced (as the other rescore lanes). Records keep the raw selection (before any cut).

  v251_eval.py select TAG b1 PROJECT      -> <PROVISO_WORK>/<project>/rescore/TAG/<id12>.json  (S, F)
  v251_eval.py select TAG b1b             -> <PROVISO_WORK>/swe/rescore/TAG/<id>.json          (R)
  v251_eval.py nochange TAG PROJECT       gaps_eval's no-change check (one pair, at its parent)
  v251_eval.py write                      results/v25/V251_EVAL.md
Tags: g6de5486 (v2.5.1), g91cdb64 (v2.5); v2.3.2: rescore/v232w (rescore_v232.py, whole-file entries kept)."""
from __future__ import annotations

import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import rescore_v232 as RS  # noqa: E402
from dc_engine import impact as I  # noqa: E402

NEW, OLD = "g6de5486", "g91cdb64"
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUT = os.path.join(RES, "v25", "V251_EVAL.md")
PROJECTS = ["sqlglot", "pygments", "datasette", "loguru", "pvlib", "pylint", "seaborn", "sympy"]


def _helper_names(path):
    f = getattr(I, "_helper_names", None) or I._file_names
    return f(path)


def _sel(tree, cov, universe=None):
    """The tool's raw selection, its reasons, and for each selected test file whose own names share no name with the
    changed import-time values: the test-side files it imports that do (as this checkout reads them)."""
    calls = {}
    orig = I._test_side_imports

    def traced(root, tfile):
        r = orig(root, tfile)
        calls[tfile] = list(r)
        return r
    I._test_side_imports = traced
    t = time.time()
    try:
        sel, why = I.selection(tree, cov, PL.PY)
    finally:
        I._test_side_imports = orig
    keys = sorted(why.get("import_state_changed", []))
    res = {"src": I.__file__, "version": getattr(I, "VERSION", None), "proviso_off": os.environ.get("PROVISO_OFF", ""),
           "raw": None if sel is None else sorted(sel), "n_raw": None if sel is None else len(sel),
           "reason": why.get("reason"), "keys": keys[:600],
           "changed_functions": [list(x) for x in why.get("changed_functions", [])][:300],
           "shared_test_code": why.get("shared_test_code", []), "secs": round(time.time() - t, 1)}
    if calls and sel is not None and keys:
        changed = set()
        for k in keys:
            changed |= set(re.findall(r"[A-Za-z_]\w*", k.split(":", 1)[-1]))
        sel_files = {n.split("::", 1)[0] for n in sel}
        links = {}
        for tfile, imps in calls.items():
            if tfile not in sel_files or I._file_names(os.path.join(tree, tfile)) & changed:
                continue
            hits = [(g, sorted(_helper_names(os.path.join(tree, g)) & changed)[:8]) for g in imps]
            hits = [h for h in hits if h[1]]
            if hits:
                links[tfile] = hits[:6]
        res["links"] = dict(sorted(links.items())[:400])
    return res


def _redo_ids(name):
    f = os.path.join(RES, "b1", name, "valuerts-v2.5", "rows.jsonl")
    return {json.loads(l)["id"] for l in open(f) if l.strip()} if os.path.exists(f) else set()


def _map_of(name, r, redo):
    d = os.path.join(PL.WORK, "b1", r["id"][:12])
    m = os.path.join(d, "valuerts-v2.5", "covmap.json")
    if r["id"] in redo and os.path.exists(m):
        return m, "v2.5 redo"
    return os.path.join(d, "covmap.json"), "stored"


def select_b1(tag, name):
    b1.use(name)
    out = os.path.join(PL.WORK, "rescore", tag)
    os.makedirs(out, exist_ok=True)
    redo = _redo_ids(name)
    rows = sorted((r for r in b1.rows(name, any_version=True).values() if r.get("status") == "ok"),
                  key=lambda r: r.get("rank", 0))
    for k, r in enumerate(rows):
        f = os.path.join(out, f"{r['id'][:12]}.json")
        mp, kind = _map_of(name, r, redo)
        if os.path.exists(f) and json.load(open(f)).get("map") == kind:
            continue   # a record on a stored map is redone once the pair has its v2.5 redo map
        RS.wait_load(r["id"])
        p, c = r["parent"], r["id"]
        cov = PL.jload(mp)
        res = {"id": c, "tag": tag, "map": kind, "map_path": os.path.relpath(mp, PL.BASE_WORK)}
        if not cov or (cov.get("__base__") or {}).get("commit") != p:
            res["error"] = f"no usable map at P ({kind})"
        else:
            tree = PL.make_tree(f"rs-{tag}", p)
            b1.use_targets(tree)
            for sc in ("S", "F"):
                if sc not in r or r[sc].get("timeout") or "tools" not in r[sc]:
                    continue
                b1.to_parent(tree, p)
                try:
                    if sc == "S":
                        b1.apply_source(tree, p, c)
                        edited = []
                    else:
                        b1.apply_full(tree, p, c)
                        edited = [f2 for _, f2 in b1._changed(tree, p, c) if I._is_test_path(f2) and f2.endswith(".py")]
                    res[sc] = {**_sel(tree, cov), "edited_test_files": edited}
                except Exception as e:  # noqa: BLE001
                    res[sc] = {"error": repr(e)[:300]}
            b1.to_parent(tree, p)
        PL.jdump(res, f)
        print(time.strftime("%H:%M:%S"), name, tag, f"[{k + 1}/{len(rows)}] {c[:10]} {kind}",
              {sc: (res[sc].get("n_raw"), res[sc].get("secs")) for sc in ("S", "F") if sc in res} or res.get("error"),
              flush=True)


def select_b1b(tag):
    RS._sel = lambda tree, cov, universe: _sel(tree, cov)
    RS.select_b1b(tag)


def nochange(tag, name):
    import gaps_eval as G
    orig = b1.rows
    b1.rows = lambda n=None, any_version=False: orig(n, any_version=True)
    try:
        return G.nochange(tag, name)
    finally:
        b1.rows = orig


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "select" and a[2] == "b1":
        select_b1(a[1], a[3])
    elif a[0] == "select" and a[2] == "b1b":
        select_b1b(a[1])
    elif a[0] == "nochange":
        nochange(a[1], a[2])
    elif a[0] == "write":
        import v251_write
        v251_write.write()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
