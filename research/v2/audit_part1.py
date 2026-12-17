"""(user, 2026-12-17) Audit part 1: count reconciliation from stored data only.

Reads the stored rows and the committed reports; imports nothing from the harness (no b1, b1b, b3, visible, vo_report);
writes nothing but its own output. For each benchmark (B1, B1-H, B1b, B3) and tool: every planned case ends in exactly
one bucket, counted or excluded with one named reason; cases with more than one stored row; queued jobs marked done
with fewer rows than planned; and the committed reports' numbers against a recount from the raw rows.

  python3 research/v2/audit_part1.py [OUT_JSON]     (default results/audit/part1.json; prints the markdown)

Rules restated here from the harness's own documentation (b1.py report, b1b.py report, b3.py report, vo_report.py):
  B1 / B1-H  a pair counts when its row's status is ok; a scenario (S, F) when present and not `timeout`; a tool when
             its entry has neither `error` nor `did_not_run`. Miss (visible rule, main): `missed_visible` non-empty
             (an entry without it falls back to `missed`); original rule: `missed` non-empty.
  B1b        a case counts when status ok (after NOT_RUNNABLE install errors become skips), R has `tools`, and
             `inclusion.included` is true; tools as B1.
  B3         a case counts when status ok, `reproduced`, and `inclusion.included`; a tool when it has an entry in `b3`.
             Complete (visible): `missed_visible` empty, or for a session-level collection failure, the tool selected
             at least one test or its own run showed the error (stored per tool as missed_visible == []).
"""
import collections
import glob
import json
import os
import re
import sys

V = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(V, "results")
LOGS = os.path.expanduser("~/proviso-logs")
B1_PROJECTS = "pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy".split()
B1_FULL_V251 = {"sphinx", "xarray", "dask", "sqlalchemy"}   # run in full on v2.5.1; the others: valuerts-v2.5.1 redo
TOOLS = ["proviso", "traditional", "testmon", "namerts", "ekstap", "tdad", "run_all"]
NOT_RUNNABLE = {"pylint-dev__pylint-8683", "pylint-dev__pylint-8757", "pylint-dev__pylint-8799",
                "pylint-dev__pylint-8819", "pytest-dev__pytest-8250"}   # b1b.py NOT_RUNNABLE (stated in b1b/report.md)


def jl(path):
    out = []
    if os.path.exists(path):
        for k, line in enumerate(open(path), 1):
            if line.strip():
                out.append((path, k, json.loads(line)))
    return out


def rows_files(d):
    return sorted(glob.glob(os.path.join(d, "rows.w*.jsonl")), key=lambda f: int(re.search(r"w(\d+)", os.path.basename(f)).group(1)))


def short(s, n=90):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[:n] + "…"


def reason_class(r):
    """One named reason for a case-level exclusion."""
    st = r.get("status")
    txt = " ".join(str(r.get(k) or "") for k in ("why", "error", "superseded", "not_reproduced_why"))
    low = txt.lower()
    if r.get("superseded"):
        return f"superseded: {short(r['superseded'], 70)}"
    if st == "skip":
        if "timed out" in low or "suite limit" in low or "timeout" in low:
            return "skip: suite timed out"
        if "build" in low or "install" in low:
            return "skip: does not build/install here"
        if "not runnable" in low:
            return "skip: not runnable here"
        if "test-only" in low or "only test" in low:
            return "skip: test-only change"
        if "no outcomes" in low:
            return "skip: no outcomes"
        return f"skip: {short(txt, 60)}"
    if st == "error":
        return "error: " + short(re.sub(r"\d+", "N", txt), 60)
    return f"{st}: {short(txt, 60)}"


def tool_bucket(entry):
    if entry is None:
        return "excluded: no entry for the tool"
    if not isinstance(entry, dict):
        return "excluded: entry not a dict"
    if entry.get("error"):
        return "excluded: tool error"
    if entry.get("did_not_run"):
        return "excluded: tool did not run"
    return "counted"


