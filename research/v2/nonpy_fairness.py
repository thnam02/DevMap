"""nonpy_fairness.py (user, 2026-12-24; results/stats/PLAN.md 15, exploratory, recorded before any number): breaking
cases whose every confirmed failing test is a non-Python item (file part not ending in .py), per benchmark and tool;
each tool's complete and "no failing test selected" counts with those cases set apart; ValueRTS against NameRTS and
against EkstaP, the stored paired test (stats_ab.a1: exact McNemar, visible rule) on the full and the reduced set.
Also (PAPER_CHECKS_1224 follow-up item 3): NameRTS's 11 B3 cases with a session-level collection failure.

Case set and rows as namerts_paired.py: paper_checks.with_rowset("v2.6.0") (ValueRTS v2.6.0 Track E rows in the v2.5.1
case set; testmon and EkstaP from those rows), NameRTS's final entry (namerts_final: isolated where usable, else the
stored single-process entry). Stored data only; nothing is run; B1c is not read.

  python nonpy_fairness.py   -> results/NONPYTHON_FAIRNESS.md, results/nonpython_fairness.json"""
import collections
import copy
import json
import os
import sys
import time
from pathlib import PurePosixPath

os.environ.setdefault("PART8_PLAIN", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
MD, JS = os.path.join(RES, "NONPYTHON_FAIRNESS.md"), os.path.join(RES, "nonpython_fairness.json")
BENCH = ["B1", "held-out", "B1b", "B3"]
TOOLS = [("proviso", "ValueRTS v2.6.0"), ("testmon", "testmon"), ("namerts", "NameRTS (final rows)"),
         ("ekstap", "EkstaP")]
SESSION11 = [("pydata__xarray-6721", "gemini-2.0-flash"), ("pydata__xarray-6938", "epam-ai-run-gpt-4o"),
             ("pydata__xarray-7229", "gemini-2.0-flash"), ("pydata__xarray-7393", "gpt-4o-2024-11-20"),
             ("pylint-dev__pylint-4970", "gemini-2.5-flash"), ("sphinx-doc__sphinx-9602", "gemini-2.5-pro"),
             ("sympy__sympy-21614", "reproducedRG_gpt4o"), ("sympy__sympy-21930", "Llama-4-Maverick"),
             ("sympy__sympy-22914", "nfactorial"), ("sympy__sympy-23117", "aegis_o3mini"),
             ("sympy__sympy-24539", "Llama-4-Scout")]


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def nonpy(t):
    return not t.split("::", 1)[0].endswith(".py")


def heuristic_test_file(f):
    """NameRTS f1acdae src/utils.py 124-152 (is_test_file_pytest, without its prefect/pandas branches)"""
    p = PurePosixPath(f)
    return f.endswith(".py") and (p.name.startswith("test_") or p.name.startswith("unittest_")) and \
        any(q.name in ("tests", "testing") for q in p.parents)


def failing(c):
    r = c["row"]
    x = (r.get("A") if c["bench"] == "B3" else r.get(c["sc"])) or {}
    return list(x.get("failing") or [])


def main():
    import paper_checks as PC
    import stats_ab as SA
    import namerts_final as NF
    import nriso_compare as NC
    import namerts_paired as NPd
    import b3
    PC.with_rowset("v2.6.0")
    cs = SA.load("v2.6.0")
    cs = cs[0] if isinstance(cs, tuple) else cs
    ps, _ = NC.pairs()
    idx = NF.iso_index(ps, NC.memory_skipped())
    value = SA.value

    per, cases = [], []
    for c in cs:
        sc = c["sc"]
        stored = ((c["row"].get(sc) or {}).get("tools") or {}).get("namerts")
        iso = NF.find_iso(idx, c["bench"], c["project"], str(c["id"]))
        ie = (iso or {}).get(sc) if iso else None
        use = ie if NF.usable(ie) else stored
        mode = "isolated" if NF.usable(ie) else "single-process"
        fail = failing(c)
        brk = bool(fail) if c["bench"] != "B3" else True
        npc = brk and bool(fail) and all(nonpy(t) for t in fail)
        outside = brk and bool(fail) and not npc and all(nonpy(t) or not heuristic_test_file(t.split("::", 1)[0])
                                                         for t in fail)
        c2 = copy.copy(c)
        c2["_nr_final"] = NPd.nr_value(c, use, SA)
        rec = {"bench": c["bench"], "project": c["project"], "id": c["id"], "sc": sc, "breaking": brk,
               "failing": len(fail), "np_case": npc, "outside_heuristic_py": outside, "namerts_mode": mode,
               "np_examples": sorted(fail)[:3] if npc else [], "tools": {}}
        vis = b3._vis_view(c["row"]) if c["bench"] == "B3" else None
        for t, _ in TOOLS:
            if t == "namerts":
                v = c2["_nr_final"]
                e = use if isinstance(use, dict) and "error" not in use and not use.get("did_not_run") else None
                if v is None or e is None:
                    rec["tools"][t] = None
                    continue
                mv = e.get("missed_visible")
                mv = e.get("missed") if mv is None else mv
                mo = e.get("missed")
                fs = set(fail)
                okv = v["ok"]
                oko = None if mo is None or not fs else not (set(mo) & fs) if c["bench"] == "B3" else not mo
                nonev = None if mv is None or not fs else fs <= set(mv)
                noneo = None if mo is None or not fs else fs <= set(mo)
                sel = e.get("selected")
            else:
                v, vo = value(c, t, "visible"), value(c, t, "original")
                if v is None:
                    rec["tools"][t] = None
                    continue
                okv, oko = v["ok"], None if vo is None else vo["ok"]
                if c["bench"] == "B3":
                    nonev = (vis.get(t) or {}).get("none_broken_selected")
                    noneo = ((c["row"].get("b3") or {}).get(t) or {}).get("none_broken_selected")
                    sel = (((c["row"].get("A") or {}).get("tools") or {}).get(t) or {}).get("selected")
                else:
                    e = ((c["row"].get(sc) or {}).get("tools") or {}).get(t) or {}
                    fs = set(fail)
                    nonev = None if not fs or "missed_visible" not in e else fs <= set(e["missed_visible"])
                    noneo = None if not fs or "missed" not in e else fs <= set(e["missed"])
                    sel = e.get("selected")
            rec["tools"][t] = {"complete_v": okv, "complete_o": oko, "none_v": nonev, "none_o": noneo,
                               "selected": sel}
        per.append(rec)
        cases.append(c2)

    # ------------------------------------------------------------------ the table
    tab = {}
    for b in BENCH:
        xs = [x for x in per if x["bench"] == b and x["breaking"]]
        T = {"breaking": len(xs), "np_cases": sum(x["np_case"] for x in xs),
             "outside_heuristic_py_cases": sum(x["outside_heuristic_py"] for x in xs),
             "np_by_project": dict(collections.Counter(x["project"] for x in xs if x["np_case"])), "tools": {}}
        for t, _ in TOOLS:
            row = {}
            for part, ys in (("all", xs), ("without_np", [x for x in xs if not x["np_case"]]),
                             ("np_only", [x for x in xs if x["np_case"]])):
                zs = [x["tools"][t] for x in ys if x["tools"][t] is not None]
                row[part] = {"n": len(zs), "no_entry": len(ys) - len(zs),
                             "complete_v": sum(1 for z in zs if z["complete_v"]),
                             "complete_o": sum(1 for z in zs if z["complete_o"]),
                             "none_v": sum(1 for z in zs if z["none_v"]),
                             "none_o": sum(1 for z in zs if z["none_o"])}
            T["tools"][t] = row
        tab[b] = T

    # ------------------------------------------------------------------ paired tests (stats_ab.a1 as namerts_paired)
    npkey = {(x["bench"], x["id"], x["sc"]) for x in per if x["np_case"]}

    def val(c, tool, rule="visible", od=False):
        if tool == "namerts" and "_nr_final" in c and rule == "visible" and not od:
            v = c["_nr_final"]
            return None if v is None else {**v, "e2e": None}
        return value(c, tool, rule, od)
    SA.value = val
    paired = {}
    try:
        for b in ("B1", "B1b", "B3"):
            sub = [c for c in cases if c["bench"] == b and (c["breaking"] or b != "B1")]
            red = [c for c in sub if (c["bench"], c["id"], c["sc"]) not in npkey]
            for t in ("namerts", "ekstap"):
                paired[f"{b} {t}"] = {"full": SA.a1(sub, t, label=f"A1 {b} ValueRTS vs {t} (full)"),
                                      "reduced": SA.a1(red, t, label=f"A1 {b} ValueRTS vs {t} (without NP cases)"),
                                      "np_left_out": len(sub) - len(red)}
        ho = [c for c in cases if c["bench"] == "held-out" and c["breaking"]]
        for t in ("namerts", "ekstap"):
            paired[f"held-out {t} (descriptive, no stored A1)"] = {
                "full": SA.a1(ho, t, label="held-out (no stored test)"),
                "reduced": SA.a1([c for c in ho if (c["bench"], c["id"], c["sc"]) not in npkey], t, label="held-out")}
    finally:
        SA.value = value

    # ------------------------------------------------------------------ item 3: the 11 session-level NameRTS cases
    rows = b3.rows()
    pmap = {(x["bench"], x["id"]): x for x in per}
    s11 = []
    for inst, sub in SESSION11:
        ids = [i for i in rows if i.startswith(inst + "::") and sub in i]
        assert len(ids) == 1, (inst, sub, ids)
        i = ids[0]
        r = rows[i]
        A = r.get("A") or {}
        cc = A.get("collect_check") or {}
        tail = A.get("collect_tail") or []
        err = [l for l in tail if l.startswith("E ")][-1:] or tail[-1:]
        x = pmap.get(("B3", i)) or {}
        s11.append({"case": i, "changed": A.get("changed"), "collect_failure": r.get("collect_failure"),
                    "error": (err[0] if err else "").replace("E   ", "").strip()[:200],
                    "py_compile_failures": cc.get("py_compile_failures"), "traceback_names": cc.get("traceback_names"),
                    "base_collected": cc.get("base_outcomes"), "base_tests": r.get("base_tests"),
                    "patched_attempts": [(a.get("exit"), a.get("collection_failure")) for a in cc.get("attempts") or []],
                    "universe": r.get("universe"), "failing": len(A.get("failing") or []),
                    "namerts_mode": x.get("namerts_mode"),
                    "tools": {t: (None if not (x.get("tools") or {}).get(t) else
                                  {"complete": x["tools"][t]["complete_v"], "selected": x["tools"][t]["selected"]})
                              for t, _ in TOOLS},
                    "valuerts_reason": (((r.get("A") or {}).get("tools") or {}).get("proviso") or {}).get("reason"),
                    "testmon_shows_error": ((r.get("b3") or {}).get("testmon") or {}).get("shows_error")})
    sess = [x for x in per if x["bench"] == "B3" and (rows.get(x["id"]) or {}).get("collect_failure") == "session"]
    sess_sum = {t: {"cases": sum(1 for x in sess if x["tools"][t] is not None),
                    "complete": sum(1 for x in sess if x["tools"][t] and x["tools"][t]["complete_v"]),
                    "selected_nothing": sum(1 for x in sess if x["tools"][t] and x["tools"][t]["selected"] == 0)}
                for t, _ in TOOLS}

    res = {"written": now(), "plan": "results/stats/PLAN.md 15 (3201f6d2a)", "table": tab, "paired": paired,
           "np_cases": [{k: x[k] for k in ("bench", "project", "id", "sc", "failing", "np_examples")} for x in per
                        if x["np_case"]],
           "outside_heuristic_py_cases": [{k: x[k] for k in ("bench", "project", "id", "sc", "failing")} for x in per
                                          if x["outside_heuristic_py"]],
           "session11": s11, "session_all": {"cases": len(sess), "per_tool": sess_sum},
           "checks": {"namerts_final_pooled (NAMERTS_FINAL.md)": {b: tab[b]["tools"]["namerts"]["all"] for b in BENCH}}}
    json.dump(res, open(JS + ".new", "w"), indent=1, default=str)
    os.replace(JS + ".new", JS)
    write(res)


def _p(p):
    return "—" if p is None else f"{p:.3g}"


def write(res):
    tab, P = res["table"], res["paired"]
    L = ["# Breaking cases whose failing tests are all non-Python items: a fairness table (exploratory)", "",
         f"Written {res['written']} by `research/v2/nonpy_fairness.py` from the stored rows. **Exploratory**, defined in "
         "results/stats/PLAN.md section 15 before any number (3201f6d2a); decided after the main results were seen; "
         "outside every Holm family, raw p only; no verdict follows from it. **missed_visible is the main rule**; the "
         "original rule in brackets. Case set as namerts_paired.py: B1 and held-out scenario S, B1b R, B3 A (counted "
         "cases); ValueRTS v2.6.0 (Track E rows), testmon and EkstaP from the same rows, NameRTS's final rows "
         "(NAMERTS_FINAL.md). Nothing was run; B1c was not read.", "",
         "**Non-Python item**: a failing test id whose file part (before the first `::`) does not end in `.py` (pygments' "
         "lexer golden files `tests/snippets/**/*.txt` and `tests/examplefiles/**`, loguru's mypy cases "
         "`tests/typesafety/*.yml`, ...). NameRTS and EkstaP never select one: their test files are `*.py` files named "
         "`test_*`/`unittest_*` under `tests`/`testing` (NameRTS f1acdae src/utils.py 124-160; src/framework.py 40, "
         "and EkstaziP's selection is cut to that set at 383), and the harness keeps the universe tests whose file the "
         "tool selected (b1.py 448-449, 474). **NP case**: a breaking case whose every failing test is such an item "
         "(the same set for every tool). *Complete*: no failing test missed. *None selected*: every failing test "
         "missed. A tool with no counted entry on a case is left out of its counts (n).", ""]
    L += ["## NP cases per benchmark", "", "| Benchmark | Breaking cases | NP cases | By project |", "|---|---|---|---|"]
    for b in BENCH:
        T = tab[b]
        L.append(f"| {b} | {T['breaking']} | {T['np_cases']} | "
                 + (", ".join(f"{p} {n}" for p, n in sorted(T["np_by_project"].items())) or "—") + " |")
    ob = collections.Counter(f"{x['bench']} {x['project']}" for x in res["outside_heuristic_py_cases"])
    L += ["", "Beside (not in the class, not a claim about the harness): breaking cases whose failing tests are all "
          "either non-Python items or `.py` files outside NameRTS's test-file heuristic *as written* (utils.py "
          "124-152): " + ", ".join(f"{b} {tab[b]['outside_heuristic_py_cases']}" for b in BENCH) + " more cases ("
          + ", ".join(f"{k} {v}" for k, v in sorted(ob.items())) + "). The harness widens the heuristic per project "
          "(namerts_driver.py 121-137, NAMERTS_TEST_DIRS, e.g. sqlalchemy's `test/`), which this count does not "
          "apply, so it is an upper bound only.", ""]
    L += ["## Complete and no-failing-test-selected, all breaking cases and without the NP cases", "",
          "| Benchmark | Tool | n (all) | Complete (all) | None selected (all) | n (without NP) | Complete (without NP) "
          "| None selected (without NP) | On the NP cases: complete / none selected |",
          "|---|---|---|---|---|---|---|---|---|"]
    for b in BENCH:
        for t, lab in TOOLS:
            a, w, o = (tab[b]["tools"][t][k] for k in ("all", "without_np", "np_only"))
            L.append(f"| {b} | {lab} | {a['n']} | {a['complete_v']} ({a['complete_o']}) | {a['none_v']} ({a['none_o']}) "
                     f"| {w['n']} | {w['complete_v']} ({w['complete_o']}) | {w['none_v']} ({w['none_o']}) | "
                     f"{o['complete_v']} / {o['none_v']} of {o['n']} |")
    L += ["", "## Paired tests: ValueRTS against NameRTS and against EkstaP, full set and without the NP cases", "",
          "stats_ab.a1 unchanged (complete cases, exact McNemar on the discordant pairs), visible rule; B1 on its "
          "breaking pairs, B1b and B3 on every counted case; a case enters when both tools have a value. The full-set "
          "rows reproduce the stored figures (NAMERTS_PAIRED.md final rows; PAPER_CHECKS.md for EkstaP).", "",
          "| Test | Set | Cases | ValueRTS / other complete | ValueRTS only / other only | p (exact McNemar) |",
          "|---|---|---|---|---|---|"]
    for k, v in P.items():
        for part in ("full", "reduced"):
            a = v[part]
            if not a.get("n"):
                L.append(f"| {k} | {part} | 0 | — | — | — |")
                continue
            L.append(f"| {k} | {'full' if part == 'full' else 'without NP cases'} | {a['n']} | "
                     f"{a['valuerts_complete']} / {a['other_complete']} | {a['valuerts_only']} / {a['other_only']} | "
                     f"{_p(a.get('p'))} |")
    L += ["", "## Every NP case", ""]
    for x in res["np_cases"]:
        L.append(f"- {x['bench']} {x['project']} `{x['id'][:40]}` {x['sc']}: {x['failing']} failing, e.g. "
                 + ", ".join(f"`{t}`" for t in x["np_examples"]))
    s = res["session11"]
    L += ["", "## NameRTS's 11 B3 cases with a session-level collection failure (PAPER_CHECKS_1224 follow-up item 3)", "",
          "From the stored B3 rows (`collect_failure`, `A.collect_check`, `A.collect_tail`; b3.py's causal rule: the "
          "same collection succeeds at the base in the same environment, and the patched tree's collection fails again "
          "on a second attempt). *Base plain run*: the instance's run at the base commit (tests collected). *Patched*: "
          "the two collection attempts of the patched tree (exit code, stage). Every universe test fails in the "
          "patched state (failing = universe). Tools: complete under the visible rule, selected tests in brackets.", "",
          "| Case | Changed (agent's patch) | Error | Changed file compiles? | Base plain run | Patched collection | "
          "Failing / universe | ValueRTS v2.6.0 | testmon | EkstaP | NameRTS |", "|---|---|---|---|---|---|---|---|---|---|---|"]

    def tv(x, t):
        v = x["tools"].get(t)
        if v is None:
            return "no entry"
        sel = v["selected"]
        return ("complete" if v["complete"] else "**incomplete**") + (f" ({sel})" if sel is not None else
                                                                       (" (run crashed on the error)" if t == "testmon" and x["testmon_shows_error"] else ""))
    for x in s:
        L.append(f"| {x['case']} | {', '.join('`' + f + '`' for f in x['changed'] or [])} | {x['error'][:110]} | "
                 + ("no: " + "; ".join(x["py_compile_failures"]) if x["py_compile_failures"] else "yes") + " | "
                 f"{x['base_collected']} collected | " + ", ".join(f"exit {e} ({w})" for e, w in x["patched_attempts"])
                 + f" | {x['failing']} / {x['universe']} | {tv(x, 'proviso')} | {tv(x, 'testmon')} | {tv(x, 'ekstap')} | "
                 f"{tv(x, 'namerts')}, {x['namerts_mode']} |")
    sa = res["session_all"]
    L += ["", f"All {sa['cases']} counted B3 cases with a session-level collection failure, per tool: "
          + "; ".join(f"{lab} {sa['per_tool'][t]['complete']} complete of {sa['per_tool'][t]['cases']}, "
                      f"{sa['per_tool'][t]['selected_nothing']} selected nothing" for t, lab in TOOLS) + ".", ""]
    open(MD + ".new", "w").write("\n".join(L) + "\n")
    os.replace(MD + ".new", MD)


if __name__ == "__main__":
    main()
