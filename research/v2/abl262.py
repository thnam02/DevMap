"""abl262.py (user, 2026-12-23): the RQ2 ablation with the final tool proviso-v2.6.2: each part, import-time fix and
fallback switched off in turn, selection only, from the stored recordings (stored maps, base outcomes, confirmed
failures; no test run, no recording), on B1 (scenarios S and F), B1b (R) and B3 (A).

The variants are abl251.py's (the stored v2.5.1 ablation, results/b1/ABLATION_V251.md), each with v2.6.2's default
fixes on, plus what v2.6 added:
  abl251's       snapshot, files, nameindex, fallbacks (config+data+syntax+newfiles together), nofixattr, traditional,
                 testimports, clsnames, helpernames, volatile, dyndoc
  each fallback  fb-config, fb-data, fb-syntax, fb-newfiles (PROVISO_OFF=<one>)
  each v2.6 fix  F1, F3, F5 (PROVISO_FIX=default,-Fn); F6 is the map loader (equal maps by construction: Track C) and
                 F2 is off by default (order-in-file, opt-in): neither is a variant
  v26fixes       every v2.6 fix off (PROVISO_FIX=""): v2.5.1's rule; also the check against the stored v2.5.1 entry
`all on` (tool "proviso") is v2.6.2 as released (PROVISO_FIX unset). Its check is against Track E's v2.6.0 default row
of the item (rerun-v2.6.0/rows.jsonl: v2.6.2's selection code equals v2.6.0's), and v26fixes is checked against the
stored v2.5.1 entry as Track E checked it.

Items, trees and scoring are Track E's (v26_rerun.py, through v262_rerun.setup): the same rows (B1 abl251.v251_rows,
B1b the v2.5.1 rows, B3 the reproduced rows), maps, trees (named abl262 here, deleted when the item's record is
written), universes, SafeR reference (every switch off), b1.score and the visible rule. One selection per variant. The
base-snapshot caches (v26_eval.Caches) are shared by the variants that take the snapshot the all-on way and kept apart
for those that change it (volatile, dyndoc, F1, F3, v26fixes), so each of those takes its snapshots anew, as abl251
did for volatile and dyndoc.

Records (one per item, appended; abl251's layout, scenario keys S/F, R or A):
  B1  results/b1/<project>/ablation-v2.6.2.jsonl   B1b results/b1b/ablation-v2.6.2.jsonl   B3 results/b3/ablation-v2.6.2.jsonl

  abl262.py b1 PROJECT | b1b [REPO] | b3 [REPO]     run (resumes: items with a record are skipped)
  abl262.py status                                  records against items
  abl262.py write                                   results/ABLATION_V262.md (old v2.5.1 figures beside, B1)"""
from __future__ import annotations

import contextlib
import glob
import json
import os
import re
import statistics
import sys
import time

import v262_rerun as G   # sets sys.path (the tag's src first) and the gate
from dc_engine import impact as I  # noqa: E402

R, V, PL = G.R, G.V, G.PL
RES = R.RES
TAGV = "v2.6.2"
B1_ORDER = ["pvlib", "pygments", "loguru", "datasette", "sqlglot", "pylint", "seaborn", "sympy", "sphinx", "xarray",
            "dask", "sqlalchemy"]
V251 = [("snapshot", {"PROVISO_OFF": "snapshot"}), ("files", {"PROVISO_OFF": "files"}),
        ("nameindex", {"PROVISO_OFF": "callers,bindings"}),
        ("fallbacks", {"PROVISO_OFF": "config,data,syntax,newfiles"}), ("nofixattr", {}),
        ("traditional", {"PROVISO_MODE": "traditional"}),
        ("testimports", {"PROVISO_OFF": "testimports"}), ("clsnames", {"PROVISO_OFF": "clsnames"}),
        ("helpernames", {"PROVISO_OFF": "helpernames"}),
        ("volatile", {"PROVISO_OFF": "volatile"}), ("dyndoc", {"PROVISO_OFF": "dyndoc"})]
NEW = [("fb-config", {"PROVISO_OFF": "config"}), ("fb-data", {"PROVISO_OFF": "data"}),
       ("fb-syntax", {"PROVISO_OFF": "syntax"}), ("fb-newfiles", {"PROVISO_OFF": "newfiles"}),
       ("F1", {"PROVISO_FIX": "default,-F1"}), ("F3", {"PROVISO_FIX": "default,-F3"}),
       ("F5", {"PROVISO_FIX": "default,-F5"}), ("v26fixes", {"PROVISO_FIX": ""})]
