"""(user, 2026-12-19, urgent) NameRTS isolated against its stored one-process rows, per B1 project, and the B1 pooled
NameRTS figures with the isolated rows substituted. Stored rows only (results/namerts_isolation_full.json, the v2.5.1
rows and side files, Track E's v2.6.0 rows); nothing is run.

  python nriso_quick.py project PROJECT  -> results/stats/NRISO_<PROJECT>.md, results/stats/nriso_<project>.json
  python nriso_quick.py pooled P1 P2 ... -> results/stats/NRISO_POOLED.md, results/stats/nriso_pooled.json
"""
from __future__ import annotations

import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stats_ab as SA  # noqa: E402
import stats_nrpub as NP  # noqa: E402
import stats_causes as SC  # noqa: E402

OUT = SA.OUT
ISO = os.path.join(SA.RES, "namerts_isolation_full.json")
POOL_MARK = "partly isolated; seaborn and pygments pending; sympy, dask, xarray, sqlalchemy in one process"


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def b1_cases():
    return [c for c in SA.load()[0] if c["bench"] == "B1"]


def iso_of(project):
    d = json.load(open(ISO))["pairs"]
    return {v["id"]: v for v in d.values() if v.get("bench") == "B1" and v["project"] == project}


def _iso_entry(v, sc):
    i = v.get("isolated") or {}
    if not i or i.get("did_not_run"):
        return None
    return i.get(sc)


def project(p):
    cases = {c["id"]: c for c in b1_cases() if c["project"] == p}
    iso = iso_of(p)
    rows, changed_sel, verdict = [], [], []
    for i, c in sorted(cases.items(), key=lambda kv: kv[1]["row"].get("rank") or 0):
        for sc in ("S", "F"):
            e = SA._entry(c, sc, "namerts")
            x = _iso_entry(iso[i], sc) if i in iso else None
            if e is None or x is None:
                rows.append({"pair": i[:12], "sc": sc, "status": "no one-process entry" if e is None else "no isolated entry"})
                continue
            side = NP._side(c["row"], sc)
            f1 = None if side in ("missing", None) else set(NP._files(side))
            f2 = set(x.get("selected_files") or [])
            brk = bool((c["row"].get(sc) or {}).get("failing"))
            r = {"pair": i[:12], "sc": sc, "breaking": brk,
                 "sel_before": e.get("selected"), "sel_after": x.get("selected"),
                 "files_before": e.get("files"), "files_after": x.get("files"),
                 "share_before": e.get("time_share"), "share_after": x.get("time_share"),
                 "mv_before": sorted(e.get("missed_visible") or []), "mv_after": sorted(x.get("missed_visible") or []),
                 "mo_before": sorted(e.get("missed") or []), "mo_after": sorted(x.get("missed") or []),
                 "only_one_process": sorted(f1 - f2) if f1 is not None else None,
                 "only_isolated": sorted(f2 - f1) if f1 is not None else None}
            r["changed_selection"] = (f1 != f2) if f1 is not None else (r["sel_before"] != r["sel_after"])
            rows.append(r)
            if r["changed_selection"]:
                changed_sel.append(r)
            for rule, a, b in (("visible", "mv_before", "mv_after"), ("original", "mo_before", "mo_after")):
                if bool(r[a]) != bool(r[b]):
                    verdict.append({**{k: r[k] for k in ("pair", "sc")}, "rule": rule,
                                    "before": "miss" if r[a] else "complete", "after": "miss" if r[b] else "complete",
                                    "tests_before": r[a], "tests_after": r[b]})
    ok = [r for r in rows if "status" not in r]
    inc_b = [r for r in ok if r["breaking"] and r["mv_before"]]
    inc_a = [r for r in ok if r["breaking"] and r["mv_after"]]
    sh = lambda k: [r[k] for r in ok if r[k] is not None]
    res = {"written": now(), "project": p, "pairs": len(cases), "isolated_pairs": len(iso),
           "pool": (next(iter(iso.values()), {}).get("setting") or {}).get("NAMERTS_WORKERS"),
           "scenario_rows": len(ok), "not_compared": [r for r in rows if "status" in r],
           "changed_selection": changed_sel, "changed_verdict": verdict,
           "incomplete_breaking_before": [(r["pair"], r["sc"], len(r["mv_before"])) for r in inc_b],
           "incomplete_breaking_after": [(r["pair"], r["sc"], len(r["mv_after"])) for r in inc_a],
           "breaking_rows": sum(r["breaking"] for r in ok),
           "share": {k: {"mean": round(statistics.mean(sh(f"share_{k}")), 4), "median": round(statistics.median(sh(f"share_{k}")), 4),
                         "n": len(sh(f"share_{k}"))} for k in ("before", "after") if sh(f"share_{k}")},
           "r1": r1(p, cases, iso)}
    json.dump(res, open(os.path.join(OUT, f"nriso_{p}.json"), "w"), indent=1, default=str)
    write_project(res)
    print(json.dumps({k: res[k] for k in ("project", "scenario_rows", "share", "r1")}, default=str))


