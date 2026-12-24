"""stats_tmcg_20261224.py (user, 24 Dec 2026): every testmon figure of the paper statistics, old beside new, after the
testmon re-recordings with the working-directory plugin (tm_cwdguard_1224.py; TOOL_ADJUSTMENTS.md; B1C_PREREG.md 24 Dec).
A new script, not an edit: stats_ab.py writes only to results/stats/ and results/classic.md, and those outputs stay as
they are. Stored data only: no tool or test is run, no row file is changed; nothing of B1c is read.

How: stats_ab.py's own code (part A: A1 McNemar / A2 Wilcoxon / Holm / A4; part B: classic metrics), run twice in one
process on the counted rows (stats_ab.load("v2.5.1")):
  old  the counted rows as they are;
  new  the same cases, with the counted row replaced, for exactly the re-recorded cases, by its line of
       results/b1/datasette/testmon-cwdguard-20261224/rows.jsonl, results/b1b/testmon-cwdguard-20261224/rows.jsonl or
       results/b3/testmon-cwdguard-20261224/rows.jsonl (the counted row with testmon's entries replaced; every other
       tool's entry is checked equal to the counted row's). In the 18 B1b redo rows marked "not re-scored" for testmon,
       the new entry is scored on the row's own universe, so its end-to-end share is taken on the row's universe time
       (rescore_status set in memory only).
B1 dask's 2 pairs are not re-recorded (B1C_PREREG.md 24 Dec): they stay as recorded, flagged "testmon recording short".
Holm-adjusted p-values are those of the full families, recomputed in each run.

Added (B1C_PREREG.md 24 Dec, item 6): H1 (A1, visible rule; original beside) and H2 (A2 time share on the changes of the
import-time subset, stats_import.py's classes: "import-time only" and "both"; B1 all pairs in S), Holm over the two, for
ValueRTS against testmon on B1, B1b and B3: on all cases, and without the cases whose testmon recording is short by more
than 1% after all reruns (B1 dask's 2 pairs; pylint-4339's 3.9% is its ignored file, counted as always selected, so it
is shown both kept and left out). Item 7 (TESTMON_ABSENT_TESTS.md): its selected-share / complete-case table, old beside
new, from the rows.

  ~/proviso-work/venv-stats/bin/python stats_tmcg_20261224.py results/TESTMON_FIGURES_20261224.json
      (temporaries under /dev/shm/st_tmcg, removed at the end)
  ~/proviso-work/venv-stats/bin/python stats_tmcg_20261224.py write results/TESTMON_FIGURES_20261224.json \
      results/TESTMON_FIGURES_20261224.md
"""
from __future__ import annotations

import collections
import copy
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import stats_ab as SA  # noqa: E402

RES = SA.RES
TMP = "/dev/shm/st_tmcg"
NEWROWS = {"B1": ("b1/datasette/testmon-cwdguard-20261224/rows.jsonl", "S"),
           "B1b": ("b1b/testmon-cwdguard-20261224/rows.jsonl", "R"),
           "B3": ("b3/testmon-cwdguard-20261224/rows.jsonl", "A")}
NEWCASES = {"B1": "b1/datasette/testmon-cwdguard-20261224/cases.jsonl",
            "B1b": "b1b/testmon-cwdguard-20261224/cases.jsonl",
            "B3": "b3/testmon-cwdguard-20261224/cases.jsonl"}
ASIS = "as_is_20261224"
MARK = "re-scored (cwdguard-20261224: new recording, scored on this row's universe)"


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


def new_rows():
    out = {}
    for b, (f, _) in NEWROWS.items():
        for r in jl(os.path.join(RES, f)):
            out[(b, r["id"])] = r
    return out


def _strip(row):
    """The row without testmon's entries and the re-recording's own fields (for the equality check)."""
    r = copy.deepcopy(row)
    for k in ("testmon_cwdguard_20261224", "testmon_ignore_files", "testmon_extra"):
        r.pop(k, None)
    for sc in ("S", "F", "R", "A"):
        x = r.get(sc)
        if isinstance(x, dict):
            (x.get("tools") or {}).pop("testmon", None)
            (x.get("rescore_status") or {}).pop("testmon", None)
            for k in list(x):
                if k.startswith("testmon"):
                    x.pop(k)
    if isinstance(r.get("b3"), dict):
        r["b3"].pop("testmon", None)
    return r


