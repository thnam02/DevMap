"""(user, 2026-12-17) Statistics on the headline comparisons (Part A) and the traditional test-selection metrics (Part B),
from the stored rows only: no tool run, no test run, no row changed. The plan, fixed before any number was computed:
results/stats/PLAN.md (2082bae9, amendments 4b55a782). Runs in its own environment (~/proviso-work/venv-stats: scipy,
numpy) on the side slice.

  python stats_ab.py a [ROWSET]   -> results/stats/STATS.md, results/stats/stats.json
  python stats_ab.py b [ROWSET]   -> results/classic.md (old file kept as classic.2026-11-27.md), results/stats/classic.json
ROWSET: v2.5.1 (the only one defined now; v2.6.0 is added when its rows exist, the analysis code unchanged).
"""
from __future__ import annotations

import collections
import glob
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import time

import numpy as np
import scipy
from scipy import stats as SS

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import end_to_end as E2E  # noqa: E402
import vo_report as VOR  # noqa: E402

RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUT = os.path.join(RES, "stats")
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
SEED, NBOOT = 20261217, 10000
OTHERS = ["testmon", "namerts", "ekstap", "traditional"]
NAME = {"proviso": "ValueRTS", "testmon": "testmon", "namerts": "NameRTS", "ekstap": "EkstaP",
        "traditional": "traditional rule", "tdad": "TDAD", "run_all": "run all"}
