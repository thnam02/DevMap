"""papercheck1224_checks.py (user, 2026-12-24, PAPER_CHECKS_1224 items 1b, 4, 6, 7, 8): figures from stored data only;
nothing is run. No B1c row is read.

  1b  import-time group, B1: ValueRTS's and testmon's share of test time (results/b1/import_time_split.json, the
      common set where every tool ran, as IMPORT_TIME_SPLIT.md section 3, and every change of the group), median
      and mean, S and F
  4   datasette, testmon's Track F recordings: results/trackf/recordings.jsonl, the kept pytest output of the 31.2 s
      recording, the plain suite run, and the 20 Dec diagnosis databases (results/trackf/ds_suite_diag, read only)
  6   the 12 B1 projects: are the counted pairs in NameRTS's published lists (NameRTS/dataset/commit_pairs_*.json, its
      published selections results/rq1/namerts/*.json and ground truth), with the same parent?
  7   (a) ValueRTS's mean share on B3 over the 322 counted cases and over the cases where testmon has a share;
      (b) B1 pair-scenarios: rows (S and F) against those with an affected-tests reference (explore_part8_affected);
      (c) NameRTS on B1b with its final rows: breaking cases with a run, and A1's case set (every case both tools ran)
  8   (a) the six B3 testmon reruns (xarray-6744 x4, sphinx-9602, sphinx-10757): applied or not;
      (b) TDAD per benchmark: counted cases with a TDAD result, complete cases, share of test time

  python papercheck1224_checks.py  -> results/papercheck1224/checks.json"""
import collections
import json
import os
import sqlite3
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))


def ms(v):
    v = [x for x in v if x is not None]
    return {"n": len(v), "median": round(st.median(v), 4) if v else None, "mean": round(st.mean(v), 4) if v else None}


def item1b():
    d = json.load(open(os.path.join(RES, "b1", "import_time_split.json")))
    tools = ("proviso", "testmon", "namerts", "ekstap", "traditional", "tdad")
    out = {}
    for sc in ("S", "F"):
        for grp, classes in (("touches import-time code", ("import-time only", "both")),
                             ("does not", ("function body only", "docstring/formatting only", "no package source file"))):
            share = collections.defaultdict(list)
            n = 0
            for c in d["changes"]:
                if c.get("bench") != "B1" or c.get("class") not in classes:
                    continue
                x = (c.get("sc") or {}).get(sc) or {}
                t = x.get("tools") or {}
                if not all((t.get(k) or {}).get("ran") for k in tools):   # the common set: every tool ran
                    continue
                n += 1
                for k in tools:
                    share[k].append((t.get(k) or {}).get("share"))
            out[f"{sc} {grp}"] = {"changes": n, **{k: ms(v) for k, v in share.items()}}
            # every B1 change of the group, each tool where it has a share (not the common set)
            allv = {k: [((c.get("sc") or {}).get(sc) or {}).get("tools", {}).get(k, {}).get("share")
                        for c in d["changes"] if c.get("bench") == "B1" and c.get("class") in classes] for k in tools}
            out[f"{sc} {grp}, every change"] = {k: ms(v) for k, v in allv.items()}
    return out


def item4():
    recs = [json.loads(l) for l in open(os.path.join(RES, "trackf", "recordings.jsonl"))]
    ds = [r for r in recs if r.get("project") == "datasette"]
    out = {"recordings": [{k: r.get(k) for k in ("block", "version", "at", "rc", "process_s")} |
                          {"result": {k: v for k, v in (r.get("result") or {}).items() if k != "longest_files"}}
                          for r in ds]}
    for r in ds:
        po = (r.get("result") or {}).get("pytest_out")
        if po and os.path.exists(po):
            txt = open(po).read()
            last = [l for l in txt.splitlines() if (" passed" in l or " failed" in l) and " in " in l]
            prog = [l for l in txt.splitlines() if l.rstrip().endswith("%]")]
            out.setdefault("pytest_out", {})[r["version"] + " " + r["block"]] = {
                "file": po, "summary": last[-1] if last else None, "last_progress": prog[-1][-8:] if prog else None,
                "internalerror": "INTERNALERROR" in txt,
                "error": next((l for l in txt.splitlines() if l.startswith("INTERNALERROR> FileNotFoundError")), None)}
    diag = os.path.join(W, "datasette", "ds-suite-diag")
    for lab in ("nofile1024", "nofile10240"):
        p = os.path.join(diag, f"{lab}.testmondata")
        if os.path.exists(p):
            c = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
            n, nd = c.execute("select count(*), count(distinct test_name) from test_execution").fetchone()
            nf = c.execute("select count(*) from test_execution where failed").fetchone()[0]
            c.close()
            out.setdefault("diag_testmon_db", {})[lab] = {"test_executions": n, "distinct": nd, "failed": nf}
    sd = os.path.join(RES, "trackf", "ds_suite_diag", "trackf.output.txt")
    if os.path.exists(sd):
        out["diag_plain_suite_summary"] = [l for l in open(sd).read().splitlines() if " passed" in l][-1:]
    return out


