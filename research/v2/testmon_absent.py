"""testmon_absent.py (2026-12-24, user item 1): from stored rows and stored recordings only, how pytest-testmon 2.2.0 (as
pipeline.testmon / testmon_select run it) treats a test that has no record in its database, shown on the 174 short
recordings of PAPER_CHECKS_1224_RUNS.md against testmon's other counted rows. Read only: no tool or test is run, no row
or recording is changed; databases are opened read-only as papercheck1224_tmcheck.open_ro opens them. No B1c row is read.

  cd ~/proviso-dev/research/v2 && nice -n 19 ionice -c3 ~/proviso-work/venv/bin/python testmon_absent.py \
      results/TESTMON_ABSENT_TESTS.json

Cases: papercheck1224_tmcheck.counted() (the counted rows of B1, B1b, B3, held-out) and its recording_of() (the database
each row's selection used). Short: the recording's database is in results/papercheck1224/tm_recordings.json
"short_over_1pct" (the 174 recordings, 224 cases); nothing is re-derived.

Per case:
  P            plain-run tests at the parent (base_outcomes.json, names with "::")
  C            tests with an outcome at the child (S_outcomes.json for B1/held-out, R_outcomes.json for B1b,
               <split>-<submission>/A_outcomes.json for B3; C = P where the file is missing)
  recorded     test_execution rows with a duration (a written batch); listed = every test_execution row
  unrecorded   (listed - recorded) & P & C: listed at the start of the recording, no record (cut-short run)
  absent       C - listed: not in the database at all (a test new at the child, or never collected at the parent)
  sel          testmon's stored selection: the row's <scenario>.selections file, key "testmon" (+ "testmon_always_added"),
               else the case folder's <split>-<submission>/A_selections.json; names normalised as tmcheck.norm
  selected share  the row's testmon "selected" / the row's "universe"; time share the row's testmon "time_share"
  complete     the row's testmon "missed_visible" empty (visible rule, main); "missed" empty beside (original rule)
  recorded part  |sel & recorded & P| / |recorded & P|: the share testmon selects among the tests it has a record of
               (descriptive only; not an estimate of a complete recording's selection)
"""
from __future__ import annotations

import collections
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import papercheck1224_tmcheck as T  # noqa: E402

W = T.W
SC = {"B1": "S", "held-out": "S", "B1b": "R", "B3": "A"}
SHORT_FILE = os.path.join(HERE, "results", "papercheck1224", "tm_recordings.json")


def jl(p):
    try:
        with open(p) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def names(d):
    return {T.norm(n) for n in (d or {}) if "::" in n}


def read_db(db):
    c, how = T.open_ro(db)
    try:
        rec = {T.norm(r[0]) for r in c.execute("SELECT test_name FROM test_execution WHERE duration IS NOT NULL")}
        lst = {T.norm(r[0]) for r in c.execute("SELECT test_name FROM test_execution")}
    finally:
        c.close()
    return rec, lst, how


def sub_dir(d, cid):
    return os.path.join(d, cid.split("::", 1)[1].replace("/", "-")) if "::" in cid else None


def selection(bench, cid, d, row, stored):
    sc = SC[bench]
    ptr = ((row.get(sc) or {}).get("selections") or ((stored or {}).get(sc) or {}).get("selections"))
    if ptr and "testmon" in (ptr.get("tools") or []):
        f = os.path.join(W, ptr["file"])
        src = "row selections file"
    elif bench == "B3":
        f = os.path.join(sub_dir(d, cid), "A_selections.json")
        src = "case folder <split>-<submission>/A_selections.json (row has no selections pointer)"
    else:
        return None, None, None
    raw = jl(f)
    if not isinstance(raw, dict) or not isinstance(raw.get("testmon"), list):
        return None, None, os.path.relpath(f, W)
    return {T.norm(x) for x in raw["testmon"]} | {T.norm(x) for x in raw.get("testmon_always_added") or []}, src, \
        os.path.relpath(f, W)


def child_outcomes(bench, cid, d):
    f = {"B1": "S_outcomes.json", "held-out": "S_outcomes.json", "B1b": "R_outcomes.json"}.get(bench)
    p = os.path.join(d, f) if f else os.path.join(sub_dir(d, cid), "A_outcomes.json")
    return jl(p), os.path.relpath(p, W)


def home(n):
    return n.split("::", 1)[0]