FEW = 20   # clusters under this: the few-clusters note
RELEASE_RE = re.compile(r"release", re.I)


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ============================================================================================================ rows
def _b1b_rows():
    files = sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl")))
    inc = VOR._b1b_inclusion()
    stored = VOR._rows(files, skip=("/2.5", "/2.5.1"))
    new = VOR._rows([os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")])
    native = VOR._rows(files, "/2.5.1")
    keep = {i for i, (ok, _) in inc.items() if ok}
    out = {}
    for i, r in {**new, **native}.items():
        if i in keep:
            out[i] = (r, stored.get(i) if i in new and i not in native else None, i in new and i not in native)
    return out, {"redo_rows": len(new), "native_rows": len(native), "included": len(keep)}


def load(rowset="v2.5.1"):
    """Cases: dicts with bench, project, cluster, id, sc, row, stored, redo, breaking, flags."""
    if rowset != "v2.5.1":
        sys.exit(f"rowset {rowset}: not defined yet (v2.5.1 only; v2.6.0 is added when its rows exist)")
    sets, cases, notes = E2E.sets(), [], {}
    for p, kind, rows, stored in sets["B1"]:
        for i, r in rows.items():
            cases.append({"bench": "B1", "project": p, "cluster": p, "id": i, "sc": "S", "row": r,
                          "stored": stored.get(i), "redo": kind == "redo", "kind": kind,
                          "breaking": bool((r.get("S") or {}).get("failing"))})
    notes["B1"] = {p: kind for p, kind, _, _ in sets["B1"]}
    b1b, notes["B1b"] = _b1b_rows()
    for i, (r, st, redo) in b1b.items():
        cases.append({"bench": "B1b", "project": r.get("repo") or i.rsplit("-", 1)[0], "cluster": i, "id": i, "sc": "R",
                      "row": r, "stored": st, "redo": redo, "kind": "redo" if redo else "native",
                      "breaking": bool((r.get("R") or {}).get("failing")), "freeze": VOR.freeze_row(r)})
    import b3
    b3r = b3.rows()
    n3 = 0
    for i, r in b3r.items():
        if r.get("status") == "ok" and r.get("reproduced") and (r.get("inclusion") or {}).get("included"):
            n3 += 1
            u = r.get("universe") or 0
            cases.append({"bench": "B3", "project": r.get("repo"), "cluster": r.get("instance"), "id": i, "sc": "A",
                          "row": r, "stored": None, "redo": False, "kind": "native", "breaking": True,
                          "session": r.get("collect_failure") == "session",
                          "fail90": bool(u) and len((r.get("A") or {}).get("failing") or []) / u >= 0.9})
    notes["B3"] = {"counted": n3, "rows": len(b3r)}
    for p, kind, rows, stored in sets["held-out"]:
        for i, r in rows.items():
            cases.append({"bench": "held-out", "project": p, "cluster": p, "id": i, "sc": "S", "row": r, "stored": None,
                          "redo": False, "kind": kind, "breaking": bool((r.get("S") or {}).get("failing")),
                          "release_merge": release_merge(p, i, r)})
    return cases, notes


_CLONES = {}


def release_merge(project, commit, row):
    """PLAN 4, 3.4: `merge` true and the commit subject names a release branch or tag."""
    if not row.get("merge"):
        return False
    if project not in _CLONES:
        cand = [os.path.join(W, project, "src")] + sorted(glob.glob(os.path.join(W, project, "trees", "*")))
        _CLONES[project] = next((c for c in cand if os.path.exists(os.path.join(c, ".git"))), None)
    d = _CLONES[project]
    if not d:
        return None
    s = subprocess.run(["git", "-C", d, "log", "-1", "--format=%s", commit], capture_output=True, text=True).stdout.strip()
    return bool(RELEASE_RE.search(s)) if s else None


def _od():
    """Order-dependent failing tests (results/order_dependent.json): {(bench, project, id): set(tests)}."""
    x = json.load(open(os.path.join(RES, "order_dependent.json")))
    out = {}
    for bench, d in x.items():
        for p, ids in d.items():
            for i, ts in ids.items():
                out[(bench.upper() if bench != "b1b" else "B1b", p, i)] = set(ts)
    return out


OD = None


def od_tests(c):
    global OD
    if OD is None:
        OD = _od()
    for (b, p, i), ts in OD.items():
        if b == c["bench"].upper() and p == c["project"] and (c["id"].startswith(i) or i.startswith(c["id"])):
            return ts
    return set()


# ===================================================================================================== per case value
_VIS = {}


def value(c, tool, rule="visible", od=False):
    """{"ok": bool | None, "share": float | None, "e2e": float | None} or None when the tool has no counted entry."""
    r, sc = c["row"], c["sc"]
    if c["bench"] == "B3":
        import b3
        import visible as VIS
        if r["id"] not in _VIS:
            _VIS[r["id"]] = b3._vis_view(r)
        vis = _VIS[r["id"]].get(tool)
        orig = (r.get("b3") or {}).get(tool)
        if vis is None or orig is None:
            return None
        ok = (vis if rule == "visible" else orig).get("all_broken_selected")
        if od:
            ts = od_tests(c)
            if ts:
                A = r.get("A") or {}
                fail = set(A.get("failing") or []) - ts
                e = (A.get("tools") or {}).get(tool) or {}
                mv = VIS.b3_missed_visible(r, tool) if rule == "visible" else e.get("missed")
                ok = None if not fail else not (set(mv or []) - ts)
        e2e = vis.get("e2e_cold_pct" if tool == "proviso" else "e2e_pct")
        return {"ok": ok, "share": None if vis.get("pct_time") is None else vis["pct_time"] / 100,
                "e2e": None if e2e is None else e2e / 100}
    x = r.get(sc) or {}
    e = (x.get("tools") or {}).get(tool)
    if not isinstance(e, dict) or "error" in e or e.get("did_not_run"):
        return None
    key = "missed_visible" if rule == "visible" else "missed"
    ok = None if key not in e else not e[key]
    if od and ok is not None:
        ts = od_tests(c)
        if ts:
            fail = set(x.get("failing") or []) - ts
            ok = None if not fail else not (set(e[key]) - ts)
    e2e = None
    if not c.get("freeze"):
        rr = E2E.ratio(r, sc, "proviso (incl. base)" if tool == "proviso" else tool, c["stored"], c["project"], c["redo"])
        e2e = None if rr is None else rr["pct"] / 100
    return {"ok": ok, "share": e.get("time_share") if not c.get("freeze") else None, "e2e": e2e,
            "e2e_flags": (rr or {}).get("flags") if not c.get("freeze") and rr else None}


# ========================================================================================================= statistics
def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def mcnemar(b, c):
    if b + c == 0:
        return None
    return float(SS.binomtest(min(b, c), b + c, 0.5).pvalue)


def _boot(clusters, stat):
    """Percentile cluster bootstrap: clusters = list of index arrays; stat(idx) -> float."""
    rng = random.Random(SEED)
    k = len(clusters)
    vals = []
    for _ in range(NBOOT):
        idx = np.concatenate([clusters[rng.randrange(k)] for _ in range(k)])
        vals.append(stat(idx))
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


def _clusters(cl):
    by = collections.OrderedDict()
    for i, c in enumerate(cl):
        by.setdefault(c, []).append(i)
    return [np.array(v) for v in by.values()]


def wilcoxon(d):
    """PLAN 2: zeros dropped, average ranks; exact when n <= 50 without ties, else normal approximation (tie-corrected,
    no continuity correction). Returns p, method, n used, W+, W-, rank-biserial."""
    d = np.asarray([v for v in d if v != 0], float)
    n = len(d)
    if n == 0:
        return None
    ranks = SS.rankdata(np.abs(d))
    ties = len(set(np.abs(d))) < n
    method = "exact" if n <= 50 and not ties else "approx"
    res = SS.wilcoxon(d, zero_method="wilcox", alternative="two-sided", method=method, correction=False)
    wp, wm = float(ranks[d > 0].sum()), float(ranks[d < 0].sum())
    return {"p": float(res.pvalue), "method": method, "n_nonzero": n, "W+": wp, "W-": wm,
            "rank_biserial": round((wp - wm) / (wp + wm), 4)}


def holm(ps):
    """ps: {key: p} -> {key: adjusted p}."""
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, out, run = len(items), {}, 0.0
    for j, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - j) * p))
        out[k] = run
    return out


