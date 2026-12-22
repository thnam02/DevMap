"""b1c_estimate.py (user, 2026-12-22 ~12:25Z; B1C_PREREG.md step 3): the step-3 estimate from real runs.

ValueRTS + testmon: per project, the mean wall time of the good step-4 rows of its first two pairs (results/b1c/P/
tools.jsonl, superseded rows left out) times the frozen list's pairs. A project with no finished row yet is projected
from B1 (its B1 ValueRTS + testmon tool time, record + selections, times the median ratio of B1c row time to B1 tool
time over the projects that have rows) and marked "provisional".
NameRTS, EkstaP: B1's stored single-process times (init + selections, all ok B1 rows of the project) as a ratio to B1's
ValueRTS + testmon tool time, applied to the B1c projection. Memory: NameRTS single-process ran on every B1 pair and
scenario of the project on the PC (24 GiB) -> fits. Inclusion rule (B1C_PREREG.md): fits in memory and projected
time <= 2 x ValueRTS + testmon projected.
pytest-impacted (two configurations) and order-in-file: selection only on the pair's stored map; a fixed allowance per
pair (IMPACTED_S, ORDER_S, below) until their smoke tests give measured times.
Wall time: cloud: run-hours / 16 runs at once (b1c.cap), and long projects (sqlalchemy, xarray: one core each, at
most 8) at least their run-hours / 8. PC (dask, sympy, 6 runs at once): B1's times, list sizes provisional until frozen.
Credit: wall hours x USD 1.4528 per hour (c2d-standard-32, us-central1, on demand, machine only; disk extra).

  python b1c_estimate.py     -> results/b1c/ESTIMATE.md, results/b1c/estimate.json (pair counts and hours only)
  B1C_ESTIMATE_TAG=T python b1c_estimate.py  -> ESTIMATE.T.md, estimate.T.json: an update from all step-4 rows so far;
                                                the step-3 files (the NameRTS decision's basis) stay as written
Allowances (IMPACTED_S, ORDER_S): 120 s per pair each; measured on the loguru smoke pair: order 27.5 s, impacted 6.8 s
(both configurations together, 13.6 s) - kept at 120 s for the projects with large maps."""
import glob
import json
import os
import statistics as st
import time

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
CLOUD = ["datasette", "loguru", "pvlib", "pygments", "pylint", "seaborn", "sphinx", "sqlalchemy", "sqlglot", "xarray"]
PC = {"dask": 80, "sympy": 60}          # provisional list sizes (walks in progress: examined so far 75 / 55)
LONG = {"sqlalchemy", "xarray"}
CAP, LONG_MAX, PC_RUNS = 16, 8, 6
PRICE = 1.4528
IMPACTED_S, ORDER_S = 120.0, 120.0
TAG = os.environ.get("B1C_ESTIMATE_TAG", "")
SFX = f".{TAG}" if TAG else ""    # allowance per pair: impacted both configurations; order-in-file


def b1_times(p):
    rows = {}
    for f in sorted(glob.glob(f"{R}/b1/{p}/rows.w*.jsonl")):
        for x in open(f):
            r = json.loads(x)
            if r.get("status") == "ok":
                rows[r["id"]] = r

    def sel(r, t):
        return sum((((r.get(sc) or {}).get("tools") or {}).get(t) or {}).get("selection_s") or 0 for sc in ("S", "F"))
    rs = list(rows.values())
    vt = st.mean((r.get("record_s") or 0) + (r.get("testmon_record_s") or 0) + sel(r, "proviso") + sel(r, "testmon")
                 for r in rs)
    nr = st.mean(r["namerts_init_s"] + sel(r, "namerts") for r in rs if r.get("namerts_init_s") is not None)
    ek = st.mean(r["ekstap_init_s"] + sel(r, "ekstap") for r in rs if r.get("ekstap_init_s") is not None)
    nr_ok = sum(1 for r in rs for sc in ("S", "F")
                if "selected" in ((((r.get(sc) or {}).get("tools") or {}).get("namerts")) or {}))
    return {"b1_rows": len(rs), "vt_s": vt, "nr_s": nr, "ek_s": ek, "nr_scenarios_ran": nr_ok, "scenarios": 2 * len(rs)}


def b1c_rows(p):
    f = os.path.join(R, "b1c", p, "tools.jsonl")
    if not os.path.exists(f):
        return []
    sf = os.path.join(R, "b1c", p, "tools_superseded.jsonl")
    sup = {(x["rank"], x["start"]) for x in map(json.loads, open(sf))} if os.path.exists(sf) else set()
    return [r for r in map(json.loads, open(f)) if r.get("status") == "ok" and (r["rank"], r.get("start")) not in sup]


