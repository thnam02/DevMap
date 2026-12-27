"""(user, 2026-12-18) Exploratory X5 to X9: detection, the escalate-on-failure policy, cost by suite size, F2's cost
split and payback. Exploratory, decided after the main results were seen. Definitions: results/stats/PLAN.md section 6
(committed before this script). Stored data only: no tool or test is run. Outside every Holm family; raw p only.

  python stats_x59.py compute   -> results/stats/explore_x59.json
  python stats_x59.py write     -> the X5-X9 section of results/stats/STATS.md (between its markers)
"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import statistics
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stats_ab as SA  # noqa: E402
import end_to_end as E2E  # noqa: E402

RES = SA.RES
W = SA.W
OUT = os.path.join(RES, "stats", "explore_x59.json")
STATS_MD = os.path.join(RES, "stats", "STATS.md")
MARK, END = "<!-- X5-X9 -->", "<!-- /X5-X9 -->"
TOOLS = ["proviso", "testmon", "namerts", "ekstap", "traditional", "tdad"]
COST_TOOLS = ["proviso", "testmon", "namerts", "ekstap", "traditional"]
NAME = {"proviso": "ValueRTS", "testmon": "testmon", "namerts": "NameRTS", "ekstap": "EkstaP",
        "traditional": "traditional rule", "tdad": "TDAD"}
GROUPS = [("under 1 min", 0, 60), ("1 to 10 min", 60, 600), ("over 10 min", 600, float("inf"))]
TP = re.compile(r"/[^/\s\[\]]+/trees/[^/\s\[\]]+/")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(float(statistics.median(xs)), 4) if xs else None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(float(statistics.mean(xs)), 4) if xs else None


# ============================================================================================================ per case
def detect(c, tool):
    """{"det": bool, "det_orig": bool, "ok": bool, "ok_orig": bool} or None when the tool does not count (as A1)."""
    v = SA.value(c, tool)
    if v is None or v.get("ok") is None:
        return None
    vo = SA.value(c, tool, rule="original")
    r, sc = c["row"], c["sc"]
    if c["bench"] == "B3":
        import b3
        vis = (b3._vis_view(r).get(tool) or {})
        orig = ((r.get("b3") or {}).get(tool) or {})
        return {"det": bool(vis.get("any_broken_selected")), "det_orig": bool(orig.get("any_broken_selected")),
                "ok": v["ok"], "ok_orig": None if vo is None else vo["ok"]}
    x = r.get(sc) or {}
    fail = set(x.get("failing") or [])
    if not fail:
        return {"det": False, "det_orig": False, "ok": v["ok"], "ok_orig": None if vo is None else vo["ok"]}
    e = (x.get("tools") or {}).get(tool) or {}
    mv = set(e.get("missed_visible", e.get("missed")) or [])
    mo = set(e.get("missed") or [])
    return {"det": len(mv & fail) < len(fail), "det_orig": len(mo & fail) < len(fail),
            "ok": v["ok"], "ok_orig": None if vo is None else vo["ok"]}


def ratio(c, tool):
    if c.get("freeze"):
        return None
    return E2E.ratio(c["row"], c["sc"], "proviso (incl. base)" if tool == "proviso" else tool, c["stored"],
                     c["project"], c["redo"])


# ================================================================================================================= X5
def x5(cases):
    out = {"benches": {}, "mcnemar": {}, "b3_projects": {}, "valuerts_none_detected": []}
    sets = {"B1 (S, breaking)": [c for c in cases if c["bench"] == "B1" and c["breaking"]],
            "B1b": [c for c in cases if c["bench"] == "B1b" and c["breaking"]],   # a reference failing set (PLAN 6)
            "B3": [c for c in cases if c["bench"] == "B3"],
            "held-out (S, breaking)": [c for c in cases if c["bench"] == "held-out" and c["breaking"]]}

    def counts(cs, t):
        ds = [d for d in (detect(c, t) for c in cs) if d]
        n = len(ds)
        k = sum(d["det"] for d in ds)
        ko = sum(d["det_orig"] for d in ds)
        cp = sum(1 for d in ds if d["ok"])
        cpo = sum(1 for d in ds if d["ok_orig"])
        return {"n": n, "detected": k, "undetected": n - k, "complete": cp,
                "detected_wilson": SA.wilson(k, n), "complete_wilson": SA.wilson(cp, n),
                "detected_orig": ko, "undetected_orig": n - ko, "complete_orig": cpo,
                "detected_orig_wilson": SA.wilson(ko, n)}

    def mc(cs, other, key="det"):
        rows = []
        for c in cs:
            a, b = detect(c, "proviso"), detect(c, other)
            if a and b:
                rows.append((a[key], b[key]))
        n = len(rows)
        both = sum(1 for a, b in rows if a and b)
        vo = sum(1 for a, b in rows if a and not b)
        oo = sum(1 for a, b in rows if b and not a)
        return {"n": n, "both": both, "valuerts_only": vo, "other_only": oo, "neither": n - both - vo - oo,
                "p": SA.mcnemar(vo, oo)}

    for name, cs in sets.items():
        out["benches"][name] = {t: counts(cs, t) for t in TOOLS}
        out["mcnemar"][name] = {o: {"visible": mc(cs, o), "original": mc(cs, o, "det_orig")} for o in ("testmon", "namerts")}
        for c in cs:
            d = detect(c, "proviso")
            if d and (not d["det"] or not d["det_orig"]):
                out["valuerts_none_detected"].append({"bench": name, "project": c["project"], "id": c["id"],
                                                      "visible": not d["det"], "original": not d["det_orig"]})
    out["b1b_no_failing"] = sorted(c["id"] for c in cases if c["bench"] == "B1b" and not c["breaking"])
    b3 = sets["B3"]
    for p in sorted({c["project"] for c in b3}):
        cs = [c for c in b3 if c["project"] == p]
        out["b3_projects"][p] = {"tools": {t: counts(cs, t) for t in TOOLS},
                                 "mcnemar": {o: mc(cs, o) for o in ("testmon", "namerts")}}
    return out


# ================================================================================================================= X6
def x6(cases):
    out = {}
    for bench in ("B1", "held-out"):
        cs = [c for c in cases if c["bench"] == bench and c["sc"] == "S"]
        per_tool, paired = {}, {}
        for t in COST_TOOLS:
            rows = []
            for c in cs:
                v, d = SA.value(c, t), detect(c, t)
                if not v or v.get("share") is None or d is None:
                    continue
                esc = d["det"]
                rr = ratio(c, t)
                e2e = None if rr is None else rr["pct"] / 100
                e2e_pol = None if rr is None else ((rr["sel_s"] + rr["universe_s"]) / rr["universe_s"] if esc else e2e)
                rows.append({"id": c["id"], "project": c["project"], "cluster": c["cluster"], "share": v["share"],
                             "policy": 1.0 if esc else v["share"], "esc": esc, "esc_orig": d["det_orig"],
                             "e2e": e2e, "e2e_policy": e2e_pol})
            paired[t] = {r["id"]: r for r in rows}
            per = collections.defaultdict(list)
            for r in rows:
                per[r["project"]].append(r)

            def summ(rs):
                return {"n": len(rs), "escalate": sum(r["esc"] for r in rs), "escalate_orig": sum(r["esc_orig"] for r in rs),
                        "plain_mean": mean([r["share"] for r in rs]), "plain_median": med([r["share"] for r in rs]),
                        "policy_mean": mean([r["policy"] for r in rs]), "policy_median": med([r["policy"] for r in rs]),
                        "e2e_n": sum(1 for r in rs if r["e2e"] is not None),
                        "e2e_plain_median": med([r["e2e"] for r in rs]),
                        "e2e_policy_median": med([r["e2e_policy"] for r in rs])}
            per_tool[t] = {"all": summ(rows), "projects": {p: summ(v) for p, v in sorted(per.items())}}
        tests = {}
        for o in ("testmon", "namerts"):
            ids = sorted(set(paired["proviso"]) & set(paired[o]))
            va = np.array([paired["proviso"][i]["policy"] for i in ids])
            ob = np.array([paired[o][i]["policy"] for i in ids])
            if not len(ids):
                tests[o] = {"n": 0}
                continue
            dd = va - ob
            cl = SA._clusters([paired["proviso"][i]["cluster"] for i in ids])
            w = SA.wilcoxon(dd)
            tests[o] = {"n": len(ids), "clusters": len(cl), "few_clusters": len(cl) < SA.FEW,
                        "valuerts_median": round(float(np.median(va)), 4), "other_median": round(float(np.median(ob)), 4),
                        "median_diff": round(float(np.median(dd)), 4),
                        "median_diff_ci": SA._boot(cl, lambda idx: float(np.median(dd[idx]))),
                        "lower": int((dd < 0).sum()), "equal": int((dd == 0).sum()), "higher": int((dd > 0).sum()),
                        "p": None if not w else w["p"], "wilcoxon": w}
        out[bench] = {"tools": per_tool, "wilcoxon": tests}
    for bench in ("B1b", "B3"):
        cs = [c for c in cases if c["bench"] == bench and c["breaking"]]
        out[bench] = {t: {"n": len(ds), "detected": sum(d["det"] for d in ds), "undetected": sum(not d["det"] for d in ds)}
                      for t in TOOLS for ds in [[d for d in (detect(c, t) for c in cs) if d]]}
    return out


# ================================================================================================================= X7
def full_s(c):
    """The project-grouping time of a pair: the plain run's universe_s (a redo row: the stored row's)."""
    r = c["stored"] if c["redo"] and c.get("stored") else c["row"]
    u = r.get("universe_s")
    return float(u) if isinstance(u, (int, float)) and u > 0 else None


def x7(cases):
    cs = [c for c in cases if c["bench"] in ("B1", "held-out") and c["sc"] == "S"]
    projs = collections.defaultdict(list)
    for c in cs:
        projs[(c["bench"], c["project"])].append(c)
    groups = {}
    for (b, p), v in sorted(projs.items()):
        m = med([full_s(c) for c in v])
        g = next(n for n, lo, hi in GROUPS if m is not None and lo <= m < hi)
        groups[p] = {"bench": b, "median_full_s": m, "group": g, "pairs": len(v)}
    out = {"groups": groups, "projects": {}, "by_group": {}, "table": {}}
    cells = collections.defaultdict(list)   # (project, tool) -> [dict]
    for c in cs:
        for t in COST_TOOLS:
            v = SA.value(c, t)
            if not v:
                continue
            rr = ratio(c, t)
            saved = None if rr is None else rr["universe_s"] - (rr["sel_s"] + rr["test_s"])
            cells[(c["project"], t)].append({"share": v.get("share"), "e2e": None if rr is None else rr["pct"] / 100,
                                             "saved": saved, "sel": None if rr is None else rr["sel_s"],
                                             "full": None if rr is None else rr["universe_s"],
                                             "flags": [] if rr is None else rr["flags"]})

    def summ(xs):
        sv = [x["saved"] for x in xs if x["saved"] is not None]
        fl = [f for x in xs for f in x["flags"]]
        return {"n": len(xs), "median_share": med([x["share"] for x in xs]), "median_e2e": med([x["e2e"] for x in xs]),
                "e2e_n": sum(1 for x in xs if x["e2e"] is not None),
                "median_saved_s": med(sv), "mean_saved_s": mean(sv),
                "negative_share": round(sum(1 for s in sv if s < 0) / len(sv), 4) if sv else None,
                "median_sel_s": med([x["sel"] for x in xs]), "median_full_s": med([x["full"] for x in xs]),
                "provisional": sum(1 for x in xs if "provisional" in x["flags"]),
                "gap_run": sum(1 for f in fl if f.startswith("selection time from the gap run")),
                "toolcost": sum(1 for f in fl if f.startswith("selection time from TOOL_COST")),
                "no_selection_time": sum(1 for f in fl if f == "no selection time")}
    for p in groups:
        out["projects"][p] = {t: summ(cells.get((p, t), [])) for t in COST_TOOLS}
    for g, _, _ in GROUPS:
        ps = [p for p, v in groups.items() if v["group"] == g]
        out["by_group"][g] = {"projects": ps, "tools": {t: summ([x for p in ps for x in cells.get((p, t), [])]) for t in COST_TOOLS}}
    return out, cells


# ================================================================================================================= X8
def _file(n):
    return TP.sub("", n).split("::")[0]


def x8():
    import abl251 as A
    import v26_eval as V
    base = os.path.join(V.work_out(), "b1")
    rows = []
    projects = sorted(os.listdir(base)) if os.path.isdir(base) else []
    partial = {}
    for p in projects:
        v251 = A.v251_rows(p)
        want = sum(len(A._scs(r)) for r in v251.values())
        got = 0
        for f in sorted(glob.glob(os.path.join(base, p, "*.json"))):
            x = json.load(open(f))
            for sc in ("S", "F"):
                recs = x.get(sc)
                if not isinstance(recs, dict) or "score" not in (recs.get("off") or {}):
                    continue
                got += 1
                off = recs["off"]
                r = v251.get(x.get("id")) or next((rr for k, rr in v251.items() if k.startswith(str(x.get("id")))), {})
                u = r.get("universe_s") if isinstance(r.get("universe_s"), (int, float)) else None
                for conf in ("F2", "default+F2"):
                    cr = recs.get(conf) or {}
                    if "score" not in cr:
                        continue
                    so, sn = off["score"].get("time_share"), cr["score"].get("time_share")
                    if so is None or sn is None:
                        continue
                    ro, rn = off.get("raw"), cr.get("raw")
                    changed = (ro is None) != (rn is None) or (ro is not None and set(ro) != set(rn))
                    added = sorted(set(rn) - set(ro)) if ro is not None and rn is not None else []
                    rows.append({"project": p, "id": x.get("id"), "sc": sc, "conf": conf, "extra": sn - so,
                                 "changed": changed, "off_selected": off["score"].get("selected"),
                                 "selected": cr["score"].get("selected"), "added": added, "universe_s": u,
                                 "map": x.get("map"), "rn": rn})
        partial[p] = {"measured": got, "counted": want}
    out = {"partial": {p: v for p, v in partial.items() if v["measured"] < v["counted"]}, "configs": {}}
    for conf in ("F2", "default+F2"):
        rs = [r for r in rows if r["conf"] == conf]
        per = collections.defaultdict(list)
        for r in rs:
            per[r["project"]].append(r)

        def summ(xs):
            return {"n": len(xs), "mean_extra": mean([x["extra"] for x in xs]), "median_extra": med([x["extra"] for x in xs]),
                    "changed": sum(x["changed"] for x in xs)}
        pos = sorted((r for r in rs if r["extra"] > 0), key=lambda r: (-r["extra"], -len(r["added"])))
        tot = sum(r["extra"] for r in pos)
        tot_s = sum(r["extra"] * r["universe_s"] for r in pos if r["universe_s"])
        top = []
        for r in pos[:10]:
            byf = collections.Counter(_file(n) for n in r["added"])
            sizes, src = {}, "map"
            mp = r["map"]
            if mp and not os.path.isabs(mp):
                mp = os.path.join(W, mp)   # Track C records the map relative to the work folder
            try:
                if mp and os.path.exists(mp) and os.path.getsize(mp) < 120 * 2 ** 20:   # a JSON map takes several times its size in memory; the unit has 2 GB
                    cov = json.load(open(mp))
                    cnt = collections.Counter(_file(k) for k in cov if not k.startswith("__"))
                    sizes = {f: cnt.get(f) for f in byf}
                    del cov
                else:
                    raise MemoryError
            except (MemoryError, ValueError, OSError):
                src = "lower bound: the file's tests in F2's selection"
                cnt = collections.Counter(_file(n) for n in (r["rn"] or []))
                sizes = {f: cnt.get(f) for f in byf}
            top.append({"project": r["project"], "id": r["id"], "sc": r["sc"], "extra": round(r["extra"], 4),
                        "off_selected": r["off_selected"], "selected": r["selected"], "tests_added": len(r["added"]),
                        "files": [{"file": f, "added": n, "size": sizes.get(f)} for f, n in byf.most_common(5)],
                        "files_total": len(byf), "size_source": src})
        out["configs"][conf] = {
            "all": summ(rs), "projects": {p: summ(v) for p, v in sorted(per.items())}, "top10": top,
            "positive": len(pos), "total_extra": round(tot, 4),
            "top5_share": round(sum(r["extra"] for r in pos[:5]) / tot, 4) if tot else None,
            "top10_share": round(sum(r["extra"] for r in pos[:10]) / tot, 4) if tot else None,
            "total_extra_s": round(tot_s, 1),
            "top5_share_s": round(sum(r["extra"] * r["universe_s"] for r in sorted((q for q in pos if q["universe_s"]), key=lambda q: -q["extra"] * q["universe_s"])[:5]) / tot_s, 4) if tot_s else None,
            "top10_share_s": round(sum(r["extra"] * r["universe_s"] for r in sorted((q for q in pos if q["universe_s"]), key=lambda q: -q["extra"] * q["universe_s"])[:10]) / tot_s, 4) if tot_s else None}
    return out


# ================================================================================================================= X9
def x9(cases, cells):
    cs = [c for c in cases if c["bench"] in ("B1", "held-out") and c["sc"] == "S"]
    out = {}
    for p in sorted({c["project"] for c in cs}):
        pc = [c for c in cs if c["project"] == p]
        vr, src = [], collections.Counter()
        for c in pc:
            x = c["row"].get("record_s")
            if isinstance(x, (int, float)):
                vr.append(float(x)); src["v2.5.1 row"] += 1
            elif c.get("stored") and isinstance(c["stored"].get("record_s"), (int, float)):
                vr.append(float(c["stored"]["record_s"])); src["earlier recorder (stored row)"] += 1
        tm = [float(c["row"]["testmon_record_s"]) for c in pc if isinstance(c["row"].get("testmon_record_s"), (int, float))]
        res = {"bench": pc[0]["bench"], "pairs": len(pc)}
        for t, rec, s in (("proviso", vr, dict(src)), ("testmon", tm, {"row": len(tm)})):
            sv = [x["saved"] for x in cells.get((p, t), []) if x["saved"] is not None]
            ms = mean(sv)
            mr = med(rec)
            res[t] = {"record_median_s": mr, "record_n": len(rec), "record_source": s, "mean_saved_s": ms,
                      "payback_changes": (None if mr is None or ms is None else ("never" if ms <= 0 else round(mr / ms, 1)))}
        out[p] = res
    return out


# ============================================================================================================ compute
def compute():
    cases, notes = SA.load("v2.5.1")
    res = {"written": now(), "plan": "results/stats/PLAN.md section 6", "exploratory": True,
           "x5": x5(cases), "x6": x6(cases)}
    res["x7"], cells = x7(cases)
    res["x8"] = x8()
    res["x9"] = x9(cases, cells)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT + ".new", "w"), indent=1, default=str)
    os.replace(OUT + ".new", OUT)
    print("written", OUT)


# ============================================================================================================== write
def P(x):
    return "–" if x is None else f"{100 * x:.1f}%"


def pv(p):
    return "–" if p is None else ("<0.0001" if p < 1e-4 else f"{p:.4f}")


def ci(w):
    return "" if not w else f" [{100 * w[0]:.1f}, {100 * w[1]:.1f}]"


def s_(x):
    return "–" if x is None else f"{x:.1f}"


def write():
    r = json.load(open(OUT))
    L = [MARK, "", "## Exploratory X5 to X9 (user, 2026-12-18; exploratory, decided after the main results were seen; "
         "outside every Holm family, raw p only)", "",
         f"Written {r['written']} by `research/v2/stats_x59.py` from stored data only; definitions: results/stats/PLAN.md "
         "section 6 (committed before any number). Data: results/stats/explore_x59.json. Visible rule main, original rule "
         "beside. Held-out is reported like the rest.", ""]
    # X5
    x = r["x5"]
    L += ["### X5. Detection: does the selection reveal the regression?", "",
          "Detected: at least one failing test (the benchmark's reference set) caught; undetected: none caught; "
          "complete: none missed. Wilson 95% intervals in brackets. [original rule: detected / complete]", ""]
    for b, d in x["benches"].items():
        L += [f"**{b}**", "", "| Tool | n | Detected | Undetected | Complete | Original rule: detected / complete |",
              "|---|---|---|---|---|---|"]
        for t in TOOLS:
            v = d[t]
            if not v["n"]:
                L.append(f"| {NAME[t]} | 0 | – | – | – | – |")
                continue
            L.append(f"| {NAME[t]} | {v['n']} | {v['detected']}{ci(v['detected_wilson'])} | {v['undetected']} | "
                     f"{v['complete']}{ci(v['complete_wilson'])} | {v['detected_orig']} / {v['complete_orig']} |")
        L += ["", "McNemar's exact test on detection (visible rule; original beside):", "",
              "| ValueRTS against | n | both | ValueRTS only | other only | neither | p | original: VR only / other only, p |",
              "|---|---|---|---|---|---|---|---|"]
        for o in ("testmon", "namerts"):
            m, mo = x["mcnemar"][b][o]["visible"], x["mcnemar"][b][o]["original"]
            L.append(f"| {NAME[o]} | {m['n']} | {m['both']} | {m['valuerts_only']} | {m['other_only']} | {m['neither']} | "
                     f"{pv(m['p'])} | {mo['valuerts_only']} / {mo['other_only']}, {pv(mo['p'])} |")
        L.append("")
    L += ["**B3 per project** (visible rule): detected of n per tool; McNemar ValueRTS against testmon and NameRTS.", "",
          "| Project | " + " | ".join(NAME[t] for t in TOOLS) + " | vs testmon: VR only / other only, p | vs NameRTS |",
          "|---|" + "---|" * (len(TOOLS) + 2)]
    for p, d in x["b3_projects"].items():
        L.append(f"| {p} | " + " | ".join(f"{d['tools'][t]['detected']} of {d['tools'][t]['n']}" if d["tools"][t]["n"]
                                          else "–" for t in TOOLS) + " | "
                 + " | ".join(f"{d['mcnemar'][o]['valuerts_only']} / {d['mcnemar'][o]['other_only']}, {pv(d['mcnemar'][o]['p'])}"
                              for o in ("testmon", "namerts")) + " |")
    if x.get("b1b_no_failing"):
        L += ["", f"B1b instances with no failing test in the reference set (not breaking, left out of X5 and X6): "
              f"{len(x['b1b_no_failing'])} ({', '.join(x['b1b_no_failing'])})."]
    nd = x["valuerts_none_detected"]
    L += ["", f"**Cases where ValueRTS detects nothing: {sum(1 for c in nd if c['visible'])} under the visible rule, "
          f"{sum(1 for c in nd if c['original'])} under the original rule.**"]
    for c in nd:
        L.append(f"- {c['bench']}, {c['project']} {c['id']}: visible {'none detected' if c['visible'] else 'detected'}, "
                 f"original {'none detected' if c['original'] else 'detected'}")
    # X6
    x = r["x6"]
    L += ["", "### X6. Escalate-on-failure policy", "",
          "Policy, the same for every tool: run the selection; if a selected test fails (the tool detects the regression, "
          "X5, visible rule), run the rest of the suite. Cost: the selected share when nothing escalates, 100% when it "
          "does; end-to-end: the stored ratio, or (selection s + full suite s) / full suite s when it escalates "
          "(stored figures, to be replaced by Track F).", ""]
    for b in ("B1", "held-out"):
        d = x[b]
        L += [f"**{b}, scenario S, every pair**", "",
              "| Tool | n | Escalate (original) | Plain mean / median share | Policy mean / median share | "
              "End-to-end median, plain → policy (n) |", "|---|---|---|---|---|---|"]
        for t in COST_TOOLS:
            v = d["tools"][t]["all"]
            L.append(f"| {NAME[t]} | {v['n']} | {v['escalate']} ({v['escalate_orig']}) | {P(v['plain_mean'])} / "
                     f"{P(v['plain_median'])} | {P(v['policy_mean'])} / {P(v['policy_median'])} | "
                     f"{P(v['e2e_plain_median'])} → {P(v['e2e_policy_median'])} ({v['e2e_n']}) |")
        L += ["", "Per project, policy mean / median share (escalations), plain mean beside:", "",
              "| Project | " + " | ".join(NAME[t] for t in COST_TOOLS) + " |", "|---|" + "---|" * len(COST_TOOLS)]
        for p in sorted(d["tools"]["proviso"]["projects"]):
            L.append(f"| {p} | " + " | ".join(
                (lambda v: f"{P(v['policy_mean'])} / {P(v['policy_median'])} ({v['escalate']}); plain {P(v['plain_mean'])}"
                 if v else "–")(d["tools"][t]["projects"].get(p)) for t in COST_TOOLS) + " |")
        L += ["", "Wilcoxon signed-rank on policy shares, paired by change (median difference with the project-cluster "
              "bootstrap 95% interval; raw p):", "",
              "| ValueRTS against | n | clusters | VR median | other median | median difference | VR lower / equal / higher "
              "| p | rank-biserial |", "|---|---|---|---|---|---|---|---|---|"]
        for o in ("testmon", "namerts"):
            w = d["wilcoxon"][o]
            if not w.get("n"):
                L.append(f"| {NAME[o]} | 0 | | | | | | | |")
                continue
            L.append(f"| {NAME[o]} | {w['n']} | {w['clusters']}{' (few)' if w['few_clusters'] else ''} | "
                     f"{P(w['valuerts_median'])} | {P(w['other_median'])} | {100 * w['median_diff']:+.1f} pp "
                     f"[{100 * w['median_diff_ci'][0]:+.1f}, {100 * w['median_diff_ci'][1]:+.1f}] | {w['lower']} / "
                     f"{w['equal']} / {w['higher']} | {pv(w['p'])} | {(w['wilcoxon'] or {}).get('rank_biserial', '–')} |")
        L.append("")
    L += ["**B1b and B3** (every case breaking): under the policy the cost is 100% of the suite for every detected case.", "",
          "| Tool | B1b detected / undetected (n) | B3 detected / undetected (n) |", "|---|---|---|"]
    for t in TOOLS:
        a, b = x["B1b"][t], x["B3"][t]
        L.append(f"| {NAME[t]} | {a['detected']} / {a['undetected']} ({a['n']}) | {b['detected']} / {b['undetected']} ({b['n']}) |")
    # X7
    x = r["x7"]
    L += ["", "### X7. Cost by suite size", "",
          "Groups fixed first, from each project's median stored full-suite time (plain run, `universe_s`, scenario S):", "",
          "| Project | Benchmark | Pairs | Median full suite, s | Group |", "|---|---|---|---|---|"]
    for p, g in sorted(x["groups"].items(), key=lambda kv: kv[1]["median_full_s"] or 0):
        L.append(f"| {p} | {g['bench']} | {g['pairs']} | {s_(g['median_full_s'])} | {g['group']} |")
    L += ["", "Per group: median share of test time; median end-to-end share (stored figures, **to be replaced by Track F**); "
          "median seconds saved per change (full suite − selection − selected tests) and the share of changes with a "
          "negative saving. † no selection time (traditional rule).", "",
          "| Group | Tool | n | Median share | Median end-to-end | Median s saved | Negative saving |", "|---|---|---|---|---|---|---|"]
    for g, _, _ in GROUPS:
        d = x["by_group"][g]
        for t in COST_TOOLS:
            v = d["tools"][t]
            L.append(f"| {g} ({len(d['projects'])} projects) | {NAME[t]}{' †' if t == 'traditional' else ''} | {v['n']} | "
                     f"{P(v['median_share'])} | {P(v['median_e2e'])} | {s_(v['median_saved_s'])} | {P(v['negative_share'])} |")
    L += ["", "Per project (same columns, median share / median end-to-end / median s saved / negative):", "",
          "| Project | Group | " + " | ".join(NAME[t] for t in COST_TOOLS) + " |", "|---|---|" + "---|" * len(COST_TOOLS)]
    for p, g in sorted(x["groups"].items(), key=lambda kv: kv[1]["median_full_s"] or 0):
        L.append(f"| {p} | {g['group']} | " + " | ".join(
            (lambda v: f"{P(v['median_share'])} / {P(v['median_e2e'])} / {s_(v['median_saved_s'])} / {P(v['negative_share'])}")(
                x["projects"][p][t]) for t in COST_TOOLS) + " |")
    L += ["", "Seconds per project (medians over its S pairs). Marks: ‡ ValueRTS selection time from the gap run (median "
          "of its measured pairs, applied to every pair); § from TOOL_COST's main-slice run (one pair); * provisional rows "
          "(side slice or beside other timed work), counted.", "",
          "| Project | Full suite s | ValueRTS selection s | testmon selection s | Saved by ValueRTS s | Saved by testmon s | "
          "Marks (ValueRTS) |", "|---|---|---|---|---|---|---|"]
    for p, g in sorted(x["groups"].items(), key=lambda kv: kv[1]["median_full_s"] or 0):
        a, b = x["projects"][p]["proviso"], x["projects"][p]["testmon"]
        mk = ", ".join(m for m in ((f"‡ {a['gap_run']}" if a["gap_run"] else ""), (f"§ {a['toolcost']}" if a["toolcost"] else ""),
                                   (f"* {a['provisional']}" if a["provisional"] else "")) if m) or "–"
        L.append(f"| {p} | {s_(a['median_full_s'])} | {s_(a['median_sel_s'])} | {s_(b['median_sel_s'])} | "
                 f"{s_(a['median_saved_s'])} | {s_(b['median_saved_s'])} | {mk} |")
    # X8
    x = r["x8"]
    L += ["", "### X8. F2's cost split (Track C's records, B1, scenarios S and F)", ""]
    if x["partial"]:
        L += ["Partial (still being measured when computed): " + ", ".join(
            f"{p} {v['measured']} of {v['counted']}" for p, v in x["partial"].items()) + ".", ""]
    for conf, d in x["configs"].items():
        L += [f"**{conf}** against off: extra share of test time per pair-scenario; pair-scenarios whose selection changes "
              f"at all.", "", "| Project | n | Mean extra | Median extra | Selection changed |", "|---|---|---|---|---|"]
        for p, v in d["projects"].items():
            L.append(f"| {p} | {v['n']} | {100 * v['mean_extra']:+.2f} pp | {100 * v['median_extra']:+.2f} pp | {v['changed']} |")
        a = d["all"]
        L.append(f"| **all** | {a['n']} | {100 * a['mean_extra']:+.2f} pp | {100 * a['median_extra']:+.2f} pp | {a['changed']} |")
        L += ["", f"Concentration: of the total extra cost ({d['positive']} pair-scenarios with a positive extra share; "
              f"sum {100 * d['total_extra']:.1f} pp), the top 5 hold {P(d['top5_share'])} and the top 10 {P(d['top10_share'])}; "
              f"in seconds (extra share × the pair's suite time, total {d['total_extra_s']:.0f} s), the top 5 hold "
              f"{P(d['top5_share_s'])} and the top 10 {P(d['top10_share_s'])}.", "",
              "The ten largest (tests added over off; files with tests added, up to 5: tests added / file size):", ""]
        for t in d["top10"]:
            L.append(f"- {t['project']} {str(t['id'])[:12]} {t['sc']}: {100 * t['extra']:+.1f} pp, {t['off_selected']} → "
                     f"{t['selected']} (+{t['tests_added']} in {t['files_total']} files): " + ", ".join(
                         f"`{f['file']}` {f['added']} / {f['size'] if f['size'] is not None else '?'}" for f in t["files"])
                     + ("" if t["size_source"] == "map" else f" (size: {t['size_source']})"))
        L.append("")
    # X9
    x = r["x9"]
    L += ["### X9. Payback, provisional", "",
          "**Every figure provisional; recomputed from Track F.** One-time recording time (median of the project's S rows), "
          "mean seconds saved per change (X7) and the changes needed to pay the recording back (recording / mean saving; "
          "\"never\" when the mean saving is not positive).", "",
          "| Project | ValueRTS recording s (source) | ValueRTS mean saved s | ValueRTS payback, changes | testmon recording s | "
          "testmon mean saved s | testmon payback, changes |", "|---|---|---|---|---|---|---|"]
    for p, v in x.items():
        a, b = v["proviso"], v["testmon"]
        src = "; ".join(f"{k} {n}" for k, n in a["record_source"].items()) or "none"
        L.append(f"| {p} | {s_(a['record_median_s'])} ({src}) | {s_(a['mean_saved_s'])} | {a['payback_changes'] if a['payback_changes'] is not None else '–'} | "
                 f"{s_(b['record_median_s'])} | {s_(b['mean_saved_s'])} | {b['payback_changes'] if b['payback_changes'] is not None else '–'} |")
    L += ["", END]
    text = "\n".join(L) + "\n"
    md = open(STATS_MD).read()
    if MARK in md:
        md = md[:md.index(MARK)] + text.rstrip("\n") + md[md.index(END) + len(END):]
    else:
        md = md.rstrip("\n") + "\n\n" + text
    open(STATS_MD + ".new", "w").write(md)
    os.replace(STATS_MD + ".new", STATS_MD)
    print("written", STATS_MD)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("compute", "write", "all"):
        sys.exit(__doc__)
    if a[0] in ("compute", "all"):
        compute()
    if a[0] in ("write", "all"):
        write()
