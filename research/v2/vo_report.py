"""Phase 2 report (user, 2026-11-30): per project, ValueRTS v2.3.2 beside v2.5, then the other tools.

  python research/v2/vo_report.py [TAG]     # results/b1/VALUERTS_V25.md (TAG default v2.5)

v2.3.2: the stored rows (B1 results/b1/<p>/rows.w*.jsonl, B1b results/b1b/rows.w*.jsonl) after the whole-file re-score:
tools["proviso-v2.3.2"], or tools["proviso"] where the row ran on v2.3.2; on the row's stored universe.
v2.5: the ValueRTS-only redo rows (results/b1/<p>/valuerts-TAG/rows.jsonl, B1b results/b1b/valuerts-TAG/rows.jsonl) on
P's plain-run universe; a project run in full on v2.5 (rows of format */2.5) is read from its own rows.
Per scenario (S and F; B1b: R): failing tests missed (scenario-pairs with a miss / tests missed), median % of tests
selected, median % of test time selected, and how many scenario-pairs select the full suite. Then every other tool from
the v2.5 rows (re-scored there from saved data where it reproduces the stored row; otherwise its stored numbers on the
stored universe), with how many scenario-pairs were re-scored."""
from __future__ import annotations

import glob
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
B1_ORDER = ["pvlib", "pygments", "loguru", "datasette", "sqlglot", "pylint", "seaborn", "sympy", "sphinx", "xarray",
            "dask", "sqlalchemy"]
V232 = "a36ffe0"
OTHERS = ["traditional", "testmon", "namerts", "ekstap", "tdad", "run_all"]
LABEL = {"traditional": "ValueRTS traditional mode (from the new map)", "testmon": "testmon", "namerts": "NameRTS",
         "ekstap": "EkstaP", "tdad": "TDAD", "run_all": "run all"}


def _rows(paths, fmt=None):
    out = {}
    for p in paths:
        if not os.path.exists(p):
            continue
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("status") == "ok" and (fmt is None or str(r.get("format", "")).endswith(fmt)):
                out[r["id"]] = r
    return out


def _v232_key(r, tools):
    if "proviso-v2.3.2" in tools:
        return "proviso-v2.3.2"
    if str((r.get("proviso") or {}).get("commit", "")).startswith(V232):
        return "proviso"
    return None


def _stats(entries):
    """entries: [(tool entry, universe size)] -> dict of the report's numbers."""
    ok = [(e, u) for e, u in entries if e and "error" not in e and u]
    if not ok:
        return None
    miss = [len(e.get("missed") or []) for e, _ in ok]
    return {"n": len(ok), "pairs_missed": sum(1 for m in miss if m), "tests_missed": sum(miss),
            "pct_tests": statistics.median(100 * e["selected"] / u for e, u in ok),
            "pct_time": statistics.median(100 * e.get("time_share", 0) for e, _ in ok),
            "full": sum(1 for e, u in ok if e.get("full") or e["selected"] >= u)}


def _fmt(s):
    if not s:
        return "| - | - | - | - |"
    return (f"| {s['pairs_missed']} / {s['tests_missed']} | {s['pct_tests']:.1f} | {s['pct_time']:.1f} | "
            f"{s['full']} of {s['n']} |")


def _misses(rows, scs, key_fn):
    out = []
    for r in rows.values():
        for sc in scs:
            t = ((r.get(sc) or {}).get("tools") or {})
            k = key_fn(r, t)
            for m in ((t.get(k) or {}).get("missed") or []) if k else []:
                out.append((r["id"], sc, m))
    return out


def _identical():
    """results/v25/identical-2.5.1.json (v251_write.py): sets whose every item selects the same at 2.5.1 as at 2.5."""
    try:
        return json.load(open(os.path.join(RES, "v25", "identical-2.5.1.json"))).get("sets", {})
    except (OSError, ValueError):
        return {}


