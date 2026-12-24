"""b1c_loadcheck.py (user, 2026-12-23): did a B1c tool run's recording lose tests? Read-only: reads rows and the pair's
stored artefacts, writes nothing but its own output (--out, or stdout).

Why (user, 2026-12-23 ~11:50Z): from 11:29Z 16 dask + sympy tool runs ran at once on the cloud (load ~525 on 32 CPUs)
and ValueRTS's recorder started os.cpu_count()-1 = 31 processes per run (B1's PC: 11). A pair whose recording shows
signs of load is rerun for both tools ("recorded under overload"; B1C_PREREG.md); this script only finds them.

Rows checked. tools.jsonl rows of the step-4 round (round "vt", or no round field: the first rows), status ok, no
error, tools_on ["testmon"] where given, written on --machine (default cloud), not listed in tools_superseded.jsonl
(matched on (rank, start), as cloud/b1ct_sched.py does); per rank the last such row (the pair's artefacts are those of
its last run: b1c_tools.run deletes the folder first). --since ISO: only rows with start >= ISO.

Artefacts (per pair, ID12 = the commit's first 12 characters, WORK = $PROVISO_WORK or ~/proviso-work/v2, / PROJECT):
  plain run at the parent   WORK/b1c/ID12/base_outcomes.json[.gz] + .skips (the plain row's outcomes_dir if it has one);
                            the tool run read these back and did not rerun them (row plain_runs_read)
  ValueRTS map              WORK/b1/ID12/covmap.json (kept): per test {"ok": the call phase passed during recording,
                            "unrecorded": True for a test whose setup failed or that never reported, or whose file timed
                            out (PROVISO_RECORD_FILE_TIMEOUT)}; a file whose recording crashed with the timeout off leaves
                            no entry at all (absent); "__base__".commit = the commit recorded
  testmon DB                WORK/b1/ID12/testmondata (kept; selections use a copy): table test_execution (test_name,
                            failed); opened with sqlite's immutable=1 (no lock, no -shm/-wal write)
  An artefact counts as this row's only if its mtime lies in [row start - 60 s, row start + secs + 600 s] and (map) its
  __base__ commit is the row's parent; else that tool is "not checkable" for the row (the reason is given).

Definitions (user, 2026-12-23; conservative):
  collected       tests (node ids with "::") in the plain run at the parent (= the row's base_tests).
  passing         collected tests that passed there: outcome ok, not listed in the .skips file (a skip or xfail in the
                  body is "ok" in the outcomes but not a pass in the recorder), not in the plain row's flaky_at_parent
                  lists (S, F). Tests failing (or flaky) in the plain run too are never "lost".
  recorded        ValueRTS: tests in the map; testmon: distinct test_name in test_execution.
  lost (per tool) passing tests that are absent from the recording, or present but failed there (ValueRTS ok false;
                  testmon failed = 1), or (ValueRTS) marked unrecorded. Reported apart: absent / failed / unrecorded.
  map unrecorded  every unrecorded entry is counted (unrecorded_total); only those passing in the plain run flag.
  flagged         any lost test for either tool. Reasons: valuerts_absent, valuerts_failed, valuerts_unrecorded,
                  testmon_absent, testmon_failed, testmon_no_db (the row says testmon recorded nothing / was killed).
  recurrent       (report only) a test lost (same tool, same kind) in >= half of a project's checked pairs (and >= 3
                  of them): a harness or isolation difference rather than load (e.g. pygments: testmon is run with
                  --ignore for extension-less example files, so they are never in its DB). "Sporadic": a flagged pair
                  with at least one non-recurrent lost test. The flag itself is not changed by this split.
  kinds           (user, 2026-12-23 ~14:00Z; flags) per tool, every lost test is one of:
                  A  no record (absent, or ValueRTS unrecorded) and also no record in the project's kind-A reference:
                     the PC's B1 artefacts (11 workers) of REF_PAIRS B1 pairs, missing in all of them ("ref" mode,
                     results/b1c/loadcheck/kindA_ref/PROJECT.json). Recurring everywhere: disclosed, not flagged.
                     The report also says whether each A test is lost in every checked row.
                  B  no record in this recording but recorded on the PC's B1 maps (lost in this recording); flagged.
                  C  recorded as failed in the recording, passed in the plain run; flagged.
                  (user, 2026-12-23 ~14:50Z) "recurring everywhere" for every flag: a B test with no record on all 3 PC
                  B1 maps (whatever its PC plain outcome) is A; a C test that also failed in the recording on all 3 PC
                  B1 maps is "A_fail": reported with its count and names, does not flag.
                  testmon_no_db (testmon recorded nothing) counts as B. No reference for a project/tool -> no A (all B).
                  flagged = any B or C; the literal reasons (above) are kept in "reasons", the kind ones in
                  "flag_reasons".
  concurrent_jobs other test-running jobs on the machine (tool rows of every round and plain rows, all projects, from
                  their start and secs) overlapping the row's run: a count of jobs, not a load figure.

Later rounds (item 4), per tool:
  order-in-file   (more.jsonl) selects on the step-4 map: no recording of its own; the ValueRTS check above covers it.
  pytest-impacted (more.jsonl) static: runs no test, records nothing; nothing can be lost.
  NameRTS, EkstaP (tools-nrek.jsonl) run the suite at init (nr-cache / ek-cache under WORK/b1c-nrek/b1/ID12), but the
                  caches hold no per-test record: dependencies.json's dynamic_deps lists only test files with run-time-only
                  dependencies (datasette r0: 8 of 68 files), no outcomes. Not checkable; only what the row says (init
                  failed / "recorded nothing" / selection made) is listed.

  python b1c_loadcheck.py check PROJECT [--since ISO] [--out FILE] [--machine M] [--ranks 1,2,..]
  python b1c_loadcheck.py report PROJECT... [--since ISO] [--in DIR] [--machine M]
  python b1c_loadcheck.py ref PROJECT [--out FILE]   (on the PC: the kind-A reference from REF_PAIRS B1 pairs)
  python b1c_loadcheck.py notes PROJECT --in DIR [--out FILE]   (per-row kind-A notes, tools_notes.jsonl lines)
      (--in DIR: read DIR/PROJECT.jsonl written by check instead of checking again)"""