ORIG_LOAD = SA.load
CHECK = {"replaced": collections.Counter(), "other_fields_differ": [], "not_found": []}


def load_new(rowset="v2.5.1"):
    cases, notes = ORIG_LOAD(rowset)
    NR = new_rows()
    seen = set()
    for c in cases:
        k = (c["bench"], c["id"])
        if k not in NR:
            continue
        seen.add(k)
        nr = copy.deepcopy(NR[k])
        if _strip(nr) != _strip(c["row"]):
            CHECK["other_fields_differ"].append(list(k))
        sc = c["sc"]
        st = ((nr.get(sc) or {}).get("rescore_status") or {})
        if c["redo"] and isinstance(st.get("testmon"), str) and st["testmon"].startswith("not"):
            nr[sc]["rescore_status"]["testmon"] = MARK
        c["row"] = nr
        c["tmcg"] = True
        CHECK["replaced"][f"{c['bench']} {c['project']}"] += 1
    CHECK["not_found"] = [list(k) for k in NR if k not in seen]
    return cases, notes


def run(label, loader):
    SA._VIS.clear()
    SA.load = loader
    SA.OUT = os.path.join(TMP, label)
    os.makedirs(SA.OUT, exist_ok=True)
    SA.write_a = lambda res: None
    SA.write_b = lambda res: None
    SA.part_a("v2.5.1")
    SA.part_b("v2.5.1")
    a = json.load(open(os.path.join(SA.OUT, "stats.json")))
    b = json.load(open(os.path.join(SA.OUT, "classic.json")))
    return a, b


# --------------------------------------------------------------------------------------------- extraction
def _tm(d):
    return {k: v for k, v in d.items() if "testmon" in k}


def extract(a, b):
    return {"main": _tm(a["main"]), "original": _tm(a["original"]), "sensitivity": _tm(a["sensitivity"]),
            "descriptive": {bn: {t: v for t, v in d.items() if t in ("testmon", "ValueRTS")}
                            for bn, d in a["descriptive"].items()},
            "family_sizes": a["family_sizes"], "counts": a["counts"],
            "classic_summary": {bn: {t: d[t] for t in ("testmon", "proviso")} for bn, d in b["summary"].items()},
            "classic_per_project": {k: {"testmon": d["testmon"]} for k, d in b["per_project"].items()}}


# ------------------------------------------------------------------------------------------ short pairs, H1/H2
def short_keys():
    x = json.load(open(os.path.join(RES, "papercheck1224", "tm_recordings.json")))
    return x["short_over_1pct"]


def is_short(c, short, which):
    """which: 'old' = the 174 recordings of tm_recordings.json; 'dask' = B1 dask's 2; 'pylint' = pylint-4339."""
    for s in short:
        if s["bench"] != c["bench"]:
            continue
        if which == "dask" and not (s["bench"] == "B1" and s["project"] == "dask"):
            continue
        if which == "pylint" and s["id"] != "pylint-dev__pylint-4339":
            continue
        if c["bench"] == "B1" and c["project"] == s["project"] and (c["id"].startswith(s["id"]) or s["id"].startswith(c["id"])):
            return True
        if c["bench"] == "B1b" and c["id"] == s["id"]:
            return True
        if c["bench"] == "B3" and c["row"].get("instance") == s["id"]:
            return True
    return False


def h12(cases, cl, label):
    out = {}
    br = {"B1": [c for c in cases if c["bench"] == "B1" and c["breaking"]],
          "B1b": [c for c in cases if c["bench"] == "B1b"], "B3": [c for c in cases if c["bench"] == "B3"]}
    allc = {"B1": [c for c in cases if c["bench"] == "B1"], "B1b": br["B1b"], "B3": br["B3"]}
    for bn in ("B1", "B1b", "B3"):
        imp = [c for c in allc[bn] if cl.get((bn, c["id"]), {}).get("class") in ("import-time only", "both")]
        h1 = SA.a1(br[bn], "testmon", "visible", label=f"{label} {bn} H1")
        h1o = SA.a1(br[bn], "testmon", "original", label=f"{label} {bn} H1 original")
        h2 = SA.a2(imp, "testmon", "share", label=f"{label} {bn} H2")
        h2.pop("per_project", None)
        adj = SA.holm({k: v["p"] for k, v in (("H1", h1), ("H2", h2)) if v.get("p") is not None})
        h1["p_holm2"], h2["p_holm2"] = adj.get("H1"), adj.get("H2")
        out[bn] = {"H1": h1, "H1_original": h1o, "H2": h2, "H2_unclassified": sum(1 for c in allc[bn] if (bn, c["id"]) not in cl)}
    return out


