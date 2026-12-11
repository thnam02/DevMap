"""End-to-end time (user, 2026-12-06).

1. From stored rows, no new runs (`table`): per tool and per pair, (selection_s + test_s) / universe_s, scenario S and
   F (B1b: R), on the v2.5.1 rows (the ValueRTS-only redo rows, or a project's own rows where it ran in full on v2.5.1;
   held-out: its rows). Per project and pooled: median, mean, and how many pairs exceed 100%.
     test_s      b1.score: the sum, over the tool's selected tests (plus, in F, the tests of edited test files), of each
                 test's duration in P's plain run, as the outcomes plugin (research/v2/plug/outcomes.py) records it:
                 the CALL phase only (a failing set-up or teardown adds its own duration; a passing one adds nothing).
     universe_s  the same sum over the universe (row["universe_s"]); for a redo row's tool entry that was not re-scored
                 (stored numbers on the stored universe) the stored row's universe_s.
     selection_s the tool's selection call in the scenario as the row recorded it. Set-up at P is left out for every
                 tool (ValueRTS's recording, testmon's recording, NameRTS's and EkstaP's set-up runs, TDAD's index).
   ValueRTS three ways (user, 2026-12-06, second message):
     warm        selection_s: a second call on the same change, every per-base cache in .dc-engine already built
     per change  the cold call without its per-base part: from stored rows, the per-base part a = cold - warm of the
                 pair's first scenario (S; B1b: R), which runs first on a fresh .dc-engine; per change = cold - a in
                 that scenario and cold in F (F runs after S, the per-base caches built)
     incl. base  the cold call with the per-base part: cold in S/R, cold + a in F
   ValueRTS's traditional mode has no time of its own (computed inside ValueRTS's call): test time only, marked.
   A cell is provisional when the time behind it was taken on the side slice or beside other timed work. For the
   side-lane projects, ValueRTS's selection times are replaced: loguru, pvlib, pygments, pylint and seaborn by the
   gap run's main-slice measurement (median of its 3 pairs, each variant; "3 pairs"); datasette and sqlglot, cold
   including the base part only, by the main-slice TOOL_COST run (one cold call on one pair); otherwise provisional.
2. The gap (`measure P`): on 3 pairs of B1 project P (the 3 lowest-rank v2.5.1 rows), scenario S, from the worktree at
   proviso-v2.5.1 on the main slice:
     - ValueRTS's selection, cold then warm, on the pair's v2.5.1 map with .dc-engine removed first, each call split
       into its parts by timing src functions from outside (src is not changed): the base snapshot
       (importstate.base_snapshot), the import-only pass at the base (importstate.import_funcs_of), the per-base
       analyses cached in .dc-engine (impact._head_cached: name index, lookup patterns; computed in the cold call,
       loaded in the warm one), the changed tree's snapshot (importstate.snapshot, keep_clean_snapshot), and the rest
       (index lookups and the selection itself). The map's load is timed apart.
     - pytest on the whole suite and on each tool's selected tests (as scored: from the pair's saved selections, cut to
       the universe), each timed from process start to exit with a phases plugin (research/v2/plug/e2e_phases.py:
       start-up to the end of collection, set-up, call and teardown sums). A set equal to the universe reuses the
       universe run; an empty set costs nothing.
   -> results/end_to_end_gap.json; the report's sections 3 and 4.

Usage:
  python research/v2/end_to_end.py table           # results/end_to_end.json
  python research/v2/end_to_end.py report          # results/END_TO_END.md (runs table first)
  python research/v2/end_to_end.py measure P       # from the worktree; results/end_to_end_gap.json
"""
from __future__ import annotations

import collections
import glob
import json
import os
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUT = os.path.join(RES, "end_to_end.json")
MD = os.path.join(RES, "END_TO_END.md")
GAP = os.path.join(RES, "end_to_end_gap.json")
TAG = "v2.5.1"
B1_ORDER = ["pvlib", "pygments", "loguru", "datasette", "sqlglot", "pylint", "seaborn", "sympy", "sphinx", "xarray",
            "dask", "sqlalchemy"]
GAP_SUB = ("loguru", "pvlib", "pygments", "pylint", "seaborn")   # (user, 2026-12-06) ValueRTS's times from the gap run
VR = {"proviso": "warm", "proviso (per change)": "per change", "proviso (incl. base)": "incl. base"}
TOOLS = [*VR, "traditional", "testmon", "namerts", "ekstap", "tdad", "run_all"]
LABEL = {"proviso": "ValueRTS, warm", "proviso (per change)": "ValueRTS, cold per change",
         "proviso (incl. base)": "ValueRTS, cold incl. base", "traditional": "ValueRTS traditional mode",
         "testmon": "testmon", "namerts": "NameRTS", "ekstap": "EkstaP", "tdad": "TDAD", "run_all": "run all"}
RUN_TOOLS = ["proviso", "traditional", "testmon", "namerts", "ekstap", "tdad"]
OWN = ("proviso", "traditional")   # redone in a redo row; every other tool re-scored from the stored row
NOTE_KEYS = ("timing_unusable", "timing_note", "timing_note_beside")


def _med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 2) if xs else None


# ------------------------------------------------------------------------------------------------ one cell

def _note(row):
    return next((str(row[k]) for k in NOTE_KEYS if row and row.get(k)), None)


def _side(note):
    """A timing note that says the time was taken on the side slice (not "beside", which other notes say)."""
    return bool(note) and ("side slice" in note or "side lane" in note)


