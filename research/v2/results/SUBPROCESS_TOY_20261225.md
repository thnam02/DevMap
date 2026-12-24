# Subprocess toy: does a change to code a test runs only in a subprocess select that test? (ValueRTS v2.6.2, testmon 2.2.0)

**Scoring rule: the visible rule is the main scoring (`missed_visible`), the original rule beside it. Here the two
are the same: the toy has no flaky or hidden tests, so a test counts as missed when it fails after the change and the
tool did not select it.**

One small experiment, allowed by the user (24 Dec, item 7). Run 2026-12-24T21:29Z on the PC, during the ablation
(nice 19, ionice idle, a 4 GB user scope, everything under /dev/shm/st1225). No stored row was read or changed, and no
environment in use was touched. ValueRTS is the frozen tool proviso-v2.6.2 (47a4243395ab), imported read-only from
its worktree ~/devmap-v262; `src` is clean. testmon runs in a fresh venv: a copy of ~/proviso-work/venv's
site-packages, made in /dev/shm. Script: `research/v2/subprocess_toy_1225.py` (11ca23bae), committed before the run.
Its full output is `results/subprocess_toy_20261225.json`.

## Answers

- **ValueRTS**
  - The record does *not* hold the subprocess's code: both subprocess tests have `funcs: []`.
  - The recorder marks both tests `always: true` instead. A change to that code therefore selects them.
  - Change C (`compute_sub`, reached only in a subprocess) selects both failing tests: complete.
  - The cost: they are also selected for every other change to the package. They were selected for change D (the
    in-process `compute`) and change F (`unrelated` in another module).
- **testmon**
  - The record holds only the test file for the subprocess tests. Its database has no block of `toysub` for them,
    only `tests/test_sub.py` (3 blocks).
  - Change C selects nothing, so both failing tests are **missed**.
  - Changes D and F select exactly the test that calls the changed function in-process.

| Change | Fails after the change (plain run) | ValueRTS v2.6.2 selects | testmon 2.2.0 selects |
|---|---|---|---|
| C: body of `compute_sub` (subprocess only), `x * 3` -> `x * 4` | test_sub_module, test_sub_c | test_sub_c, test_sub_module | **nothing** (2 missed) |
| D: body of `compute` (in-process), `x * 2` -> `x * 5` | test_direct | test_direct, test_sub_c, test_sub_module | test_direct |
| F: body of `unrelated`, `2 - 1` -> `1 + 0` (same value) | none | test_other, test_sub_c, test_sub_module | test_other |

## Toy

```
toysub/__init__.py   (empty)
toysub/worker.py     def compute(x): return x * 2
                     def compute_sub(x): return x * 3
                     if __name__ == "__main__": print(compute_sub(int(sys.argv[1])))
toysub/other.py      def unrelated(): return 2 - 1
tests/test_sub.py    test_sub_module: subprocess.run([sys.executable, "-m", "toysub.worker", "21"]) -> "63"
                     test_sub_c:      subprocess.run([sys.executable, "-c", "from toysub.worker import compute_sub; print(compute_sub(2))"]) -> "6"
tests/test_direct.py test_direct: compute(21) == 42
tests/test_other.py  test_other: unrelated() == 1
pytest.ini           [pytest] testpaths = tests
```

Each change is applied alone, uncommitted, on the recorded commit, and then undone (the script checks that
`git status -uno` is clean again).

## Commands (exact)

The venv, a copy (the original is only read):

```
H=$(grep '^home' ~/proviso-work/venv/pyvenv.cfg | sed 's/^home *= *//')    # uv's cpython-3.12 bin
$H/python3.12 -m venv --without-pip /dev/shm/st1225/venv
cp -a ~/proviso-work/venv/lib/python3.12/site-packages/. /dev/shm/st1225/venv/lib/python3.12/site-packages/
/dev/shm/st1225/venv/bin/python -c "import sys, pytest, testmon, coverage; ..."   # -> 9.1.1 2.2.0 7.10.7
```

The run:

```
cd ~/proviso-dev/research/v2
env -u PROVISO_OFF -u PROVISO_FIX -u PROVISO_MODE systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 \
  nice -n 19 ionice -c3 ~/proviso-work/venv-stats/bin/python subprocess_toy_1225.py /dev/shm/st1225/run /dev/shm/st1225/venv/bin/python
```