# ============================================================================================================ A1, A2
def a1(cases, other, rule="visible", od=False, label=""):
    rows = []
    for c in cases:
        v, o = value(c, "proviso", rule, od), value(c, other, rule, od)
        if v and o and v["ok"] is not None and o["ok"] is not None:
            rows.append((c["cluster"], v["ok"], o["ok"]))
    n = len(rows)
    if not n:
        return {"n": 0, "label": label}
    both = sum(1 for _, a, b in rows if a and b)
    vr_only = sum(1 for _, a, b in rows if a and not b)
    ot_only = sum(1 for _, a, b in rows if b and not a)
    neither = n - both - vr_only - ot_only
    va = np.array([a for _, a, _ in rows], float)
    ob = np.array([b for _, _, b in rows], float)
    cl = _clusters([x for x, _, _ in rows])
    out = {"label": label, "n": n, "clusters": len(cl), "both_complete": both, "valuerts_only": vr_only,
           "other_only": ot_only, "neither": neither,
           "valuerts_complete": int(va.sum()), "other_complete": int(ob.sum()),
           "valuerts_wilson": wilson(int(va.sum()), n), "other_wilson": wilson(int(ob.sum()), n),
           "diff": round(float(va.mean() - ob.mean()), 4),
           "diff_ci": _boot(cl, lambda idx: float(va[idx].mean() - ob[idx].mean())),
           "p": mcnemar(vr_only, ot_only)}
    out["few_clusters"] = len(cl) < FEW
    return out


def a2(cases, other, metric, label=""):
    rows = []
    for c in cases:
        v, o = value(c, "proviso"), value(c, other)
        if v and o and v.get(metric) is not None and o.get(metric) is not None:
            rows.append((c["cluster"], c["project"], v[metric], o[metric]))
    n = len(rows)
    if not n:
        return {"n": 0, "label": label}
    va = np.array([r[2] for r in rows])
    ob = np.array([r[3] for r in rows])
    d = va - ob
    cl = _clusters([r[0] for r in rows])
    w = wilcoxon(d)
    out = {"label": label, "n": n, "clusters": len(cl), "few_clusters": len(cl) < FEW,
           "valuerts_median": round(float(np.median(va)), 4), "valuerts_mean": round(float(va.mean()), 4),
           "other_median": round(float(np.median(ob)), 4), "other_mean": round(float(ob.mean()), 4),
           "median_diff": round(float(np.median(d)), 4),
           "median_diff_ci": _boot(cl, lambda idx: float(np.median(d[idx]))),
           "lower": int((d < 0).sum()), "equal": int((d == 0).sum()), "higher": int((d > 0).sum()),
           "p": None if not w else w["p"], "wilcoxon": w}
    per = collections.defaultdict(list)
    for _, p, a, b in rows:
        per[p].append((a, b))
    out["per_project"] = {p: {"n": len(v), "valuerts_median": round(float(np.median([a for a, _ in v])), 4),
                              "other_median": round(float(np.median([b for _, b in v])), 4),
                              "lower": sum(1 for a, b in v if a < b), "equal": sum(1 for a, b in v if a == b),
                              "higher": sum(1 for a, b in v if a > b)} for p, v in sorted(per.items())}
    return out


def a2_projects(cases, other, metric, label=""):
    """PLAN 4, 3.6: each tool's median per project, ValueRTS against the other across projects (Wilcoxon)."""
    per = collections.defaultdict(lambda: ([], []))
    for c in cases:
        v, o = value(c, "proviso"), value(c, other)
        if v and o and v.get(metric) is not None and o.get(metric) is not None:
            per[c["project"]][0].append(v[metric])
            per[c["project"]][1].append(o[metric])
    meds = {p: (float(np.median(a)), float(np.median(b))) for p, (a, b) in sorted(per.items())}
    d = [a - b for a, b in meds.values()]
    w = wilcoxon(d)
    return {"label": label, "n": len(meds), "per_project_medians": {p: [round(a, 4), round(b, 4)] for p, (a, b) in meds.items()},
            "lower": sum(1 for x in d if x < 0), "equal": sum(1 for x in d if x == 0), "higher": sum(1 for x in d if x > 0),
            "p": None if not w else w["p"], "wilcoxon": w}


def descr(cases, tool, metric=None, rule="visible"):
    vals = [value(c, tool, rule) for c in cases]
    vals = [v for v in vals if v]
    if metric is None:
        oks = [v["ok"] for v in vals if v["ok"] is not None]
        return {"n": len(oks), "complete": sum(oks), "wilson": wilson(sum(oks), len(oks))}
    xs = [v[metric] for v in vals if v.get(metric) is not None]
    return {"n": len(xs), "median": round(float(np.median(xs)), 4) if xs else None,
            "mean": round(float(np.mean(xs)), 4) if xs else None}