def toolcost_main(project):
    """ValueRTS's cold selection time from the main-slice TOOL_COST run of `project`, or None."""
    try:
        d = json.load(open(os.path.join(RES, "toolcost", f"{project}.json")))
    except (OSError, ValueError):
        return None
    s = (d.get("steps") or {}).get("vr_select") or {}
    if d.get("status") != "done" or "main slice" not in str(d.get("where")) or s.get("ok") is not True:
        return None
    w = s.get("wall_s_not_used", s.get("wall_s"))
    return None if w is None else {"s": float(w), "pair": str(d.get("pair", ""))[:12]}


_GAPS = {}


def gap_pairs(project=None):
    if "doc" not in _GAPS:
        try:
            _GAPS["doc"] = json.load(open(GAP)).get("pairs", {})
        except (OSError, ValueError):
            _GAPS["doc"] = {}
    # (2026-12-11, user) an entry marked not_used (datasette's first 3 pairs: TMPDIR on the virtual disk, not tmpfs as in
    # B1) stays in the file under its own key and is left out of every number
    return [r for k, r in sorted(_GAPS["doc"].items()) if not r.get("error") and not r.get("not_used")
            and (project is None or r["project"] == project)]


def gap_vr(project):
    """ValueRTS's selection times from the gap run, median over the project's measured pairs: {variant: s, "n": pairs}."""
    ps = [r for r in gap_pairs(project) if r.get("vr")]
    if not ps:
        return None
    return {"warm": _med(r["vr"]["warm_s"] for r in ps), "per change": _med(r["vr"]["per_change_s"] for r in ps),
            "incl. base": _med(r["vr"]["cold_s"] for r in ps), "n": len(ps)}


def _base_part(row):
    """ValueRTS's per-base part, from the pair's first scenario (S; B1b: R): cold - warm, or None."""
    for sc in ("S", "R"):
        e = ((row.get(sc) or {}).get("tools") or {}).get("proviso")
        if isinstance(e, dict) and e.get("selection_cold_s") is not None and e.get("selection_s") is not None:
            return max(0.0, float(e["selection_cold_s"]) - float(e["selection_s"]))
    return None


def _vr_sel(row, sc, e, variant):
    warm, cold = e.get("selection_s"), e.get("selection_cold_s")
    if variant == "warm":
        return warm
    a, first = _base_part(row), sc in ("S", "R")
    if cold is None or (a is None and (variant == "incl. base") != first):
        return None
    if variant == "per change":
        return float(cold) - a if first else float(cold)
    return float(cold) if first else float(cold) + a


def ratio(row, sc, tool, stored=None, project=None, redo=False):
    """One pair-scenario: {"pct", "sel_s", "test_s", "universe_s", "flags"} or None (no entry, an error, did not run).
    tool: a key of the row's tools (proviso-v2.3.2 and ablation variants are timed like their own entry) or one of the
    ValueRTS variants in VR. redo: the row is a ValueRTS-only redo row and `stored` the stored row it was made from."""
    variant = VR.get(tool)
    base = "proviso" if variant else tool
    x = (row or {}).get(sc) or {}
    e = (x.get("tools") or {}).get(base)
    if not isinstance(e, dict) or "error" in e or e.get("did_not_run") or e.get("test_s") is None:
        return None
    own = base in OWN or base.startswith("proviso")
    st = ((x.get("rescore_status") or {}).get(base) or "")
    on_stored = redo and not own and base != "run_all" and (st == "" or st.startswith("not"))
    u = (stored or {}).get("universe_s") if on_stored else row.get("universe_s")
    if not u:
        return None
    flags = []
    if base == "run_all":
        sel = 0.0
    elif base == "traditional":
        sel = 0.0
        flags.append("no selection time")
    else:
        sel = _vr_sel(row, sc, e, variant) if variant else e.get("selection_s")
        if sel is None:
            sel = 0.0
            flags.append("no selection time")
    if base != "run_all":
        if not redo:   # the row's own runs: its note covers the plain run and every selection time
            prov = bool(_note(row))
        elif not own:   # re-scored from the stored row: its times are the stored row's
            prov = bool(_note(stored))
        else:   # ValueRTS's own entry in a redo row: test time from the stored row's plain run, selection from the redo
            prov = bool(_note(stored))
            redo_note = _note(row)
            if redo_note and base.startswith("proviso") and "no selection time" not in flags:
                side = _side(redo_note)
                g = gap_vr(project) if side and project in GAP_SUB and base == "proviso" else None
                tc = toolcost_main(project) if side and project and (variant or "warm") == "incl. base" else None
                if g and g.get(variant or "warm") is not None:
                    sel = g[variant or "warm"]
                    flags.append(f"selection time from the gap run ({g['n']} pairs)")
                elif tc:
                    sel = tc["s"]
                    flags.append(f"selection time from TOOL_COST main slice ({tc['pair']})")
                else:
                    prov = True
        if prov:
            flags.append("provisional")
    test_s = float(e["test_s"])
    return {"pct": round(100 * (float(sel) + test_s) / float(u), 2), "sel_s": round(float(sel), 2),
            "test_s": test_s, "universe_s": float(u), "flags": flags}