def mv(entry):
    return entry.get("missed_visible", entry.get("missed")) or []


# ------------------------------------------------------------------------------------------------ report parsing

def table_rows(lines, i):
    """Rows (list of cells) of the markdown table starting at or after line i, and the index after it."""
    while i < len(lines) and not lines[i].startswith("|"):
        i += 1
    out = []
    while i < len(lines) and lines[i].startswith("|"):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        if not set(lines[i].replace("|", "").strip()) <= set("-: "):
            out.append(cells)
        i += 1
    return out[1:], i   # header dropped


def tool_name(cell):
    c = re.sub(r"\s*\(.*?\)", "", cell).strip()
    return {"ValueRTS traditional mode": "traditional", "NameRTS": "namerts", "EkstaP": "ekstap", "TDAD": "tdad",
            "run all": "run_all", "testmon": "testmon"}.get(c, c)


def pair(cell):
    m = re.match(r"\s*(\d+)\s*/\s*(\d+)", cell or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def parse_b1_report(path):
    """{(project, scenario): {"n": pairs, "breaking": k, tool: {...}}} from b1.py's report format."""
    lines = open(path).read().splitlines()
    out, proj, i = {}, None, 0
    while i < len(lines):
        l = lines[i]
        m = re.match(r"^## (\S+)\s*$", l)
        if m:
            proj = m.group(1)
        m = re.match(r"^### Scenario (\w)\b.*?: (\d+) pairs, (\d+) break a test", l)
        if m and proj:
            key = (proj, m.group(1))
            d = out[key] = {"n": int(m.group(2)), "breaking": int(m.group(3)), "tools": {}}
            rows, i = table_rows(lines, i + 1)
            for c in rows:
                d["tools"][tool_name(c[0])] = {"pairs": int(re.match(r"\d+", c[1]).group()), "vis": pair(c[2]), "vis_tests": pair(c[3]),
                                               "orig": pair(c[5])}
            continue
        i += 1
    return out


# ------------------------------------------------------------------------------------------------ B1 / B1-H

def b1_family(name, base, projects, planned_of, report_path):
    res = {"benchmark": name, "projects": {}, "duplicates": [], "report_mismatches": [], "no_bucket": [], "two_buckets": []}
    rep = parse_b1_report(report_path) if report_path and os.path.exists(report_path) else {}
    for p in projects:
        d = os.path.join(base, p)
        live = [x for f in rows_files(d) for x in jl(f)]
        sup = jl(os.path.join(d, "superseded.jsonl"))
        by_id = collections.defaultdict(list)
        for f, k, r in live:
            by_id[r["id"]].append(("rows", f, k, r))
        for f, k, r in sup:
            by_id[r["id"]].append(("superseded", f, k, r))
        planned, how = planned_of(p, by_id)
        final = {}
        for cid in planned:
            xs = by_id.get(cid, [])
            lv = [x for x in xs if x[0] == "rows"]
            use = lv[-1] if lv else (xs[-1] if xs else None)
            final[cid] = use
            if len(xs) > 1:
                res["duplicates"].append({"project": p, "id": cid[:12], "rows": len(xs),
                                          "used": f"{os.path.relpath(use[1], RES)}:{use[2]}" if use else None,
                                          "why": "last row in the rows files wins (b1.rows); superseded rows: "
                                                 + "; ".join(short(x[3].get("superseded"), 60) for x in xs if x[0] == "superseded")})
        extra = sorted(set(by_id) - set(planned))
        case = collections.Counter()
        tools_here = sorted({t for u in final.values() if u and u[0] == "rows" for sc in ("S", "F")
                             for t in ((u[3].get(sc) or {}).get("tools") or {})} | set(TOOLS))
        per_tool = {sc: {t: collections.Counter() for t in tools_here} for sc in ("S", "F")}
        recount = {sc: {"n": 0, "breaking": 0, "tools": {}} for sc in ("S", "F")}
        for cid, use in final.items():
            if use is None:
                case["excluded: planned, no row"] += 1
                bucket = "no row"
            elif use[0] == "superseded":
                case["excluded: " + reason_class(use[3])] += 1
                bucket = "superseded only"
            elif use[3].get("status") != "ok":
                case["excluded: " + reason_class(use[3])] += 1
                bucket = "excluded"
            else:
                case["counted (status ok)"] += 1
                bucket = "ok"
            for sc in ("S", "F"):
                for t in tools_here:
                    if bucket != "ok":
                        per_tool[sc][t]["excluded: case not ok"] += 1
                        continue
                    s = use[3].get(sc)
                    if not s:
                        per_tool[sc][t]["excluded: no scenario"] += 1
                        continue
                    if s.get("timeout"):
                        per_tool[sc][t]["excluded: scenario timed out"] += 1
                        continue
                    b = tool_bucket((s.get("tools") or {}).get(t))
                    per_tool[sc][t][b] += 1
                    if b == "counted":
                        e = s["tools"][t]
                        rc = recount[sc]["tools"].setdefault(t, {"pairs": 0, "vis": [0, 0], "vis_tests": [0, 0], "orig": [0, 0]})
                        rc["pairs"] += 1
                        nf = len(s.get("failing") or [])
                        if nf:
                            rc["vis"][1] += 1
                            rc["vis"][0] += bool(mv(e))
                        rc["vis_tests"][0] += len(mv(e))
                        rc["vis_tests"][1] += nf
                        rc["orig"][0] += bool(e.get("missed"))
                        rc["orig"][1] += len(e.get("missed") or [])
                if bucket == "ok" and use[3].get(sc) and not use[3][sc].get("timeout"):
                    recount[sc]["n"] += 1
                    recount[sc]["breaking"] += bool(use[3][sc].get("failing"))
        res["projects"][p] = {"planned": len(planned), "planned_from": how, "with_row": sum(1 for u in final.values() if u),
                              "in_rows_files": sum(1 for u in final.values() if u and u[0] == "rows"),
                              "case_buckets": dict(case), "rows_not_planned": len(extra),
                              "tools": {sc: {t: dict(c) for t, c in per_tool[sc].items()} for sc in per_tool}}
        tot = sum(case.values())
        if tot != len(planned):
            res["no_bucket"].append(f"{p}: {len(planned)} planned, {tot} in buckets")
        for sc in ("S", "F"):
            r = rep.get((p, sc))
            if not r:
                if rep:
                    res["report_mismatches"].append(f"{p} {sc}: no section in the report")
                continue
            mine = recount[sc]
            for k in ("n", "breaking"):
                if r[k] != mine[k]:
                    res["report_mismatches"].append(f"{p} {sc}: header {k} report {r[k]} recount {mine[k]}")
            for t, rt in r["tools"].items():
                m = mine["tools"].get(t)
                if m is None and rt["pairs"] == 0:
                    continue
                if m is None:
                    res["report_mismatches"].append(f"{p} {sc} {t}: in the report ({rt['pairs']} pairs), no counted pair in the recount")
                    continue
                for k in ("pairs", "vis", "vis_tests", "orig"):
                    a, b = rt[k], m[k] if k == "pairs" else tuple(m[k])
                    if a != b:
                        res["report_mismatches"].append(f"{p} {sc} {t}: {k} report {a} recount {b}")
    return res


def b1_planned(p, by_id):
    return list(by_id), "no frozen planned list for B1 (b1.candidates walks git/NameRTS lists until 50 ok rows): every id with a row (rows files or superseded.jsonl)"


def heldout_planned_factory():
    sel = json.load(open(os.path.join(RES, "heldout", "selection.json")))
    m = {}
    for e in sel["projects"]:
        name = e.get("package") or e["repository"].rstrip("/").split("/")[-1]
        m[name] = [x["commit"] for x in e["pairs"]]

    def f(p, by_id):
        return m[p], "results/heldout/selection.json (frozen 2026-12-02)"
    return f, sorted(m)


# ------------------------------------------------------------------------------------------------ B1 v2.5.1 view (VALUERTS_V25.md)

def parse_vo(path):
    """{(section, scenario, tool): {"vis": (a,b), "orig": (a,b), "n": N}} for the per-tool tables of VALUERTS_V25.md."""
    lines = open(path).read().splitlines()
    out, sec, i = {}, None, 0
    while i < len(lines):
        l = lines[i]
        m = re.match(r"^## (B1b|B1 (\S+))", l)
        if m:
            sec = "B1b" if m.group(1) == "B1b" else m.group(2)
        if l.startswith("| Scenario |") and sec:
            hdr = [c.strip() for c in l.strip().strip("|").split("|")]
            rows, i = table_rows(lines, i)
            for c in rows:
                d = dict(zip(hdr, c))
                tool = d.get("Tool") or ("proviso@" + d.get("ValueRTS", ""))
                full = re.search(r"of (\d+)", d.get("Full suite", "") or "")
                out[(sec, d["Scenario"], tool_name(tool) if "Tool" in d else tool)] = {
                    "orig": pair(d.get("Pairs with a miss / tests missed")), "vis": pair(d.get("Visible rule")),
                    "n": int(full.group(1)) if full else None}
            continue
        i += 1
    return out


def b1_v251_view():
    rep = parse_vo(os.path.join(RES, "b1", "VALUERTS_V25.md"))
    mism, counts, notes = [], {}, []
    for p in B1_PROJECTS + ["B1b"]:
        if p == "B1b":
            rows = {r["id"]: r for _, _, r in jl(os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl"))}
            src = "b1b/valuerts-v2.5.1/rows.jsonl (ValueRTS-only redo; the report does not apply the inclusion rule)"
        elif p in B1_FULL_V251:
            rows = {}
            for f in rows_files(os.path.join(RES, "b1", p)):
                for _, _, r in jl(f):
                    rows[r["id"]] = r
            src = "rows.w*.jsonl (run in full on v2.5.1)"
        else:
            rows = {r["id"]: r for _, _, r in jl(os.path.join(RES, "b1", p, "valuerts-v2.5.1", "rows.jsonl"))}
            src = "valuerts-v2.5.1/rows.jsonl (ValueRTS-only redo)"
        for sc in (("R",) if p == "B1b" else ("S", "F")):
            for t in TOOLS:
                n = {"strict": 0, "error_only": 0}
                vis, orig = [0, 0], [0, 0]
                for r in rows.values():
                    if r.get("status") != "ok" or not r.get(sc) or r[sc].get("timeout"):
                        continue
                    e = (r[sc].get("tools") or {}).get(t)
                    if not isinstance(e, dict) or e.get("error"):
                        continue
                    n["error_only"] += 1
                    if e.get("did_not_run"):
                        dnr = counts.setdefault(("did_not_run", p, sc, t), {"n": 0, "with_miss": 0, "tests": 0})
                        dnr["n"] += 1; dnr["with_miss"] += bool(mv(e)); dnr["tests"] += len(mv(e))
                        continue
                    n["strict"] += 1
                    vis[0] += bool(mv(e)); vis[1] += len(mv(e))
                    orig[0] += bool(e.get("missed")); orig[1] += len(e.get("missed") or [])
                counts[(p, sc, t)] = {"n": n, "vis": tuple(vis), "orig": tuple(orig), "source": src}
                key = (p, sc, t) if t != "proviso" else (p, sc, "proviso@v2.5.1 (plain-run universe)")
                if t == "proviso" and p in B1_FULL_V251:
                    key = next((k for k in rep if k[0] == p and k[1] == sc and k[2].startswith("proviso@v2.5.1")), key)
                r = rep.get(key)
                if r is None:
                    continue
                if r["n"] is not None and r["n"] != n["strict"]:
                    why = " (equals the count that keeps did_not_run entries)" if r["n"] == n["error_only"] else ""
                    mism.append(f"{p} {sc} {t}: pairs report {r['n']} recount {n['strict']}{why}")
                for k in ("vis", "orig"):
                    if r[k] is not None and tuple(r[k]) != (counts[(p, sc, t)][k]):
                        mism.append(f"{p} {sc} {t}: {k} report {r[k]} recount {counts[(p, sc, t)][k]}")
    dnr = {" ".join(k[1:]): v for k, v in counts.items() if k[0] == "did_not_run"}
    return {"mismatches": mism, "n_keys_compared": sum(1 for k in counts if k[0] != "did_not_run"), "report_keys": len(rep),
            "did_not_run_entries_counted_by_the_report": dnr}


# ------------------------------------------------------------------------------------------------ B1b

def b1b():
    d = os.path.join(RES, "b1b")
    planned_all = [l.split()[0] for l in open(os.path.join(d, "sample_list.txt")) if l.strip()]
    sym = [x for x in planned_all if x.startswith("sympy__sympy-")]
    planned = [x for x in planned_all if not x.startswith("sympy__sympy-")] + sym[:25]
    live = [x for f in rows_files(d) for x in jl(f)]
    sup = jl(os.path.join(d, "superseded.jsonl"))
    by_id = collections.defaultdict(list)
    for f, k, r in live:
        by_id[r["id"]].append(("rows", f, k, r))
    for f, k, r in sup:
        by_id[r["id"]].append(("superseded", f, k, r))
    case, tools, dups, repo_rec = collections.Counter(), {t: collections.Counter() for t in TOOLS + ["proviso-v2.3.2"]}, [], {}
    per_repo = collections.defaultdict(lambda: {"counted": 0, "incl_excluded": 0, "skipped": 0, "errors": 0, "tools": {}, "all_ran": {}})
    for cid in planned:
        xs = by_id.get(cid, [])
        lv = [x for x in xs if x[0] == "rows"]
        use = lv[-1] if lv else None
        if len(xs) > 1:
            dups.append({"id": cid, "rows": len(xs), "used": f"{os.path.relpath(use[1], RES)}:{use[2]}" if use else None,
                         "why": "last row in the rows files wins (b1b.rows); superseded: "
                                + "; ".join(sorted({short(x[3].get("superseded"), 50) for x in xs if x[0] == "superseded"}))})
        repo = cid.rsplit("-", 1)[0]
        pr = per_repo[repo]
        if use is None:
            case["excluded: not run yet (no row)" if not xs else "excluded: superseded only"] += 1
            continue
        r = dict(use[3])
        if cid in NOT_RUNNABLE and r.get("status") == "error":
            r["status"] = "skip"; r["why"] = "not runnable here (NOT_RUNNABLE)"
        if r.get("status") != "ok":
            case["excluded: " + reason_class(r)] += 1
            pr["skipped" if r["status"] == "skip" else "errors"] += 1
            continue
        R = r.get("R") or {}
        if "tools" not in R:
            case["excluded: status ok but R has no tools (R.timeout=%s) — no named reason in the report" % R.get("timeout")] += 1
            continue
        inc = (r.get("inclusion") or {})
        ran_tools = R["tools"]
        for t, e in ran_tools.items():
            if t in tools or t == "proviso-v2.3.2":
                pass
        for t in list(TOOLS) + ["proviso-v2.3.2"]:
            if t not in ran_tools:
                continue
            e = ran_tools[t]
            a = pr["all_ran"].setdefault(t, {"ran": 0, "inst": 0, "vis": [0, 0], "vis_tests": [0, 0], "orig": [0, 0]})
            a["inst"] += 1
            if tool_bucket(e) == "counted":
                a["ran"] += 1
                nf = len(R.get("failing") or [])
                if nf:
                    a["vis"][1] += 1; a["vis"][0] += bool(mv(e))
                a["vis_tests"][0] += len(mv(e)); a["vis_tests"][1] += nf
                a["orig"][0] += bool(e.get("missed")); a["orig"][1] += len(e.get("missed") or [])
        if inc.get("included") is False or ("included" not in inc):
            if inc.get("included") is False:
                case["excluded: inclusion rule (" + short(inc.get("why"), 50) + ")"] += 1
                pr["incl_excluded"] += 1
                continue
            case["excluded: no inclusion field"] += 1
            continue
        case["counted"] += 1
        pr["counted"] += 1
        for t in TOOLS + ["proviso-v2.3.2"]:
            b = tool_bucket(ran_tools.get(t)) if t in ran_tools else "excluded: no entry for the tool"
            tools[t][b] += 1
            if b == "counted":
                e = ran_tools[t]
                c = pr["tools"].setdefault(t, {"ran": 0, "vis": [0, 0], "vis_tests": [0, 0], "orig": [0, 0]})
                c["ran"] += 1
                nf = len(R.get("failing") or [])
                if nf:
                    c["vis"][1] += 1; c["vis"][0] += bool(mv(e))
                c["vis_tests"][0] += len(mv(e)); c["vis_tests"][1] += nf
                c["orig"][0] += bool(e.get("missed")); c["orig"][1] += len(e.get("missed") or [])
    extra = sorted(set(by_id) - set(planned))
    # report check (b1b/report.md)
    mism = []
    lines = open(os.path.join(d, "report.md")).read().splitlines()
    i, repo = 0, None
    while i < len(lines):
        m = re.match(r"^## (\S+): (\d+) bugs counted \((\d+) excluded by the inclusion rule, (\d+) skipped, (\d+) errors\)", lines[i])
        if m:
            repo = m.group(1)
            pr = per_repo.get(repo, {"counted": 0, "incl_excluded": 0, "skipped": 0, "errors": 0, "tools": {}, "all_ran": {}})
            for k, g in (("counted", 2), ("incl_excluded", 3), ("skipped", 4), ("errors", 5)):
                if int(m.group(g)) != pr[k]:
                    mism.append(f"{repo}: header {k} report {m.group(g)} recount {pr[k]}")
            which = 0
            j = i + 1
            while j < len(lines) and not lines[j].startswith("## "):
                if lines[j].startswith("| Tool |"):
                    rows, j = table_rows(lines, j)
                    src = pr["tools"] if which == 0 else pr["all_ran"]
                    label = "main table" if which == 0 else "every instance that ran"
                    for c in rows:
                        t = re.sub(r"\s*\(.*?\)", "", c[0]).strip()
                        rr = {"ran": pair(c[1]), "vis": pair(c[2]), "vis_tests": pair(c[3]), "orig": pair(c[5])}
                        mine = src.get(t)
                        if mine is None and rr["ran"] and rr["ran"][0] == 0:
                            continue
                        if mine is None:
                            mism.append(f"{repo} {label} {t}: in the report, no counted instance in the recount")
                            continue
                        if rr["ran"] and rr["ran"][0] != mine["ran"]:
                            mism.append(f"{repo} {label} {t}: ran report {rr['ran'][0]} recount {mine['ran']}")
                        for k in ("vis", "vis_tests", "orig"):
                            if rr[k] and tuple(rr[k]) != tuple(mine[k]):
                                mism.append(f"{repo} {label} {t}: {k} report {rr[k]} recount {tuple(mine[k])}")
                    which += 1
                    continue
                j += 1
            i = j
            continue
        i += 1
    reported = set(re.findall(r"^## (\S+): \d+ bugs counted", open(os.path.join(d, "report.md")).read(), re.M))
    for repo, pr in per_repo.items():
        if repo not in reported and (pr["counted"] or pr["incl_excluded"] or pr["skipped"] or pr["errors"]):
            mism.append(f"{repo}: no section in report.md (recount: {pr['counted']} counted, {pr['incl_excluded']} excluded by inclusion, {pr['skipped']} skipped, {pr['errors']} errors)")
    return {"planned": len(planned), "planned_from": "results/b1b/sample_list.txt, sympy cut to its first 25 (b1b.SUBSET)",
            "with_row": sum(1 for c in planned if any(x[0] == 'rows' for x in by_id.get(c, []))),
            "case_buckets": dict(case), "tools_on_counted": {t: dict(c) for t, c in tools.items() if c},
            "rows_not_planned": len(extra), "rows_not_planned_ids": extra[:30], "duplicates": dups, "report_mismatches": mism,
            "bucket_total": sum(case.values())}


# ------------------------------------------------------------------------------------------------ B3

def b3():
    d = os.path.join(RES, "b3")
    sample = json.load(open(os.path.join(RES, "swe", "sample.json")))["instances"]
    planned = []
    for x in sample:
        inst = x.get("instance") or x.get("instance_id")
        for c in x.get("cases") or []:
            planned.append(f"{inst}::{c['split']}/{c['submission']}" if isinstance(c, dict) else f"{inst}::{c}")
    live = [x for f in rows_files(d) for x in jl(f)]
    sup = jl(os.path.join(d, "superseded.jsonl"))
    by_id = collections.defaultdict(list)
    for f, k, r in live:
        if r.get("b3_format") == 2:
            by_id[r["id"]].append(("rows", f, k, r))
    for f, k, r in sup:
        by_id[r["id"]].append(("superseded", f, k, r))
    case, tools, dups = collections.Counter(), {t: collections.Counter() for t in TOOLS}, []
    complete = {t: {"vis": 0, "orig": 0, "n": 0} for t in TOOLS}
    every = {t: {"vis": 0, "orig": 0, "n": 0} for t in TOOLS}
    every_n = 0
    for cid in planned:
        xs = by_id.get(cid, [])
        lv = [x for x in xs if x[0] == "rows"]
        use = lv[-1] if lv else None
        if len(xs) > 1:
            dups.append({"id": cid, "rows": len(xs), "used": f"{os.path.relpath(use[1], RES)}:{use[2]}" if use else None,
                         "why": "last b3_format 2 row wins (b3.rows); superseded: "
                                + "; ".join(sorted({short(x[3].get("superseded") or x[3].get("why"), 50) for x in xs if x[0] == "superseded"}))})
        if use is None:
            case["excluded: no row" if not xs else "excluded: superseded only"] += 1
            continue
        r = use[3]
        st = r.get("status")
        if st != "ok":
            case[f"excluded: {st}"] += 1
            continue
        if not r.get("reproduced"):
            w = short(r.get("not_reproduced_why"), 50)
            case[f"excluded: not reproduced ({w})"] += 1
            continue
        inc = r.get("inclusion") or {}
        if not inc.get("included"):
            case["excluded: inclusion rule (" + short(inc.get("why"), 50) + ")"] += 1
            continue
        case["counted"] += 1
        b = r.get("b3") or {}
        tl = (r.get("A") or {}).get("tools") or {}
        all_in = all(t in b for t in TOOLS)
        every_n += all_in
        for t in TOOLS:
            if t not in b:
                tools[t]["excluded: no result for the tool (" + short(((tl.get(t) or {}).get("error") or (tl.get(t) or {}).get("did_not_run") or "no entry"), 40) + ")"] += 1
                continue
            tools[t]["counted"] += 1
            e = tl.get(t) or {}
            vis_ok = (e.get("missed_visible", e.get("missed")) or []) == []
            orig_ok = bool(b[t].get("all_broken_selected"))
            for D, inc_ in ((complete, True), (every, all_in)):
                if inc_:
                    D[t]["n"] += 1; D[t]["vis"] += vis_ok; D[t]["orig"] += orig_ok
    # report check: header counts and the first table (counted, every tool)
    mism = []
    txt = open(os.path.join(d, "report.md")).read()
    m = re.search(r"Rows: (\d+) of (\d+) cases\. ok (\d+); reproduced (\d+), of which counted \(inclusion rule\) (\d+)", txt)
    rec_ok = sum(1 for c in planned if (lambda u: u and u[3].get("status") == "ok")((lambda xs: [x for x in xs if x[0] == 'rows'][-1] if [x for x in xs if x[0] == 'rows'] else None)(by_id.get(c, []))))
    if m:
        for label, rv, mine in (("rows", int(m.group(1)), sum(1 for c in planned if any(x[0] == 'rows' for x in by_id.get(c, [])))),
                                ("planned", int(m.group(2)), len(planned)), ("ok", int(m.group(3)), rec_ok),
                                ("counted", int(m.group(5)), case["counted"])):
            if rv != mine:
                mism.append(f"header {label}: report {rv} recount {mine}")
    lines = txt.splitlines()
    k = next(i for i, l in enumerate(lines) if l.startswith("## Counted cases (inclusion rule)"))
    rows, _ = table_rows(lines, k)
    for c in rows:
        t = c[0]
        n = int(c[1]); vis = int(c[2].split()[0]); orig = int(c[6].split()[0])
        mine = every.get(t)
        if mine is None:
            continue
        for label, a, b_ in (("cases", n, mine["n"]), ("complete (visible)", vis, mine["vis"]), ("complete (original)", orig, mine["orig"])):
            if a != b_:
                mism.append(f"counted table {t}: {label} report {a} recount {b_}")
    return {"planned": len(planned), "planned_from": "results/swe/sample.json (181 instances)",
            "with_row": sum(1 for c in planned if any(x[0] == 'rows' for x in by_id.get(c, []))),
            "case_buckets": dict(case), "bucket_total": sum(case.values()),
            "tools_on_counted": {t: dict(c) for t, c in tools.items()}, "every_tool_cases": every_n,
            "complete_every_tool": every, "complete_per_tool": complete,
            "rows_not_planned": len(set(by_id) - set(planned)), "duplicates": dups, "report_mismatches": mism}


# ------------------------------------------------------------------------------------------------ queue jobs marked done

def done_jobs():
    """Lines of the queue logs that mark a job done/finished/committed with a row count below what it planned."""
    out = []
    pats = [re.compile(r"committed (B1b|B1) (\S+) \((\d+) (?:v[\d.]+ )?rows"),
            re.compile(r"(\S+) done.*?\b(\d+) rows?\b")]
    for f in ("overnight.log", "resume.log", "b1b.log", "b1.log"):
        p = os.path.join(LOGS, f)
        if not os.path.exists(p):
            continue
        for line in open(p, errors="replace"):
            m = pats[0].search(line)
            if m and int(m.group(3)) == 0:
                out.append(f"{f}: {short(line, 200)}")
    return out


def main():
    out_json = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, "audit", "part1.json")
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    ho_planned, ho_projects = heldout_planned_factory()
    res = {
        "B1": b1_family("B1", os.path.join(RES, "b1"), B1_PROJECTS, b1_planned, os.path.join(RES, "b1", "report.md")),
        "B1_v251_view": b1_v251_view(),
        "B1-H": b1_family("B1-H", os.path.join(RES, "heldout", "b1"), ho_projects, ho_planned,
                          os.path.join(RES, "heldout", "b1", "report.md")),
        "B1b": b1b(),
        "B3": b3(),
        "done_jobs_zero_rows": done_jobs(),
    }
    json.dump(res, open(out_json, "w"), indent=1, default=list)
    print(out_json)


if __name__ == "__main__":
    main()
