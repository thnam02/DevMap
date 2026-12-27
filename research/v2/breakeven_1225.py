"""breakeven_1225.py (user, 24 Dec item 5; run 25 Dec): per B1 project, how many changes pay back a recording.
Stored data only: no run, no row changed.

  recording cost R   results/TRACKF_RECORDINGS.md at 4a58fe3bf: ValueRTS "final tool (v2.6.2)" column, testmon's
                     "testmon recording s" column (Track F; datasette's testmon cell the complete recording of 24 Dec)
  saving per change  full-suite time minus the tool's end-to-end time, per Track F item (B1 scenario S), the items
                     and figures of TRACKF_E2E_FINAL.md (f4b6869b0) / trackf_e2e_final.json (452de2b5f), rebuilt with
                     tm_ds_timing_1224.report's own item code (copied below; checked: its per-project medians equal
                     the stored json's):
                       ValueRTS  universe_s - (v2.6.2 per-change selection s + test_s)  ("ValueRTS v2.6.2, per change")
                       testmon   u5 - (selection s + test_s)  ("testmon (24 Dec re-recorded rows ...)", the main row)
  break-even         R / saving per change = changes needed, per project, from the median saving and from the mean
                     saving (total saved over n changes is n x mean); a saving <= 0 never pays back ("never").
Medians over projects beside.

  breakeven_1225.py OUTDIR   -> OUTDIR/breakeven_1225.json and OUTDIR/BREAKEVEN_1225.md
"""
import json
import os
import re
import statistics as st
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
REC_COMMIT = "4a58fe3bf"
E2E_JSON = os.path.join(RES, "trackf_e2e_final.json")
VR = "ValueRTS v2.6.2, per change (TRACKF_E2E)"
TMN = "testmon (24 Dec re-recorded rows; datasette re-timed in this block)"


def recordings():
    t = subprocess.run(["git", "-C", HERE, "show", f"{REC_COMMIT}:research/v2/results/TRACKF_RECORDINGS.md"],
                       capture_output=True, text=True, check=True).stdout
    out = {}
    head = None
    for line in t.splitlines():
        if line.startswith("| Project |"):
            head = [c.strip() for c in line.strip("|").split("|")]
            continue
        if head and line.startswith("| ") and not line.startswith("|---"):
            c = [x.strip() for x in line.strip("|").split("|")]
            if len(c) != len(head):
                head = None
                continue
            num = lambda s: float(re.sub(r"[*,]", "", s).split()[0])  # noqa: E731
            out[c[0]] = {"valuerts": num(c[head.index("ValueRTS recording s, final tool (v2.6.2)")]),
                         "testmon": num(c[head.index("testmon recording s")])}
        elif head and not line.startswith("|"):
            head = None
    return out


def items():
    """tm_ds_timing_1224.report's items (its code, unchanged in substance)"""
    import tm_ds_timing_1224 as TD
    import paper_numbers_20261224 as PN
    import trackf_e2e as TE
    T = TD.timed()
    cases, _ = PN.load_paper()
    c26 = {f"b1/{c['project']}/{c['id']}/S": c for c in cases if c["bench"] == "B1"}
    c25 = {f"b1/{c['project']}/{c['id']}/S": c for c in PN._ORIG_LOAD("v2.5.1")[0] if c["bench"] == "B1"}
    tf = TE.last_ok(["rows.jsonl", "rows_makeup.jsonl"])
    v262 = TE.last_ok(["rows_v262.jsonl"])

    def ent(c, t):
        return (((c or {}).get("row") or {}).get("S") or {}).get("tools", {}).get(t)
    out, miss = [], []
    for k, d in sorted(tf.items()):
        c6, c5 = c26.get(k), c25.get(k)
        p6, tmn = ent(c6, "proviso"), ent(c6, "testmon")
        u6, u5 = (c6 or {}).get("row", {}).get("universe_s"), (c5 or {}).get("row", {}).get("universe_s")
        e62, et = (v262.get(k) or {}).get("v2.6.2"), d.get("testmon")
        if not (p6 and tmn and u6 and u5 and e62 and et and p6.get("test_s") is not None
                and tmn.get("test_s") is not None):
            miss.append(k)
            continue
        q = T.get(k)
        out.append({"key": k, "project": k.split("/")[1], "universe_s": u6, "u5": u5,
                    "vr_e2e": e62["per_change_s"] + p6["test_s"],
                    "tm_e2e": (q["select"]["selection_s"] if q else et["selection_s"]) + tmn["test_s"]})
    return out, miss


