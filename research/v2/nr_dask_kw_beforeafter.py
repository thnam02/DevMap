"""(user, 2026-12-17, decision 8) NameRTS on B1 dask with NameRTS's own registry keywords ({"register"}), applied as the
B1 dask NameRTS rows: before and after, for dask and for the all-project B1 NameRTS figures.

Before: each pair's NameRTS entry as stored without the keywords (the live row's entry, or its `as_is` once applied).
After: the keyword rerun's entry (results/b1/dask/namerts_kwregister.json); a pair with an error there keeps its
before entry and is listed. Counted entries only (no error, ran). Figures per group: scenarios, breaking scenarios,
misses under the visible rule (main) and the original rule (beside), mean and median share of test time, mean share
of tests, whole-suite selections. All projects: every B1 project's live rows, with dask's NameRTS replaced.

  python3 research/v2/nr_dask_kw_beforeafter.py [OUT_JSON]   (default results/b1/dask/namerts_kwregister_beforeafter.json)
"""
import glob
import json
import os
import statistics
import sys

V = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(V, "results")


def rows(project):
    last = {}
    for f in sorted(glob.glob(os.path.join(RES, "b1", project, "rows.w*.jsonl"))):
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                if r.get("status") == "ok":
                    last[r["id"]] = r
    return last


def counted(e):
    return isinstance(e, dict) and "selected" in e and not e.get("error") and not e.get("did_not_run")


def before_entry(e):
    if isinstance(e, dict) and "as_is" in e:   # applied: the stored entry is kept under as_is
        return {**e["as_is"]}
    return e


def figures(items):
    """items: [(entry, universe, breaking)]"""
    c = [(e, u, b) for e, u, b in items if counted(e)]
    ts = [e.get("time_share") for e, _, _ in c if e.get("time_share") is not None]
    sh = [e["selected"] / u for e, u, _ in c if u]
    br = [e for e, _, b in c if b]
    return {"scenarios": len(c), "breaking": len(br),
            "missed_visible": sum(bool(e.get("missed_visible")) for e in br),
            "missed_original": sum(bool(e.get("missed")) for e in br),
            "time_share_mean": round(statistics.mean(ts), 4) if ts else None,
            "time_share_median": round(statistics.median(ts), 4) if ts else None,
            "test_share_mean": round(statistics.mean(sh), 4) if sh else None,
            "whole_suite": sum(1 for e, u, _ in c if u and e["selected"] >= u)}


def main():
    out_p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, "b1", "dask", "namerts_kwregister_beforeafter.json")
    kw = json.load(open(os.path.join(RES, "b1", "dask", "namerts_kwregister.json")))
    dask = rows("dask")
    bef, aft, err = [], [], []
    changed = []
    for rid, r in dask.items():
        rec = kw["pairs"].get(rid)
        for sc in ("S", "F"):
            if sc not in r:
                continue
            e0 = before_entry((r[sc].get("tools") or {}).get("namerts"))
            brk = bool(r[sc].get("failing"))
            e1 = rec[sc]["entry"] if rec and "error" not in rec and sc in rec else None
            if rec is None or e1 is None:
                err.append(f"{rid[:12]} {sc}: " + ("not in the rerun" if rec is None else "rerun error, before entry kept"))
                e1 = e0
            bef.append((e0, r.get("universe"), brk))
            aft.append((e1, r.get("universe"), brk))
            if counted(e0) and counted(e1) and (e0["selected"] != e1["selected"] or
                                                 bool(e0.get("missed_visible")) != bool(e1.get("missed_visible"))):
                changed.append({"pair": rid[:12], "scenario": sc, "breaking": brk, "before": e0["selected"],
                                "after": e1["selected"], "universe": r.get("universe"),
                                "missed_visible": [bool(e0.get("missed_visible")), bool(e1.get("missed_visible"))]})
    allb, alla = [], []
    for d in sorted(glob.glob(os.path.join(RES, "b1", "*", ""))):
        p = os.path.basename(os.path.dirname(d))
        if p == "dask" or not glob.glob(os.path.join(d, "rows.w*.jsonl")):
            continue
        for r in rows(p).values():
            for sc in ("S", "F"):
                if sc in r:
                    it = ((r[sc].get("tools") or {}).get("namerts"), r.get("universe"), bool(r[sc].get("failing")))
                    allb.append(it)
                    alla.append(it)
    out = {"setting": kw.get("setting"), "dask": {"before": figures(bef), "after": figures(aft)},
           "all_b1_projects": {"before": figures(allb + bef), "after": figures(alla + aft)},
           "not_rerun": err, "changed": changed}
    json.dump(out, open(out_p, "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("dask", "all_b1_projects")}, indent=1))
    print("not rerun:", err)
    print("changed:", len(changed))


if __name__ == "__main__":
    main()