def stats(cells):
    cells = [c for c in cells if c]
    if not cells:
        return None
    p = [c["pct"] for c in cells]
    sub = [f for c in cells for f in c["flags"] if f.startswith("selection time from")]
    return {"n": len(cells), "median": round(statistics.median(p), 1), "mean": round(statistics.mean(p), 1),
            "over_100": sum(1 for v in p if v > 100), "provisional": sum(1 for c in cells if "provisional" in c["flags"]),
            "no_selection_time": sum(1 for c in cells if "no selection time" in c["flags"]),
            "substituted": len(sub), "gap_pairs": sum(1 for f in sub if "gap run" in f)}


def _marks(s):
    return (("*" if s["provisional"] else "") + ("†" if s["no_selection_time"] == s["n"] else "")
            + ("‡" if s["gap_pairs"] else "") + ("§" if s["substituted"] > s["gap_pairs"] else ""))


def cell(cells, short=False):
    """The reports' column: 'median / mean %, k > 100%' (marks: see CELL_NOTE)."""
    s = stats(cells)
    if not s:
        return "-"
    return f"{s['median']} / {s['mean']}{_marks(s)}, {s['over_100']} > 100%"


CELL_NOTE = ("End-to-end % = (selection time + test time of the selected tests) / test time of the universe, per pair; "
             "median / mean over the pairs, and how many exceed 100% (results/END_TO_END.md, research/v2/end_to_end.py). "
             "Test times are the call phase of each test in P's plain run; ValueRTS's selection time here is its warm "
             "call (END_TO_END.md also gives its cold call per change and with the per-base part). * some pairs' times "
             "were taken on the side slice or beside other timed work (provisional); † no selection time of its own "
             "(test time only); ‡ ValueRTS's selection time from the main-slice gap run (3 pairs); § from the "
             "main-slice TOOL_COST run (one pair).")


# ------------------------------------------------------------------------------------------------ rows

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


def sets():
    """{set: [(project, kind, {id: row}, {id: stored row})]}; kind: redo | native | stored (no v2.5.1 rows yet)."""
    out = {"B1": [], "B1b": [], "held-out": []}
    for p in B1_ORDER:
        d = os.path.join(RES, "b1", p)
        files = sorted(glob.glob(os.path.join(d, "rows.w*.jsonl")))
        stored, native = _rows(files, "/2.3"), _rows(files, "/2.5.1")
        new = _rows([os.path.join(d, f"valuerts-{TAG}", "rows.jsonl")])
        if native:
            out["B1"].append((p, "native", native, {}))
        elif new:
            out["B1"].append((p, "redo", new, stored))
        elif stored:
            out["B1"].append((p, "stored", stored, {}))
    files = sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl")))
    stored = _rows(files, skip=("/2.5", "/2.5.1"))
    new = _rows([os.path.join(RES, "b1b", f"valuerts-{TAG}", "rows.jsonl")])
    native = _rows(files, "/2.5.1")
    by = {}
    for i, r in {**new, **native}.items():
        by.setdefault(i.rsplit("-", 1)[0], {})[i] = r
    for repo in sorted(by):
        out["B1b"].append((repo, "redo", by[repo], stored))
    for d in sorted(glob.glob(os.path.join(RES, "heldout", "b1", "*"))):
        rows = _rows(sorted(glob.glob(os.path.join(d, "rows.w*.jsonl"))))
        if rows:
            out["held-out"].append((os.path.basename(d), "native", rows, {}))
    return out


def _parts_stored(rows):
    """ValueRTS's cold and warm calls from stored rows: medians per scenario, and the per-base part (cold - warm in
    the first scenario)."""
    out = {}
    for sc in ("S", "F", "R"):
        es = [((r.get(sc) or {}).get("tools") or {}).get("proviso") for r in rows.values()]
        es = [e for e in es if isinstance(e, dict) and e.get("selection_cold_s") is not None]
        if es:
            out[sc] = {"n": len(es), "cold": _med(e["selection_cold_s"] for e in es),
                       "warm": _med(e.get("selection_s") for e in es),
                       "cold_minus_warm": _med(e["selection_cold_s"] - (e.get("selection_s") or 0) for e in es)}
    return out


def table():
    _GAPS.clear()
    S = sets()
    side = sorted(p for p, kind, rows, _ in S["B1"] if kind == "redo"
                  and any(_side(r.get("timing_unusable")) for r in rows.values()))
    doc = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "side_lane_selection_projects": side,
           "toolcost_main": {p: toolcost_main(p) for p in side}, "gap_vr": {p: gap_vr(p) for p in side},
           "sets": {}}
    for name, projs in S.items():
        scs = ("R",) if name == "B1b" else ("S", "F")
        block, pooled = {}, {sc: {t: [] for t in TOOLS} for sc in scs}
        for p, kind, rows, stored in projs:
            pb = {"kind": kind, "rows": len(rows), "scenarios": {}, "vr_parts_stored": _parts_stored(rows),
                  "vr_parts_side": sum(1 for r in rows.values() if _side(_note(r)))}
            for sc in scs:
                pb["scenarios"][sc] = {}
                for t in TOOLS:
                    cells = []
                    for i, r in sorted(rows.items(), key=lambda kv: kv[1].get("rank", 0)):
                        c = ratio(r, sc, t, stored.get(i), p if name == "B1" else None,
                                  redo=bool(r.get("valuerts_only")))
                        if c:
                            c["id"] = i[:12] if name != "B1b" else i
                            cells.append(c)
                    s = stats(cells)
                    if s:
                        pb["scenarios"][sc][t] = {**s, "pairs": cells}
                        if kind != "stored":
                            pooled[sc][t] += cells
            block[p] = pb
        doc["sets"][name] = {"projects": block,
                             "pooled": {sc: {t: stats(c) for t, c in v.items() if c} for sc, v in pooled.items()}}
    tmp = OUT + ".tmp"
    json.dump(doc, open(tmp, "w"), indent=1)
    os.replace(tmp, OUT)
    print("written", OUT)
    return doc