def main():
    out, ratios = {}, []
    for p in CLOUD:
        doc = json.load(open(os.path.join(R, "b1c", p, "pairs.json")))
        n = len(doc["pairs"])
        b = b1_times(p)
        rs = b1c_rows(p)
        e = {"pairs": n, "machine": "cloud", "b1": {k: round(v, 1) if isinstance(v, float) else v for k, v in b.items()},
             "rows": len(rs)}
        if rs:
            e["vt_pair_s"] = st.mean(r["secs"] for r in rs)
            ratios.append(e["vt_pair_s"] / b["vt_s"])
        out[p] = e
    k = st.median(ratios)
    for p in CLOUD:
        e, b = out[p], out[p]["b1"]
        if "vt_pair_s" not in e:
            e["vt_pair_s"], e["provisional"] = b["vt_s"] * k, f"no row yet: B1 tool time x {k:.2f}"
    for p, n in PC.items():
        b = b1_times(p)
        out[p] = {"pairs": n, "machine": "pc", "b1": {k_: round(v, 1) if isinstance(v, float) else v for k_, v in b.items()},
                  "rows": 0, "vt_pair_s": b["vt_s"] * k,
                  "provisional": f"list not frozen ({n} pairs assumed); B1 tool time x {k:.2f}"}
    for p, e in out.items():
        b = e["b1"]
        e["vt_h"] = e["vt_pair_s"] * e["pairs"] / 3600
        e["nr_h"] = e["vt_h"] * b["nr_s"] / b["vt_s"]
        e["ek_h"] = e["vt_h"] * b["ek_s"] / b["vt_s"]
        e["imp_h"], e["ord_h"] = IMPACTED_S * e["pairs"] / 3600, ORDER_S * e["pairs"] / 3600
        e["nr_fits_memory"] = b["nr_scenarios_ran"] == b["scenarios"]
        e["nr_vs_vt"] = e["nr_h"] / e["vt_h"]
        e["nr_included"] = e["nr_fits_memory"] and e["nr_h"] <= 2 * e["vt_h"]
        e["all_h"] = e["vt_h"] + (e["nr_h"] if e["nr_included"] else 0) + e["ek_h"] + e["imp_h"] + e["ord_h"]

    def wall(key, machine):
        ps = [p for p in out if out[p]["machine"] == machine]
        tot = sum(out[p][key] for p in ps)
        if machine == "pc":
            return tot / PC_RUNS
        return max(tot / CAP, sum(out[p][key] for p in ps if p in LONG) / LONG_MAX)
    w = {key: {"cloud_run_h": sum(out[p][key] for p in out if out[p]["machine"] == "cloud"),
               "cloud_wall_h": wall(key, "cloud"),
               "pc_run_h": sum(out[p][key] for p in out if out[p]["machine"] == "pc"), "pc_wall_h": wall(key, "pc")}
         for key in ("vt_h", "all_h")}
    for key in w:
        w[key]["wall_days"] = max(w[key]["cloud_wall_h"], w[key]["pc_wall_h"]) / 24
        w[key]["cloud_usd"] = w[key]["cloud_wall_h"] * PRICE
    res = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ratio_b1c_row_to_b1_tool_time": round(k, 2),
           "projects": out, "totals": w,
           "stop_rule": {"vt_over_5_days": w["vt_h"]["wall_days"] > 5, "all_over_10_days": w["all_h"]["wall_days"] > 10},
           "note": "hours and pair counts only; no tool is compared"}
    os.makedirs(os.path.join(R, "b1c"), exist_ok=True)
    json.dump(res, open(os.path.join(R, "b1c", f"estimate{SFX}.json"), "w"), indent=1, default=float)
    L = [f"# B1c {'estimate update ' + TAG if TAG else 'step-3 estimate'}", "", f"Written {res['at']} by `b1c_estimate.py` (method in its docstring). Hours only; "
         "no tool is compared.", "",
         "| Project | Machine | Pairs | Rows used | ValueRTS+testmon s/pair | V+T run-h | NameRTS run-h (x V+T) | "
         "NameRTS fits memory | NameRTS included | EkstaP run-h | impacted run-h | order run-h | all run-h | note |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for p, e in out.items():
        L.append(f"| {p} | {e['machine']} | {e['pairs']} | {e['rows']} | {e['vt_pair_s']:.0f} | {e['vt_h']:.1f} | "
                 f"{e['nr_h']:.1f} ({e['nr_vs_vt']:.2f}) | {'yes' if e['nr_fits_memory'] else 'no'} | "
                 f"{'yes' if e['nr_included'] else 'NO: not run (cost)'} | {e['ek_h']:.1f} | {e['imp_h']:.1f} | "
                 f"{e['ord_h']:.1f} | {e['all_h']:.1f} | {e.get('provisional', '')} |")
    L += ["", "| | Cloud run-h | Cloud wall-h | Cloud USD | PC run-h | PC wall-h | Days (longer machine) |",
          "|---|---|---|---|---|---|---|"]
    for key, name in (("vt_h", "ValueRTS + testmon"), ("all_h", "Everything")):
        t = w[key]
        L.append(f"| {name} | {t['cloud_run_h']:.0f} | {t['cloud_wall_h']:.1f} | {t['cloud_usd']:.0f} | "
                 f"{t['pc_run_h']:.0f} | {t['pc_wall_h']:.1f} | {t['wall_days']:.2f} |")
    L += ["", f"Stop rule: ValueRTS + testmon over 5 days: {res['stop_rule']['vt_over_5_days']}; everything over 10 "
          f"days: {res['stop_rule']['all_over_10_days']}.", ""]
    open(os.path.join(R, "b1c", f"ESTIMATE{SFX}.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
