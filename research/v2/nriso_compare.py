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
B1 dask chunk 3 (12 of 50 pairs): the same, after two oom-kills (results/cloud/nriso_memory/b1-dask-c3.json; user
2026-12-21 ~07:55Z). (user, 2026-12-22) a job the memory guard stopped three times (B1b sympy, 4 stops) is left out:
"isolation not run (cost)", a record with "pair_ids": "all" in results/cloud/nriso_memory/ (written by
cloud/memguard.sh); its pairs without an isolated result take the stored single-process rows, labelled so. Every table
shows per project how many pairs are isolated and how many single-process.
(user, 2026-12-23) Held-out: its isolation (cloud/nriso_cloud.sh heldout; results/cloud/nriso/heldout-PROJECT.json,
records keyed HO/PROJECT/ID12, bench "held-out", full commit id) is read as B1's, failing tests from the held-out rows;
a held-out project enters the per-project pairs table once a file read holds a record of it.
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
MEMDIR = os.path.join(RES, "cloud", "nriso_memory")


def memory_skipped():
    """{(bench, project): record} for pairs that did not run in isolation (memory), besides B1 sympy (all pairs)."""
    out = {}
    for f in sorted(glob.glob(os.path.join(MEMDIR, "*.json"))):
        d = json.load(open(f))
        d["file"] = os.path.relpath(f, HERE)
        out.setdefault((d["bench"], d["project"]), []).append(d)
    return out


def same_project(p, q):
    return p == q or p in q or q in p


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
CASES: dict = {}
HO_CASES: dict = {}   # (user, 2026-12-23) held-out projects' cases (bench "held-out", full commit ids)


