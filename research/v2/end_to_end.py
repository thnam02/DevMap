"""End-to-end time (user, 2026-12-06).

1. From stored rows, no new runs (`table`): per tool and per pair, (selection_s + test_s) / universe_s, scenario S and
   F (B1b: R), on the v2.5.1 rows (the ValueRTS-only redo rows, or a project's own rows where it ran in full on v2.5.1;
   held-out: its rows). Per project and pooled: median, mean, and how many pairs exceed 100%.
     test_s      b1.score: the sum, over the tool's selected tests (plus, in F, the tests of edited test files), of each
                 test's duration in P's plain run, as the outcomes plugin (research/v2/plug/outcomes.py) records it:
                 the CALL phase only (a failing set-up or teardown adds its own duration; a passing one adds nothing).
     universe_s  the same sum over the universe (row["universe_s"]); for a redo row's tool entry that was not re-scored
                 (stored numbers on the stored universe) the stored row's universe_s.
     selection_s the tool's selection call in the scenario as the row recorded it: ValueRTS warm (a second call, its
                 cache in use; `proviso (cold)` adds the line with selection_cold_s, the first call after the change,
                 which takes the new commit's import-time snapshot); testmon, NameRTS, EkstaP and TDAD their select
                 step. Set-up at P is left out for every tool (ValueRTS's recording, testmon's recording, NameRTS's and
                 EkstaP's set-up runs, TDAD's index). ValueRTS's traditional mode has no time of its own (it is computed
                 inside ValueRTS's call): its cells are test time only, marked. run all: 0.
   A cell is provisional when the time behind it was taken on the side slice or beside other timed work: the row's
   timing_unusable / timing_note / timing_note_beside (for a redo row, ValueRTS's and its traditional mode's own times
   from the redo row, every other tool's from the stored row it was re-scored from). For the projects whose v2.5.1
   selection times came from the side lane, ValueRTS's selection time is taken from the main-slice TOOL_COST run
   (results/toolcost/<p>.json, `where` main slice, step vr_select) when it exists: one cold call on one pair, its wall
   time including the step's process start and map load, applied to every pair of the project; until then provisional.
2. The gap (`measure P`): on 3 pairs of B1 project P (the 3 lowest-rank v2.5.1 rows), scenario S, from the worktree at
   proviso-v2.5.1 on the main slice: ValueRTS's selection really run (cold and warm, on the pair's v2.5.1 map), then
   pytest on exactly the selected tests and pytest on the whole universe, each timed end to end (process start to exit)
   with a phases plugin (research/v2/plug/e2e_phases.py: start-up to the end of collection, set-up, call and teardown
   sums, session end). -> results/end_to_end_gap.json; the report's gap section.

Usage:
  python research/v2/end_to_end.py table           # results/end_to_end.json
  python research/v2/end_to_end.py report          # results/END_TO_END.md (runs table first)
  python research/v2/end_to_end.py measure P       # from the worktree; results/end_to_end_gap.json
"""
from __future__ import annotations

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
TOOLS = ["proviso", "proviso (cold)", "traditional", "testmon", "namerts", "ekstap", "tdad", "run_all"]
LABEL = {"proviso": "ValueRTS", "proviso (cold)": "ValueRTS, cold selection", "traditional": "ValueRTS traditional mode",
         "testmon": "testmon", "namerts": "NameRTS", "ekstap": "EkstaP", "tdad": "TDAD", "run_all": "run all"}
OWN = ("proviso", "traditional")   # redone in a redo row; every other tool re-scored from the stored row
NOTE_KEYS = ("timing_unusable", "timing_note", "timing_note_beside")


# ------------------------------------------------------------------------------------------------ one cell

def _note(row):
    return next((str(row[k]) for k in NOTE_KEYS if row and row.get(k)), None)


def toolcost_main(project):
    """ValueRTS's selection time from the main-slice TOOL_COST run of `project`, or None."""
    try:
        d = json.load(open(os.path.join(RES, "toolcost", f"{project}.json")))
    except (OSError, ValueError):
        return None
    s = (d.get("steps") or {}).get("vr_select") or {}
    if d.get("status") != "done" or "main slice" not in str(d.get("where")) or s.get("ok") is not True:
        return None
    w = s.get("wall_s_not_used", s.get("wall_s"))
    return None if w is None else {"s": float(w), "pair": str(d.get("pair", ""))[:12]}