VARIANTS = [("proviso", {})] + V251 + NEW
OWN_SNAPSHOT = {"volatile", "dyndoc", "F1", "F3", "v26fixes"}   # cache key of their own: they change the snapshot
WHAT = {"snapshot": "import-time snapshot", "files": "per-test file records", "nameindex": "name index (callers, bindings)",
        "fallbacks": "fallbacks (config, data, syntax, new files)", "nofixattr": "fixture attribution (map emulated)",
        "traditional": "traditional rule (PROVISO_MODE=traditional)", "volatile": "run-varying values (v2.5)",
        "dyndoc": "docstrings made at import (v2.5)", "testimports": "test-side imports (v2.5)",
        "clsnames": "class names a test names (v2.5)", "helpernames": "test helper's own names (v2.5.1)",
        "fb-config": "fallback: pytest config change (v2.6.2 table only)",
        "fb-data": "fallback: data files (v2.6.2 table only)", "fb-syntax": "fallback: unparsable change (v2.6.2 table only)",
        "fb-newfiles": "fallback: new/removed source files (v2.6.2 table only)",
        "F1": "F1 base copy with top-level files (v2.6)", "F3": "F3 module dunders compared (v2.6)",
        "F5": "F5 test-side import names resolved (v2.6)", "v26fixes": "every v2.6 fix (= v2.5.1's rule)"}
KEYS = ("PROVISO_FIX", "PROVISO_OFF", "PROVISO_MODE")


@contextlib.contextmanager
def env_all(env):
    old = {k: os.environ.get(k) for k in KEYS}
    for k in KEYS:
        os.environ.pop(k, None)
    for k, v in env.items():
        if v is not None:
            os.environ[k] = v
    try:
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def out_path(bench, proj):
    return {"b1": os.path.join(RES, "b1", proj or "-", f"ablation-{TAGV}.jsonl"),
            "b1b": os.path.join(RES, "b1b", f"ablation-{TAGV}.jsonl"),
            "b3": os.path.join(RES, "b3", f"ablation-{TAGV}.jsonl")}[bench]


def records(bench, proj):
    return {r["id"]: r for r in V.rows_of([out_path(bench, proj)])}


def done_ids(bench, proj):
    return {i for i, r in records(bench, proj).items() if "error" not in r or r.get("timed_out")}   # timed out (2 h item limit, ABLATION_V262_PLAN.md): done, no second try


_E = {}


def track_e_entry(bench, proj, rid, sc):
    """Track E's v2.6.0 default entry of the item's scenario (rerun-v2.6.0/rows.jsonl), or None."""
    k = (bench, proj)
    if k not in _E:
        _E[k] = {r["id"]: r for r in V.rows_of([os.path.join(R.rows_dir(bench, proj, "rerun-v2.6.0"), "rows.jsonl")])}
    r = _E[k].get(rid)
    return ((r or {}).get(sc) or {}).get("tools", {}).get("proviso")


def redo(tree, cov, ctx, caches, rel):
    """{variant: entry} for one scenario, and the checks (v26fixes against the stored v2.5.1 entry, as Track E)."""
    import b1
    import b1_ablate_rows as AB
    import visible
    U, missing = b1.universe_at(cov, ctx.base, PL.failing(ctx.base), ctx.udef)
    cov, renamed = R.retree(cov, U, ctx.redo)
    if renamed:
        missing = sorted(set(U) - set(I.tests_of(cov)))
    caches.use("v26fixes")
    with env_all({"PROVISO_FIX": ""}):
        ref, _ = b1.affected(tree, cov, U)
    cov_nofix = None
    out, raws = {}, {}
    for v, env in VARIANTS:
        caches.use(v if v in OWN_SNAPSHOT else "on")
        if v == "nofixattr" and cov_nofix is None:
            cov_nofix = AB.no_fixture_attribution(cov)
        with env_all(env):
            t = time.time()
            sel, why = I.selection(tree, cov_nofix if v == "nofixattr" else cov, PL.PY)
            secs = round(time.time() - t, 2)
        raw = None if sel is None else sorted(sel)
        S = set(U) if sel is None else set(PL.within(sel, U)) | set(missing)
        extra = {"full": sel is None, "selection_s": secs, "reason": why.get("reason")}
        e = b1.score({"proviso": S}, {"proviso": extra}, set(U), ctx.plain, ctx.truth, ref, ctx.edited)["proviso"]
        vs = {"tools": {"proviso": e}}
        visible.annotate_sc(vs, lambda t_, raw=raw: {"proviso": raw})
        if ctx.session:
            e["missed_visible"] = [] if e.get("selected") else list(e.get("missed") or [])
        if R.NOT_IN_HISTORY in str(why.get("reason") or ""):
            e = {"not_valid": f"refused: {why.get('reason')}"}
        out["proviso" if v == "proviso" else f"proviso-{v}"] = e
        raws[v] = raw
    caches.done()
    st, c = ctx.stored, out["proviso-v26fixes"]
    diff = {k: [c.get(k), st.get(k)] for k in R.REPRO if k in st and c.get(k) != st.get(k)}
    for k in ("missed", "missed_visible"):
        if k in st and sorted(c.get(k) or []) != sorted(st.get(k) or []):
            diff[k] = [len(c.get(k) or []), len(st.get(k) or [])]
    sr = ctx.stored_sel
    raw_equal = None if sr == "missing" else (raws["v26fixes"] == (None if sr is None else sorted(sr)))
    check = {"v251_equal": not diff and raw_equal is not False, "v251_raw_equal": raw_equal, "v251_differs": diff,
             "universe": len(U), "map_missing": len(missing), "renamed_tree_paths": renamed}
    return out, check