def h12_all(cases, cl, short):
    return {"all": h12(cases, cl, "all"),
            "without_short_dask": h12([c for c in cases if not is_short(c, short, "dask")], cl, "no dask"),
            "without_short_dask_and_pylint4339": h12([c for c in cases if not is_short(c, short, "dask")
                                                       and not is_short(c, short, "pylint")], cl, "no dask/pylint"),
            "without_all_174_old_short": h12([c for c in cases if not is_short(c, short, "old")], cl, "no old short")}


# --------------------------------------------------------------------------------------------- item 7 table
def item7(cases, short):
    def entry(c):
        e = (((c["row"].get(c["sc"]) or {}).get("tools")) or {}).get("testmon")
        if not isinstance(e, dict) or "error" in e or e.get("did_not_run"):
            e = (((c.get("stored") or {}).get(c["sc"]) or {}).get("tools") or {}).get("testmon")
        return e if isinstance(e, dict) and "error" not in e and not e.get("did_not_run") else None

    groups = collections.defaultdict(list)
    for c in cases:
        sh = is_short(c, short, "old")
        if c["bench"] == "B1":
            g = f"B1 {c['project']}, short" if sh else ("B1 dask, other" if c["project"] == "dask" else
                                                        "B1 sphinx" if c["project"] == "sphinx" else "B1 other projects")
        elif c["bench"] == "B1b":
            p = c["project"]
            g = (f"B1b {p.split('__')[1]}, short" if p in ("sphinx-doc__sphinx",) and sh else
                 "B1b pylint-4339, short" if sh else "B1b pylint, other" if "pylint" in p else "B1b other projects")
        elif c["bench"] == "B3":
            g = "B3 sphinx, short" if sh else "B3 other projects"
        else:
            g = "held-out"
        groups[g].append(c)
        groups["All short" if sh else "All other"].append(c)
    out = {}
    for g, cs in sorted(groups.items()):
        sel, ts, vis, orig = [], [], [], []
        for c in cs:
            e = entry(c)
            if not e:
                continue
            u = c["row"].get("universe")
            if u and e.get("selected") is not None:
                sel.append(e["selected"] / u)
            if e.get("time_share") is not None:
                ts.append(e["time_share"])
            if "missed_visible" in e or "missed" in e:
                vis.append(not e.get("missed_visible", e.get("missed")))
            if "missed" in e:
                orig.append(not e["missed"])
        f = lambda xs: None if not xs else {"mean": round(float(np.mean(xs)), 4), "median": round(float(np.median(xs)), 4)}
        out[g] = {"cases": len(cs), "n": len(sel), "selected_share": f(sel), "time_share": f(ts),
                  "complete_visible": {"complete": sum(vis), "n": len(vis)},
                  "complete_original": {"complete": sum(orig), "n": len(orig)}}
    return out


def flips(old_cases, new_cases):
    """Re-recorded cases whose testmon verdict changed (visible rule, original rule), with the new misses."""
    def verdicts(cases):
        SA._VIS.clear()
        out = {}
        for c in cases:
            if c["bench"] in ("B1", "B1b", "B3") and (c["bench"] != "B1" or c["breaking"]):
                out[(c["bench"], c["id"])] = (SA.value(c, "testmon", "visible"), SA.value(c, "testmon", "original"), c)
        return out
    vo = verdicts(old_cases)
    vn = verdicts(new_cases)
    SA._VIS.clear()
    out = []
    for k, (nv, no, c) in vn.items():
        if not c.get("tmcg"):
            continue
        ov, oo, _ = vo[k]
        a = [None if x is None else x["ok"] for x in (ov, nv, oo, no)]
        if a[0] != a[1] or a[2] != a[3]:
            e = (((c["row"].get(c["sc"]) or {}).get("tools")) or {}).get("testmon") or {}
            out.append({"bench": k[0], "project": c["project"], "id": k[1], "visible_old_new": a[:2],
                        "original_old_new": a[2:], "new_missed_visible": (e.get("missed_visible") or [])[:6],
                        "new_missed": (e.get("missed") or [])[:6], "failing": len((c["row"].get(c["sc"]) or {}).get("failing") or [])})
    return out


