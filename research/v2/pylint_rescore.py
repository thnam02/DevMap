"""pylint_rescore.py (user, 2026-12-18): the pylint figure corrected, as a re-score only. The B1 pylint v2.5.1 redo rows
(results/b1/pylint/valuerts-v2.5.1/rows.jsonl) whose map was recorded in the v2.5 redo's tree (trees/vo-v2.5) counted
tests with tree-path ids as missing from the map, because the redo's rename covered only its own trees. The symmetry
check (treepath_tools.py, results/audit/treepath_tools.md) found ValueRTS and traditional affected (both select from
that map); testmon, NameRTS, EkstaP and TDAD not.

  run     every pair replayed by the redo (valuerts_only.redo_b1) in the regen root (src proviso-v2.5.1) with the
          regeneration runner's hooks (regen_run._hooks, REGEN_RESCORE): the wider rename (any <work>/<project>/trees/vo*
          path to the plain run's tree), ValueRTS's selection read from the pair's STORED selections file (no selection
          made again), traditional's from the same stored map, no other tool run; the pair's own stored map
          (abl251.map_of). Rows to results/b1/pylint/valuerts-regen-v2.5.1-pylint-rescore-20261218/rows.jsonl.
  check   each re-scored ValueRTS and traditional entry against the stored one -> results/audit/pylint_rescore.json:
          missed and missed_visible must be equal; selected, files, time_share and test_s may differ only by the
          tree-path tests the stored row counted as missing and the re-score finds in the map (selected difference ==
          those tests the tool's own selection does not hold); traditional's raw selection must equal the stored one
          after the rename. Any other difference: STOP, nothing written.
  apply   (only after a clean check) for each changed row: the stored row moved to valuerts-v2.5.1/superseded.jsonl
          with the reason; the new row (the stored row with ValueRTS's and traditional's entries and new_map_missing
          from the re-score, and `rescored_20261218` saying so) appended to rows.jsonl, where it is the counted row.
"""
import copy
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TAG = "regen-v2.5.1-pylint-rescore-20261218"
TOOLS = ("proviso", "traditional")
KEYS = ("selected", "files", "time_share", "test_s", "skipped_exec", "skipped_func")
TP = re.compile(r"/[^/\s\[\]]+/trees/[^/\s\[\]]+")
WHY = ("superseded 2026-12-18 (user): re-scored with the wider tree-path rename; the stored row counted tests with "
       "tree-path ids (its map recorded in trees/vo-v2.5) as missing from the map (pylint_rescore.py, "
       "results/audit/pylint_rescore.json); both rows kept")


def det(n):
    return TP.sub("<tree>", n)


def res():
    import b1
    b1.use("pylint")
    return b1.res()


def stored():
    out = {}
    for l in open(os.path.join(res(), "valuerts-v2.5.1", "rows.jsonl")):
        if l.strip():
            r = json.loads(l)
            out[r["id"]] = r
    return out


def map_tag(r):
    m = re.match(r"map from valuerts-(\S+)", str(r.get("record_s", "")))
    return m.group(1) if m else "v2.5.1"


def run():
    os.environ["REGEN_RESCORE"] = "1"
    os.environ["REGEN_RUN_TOOLS"] = ""
    import regen_run as RG
    import pipeline as PL
    import valuerts_only as VO
    res()
    RG._hooks("as-is")
    out = os.path.join(res(), f"valuerts-{TAG}", "rows.jsonl")
    done = {json.loads(l)["id"] for l in open(out)} if os.path.exists(out) else set()
    rows = stored()
    print(time.strftime("%H:%M:%S"), "pylint re-score:", len(rows), "rows,", len(done), "done", flush=True)
    for k, (rid, r) in enumerate(sorted(rows.items(), key=lambda x: x[1].get("rank", 0))):
        if rid in done:
            continue
        sel = next(((r.get(sc) or {}).get("selections") or {}).get("file") for sc in ("S", "F")
                   if ((r.get(sc) or {}).get("selections") or {}).get("file"))
        RG.CUR.update({"dir": os.path.dirname(sel), "which": None, "used": []})
        VO.redo_b1("pylint", TAG, ids=[rid], map_from=map_tag(r))
        print(time.strftime("%H:%M:%S"), f"[{k + 1}/{len(rows)}]", rid[:12], "map", map_tag(r), "selections from",
              sorted(set(RG.CUR["used"])), flush=True)


def edited(r, sc):
    """The test files scenario sc edits (as valuerts_only.redo_b1: S none; F the commit's changed .py test files)."""
    if sc != "F":
        return set()
    import subprocess
    import pipeline as PL
    from dc_engine import impact as I
    tree = os.path.join(PL.WORK, "trees", "b1-w0")
    names = subprocess.run(["git", "-C", tree, "diff", "--name-only", r["parent"], r["id"]],
                           capture_output=True, text=True, check=True).stdout.split()
    return {f for f in names if I._is_test_path(f) and f.endswith(".py")}