def new_rows(row, scens, res, checks, rel, src, meta, bench, proj, b3_universe=None):
    rec = {"id": row["id"], **{k: row[k] for k in ("parent", "repo", "instance", "rank") if k in row},
           "map": meta.get("map"), **({"map_kind": meta["map_kind"]} if meta.get("map_kind") else {}),
           "of_row": meta.get("of_row"), "scenarios": list(scens),
           "proviso": {"version": G.VERSION, "commit": src.get("commit"), "tag": G.TAG, "src_dirty": False},
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "universe": max((checks[sc]["universe"] for sc in scens), default=None),
           "timing_unusable": R.TIMING_NOTE}
    for k in ("included", "inclusion", "collect_failure", "reproduced"):
        if k in row:
            rec[k] = row[k]
    for sc in scens:
        rec[sc] = res[sc]
        mine, te = res[sc]["proviso"], track_e_entry(bench, proj, row["id"], sc)
        ch = dict(checks[sc])
        ch.update({"selected": mine.get("selected"), "missed": len(mine.get("missed") or []),
                   "row_selected": None if te is None else te.get("selected"),
                   "row_missed": None if te is None else len(te.get("missed") or []),
                   "same": None if te is None else (mine.get("selected") == te.get("selected")
                                                    and mine.get("missed") == te.get("missed"))})
        rec.setdefault("check", {})[sc] = ch
    if bench == "b3":
        import b3 as B3
        A = row["A"]
        rec["b3"] = {}
        for k, e in res["A"].items():
            try:
                rec["b3"][k] = B3.summary({"failing": A.get("failing"), "visible_rule": A.get("visible_rule"),
                                           "tools": {"proviso": e}}, row.get("universe_s"), b3_universe).get("proviso")
            except Exception as x:  # noqa: BLE001  (a refused selection has no summary)
                rec["b3"][k] = {"error": repr(x)[:200]}
    return {"ablation": rec}


def append_row(bench, proj, conf_dir, rec):
    p = out_path(bench, proj)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    G.after_row()


def _summary(res, checks, scens):
    """(2026-12-25) The progress line after each item. v26_rerun._summary names Track E's selections ("check" and its
    configurations), which an ablation item's results do not have: it raised KeyError 'check' after the item's record
    was written, so each run ended after one item. Here: per scenario the number of variants selected and the all-on
    check."""
    out = {}
    for sc in scens:
        r = res.get(sc) if isinstance(res, dict) else None
        c = (checks or {}).get(sc) if isinstance(checks, dict) else None
        out[sc] = {"variants": len(r) if isinstance(r, dict) else None,
                   "check": (c or {}).get("same", (c or {}).get("equal")) if isinstance(c, dict) else None}
    return out


def setup():
    G.setup([("ablation", "ablation-v2.6.2")], "abl262", "abl262side")
    R.redo, R.new_rows, R.append_row, R.done_ids = redo, new_rows, append_row, done_ids
    R._summary = _summary


