"""papercheck1224_toy.py (user, 2026-12-24, PAPER_CHECKS_1224 item 1): what testmon 2.2.0, NameRTS (its own mode) and
EkstaP select on an import-time change. A toy package with a module-level table FORMATS = {"iso": _iso, "us": _us},
a function render() that reads it, tests that call render and tests that do not. Change A (import-time): "us" maps
to another function (_us_v2), no function body changes. Change B (control): the body of _us changes, the table does not.

Each tool runs as the harness runs it, read-only reuse of its code paths:
  testmon : pipeline.testmon (record: pytest --testmon -p no:randomly --tb=no -q --continue-on-collection-errors) and
            pipeline.testmon_select (pytest --co --testmon -q -p no:randomly -p collected ...; plug/collected.py)
  NameRTS : pipeline.namerts -> namerts_driver.py init|select, NAMERTS_WORKERS=2 (its own isolation mode:
            pytest -n 2 --dist=isolation), NAMERTS_SCOPE = the test target
  EkstaP  : ekstap_driver.py init|select (NameRTS's EkstaziP class, use_isolation=False)
Also run, for reference: every test after each change (which fail), and testmon's own run of its selection.

Usage: python papercheck1224_toy.py WORKDIR PYTHON  -> WORKDIR/toy_result.json (printed too)
PYTHON: a throwaway interpreter with pytest, pytest-testmon 2.2.0 and NameRTS's dependencies importable."""
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PLUG = os.path.join(HERE, "plug")
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))

FMT_BASE = '''"""toy formats"""


def _iso(d):
    return "%04d-%02d-%02d" % d


def _us(d):
    return "%02d/%02d/%04d" % (d[1], d[2], d[0])


def _us_v2(d):
    return "%d/%d/%04d" % (d[1], d[2], d[0])


FORMATS = {"iso": _iso, "us": _us}


def render(d, style="iso"):
    return FORMATS[style](d)


def plain(x):
    return str(x)
'''
CHANGE_A = FMT_BASE.replace('FORMATS = {"iso": _iso, "us": _us}', 'FORMATS = {"iso": _iso, "us": _us_v2}')
CHANGE_B = FMT_BASE.replace('return "%02d/%02d/%04d" % (d[1], d[2], d[0])', 'return "%d/%d/%04d" % (d[1], d[2], d[0])')
assert CHANGE_A != FMT_BASE and CHANGE_B != FMT_BASE

TESTS = {
    "tests/__init__.py": "",
    "tests/test_render.py": '''from toyfmt.fmt import render


def test_render_iso():
    assert render((2024, 1, 2), "iso") == "2024-01-02"


def test_render_us():
    assert render((2024, 1, 2), "us") == "01/02/2024"
''',
    "tests/test_plain.py": '''from toyfmt.fmt import plain


def test_plain():
    assert plain(3) == "3"
''',
    "tests/test_unrelated.py": '''def test_arith():
    assert 1 + 1 == 2
''',
}


def write_tree(t, fmt):
    os.makedirs(os.path.join(t, "toyfmt"), exist_ok=True)
    os.makedirs(os.path.join(t, "tests"), exist_ok=True)
    open(os.path.join(t, "toyfmt", "__init__.py"), "w").write("")
    open(os.path.join(t, "toyfmt", "fmt.py"), "w").write(fmt)
    for f, s in TESTS.items():
        open(os.path.join(t, f), "w").write(s)
    open(os.path.join(t, "pytest.ini"), "w").write("[pytest]\ntestpaths = tests\n")


def env(py, tree, **kw):   # pipeline.env with this tree (pythonpath [tree], plug)
    e = {"PATH": os.path.dirname(py) + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin"),
         "HOME": os.environ.get("HOME", "/tmp"), "PYTHONDONTWRITEBYTECODE": "1", "PROVISO_PY": py,
         "PYTHONPATH": os.pathsep.join([tree, PLUG])}
    e.update(kw)
    return e


def run(cmd, cwd, e, timeout=600):
    r = subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True, timeout=timeout)
    return r


