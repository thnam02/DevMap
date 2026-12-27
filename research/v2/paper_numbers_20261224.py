"""paper_numbers_20261224.py (user, 24 Dec 2026): one file of numbers for the paper, results/PAPER_NUMBERS_20261224.md
(+ .json). Stored data only: no tool, test or recording is run, no row or result file is changed, nothing of B1c is read.
Temporaries only under /dev/shm/pn1224 (removed at the end).

Rows (the paper's case set, stats_ab.load("v2.5.1"): B1 608 pairs, B1b 184, B3 322, held-out 300), per case one row:
  ValueRTS  the v2.6.0 default rows (Track E, rerun-v2.6.0; stats_causes.rerun_row), whose selections equal the final
            tool's. The Track E row is the base row of each case (its other tools' entries equal the counted row's).
  testmon   the counted entry, replaced for the re-recorded cases (24 Dec, cwdguard-20261224: B1 datasette 52, B1b sphinx
            85 + pylint-4339, B3 sphinx 84) by the re-recorded entry: regen_tmcg_20261224.transplant (each scenario's
            tools.testmon, rescore_status.testmon, testmon* keys; b3.testmon; the row's testmon_* fields), with
            stats_tmcg_20261224.load_new's check that every other field equals the counted row's and its redo mark.
            B1 dask's 2 short pairs stay as recorded (flagged "testmon recording short").
  NameRTS   the final rows (namerts_final.py): the isolated entry where the pair has one (nriso_compare.pairs,
            namerts_final.iso_index/find_iso/usable), else the stored single-process entry. B3 NameRTS is scored on its
            entry (missed_visible, original: missed; a session-level case with nothing selected misses every failing
            test), as NAMERTS_FINAL.md.
  others    EkstaP, the traditional rule, TDAD: the counted entries.
Scoring: missed_visible (visible rule) is the main rule; the original rule (missed) beside it. End-to-end shares are not
taken from these rows (Track E's selection times are timing_unusable); item 7 uses Track F.
Statistics: stats_ab.py's own functions (a1 McNemar, a2 Wilcoxon, holm, descr) on these rows. "Main family": stats_ab
part_a's main family (visible rule: A1 and A2, every tool and benchmark, B3 per project) on these rows; the A2
end-to-end tests have no values here and are not in it (as PAPER_CHECKS.md of 20 Dec, item 4).

  ~/proviso-work/venv-stats/bin/python paper_numbers_20261224.py run results/PAPER_NUMBERS_20261224.json
  ~/proviso-work/venv-stats/bin/python paper_numbers_20261224.py write results/PAPER_NUMBERS_20261224.json \
      results/PAPER_NUMBERS_20261224.md
"""
from __future__ import annotations

import collections
import copy
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time

os.environ.setdefault("PART8_PLAIN", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import stats_ab as SA  # noqa: E402

_ORIG_LOAD, _ORIG_VALUE = SA.load, SA.value
import paper_checks as PC  # noqa: E402,F401  (stats_causes, the 20 Dec item definitions)
import stats_causes as SC  # noqa: E402
import stats_tmcg_20261224 as TM  # noqa: E402
import regen_tmcg_20261224 as RT  # noqa: E402
import namerts_final as NF  # noqa: E402
import nriso_compare as NC  # noqa: E402

RES, W = SA.RES, SA.W
TMP = "/dev/shm/pn1224"
DEV = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(SA.__file__))))
PC20_COMMIT = "231b22cfb"   # results/paper_checks/paper_checks.json behind PAPER_CHECKS.md of 20 Dec (567c3e703)
TOOLS = ["proviso", "testmon", "namerts", "ekstap", "traditional", "tdad"]
NAME = {**SA.NAME, "tdad": "TDAD"}
NEW_MISS_CAUSES = {   # results/NIGHT_WATCH_1221.md, 2026-12-24T08:01Z, item 1 (read-only check of the new databases)
    ("B1", "9bce2eec"): "import-time value: tests/test_telemetry_registry.py::test_registry_matches_the_expected_names "
                        "reads module-level values built at import (testmon's import-time blind spot)",
    ("B3", "sphinx-doc__sphinx-10673"): "test_versioning.py: the module fixture's coverage is credited to the file's "
                                        "first test (test_get_ratio, selected); test_setup_command.py runs setup.py "
                                        "in a subprocess",
    ("B3", "sphinx-doc__sphinx-11445"): "shared fixture credited to the first test (test_versioning.py module fixture)",
    ("B3", "sphinx-doc__sphinx-11510"): "shared fixture credited to the first test (test_versioning.py module fixture)",
    ("B3", "sphinx-doc__sphinx-11544"): "shared fixture credited to the first test (test_versioning.py module fixture)",
}


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


def jload(p):
    try:
        return json.load(open(p))
    except Exception:  # noqa: BLE001
        return None


def r4(x):
    return None if x is None else round(float(x), 4)


# ================================================================================================== the rows
STATE = {"cases": None, "notes": None, "differ": [], "tm": collections.Counter(), "missing_v26": collections.Counter(),
         "nr": collections.Counter(), "nr_unusable": collections.Counter(), "tm_new_rows_unused": []}
TM_SEL = {}   # (bench, id, sc) -> the re-recording's selection side file (W-relative)


def tm_selections():
    for b, f in TM.NEWCASES.items():
        for x in jl(os.path.join(RES, f)):
            if x.get("error"):
                continue
            for sc, v in (x.get("scenarios") or {}).items():
                s = v.get("selections") if isinstance(v, dict) else None
                if isinstance(s, dict) and s.get("file"):
                    TM_SEL[(b, x["id"], sc)] = s["file"]


def load_paper(rowset=None):
    if STATE["cases"] is not None:
        return STATE["cases"], STATE["notes"]
    cases, notes = _ORIG_LOAD("v2.5.1")
    NR = TM.new_rows()
    ps, _ = NC.pairs()
    idx = NF.iso_index(ps, NC.memory_skipped())
    out, seen = [], set()
    for c in cases:
        r6 = SC.rerun_row(c, "rerun-v2.6.0")
        if r6 is None:
            STATE["missing_v26"][c["bench"]] += 1
            continue
        row = copy.deepcopy(r6)
        k, tm = (c["bench"], c["id"]), False
        if k in NR:
            nr = NR[k]
            seen.add(k)
            if TM._strip(nr) != TM._strip(c["row"]):
                STATE["differ"].append(list(k))
            RT.transplant(c["bench"], row, nr, count=False)
            sc = c["sc"]
            st = (row.get(sc) or {}).get("rescore_status") or {}
            if c["redo"] and isinstance(st.get("testmon"), str) and st["testmon"].startswith("not"):
                row[sc]["rescore_status"]["testmon"] = TM.MARK
            tm = True
            STATE["tm"][f"{c['bench']} {c['project']}"] += 1
        nrs = {}
        iso = NF.find_iso(idx, c["bench"], c["project"], str(c["id"]))
        if iso:
            for sc in ("S", "F", "R", "A"):
                x = row.get(sc)
                if not isinstance(x, dict) or sc not in iso:
                    continue
                ie = iso.get(sc)
                if not NF.usable(ie):
                    STATE["nr_unusable"][f"{c['bench']} {sc}"] += 1
                    continue
                e = copy.deepcopy(ie)
                e["namerts_mode"] = "isolated (final rows)"
                x.setdefault("tools", {})["namerts"] = e
                nrs[sc] = True
                STATE["nr"][f"{c['bench']} {sc}"] += 1
        out.append({**c, "row": row, "tmcg": tm, "nr_iso": nrs})
    STATE["tm_new_rows_unused"] = [list(k) for k in NR if k not in seen]
    notes = {**notes, "rows": "Track E rerun-v2.6.0 base; testmon cwdguard-20261224 substituted; NameRTS final rows"}
    STATE["cases"], STATE["notes"] = out, notes
    return out, notes


def _nr_b3(c, rule):
    A = c["row"].get("A") or {}
    e = (A.get("tools") or {}).get("namerts")
    if not isinstance(e, dict) or "error" in e or e.get("did_not_run") or e.get("selected") is None:
        return None, None, None
    fail = set(A.get("failing") or [])
    m = e.get("missed_visible", e.get("missed")) if rule == "visible" else e.get("missed")
    m = set(m or []) & fail
    if c.get("session") and e.get("selected") == 0:
        m = set(fail)
    return e, fail, m


def value(c, tool, rule="visible", od=False):
    if tool == "namerts" and c["bench"] == "B3":
        e, fail, m = _nr_b3(c, rule)
        if e is None:
            return None
        ok = (not m) if fail else None
        if od and ok is not None:
            ts = SA.od_tests(c)
            if ts:
                f2 = fail - ts
                ok = None if not f2 else not (m - ts)
        return {"ok": ok, "share": e.get("time_share"), "e2e": None}
    v = _ORIG_VALUE(c, tool, rule, od)
    return None if v is None else {**v, "e2e": None}


def nosel(c, tool, rule):
    """True when the case is breaking and the tool selects none of its failing tests (None: no scored entry)."""
    if c["bench"] == "B3":
        if tool == "namerts":
            e, fail, m = _nr_b3(c, rule)
            return None if e is None or not fail else fail <= m
        import b3
        r = c["row"]
        if r["id"] not in SA._VIS:
            SA._VIS[r["id"]] = b3._vis_view(r)
        s = (SA._VIS[r["id"]] if rule == "visible" else (r.get("b3") or {})).get(tool)
        return None if s is None else bool(s.get("none_broken_selected"))
    x = c["row"].get(c["sc"]) or {}
    fail = set(x.get("failing") or [])
    e = SA._entry(c, c["sc"], tool)
    key = "missed_visible" if rule == "visible" else "missed"
    if not e or not fail or key not in e:
        return None
    return fail <= set(e[key] or [])


def install():
    SA.load, SA.value = load_paper, value


