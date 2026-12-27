"""(user, 2026-12-08) Dry run of noslow.check, the sympy tool check (no lane, no tool run, writes only to a temporary folder).

1. plug/runlist.py with -p noslow on a tiny suite: what a pytest process collected, deselected and ran.
2. A planted slow-marked test: on an existing B3 instance (xarray-4759, its stored plain run, map and testmon database)
   with three of its test ids declared slow-marked, the plain run, ValueRTS and testmon each find them and fail.
3. testmon's deselected entries (after sympy-22005's first check): a slow-marked test that testmon's database lists with
   no duration (NULL or 0), no failure and no result passes; the same test with a duration of 1 s, a failure or a result
   fails; a test listed that way that is not slow-marked fails.

    DRYRUN_PY=<a python with pytest, e.g. ~/proviso-work/v2/swe/envs/sympy__sympy__1.9/bin/python> python noslow_dryrun.py
"""
import json
import os
import sqlite3
import subprocess
import sys
import tempfile

V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
import noslow as ns  # noqa: E402
import pipeline as PL  # noqa: E402

FAIL = []


def want(label, got, exp):
    print(("ok  " if got == exp else "FAIL"), label, "->", got)
    if got != exp:
        FAIL.append(label)


def runlist():
    t = tempfile.mkdtemp(prefix="rl-")
    open(f"{t}/test_a.py", "w").write("import pytest\n@pytest.mark.slow\ndef test_s(): pass\ndef test_f(): pass\n")
    open(f"{t}/test_bad.py", "w").write("import no_such_module_x\n")
    e = dict(os.environ, PYTHONPATH=f"{V}/plug:{t}", RUNLIST_DIR=f"{t}/rl")
    r = subprocess.run([os.environ.get("DRYRUN_PY", sys.executable), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=", "-p", "noslow",
                    "-p", "runlist", "--continue-on-collection-errors", "test_a.py", "test_bad.py"], cwd=t, env=e,
                   capture_output=True, text=True)
    if not os.path.isdir(f"{t}/rl"):
        print(r.stdout[-500:], r.stderr[-500:])
    q = [json.load(open(f"{t}/rl/{f}")) for f in os.listdir(f"{t}/rl")] if os.path.isdir(f"{t}/rl") else []
    want("1 runlist: ran test_f, deselected test_s, test_bad.py a collection error",
         [(sorted(x["items"]), sorted(x["deselected"]), len(x["collect_errors"])) for x in q],
         [(["test_a.py::test_f"], ["test_a.py::test_s"], 1)])


def planted():
    D = os.path.expanduser("~/proviso-work/v2/b3-pydata__xarray/b3/pydata__xarray-4759")
    if not os.path.isdir(D):
        print("skip 2: no stored instance", D)
        return
    base = json.load(open(f"{D}/base_outcomes.json"))
    cov = json.load(open(f"{D}/covmap.json"))
    skips = json.load(open(f"{D}/base_outcomes.json.skips"))
    out = tempfile.mkdtemp(prefix="nsout-")
    ns._slow_ids = lambda tree: ({"nonexistent::slow_test"}, 0)
    ok, res = ns.check(D, base, skips, cov, {"testmon": f"{D}/testmondata"}, None, "pydata__xarray", "0.x", "x", out)
    want("2a no slow-marked test present: plain, ValueRTS, testmon pass",
         [res["tools"][k]["ok"] for k in ("plain run", "ValueRTS", "testmon")], [True, True, True])
    some = sorted(n for n in base if "::" in n and base[n][0] and n in cov)[:3]
    ns._slow_ids = lambda tree: (set(some), 0)
    ok, res = ns.check(D, base, skips, cov, {"testmon": f"{D}/testmondata"}, None, "pydata__xarray", "0.x", "x", out)
    want("2b 3 planted slow-marked ids: found in plain, ValueRTS, testmon; check fails",
         ([res["tools"][k]["slow_found"] for k in ("plain run", "ValueRTS", "testmon")], ok), ([3, 3, 3], False))


def testmon_case(label, rows, exp_ok):
    """A two-test suite (t.py::a, t.py::b) whose testmon database adds the rows given; t.py::s is slow-marked."""
    d = tempfile.mkdtemp(prefix="tm-")
    db = f"{d}/testmondata"
    c = sqlite3.connect(db)
    c.execute("create table test_execution (id integer primary key, environment_id integer, test_name text, "
              "duration float, failed bit, forced bit)")
    for n, du, fa, fo in [("t.py::a", 0.5, 0, 0), ("t.py::b", 0.2, 0, 0), *rows]:
        c.execute("insert into test_execution (environment_id, test_name, duration, failed, forced) values (1,?,?,?,?)",
                  (n, du, fa, fo))
    c.commit()
    c.close()
    ns._slow_ids = lambda tree: ({"t.py::s"}, 0)
    base = {"t.py::a": [True, 0.5], "t.py::b": [True, 0.2]}
    _, res = ns.check(d, base, {}, {"t.py::a": [], "t.py::b": []}, {"testmon": db}, None, "sympy__sympy", "x", "x", d)
    e = res["tools"]["testmon"]
    want(f"3 {label}", (e["ok"], e["tests"], e["slow_found"], e["deselected"], e["deselected_not_slow"]), exp_ok)


if __name__ == "__main__":
    runlist()
    planted()
    # (ok, tests, slow_found, deselected, deselected_not_slow)
    testmon_case("slow test listed, duration NULL, no failure, no result: deselected, passes",
                 [("t.py::s", None, 0, None)], (True, 2, 0, 1, 0))
    testmon_case("slow test listed, duration 0, no failure, no result: deselected, passes",
                 [("t.py::s", 0.0, 0, None)], (True, 2, 0, 1, 0))
    testmon_case("same slow test with a duration of 1 s: ran, fails",
                 [("t.py::s", 1.0, 0, None)], (False, 3, 1, 0, 0))
    testmon_case("same slow test with a duration of 1 s and a result: ran, fails",
                 [("t.py::s", 1.0, 0, 0)], (False, 3, 1, 0, 0))
    testmon_case("same slow test, duration 0 but a result (forced set): fails",
                 [("t.py::s", 0.0, 0, 0)], (False, 3, 1, 0, 0))
    testmon_case("same slow test, no duration but failed: fails",
                 [("t.py::s", None, 1, None)], (False, 3, 1, 0, 0))
    testmon_case("a test that is not slow-marked listed without a result: fails",
                 [("t.py::n", None, 0, None)], (False, 2, 0, 1, 1))
    print("dry run:", "FAILED " + "; ".join(FAIL) if FAIL else "all cases as expected")
    sys.exit(1 if FAIL else 0)