def outcomes(py, tree):
    r = run([py, "-m", "pytest", "-p", "no:randomly", "-q", "-rA", "--tb=no", "tests"], tree, env(py, tree))
    res = {}
    for line in r.stdout.splitlines():
        for k in ("PASSED", "FAILED", "ERROR"):
            if line.startswith(k + " "):
                res[line.split()[1]] = k.lower()
    return res


def testmon_dump(db):
    con = sqlite3.connect(db)
    out = {}
    try:
        rows = con.execute("SELECT te.test_name, fp.filename, fp.method_checksums FROM test_execution te "
                           "JOIN test_execution_file_fp tef ON tef.test_execution_id = te.id "
                           "JOIN file_fp fp ON fp.id = tef.fingerprint_id").fetchall()
        for t, f, mc in rows:
            n = len(mc) // 4 if isinstance(mc, (bytes, bytearray)) else None
            out.setdefault(t, {})[f] = n
    except sqlite3.Error as ex:
        out = {"error": str(ex)}
    con.close()
    return out


BLOCKS = r"""
import json, sys
from testmon.process_code import Module
out = {}
for k in ("base", "A", "B"):
    m = Module(source_code=open(sys.argv[1] + "." + k).read())
    out[k] = [[b.name, b.start, b.end, b.checksum] for b in m.blocks]
print(json.dumps(out))
"""


def testmon_blocks(py, root):
    """testmon's own blocks of toyfmt/fmt.py (testmon.process_code.Module) before and after each change"""
    base = os.path.join(root, "fmt.py")
    for k, src in (("base", FMT_BASE), ("A", CHANGE_A), ("B", CHANGE_B)):
        open(base + "." + k, "w").write(src)
    r = run([py, "-c", BLOCKS, base], root, env(py, root))
    d = json.loads(r.stdout)
    b0 = {x[3] for x in d["base"]}
    return {"blocks_base": d["base"],
            **{f"blocks_changed_{k}": [x for x in d[k] if x[3] not in b0] for k in ("A", "B")}}


def nr_explain(logs, tree):
    """NameRTS's own log of the last selection: its modified elements (checksums) and the names they belong to in its
    cache (nbdp_cache.json of the tree), and the dependent-checksum counts per test file"""
    fs = sorted((os.path.join(d, f) for d, _, ff in os.walk(logs) for f in ff), key=os.path.getmtime)
    if not fs:
        return None
    txt = open(fs[-1]).read()
    out = {"log": os.path.relpath(fs[-1], os.path.dirname(logs)), "modified": None, "dependent": []}
    lines = txt.splitlines()
    for i, l in enumerate(lines):
        if "Checksums for modified elements" in l:
            out["modified"] = lines[i + 1].strip()
        if "Dependent checksums for" in l or "Tests to run (" in l:
            out["dependent"].append(l.split(" - INFO - ", 1)[-1])
    names = {}

    def walk(x, path):
        if isinstance(x, dict):
            if isinstance(x.get("checksum"), str):
                names.setdefault(x["checksum"], []).append("/".join(path))
            for k, v in x.items():
                walk(v, path + [str(k)])
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, path + [str(i)])
    cp = os.path.join(tree, "nbdp_cache.json")
    if os.path.exists(cp):
        walk(json.load(open(cp)), [])
    import re
    out["modified_names"] = {c: names.get(c) for c in re.findall(r"[0-9a-f]{16}", out["modified"] or "")}
    return out


def testmon_part(py, root):
    t = os.path.join(root, "tm")
    write_tree(t, FMT_BASE)
    r = run([py, "-m", "pytest", "--testmon", "-p", "no:randomly", "--tb=no", "-q", "--continue-on-collection-errors",
             "tests"], t, env(py, t))
    db = os.path.join(root, "testmondata.base")
    shutil.copy(os.path.join(t, ".testmondata"), db)
    rec = {"record_rc": r.returncode, "record_tail": r.stdout.strip().splitlines()[-1:],
           "recorded_files_per_test (file: number of recorded blocks)": testmon_dump(db),
           **testmon_blocks(py, root)}
    for name, src in (("A", CHANGE_A), ("B", CHANGE_B)):
        open(os.path.join(t, "toyfmt", "fmt.py"), "w").write(src)
        shutil.copy(db, os.path.join(t, ".testmondata"))
        out, stf = os.path.join(root, f"tm_{name}.json"), os.path.join(root, f"tm_{name}.status.json")
        r = run([py, "-m", "pytest", "--co", "--testmon", "-q", "-p", "no:randomly", "-p", "collected",
                 "--continue-on-collection-errors", "tests"], t,
                env(py, t, COLLECTED_OUT=out, COLLECTED_TESTMON_OUT=stf))
        rec[name] = {"selected": json.load(open(out)), "status": json.load(open(stf)), "rc": r.returncode}
        open(os.path.join(t, "toyfmt", "fmt.py"), "w").write(FMT_BASE)
    return rec