def part_a(rowset):
    cases, notes = load(rowset)
    by = collections.defaultdict(list)
    for c in cases:
        by[c["bench"]].append(c)
    safety = {"B1": [c for c in by["B1"] if c["breaking"]], "B1b": by["B1b"], "B3": by["B3"]}
    cost = {"B1": by["B1"], "B1b": by["B1b"], "B3": by["B3"], "held-out": by["held-out"]}
    res = {"written": now(), "rowset": rowset, "plan": "results/stats/PLAN.md (2082bae9; amendments 4b55a782)",
           "versions": {"python": sys.version.split()[0], "scipy": scipy.__version__, "numpy": np.__version__},
           "seed": SEED, "resamples": NBOOT, "notes": notes, "main": {}, "original": {}, "sensitivity": {},
           "exploratory": {}}
    M, O, S, X = res["main"], res["original"], res["sensitivity"], res["exploratory"]
    for b, cs in safety.items():
        for t in OTHERS:
            M[f"A1 {b} ValueRTS vs {NAME[t]}"] = a1(cs, t, "visible", label=f"{b}, safety, visible rule")
            O[f"A1 {b} ValueRTS vs {NAME[t]} (original rule)"] = a1(cs, t, "original", label=f"{b}, safety, original rule")
    projs3 = sorted({c["project"] for c in by["B3"]})
    for p in projs3:
        cs = [c for c in by["B3"] if c["project"] == p]
        for t in OTHERS:
            M[f"A1 B3 {p} ValueRTS vs {NAME[t]}"] = a1(cs, t, "visible", label=f"B3 {p}, safety, visible rule")
            O[f"A1 B3 {p} ValueRTS vs {NAME[t]} (original rule)"] = a1(cs, t, "original", label=f"B3 {p}, original rule")
    for b, cs in cost.items():
        for m in ("share", "e2e"):
            for t in OTHERS:
                M[f"A2 {b} {m} ValueRTS vs {NAME[t]}"] = a2(cs, t, m, label=f"{b}, {m}")
    # ---------------------------------------------------------------- sensitivity (PLAN 2, A4; amendments 3.2, 3.6)
    for t in OTHERS:
        for m in ("share", "e2e"):
            S[f"B1 breaking pairs only, {m}, ValueRTS vs {NAME[t]}"] = a2(safety["B1"], t, m, "B1 breaking only")
            S[f"B1 per-project medians, {m}, ValueRTS vs {NAME[t]}"] = a2_projects(by["B1"], t, m, "B1 projects")
            S[f"held-out per-project medians, {m}, ValueRTS vs {NAME[t]}"] = a2_projects(by["held-out"], t, m, "held-out projects")
        for b in ("B1", "B3"):
            S[f"{b} order-dependent tests excluded, safety, ValueRTS vs {NAME[t]}"] = a1(safety[b], t, "visible", od=True,
                                                                                        label=f"{b} without order-dependent")
        nos = [c for c in by["B3"] if not c.get("session")]
        S[f"B3 without session-level cases, safety, ValueRTS vs {NAME[t]}"] = a1(nos, t, "visible", label="B3 no session")
        for m in ("share", "e2e"):
            S[f"B3 without session-level cases, {m}, ValueRTS vs {NAME[t]}"] = a2(nos, t, m, "B3 no session")
            ho = by["held-out"]
            for lab, cs in (("without release merges", [c for c in ho if not c.get("release_merge")]),
                            ("without fsspec", [c for c in ho if c["project"] != "fsspec"]),
                            ("without release merges and fsspec", [c for c in ho if not c.get("release_merge")
                                                                    and c["project"] != "fsspec"])):
                S[f"held-out {lab}, {m}, ValueRTS vs {NAME[t]}"] = a2(cs, t, m, f"held-out {lab}")
    # ---------------------------------------------------------------- exploratory (no tests)
    no90 = [c for c in by["B3"] if not c.get("fail90")]
    X["B3 without cases where >= 90% of tests fail"] = {
        "cases": len(no90), "left_out": len(by["B3"]) - len(no90),
        "complete": {NAME[t]: descr(no90, t) for t in ["proviso"] + OTHERS},
        "share_median": {NAME[t]: descr(no90, t, "share") for t in ["proviso"] + OTHERS}}
    X["B1 every pair in scenario S is the A2 set; breaking-only is in the sensitivity family"] = {}
    res["counts"] = {"B1 pairs": len(by["B1"]), "B1 breaking pairs (S)": len(safety["B1"]), "B1b cases": len(by["B1b"]),
                     "B1b freeze rows": sum(1 for x in by["B1b"] if x.get("freeze")),
                     "B3 cases": len(by["B3"]), "B3 session-level": sum(1 for c in by["B3"] if c.get("session")),
                     "B3 >= 90% failing": sum(1 for c in by["B3"] if c.get("fail90")),
                     "held-out pairs": len(by["held-out"]),
                     "held-out release merges": sum(1 for c in by["held-out"] if c.get("release_merge")),
                     "held-out release merge unknown": sum(1 for c in by["held-out"] if c.get("release_merge") is None),
                     "order-dependent cases": sum(1 for c in cases if od_tests(c))}
    res["descriptive"] = {b: {NAME[t]: {"complete": descr(cs, t) if b != "held-out" else None,
                                        "share": descr(cs, t, "share"), "e2e": descr(cs, t, "e2e")}
                              for t in ["proviso"] + OTHERS} for b, cs in cost.items()}
    for fam in (M, O, S):
        ps = {k: v["p"] for k, v in fam.items() if v.get("p") is not None}
        adj = holm(ps)
        for k, v in fam.items():
            v["p_holm"] = adj.get(k)
            v["testable"] = k in adj
    res["family_sizes"] = {"main": sum(1 for v in M.values() if v["testable"]),
                           "original": sum(1 for v in O.values() if v["testable"]),
                           "sensitivity": sum(1 for v in S.values() if v["testable"])}
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(os.path.join(OUT, "stats.json.new"), "w"), indent=1, default=str)
    os.replace(os.path.join(OUT, "stats.json.new"), os.path.join(OUT, "stats.json"))
    write_a(res)


