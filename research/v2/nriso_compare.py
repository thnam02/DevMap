"""NameRTS isolated against single-process, where both ran (user, 2026-12-21 ~05:55Z: "report on the projects where both
modes ran how the isolated and single-process results differ (complete cases, cases with no failing test selected,
test-time share), so the use of single-process rows on B1 sympy is supported by data").

Reads results/namerts_isolation_full.json (PC) and the cloud's merged per-project files results/cloud/nriso/<b>-<p>.json
(chunk files, error and earlier-run copies skipped). A pair counts for a scenario when both its stored single-process
entry (`before`) and its isolated entry have a result and the pair has no error. Failing tests: the stored rows
(stats_ab.load, rowset v2.6.0). Scores are the isolation JSON's own (stored outcomes, universe and plain-run times;
`missed_visible` the main rule, `missed` the original, beside).

Measures per bench and project: breaking scenarios; complete (no failing test missed); no failing test selected (every
failing test missed); test-time share (mean, median; paired difference isolated minus single-process).
B1 sympy: did not run in isolation (memory); its NameRTS result is the stored single-process rows, labelled so.
Output: results/stats/NAMERTS_ISOLATED_VS_ONEPROCESS.md and .json.
"""
import glob
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
OUT = os.path.join(RES, "stats")
SYMPY = ("B1 sympy: **did not run in isolation (memory)**. NameRTS's isolation keeps one live process per test file; "
         "measured 610 test files x ~320 MB = ~195 GB per pair, on a machine with 125 GiB. NameRTS's B1 sympy result in "
         "every table is the stored single-process rows, labelled as such.")


def sources():
    fs = [os.path.join(RES, "namerts_isolation_full.json")]
    for f in sorted(glob.glob(os.path.join(RES, "cloud", "nriso", "*.json"))):
        b = os.path.basename(f)
        if re.search(r"-c\d+\.|\.home-link|\.run\d|base_trees", b):
            continue
        fs.append(f)
    return fs


def pairs():
    out, src = {}, {}
    for f in sources():
        for k, r in (json.load(open(f)).get("pairs") or {}).items():
            has = bool((r.get("isolated") or {})) and not r.get("error")
            if k not in out or (has and not (bool(out[k].get("isolated")) and not out[k].get("error"))):
                out[k], src[k] = r, os.path.relpath(f, HERE)
    return out, src


COUNTED: set = set()


def failing_map():
    import paper_checks as PC
    import stats_ab as SA
    PC.with_rowset("v2.6.0")
    cs = SA.load()
    cs = cs[0] if isinstance(cs, tuple) else cs
    m = {}
    COUNTED.update((c["bench"], c["project"]) for c in cs if c["bench"] in ("B1", "B1b", "B3"))
    for c in cs:
        r = c["row"]
        for sc in ("S", "F", "R", "A"):   # the loader gives B1 as S cases; F's failing tests are on the same row
            x = r.get(sc)
            if isinstance(x, dict) and "failing" in x:
                m[(c["bench"], c["project"], str(c["id"]), sc)] = list(x.get("failing") or [])
    return m


def find_failing(fm, bench, proj, rid, sc):
    v = fm.get((bench, proj, rid, sc))
    if v is not None:
        return v
    for (b, p, i, s), f in fm.items():
        if b == bench and s == sc and (p == proj or proj in p or p in proj) and (i.startswith(rid) or rid.startswith(i)):
            return f
    return None


