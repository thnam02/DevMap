"""(user, 2026-12-17) Audit part 2, the run plan, fixed before any part 2 run.

Rules (user, 2026-12-17):
  - one pass: the baseline tools (traditional, testmon, NameRTS, EkstaP, TDAD, run-all) run once per case; ValueRTS runs
    as v2.5.1 and as v2.6.0 in the same pass (each its own recording and selection, on the same checkout and runs);
  - sympy: for each benchmark that has sympy cases, the first 3 sympy cases in sample order (results/audit/sample.json)
    are kept and the rest dropped (reason: sympy cases take most of the run time); every non-sympy case stays;
  - an entry from a later re-run whose selection is not stored (the 133 of part 3) is checked only if a kept case covers
    it; the plan lists which;
  - every rerun stores its selections (the harness's selection side file, one per scenario and tool version);
  - it runs only after Track E and Track F, and nothing here goes ahead of the fix-round queues.

Time estimate, from the stored rows of the kept cases (estimates, not commitments; part of the stored times were measured
on contended slices):
  baseline   the row's `secs` (B3: plus `instance_setup_s` once per instance), the stored run of every tool;
  v2.6.0     ValueRTS's own part again: `record_s` plus the cold selection time of each scenario (`selection_cold_s`,
             else `selection_s`); B3 counts `record_s` once per instance;
  wall clock longest-first onto 3 workers (the sample runs as one queue of cases).

  python3 research/v2/audit_sample_plan.py [OUT_JSON]   (default results/audit/sample_plan.json)
"""
import collections
import json
import os
import sys

V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
import audit_rescore as A  # noqa: E402
import audit_unscored as U  # noqa: E402

RES = A.RES
KEEP_SYMPY = 3
WORKERS = 3
REASON = ("dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for "
          "each benchmark; sympy cases take most of the run time")


def is_sympy(b, cid):
    return cid.startswith("sympy/") if b == "B1" else cid.startswith("sympy__sympy-")


def rows():
    """{bench: {case id as in sample.json: row}} over the stored rows (last row wins)."""
    b1 = {f"{p}/{i}": r for p in A.B1_PROJECTS for i, r in A.last_rows(A.rows_files(os.path.join(RES, "b1", p))).items()}
    hd = os.path.join(RES, "heldout", "b1")
    b1h = {f"{p}/{i}": r for p in sorted(os.listdir(hd)) if os.path.isdir(os.path.join(hd, p))
           for i, r in A.last_rows(A.rows_files(os.path.join(hd, p))).items()}
    b1b = A.last_rows(A.rows_files(os.path.join(RES, "b1b")))
    b3 = {k: v for k, v in A.last_rows(A.rows_files(os.path.join(RES, "b3"))).items() if v.get("b3_format") == 2}
    return {"B1": b1, "B1-H": b1h, "B1b": b1b, "B3": b3}


