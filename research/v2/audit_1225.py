"""audit_1225.py (user, 25 Dec 2026): paper audit follow-ups 2-6, stored rows and maps only. No tool or test run, no
row changed, no src change; databases opened read-only. Each part writes OUTDIR/audit_1225_<part>.json; `write`
puts them together in OUTDIR/AUDIT_1225.md.

  python audit_1225.py x3     OUTDIR [N]   2: STATS.md X3's independent compiled check (stats_explore.classify_one,
                                              full=True) on the v2.6.0 default rows (Track E, rerun-v2.6.0): the frame
                                              is B1 pair-scenarios whose v2.6.0 entry has skipped_func > 0; the
                                              selection is the v2.6.0 list (selections_rerun, key "v2.6.0"); the map is
                                              the one the rerun used (row rerun.map). N: first N items only (a test).
  python audit_1225.py pyg    OUTDIR       3c: pygments 4a8a7b2c28b4: the row's universe (base_outcomes.json, 5,295)
                                              against the test names in testmon's stored database for the pair
  python audit_1225.py line   OUTDIR       4: LINE_LEVEL_ESTIMATE (sim10.py's tables) with testmon's 24 Dec
                                              re-recorded entries (cwdguard-20261224) in place of the stored ones
  python audit_1225.py freeze OUTDIR       5: reruns per project and tool from results/b1c/freeze_20261224.json and
                                              the plain-run supersessions (results/b1c/<p>/superseded.jsonl)
  python audit_1225.py setup  OUTDIR [P..] 6: B1 share of test time from tests the map marks always because their
                                              body never ran in recording (covplugin: setup failed or never reported,
                                              entry "unrecorded": true)
  python audit_1225.py write  OUTDIR       -> OUTDIR/AUDIT_1225.md

Part 4 method (the trace's scoring context is not stored, so sim10/trace10 are not re-run): for every traced scenario
of a re-recorded case (B1 datasette, B1b sphinx and pylint-4339, B3 sphinx), trace10.line_level's rule is applied again
with the re-recorded testmon entry and its new selection side file: a test selected only because its record holds a
changed function (the trace's side file, only_func) is dropped unless the new testmon selection (its list and the tests
it always adds) holds it. The entry is re-scored from the trace row's v2.6.0 default entry: selected minus the dropped
tests, time share minus their base seconds over the row's universe_s, the dropped failing tests added to missed (and to
missed_visible: test ids). The same re-scoring is checked first on the stored line entries (old drops): the md gives the
check's result. Every other trace row keeps its stored line entry. sim10's tables are then computed by sim10's own
functions on the result, the case rows' testmon entries replaced as regen_tmcg_20261224.py's split mode does.
"""
from __future__ import annotations

import collections
import copy
import json
import mmap
import os
import re
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
B1P = ["dask", "datasette", "loguru", "pvlib", "pygments", "pylint", "seaborn", "sphinx", "sqlalchemy", "sqlglot",
       "sympy", "xarray"]


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


def dump(out, part, res):
    json.dump(res, open(os.path.join(out, f"audit_1225_{part}.json"), "w"), indent=1, default=str)


def mem_avail_gib():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) / 2 ** 20
    return 0.0


def wait_mem(need_gib):
    while mem_avail_gib() < need_gib:
        print(now(), f"waiting: MemAvailable {mem_avail_gib():.1f} GiB < {need_gib:.1f}", flush=True)
        time.sleep(60)


# =================================================================================================================== 2
def x3(out, limit=None):
    import paper_checks as PC
    import stats_ab as SA
    import stats_explore as SE
    cases, notes = PC.load_v26("v2.6.0")
    b1 = [c for c in cases if c["bench"] == "B1"]
    frame = []
    for c in b1:
        for sc in ("S", "F"):
            e = SA._entry(c, sc, "proviso")
            if e and (e.get("skipped_func") or 0) > 0:
                frame.append((c, sc))
    frame.sort(key=lambda x: (x[0]["project"], x[0]["id"], x[1]))
    stored_sum = sum(SA._entry(c, sc, "proviso")["skipped_func"] for c, sc in frame)
    tmpd = os.path.join("/dev/shm", f"audit1225-x3-{os.getpid()}")
    os.makedirs(tmpd, exist_ok=True)
    part = os.path.join(out, "audit_1225_x3.partial.jsonl")
    done = {}
    if os.path.exists(part):
        for e in jl(part):
            if "error" not in e:
                done[e["pair"]] = e
    cur = {}
    SE._map = lambda project, cid: (os.path.join(W, project, "b1", cid[:12]), cur["map"])
    ents = []
    items = frame[:limit] if limit else frame
    for c, sc in items:
        key = f"{c['project']} {c['id'][:12]} {sc}"
        if key in done:
            ents.append(done[key])
            continue
        row = copy.deepcopy(c["row"])
        x = row[sc]
        mp = (row.get("rerun") or {}).get("map")
        sel_rel = (x.get("selections_rerun") or {}).get("file")
        try:
            if not mp or not sel_rel:
                raise RuntimeError(f"no rerun map ({mp}) or selections_rerun ({sel_rel})")
            v26 = json.load(open(os.path.join(W, sel_rel))).get("v2.6.0", "missing")
            if v26 in ("missing", None):
                raise RuntimeError(f"v2.6.0 selection {v26!r}")
            tf = os.path.join(tmpd, f"{c['project']}_{c['id'][:12]}_{sc}.json")
            json.dump({"proviso": v26}, open(tf, "w"))
            x["selections"] = {"file": tf}
            cur["map"] = os.path.join(W, mp)
            wait_mem(4 + 6 * os.path.getsize(cur["map"]) / 2 ** 30)
            e = SE.classify_one(c["project"], c["id"], sc, row, None, full=True)
            e["map"] = mp
            e["selection"] = sel_rel + " [v2.6.0]"
            os.remove(tf)
        except Exception:  # noqa: BLE001
            import traceback
            e = {"pair": key, "error": traceback.format_exc()[-800:]}
        ents.append(e)
        with open(part, "a") as fh:
            fh.write(json.dumps(e, default=str) + "\n")
        v = e.get("proviso") or {}
        print(now(), key, e.get("error", "")[-200:], v.get("skipped"), e.get("stored_skipped_func"),
              v.get("tests_all_unchanged"), len(v.get("tests_some_differ") or []), flush=True)
    ok = [e for e in ents if "error" not in e and "classes" in (e.get("proviso") or {})]
    per = collections.defaultdict(lambda: collections.Counter())
    for e in ok:
        p = e["pair"].split()[0]
        per[p]["pairs"] += 1
        per[p]["skipped"] += e["proviso"]["skipped"]
        per[p]["stored"] += e["stored_skipped_func"] or 0
        per[p]["unchanged"] += e["proviso"]["tests_all_unchanged"]
        per[p]["with_failing"] += bool(e.get("failing"))
    from dc_engine import impact as I
    tot = {"frame": len(frame), "run": len(items), "classified": len(ok),
           "errors": [e["pair"] for e in ents if "error" in e],
           "stored_skipped_func_sum": stored_sum,
           "match_stored": sum(1 for e in ok if e["proviso"]["skipped"] == e["stored_skipped_func"]),
           "mismatch": [f"{e['pair']}: {e['proviso']['skipped']} against stored {e['stored_skipped_func']}"
                        for e in ok if e["proviso"]["skipped"] != e["stored_skipped_func"]],
           "pairs_all_unchanged": sum(1 for e in ok if not e["proviso"]["tests_some_differ"]),
           "pairs_some_differ": [e["pair"] for e in ok if e["proviso"]["tests_some_differ"]],
           "tests": sum(e["proviso"]["skipped"] for e in ok),
           "tests_all_unchanged": sum(e["proviso"]["tests_all_unchanged"] for e in ok),
           "tests_some_differ": sum(len(e["proviso"]["tests_some_differ"]) for e in ok),
           "failing_skipped": [f"{e['pair']}: {n}" for e in ok for n in e["proviso"]["failing_skipped_list"]],
           "pairs_with_failing": sum(1 for e in ok if e.get("failing")),
           "valuerts_vs_independent_disagree": [f"{e['pair']} {k}" for e in ok for k, v in e["proviso"]["functions"].items()
                                                if (v["verdict"] == "unchanged") != bool(v["valuerts_doc_or_format_only"])],
           "per_project": {p: dict(v) for p, v in sorted(per.items())},
           "impact_module": I.__file__, "cases_without_v26_row": notes.get("v2.6.0", {}).get("cases_without_v26_row")}
    old = json.load(open(os.path.join(RES, "stats", "explore_safer_all.json")))
    oldk = {e["pair"] for e in old["entries"] if "error" not in e}
    newk = {e["pair"] for e in ok}
    oper = collections.defaultdict(lambda: collections.Counter())
    for e in old["entries"]:
        if "error" in e:
            continue
        p = e["pair"].split()[0]
        oper[p]["pairs"] += 1
        oper[p]["skipped"] += e["proviso"]["skipped"]
    tot["earlier"] = {"written": old["written"], "totals": {k: old["totals"][k] for k in
                                                             ("frame", "classified", "match_stored", "mismatch", "tests",
                                                              "tests_all_unchanged", "pairs_all_unchanged",
                                                              "pairs_with_failing")},
                      "per_project": {p: dict(v) for p, v in sorted(oper.items())},
                      "only_earlier": sorted(oldk - newk), "only_now": sorted(newk - oldk)}
    res = {"written": now(), "totals": tot,
           "entries": [{k: (v if k != "proviso" else {kk: vv for kk, vv in v.items() if kk != "skipped_list"})
                        for k, v in e.items()} for e in ents]}
    dump(out, "x3", res)
    print(json.dumps({k: v for k, v in tot.items() if k != "earlier"}, indent=1, default=str))