# ------------------------------------------------------------------------------------------------ report

def _c(s):
    if not s:
        return "-"
    return f"{s['median']} / {s['mean']}{_marks(s)} ({s['over_100']})"


def _parts_section(doc):
    L = ["## 2. ValueRTS's cold selection, split into its parts", "",
         "What a selection call does (src/dc_engine/impact.py, importstate.py; v2.5.1):", "",
         "- **(a) Per base commit**, cached in the repository's `.dc-engine/` and keyed on the base commit:",
         "  - the base snapshot (`importstate.base_snapshot`: the parent's import-time state, exported to a temporary "
         "directory and sampled several times);",
         "  - the import-only pass at the base (`import_funcs_of`), when only function bodies changed;",
         "  - the analyses of the base sources (`_head_cached`: the name index and the lookup patterns).",
         "  - The recording does not take the base snapshot: the first selection after a new base does.",
         "- **(b) Per change**: the changed tree's snapshot (`importstate.snapshot`). It is never cached, so every "
         "selection call takes it again, the warm one included. It is taken only when the change touches import-time "
         "state (module-level edits, or an edited function that runs at import).",
         "- **(c) Per change**: reading the per-base caches, the index lookups and the selection itself.",
         "",
         "**Why cold and warm differ a lot in S and hardly in F.** The harness runs S first, on a fresh `.dc-engine` (the "
         "ValueRTS-only redo removes it before each pair; in the B1 runs the cached base is the previous pair's). S's "
         "cold call therefore pays (a). F runs next, on the same base, after `to_parent`, whose clean keeps "
         "`.dc-engine`. Its cold call finds (a) cached and pays only (b) + (c), like a warm call. So **yes: the base "
         "snapshot and the other per-base work are charged to S because S runs first.** S's cold - warm is the per-base "
         "part, and F's cold is close to F's warm.",
         "",
         "**What a user pays.**",
         "- On every change: (b) + (c), plus starting ValueRTS and loading the map (the harness loads the map once per "
         "pair, outside the timed call; the gap run times the load apart).",
         "- Once per base commit: (a). In an agent session that is once per session; in CI, once per base commit.",
         "- So the warm call is a fair per-change cost, except that it runs in a process that already holds what the "
         "cold call loaded: in-process caches (file names, parsed sources) are warm. The gap run measures (b) and (c) "
         "inside the cold call itself.",
         ""]
    L += ["### From the stored rows: medians in seconds", "",
          "Per-base part = cold - warm in the first scenario (S; B1b: R). F's cold - warm is what is left once (a) is "
          "cached. Projects marked side: their ValueRTS times were taken on the side slice (1 CPU, nice 19), so they "
          "are slow and provisional.", "",
          "| Set | Project | S cold | S warm | **S cold - warm (per-base part)** | F cold | F warm | F cold - warm |",
          "|---|---|---|---|---|---|---|---|"]
    for name, blk in doc["sets"].items():
        for p, pb in blk["projects"].items():
            ps = pb.get("vr_parts_stored") or {}
            s, f = ps.get("S") or ps.get("R") or {}, ps.get("F") or {}
            k = pb.get("vr_parts_side") or 0
            tag = f" (side: {k} of {pb['rows']} rows)" if k else ""
            L.append(f"| {name} | {p}{tag}{' (R)' if 'R' in ps else ''} | {s.get('cold', '-')} | {s.get('warm', '-')} | "
                     f"**{s.get('cold_minus_warm', '-')}** | {f.get('cold', '-')} | {f.get('warm', '-')} | "
                     f"{f.get('cold_minus_warm', '-')} |")
    L += ["", "### From the gap run (main slice, scenario S): medians over each project's measured pairs, seconds", ""]
    ps = gap_pairs()
    if not ps:
        return L + ["Not measured yet (queued: `e2e_main.sh`).", ""]
    L += ["| Project | Pairs | Map load | Cold call | (a) base snapshot | (a) import pass | (a) base analyses | (b) changed snapshot | (c) rest | Warm call | warm (b) | warm (c) | Cold per change = cold - (a) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for p in sorted({r["project"] for r in ps}, key=lambda x: B1_ORDER.index(x) if x in B1_ORDER else 99):
        rs = [r["vr"] for r in ps if r["project"] == p and r.get("vr")]
        g = lambda k, w="cold_parts": _med((x.get(w) or {}).get(k) for x in rs)
        L.append(f"| {p} | {len(rs)} | {_med(x.get('map_load_s') for x in rs)} | {_med(x['cold_s'] for x in rs)} | "
                 f"{g('a_base_snapshot')} | {g('a_import_funcs')} | {g('a_base_analyses')} | {g('b_snapshot')} | "
                 f"{g('c_rest')} | {_med(x['warm_s'] for x in rs)} | {g('b_snapshot', 'warm_parts')} | "
                 f"{g('c_rest', 'warm_parts')} | {_med(x['per_change_s'] for x in rs)} |")
    return L + ["", "(b) includes keeping the clean snapshot; (c) is the call's time outside (a) and (b). In the warm "
                "call the base analyses are only read from `.dc-engine` (their time is in its (c)).", ""]


def _gap_section():
    ps = gap_pairs()
    L = ["## 4. Real wall time against the call-phase ratio (gap run)", ""]
    if not ps:
        return L + ["Not measured yet: queued on the main slice (`~/proviso-logs/bin/e2e_main.sh`, after NameRTS's "
                    "isolation work in the held-out step), 3 pairs per B1 project with v2.5.1 rows (sympy has none "
                    "yet). It runs pytest on the whole suite and on each tool's selected tests, each timed from process "
                    "start to exit.", ""]
    L += ["Scenario S, main slice. Real % = (selection time + wall time of pytest on the tool's selected tests, process "
          "start to exit) / wall time of pytest on the whole suite. Call-phase % = the stored ratio of section 1 for "
          "the same pairs. Medians over each project's measured pairs. ValueRTS's selection time: its cold call per "
          "change as measured; the other tools': their stored selection_s.", "",
          "| Project | Pairs | Whole suite: wall s | of which start-up + collection | set-up + teardown | call | " +
          " | ".join(f"{LABEL.get(t, t)}: real % / call-phase %" for t in RUN_TOOLS) + " |",
          "|---|---|---|---|---|---|" + "---|" * len(RUN_TOOLS)]
    for p in sorted({r["project"] for r in ps}, key=lambda x: B1_ORDER.index(x) if x in B1_ORDER else 99):
        rs = [r for r in ps if r["project"] == p]
        u = lambda k: _med((r.get("universe_run") or {}).get(k) for r in rs)
        cells = []
        for t in RUN_TOOLS:
            real = _med((r.get("tools", {}).get(t) or {}).get("real_pct") for r in rs)
            cp = _med((r.get("tools", {}).get(t) or {}).get("callphase_pct") for r in rs)
            cells.append(f"{real if real is not None else '-'} / {cp if cp is not None else '-'}")
        L.append(f"| {p} | {len(rs)} | {u('wall_s')} | {u('startup_collect_s')} | {u('fixture_s')} | {u('call_s')} | "
                 + " | ".join(cells) + " |")
    L += ["", "ValueRTS three ways on the same pairs (real %, medians): " + "; ".join(
        f"{p}: warm {_med(r['tools']['proviso'].get('real_pct_warm') for r in ps if r['project'] == p and 'proviso' in r.get('tools', {}))}, "
        f"per change {_med(r['tools']['proviso'].get('real_pct') for r in ps if r['project'] == p and 'proviso' in r.get('tools', {}))}, "
        f"incl. base {_med(r['tools']['proviso'].get('real_pct_incl_base') for r in ps if r['project'] == p and 'proviso' in r.get('tools', {}))}"
        for p in sorted({r['project'] for r in ps})) + ".",
          "",
          "testmon: its selection_s is a `pytest --co --testmon` run (start-up and collection). Used as intended, "
          "testmon selects and runs in one pytest process, so that start-up and collection are paid once, not twice "
          "as here.", ""]
    return L


def report():
    doc = table()
    side = doc["side_lane_selection_projects"]
    tc, gv = doc["toolcost_main"], doc["gap_vr"]
    L = ["# End-to-end time: selection plus the selected tests, against the universe (user, 2026-12-06)", "",
         f"Written {doc['generated']} by `research/v2/end_to_end.py report` from the stored rows; data: "
         "`results/end_to_end.json`; gap run: `results/end_to_end_gap.json`.", "",
         "## 1. What is computed", "",
         "Per tool and per pair-scenario: **(selection_s + test_s) / universe_s**, in % (100% = the time of running "
         "every test). Cells: median / mean % over the pairs, and in brackets how many pairs exceed 100%.", "",
         "- **test_s** (b1.score): the sum, over the tool's selected tests (in F plus the tests of edited test files, "
         "as scored), of each test's duration in **P's plain run**, as the outcomes plugin "
         "(`research/v2/plug/outcomes.py`) records it: the **call phase only**. A test's set-up and teardown are "
         "counted only when they fail.",
         "- **It leaves out**:",
         "  - pytest's start-up (interpreter, plugins, conftest imports);",
         "  - collection;",
         "  - every fixture set-up and teardown, per-test fixtures included. Module, class and session fixtures that "
         "the selected tests share with unselected ones are therefore not in it either;",
         "  - the session's end.",
         "- **universe_s**: the same sum over the universe. It leaves out the same things, so the ratio compares "
         "call-phase time with call-phase time. Section 4 measures the real wall times.",
         "- **selection_s**: the tool's selection call in the scenario, as recorded. Set-up at P is left out for every "
         "tool: ValueRTS's and testmon's recordings, NameRTS's and EkstaP's set-up runs, and TDAD's index.",
         "- **ValueRTS three ways** (section 2 explains the parts):",
         "  - **warm**: selection_s, a second call on the same change with every per-base cache built;",
         "  - **cold per change**: the cold call without its per-base part. From stored rows: per-base part a = cold - "
         "warm of the pair's first scenario (S; B1b: R). Per change = cold - a there (= warm), and F's cold in F;",
         "  - **cold incl. base**: the cold call with the per-base part: cold in S and R, F's cold + a in F.",
         "- **testmon, NameRTS, EkstaP, TDAD: no per-base part inside their selection time**, so one way each.",
         "  - testmon's select is a `pytest --co --testmon` run against the database recorded at P: start-up, "
         "collection and its fingerprint check, the same on every change.",
         "  - NameRTS's and EkstaP's select restores the caches of their set-up at P and computes the changed names; "
         "their per-base cost is the set-up itself, left out above.",
         "  - TDAD's select queries the index built at P.",
         "- ValueRTS's traditional mode has no selection time of its own; its cells are test time only (†). run all: 0, "
         "so 100% by definition.",
         "- **Rows**:",
         "  - B1: the v2.5.1 rows (the ValueRTS-only redo rows, or the project's own rows where it ran in full on "
         "v2.5.1). sympy has no v2.5.1 rows yet; its stored rows are shown but left out of the pooled line.",
         "  - B1b: the v2.5.1 redo rows, scenario R.",
         "  - Held-out: the rows so far.",
         "  - A redo row's tool entry that was not re-scored is divided by the stored row's universe_s.",
         "- **Provisional (\\*)**: a pair whose time was taken on the side slice or beside other timed work "
         "(timing_unusable, timing_note, timing_note_beside).",
         "  - In a redo row, ValueRTS's own times come from the redo row; every other tool's come from the stored row "
         "it was re-scored from.",
         f"  - **The {len(side)} projects whose v2.5.1 selection times came from the side lane**: "
         f"{', '.join(side) or 'none'}. Their ValueRTS selection times are replaced:",
         "    - loguru, pvlib, pygments, pylint, seaborn (user, 2026-12-06): by the gap run's main-slice measurement, "
         "the median of its 3 pairs, for each of the three ways, applied to every pair (‡, \"3 pairs\"). So far: "
         + ("; ".join(f"{p}: warm {v['warm']} s, per change {v['per change']} s, incl. base {v['incl. base']} s "
                      f"({v['n']} pairs)" if v else f"{p}: not measured yet" for p, v in gv.items() if p in GAP_SUB))
         + ".",
         "    - datasette, sqlglot: cold incl. base only, by the main-slice TOOL_COST run (one cold call on one pair, its "
         "wall time including the step's process start and map load; §). So far: "
         + ("; ".join(f"{p}: {v['s']} s ({v['pair']})" if v else f"{p}: none" for p, v in tc.items()
                      if p not in GAP_SUB)) + ". Their warm and per-change cells stay provisional.",
         "    - Until replaced, the cells are provisional.", ""]
    for name, blk in doc["sets"].items():
        scs = ("R",) if name == "B1b" else ("S", "F")
        tools = [t for t in TOOLS if any(t in (blk["pooled"].get(sc) or {}) for sc in scs)]
        L += [f"## 1{'abc'[list(doc['sets']).index(name)]}. {name}", ""]
        if not blk["projects"]:
            L += ["No rows yet.", ""]
            continue
        for sc in scs:
            L += [f"### {name}, scenario {sc}", "",
                  "| Project | Rows | " + " | ".join(LABEL[t] for t in tools) + " |",
                  "|---|---|" + "---|" * len(tools)]
            for p, pb in blk["projects"].items():
                kind = {"native": "", "redo": "", "stored": " (stored rows, no v2.5.1 yet; not pooled)"}[pb["kind"]]
                L.append(f"| {p}{kind} | {pb['rows']} | " +
                         " | ".join(_c(pb["scenarios"].get(sc, {}).get(t)) for t in tools) + " |")
            pool = blk["pooled"].get(sc) or {}
            L.append(f"| **pooled** | {max((s['n'] for s in pool.values() if s), default=0)} | " +
                     " | ".join(_c(pool.get(t)) for t in tools) + " |")
            L.append("")
        L += ["Pairs over 100% (pooled): " + "; ".join(
            f"{sc} {LABEL[t]} {s['over_100']} of {s['n']}" for sc in scs
            for t, s in (blk["pooled"].get(sc) or {}).items() if s and t != "run_all") + ".", ""]
    L += _parts_section(doc)
    L += ["## 3. ValueRTS three ways: see the three ValueRTS columns of section 1", "",
          "Warm, cold per change and cold incl. base are the first three columns of each table above. On the gap run's "
          "pairs they are also given with real wall times (section 4).", ""]
    L += _gap_section()
    open(MD, "w").write("\n".join(L) + "\n")
    print("written", MD)


# ------------------------------------------------------------------------------------------------ the gap run

class _Phases:
    """Times src functions from outside (src is not changed): only the outermost timed call counts, so a snapshot
    taken inside the base snapshot is counted once, as base."""

    def __init__(self, I, IS):
        self.acc, self.depth, self.orig = collections.defaultdict(float), 0, []
        self.acc_m, self.last_mono = collections.defaultdict(float), {}   # (2026-12-11, user) each duration also on the monotonic clock (*_mono_s), beside the wall-clock value, which is unchanged
        for mod, name, key in ((IS, "base_snapshot", "a_base_snapshot"), (IS, "import_funcs_of", "a_import_funcs"),
                               (I, "_head_cached", "a_base_analyses"), (IS, "snapshot", "b_snapshot"),
                               (IS, "keep_clean_snapshot", "b_snapshot")):
            f = getattr(mod, name)
            self.orig.append((mod, name, f))
            setattr(mod, name, self._wrap(f, key))

    def _wrap(self, f, key):
        def w(*a, **k):
            self.depth += 1
            t, tm = time.time(), time.monotonic()
            try:
                return f(*a, **k)
            finally:
                self.depth -= 1
                if self.depth == 0:
                    self.acc[key] += time.time() - t
                    self.acc_m[key] += time.monotonic() - tm
        return w

    def take(self, total, total_mono=None):
        d = {k: round(v, 3) for k, v in self.acc.items()}
        for k in ("a_base_snapshot", "a_import_funcs", "a_base_analyses", "b_snapshot"):
            d.setdefault(k, 0.0)
        d["c_rest"] = round(max(0.0, total - sum(d.values())), 3)
        m = {k: round(v, 3) for k, v in self.acc_m.items()}
        for k in ("a_base_snapshot", "a_import_funcs", "a_base_analyses", "b_snapshot"):
            m.setdefault(k, 0.0)
        if total_mono is not None:
            m["c_rest"] = round(max(0.0, total_mono - sum(m.values())), 3)
        self.last_mono = m
        self.acc.clear()
        self.acc_m.clear()
        return d

    def close(self):
        for mod, name, f in self.orig:
            setattr(mod, name, f)


def _run(PL, tree, targets, out):
    """pytest as PL.run_tests runs it, plus the phases plugin; wall from process start to exit."""
    e = PL.env(tree, [PL.PLUG])
    e["OUTCOMES_OUT"] = out
    e["E2E_PHASES_OUT"] = out + ".phases.json"
    t0, t0m = time.time(), time.monotonic()
    e["E2E_T0"] = repr(t0)
    e["E2E_T0_MONO"] = repr(t0m)   # CLOCK_MONOTONIC is system-wide: comparable in the pytest process
    r = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "outcomes", "-p", "e2e_phases",
                        *PL.PYTEST, *PL.CFG["pytest_args"], *(targets or PL.CFG["targets"])], cwd=tree, env=e,
                       capture_output=True, timeout=3600)
    wall, wall_m = time.time() - t0, time.monotonic() - t0m
    ph = PL.jload(e["E2E_PHASES_OUT"], {}) or {}
    oc = PL.jload(out, {}) or {}
    return {"rc": r.returncode, "wall_s": round(wall, 2), "tests": len(oc),
            "call_s": round(sum(t for _, t in oc.values()), 2),
            "fixture_s": ph.get("fixture_s"), "startup_collect_s": ph.get("startup_collect_s"),
            "session_end_s": None if ph.get("session_end") is None else round(t0 + wall - ph["session_end"], 2),
            "wall_mono_s": round(wall_m, 2), "startup_collect_mono_s": ph.get("startup_collect_mono_s"),
            "session_end_mono_s": None if ph.get("session_end_mono") is None else round(t0m + wall_m - ph["session_end_mono"], 2)}