def nr_part(py, root, driver, tag):
    t = os.path.join(root, tag)
    cache = os.path.join(root, tag + "-cache")
    write_tree(t, FMT_BASE)
    deps = os.path.join(W, "nr-deps-3.12")   # the harness's NameRTS dependencies for Python 3.12 (read only)
    e = {**os.environ, **env(py, t), "NAMERTS_HOME": os.path.join(W, "NameRTS"),
         "NAMERTS_BIN": os.path.join(HERE, "nrts-bin"), "NAMERTS_DEPS": deps,
         "NAMERTS_LOGS": os.path.join(root, tag + "-logs"), "NAMERTS_SCOPE": "tests", "NAMERTS_WORKERS": "2",
         "NAMERTS_TEST_DIRS": "", "NAMERTS_EXTRA_PATH": PLUG, "HARNESS_CFG_EXCLUDE": "0",
         "PATH": os.path.dirname(py) + os.pathsep + os.environ.get("PATH", "")}
    e.pop("PYTHONPATH", None)   # namerts_driver.setup sets it (tree + NameRTS's instrumentor and xdist)
    r = run([py, os.path.join(HERE, driver), "init", t, cache, "sqlglot"], root, e)
    rec = {"init_rc": r.returncode, "init_tail": (r.stdout + r.stderr).strip().splitlines()[-3:]}
    dep = os.path.join(cache, "dependencies.json")
    rec["dependencies.json"] = json.load(open(dep)) if os.path.exists(dep) else None
    key = "NAMERTS_SELECTED " if tag == "nr" else "EKSTAP_SELECTED "
    for name, src in (("A", CHANGE_A), ("B", CHANGE_B)):
        open(os.path.join(t, "toyfmt", "fmt.py"), "w").write(src)
        r = run([py, os.path.join(HERE, driver), "select", t, cache, "sqlglot"], root, e)
        sel = next((json.loads(l[len(key):]) for l in r.stdout.splitlines() if l.startswith(key)), None)
        rec[name] = {"selected_files": sel, "rc": r.returncode,
                     "tail": None if sel is not None else (r.stdout + r.stderr)[-1500:]}
        if tag == "nr":
            rec[name]["explain"] = nr_explain(e["NAMERTS_LOGS"], t)
        open(os.path.join(t, "toyfmt", "fmt.py"), "w").write(FMT_BASE)
    return rec


def main():
    root, py = os.path.abspath(sys.argv[1]), sys.argv[2]
    os.makedirs(root, exist_ok=True)
    res = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "python": py,
           "versions": run([py, "-c", "from importlib.metadata import version as v; print(v('pytest'), "
                                      "v('pytest-testmon'), v('coverage'))"], root, os.environ.copy()).stdout.strip(),
           "change_A": 'FORMATS = {"iso": _iso, "us": _us} -> {"iso": _iso, "us": _us_v2} (module level only)',
           "change_B": "body of _us changed (control)"}
    t = os.path.join(root, "plain")
    write_tree(t, FMT_BASE)
    res["outcomes_base"] = outcomes(py, t)
    for name, src in (("A", CHANGE_A), ("B", CHANGE_B)):
        open(os.path.join(t, "toyfmt", "fmt.py"), "w").write(src)
        res[f"outcomes_{name}"] = outcomes(py, t)
    res["testmon"] = testmon_part(py, root)
    res["namerts"] = nr_part(py, root, "namerts_driver.py", "nr")
    res["ekstap"] = nr_part(py, root, "ekstap_driver.py", "ek")
    json.dump(res, open(os.path.join(root, "toy_result.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