def ratio(row, sc, tool, stored=None, project=None, redo=False, side_projects=()):
    """One pair-scenario: {"pct", "sel_s", "test_s", "universe_s", "flags"} or None (no entry, an error, did not run).
    tool may be "proviso (cold)" or any key of the row's tools (proviso-v2.3.2, ablation variants: like proviso).
    redo: the row is a ValueRTS-only redo row and `stored` the stored row it was made from."""
    base = "proviso" if tool == "proviso (cold)" else tool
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
        sel = e.get("selection_cold_s") if tool == "proviso (cold)" else e.get("selection_s")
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
                tc = toolcost_main(project) if project and "side" in redo_note else None
                if tc:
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
    return {"n": len(cells), "median": round(statistics.median(p), 1), "mean": round(statistics.mean(p), 1),
            "over_100": sum(1 for v in p if v > 100), "provisional": sum(1 for c in cells if "provisional" in c["flags"]),
            "no_selection_time": sum(1 for c in cells if "no selection time" in c["flags"]),
            "toolcost_main": sum(1 for c in cells if any(f.startswith("selection time from TOOL_COST") for f in c["flags"]))}


def cell(cells, short=False):
    """The reports' column: 'median / mean %, k > 100%' (* provisional, † test time only)."""
    s = stats(cells)
    if not s:
        return "-"
    mark = ("*" if s["provisional"] else "") + ("†" if s["no_selection_time"] == s["n"] else "")
    return f"{s['median']} / {s['mean']}{mark}, {s['over_100']} > 100%"


CELL_NOTE = ("End-to-end % = (selection time + test time of the selected tests) / test time of the universe, per pair; "
             "median / mean over the pairs, and how many exceed 100% (results/END_TO_END.md, research/v2/end_to_end.py). "
             "Test times are the call phase of each test in P's plain run. * some pairs' times were taken on the side "
             "slice or beside other timed work (provisional); † no selection time of its own (test time only).")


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


def table():
    S = sets()
    side = sorted(p for p, kind, rows, _ in S["B1"] if kind == "redo"
                  and any("side" in str(r.get("timing_unusable", "")) for r in rows.values()))
    doc = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "side_lane_selection_projects": side,
           "toolcost_main": {p: toolcost_main(p) for p in side}, "sets": {}}
    for name, projs in S.items():
        scs = ("R",) if name == "B1b" else ("S", "F")
        block, pooled = {}, {sc: {t: [] for t in TOOLS} for sc in scs}
        for p, kind, rows, stored in projs:
            pb = {"kind": kind, "rows": len(rows), "scenarios": {}}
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
    mark = ("*" if s["provisional"] else "") + ("†" if s["no_selection_time"] == s["n"] else "")
    return f"{s['median']} / {s['mean']}{mark} ({s['over_100']})"


