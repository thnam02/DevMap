"""papercheck1224_followup.py (user, 2026-12-24, follow-ups to PAPER_CHECKS_1224, items 3-5). Stored data only; nothing
is run but read-only queries; no B1c row is read. Output: results/papercheck1224/followup.json.

Item 3: NameRTS's incomplete B3 cases as NAMERTS_FINAL counts them (namerts_final.py's rule: the final entry, breaking,
  a failing test in the entry's missed_visible) against CAUSES_ALL_TOOLS (stats_causes.missed on the rows
  papercheck1224_item2.py substitutes), case by case, with the stored fields that decide each difference. The same
  session-level check for the other tools (cases stats_causes leaves out although the entry's missed_visible holds a
  failing test).
Item 4: testmon's B1 import-time misses: the pair's stored testmon database (b1.py prepare_assets: recorded at the
  parent P), copied to /dev/shm and opened read-only; the failing test's files and block counts, and whether any of
  the pair's changed package files has a block in its record (the SQL is printed in the JSON).
Item 5: NameRTS's B1 import-time cases (CAUSES_ALL_TOOLS): changed lines per pair (git diff --numstat P..C in the
  project's tree on the PC: package .py files, which scenario S applies, and all files), the failing test, NameRTS's
  final selection (isolated entry where the pair has one), whether the failing item is a file NameRTS can select, and
  for each changed package file whether NameRTS's stored dependency record (nr-cache/dependencies.json) names it as a
  dependency of any file.

  python papercheck1224_followup.py          -> results/papercheck1224/followup.json
"""
import array
import collections
import glob
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
W = os.path.expanduser("~/proviso-work/v2")
SHM = "/dev/shm/pcfu"
OUT = os.path.join(RES, "papercheck1224", "followup.json")
CJ = os.path.join(RES, "stats", "explore_part8_causes.namerts_final.json")


# ============================================================================================== item 3, two sides
def side_final():
    """namerts_final.py's per-case rule (B3), its functions used unchanged"""
    import namerts_final as NF
    import nriso_compare as NC
    import paper_checks as PC
    import stats_ab as SA
    PC.with_rowset("v2.6.0")
    cs = SA.load()
    cs = cs[0] if isinstance(cs, tuple) else cs
    ps, _ = NC.pairs()
    idx = NF.iso_index(ps, NC.memory_skipped())
    out = {"B3": {}, "B1": {}}
    for c in cs:
        if c["bench"] not in ("B3", "B1"):
            continue
        sc = c["sc"]
        x = c["row"].get(sc) or {}
        stored = (x.get("tools") or {}).get("namerts")
        iso = NF.find_iso(idx, c["bench"], c["project"], str(c["id"]))
        e = (iso or {}).get(sc) if iso else None
        if iso and not NF.usable(e):
            e = None
        mode = "isolated" if e else "single-process"
        e = e or stored
        fail = set(x.get("failing") or [])
        rec = {"project": c["project"], "sc": sc, "mode": mode, "failing_n": len(fail), "usable": NF.usable(e),
               "collect_failure": c["row"].get("collect_failure"),
               "selected_n": None if not NF.usable(e) else (e.get("selected") if isinstance(e.get("selected"), int)
                                                             else len(e.get("selected") or [])),
               "selected_files": (e or {}).get("selected_files") if mode == "isolated" else None,
               "error": (e or {}).get("error"), "did_not_run": bool((e or {}).get("did_not_run"))}
        if NF.usable(e) and fail:
            rec["missed_visible_n"] = len(set(e.get("missed_visible") or []) & fail)
            rec["missed_original_n"] = len(set(e.get("missed") or []) & fail)
            rec["failing"] = sorted(fail)[:5]
        if c["bench"] == "B1" and not (NF.usable(e) and fail and rec["missed_visible_n"] == len(fail)):
            continue    # B1: only the cases where no failing test is selected (item 5)
        out[c["bench"]][str(c["id"])] = rec
    json.dump(out, open(os.path.join(SHM, "final.json"), "w"), default=str)


