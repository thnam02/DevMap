"""trackf_e2e.py (user, 2026-12-24, PAPER_CHECKS_1224 item 5): Track F's end-to-end figures for B1 scenario S, as a
committed report. Stored data only; nothing is run.

Items: Track F's B1 items (results/trackf/rows.jsonl, bench b1, scenario S; testmon of pygments and sqlglot from the
make-up block, rows_makeup.jsonl; per item and setting the last entry with rc 0; no block is discarded in blocks.jsonl).
Per item the counted row of the paper's case set (paper_checks.with_rowset("v2.6.0"); stats_ab.load: the Track E row
rerun-v2.6.0 for ValueRTS's selected tests' time, the stored v2.5.1 row for testmon's).

End-to-end share = (selection time + the selected tests' time `test_s`) / the whole suite's time `universe_s`
(END_TO_END.md, PLAN.md "Cost"):
  ValueRTS v2.6.0, per change : Track F setting v2.6.0 `per_change_s` (the call less its per-base parts; = warm_s)
  ValueRTS v2.6.0, cold       : Track F setting v2.6.0 `incl_base_s` (the whole cold call incl. the base; PLAN.md's
                                 stated variant for the end-to-end share)
  ValueRTS v2.6.2 (both)      : rows_v262.jsonl, same test_s (its selections equal v2.6.0's, V262.md)
  testmon                      : Track F setting testmon `selection_s` (its collect-only selection, as timed)
Faster / slower: ValueRTS's end-to-end time against testmon's on the same item (strictly less / strictly more).
Suite size: terciles of `universe_s` over the 608 items, and per project.

  python trackf_e2e.py  -> results/TRACKF_E2E.md, results/trackf_e2e.json"""
import json
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
TF = os.path.join(RES, "trackf")


def last_ok(files):
    out = {}
    for f in files:
        for line in open(os.path.join(TF, f)):
            r = json.loads(line)
            if r.get("bench") != "b1" or r.get("sc") != "S":
                continue
            d = out.setdefault(r["key"], {})
            for s, e in (r.get("settings") or {}).items():
                if isinstance(e, dict) and e.get("rc") == 0:
                    d[s] = e
    return out