def status():
    import abl251 as A
    for p in B1_ORDER:
        print(f"b1 {p:12} {len(done_ids('b1', p)):4} of {len(A.v251_rows(p))}")
    print(f"b1b {'':11} {len(done_ids('b1b', None)):4} of {len(R.b1b_rows())}")
    print(f"b3 {'':12} {len(done_ids('b3', None)):4} of {len(R.b3_rows())}")


# ------------------------------------------------------------------------------------------------- report

def _cell(recs, sc, key, kind, proj_of):
    ents = [(x[sc][key], x["universe"], x["id"], proj_of(x)) for x in recs
            if sc in x and key in x[sc] and x.get("universe") and "not_valid" not in x[sc][key]]
    if not ents:
        return None
    import orderdep as OD
    wo = []
    for e, _, i, p in ents:
        try:
            wo.append(OD.missed_wo(kind, p, i, e.get("missed")))
        except Exception:  # noqa: BLE001
            wo.append(e.get("missed") or [])
    return {"n": len(ents), "pct_tests": statistics.median(100 * e["selected"] / u for e, u, _, _ in ents),
            "pct_time": statistics.median(100 * e.get("time_share", 0) for e, _, _, _ in ents),
            "full": sum(1 for e, u, _, _ in ents if e.get("full") or e["selected"] >= u),
            "pairs_missed": sum(1 for e, _, _, _ in ents if e.get("missed")),
            "tests_missed": sum(len(e.get("missed") or []) for e, _, _, _ in ents),
            "pairs_missed_wo": sum(1 for m in wo if m), "tests_missed_wo": sum(len(m) for m in wo),
            "pairs_missed_vis": sum(1 for e, _, _, _ in ents if e.get("missed_visible")),
            "tests_missed_vis": sum(len(e.get("missed_visible") or []) for e, _, _, _ in ents)}


def _cells(recs, scs, key, kind, proj_of):
    cs = {sc: _cell(recs, sc, key, kind, proj_of) for sc in scs}
    if not any(cs.values()):
        return None
    f = lambda c, k: "-" if not c else f"{c[k]:.1f}"
    s = lambda k: sum(c[k] for c in cs.values() if c)
    out = {}
    for sc in scs:
        out[f"{sc} % tests"] = f(cs[sc], "pct_tests")
        out[f"{sc} % time"] = f(cs[sc], "pct_time")
    out["Full suite"] = " / ".join(str(cs[sc]["full"]) if cs[sc] else "-" for sc in scs)
    out["Missed, visible rule"] = f"{s('pairs_missed_vis')} / {s('tests_missed_vis')}"
    out["Missed"] = f"{s('pairs_missed')} / {s('tests_missed')}"
    out["Missed, order-dependent excluded"] = f"{s('pairs_missed_wo')} / {s('tests_missed_wo')}"
    return out


def _old_b1(name):
    """The stored v2.5.1 ablation of a B1 project, as abl251 reports it (its records, same cell rule)."""
    import abl251 as A
    recs = [x for x in A._records(name).values() if "error" not in x]
    return recs


