"""(user, 2026-12-17) Track C's identity check fails on pylint: with every switch off, v2.6 selects 2-8 more tests than
the stored v2.5.1 selection (B1 10 scenario rows, B1b 18). Read-only investigation of one pair: is it (a) fix code
active with its switch off, (b) the stored v2.5.1 rows made from other inputs than Track C's run, or (c) a selection
that is not deterministic on pylint?

The pair's tree is built as Track C builds it (v26_eval.select_b1 / select_b1b) in a tree of its own ("v26id"), on the
same stored map and interpreter. The selection with PROVISO_FIX="" runs RUNS times (default 2), each with cold
import-time caches (the tree's cache files removed first), then once more warm (the caches the last run left). The
code is the checkout this script runs from (its src/): run it from ~/proviso-dev (src = proviso-v2.5.1, 6de5486) and
from ~/devmap-v26 (src = the v26 round); src_state() names it in the output. Nothing stored is written: the output
goes to OUT_JSON only.

Compared: each run's raw selection with the stored v2.5.1 one and with Track C's off record; the runs with each other;
`why` (the reason, changed functions, import-time values changed, snapshot-off files) between the runs; and for each
test selected beyond the stored set, the changed functions and import-time keys its map entry names.

  python v26_identity.py b1 PROJECT ID12 SC OUT_JSON
  python v26_identity.py b1b INSTANCE OUT_JSON
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v26_eval as V  # noqa: E402

RUNS = int(os.environ.get("RUNS", "2"))
WHY_KEYS = ("reason", "import_state_changed", "snapshot_off_files", "new_source_files", "deleted_source_files",
            "changed_functions", "files", "import_state_n")


def cold(tree):
    from dc_engine import impact as I
    st = os.path.join(tree, I.STATE_DIR)
    gone = []
    for f in V.CACHE_FILES:
        p = os.path.join(st, f)
        if os.path.exists(p):
            os.remove(p)
            gone.append(f)
    return gone


_CAP = {}


def _capture():
    """(user, 2026-12-18) The early full-suite shortcut's figure, in every run (fired or not): the map's per-test times
    (_DepView.tests[n]["time"]) of the tests that reach the edited functions (the changed functions less docstring-only
    and formatting-only edits), over all tests' times, as impact._selection computes it. Taken from outside src: the
    _DepView the call builds and _docstring_only_edits' input and output are kept, and the figure recomputed from them
    with the same formula. Nothing in the selection changes."""
    from dc_engine import impact as I
    if getattr(I, "_v26id_wrapped", False):
        return
    D0, d0 = I._DepView, I._docstring_only_edits

    class DepView(D0):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            _CAP["dep"] = self

    def doc_only(root, funcs):
        out = d0(root, funcs)
        _CAP["funcs_in"], _CAP["doc_fmt"] = set(funcs), out
        return out
    I._DepView, I._docstring_only_edits, I._v26id_wrapped = DepView, doc_only, True


def early_share():
    from dc_engine import impact as I
    dep, fin = _CAP.get("dep"), _CAP.get("funcs_in")
    if dep is None or fin is None:
        return {"computed": False, "why": "the call did not reach the shortcut's step (no edited functions or an "
                                          "earlier return)"}
    doc, fmt = _CAP.get("doc_fmt") or (set(), set())
    funcs = set(fin) - set(doc) - set(fmt)
    times = {n: (v.get("time") or 0) for n, v in dep.tests.items()}
    total = sum(times.values())
    reach = [n for n in times if funcs and dep.reaches(n, funcs, "funcs")]
    reached = sum(times[n] for n in reach)
    zero = sum(1 for v in times.values() if not v)
    return {"computed": True, "threshold": I.EARLY_FULL_SHARE, "share": round(reached / total, 6) if total else None,
            "share_pct": round(100 * reached / total, 3) if total else None, "fires": bool(
                funcs and total > 0 and reached / total >= I.EARLY_FULL_SHARE),
            "reached_s": round(reached, 4), "total_s": round(total, 4), "tests": len(times), "tests_reaching": len(reach),
            "tests_with_no_time": zero, "edited_functions": len(funcs), "changed_functions_in": len(fin),
            "doc_only": len(doc), "format_only": len(fmt), "edited": sorted(map(list, funcs))[:40]}


def one_run(tree, cov, py, label, cold_first):
    from dc_engine import impact as I
    removed = cold(tree) if cold_first else []
    if os.environ.get("V26ID_SHARE") == "1":
        _capture()
        _CAP.clear()
    with V.fixes(""):
        t = time.time()
        sel, why = I.selection(tree, cov, py)
        secs = round(time.time() - t, 2)
    w = {k: why[k] for k in WHY_KEYS if k in why}
    out = {"label": label, "cold": cold_first, "cache_files_removed": removed, "secs": secs,
           "raw": None if sel is None else sorted(sel), "n_raw": None if sel is None else len(sel), "why": w}
    if os.environ.get("V26ID_SHARE") == "1":
        out["early_share"] = early_share()
    return out


def explain_extra(cov, tests, why):
    """For each test: the changed functions and import-time keys (module part) its map entry mentions."""
    fns = [str(f) for f in (why.get("changed_functions") or [])]
    keys = [str(k) for k in (why.get("import_state_changed") or [])]
    out = {}
    for t in tests:
        ent = json.dumps(cov.get(t, cov.get(t.split("::", 1)[0], "")), default=str)
        out[t] = {"in_map": t in cov,
                  "changed_functions": [f for f in fns if f.split(":")[-1].split(".")[-1] in ent][:20],
                  "import_keys": [k for k in keys if k.split(":")[0] in ent][:20]}
    return out


def compare(res, cov):
    stored = res.get("stored_raw")
    tc = res.get("track_c_off_raw")
    st = set(stored) if isinstance(stored, list) else None
    for r in res["runs"]:
        s = set(r["raw"] or [])
        r["vs_stored"] = None if st is None else {"extra": sorted(s - st), "missing": sorted(st - s)}
        r["equal_stored"] = st is not None and s == st
        r["equal_track_c"] = tc is not None and sorted(s) == sorted(tc)
    raws = [tuple(r["raw"] or []) for r in res["runs"]]
    res["runs_equal_each_other"] = len(set(raws)) == 1
    whys = [json.dumps(r["why"], sort_keys=True, default=str) for r in res["runs"]]
    res["why_equal_each_other"] = len(set(whys)) == 1
    if st is not None:
        extra = sorted(set().union(*[set(r["raw"] or []) for r in res["runs"]]) - st)
        res["extra_over_stored"] = explain_extra(cov, extra, res["runs"][0]["why"])
        res["missing_from_runs"] = sorted(st - set().union(*[set(r["raw"] or []) for r in res["runs"]]))
    if tc is not None and st is not None:
        res["track_c_vs_stored"] = {"extra": sorted(set(tc) - st), "missing": sorted(st - set(tc))}


def runs_on(tree, cov, py):
    out = [one_run(tree, cov, py, f"cold {k + 1}", True) for k in range(RUNS)]
    out.append(one_run(tree, cov, py, "warm", False))
    return out


def b1(project, idp, sc, out):
    import abl251 as A
    import b1 as B1
    import pipeline as PL
    B1.use(project)
    PL.PY = V.b1_python(project)
    r = next(r for r in A.v251_rows(project).values() if r["id"].startswith(idp))
    p, c = r["parent"], r["id"]
    mp, kind = A.map_of(PL.WORK, project, r)
    tree = PL.make_tree("v26id", p)
    B1.use_targets(tree)
    B1.to_parent(tree, p)
    if sc == "S":
        B1.apply_source(tree, p, c)
    else:
        B1.apply_full(tree, p, c)
    cov = PL.jload(mp)
    sel_file = (r[sc].get("selections") or {}).get("file")
    tc = V.jl(os.path.join(V.work_out(), "b1", project, f"{c[:12]}.json")) or {}
    res = {"bench": "B1", "project": project, "id": c, "parent": p, "scenario": sc, "map": os.path.relpath(mp, PL.BASE_WORK),
           "map_kind": kind, "map_mtime": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(mp))),
           "python": PL.PY, "stored_entry": {k: r[sc]["tools"]["proviso"].get(k) for k in
                                             ("selected", "time_share", "missed_visible", "proviso", "version")},
           "stored_row_proviso": r.get("proviso"), "stored_selection_file": sel_file,
           "stored_raw": V.stored_raw(sel_file), "track_c_off_raw": ((tc.get(sc) or {}).get("off") or {}).get("raw"),
           "track_c_at": tc.get("at"), **V.src_state(), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        res["runs"] = runs_on(tree, cov, PL.PY)
    finally:
        B1.to_parent(tree, p)
    compare(res, cov)
    json.dump(res, open(out, "w"), indent=1, default=str)
    summary(res)


def b1b(inst, out):
    import b1 as B1
    import b1b as B
    import pipeline as PL
    import rescore_v232 as RS
    import swe_probe as P
    import valuerts_only as VO
    meta, envs = P.load_instances(), B.envs_ok()
    r = next(r for r in V.b1b_rows() if r["id"] == inst)
    x = meta[inst]
    B.configure(r["repo"], envs[(r["repo"], r["version"])])
    sel_file = (r["R"].get("selections") or {}).get("file")
    sf = os.path.join(PL.BASE_WORK, sel_file or "-")
    mp = os.path.join(os.path.dirname(sf), "covmap.json")
    tree = os.path.join(PL.WORK, "trees", "v26id")
    want = ((V.jl(mp) or {}).get("__base__") or {}).get("commit", "")
    fc = RS._fetch_commit(tree, P.repo_clone(r["repo"]), want)
    VO._b1b_targets(tree)
    install_files = VO._b1b_install_files(tree, r["repo"], fc)
    B.keep_generated(tree)
    B.reverse(tree, fc, B.source_part(x["patch"]))
    cov = PL.jload(mp)
    tc = V.jl(os.path.join(V.work_out(), "b1b", f"{inst}.json")) or {}
    res = {"bench": "B1b", "id": inst, "repo": r["repo"], "fixed_commit": fc, "map": os.path.relpath(mp, PL.BASE_WORK),
           "map_mtime": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(mp))), "python": PL.PY,
           "install_files": install_files,
           "stored_entry": {k: r["R"]["tools"]["proviso"].get(k) for k in ("selected", "time_share", "missed_visible")},
           "stored_selection_file": sel_file, "stored_raw": V.stored_raw(sel_file),
           "track_c_off_raw": ((tc.get("R") or {}).get("off") or {}).get("raw"), "track_c_at": tc.get("at"),
           **V.src_state(), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        res["runs"] = runs_on(tree, cov, PL.PY)
    finally:
        B1.to_parent(tree, fc)
    compare(res, cov)
    json.dump(res, open(out, "w"), indent=1, default=str)
    summary(res)


def summary(res):
    print("src", res.get("src_head"), "dirty", res.get("src_dirty"), "stored n",
          None if not isinstance(res.get("stored_raw"), list) else len(res["stored_raw"]),
          "track C off n", None if res.get("track_c_off_raw") is None else len(res["track_c_off_raw"]))
    for r in res["runs"]:
        if r.get("early_share"):
            e = r["early_share"]
            print(" ", r["label"], "early share", e.get("share_pct"), "% fires", e.get("fires"), "reached",
                  e.get("reached_s"), "of", e.get("total_s"), "s; edited functions", e.get("edited_functions"))
        print(" ", r["label"], "n", r["n_raw"], "= stored", r["equal_stored"], "= track C", r["equal_track_c"],
              "extra", (r["vs_stored"] or {}).get("extra", [])[:10], "missing", (r["vs_stored"] or {}).get("missing", [])[:10])
    print("  runs equal each other", res["runs_equal_each_other"], "why equal", res["why_equal_each_other"])
    print("  track C vs stored", res.get("track_c_vs_stored"))
    for t, e in (res.get("extra_over_stored") or {}).items():
        print("  extra", t, e)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "b1":
        b1(a[1], a[2], a[3], a[4])
    elif a[0] == "b1b":
        b1b(a[1], a[2])
    else:
        sys.exit(__doc__)