# ================================================================================================================== 3c
def pyg(out):
    import sqlite3
    cid = "4a8a7b2c28b4"
    d = os.path.join(W, "pygments", "b1", cid)
    db = os.path.join(d, "testmondata")
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    names = [r[0] for r in con.execute("select test_name from test_execution")]
    meta = dict(con.execute("select dataid, data from metadata").fetchall())
    con.close()
    base = json.load(open(os.path.join(d, "base_outcomes.json")))
    row = next(r for r in jl(os.path.join(RES, "b1", "pygments", "rerun-v2.6.0", "rows.jsonl"))
               if r["id"].startswith(cid))
    U = set(base)
    T = set(names)
    only_u, only_t = sorted(U - T), sorted(T - U)
    sel = json.load(open(os.path.join(W, row["S"]["selections"]["file"])))
    always = set(sel.get("testmon_always_added") or [])
    tm_sel = sel.get("testmon")
    import subprocess
    src = os.path.join(W, "pygments", "src")
    parent = row["parent"]
    noext = [n for n in only_u if "." not in n.split("::", 1)[0].rsplit("/", 1)[-1]]
    guess = subprocess.run(["git", "-C", src, "show", f"{parent}:tests/test_guess.py"], capture_output=True,
                           text=True).stdout
    skipmarks = {}
    for n in only_t:
        f, rest = n.split("::", 1)
        fn = rest.split("[", 1)[0]
        m = re.search(r"(@pytest\.mark\.skip\([^)]*\))\s*\ndef " + re.escape(fn) + r"\b", guess)
        skipmarks[n] = m.group(1) if m else None
    srcinfo_rule = re.search(r"if dir\.name == \"srcinfo\":\s*\n\s*marks = \[\s*\n\s*pytest\.mark\.skip\(([^)]*)\)",
                             guess)
    res = {"written": now(), "row": {"id": row["id"], "universe": row["universe"], "base_tests": row["base_tests"],
                                     "base_failing": row["base_failing"]},
           "database": os.path.relpath(db, W), "db_tests": len(names), "db_distinct": len(T),
           "db_metadata_tests_all": meta.get("None:tests_all"), "universe": len(U),
           "universe_not_in_db": only_u, "db_not_in_universe": only_t,
           "universe_not_in_db_no_extension": len(noext),
           "universe_not_in_db_in_testmon_always_added": len(set(only_u) & always),
           "testmon_always_added": len(always), "testmon_selected": None if tm_sel is None else len(tm_sel),
           "db_not_in_universe_in_base_outcomes": sum(1 for n in only_t if n in base),
           "db_not_in_universe_skip_mark": skipmarks,
           "srcinfo_skip_rule": None if not srcinfo_rule else srcinfo_rule.group(0)[:300],
           "pipeline_note": "pipeline.py CFG pygments testmon_ignore_noext=True; _testmon_args: --ignore=<file> for "
                            "every collected test file without an extension (pytest-testmon 2.2.0 IndexError in "
                            "SourceTree.get_file: filename.rsplit('.', 1)[1])"}
    dump(out, "pyg", res)
    print(json.dumps({k: v for k, v in res.items() if k not in ("universe_not_in_db",)}, indent=1)[:4000])


# =================================================================================================================== 4
REC = {"B1": ("b1/datasette/testmon-cwdguard-20261224", "S F"), "B1b": ("b1b/testmon-cwdguard-20261224", "R"),
       "B3": ("b3/testmon-cwdguard-20261224", "A")}
TOP = ("testmon_cwdguard_20261224", "testmon_ignore_files", "testmon_extra")


