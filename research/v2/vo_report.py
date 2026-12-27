"""Phase 2 report (user, 2026-11-30; v2.3.2 beside v2.5.1 from 2026-12-01): per project, ValueRTS v2.3.2 beside v2.5.1,
then the other tools.

  python research/v2/vo_report.py     # results/b1/VALUERTS_V25.md

v2.3.2: the stored rows (B1 results/b1/<p>/rows.w*.jsonl, B1b results/b1b/rows.w*.jsonl) after the whole-file re-score:
tools["proviso-v2.3.2"], or tools["proviso"] where the row ran on v2.3.2; on the row's stored universe.
v2.5.1: the ValueRTS-only redo rows on proviso-v2.5.1 (results/b1/<p>/valuerts-v2.5.1/rows.jsonl, B1b
results/b1b/valuerts-v2.5.1/rows.jsonl) on P's plain-run universe; a project run in full on v2.5.1 (rows of format
*/2.5.1) is read from its own rows. The v2.5 rows (valuerts-v2.5/) are superseded by v2.5.1 and not read (SUPERSEDED).
Per scenario (S and F; B1b: R): failing tests missed (scenario-pairs with a miss / tests missed), median % of tests
selected, median % of test time selected, and how many scenario-pairs select the full suite. Then every other tool from
the v2.5.1 rows (re-scored there from saved data where it reproduces the stored row; otherwise its stored numbers on the
stored universe), with how many scenario-pairs were re-scored."""
from __future__ import annotations

import glob
import json
import os
import statistics
import time

try:
    import end_to_end as E2E   # (2026-12-06, user) the end-to-end column
except ImportError:
    E2E = None

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
B1_ORDER = ["pvlib", "pygments", "loguru", "datasette", "sqlglot", "pylint", "seaborn", "sympy", "sphinx", "xarray",
            "dask", "sqlalchemy"]
V232 = "a36ffe0"
TAG = "v2.5.1"
OTHERS = ["traditional", "testmon", "namerts", "ekstap", "tdad", "run_all"]
LABEL = {"traditional": "ValueRTS traditional mode (from the new map)", "testmon": "testmon", "namerts": "NameRTS",
         "ekstap": "EkstaP", "tdad": "TDAD", "run_all": "run all"}
SUPERSEDED = (
    "**v2.5 is superseded by v2.5.1.** The v2.5 rows (`valuerts-v2.5/`, proviso-v2.5 = 91cdb64) stay on disk, each "
    "directory marked `SUPERSEDED.md`, and are not read here. Why: v2.5 counted a name that an imported test helper binds "
    "itself as a read of the package's changed value, so it selected tests the change cannot reach. In datasette, "
    "`tests/fixtures.py` defines its own `cli`, which matched the changed `datasette.cli` values (3 pairs selected every "
    "test at v2.5 against 20%, 20% and 80% at v2.5.1; scenario S median 28.8% of tests at v2.5.1 against 57.2% at "
    "v2.5). In pygments, "
    "`tests/conftest.py` has its own parameter and local `tokens`, which matched the lexer classes' changed `tokens` "
    "(10 scenario-pairs, up to 884 extra tests each). v2.5.1 (proviso-v2.5.1 = 6de5486) no longer counts such names "
    "(results/v25/V251_EVAL.md: no failing test lost, every v2.5.1 selection equal to or a subset of v2.5's). It changes "
    "the selection only; the recorder is the same, so a pair already redone on v2.5 is re-selected at v2.5.1 on its v2.5 "
    "map, and the others record a new map with v2.5.1.")


def _freeze_rows():
    """(user, 2026-12-17) B1b rows written by instances in flight during the disk freeze of 2026-12-16
    (results/disk_freeze_20261216.json): {instance: the row's secs}. Their timings are in no time figure (median % time,
    end-to-end); a later row of the instance (the rerun after B1b) is not one of them."""
    try:
        d = json.load(open(os.path.join(RES, "disk_freeze_20261216.json")))["b1b_sympy_v251_in_flight"]
        return {k: v.get("row_secs") for k, v in d.items()}
    except (OSError, ValueError, KeyError, AttributeError):
        return {}


def freeze_row(r):
    s = FREEZE_ROWS.get(r.get("id"), False)
    return s is not False and (s is None or abs((r.get("secs") or 0) - s) < 0.05)


FREEZE_ROWS = _freeze_rows()
FREEZE_IDS = set()   # the freeze rows among the rows read (main() fills it)


