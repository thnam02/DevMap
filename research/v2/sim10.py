"""sim10.py (user, 2026-12-19; PLAN.md 10, 10b, 10c, 10d): the reports of section 10's simulations, from trace10.py's
rows (results/trace10/rows-*.jsonl) and Track E's rows. Exploratory, decided after results were seen. Development
benchmarks only (B1 S and F, B1b R, B3 A); held-out excluded. No run of any kind.

  python sim10.py safety [--partial]   the safety tables of both reports first (PLAN 10c: they go to the user first);
                                       --partial marks them "partial, large projects pending" (10d)
                                       -> results/stats/PRECISE_READERS_SAFETY.md, LINE_LEVEL_SAFETY.md
  python sim10.py report               both full reports -> results/stats/PRECISE_READERS.md, LINE_LEVEL_ESTIMATE.md
                                       (and sim10.json)

Rows: a scenario the trace did not reproduce (its raw selection differs from Track E's, Track E's is missing, the
rebuilt selection differs from the traced one, or the analysis failed) is left out of both and listed (10c point 1).
Scoring: missed_visible is the main rule (complete: no visible miss), the original rule beside it. Counted cases are
stats_ab's (B1 S breaking 116, B1b 175, B3 322); B1 F rows as section 8 counts them (the pair's F scenario).
Costs: A2's test (stats_ab.a2, Wilcoxon, PLAN.md 2 and 4) against testmon, on Track E's rows with ValueRTS's entry
replaced by the variant's.
"""
from __future__ import annotations

import collections
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_checks as PC  # noqa: E402
import stats_ab as SA  # noqa: E402

RES = SA.RES
TR = os.path.join(RES, "trace10")
OUT = os.path.join(RES, "stats")
LABEL = "Exploratory, decided after results were seen (PLAN.md section 10)."
LINE_FIRST = ("This is an estimate that borrows testmon's line data; it is not a ValueRTS result (PLAN.md 10b). "
              + LABEL)
BENCH = {"b1": "B1", "b1b": "B1b", "b3": "B3"}
VARS = ("default", "main", "strict", "line")
CUR = {"var": None}
_VALUE = PC._VALUE


def trace_rows():
    out, bad = {}, []
    for b in ("b1", "b1b", "b3"):
        p = os.path.join(TR, f"rows-{b}.jsonl")
        if not os.path.exists(p):
            continue
        for l in open(p):
            r = json.loads(l)
            k = (BENCH[b], r["id"], r["sc"])
            why = ("analysis error: " + str(r["error"])[:80] if r.get("error") else
                   "Track E selection missing" if r.get("stored_missing") else
                   "raw selection differs from Track E" if r.get("reproduced") is False else
                   "rebuilt selection differs from the traced one" if r.get("recon_equal") is False else None)
            if why:
                bad.append({"bench": BENCH[b], "project": r["project"], "id": r["id"], "sc": r["sc"], "why": why})
                out.pop(k, None)
            else:
                out[k] = r
    return out, bad


def entry(r, var):
    if var == "default":
        return r["default"]
    if var == "line":
        ln = r.get("line") or {}
        return ln["entry"] if ln.get("changed") else r["default"]
    v = (r.get("variants") or {}).get(var)
    return r["default"] if v is None else v["entry"]


def cases_all():
    PC.with_rowset("v2.6.0")
    cs, _ = SA.load("v2.6.0")
    out = []
    for c in cs:
        if c["bench"] == "held-out":
            continue
        out.append(c)
        if c["bench"] == "B1" and isinstance(c["row"].get("F"), dict):
            out.append({**c, "sc": "F", "breaking": bool((c["row"].get("F") or {}).get("failing"))})
    return out