def _put_testmon(row, nr):
    """the v2.6.0 row with exactly the fields stats_tmcg_20261224._strip leaves out taken from the re-recorded row"""
    r = copy.deepcopy(row)
    for k in TOP:
        r.pop(k, None)
        if k in nr:
            r[k] = copy.deepcopy(nr[k])
    for sc in ("S", "F", "R", "A"):
        x, y = r.get(sc), nr.get(sc)
        if not isinstance(x, dict) or not isinstance(y, dict):
            continue
        t = x.setdefault("tools", {})
        t.pop("testmon", None)
        if "testmon" in (y.get("tools") or {}):
            t["testmon"] = copy.deepcopy(y["tools"]["testmon"])
        rs = x.get("rescore_status")
        if isinstance(rs, dict):
            rs.pop("testmon", None)
            if "testmon" in (y.get("rescore_status") or {}):
                rs["testmon"] = y["rescore_status"]["testmon"]
        for k in [k for k in x if k.startswith("testmon")]:
            x.pop(k)
        for k in [k for k in y if k.startswith("testmon")]:
            x[k] = copy.deepcopy(y[k])
    if isinstance(r.get("b3"), dict):
        r["b3"].pop("testmon", None)
        if "testmon" in (nr.get("b3") or {}):
            r["b3"]["testmon"] = copy.deepcopy(nr["b3"]["testmon"])
    return r


def _have(tm):
    return None if tm is None or "testmon" not in tm or tm["testmon"] is None else \
        set(tm["testmon"]) | set(tm.get("testmon_always_added") or [])


def _line_new(tr, tme, tm, plain, ushare, session, ctx, edited=()):
    """trace10.line_level's rule with another testmon entry and selection; the entry re-scored from tr['default'].
    Returns (lo, hi, how): hi == lo when the trace's side file (only_func) is here. Without it (the traces run on the
    cloud: B1b and B3 sphinx), only_func is bounded: lo drops the stored drop's tests the new selection lacks (they are
    in only_func), hi drops at most only_func-count tests from the candidates (the stored drop, and the v2.6.0 tests
    the old testmon selection held, or every v2.6.0 test when the old entry gave no drop list) that the new
    selection lacks, failing tests first, then by base seconds: the largest effect only_func allows."""
    why = None
    if not isinstance(tme, dict):
        why = "no testmon entry"
    elif any(k in tme for k in ("error", "not_valid", "not_run", "skipped")):
        why = "testmon entry not valid: " + ",".join(k for k in ("error", "not_valid", "not_run", "skipped") if k in tme)
    elif tm is None or "testmon" not in tm:
        why = "no stored testmon selection"
    old = tr.get("line") or {}
    cost = old.get("rerun_cost")
    n_only = tr.get("only_func") or 0
    same = {"changed": False, "testmon_valid": why is None, "why": why, "rerun_cost": cost}
    if tr.get("full") or not n_only:
        return same, same, "no func-only tests"
    if why is not None:
        return same, same, "testmon not valid"
    if tm["testmon"] is None:
        x = {"changed": False, "testmon_valid": True, "why": "testmon full suite", "rerun_cost": cost}
        return x, x, "testmon full suite"
    have = _have(tm)
    sp = os.path.join(W, tr["side"]) if tr.get("side") else None
    fail = set(tr.get("failing") or [])
    if sp and os.path.exists(sp):
        only = json.load(open(sp)).get("only_func") or []
        lo = hi = sorted(t for t in only if t not in have)
        how = "exact (side file)"
    else:
        d_old = set(old.get("dropped_raw") or [])
        lo = sorted(d_old - have)
        raw, have_old, old_valid = ctx
        cand = (d_old | (set(raw or []) & have_old)) if (old_valid and have_old is not None) else set(raw or [])
        cand = sorted(cand - have)
        pick = [t for t in cand if t in fail] + sorted((t for t in cand if t not in fail),
                                                        key=lambda t: -plain.get(t, 0))
        hi = sorted(set(lo) | set(pick[:max(0, n_only - len(lo))]))
        how = "bounded (side file not on this machine)"

    def ent(drop):
        if not drop:
            return {"changed": False, "testmon_valid": True, "rerun_cost": cost}
        return {"changed": True, "testmon_valid": True, "dropped_raw": drop,
                "entry": rescore(tr, drop, plain, ushare, session, edited), "rerun_cost": cost,
                "dropped_failing": sorted(t for t in drop if t in fail),
                "testmon_missed_them": sorted(t for t in drop if t in fail and t in set(tme.get("missed") or []))}
    return ent(lo), ent(hi), how


def rescore(tr, drop, plain, ushare, session, edited=()):
    d = tr["default"]
    drop = [t for t in drop if t.split("::", 1)[0] not in set(edited)]   # b1.score adds edited tests back (F)
    fail = set(tr.get("failing") or [])
    df = sorted(t for t in drop if t in fail)
    sel = d["selected"] - len(drop)
    ts = round(d["time_share"] - sum(plain.get(t, 0) for t in drop) / ushare, 4) if ushare else None
    missed = sorted(set(d.get("missed") or []) | set(df))
    mv = sorted(set(d.get("missed_visible") or []) | {t for t in df if "::" in t})
    if session:
        mv = [] if sel else missed
    return {"selected": sel, "time_share": ts, "missed": missed, "missed_visible": mv}