def _b1b_inclusion():
    """(user, 2026-12-17, audit A4) {instance: (included, why)} by b1b.py's inclusion rule, from the stored B1b rows (their
    `inclusion` field, else the rule applied to the row); a row with no tool results (suite timeout) is not counted."""
    import b1b as B
    out = {}
    for r in B.rows().values():
        r = B.counted(r)
        inc = r.get("inclusion") or B.inclusion(r)
        if inc["included"] and r.get("status") == "ok" and "tools" not in (r.get("R") or {}):
            why = ("the fixed version's suite run hit the time limit (no tool results)" if (r.get("R") or {}).get("timeout")
                   else "no tool results")
            inc = {"included": False, "why": why}
        out[r["id"]] = (inc["included"], inc["why"] or "")
    return out


def _rows(paths, fmt=None, skip=()):
    out = {}
    for p in paths:
        if not os.path.exists(p):
            continue
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            f = str(r.get("format", ""))
            if r.get("status") == "ok" and (fmt is None or f.endswith(fmt)) and not any(f.endswith(s) for s in skip):
                out[r["id"]] = r
    return out


def _v232_key(r, tools):
    if "proviso-v2.3.2" in tools:
        return "proviso-v2.3.2"
    if str((r.get("proviso") or {}).get("commit", "")).startswith(V232):
        return "proviso"
    return None


def _stats(entries):
    """entries: [(tool entry, universe size[, (kind, project, pair)])] -> dict of the report's numbers. pairs_missed_wo /
    tests_missed_wo: the same with the pair's order-dependent failing tests left out (orderdep.py)."""
    # (user, 2026-12-17, audit A1) a tool whose own run did not run (`did_not_run`) is left out of that tool's numbers,
    # as in every other report (b1b.py, b3.py, visible.py); it was counted here before
    ok = [(x[0], x[1], x[2] if len(x) > 2 else None) for x in entries
          if x[0] and "error" not in x[0] and not x[0].get("did_not_run") and x[1]]
    if not ok:
        return None
    # (user, 2026-12-17) timings of rows the disk freeze of 2026-12-16 ran through are in no time figure
    tok = [(e, u, k) for e, u, k in ok if not (k and k[2] in FREEZE_IDS)]
    try:
        import orderdep as OD
        wo = [OD.missed_wo(*k, e.get("missed")) if k else (e.get("missed") or []) for e, _, k in ok]
    except ImportError:
        wo = [e.get("missed") or [] for e, _, _ in ok]
    miss = [len(e.get("missed") or []) for e, _, _ in ok]
    # (2026-12-03, user) the visible rule (visible.py): missed_visible, and the same with order-dependent tests left out
    vis = [e.get("missed_visible", e.get("missed")) or [] for e, _, _ in ok]
    try:
        vwo = [OD.missed_wo(*k, v) if k else v for v, (_, _, k) in zip(vis, ok)]
    except NameError:
        vwo = vis
    return {"n": len(ok), "pairs_missed": sum(1 for m in miss if m), "tests_missed": sum(miss),
            "pairs_missed_wo": sum(1 for m in wo if m), "tests_missed_wo": sum(len(m) for m in wo),
            "pairs_vis": sum(1 for m in vis if m), "tests_vis": sum(len(m) for m in vis),
            "pairs_vis_wo": sum(1 for m in vwo if m), "tests_vis_wo": sum(len(m) for m in vwo),
            "vis_pending": sum(1 for e, _, _ in ok if "missed_visible" not in e),
            "pct_tests": statistics.median(100 * e["selected"] / u for e, u, _ in ok),
            "pct_time": statistics.median(100 * e.get("time_share", 0) for e, _, _ in tok) if tok else float("nan"),
            "full": sum(1 for e, u, _ in ok if e.get("full") or e["selected"] >= u)}


