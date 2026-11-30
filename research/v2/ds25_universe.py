"""Q1 + map stats for one project: v2.3.2 (v232w records) and v2.5 (redo rows) on the plain-run universe."""
import json, os, sys, glob, statistics, collections
sys.path.insert(0, os.path.expanduser("~/proviso-dev/research/v2"))
import b1, pipeline as PL
name = sys.argv[1]
out = sys.argv[2]
b1.use(name)
W = PL.WORK
stored = {r["id"]: r for r in b1.rows(name, any_version=True).values() if r.get("status") == "ok"}
redo = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(b1.res(), "valuerts-v2.5", "rows.jsonl")) if l.strip()}
med = lambda xs: round(statistics.median(xs), 1) if xs else None
res = []
for c, r in sorted(stored.items(), key=lambda x: x[1].get("rank", 0)):
    if c not in redo:
        continue
    n = redo[c]
    d = os.path.join(W, "b1", c[:12])
    cov_old, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
    cov_new = PL.jload(os.path.join(d, "valuerts-v2.5", "covmap.json"))
    plain = {k: tt for k, (ok_, tt) in base.items()}
    u_map, _ = b1.universe_at(cov_old, base, PL.failing(base), r.get("universe_def", "map"))
    u_pl, _ = b1.universe_at(cov_old, base, PL.failing(base), "plain")
    u_map, u_pl = set(u_map), set(u_pl)
    rec = PL.jload(os.path.join(W, "rescore", "v232w", f"{c[:12]}.json"), {})
    row = {"id": c[:12], "rank": r.get("rank"), "u_map": len(u_map), "u_plain": len(u_pl)}
    for nm, m in (("old", cov_old), ("new", cov_new)):
        tests = {k: v for k, v in m.items() if not k.startswith("__")}
        fx = m.get("__fixtures__", {})
        fa = {k for k, x in fx.items() if x.get("always")}
        al = {t for t, v in tests.items() if v.get("always") or set(v.get("fx", ())) & fa}
        row[f"{nm}_always"] = len(al)
        row[f"{nm}_always_s"] = round(sum(plain.get(t, 0) for t in al), 1)
        row[f"{nm}_groups"] = sum(k.startswith("<workers>") for k in fx)
        row[f"{nm}_tests"] = len(tests)
    row["suite_s"] = round(sum(plain.get(t, 0) for t in u_pl), 1)
    for sc in ("S", "F"):
        if sc not in n or "tools" not in n[sc] or sc not in rec or "error" in rec.get(sc, {}):
            continue
        x = rec[sc]
        ed = x.get("edited_test_files", [])
        if x["sel"] is None:
            raw = None
        else:
            raw = set(x["ids"]) | set(x["whole"])
        miss_old = u_pl - set(b1.I.tests_of(cov_old)) if hasattr(b1, "I") else u_pl - {k for k in cov_old if not k.startswith("__")}
        s_pl = set(u_pl) if raw is None else (set(PL.within(raw, u_pl)) | miss_old)
        s_mp = set(u_map) if raw is None else set(PL.within(raw, u_map))
        sc_pl = b1.score({"x": s_pl}, {}, u_pl, plain, set(), {}, ed)["x"]
        sc_mp = b1.score({"x": s_mp}, {}, u_map, plain, set(), {}, ed)["x"]
        v5 = n[sc]["tools"]["proviso"]
        st = r[sc]["tools"].get("proviso", {})
        row[sc] = {"v232_map_pct": round(100 * sc_mp["selected"] / max(1, len(u_map)), 1), "v232_map_time": round(100 * sc_mp["time_share"], 1),
                   "v232_plain_pct": round(100 * sc_pl["selected"] / max(1, len(u_pl)), 1), "v232_plain_time": round(100 * sc_pl["time_share"], 1),
                   "v25_pct": round(100 * v5["selected"] / max(1, n["universe"]), 1), "v25_time": round(100 * v5["time_share"], 1),
                   "v232_full": raw is None, "v232_reason": x.get("reason"), "v25_full": bool(v5.get("full")),
                   "v25_universe": n["universe"], "missing_old_map": len(miss_old),
                   "stored_pct": round(100 * st.get("selected", 0) / max(1, r.get("universe", 1)), 1) if st else None}
    res.append(row)
    print(json.dumps(row), flush=True)
json.dump(res, open(out, "w"), indent=1)
for sc in ("S", "F"):
    rr = [x[sc] for x in res if sc in x]
    print(sc, len(rr), {k: med([y[k] for y in rr]) for k in ("v232_map_pct", "v232_map_time", "v232_plain_pct", "v232_plain_time", "v25_pct", "v25_time", "stored_pct")},
          "full v232", sum(y["v232_full"] for y in rr), "full v25", sum(y["v25_full"] for y in rr))