# ========================================================================================================= report A
def _p(x):
    return "–" if x is None else ("<0.0001" if x < 1e-4 else f"{x:.4f}")


def _pct(x):
    return "–" if x is None else f"{100 * x:.1f}%"


def _w(w):
    return "–" if not w else f"{100 * w[0]:.1f}–{100 * w[1]:.1f}%"


def _ci(ci, few, pct=True):
    if not ci:
        return "–"
    s = f"[{100 * ci[0]:+.1f}, {100 * ci[1]:+.1f}] pp" if pct else f"[{ci[0]:.3f}, {ci[1]:.3f}]"
    return s + (" ¹" if few else "")


def write_a(res):
    c = res["counts"]
    L = [f"# Statistics on the headline comparisons ({res['rowset']})", "",
         f"Written {res['written']} by `research/v2/stats_ab.py a` from the stored rows only (no tool or test run, no row "
         f"changed). Plan: {res['plan']}, fixed before any number was computed. Environment: a separate venv for these "
         f"scripts only, Python {res['versions']['python']}, scipy {res['versions']['scipy']}, numpy "
         f"{res['versions']['numpy']}. Bootstrap: {res['resamples']:,} resamples, seed {res['seed']}, percentile "
         "intervals, clusters as in the plan. ¹ fewer than 20 clusters: percentile cluster-bootstrap intervals tend to "
         "be too narrow with this few clusters.", "",
         "**Rows.** The same sets the benchmark reports use: B1 as results/b1/VALUERTS_V25.md and END_TO_END.md (the "
         "v2.5.1 redo rows for " + ", ".join(p for p, k in res["notes"]["B1"].items() if k == "redo") + "; the rows run "
         "in full on v2.5.1 for " + ", ".join(p for p, k in res["notes"]["B1"].items() if k == "native") + "); B1b as "
         "VALUERTS_V25.md and results/b1b/report.md (the instances the inclusion rule keeps: "
         f"{res['notes']['B1b']['included']}; redo rows {res['notes']['B1b']['redo_rows']}, rows run in full on v2.5.1 "
         f"{res['notes']['B1b']['native_rows']}); B3 as results/b3/report.md's counted cases (reproduced, inclusion rule: "
         f"{res['notes']['B3']['counted']}); held-out as results/heldout/b1/report.md (every pair). **Differences**: "
         "END_TO_END.md's B1b figures do not apply the inclusion rule (here they do, as the B1b report does); " +
         (f"B1b rows that ran through the disk freeze of 2026-12-16 ({c.get('B1b freeze rows', 0)} read: sympy 20428, "
          "23117, 24152; **pending their rerun**, user 2026-12-18) are left out of every time figure, their selections "
          "counted as stored (as VALUERTS_V25.md); " if c.get("B1b freeze rows") else
          "the three B1b rows that ran through the disk freeze of 2026-12-16 (sympy 20428, 23117, 24152) were run "
          "again on 2026-12-18 and the reruns are counted like every row; the freeze rows are kept in "
          "results/b1b/superseded.jsonl (user, 2026-12-17/18); ") +
         "a tool entry that did not run (`did_not_run`) or has an error is left out of that tool's pairs.", "",
         f"**Counts.** B1 pairs {c['B1 pairs']} (breaking in S: {c['B1 breaking pairs (S)']}); B1b cases {c['B1b cases']}; "
         f"B3 cases {c['B3 cases']} (session-level collection failures {c['B3 session-level']}: the B3 report's "
         f"definition; >= 90% of tests failing: {c['B3 >= 90% failing']}); held-out pairs {c['held-out pairs']} "
         f"(release merges {c['held-out release merges']}"
         + (f", subject unreadable {c['held-out release merge unknown']}" if c["held-out release merge unknown"] else "")
         + f"); cases with an order-dependent failing test {c['order-dependent cases']}.", "",
         "**Release-merge pairs** (held-out; the held-out report states no definition, so the plan's is used): the row's "
         "`merge` is true and the commit subject names a release branch or tag (`release`, any case).", "",
         "**Definitions.** Complete: no failing test missed (visible rule: `missed_visible` empty; B3: every broken test "
         "selected, session-level cases by whether the tool's own run shows the error). Share of test time: the "
         "selected tests' call-phase time over the universe's. End-to-end share: (selection time + selected-test time) / "
         "universe time (END_TO_END.md); ValueRTS with its cold call including the per-base part (B3: its cold call). "
         "Differences are ValueRTS minus the other tool: a negative cost difference means ValueRTS is cheaper; a positive "
         "safety difference means ValueRTS is complete more often.", "",
         f"**Holm families.** Main (visible rule; A1 and A2 together): {res['family_sizes']['main']} tests. Original "
         f"rule: {res['family_sizes']['original']}. Sensitivity: {res['family_sizes']['sensitivity']}. A test with no "
         "discordant pair (McNemar) or no non-zero difference (Wilcoxon) is not testable and is not in a family.", ""]
    M, O, S = res["main"], res["original"], res["sensitivity"]

    def a1_table(keys, fam, rule):
        out = ["| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete "
               "(Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |", "|---|---|---|---|---|---|---|---|"]
        for k in keys:
            v = fam[k]
            if not v.get("n"):
                out.append(f"| {k} | 0 | – | – | – | – | – | – |")
                continue
            n = v["n"]
            out.append(f"| {k.replace(' (original rule)', '')} | {n} | {v['both_complete']} / {v['valuerts_only']} / "
                       f"{v['other_only']} / {v['neither']} | {v['valuerts_complete']} ({_pct(v['valuerts_complete'] / n)}; "
                       f"{_w(v['valuerts_wilson'])}) | "
                       f"{v['other_complete']} ({_pct(v['other_complete'] / n)}; "
                       f"{_w(v['other_wilson'])}) | {100 * v['diff']:+.1f} pp "
                       f"{_ci(v['diff_ci'], v['few_clusters'])} | {_p(v['p'])} | {_p(v.get('p_holm'))} |")
        return out

    def a2_table(keys, fam):
        out = ["| Comparison | n | ValueRTS median / mean | other median / mean | median difference (95% bootstrap) | "
               "VR lower / equal / higher | Wilcoxon p (method) | rank-biserial | Holm p |",
               "|---|---|---|---|---|---|---|---|---|"]
        for k in keys:
            v = fam[k]
            if not v.get("n"):
                out.append(f"| {k} | 0 | – | – | – | – | – | – | – |")
                continue
            w = v.get("wilcoxon") or {}
            if "per_project_medians" in v:
                out.append(f"| {k} | {v['n']} projects | – | – | – | {v['lower']} / {v['equal']} / {v['higher']} | "
                           f"{_p(v['p'])} ({w.get('method', '–')}) | {w.get('rank_biserial', '–')} | {_p(v.get('p_holm'))} |")
                continue
            out.append(f"| {k} | {v['n']} | {_pct(v['valuerts_median'])} / {_pct(v['valuerts_mean'])} | "
                       f"{_pct(v['other_median'])} / {_pct(v['other_mean'])} | {100 * v['median_diff']:+.1f} pp "
                       f"{_ci(v['median_diff_ci'], v['few_clusters'])} | {v['lower']} / {v['equal']} / {v['higher']} | "
                       f"{_p(v['p'])} ({w.get('method', '–')}) | {w.get('rank_biserial', '–')} | {_p(v.get('p_holm'))} |")
        return out

    L += ["## A1. Safety (visible rule; main family)", ""]
    overall = lambda k: k.startswith("A1") and k.split()[2] == "ValueRTS"
    L += a1_table([k for k in M if overall(k)], M, "visible")
    L += ["", "### A1, B3 per project (visible rule; main family)", ""]
    L += a1_table([k for k in M if k.startswith("A1 B3 ") and not overall(k)], M, "visible")
    L += ["", "### A1 under the original rule (its own Holm family)", ""]
    L += a1_table(list(O), O, "original")
    L += ["", "## A2. Cost (main family)", "",
          "B1 and held-out: every changed pair in scenario S (amendment 3.2); B1b: scenario R; B3: scenario A. `share`: "
          "share of test time; `e2e`: end-to-end share.", ""]
    L += a2_table([k for k in M if k.startswith("A2")], M)
    L += ["", "### A2 per project (no tests)", "",
          "| Comparison | Project | n | ValueRTS median | other median | VR lower / equal / higher |", "|---|---|---|---|---|---|"]
    for k in [k for k in M if k.startswith("A2")]:
        for p, v in (M[k].get("per_project") or {}).items():
            L.append(f"| {k[3:]} | {p} | {v['n']} | {_pct(v['valuerts_median'])} | {_pct(v['other_median'])} | "
                     f"{v['lower']} / {v['equal']} / {v['higher']} |")
    L += ["", "## A4. Sensitivity (its own Holm family)", ""]
    L += a1_table([k for k in S if "safety" in k], S, "visible")
    L += [""] + a2_table([k for k in S if "safety" not in k], S)
    L += ["", "## Exploratory (no tests)", ""]
    x = res["exploratory"]["B3 without cases where >= 90% of tests fail"]
    L += [f"B3 without the cases where at least 90% of the universe's tests fail ({x['left_out']} left out, "
          f"{x['cases']} kept): complete (visible rule) " + "; ".join(
              f"{t} {v['complete']} of {v['n']}" for t, v in x["complete"].items()) + "; median share of test time "
          + "; ".join(f"{t} {_pct(v['median'])}" for t, v in x["share_median"].items()) + ".", ""]
    L += ["## Every tool, descriptive", "", "| Bench | Tool | complete (visible) | share median / mean | e2e median / mean |",
          "|---|---|---|---|---|"]
    for b, d in res["descriptive"].items():
        for t, v in d.items():
            cp = v["complete"]
            cps = "–" if not cp else f"{cp['complete']} of {cp['n']}"
            L.append(f"| {b} | {t} | {cps} | "
                     f"{_pct(v['share']['median'])} / {_pct(v['share']['mean'])} (n {v['share']['n']}) | "
                     f"{_pct(v['e2e']['median'])} / {_pct(v['e2e']['mean'])} (n {v['e2e']['n']}) |")
    p = os.path.join(OUT, "STATS.md")
    open(p + ".new", "w").write("\n".join(L) + "\n")
    os.replace(p + ".new", p)
    print(p)