import argparse
import calendar
import collections
import gzip
import json
import os
import re
import sqlite3
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results", "b1c")
if not os.path.isdir(RES):   # run from a copy outside the repo (e.g. /tmp on the cloud): the repo is the cwd
    RES = os.path.join(os.getcwd(), "results", "b1c")
WORK_BASE = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
SLACK_BEFORE, SLACK_AFTER = 60, 600
REF_PAIRS = 3
REF_DIR = os.path.join(RES, "loadcheck", "kindA_ref")
# kind-A labels fixed after a diagnosis (user, 2026-12-23); a project/tool without one gets the generic label
KIND_A_LABEL = {("dask", "valuerts"): "no record: flaky-marked test, always run by the tool"}
# (user, 2026-12-23 ~15:10Z) tests declared flaky: kind A for both tools (not flagged, disclosed with the count)
KIND_A_DECLARED = {"datasette": {"tests/test_api.py::test_homepage_sort_by_relationships":
                                 "flaky: fails in testmon's recording on 4 of the PC's 52 stored DBs too (user, 23 Dec)"}}
# (user, 2026-12-23 ~18:50Z and ~19:20Z, B1C_PREREG.md; replaces kind "B-fixed") sqlalchemy's tests that use its
# attached SQLite schema collide when test files are recorded in parallel in one directory (dialects/sqlite/provision.py
# attaches pysqlite_test_schema.db relative to the cwd). Defined from the source, not by observed failure:
# sqla_schema_tests.py, list results/b1c/sqlalchemy_attached_schema.json (union over the pairs' parents). For these tests
# (ValueRTS's per-file recording only) a missing record or a failure in recording is not flagged and not rerun; the count
# per pair is recorded as kind "attached_schema". Tests outside the list (e.g. TableDDLTest drop_table_if_exists) keep
# the kind B / C rules.
def _attached_schema():
    import json as _j, sys as _s
    here = next(d for d in (os.path.dirname(os.path.abspath(__file__)), os.path.expanduser("~/proviso-dev/research/v2"))
                if os.path.exists(os.path.join(d, "sqla_schema_tests.py")))
    _s.path.insert(0, here)
    import sqla_schema_tests as _t
    d = _j.load(open(os.path.join(here, "results", "b1c", "sqlalchemy_attached_schema.json")))
    return _t.compile_patterns(d["union_patterns"]), _t.in_set


ATTACHED_SCHEMA = {("sqlalchemy", "valuerts"): _attached_schema}
KIND_A_GENERIC = {"valuerts": "no record on any machine (PC B1 maps and this recording); always run by the tool "
                              "(impact.py: a collected test not in the map is run)",
                  "testmon": "no record in testmon's DB on any machine (PC B1 DBs and this recording)"}


def jl(path):
    out = []
    if os.path.exists(path):
        for line in open(path):
            if line.strip():
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def epoch(iso):
    return calendar.timegm(time.strptime(iso, "%Y-%m-%dT%H:%M:%SZ"))


def stored(path):
    for f, op in ((path, open), (path + ".gz", gzip.open)):
        if os.path.exists(f):
            with op(f, "rt") as fh:
                return json.load(fh)
    return None


_WS = re.compile(r"[ \t\n\r]*")