def section(title, stored, new, scs, native_v25=False, new251=None, ident=None, ver="v2.5"):
    L = [f"## {title}", ""]
    new251 = new251 or {}
    if ident:
        maps = ", ".join(f"{m} {n}" for m, n in sorted(ident["maps"].items()))
        L += [(f"**Identical at 2.5.1:** all {ident['items']} items select the same tests at v2.5.1 (6de5486) as at v2.5 "
               f"(91cdb64), on the same maps ({maps}); results/v25/V251_EVAL.md." if ident["identical"] else
               f"**Not identical at 2.5.1:** {ident['items'] - ident['equal']} of {ident['items']} items select fewer tests "
               "at v2.5.1 (results/v25/V251_EVAL.md); the v2.5.1 redo rows are beside the v2.5 rows."), ""]
    if not new and not new251:
        return L + ["Not run yet.", ""]
    if new:
        L += [f"{len(new)} rows on {ver}" + ("" if native_v25 else f" (of {len(stored)} stored)") + ".", ""]
    if new251:
        L += [f"{len(new251)} rows on v2.5.1 (of {len(stored)} stored).", ""]
    m25 = _misses(new, scs, lambda r, t: "proviso")
    L += [f"**Failing tests missed by ValueRTS {ver}: {len(m25)}**" + ("" if not m25 else " (blocker list below)"), ""]
    for i, sc, m in m25:
        L.append(f"- V25 MISS {i[:12]} {sc}: `{m}`")
    if m25:
        L.append("")
    if new251:
        m251 = _misses(new251, scs, lambda r, t: "proviso")
        L += [f"**Failing tests missed by ValueRTS v2.5.1: {len(m251)}**" + ("" if not m251 else " (blocker list below)"), ""]
        for i, sc, m in m251:
            L.append(f"- V25 MISS (v2.5.1) {i[:12]} {sc}: `{m}`")
        if m251:
            L.append("")
    L += ["| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |",
          "|---|---|---|---|---|---|"]
    for sc in scs:
        if not native_v25:
            e232 = []
            for r in stored.values():
                t = (r.get(sc) or {}).get("tools") or {}
                k = _v232_key(r, t)
                if k:
                    e232.append((t.get(k), r.get("universe")))
            L.append(f"| {sc} | v2.3.2 (stored universe) " + _fmt(_stats(e232)))
        if new:
            e25 = [(((r.get(sc) or {}).get("tools") or {}).get("proviso"), r.get("universe")) for r in new.values()]
            L.append(f"| {sc} | {ver} (plain-run universe) " + _fmt(_stats(e25)))
        if new251:
            e251 = [(((r.get(sc) or {}).get("tools") or {}).get("proviso"), r.get("universe")) for r in new251.values()]
            L.append(f"| {sc} | v2.5.1 (plain-run universe) " + _fmt(_stats(e251)))
    other_ver = ver if new else "v2.5.1"
    new = new or new251
    L += ["", f"Other tools (from the {other_ver} rows; re-scored = on the plain-run universe, else the stored numbers):", "",
          "| Scenario | Tool | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite | Re-scored |",
          "|---|---|---|---|---|---|---|"]
    for sc in scs:
        for t in OTHERS:
            ents, rs, n = [], 0, 0
            for r in new.values():
                x = r.get(sc) or {}
                e = (x.get("tools") or {}).get(t)
                if e is None:
                    continue
                n += 1
                st = (x.get("rescore_status") or {}).get(t, "")
                rs += st in ("re-scored", "redone from the new map") or t == "run_all"
                ents.append((e, r.get("universe") if (st != "" and not st.startswith("not")) or t == "run_all"
                             else (r.get("universe_stored") or {}).get("size", r.get("universe"))))
            if not n:
                continue
            L.append(f"| {sc} | {LABEL[t]} " + _fmt(_stats(ents)) + f" {rs} of {n} |")
    timing = {r.get("timing_unusable") for r in new.values() if r.get("timing_unusable")}
    if timing:
        L += ["", f"Timing: {'; '.join(sorted(timing))}."]
    L.append("")
    return L