# ================================================================================================== item 1
def item1(cases):
    sets = {"B1 S": [c for c in cases if c["bench"] == "B1" and c["breaking"]],
            "B1b": [c for c in cases if c["bench"] == "B1b"],
            "B3": [c for c in cases if c["bench"] == "B3"],
            "held-out S": [c for c in cases if c["bench"] == "held-out" and c["breaking"]]}
    out = {}
    for b, cs in sets.items():
        d = {"breaking_cases": len(cs), "all_cases": sum(1 for c in cases if c["bench"] == b.split()[0]), "tools": {}}
        for t in TOOLS:
            v = [value(c, t, "visible") for c in cs]
            o = [value(c, t, "original") for c in cs]
            nv = [x["ok"] for x in v if x and x["ok"] is not None]
            no = [x["ok"] for x in o if x and x["ok"] is not None]
            sv = [nosel(c, t, "visible") for c in cs]
            so = [nosel(c, t, "original") for c in cs]
            d["tools"][NAME[t]] = {"n": len(nv), "complete": sum(nv), "n_original": len(no), "complete_original": sum(no),
                                   "no_failing_selected": sum(1 for x in sv if x), "no_failing_selected_n":
                                   sum(1 for x in sv if x is not None),
                                   "no_failing_selected_original": sum(1 for x in so if x),
                                   "no_entry": len(cs) - len(nv)}
        out[b] = d
    return out


# ================================================================================================== items 2-6
def part_a():
    install()
    SA.OUT = os.path.join(TMP, "a")
    os.makedirs(SA.OUT, exist_ok=True)
    SA.write_a = lambda res: None
    SA._VIS.clear()
    SA.part_a("v2.6.0")
    return json.load(open(os.path.join(SA.OUT, "stats.json")))


def classes():
    return {(x["bench"], x["id"]): x["class"] for x in
            json.load(open(os.path.join(RES, "b1", "import_time_split.json")))["changes"]}


def _a1keep(v):
    return {k: v.get(k) for k in ("n", "valuerts_complete", "other_complete", "both_complete", "valuerts_only",
                                  "other_only", "neither", "diff", "diff_ci", "p", "p_holm")}


def _a2keep(v):
    return {k: v.get(k) for k in ("n", "valuerts_median", "valuerts_mean", "other_median", "other_mean", "median_diff",
                                  "median_diff_ci", "lower", "equal", "higher", "p", "p_holm")} | \
        {"rank_biserial": (v.get("wilcoxon") or {}).get("rank_biserial"), "method": (v.get("wilcoxon") or {}).get("method")}


def item2(st, cases, cl):
    M, O = st["main"], st["original"]
    out = {"family": f"stats_ab part_a main family on these rows ({st['family_sizes']['main']} testable tests; original "
                     f"rule: its own family, {st['family_sizes']['original']} tests)", "benches": {}, "b3_projects": {}}
    for b in ("B1", "B1b", "B3"):
        k = f"A1 {b} ValueRTS vs testmon"
        out["benches"][b] = {"visible": _a1keep(M[k]), "original": _a1keep(O[k + " (original rule)"])}
    for k, v in M.items():
        m = re.fullmatch(r"A1 B3 (\S+) ValueRTS vs testmon", k)
        if m:
            out["b3_projects"][m.group(1)] = {"visible": _a1keep(v), "original": _a1keep(O[k + " (original rule)"])}
    br = [c for c in cases if c["bench"] == "B1" and c["breaking"]]
    imp = [c for c in br if cl.get(("B1", c["id"])) in ("import-time only", "both")]
    oth = [c for c in br if cl.get(("B1", c["id"])) not in ("import-time only", "both")]
    SA._VIS.clear()
    sp = {"import-time (import-time only + both)": imp, "other": oth}
    res = {}
    for lab, cs in sp.items():
        res[lab] = {"cases": len(cs), "classes": dict(collections.Counter(cl.get(("B1", c["id"]), "not classified")
                                                                          for c in cs)),
                    "visible": _a1keep(SA.a1(cs, "testmon", "visible")), "original": _a1keep(SA.a1(cs, "testmon",
                                                                                                    "original"))}
    ps = {k: v["p"] for k, v in M.items() if v.get("p") is not None}
    for lab in res:
        if res[lab]["visible"]["p"] is not None:
            ps["split " + lab] = res[lab]["visible"]["p"]
    adj = SA.holm(ps)
    for lab in res:
        res[lab]["visible"]["p_holm_extended"] = adj.get("split " + lab)
    out["b1_split"] = res
    out["b1_split_family"] = (f"Holm over the main family plus these 2 split tests ({len(ps)} tests); visible rule. "
                              "The original-rule split is not adjusted (raw p).")
    return out


def item3(st, cases):
    M = st["main"]
    b1 = [c for c in cases if c["bench"] == "B1"]
    SA._VIS.clear()
    desc = {NAME[t]: SA.descr(b1, t, "share") for t in TOOLS}
    comp = {}
    for b in ("B1", "B1b", "B3", "held-out"):
        for t in SA.OTHERS:
            k = f"A2 {b} share ValueRTS vs {SA.NAME[t]}"
            comp[k] = _a2keep(M[k])
    return {"b1_s_share": desc, "comparisons": comp}


def item4(cases, cl):
    b1 = [c for c in cases if c["bench"] == "B1"]
    by = collections.defaultdict(list)
    for c in b1:
        by[cl.get(("B1", c["id"]), "not classified")].append(c)
    SA._VIS.clear()
    g = {"import-time only": by["import-time only"], "both": by["both"],
         "import-time (only + both)": by["import-time only"] + by["both"],
         "function body only": by["function body only"], "all": b1}
    for k in sorted(by):
        if k not in g:
            g[k] = by[k]
    return {k: _a2keep(SA.a2(cs, "testmon", "share", label=f"B1 S {k}")) | {"cases": len(cs)} for k, cs in g.items()}


def item5(cases):
    b1 = [c for c in cases if c["bench"] == "B1"]
    sh, short = [], []
    for c in b1:
        v, t = value(c, "proviso"), value(c, "testmon")
        if not v or v.get("share") is None:
            continue
        sh.append(v["share"])
        e = ((c["row"].get("S") or {}).get("tools") or {}).get("proviso") or {}
        m = re.search(r"your edited functions run in (\d+)% of the test time", str(e.get("reason") or ""))
        if m:
            short.append({"project": c["project"], "id": c["id"][:12], "pct": int(m.group(1)), "share": v["share"],
                          "testmon_share": None if not t else t.get("share"), "testmon_rerecorded": c["tmcg"]})
    tm = [x["testmon_share"] for x in short if x["testmon_share"] is not None]
    rest = list(sh)
    for x in short:
        rest.remove(x["share"])
    return {"rows": len(sh), "mean_share": r4(statistics.mean(sh)), "shortcut_rows": len(short),
            "shortcut_share_sum": round(sum(x["share"] for x in short), 3),
            "part_of_mean": r4(sum(x["share"] for x in short) / sum(sh)),
            "mean_without_them": r4(statistics.mean(rest)),
            "testmon_mean_on_them": r4(statistics.mean(tm)), "testmon_median_on_them": r4(statistics.median(tm)),
            "testmon_under_50pct": sum(1 for x in tm if x < 0.5), "testmon_n": len(tm),
            "rerecorded_among_them": sum(1 for x in short if x["testmon_rerecorded"]),
            "by_project": dict(collections.Counter(x["project"] for x in short)), "list": short}


def item6(st, cases):
    M = st["main"]
    ho = [c for c in cases if c["bench"] == "held-out"]
    hf = [{**c, "sc": "F", "breaking": bool((c["row"].get("F") or {}).get("failing"))} for c in ho
          if isinstance(c["row"].get("F"), dict)]
    SA._VIS.clear()
    cost = {}
    for lab, cs in (("S", ho), ("S and F", ho + hf)):
        cost[lab] = _a2keep(SA.a2(cs, "testmon", "share"))
        nm = [c for c in cs if not c.get("release_merge")]
        cost[lab + ", without release merges"] = _a2keep(SA.a2(nm, "testmon", "share"))
        cost[lab + ", release merges"] = sum(1 for c in cs if c.get("release_merge"))
    a2 = {k: _a2keep(v) for k, v in M.items() if k.startswith("A2 held-out share")}
    return {"tm_rerecorded": sum(1 for c in ho if c["tmcg"]),
            "namerts_isolated_scenarios": {sc: sum(1 for c in ho if c["nr_iso"].get(sc)) for sc in ("S", "F")},
            "a2_main": a2, "cost_item5": cost}