def map_tests(path):
    """{test id: (ok, unrecorded)}, base commit, number of collected files; parsed one top-level item at a time (a
    sqlalchemy map is ~700 MB)."""
    s = open(path, encoding="utf-8").read()
    scan = json.JSONDecoder().scan_once
    i = _WS.match(s, 0).end()
    assert s[i] == "{", path
    i += 1
    tests, base, ncoll = {}, None, None
    while True:
        i = _WS.match(s, i).end()
        if s[i] == "}":
            break
        if s[i] == ",":
            i = _WS.match(s, i + 1).end()
        k, i = scan(s, i)
        i = _WS.match(s, i).end()
        assert s[i] == ":", (path, i)
        i = _WS.match(s, i + 1).end()
        v, i = scan(s, i)
        if k.startswith("__"):
            if k == "__base__":
                base = (v or {}).get("commit")
            elif k == "__collected__":
                ncoll = len(v or [])
        elif isinstance(v, dict):
            tests[k] = (bool(v.get("ok")), bool(v.get("unrecorded")))
        del v
    del s
    return tests, base, ncoll


def testmon_tests(db):
    """{test_name: failed} from the DB (read-only, immutable)."""
    c = sqlite3.connect(f"file:{db}?immutable=1", uri=True)
    try:
        out = {}
        for name, failed in c.execute("select test_name, failed from test_execution order by id"):
            out[name] = bool(failed)
        return out
    finally:
        c.close()


def testmon_entries(db):
    """(user, 2026-12-24; B1C_PREREG.md "testmon's recordings") The tests with a database entry: a recorded execution
    with a duration. testmon 2.2.0 lists every collected test at the start and fills the duration when a 250-test batch
    is written, so a run cut short keeps names without one. Read from a copy with its -wal/-shm (immutable=1 would miss
    rows still in the WAL)."""
    import shutil
    import tempfile
    d = tempfile.mkdtemp(dir="/dev/shm" if os.path.isdir("/dev/shm") else None)
    try:
        for ext in ("", "-wal", "-shm"):
            if os.path.exists(db + ext):
                shutil.copy(db + ext, os.path.join(d, "t" + ext))
        c = sqlite3.connect(os.path.join(d, "t"))
        try:
            return {n for (n,) in c.execute("select test_name from test_execution "
                                              "where duration is not null and duration != ''")}
        finally:
            c.close()
    finally:
        shutil.rmtree(d, ignore_errors=True)


def in_window(path, row):
    st = os.stat(path).st_mtime
    t0 = epoch(row["start"])
    ok = t0 - SLACK_BEFORE <= st <= t0 + (row.get("secs") or 0) + SLACK_AFTER
    return ok, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(st))


def tool_rows(p, machine, since=None):
    sup = {(x.get("rank"), x.get("start")) for x in jl(os.path.join(RES, p, "tools_superseded.jsonl"))}
    rows, n = {}, collections.Counter()
    for r in jl(os.path.join(RES, p, "tools.jsonl")):
        if (r.get("round") or "vt") != "vt":
            continue
        n["rows"] += 1
        if (r.get("rank"), r.get("start")) in sup:
            n["superseded"] += 1
            continue
        if r.get("machine") != machine:
            n["other_machine"] += 1
            continue
        if r.get("status") != "ok" or r.get("error"):
            n["error"] += 1
            continue
        if "tools_on" in r and r.get("tools_on") not in (["testmon"], []):   # [] = ValueRTS-only rerun (per-tool rule, 23 Dec)
            n["other_tools_on"] += 1
            continue
        if since and r.get("start", "") < since:
            n["before_since"] += 1
            continue
        if r["rank"] in rows:
            n["older_ok_row_same_rank"] += 1
        if r["rank"] not in rows or r["start"] >= rows[r["rank"]]["start"]:
            rows[r["rank"]] = r
    return [rows[k] for k in sorted(rows)], n


_SPANS = []


def spans(machine):
    """(start, end, project, kind) of every run on `machine` that ran tests: tool rows of every round (tools*.jsonl;
    superseded and error rows too, they loaded the machine as well) and plain rows (plain.jsonl)."""
    if not _SPANS:
        for p in sorted(os.listdir(RES)):
            d = os.path.join(RES, p)
            if not os.path.isdir(d):
                continue
            for f in sorted(os.listdir(d)):
                kind = "plain" if f == "plain.jsonl" else ("tools" if f.startswith("tools") and f.endswith(".jsonl")
                                                          and "superseded" not in f else None)
                if not kind:
                    continue
                for r in jl(os.path.join(d, f)):
                    if r.get("machine") == machine and r.get("start") and r.get("secs"):
                        t0 = epoch(r["start"])
                        _SPANS.append((t0, t0 + r["secs"], p, kind, r.get("rank"), r["start"]))
    return _SPANS


def concurrent(p, r, machine):
    """Other test-running jobs (tool and plain rows, all projects) whose run overlapped this row's recording (from the
    row's start to start + secs); a count of jobs, not a load figure."""
    t0 = epoch(r["start"])
    t1 = t0 + (r.get("secs") or 0)
    c = collections.Counter(k for a, b, q, k, rank, st in spans(machine)
                            if a < t1 and b > t0 and not (q == p and rank == r["rank"] and st == r["start"]))
    return dict(c)