def main(tag):
    L = ["# Phase 2: ValueRTS v2.3.2 beside v2.5 (proviso-v2.5, frozen) and v2.5.1 (proviso-v2.5.1)", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/vo_report.py`. v2.5 rows: the "
         f"ValueRTS-only redo (`valuerts_only.py`, tag `{tag}`): a new map recorded at P with v2.5, the import-time "
         "snapshot taken fresh, ValueRTS's selection, its traditional mode and the reference sets from the new map; every "
         "other tool re-scored from its saved data. Universe: P's plain run. v2.3.2 rows: the stored rows after the "
         "whole-file re-score (`wholefile_rescore.py`), on their stored universe (B1 projects finished before "
         "2026-11-29 and B1b: the map's). Both columns expand whole-file entries. "
         "Pairs with a miss / tests missed counts scenario-pairs and failing tests; Full suite counts scenario-pairs "
         "that select every test. v2.5.1 rows: the same redo on proviso-v2.5.1 (6de5486, `valuerts_only.py`, tag "
         "`v2.5.1`), for the projects where v2.5.1 selects differently from v2.5 (results/v25/V251_EVAL.md); a project "
         "marked identical at 2.5.1 keeps its v2.5 rows. Projects run in full on v2.5.1 are read from their own rows.", ""]
    allm = []
    ident = _identical()
    for p in B1_ORDER:
        d = os.path.join(RES, "b1", p)
        stored = _rows(sorted(glob.glob(os.path.join(d, "rows.w*.jsonl"))), "/2.3")
        native = _rows(sorted(glob.glob(os.path.join(d, "rows.w*.jsonl"))), "/2.5")
        native251 = _rows(sorted(glob.glob(os.path.join(d, "rows.w*.jsonl"))), "/2.5.1")
        new = _rows([os.path.join(d, f"valuerts-{tag}", "rows.jsonl")])
        new251 = _rows([os.path.join(d, "valuerts-v2.5.1", "rows.jsonl")])
        if native251 and not new:
            L += section(f"B1 {p} (run in full on v2.5.1)", {}, native251, ("S", "F"), native_v25=True, ver="v2.5.1")
            allm += [("b1 " + p, *m) for m in _misses(native251, ("S", "F"), lambda r, t: "proviso")]
        elif native and not new:
            L += section(f"B1 {p} (run in full on v2.5)", {}, native, ("S", "F"), native_v25=True)
            allm += [("b1 " + p, *m) for m in _misses(native, ("S", "F"), lambda r, t: "proviso")]
        elif stored:
            L += section(f"B1 {p}", stored, new, ("S", "F"), new251=new251, ident=ident.get(f"b1 {p}"))
            allm += [("b1 " + p, *m) for m in _misses(new, ("S", "F"), lambda r, t: "proviso")]
            allm += [("b1 " + p + " (v2.5.1)", *m) for m in _misses(new251, ("S", "F"), lambda r, t: "proviso")]
    stored = _rows(sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))))
    stored = {k: v for k, v in stored.items() if "tools" in (v.get("R") or {})}
    new = _rows([os.path.join(RES, "b1b", f"valuerts-{tag}", "rows.jsonl")])
    new251 = _rows([os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")])
    L += section("B1b (all repositories)", stored, new, ("R",), new251=new251, ident=ident.get("b1b all repositories"))
    allm += [("b1b", *m) for m in _misses(new, ("R",), lambda r, t: "proviso")]
    allm += [("b1b (v2.5.1)", *m) for m in _misses(new251, ("R",), lambda r, t: "proviso")]
    L[2:2] = [f"**Failing tests missed by ValueRTS v2.5 so far: {len(allm)}**" +
              ("" if not allm else ": " + "; ".join(f"{p} {i[:12]} {sc} `{m}`" for p, i, sc, m in allm)), ""]
    out = os.path.join(RES, "b1", "VALUERTS_V25.md")
    open(out, "w").write("\n".join(L) + "\n")
    print(out, "misses", len(allm))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "v2.5")
