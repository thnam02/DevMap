"""(user, 2026-12-17) Audit follow-up 3: the entries audit part 3 could not re-score, per benchmark, project and tool,
and per counted breaking scenario-pair of ValueRTS, testmon and NameRTS; the counted ones with a miss, and whether their
selection could be regenerated from what is stored without running a test.

Read-only. Walks the same counted entries in the same order as audit_rescore.py and applies its reasons for not
re-scoring (it imports audit_rescore for that), without rebuilding universes: part 3 found no entry whose universe could
not be rebuilt, so the reasons depend only on the row, its selection side file and the tool entry. The totals are checked
against results/audit/part3.json; rows written after part 3 ran (B1b sympy) are shown apart.

For each not re-scorable counted entry with a miss (visible rule) of ValueRTS, testmon or NameRTS, the pair's work folder
is checked for what a regeneration would need: ValueRTS the coverage map (covmap.json), testmon its database
(testmondata; its selection is a collection-only pytest run, `pytest --co --testmon`, pipeline.testmon_select), NameRTS
its cache (nr-cache). The time is the tool's stored `selection_s` for that entry plus a tree checkout per pair
(CHECKOUT_S), a lower bound for a serial run.

  python3 research/v2/audit_unscored.py [OUT_JSON]   (default results/audit/unscored.json)
"""
import collections
import json
import os
import sys

V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
import audit_rescore as A  # noqa: E402  (the audit's own part 3 script: its reasons, not the harness's)

RES, W = A.RES, A.W
MAIN = {"proviso": "ValueRTS", "proviso-v2.3.2": "ValueRTS", "testmon": "testmon", "namerts": "NameRTS"}
NEED = {"ValueRTS": ["covmap.json"], "testmon": ["testmondata"], "NameRTS": ["nr-cache"]}
CHECKOUT_S = 15


def reason(sc, t, e):
    """audit_rescore.rescore's reason for not re-scoring entry e of tool t, or None (re-scorable)."""
    sref = sc.get("selections") or {}
    if not sref.get("file"):
        return "no stored selection side file (older row)"
    raw = A.jload(os.path.join(W, sref["file"]))
    if not isinstance(raw, dict):
        return "selection side file missing or unreadable"
    rs = sc.get("rescore_status") if isinstance(sc.get("rescore_status"), dict) else {}
    if str(rs.get(t, "")).startswith("not re-scored"):
        return "stored numbers kept from the earlier scoring (rescore_status: not re-scored)"
    mark = A.rerun_marker(t, e, rs)
    if isinstance(e, dict) and isinstance(e.get("selection_raw"), list):
        return None
    if mark:
        return "entry from a later re-run whose selection is not stored (" + mark + ")"
    if t != "run_all" and t not in raw:
        return "tool not in the side file"
    return None


def pair_dir(bench, project, r):
    if bench.startswith("B1b"):
        return os.path.join(W, f"b1b-{r['repo']}", "b1b", r["id"])
    if bench == "B1-H":
        return os.path.join(W, "heldout", project, "b1", r["id"][:12])
    return os.path.join(W, project, "b1", r["id"][:12])