def ids(xs, k=20):
    return sorted(xs)[:k]


def check_row(p, r, plain_rows, nrek, more, machine="cloud"):
    W = os.path.join(WORK_BASE, p)
    i12 = r["id"][:12]
    out = {"project": p, "rank": r["rank"], "id": r["id"], "start": r["start"], "secs": r.get("secs"),
           "plain_start": r.get("plain_start"), "record_processes": (r.get("mem") or {}).get("record_processes"),
           "record_s": r.get("record_s"), "testmon_record_s": r.get("testmon_record_s"),
           "record_peak_mb": (r.get("mem") or {}).get("record_peak_mb"), "row_base_tests": r.get("base_tests"),
           "row_universe_def": r.get("universe_def"), "row_universe_map_missing": r.get("universe_map_missing"),
           "plain_runs_made": r.get("plain_runs_made"), "concurrent_jobs": concurrent(p, r, machine),
           "reasons": [], "not_checkable": {}}
    pr = next((x for x in plain_rows if x.get("start") == r.get("plain_start") and x.get("rank") == r["rank"]), None)
    pdir = (pr or {}).get("outcomes_dir") or os.path.join(W, "b1c", i12)
    if not os.path.isabs(pdir):
        pdir = os.path.join(WORK_BASE, pdir)   # stored relative to the work root ("PROJECT/b1c/ID12")
    base = stored(os.path.join(pdir, "base_outcomes.json"))
    if base is None:
        out["not_checkable"]["all"] = f"no plain outcomes at the parent in {pdir}"
        out["flagged"] = None
        return out
    sk = {}
    if os.path.exists(os.path.join(pdir, "base_outcomes.json.skips")):
        sk = json.load(open(os.path.join(pdir, "base_outcomes.json.skips")))
    flaky = set()
    for sc in ("S", "F"):
        v = ((pr or {}).get(sc) or {}).get("flaky_at_parent") or []
        flaky |= set(v if isinstance(v, list) else [])
    coll = {n for n in base if "::" in n}
    passing = {n for n in coll if base[n][0] and n not in sk and n not in flaky}
    out.update(plain_found=pr is not None, collected=len(coll), passing_plain=len(passing),
               plain_failing=sum(1 for n in coll if not base[n][0]), plain_skipped_in_body=len(coll & set(sk)))
    # ValueRTS
    v = {}
    f = os.path.join(W, "b1", i12, "covmap.json")
    if not os.path.exists(f):
        out["not_checkable"]["valuerts"] = "no map kept"
    else:
        okw, mt = in_window(f, r)
        tests, commit, ncoll = map_tests(f)
        v = {"map_mtime": mt, "map_commit": (commit or "")[:12], "recorded": len(tests), "files_collected": ncoll}
        if not okw:
            out["not_checkable"]["valuerts"] = f"map written {mt}, outside the row's run"
        elif commit != r.get("parent"):
            out["not_checkable"]["valuerts"] = f"map recorded at {str(commit)[:12]}, not the parent"
        else:
            unrec = {n for n, (_, u) in tests.items() if u}
            failed = {n for n, (o, u) in tests.items() if not o and not u}
            absent = passing - set(tests)
            v.update(unrecorded_total=len(unrec), failed_total=len(failed), absent_n=len(absent),
                     absent_ids=ids(absent), failed_n=len(passing & failed), failed_ids=ids(passing & failed),
                     unrecorded_n=len(passing & unrec), unrecorded_ids=ids(passing & unrec),
                     lost_by={"absent": sorted(absent), "failed": sorted(passing & failed),
                              "unrecorded": sorted(passing & unrec)})
            for k, s in (("absent", absent), ("failed", passing & failed), ("unrecorded", passing & unrec)):
                if s:
                    out["reasons"].append(f"valuerts_{k}")
        del tests
    out["valuerts"] = v
    # testmon
    t = {}
    tm_err = r.get("testmon_error") or (((r.get("S") or {}).get("tools") or {}).get("testmon") or {}).get("error")
    db = os.path.join(W, "b1", i12, "testmondata")
    if tm_err:
        t["row_error"] = str(tm_err)[:300]
    if not os.path.exists(db):
        out["not_checkable"]["testmon"] = "no testmon DB kept" + (f" (row: {str(tm_err)[:120]})" if tm_err else "")
        if tm_err and ("recorded no" in str(tm_err) or "killed" in str(tm_err) or "did not run" in str(tm_err)):
            out["reasons"].append("testmon_no_db")
    else:
        okw, mt = in_window(db, r)
        try:
            tm = testmon_tests(db)
        except sqlite3.Error as e:
            tm = None
            out["not_checkable"]["testmon"] = f"DB unreadable: {e!r}"[:200]
        if tm is not None:
            t.update(db_mtime=mt, recorded=len(tm))
            if not okw:
                out["not_checkable"]["testmon"] = f"DB written {mt}, outside the row's run"
            else:
                absent = passing - set(tm)
                failed = {n for n in passing if tm.get(n)}
                t.update(failed_total=sum(tm.values()), absent_n=len(absent), absent_ids=ids(absent),
                         failed_n=len(failed), failed_ids=ids(failed),
                         lost_by={"absent": sorted(absent), "failed": sorted(failed)})
                for k, s in (("absent", absent), ("failed", failed)):
                    if s:
                        out["reasons"].append(f"testmon_{k}")
                # (user, 2026-12-24) testmon's own check: tests with a database entry against the plain run's
                # tests (skips included); short by more than 1% of them, the plain run's skips not counted as
                # missing, flags the row ("testmon_short"); the skipped part is reported beside
                ent = testmon_entries(db)
                miss = coll - ent
                miss_sk = miss & set(sk)
                t.update(entries=len(ent), plain_tests=len(coll), short_n=len(miss),
                         short_skipped_in_plain_n=len(miss_sk), short_not_skipped_n=len(miss - miss_sk),
                         short_frac=round(len(miss) / len(coll), 4) if coll else None,
                         short_not_skipped_frac=round(len(miss - miss_sk) / len(coll), 4) if coll else None,
                         short_ids=ids(miss - miss_sk))
                if coll and len(miss - miss_sk) > 0.01 * len(coll):
                    t["short"] = True
    out["testmon"] = t
    ref = load_ref(p)
    out["kindA_ref"] = (ref or {}).get("pairs")
    fr = []
    for tool, d in (("valuerts", v), ("testmon", t)):
        lb = d.get("lost_by")
        if lb is None:
            continue
        refset = set((ref or {}).get(tool) or ()) if ref and tool in ref else None
        nore = set(lb.get("absent") or ()) | set(lb.get("unrecorded") or ())
        A = nore & refset if refset is not None else set()
        B, C = nore - A, set(lb.get("failed") or ())
        frs = set((ref or {}).get(tool + "_fail") or ()) if ref and (tool + "_fail") in ref else set()
        Af, C = C & frs, C - frs
        dec = set(KIND_A_DECLARED.get(p, {}))
        Ad = (B | C) & dec
        B, C = B - dec, C - dec
        Bs = set()
        if (p, tool) in ATTACHED_SCHEMA:
            pats, in_set = ATTACHED_SCHEMA[(p, tool)]()
            Bs = {x for x in B | C if in_set(x, pats)}
            B, C = B - Bs, C - Bs
        d["kinds"] = {"A": sorted(A), "B": sorted(B), "C": sorted(C), "A_fail": sorted(Af), "A_declared": sorted(Ad),
                      "attached_schema": sorted(Bs), "attached_schema_n": len(Bs),
                      "A_label": KIND_A_LABEL.get((p, tool), KIND_A_GENERIC[tool]) if A else None,
                      "no_reference": refset is None}
        for k, xs in (("B", B), ("C", C)):
            if xs:
                fr.append(f"{tool}_{k}")
    if "testmon_no_db" in out["reasons"]:
        fr.append("testmon_B")
    if t.get("short"):
        fr.append("testmon_short")
    out["flag_reasons"] = sorted(set(fr))
    # later rounds
    lat = {}
    mrows = [x for x in more if x.get("rank") == r["rank"] and x.get("start", "") >= r["start"]]
    lat["order"] = {"rows": sum(1 for x in mrows if x.get("tool") == "order"),
                    "check": "selects on the step-4 map: covered by the ValueRTS check"}
    lat["impacted"] = {"rows": sum(1 for x in mrows if x.get("tool") == "impacted"),
                       "check": "static, runs no test: nothing recorded, nothing to lose"}
    nr = [x for x in nrek if x.get("rank") == r["rank"] and x.get("start", "") >= r["start"]]
    lat["nrek_rows_before_this_vt_row"] = sum(1 for x in nrek if x.get("rank") == r["rank"] and x.get("start", "") < r["start"])
    for tool, cache in (("namerts", "nr-cache"), ("ekstap", "ek-cache")):
        e = {"rows": len(nr), "row_states": []}
        for x in nr:
            tt = ((x.get("S") or {}).get("tools") or {}).get(tool) or {}
            e["row_states"].append({"start": x.get("start"),
                                    "state": ("error: " + str(tt["error"])[:90]) if tt.get("error") else
                                    f"selected {tt.get('selected')}"})
        cdir = next((d for d in (os.path.join(W, "b1c-nrek", "b1", i12, cache), os.path.join(W, "b1c-nrek", i12, cache))
                     if os.path.isdir(d)), None)
        if not nr:
            e["check"] = "no row of this round"
        else:
            # (checked 2026-12-23 on datasette's nrek caches) dependencies.json's dynamic_deps lists only the test files
            # with run-time-only dependencies (8 of 68 files on datasette r0, plus "*"), not the tests run: neither cache
            # says which tests ran or how they ended, so a lost test cannot be seen there
            e["check"] = ("not checkable: cache kept, but it holds no per-test record (dynamic_deps = files with "
                          "run-time-only dependencies)" if cdir else "not checkable: no cache kept")
        lat[tool] = e
    out["later"] = lat
    out["flagged"] = bool(out["flag_reasons"])
    return out