def main():
    ps, src = pairs()
    fm = failing_map()
    acc, rows = {}, []
    for k, r in ps.items():
        bench, proj = r.get("bench"), r.get("project")
        a = acc.setdefault((bench, proj), {"pairs": 0, "both": 0, "errors": 0, "no_failing_data": 0, "scen": 0,
                                           "breaking": 0, "complete_1p": 0, "complete_iso": 0, "complete_1p_o": 0,
                                           "complete_iso_o": 0, "none_1p": 0, "none_iso": 0, "none_1p_o": 0,
                                           "none_iso_o": 0, "differ": 0, "ts_1p": [], "ts_iso": []})
        a["pairs"] += 1
        if r.get("error"):
            a["errors"] += 1
            continue
        bef, iso = r.get("before") or {}, r.get("isolated") or {}
        any_both = False
        for sc in ("S", "F", "R", "A"):
            b, n = bef.get(sc), iso.get(sc)
            if not b or not n or b.get("did_not_run") or n.get("did_not_run"):
                continue
            any_both = True
            a["scen"] += 1
            if b.get("time_share") is not None and n.get("time_share") is not None:
                a["ts_1p"].append(b["time_share"])
                a["ts_iso"].append(n["time_share"])
            if sorted(b.get("missed_visible") or []) != sorted(n.get("missed_visible") or []):
                a["differ"] += 1
            fail = find_failing(fm, bench, proj, str(r.get("id")), sc)
            if fail is None:
                a["no_failing_data"] += 1
                continue
            if not fail:
                continue
            a["breaking"] += 1
            F = set(fail)
            for tag, e in (("1p", b), ("iso", n)):
                mv, mo = set(e.get("missed_visible") or []), set(e.get("missed") or [])
                a[f"complete_{tag}"] += not mv
                a[f"complete_{tag}_o"] += not mo
                a[f"none_{tag}"] += bool(F) and F <= mv
                a[f"none_{tag}_o"] += bool(F) and F <= mo
            rows.append({"bench": bench, "project": proj, "id": r.get("id"), "sc": sc, "failing": len(F),
                         "missed_visible_1p": len(b.get("missed_visible") or []),
                         "missed_visible_iso": len(n.get("missed_visible") or []),
                         "time_share_1p": b.get("time_share"), "time_share_iso": n.get("time_share"), "source": src[k]})
        a["both"] += any_both

    def pct(x):
        return "—" if x is None else f"{100 * x:.1f}"

    def mean(v):
        return statistics.mean(v) if v else None

    def med(v):
        return statistics.median(v) if v else None
    L = ["# NameRTS isolated against single-process, where both ran", "",
         "Generated by `research/v2/nriso_compare.py` from `results/namerts_isolation_full.json` and the cloud's merged "
         "per-project files in `results/cloud/nriso/` (user, 2026-12-21). Single-process = NameRTS's stored rows "
         "(`xargs -a tests_to_run.txt pytest`); isolated = NameRTS's own mode (`pytest -n <n> --dist=isolation`). Scores "
         "use the stored outcomes. **missed_visible is the main rule**; the original rule is in brackets.", "",
         SYMPY, "",
         "Definitions, per pair-scenario with a result in both modes: *breaking* = the stored run has a failing test; "
         "*complete* = no failing test missed; *no failing test selected* = every failing test missed; test-time share = "
         "the selected tests' share of the plain-run test time.", "",
         "Partial: projects whose isolation runs are still in progress count only through the pairs already in the files "
         "read; the table shows how many pairs have both modes, and the list after it names the counted projects with no "
         "isolated result yet.", "",
         "| Bench | Project | Pairs | Both modes | Errors | Scenarios | Breaking | Complete 1-proc → iso | No failing selected "
         "1-proc → iso | Visible misses differ | Mean share % 1-proc → iso | Median share % 1-proc → iso | Mean diff pts |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    tot = {}
    for (bench, proj), a in sorted(acc.items()):
        d = [y - x for x, y in zip(a["ts_1p"], a["ts_iso"])]
        L.append(f"| {bench} | {proj} | {a['pairs']} | {a['both']} | {a['errors']} | {a['scen']} | {a['breaking']} | "
                 f"{a['complete_1p']} ({a['complete_1p_o']}) → {a['complete_iso']} ({a['complete_iso_o']}) | "
                 f"{a['none_1p']} ({a['none_1p_o']}) → {a['none_iso']} ({a['none_iso_o']}) | {a['differ']} | "
                 f"{pct(mean(a['ts_1p']))} → {pct(mean(a['ts_iso']))} | {pct(med(a['ts_1p']))} → {pct(med(a['ts_iso']))} | "
                 f"{'—' if not d else f'{100 * mean(d):+.2f}'} |")
        t = tot.setdefault(bench, {k: (0 if not isinstance(v, list) else []) for k, v in a.items()})
        for k, v in a.items():
            t[k] = t[k] + v
    L += ["", "Pooled per benchmark:", "",
          "| Bench | Scenarios | Breaking | Complete 1-proc → iso | No failing selected 1-proc → iso | Visible misses differ | "
          "Mean share % 1-proc → iso | Mean diff pts (min, max) |", "|---|---|---|---|---|---|---|---|"]
    for bench, a in sorted(tot.items()):
        d = [y - x for x, y in zip(a["ts_1p"], a["ts_iso"])]
        L.append(f"| {bench} | {a['scen']} | {a['breaking']} | {a['complete_1p']} ({a['complete_1p_o']}) → "
                 f"{a['complete_iso']} ({a['complete_iso_o']}) | {a['none_1p']} ({a['none_1p_o']}) → {a['none_iso']} "
                 f"({a['none_iso_o']}) | {a['differ']} | {pct(mean(a['ts_1p']))} → {pct(mean(a['ts_iso']))} | "
                 + ("—" if not d else f"{100 * mean(d):+.2f} ({100 * min(d):+.1f}, {100 * max(d):+.1f})") + " |")
    nf = {f"{b} {p}": a["no_failing_data"] for (b, p), a in sorted(acc.items()) if a["no_failing_data"]}
    if nf:
        L += ["", "Scenarios with no counted case (no stored failing-test list; time share only, left out of breaking, "
              "complete and none-selected): " + "; ".join(f"{k} {v}" + (" (not a counted B3 project)"
              if k.split()[0] == "B3" and (k.split()[0], k.split()[1]) not in COUNTED else "") for k, v in nf.items()) + "."]
    have = {bp for bp, a in acc.items() if a["both"]}
    miss = sorted(bp for bp in COUNTED if bp not in have)
    L += ["", "Counted projects with no isolated result in the files read: " + "; ".join(
        f"{b} {p}" + (" (did not run: memory)" if (b, p) == ("B1", "sympy") else " (not yet)") for b, p in miss) + "."]
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "NAMERTS_ISOLATED_VS_ONEPROCESS.md"), "w").write("\n".join(L) + "\n")
    json.dump({"sources": sources(), "b1_sympy": SYMPY, "per_project": {f"{b} {p}": {k: v for k, v in a.items()}
                                                                         for (b, p), a in acc.items()},
               "breaking_rows": rows}, open(os.path.join(OUT, "namerts_isolated_vs_oneprocess.json"), "w"), indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