Inside the script, each tool runs as the harness runs it:

- **ValueRTS recording:**
  - `dc_engine.record.record(tree, "toysub", covmap.json, PY, ["tests"], 1, "", [], env)`, as `pipeline.covmap`
    calls it. This uses v2.6.2's default settings, warm base included.
  - One process per test file: `PY -m pytest -p dc_engine.covplugin -p no:cacheprovider -q --tb=no -p no:randomly
    <file>`.
- **ValueRTS selection:** `dc_engine.impact.selection(tree, map, PY)` per change, as `pipeline._proviso_row` calls it.
- **testmon recording:** `PY -m pytest --testmon -p no:randomly --tb=no -q --continue-on-collection-errors tests`.
- **testmon selection:**
  - Per change, on a copy of the base database: `PY -m pytest --co --testmon -q -p no:randomly -p collected
    --continue-on-collection-errors tests`.
  - These are pipeline.testmon's and pipeline.testmon_select's commands, the same as papercheck1224_toy.py's.
- **Plain runs:** `PY -m pytest -p no:randomly -q -rA --tb=no tests`, at the base and after each change.

Versions: Python 3.12.16, pytest 9.1.1, pytest-testmon 2.2.0, coverage 7.10.7. Exit code 0.

## Outputs (from `results/subprocess_toy_20261225.json`)

Plain runs:

```
base: all 4 passed
C:    test_sub_module failed, test_sub_c failed; test_direct, test_other passed
D:    test_direct failed; the other 3 passed
F:    all 4 passed
```

ValueRTS's map (recorded in 2.51 s; `__base__` commit 7bf0cd85, not dirty; no fixture marked always):

```
tests/test_direct.py::test_direct    funcs [["toysub/worker.py", 5]]  always False  ok True
tests/test_other.py::test_other      funcs [["toysub/other.py", 1]]   always False  ok True
tests/test_sub.py::test_sub_module   funcs []                         always True   ok True
tests/test_sub.py::test_sub_c        funcs []                         always True   ok True
```

ValueRTS's selections (`impact.selection`'s list, then its `why`):

```
C: [test_sub_c, test_sub_module]               changed_functions [["toysub/worker.py", 9]]
D: [test_direct, test_sub_c, test_sub_module]  changed_functions [["toysub/worker.py", 5]]
F: [test_other, test_sub_c, test_sub_module]   changed_functions [["toysub/other.py", 1]], import_state_changed []
```

testmon's database (per test: file -> number of recorded blocks), recording `4 passed in 0.12s`, rc 0:

```
test_direct      tests/test_direct.py 2, toysub/worker.py 2
test_other       tests/test_other.py 2, toysub/other.py 2
test_sub_module  tests/test_sub.py 3
test_sub_c       tests/test_sub.py 3
```

testmon's selections: C `[]` (rc 0, status select true, collect true), D `[test_direct]`, F `[test_other]`.

## Why, from the frozen tool's source (read only, ~/devmap-v262/src/dc_engine)

- **covplugin.py 447-454:**
  - When a test starts a subprocess, the recorder reads the Popen arguments.
  - If `_runs_project_code(args)` holds, or the arguments cannot be read, it sets `t.always = True` and records
    nothing from the child.
- **covplugin.py 70-95, `_runs_project_code`:** a Python interpreter, pytest, a shell, a launcher or a command named
  after the package counts. Here it is `sys.executable` with `-m`, and with `-c`.
- **impact.py 1407:** an always-marked test is selected whenever anything changed (`if any_change and dep.always(node)`).
- **The map stores no trace of the reason** for the always mark. ALWAYS_RUN_1225.md (PLAN.md 17) therefore reads the
  reason in the B1 projects from the test files: there the always-run tests are, likely, such subprocess tests.

testmon (observed, not traced into its source): the subprocess's lines are not in the database. Only the test file's
blocks are recorded for the two subprocess tests, so no change to `toysub` can select them.

The toy's trees, map, databases and venv stay in /dev/shm/st1225 until this file is committed; they are deleted after
that.