def entries():
    """Every counted entry (audit part 3's walk), with its reason for not being re-scorable (None if it is)."""
    ents = []

    def walk(bench, project, r, scn, sc, included=True, b3sum=None, session=False):
        tools = {t: e for t, e in (sc.get("tools") or {}).items()
                 if (A.stored_counted(e) if b3sum is None else t in b3sum)}
        for t, e in tools.items():
            why = reason(sc, t, e)
            if why == "tool not in the side file" and session and "no collection output" in str((e or {}).get("error") or ""):
                why = None
            mv = (e or {}).get("missed_visible", (e or {}).get("missed")) or []
            ents.append({"bench": bench, "project": project, "id": r["id"] if bench.startswith(("B1b", "B3")) else r["id"][:12],
                         "scenario": scn, "tool": t, "why": why, "included": included,
                         "breaking": bool(sc.get("failing")), "miss_visible": len(mv), "miss": len((e or {}).get("missed") or []),
                         "selection_s": (e or {}).get("selection_s"), "format": r.get("format"),
                         "late": bench.startswith("B1b") and r.get("repo") == "sympy__sympy" and str(r.get("format", "")).endswith("2.5.1"),
                         "_r": r})

    for p in A.B1_PROJECTS:
        for bench, rows in (("B1", A.last_rows(A.rows_files(os.path.join(RES, "b1", p)))),
                            ("B1 v2.5.1 redo", A.last_rows([os.path.join(RES, "b1", p, "valuerts-v2.5.1", "rows.jsonl")]))):
            for cid, r in rows.items():
                if r.get("status") != "ok":
                    continue
                for scn in ("S", "F"):
                    sc = r.get(scn)
                    if sc and not sc.get("timeout"):
                        walk(bench, p, r, scn, sc)
    for p in sorted(os.listdir(os.path.join(RES, "heldout", "b1"))):
        d = os.path.join(RES, "heldout", "b1", p)
        if os.path.isdir(d):
            for cid, r in A.last_rows(A.rows_files(d)).items():
                if r.get("status") == "ok":
                    for scn in ("S", "F"):
                        sc = r.get(scn)
                        if sc and not sc.get("timeout"):
                            walk("B1-H", p, r, scn, sc)
    main_b1b = A.last_rows(A.rows_files(os.path.join(RES, "b1b")))
    inc = {k: bool((v.get("inclusion") or {}).get("included")) for k, v in main_b1b.items()}
    for bench, rows in (("B1b", main_b1b),
                        ("B1b v2.5.1 redo", A.last_rows([os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")]))):
        for cid, r in rows.items():
            if r.get("status") != "ok" or cid in A.NOT_RUNNABLE or "tools" not in (r.get("R") or {}):
                continue
            if bench == "B1b" and not inc.get(cid):
                continue
            walk(bench, r["repo"], r, "R", r["R"], included=inc.get(cid, False))
    for cid, r in A.last_rows(A.rows_files(os.path.join(RES, "b3"))).items():
        if r.get("b3_format") != 2 or r.get("status") != "ok" or not r.get("reproduced") or not (r.get("inclusion") or {}).get("included"):
            continue
        walk("B3", r["repo"], r, "A", r.get("A") or {}, b3sum=r.get("b3") or {}, session=r.get("collect_failure") == "session")

    return ents


def has_miss(x):
    """A miss under either rule (the visible rule or the original), as the 59-entry list counts it."""
    return bool(x["miss_visible"] or x["miss"])


def main():
    out_p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, "audit", "unscored.json")
    p3 = A.jload(os.path.join(RES, "audit", "part3.json"))
    ents = entries()

    # check against part 3 (rows written after it ran are shown apart)
    mine = collections.Counter((x["bench"], x["tool"], "not re-scored: " + x["why"]) for x in ents if x["why"] and not x["late"])
    theirs = collections.Counter({(c["bench"], c["tool"], c["outcome"]): c["n"] for c in (p3 or {}).get("counts", [])
                                  if c["outcome"].startswith("not")})
    check = {"part3_total": sum(theirs.values()), "this_total_without_late_rows": sum(mine.values()),
             "late_rows_not_rescorable": sum(1 for x in ents if x["why"] and x["late"]),
             "differences": [{"bench": k[0], "tool": k[1], "reason": k[2], "part3": theirs.get(k, 0), "here": mine.get(k, 0)}
                             for k in sorted(set(mine) | set(theirs)) if mine.get(k, 0) != theirs.get(k, 0)]}

    by_bpt = collections.Counter((x["bench"], x["project"], x["tool"], x["why"]) for x in ents if x["why"])
    # counted breaking scenario-pairs of ValueRTS, testmon, NameRTS (B1 and B1b; B1b redo: included instances only, A4)
    q = collections.defaultdict(lambda: {"pairs": 0, "pairs_rescorable": 0, "units": set(), "units_not": set()})
    miss_list = []
    for x in ents:
        lab = MAIN.get(x["tool"])
        if not lab or not x["breaking"] or x["bench"] in ("B1-H", "B3"):
            continue
        if x["bench"] == "B1b v2.5.1 redo" and not x["included"]:
            continue
        k = (x["bench"], lab, x["tool"])
        q[k]["pairs"] += 1
        q[k]["pairs_rescorable"] += x["why"] is None
        q[k]["units"].add((x["project"], x["id"]))
        if x["why"]:
            q[k]["units_not"].add((x["project"], x["id"]))
            if x["miss_visible"] or x["miss"]:
                d = pair_dir(x["bench"], x["project"], x["_r"])
                have = {f: os.path.exists(os.path.join(d, f)) for f in NEED[lab]}
                miss_list.append({k2: x[k2] for k2 in ("bench", "project", "id", "scenario", "tool", "why", "miss_visible",
                                                       "miss", "selection_s", "format")}
                                 | {"pair_dir": os.path.relpath(d, W), "stored": have, "late": x["late"]})
    regen = collections.defaultdict(lambda: {"entries": 0, "inputs_kept": 0, "selection_s": 0.0, "pairs": set()})
    for m in miss_list:
        g = regen[MAIN[m["tool"]]]
        g["entries"] += 1
        if all(m["stored"].values()):
            g["inputs_kept"] += 1
            g["selection_s"] += m["selection_s"] or 0
            g["pairs"].add((m["bench"], m["project"], m["id"]))
    # (user, 2026-12-17, decision 3b) the same entries split by whether the counted entry has a miss
    split = collections.defaultdict(lambda: [0, 0])
    for x in ents:
        if x["why"]:
            split[(x["bench"], x["project"], x["tool"])][0 if has_miss(x) else 1] += 1
    out = {"check": check,
           "by_bench_project_tool": [{"bench": b, "project": p, "tool": t, "reason": w, "n": n}
                                     for (b, p, t, w), n in sorted(by_bpt.items())],
           "by_bench_project_tool_miss": [{"bench": b, "project": p, "tool": t, "with_miss": v[0], "without_miss": v[1]}
                                          for (b, p, t), v in sorted(split.items())],
           "counted_breaking": [{"bench": k[0], "tool": k[1], "key": k[2], "pairs": v["pairs"],
                                 "pairs_rescorable": v["pairs_rescorable"], "pairs_not": v["pairs"] - v["pairs_rescorable"],
                                 "units": len(v["units"]), "units_with_any_not_rescorable": len(v["units_not"])}
                                for k, v in sorted(q.items())],
           "missed_not_rescorable": miss_list,
           "regeneration": {k: {"entries": v["entries"], "inputs_kept": v["inputs_kept"],
                                "selection_s_sum": round(v["selection_s"]), "pairs": len(v["pairs"]),
                                "estimate_s": round(v["selection_s"] + CHECKOUT_S * len(v["pairs"]))}
                            for k, v in regen.items()}}
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    json.dump(out, open(out_p, "w"), indent=1)
    print(json.dumps(check, indent=1)[:3000])
    print(json.dumps(out["counted_breaking"], indent=0)[:6000])
    print(json.dumps(out["regeneration"], indent=1))
    print(len(miss_list), "counted entries with a miss not re-scorable")
    print(out_p)


if __name__ == "__main__":
    main()