def rerun_entries():
    """The counted entries from a later re-run whose selection is not stored (part 3's 133), as
    (bench, case id as in sample.json, scenario, tool, marker)."""
    out = []
    for p in A.B1_PROJECTS:
        for bench, rs in (("B1", A.last_rows(A.rows_files(os.path.join(RES, "b1", p)))),
                          ("B1 v2.5.1 redo", A.last_rows([os.path.join(RES, "b1", p, "valuerts-v2.5.1", "rows.jsonl")]))):
            for cid, r in rs.items():
                if r.get("status") != "ok":
                    continue
                for scn in ("S", "F"):
                    sc = r.get(scn)
                    if sc and not sc.get("timeout"):
                        for t, e in (sc.get("tools") or {}).items():
                            why = U.reason(sc, t, e) if A.stored_counted(e) else None
                            if why and why.startswith("entry from a later re-run"):
                                out.append((bench, f"{p}/{cid}", scn, t, why))
    main = A.last_rows(A.rows_files(os.path.join(RES, "b1b")))
    inc = {k: bool((v.get("inclusion") or {}).get("included")) for k, v in main.items()}
    for bench, rs in (("B1b", main), ("B1b v2.5.1 redo", A.last_rows([os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")]))):
        for cid, r in rs.items():
            if r.get("status") != "ok" or cid in A.NOT_RUNNABLE or "tools" not in (r.get("R") or {}):
                continue
            if bench == "B1b" and not inc.get(cid):
                continue
            sc = r["R"]
            for t, e in (sc.get("tools") or {}).items():
                why = U.reason(sc, t, e) if A.stored_counted(e) else None
                if why and why.startswith("entry from a later re-run"):
                    out.append((bench, cid, "R", t, why))
    return out


def sel_s(sc):
    pv = ((sc or {}).get("tools") or {}).get("proviso") or {}
    v = pv.get("selection_cold_s", pv.get("selection_s"))
    return v if isinstance(v, (int, float)) and v > 0 else 0.0


def lpt(jobs, n):
    load = [0.0] * n
    for j in sorted(jobs, reverse=True):
        load[load.index(min(load))] += j
    return max(load) if load else 0.0


def main():
    out_p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, "audit", "sample_plan.json")
    S = json.load(open(os.path.join(RES, "audit", "sample.json")))
    R = rows()
    kept, dropped = {}, {}
    for b, ids in S["sample"].items():
        sym = [x for x in ids if is_sympy(b, x)]
        drop = set(sym[KEEP_SYMPY:])
        kept[b] = [x for x in ids if x not in drop]
        dropped[b] = [x for x in ids if x in drop]
    # the re-run entries the kept cases cover (B1 and B1b also cover their v2.5.1 redo rows of the same case)
    rer = rerun_entries()
    keep_set = {(("B1b" if b.startswith("B1b") else "B1"), c) for b, c, *_ in rer} & \
        {(b, c) for b in ("B1", "B1b") for c in kept[b]}
    covered = [{"bench": b, "id": c, "scenario": s, "tool": t, "why": w} for b, c, s, t, w in rer
               if (("B1b" if b.startswith("B1b") else "B1"), c) in keep_set]
    # estimate
    est, cases = {}, {}
    for b, ids in kept.items():
        base, v26, jobs, seen_inst = 0.0, 0.0, [], set()
        for cid in ids:
            r = R[b].get(cid) or {}
            t0 = float(r.get("secs") or 0)
            t1 = sum(sel_s(r.get(sc)) for sc in ("S", "F", "R", "A"))
            if b == "B3":
                inst = cid.split("::")[0]
                if inst not in seen_inst:
                    seen_inst.add(inst)
                    t0 += float(r.get("instance_setup_s") or 0)
                    t1 += float(r.get("record_s") or 0)
            else:
                t1 += float(r.get("record_s") or 0)
            base += t0
            v26 += t1
            jobs.append(t0 + t1)
            cases[f"{b} {cid}"] = {"baseline_s": round(t0), "v260_extra_s": round(t1), "sympy": is_sympy(b, cid)}
        est[b] = {"cases": len(ids), "baseline_h": round(base / 3600, 1), "v260_extra_h": round(v26 / 3600, 1),
                  "serial_h": round((base + v26) / 3600, 1),
                  "sympy_serial_h": round(sum(v["baseline_s"] + v["v260_extra_s"] for k, v in cases.items()
                                              if k.startswith(b + " ") and v["sympy"]) / 3600, 1)}
    alljobs = [v["baseline_s"] + v["v260_extra_s"] for v in cases.values()]
    total = {"cases": sum(len(v) for v in kept.values()), "serial_h": round(sum(alljobs) / 3600, 1),
             "wall_h_3_workers": round(lpt(alljobs, WORKERS) / 3600, 1),
             "longest_case_h": round(max(alljobs) / 3600, 1)}
    res = {"rules": __doc__.split("Time estimate")[0].strip(), "store_selections": True,
           "kept": kept, "dropped": {b: [{"id": x, "reason": REASON} for x in v] for b, v in dropped.items()},
           "rerun_entries_total": len(rer), "rerun_entries_covered": covered,
           "estimate": {"per_benchmark": est, "total": total, "per_case": cases}}
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    json.dump(res, open(out_p, "w"), indent=1)
    print(json.dumps({"kept": {b: len(v) for b, v in kept.items()}, "dropped": dropped,
                      "rerun_entries_total": len(rer), "covered": covered, "estimate": est, "total": total}, indent=1))


if __name__ == "__main__":
    main()