def install(T):
    def value(c, tool, rule="visible", od=False):
        v = _VALUE(c, tool, rule, od)
        if tool != "proviso" or CUR["var"] is None:
            return v
        r = T.get((c["bench"], c["row"]["id"], c["sc"]))
        if r is None:
            return None
        e = entry(r, CUR["var"])
        miss = e.get("missed_visible") if rule == "visible" else e.get("missed")
        return {**(v or {}), "ok": (not miss) if c.get("breaking") else None, "share": e.get("time_share"), "e2e": None}
    SA.value = value


def safety(T, bad, cases, partial):
    groups = collections.defaultdict(list)
    for c in cases:
        if (c["bench"], c["row"]["id"], c["sc"]) in T:
            groups[(c["bench"], c["sc"])].append(c)
    head = [f"_{LABEL}_", ""] + (["**Partial, large projects pending** (the main-slice rows: B1 sympy, sqlalchemy, dask, "
                                  "xarray; B1b and B3 sympy).", ""] if partial else [])
    tab = ["| Bench | Scenario | Breaking cases traced | Complete: v2.6.0 default | main | strict | line-level estimate |"
           " (original rule: default / main / strict / line) |", "|---|---|---|---|---|---|---|---|"]
    for (b, sc), cs in sorted(groups.items()):
        br = [c for c in cs if c.get("breaking")]
        cnt = {}
        for rule in ("visible", "original"):
            for var in VARS:
                k = "missed_visible" if rule == "visible" else "missed"
                cnt[(rule, var)] = sum(1 for c in br if not entry(T[(b, c["row"]["id"], sc)], var).get(k))
        tab.append(f"| {b} | {sc} | {len(br)} | {cnt[('visible', 'default')]} | {cnt[('visible', 'main')]} | "
                   f"{cnt[('visible', 'strict')]} | {cnt[('visible', 'line')]} | " + " / ".join(
                       str(cnt[('original', v)]) for v in VARS) + " |")
    drops = {"main": [], "strict": [], "line": []}
    for k, r in sorted(T.items()):
        fail = set(r.get("failing") or [])
        for var in ("main", "strict"):
            d = set(((r.get("variants") or {}).get(var) or {}).get("dropped_raw") or []) & fail
            for t in sorted(d):
                drops[var].append((k, r["project"], t, "testmon missed it" if t in set(
                    (((r.get("line") or {}).get("testmon_missed_them")) or [])) else ""))
        for t in ((r.get("line") or {}).get("dropped_failing") or []):
            drops["line"].append((k, r["project"], t, "testmon missed it too" if t in set(
                (r.get("line") or {}).get("testmon_missed_them") or []) else "not in testmon's stored missed list"))
    nrep = sum(1 for _ in T) + len(bad)
    return head, tab, drops, nrep


def write_safety(partial):
    T, bad = trace_rows()
    cases = cases_all()
    head, tab, drops, nrep = safety(T, bad, cases, partial)
    rep = [f"Scenarios traced: {nrep}; left out (not reproduced): {len(bad)} ({100 * len(bad) / max(nrep, 1):.2f}%).", ""]
    pr = ["# Precise readers: safety", ""] + head + rep + ["## Complete cases (counted breaking cases)", ""] + tab + [
        "", "## Failing tests the variants drop (selected by v2.6.0 default)", ""]
    for var in ("main", "strict"):
        pr += [f"**{var}**: {len(drops[var])}", ""] + [f"- {k[0]} {p} {k[1][:12]} {k[2]}: `{t}`" for k, p, t, _ in
                                                        drops[var]] + [""]
    ll = [LINE_FIRST, "", "# Line-level estimate: safety", ""] + head + rep + ["## Complete cases", ""] + tab + [
        "", f"## Failing tests the estimate drops: {len(drops['line'])}", ""] + [
        f"- {k[0]} {p} {k[1][:12]} {k[2]}: `{t}` ({w})" for k, p, t, w in drops["line"]] + [""]
    sfx = "_PARTIAL" if partial else ""
    open(os.path.join(OUT, f"PRECISE_READERS_SAFETY{sfx}.md"), "w").write("\n".join(pr) + "\n")
    open(os.path.join(OUT, f"LINE_LEVEL_SAFETY{sfx}.md"), "w").write("\n".join(ll) + "\n")
    print("safety written", nrep, len(bad))


