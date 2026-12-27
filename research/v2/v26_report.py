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
  v26_report.py classes    the differing check rows outside classes (a)-(c); exit 5 if any (user, 2026-12-19)
Test mode: V26E_TEST_OUT=<dir> reads Track E's rows there and writes the report there."""
from __future__ import annotations

import collections
import json
import os
import re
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


# (user, 2026-12-19) every differing check row gets a class; Track F starts when every one is in (a), (b) or (c) and
# no verdict changed (lanes/trackf_gate.sh, through `v26_report.py classes`):
#   (a) the selection is identical after the tree-path rename (v26_rerun.retree's: a stored redo tree trees/vo* -> the
#       plain run's worker tree);
#   (b) the selection is identical, another field differs;
#   (c) the selection differs by at most 1% of the universe, with the same verdict under both rules.
# Verdict: whether the row misses a confirmed failure (missed_visible, and missed under the original rule).
CLASS_TEXT = {"a": "(a) identical after the tree-path rename", "b": "(b) identical selection, another field differs",
              "c": "(c) selection differs by at most 1% of the universe, same verdict under both rules",
              "outside": "outside (a)-(c)"}


def _verdict_changed(diff):
    out = []
    for k in ("missed_visible", "missed"):
        if k in (diff or {}):
            n, o = diff[k]
            if bool(n) != bool(o):
                out.append(f"{k}: {o} -> {n} tests")
    return out


def classify(old_sc, new_sc, c):
    """(class, detail) for one differing check (Track E row's scenario, its v2.5.1 row's scenario)."""
    import pipeline as PL
    diff = c.get("differs") or {}
    vch = _verdict_changed(diff)
    if c.get("raw_equal") is True:
        return ("outside" if vch else "b"), "; ".join(vch) or ", ".join(f"{k} {v[1]} -> {v[0]}" for k, v in diff.items())
    if c.get("raw_equal") is None:
        return "outside", "the stored raw selection was not kept"
    sf = (new_sc.get("selections_rerun") or {}).get("file")
    side = E.V.jl(os.path.join(PL.BASE_WORK, sf)) if sf else None
    new = None if side is None else side.get("check", "missing")
    old = E.stored_raw((old_sc.get("selections") or {}).get("file") or (new_sc.get("selections") or {}).get("file"))
    if side is None or new == "missing" or old == "missing":
        return "outside", "a selection file is missing"
    if new is None or old is None:
        return "outside", f"full suite on one side only (v2.6.0 check {'full' if new is None else len(new)}, stored {'full' if old is None else len(old)})"
    tree_rx = re.compile(re.escape(os.path.abspath(PL.BASE_WORK)) + r"/[^/\s\[\]]+/trees/[^/\s\[\]]+")
    vo_rx = re.compile(re.escape(os.path.abspath(PL.BASE_WORK)) + r"/[^/\s\[\]]+/trees/vo[^/\s\[\]]*")
    ups = collections.Counter(m.group(0) for n in new for m in tree_rx.finditer(n) if "/trees/vo" not in m.group(0))
    if ups:
        up = ups.most_common(1)[0][0]
        old_r = sorted(vo_rx.sub(up, n) for n in old)
        if old_r == sorted(new):
            return ("outside" if vch else "a"), "; ".join(vch) or f"{len(new)} tests; stored ids renamed from trees/vo* to {'/'.join(up.split('/')[-3:])}"
        old = old_r
    sd = set(old) ^ set(new)
    u = c.get("universe") or 0
    frac = len(sd) / u if u else 1.0
    det = (f"{len(set(new) - set(old))} added, {len(set(old) - set(new))} dropped of universe {u} ({100 * frac:.2f}%)"
           + (f"; {'; '.join(vch)}" if vch else ""))
    if frac <= 0.01 and not vch:
        return "c", det
    return "outside", det


def check_rows(data):
    out = []
    for bench, _ in BENCHES:
        for p, v in (data.get(bench) or {}).items():
            out += [dict(x, bench=bench, project=p) for x in v.get("check_list", [])]
    return out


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
            clist = []
            for i in both:
                n6 = new["v2.6.0"][i]
                for sc, c in ((n6.get("rerun") or {}).get("check") or {}).items():
                    if c.get("equal"):
                        continue
                    k, det = classify(old[i].get(sc) or {}, n6.get(sc) or {}, c)
                    clist.append({"id": i, "sc": sc, "class": k, "detail": det, "counted": i in ids,
                                  "map_rerecorded": bool(n6.get("map_rerecorded")),
                                  "verdict_changed": bool(_verdict_changed(c.get("differs")))})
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
                                 "order_in_file_rows": order_rows, "check_list": clist}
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

    cr = check_rows(data)
    cn = collections.Counter(x["class"] for x in cr)
    L += ["", f"Every differing check row with its class (user, 2026-12-19; {len(cr)} rows: "
          + ", ".join(f"{k} {cn[k]}" for k in ("a", "b", "c", "outside")) + f"; verdict changed on "
          f"{sum(x['verdict_changed'] for x in cr)}). Track F starts when every row is in (a), (b) or (c) and no "
          "verdict changed; otherwise it is held for the user. Rows on a re-recorded B3 map (‡) are classified too.", ""]
    for k in ("a", "b", "c", "outside"):
        L.append(f"- {CLASS_TEXT[k]}")
    if cr:
        L += ["", "| Bench | Project | Row | Scenario | Class | Detail |", "|---|---|---|---|---|---|"]
        for x in cr:
            rid = x["id"][:12] if x["bench"] in ("b1", "heldout") else x["id"]
            L.append(f"| {x['bench']} | {x['project']} | {rid}{' ‡' if x['map_rerecorded'] else ''} | {x['sc']} | "
                     f"{x['class']} | {x['detail']} |")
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
            f"{c}: complete {tot[c]['rows'] - tot[c]['miss_rows']} of {tot[c]['rows']} "
            f"[original rule {tot[c]['rows'] - tot[c]['miss_rows_original']}], full suite {tot[c]['full_suite']}"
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


def classes():
    """`v26_report.py classes`: one line per differing check row outside (a)-(c) or with a changed verdict, then
    `differing N, outside K, verdict changed V`; exit 0 when K = V = 0, else 5 (lanes/trackf_gate.sh)."""
    data, _ = collect()
    cr = check_rows(data)
    bad = [x for x in cr if x["class"] == "outside" or x["verdict_changed"]]
    for x in bad:
        print(f"  {x['bench']} {x['project']} {x['id']} {x['sc']}: {x['class']}; {x['detail']}")
    print(f"differing {len(cr)}, outside {sum(x['class'] == 'outside' for x in cr)}, verdict changed "
          f"{sum(x['verdict_changed'] for x in cr)}; " + ", ".join(
              f"{k} {sum(x['class'] == k for x in cr)}" for k in ("a", "b", "c")))
    return 0 if not bad else 5


if __name__ == "__main__":
    if sys.argv[1:] == ["classes"]:
        sys.exit(classes())
    write()