def r1(p, cases, iso):
    import namerts_verify as NV
    if p not in NV.PROJ:
        return {"note": f"{p} is not in NameRTS's published dataset: no ground truth"}
    code, gtname = NV.PROJ[p]
    gt = {x["current"]: x for x in json.load(open(os.path.join(NV.NR, "ground truth", f"gt_{gtname}.json")))}
    out = {"commits": 0, "one_process": [0, 0], "isolated": [0, 0], "unsafe_one_process": [], "unsafe_isolated": []}
    for i, c in cases.items():
        if i not in gt:
            continue
        g = set(gt[i]["tests_to_run"])
        out["commits"] += 1
        s = NP._side(c["row"], "F")
        if s != "missing":
            ok = s is None or g <= set(NP._files(s))
            out["one_process"][0] += ok
            out["one_process"][1] += 1
            if not ok:
                out["unsafe_one_process"].append(i[:12])
        x = _iso_entry(iso[i], "F") if i in iso else None
        if x is not None and x.get("selected_files") is not None:
            ok = g <= set(x["selected_files"])
            out["isolated"][0] += ok
            out["isolated"][1] += 1
            if not ok:
                out["unsafe_isolated"].append(i[:12])
    return out


def _pct(k, n):
    return "—" if not n else f"{k}/{n} ({100 * k / n:.1f}%)"


def write_project(r):
    p = r["project"]
    L = [f"# NameRTS on B1 {p}: isolated against its stored one-process rows", "",
         f"Written {r['written']} by `research/v2/nriso_quick.py project {p}` from results/namerts_isolation_full.json "
         f"(isolated, pool {r['pool']}) and the stored v2.5.1 rows (one process). Stored rows only. Visible rule; original "
         "rule beside.", "",
         f"- Pairs {r['pairs']}, isolated {r['isolated_pairs']}; scenario rows compared {r['scenario_rows']} "
         f"(breaking {r['breaking_rows']}); not compared {len(r['not_compared'])}.",
         f"- Changed selection (file set, one process -> isolated): {len(r['changed_selection'])} scenario rows.",
         f"- Changed miss verdict: visible {sum(v['rule'] == 'visible' for v in r['changed_verdict'])}, original "
         f"{sum(v['rule'] == 'original' for v in r['changed_verdict'])}.",
         f"- Incomplete breaking rows (visible): {len(r['incomplete_breaking_before'])} one process -> "
         f"{len(r['incomplete_breaking_after'])} isolated.",
         "- Share of test time, mean / median: " + "; ".join(
             f"{k} {100 * v['mean']:.1f}% / {100 * v['median']:.1f}%" for k, v in r["share"].items()) + ".", ""]
    R = r["r1"]
    if "note" in R:
        L += [f"- r1: {R['note']}.", ""]
    else:
        L += [f"- r1 (NameRTS's own ground truth, scenario F, {R['commits']} shared commits): one process "
              f"{_pct(*R['one_process'])}, isolated {_pct(*R['isolated'])}. Unsafe one process: "
              f"{', '.join(R['unsafe_one_process']) or 'none'}; isolated: {', '.join(R['unsafe_isolated']) or 'none'}.", ""]
    L += ["## Changed miss verdicts", "", "| Pair | Scenario | Rule | One process | Isolated | Missed tests (one process -> isolated) |",
          "|---|---|---|---|---|---|"]
    for v in r["changed_verdict"]:
        L.append(f"| {v['pair']} | {v['sc']} | {v['rule']} | {v['before']} | {v['after']} | "
                 f"{len(v['tests_before'])} -> {len(v['tests_after'])}: "
                 + ", ".join(f"`{t}`" for t in (v["tests_before"] or v["tests_after"])[:4]) + " |")
    L += ["", "## Incomplete breaking rows (visible)", "",
          "One process: " + (", ".join(f"{a} {s} ({n})" for a, s, n in r["incomplete_breaking_before"]) or "none"),
          "", "Isolated: " + (", ".join(f"{a} {s} ({n})" for a, s, n in r["incomplete_breaking_after"]) or "none"), "",
          "## Changed selections (file level)", "", "| Pair | Scenario | Tests one process -> isolated | Files | Only one process | Only isolated |",
          "|---|---|---|---|---|---|"]
    for c in r["changed_selection"]:
        L.append(f"| {c['pair']} | {c['sc']} | {c['sel_before']} -> {c['sel_after']} | {c['files_before']} -> {c['files_after']} | "
                 f"{len(c['only_one_process'] or [])} | {len(c['only_isolated'] or [])} |")
    open(os.path.join(OUT, f"NRISO_{p.upper()}.md"), "w").write("\n".join(L) + "\n")