def line(out):
    import sim10 as S10
    import stats_ab as SA
    import stats_tmcg_20261224 as TM
    T, bad = S10.trace_rows()
    NR = TM.new_rows()
    sel_files = {}
    for b, (folder, _) in REC.items():
        for c in jl(os.path.join(RES, folder, "cases.jsonl")):
            if "error" in c:
                continue
            for sc, v in (c.get("scenarios") or {}).items():
                f = ((v or {}).get("selections") or {}).get("file")
                if f:
                    sel_files[(b, c["id"], sc)] = f
    cases = S10.cases_all()      # PC.with_rowset("v2.6.0"): SA.load / SA.value as sim10 uses them
    rowof = {(c["bench"], c["row"]["id"]): c["row"] for c in cases}
    # the trace keeps the v2.5.1 row's B3 session flag in ctx; it is not stored: B3 value() reads it from the row
    plain_cache = {}

    def plain_of(b, rid, project):
        k = (b, rid)
        if k not in plain_cache:
            if b == "B1":
                p = os.path.join(W, project, "b1", rid[:12], "base_outcomes.json")
            else:
                r = rowof.get(k) or NR.get(k) or {}
                sc = "R" if b == "B1b" else "A"
                sf = ((r.get(sc) or {}).get("selections") or {}).get("file") or "-"
                dd = os.path.dirname(os.path.join(W, sf))
                p = "-"
                for _ in range(3):
                    if os.path.exists(os.path.join(dd, "base_outcomes.json")):
                        p = os.path.join(dd, "base_outcomes.json")
                        break
                    dd = os.path.dirname(dd)
            bo = json.load(open(p)) if os.path.exists(p) else {}
            plain_cache[k] = {n: (v[1] if isinstance(v, list) else 0) for n, v in bo.items()}
        return plain_cache[k]

    def edited_of(project, rid, parent):
        import subprocess
        src = os.path.join(W, project, "src")
        out_ = subprocess.run(["git", "-C", src, "diff", "--name-only", parent, rid], capture_output=True,
                              text=True).stdout.split()
        return {f for f in out_ if f.endswith(".py")}

    check = {"n": 0, "selected_equal": 0, "missed_equal": 0, "mv_equal": 0, "ts_absdiff_max": 0.0, "not_equal": []}
    newT, newT_hi = {}, {}
    moved = []
    hows = collections.Counter()
    for k, tr in T.items():
        b, rid, sc = k
        rk = (b, rid)
        if rk not in NR:
            newT[k] = newT_hi[k] = tr
            continue
        r6 = rowof.get(rk)
        ushare = (r6 or NR[rk]).get("universe_s")
        plain = plain_of(b, rid, tr["project"])
        session = bool(r6 is not None and b == "B3" and r6.get("collect_failure") == "session")
        ol = tr.get("line") or {}
        edited = edited_of(tr["project"], rid, (r6 or NR[rk]).get("parent")) if (b == "B1" and sc == "F") else ()
        if ol.get("changed"):            # the re-scoring checked on the stored drop
            e2 = rescore(tr, ol["dropped_raw"], plain, ushare, session, edited)
            st = ol["entry"]
            check["n"] += 1
            check["selected_equal"] += e2["selected"] == st.get("selected")
            check["missed_equal"] += sorted(e2["missed"]) == sorted(st.get("missed") or [])
            check["mv_equal"] += sorted(e2["missed_visible"]) == sorted(st.get("missed_visible") or [])
            if st.get("time_share") is not None and e2["time_share"] is not None:
                dts = abs(e2["time_share"] - st["time_share"])
                check["ts_absdiff_max"] = max(check["ts_absdiff_max"], dts)
                if dts > 0.0006:
                    check.setdefault("ts_differ", []).append(f"{b} {rid[:30]} {sc}: stored {st['time_share']}, "
                                                             f"re-scored {e2['time_share']}, ushare {ushare}, "
                                                             f"plain {len(plain)}")
            if e2["selected"] != st.get("selected") or sorted(e2["missed"]) != sorted(st.get("missed") or []):
                check["not_equal"].append(f"{b} {rid[:12]} {sc}")
        tme = ((NR[rk].get(sc) or {}).get("tools") or {}).get("testmon")
        sf = sel_files.get((b, rid, sc))
        tm = json.load(open(os.path.join(W, sf))) if sf and os.path.exists(os.path.join(W, sf)) else None
        x6 = (r6 or {}).get(sc) or {}
        rr = (x6.get("selections_rerun") or {}).get("file")
        raw = json.load(open(os.path.join(W, rr))).get("v2.6.0") if rr and os.path.exists(os.path.join(W, rr)) else None
        of = (x6.get("selections") or {}).get("file")
        have_old = _have(json.load(open(os.path.join(W, of)))) if of and os.path.exists(os.path.join(W, of)) else None
        lo, hi, how = _line_new(tr, tme, tm, plain, ushare, session, (raw, have_old, bool(ol.get("testmon_valid"))), edited)
        hows[f"{b} {tr['project']}: {how}"] += 1
        t_lo, t_hi = dict(tr), dict(tr)
        t_lo["line"], t_hi["line"] = lo, hi
        newT[k], newT_hi[k] = t_lo, t_hi
        oe, ne, he = S10.entry(tr, "line"), S10.entry(t_lo, "line"), S10.entry(t_hi, "line")
        sig = lambda e: (e.get("selected"), e.get("time_share"), e.get("missed_visible"), e.get("missed"))
        if sig(oe) != sig(ne) or sig(oe) != sig(he):
            moved.append({"key": f"{b} {tr['project']} {rid[:12]} {sc}", "how": how, "old": oe, "new": ne, "new_hi": he,
                          "old_why": ol.get("why"), "new_why": lo.get("why"),
                          "old_dropped": len(ol.get("dropped_raw") or []), "new_dropped": len(lo.get("dropped_raw") or []),
                          "new_dropped_hi": len(hi.get("dropped_raw") or [])})
        continue
    # the case rows' testmon entries replaced (A2's testmon column)
    replaced = collections.Counter()
    for c in cases:
        rk = (c["bench"], c["row"]["id"])
        if rk in NR:
            c["row"] = _put_testmon(c["row"], NR[rk])
            replaced[f"{c['bench']} {c['project']} {c['sc']}"] += 1
    SA._VIS.clear()

    def tables(TT, cs):
        S10.install(TT)
        head, tab, drops, nrep = S10.safety(TT, bad, cs, False)
        groups = collections.defaultdict(list)
        for c in cs:
            if (c["bench"], c["row"]["id"], c["sc"]) in TT:
                groups[(c["bench"], c["sc"])].append(c)
        cost = {}
        for (b, sc), g in sorted(groups.items()):
            for var in ("default", "line"):
                S10.CUR["var"] = var
                a = SA.a2(g, "testmon", "share", label=f"{b} {sc} {var}")
                cost[f"{b} {sc} {var}"] = {k: a.get(k) for k in ("n", "valuerts_mean", "valuerts_median", "other_mean",
                                                                 "other_median", "lower", "equal", "higher", "p")}
        S10.CUR["var"] = None
        cls = {(x["bench"], x["id"]): x["class"]
               for x in json.load(open(os.path.join(RES, "b1", "import_time_split.json")))["changes"]}
        kind = {}
        for (b, sc), g in sorted(groups.items()):
            by = collections.defaultdict(list)
            for c in g:
                by[cls.get((b, c["id"]), "not classified")].append(TT[(b, c["row"]["id"], sc)])
            for kk, rs in sorted(by.items()):
                cell = {}
                for var in ("default", "line"):
                    xs = [S10.entry(r, var).get("time_share") for r in rs if S10.entry(r, var).get("time_share") is not None]
                    cell[var] = (statistics.mean(xs), statistics.median(xs), len(xs)) if xs else None
                kind[f"{b} {sc} | {kk}"] = cell
        comp = {}
        for (b, sc), g in sorted(groups.items()):
            br = [c for c in g if c.get("breaking")]
            for rule, key in (("visible", "missed_visible"), ("original", "missed")):
                d_ = sum(1 for c in br if not S10.entry(TT[(b, c["row"]["id"], sc)], "default").get(key))
                l_ = sum(1 for c in br if not S10.entry(TT[(b, c["row"]["id"], sc)], "line").get(key))
                comp[f"{b} {sc} {rule}"] = {"breaking": len(br), "complete_default": d_, "complete_line": l_,
                                            "made_incomplete": d_ - l_}
        valid = collections.Counter(("valid" if (r.get("line") or {}).get("testmon_valid") else
                                     (r.get("line") or {}).get("why") or "no line entry") for r in TT.values())
        return {"table": tab, "drops_line": [f"{k[0]} {p} {k[1][:12]} {k[2]}: {t} ({w})" for k, p, t, w in drops["line"]],
                "cost": cost, "kind": kind, "complete": comp, "valid": dict(valid)}

    old_cases = S10.cases_all()
    SA._VIS.clear()
    old = tables(T, old_cases)
    SA._VIS.clear()
    new = tables(newT, cases)
    SA._VIS.clear()
    new_hi = tables(newT_hi, cases)
    res = {"written": now(), "check_on_stored_drops": check, "rows_moved": moved, "replaced_case_scenarios": dict(replaced),
           "re_recorded_trace_rows": sum(1 for k in T if (k[0], k[1]) in NR), "how": dict(hows),
           "old": old, "new": new, "new_hi": new_hi,
           "committed_md": "results/stats/LINE_LEVEL_ESTIMATE.md (e5fcf6df9)"}
    dump(out, "line", res)
    print(json.dumps({"check": check, "moved": len(moved), "replaced": dict(replaced), "how": dict(hows),
                      "old_complete": old["complete"], "new_complete": new["complete"], "hi_complete": new_hi["complete"],
                      "old_drops": len(old["drops_line"]), "new_drops": len(new["drops_line"]),
                      "hi_drops": len(new_hi["drops_line"])}, indent=1))


