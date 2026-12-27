"""share_scan.py (user, 2026-12-18): the 90% early full-suite shortcut's figure for ValueRTS v2.5.1 on every stored
row of B1 (development projects, v2.5.1 rows), B1b (counted instances) and B3 (every counted case, not Track C's
sample), to count the rows within 2 points of the threshold on either side. Read-only: nothing stored is changed.

Run from the regeneration root (~/proviso-work/v2/regen-root/research/v2, src = tag proviso-v2.5.1). Each row's tree
is built exactly as Track C (v26_eval.py) builds it (same functions, a tree of its own: trees/shs), with the same
map; impact.selection runs with every switch off and is stopped right after the shortcut's figure is computed
(before the import-time snapshot): impact._selection builds _DepView(map), then the edited functions, then removes
docstring-only and formatting-only edits (_docstring_only_edits); the figure is the map's per-test times of the tests
that reach the remaining edited functions over all tests' times (the same formula). A row whose selection returns
before that step (no edited functions reach it, the map's commit not in the tree's history, a configuration change)
is recorded with the tool's reason and has no figure.

  share_scan.py run b1 PROJECT | run b1b REPO | run b3 REPO  -> <PROVISO_WORK>/share_scan/<bench>/...json
  share_scan.py report                                         -> results/audit/share_scan.json and .md
"""
from __future__ import annotations

import collections
import glob
import json
import os
import shutil
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SRC = open(os.path.join(HERE, "v26_eval.py")).read()
for a, b, n in (('PL.make_tree("v26", p)', 'PL.make_tree("shs", p)', 1),
                ('os.path.join(PL.WORK, "trees", "v26")', 'os.path.join(PL.WORK, "trees", "shs")', 2)):
    assert SRC.count(a) == n, (a, SRC.count(a))
    SRC = SRC.replace(a, b)
V = types.ModuleType("v26_eval_shs")
V.__file__ = os.path.join(HERE, "v26_eval.py")
exec(compile(SRC, V.__file__, "exec"), V.__dict__)

import pipeline as PL   # noqa: E402
from dc_engine import impact as I   # noqa: E402

OUT = os.path.join(PL.BASE_WORK, "share_scan")
V.work_out = lambda: OUT
V.OUTR = OUT
V.CONFIGS = [("off", "")]


class _Stop(Exception):
    pass


CAP: dict = {}
_D0, _d0 = I._DepView, I._docstring_only_edits


class _DepView(_D0):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        CAP["dep"] = self


def _doc_only(root, funcs):
    doc, fmt = _d0(root, funcs)
    f = set(funcs) - set(doc) - set(fmt)
    dep = CAP["dep"]
    times = {n: (v.get("time") or 0) for n, v in dep.tests.items()}
    tot = sum(times.values())
    reach = [n for n in times if f and dep.reaches(n, f, "funcs")]
    rs = sum(times[n] for n in reach)
    CAP["fig"] = {"share_pct": round(100 * rs / tot, 3) if tot else None, "reached_s": round(rs, 3),
                  "total_s": round(tot, 3), "tests": len(times), "tests_reaching": len(reach),
                  "edited_functions": len(f), "doc_only": len(doc), "format_only": len(fmt),
                  "fires": bool(f and tot > 0 and rs / tot >= I.EARLY_FULL_SHARE)}
    raise _Stop


I._DepView, I._docstring_only_edits = _DepView, _doc_only


def _select_all(tree, map_path, caches, python, score_of):
    CAP.clear()
    cov = PL.jload(map_path)
    with V.fixes(""):
        try:
            sel, why = I.selection(tree, cov, python)
            fig = {"computed": False, "reason": why.get("reason"), "n_raw": None if sel is None else len(sel)}
        except _Stop:
            fig = {"computed": True, **CAP["fig"]}
        except Exception as e:  # noqa: BLE001
            fig = {"computed": False, "error": repr(e)[:300]}
    del cov
    return {"off": {"share": fig, "score": None, "n_raw": fig.get("share_pct")}}


V.select_all = _select_all
_b1b_rows0 = V.b1b_rows


def _b1b_rows():
    """Track C's B1b rows (the v2.5.1 redo rows) plus B1b sympy's own v2.5.1 run (results/b1b/rows.w*.jsonl, format
    .../2.5.1), which the redo file does not hold."""
    own = [r for r in V.rows_of(glob.glob(os.path.join(V.RES, "b1b", "rows.w*.jsonl")))
           if r.get("repo") == "sympy__sympy" and str(r.get("format", "")).endswith("/2.5.1") and r.get("status") == "ok"
           and isinstance(r.get("R"), dict) and "tools" in r["R"]]
    base = _b1b_rows0()   # v26_eval reads B1b sympy's own rows itself from 2026-12-18: no row twice
    have = {r["id"] for r in base}
    return base + [r for r in own if r["id"] not in have]