_REF = {}


def load_ref(p):
    if p not in _REF:
        f = os.path.join(REF_DIR, f"{p}.json")
        if not os.path.exists(f):
            f = os.path.join(os.getcwd(), "results", "b1c", "loadcheck", "kindA_ref", f"{p}.json")
        _REF[p] = json.load(open(f)) if os.path.exists(f) else None
    return _REF[p]


def make_ref(p, n=REF_PAIRS):
    """The PC's B1 artefacts (WORK/P/b1/ID12: base_outcomes.json + covmap.json + testmondata, 11 workers): per tool,
    the tests passing in that pair's plain outcomes with no record in its artefact, intersected over the first n B1
    pairs (B1 rows, status ok, in rank order) whose artefacts are all kept and whose map is recorded at the parent."""
    W = os.path.join(WORK_BASE, p)
    b1 = os.path.join(os.path.dirname(RES), "b1", p)
    rows = []
    for fn in sorted(os.listdir(b1)) if os.path.isdir(b1) else []:
        if re.fullmatch(r"rows\.w\d+\.jsonl", fn):
            rows += [r for r in jl(os.path.join(b1, fn)) if r.get("status") == "ok" and r.get("id")]
    rows.sort(key=lambda r: (r.get("rank", 10 ** 6), r["id"]))
    seen, used, sets = set(), [], {"valuerts": None, "testmon": None}
    for r in rows:
        i12 = r["id"][:12]
        if i12 in seen:
            continue
        seen.add(i12)
        d = os.path.join(W, "b1", i12)
        base = stored(os.path.join(d, "base_outcomes.json"))
        mp, db = os.path.join(d, "covmap.json"), os.path.join(d, "testmondata")
        if base is None or not os.path.exists(mp) or not os.path.exists(db):
            continue
        tests, commit, _ = map_tests(mp)
        if not commit or commit != r.get("parent"):   # the map records the parent (as in check_row)
            continue
        sk = set(json.load(open(d + "/base_outcomes.json.skips"))) if os.path.exists(d + "/base_outcomes.json.skips") else set()
        coll = {k for k in base if "::" in k}
        vr = (coll - set(tests)) | {k for k in coll if k in tests and tests[k][1]}
        tmd = testmon_tests(db)
        tm = coll - set(tmd)
        vf = {k for k in coll if k in tests and not tests[k][0] and not tests[k][1]}
        tf = {k for k in coll if tmd.get(k)}
        for tool, x in (("valuerts", vr), ("testmon", tm), ("valuerts_fail", vf), ("testmon_fail", tf)):
            sets[tool] = x if sets.get(tool) is None else sets[tool] & x
        used.append({"id": r["id"], "rank": r.get("rank"), "map_mtime": time.strftime(
            "%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.stat(mp).st_mtime)), "collected": len(coll)})
        del tests
        if len(used) == n:
            break
    if len(used) < n:
        return {"project": p, "pairs": used, "error": f"only {len(used)} B1 pairs with all artefacts kept"}
    return {"project": p, "machine": "pc", "made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "pairs": used, "valuerts": sorted(sets["valuerts"]), "testmon": sorted(sets["testmon"]),
            "valuerts_fail": sorted(sets["valuerts_fail"]), "testmon_fail": sorted(sets["testmon_fail"]),
            "how": __doc__.split("kinds", 1)[1].split("concurrent_jobs", 1)[0].strip()[:600]}


def notes(p, indir):
    """Per-row kind-A notes (user, 2026-12-23: recorded in each row as a disclosed recorder limitation)."""
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for x in jl(os.path.join(indir, f"{p}.jsonl")):
        if "rank" not in x:
            continue
        ka = {}
        for tool in ("valuerts", "testmon"):
            k = (x.get(tool) or {}).get("kinds") or {}
            if k.get("A"):
                ka[tool] = {"n": len(k["A"]), "label": k["A_label"], "reference": [y["id"][:12] for y in x.get("kindA_ref") or []]}
        yield {"rank": x["rank"], "start": x["start"], "machine": "cloud", "noted_at": now,
               "record_processes": x.get("record_processes"), "kind_A": ka,
               "kind_B": {t: len(((x.get(t) or {}).get("kinds") or {}).get("B") or ()) for t in ("valuerts", "testmon")},
               "kind_C": {t: len(((x.get(t) or {}).get("kinds") or {}).get("C") or ()) for t in ("valuerts", "testmon")},
               "flagged": x.get("flagged"), "note": "kind A disclosed, not flagged (user, 2026-12-23); B and C flag"}


def check(p, since, machine, ranks=None):
    rows, n = tool_rows(p, machine, since)
    if ranks:
        rows = [r for r in rows if r["rank"] in ranks]
    plain_rows = jl(os.path.join(RES, p, "plain.jsonl"))
    nrek, more = jl(os.path.join(RES, p, "tools-nrek.jsonl")), jl(os.path.join(RES, p, "more.jsonl"))
    for r in rows:
        yield check_row(p, r, plain_rows, nrek, more, machine)
    yield {"project": p, "summary_of_rows": dict(n), "checked": len(rows), "since": since, "machine": machine}


def _ranks(xs, k=5):
    return ", ".join(f"r{x['rank']}" for x in xs[:k]) + (" ..." if len(xs) > k else "")


def _med(xs):
    xs = sorted(x for x in xs if x is not None)
    return xs[len(xs) // 2] if xs else "-"


def report(names, since, machine, indir):
    print(f"# B1c recordings: lost tests (b1c_loadcheck.py, {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())})\n")
    print("A test is lost if it passed in the pair's plain run at the parent (not skipped in its body, not flaky there) "
          "and is absent from, failed in, or (ValueRTS) unrecorded in the tool's recording. Recurrent: lost (same tool, "
          "same kind) in >= half of the project's checked pairs (>= 3): a harness/isolation difference, not load; "
          "'sporadic' = a pair with at least one non-recurrent lost test. Flags are not changed by this split. "
          f"since={since or '-'}, machine={machine}.\n")
    later = []
    for p in names:
        f = indir and os.path.join(indir, f"{p}.jsonl")
        recs = jl(f) if f and os.path.exists(f) else list(check(p, since, machine))
        meta = next((x for x in recs if "summary_of_rows" in x), {})
        recs = [x for x in recs if "rank" in x]
        freq = collections.Counter()
        for x in recs:
            for tool in ("valuerts", "testmon"):
                for kind, ns in ((x.get(tool) or {}).get("lost_by") or {}).items():
                    for n in ns:
                        freq[(tool, kind, n)] += 1
        thr = max(3, (len(recs) + 1) // 2)
        rec_ids = {k for k, c in freq.items() if c >= thr}

        def sporadic(x, reason=None):
            for tool in ("valuerts", "testmon"):
                for kind, ns in ((x.get(tool) or {}).get("lost_by") or {}).items():
                    if reason and reason != f"{tool}_{kind}":
                        continue
                    if any((tool, kind, n) not in rec_ids for n in ns):
                        return True
            other = [r_ for r_ in x.get("reasons") or [] if r_.startswith("testmon_no_db")]
            return bool(other) and (reason is None or reason in other)
        flagged = [x for x in recs if x.get("flagged")]
        spor = [x for x in flagged if sporadic(x)]
        print(f"## {p}\n")
        print(f"- tool rows: {meta.get('summary_of_rows')}; pairs checked: {len(recs)}; flagged: {len(flagged)}"
              f"{' (' + _ranks(flagged) + ')' if flagged else ''}; sporadic: {len(spor)}"
              f"{' (' + _ranks(spor) + ')' if spor else ''}")
        print(f"- record_processes: {dict(collections.Counter(x.get('record_processes') for x in recs))}; concurrent "
              f"test jobs (median): flagged sporadic {_med(sum(x.get('concurrent_jobs', {}).values()) for x in spor)}, "
              f"others {_med(sum(x.get('concurrent_jobs', {}).values()) for x in recs if x not in spor)}")
        nc = collections.Counter(f"{k}: {v.split(',')[0][:70]}" for x in recs for k, v in (x.get("not_checkable") or {}).items())
        if nc:
            print(f"- not checkable: {dict(nc)}")
        for tool in ("valuerts", "testmon"):
            ok = [x for x in recs if "lost_by" in (x.get(tool) or {})]
            d = [x[tool]["recorded"] - x["collected"] for x in ok]
            if ok:
                print(f"- {tool}: checked {len(ok)}; recorded minus collected: min {min(d)}, median {_med(d)}, max {max(d)}")
        by = collections.defaultdict(list)
        for x in recs:
            for r_ in x.get("reasons") or []:
                by[r_].append(x)
        for r_, xs in sorted(by.items()):
            key = r_.split("_", 1)
            sp = [x for x in xs if sporadic(x, r_)]
            ex = ", ".join(f"r{x['rank']} ({(x.get(key[0]) or {}).get(key[1] + '_n')})" for x in (sp or xs)[:5])
            print(f"  - {r_}: {len(xs)} pairs, sporadic {len(sp)}; e.g. {ex}")
        # (user, 2026-12-23 ~14:00Z) kinds A / B / C per tool; only B and C flag
        for tool in ("valuerts", "testmon"):
            ks = [((x.get(tool) or {}).get("kinds")) for x in recs]
            ks = [k for k in ks if k is not None]
            if not ks:
                continue
            parts = []
            for kd in ("A", "B", "C"):
                n = [len(k[kd]) for k in ks]
                parts.append(f"{kd}: {sum(1 for c in n if c)} rows (per row min {min(n)}, median {_med(n)}, max {max(n)})")
            allA = set.intersection(*[set(k["A"]) for k in ks]) if ks else set()
            uniA = set().union(*[set(k["A"]) for k in ks])
            print(f"- {tool} kinds over {len(ks)} rows: " + "; ".join(parts) +
                  f"; A tests lost in every row {len(allA)} of {len(uniA)}" +
                  ("; no kind-A reference" if any(k.get("no_reference") for k in ks) else ""))
        fb = collections.Counter(r_ for x in recs for r_ in x.get("flag_reasons") or [])
        print(f"- flagged under the kinds rule (B or C): {len(flagged)} pairs; by reason {dict(fb)}")
        # (user, 2026-12-23) "recurring, same set in every row": per tool and kind, the lost tests common to every
        # checked row; reported beside the rest, both kept visible (no rule is made from it; nothing is hidden)
        for tool in ("valuerts", "testmon"):
            kinds = {k for x in recs for k in ((x.get(tool) or {}).get("lost_by") or {})}
            for kind in sorted(kinds):
                sets = [set(((x.get(tool) or {}).get("lost_by") or {}).get(kind) or ()) for x in recs]
                same = set.intersection(*sets) if sets else set()
                if same:
                    rest = [len(z - same) for z in sets]
                    print(f"- {tool} {kind}: recurring, same set in every row: {len(same)} tests (all {len(recs)} rows); "
                          f"outside that set per row: min {min(rest)}, median {_med(rest)}, max {max(rest)}; "
                          f"rows with any outside it: {sum(1 for n in rest if n)}")
        if rec_ids:
            top = sorted(rec_ids, key=lambda k: -freq[k])[:3]
            print(f"- recurrent lost tests: {len(rec_ids)}; e.g. " +
                  "; ".join(f"{t} {k} {n} ({freq[(t, k, n)]}/{len(recs)})" for t, k, n in top))
        sp_ids = collections.Counter(k for k, c in freq.items() if k not in rec_ids for _ in range(c))
        if sp_ids:
            print("- most frequent non-recurrent lost tests: " +
                  "; ".join(f"{t} {k} {n} ({c})" for (t, k, n), c in sp_ids.most_common(4)))
        for x in recs:
            for tool in ("order", "impacted", "namerts", "ekstap"):
                e = (x.get("later") or {}).get(tool) or {}
                if e.get("rows"):
                    later.append((p, x["rank"], tool, e))
            if (x.get("later") or {}).get("nrek_rows_before_this_vt_row"):
                later.append((p, x["rank"], "nrek rows before the pair's step-4 row (not counted)",
                              {"check": f"{x['later']['nrek_rows_before_this_vt_row']} row(s)"}))
        print()
    print("## Later rounds (item 4)\n")
    if not later:
        print("- no later-round rows on the checked pairs\n")
    agg = collections.defaultdict(collections.Counter)
    for p, rank, tool, e in later:
        agg[(p, tool)][e.get("check", "")[:90]] += 1
        for s in e.get("row_states") or []:
            agg[(p, tool)]["row: " + ("error" if s["state"].startswith("error") else "selection made")] += 1
    for (p, tool), c in sorted(agg.items()):
        print(f"- {p} {tool}: {dict(c)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("check", "report", "ref", "notes"))
    ap.add_argument("projects", nargs="+")
    ap.add_argument("--since")
    ap.add_argument("--out")
    ap.add_argument("--in", dest="indir")
    ap.add_argument("--machine", default="cloud")
    ap.add_argument("--ranks")
    a = ap.parse_args()
    if a.mode in ("ref", "notes"):
        fh = open(a.out + ".new", "w") if a.out else sys.stdout
        if a.mode == "ref":
            fh.write(json.dumps(make_ref(a.projects[0])) + "\n")
        else:
            for rec in notes(a.projects[0], a.indir):
                fh.write(json.dumps(rec) + "\n")
        if a.out:
            fh.close()
            os.replace(a.out + ".new", a.out)
        return
    if a.mode == "check":
        if len(a.projects) != 1:
            sys.exit("check takes one project")
        ranks = {int(x) for x in a.ranks.split(",")} if a.ranks else None
        fh = open(a.out, "w") if a.out else sys.stdout
        for rec in check(a.projects[0], a.since, a.machine, ranks):
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
    else:
        report(a.projects, a.since, a.machine, a.indir)


if __name__ == "__main__":
    main()
