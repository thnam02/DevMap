"""v26_report.py (user, 2026-12-16): Track E's results beside v2.5.1's, three columns per benchmark: v2.5.1 (the stored
rows), v2.6.0 (the default set as released) and v2.6.0 + order-in-file (F2's optional mode). Reads only: the v2.5.1
rows and Track E's rows (v26_rerun.py); writes results/V26_RESULTS.md and results/v26/results.json.

Pairing: a v2.5.1 row is compared only when both of its Track E rows exist (same id); the v2.5.1 rows still without
Track E rows are counted apart, so every column covers the same rows.
Counted rows, as the v2.5.1 reports count them: B1 and held-out every ok row's scenarios S and F (those with a
ValueRTS entry and no timeout); B1b the counted instances (inclusion.included), scenario R; B3 the counted cases
(reproduced, inclusion.included), scenario A.
Scoring: missed_visible (the visible rule, visible.py) is the main scoring; the original rule (missed) is beside it.
A scenario row (B3: a case) is complete when no confirmed failure is missed.
Per column: scenario rows, rows with a miss, missed failing tests, full-suite selections, mean and median share of
test time. Track E's check (every switch off on the tagged src against the stored v2.5.1 entry) is reported first.

  v26_report.py            -> results/V26_RESULTS.md, results/v26/results.json
Test mode: V26E_TEST_OUT=<dir> reads Track E's rows there and writes the report there."""
from __future__ import annotations

import collections
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v26_rerun as E  # noqa: E402

RES = E.RES
OUT_MD = os.path.join(E.TEST_OUT or RES, "V26_RESULTS.md")
OUT_JSON = os.path.join(E.TEST_OUT or os.path.join(RES, "v26"), "results.json")
COLS = [("v2.5.1", None), ("v2.6.0", "rerun-v2.6.0"), ("v2.6.0 + order-in-file", "rerun-v2.6.0-orderinfile")]
BENCHES = [("b1", "B1 (development projects)"), ("heldout", "Held-out"), ("b1b", "B1b"), ("b3", "B3")]


def _scs(bench, r):
    if bench == "b1b":
        return ["R"]
    if bench == "b3":
        return ["A"]
    return [sc for sc in ("S", "F") if isinstance(r.get(sc), dict) and not r[sc].get("timeout")
            and "proviso" in (r[sc].get("tools") or {})]


def _counted(bench, r):
    if bench == "b1b":
        return bool((r.get("inclusion") or {}).get("included"))
    if bench == "b3":
        return bool(r.get("reproduced")) and bool((r.get("inclusion") or {}).get("included", True))
    return True


def sources():
    """{bench: {project: {id: v2.5.1 row}}}"""
    import abl251 as A
    out = collections.defaultdict(dict)
    for p in A.B1_ORDER:
        out["b1"][p] = dict(A.v251_rows(p))
    hb = os.path.join(RES, "heldout", "b1")
    for p in sorted(os.listdir(hb)):
        if os.path.isdir(os.path.join(hb, p)) and p != "check":
            out["heldout"][p] = {k: r for k, (_, r) in E.heldout_rows(p).items()}
    for k, (_, r) in E.b1b_rows().items():
        out["b1b"].setdefault(r["repo"], {})[k] = r
    for k, (_, r) in E.b3_rows().items():
        out["b3"].setdefault(r["repo"], {})[k] = r
    return out


def reruns(bench, proj, d):
    p = os.path.join(E.rows_dir(bench, proj if bench in ("b1", "heldout") else None, d), "rows.jsonl")
    rows = {r["id"]: r for r in E.V.rows_of([p])}
    if bench in ("b1b", "b3"):
        rows = {k: r for k, r in rows.items() if r.get("repo") == proj}
    return rows


def stats(entries):
    ts = [e.get("time_share", 0) for e in entries]
    return {"rows": len(entries),
            "miss_rows": sum(1 for e in entries if e.get("missed_visible")),
            "missed_tests": sum(len(e.get("missed_visible") or []) for e in entries),
            "miss_rows_original": sum(1 for e in entries if e.get("missed")),
            "missed_tests_original": sum(len(e.get("missed") or []) for e in entries),
            "full_suite": sum(1 for e in entries if e.get("full")),
            "mean": statistics.mean(ts) if ts else None, "median": statistics.median(ts) if ts else None}


def pct(v):
    return "–" if v is None else f"{100 * v:.1f}"