def recording_check():
    out = {}
    for b, f in NEWCASES.items():
        xs = jl(os.path.join(RES, f))
        per = collections.defaultdict(list)
        for x in xs:
            dc = x.get("database_check") or {}
            if dc.get("short_pct") is not None:
                per[x.get("project") or b].append((dc["short_pct"], x.get("id"), x.get("testmon_ignore_files")))
        out[b] = {p: {"recordings": len(v), "max_short_pct": max(s for s, _, _ in v),
                      "over_1pct": [[i, s, ig] for s, i, ig in v if s > 1.0]} for p, v in per.items()}
    return out


# ----------------------------------------------------------------------------------------------- moves
def moves(old, new, path=""):
    """Every proportion-like figure with |new - old| > 0.005 (0.5 pp)."""
    keys = {"diff", "other_median", "other_mean", "median_diff", "median", "mean", "valuerts_median", "valuerts_mean"}
    out = []
    if isinstance(old, dict) and isinstance(new, dict):
        for k in old:
            if k in new:
                if k in keys and isinstance(old[k], (int, float)) and isinstance(new[k], (int, float)):
                    if abs(new[k] - old[k]) > 0.005:
                        out.append([path + "/" + k, old[k], new[k], round(100 * (new[k] - old[k]), 2)])
                else:
                    out += moves(old[k], new[k], path + "/" + str(k))
        for a, bb in (("other_complete", "n"), ("valuerts_complete", "n"), ("complete", "n"),
                      ("viol_visible", "breaking"), ("viol_original", "breaking")):
            if all(isinstance(d.get(x), (int, float)) and d.get(x) is not None for d in (old, new) for x in (a, bb)) \
                    and old[bb] and new[bb]:
                po, pn = old[a] / old[bb], new[a] / new[bb]
                if abs(pn - po) > 0.005:
                    out.append([path + f"/{a}/{bb}", round(po, 4), round(pn, 4), round(100 * (pn - po), 2)])
    return out


def main(outj):
    t0 = time.time()
    os.makedirs(TMP, exist_ok=True)
    short = short_keys()
    a_old, b_old = run("old", ORIG_LOAD)
    old_cases, _ = ORIG_LOAD("v2.5.1")
    a_new, b_new = run("new", load_new)
    new_cases, _ = load_new("v2.5.1")
    import stats_import as SI
    cl = SI.classes()
    SA._VIS.clear()
    res = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "script": "research/v2/stats_tmcg_20261224.py",
           "replacement_check": {"replaced": dict(CHECK["replaced"]), "other_fields_differ": CHECK["other_fields_differ"],
                                 "new_rows_not_counted": CHECK["not_found"]},
           "versions": a_new["versions"], "seed": a_new["seed"], "resamples": a_new["resamples"],
           "old": extract(a_old, b_old), "new": extract(a_new, b_new)}
    SA._VIS.clear()
    res["h1h2"] = {"old": h12_all(old_cases, cl, short)}
    SA._VIS.clear()
    res["h1h2"]["new"] = h12_all(new_cases, cl, short)
    res["item7"] = {"old": item7(old_cases, short), "new": item7(new_cases, short)}
    res["recording_check_new"] = recording_check()
    res["flips"] = flips(old_cases, new_cases)
    res["moves_over_0_5pp"] = moves(res["old"], res["new"]) + moves(res["h1h2"]["old"], res["h1h2"]["new"], "/h1h2") \
        + moves(res["item7"]["old"], res["item7"]["new"], "/item7")
    res["seconds"] = round(time.time() - t0)
    json.dump(res, open(outj + ".new", "w"), indent=1, default=str)
    os.replace(outj + ".new", outj)
    shutil.rmtree(TMP, ignore_errors=True)
    print("wrote", outj, res["seconds"], "s; moves", len(res["moves_over_0_5pp"]))