def item6():
    import paper_checks as PC
    import stats_ab as SA
    PC.with_rowset("v2.6.0")
    cs = [c for c in SA.load("v2.6.0")[0] if c["bench"] == "B1"]
    by = collections.defaultdict(list)
    for c in cs:
        by[c["project"]].append(c)
    nr = os.path.join(W, "NameRTS")
    import namerts_verify as NV
    out = {}
    for p, xs in sorted(by.items()):
        f = os.path.join(nr, "dataset", f"commit_pairs_{p}.json")
        o = {"pairs": len(xs), "namerts_project": p in NV.PROJ}
        if os.path.exists(f):   # its commit list: every commit named in an entry
            lst = json.load(open(f))
            named = {x for e in lst for x in e if isinstance(x, str)}
            o |= {"dataset_file": os.path.relpath(f, W), "dataset_entries": len(lst),
                  "in_dataset_file": sum(c["id"] in named for c in xs)}
        if p in NV.PROJ:        # its published selections (results/rq1) and ground truth: "current" and true_parent
            code, gtname = NV.PROJ[p]
            pub = {x["current"]: x for x in json.load(open(os.path.join(nr, "results", "rq1", "namerts",
                                                                       f"NameBDP_RTSTest_{code}.json")))}
            gt = {x["current"] for x in json.load(open(os.path.join(nr, "ground truth", f"gt_{gtname}.json")))}
            o |= {"published_file": f"NameRTS/results/rq1/namerts/NameBDP_RTSTest_{code}.json",
                  "in_published": sum(c["id"] in pub for c in xs), "in_ground_truth": sum(c["id"] in gt for c in xs),
                  "parent_equals_true_parent": sum(c["id"] in pub and c["row"].get("parent") == pub[c["id"]].get(
                      "true_parent") for c in xs)}
        out[p] = o
    out["_projects_all_pairs_published"] = sorted(p for p, v in out.items() if not p.startswith("_") and
                                                  v.get("in_published") == v["pairs"] == v.get("parent_equals_true_parent"))
    return out


def item7():
    import paper_checks as PC
    import stats_ab as SA
    PC.with_rowset("v2.6.0")
    cs = SA.load("v2.6.0")[0]
    b3 = [c for c in cs if c["bench"] == "B3"]
    vr = [SA.value(c, "proviso") for c in b3]
    tm = [SA.value(c, "testmon") for c in b3]
    both = [(a, b) for a, b in zip(vr, tm) if a and b and a["share"] is not None and b["share"] is not None]
    a = {"b3_cases": len(b3), "valuerts_all": ms([v["share"] for v in vr if v]),
         "valuerts_where_testmon_has_share": ms([x["share"] for x, _ in both]),
         "testmon_where_both": ms([y["share"] for _, y in both])}
    aff = json.load(open(os.path.join(RES, "stats", "explore_part8_affected.json")))
    T = aff["tables"]["B1|proviso"]["aff/fail_v"]
    b = {"b1_pairs": sum(1 for c in cs if c["bench"] == "B1"), "b1_pair_scenarios_S_F": 2 * sum(1 for c in cs if c["bench"] == "B1"),
         "affected_table_n": T["n"], "not_computable": T["not_computable"],
         "noref_reasons_valuerts": aff["noref"].get("B1|proviso")}
    import namerts_final as NF
    import nriso_compare as NC
    ps, _ = NC.pairs()
    idx = NF.iso_index(ps, NC.memory_skipped())
    C = collections.Counter()
    for c in [c for c in cs if c["bench"] == "B1b"]:
        x = c["row"].get("R") or {}
        stored = (x.get("tools") or {}).get("namerts")
        iso = NF.find_iso(idx, "B1b", c["project"], str(c["id"]))
        ie = (iso or {}).get("R") if iso else None
        e = ie if NF.usable(ie) else stored
        fail = set(x.get("failing") or [])
        ran = NF.usable(e)
        C["cases"] += 1
        C["breaking"] += bool(fail)
        C["ran"] += ran
        if ran:
            mv = set(e.get("missed_visible") or []) & fail
            C["ran_breaking"] += bool(fail)
            C["ran_breaking_complete"] += bool(fail) and not mv
            C["ran_not_breaking"] += not fail
        vv = SA.value(c, "proviso")
        C["valuerts_value"] += vv is not None
    np_ = json.load(open(os.path.join(RES, "stats", "namerts_paired.json")))
    return {"a": a, "b": b, "c": {"namerts_final_b1b": dict(C),
                                  "namerts_paired_b1b_a1_final": np_.get("B1b", {}).get("a1_final")}}