def failing_map():
    import paper_checks as PC
    import stats_ab as SA
    PC.with_rowset("v2.6.0")
    cs = SA.load()
    cs = cs[0] if isinstance(cs, tuple) else cs
    m = {}
    for c in cs:
        if c["bench"] in ("B1", "B1b", "B3"):
            CASES.setdefault((c["bench"], c["project"]), set()).add(str(c["id"]))
        elif c["bench"] == "held-out":   # (user, 2026-12-23) counted once its isolation has records (main)
            HO_CASES.setdefault((c["bench"], c["project"]), set()).add(str(c["id"]))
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
    # (user, 2026-12-23) held-out isolation (cloud/nriso_cloud.sh heldout: records keyed HO/..., bench "held-out") is read
    # as B1's; a held-out project is counted (pairs table, the list of projects with no isolated result) once a file read
    # holds a record of it, so the tables are unchanged until then
    ho = {(r.get("bench"), r.get("project")) for r in ps.values() if r.get("bench") == "held-out"}
    for bp, ids in HO_CASES.items():
        if any(same_project(p, bp[1]) for b, p in ho):
            CASES[bp] = ids
            COUNTED.add(bp)
    mem = memory_skipped()
    skip_ids = {(b, p): {i for d in v for i in d["pair_ids"]} for (b, p), v in mem.items()}
    acc, rows = {}, []
    for k, r in ps.items():
        bench, proj = r.get("bench"), r.get("project")
        if str(r.get("id"))[:12] in skip_ids.get((bench, proj), ()):
            continue   # did not run in isolation (memory): any record here is a copy of the PC's file, not an isolated run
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
    # per counted project: pairs isolated (both modes, no error) and single-process (memory / not yet run / error)
    iso_ids, err_ids, iso_only = {}, {}, {}
    for k, r in ps.items():
        rb, rp, rid = r.get("bench"), r.get("project"), str(r.get("id"))
        if rid[:12] in skip_ids.get((rb, rp), ()):
            continue
        if r.get("error"):
            err_ids.setdefault((rb, rp), set()).add(rid)
            continue
        bef, iso = r.get("before") or {}, r.get("isolated") or {}
        if any(iso.get(sc) and not iso[sc].get("did_not_run") for sc in ("S", "F", "R", "A")):
            iso_ids.setdefault((rb, rp), set()).add(rid)
            if not any(bef.get(sc) and iso.get(sc) and not bef[sc].get("did_not_run") and not iso[sc].get("did_not_run")
                       for sc in ("S", "F", "R", "A")):
                iso_only.setdefault((rb, rp), set()).add(rid)
    cov = {}
    L += ["", "Pairs per counted project: isolated, or NameRTS's stored single-process rows (labelled by why). Every "
          "table that uses NameRTS's result takes the isolated row where there is one and the single-process row "
          "otherwise.", "",
          "Isolated counts every pair with an isolated result; in brackets, those whose stored single-process run did not "
          "run (so they are not in the comparison above).", "",
          "| Bench | Project | Counted pairs | Isolated | Single-process: not run in isolation (memory, cost) | "
          "Single-process: isolated run failed | "
          "Single-process: no isolation run (why: note) | Note |",
          "|---|---|---|---|---|---|---|---|"]
    for (b, p), ids in sorted(CASES.items()):
        def pick(rids):   # isolation files key B1 pairs by the first 12 characters of the commit id
            return {i for i in ids if any(i.startswith(x) or x.startswith(i) for x in rids)}
        got = pick(set().union(*[v for (rb, rp), v in iso_ids.items() if rb == b and same_project(rp, p)] or [set()]))
        if (b, p) == ("B1", "sympy"):
            m_ids, note = set(ids), "did not run in isolation (memory): ~195 GB per pair needed, 125 GiB machine"
        else:
            recs = [d for (rb, rp), v in mem.items() if rb == b and same_project(rp, p) for d in v]
            # (2026-12-23) a job left out whole supersedes the chunk records written before it (B1 dask chunk 3)
            if any(d["pair_ids"] == "all" for d in recs):
                recs = [d for d in recs if d["pair_ids"] == "all"]
            # a job left out whole ("pair_ids": "all"): its pairs with no isolated result; others by their ids
            # (user, 2026-12-22) a pair with an isolated result is isolated, whatever a record says: the label comes off
            m_ids = ((set(ids) if any(d["pair_ids"] == "all" for d in recs) else set()) |
                     pick({i for d in recs if d["pair_ids"] != "all" for i in d["pair_ids"]})) - got
            note = "; ".join(f"{d['status']}: {d['why']}" if d["pair_ids"] == "all" else
                             f"chunk {d['chunk']}: {d['status']}" + (f" ({d['cause_corrected']})" if d.get("cause_corrected") else
                             f", peak {d['peak_gib_seen']} GiB in {len(d['runs'])} runs") for d in recs)
        got -= m_ids
        e_ids = pick(set().union(*[v for (rb, rp), v in err_ids.items() if rb == b and same_project(rp, p)] or [set()]))
        e_ids -= got | m_ids
        o_ids = got & pick(set().union(*[v for (rb, rp), v in iso_only.items() if rb == b and same_project(rp, p)]
                                       or [set()]))
        cov[f"{b} {p}"] = {"counted": len(ids), "isolated": len(got), "single_memory": len(m_ids),
                           "isolated_single_did_not_run": len(o_ids), "single_failed": len(e_ids), "single_pending": len(ids) - len(got) - len(m_ids) - len(e_ids),
                           "note": note}
        c = cov[f"{b} {p}"]
        if not note and c["single_pending"]:   # (2026-12-23) why no isolation run: namerts_final.WHY
            import namerts_final as NF
            note = NF.WHY.get((b, p)) or (NF.WHY[("held-out", "*")] if b == "held-out" else "")
            c["note"] = note
        L.append(f"| {b} | {p} | {c['counted']} | {c['isolated']}" + (f" ({len(o_ids)})" if o_ids else "")
                 + f" | {c['single_memory']} | {c['single_failed']} | "
                 f"{c['single_pending']} | "
                 f"{note or '—'} |")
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
    L += ["", "The final NameRTS tables (isolated where there is one, else single-process, per bench and project, with "
          "held-out): NAMERTS_FINAL.md (namerts_final.py).",
          "", "Counted projects with no isolated result in the files read: " + "; ".join(
        f"{b} {p}" + (" (did not run: memory)" if (b, p) == ("B1", "sympy") else "") for b, p in miss) + "."]
    for (b, p), v in sorted(mem.items()):
        if any(d["pair_ids"] == "all" for d in v):    # (2026-12-23) the left-out record supersedes chunk records
            v = [d for d in v if d["pair_ids"] == "all"]
        for d in v:
            if d["pair_ids"] == "all":
                c = next((x for k, x in cov.items() if k.split()[0] == b and same_project(k.split()[1], p)), {})
                L += ["", f"{b} {p} ({c.get('single_memory', '?')} pairs without an isolated result): **{d['status']}**: "
                      f"{d['why']}" + ("" if "peak" in d["why"] else f"; peak {d['peak_gib_seen']} GiB") +
                      ("" if "stopped by the memory guard" in d["why"] else f", stopped by the memory guard {d['stops']} times")
                      + ". "
                      f"NameRTS's result for these pairs is the stored single-process rows, labelled as such ({d['file']})."]
                continue
            if d.get("cause_corrected"):
                L += ["", f"{b} {p} chunk {d['chunk']} ({len(d['pair_ids'])} pairs): **{d['status']}**: {d['cause_corrected']}. "
                      "Until its pairs have isolated results, NameRTS's result for them is the stored single-process rows, "
                      f"labelled as such ({d['file']})."]
                continue
            L += ["", f"{b} {p} chunk {d['chunk']} ({len(d['pair_ids'])} pairs): **did not run in isolation (memory)**; "
                  f"oom-killed in each of {len(d['runs'])} runs, peak {d['peak_gib_seen']} GiB; NameRTS's result for "
                  f"these pairs is the stored single-process rows, labelled as such ({d['file']})."]
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "NAMERTS_ISOLATED_VS_ONEPROCESS.md"), "w").write("\n".join(L) + "\n")
    json.dump({"sources": sources(), "b1_sympy": SYMPY, "memory_skipped": {f"{b} {p}": v for (b, p), v in mem.items()},
               "pairs_per_project": cov, "per_project": {f"{b} {p}": {k: v for k, v in a.items()}
                                                                         for (b, p), a in acc.items()},
               "breaking_rows": rows}, open(os.path.join(OUT, "namerts_isolated_vs_oneprocess.json"), "w"), indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
