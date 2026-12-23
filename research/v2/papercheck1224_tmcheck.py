"""papercheck1224_tmcheck.py (2026-12-24, user): read-only check of every stored testmon recording used for counted rows
on B1, B1b, B3 and held-out: tests recorded against tests in the plain run, per recording and per project; every
recording short by more than 1% is listed. No tool or test is run, no row or recording is changed; SQLite databases
are opened read-only (`immutable=1` when the database has no WAL content, else `mode=ro`).

  cd ~/proviso-dev/research/v2 && ~/proviso-work/venv/bin/python papercheck1224_tmcheck.py OUT.json

Counted rows (the case sets of stats_ab.load("v2.5.1"), which paper_checks.with_rowset("v2.6.0") also starts from; the
v2.6.0 rowset replaces ValueRTS's entries only, testmon's entries are those of these rows):
  B1        end_to_end.sets()["B1"] (rows.w*.jsonl per project; a "redo" project's testmon entry is in its stored row)
  B1b       stats_ab._b1b_rows() (included instances; native v2.5.1 rows or the redo rows with their stored row)
  B3        b3.rows(), status ok, reproduced, inclusion.included (several cases share one instance's recording)
  held-out  end_to_end.sets()["held-out"]
Recording used by a counted row (the harness's per pair / instance folder, b1.prepare_assets -> pipeline.testmon):
  B1, held-out   ~/proviso-work/v2/<project>/b1/<id[:12]>/testmondata
  B1b            ~/proviso-work/v2/b1b-<repo>/b1b/<instance>/testmondata
  B3             ~/proviso-work/v2/b3-<repo>/b3/<instance>/testmondata
  unless the row (or, for a redo, its stored row) has testmon_rescored.database (relative to ~/proviso-work/v2): B1b
  pytest's 5 instances re-recorded on 12-05 (testmondata.rerecorded, testmon_pytest_rerecord.py). B1b pylint's 19
  testmon_rescored rows reselected from the stored database (no database field: the stored testmondata). The B3
  testmon rerun (b3_testmon_rerun.py, b3tm folders) has no output and no rows carry testmon_rescored: not applied.
  Track F's testmon recordings were timing only, their databases removed after each block (trackf.py), never used for
  a counted selection.
Definitions, per recording:
  recorded_rows      rows in test_execution (all environments); listed = distinct test_name in test_execution
  recorded           (24 Dec, after the datasette run of papercheck1224_runs.py) distinct test_name of the rows whose
                     duration is not null: testmon 2.2.0 lists every collected test in test_execution at the start
                     (duration null) and fills a test's row when its batch of 250 is written, so a run cut short leaves
                     the rest listed with no duration and no usable record (the datasette run stopped after 500 tests:
                     2,853 rows, 250 with a duration). The comparison below uses recorded; listed is kept beside.
  plain              entries of the folder's base_outcomes.json (the plain run at the parent: one entry per test that ran,
                     passed or failed; skipped tests are not in it) whose name has "::" (pytest nodeids); entries without
                     "::" are file-level entries (collection errors) and are counted apart (plain_file_entries)
  skips              base_outcomes.json.skips where it exists (held-out: tests skipped in the plain run), counted apart
  matched            plain tests with a record of the same name; matched_norm the same after normalising a worker-tree
                     path inside a name (".../trees/<name>/" -> ".../trees/T/", both sides)
  short_raw_pct      (plain - recorded) / plain * 100 (raw count comparison; negative when testmon has more)
  short_pct          (plain - matched_norm) / plain * 100 (matched comparison); a recording is listed over 1% on this
  row base_tests     the counted row's base_tests field, beside plain
Rows whose testmon entry is an error (no selection from a database) are listed as such; a missing database file is
listed under not_stored.
"""
from __future__ import annotations

import collections
import json
import os
import re
import sqlite3
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
V = os.path.expanduser("~/proviso-dev/research/v2")
for p_ in (V, HERE):
    if p_ not in sys.path:
        sys.path.insert(0, p_)
W = os.path.expanduser("~/proviso-work/v2")
LIMIT = 1.0
TREE_RE = re.compile(r"(/trees/)[^/\]\[:]+/")


def norm(n):
    return TREE_RE.sub(r"\1T/", n)