# ================================================================================================== item 7
def item7(cases):
    import trackf_e2e as TE
    blocks = jl(os.path.join(TE.TF, "blocks.jsonl"))
    assert not [b for b in blocks if b.get("discarded")]
    tf = TE.last_ok(["rows.jsonl", "rows_makeup.jsonl"])
    v262 = TE.last_ok(["rows_v262.jsonl"])
    fd = os.path.join(RES, "papercheck1224")
    disc = {b["block"] for b in jl(os.path.join(fd, "e2e_final_blocks.jsonl")) if b.get("discarded")}
    first = {}
    for x in jl(os.path.join(fd, "e2e_final_rows.jsonl")):   # as papercheck1224_e2e.report reads them
        if x["block"] not in disc and x["select"].get("rc") == 0 and x["warm"].get("rc") == 0:
            first[x["key"]] = x["select"]["first_s"]
    c26 = {f"b1/{c['project']}/{c['id']}/S": c for c in cases if c["bench"] == "B1"}
    c25 = {f"b1/{c['project']}/{c['id']}/S": c for c in _ORIG_LOAD("v2.5.1")[0] if c["bench"] == "B1"}

    def ent(c, t):
        return (((c or {}).get("row") or {}).get("S") or {}).get("tools", {}).get(t)
    items, miss = [], []
    for k, d in sorted(tf.items()):
        c6, c5 = c26.get(k), c25.get(k)
        p6, tmn, tmo = ent(c6, "proviso"), ent(c6, "testmon"), ent(c5, "testmon")
        u6, u5 = (c6 or {}).get("row", {}).get("universe_s"), (c5 or {}).get("row", {}).get("universe_s")
        e6, e62, et = d.get("v2.6.0"), (v262.get(k) or {}).get("v2.6.2"), d.get("testmon")
        if not (p6 and tmn and tmo and u6 and u5 and e6 and et and p6.get("test_s") is not None
                and tmn.get("test_s") is not None):
            miss.append(k)
            continue
        items.append({"key": k, "project": k.split("/")[1], "universe_s": u6, "u5": u5, "vr_test_s": p6["test_s"],
                      "tm_test_s": tmn["test_s"], "tm_test_s_old": tmo["test_s"], "rerecorded": c6["tmcg"],
                      "vr_pc": e6["per_change_s"], "vr_cold": e6["incl_base_s"],
                      "vr262_pc": (e62 or {}).get("per_change_s"), "vr262_cold": (e62 or {}).get("incl_base_s"),
                      "vr_first": first.get(k),
                      "tm_sel": et["selection_s"],
                      "tm_sel_newdb": tmn.get("selection_s") if c6["tmcg"] else et["selection_s"]})
    V = {"ValueRTS v2.6.0, per change": lambda x: (x["vr_pc"] + x["vr_test_s"]) / x["universe_s"],
         "ValueRTS v2.6.0, cold incl. base": lambda x: (x["vr_cold"] + x["vr_test_s"]) / x["universe_s"],
         "ValueRTS v2.6.2, per change": lambda x: None if x["vr262_pc"] is None else
         (x["vr262_pc"] + x["vr_test_s"]) / x["universe_s"],
         "ValueRTS v2.6.2, cold incl. base": lambda x: None if x["vr262_cold"] is None else
         (x["vr262_cold"] + x["vr_test_s"]) / x["universe_s"],
         "ValueRTS v2.6.2, first selection after recording (TRACKF_E2E_FINAL)": lambda x: None if x["vr_first"] is None
         else (x["vr_first"] + x["vr_test_s"]) / x["universe_s"],
         "testmon (re-recorded rows; Track F selection times)": lambda x: (x["tm_sel"] + x["tm_test_s"]) / x["u5"],
         "testmon (old rows, as TRACKF_E2E.md)": lambda x: (x["tm_sel"] + x["tm_test_s_old"]) / x["u5"],
         "testmon (re-recorded rows; datasette with the re-recording's selection time)":
             lambda x: None if x["tm_sel_newdb"] is None else (x["tm_sel_newdb"] + x["tm_test_s"]) / x["u5"]}
    TMN = "testmon (re-recorded rows; Track F selection times)"

    def summ(xs, n):
        v = [a for a in (V[n](x) for x in xs) if a is not None]
        return {"n": len(v), "median": r4(statistics.median(v)) if v else None,
                "mean": r4(statistics.mean(v)) if v else None, "over_100": sum(a > 1 for a in v)}
    us = sorted(x["universe_s"] for x in items)
    t1, t2 = us[len(us) // 3], us[2 * len(us) // 3]
    bands = {f"small (universe_s < {t1:.1f} s)": [x for x in items if x["universe_s"] < t1],
             f"middle ({t1:.1f} to {t2:.1f} s)": [x for x in items if t1 <= x["universe_s"] < t2],
             f"large (>= {t2:.1f} s)": [x for x in items if x["universe_s"] >= t2]}
    res = {"items": len(items), "missing": miss, "all": {n: summ(items, n) for n in V},
           "bands": {b: {n: summ(xs, n) for n in V} | {"items": len(xs)} for b, xs in bands.items()},
           "projects": {}, "faster_slower": {},
           "rerecorded_items": sum(1 for x in items if x["rerecorded"]),
           "rerecorded_projects": sorted({x["project"] for x in items if x["rerecorded"]}),
           "selection_times_old_db": ("every testmon selection time is Track F's (timed before 24 Dec, on the "
                                      "databases then stored); for the re-recorded items (B1 datasette) it is the "
                                      "old database's selection time beside the new test_s")}
    for p in sorted({x["project"] for x in items}):
        xs = [x for x in items if x["project"] == p]
        res["projects"][p] = {"items": len(xs), **{n: summ(xs, n) for n in V}}
    for tmk in (TMN, "testmon (old rows, as TRACKF_E2E.md)",
                "testmon (re-recorded rows; datasette with the re-recording's selection time)"):
        for n in [n for n in V if n.startswith("ValueRTS")]:
            pairs = [(V[n](x), V[tmk](x)) for x in items if V[n](x) is not None and V[tmk](x) is not None]
            res["faster_slower"][f"{n} | {tmk}"] = {"n": len(pairs), "faster": sum(a < b for a, b in pairs),
                                                    "slower": sum(a > b for a, b in pairs),
                                                    "equal": sum(a == b for a, b in pairs)}
    old = jload(os.path.join(RES, "trackf_e2e.json"))
    res["trackf_e2e_json_testmon"] = (old or {}).get("all", {}).get("testmon")
    fin = jload(os.path.join(RES, "trackf_e2e_final.json")) or {}
    res["trackf_e2e_final_json"] = {"all": {k: v for k, v in (fin.get("all") or {}).items()
                                            if "first selection" in k or k == "testmon"},
                                    "faster_slower": {k: v for k, v in (fin.get("faster_slower") or {}).items()
                                                      if "first selection" in k},
                                    "bands": {b: {k: v for k, v in d.items() if "first selection" in k or k == "testmon"}
                                              for b, d in (fin.get("bands") or {}).items() if isinstance(d, dict)}}
    res["first_selection_items"] = sum(1 for x in items if x["vr_first"] is not None)
    return res


# ================================================================================================== item 8
def item8(cases):
    os.makedirs(os.path.join(TMP, "causes"), exist_ok=True)
    keep = SC.JS
    SC.JS = os.path.join(TMP, "causes", "explore_part8_causes.json")
    install()
    SA._VIS.clear()
    try:
        SC.run()
    finally:
        new = json.load(open(SC.JS))
        SC.JS = keep
    oldf = os.path.join(RES, "stats", "explore_part8_causes.namerts_final.json")
    old = json.load(open(oldf))
    sel = lambda d: {(x["bench"], x["id"], x["sc"]): x for x in d["cases"] if x["tool"] == "testmon"}  # noqa: E731
    O, N = sel(old), sel(new)
    benches = ["B1", "held-out", "B1b", "B3"]
    lab = lambda x: x["cause"] + ("" if not x.get("name") else f" ({x['name']})")  # noqa: E731
    tab = {}
    for d, nm in ((O, "old"), (N, "new")):
        t = collections.defaultdict(lambda: collections.Counter())
        for x in d.values():
            t[lab(x)][x["bench"]] += 1
            t["all incomplete"][x["bench"]] += 1
        tab[nm] = {k: {b: v[b] for b in benches} for k, v in t.items()}
    gone = sorted(set(O) - set(N))
    came = sorted(set(N) - set(O))

    def brief(x, k):
        key = None
        for (b, pre), why in NEW_MISS_CAUSES.items():
            if b == x["bench"] and (x["id"].startswith(pre) or x["id"].split("::")[0] == pre):
                key = why
        return {"bench": x["bench"], "project": x["project"], "id": x["id"], "sc": x["sc"],
                "missed_visible": x["missed_visible"], "missed_original": x["missed_original"], "cause": lab(x),
                "tests": x["tests"][:8], "diagnosed_24dec": key}
    rerec = {(c["bench"], c["id"]) for c in cases if c["tmcg"]}
    changed = []
    for k in sorted(set(O) & set(N)):
        if (k[0], k[1]) in rerec and (O[k]["missed_visible"] != N[k]["missed_visible"] or lab(O[k]) != lab(N[k])):
            changed.append({"case": list(k), "old": [O[k]["missed_visible"], lab(O[k])],
                            "new": [N[k]["missed_visible"], lab(N[k])]})
    out = {"source_old": "results/stats/explore_part8_causes.namerts_final.json (CAUSES_ALL_TOOLS.md, counted testmon "
                         "rows)", "new_written": new["written"], "match": new.get("match"), "table": tab,
           "no_longer_incomplete": [brief(O[k], k) for k in gone], "newly_incomplete": [brief(N[k], k) for k in came],
           "same_case_changed": changed,
           "new_cases": [brief(x, k) for k, x in sorted(N.items())]}
    out["affected"] = affected(cases)
    return out


def affected(cases):
    """testmon's affected-tests rows (AFFECTED_VS_FAILING's plain reference, `skipped_func`): per benchmark, pair-
    scenarios safe by affected tests (skipped_func == 0) against safe by failing tests (visible rule; original
    beside), old (counted rows) and new (re-recorded entries)."""
    old_cases = {(c["bench"], c["id"]): c for c in _ORIG_LOAD("v2.5.1")[0]}
    res = {}
    for lab, getrow in (("new", lambda c: c["row"]), ("old", lambda c: old_cases[(c["bench"], c["id"])]["row"])):
        per = collections.defaultdict(list)
        for c in cases:
            row = getrow(c)
            for sc in SC.scs(c):
                if not isinstance(row.get(sc), dict):
                    continue
                e = SA._entry({"row": row}, sc, "testmon")
                if not e:
                    continue
                m = SC.missed(c, row, sc, "testmon")
                if m is None:
                    continue
                k = e.get("skipped_func")
                brk = bool((row.get(sc) or {}).get("failing")) if c["bench"] != "B3" else True
                per[c["bench"]].append({"aff": None if k is None else k == 0, "fv": not m[0], "fo": not m[1],
                                        "brk": brk, "case": f"{c['project']} {c['id'][:40]} {sc}", "rerec": c["tmcg"]})
        d = {}
        for b, xs in per.items():
            ys = [x for x in xs if x["aff"] is not None]
            for rule in ("fv", "fo"):
                d.setdefault(b, {})[rule] = {"n": len(ys), "not_computable": len(xs) - len(ys),
                                             "both": sum(x["aff"] and x[rule] for x in ys),
                                             "affected_only": sum(x["aff"] and not x[rule] for x in ys),
                                             "failing_only": sum((not x["aff"]) and x[rule] for x in ys),
                                             "neither": sum((not x["aff"]) and not x[rule] for x in ys)}
            bk = [x for x in ys if x["brk"]]
            d[b]["breaking_safe_by_affected_but_incomplete"] = {
                "k": sum(1 for x in bk if x["aff"] and not x["fv"]), "n": len(bk),
                "cases": [x["case"] for x in bk if x["aff"] and not x["fv"]][:40]}
        res[lab] = d
    st = jload(os.path.join(RES, "stats", "explore_part8_affected.namerts_final.json")) or {}
    res["stored_old_tables"] = {k: v.get("aff/fail_v") for k, v in (st.get("tables") or {}).items() if k.endswith("|testmon")}
    return res


# ================================================================================================== item 9
def _tm_new_list(c, sc):
    """(selection list incl. always added, or None for the full suite, or 'missing') of the re-recorded testmon run"""
    f = TM_SEL.get((c["bench"], c["id"], sc))
    d = jload(os.path.join(W, f)) if f else None
    if d is None or "testmon" not in d:
        return "missing"
    if d["testmon"] is None:
        return None
    return list(d["testmon"]) + list(d.get("testmon_always_added") or [])


def _tm_old_list(row, sc):
    f = ((row.get(sc) or {}).get("selections") or {}).get("file")
    d = jload(os.path.join(W, f)) if f else None
    if d is None or "testmon" not in d:
        return "missing"
    if d["testmon"] is None:
        return None
    return list(d["testmon"]) + list(d.get("testmon_always_added") or [])


def _base(row, sc):
    x = row.get(sc) or {}
    f = (x.get("selections") or {}).get("file") or (x.get("selections_rerun") or {}).get("file")
    if not f:
        return None
    d = os.path.dirname(os.path.join(W, f))
    for _ in range(4):
        p = os.path.join(d, "base_outcomes.json")
        if os.path.exists(p):
            return jload(p)
        d = os.path.dirname(d)
    return None


def _expand(sel, U):
    files = collections.defaultdict(set)
    for t in U:
        files[t.split("::", 1)[0]].add(t)
    s = set()
    for n in sel:
        s |= {n} if "::" in n else files.get(n, set())
    return s


def gap_recompute(r, row, sc, have, plain, U, edited):
    """design_audit.gap's rule (9f-2) with testmon's selection `have` (a set); r: the audit row (stored), row: the case's
    row (for the Track E selection)"""
    import design_audit_report as DR
    side = jload(DR.side_path(r)) or {}
    att = side.get("att") or {}
    raw = jload(os.path.join(W, ((row.get(sc) or {}).get("selections_rerun") or {}).get("file") or "-"))
    raw = (raw or {}).get("v2.6.0", "missing")
    if raw == "missing" or raw is None:
        return {"error": "Track E selection missing or full suite"}
    tot = sum(plain.get(t) or 0 for t in U) or 1.0
    E = sorted(set(raw) - have - edited)
    by_file = collections.defaultdict(set)
    for t in U:
        by_file[t.split("::", 1)[0]].add(t)
    sel = set(raw)
    tc = collections.Counter()
    for t in E:
        a = att.get(t) or {}
        f = t.split("::", 1)[0]
        bf = by_file.get(f, set())
        whole = bf <= sel and 0 < len(bf & have) < len(bf)
        if a.get("always") or (a.get("linked") and not a.get("own")):
            c = "fixture_or_session"
        elif whole:
            c = "whole_file"
        elif a.get("own"):
            c = "function_vs_line"
        else:
            c = "other"
        tc[c] += (plain.get(t) or 0) / tot
    return {"extra_tests": len(E), "cause_share": {k: round(v, 4) for k, v in tc.items()},
            "row_cause": max(tc, key=tc.get) if tc else None, "att_found": bool(att)}


def item9a(cases):
    import design_audit_report as DR
    import design_audit_9f2 as D9
    rows, pend, _, _ = DR.load()
    cnt = DR.counted()
    ok = {k: r for k, r in rows.items() if k[0] == "b1" and (k[0], k[1]) not in pend and k in cnt
          and r.get("reproduced") is True and not r.get("error")}
    byid = {(c["project"], c["id"]): c for c in cases if c["bench"] == "B1"}
    fbo = [r for r in ok.values() if r.get("changed_functions") and not r.get("keys") and not r.get("module_level")
           and not r.get("new_src") and not r.get("agent_tests")]
    stored_gap = json.load(open(os.path.join(RES, "audit", "design_audit_9f2.json")))
    val, new_rows, recalc = [], [], []
    for r in fbo:
        g = r.get("gap") if isinstance(r.get("gap"), dict) else None
        c = byid.get((r["project"], r["id"]))
        if c is None or g is None:
            continue
        sc = r["sc"]
        base = _base(c["row"], sc)
        if not base:
            continue
        U = [t for t, v in base.items()]
        plain = {t: v[1] for t, v in base.items()}
        tf = set(c["row"].get("test_files") or []) if isinstance(c["row"].get("test_files"), list) else set()
        edited = {t for t in U if t.split("::", 1)[0] in tf}
        if g.get("more") and len(val) < 40 and not c["tmcg"]:
            have = _tm_old_list(c["row"], sc)
            if have != "missing":
                have = set(U) if have is None else _expand(have, U)
                x = gap_recompute(r, c["row"], sc, have, plain, U, edited)
                val.append({"id": r["id"][:10], "project": r["project"], "sc": sc, "stored": g.get("cause_share"),
                            "stored_extra": g.get("extra_tests"), "recomputed": x.get("cause_share"),
                            "recomputed_extra": x.get("extra_tests")})
        if not c["tmcg"]:
            continue
        tme = (((c["row"].get(sc) or {}).get("tools") or {}).get("testmon"))
        vs, ts = (r.get("default") or {}).get("time_share"), (tme or {}).get("time_share")
        e = {"project": r["project"], "id": r["id"], "sc": sc, "share_v26": vs, "share_testmon_old": g.get("share_testmon"),
             "share_testmon_new": ts, "more_old": g.get("more"), "more_new": bool(vs is not None and ts is not None
                                                                                  and vs > ts)}
        if e["more_new"]:
            have = _tm_new_list(c, sc)
            if have == "missing":
                e["error"] = "re-recorded selection missing"
            else:
                have = set(U) if have is None else _expand(have, U)
                e.update(gap_recompute(r, c["row"], sc, have, plain, U, edited))
        recalc.append(e)
    # the new table: stored rows, the re-recorded rows replaced
    rk = {(e["project"], e["id"], e["sc"]): e for e in recalc}
    per = collections.defaultdict(lambda: {"rows": 0, "pts": 0.0})
    more = 0
    not_more = 0
    for r in fbo:
        g = r.get("gap") if isinstance(r.get("gap"), dict) else None
        if g is None or not g.get("testmon_valid"):
            continue
        k = (r["project"], r["id"], r["sc"])
        if k in rk:
            e = rk[k]
            if not e["more_new"]:
                not_more += 1
                continue
            cs = dict(e.get("cause_share") or {})
        else:
            if not g.get("more"):
                not_more += 1
                continue
            cs = dict(g.get("cause_share") or {})
        if r.get("fallback"):
            cs = {"fallback": sum(cs.values())}
        more += 1
        rc = max(cs, key=cs.get) if cs else None
        per[str(rc)]["rows"] += 1
        for cc, v in cs.items():
            per[str(cc)]["pts"] += 100 * v
    return {"rows_counted": len(ok), "function_body_only": len(fbo), "more_old": stored_gap["more"],
            "not_more_old": stored_gap["not_more"], "per_cause_old": stored_gap["per_cause"],
            "more_new": more, "not_more_new": not_more, "per_cause_new": {k: {"rows": v["rows"], "pts": round(v["pts"], 1)}
                                                                          for k, v in per.items()},
            "rerecorded_rows": recalc, "validation_on_old_testmon": val,
            "names": {str(k): v for k, v in D9.NAMES.items()}}


def item9b(cases):
    import sim10
    T, bad = sim10.trace_rows()
    byk = {(c["bench"], c["row"]["id"]): c for c in cases if c["bench"] != "held-out"}
    val, changed = [], []
    T2 = {}
    for k, r in T.items():
        b, rid, sc = k
        c = byk.get((b, rid))
        T2[k] = r
        if c is None:
            continue
        side = jload(os.path.join(W, r.get("side") or "-")) or {}
        only = side.get("only_func")
        ln = r.get("line") or {}
        d = r.get("default") or {}
        need = c["tmcg"] or (ln.get("changed") and len(val) < 40)
        base = _base(c["row"], sc) or {}
        plain = {t: (v[1] or 0) for t, v in base.items()}
        if not need or not only or d.get("time_share") is None or not plain:
            if c["tmcg"]:
                changed.append({"key": list(k), "project": r["project"], "why": "no only_func tests, share or "
                                "base durations", "line_changed_old": bool(ln.get("changed"))})
            continue
        # b1.score: time_share = sum of base durations of the selection / sum over the universe; universe taken
        # as base_outcomes' keys (as 9a); tests of edited test files are always added back, so never dropped
        tot = (d["test_s"] / d["time_share"]) if d.get("test_s") and d.get("time_share") else (sum(plain.values()) or 1e-9)
        tf = set(c["row"].get("test_files") or []) if isinstance(c["row"].get("test_files"), list) else set()
        fail = set(r.get("failing") or [])

        def line_entry(have):
            drop = sorted(t for t in only if t not in have and t.split("::", 1)[0] not in tf)
            if not drop:
                return None, []
            ts = d["time_share"] - sum(plain.get(t) or 0 for t in drop) / tot
            df = set(drop) & fail
            return {"time_share": round(ts, 4), "missed": sorted(set(d.get("missed") or []) | df),
                    "missed_visible": sorted(set(d.get("missed_visible") or []) | df)}, drop
        if not c["tmcg"]:
            old = _tm_old_list(c["row"], sc)
            if old in ("missing", None):
                continue
            e, drop = line_entry(set(old))
            val.append({"key": list(k), "stored_share": (ln.get("entry") or {}).get("time_share"),
                        "recomputed_share": None if e is None else e["time_share"],
                        "stored_dropped": len(ln.get("dropped_raw") or []), "recomputed_dropped": len(drop)})
            continue
        new = _tm_new_list(c, sc)
        tme = (((c["row"].get(sc) or {}).get("tools") or {}).get("testmon"))
        if new == "missing" or not isinstance(tme, dict) or any(x in tme for x in ("error", "not_valid", "not_run",
                                                                                     "skipped")):
            nl = {"changed": False, "testmon_valid": False, "why": "re-recorded selection missing or not valid"}
        elif new is None:
            nl = {"changed": False, "testmon_valid": True, "why": "testmon full suite"}
        else:
            e, drop = line_entry(set(new))
            nl = {"changed": e is not None, "testmon_valid": True, **({"entry": e, "dropped_raw": drop,
                                                                        "dropped_failing": sorted(set(drop) & fail)}
                                                                       if e else {})}
        r2 = dict(r)
        r2["line"] = {**(ln or {}), **nl}
        if not nl["changed"]:
            r2["line"].pop("entry", None)
        T2[k] = r2
        changed.append({"key": list(k), "project": r["project"], "line_changed_old": bool(ln.get("changed")),
                        "line_changed_new": nl["changed"], "share_old": (ln.get("entry") or d).get("time_share"),
                        "share_new": ((nl.get("entry") or d) or {}).get("time_share"),
                        "dropped_failing_new": nl.get("dropped_failing", [])})
    # sim10's safety and cost tables on T2 and these rows
    cs = []
    for c in cases:
        if c["bench"] == "held-out":
            continue
        cs.append(c)
        if c["bench"] == "B1" and isinstance(c["row"].get("F"), dict):
            cs.append({**c, "sc": "F", "breaking": bool((c["row"].get("F") or {}).get("failing"))})
    groups = collections.defaultdict(list)
    for c in cs:
        if (c["bench"], c["row"]["id"], c["sc"]) in T2:
            groups[(c["bench"], c["sc"])].append(c)
    CUR = {"var": None}

    def val_var(c, tool, rule="visible", od=False):
        v = value(c, tool, rule, od)
        if tool != "proviso" or CUR["var"] is None:
            return v
        r = T2.get((c["bench"], c["row"]["id"], c["sc"]))
        if r is None:
            return None
        e = sim10.entry(r, CUR["var"])
        miss = e.get("missed_visible") if rule == "visible" else e.get("missed")
        return {**(v or {}), "ok": (not miss) if c.get("breaking") else None, "share": e.get("time_share"), "e2e": None}
    SA.value = val_var
    SA._VIS.clear()
    safety, cost = {}, {}
    try:
        for (b, sc), xs in sorted(groups.items()):
            br = [c for c in xs if c.get("breaking")]
            for var in sim10.VARS:
                for rule, key in (("visible", "missed_visible"), ("original", "missed")):
                    safety[f"{b} {sc} {var} {rule}"] = {"n": len(br), "complete": sum(
                        1 for c in br if not sim10.entry(T2[(b, c["row"]["id"], sc)], var).get(key))}
                CUR["var"] = var
                cost[f"{b} {sc} {var}"] = _a2keep(SA.a2(xs, "testmon", "share"))
                CUR["var"] = None
    finally:
        SA.value = value
        CUR["var"] = None
    old = jload(os.path.join(RES, "stats", "sim10.json")) or {}
    return {"rerecorded_rows": changed, "validation_on_old_testmon": val, "safety_new": safety, "cost_new": cost,
            "cost_old": {k: {x: v.get(x) for x in ("n", "valuerts_median", "valuerts_mean", "other_median", "other_mean",
                                                   "lower", "equal", "higher", "p")}
                         for k, v in (old.get("cost") or {}).items()}}


def _tm_order(c, sel_list, OR):
    base, _ = OR.base_outcomes(c)
    if not base:
        return None
    dur = {n: v[1] for n, v in base.items()}
    U = list(base.keys())
    tools = (c["row"][c["sc"]].get("tools") or {})
    total = (tools.get("run_all") or {}).get("test_s") or sum(dur.get(n) or 0 for n in U) or 1e-9
    e = tools.get("testmon")
    mark = None
    if not isinstance(e, dict) or any(k in e for k in ("error", "not_valid", "not_run", "skipped")):
        sel_list, mark = None, "not valid: full suite"
    if sel_list == "missing":
        sel_list, mark = None, "selection missing: full suite"
    if sel_list is None:
        sel = list(U)
        mark = mark or "full suite"
    else:
        s = _expand(sel_list, U)
        sel = [n for n in U if n in s] + sorted(n for n in s if n not in set(U))
    fv, fo = OR.caught(c, "testmon")
    ent = {"mark": mark, "selected": len(sel), "caught_visible": len(fv), "caught_original": len(fo), "orders": {}}
    for o in ("O0", "O1", "OR"):
        for g in ("file", "test"):
            seq = OR.order(sel, o, dur, g, {}, fv if o == "OR" else ())
            tv, to = OR.t1(seq, dur, fv, total), OR.t1(seq, dur, fo, total)
            ent["orders"][f"{o}/{g}"] = {"T1": tv, "T1_original": to,
                                         "D": {str(b): (tv is not None and tv <= b) for b in OR.BUDGETS}}
    return ent


def item9c(cases):
    import ordering as OR
    st = json.load(open(os.path.join(RES, "stats", "ordering.json")))
    rows = st["cases"]
    old_cases = {(c["bench"], c["id"]): c for c in _ORIG_LOAD("v2.5.1")[0]}
    byk = {(c["bench"], c["row"]["id"], c["sc"]): c for c in cases if c["breaking"]}
    new_rows, val, rep = [], [], []
    for r in rows:
        c = byk.get((r.get("bench"), r.get("id"), r.get("sc")))
        if c is None or not c["tmcg"] or "tools" not in r:
            new_rows.append(r)
            continue
        oc = {**c, "row": old_cases[(c["bench"], c["id"])]["row"]}
        # validation: the old selection on the counted row against the stored entry (Track E's row has the same
        # testmon entry as the counted row, so the old run is the stored one)
        eo = _tm_order(oc, _tm_old_list(oc["row"], c["sc"]), OR) if len(val) < 30 else None
        if eo is not None:
            so = (r["tools"].get("testmon") or {}).get("orders", {})
            val.append({"key": [r["bench"], r["id"][:40], r["sc"]], "equal": all(
                (so.get(k) or {}).get("T1") == v["T1"] for k, v in eo["orders"].items())})
        en = _tm_order(c, _tm_new_list(c, c["sc"]), OR)
        r2 = copy.deepcopy(r)
        if en is not None:
            r2["tools"]["testmon"] = en
        rep.append({"key": [r["bench"], r["project"], r["id"][:40], r["sc"]],
                    "old_T1_O1_file": ((r["tools"].get("testmon") or {}).get("orders", {}).get("O1/file") or {}).get("T1"),
                    "new_T1_O1_file": None if en is None else en["orders"]["O1/file"]["T1"]})
        new_rows.append(r2)
    t_old, p_old = OR.report(rows)
    t_new, p_new = OR.report(new_rows)
    pick = lambda t: [l for l in t.split("\n") if l.startswith("| testmon |") or l.startswith("## ")]  # noqa: E731
    return {"validation": val, "rerecorded": rep, "primary_old": p_old, "primary_new": p_new,
            "testmon_lines_old": pick(t_old), "testmon_lines_new": pick(t_new),
            "primary_v_lines_new": [l for l in t_new.split("\n") if l.startswith("| B")]}


# ================================================================================================== item 10
def item10(res):
    old = json.loads(subprocess.run(["git", "-C", DEV, "show",
                                     f"{PC20_COMMIT}:research/v2/results/paper_checks/paper_checks.json"],
                                    capture_output=True, text=True).stdout)
    out = []
    M = res["_main"]

    def add(fig, a, b, pp=None):
        if a != b:
            out.append({"figure": fig, "old": a, "new": b, "pp": pp})
    for k, ov in old["4"]["a"]["main"].items():
        nv = M.get(k)
        if not nv:
            continue
        if ov.get("valuerts_complete") is not None:
            for f in ("n", "valuerts_complete", "other_complete", "valuerts_only", "other_only"):
                add(f"{k}: {f}", ov.get(f), nv.get(f))
            for f, nn in (("valuerts_complete", "n"), ("other_complete", "n")):
                if ov.get(nn) and nv.get(nn) and (ov[f] / ov[nn] != nv[f] / nv[nn]):
                    add(f"{k}: {f} share", r4(ov[f] / ov[nn]), r4(nv[f] / nv[nn]),
                        round(100 * (nv[f] / nv[nn] - ov[f] / ov[nn]), 2))
            add(f"{k}: p", ov.get("p"), nv.get("p"))
        elif ov.get("valuerts_median") is not None:
            for f in ("n", "lower", "equal", "higher"):
                add(f"{k}: {f}", ov.get(f), nv.get(f))
            for f in ("valuerts_median", "valuerts_mean", "other_median", "other_mean"):
                if ov.get(f) is not None and nv.get(f) is not None:
                    add(f"{k}: {f}", ov[f], nv[f], round(100 * (nv[f] - ov[f]), 2))
            add(f"{k}: p", ov.get("p"), nv.get("p"))
    for k, ov in old["4"]["b"].items():
        nv = res["4"].get(k)
        if not nv or not ov.get("n"):
            continue
        for f in ("n", "lower", "equal", "higher"):
            add(f"by kind {k}: {f}", ov.get(f), nv.get(f))
        for f in ("valuerts_median", "valuerts_mean", "other_median", "other_mean"):
            add(f"by kind {k}: {f}", ov.get(f), nv.get(f), round(100 * (nv[f] - ov[f]), 2))
        add(f"by kind {k}: p", ov.get("p"), nv.get("p"))
    oc, nc = old["4"]["c"], res["5"]
    for f in ("rows", "shortcut_rows"):
        add(f"90% shortcut: {f}", oc.get(f), nc.get(f))
    for f in ("mean_share", "part_of_mean", "mean_without_them", "testmon_mean_on_them", "testmon_median_on_them"):
        add(f"90% shortcut: {f}", oc.get(f), nc.get(f), round(100 * (nc[f] - oc[f]), 2))
    for k, ov in old["5"].items():
        nv = res["6"]["cost_item5"].get(k)
        if isinstance(ov, dict) and isinstance(nv, dict):
            for f in ("n", "lower", "equal", "higher"):
                add(f"held-out cost {k}: {f}", ov.get(f), nv.get(f))
            for f in ("valuerts_median", "valuerts_mean", "other_median", "other_mean"):
                add(f"held-out cost {k}: {f}", ov.get(f), nv.get(f), round(100 * (nv[f] - ov[f]), 2))
            add(f"held-out cost {k}: p", ov.get("p"), nv.get("p"))
        elif not isinstance(ov, dict) and nv is not None:
            add(f"held-out cost {k}", ov, nv)
    o6 = old["6"]["isolated_substituted"]
    n6 = res["3"]["b1_s_share"]["NameRTS"]
    for f in ("n", "mean", "median"):
        add(f"NameRTS B1 S share (20 Dec: isolated substituted for 5 projects; now: final rows): {f}", o6.get(f),
            n6.get(f), None if f == "n" else round(100 * (n6[f] - o6[f]), 2))
    big = [x for x in out if x["pp"] is not None and abs(x["pp"]) > 0.5]
    rest = [x for x in out if x not in big]
    return {"source": f"git {PC20_COMMIT}: results/paper_checks/paper_checks.json (PAPER_CHECKS.md of 20 Dec, "
                      "567c3e703); items 4a (Part A main family), 4b, 4c, 5 and 6", "over_0_5pp": big, "other": rest}


# ================================================================================================== run
def run(outj):
    t0 = time.time()
    os.makedirs(TMP, exist_ok=True)
    tm_selections()
    install()
    cases, notes = load_paper()
    cl = classes()
    st = part_a()
    res = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "script": "research/v2/paper_numbers_20261224.py",
           "rows": {"cases": dict(collections.Counter(c["bench"] for c in cases)),
                    "cases_without_track_e_row": dict(STATE["missing_v26"]),
                    "testmon_substituted": dict(STATE["tm"]), "testmon_other_fields_differ": STATE["differ"],
                    "testmon_new_rows_not_counted": STATE["tm_new_rows_unused"],
                    "namerts_isolated_substituted": dict(STATE["nr"]), "namerts_isolated_unusable": dict(STATE["nr_unusable"]),
                    "family_sizes": st["family_sizes"], "counts": st["counts"]},
           "_main": {k: (_a1keep(v) if "A1" in k else _a2keep(v)) for k, v in st["main"].items()}}
    steps = (("1", lambda: item1(cases)), ("2", lambda: item2(st, cases, cl)), ("3", lambda: item3(st, cases)),
             ("4", lambda: item4(cases, cl)), ("5", lambda: item5(cases)), ("6", lambda: item6(st, cases)),
             ("7", lambda: item7(cases)), ("8", lambda: item8(cases)), ("9a", lambda: item9a(cases)),
             ("9b", lambda: item9b(cases)), ("9c", lambda: item9c(cases)))
    for k, f in steps:
        t = time.time()
        install()
        SA._VIS.clear()
        try:
            res[k] = f()
        except Exception as e:  # noqa: BLE001
            import traceback
            res[k] = {"error": repr(e)[:400], "trace": traceback.format_exc()[-1500:]}
        print(k, "done", round(time.time() - t, 1), "s", "ERROR " + res[k]["error"] if "error" in res[k] else "",
              flush=True)
    try:
        res["10"] = item10(res)
    except Exception as e:  # noqa: BLE001
        res["10"] = {"error": repr(e)[:400]}
    res["seconds"] = round(time.time() - t0)
    json.dump(res, open(outj + ".new", "w"), indent=1, default=str)
    os.replace(outj + ".new", outj)
    shutil.rmtree(TMP, ignore_errors=True)
    print("wrote", outj, res["seconds"], "s")