def collect():
    src = sources()
    data, pooled = {}, {}
    for bench, _ in BENCHES:
        data[bench] = {}
        allents = {name: [] for name, _ in COLS}
        for proj, old in sorted(src.get(bench, {}).items()):
            new = {name: reruns(bench, proj, d) for name, d in COLS if d}
            both = sorted(i for i in old if all(i in new[n] for n in new))   # every Track E row, counted or not
            ids = [i for i in both if _counted(bench, old[i])]
            left = sorted(i for i, r in old.items() if _counted(bench, r) and i not in ids)
            per = {}
            for name, d in COLS:
                ents = []
                for i in ids:
                    r = old[i] if d is None else new[name][i]
                    ents += [r[sc]["tools"]["proviso"] for sc in _scs(bench, old[i])]
                per[name] = stats(ents)
                allents[name] += ents
            # (user, 2026-12-18) rows on a re-recorded instance map are not comparable with their stored entry
            chk = [(i, sc, c) for i in both if not new["v2.6.0"][i].get("map_rerecorded")
                   for sc, c in ((new["v2.6.0"][i].get("rerun") or {}).get("check") or {}).items()]
            dunders = collections.defaultdict(set)
            order_rows = 0
            for i in ids:
                for sc in _scs(bench, old[i]):
                    for k, f in ((new["v2.6.0"][i][sc].get("rerun_why") or {}).get("dunders_untracked") or {}).items():
                        dunders[(k, f)].add(f"{i[:12]} {sc}")
                    if (new["v2.6.0 + order-in-file"][i][sc].get("rerun_why") or {}).get("order_in_file"):
                        order_rows += 1
            # (user, 2026-12-18) B3 rows on a re-recorded instance map: the stored v2.5.1 entry, the every-switch-off
            # entry on the same re-recorded map (Track E's check run) and v2.6.0, side by side, flagged
            rerec = []
            for i in both:
                n6 = new["v2.6.0"][i]
                if n6.get("map_rerecorded"):
                    for sc in _scs(bench, old[i]):
                        o, f, v = old[i][sc]["tools"]["proviso"], n6[sc].get("rerun_off_entry") or {}, n6[sc]["tools"]["proviso"]
                        rerec.append({"id": i, "sc": sc, "counted": i in ids,
                                      **{k: {"selected": e.get("selected"), "full": bool(e.get("full")),
                                             "time_share": e.get("time_share"), "missed_visible": len(e.get("missed_visible") or []),
                                             "missed": len(e.get("missed") or [])} for k, e in (("v2.5.1 stored", o), ("off, same map", f), ("v2.6.0", v))}})
            data[bench][proj] = {"cols": per, "paired": len(ids), "without_rerun": len(left), "map_rerecorded": rerec,
                                 "check_rows": len(chk), "check_equal": sum(1 for _, _, c in chk if c.get("equal")),
                                 "check_differs": [(i[:12], sc, c.get("differs"), c.get("raw_equal"))
                                                   for i, sc, c in chk if not c.get("equal")][:20],
                                 "dunders_untracked": {f"{k} ({f})": sorted(v) for (k, f), v in dunders.items()},
                                 "order_in_file_rows": order_rows}
        pooled[bench] = {name: stats(e) for name, e in allents.items()}
    return data, pooled