def _gap_section():
    g = (json.load(open(GAP)) if os.path.exists(GAP) else {}).get("pairs", {})
    L = ["## 2. What test time leaves out, measured", ""]
    if not g:
        return L + ["Not measured yet: queued on the main slice (`~/proviso-logs/bin/e2e_main.sh`, after NameRTS's "
                    "isolation work in the held-out step), 3 pairs per B1 project with v2.5.1 rows.", ""]
    L += ["Scenario S, from the worktree at proviso-v2.5.1, main slice, one unit per project. Selected run: pytest on "
          "exactly ValueRTS's selected tests; universe run: pytest on the universe's files. Wall = process start to "
          "exit. Call sum = what test time counts (the call phase). Set-up + teardown = per-test fixture phases. "
          "Start-up + collection = from process start to the end of collection.", "",
          "| Project | Pair | Selected | Selection cold / warm s | test_s (stored) | Selected run: wall s | call sum | set-up + teardown | start-up + collection | universe_s (stored) | Universe run: wall s | call sum | Stored ratio % | Measured ratio % |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in sorted(g.items()):
        if r.get("error"):
            L.append(f"| {r.get('project')} | {k.split('/')[-1]} | error: {str(r['error'])[-120:]} | | | | | | | | | | | |")
            continue
        a, b = r.get("selected_run") or {}, r.get("universe_run") or {}
        L.append(f"| {r['project']} | {k.split('/')[-1]} | {r.get('selected')} | {r.get('sel_cold_s')} / "
                 f"{r.get('sel_warm_s')} | {r.get('test_s_stored')} | {a.get('wall_s')} | {a.get('call_s')} | "
                 f"{a.get('fixture_s')} | {a.get('startup_collect_s')} | {r.get('universe_s_stored')} | "
                 f"{b.get('wall_s')} | {b.get('call_s')} | {r.get('stored_pct')} | {r.get('measured_pct')} |")
    return L + ["", "Measured ratio % = (cold selection + selected run's wall) / universe run's wall.", ""]


def report():
    doc = table()
    side = doc["side_lane_selection_projects"]
    tc = doc["toolcost_main"]
    L = ["# End-to-end time: selection plus the selected tests, against the universe (user, 2026-12-06)", "",
         f"Written {doc['generated']} by `research/v2/end_to_end.py report` from the stored rows (no new runs); data: "
         "`results/end_to_end.json`.", "",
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
         "call-phase time with call-phase time. Section 2 measures what is left out.",
         "- **selection_s**: the tool's selection call in the scenario, as recorded.",
         "  - ValueRTS: warm, a second call with its cache in use. The **cold** line uses selection_cold_s, the first "
         "call after the change, which takes the new commit's import-time snapshot. That is what one run per change "
         "costs.",
         "  - testmon, NameRTS, EkstaP and TDAD: their select step.",
         "  - Set-up at P is left out for every tool: ValueRTS's and testmon's recordings, NameRTS's and EkstaP's set-up "
         "runs, and TDAD's index.",
         "  - ValueRTS's traditional mode has no selection time of its own; its cells are test time only (†).",
         "  - run all: 0, so 100% by definition.",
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
         f"{', '.join(side) or 'none'}.",
         "  - For these, ValueRTS's selection time is taken from the main-slice TOOL_COST run when it exists: one cold "
         "call on one pair, its wall time including the step's process start and map load, applied to every pair.",
         "  - Until then their ValueRTS cells are provisional.",
         "  - Main-slice TOOL_COST so far: " + ("; ".join(f"{p}: {v['s']} s ({v['pair']})" if v else f"{p}: none"
                                                       for p, v in tc.items()) or "none") + ".",
         "  - Queued on the main slice: datasette and sqlglot (toolcost_main.sh). loguru, pvlib, pygments, pylint and "
         "seaborn completed TOOL_COST on the side lane, so no main-slice run of theirs is queued.", ""]
    for name, blk in doc["sets"].items():
        scs = ("R",) if name == "B1b" else ("S", "F")
        tools = [t for t in TOOLS if any(t in (blk["pooled"].get(sc) or {}) for sc in scs)]
        L += [f"## {name}", ""]
        if not blk["projects"]:
            L += ["No rows yet.", ""]
            continue
        for sc in scs:
            L += [f"### Scenario {sc}", "",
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
    L += _gap_section()
    open(MD, "w").write("\n".join(L) + "\n")
    print("written", MD)


# ------------------------------------------------------------------------------------------------ the gap

def _run(PL, tree, targets, out):
    """pytest as PL.run_tests runs it, plus the phases plugin; wall from process start to exit."""
    e = PL.env(tree, [PL.PLUG])
    e["OUTCOMES_OUT"] = out
    e["E2E_PHASES_OUT"] = out + ".phases.json"
    t0 = time.time()
    e["E2E_T0"] = repr(t0)
    r = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "outcomes", "-p", "e2e_phases",
                        *PL.PYTEST, *PL.CFG["pytest_args"], *(targets or PL.CFG["targets"])], cwd=tree, env=e,
                       capture_output=True, timeout=3600)
    wall = time.time() - t0
    ph = PL.jload(e["E2E_PHASES_OUT"], {}) or {}
    oc = PL.jload(out, {}) or {}
    return {"rc": r.returncode, "wall_s": round(wall, 2), "tests": len(oc),
            "call_s": round(sum(t for _, t in oc.values()), 2),
            "fixture_s": ph.get("fixture_s"), "startup_collect_s": ph.get("startup_collect_s"),
            "session_end_s": None if ph.get("session_end") is None else round(t0 + wall - ph["session_end"], 2)}


