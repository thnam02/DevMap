"""abl262_summary_1225.py (user, 2026-12-24 ~18:50Z, item 3): the RQ2 ablation summary table with the final tool, in
the stored table's shape: each part switched off in turn; per variant B1 commit-scenarios with a missed failing test,
B1b and B3 cases with one, and the mean share of test time; over all 12 development projects; the old figures beside
and every difference listed.

Input (records as written, nothing run): results/b1/<project>/ablation-v2.6.2.jsonl, results/b1b/ablation-v2.6.2.jsonl,
results/b3/ablation-v2.6.2.jsonl (abl262.py, proviso-v2.6.2); old: results/b1/<project>/ablation-v2.5.1.jsonl
(abl251.py, the stored v2.5.1 ablation: B1 only, 11 projects, no sympy; B1b and B3 had no stored ablation). Cells as
abl262.py's: an entry counts where the record has the scenario, the variant's entry and a universe, and the entry is not
marked not_valid; records with "error" are left out. Missed: the entry's `missed_visible` (visible rule, main) and
`missed` (original rule, beside); the old v2.5.1 records have no `missed_visible`, so the old figures are under the
original rule only. Share of test time: the entry's `time_share`, mean over the counted entries (B1: S and F together).

  abl262_summary_1225.py write   -> results/ABLATION_V262_SUMMARY.md (+ results/stats/ablation_v262_summary.json)
"""
from __future__ import annotations

import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
OUT_MD = os.path.join(RES, "ABLATION_V262_SUMMARY.md")
OUT_JS = os.path.join(RES, "stats", "ablation_v262_summary.json")
B1 = ["pvlib", "pygments", "loguru", "datasette", "sqlglot", "pylint", "seaborn", "sympy", "sphinx", "xarray", "dask",
      "sqlalchemy"]
VARIANTS = ["proviso", "snapshot", "files", "nameindex", "fallbacks", "nofixattr", "traditional", "testimports",
            "clsnames", "helpernames", "volatile", "dyndoc", "fb-config", "fb-data", "fb-syntax", "fb-newfiles", "F1",
            "F3", "F5", "v26fixes"]
WHAT = {"proviso": "all on (v2.6.2 as released)", "snapshot": "import-time snapshot",
        "files": "per-test file records", "nameindex": "name index (callers, bindings)",
        "fallbacks": "fallbacks (config, data, syntax, new files)", "nofixattr": "fixture attribution (map emulated)",
        "traditional": "traditional rule", "testimports": "test-side imports (v2.5)",
        "clsnames": "class names a test names (v2.5)", "helpernames": "test helper's own names (v2.5.1)",
        "volatile": "run-varying values (v2.5)", "dyndoc": "docstrings made at import (v2.5)",
        "fb-config": "fallback: pytest config change", "fb-data": "fallback: data files",
        "fb-syntax": "fallback: unparsable change", "fb-newfiles": "fallback: new/removed source files",
        "F1": "F1 base copy with top-level files (v2.6)", "F3": "F3 module dunders compared (v2.6)",
        "F5": "F5 test-side import names resolved (v2.6)", "v26fixes": "every v2.6 fix (= v2.5.1's rule)"}


def jl(p):
    if not os.path.exists(p):
        return []
    out = []
    for x in open(p):
        if x.strip():
            try:
                r = json.loads(x)
            except ValueError:
                continue
            if "error" not in r:
                out.append(r)
    return out


def last_by_id(recs):
    d = {}
    for r in recs:
        d[r["id"]] = r   # the last record of an item (records are appended; a rerun item comes later)
    return list(d.values())


def cell(recs, scs, v):
    key = "proviso" if v == "proviso" else f"proviso-{v}"
    ents = [x[sc][key] for x in recs for sc in scs
            if sc in x and isinstance(x[sc], dict) and key in x[sc] and x.get("universe")
            and "not_valid" not in x[sc][key]]
    if not ents:
        return None
    sh = [e["time_share"] for e in ents if e.get("time_share") is not None]
    return {"n": len(ents),
            "missed_visible": sum(1 for e in ents if e.get("missed_visible")) if any("missed_visible" in e for e in ents) else None,
            "missed": sum(1 for e in ents if e.get("missed")),
            "share_mean": round(100 * statistics.mean(sh), 2) if sh else None}


def _ok(rs):   # timed-out records (2 h item limit) are in no table
    return [r for r in rs if "error" not in r]