def main(outj):
    short = {x["database"]: x for x in jl(SHORT_FILE)["short_over_1pct"]}
    cases = []
    for bench, project, cid, row, stored in T.counted():
        d, db, how, entry = T.recording_of(bench, project, cid, row, stored)
        cases.append((os.path.relpath(db, W), bench, project, cid, row, stored, d, db, entry))
    cases.sort(key=lambda x: x[0])
    out, cache = [], (None, None)
    for rel, bench, project, cid, row, stored, d, db, entry in cases:
        r = {"bench": bench, "project": project, "id": cid, "database": rel, "short": rel in short}
        if not isinstance(entry, dict) or entry.get("error") or entry.get("selected") is None:
            r["excluded"] = "testmon entry is an error or has no selection"
            out.append(r)
            continue
        uni = row.get("universe") if row.get("universe") is not None else (stored or {}).get("universe")
        r.update(selected=entry.get("selected"), universe=uni,
                 sel_share=round(entry["selected"] / uni, 5) if uni else None, time_share=entry.get("time_share"),
                 missed_visible=len(entry.get("missed_visible") or []) if entry.get("missed_visible") is not None else None,
                 missed=len(entry.get("missed") or []))
        if r["missed_visible"] is None:
            r["missed_visible_note"] = "row has no missed_visible; original used"
            r["missed_visible"] = r["missed"]
        if not os.path.isfile(db) or not os.path.isfile(os.path.join(d, "base_outcomes.json")):
            r["evidence"] = "database or base_outcomes.json not stored"
            out.append(r)
            continue
        if cache[0] != rel:
            cache = (rel, read_db(db))
        rec, lst, _ = cache[1]
        P = names(jl(os.path.join(d, "base_outcomes.json")))
        cout, cpath = child_outcomes(bench, cid, d)
        C = names(cout) if cout else P
        r["child_outcomes"] = cpath if cout else "missing: C = P"
        sel, src, spath = selection(bench, cid, d, row, stored)
        r["selection_source"], r["selection_file"] = src, spath
        unrec = (lst - rec) & P & C
        absent = C - lst
        r["recorded_in_P"] = len(rec & P)
        r["unrecorded"] = len(unrec)
        r["absent"] = len(absent)
        mv = {T.norm(x) for x in entry.get("missed_visible") or []} | {T.norm(x) for x in entry.get("missed") or []}
        r["missed_in_unrecorded"] = len(mv & unrec)
        r["missed_in_absent"] = len(mv & absent)
        if sel is None:
            r["evidence"] = "no stored selection by name"
            out.append(r)
            continue
        r["sel_names"] = len(sel)
        r["unrecorded_selected"] = len(unrec & sel)
        nu = sorted(unrec - sel)
        r["unrecorded_not_selected"], r["unrecorded_not_selected_ex"] = len(nu), nu[:5]
        r["absent_selected"] = len(absent & sel)
        na = sorted(absent - sel)
        recfiles = {home(n) for n in rec}
        r["absent_not_selected"] = len(na)
        r["absent_not_selected_file_has_records"] = sum(1 for n in na if home(n) in recfiles)
        r["absent_not_selected_ex"] = na[:5]
        # why a test without a record is left out: its file had a collection error in the selection run, or no test of
        # its file is in the selection (the file was not collected: testmon's pytest_ignore_collect skips a file in
        # stable_files), or neither (its file was collected and the test still deselected: against the source)
        cerr = {T.norm(x).split("::", 1)[0] for x in entry.get("collect_errors") or []}
        selfiles = {home(n) for n in sel}
        for k, lst_ in (("unrecorded", nu), ("absent", na)):
            why = collections.Counter("collection error" if home(n) in cerr else
                                      "file not collected (no test of the file selected)" if home(n) not in selfiles
                                      else "file collected, test not selected" for n in lst_)
            r[k + "_not_selected_why"] = dict(why)
        rp = rec & P
        r["recorded_part_share"] = round(len(rp & sel) / len(rp), 5) if rp else None
        out.append(r)

    def stats(rs):
        rs = [x for x in rs if "excluded" not in x]
        if not rs:
            return {"n": 0}
        sh = [x["sel_share"] for x in rs if x.get("sel_share") is not None]
        ts = [x["time_share"] for x in rs if x.get("time_share") is not None]
        rp = [x["recorded_part_share"] for x in rs if x.get("recorded_part_share") is not None]
        ev = [x for x in rs if "unrecorded_selected" in x]
        return {"n": len(rs),
                "sel_share_mean": round(statistics.mean(sh), 4) if sh else None,
                "sel_share_median": round(statistics.median(sh), 4) if sh else None,
                "time_share_mean": round(statistics.mean(ts), 4) if ts else None,
                "time_share_median": round(statistics.median(ts), 4) if ts else None,
                "complete_visible": sum(1 for x in rs if x["missed_visible"] == 0),
                "complete_original": sum(1 for x in rs if x["missed"] == 0),
                "recorded_part_share_median": round(statistics.median(rp), 4) if rp else None,
                "cases_with_names": len(ev),
                "unrecorded": sum(x["unrecorded"] for x in ev),
                "unrecorded_selected": sum(x["unrecorded_selected"] for x in ev),
                "unrecorded_not_selected": sum(x["unrecorded_not_selected"] for x in ev),
                "absent": sum(x["absent"] for x in ev),
                "absent_selected": sum(x["absent_selected"] for x in ev),
                "absent_not_selected": sum(x["absent_not_selected"] for x in ev),
                "absent_not_selected_file_has_records": sum(x["absent_not_selected_file_has_records"] for x in ev),
                "cases_absent_not_selected": sum(1 for x in ev if x["absent_not_selected"]),
                "not_selected_why": dict(sum((collections.Counter(x.get("unrecorded_not_selected_why") or {}) +
                                              collections.Counter(x.get("absent_not_selected_why") or {}) for x in ev),
                                             collections.Counter())),
                "missed_in_unrecorded": sum(x.get("missed_in_unrecorded", 0) for x in rs),
                "missed_in_absent": sum(x.get("missed_in_absent", 0) for x in rs),
                "excluded": 0}

    by = collections.defaultdict(list)
    for x in out:
        by[(x["bench"], x["project"], x["short"])].append(x)
    per = [{"bench": b, "project": p, "short": s, **stats(v), "excluded": sum(1 for x in v if "excluded" in x)}
           for (b, p, s), v in sorted(by.items())]

    def grp(f):
        v = [x for x in out if f(x)]
        return {**stats(v), "excluded": sum(1 for x in v if "excluded" in x)}
    groups = collections.OrderedDict([
        ("B1 datasette, short (52)", grp(lambda x: x["bench"] == "B1" and x["project"] == "datasette" and x["short"])),
        ("B1 datasette, other", grp(lambda x: x["bench"] == "B1" and x["project"] == "datasette" and not x["short"])),
        ("B1 dask, short (2)", grp(lambda x: x["bench"] == "B1" and x["project"] == "dask" and x["short"])),
        ("B1 dask, other", grp(lambda x: x["bench"] == "B1" and x["project"] == "dask" and not x["short"])),
        ("B1 other projects (all complete)", grp(lambda x: x["bench"] == "B1" and x["project"] not in ("datasette", "dask"))),
        ("B1b sphinx, short (85)", grp(lambda x: x["bench"] == "B1b" and "sphinx" in x["project"] and x["short"])),
        ("B1b sphinx, other", grp(lambda x: x["bench"] == "B1b" and "sphinx" in x["project"] and not x["short"])),
        ("B1b pylint-4339, short (1)", grp(lambda x: x["bench"] == "B1b" and "pylint" in x["project"] and x["short"])),
        ("B1b pylint, other", grp(lambda x: x["bench"] == "B1b" and "pylint" in x["project"] and not x["short"])),
        ("B1b other projects", grp(lambda x: x["bench"] == "B1b" and "sphinx" not in x["project"] and "pylint" not in x["project"])),
        ("B3 sphinx, short (84 cases)", grp(lambda x: x["bench"] == "B3" and "sphinx" in x["project"] and x["short"])),
        ("B3 sphinx, other", grp(lambda x: x["bench"] == "B3" and "sphinx" in x["project"] and not x["short"])),
        ("B3 other projects", grp(lambda x: x["bench"] == "B3" and "sphinx" not in x["project"])),
        ("held-out (all complete)", grp(lambda x: x["bench"] == "held-out")),
        ("ALL short (224 cases)", grp(lambda x: x["short"])),
        ("ALL other", grp(lambda x: not x["short"])),
    ])
    doc = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "script": os.path.abspath(__file__),
           "definitions": __doc__, "short_source": os.path.relpath(SHORT_FILE, HERE),
           "short_recordings": len(short), "groups": groups, "per_project": per,
           "cases": out}
    json.dump(doc, open(outj, "w"), indent=1)
    print("cases", len(out), "short cases", sum(1 for x in out if x["short"]), "->", outj)
    for k, v in groups.items():
        print(k, json.dumps(v))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/dev/shm/testmon_absent.json")