# ============================================================================================================ part B
NR_ISO = {"B1": {"pvlib", "pygments", "loguru", "datasette", "sqlglot", "seaborn", "sphinx", "xarray"},
          "B1b": {"mwaskom__seaborn", "sphinx-doc__sphinx", "pallets__flask"}}


def _entry(c, sc, tool):
    e = (((c["row"].get(sc) or {}).get("tools")) or {}).get(tool)
    return e if isinstance(e, dict) and "error" not in e and not e.get("did_not_run") else None


def part_b(rowset):
    cases, notes = load(rowset)
    tools = ["proviso", "traditional", "testmon", "namerts", "ekstap", "tdad"]
    groups = collections.defaultdict(list)
    for c in cases:
        if c["bench"] in ("B1", "held-out", "B1b"):
            for sc in (("S", "F") if c["bench"] != "B1b" else ("R",)):
                if sc in c["row"] and "tools" in (c["row"].get(sc) or {}):
                    groups[(c["bench"], c["project"])].append((c, sc))
    res = {"written": now(), "rowset": rowset, "per_project": {}, "summary": {}}

    def metrics(items, tool):
        m = collections.Counter()
        sel, ts, e2e, e2e_prov = [], [], [], 0
        for c, sc in items:
            e = _entry(c, sc, tool)
            if not e:
                continue
            x = c["row"][sc]
            m["pairs"] += 1
            brk = bool(x.get("failing"))
            m["breaking"] += brk
            if brk and e.get("missed_visible"):
                m["viol_visible"] += 1
            if brk and e.get("missed"):
                m["viol_original"] += 1
            for ref in ("func", "exec"):
                k = e.get(f"skipped_{ref}")
                if k is None:
                    continue
                m[f"{ref}_scored"] += 1
                m[f"{ref}_unsafe"] += k > 0
                m[f"{ref}_skipped"] += k
                m[f"{ref}_ref"] += ((x.get("ref") or {}).get(ref) or 0)
                m[f"{ref}_files_unsafe"] += (e.get(f"skipped_{ref}_files") or 0) > 0
            u = c["row"].get("universe")
            if u and e.get("selected") is not None:
                sel.append(e["selected"] / u)
            if e.get("time_share") is not None and not c.get("freeze"):
                ts.append(e["time_share"])
            rr = None if c.get("freeze") else E2E.ratio(c["row"], sc, "proviso (incl. base)" if tool == "proviso" else tool,
                                                         c["stored"], c["project"], c["redo"])
            if rr:
                e2e.append(rr["pct"] / 100)
                e2e_prov += "provisional" in rr["flags"]
        f = lambda xs: None if not xs else {"mean": round(float(np.mean(xs)), 4), "median": round(float(np.median(xs)), 4), "n": len(xs)}
        return {**m, "selection_ratio": f(sel), "time_ratio": f(ts), "e2e_ratio": f(e2e), "e2e_provisional": e2e_prov}

    for (b, p), items in sorted(groups.items()):
        res["per_project"][f"{b} {p}"] = {t: metrics(items, t) for t in tools}
        nr = {c["row"].get("namerts_mode", {}).get("mode") if isinstance(c["row"].get("namerts_mode"), dict) else None
              for c, _ in items}
        res["per_project"][f"{b} {p}"]["_namerts"] = {
            "one_process": b == "held-out" or None in nr or "one process" in nr,
            "isolation_rerun_queued": p in NR_ISO.get(b, set()),
            "held_out_rerun": "waits for the user" if b == "held-out" else None}
    for b in ("B1", "held-out", "B1b"):
        items = [it for (bb, _), its in groups.items() if bb == b for it in its]
        if items:
            res["summary"][b] = {t: metrics(items, t) for t in tools}
    json.dump(res, open(os.path.join(OUT, "classic.json"), "w"), indent=1, default=str)
    write_b(res)