def check():
    W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
    st = stored()
    new = {}
    for l in open(os.path.join(res(), f"valuerts-{TAG}", "rows.jsonl")):
        if l.strip():
            r = json.loads(l)
            new[r["id"]] = r
    recs, stop = [], []
    for rid, r in st.items():
        n = new.get(rid)
        if n is None:
            stop.append(f"{rid[:12]}: no re-scored row")
            continue
        for sc in ("S", "F"):
            if "tools" not in (r.get(sc) or {}):
                continue
            s, ns = r[sc], n.get(sc) or {}
            gone = ({x for x in s.get("new_map_missing") or [] if "/trees/" in x}
                    - set(ns.get("new_map_missing") or []))
            other_gone = (set(s.get("new_map_missing") or []) - set(ns.get("new_map_missing") or [])) - gone
            added = set(ns.get("new_map_missing") or []) - set(s.get("new_map_missing") or [])
            sel_old = json.load(open(os.path.join(W, s["selections"]["file"])))
            sel_new = json.load(open(os.path.join(W, ns["selections"]["file"]))) if ns.get("selections") else {}
            for t in TOOLS:
                a, b = s["tools"].get(t) or {}, (ns.get("tools") or {}).get(t) or {}
                diff = {k: [a.get(k), b.get(k)] for k in KEYS if a.get(k) != b.get(k)}
                raw = sel_old.get(t)
                raw_d = None if raw is None else {det(x) for x in raw}
                # a test in a test file the scenario edits is selected under both scorings (b1.score's edited files)
                ed = edited(r, sc)
                over = sorted(x for x in gone if raw_d is not None and det(x) not in raw_d and x.split("::")[0] not in ed)
                rec = {"id": rid[:12], "sc": sc, "tool": t, "tree_path_found": len(gone), "over": len(over),
                       "stored": {k: a.get(k) for k in KEYS}, "rescored": {k: b.get(k) for k in KEYS}, "differs": diff}
                bad = []
                if "error" in b or not b:
                    bad.append("no re-scored entry")
                for k in ("missed", "missed_visible"):
                    if sorted(a.get(k) or []) != sorted(b.get(k) or []):
                        bad.append(f"{k} differs")
                if other_gone or added:
                    bad.append(f"map-missing tests other than tree-path ones changed ({len(other_gone)} gone, {len(added)} added)")
                if diff and (a.get("selected") or 0) - (b.get("selected") or 0) != len(over):
                    bad.append(f"selected {a.get('selected')} -> {b.get('selected')}, not explained by {len(over)} tests")
                if not diff and over:
                    bad.append(f"{len(over)} tree-path tests found but no change")
                if t == "traditional":
                    rn = sel_new.get(t)
                    if (raw is None) != (rn is None) or (raw is not None and {det(x) for x in raw} != {det(x) for x in rn}):
                        bad.append("traditional's raw selection differs from the stored one after the rename")
                if bad:
                    rec["stop"] = bad
                    stop.append(f"{rid[:12]} {sc} {t}: {'; '.join(bad)}")
                recs.append(rec)
    out = {"tag": TAG, "rows": len(st), "entries": len(recs), "changed": sum(bool(x["differs"]) for x in recs),
           "stop": stop, "entries_detail": recs}
    json.dump(out, open(os.path.join(HERE, "results", "audit", "pylint_rescore.json"), "w"), indent=1)
    print("rows", len(st), "entries", len(recs), "changed", out["changed"], "stops", len(stop))
    for x in stop[:30]:
        print("STOP", x)
    return not stop