# ------------------------------------------------------------------------------------------------- write
def _pc(x, d=1):
    return "–" if x is None else f"{100 * x:.{d}f}%"


def _pv(p):
    return "–" if p is None else (f"{p:.2g}" if p < 0.001 else f"{p:.3f}")


def _ci(ci):
    return "" if not ci else f" ({100 * ci[0]:+.1f} to {100 * ci[1]:+.1f})"


def _a1(v):
    if not v or not v.get("n"):
        return "n 0"
    return (f"n {v['n']}: testmon {v['other_complete']} ({_pc(v['other_complete'] / v['n'])}), ValueRTS "
            f"{v['valuerts_complete']} ({_pc(v['valuerts_complete'] / v['n'])}); only VR {v['valuerts_only']}, only tm "
            f"{v['other_only']}; diff {100 * v['diff']:+.1f} pp{_ci(v.get('diff_ci'))}; p {_pv(v.get('p'))}"
            + (f", Holm {_pv(v.get('p_holm'))}" if v.get("p_holm") is not None else "")
            + (f", Holm(2) {_pv(v.get('p_holm2'))}" if v.get("p_holm2") is not None else ""))


def _a2(v):
    if not v or not v.get("n"):
        return "n 0"
    w = v.get("wilcoxon") or {}
    if "per_project_medians" in v:   # a2_projects: per-project medians
        return (f"{v['n']} projects: VR lower/equal/higher {v['lower']}/{v['equal']}/{v['higher']}; p {_pv(v.get('p'))}"
                + (f", Holm {_pv(v.get('p_holm'))}" if v.get("p_holm") is not None else "") + "; testmon medians: "
                + ", ".join(f"{p} {_pc(b, 0)}" for p, (a, b) in v["per_project_medians"].items()))
    return (f"n {v['n']}: testmon median {_pc(v['other_median'])} / mean {_pc(v['other_mean'])}; ValueRTS "
            f"{_pc(v['valuerts_median'])} / {_pc(v['valuerts_mean'])}; median diff {100 * v['median_diff']:+.1f} pp"
            f"{_ci(v.get('median_diff_ci'))}; VR lower/equal/higher {v['lower']}/{v['equal']}/{v['higher']}; p "
            f"{_pv(v.get('p'))}" + (f", Holm {_pv(v.get('p_holm'))}" if v.get("p_holm") is not None else "")
            + (f", Holm(2) {_pv(v.get('p_holm2'))}" if v.get("p_holm2") is not None else "")
            + (f"; r {w.get('rank_biserial')}" if w else ""))


def _cl(v):
    f = lambda d: "–" if not d else f"{_pc(d['mean'])} / {_pc(d['median'])}"
    return (f"{v.get('pairs', 0)} pair-scenarios; violations {v.get('viol_visible', 0)} ({v.get('viol_original', 0)}) of "
            f"{v.get('breaking', 0)} breaking; selection {f(v.get('selection_ratio'))}; time {f(v.get('time_ratio'))}; "
            f"end-to-end {f(v.get('e2e_ratio'))}")