def pct(x):
    return "–" if x is None else f"{100 * x:.1f}%"


def write_report():
    T, bad = trace_rows()
    cases = cases_all()
    install(T)
    head, tab, drops, nrep = safety(T, bad, cases, False)
    cls = {(x["bench"], x["id"]): x["class"]
           for x in json.load(open(os.path.join(RES, "b1", "import_time_split.json")))["changes"]}
    js = {"traced": nrep, "left_out": bad, "cost": {}, "by_kind": {}, "projects": {}}
    groups = collections.defaultdict(list)
    for c in cases:
        if (c["bench"], c["row"]["id"], c["sc"]) in T:
            groups[(c["bench"], c["sc"])].append(c)
    cost = ["| Bench | Scenario | Variant | n | ValueRTS mean / median | testmon mean / median | lower / equal / higher"
            " | p |", "|---|---|---|---|---|---|---|---|"]
    for (b, sc), cs in sorted(groups.items()):
        for var in VARS:
            CUR["var"] = var
            a = SA.a2(cs, "testmon", "share", label=f"{b} {sc} {var}")
            js["cost"][f"{b} {sc} {var}"] = a
            if a.get("n"):
                cost.append(f"| {b} | {sc} | {var} | {a['n']} | {pct(a['valuerts_mean'])} / {pct(a['valuerts_median'])}"
                            f" | {pct(a['other_mean'])} / {pct(a['other_median'])} | {a['lower']} / {a['equal']} / "
                            f"{a['higher']} | {a['p']} |")
    CUR["var"] = None
    kind = ["| Bench | Kind of change | n | default mean / median | main | strict | line-level |", "|---|---|---|---|---|---|---|"]
    for (b, sc), cs in sorted(groups.items()):
        by = collections.defaultdict(list)
        for c in cs:
            by[cls.get((b, c["id"]), "not classified")].append(T[(b, c["row"]["id"], sc)])
        for k, rs in sorted(by.items()):
            cell = []
            for var in VARS:
                xs = [entry(r, var).get("time_share") for r in rs if entry(r, var).get("time_share") is not None]
                cell.append(f"{pct(statistics.mean(xs))} / {pct(statistics.median(xs))}" if xs else "–")
            js["by_kind"][f"{b} {sc} {k}"] = cell
            kind.append(f"| {b} {sc} | {k} | {len(rs)} | " + " | ".join(cell) + " |")
    proj = ["| Bench | Project | n | default median | main median | strict median | line-level median |",
            "|---|---|---|---|---|---|---|"]
    per = collections.defaultdict(list)
    for (b, i, sc), r in T.items():
        per[(b, sc, r["project"])].append(r)
    for (b, sc, p), rs in sorted(per.items()):
        cells = []
        for var in VARS:
            xs = [entry(r, var).get("time_share") for r in rs if entry(r, var).get("time_share") is not None]
            cells.append(pct(statistics.median(xs)) if xs else "–")
        proj.append(f"| {b} {sc} | {p} | {len(rs)} | " + " | ".join(cells) + " |")
    sav = []
    for k, r in T.items():
        d, m = r["default"].get("time_share"), entry(r, "main").get("time_share")
        if r.get("n_keys") and d is not None and m is not None:
            sav.append((d - m, k, r["project"], d, m))
    sav.sort(key=lambda x: -x[0])
    top = [f"- {k[0]} {k[2]} {p} {k[1][:12]}: {pct(d)} -> {pct(m)}" for s, k, p, d, m in sav[:10]]
    none = [f"- {k[0]} {k[2]} {p} {k[1][:12]}: {pct(d)} (no saving)" for s, k, p, d, m in
            sorted((x for x in sav if x[0] == 0), key=lambda x: -x[3])[:10]]
    fb = collections.Counter()
    for r in T.values():
        fb.update(r.get("fallbacks") or {})
    nid = sum(1 for r in T.values() if r.get("n_keys") and r.get("identity") is False)
    pr = ["# Precise readers of a changed import-time value", "", f"_{LABEL}_", "",
          "Main variant: aliases and callers kept, readers recognised by compiled loads; strict: callers dropped "
          "(PLAN.md 10c). The line-level column is section 10b's estimate (borrows testmon's line data).", "",
          "## 1. Safety (first)", ""] + tab + ["", f"Failing tests dropped: main {len(drops['main'])}, strict "
                                                  f"{len(drops['strict'])} (listed in PRECISE_READERS_SAFETY.md).", "",
          "## 2. Test-time share against testmon (A2, PLAN.md 2 and 4)", ""] + cost + [
          "", "## 3. By kind of change", ""] + kind + ["", "## 4. Per project", ""] + proj + [
          "", "## 5. Ten largest savings (main) and ten rows with import-time keys and none", ""] + top + [""] + none + [
          "", f"Fallbacks to v2.6.0's rule, per changed key: {dict(fb)}; rows with keys whose base import failed "
          f"(static bindings only): {nid}.", "", f"Left out (not reproduced): {len(bad)} of {nrep}.", ""] + [
          f"- {x['bench']} {x['project']} {x['id'][:12]} {x['sc']}: {x['why']}" for x in bad] + [""]
    nvalid = collections.Counter(("valid" if (r.get("line") or {}).get("testmon_valid") else
                                  (r.get("line") or {}).get("why") or "no line entry") for r in T.values())
    pairs = collections.defaultdict(lambda: {"tests": 0, "secs": 0.0, "missing": 0})
    for (b, i, sc), r in T.items():
        c = (r.get("line") or {}).get("rerun_cost")
        if c and r.get("changed_functions"):
            p = pairs[(b, i)]
            p["tests"] = max(p["tests"], c["tests"])
            p["secs"] = max(p["secs"], c["secs"])
            p["missing"] = max(p["missing"], c["missing_durations"])
    ll = [LINE_FIRST, "", "# Line-level estimate", "", "## 2. Safety (first)", ""] + tab + [
        "", f"Failing tests the estimate drops: {len(drops['line'])} (listed in LINE_LEVEL_SAFETY.md).", "",
        "## 1. Test-time share before and after", ""] + cost + ["", "By kind of change:", ""] + kind + [
        "", "## 3. Rows where testmon had no valid selection (left unchanged)", "",
        "; ".join(f"{k}: {v}" for k, v in sorted(nvalid.items())), "",
        "## 4. Reruns a real line recording would need", "",
        f"Pairs with an edited function body: {len(pairs)}; tests whose record holds an edited function (per pair, the "
        f"larger of its scenarios): {sum(p['tests'] for p in pairs.values())}; summed base-run test time "
        f"{sum(p['secs'] for p in pairs.values()) / 3600:.2f} h; tests without a stored duration (counted, time "
        f"missing): {sum(p['missing'] for p in pairs.values())}.", ""]
    js["line_testmon"] = dict(nvalid)
    js["rerun_pairs"] = len(pairs)
    open(os.path.join(OUT, "PRECISE_READERS.md"), "w").write("\n".join(pr) + "\n")
    open(os.path.join(OUT, "LINE_LEVEL_ESTIMATE.md"), "w").write("\n".join(ll) + "\n")
    json.dump(js, open(os.path.join(OUT, "sim10.json"), "w"), indent=1, default=str)
    print("reports written")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["safety"]:
        write_safety("--partial" in a)
    elif a[:1] == ["report"]:
        write_report()
    else:
        sys.exit(__doc__)