def item8():
    import b3
    rows = b3.rows()
    six = {}
    for i, r in rows.items():
        if any(s in i for s in ("pydata__xarray-6744", "sphinx-doc__sphinx-9602", "sphinx-doc__sphinx-10757")):
            t = ((r.get("A") or {}).get("tools") or {}).get("testmon") or {}
            six[i] = {"testmon_rescored": r.get("testmon_rescored"), "selected": t.get("selected"),
                      "universe": r.get("universe"), "error": (t.get("error") or "")[:120] or None}
    sup = os.path.join(RES, "b3", "superseded.jsonl")
    n_sup = sum(1 for l in open(sup) if "testmon_rescored" in l) if os.path.exists(sup) else None
    a = {"rerun_output": os.path.exists(os.path.join(RES, "b3", "testmon_rerun.jsonl")),
         "rows_with_testmon_rescored": sum(1 for r in rows.values() if r.get("testmon_rescored")),
         "superseded_lines_with_testmon_rescored": n_sup, "rows": six}
    lg = os.path.expanduser("~/proviso-logs/b3tm.log")
    if os.path.exists(lg):
        a["b3tm_log_tail"] = open(lg).read().splitlines()[-3:]
    import paper_checks as PC
    import stats_ab as SA
    cs = PC._LOAD("v2.5.1")[0]   # the v2.5.1 rows: TDAD ran in them
    out = {}
    for c in cs:
        scs = {"B1": ("S", "F"), "held-out": ("S", "F"), "B1b": ("R",), "B3": ("A",)}[c["bench"]]
        for sc in scs:
            x = c["row"].get(sc)
            if not isinstance(x, dict):
                continue
            k = f"{c['bench']} {sc}"
            o = out.setdefault(k, collections.Counter())
            o["cases"] += 1
            e = (x.get("tools") or {}).get("tdad")
            fail = set(x.get("failing") or []) if c["bench"] != "B3" else set(x.get("failing") or [])
            o["breaking"] += bool(fail)
            if not isinstance(e, dict) or "error" in e or e.get("did_not_run"):
                o["no_result"] += 1
                why = "no entry" if not isinstance(e, dict) else str(e.get("error") or e.get("did_not_run"))[:70]
                out.setdefault(k + " why", collections.Counter())[f"{c['project']}: {why}"] += 1
                continue
            o["with_result"] += 1
            if c["bench"] == "B3":
                import visible as VIS
                mv = VIS.b3_missed_visible(c["row"], "tdad")
                mv = e.get("missed_visible", e.get("missed")) if mv is None else mv
            else:
                mv = e.get("missed_visible", e.get("missed"))
            if fail:
                o["breaking_with_result"] += 1
                o["complete"] += not (set(mv or []) & fail)
            out.setdefault(k + " shares", []).append(e.get("time_share"))
    b = {}
    for k, v in out.items():
        if k.endswith(" shares") or k.endswith(" why"):
            continue
        b[k] = dict(v) | {"share": ms(out.get(k + " shares", [])), "no_result_why": dict(out.get(k + " why", {})),
                          "every_case_has_tdad": v["with_result"] == v["cases"]}
    return {"a": a, "b": b}


def main():
    res = {"1b": item1b(), "4": item4(), "6": item6(), "7": item7(), "8": item8()}
    os.makedirs(os.path.join(RES, "papercheck1224"), exist_ok=True)
    json.dump(res, open(os.path.join(RES, "papercheck1224", "checks.json"), "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str)[:20000])


if __name__ == "__main__":
    main()
