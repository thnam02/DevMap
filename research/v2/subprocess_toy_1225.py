"""subprocess_toy_1225.py (user, 24 Dec item 7, allowed as one small experiment; run 25 Dec): a toy package whose code a
test runs only in a subprocess. Does ValueRTS's record (proviso-v2.6.2, worktree ~/devmap-v262, read only) include
that code, and does a change to it select the test? The same for testmon 2.2.0 (as the harness runs it).

Toy `toysub`:
  toysub/worker.py   compute(x) (called in-process by test_direct) and compute_sub(x) (reached only by
                     `python -m toysub.worker N`, i.e. in a subprocess)
  toysub/other.py    unrelated()
Tests:
  tests/test_sub.py     test_sub_module: subprocess.run([sys.executable, "-m", "toysub.worker", "21"]) prints 63
                        test_sub_c:      subprocess.run([sys.executable, "-c", "from toysub.worker import compute_sub; ..."])
  tests/test_direct.py  test_direct: compute(21) == 42 (in-process; control)
  tests/test_other.py   test_other: unrelated() == 1 (in-process)
Changes (each alone, uncommitted, on the recorded commit):
  C  the body of compute_sub (3 -> 4): only the two subprocess tests fail
  D  the body of compute (control, in-process): only test_direct fails
  F  the body of unrelated (2-1 -> 1+0, same value): no test fails

ValueRTS: dc_engine.record.record(tree, "toysub", map, PY, ["tests"], 1, "", [], env) as pipeline.covmap calls it
(warm base on, v2.6.2's default), then dc_engine.impact.selection(tree, map, PY) for each change (as
pipeline._proviso_row). testmon: papercheck1224_toy's commands (pipeline.testmon's record command, pipeline.
testmon_select's `--co --testmon -p collected`), its database dumped per test (file: recorded blocks).

  subprocess_toy_1225.py WORKDIR PYTHON   -> WORKDIR/toy_result.json (printed too)
PYTHON: a throwaway interpreter with pytest and pytest-testmon 2.2.0 (a fresh venv copy, never one in use)."""
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.expanduser("~/devmap-v262")
SRC = os.path.join(WT, "src")
sys.path[:0] = [SRC, HERE]
from dc_engine import record as REC, impact as I  # noqa: E402
assert os.path.realpath(REC.__file__).startswith(os.path.realpath(WT) + os.sep), REC.__file__
assert os.path.realpath(I.__file__).startswith(os.path.realpath(WT) + os.sep), I.__file__
import papercheck1224_toy as PT  # noqa: E402  (run, testmon_dump, PLUG; its module level defines only)

WORKER = '''"""toy worker"""
import sys


def compute(x):
    return x * 2


def compute_sub(x):
    return x * 3


if __name__ == "__main__":
    print(compute_sub(int(sys.argv[1])))
'''
OTHER = '''def unrelated():
    return 2 - 1
'''
TESTS = {
    "tests/__init__.py": "",
    "tests/test_sub.py": '''import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _env():
    return {**os.environ, "PYTHONPATH": ROOT}


def test_sub_module():
    r = subprocess.run([sys.executable, "-m", "toysub.worker", "21"], capture_output=True, text=True, cwd=ROOT,
                       env=_env())
    assert r.stdout.strip() == "63"


def test_sub_c():
    r = subprocess.run([sys.executable, "-c", "from toysub.worker import compute_sub; print(compute_sub(2))"],
                       capture_output=True, text=True, cwd=ROOT, env=_env())
    assert r.stdout.strip() == "6"
''',
    "tests/test_direct.py": '''from toysub.worker import compute


def test_direct():
    assert compute(21) == 42
''',
    "tests/test_other.py": '''from toysub.other import unrelated


def test_other():
    assert unrelated() == 1
''',
}
CHANGES = {"C": ("toysub/worker.py", WORKER.replace("return x * 3", "return x * 4")),
           "D": ("toysub/worker.py", WORKER.replace("return x * 2", "return x * 5")),
           "F": ("toysub/other.py", OTHER.replace("return 2 - 1", "return 1 + 0"))}
for _f, _s in CHANGES.values():
    assert _s not in (WORKER, OTHER)


def write_tree(t):
    os.makedirs(os.path.join(t, "toysub"), exist_ok=True)
    os.makedirs(os.path.join(t, "tests"), exist_ok=True)
    open(os.path.join(t, "toysub", "__init__.py"), "w").write("")
    open(os.path.join(t, "toysub", "worker.py"), "w").write(WORKER)
    open(os.path.join(t, "toysub", "other.py"), "w").write(OTHER)
    for f, s in TESTS.items():
        open(os.path.join(t, f), "w").write(s)
    open(os.path.join(t, "pytest.ini"), "w").write("[pytest]\ntestpaths = tests\n")


def base_of(f):
    return WORKER if f.endswith("worker.py") else OTHER