def write_b(res):
    old = os.path.join(RES, "classic.md")
    keep = os.path.join(RES, "classic.2026-11-27.md")
    if os.path.exists(old) and not os.path.exists(keep):
        shutil.copy2(old, keep)
    L = ["# Traditional test-selection metrics (" + res["rowset"] + ")", "",
         f"Written {res['written']} by `research/v2/stats_ab.py b` from the final rows (the same sets as results/stats/"
         "STATS.md), every tool, every project of B1 and held-out, and B1b. The earlier 5-project file is kept as "
         "results/classic.2026-11-27.md. Units: pair-scenarios (B1 and held-out: S and F; B1b: R); every changed pair "
         "is included, breaking or not, unless a column says otherwise.", "",
         "**Definitions.**",
         "- **Safety violations**: pair-scenarios with a failing test where a failing test is not selected (visible rule: "
         "`missed_visible`; original rule beside: `missed`), out of the pair-scenarios with a failing test, and out of all "
         "changed pair-scenarios.",
         "- **SafeR (NameRTS's definition)**, reference = every test that ran a modified function (`skipped_func`): "
         "pair-scenarios that skip such a test (unsafe), such tests skipped of all such tests, and pair-scenarios that "
         "skip such a test file (NameRTS-style, file level).",
         "- **Strict execution-based reference** = every test that executed changed code, import-time code included "
         "(`skipped_exec`), as in the old file: the same three counts.",
         "- **Test selection ratio**: selected tests / all tests of the universe, mean and median.",
         "- **Test time ratio**: call-phase time of the selected tests / that of the universe (`time_share`).",
         "- **End-to-end time ratio**: (selection time + selected-test time) / universe time (END_TO_END.md), ValueRTS's "
         "cold call including the per-base part; where measured. *Provisional*: rows whose times were taken on the side "
         "slice or beside other timed work (END_TO_END.md's mark), counted per cell; B1b rows that ran through the disk "
         "freeze are left out of every time ratio.",
         "- **NameRTS rows**: held-out rows are all one process (their isolation rerun waits for the user); the B1 and B1b "
         "projects marked *queued* are replaced by the NameRTS isolation rerun (nriso_full.sh) when it lands.", ""]

    def row(t, v, label):
        pc = lambda a, b: "–" if not b else f"{a} of {b} ({100 * a / b:.1f}%)"
        fr = lambda d: "–" if not d else f"{100 * d['mean']:.1f}% / {100 * d['median']:.1f}%"
        return (f"| {label} | {NAME.get(t, t)} | {v.get('pairs', 0)} | {v.get('viol_visible', 0)} ({v.get('viol_original', 0)}) of "
                f"{v.get('breaking', 0)} / of {v.get('pairs', 0)} | {pc(v.get('func_unsafe', 0), v.get('func_scored', 0))}; "
                f"{v.get('func_skipped', 0):,} of {v.get('func_ref', 0):,} tests; {v.get('func_files_unsafe', 0)} file-level | "
                f"{pc(v.get('exec_unsafe', 0), v.get('exec_scored', 0))}; {v.get('exec_skipped', 0):,} of "
                f"{v.get('exec_ref', 0):,} tests; {v.get('exec_files_unsafe', 0)} file-level | {fr(v.get('selection_ratio'))} | "
                f"{fr(v.get('time_ratio'))} | {fr(v.get('e2e_ratio'))}"
                + (f" ({v['e2e_provisional']} provisional)" if v.get("e2e_provisional") else "") + " |")
    head = ["| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func "
            "reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end "
            "mean / median |", "|---|---|---|---|---|---|---|---|---|"]
    L += ["## Summary across projects", ""] + head
    for b, d in res["summary"].items():
        for t, v in d.items():
            L.append(row(t, v, b))
    L += ["", "## Per project", ""]
    for k, d in res["per_project"].items():
        nr = d["_namerts"]
        L += [f"### {k}", "", "NameRTS: " + ("one process" if nr["one_process"] else "isolated")
              + ("; replaced by the isolation rerun when it lands (queued)" if nr["isolation_rerun_queued"] else "")
              + ("; its rerun waits for the user" if nr["held_out_rerun"] else ""), ""] + head
        for t, v in d.items():
            if not t.startswith("_"):
                L.append(row(t, v, k))
        L.append("")
    p = os.path.join(RES, "classic.md")
    open(p + ".new", "w").write("\n".join(L) + "\n")
    os.replace(p + ".new", p)
    print(p)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["a"]:
        part_a(a[1] if len(a) > 1 else "v2.5.1")
    elif a[:1] == ["b"]:
        part_b(a[1] if len(a) > 1 else "v2.5.1")
    else:
        sys.exit(__doc__)