def pooled(projects):
    iso = {p: iso_of(p) for p in projects}
    cases = b1_cases()
    rows = []
    for c in cases:
        r6 = SC.rerun_row(c, "rerun-v2.6.0")
        for sc in ("S", "F"):
            e = SA._entry(c, sc, "namerts")
            src = "one process"
            if c["project"] in iso:
                v = iso[c["project"]].get(c["id"])
                x = _iso_entry(v, sc) if v else None
                if x is not None:
                    e, src = x, "isolated"
            vr = SA._entry({"row": r6}, sc, "proviso") if r6 else None
            v5 = SA._entry(c, sc, "proviso")
            brk = bool((c["row"].get(sc) or {}).get("failing"))
            rows.append({"project": c["project"], "id": c["id"], "sc": sc, "breaking": brk, "src": src,
                         "nr": None if e is None or "missed_visible" not in e else not e["missed_visible"],
                         "nr_o": None if e is None or "missed" not in e else not e["missed"],
                         "vr": None if vr is None else not vr.get("missed_visible"),
                         "v5": None if v5 is None else not v5.get("missed_visible")})
    res = {"written": now(), "mark": POOL_MARK, "isolated_projects": projects,
           "isolated_rows": sum(r["src"] == "isolated" for r in rows)}
    for label, sel in (("scenario S (breaking pairs, as the main A1)", lambda r: r["sc"] == "S"),
                       ("scenarios S and F (breaking scenario rows)", lambda r: True)):
        xs = [r for r in rows if r["breaking"] and sel(r) and r["nr"] is not None]
        res[label] = {"breaking": len(xs), "namerts_complete": sum(r["nr"] for r in xs),
                      "namerts_complete_original": sum(bool(r["nr_o"]) for r in xs),
                      "namerts_rows_with_miss": sum(not r["nr"] for r in xs)}
        for vk, vl in (("vr", "ValueRTS v2.6.0"), ("v5", "ValueRTS v2.5.1")):
            ys = [r for r in xs if r[vk] is not None]
            b = sum(1 for r in ys if r[vk] and not r["nr"])
            cc = sum(1 for r in ys if r["nr"] and not r[vk])
            res[label][vl] = {"n": len(ys), "valuerts_complete": sum(r[vk] for r in ys), "valuerts_only": b,
                              "namerts_only": cc, "mcnemar_p": SA.mcnemar(b, cc)}
    # one-process figures beside, for the same rows
    one = [r for r in rows if r["breaking"]]
    res["rows_with_miss_all_scenarios"] = sum(1 for r in rows if r["nr"] is False)
    json.dump(res, open(os.path.join(OUT, "nriso_pooled.json"), "w"), indent=1, default=str)
    L = [f"# B1 pooled NameRTS figures with isolated rows substituted ({POOL_MARK})", "",
         f"Written {res['written']} by `research/v2/nriso_quick.py pooled` from stored rows only. Isolated rows "
         f"substituted for: {', '.join(projects)} ({res['isolated_rows']} scenario rows); every other B1 project's "
         "NameRTS rows are the stored one-process rows. Visible rule; original beside. McNemar: exact binomial on the "
         "discordant pairs (stats_ab.mcnemar).", ""]
    for label in ("scenario S (breaking pairs, as the main A1)", "scenarios S and F (breaking scenario rows)"):
        x = res[label]
        L += [f"## {label}", "",
              f"- Breaking: {x['breaking']}; NameRTS complete {x['namerts_complete']} (original rule {x['namerts_complete_original']}); "
              f"with a miss {x['namerts_rows_with_miss']}.", ""]
        for vl in ("ValueRTS v2.6.0", "ValueRTS v2.5.1"):
            m = x[vl]
            pv = "—" if m["mcnemar_p"] is None else f"{m['mcnemar_p']:.3g}"
            L.append(f"- {vl} against NameRTS: n {m['n']}, ValueRTS complete {m['valuerts_complete']}; ValueRTS only "
                     f"{m['valuerts_only']}, NameRTS only {m['namerts_only']}; McNemar p = {pv}.")
        L.append("")
    L += [f"Scenario rows (S and F, all) where NameRTS has a miss: {res['rows_with_miss_all_scenarios']}.", ""]
    open(os.path.join(OUT, "NRISO_POOLED.md"), "w").write("\n".join(L) + "\n")
    print(json.dumps(res, default=str)[:1500])


if __name__ == "__main__":
    if sys.argv[1] == "project":
        project(sys.argv[2])
    else:
        pooled(sys.argv[2:])