def side_causes():
    """stats_causes.missed on the rows papercheck1224_item2.py (write mode) substitutes, every tool on B3"""
    sys.argv = ["papercheck1224_item2.py", "write"]
    import papercheck1224_item2  # noqa: F401  (installs its load: NameRTS's final rows)
    import stats_ab as SA
    import stats_causes as SC
    cs, _ = SA.load()
    out = {}
    for c in cs:
        if c["bench"] != "B3":
            continue
        r6 = SC.rerun_row(c, "rerun-v2.6.0")
        rec = {}
        for tool in ("proviso", "testmon", "namerts", "ekstap"):
            row = r6 if tool == "proviso" else c["row"]
            m = SC.missed(c, row, "A", tool)
            A = (row or {}).get("A") or {}
            e = (A.get("tools") or {}).get(tool)
            e = e if isinstance(e, dict) else {}
            fail = set(A.get("failing") or [])
            rec[tool] = {"causes_mv_n": None if m is None else len(m[0]),
                         "entry_mv_n": len(set(e.get("missed_visible") or []) & fail),
                         "entry_has_result": bool(e) and "error" not in e and not e.get("did_not_run"),
                         "collect_failure": (row or {}).get("collect_failure"),
                         "shows_error": "shows_error" in (((row or {}).get("b3") or {}).get(tool) or {}),
                         "mode": e.get("namerts_mode", "single-process") if tool == "namerts" else None}
        out[str(c["id"])] = rec
    json.dump(out, open(os.path.join(SHM, "causes.json"), "w"), default=str)


def item3(F, C):
    cj = json.load(open(CJ))
    stored = {x["id"] for x in cj["cases"] if x["tool"] == "namerts" and x["bench"] == "B3"}
    fin = {i for i, r in F["B3"].items() if r["usable"] and r["failing_n"] and r.get("missed_visible_n")}
    cau = {i for i, r in C.items() if r["namerts"]["causes_mv_n"]}
    ran = sum(r["usable"] for r in F["B3"].values())
    diff = []
    for i in sorted(fin ^ cau):
        f, c = F["B3"][i], C[i]["namerts"]
        if i in fin and f["collect_failure"] == "session" and not c["causes_mv_n"]:
            why = ("session-level collection failure: NameRTS's entry has missed_visible = every failing test (b3.py "
                   "session_visible: an empty selection does not show the session's error); stats_causes.missed takes "
                   "visible.b3_missed_visible, which returns None for a session-level case, and turns None into no "
                   "missed test, so CAUSES counts the case complete")
        else:
            why = "other (see fields)"
        diff.append({"case": i, "in": "NAMERTS_FINAL only" if i in fin else "CAUSES only", "project": f["project"],
                     "mode": f["mode"], "failing": f["failing_n"], "selected": f["selected_n"],
                     "missed_visible": f.get("missed_visible_n"), "missed_original": f.get("missed_original_n"),
                     "collect_failure": f["collect_failure"], "why": why})
    others = collections.Counter()
    other_cases = collections.defaultdict(list)
    for i, r in C.items():
        for t, v in r.items():
            if v["entry_has_result"] and v["entry_mv_n"] and not v["causes_mv_n"]:
                others[t] += 1
                other_cases[t].append({"case": i, "collect_failure": v["collect_failure"], "entry_mv": v["entry_mv_n"],
                                       "shows_error": v["shows_error"]})
    return {"b3_cases": len(F["B3"]), "namerts_ran": ran, "namerts_did_not_run": len(F["B3"]) - ran,
            "final_complete": ran - len(fin), "final_incomplete": len(fin), "causes_incomplete_recomputed": len(cau),
            "causes_incomplete_stored_json": len(stored), "recomputed_equals_stored": cau == stored,
            "in_both": len(fin & cau), "differences": diff,
            "differences_by_reason": dict(collections.Counter(d["why"][:40] for d in diff)),
            "all_tools_left_out_by_causes": dict(others), "all_tools_left_out_cases": dict(other_cases)}