def write(js, md):
    r = json.load(open(js))
    O, N = r["old"], r["new"]
    L = ["# testmon figures after the re-recordings, old beside new (24 Dec 2026)", "",
         f"Written {r['written']} by `research/v2/stats_tmcg_20261224.py` (numbers: `results/TESTMON_FIGURES_20261224.json`). "
         "Stored data only; no tool or test run; no row file changed; nothing of B1c read. stats_ab.py's own code (PLAN.md "
         "parts A and B), run on the counted rows as they are (**old**) and with the counted rows of the re-recorded cases "
         "replaced by their cwdguard-20261224 rows (**new**). Every other tool's entry in a replaced row was checked equal "
         f"to the counted row's ({len(r['replacement_check']['other_fields_differ'])} differ). Replaced: "
         + ", ".join(f"{k} {v} case-scenarios" for k, v in r["replacement_check"]["replaced"].items())
         + ". B1 dask's 2 pairs are not re-recorded (flagged \"testmon recording short\"). Holm p-values: the full PLAN "
         "families, recomputed in each run; \"Holm(2)\": H1 and H2 together. Bootstrap: seed "
         f"{r['seed']}, {r['resamples']} resamples. Visible rule main, original rule beside.", ""]
    L += ["## 1. Figures that moved by more than 0.5 percentage points", "",
          "| Figure | old | new | change (pp) |", "|---|---|---|---|"]
    for k, a, b, d in r["moves_over_0_5pp"]:
        L.append(f"| {k} | {_pc(a)} | {_pc(b)} | {d:+.2f} |")
    L += ["", "## 2. Re-recorded cases whose testmon verdict changed (breaking cases)", "",
          "| Bench | Case | visible old→new | original old→new | failing | new missed (visible) |", "|---|---|---|---|---|---|"]
    for f in r["flips"]:
        L.append(f"| {f['bench']} | {f['id']} | {f['visible_old_new'][0]}→{f['visible_old_new'][1]} | "
                 f"{f['original_old_new'][0]}→{f['original_old_new'][1]} | {f['failing']} | "
                 f"{', '.join(f['new_missed_visible']) or '–'} |")
    L += ["", "## 3. Headline comparisons, ValueRTS against testmon (PLAN A1, A2)", ""]
    for b in ("B1", "B1b", "B3"):
        L += [f"### {b}", "", "| Statistic | old | new |", "|---|---|---|"]
        k = f"A1 {b} ValueRTS vs testmon"
        L.append(f"| A1 safety, visible (main) | {_a1(O['main'].get(k))} | {_a1(N['main'].get(k))} |")
        L.append(f"| A1 safety, original | {_a1(O['original'].get(k + ' (original rule)'))} | "
                 f"{_a1(N['original'].get(k + ' (original rule)'))} |")
        for m in ("share", "e2e"):
            k = f"A2 {b} {m} ValueRTS vs testmon"
            L.append(f"| A2 {m} | {_a2(O['main'].get(k))} | {_a2(N['main'].get(k))} |")
        L.append("")
    k = "A2 held-out share ValueRTS vs testmon"
    L += ["held-out has no re-recorded case; its figures are unchanged (A2 share old/new: "
          f"{_a2(O['main'].get(k))} / {_a2(N['main'].get(k))}).", ""]
    L += ["### Per project (the re-recorded projects)", "", "| Project | Statistic | old | new |", "|---|---|---|---|"]
    for b, p in (("B1", "datasette"), ("B1", "dask"), ("B1b", "sphinx-doc__sphinx"), ("B1b", "pylint-dev__pylint"),
                 ("B3", "sphinx-doc__sphinx")):
        for m in ("share", "e2e"):
            k = f"A2 {b} {m} ValueRTS vs testmon"
            po = ((O["main"].get(k) or {}).get("per_project") or {}).get(p)
            pn = ((N["main"].get(k) or {}).get("per_project") or {}).get(p)
            f = lambda d: "–" if not d else (f"n {d['n']}: testmon median {_pc(d['other_median'])}, ValueRTS "
                                             f"{_pc(d['valuerts_median'])}; VR lower/equal/higher {d['lower']}/{d['equal']}/{d['higher']}")
            L.append(f"| {b} {p} | {m} | {f(po)} | {f(pn)} |")
        if b == "B3":
            for rule, fam, suf in (("visible", "main", ""), ("original", "original", " (original rule)")):
                k = f"A1 B3 {p} ValueRTS vs testmon{suf}"
                L.append(f"| B3 {p} | A1 {rule} | {_a1(O[fam].get(k))} | {_a1(N[fam].get(k))} |")
        ck = f"{b} {p}"
        if ck in O["classic_per_project"]:
            L.append(f"| {ck} | classic | {_cl(O['classic_per_project'][ck]['testmon'])} | "
                     f"{_cl(N['classic_per_project'][ck]['testmon'])} |")
    L += ["", "### Descriptive (every counted case)", "", "| Bench | testmon complete (visible) | share median / mean | "
          "end-to-end median / mean |", "|---|---|---|---|"]
    for b in ("B1", "B1b", "B3", "held-out"):
        for lab, X in (("old", O), ("new", N)):
            d = X["descriptive"][b]["testmon"]
            cp = d["complete"]
            L.append(f"| {b} {lab} | {'–' if not cp else str(cp['complete']) + ' of ' + str(cp['n'])} | "
                     f"{_pc(d['share']['median'])} / {_pc(d['share']['mean'])} (n {d['share']['n']}) | "
                     f"{_pc(d['e2e']['median'])} / {_pc(d['e2e']['mean'])} (n {d['e2e']['n']}) |")
    L += ["", "## 4. Traditional metrics (classic.md, stats_ab part B), testmon", "",
          "| Set | old | new |", "|---|---|---|"]
    for b in O["classic_summary"]:
        L.append(f"| {b} | {_cl(O['classic_summary'][b]['testmon'])} | {_cl(N['classic_summary'][b]['testmon'])} |")
    L += ["", "## 5. H1 and H2 with ValueRTS against testmon, all cases and without the short recordings "
          "(B1C_PREREG.md 24 Dec, item 6)", "",
          "H1: A1 safety, visible rule (original beside). H2: A2 time share on the changes of the import-time subset "
          "(stats_import.py classes \"import-time only\" and \"both\"; B1: every pair, scenario S). Holm(2) over H1 and H2. "
          "Short after all reruns: B1 dask's 2 pairs (98.7%). pylint-4339 (3.9%) is short only by its ignored file "
          "tests/lint/unittest_lint.py, whose 51 tests count as always selected; it is shown kept and left out. The last "
          "variant leaves out every case of the 174 recordings that were short before the re-recordings.", ""]
    var = [("all", "all cases"), ("without_short_dask", "without dask's 2"),
           ("without_short_dask_and_pylint4339", "without dask's 2 and pylint-4339"),
           ("without_all_174_old_short", "without the 224 formerly short cases")]
    for b in ("B1", "B1b", "B3"):
        L += [f"### {b}", "", "| Set | Test | old | new |", "|---|---|---|---|"]
        for v, lab in var:
            for t, f in (("H1", _a1), ("H1_original", _a1), ("H2", _a2)):
                L.append(f"| {lab} | {t} | {f(r['h1h2']['old'][v][b][t])} | {f(r['h1h2']['new'][v][b][t])} |")
        L.append("")
    L += ["## 6. Sensitivity family (PLAN A4), testmon entries", "", "| Test | old | new |", "|---|---|---|"]
    for k in N["sensitivity"]:
        f = _a1 if "safety" in k else _a2
        L.append(f"| {k} | {f(O['sensitivity'].get(k))} | {f(N['sensitivity'].get(k))} |")
    L += ["", "## 7. Item 7: a test absent from testmon's database (TESTMON_ABSENT_TESTS.md), the short-recording table "
          "old beside new", "",
          "Groups as in TESTMON_ABSENT_TESTS.md (short = the 174 recordings short before the re-recordings). Selected "
          "share = testmon selected / universe; complete = testmon `missed_visible` empty (original: `missed`).", "",
          "| Group | n | selected share mean / median, old → new | time share mean / median, old → new | complete visible "
          "(original), old → new |", "|---|---|---|---|---|"]
    io, inw = r["item7"]["old"], r["item7"]["new"]
    f2 = lambda d: "–" if not d else f"{d['mean']:.3f} / {d['median']:.3f}"
    for g in io:
        a, b2 = io[g], inw[g]
        L.append(f"| {g} | {a['n']} | {f2(a['selected_share'])} → {f2(b2['selected_share'])} | {f2(a['time_share'])} → "
                 f"{f2(b2['time_share'])} | {a['complete_visible']['complete']}/{a['complete_visible']['n']} "
                 f"({a['complete_original']['complete']}/{a['complete_original']['n']}) → "
                 f"{b2['complete_visible']['complete']}/{b2['complete_visible']['n']} "
                 f"({b2['complete_original']['complete']}/{b2['complete_original']['n']}) |")
    L += ["", "## 8. The new recordings against the plain run (cases.jsonl `database_check.short_pct`)", ""]
    for b, d in r["recording_check_new"].items():
        for p, v in d.items():
            L.append(f"- {b} {p}: {v['recordings']} recordings, largest short {v['max_short_pct']}%; over 1%: "
                     + ("; ".join(f"{i} {s}% (ignored file {ig})" for i, s, ig in v["over_1pct"]) or "none"))
    open(md + ".new", "w").write("\n".join(L) + "\n")
    os.replace(md + ".new", md)
    print("wrote", md)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "write":
        write(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        sys.exit(__doc__)