def _fmt(s):
    if not s:
        return "| - | - | - | - | - | - | - |"
    pend = f" ({s['vis_pending']} not yet re-scored)" if s.get("vis_pending") else ""
    return (f"| {s['pairs_missed']} / {s['tests_missed']} | {s['pairs_missed_wo']} / {s['tests_missed_wo']} | "
            f"{s['pairs_vis']} / {s['tests_vis']}{pend} | {s['pairs_vis_wo']} / {s['tests_vis_wo']} | "
            f"{s['pct_tests']:.1f} | {s['pct_time']:.1f} | "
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


def _maps(new):
    """How the v2.5.1 rows got their map: re-selected on the pair's v2.5 redo map, or recorded with v2.5.1."""
    old = sum(1 for r in new.values() if str(r.get("record_s", "")).startswith("map from valuerts-v2.5"))
    rec = len(new) - old
    parts = ([f"{rec} on a map recorded with v2.5.1"] if rec else []) + \
            ([f"{old} re-selected on the pair's v2.5 redo map (same recorder)"] if old else [])
    return "; ".join(parts)


def _stalls(key):
    """(2026-12-01) Recorder stalls (recwatch) for a project (key "b1b": every B1b repository)."""
    try:
        import recwatch
        c = recwatch.counts()
    except Exception:  # noqa: BLE001
        return 0
    return sum(n for k, n in c.items() if k == key or (key == "b1b" and k.startswith("b1b")))


KIND, PROJ = "b1", None


def _e2e(pairs):
    """pairs: [(row, scenario, tool, stored row or None)] -> the end-to-end cell (end_to_end.py)."""
    if E2E is None:
        return " - |"
    return " " + E2E.cell([E2E.ratio(r, sc, t, st, PROJ, redo=bool(r.get("valuerts_only")))
                          for r, sc, t, st in pairs if r["id"] not in FREEZE_IDS]) + " |"


def section(title, stored, new, scs, native=False, key=None):
    global KIND, PROJ
    KIND, PROJ = ("b1b", None) if key == "b1b" else ("b1", key)
    L = [f"## {title}", ""]
    if key:
        n = _stalls(key)
        L += [f"Recorder stalls (recwatch): {n}" + ("; a stalled pair's timing is not used for overhead." if n else ".") + f" Pairs marked recorder stalled: {sum(1 for r in (new or {}).values() if r.get('status') == 'recorder stalled')}.", ""]
    if native:
        L += [f"{len(new)} rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.", ""]
    elif not new:
        L += [f"v2.5.1 rows: none yet (of {len(stored)} stored); queued.", ""]
    else:
        L += [f"{len(new)} rows on v2.5.1 (of {len(stored)} stored): {_maps(new)}.", ""]
    if new:
        m = _misses(new, scs, lambda r, t: "proviso")
        L += [f"**Failing tests missed by ValueRTS v2.5.1: {len(m)}**" + ("" if not m else " (blocker list below)"), ""]
        for i, sc, t in m:
            L.append(f"- MISS v2.5.1 {i[:12]} {sc}: `{t}`")
        if m:
            L.append("")
    L += ["| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for sc in scs:
        if not native:
            e232, p232 = [], []
            for r in stored.values():
                t = (r.get(sc) or {}).get("tools") or {}
                k = _v232_key(r, t)
                if k:
                    e232.append((t.get(k), r.get("universe"), (KIND, PROJ, r["id"])))
                    p232.append((r, sc, k, None))
            L.append(f"| {sc} | v2.3.2 (stored universe) " + _fmt(_stats(e232)) + _e2e(p232))
        e251 = [(((r.get(sc) or {}).get("tools") or {}).get("proviso"), r.get("universe"), (KIND, PROJ, r["id"])) for r in new.values()]
        L.append(f"| {sc} | v2.5.1 ({'its own run' if native else 'plain-run universe'}) " + _fmt(_stats(e251))
                 + _e2e([(r, sc, "proviso", stored.get(r["id"])) for r in new.values()]))
    if not new:
        return L + [""]
    L += ["", "Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):", "",
          "| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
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
                rs += native or st in ("re-scored", "redone from the new map") or t == "run_all"
                ents.append((e, r.get("universe") if native or (st != "" and not st.startswith("not")) or t == "run_all"
                             else (r.get("universe_stored") or {}).get("size", r.get("universe")), (KIND, PROJ, r["id"])))
            if not n:
                continue
            L.append(f"| {sc} | {LABEL[t]} " + _fmt(_stats(ents)) + f" {rs} of {n} |"
                     + _e2e([(r, sc, t, stored.get(r["id"])) for r in new.values()]))
    timing = {r.get("timing_unusable") for r in new.values() if r.get("timing_unusable")}
    if timing:
        L += ["", f"Timing: {'; '.join(sorted(timing))}."]
    L.append("")
    return L


def main():
    L = ["# Phase 2: ValueRTS v2.3.2 beside v2.5.1 (proviso-v2.5.1, frozen)", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/vo_report.py`. v2.5.1 rows: the "
         f"ValueRTS-only redo (`valuerts_only.py`, tag `{TAG}`): the pair's map (see each project), the import-time "
         "snapshot taken fresh, ValueRTS's selection, its traditional mode and the reference sets from that map; every "
         "other tool re-scored from its saved data. Universe: P's plain run. v2.3.2 rows: the stored rows after the "
         "whole-file re-score (`wholefile_rescore.py`), on their stored universe (B1 projects finished before "
         "2026-11-29 and B1b: the map's). Both columns expand whole-file entries. Projects run in full on v2.5.1 are "
         "read from their own rows. Pairs with a miss / tests missed counts scenario-pairs and failing tests; Full suite "
         "counts scenario-pairs that select every test.", "",
         E2E.CELL_NOTE if E2E else "End-to-end %: research/v2/end_to_end.py not found.", "", SUPERSEDED, "",
         "**Not-run entries** (from 2026-12-17, audit A1): a tool whose own run did not run (`did_not_run` on its entry: "
         "NameRTS's run interrupted at collection) is left out of that tool's numbers, never counted as a miss, as in "
         "every other report; this file counted those entries before.", ""]
    allm = []
    for p in B1_ORDER:
        d = os.path.join(RES, "b1", p)
        files = sorted(glob.glob(os.path.join(d, "rows.w*.jsonl")))
        stored = _rows(files, "/2.3")
        native = _rows(files, "/2.5.1")
        new = _rows([os.path.join(d, f"valuerts-{TAG}", "rows.jsonl")])
        if stored:
            L += section(f"B1 {p}", stored, new, ("S", "F"), key=p)
            allm += [("b1 " + p, *m) for m in _misses(new, ("S", "F"), lambda r, t: "proviso")]
        if native:
            L += section(f"B1 {p} (run in full on v2.5.1)", {}, native, ("S", "F"), native=True, key=p)
            allm += [("b1 " + p, *m) for m in _misses(native, ("S", "F"), lambda r, t: "proviso")]
    files = sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl")))
    # (user, 2026-12-17, audit A4) B1b counts the instances b1b.py's inclusion rule keeps, as results/b1b/report.md does
    inc = _b1b_inclusion()
    keep = lambda d: {k: v for k, v in d.items() if inc.get(k, (False, ""))[0]}
    stored_all = {k: v for k, v in _rows(files, skip=("/2.5", "/2.5.1")).items() if "tools" in (v.get("R") or {})}
    new_all = _rows([os.path.join(RES, "b1b", f"valuerts-{TAG}", "rows.jsonl")])
    native_all = _rows(files, "/2.5.1")
    FREEZE_IDS.update(k for k, r in native_all.items() if freeze_row(r))
    stored, new, native = keep(stored_all), keep(new_all), keep(native_all)
    nt = sorted(k for k, (i, w) in inc.items() if not i and w.startswith("the fixed version's suite run"))
    fz = sorted(FREEZE_IDS & set(native))
    L += ["## B1b: which instances are counted", "",
          f"**Counted: the instances the inclusion rule keeps** (b1b.py `inclusion`: at most 10% of tests failing at base and "
          f"a universe of at least 5 s; the same rule and the same set as results/b1b/report.md). Of {len(inc)} B1b rows "
          f"(status ok or not), {sum(1 for i, _ in inc.values() if i)} are included. The ValueRTS-only redo: "
          f"{len(new)} counted of {len(new_all)} redo rows; run in full on v2.5.1: {len(native)} counted of "
          f"{len(native_all)}. Not counted though they ran: excluded by the rule, and "
          + (f"{len(nt)} with no tool results because the fixed version's suite run hit the time limit ("
             + ", ".join(nt) + ")" if nt else "none with no tool results") + ". Before 2026-12-17 this file counted every "
          "redo row, the inclusion rule not applied.", ""]
    if fz:
        L += [f"**Disk freeze 2026-12-16** (results/disk_freeze_20261216.json): {', '.join(fz)} ran through the freeze; a "
              "tool of each hit its time limit inside it: **pending their rerun** (after B1b, both rows kept; user, "
              "2026-12-18). Until it lands their selections are counted as stored (rule of 2026-12-17) and their "
              "timings are in no time figure (median % time, end-to-end).", ""]
    L += section("B1b (all repositories)", stored, new, ("R",), key="b1b")
    allm += [("b1b", *m) for m in _misses(new, ("R",), lambda r, t: "proviso")]
    if native:
        L += section("B1b (run in full on v2.5.1)", {}, native, ("R",), native=True)
        allm += [("b1b", *m) for m in _misses(native, ("R",), lambda r, t: "proviso")]
    L[2:2] = [f"**Failing tests missed by ValueRTS v2.5.1 so far: {len(allm)}**" +
              ("" if not allm else ": " + "; ".join(f"{p} {i[:12]} {sc} `{m}`" for p, i, sc, m in allm)), ""]
    out = os.path.join(RES, "b1", "VALUERTS_V25.md")
    open(out, "w").write("\n".join(L) + "\n")
    print(out, "misses", len(allm))


if __name__ == "__main__":
    main()