# =================================================================================================================== 5
def freeze(out):
    d = json.load(open(os.path.join(RES, "b1c", "freeze_20261224.json")))
    res = {"written": now(), "freeze_written": d["written"], "rule": d["rule"], "projects": {}, "all": {}}
    alltool = collections.defaultdict(collections.Counter)
    allwhy = collections.defaultdict(collections.Counter)
    for p, P in d["projects"].items():
        out_p = {"pairs": P["n_pairs"], "scored_rerun_rows_md": P.get("scored_rerun_rows"), "tools": {}}
        for t in ("proviso", "testmon"):
            c = collections.Counter()
            why = collections.Counter()
            for x in P["pairs"]:
                te = x["tools"].get(t) or {}
                sb = te.get("superseded_because") or []
                c["pairs"] += 1
                c["rerun_after_flag"] += bool(te.get("rerun"))
                c["after_harness_fault"] += bool(te.get("after_harness_fault"))
                c["any_rerun"] += bool(sb)
                c["flag_only"] += bool(te.get("rerun")) and not te.get("after_harness_fault")
                c["harness_only"] += bool(te.get("after_harness_fault")) and not te.get("rerun")
                c["both"] += bool(te.get("rerun")) and bool(te.get("after_harness_fault"))
                for s in sorted(set(_why(s) for s in sb)):
                    why[s] += 1
            out_p["tools"][t] = {"counts": dict(c), "reasons_pairs": why.most_common()}
            alltool[t].update(c)
            allwhy[t].update(why)
        sp = os.path.join(RES, "b1c", p, "superseded.jsonl")
        if os.path.exists(sp):
            ls = [x for x in jl(sp) if "rank" in x or "id" in x]
            ids = {str(x.get("id") or x.get("rank")) for x in ls}
            out_p["plain_superseded"] = {"lines": len(ls), "pairs": len(ids),
                                         "reasons": collections.Counter(re.split(r" \(", x.get("why") or "?", 1)[0][:110]
                                                                     for x in ls).most_common()}
        else:
            out_p["plain_superseded"] = {"lines": 0, "pairs": 0, "reasons": []}
        res["projects"][p] = out_p
    res["all"] = {t: {"counts": dict(alltool[t]), "reasons_pairs": allwhy[t].most_common()} for t in alltool}
    dump(out, "freeze", res)
    print(json.dumps(res["all"], indent=1)[:3000])


def _why(s):
    s = re.sub(r"^tools_(superseded|pertool)\.jsonl: ", "", s)
    s = re.split(r"[;(]", s, 1)[0].strip()
    return s[:120]


# =================================================================================================================== 6
_UNREC = re.compile(rb'"unrecorded": true')


def unrecorded_ids(path):
    """Map ids whose entry has "unrecorded": true, found in the raw text (no full decode of large maps); each entry
    found is decoded on its own and checked."""
    out, bad = [], 0
    with open(path, "rb") as fh:
        mm = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
        for m in _UNREC.finditer(mm):
            ob = mm.rfind(b'{"funcs"', 0, m.start())     # the entry: "KEY": {"funcs": ..., "unrecorded": true}
            ks = mm.rfind(b'}, "', 0, ob) + 3                # the previous entry's end, then the key's opening quote
            end = mm.find(b"}", m.end())
            try:
                v = json.loads(b"{" + mm[ks:end + 1] + b"}")
                (k, e), = v.items()
                if e.get("unrecorded") is True:
                    out.append(k)
                else:
                    bad += 1
            except (ValueError, TypeError):
                bad += 1
        mm.close()
    return out, bad