def apply():
    c = json.load(open(os.path.join(HERE, "results", "audit", "pylint_rescore.json")))
    if c["stop"]:
        sys.exit("apply: the check has stops; nothing written")
    changed = {x["id"] for x in c["entries_detail"] if x["differs"]}
    st = stored()
    new = {}
    for l in open(os.path.join(res(), f"valuerts-{TAG}", "rows.jsonl")):
        if l.strip():
            r = json.loads(l)
            new[r["id"]] = r
    path = os.path.join(res(), "valuerts-v2.5.1", "rows.jsonl")
    keep, moved, rows_new = [], [], []
    for l in open(path):
        if not l.strip():
            continue
        r = json.loads(l)
        if r["id"][:12] in changed and r is not None and json.dumps(r) == json.dumps(st[r["id"]]):
            moved.append({"superseded": WHY, **r})
            n = copy.deepcopy(r)
            for sc in ("S", "F"):
                if "tools" not in (r.get(sc) or {}):
                    continue
                ns = new[r["id"]][sc]
                for t in TOOLS:
                    n[sc]["tools"][t] = ns["tools"][t]
                n[sc]["new_map_missing"] = ns.get("new_map_missing")
                n[sc]["selections_rescored"] = ns.get("selections")
            n["rescored_20261218"] = {
                "why": "re-score only (user, 2026-12-18): ValueRTS's and traditional's entries scored again from the stored "
                       "selections and the stored map with the wider tree-path rename; every other field is the stored row's",
                "script": "research/v2/pylint_rescore.py", "check": "results/audit/pylint_rescore.json",
                "rescored_row": f"results/b1/pylint/valuerts-{TAG}/rows.jsonl", "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            rows_new.append(n)
        else:
            keep.append(l if l.endswith("\n") else l + "\n")
    if len(moved) != len(changed):
        sys.exit(f"apply: {len(changed)} rows to change, {len(moved)} found as stored; nothing written")
    with open(os.path.join(res(), "valuerts-v2.5.1", "superseded.jsonl"), "a") as fh:
        for r in moved:
            fh.write(json.dumps(r) + "\n")
    with open(path + ".tmp", "w") as fh:
        fh.writelines(keep)
        for n in rows_new:
            fh.write(json.dumps(n) + "\n")
    os.replace(path + ".tmp", path)
    print("moved", len(moved), "rows to superseded.jsonl; appended", len(rows_new), "re-scored rows")


def beforeafter():
    """Before (the superseded rows in place of the re-scored ones) and after (the counted rows), for pylint and for all
    B1 (abl251.v251_rows of the 12 projects, the v2.5.1 rows the reports read), ValueRTS and traditional, per scenario
    entry: share of test time (mean, median), selected (mean), full-suite entries, entries with a visible miss (main
    scoring) and with a miss (original rule) -> results/audit/pylint_rescore_ba.md"""
    import statistics as sx
    import abl251 as A
    sup = {}
    for l in open(os.path.join(res(), "valuerts-v2.5.1", "superseded.jsonl")):
        if l.strip():
            r = json.loads(l)
            r.pop("superseded", None)
            sup[r["id"]] = r
    B1 = "pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy".split()
    after = {p: A.v251_rows(p) for p in B1}
    before = {p: ({i: sup.get(i, r) for i, r in rows.items()} if p == "pylint" else rows) for p, rows in after.items()}

    def stats(rowsets, tool):
        es = [r[sc]["tools"][tool] for rows in rowsets for r in rows.values() for sc in ("S", "F")
              if isinstance(((r.get(sc) or {}).get("tools") or {}).get(tool), dict) and "error" not in r[sc]["tools"][tool]]
        ts = [100 * e["time_share"] for e in es if e.get("time_share") is not None]
        return {"entries": len(es), "mean": round(sx.mean(ts), 3), "median": round(sx.median(ts), 3),
                "selected": round(sx.mean(e.get("selected") or 0 for e in es), 2),
                "full": sum(bool(e.get("full")) for e in es),
                "visible_miss": sum(bool(e.get("missed_visible")) for e in es), "miss": sum(bool(e.get("missed")) for e in es)}
    L = ["# Pylint re-score: before and after", "",
         f"Written by `research/v2/pylint_rescore.py beforeafter` ({time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())}). "
         "Before: the stored rows (now in `results/b1/pylint/valuerts-v2.5.1/superseded.jsonl`); after: the re-scored "
         "counted rows. All B1: the 12 projects' v2.5.1 rows (`abl251.v251_rows`); only pylint's rows changed. Per "
         "scenario entry; share of test time in percent. Visible rule (missed_visible) main, original rule beside.", "",
         "| Set | Tool | Entries | Mean share | Median share | Mean selected | Full suite | With a visible miss | With a miss (original) |",
         "|---|---|---|---|---|---|---|---|---|"]
    out = {}
    for name, sets in (("pylint", ("pylint",)), ("all B1", tuple(B1))):
        for tool in TOOLS:
            b, a = stats([before[p] for p in sets], tool), stats([after[p] for p in sets], tool)
            out[f"{name} {tool}"] = {"before": b, "after": a}
            for k, v in (("before", b), ("after", a)):
                L.append(f"| {name} {k} | {dict(proviso='ValueRTS').get(tool, tool)} | {v['entries']} | {v['mean']:.3f} | "
                         f"{v['median']:.3f} | {v['selected']:.2f} | {v['full']} | {v['visible_miss']} | {v['miss']} |")
    open(os.path.join(HERE, "results", "audit", "pylint_rescore_ba.md"), "w").write("\n".join(L) + "\n")
    json.dump(out, open(os.path.join(HERE, "results", "audit", "pylint_rescore_ba.json"), "w"), indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    {"run": run, "check": check, "apply": apply, "beforeafter": beforeafter}[sys.argv[1]]()
