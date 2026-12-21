"""b1c_projection.py (user, 2026-12-21): base-suite time per project against B1's on the PC, and hours left for B1c's
plain runs. Plain-run rows only (no tool has run). Rows superseded are left out. Per project: candidates still to run to
reach N, times the median pair seconds, over the machine's slots; a project that runs one pair at a time (pylint) sets a
floor of its own.  python b1c_projection.py CLOUD_B1C_DIR"""
import json, glob, os, statistics as st, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
PC = ["sympy", "dask"]
CL = ["datasette", "loguru", "pvlib", "pygments", "pylint", "seaborn", "sqlglot", "xarray", "sphinx", "sqlalchemy"]
def rows(base, p, m):
    f, s = f"{base}/{p}/plain.jsonl", f"{base}/{p}/superseded.jsonl"
    if not os.path.exists(f): return []
    sup = {(x["rank"], x["start"]) for x in map(json.loads, open(s))} if os.path.exists(s) else set()
    return [r for r in map(json.loads, open(f)) if r.get("machine") == m and r["status"] in ("ok", "skip") and (r["rank"], r["start"]) not in sup]
for m, ps, base, slots in (("PC", PC, f"{HERE}/results/b1c", 6), ("cloud", CL, sys.argv[1], 16)):
    W, N = {}, {}
    print(f"== {m} at {time.strftime('%FT%TZ', time.gmtime())}")
    for p in ps:
        b1 = [r["base_s"] for f in glob.glob(f"{HERE}/results/b1/{p}/rows.w*.jsonl") for r in map(json.loads, open(f)) if r.get("status") == "ok" and r.get("base_s")]
        a = rows(base, p, m.lower()); ok = [r for r in a if r["status"] == "ok"]; N[p] = len(a)
        if not ok:
            print(f"{p:11s} no finished pair"); continue
        W[p] = st.median(r["secs"] for r in ok); b = st.median(r["base_s"] for r in ok)
        print(f"{p:11s} eligible {len(ok):2d}/{len(a):2d}  base {b:6.0f} s  B1 on the PC {st.median(b1):5.0f} s  x{b / st.median(b1):4.2f}  pair {W[p]:5.0f} s  breaking {sum(1 for r in ok if r.get('breaking_S'))}")
    if "xarray" in ps and "xarray" not in W:
        W["xarray"] = 2600; print("xarray      pair taken as 2600 s (base about 780 s from the runs' files)")
    if "sqlalchemy" in ps and "sqlalchemy" not in W:
        W["sqlalchemy"] = 6100; print("sqlalchemy  pair taken as 6100 s (5095 s on the PC, x1.2)")
    for n in (50, 100, 200):
        left = {p: max(0, n - N[p]) * W[p] for p in ps}
        floor = max((left[p] if p == "pylint" else 0) for p in ps)
        h = max(sum(left.values()) / slots, floor) / 3600
        print(f"  {n} candidates each: {h:6.1f} h -> {time.strftime('%d %b %H:%MZ', time.gmtime(time.time() + h * 3600))}" + (f"  (pylint alone {floor / 3600:.1f} h; the others together {sum(left.values()) / slots / 3600:.1f} h)" if floor else ""))
    if m == "PC":
        left = {"sympy": 60 - N["sympy"], "dask": 50 - N["dask"]}
        h = sum(left[p] * W[p] for p in ps) / slots / 3600
        print(f"  sympy 60, dask 50: {h:.1f} h -> {time.strftime('%d %b %H:%MZ', time.gmtime(time.time() + h * 3600))}")