def setup(out, projects=None):
    res = {"written": now(), "projects": {}}
    for p in projects or B1P:
        rows = [r for r in jl(os.path.join(RES, "b1", p, "rerun-v2.6.0", "rows.jsonl")) if r.get("status") == "ok"]
        per, nun, nsel, bad_all, n_maps = [], [], [], 0, 0
        top = collections.Counter()
        tests = set()
        for r in rows:
            mp = (r.get("rerun") or {}).get("map")
            if not mp or not os.path.exists(os.path.join(W, mp)):
                continue
            ids, bad = unrecorded_ids(os.path.join(W, mp))
            n_maps += 1
            bad_all += bad
            nun.append(len(ids))
            ids = set(ids)
            bo_p = os.path.join(os.path.dirname(os.path.join(W, mp)), "base_outcomes.json")
            if not os.path.exists(bo_p):
                bo_p = os.path.join(W, p, "b1", r["id"][:12], "base_outcomes.json")
            bo = json.load(open(bo_p)) if ids else {}
            tot = r.get("universe_s") or 0
            for sc in ("S", "F"):
                x = r.get(sc) or {}
                e = (x.get("tools") or {}).get("proviso")
                if not isinstance(e, dict) or "selected" not in e or x.get("timeout"):
                    continue
                ref = (x.get("selections_rerun") or {}).get("file")
                if not ref or not tot:
                    continue
                sel = json.load(open(os.path.join(W, ref))).get("v2.6.0", "missing")
                if sel == "missing":
                    continue
                if sel is None:
                    per.append({"full": True, "share": 0.0, "n": 0})
                    continue
                hit = ids & set(sel)
                s = 0.0
                for n in hit:
                    t = bo.get(n)
                    if t and t[0]:
                        s += (t[1] or 0) / tot
                        top[n.split("[", 1)[0]] += (t[1] or 0) / tot
                tests |= hit
                nsel.append(len(hit))
                per.append({"full": False, "share": s, "n": len(hit), "id": f"{r['id'][:12]} {sc}"})
        sh = [x["share"] for x in per]
        nf = [x["share"] for x in per if not x["full"]]
        mx = max(per, key=lambda x: x["share"]) if per else None
        res["projects"][p] = {
            "rows": len(rows), "maps": n_maps, "scenarios": len(per), "full_suite": sum(x["full"] for x in per),
            "share_mean": statistics.mean(sh) if sh else None, "share_max": max(sh) if sh else None,
            "share_max_at": mx.get("id") if mx else None, "share_median": statistics.median(sh) if sh else None,
            "share_mean_non_full": statistics.mean(nf) if nf else None,
            "scenarios_with_any": sum(1 for x in per if x["n"]),
            "unrecorded_per_map_mean": statistics.mean(nun) if nun else None,
            "unrecorded_per_map_max": max(nun) if nun else None,
            "selected_unrecorded_per_scenario_mean": statistics.mean(nsel) if nsel else None,
            "distinct_tests_selected": len(tests), "decode_failures": bad_all,
            "top_groups_mean_share": [(g, s / max(1, len(per))) for g, s in top.most_common(3)]}
        print(now(), p, json.dumps({k: v for k, v in res["projects"][p].items() if k != "top_groups_mean_share"}),
              flush=True)
    dump(out, "setup", res)


# =============================================================================================================== write
def _pc(x, nd=1):
    return "–" if x is None else f"{100 * x:.{nd}f}%"