def main():
    import paper_checks as PC
    import stats_ab as SA
    blocks = [json.loads(l) for l in open(os.path.join(TF, "blocks.jsonl"))]
    discarded = {b["block"] for b in blocks if b.get("discarded")}
    assert not discarded, discarded
    tf = last_ok(["rows.jsonl", "rows_makeup.jsonl"])
    v262 = last_ok(["rows_v262.jsonl"])
    PC.with_rowset("v2.6.0")
    c26 = {f"b1/{c['project']}/{c['id']}/S": c for c in SA.load("v2.6.0")[0] if c["bench"] == "B1"}
    c25 = {f"b1/{c['project']}/{c['id']}/S": c for c in PC._LOAD("v2.5.1")[0] if c["bench"] == "B1"}

    def ent(c, t):
        return (((c or {}).get("row") or {}).get("S") or {}).get("tools", {}).get(t)
    items, miss = [], []
    for k, d in sorted(tf.items()):
        c6, c5 = c26.get(k), c25.get(k)
        p6, tm = ent(c6, "proviso"), ent(c5, "testmon")
        u6, u5 = (c6 or {}).get("row", {}).get("universe_s"), (c5 or {}).get("row", {}).get("universe_s")
        e6, e62, et = d.get("v2.6.0"), (v262.get(k) or {}).get("v2.6.2"), d.get("testmon")
        if not (p6 and tm and u6 and u5 and e6 and et and p6.get("test_s") is not None and tm.get("test_s") is not None):
            miss.append(k)
            continue
        items.append({"key": k, "project": k.split("/")[1], "universe_s": u6, "universe_s_v251_row": u5,
                      "vr_test_s": p6["test_s"], "tm_test_s": tm["test_s"],
                      "vr_per_change_s": e6["per_change_s"], "vr_incl_base_s": e6["incl_base_s"],
                      "vr262_per_change_s": (e62 or {}).get("per_change_s"),
                      "vr262_incl_base_s": (e62 or {}).get("incl_base_s"), "tm_selection_s": et["selection_s"]})
    V = {"ValueRTS v2.6.0, per change": lambda x: (x["vr_per_change_s"] + x["vr_test_s"]) / x["universe_s"],
         "ValueRTS v2.6.0, cold incl. base": lambda x: (x["vr_incl_base_s"] + x["vr_test_s"]) / x["universe_s"],
         "ValueRTS v2.6.2, per change": lambda x: None if x["vr262_per_change_s"] is None else
         (x["vr262_per_change_s"] + x["vr_test_s"]) / x["universe_s"],
         "ValueRTS v2.6.2, cold incl. base": lambda x: None if x["vr262_incl_base_s"] is None else
         (x["vr262_incl_base_s"] + x["vr_test_s"]) / x["universe_s"],
         "testmon": lambda x: (x["tm_selection_s"] + x["tm_test_s"]) / x["universe_s_v251_row"]}
    SEL = {"ValueRTS v2.6.0, per change": "vr_per_change_s", "ValueRTS v2.6.0, cold incl. base": "vr_incl_base_s",
           "ValueRTS v2.6.2, per change": "vr262_per_change_s", "ValueRTS v2.6.2, cold incl. base": "vr262_incl_base_s",
           "testmon": "tm_selection_s"}
    pct = lambda v: f"{100 * v:.1f}%"  # noqa: E731

    def summ(xs, name):
        v = [V[name](x) for x in xs]
        v = [a for a in v if a is not None]
        s = [x[SEL[name]] for x in xs if x[SEL[name]] is not None]
        return {"n": len(v), "median": st.median(v) if v else None, "mean": st.mean(v) if v else None,
                "over_100": sum(a > 1 for a in v), "sel_median_s": st.median(s) if s else None,
                "sel_mean_s": st.mean(s) if s else None}
    us = sorted(x["universe_s"] for x in items)
    t1, t2 = us[len(us) // 3], us[2 * len(us) // 3]
    bands = {f"small (universe_s < {t1:.1f} s)": [x for x in items if x["universe_s"] < t1],
             f"middle ({t1:.1f} to {t2:.1f} s)": [x for x in items if t1 <= x["universe_s"] < t2],
             f"large (>= {t2:.1f} s)": [x for x in items if x["universe_s"] >= t2]}
    res = {"items": len(items), "missing": miss, "all": {n: summ(items, n) for n in V},
           "bands": {b: {n: summ(xs, n) for n in V} | {"items": len(xs)} for b, xs in bands.items()},
           "projects": {}, "faster_slower": {}}
    for p in sorted({x["project"] for x in items}):
        xs = [x for x in items if x["project"] == p]
        res["projects"][p] = {"items": len(xs), "universe_s_median": st.median(x["universe_s"] for x in xs),
                              **{n: summ(xs, n) for n in V}}
    for n in [n for n in V if n != "testmon"]:
        pairs = [(V[n](x), V["testmon"](x)) for x in items if V[n](x) is not None]
        res["faster_slower"][n] = {"n": len(pairs), "faster": sum(a < b for a, b in pairs),
                                   "slower": sum(a > b for a, b in pairs), "equal": sum(a == b for a, b in pairs)}
    L = ["# Track F end-to-end figures, B1 scenario S", "",
         "Generated by `research/v2/trackf_e2e.py` (user, 24 Dec; PAPER_CHECKS_1224 item 5) from "
         "results/trackf/rows.jsonl (+ rows_makeup.jsonl for testmon on pygments and sqlglot, rows_v262.jsonl for "
         "v2.6.2) and the paper's case set (paper_checks.with_rowset(\"v2.6.0\"): Track E rows for ValueRTS's `test_s`, "
         "the stored v2.5.1 rows for testmon's). Stored data only. End-to-end share = (selection time + `test_s`) / "
         "`universe_s`. Track F times selections natively, one cold call per item in a new process.", "",
         f"Items: {len(items)} (missing an entry: {len(miss)}).", "",
         "**Which ValueRTS time the draft's figures use.** The draft's 23.0% / 37.6% (median / mean), 96 commits over "
         "100% and 336 faster / 272 slower than testmon are reproduced with ValueRTS's **per-change** time "
         "(`per_change_s`: the cold call less its per-base parts, = `warm_s`). PLAN.md (\"Cost\") states the "
         "end-to-end share uses the **cold incl. base** variant; with it the figures are in the second row.", "",
         "| Setting | Items | Median share | Mean share | Over 100% | Selection median s | Selection mean s |",
         "|---|---|---|---|---|---|---|"]
    for n, s in res["all"].items():
        L.append(f"| {n} | {s['n']} | {pct(s['median'])} | {pct(s['mean'])} | {s['over_100']} | "
                 f"{s['sel_median_s']:.3f} | {s['sel_mean_s']:.3f} |")
    L += ["", "Faster / slower than testmon on the same item (end-to-end time):", "",
          "| ValueRTS setting | Items | Faster | Slower | Equal |", "|---|---|---|---|---|"]
    for n, s in res["faster_slower"].items():
        L.append(f"| {n} | {s['n']} | {s['faster']} | {s['slower']} | {s['equal']} |")
    L += ["", "By suite size (terciles of `universe_s` over the items):", "",
          "| Band | Items | Setting | Median share | Mean share | Over 100% | Selection median s |", "|---|---|---|---|---|---|---|"]
    for b, d in res["bands"].items():
        for n in V:
            s = d[n]
            L.append(f"| {b} | {d['items']} | {n} | {pct(s['median'])} | {pct(s['mean'])} | {s['over_100']} | "
                     f"{s['sel_median_s']:.3f} |")
    L += ["", "Per project (ordered by name; median suite time beside):", "",
          "| Project | Items | Suite median s | ValueRTS v2.6.0 per change: median / mean | ValueRTS v2.6.0 cold: median / mean "
          "| testmon: median / mean |", "|---|---|---|---|---|---|"]
    for p, d in res["projects"].items():
        a, b, c = d["ValueRTS v2.6.0, per change"], d["ValueRTS v2.6.0, cold incl. base"], d["testmon"]
        L.append(f"| {p} | {d['items']} | {d['universe_s_median']:.1f} | {pct(a['median'])} / {pct(a['mean'])} | "
                 f"{pct(b['median'])} / {pct(b['mean'])} | {pct(c['median'])} / {pct(c['mean'])} |")
    L += ["", "Sources per figure: selection times from Track F (setting entries `per_change_s`, `incl_base_s`, "
          "`selection_s`); `test_s` and `universe_s` from the counted rows (ValueRTS: Track E's rerun-v2.6.0 row; "
          "testmon: the stored v2.5.1 row). Script and JSON: research/v2/trackf_e2e.py, results/trackf_e2e.json."]
    open(os.path.join(RES, "TRACKF_E2E.md"), "w").write("\n".join(L) + "\n")
    json.dump(res, open(os.path.join(RES, "trackf_e2e.json"), "w"), indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