def write():
    data, pooled = collect()
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    L = ["# v2.6.0 beside v2.5.1 (Track E)", "",
         "**Scoring rule: missed_visible (the visible rule) is the main scoring; the original rule (missed) is beside "
         "it.**", "",
         f"Written {now} by `research/v2/v26_report.py` from the v2.5.1 rows and Track E's rows (`v26_rerun.py`: "
         "ValueRTS's selection redone on the stored maps with the tagged src; no test run, no recording). Columns: "
         "v2.5.1; v2.6.0 (the default set as released); v2.6.0 + order-in-file (F2's optional mode, off by default). "
         "Every column covers the same rows: a v2.5.1 row is compared only when both of its Track E rows exist.", ""]
    L += ["## Check: every switch off on the tagged src gives the stored v2.5.1 entry", ""]
    for bench, title in BENCHES:
        d = data.get(bench) or {}
        n, eq = sum(v["check_rows"] for v in d.values()), sum(v["check_equal"] for v in d.values())
        left = sum(v["without_rerun"] for v in d.values())
        nc = sum(len(v.get("map_rerecorded", [])) for v in d.values())
        L.append(f"- **{title}:** {eq} of {n} scenario rows equal (every comparable Track E row, counted or not)"
                 + (f"; {nc} not comparable (instance map re-recorded 12-14/15, flagged below)" if nc else "")
                 + (f"; {left} counted v2.5.1 rows without Track E rows yet" if left else ""))
        for p, v in d.items():
            for i, sc, diff, raw_eq in v["check_differs"]:
                L.append(f"  - {p} {i} {sc}: raw selection {'equal' if raw_eq else 'differs' if raw_eq is False else 'not stored'}"
                         f"; {json.dumps(diff)}")
    for bench, title in BENCHES:
        d = data.get(bench) or {}
        if not d:
            continue
        L += ["", f"## {title}", "",
              "Per project: rows with a visible miss (missed tests), original rule beside in brackets; mean (median) "
              "share of test time, %.", "",
              "| Project | Rows | " + " | ".join(f"{c}: misses" for c, _ in COLS) + " | "
              + " | ".join(f"{c}: time" for c, _ in COLS) + " |",
              "|---|---|" + "---|" * (2 * len(COLS))]
        for p, v in d.items():
            cols = v["cols"]
            if not cols["v2.5.1"]["rows"]:
                continue
            L.append(f"| {p}{' (flagged rows ‡)' if v.get('map_rerecorded') else ''} | {cols['v2.5.1']['rows']} | "
                     + " | ".join(f"{cols[c]['miss_rows']} ({cols[c]['missed_tests']}) [{cols[c]['miss_rows_original']}]"
                                  for c, _ in COLS) + " | "
                     + " | ".join(f"{pct(cols[c]['mean'])} ({pct(cols[c]['median'])})" for c, _ in COLS) + " |")
        tot = pooled[bench]
        L.append(f"| **all** | {tot['v2.5.1']['rows']} | "
                 + " | ".join(f"{tot[c]['miss_rows']} ({tot[c]['missed_tests']}) [{tot[c]['miss_rows_original']}]"
                              for c, _ in COLS) + " | "
                 + " | ".join(f"{pct(tot[c]['mean'])} ({pct(tot[c]['median'])})" for c, _ in COLS) + " |")
        L.append("")
        L.append("Pooled over the rows of every project: " + "; ".join(
            f"{c}: complete {tot[c]['rows'] - tot[c]['miss_rows']} of {tot[c]['rows']}, full suite {tot[c]['full_suite']}"
            for c, _ in COLS) + ".")
        orders = sum(v["order_in_file_rows"] for v in d.values())
        L.append(f"Order-in-file added tests on {orders} scenario rows.")
        rr = [e for v in d.values() for e in v.get("map_rerecorded", [])]
        if rr:
            L += ["", f"**‡ Flagged: {len(rr)} rows ({sum(1 for e in rr if e['counted'])} counted, in the table above) whose "
                  "instance map was recorded again on 12-14/15.** The stored v2.5.1 row was selected with a map that no "
                  "longer exists, so a v2.5.1 against v2.6.0 difference on them mixes the code change with the map "
                  "change. Beside the stored row: every switch off on the same re-recorded map (Track E's check run); "
                  "v2.6.0 against that column is the code change alone (user, 2026-12-18).", "",
                  "| Row | Counted | v2.5.1 stored: selected, visible misses | off, same map | v2.6.0 |", "|---|---|---|---|---|"]
            for e in rr:
                L.append(f"| {e['id'][:60]} | {'yes' if e['counted'] else 'no'} | " + " | ".join(
                    f"{'full suite' if e[k]['full'] else e[k]['selected']}, {e[k]['missed_visible']} [{e[k]['missed']}]"
                    for k in ("v2.5.1 stored", "off, same map", "v2.6.0")) + " |")
    L += ["", "## F3: dunders not compared because their value comes from a file git does not track (v2.6.0)", ""]
    any_d = False
    for bench, title in BENCHES:
        for p, v in (data.get(bench) or {}).items():
            for k, rows in sorted(v["dunders_untracked"].items()):
                L.append(f"- {title}, {p}: `{k}` on {len(rows)} scenario rows")
                any_d = True
    if not any_d:
        L.append("None.")
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    json.dump({"written": now, "benches": data, "pooled": pooled}, open(OUT_JSON + ".new", "w"), indent=1, default=str)
    os.replace(OUT_JSON + ".new", OUT_JSON)
    open(OUT_MD + ".new", "w").write("\n".join(L) + "\n")
    os.replace(OUT_MD + ".new", OUT_MD)
    print("written", OUT_MD)


if __name__ == "__main__":
    write()