def main():
    if sys.argv[1:] != ["write"]:
        sys.exit(__doc__)
    if os.environ.get("ABL262_FINAL") != "1":   # (user, 2026-12-25) only abl262_finish.py writes the report
        print("not written: the report is written only by abl262_finish.py, once every lane has finished and "
              "the B1b merge check has passed")
        sys.exit(0)
    new = {p: _ok(last_by_id(jl(os.path.join(RES, "b1", p, "ablation-v2.6.2.jsonl")))) for p in B1}
    old = {p: last_by_id(jl(os.path.join(RES, "b1", p, "ablation-v2.5.1.jsonl"))) for p in B1}
    old_projects = [p for p in B1 if old[p]]
    b1b = _ok(last_by_id(jl(os.path.join(RES, "b1b", "ablation-v2.6.2.jsonl"))))
    b3 = _ok(last_by_id(jl(os.path.join(RES, "b3", "ablation-v2.6.2.jsonl"))))
    all12 = [r for p in B1 for r in new[p]]
    old_ids = {p: {r["id"] for r in old[p]} for p in old_projects}
    on11 = [r for p in old_projects for r in new[p] if r["id"] in old_ids[p]]   # the items the stored ablation has
    old11 = [r for p in old_projects for r in old[p]]
    T = {}
    for v in VARIANTS:
        T[v] = {"b1_all12": cell(all12, ["S", "F"], v), "b1_old_projects": cell(on11, ["S", "F"], v),
                "b1_old": cell(old11, ["S", "F"], v), "b1b": cell(b1b, ["R"], v), "b3": cell(b3, ["A"], v)}
    res = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "old_projects": old_projects,
           "items": {"b1": {p: len(new[p]) for p in B1}, "b1_old": {p: len(old[p]) for p in B1}, "b1b": len(b1b),
                     "b3": len(b3)}, "table": T}
    os.makedirs(os.path.dirname(OUT_JS), exist_ok=True)
    json.dump(res, open(OUT_JS + ".new", "w"), indent=1)
    os.replace(OUT_JS + ".new", OUT_JS)
    write(res)


def miss(c):
    if not c:
        return "-"
    vis = "-" if c["missed_visible"] is None else str(c["missed_visible"])
    return f"{vis} ({c['missed']}) of {c['n']}"


def sh(c):
    return "-" if not c or c["share_mean"] is None else f"{c['share_mean']:.1f}%"


def write(res):
    T = res["table"]
    op = res["old_projects"]
    L = ["# RQ2 ablation summary with the final tool (proviso-v2.6.2)", "",
         "**Scoring rule: the visible rule is the main scoring (`missed_visible`); the original rule (`missed`) is "
         "beside it in brackets.** The old v2.5.1 records have no visible-rule field: their figures are under the "
         "original rule only.", "",
         f"Written {res['written']} by `research/v2/abl262_summary_1225.py write` from the ablation records as written "
         "(abl262.py; old: abl251.py). Selection only, from the stored recordings; each part switched off in turn, every "
         "other part as released. Per cell: commit-scenarios (B1, S and F together) or cases (B1b, B3) with a missed "
         "failing test, `visible (original) of n`; mean share of test time over the same entries. Full per-project "
         "tables: ABLATION_V262.md.", "",
         f"Items: B1 {sum(res['items']['b1'].values())} over 12 projects "
         f"({', '.join(f'{p} {n}' for p, n in res['items']['b1'].items())}); B1b {res['items']['b1b']}; B3 "
         f"{res['items']['b3']}. Old (v2.5.1): B1 {sum(res['items']['b1_old'].values())} over {len(op)} projects "
         f"({', '.join(op)}); no B1b or B3 ablation was stored.", "",
         "| Part switched off | B1, 12 projects: missed | B1 mean share | B1, the stored ablation's items: missed | old v2.5.1: missed "
         "(original) | B1 stored items: mean share (new / old) | B1b: missed | B1b mean share | B3: missed | B3 mean "
         "share |", "|---|---|---|---|---|---|---|---|---|---|"]
    changes = []
    for v in VARIANTS:
        t = T[v]
        if not any(t.values()):
            continue
        o, n = t["b1_old"], t["b1_old_projects"]
        oldm = f"{o['missed']} of {o['n']}" if o else "- (not in the stored ablation)"
        L.append(f"| {WHAT[v]} | {miss(t['b1_all12'])} | {sh(t['b1_all12'])} | {miss(n)} | {oldm} | "
                 f"{sh(n)} / {sh(o)} | {miss(t['b1b'])} | {sh(t['b1b'])} | {miss(t['b3'])} | {sh(t['b3'])} |")
        if o and n:
            if o["missed"] != n["missed"] or o["n"] != n["n"]:
                changes.append(f"{WHAT[v]}: B1 (stored items) missed, original rule: {o['missed']} of {o['n']} "
                               f"-> {n['missed']} of {n['n']}")
            if o["share_mean"] is not None and n["share_mean"] is not None and abs(o["share_mean"] - n["share_mean"]) >= 0.05:
                changes.append(f"{WHAT[v]}: B1 (stored items) mean share {o['share_mean']:.1f}% -> "
                               f"{n['share_mean']:.1f}% ({n['share_mean'] - o['share_mean']:+.1f} pp)")
    L += ["", "## Every difference from the stored v2.5.1 ablation (B1, the items both have, original rule)", ""]
    L += [f"- {c}" for c in changes] or ["- none"]
    L.append("")
    open(OUT_MD + ".new", "w").write("\n".join(L) + "\n")
    os.replace(OUT_MD + ".new", OUT_MD)
    print(OUT_MD)
    print(OUT_JS)


if __name__ == "__main__":
    main()