def measure(project, n=3):
    sys.path.insert(0, HERE)
    import b1
    b1.use(project)
    PL = b1.PL
    d0 = os.path.join(RES, "b1", project)
    files = sorted(glob.glob(os.path.join(d0, "rows.w*.jsonl")))
    native = _rows(files, "/2.5.1")
    new = native or _rows([os.path.join(d0, f"valuerts-{TAG}", "rows.jsonl")])
    rows = sorted(new.values(), key=lambda r: r.get("rank", 0))[:n]
    res = PL.jload(GAP, {}) or {"pairs": {}}
    for r in rows:
        key = f"B1/{project}/{r['id'][:12]}"
        if key in res["pairs"] and not res["pairs"][key].get("error"):
            print(key, "already measured", flush=True)
            continue
        rec = {"project": project, "id": r["id"], "rank": r.get("rank"), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                                                                   time.gmtime())}
        try:
            p, c = r["parent"], r["id"]
            d = os.path.join(PL.WORK, "b1", c[:12])
            mp = (r.get("valuerts_only") or {}).get("map")
            cov = PL.jload(os.path.join(PL.BASE_WORK, mp) if mp and not native else os.path.join(d, "covmap.json"))
            base = PL.jload(os.path.join(d, "base_outcomes.json"))
            plain = {k: tt for k, (ok_, tt) in base.items()}
            e = r["S"]["tools"]["proviso"]
            tree = PL.make_tree("e2e", p)
            b1.use_targets(tree)
            if PL.CFG.get("sync"):
                PL.CFG["sync"](tree, PL.PY)
            b1.to_parent(tree, p)
            import shutil
            shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
            b1.apply_source(tree, p, c)
            universe, _ = b1.universe_at(cov, base, PL.failing(base), r.get("universe_def") or "plain")
            universe = set(universe)
            sel, why, cold, warm = b1._proviso(tree, cov, universe)
            chosen = sorted(universe if sel is None else set(sel) & universe)
            rec["universe"] = len(universe)
            rec["universe_stored"] = r.get("universe")
            rec.update(sel_cold_s=cold, sel_warm_s=warm, selected=len(chosen), full=sel is None,
                       stored_selected=e.get("selected"), stored_sel_warm_s=e.get("selection_s"),
                       stored_sel_cold_s=e.get("selection_cold_s"), test_s_stored=e.get("test_s"),
                       universe_s_stored=r.get("universe_s"),
                       test_s_recomputed=round(sum(plain.get(t, 0) for t in chosen), 2))
            wd = os.path.join(d, "e2e")
            os.makedirs(wd, exist_ok=True)
            rec["selected_run"] = _run(PL, tree, chosen if sel is not None else None, os.path.join(wd, "selected.json"))
            rec["universe_run"] = _run(PL, tree, None, os.path.join(wd, "universe.json"))
            rec["stored_pct"] = round(100 * ((e.get("selection_s") or 0) + (e.get("test_s") or 0)) /
                                      (r.get("universe_s") or 1e-9), 1)
            rec["measured_pct"] = round(100 * (cold + rec["selected_run"]["wall_s"]) /
                                        max(1e-9, rec["universe_run"]["wall_s"]), 1)
            b1.to_parent(tree, p)
        except Exception as ex:  # noqa: BLE001
            import traceback
            rec["error"] = traceback.format_exc()[-1500:]
        res = PL.jload(GAP, {}) or {"pairs": {}}
        res["pairs"][key] = rec
        json.dump(res, open(GAP + ".tmp", "w"), indent=1, default=str)
        os.replace(GAP + ".tmp", GAP)
        print(time.strftime("%H:%M:%S"), key, "error" if rec.get("error") else
              f"selected {rec['selected']} (stored {rec['stored_selected']}); stored {rec['stored_pct']}% measured "
              f"{rec['measured_pct']}%", flush=True)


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