def be(r, s):
    return None if s is None or s <= 0 else r / s


def fmt(x, d=1):
    return "never (saving <= 0)" if x is None else f"{x:,.{d}f}"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    outd = sys.argv[1]
    os.makedirs(outd, exist_ok=True)
    R = recordings()
    its, miss = items()
    stored = json.load(open(E2E_JSON))["projects"]
    res, check = {}, {}
    for p in sorted({x["project"] for x in its}):
        xs = [x for x in its if x["project"] == p]
        vs = [x["universe_s"] - x["vr_e2e"] for x in xs]
        ts = [x["u5"] - x["tm_e2e"] for x in xs]
        check[p] = {"valuerts_median_share": [st.median(x["vr_e2e"] / x["universe_s"] for x in xs),
                                              stored[p][VR]["median"]],
                    "testmon_median_share": [st.median(x["tm_e2e"] / x["u5"] for x in xs), stored[p][TMN]["median"]]}
        r = R[p]
        res[p] = {"items": len(xs), "universe_s_median": st.median(x["universe_s"] for x in xs),
                  "valuerts": {"recording_s": r["valuerts"], "saving_median_s": st.median(vs), "saving_mean_s": st.mean(vs),
                               "negative_items": sum(v < 0 for v in vs),
                               "breakeven_median": be(r["valuerts"], st.median(vs)),
                               "breakeven_mean": be(r["valuerts"], st.mean(vs))},
                  "testmon": {"recording_s": r["testmon"], "saving_median_s": st.median(ts), "saving_mean_s": st.mean(ts),
                              "negative_items": sum(v < 0 for v in ts),
                              "breakeven_median": be(r["testmon"], st.median(ts)),
                              "breakeven_mean": be(r["testmon"], st.mean(ts))}}
    ok = all(abs(a - b) < 1e-9 for c in check.values() for a, b in c.values())

    def med(tool, k):
        v = [res[p][tool][k] for p in res]
        fin = [x for x in v if x is not None]
        return {"median_over_projects": st.median([x if x is not None else float("inf") for x in v]),
                "finite": len(fin), "of": len(v)}
    summary = {t: {k: med(t, k) for k in ("breakeven_median", "breakeven_mean", "saving_median_s")}
               for t in ("valuerts", "testmon")}
    out = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "recordings_commit": REC_COMMIT,
           "items": len(its), "missing": miss, "check_equal_to_trackf_e2e_final_json": ok, "check": check,
           "projects": res, "summary": summary}
    json.dump(out, open(os.path.join(outd, "breakeven_1225.json"), "w"), indent=1, default=str)
    L = ["# Break-even per project: recording cost against the time saved per change (B1, Track F)", "",
         "**Exploratory (user, 24 Dec item 5).** Stored data only; no run. This file reports seconds, not "
         "completeness (the visible-rule scoring does not enter).", "",
         f"Written {out['written']} by `research/v2/breakeven_1225.py`. Recording cost: `TRACKF_RECORDINGS.md` at "
         f"{REC_COMMIT} (ValueRTS: the final-tool column, v2.5.1's recording plus v2.6.2's warm-base step; testmon: its "
         "column). Saving per change: full-suite time (`universe_s`) minus the tool's end-to-end time (selection s + "
         "`test_s`) on each Track F item, B1 scenario S, the items of `TRACKF_E2E_FINAL.md` (f4b6869b0) / "
         f"`trackf_e2e_final.json` (452de2b5f): ValueRTS \"v2.6.2, per change\", testmon \"24 Dec re-recorded rows\". "
         f"Items: {len(its)} (missing {len(miss)}). Check: the per-project median shares rebuilt here equal the stored "
         f"json's: {'yes' if ok else 'NO'}.", "",
         "Break-even = recording s / saving per change s = changes needed to pay back one recording, from the "
         "project's median saving and (beside) its mean saving. \"never\": the saving is zero or negative (the tool "
         "costs more than running the full suite).", "",
         "Clocks: recording seconds are wall clock as Track F ran them (ValueRTS with B1's 4 recording processes, "
         "testmon in one process); full-suite and test seconds are summed per-test durations of the plain run "
         "(`universe_s`, `test_s`), selection seconds wall clock. A break-even below 1 means one recording costs less "
         "than the time one selection saves.", "",
         "| Project | Items | full suite median s | ValueRTS recording s | ValueRTS saving median / mean s (items < 0) | "
         "ValueRTS break-even, median / mean | testmon recording s | testmon saving median / mean s (items < 0) | "
         "testmon break-even, median / mean |", "|---|---|---|---|---|---|---|---|---|"]
    for p, x in res.items():
        v, t = x["valuerts"], x["testmon"]
        L.append(f"| {p} | {x['items']} | {x['universe_s_median']:.1f} | {v['recording_s']:,.1f} | "
                 f"{v['saving_median_s']:.1f} / {v['saving_mean_s']:.1f} ({v['negative_items']}) | "
                 f"{fmt(v['breakeven_median'])} / {fmt(v['breakeven_mean'])} | {t['recording_s']:,.1f} | "
                 f"{t['saving_median_s']:.1f} / {t['saving_mean_s']:.1f} ({t['negative_items']}) | "
                 f"{fmt(t['breakeven_median'])} / {fmt(t['breakeven_mean'])} |")
    L += ["", "Medians over the 12 projects (a \"never\" counts as infinitely many changes):", ""]
    for tname, tk in (("ValueRTS", "valuerts"), ("testmon", "testmon")):
        s = summary[tk]
        L.append(f"- **{tname}**: break-even from the median saving {fmt(s['breakeven_median']['median_over_projects'])}"
                 f" changes ({s['breakeven_median']['finite']} of {s['breakeven_median']['of']} projects pay back); "
                 f"from the mean saving {fmt(s['breakeven_mean']['median_over_projects'])} "
                 f"({s['breakeven_mean']['finite']} of {s['breakeven_mean']['of']}); median saving per change "
                 f"{s['saving_median_s']['median_over_projects']:.1f} s.")
    neg = [(p, t) for p, x in res.items() for t in ("valuerts", "testmon") if x[t]["saving_median_s"] <= 0
           or x[t]["saving_mean_s"] <= 0]
    L += ["", "Where the saving is negative (median or mean per change at or below zero): " +
          ("; ".join(f"{p} {'ValueRTS' if t == 'valuerts' else 'testmon'}" for p, t in neg) if neg else "none") + ".",
          "Items with a negative saving (the tool's end-to-end time above the full suite's) are counted per project in "
          "the table.", ""]
    open(os.path.join(outd, "BREAKEVEN_1225.md"), "w").write("\n".join(L) + "\n")
    print(json.dumps({"check": ok, "summary": summary}, default=str))
    for p, x in res.items():
        print(p, {t: (round(x[t]["saving_median_s"], 1), x[t]["breakeven_median"] and round(x[t]["breakeven_median"], 1),
                      x[t]["breakeven_mean"] and round(x[t]["breakeven_mean"], 1)) for t in ("valuerts", "testmon")})


if __name__ == "__main__":
    main()
