"""paper_checks.py (user, 2026-12-19): checks for the paper draft, stored data only, no tool or test run, no row changed.
Run after Track F (never during a timing block), on the side slice. Each item is one short table or paragraph in
results/PAPER_CHECKS.md; numbers in results/paper_checks/paper_checks.json; item 4's full regenerated tables in
results/paper_checks/ (STATS.md and classic.md as stats_ab.py writes them, for the v2.6.0 rows; the committed
results/stats/STATS.md and results/classic.md are not touched).

  python paper_checks.py run        -> results/paper_checks/paper_checks.json, results/paper_checks/*.md
  python paper_checks.py write      -> results/PAPER_CHECKS.md (from the json; the prose of items 1 and 2 is added by hand
                                       after the numbers, in a separate commit)

Items (the user's numbering):
 1  replayed selections (audit regeneration): regeneration rows, distinct targets, and entries of the v2.5.1 plan, each
    with agree / differ / not regenerable (and not run, for plan entries with no result).
 2  sphinx shared state: the B3 sphinx cases CAUSES_ALL_TOOLS classes as "state shared across test files"; for each,
    v2.6.0 default and order-in-file complete or not, the missed tests, and the tests the order-in-file mode adds; for
    one example case, the failing test's file and the tests of that file selected by v2.6.0 default that come before it
    in the map's recorded order (the order-in-file rule's trigger).
 3  agent regressions: the counted B3 cases (stats_ab.load: status ok, reproduced, inclusion rule), their `resolved`
    flag in results/swe/sample.json and results/swe/regressions.jsonl, and `f2p_ok` (the instance's FAIL_TO_PASS tests
    all pass) in regressions.jsonl; the selection rule quoted from swe_sample.py, b3.py and the inclusion rule.
 4  v2.6.0 default rows (Track E, rerun-v2.6.0) in place of the v2.5.1 rows, definitions unchanged:
    a  stats_ab.part_a (STATS.md Part A, PLAN.md sections 1-4);
    b  A2's test-time share (stats_ab.a2, PLAN.md 2) on B1 scenario S against testmon, split by kind of change
       (import_split.classify's class, PLAN.md 5, stored in results/b1/import_time_split.json), with lower/equal/higher;
    c  B1 scenario S rows whose v2.6.0 reason is the 90% shortcut ("your edited functions run in N% of the test time",
       PLAN.md 9 Part B): count, their share of the summed share (the part of the mean they make up), testmon's share on
       the same rows;
    d  stats_ab.part_b (classic.md: PLAN.md 1 Part B), ValueRTS B1's SafeR line (v2.5.1: 131 of 1,166).
    End-to-end figures are not given for v2.6.0: Track E's selection times were taken on the side slice
    (timing_unusable); Track F times v2.6.0.
 5  held-out cost, v2.6.0 against testmon: A2's paired test (stats_ab.a2, Wilcoxon signed-rank, PLAN.md 2) on the
    test-time share, scenario S alone and S and F together, with and without the release merges (stats_ab.release_merge,
    PLAN.md 4, 3.4).
 6  NameRTS's mean and median test-time share on B1 scenario S (stats_ab.value), one process, and with the isolated rows
    (results/namerts_isolation_full.json) substituted for the projects isolated in full.
 7  memory: the stored sqlalchemy selection measurements (results/valuerts_memory/*.json): which code each measured
    (tag or commit), and the peak figures stored.
"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stats_ab as SA  # noqa: E402
import stats_causes as SC  # noqa: E402

RES = SA.RES
OUTD = os.path.join(RES, "paper_checks")
JS = os.path.join(OUTD, "paper_checks.json")
MD = os.path.join(RES, "PAPER_CHECKS.md")
W = SA.W
DEV = os.path.dirname(os.path.dirname(HERE))
ISO_FULL = ("datasette", "loguru", "pvlib", "sphinx", "sqlglot")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def lines(p):
    return [json.loads(l) for l in open(p) if l.strip()] if os.path.exists(p) else []


def _id(i):
    # a commit hash is compared on its first 12 characters (the plan stores 12); a B1b/B3 id is a name, kept whole
    i = i or ""
    return i[:12] if re.fullmatch(r"[0-9a-f]{12,40}", i) else i


def tkey(t):
    return (t.get("bench"), t.get("project"), _id(t.get("id")), t.get("scenario"), t.get("tool"))


# ------------------------------------------------------------------------------------------------ 1
def item1():
    A = os.path.join(RES, "audit")
    rows, resc = lines(os.path.join(A, "regen_rows.jsonl")), lines(os.path.join(A, "regen_rescore.jsonl"))
    plan = json.load(open(os.path.join(A, "regen_v251.json")))["targets"]

    def tally(rs):
        return dict(collections.Counter(r.get("result") for r in rs))

    out = {"regen_rows": {"file": "audit/regen_rows.jsonl", "rows": len(rows), "result": tally(rows)},
           "regen_rescore": {"file": "audit/regen_rescore.jsonl", "rows": len(resc), "result": tally(resc)}}
    both = [("rows", r) for r in rows] + [("rescore", r) for r in resc]
    out["both_files"] = {"rows": len(both), "result": tally([r for _, r in both])}
    last, files = {}, collections.defaultdict(set)
    for src, r in both:   # file order is time order within each file; a later rescore row follows its rows row
        k = tkey(r["target"])
        last[k] = r.get("result")
        files[k].add(src)
    out["distinct_targets"] = {"targets": len(last), "latest_result": dict(collections.Counter(last.values())),
                               "in_both_files": sum(1 for v in files.values() if len(v) == 2),
                               "by_group_tool": dict(collections.Counter(
                                   f"{r['target'].get('group')}/{r['target'].get('tool')}" for _, r in both))}
    for src, rs in (("regen_rows", rows), ("regen_rescore", resc)):
        d = {}
        for r in rs:
            d[tkey(r["target"])] = r.get("result")
        out[src]["distinct_targets"] = len(d)
        out[src]["distinct_latest"] = dict(collections.Counter(d.values()))
    pk = [tkey(t) for t in plan]
    res = collections.Counter(last.get(k, "no result") for k in pk)
    out["v251_plan"] = {"file": "audit/regen_v251.json", "entries": len(plan), "distinct": len(set(pk)),
                        "with_map": sum(1 for t in plan if t.get("map_on_disk")),
                        "result": dict(res),
                        "no_result_examples": [list(k) for k in pk if k not in last][:10]}
    dis = [{"file": src, **{k: r["target"].get(k) for k in ("group", "bench", "project", "id", "scenario", "tool")},
            "stored": r.get("stored"), "regenerated": r.get("regenerated")}
           for src, r in both if r.get("result") == "DISAGREES"]
    out["disagreements"] = dis
    out["not_regenerable"] = [{"file": src, **{k: r["target"].get(k) for k in ("group", "bench", "project", "id",
                                                                                  "scenario", "tool")},
                               "why": str(r.get("full_error") or r.get("rescore_status") or "")[:300]}
                              for src, r in both if r.get("result") == "not regenerable"]
    return out


# ------------------------------------------------------------------------------------------------ 2
def _side(bench, proj, rid, sc):
    p = os.path.join(W, "v26rerun", bench, proj or "-", re.sub(r"[^A-Za-z0-9_.-]+", "_", rid), f"{sc}_selections.json")
    return json.load(open(p)) if os.path.exists(p) else None


def _find_map(row):
    hits = []

    def walk(x):
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, str) and x.endswith("covmap.json"):
            hits.append(x)
    walk(row.get("rerun") or {})
    walk({k: v for k, v in row.items() if k in ("map", "map_path", "meta")})
    for h in hits:
        for cand in (h, os.path.join(W, h)):
            if os.path.exists(cand):
                return cand
    return None


def item2():
    d = json.load(open(os.path.join(SA.OUT, "explore_part8_causes.json")))
    cs = [c for c in d["cases"] if c["tool"] == "proviso" and c["bench"] == "B3" and "sphinx" in c["project"]
          and c["cause"] == "state shared across test files"]
    out = {"cases": [], "n": len(cs), "v26_complete": sum(bool(c.get("v26_complete")) for c in cs),
           "order_complete": sum(bool(c.get("v26_order_complete")) for c in cs)}
    cases = {c["id"]: c for c in SA.load()[0] if c["bench"] == "B3"}
    ex = None
    for c in cs:
        side = _side("b3", c["project"], c["id"], "A") or {}
        a, o = set(side.get("v2.6.0") or []), set(side.get("v2.6.0+order") or [])
        tests = c.get("tests") or []
        e = {"id": c["id"], "missed": len(tests), "v26_complete": c.get("v26_complete"),
             "order_complete": c.get("v26_order_complete"), "sources": c.get("sources"),
             "missed_tests": tests[:5], "order_adds_missed": sorted(set(tests) & (o - a))[:5],
             "order_added_total": len(o - a)}
        out["cases"].append(e)
        if ex is None and c.get("v26_order_complete") and e["order_adds_missed"] and c["id"] in cases:
            ex = (c, e)
    if ex:
        c, e = ex
        row = SC.rerun_row(cases[c["id"]], "rerun-v2.6.0") or cases[c["id"]]["row"]
        t = e["order_adds_missed"][0]
        f = t.split("::", 1)[0]
        side = _side("b3", c["project"], c["id"], "A") or {}
        sel = set(side.get("v2.6.0") or [])
        mp = _find_map(row)
        exo = {"id": c["id"], "failing_test": t, "file": f, "map": mp}
        if mp:
            import pipeline as PL
            cov = PL.jload(mp)
            order = [n for n in cov if not n.startswith("__") and n.split("::", 1)[0] == f]
            exo["tests_in_file"] = len(order)
            exo["position"] = order.index(t) if t in order else None
            exo["selected_before_it"] = [n for n in order[:exo["position"] or 0] if n in sel][:5]
            del cov
        out["example"] = exo
    return out


# ------------------------------------------------------------------------------------------------ 3
def item3():
    cases = [c for c in SA.load()[0] if c["bench"] == "B3"]
    sample = {}
    for ins in json.load(open(os.path.join(RES, "swe", "sample.json")))["instances"]:
        for k in ins["cases"]:
            sample[(ins["instance"], k["split"], k["submission"])] = k
    reg = {}
    for r in lines(os.path.join(RES, "swe", "regressions.jsonl")):
        reg[(r["instance"], r["split"], r["submission"])] = {"resolved": r.get("resolved"), "f2p_ok": r.get("f2p_ok")}
    out = {"counted": len(cases), "not_matched": [], "sample_resolved": collections.Counter(),
           "reg_resolved": collections.Counter(), "f2p_ok": collections.Counter(), "f2p_ok_by_repo": collections.Counter()}
    for c in cases:
        inst, rest = c["id"].split("::", 1)
        split, sub = rest.split("/", 1)
        k = (inst, split, sub)
        s, g = sample.get(k), reg.get(k)
        if s is None or g is None:
            out["not_matched"].append(c["id"])
        out["sample_resolved"][str(None if s is None else s.get("resolved"))] += 1
        out["reg_resolved"][str(None if g is None else g.get("resolved"))] += 1
        out["f2p_ok"][str(None if g is None else g.get("f2p_ok"))] += 1
        if g and g.get("f2p_ok"):
            out["f2p_ok_by_repo"][c["project"]] += 1
    out = {k: (dict(v) if isinstance(v, collections.Counter) else v) for k, v in out.items()}
    out["rule"] = ("swe_sample.py (results/swe/sample.json, seed proviso-swe-2026-11-06): every usable probe instance "
                   "(some agent-broken tests pass at base under Python 3.12), in a fixed repository-balanced random "
                   "order; per instance up to 5 cases, a case being one agent patch whose genuine broken pass-to-pass "
                   "tests (p2p_failed_genuine), restricted to those passing at base here, form a set not seen for that "
                   "instance yet. 181 instances, 449 cases. Counted (stats_ab.load): row status ok, reproduced (the "
                   "patch breaks a test here, confirmed), and the instance included by B1b's inclusion rule (at most "
                   "10% of tests failing at base, universe at least 5 s).")
    return out


# ------------------------------------------------------------------------------------------------ 4, 5, 6
_LOAD = SA.load
_VALUE = SA.value
_STATE = {"rowset": "v2.5.1", "missing": collections.Counter(), "not_valid": collections.Counter()}


def load_v26(rowset="v2.5.1"):
    cases, notes = _LOAD("v2.5.1")
    if rowset != "v2.6.0":
        return cases, notes
    out = []
    _STATE["missing"].clear()
    _STATE["not_valid"].clear()
    for c in cases:
        r = SC.rerun_row(c, "rerun-v2.6.0")
        if r is None:
            _STATE["missing"][c["bench"]] += 1
            continue
        e = ((r.get(c["sc"]) or {}).get("tools") or {}).get("proviso")
        if isinstance(e, dict) and e.get("not_valid"):
            _STATE["not_valid"][c["bench"]] += 1
        out.append({**c, "row": r})
    notes = {**notes, "v2.6.0": {"rows": "Track E rerun-v2.6.0 (v2.6.0 default)",
                                 "cases_without_v26_row": dict(_STATE["missing"]),
                                 "valuerts_not_valid": dict(_STATE["not_valid"])}}
    return out, notes


def value_v26(c, tool, rule="visible", od=False):
    v = _VALUE(c, tool, rule, od)
    if v is not None and _STATE["rowset"] == "v2.6.0":
        v = {**v, "e2e": None}   # Track E's selection times: side slice, timing_unusable
    return v


def with_rowset(rs):
    _STATE["rowset"] = rs
    SA.load = load_v26
    SA.value = value_v26


def item4a_d():
    os.makedirs(OUTD, exist_ok=True)
    with_rowset("v2.6.0")
    keep_out, keep_wb = SA.OUT, SA.write_b

    def wb(res):
        saved = SA.RES
        SA.RES = OUTD
        try:
            keep_wb(res)
        finally:
            SA.RES = saved
    SA.OUT, SA.write_b = OUTD, wb
    try:
        SA.part_a("v2.6.0")
        SA.part_b("v2.6.0")
    finally:
        SA.OUT, SA.write_b = keep_out, keep_wb
    st = json.load(open(os.path.join(OUTD, "stats.json")))
    out = {"a": {"file": "paper_checks/STATS.md", "notes": st.get("notes"),
                 "main": {k: {x: v.get(x) for x in ("n", "valuerts_complete", "other_complete", "both_complete",
                                                     "valuerts_only", "other_only", "neither", "diff", "p",
                                                     "valuerts_median", "valuerts_mean", "other_median", "other_mean",
                                                     "median_diff", "lower", "equal", "higher")}
                          for k, v in (st.get("main") or st.get("M") or {}).items() if isinstance(v, dict)}},
           "d": {"file": "paper_checks/classic.md",
                 "valuerts_b1_line": [l for l in open(os.path.join(OUTD, "classic.md"))
                                      if l.startswith("| B1 | ValueRTS")]}}
    cases, _ = SA.load("v2.6.0")
    b1 = [c for c in cases if c["bench"] == "B1"]
    cls = {(x["bench"], x["id"]): x["class"]
           for x in json.load(open(os.path.join(RES, "b1", "import_time_split.json")))["changes"]}
    by = collections.defaultdict(list)
    for c in b1:
        by[cls.get(("B1", c["id"]), "not classified")].append(c)
    out["b"] = {k: SA.a2(v, "testmon", "share", label=f"B1 S {k}") for k, v in sorted(by.items())}
    out["b"]["all"] = SA.a2(b1, "testmon", "share", label="B1 S all")
    sh, short = [], []
    for c in b1:
        v, t = SA.value(c, "proviso"), SA.value(c, "testmon")
        if not v or v.get("share") is None:
            continue
        sh.append(v["share"])
        e = ((c["row"].get("S") or {}).get("tools") or {}).get("proviso") or {}
        m = re.search(r"your edited functions run in (\d+)% of the test time", str(e.get("reason") or ""))
        if m:
            short.append({"project": c["project"], "id": c["id"][:12], "pct": int(m.group(1)), "share": v["share"],
                          "testmon_share": None if not t else t.get("share")})
    tm = [x["testmon_share"] for x in short if x["testmon_share"] is not None]
    out["c"] = {"rows": len(sh), "mean_share": round(statistics.mean(sh), 4) if sh else None,
                "shortcut_rows": len(short), "shortcut_share_sum": round(sum(x["share"] for x in short), 3),
                "part_of_mean": round(sum(x["share"] for x in short) / sum(sh), 4) if sh else None,
                "testmon_mean_on_them": round(statistics.mean(tm), 4) if tm else None,
                "testmon_median_on_them": round(statistics.median(tm), 4) if tm else None,
                "list": short}
    rest = [s for s in sh]
    for x in short:
        rest.remove(x["share"])
    out["c"]["mean_without_them"] = round(statistics.mean(rest), 4) if rest else None
    return out


def item5():
    with_rowset("v2.6.0")
    cases, _ = SA.load("v2.6.0")
    ho = [c for c in cases if c["bench"] == "held-out"]
    hf = [{**c, "sc": "F", "breaking": bool((c["row"].get("F") or {}).get("failing"))} for c in ho
          if isinstance(c["row"].get("F"), dict)]
    out = {}
    for lab, cs in (("S", ho), ("S and F", ho + hf)):
        out[lab] = SA.a2(cs, "testmon", "share", label=f"held-out {lab}")
        nm = [c for c in cs if not c.get("release_merge")]
        out[lab + ", without release merges"] = SA.a2(nm, "testmon", "share", label=f"held-out {lab} no release merges")
        out[lab + ", release merges"] = sum(1 for c in cs if c.get("release_merge"))
        out[lab + ", release merge undecided"] = sum(1 for c in cs if c.get("release_merge") is None)
    return out


def item6():
    with_rowset("v2.5.1")
    cases, _ = SA.load("v2.5.1")
    b1 = [c for c in cases if c["bench"] == "B1"]
    iso = json.load(open(os.path.join(RES, "namerts_isolation_full.json")))["pairs"]
    iso = {(v["project"], v["id"]): v for v in iso.values() if v.get("bench") == "B1"}
    one, sub, n_iso = [], [], 0
    for c in b1:
        v = SA.value(c, "namerts")
        if not v or v.get("share") is None:
            continue
        one.append(v["share"])
        x = iso.get((c["project"], c["id"])) if c["project"] in ISO_FULL else None
        s = ((x or {}).get("isolated") or {}).get("S") if x and not (x.get("isolated") or {}).get("did_not_run") else None
        if s and s.get("time_share") is not None:
            sub.append(s["time_share"])
            n_iso += 1
        else:
            sub.append(v["share"])
    f = lambda xs: {"n": len(xs), "mean": round(statistics.mean(xs), 4), "median": round(statistics.median(xs), 4)}
    return {"one_process": f(one), "isolated_substituted": f(sub), "isolated_rows": n_iso, "projects": ISO_FULL,
            "mark": "partly isolated; seaborn and pygments pending; sympy, dask, xarray, sqlalchemy in one process"}


# ------------------------------------------------------------------------------------------------ 7
def _git(*a):
    return subprocess.run(["git", "-C", DEV, *a], capture_output=True, text=True).stdout.strip()


def item7():
    out = {}
    for p in sorted(glob.glob(os.path.join(RES, "valuerts_memory", "*.json"))):
        d = json.load(open(p))
        head = d.get("src_head") or ""
        e = {"file": os.path.relpath(p, RES), "proviso": d.get("proviso"), "src_head": head or None,
             "dc_engine": d.get("dc_engine"), "started": d.get("started")}
        if head:
            e["tags_at_head"] = _git("tag", "--points-at", head) or None
            for t in ("proviso-v2.5.1", "proviso-v2.6.0"):
                e[f"ancestor_of_{t}"] = subprocess.run(["git", "-C", DEV, "merge-base", "--is-ancestor", head, t]
                                                      ).returncode == 0
        peaks = collections.defaultdict(list)

        def walk(x, path):
            if isinstance(x, dict):
                for k, v in x.items():
                    walk(v, path + [k])
            elif isinstance(x, (int, float)) and re.search(r"hwm|peak|pss|rss", path[-1], re.I):
                cfg = next((q for q in path if q in ("off", "F6", "S", "F")), "")
                peaks[(path[-1], "/".join(q for q in path if q in ("off", "F6")))].append(x)
        walk(d.get("results") or {}, [])
        e["peaks"] = {f"{k}|{c}": {"n": len(v), "max": max(v), "median": statistics.median(v)}
                      for (k, c), v in sorted(peaks.items())}
        out[os.path.basename(p)] = e
    return out


# ------------------------------------------------------------------------------------------------ run / write
def run():
    os.makedirs(OUTD, exist_ok=True)
    res = {"written": now(), "script": "research/v2/paper_checks.py"}
    for k, f in (("1", item1), ("2", item2), ("3", item3), ("4", item4a_d), ("5", item5), ("6", item6),
                 ("7", item7)):
        t = time.time()
        try:
            res[k] = f()
        except Exception as e:  # noqa: BLE001
            res[k] = {"error": repr(e)[:600]}
        res[k + "_secs"] = round(time.time() - t, 1)
        json.dump(res, open(JS + ".new", "w"), indent=1, default=str)
        os.replace(JS + ".new", JS)
        print(k, "done", res[k + "_secs"], "s", "ERROR" if "error" in res[k] else "")


def _p(x):
    return "–" if x is None else f"{100 * x:.1f}%"


def write():
    r = json.load(open(JS))
    L = ["# Paper checks (stored data only)", "",
         f"Written {now()} by `research/v2/paper_checks.py write` from results/paper_checks/paper_checks.json "
         f"({r['written']}). No tool or test was run; no row changed. Item 4 and 5 use the v2.6.0 default rows "
         "(Track E, rerun-v2.6.0) with the definitions already in results/stats/PLAN.md, as each item says.", ""]
    a = r.get("1", {})
    L += ["## 1. Replayed selections (audit regeneration)", "",
          "| Count | What it counts | Agree | Differ | Not regenerable | No result |", "|---|---|---|---|---|---|"]
    if "error" not in a:
        for lab, what, d in (
                ("regen_rows.jsonl rows", "every regeneration row written (a target redone counts again)",
                 a["regen_rows"]["result"] | {"n": a["regen_rows"]["rows"]}),
                ("regen_rows.jsonl distinct targets", "one per target, its latest row",
                 a["regen_rows"]["distinct_latest"] | {"n": a["regen_rows"]["distinct_targets"]}),
                ("regen_rescore.jsonl rows", "the re-score rows (stored selection re-scored)",
                 a["regen_rescore"]["result"] | {"n": a["regen_rescore"]["rows"]}),
                ("both files, rows", "rows of both files together", a["both_files"]["result"] | {"n": a["both_files"]["rows"]}),
                ("both files, distinct targets", "one per target over both files, its latest row",
                 a["distinct_targets"]["latest_result"] | {"n": a["distinct_targets"]["targets"]}),
                ("v2.5.1 plan entries", "regen_v251.json's 295 entries, each with its target's latest result",
                 a["v251_plan"]["result"] | {"n": a["v251_plan"]["entries"]})):
            L.append(f"| {d.get('n')} ({lab}) | {what} | {d.get('agrees', 0)} | {d.get('DISAGREES', 0)} | "
                     f"{d.get('not regenerable', 0)} | {d.get('no result', 0)} |")
        L += ["", "Disagreements: " + ("; ".join(f"{x['bench']} {x['project']} {str(x['id'])[:12]} {x['scenario']} "
                                                   f"{x['tool']} ({x['file']})" for x in a["disagreements"]) or "none"),
              "", "Which count is right, and why: (added after the numbers)", ""]
    else:
        L += [f"Error: {a['error']}", ""]
    b = r.get("2", {})
    L += ["## 2. Sphinx shared state and the order-in-file mode", ""]
    if "error" not in b:
        L += [f"B3 sphinx cases classed \"state shared across test files\" (CAUSES_ALL_TOOLS): {b['n']}; complete under "
              f"v2.6.0 default {b['v26_complete']}, under order-in-file {b['order_complete']}.", ""]
        ex = b.get("example")
        if ex:
            L += [f"Example: {ex['id']}: failing test `{ex['failing_test']}` (file `{ex['file']}`, position "
                  f"{ex.get('position')} of {ex.get('tests_in_file')} in the map's order); tests of that file selected "
                  f"by v2.6.0 default before it: " + ", ".join(f"`{t}`" for t in ex.get("selected_before_it") or []) + ".",
                  ""]
        L += ["How a within-file rule completes these cases: (added after the numbers)", ""]
    else:
        L += [f"Error: {b['error']}", ""]
    c = r.get("3", {})
    L += ["## 3. Agent regressions (B3 counted cases)", ""]
    if "error" not in c:
        L += [f"Counted cases: {c['counted']} (not matched to the sample: {len(c['not_matched'])}). `resolved` in "
              f"sample.json: {c['sample_resolved']}; in regressions.jsonl: {c['reg_resolved']}. FAIL_TO_PASS all pass "
              f"(`f2p_ok`): {c['f2p_ok']} (by repository: {c['f2p_ok_by_repo']}).", "", f"Selection rule: {c['rule']}", ""]
    else:
        L += [f"Error: {c['error']}", ""]
    d = r.get("4", {})
    L += ["## 4. v2.6.0 figures (v2.6.0 default rows, Track E)", "",
          "Definitions unchanged (PLAN.md sections 1-5 and 9 Part B, as named per item). End-to-end figures are left out "
          "for v2.6.0: Track E's selection times were taken on the side slice (timing_unusable); Track F times v2.6.0.", ""]
    if "error" not in d:
        L += ["**(a) STATS.md Part A on v2.6.0 rows**: results/paper_checks/STATS.md (the full tables). Main family:", "",
              "| Comparison | n | ValueRTS / other | ValueRTS only / other only | p |", "|---|---|---|---|---|"]
        for k, v in d["a"]["main"].items():
            if v.get("n") and v.get("valuerts_complete") is not None:
                L.append(f"| {k} | {v['n']} | {v['valuerts_complete']} / {v['other_complete']} | "
                         f"{v['valuerts_only']} / {v['other_only']} | {v['p']} |")
            elif v.get("n") and v.get("valuerts_median") is not None:
                L.append(f"| {k} | {v['n']} | median {_p(v['valuerts_median'])} / {_p(v['other_median'])}, mean "
                         f"{_p(v['valuerts_mean'])} / {_p(v['other_mean'])} | lower {v['lower']}, equal {v['equal']}, "
                         f"higher {v['higher']} | {v['p']} |")
        L += ["", "**(b) B1 scenario S test-time share against testmon, by kind of change** (A2's test, PLAN.md 2; kind: "
              "import_split.classify, PLAN.md 5):", "",
              "| Kind | n | ValueRTS mean / median | testmon mean / median | lower / equal / higher | p |",
              "|---|---|---|---|---|---|"]
        for k, v in d["b"].items():
            if v.get("n"):
                L.append(f"| {k} | {v['n']} | {_p(v['valuerts_mean'])} / {_p(v['valuerts_median'])} | "
                         f"{_p(v['other_mean'])} / {_p(v['other_median'])} | {v['lower']} / {v['equal']} / {v['higher']} | "
                         f"{v['p']} |")
        x = d["c"]
        L += ["", f"**(c) The 90% shortcut on B1 scenario S** (PLAN.md 9 Part B's reason text): {x['shortcut_rows']} of "
              f"{x['rows']} rows; ValueRTS's mean share {_p(x['mean_share'])}, of which these rows make up "
              f"{_p(x['part_of_mean'])} of the summed share (mean without them {_p(x['mean_without_them'])}); testmon on "
              f"the same rows: mean {_p(x['testmon_mean_on_them'])}, median {_p(x['testmon_median_on_them'])}.", "",
              "**(d) Traditional safety (classic.md, PLAN.md 1 Part B)**: results/paper_checks/classic.md; ValueRTS B1:", ""]
        L += [l.rstrip() for l in d["d"]["valuerts_b1_line"]] + [""]
    else:
        L += [f"Error: {d['error']}", ""]
    e = r.get("5", {})
    L += ["## 5. Held-out cost, v2.6.0 against testmon (A2's paired test, PLAN.md 2; release merges PLAN.md 4, 3.4)", "",
          "| Set | n | ValueRTS mean / median | testmon mean / median | lower / equal / higher | p |",
          "|---|---|---|---|---|---|"]
    if "error" not in e:
        for k, v in e.items():
            if isinstance(v, dict) and v.get("n"):
                L.append(f"| {k} | {v['n']} | {_p(v['valuerts_mean'])} / {_p(v['valuerts_median'])} | "
                         f"{_p(v['other_mean'])} / {_p(v['other_median'])} | {v['lower']} / {v['equal']} / {v['higher']} | "
                         f"{v['p']} |")
        L += ["", f"Release merges: S {e.get('S, release merges')}, S and F {e.get('S and F, release merges')} "
              f"(undecided: {e.get('S, release merge undecided')})", ""]
    else:
        L += [f"Error: {e['error']}", ""]
    f = r.get("6", {})
    L += [f"## 6. NameRTS on B1 scenario S ({f.get('mark')})", ""]
    if "error" not in f:
        L += [f"One process: mean {_p(f['one_process']['mean'])}, median {_p(f['one_process']['median'])} "
              f"(n {f['one_process']['n']}). Isolated rows substituted for {', '.join(f['projects'])} "
              f"({f['isolated_rows']} rows): mean {_p(f['isolated_substituted']['mean'])}, median "
              f"{_p(f['isolated_substituted']['median'])}.", ""]
    else:
        L += [f"Error: {f['error']}", ""]
    g = r.get("7", {})
    L += ["## 7. Memory of a sqlalchemy selection", "", "| File | Code measured | Peaks stored (max / median) |",
          "|---|---|---|"]
    if "error" not in g:
        for k, v in g.items():
            code = v.get("proviso") or (f"commit {v['src_head']} (tags at it: {v.get('tags_at_head') or 'none'}; "
                                         f"ancestor of v2.5.1 {v.get('ancestor_of_proviso-v2.5.1')}, of v2.6.0 "
                                         f"{v.get('ancestor_of_proviso-v2.6.0')})")
            pk = "; ".join(f"{q}: {p['max']} / {p['median']}" for q, p in v["peaks"].items()) or "none"
            L.append(f"| {v['file']} | {code} | {pk} |")
        L.append("")
    else:
        L += [f"Error: {g['error']}", ""]
    open(MD, "w").write("\n".join(L) + "\n")
    print(MD)


if __name__ == "__main__":
    {"run": run, "write": write}[sys.argv[1]]()