def write(out):
    J = {k: (json.load(open(os.path.join(out, f"audit_1225_{k}.json")))
             if os.path.exists(os.path.join(out, f"audit_1225_{k}.json")) else None)
         for k in ("x3", "pyg", "line", "freeze", "setup")}
    L = ["Scoring rule: missed_visible (visible rule) is the main rule; the original rule (missed) is given beside it "
         "in brackets. Items 2, 3c, 5 and 6 report no completeness, so the rule applies to item 4 only.", "",
         "# Paper audit follow-ups, 25 Dec 2026 (items 2-6)", "",
         f"Written {now()} by `research/v2/audit_1225.py` from stored rows, maps, selection side files and databases "
         "(opened read-only). No tool or test run, no row changed, no src change. Numbers: results/stats/"
         "audit_1225_<part>.json.", ""]
    x = J["x3"]
    if x:
        t = x["totals"]
        e = t["earlier"]
        L += ["## 2. X3 compile check on the v2.6.0 default rows (rerun-v2.6.0)", "",
              "Check: stats_explore.classify_one (full=True), STATS.md X3's code, unchanged; the frame is the B1 "
              "pair-scenarios whose v2.6.0 ValueRTS entry has skipped_func > 0; the selection is the stored v2.6.0 list "
              "(selections_rerun, key v2.6.0); the map is the one the rerun used (row rerun.map). "
              f"dc_engine read from {t['impact_module']} (ValueRTS's own verdict, _func_code).", "",
              "| | expected | now (v2.6.0 rows) | earlier X3 (v2.5.1 rows, " + e["written"][:10] + ") |",
              "|---|---|---|---|",
              f"| pair-scenarios in the frame | 130 | {t['frame']} | {e['totals']['frame']} |",
              f"| classified (errors) | | {t['classified']} ({len(t['errors'])}) | {e['totals']['classified']} |",
              f"| skipped tests, stored skipped_func | 119,146 | {t['stored_skipped_func_sum']:,} | |",
              f"| skipped tests, recomputed | | {t['tests']:,} | {e['totals']['tests']:,} |",
              f"| recomputed = stored, pair-scenarios | | {t['match_stored']} of {t['classified']} | "
              f"{e['totals']['match_stored']} of {e['totals']['classified']} |",
              f"| every modified function a skipped test reached unchanged after compilation: pair-scenarios | | "
              f"{t['pairs_all_unchanged']} of {t['classified']} | {e['totals']['pairs_all_unchanged']} |",
              f"| same: tests | | {t['tests_all_unchanged']:,} of {t['tests']:,} | {e['totals']['tests_all_unchanged']:,} |",
              f"| failing tests among the skipped | | {len(t['failing_skipped'])} | 0 |",
              f"| pair-scenarios with a confirmed failing test | | {t['pairs_with_failing']} | {e['totals']['pairs_with_failing']} |",
              f"| ValueRTS verdict vs independent check, functions disagreeing | | "
              f"{len(t['valuerts_vs_independent_disagree'])} | 0 |", ""]
        if t["mismatch"]:
            L += ["Recomputed against stored: " + "; ".join(t["mismatch"]) + ".", ""]
        if t["pairs_some_differ"]:
            L += ["Pair-scenarios with a function that differs: " + "; ".join(t["pairs_some_differ"]) + ".", ""]
        if t["errors"]:
            L += ["Errors: " + "; ".join(t["errors"]) + ".", ""]
        L += [f"Frame against the earlier run: only in the earlier frame: {', '.join(e['only_earlier']) or 'none'}; "
              f"only now: {', '.join(e['only_now']) or 'none'}.", "",
              "| Project | pair-scenarios now / earlier | skipped now (stored) / earlier | all unchanged now | with a failing test |",
              "|---|---|---|---|---|"]
        for p in sorted(set(t["per_project"]) | set(e["per_project"])):
            a = t["per_project"].get(p, {})
            b = e["per_project"].get(p, {})
            L.append(f"| {p} | {a.get('pairs', 0)} / {b.get('pairs', 0)} | {a.get('skipped', 0):,} ({a.get('stored', 0):,}) / "
                     f"{b.get('skipped', 0):,} | {a.get('unchanged', 0):,} | {a.get('with_failing', 0)} |")
        L.append("")
    y = J["pyg"]
    if y:
        L += ["## 3. pygments 4a8a7b2c28b4, scenario S", "",
              "(a) The three changed import-time values account for 237 of the 240 selected tests: 235 read "
              "`pygments.styles:STYLES` and `pygments.styles:_STYLE_NAME_TO_MODULE_MAP`; 2 are selected for the new "
              "source file (a text match on `__import__` in two data files) and 3 are always-run tests with no map "
              "record (scratchpad PYGMENTS_EXAMPLE_4a8a7b2c.md, a rebuilt attribution, not stored reasons).", "",
              "(b) The stored changed values: `pygments.styles:STYLES`, `pygments.styles:STYLE_MAP`, "
              "`pygments.styles:_STYLE_NAME_TO_MODULE_MAP` (STYLE_MAP has no package-side reader).", "",
              f"(c) Universe {y['universe']:,} (base_outcomes.json, every test passed at the parent) against "
              f"{y['db_tests']:,} test names in testmon's stored database `{y['database']}` (metadata tests_all "
              f"{y['db_metadata_tests_all']}; pygments was not re-recorded on 24 Dec). The 25 is a net figure: "
              f"**{len(y['universe_not_in_db'])} universe tests are not in the database** and "
              f"**{len(y['db_not_in_universe'])} database tests are not in the universe** "
              f"({y['universe']:,} - {len(y['universe_not_in_db'])} + {len(y['db_not_in_universe'])} = "
              f"{y['universe'] - len(y['universe_not_in_db']) + len(y['db_not_in_universe']):,}).", "",
              f"- {len(y['universe_not_in_db'])} not run under testmon (data-file tests of files without an extension): "
              f"all are tests/examplefiles data-file items whose file name has no dot ({y['universe_not_in_db_no_extension']}"
              f" of {len(y['universe_not_in_db'])}). The harness leaves these files out of testmon's recording "
              "(pipeline.py, pygments `testmon_ignore_noext`: `--ignore=` for each, because pytest-testmon 2.2.0 "
              "raises IndexError in SourceTree.get_file, `filename.rsplit('.', 1)[1]`), and counts them as always "
              f"selected by testmon: {y['universe_not_in_db_in_testmon_always_added']} of them are in the pair's "
              f"testmon_always_added list ({y['testmon_always_added']} entries). Examples: " +
              ", ".join(f"`{n}`" for n in y["universe_not_in_db"][:4]) + ".",
              f"- {len(y['db_not_in_universe'])} skipped at the parent by a mark, so the plain run's universe (passed "
              "tests) leaves them out while testmon's database keeps skipped tests: " +
              "; ".join(f"`{n}` ({'its function has ' + v if v else 'srcinfo example files: skip mark in all_example_files()'})"
                        for n, v in y["db_not_in_universe_skip_mark"].items()) + ".",
              "- Parametrised ids that differ between the runs, tests erroring at collection: none (every other id "
              "matches by name).", ""]
    z = J["line"]
    if z:
        o, n, h = z["old"], z["new"], z["new_hi"]
        ck = z["check_on_stored_drops"]
        L += ["## 4. LINE_LEVEL_ESTIMATE with testmon's 24 Dec re-recorded entries", "",
              "_An estimate that borrows testmon's line data; not a ValueRTS result (PLAN.md 10b). Exploratory._", "",
              f"Re-recorded cases: B1 datasette, B1b sphinx and pylint-4339, B3 sphinx; {z['re_recorded_trace_rows']} "
              f"traced scenarios of them ({z['how']}); case scenarios whose testmon entry was replaced: "
              f"{z['replaced_case_scenarios']}. The trace's scoring context is not stored, so the dropped tests are "
              "re-scored from the trace row's v2.6.0 entry (script docstring). **Uncertain: the B1b and B3 sphinx traces ran on "
              "the cloud and their per-test side files (only_func) are not on this machine** (results/cloud/trace10 holds "
              "the rows only; ssh to the cloud did not answer), so for those rows the estimate is a range: **new** = the "
              "stored drop's tests the new testmon selection lacks (certainly dropped), **new, upper** = at most only_func-"
              "count tests dropped from the candidates, failing ones first, then the longest: the largest effect possible. "
              "B1 datasette and B1b pylint-4339 are exact (side files here). "
              f"Check of the re-scoring on the {ck['n']} stored line entries that changed: selected equal "
              f"{ck['selected_equal']}, missed equal {ck['missed_equal']}, missed_visible equal {ck['mv_equal']}, largest "
              f"time-share difference {ck['ts_absdiff_max']:.4f}"
              + (f" ({'; '.join(ck.get('ts_differ', []))})" if ck.get("ts_differ") else "")
              + (f"; not equal: {', '.join(ck['not_equal'])}" if ck["not_equal"] else "") + ". "
              f"Rows whose line entry moved: {len(z['rows_moved'])}. LINE_LEVEL_ESTIMATE.md is not regenerated (a "
              "re-scoring, not sim10's run); 'old' below is sim10's tables recomputed here on the stored rows (equal to the "
              "committed md).", "",
              "**Points of share saved on function-body commits** (by-kind table, 'function body only': default mean "
              "minus line-level mean):", "",
              "| Bench Sc | n | old: default / line / saved | new: line / saved | new, upper: line / saved |",
              "|---|---|---|---|---|"]
        for k in sorted(o["kind"]):
            if "function body only" not in k:
                continue
            a_, b_, c_ = o["kind"][k], n["kind"].get(k), h["kind"].get(k)
            sv = lambda c: f"{100 * (c['default'][0] - c['line'][0]):.2f} pp"
            L.append(f"| {k.split(' | ')[0]} | {a_['default'][2]} | {_pc(a_['default'][0])} / {_pc(a_['line'][0])} / {sv(a_)} | "
                     f"{_pc(b_['line'][0])} / {sv(b_)} | {_pc(c_['line'][0])} / {sv(c_)} |")
        L += ["", "Mean test-time share, all rows (sim10's cost table; ValueRTS default -> line, testmon beside; p: A2's "
              "Wilcoxon, line variant):", "",
              "| Bench Sc | old: ValueRTS / testmon / p | new: ValueRTS / testmon / p | new, upper: ValueRTS / p |",
              "|---|---|---|---|"]
        for k in sorted({x.rsplit(" ", 1)[0] for x in o["cost"]}):
            od, ol = o["cost"].get(k + " default", {}), o["cost"].get(k + " line", {})
            nd, nl = n["cost"].get(k + " default", {}), n["cost"].get(k + " line", {})
            hl = h["cost"].get(k + " line", {})
            pv = lambda x: "–" if x is None else f"{x:.4f}"
            L.append(f"| {k} | {_pc(od.get('valuerts_mean'))} -> {_pc(ol.get('valuerts_mean'))} / {_pc(ol.get('other_mean'))} / "
                     f"{pv(ol.get('p'))} | {_pc(nd.get('valuerts_mean'))} -> {_pc(nl.get('valuerts_mean'))} / "
                     f"{_pc(nl.get('other_mean'))} / {pv(nl.get('p'))} | {_pc(hl.get('valuerts_mean'))} / {pv(hl.get('p'))} |")
        L += ["", f"**Failing tests dropped**: {len(o['drops_line'])} -> {len(n['drops_line'])} (upper "
              f"{len(h['drops_line'])}).", ""]
        for lab, x_ in (("new", n), ("new, upper", h)):
            gone = sorted(set(o["drops_line"]) - set(x_["drops_line"]))
            add = sorted(set(x_["drops_line"]) - set(o["drops_line"]))
            L.append(f"- {lab}: no longer dropped: {'; '.join(gone) or 'none'}; newly dropped: {'; '.join(add) or 'none'}")
        L += ["", "**Cases made incomplete** (counted breaking cases complete under v2.6.0 default minus those complete "
              "under the line-level estimate) [original rule in brackets]:", "",
              "| Bench Sc | breaking | old | new | new, upper |", "|---|---|---|---|---|"]
        for k in sorted({x.rsplit(" ", 1)[0] for x in o["complete"]}):
            c3 = [(x_["complete"].get(k + " visible", {}), x_["complete"].get(k + " original", {})) for x_ in (o, n, h)]
            L.append(f"| {k} | {c3[0][0]['breaking']} | " + " | ".join(
                f"{v.get('made_incomplete')} [{w.get('made_incomplete')}]" for v, w in c3) + " |")
        L += ["", f"testmon entry validity in the trace rows: old {o['valid']}; new {n['valid']}.", ""]
        if z["rows_moved"]:
            L += ["Rows whose line entry moved (first 12):", ""] + [
                f"- {m['key']} ({m['how']}): dropped {m['old_dropped']} -> {m['new_dropped']} (upper {m['new_dropped_hi']}); "
                f"share {_pc(m['old'].get('time_share'))} -> {_pc(m['new'].get('time_share'))} (upper "
                f"{_pc(m['new_hi'].get('time_share'))})" for m in z["rows_moved"][:12]] + [""]
    f = J["freeze"]
    if f:
        L += ["## 5. B1c reruns per project and tool (FREEZE_20261224.md and the rows it names)", "",
              f"From results/b1c/freeze_20261224.json ({f['freeze_written']}); rule: {f['rule']}. Per pair and tool: "
              "**flag rerun** = the scored row replaced an earlier one after a flag (tools_pertool.jsonl / "
              "tools_superseded.jsonl kind [flag]; the md's 'scored rerun rows'); **after a harness fault** = an earlier "
              "row was superseded for a harness fault ([harness]); a pair can have both. Test-set (plain-run) reruns: "
              "results/b1c/<p>/superseded.jsonl, lines and distinct pairs.", "",
              "| project | pairs | ValueRTS: flag rerun / after harness fault / any | testmon: flag rerun / after harness "
              "fault / any | plain run superseded: lines (pairs) |", "|---|---|---|---|---|"]
        for p, P in f["projects"].items():
            a, b = P["tools"]["proviso"]["counts"], P["tools"]["testmon"]["counts"]
            L.append(f"| {p} | {P['pairs']} | {a['rerun_after_flag']} / {a['after_harness_fault']} / {a['any_rerun']} | "
                     f"{b['rerun_after_flag']} / {b['after_harness_fault']} / {b['any_rerun']} | "
                     f"{P['plain_superseded']['lines']} ({P['plain_superseded']['pairs']}) |")
        a, b = f["all"]["proviso"]["counts"], f["all"]["testmon"]["counts"]
        L += [f"| all | {a['pairs']} | {a['rerun_after_flag']} / {a['after_harness_fault']} / {a['any_rerun']} | "
              f"{b['rerun_after_flag']} / {b['after_harness_fault']} / {b['any_rerun']} | "
              f"{sum(P['plain_superseded']['lines'] for P in f['projects'].values())} "
              f"({sum(P['plain_superseded']['pairs'] for P in f['projects'].values())}) |", "",
              "Why (pairs per recorded reason, all projects):", ""]
        for t, lab in (("proviso", "ValueRTS"), ("testmon", "testmon")):
            L += [f"**{lab}**:", ""] + [f"- {c}: {w}" for w, c in f["all"][t]["reasons_pairs"]] + [""]
        L += ["**Plain run (test set)**, per project:", ""]
        for p, P in f["projects"].items():
            if P["plain_superseded"]["lines"]:
                L.append(f"- {p}: " + "; ".join(f"{c}x {w}" for w, c in P["plain_superseded"]["reasons"]))
        L.append("")
    s = J["setup"]
    if s:
        L += ["## 6. B1: test time added by always-run tests whose body never ran in recording", "",
              "How the map records them (covplugin.py v2.6.2, pytest_sessionfinish, about line 725): a test whose set-up "
              "failed (`_setup_failed`: a setup report that failed) or that was collected but never reported gets "
              "`{\"funcs\": [], \"always\": true, \"ok\": false, \"unrecorded\": true}`; impact.py's `dep.always` then "
              "selects it on any change. The map does not keep which of the two happened, so the figure below is "
              "**set-up failed or not reported** (uncertain split). ALWAYS_RUN_1225.md (always_run_1225.py) skips these "
              "entries (`unrecorded` -> continue); its share rule is used here: base seconds of selected tests that "
              "passed in the plain run over the row's universe_s, a full-suite selection counting 0; rows "
              "results/b1/<p>/rerun-v2.6.0 (v2.6.0 default), scenarios S and F; the row's rerun map.", "",
              "| project | scenarios (full suite) | mean share | max share (at) | mean, non-full only | scenarios with any "
              "| unrecorded entries per map, mean / max | distinct tests selected |", "|---|---|---|---|---|---|---|---|"]
        for p, v in s["projects"].items():
            L.append(f"| {p} | {v['scenarios']} ({v['full_suite']}) | {_pc(v['share_mean'], 3)} | {_pc(v['share_max'], 3)} "
                     f"({v['share_max_at']}) | {_pc(v['share_mean_non_full'], 3)} | {v['scenarios_with_any']} | "
                     f"{'–' if v['unrecorded_per_map_mean'] is None else round(v['unrecorded_per_map_mean'], 1)} / "
                     f"{v['unrecorded_per_map_max']} | {v['distinct_tests_selected']} |")
        fails = sum(v["decode_failures"] for v in s["projects"].values())
        L += ["", f"Entries found in the raw map text that did not decode as an unrecorded entry: {fails}.", ""]
    open(os.path.join(out, "AUDIT_1225.md"), "w").write("\n".join(L) + "\n")
    print("written", os.path.join(out, "AUDIT_1225.md"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    os.makedirs(a[1], exist_ok=True)
    if a[0] == "x3":
        x3(a[1], int(a[2]) if len(a) > 2 else None)
    elif a[0] == "pyg":
        pyg(a[1])
    elif a[0] == "line":
        line(a[1])
    elif a[0] == "freeze":
        freeze(a[1])
    elif a[0] == "setup":
        setup(a[1], a[2:] or None)
    elif a[0] == "write":
        write(a[1])
    else:
        sys.exit(__doc__)