# ========================================================================================================= item 4
def _rows(proj):
    out = {}
    for f in sorted(glob.glob(os.path.join(RES, "b1", proj, "rows.w*.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            out[r["id"]] = r
    return out


def _numstat(proj, p, c):
    t = subprocess.run(["git", "-C", os.path.join(W, proj, "src"), "diff", "--numstat", "--no-renames", p, c],
                       capture_output=True, text=True).stdout
    out = []
    for line in t.splitlines():
        a, d, f = line.split("\t")
        out.append((f, 0 if a == "-" else int(a), 0 if d == "-" else int(d)))
    return out


PKG = {"pygments": "pygments/", "sqlglot": "sqlglot/"}
Q_TEST = "SELECT id, test_name, duration, failed FROM test_execution WHERE test_name = ?"
Q_FILES = ("SELECT f.filename, f.method_checksums FROM test_execution te "
           "JOIN test_execution_file_fp tf ON tf.test_execution_id = te.id "
           "JOIN file_fp f ON f.id = tf.fingerprint_id WHERE te.test_name = ? ORDER BY f.filename")
Q_HAS = ("SELECT count(*) FROM test_execution te JOIN test_execution_file_fp tf ON tf.test_execution_id = te.id "
         "JOIN file_fp f ON f.id = tf.fingerprint_id WHERE te.test_name = ? AND f.filename = ?")
Q_ANY = "SELECT count(*) FROM file_fp WHERE filename = ?"
Q_TESTS_WITH = ("SELECT count(DISTINCT te.id) FROM test_execution te JOIN test_execution_file_fp tf "
                "ON tf.test_execution_id = te.id JOIN file_fp f ON f.id = tf.fingerprint_id WHERE f.filename = ?")


def item4():
    cj = json.load(open(CJ))
    cases = [x for x in cj["cases"] if x["tool"] == "testmon" and x["cause"] == "import-time value"]
    out = {"sql": {"test": Q_TEST, "files": Q_FILES, "has_file": Q_HAS, "file_anywhere": Q_ANY,
                   "tests_with_file": Q_TESTS_WITH}, "cases": []}
    for x in cases:
        proj, cid = x["project"], x["id"]
        r = _rows(proj)[cid]
        src = os.path.join(W, proj, "b1", cid[:12], "testmondata")
        rec = {"project": proj, "id": cid, "sc": x["sc"], "parent": r["parent"], "test": x["tests"][0],
               "db": src, "db_stored": os.path.exists(src)}
        tm = r[x["sc"]]["tools"]["testmon"]
        rec["row_testmon"] = {k: tm.get(k) for k in ("selected", "files", "missed_visible", "time_share")}
        ch = [f for f, a, d in _numstat(proj, r["parent"], cid) if f.startswith(PKG[proj]) and f.endswith(".py")]
        rec["changed_package_py"] = ch
        if rec["db_stored"]:
            d = os.path.join(SHM, "db", cid[:12])
            os.makedirs(d, exist_ok=True)
            for f in glob.glob(src + "*"):
                shutil.copy(f, d)
            con = sqlite3.connect(f"file:{os.path.join(d, 'testmondata')}?mode=ro", uri=True)
            rec["db_tests"] = con.execute("SELECT count(*) FROM test_execution").fetchone()[0]
            rec["test_rows"] = con.execute(Q_TEST, (rec["test"],)).fetchall()
            rec["test_files"] = [[fn, len(array.array("i", b)) if b else 0]
                                 for fn, b in con.execute(Q_FILES, (rec["test"],))]
            rec["changed"] = {f: {"blocks_in_test_record": con.execute(Q_HAS, (rec["test"], f)).fetchone()[0],
                                  "file_fp_rows": con.execute(Q_ANY, (f,)).fetchone()[0],
                                  "tests_with_a_block": con.execute(Q_TESTS_WITH, (f,)).fetchone()[0]} for f in ch}
            con.close()
            shutil.rmtree(d)
        out["cases"].append(rec)
    return out


# ========================================================================================================= item 5
def item5(F):
    cj = json.load(open(CJ))
    cases = [x for x in cj["cases"] if x["tool"] == "namerts" and x["cause"] == "import-time value"]
    split = {c["id"]: c for c in json.load(open(os.path.join(RES, "b1", "import_time_split.json")))["changes"]}
    out = []
    for x in cases:
        proj, cid = x["project"], x["id"]
        r = _rows(proj)[cid]
        ns = _numstat(proj, r["parent"], cid)
        pk = [(f, a, d) for f, a, d in ns if f.startswith(PKG.get(proj, proj + "/")) and f.endswith(".py")]
        fin = F["B1"].get(cid) or {}
        nrc = os.path.join(W, proj, "b1", cid[:12], "nr-cache", "dependencies.json")
        dep = {}
        if os.path.exists(nrc):
            dd = json.load(open(nrc))["dep_dict"]
            for f, _, _ in pk:
                dep[f] = sorted(k for k, v in dd.items() if any(isinstance(t, list) and t and t[0] == f for t in v))
        t = x["tests"][0]
        out.append({"project": proj, "id": cid, "sc": x["sc"], "parent": r["parent"], "merge": r.get("merge"),
                    "lines_package_py": sum(a + d for _, a, d in pk), "lines_all": sum(a + d for _, a, d in ns),
                    "files": [f"{f} +{a} -{d}" for f, a, d in ns], "failing_test": t,
                    "failing_item_is_py_test_file": t.split("::", 1)[0].endswith(".py"),
                    "split_class": (split.get(cid) or {}).get("class"),
                    "changed_names": {f: v.get("changed_names") for f, v in ((split.get(cid) or {}).get("files") or {}).items()},
                    "final_entry": {k: fin.get(k) for k in ("mode", "selected_n", "selected_files", "failing_n",
                                                            "missed_visible_n")},
                    "stored_single_process": {k: r[x["sc"]]["tools"]["namerts"].get(k) for k in ("selected", "files")},
                    "files_depending_on_changed_file": dep})
    out.sort(key=lambda z: (z["lines_package_py"], z["lines_all"]))
    cause = {(x["project"], x["id"], x["sc"]): x["cause"] for x in cj["cases"] if x["tool"] == "namerts"}
    every = []   # every B1 case where NameRTS's final entry selects no failing test
    for cid, f in sorted(F["B1"].items(), key=lambda kv: kv[1]["project"]):
        sp = split.get(cid) or {}
        every.append({"project": f["project"], "id": cid, "sc": f["sc"], "mode": f["mode"],
                      "failing": f.get("failing"), "failing_items_py": [t.split("::", 1)[0].endswith(".py")
                                                                         for t in f.get("failing") or []],
                      "split_class": sp.get("class"), "cause": cause.get((f["project"], cid, f["sc"]))})
    return {"every_b1_case_no_failing_selected": every,
            "rule": "fewest changed lines in the pair's package .py files (git diff --numstat P..C, added + deleted; "
                    "scenario S applies these), ties by all changed lines", "cases": out,
            "smallest": out[0]["id"] if out else None}


def main():
    os.makedirs(SHM, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] in ("final", "causes"):
        return side_final() if sys.argv[1] == "final" else side_causes()
    for s in ("final", "causes"):
        subprocess.run([sys.executable, os.path.abspath(__file__), s], check=True, stdout=subprocess.DEVNULL)
    F = json.load(open(os.path.join(SHM, "final.json")))
    C = json.load(open(os.path.join(SHM, "causes.json")))
    res = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "item3": item3(F, C), "item4": item4(),
           "item5": item5(F)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1, default=str)
    shutil.rmtree(SHM)
    print(json.dumps(res, indent=1, default=str)[:20000])


if __name__ == "__main__":
    main()