def counted():
    """[(bench, project, case id, row, stored row or None)] of the counted rows: stats_ab.load("v2.5.1") and
    stats_ab._b1b_rows() restated line for line (stats_ab imports scipy, which ~/proviso-work/venv does not have;
    release_merge, which runs git log, is not needed here)."""
    import glob
    import b3
    import end_to_end as E2E
    import vo_report as VOR
    sets, out = E2E.sets(), []
    for p, kind, rows, stored in sets["B1"]:
        for i, r in rows.items():
            out.append(("B1", p, i, r, stored.get(i)))
    files = sorted(glob.glob(os.path.join(E2E.RES, "b1b", "rows.w*.jsonl")))
    inc = VOR._b1b_inclusion()
    stored = VOR._rows(files, skip=("/2.5", "/2.5.1"))
    new = VOR._rows([os.path.join(E2E.RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")])
    native = VOR._rows(files, "/2.5.1")
    keep = {i for i, (ok, _) in inc.items() if ok}
    for i, r in {**new, **native}.items():
        if i in keep:
            st = stored.get(i) if i in new and i not in native else None
            out.append(("B1b", r.get("repo") or i.rsplit("-", 1)[0], i, r, st))
    for i, r in b3.rows().items():
        if r.get("status") == "ok" and r.get("reproduced") and (r.get("inclusion") or {}).get("included"):
            out.append(("B3", r.get("repo"), i, r, None))
    for p, kind, rows, stored in sets["held-out"]:
        for i, r in rows.items():
            out.append(("held-out", p, i, r, None))
    return out


def tm_entry(row, sc):
    return (((row or {}).get(sc) or {}).get("tools") or {}).get("testmon")


def recording_of(bench, project, cid, row, stored):
    """(folder, database path, how the database was chosen, testmon entry of the row)."""
    sc = {"B1": "S", "held-out": "S", "B1b": "R", "B3": "A"}[bench]
    entry = tm_entry(row, sc) if tm_entry(row, sc) is not None else tm_entry(stored, sc)
    if bench in ("B1", "held-out"):
        d = os.path.join(W, project, "b1", cid[:12])
    elif bench == "B1b":
        d = os.path.join(W, f"b1b-{row.get('repo') or project}", "b1b", cid)
    else:
        d = os.path.join(W, f"b3-{row.get('repo') or project}", "b3", row["instance"])
    resc = next((x.get("testmon_rescored") for x in (row, stored) if x and x.get("testmon_rescored")), None)
    if resc and resc.get("database"):
        return d, os.path.join(W, resc["database"]), "testmon_rescored.database", entry
    if resc:
        return d, os.path.join(d, "testmondata"), "stored testmondata (testmon_rescored without database: reselected)", entry
    return d, os.path.join(d, "testmondata"), "pair/instance folder testmondata", entry


def open_ro(p):
    wal = p + "-wal"
    if os.path.exists(wal) and os.path.getsize(wal) > 0:
        return sqlite3.connect(f"file:{p}?mode=ro", uri=True), "mode=ro"
    return sqlite3.connect(f"file:{p}?mode=ro&immutable=1", uri=True), "immutable=1"


def read_db(p):
    c, how = open_ro(p)
    try:
        names = [r[0] for r in c.execute("SELECT test_name FROM test_execution WHERE duration IS NOT NULL")]
        listed = [r[0] for r in c.execute("SELECT test_name FROM test_execution")]
        envs = c.execute("SELECT count(*) FROM environment").fetchone()[0]
        failed = c.execute("SELECT count(*) FROM test_execution WHERE failed").fetchone()[0]
    finally:
        c.close()
    return names, envs, failed, how, listed


def iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def check_recording(d, db):
    out = {"folder": os.path.relpath(d, W), "database": os.path.relpath(db, W)}
    bo = os.path.join(d, "base_outcomes.json")
    if not os.path.isfile(db):
        out["not_stored"] = "database file missing"
        return out
    if not os.path.isfile(bo):
        out["not_stored"] = "base_outcomes.json missing"
        return out
    base = json.load(open(bo))
    tests = [n for n in base if "::" in n]
    out["plain"] = len(tests)
    out["plain_file_entries"] = len(base) - len(tests)
    out["plain_failed"] = sum(1 for n in tests if not (base[n][0] if isinstance(base[n], (list, tuple)) else base[n]))
    sk = bo + ".skips"
    skips = json.load(open(sk)) if os.path.isfile(sk) else None
    out["skips"] = None if skips is None else len(skips)
    names, envs, failed, how, listed = read_db(db)
    rec = set(names)
    out["listed_rows"], out["listed"] = len(listed), len(set(listed))
    listed_n = {norm(x) for x in listed}
    out["listed_matched_norm"] = sum(1 for n in tests if norm(n) in listed_n)
    recn = {norm(n) for n in rec}
    out.update({"recorded_rows_with_duration": len(names), "recorded": len(rec), "environments": envs, "recorded_failed": failed,
                "opened": how, "db_mtime": iso(os.path.getmtime(db)), "base_outcomes_mtime": iso(os.path.getmtime(bo))})
    m_raw = sum(1 for n in tests if n in rec)
    m_norm = sum(1 for n in tests if norm(n) in recn)
    out["matched"], out["matched_norm"] = m_raw, m_norm
    out["recorded_not_in_plain"] = len(recn - {norm(n) for n in tests})
    if skips is not None:
        out["recorded_not_in_plain_or_skips"] = len(recn - {norm(n) for n in tests} - {norm(n) for n in skips})
        out["skips_matched_norm"] = sum(1 for n in skips if norm(n) in recn)
    pl = len(tests)
    out["short_raw_pct"] = round((pl - len(rec)) / pl * 100, 3) if pl else None
    out["short_pct"] = round((pl - m_norm) / pl * 100, 3) if pl else None
    out["ratio"] = round(m_norm / pl, 5) if pl else None
    missing = sorted(n for n in tests if norm(n) not in recn)
    out["missing_examples"] = missing[:10]
    out["missing_files"] = dict(collections.Counter(n.split("::")[0] for n in missing).most_common(15))
    return out


def main(outp):
    recs = {}
    for bench, project, cid, row, stored in counted():
        d, db, how, entry = recording_of(bench, project, cid, row, stored)
        key = (bench, project, db)
        r = recs.setdefault(key, {"bench": bench, "project": project, "how": how, "cases": [], "row_base_tests": set(),
                                  "testmon_entry_errors": []})
        r["cases"].append(cid)
        r["row_base_tests"].add(row.get("base_tests") if row.get("base_tests") is not None else (stored or {}).get("base_tests"))
        if not isinstance(entry, dict) or entry.get("error"):
            r["testmon_entry_errors"].append({"id": cid, "entry": (entry or {}).get("error") if isinstance(entry, dict)
                                              else repr(entry)[:200]})
        r["_dirs"] = (d, db)
    rows = []
    for (bench, project, db), r in sorted(recs.items()):
        d, db = r.pop("_dirs")
        res = check_recording(d, db)
        res.update({"bench": bench, "project": project, "how": r["how"], "n_cases": len(r["cases"]),
                    "case_ids": r["cases"] if bench == "B3" else [r["cases"][0]],
                    "row_base_tests": sorted(x for x in r["row_base_tests"] if x is not None),
                    "testmon_entry_errors": r["testmon_entry_errors"]})
        res["id"] = r["cases"][0] if bench != "B3" else os.path.basename(d)
        rows.append(res)
    summ = collections.OrderedDict()
    for x in rows:
        k = f"{x['bench']}/{x['project']}"
        s = summ.setdefault(k, {"bench": x["bench"], "project": x["project"], "recordings": 0, "cases": 0,
                                "not_stored": 0, "ratios": [], "short_over_1pct": 0, "raw_ratios": []})
        s["recordings"] += 1
        s["cases"] += x["n_cases"]
        if "not_stored" in x:
            s["not_stored"] += 1
            continue
        if x["ratio"] is not None:
            s["ratios"].append(x["ratio"])
            s["raw_ratios"].append(round(x["recorded"] / x["plain"], 5))
        if (x["short_pct"] or 0) > LIMIT:
            s["short_over_1pct"] += 1
    for s in summ.values():
        rr, raw = s.pop("ratios"), s.pop("raw_ratios")
        s["median_matched_ratio"] = round(statistics.median(rr), 5) if rr else None
        s["min_matched_ratio"] = round(min(rr), 5) if rr else None
        s["median_raw_ratio"] = round(statistics.median(raw), 5) if raw else None
        s["min_raw_ratio"] = round(min(raw), 5) if raw else None
    over = [{k: x.get(k) for k in ("bench", "project", "id", "n_cases", "recorded", "listed", "matched_norm", "listed_matched_norm",
                                     "plain", "plain_file_entries", "row_base_tests", "short_raw_pct", "short_pct",
                                     "database", "missing_files", "missing_examples")}
            for x in rows if "not_stored" not in x and (x["short_pct"] or 0) > LIMIT]
    over.sort(key=lambda x: -x["short_pct"])
    not_stored = [{"bench": x["bench"], "project": x["project"], "id": x["id"], "n_cases": x["n_cases"],
                   "database": x["database"], "why": x["not_stored"]} for x in rows if "not_stored" in x]
    entry_err = [{"bench": x["bench"], "project": x["project"], "id": x["id"], "errors": x["testmon_entry_errors"]}
                 for x in rows if x["testmon_entry_errors"]]
    doc = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "script": os.path.abspath(__file__),
           "definitions": __doc__, "limit_pct": LIMIT,
           "not_stored_notes": [
               "Track F testmon recordings (results/trackf/recordings.jsonl): timing only; databases removed after each "
               "block (trackf.py: 'the maps and databases are not kept'); not used by any counted selection.",
               "B3 testmon rerun (b3_testmon_rerun.py): no results/b3/testmon_rerun.jsonl and no b3tm folders; no B3 row "
               "carries testmon_rescored, so B3 rows use the instance folder's database."],
           "summary": list(summ.values()), "short_over_1pct": over, "not_stored": not_stored,
           "testmon_entry_errors": entry_err, "recordings": rows}
    json.dump(doc, open(outp, "w"), indent=1)
    print("recordings", len(rows), "over 1%", len(over), "not stored", len(not_stored), "->", outp)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "papercheck1224_tmcheck.json")