def write():
    if os.environ.get("ABL262_FINAL") != "1":   # (user, 2026-12-25) only abl262_finish.py writes the report
        print("not written: the report is written only by abl262_finish.py, once every lane has finished and "
              "the B1b merge check has passed")
        return
    import abl251 as A
    L = ["# RQ2 ablation on v2.6.2 (proviso-v2.6.2, the final tool)", "",
         "Rule: misses are reported under the visible rule first (`Missed, visible rule`: failing tests missed whose "
         "failure the selection would not show), the original count beside (`Missed`).", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/abl262.py`. Selection only, from "
         "the stored recordings (the maps, base outcomes and confirmed failures Track E used; no test run, no "
         "recording), on each row's universe, one part off at a time, every other part as released (v2.6.2's default "
         "fixes F1, F3, F5, F6 on). `all on` is v2.6.2 itself; its check is against Track E's v2.6.0 default row "
         "(v2.6.2's selection code equals v2.6.0's), and `every v2.6 fix off` is checked against the stored v2.5.1 "
         "entry. Per scenario: median % of tests and % of test time selected; Full suite: scenario-items that select "
         "every test (per scenario); Missed: scenario-items with a missed failing test / failing tests missed (all "
         "scenarios together). B1: in each cell `new (old)`, old = the stored v2.5.1 ablation "
         "(results/b1/ABLATION_V251.md, abl251.py); B1b and B3 have no stored ablation. Rows marked `(v2.6.2 table "
         "only)` are variants the stored ablation did not have.", ""]
    if os.environ.get("ABL262_HEADER"):
        L[1:1] = ["", open(os.environ["ABL262_HEADER"]).read().strip()]
    changes = []
    cols = None

    def table(title, recs, scs, kind, proj_of, old=None, n_rows=None, extra=()):
        nonlocal cols
        L.extend([f"## {title}", ""] + list(extra))
        if not recs:
            L.extend(["Not run" + (f" ({n_rows} items)." if n_rows is not None else "."), ""])
            return
        chk = [x["check"][sc].get("same") for x in recs for sc in x.get("check", {})]
        v251 = [x["check"][sc].get("v251_equal") for x in recs for sc in x.get("check", {})]
        L.append(f"{len(recs)} of {n_rows} items. All on reproduces Track E's v2.6.0 selection in "
                 f"{sum(1 for c in chk if c)} of {len(chk)} scenario-items ({sum(1 for c in chk if c is None)} without "
                 f"a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in {sum(1 for c in v251 if c)} "
                 f"of {len(v251)}." + (f" Old: {len(old)} pairs." if old is not None else ""))
        L.append("")
        hdr = None
        for v, _ in VARIANTS:
            key = "proviso" if v == "proviso" else f"proviso-{v}"
            new = _cells(recs, scs, key, kind, proj_of)
            if not new:
                continue
            o = _cells(old, scs, key, kind, proj_of) if old else None
            if hdr is None:
                hdr = list(new)
                L.append("| Variant (off) | " + " | ".join(hdr) + " |")
                L.append("|---" * (len(hdr) + 1) + "|")
            cells = []
            for k in hdr:
                if o and k in o and k != "Missed, visible rule":
                    cells.append(f"{new[k]} ({o[k]})")
                    if new[k] != o[k]:
                        changes.append(f"{title}, {'all on' if v == 'proviso' else WHAT[v]}: {k} {o[k]} -> {new[k]}")
                else:
                    cells.append(new[k])
            L.append(f"| {'all on' if v == 'proviso' else WHAT[v]} | " + " | ".join(cells) + " |")
        L.append("")

    for name in B1_ORDER:
        recs = [x for x in records("b1", name).values() if "error" not in x]
        old = _old_b1(name)
        table(f"B1 {name}", recs, ["S", "F"], "b1", lambda x, n=name: n, old=old or None,
              n_rows=len(A.v251_rows(name)))
    for bench, sc, rows_fn in (("b1b", "R", R.b1b_rows), ("b3", "A", R.b3_rows)):
        rows = rows_fn()
        recs = [x for x in records(bench, None).values() if "error" not in x]
        table(f"{bench.upper()} (all repositories)", recs, [sc], bench, lambda x: x.get("repo"), n_rows=len(rows))
        for repo in sorted({r["repo"] for _, r in rows.values()}):
            rr = [x for x in recs if x.get("repo") == repo]
            table(f"{bench.upper()} {repo}", rr, [sc], bench, lambda x: x.get("repo"),
                  n_rows=sum(1 for _, r in rows.values() if r["repo"] == repo))
    import abl262_finish as FIN
    L += FIN.coverage_lines()
    L += ["## What changed against the stored v2.5.1 ablation (B1, every cell that differs)", ""]
    L += [f"- {c}" for c in changes] or ["- nothing"]
    L.append("")
    out = os.path.join(RES, "ABLATION_V262.md")
    open(out + ".new", "w").write("\n".join(L) + "\n")
    os.replace(out + ".new", out)
    print(out)


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "status":
        status()
    elif a[0] == "write":
        write()
    elif a[0] in ("b1", "b1b", "b3"):
        setup()
        split = a == ["b1b"]
        if split:   # B1b split by repository (abl262_part.py): claimed repositories are a part lane's, not this lane's
            import abl262_part as P
            claims = P.claimed()
            if claims:
                own = R.done_ids
                skip = {k for k, v in R.b1b_rows().items() if v[1]["repo"] in claims}
                R.done_ids = lambda bench, proj: own(bench, proj) | (skip if bench == "b1b" else set())
                print(f"b1b: repositories claimed by part lanes, skipped here: {claims}", flush=True)
        sys.argv = [sys.argv[0]] + a
        import abl262_b3split as B3S
        if a == ["b3"] and os.path.exists(B3S.QUEUE):   # B3 split by sympy instance (ABLATION_V262_PLAN.md section 6)
            B3S.main_lane(R)
        else:
            R.main()
        if split and claims:   # then every part's end, and the merge into this lane's file
            P.wait_parts()
            P.merge()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