def env(py, tree, **kw):
    e = {"PATH": os.path.dirname(py) + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin"),
         "HOME": os.environ.get("HOME", "/tmp"), "PYTHONDONTWRITEBYTECODE": "1", "PROVISO_PY": py,
         "PYTHONPATH": os.pathsep.join([tree, PT.PLUG])}
    e.update(kw)
    return e


def outcomes(py, tree):
    r = PT.run([py, "-m", "pytest", "-p", "no:randomly", "-q", "-rA", "--tb=no", "tests"], tree, env(py, tree))
    res = {}
    for line in r.stdout.splitlines():
        for k in ("PASSED", "FAILED", "ERROR"):
            if line.startswith(k + " "):
                res[line.split()[1]] = k.lower()
    return res


def git(t, *a):
    return subprocess.run(["git", "-C", t, *a], capture_output=True, text=True)


def valuerts_part(py, root):
    t = os.path.join(root, "vr")
    write_tree(t)
    git(t, "init", "-q")
    git(t, "add", "-A")
    git(t, "-c", "user.name=toy", "-c", "user.email=toy@example.invalid", "commit", "-q", "-m", "toy base")
    out = os.path.join(root, "covmap.json")
    t0 = time.time()
    m = REC.record(t, "toysub", out, py, ["tests"], 1, "", [], env(py, t))
    rec = {"record_s": round(time.time() - t0, 2), "base": m.get("__base__"),
           "entries": {k: v for k, v in m.items() if not k.startswith("__")},
           "fixtures_always": sorted(k for k, v in (m.get("__fixtures__") or {}).items() if v.get("always"))}
    saved = dict(os.environ)
    os.environ.update({"PYTHONPATH": t, "PROVISO_PY": py})
    try:
        for name, (f, src) in CHANGES.items():
            open(os.path.join(t, f), "w").write(src)
            sel, why = I.selection(t, json.load(open(out)), py)
            rec[name] = {"selected": None if sel is None else sorted(sel), "why": why}
            open(os.path.join(t, f), "w").write(base_of(f))
            assert not git(t, "status", "--porcelain", "-uno").stdout.strip(), git(t, "status", "--porcelain").stdout
    finally:
        os.environ.clear()
        os.environ.update(saved)
    return rec


def testmon_part(py, root):
    t = os.path.join(root, "tm")
    write_tree(t)
    r = PT.run([py, "-m", "pytest", "--testmon", "-p", "no:randomly", "--tb=no", "-q", "--continue-on-collection-errors",
                "tests"], t, env(py, t))
    db = os.path.join(root, "testmondata.base")
    shutil.copy(os.path.join(t, ".testmondata"), db)
    rec = {"record_rc": r.returncode, "record_tail": r.stdout.strip().splitlines()[-1:],
           "recorded_files_per_test (file: number of recorded blocks)": PT.testmon_dump(db)}
    for name, (f, src) in CHANGES.items():
        open(os.path.join(t, f), "w").write(src)
        shutil.copy(db, os.path.join(t, ".testmondata"))
        o, stf = os.path.join(root, f"tm_{name}.json"), os.path.join(root, f"tm_{name}.status.json")
        r = PT.run([py, "-m", "pytest", "--co", "--testmon", "-q", "-p", "no:randomly", "-p", "collected",
                    "--continue-on-collection-errors", "tests"], t, env(py, t, COLLECTED_OUT=o, COLLECTED_TESTMON_OUT=stf))
        rec[name] = {"selected": json.load(open(o)), "status": json.load(open(stf)), "rc": r.returncode}
        open(os.path.join(t, f), "w").write(base_of(f))
    return rec


def main():
    root, py = os.path.abspath(sys.argv[1]), sys.argv[2]
    os.makedirs(root, exist_ok=True)
    res = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "python": py,
           "valuerts": {"tag": "proviso-v2.6.2", "commit": git(WT, "rev-parse", "HEAD").stdout.strip(),
                        "src_dirty": bool(git(WT, "status", "--porcelain", "--", "src").stdout.strip())},
           "versions": PT.run([py, "-c", "import sys; from importlib.metadata import version as v; "
                                         "print(sys.version.split()[0], v('pytest'), v('pytest-testmon'), v('coverage'))"],
                              root, os.environ.copy()).stdout.strip(),
           "changes": {"C": "body of compute_sub (subprocess only): x * 3 -> x * 4",
                       "D": "body of compute (in-process, control): x * 2 -> x * 5",
                       "F": "body of unrelated: 2 - 1 -> 1 + 0 (same value)"}}
    t = os.path.join(root, "plain")
    write_tree(t)
    res["outcomes_base"] = outcomes(py, t)
    for name, (f, src) in CHANGES.items():
        open(os.path.join(t, f), "w").write(src)
        res[f"outcomes_{name}"] = outcomes(py, t)
        open(os.path.join(t, f), "w").write(base_of(f))
    res["valuerts"].update(valuerts_part(py, root))
    res["testmon"] = testmon_part(py, root)
    json.dump(res, open(os.path.join(root, "toy_result.json"), "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