def _scored(PL, tree, raw, universe):
    """Each tool's selected tests as b1.selections cuts them to the universe (S: no edited test files)."""
    out = {}
    for t in RUN_TOOLS:
        if t not in raw:
            continue
        v = raw[t]
        if v is None:
            out[t] = set(universe)
        elif t in ("proviso", "traditional"):
            out[t] = set(v) & universe
        elif t == "testmon":
            always = {n for n in universe if n.split("::", 1)[0] in set(PL._noext_test_files(tree))}
            out[t] = (set(v) & universe) | always
        elif t in ("namerts", "ekstap"):
            fs = set(v)
            out[t] = {n for n in universe if n.split("::", 1)[0] in fs}
        elif t == "tdad":
            import tdad_select as T
            out[t] = T.expand(set(v), universe)
    return out


def measure(project, n=3):
    sys.path.insert(0, HERE)
    import shutil
    import b1
    b1.use(project)
    PL, I = b1.PL, b1.I
    from dc_engine import importstate as IS
    d0 = os.path.join(RES, "b1", project)
    files = sorted(glob.glob(os.path.join(d0, "rows.w*.jsonl")))
    native = _rows(files, "/2.5.1")
    stored = _rows(files, "/2.3")
    new = native or _rows([os.path.join(d0, f"valuerts-{TAG}", "rows.jsonl")])
    rows = sorted(new.values(), key=lambda r: r.get("rank", 0))[:n]
    if not rows:
        print(project, "no v2.5.1 rows: nothing measured", flush=True)
    res = PL.jload(GAP, {}) or {"pairs": {}}
    for r in rows:
        key = f"B1/{project}/{r['id'][:12]}"
        if key in res["pairs"] and not res["pairs"][key].get("error"):
            print(key, "already measured", flush=True)
            continue
        rec = {"project": project, "id": r["id"], "rank": r.get("rank"),
               "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tools": {}}
        ph = None
        try:
            p, c = r["parent"], r["id"]
            d = os.path.join(PL.WORK, "b1", c[:12])
            mp = (r.get("valuerts_only") or {}).get("map")
            t, tm = time.time(), time.monotonic()
            cov = PL.jload(os.path.join(PL.BASE_WORK, mp) if mp and not native else os.path.join(d, "covmap.json"))
            map_load, map_load_m = round(time.time() - t, 2), round(time.monotonic() - tm, 2)
            base = PL.jload(os.path.join(d, "base_outcomes.json"))
            plain = {k: tt for k, (ok_, tt) in base.items()}
            tree = PL.make_tree("e2e", p)
            b1.use_targets(tree)
            if PL.CFG.get("sync"):
                PL.CFG["sync"](tree, PL.PY)
            b1.to_parent(tree, p)
            shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
            b1.apply_source(tree, p, c)
            universe, _ = b1.universe_at(cov, base, PL.failing(base), r.get("universe_def") or "plain")
            universe = set(universe)
            ph = _Phases(I, IS)
            t, tm = time.time(), time.monotonic()
            I.selection(tree, cov, PL.PY)
            cold, cold_m = time.time() - t, time.monotonic() - tm
            cold_parts = ph.take(cold, cold_m)
            cold_parts_m = ph.last_mono
            t, tm = time.time(), time.monotonic()
            sel, why = I.selection(tree, cov, PL.PY)
            warm, warm_m = time.time() - t, time.monotonic() - tm
            warm_parts = ph.take(warm, warm_m)
            warm_parts_m = ph.last_mono
            ph.close()
            ph = None
            per_base = sum(cold_parts[k] for k in ("a_base_snapshot", "a_import_funcs", "a_base_analyses")) \
                - sum(warm_parts[k] for k in ("a_base_snapshot", "a_import_funcs", "a_base_analyses"))
            sel = None if sel is None else PL.within(sel, universe)
            rec["vr"] = {"cold_s": round(cold, 2), "warm_s": round(warm, 2), "cold_parts": cold_parts,
                         "warm_parts": warm_parts, "per_base_s": round(max(0.0, per_base), 2),
                         "per_change_s": round(cold - max(0.0, per_base), 2), "map_load_s": map_load,
                         "reason": why.get("reason"), "import_state_changed": len(why.get("import_state_changed", [])),
                         "cold_mono_s": round(cold_m, 2), "warm_mono_s": round(warm_m, 2), "map_load_mono_s": map_load_m,
                         "cold_parts_mono": cold_parts_m, "warm_parts_mono": warm_parts_m,
                         "per_change_mono_s": round(cold_m - max(0.0, sum(cold_parts_m[k] - warm_parts_m[k] for k in
                                                     ("a_base_snapshot", "a_import_funcs", "a_base_analyses"))), 2)}
            rec["universe"], rec["universe_stored"], rec["universe_s_stored"] = len(universe), r.get("universe"), \
                r.get("universe_s")
            ref = r["S"].get("selections") or {}
            raw = (PL.jload(os.path.join(PL.BASE_WORK, ref["file"])) if ref.get("file") else None) or {}
            sets_ = _scored(PL, tree, raw, universe)
            sets_["proviso"] = set(universe) if sel is None else set(sel)
            wd = os.path.join(d, "e2e")
            os.makedirs(wd, exist_ok=True)
            uni = _run(PL, tree, None, os.path.join(wd, "universe.json"))
            rec["universe_run"] = uni
            done = {}
            ent = r["S"]["tools"]
            srow = stored.get(r["id"]) if not native else None
            for tool in RUN_TOOLS:
                if tool not in sets_:
                    continue
                s = sets_[tool]
                k = frozenset(s)
                if s == universe:
                    run = {**uni, "reused": "universe run"}
                elif not s:
                    run = {"wall_s": 0.0, "tests": 0, "empty": True}
                elif k in done:
                    run = {**done[k], "reused": "same set as another tool"}
                else:
                    run = _run(PL, tree, sorted(s), os.path.join(wd, f"selected_{tool}.json"))
                    done[k] = run
                e = ent.get(tool) or {}
                es = ((srow or {}).get("S", {}).get("tools", {}).get(tool) or {}) if tool not in OWN else e
                if tool == "proviso":
                    sel_s = rec["vr"]["per_change_s"]
                elif tool == "traditional":
                    sel_s = 0.0
                else:
                    sel_s = (e.get("selection_s") if e.get("selection_s") is not None else es.get("selection_s")) or 0.0
                # the stored call-phase ratio with the same selection time, so the two differ by test time alone
                cp = ratio(r, "S", tool, srow, project, redo=bool(r.get("valuerts_only")))
                one = {"selected": len(s), "stored_selected": e.get("selected"), "run": run, "sel_s": sel_s,
                       "real_pct": round(100 * (sel_s + run["wall_s"]) / max(1e-9, uni["wall_s"]), 1),
                       "callphase_pct": round(100 * (sel_s + cp["test_s"]) / cp["universe_s"], 1) if cp else None}
                if tool == "proviso":
                    one["real_pct_warm"] = round(100 * (rec["vr"]["warm_s"] + run["wall_s"]) / max(1e-9, uni["wall_s"]), 1)
                    one["real_pct_incl_base"] = round(100 * (rec["vr"]["cold_s"] + run["wall_s"]) /
                                                      max(1e-9, uni["wall_s"]), 1)
                rec["tools"][tool] = one
            b1.to_parent(tree, p)
        except Exception:  # noqa: BLE001
            import traceback
            rec["error"] = traceback.format_exc()[-1500:]
        finally:
            if ph is not None:
                ph.close()
        res = PL.jload(GAP, {}) or {"pairs": {}}
        res["pairs"][key] = rec
        json.dump(res, open(GAP + ".tmp", "w"), indent=1, default=str)
        os.replace(GAP + ".tmp", GAP)
        print(time.strftime("%H:%M:%S"), key, "error " + rec["error"][-300:] if rec.get("error") else
              f"ValueRTS cold {rec['vr']['cold_s']} s (per base {rec['vr']['per_base_s']}), warm {rec['vr']['warm_s']} s; "
              f"universe run {rec['universe_run']['wall_s']} s; " +
              ", ".join(f"{t} {v['real_pct']}% real / {v['callphase_pct']}% call-phase" for t, v in rec["tools"].items()),
              flush=True)


if __name__ == "__main__":
    a = sys.argv[1:] or ["report"]
    if a[0] == "table":
        table()
    elif a[0] == "report":
        report()
    elif a[0] == "measure":
        measure(a[1])
    else:
        sys.exit(__doc__)