# ================================================================================================== write
def pc(x, d=1):
    return "–" if x is None else f"{100 * x:.{d}f}%"


def pv(p):
    return "–" if p is None else (f"{p:.2g}" if p < 0.001 else f"{p:.3f}")


def a1s(v):
    if not v or not v.get("n"):
        return "n 0"
    n = v["n"]
    return (f"n {n}: ValueRTS {v['valuerts_complete']} ({pc(v['valuerts_complete'] / n)}), testmon {v['other_complete']} "
            f"({pc(v['other_complete'] / n)}); only VR {v['valuerts_only']}, only testmon {v['other_only']}; p "
            f"{pv(v.get('p'))}" + (f", Holm {pv(v.get('p_holm'))}" if v.get("p_holm") is not None else ""))


def write(js, md):
    r = json.load(open(js))
    R = r["rows"]
    L = ["# Numbers for the paper (24 Dec 2026)", "",
         "**Scoring:** the visible rule is the main scoring (`missed_visible`: a test file that fails to import or "
         "collect counts as caught when the tool's own run of its selection shows the error; results/SCORING_VISIBLE.md); "
         "the original rule (`missed`) is given beside it wherever a completeness figure appears.", "",
         f"Written {r['written']} by `research/v2/paper_numbers_20261224.py` (numbers: "
         "`results/PAPER_NUMBERS_20261224.json`). Stored data only: no tool, test or recording run; no row changed; "
         "**no B1c row read**.", "",
         "**Source rows** (every item, unless it names others): the paper's case set (stats_ab.load: "
         + ", ".join(f"{b} {n}" for b, n in R["cases"].items()) + "), one row per case: **ValueRTS** = the v2.6.0 "
         "default rows (Track E, `rerun-v2.6.0/rows.jsonl` per benchmark/project), which equal the final tool's "
         f"selections (cases without a Track E row: {R['cases_without_track_e_row'] or 'none'}); **testmon** = the "
         "counted entries with the 24 Dec re-recordings substituted (`results/b1/datasette/testmon-cwdguard-20261224/"
         "rows.jsonl`, `results/b1b/testmon-cwdguard-20261224/rows.jsonl`, `results/b3/testmon-cwdguard-20261224/"
         "rows.jsonl`: " + ", ".join(f"{k} {v}" for k, v in R["testmon_substituted"].items())
         + f"; other fields differing from the counted row: {len(R['testmon_other_fields_differ'])}; re-recorded rows "
         f"not in the case set: {len(R['testmon_new_rows_not_counted'])}; B1 dask's 2 short pairs not re-recorded, "
         "flagged \"testmon recording short\"); **NameRTS** = the final rows (namerts_final.py: isolated entry where "
         "the pair has one, `results/namerts_isolation_full.json` and `results/cloud/nriso/*.json`; else the stored "
         "single-process entry; isolated scenario entries used: " + ", ".join(f"{k} {v}" for k, v in
                                                                             R["namerts_isolated_substituted"].items())
         + "); **EkstaP, traditional rule, TDAD** = the counted entries (`rows.w*.jsonl`, B1b/B3 rows as stats_ab). "
         "Statistics: stats_ab.py's functions. **Main family** = stats_ab part_a's main family (visible rule; A1 and "
         f"A2 share, every tool and benchmark, B3 per project) on these rows: {R['family_sizes']['main']} testable "
         f"tests (original rule: own family, {R['family_sizes']['original']}). End-to-end tests are not in it (Track "
         "E's selection times are timing_unusable; as PAPER_CHECKS.md of 20 Dec); item 7 uses Track F.", ""]
    # ---------------------------------------------------------------- 1
    L += ["## 1. Complete cases and cases with no failing test selected", "",
          "Breaking cases only (B1 S and held-out S: pairs with a failing test in S; B1b, B3: every counted case). "
          "*n*: cases where the tool has a scored entry. Complete: no failing test missed. No failing test selected: "
          "every failing test missed; its *n* leaves out cases whose stored `failing` list is empty (B1b: 9 cases, "
          "counted as complete by stats_ab, with no failing test to select). Visible rule, original rule in "
          "brackets.", "",
          "| Benchmark | Tool | Complete / n (original) | No failing test selected / n (original) | No scored entry |",
          "|---|---|---|---|---|"]
    for b, d in r["1"].items():
        for t, v in d["tools"].items():
            if not v["n"] and not v["no_entry"]:
                continue
            L.append(f"| {b} ({d['breaking_cases']} breaking of {d['all_cases']}) | {t} | {v['complete']} / {v['n']} "
                     f"({pc(v['complete'] / v['n']) if v['n'] else '–'}; original {v['complete_original']} / "
                     f"{v['n_original']}) | {v['no_failing_selected']} / {v['no_failing_selected_n']} (original "
                     f"{v['no_failing_selected_original']}) | {v['no_entry']} |")
    # ---------------------------------------------------------------- 2
    x = r["2"]
    L += ["", "## 2. ValueRTS against testmon, A1 (complete cases; McNemar)", "", f"Family: {x['family']}.", "",
          "| Set | Visible rule (main) | Original rule |", "|---|---|---|"]
    for b, v in x["benches"].items():
        L.append(f"| {b} | {a1s(v['visible'])} | {a1s(v['original'])} |")
    for p, v in x["b3_projects"].items():
        L.append(f"| B3 {p} | {a1s(v['visible'])} | {a1s(v['original'])} |")
    L += ["", f"B1 split by kind of change (results/b1/import_time_split.json classes; {x['b1_split_family']}):", "",
          "| B1 breaking pairs | Cases | Classes | Visible rule | Holm (extended) | Original rule |", "|---|---|---|---|---|---|"]
    for lab, v in x["b1_split"].items():
        L.append(f"| {lab} | {v['cases']} | {', '.join(f'{k} {n}' for k, n in v['classes'].items())} | "
                 f"{a1s(v['visible'])} | {pv(v['visible'].get('p_holm_extended'))} | {a1s(v['original'])} |")
    # ---------------------------------------------------------------- 3
    x = r["3"]
    L += ["", "## 3. Share of test time", "", "B1 scenario S, every pair (608), per tool:", "",
          "| Tool | n | Mean | Median |", "|---|---|---|---|"]
    for t, v in x["b1_s_share"].items():
        L.append(f"| {t} | {v['n']} | {pc(v['mean'])} | {pc(v['median'])} |")
    L += ["", "ValueRTS against each tool (A2, Wilcoxon signed-rank; Holm: main family):", "",
          "| Comparison | n | ValueRTS mean / median | other mean / median | VR lower / equal / higher | p | Holm p |",
          "|---|---|---|---|---|---|---|"]
    for k, v in x["comparisons"].items():
        if not v.get("n"):
            L.append(f"| {k} | 0 | – | – | – | – | – |")
            continue
        L.append(f"| {k[3:]} | {v['n']} | {pc(v['valuerts_mean'])} / {pc(v['valuerts_median'])} | "
                 f"{pc(v['other_mean'])} / {pc(v['other_median'])} | {v['lower']} / {v['equal']} / {v['higher']} | "
                 f"{pv(v['p'])} | {pv(v.get('p_holm'))} |")
    # ---------------------------------------------------------------- 4
    L += ["", "## 4. By kind of change, B1 scenario S, ValueRTS against testmon (share of test time)", "",
          "Classes: results/b1/import_time_split.json (import_split.classify, rule f2fa346; regenerated 24 Dec "
          "d34c5e9d8, classes unchanged). p: Wilcoxon, raw (not in a Holm family; \"all\" is the main family's B1 "
          "test).", "",
          "| Kind | n | ValueRTS mean / median | testmon mean / median | VR lower / equal / higher | p |",
          "|---|---|---|---|---|---|"]
    for k, v in r["4"].items():
        if v.get("n"):
            L.append(f"| {k} | {v['n']} | {pc(v['valuerts_mean'])} / {pc(v['valuerts_median'])} | "
                     f"{pc(v['other_mean'])} / {pc(v['other_median'])} | {v['lower']} / {v['equal']} / {v['higher']} | "
                     f"{pv(v['p'])} |")
    # ---------------------------------------------------------------- 5
    x = r["5"]
    L += ["", "## 5. Whole-suite shortcut: \"your edited functions run in N% of the test time\" (B1 S)", "",
          f"Rows whose v2.6.0 reason is the shortcut (PLAN.md 9 Part B; Track E rows' `reason`): **{x['shortcut_rows']}** "
          f"of {x['rows']} ({', '.join(f'{p} {n}' for p, n in sorted(x['by_project'].items()))}). ValueRTS's mean share "
          f"{pc(x['mean_share'])}; these rows make up {pc(x['part_of_mean'])} of the summed share (mean without them "
          f"{pc(x['mean_without_them'])}). testmon on the same rows: mean {pc(x['testmon_mean_on_them'])}, **median "
          f"{pc(x['testmon_median_on_them'])}**; under 50%: **{x['testmon_under_50pct']} of {x['testmon_n']}** "
          f"(re-recorded testmon rows among them: {x['rerecorded_among_them']}).", ""]
    # ---------------------------------------------------------------- 6
    x = r["6"]
    L += ["## 6. Held-out", "", f"testmon rows re-recorded on held-out: {x['tm_rerecorded']} (none): testmon's and "
          "ValueRTS's held-out figures are those of 20 Dec (item 10 lists any change). NameRTS's final rows use "
          f"isolated entries on held-out for S {x['namerts_isolated_scenarios']['S']} and F "
          f"{x['namerts_isolated_scenarios']['F']} pairs (isolation go of 23 Dec), so held-out NameRTS figures can "
          "differ from 20 Dec.", "", "| Comparison | n | ValueRTS mean / median | other mean / median | VR lower / equal / higher | p | Holm p |",
          "|---|---|---|---|---|---|---|"]
    for k, v in list(x["a2_main"].items()) + [(f"held-out cost (20 Dec item 5) {k}", v) for k, v in
                                               x["cost_item5"].items() if isinstance(v, dict)]:
        if v.get("n"):
            L.append(f"| {k} | {v['n']} | {pc(v['valuerts_mean'])} / {pc(v['valuerts_median'])} | "
                     f"{pc(v['other_mean'])} / {pc(v['other_median'])} | {v['lower']} / {v['equal']} / {v['higher']} | "
                     f"{pv(v['p'])} | {pv(v.get('p_holm'))} |")
    # ---------------------------------------------------------------- 7
    x = r["7"]
    L += ["", "## 7. End-to-end, Track F (B1 scenario S)", "",
          "Source rows: results/trackf/rows.jsonl (+ rows_makeup.jsonl: testmon on pygments and sqlglot; rows_v262.jsonl "
          "for v2.6.2), the last rc-0 entry per item and setting (trackf_e2e.last_ok); `test_s` from the rows above "
          "(ValueRTS: Track E; testmon: re-recorded where re-recorded), `universe_s` as trackf_e2e.py. End-to-end "
          "share = (selection time + `test_s`) / `universe_s`. **Which testmon selection times are still from the old "
          f"databases: all of them** ({x['selection_times_old_db']}; re-recorded items: {x['rerecorded_items']}, "
          f"{', '.join(x['rerecorded_projects'])}). The last testmon row uses the re-recording's own selection time "
          "for those items (taken during the re-recording, not under Track F's timing conditions).", "",
          f"Items: {x['items']} (missing: {len(x['missing'])}). The row \"ValueRTS v2.6.2, first selection after "
          "recording (TRACKF_E2E_FINAL)\" is TRACKF_E2E_FINAL.md's ValueRTS row (results/papercheck1224/"
          f"e2e_final_rows.jsonl, `select.first_s`; {x.get('first_selection_items')} items), recomputed here with the "
          "same `test_s`/`universe_s`; the testmon rows are recomputed with the re-recorded rows.", "",
          "| Setting | n | Median | Mean | Over 100% |", "|---|---|---|---|---|"]
    for n, s in x["all"].items():
        L.append(f"| {n} | {s['n']} | {pc(s['median'])} | {pc(s['mean'])} | {s['over_100']} |")
    for n, s in (x.get("trackf_e2e_final_json") or {}).get("all", {}).items():
        L.append(f"| as stored in trackf_e2e_final.json: {n} | {s.get('n')} | {pc(s.get('median'))} | "
                 f"{pc(s.get('mean'))} | {s.get('over_100')} |")
    L += ["", "Faster / slower than testmon (end-to-end time, same item):", "", "| ValueRTS setting / testmon variant | n | Faster | Slower | Equal |",
          "|---|---|---|---|---|"]
    for n, s in x["faster_slower"].items():
        L.append(f"| {n} | {s['n']} | {s['faster']} | {s['slower']} | {s['equal']} |")
    L += ["", "By suite size (terciles of `universe_s`):", "", "| Band | Items | Setting | Median | Mean | Over 100% |",
          "|---|---|---|---|---|---|"]
    for b, d in x["bands"].items():
        for n, s in d.items():
            if n != "items":
                L.append(f"| {b} | {d['items']} | {n} | {pc(s['median'])} | {pc(s['mean'])} | {s['over_100']} |")
    L += ["", "Per project, testmon median / mean (re-recorded rows, Track F times) against the old rows:", "",
          "| Project | Items | ValueRTS v2.6.0 per change | ValueRTS v2.6.0 cold | testmon new | testmon old |",
          "|---|---|---|---|---|---|"]
    for p, d in x["projects"].items():
        f = lambda s: f"{pc(s['median'])} / {pc(s['mean'])}"  # noqa: E731
        L.append(f"| {p} | {d['items']} | {f(d['ValueRTS v2.6.0, per change'])} | {f(d['ValueRTS v2.6.0, cold incl. base'])} | "
                 f"{f(d['testmon (re-recorded rows; Track F selection times)'])} | {f(d['testmon (old rows, as TRACKF_E2E.md)'])} |")
    # ---------------------------------------------------------------- 8
    x = r["8"]
    L += ["", "## 8. testmon's incomplete cases, with causes", "",
          "stats_causes.py run unchanged (PLAN.md 8 and 8a; CAUSES_ALL_TOOLS.md's rules, stored diagnoses only) on these "
          "rows (B1 and held-out S and F, B1b R, B3 A; pair-scenarios, visible rule). Old: "
          f"{x['source_old']}. The new misses of the re-recorded cases have no stored diagnosis in CAUSES' sources; "
          "their causes as diagnosed on 24 Dec (results/NIGHT_WATCH_1221.md, 2026-12-24T08:01Z, item 1: the missed "
          "tests' records in the new databases, read only) are given beside.", "",
          "| Cause | old: B1 / held-out / B1b / B3 | new: B1 / held-out / B1b / B3 |", "|---|---|---|"]
    keys = sorted(set(x["table"]["old"]) | set(x["table"]["new"]), key=lambda k: (k == "all incomplete", k))
    for k in keys:
        f = lambda d: " / ".join(str((d or {}).get(b, 0)) for b in ("B1", "held-out", "B1b", "B3"))  # noqa: E731
        L.append(f"| {k} | {f(x['table']['old'].get(k))} | {f(x['table']['new'].get(k))} |")
    L += ["", "Newly incomplete (re-recorded cases):", ""]
    for y in x["newly_incomplete"]:
        L.append(f"- {y['bench']} {y['project']} `{y['id']}` {y['sc']}: {y['missed_visible']} missed visible "
                 f"({y['missed_original']} original); CAUSES class: {y['cause']}; diagnosed 24 Dec: "
                 f"{y['diagnosed_24dec'] or 'not diagnosed'}; tests: {', '.join(y['tests'][:4])}")
    L += ["", "No longer incomplete (re-recorded cases):", ""]
    for y in x["no_longer_incomplete"]:
        L.append(f"- {y['bench']} {y['project']} `{y['id']}` {y['sc']}: was {y['missed_visible']} missed visible; "
                 f"class {y['cause']}")
    if x["same_case_changed"]:
        L += ["", "Still incomplete, count or class changed:", ""] + [
            f"- {y['case']}: {y['old']} -> {y['new']}" for y in x["same_case_changed"]]
    L += ["", "Every testmon incomplete case (new):", ""]
    for y in x["new_cases"]:
        L.append(f"- {y['bench']} {y['project']} `{y['id'][:60]}` {y['sc']}: {y['missed_visible']} ({y['missed_original']}) "
                 f"-> {y['cause']}" + (f"; 24 Dec: {y['diagnosed_24dec']}" if y["diagnosed_24dec"] else ""))
    a = x["affected"]
    L += ["", "testmon's affected-tests rows (AFFECTED_VS_FAILING.md's plain reference: safe by affected tests = "
          "`skipped_func` 0; safe by failing tests = no visible miss; pair-scenarios):", "",
          "| Benchmark | Version | n | both safe | affected only | failing only | neither | breaking, safe by affected but incomplete |",
          "|---|---|---|---|---|---|---|---|"]
    for b in ("B1", "held-out", "B1b", "B3"):
        for lab in ("old", "new"):
            d = (a.get(lab) or {}).get(b)
            if not d:
                continue
            v = d["fv"]
            k = d["breaking_safe_by_affected_but_incomplete"]
            L.append(f"| {b} | {lab} | {v['n']} | {v['both']} | {v['affected_only']} | {v['failing_only']} | "
                     f"{v['neither']} | {k['k']} of {k['n']} |")
    L += ["", "Stored (AFFECTED_VS_FAILING, counted rows) for comparison: " + "; ".join(
        f"{k.split('|')[0]} n {v.get('n')} both {v.get('both')} affected only {v.get('affected_only')} failing only "
        f"{v.get('failing_only')} neither {v.get('neither')}" for k, v in a["stored_old_tables"].items() if v), ""]
    # ---------------------------------------------------------------- 9
    L += ["## 9. Recomputed with the new testmon rows", ""]
    x = r["9a"]
    if "error" in x:
        L += [f"9a error: {x['error']}", ""]
    else:
        nm = x["names"]
        L += ["### 9a. Function-body audit (DESIGN_AUDIT_9f2, B1): rows where ValueRTS selects more", "",
              f"Function-body-only rows {x['function_body_only']} (of {x['rows_counted']} audited). v2.6.0 selects more "
              f"test time than testmon: old **{x['more_old']}**, new **{x['more_new']}**; not more: old "
              f"{x['not_more_old']}, new {x['not_more_new']}. Only B1 datasette is re-recorded on B1; its rows are "
              "recomputed with design_audit.gap's rule (the audit's per-test attribution side files, the Track E "
              "selection, the re-recorded testmon selection, base durations from base_outcomes.json); every other row "
              "keeps its stored causes.", "", "| Cause | old rows / share points | new rows / share points |", "|---|---|---|"]
        for k in sorted(set(x["per_cause_old"]) | set(x["per_cause_new"])):
            o, n = x["per_cause_old"].get(k) or {}, x["per_cause_new"].get(k) or {}
            L.append(f"| {nm.get(k, k)} | {o.get('rows', 0)} / {o.get('pts', 0):.1f} | {n.get('rows', 0)} / "
                     f"{n.get('pts', 0):.1f} |")
        ch = [e for e in x["rerecorded_rows"] if e["more_new"] != e["more_old"] or e["more_new"]]
        L += ["", f"Datasette function-body rows recomputed: {len(x['rerecorded_rows'])}; v2.6.0 now selects more on "
              f"{sum(1 for e in x['rerecorded_rows'] if e['more_new'])}:", ""]
        for e in ch:
            L.append(f"- {e['id'][:10]} {e['sc']}: v2.6.0 {pc(e['share_v26'])}, testmon {pc(e['share_testmon_old'])} -> "
                     f"{pc(e['share_testmon_new'])}; extra tests {e.get('extra_tests')}; row's cause "
                     f"{nm.get(str(e.get('row_cause')), e.get('row_cause'))}; cause shares "
                     f"{e.get('cause_share')}" + (f"; {e['error']}" if e.get("error") else ""))
        v = x["validation_on_old_testmon"]
        L += ["", f"Check of the recomputation on {len(v)} stored gap rows (old testmon selection): extra-test count "
              f"equal on {sum(1 for y in v if y['stored_extra'] == y['recomputed_extra'])}, cause shares equal on "
              f"{sum(1 for y in v if y['stored'] == y['recomputed'])}.", ""]
    x = r["9b"]
    if "error" in x:
        L += [f"9b error: {x['error']}", ""]
    else:
        L += ["### 9b. Line-level estimate (LINE_LEVEL_ESTIMATE.md; borrows testmon's line data, not a ValueRTS result)",
              "", "The estimate drops a test selected only because its record holds a changed function when testmon's "
              "selection does not hold it (trace10.line_level); for the re-recorded cases it is redone with the "
              "re-recorded selection (trace side files' `only_func`; time share less the dropped tests' base durations; "
              "a dropped failing test is a miss under both rules). Other rows as stored.", "",
              "| Bench | Sc | Variant | complete visible (original) / n | ValueRTS mean / median | testmon mean / median | "
              "VR lower / equal / higher | p | stored (old testmon): testmon mean / median, l/e/h, p |",
              "|---|---|---|---|---|---|---|---|---|"]
        for k, v in x["cost_new"].items():
            b, sc, var = k.split()
            sv, so = x["safety_new"][f"{k} visible"], x["safety_new"][f"{k} original"]
            o = x["cost_old"].get(k) or {}
            L.append(f"| {b} | {sc} | {var} | {sv['complete']} ({so['complete']}) / {sv['n']} | {pc(v.get('valuerts_mean'))} / "
                     f"{pc(v.get('valuerts_median'))} | {pc(v.get('other_mean'))} / {pc(v.get('other_median'))} | "
                     f"{v.get('lower')} / {v.get('equal')} / {v.get('higher')} | {pv(v.get('p'))} | "
                     f"{pc(o.get('other_mean'))} / {pc(o.get('other_median'))}, {o.get('lower')}/{o.get('equal')}/"
                     f"{o.get('higher')}, {pv(o.get('p'))} |")
        rr = x["rerecorded_rows"]
        v = x["validation_on_old_testmon"]
        L += ["", f"Re-recorded trace rows: {len(rr)}; line estimate changes the selection: old "
              f"{sum(1 for y in rr if y.get('line_changed_old'))}, new {sum(1 for y in rr if y.get('line_changed_new'))}; "
              f"failing tests dropped (new): {sum(len(y.get('dropped_failing_new') or []) for y in rr)}. Check on "
              f"{len(v)} stored changed rows (old testmon selection): dropped count equal on "
              f"{sum(1 for y in v if y['stored_dropped'] == y['recomputed_dropped'])}, share within 0.1 pp on "
              f"{sum(1 for y in v if y['stored_share'] is not None and y['recomputed_share'] is not None and abs(y['stored_share'] - y['recomputed_share']) <= 0.001)}.", ""]
    x = r["9c"]
    if "error" in x:
        L += [f"9c error: {x['error']}", ""]
    else:
        L += ["### 9c. Ordering analysis (ORDERING.md): testmon's rows", "",
              "results/stats/ordering.json's cases, testmon's entry recomputed for the re-recorded breaking cases with "
              "ordering.py's own order/t1 (O0, O1, OR; files and tests) on the re-recorded selection; then "
              "ordering.report. Old lines first, new second.", ""]
        for o, n in zip(x["testmon_lines_old"], x["testmon_lines_new"]):
            if o.startswith("## "):
                if "Primary comparison" in o:   # ordering.report's own primary table: given below instead
                    continue
                L +=["", o, "", "| tool | ordering | D 1% | D 5% | D 10% | D 25% | T1 median | T1 mean | not detected |",
                      "|---|---|---|---|---|---|---|---|---|"]
                continue
            L.append(o.replace("| testmon |", "| testmon (old) |"))
            L.append(n.replace("| testmon |", "| testmon (new) |"))
        L += ["", "Primary comparison (ValueRTS O2 against testmon O1, files, within 5%; exact McNemar, Holm over the "
              "benchmarks):", "", "| Benchmark | old: n, VR only, testmon only, p, Holm | new |", "|---|---|---|"]
        for b in x["primary_new"]:
            o, n = x["primary_old"].get(b) or {}, x["primary_new"][b]
            f = lambda d: f"{d.get('n')}, {d.get('v_only')}, {d.get('t_only')}, {pv(d.get('p'))}, {pv(d.get('holm_p'))}"  # noqa: E731
            L.append(f"| {b} | {f(o)} | {f(n)} |")
        v = x["validation"]
        L += ["", f"Re-recorded breaking cases recomputed: {len(x['rerecorded'])}. Check: the old selection recomputed "
              f"the same way gives the stored T1 on {sum(1 for y in v if y['equal'])} of {len(v)} cases.", ""]
    # ---------------------------------------------------------------- 10
    x = r["10"]
    L += ["## 10. Figures that differ from PAPER_CHECKS.md of 20 Dec (old beside new)", "", f"Source: {x.get('source')}. "
          "Proportions in percentage points (pp) where they are shares or complete rates.", "",
          "### Over 0.5 percentage points", "", "| Figure | 20 Dec | now | pp |", "|---|---|---|---|"]
    for y in x.get("over_0_5pp", []):
        L.append(f"| {y['figure']} | {y['old']} | {y['new']} | {y['pp']:+.2f} |")
    L += ["", "### Other differences", "", "| Figure | 20 Dec | now | pp |", "|---|---|---|---|"]
    for y in x.get("other", []):
        L.append(f"| {y['figure']} | {y['old']} | {y['new']} | {'' if y['pp'] is None else format(y['pp'], '+.2f')} |")
    L.append("")
    open(md + ".new", "w").write("\n".join(L) + "\n")
    os.replace(md + ".new", md)
    print("wrote", md)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "run":
        run(a[1])
    elif len(a) == 3 and a[0] == "write":
        write(a[1], a[2])
    else:
        sys.exit(__doc__)