V.b1b_rows = _b1b_rows


def _rm_tree():
    t = os.path.join(PL.WORK or "", "trees", "shs")
    if PL.WORK and os.path.isdir(t):
        shutil.rmtree(t, ignore_errors=True)


def run(bench, name):
    if bench == "b1":
        V.select_b1(name)
    elif bench == "b1b":
        V.select_b1b(name)
    elif bench == "b3":
        os.makedirs(OUT, exist_ok=True)
        ids = sorted(r["id"] for r in V.b3_rows() if r["repo"] == name)
        json.dump({"incomplete": ids, "complete_sample": [], "rule": "every counted B3 case of the repository"},
                  open(os.path.join(OUT, "b3_sample.json"), "w"))
        V.select_b3(name)
    _rm_tree()


def report():
    rows = []
    for f in sorted(glob.glob(os.path.join(OUT, "b1", "*", "*.json"))):
        x = json.load(open(f))
        for sc in ("S", "F"):
            if sc in x:
                rows.append(("B1", f.split("/")[-2], x["id"][:12] + " " + sc, ((x[sc].get("off") or {}).get("share"))
                             or {"computed": False, "error": x[sc].get("error")}))
    for b, key in (("b1b", "R"), ("b3", "A")):
        for f in sorted(glob.glob(os.path.join(OUT, b, "*.json"))):
            x = json.load(open(f))
            if "id" not in x:
                continue
            rows.append((b.upper().replace("B1B", "B1b"), x.get("repo"), x["id"],
                         ((x.get(key) or {}).get("off") or {}).get("share") or {"computed": False, "error": x.get("error")}))
    near = [r for r in rows if r[3].get("computed") and r[3].get("share_pct") is not None and abs(r[3]["share_pct"] - 90) <= 2]
    by = collections.Counter((b, p) for b, p, _, _ in near)
    tot = collections.Counter((b, p) for b, p, _, _ in rows)
    comp = collections.Counter((b, p) for b, p, _, s in rows if s.get("computed"))
    out = {"rule": "|figure - 90| <= 2 points (the figure: % of the map's test time in tests that reach the edited "
                   "functions, as impact._selection computes it; v2.5.1 code, every switch off)",
           "rows": len(rows), "computed": sum(comp.values()), "near": len(near),
           "by_project": {f"{b} {p}": {"rows": tot[(b, p)], "computed": comp[(b, p)], "near": by[(b, p)]}
                          for b, p in sorted(tot)},
           "near_rows": [{"bench": b, "project": p, "row": i, **s} for b, p, i, s in near],
           "not_computed": collections.Counter(str(s.get("reason") or s.get("error"))[:80] for _, _, _, s in rows
                                               if not s.get("computed")).most_common(20)}
    res = os.path.join(V.RES, "audit")
    json.dump(out, open(os.path.join(res, "share_scan.json"), "w"), indent=1)
    L = ["# The 90% shortcut's figure near the threshold (ValueRTS v2.5.1)", "",
         f"Written by `research/v2/share_scan.py` (read-only). {out['rule']}.", "",
         f"Rows {out['rows']}, figure computed {out['computed']}, within 2 points {out['near']}.", "",
         "| Bench | Project | Rows | Figure computed | Within 2 points |", "|---|---|---|---|---|"]
    L += [f"| {k.split(' ', 1)[0]} | {k.split(' ', 1)[1]} | {v['rows']} | {v['computed']} | {v['near']} |"
          for k, v in out["by_project"].items()]
    L += ["", "| Bench | Project | Row | Figure | Side | Edited functions |", "|---|---|---|---|---|---|"]
    L += [f"| {r['bench']} | {r['project']} | {r['row']} | {r['share_pct']:.3f}% | "
          f"{'full suite (shortcut fires)' if r['fires'] else 'selection'} | {r['edited_functions']} |"
          for r in sorted(out["near_rows"], key=lambda r: (r["bench"], r["project"], r["share_pct"]))]
    L += ["", "Rows without a figure (the selection returned before the shortcut's step), by reason:", ""]
    L += [f"- {n}: {k}" for k, n in out["not_computed"]]
    open(os.path.join(res, "share_scan.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:60]))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"] and len(a) == 3:
        run(a[1], a[2])
    elif a[:1] == ["report"]:
        report()
    else:
        sys.exit(__doc__)
