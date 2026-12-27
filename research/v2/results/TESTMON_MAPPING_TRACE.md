# Why testmon holds no line of pygments/styles/_mapping.py (pygments pair 4a8a7b2c28b4)

2026-12-24. One small experiment, PC, in a throw-away copy only. The copy was the tree of the pair's parent
28e58aa93c0d, made with `git archive` from `~/proviso-work/v2/pygments/src` into /dev/shm. It ran in B1's own
interpreter (`~/proviso-work/venv`: Python 3.12.16, pytest 9.1.1, pytest-testmon 2.2.0, coverage 7.10.7) with the
harness command and environment from pipeline.py:130-141 and 454-457. The venv was used read-only (no install, and
PYTHONDONTWRITEBYTECODE=1 as in the harness) and was not copied. The stored database was opened read-only. The copy
was deleted afterwards. Background: results/PAPER_CHECKS_1224_FOLLOWUP.md section 4 (cc528c3d1).

## Paragraph

testmon has no line of `pygments/styles/_mapping.py` because the module is imported, and its only code (the
module-level `STYLES = {...}` dict; the file has no function) runs, while pytest itself is starting up. That happens
before testmon's coverage exists, and even before collection. `import pytest` loads `_pytest/_io/terminalwriter.py`,
whose lines 13-17 import pygments for pytest's own highlighting. With the harness's PYTHONPATH (the tree first),
that pygments is the project tree under test, not the venv's Pygments 2.21. The chain
`terminalwriter.py:14 → pygments/formatters/terminal.py:11 → pygments/formatter.py:14 →
pygments/styles/__init__.py:13 (from pygments.styles._mapping import STYLES)` executes `_mapping.py` in full.
testmon 2.2.0 creates and starts its Coverage object only in `start_testmon` (testmon_core.py:531-532, called from
the `pytest_runtest_protocol` hookwrapper, pytest_testmon.py:388-392) for the first test run. A probe plugin saw
`sys.gettrace()` = None at `pytest_configure` and at `pytest_collection_finish`, and a CTracer only from that first
test on. A cached module is never executed again, so no test's context ever contains a line of the file. test_contrasts
reads `STYLES` only as data, through `get_all_styles()` (styles/__init__.py:56-61), so it records `styles/__init__.py`
and the 46 style modules it loads lazily, but not `_mapping.py`.

No filter excludes the file. testmon's include list is `<rootdir>/*` and its omit list is the interpreter's
sysconfig library directories (testmon_core.py:487-494). An added probe test that runs
`importlib.reload(pygments.styles._mapping)` after coverage has started got a `pygments/styles/_mapping.py` record
in the new database at once. The cause is the same for every data-only module that pytest's start-up imports from
the tree. In the stored database, `pygments/lexers/_mapping.py`, `pygments/formatters/_mapping.py` and
`pygments/unistring.py` are also in 0 of 5,270 test records. The other 18 modules loaded by then have functions,
so they do appear (for example `pygments/util.py` in 3,664 records).

So the hypothesis "imported at collection, before coverage starts" is right in kind but wrong on the point in time.
The import happens earlier, at pytest's own start-up, through pytest's pygments dependency. Even without that, the
test module's `import pygments.styles` at collection would hide the file in the same way.

**Established:**
- the first-import stack;
- that coverage is off at configure and collection end and on at the first test;
- that the file is not filtered out (the reload variant records it);
- that the stored database has no record of any of the 3 data-only start-up modules;
- the file:line points in testmon, pytest and pygments.

**Not established:**
- the full-suite run was not repeated (the copy ran only `tests/contrast`, 1 test, plus the probe test);
- the copy had no `.git` directory (testmon's rootdir is still the tree root);
- how the harness's `--ignore` of extension-less example files would interact: it was not applied, and it does not
  touch tests/contrast;
- how far this start-up import also explains testmon's other import-time misses on pygments (not checked, only this
  pair).

## Evidence

### 1. testmon 2.2.0 source (`~/proviso-work/venv/lib/python3.12/site-packages/testmon/`)

- `pytest_testmon.py:388-392`: the hookwrapper `pytest_runtest_protocol` calls
  `self.testmon.start_testmon(item.nodeid, ...)`. This is the first point where testmon touches coverage. Its
  `pytest_configure` (250-275) only reads configuration and the database and registers plugins.
- `testmon_core.py:527-537`, `start_testmon`: `if self.cov is None: self.setup_coverage()` (531-532), then
  `start_cov()` and `self.cov.switch_context(test_name)` (536).
- `testmon_core.py:487-525`, `setup_coverage`: `"include": [os.path.join(self.rootdir, "*")]` (489), and `"omit"` set
  to the sysconfig `*lib` paths (490-494). `Coverage(data_file=..., config_file=False, **params)` means that no
  .coveragerc or setup.cfg omit applies.
- `testmon_core.py:583-605`, `get_nodes_files_lines`: lines are attributed by coverage context, one per test name.
  Lines in the empty context are dropped (601). Anything executed before the Coverage object exists is not measured
  at all.
- `process_code.py:291-306`, `create_fingerprint`: a file enters a test's record only if a covered line of that test
  falls in one of the file's blocks.

### 2. pytest imports the tree's pygments at start-up (`_pytest/_io/terminalwriter.py:13-17`)

```
13:import pygments
14:from pygments.formatters.terminal import TerminalFormatter
15:from pygments.lexer import Lexer
16:from pygments.lexers.diff import DiffLexer
17:from pygments.lexers.python import PythonLexer
```

### 3. Probe: the first import of `pygments.styles._mapping`

A `sys.meta_path` finder was installed before `import pytest`, then `pytest.main` ran with the harness arguments
`--testmon -p no:randomly --tb=no -q --continue-on-collection-errors tests/contrast`. Frozen importlib frames are
left out below:

```
PROBE first import of pygments.styles._mapping; stack (outermost first):
PROBE   /dev/shm/tmtrace/probe/run_probe.py:11 <module>                       (import pytest)
PROBE   .../site-packages/pytest/__init__.py:8 <module>
PROBE   .../site-packages/_pytest/_code/__init__.py:5 <module>
PROBE   .../site-packages/_pytest/_code/code.py:41 <module>
PROBE   .../site-packages/_pytest/_io/__init__.py:3 <module>
PROBE   .../site-packages/_pytest/_io/terminalwriter.py:14 <module>
PROBE   /dev/shm/tmtrace/tree/pygments/formatters/terminal.py:11 <module>
PROBE   /dev/shm/tmtrace/tree/pygments/formatter.py:14 <module>
PROBE   /dev/shm/tmtrace/tree/pygments/styles/__init__.py:13 <module>
PROBE after 'import pytest': _mapping in sys.modules = True ; pygments from /dev/shm/tmtrace/tree/pygments/__init__.py
PROBE at first runtest_protocol (tests/contrast/test_contrasts.py::test_contrasts): _mapping loaded=True file=/dev/shm/tmtrace/tree/pygments/styles/_mapping.py trace=<coverage.CTracer object at 0x...>
```

The order was confirmed with the harness command, without any probe, run under `python -X importtime -m pytest ...`.
In its stderr, `pygments.styles._mapping` is at line 120 and `pygments.formatters.terminal` at 125, both nested
under `_pytest._io.terminalwriter` (148). `coverage` and `testmon.*` come only at lines 436-444, when the plugin
module is imported. Even then no Coverage object is created.

### 4. Probe: is coverage on before the first test?

A plugin given with `-p` printed `sys.gettrace()`:

```
PROBE3 pytest_configure: trace = None
PROBE3 collection_finish: trace = None
```

At the first `pytest_runtest_protocol` (after testmon's hookwrapper has run) it is `coverage.CTracer` (section 3).

Modules from the tree already in `sys.modules` at that moment (21):

```
pygments, pygments.console, pygments.filter, pygments.filters, pygments.formatter, pygments.formatters,
pygments.formatters._mapping, pygments.formatters.terminal, pygments.lexer, pygments.lexers,
pygments.lexers._mapping, pygments.lexers.diff, pygments.lexers.python, pygments.modeline, pygments.plugin,
pygments.regexopt, pygments.styles, pygments.styles._mapping, pygments.token, pygments.unistring, pygments.util
```

### 5. Recording in the copy, and the reload variant

- Plain recording of `tests/contrast` (1 test): the new `.testmondata` holds `pygments/styles/__init__.py` and 46
  style modules for `test_contrasts`, and no `_mapping.py`. That matches the stored record, which has 51 files: the
  same files plus `style.py`, `token.py`, `tests/conftest.py` and the test file.
- Variant: an added `tests/contrast/test_zz_reload_probe.py` ran
  `importlib.reload(pygments.styles._mapping)` inside the test. The recording passed 2 tests. Query on the new
  database:

```
records with pygments/styles/_mapping.py: [('tests/contrast/test_zz_reload_probe.py::test_reload_mapping', 'pygments/styles/_mapping.py')]
files per test: {'...test_reload_mapping': 3, 'tests/contrast/test_contrasts.py::test_contrasts': 51}
```

So testmon records the file as soon as its module-level code runs while coverage is on. Its include and omit
filters, the "generated file" header of `_mapping.py`, and the paths are not the cause.

### 6. Stored database (`~/proviso-work/v2/pygments/b1/4a8a7b2c28b4/testmondata`, read-only)

Number of test records (of 5,270) that contain each of the 21 modules loaded before coverage starts:

```
pygments/formatters/_mapping.py: 0    pygments/lexers/_mapping.py: 0    pygments/styles/_mapping.py: 0
pygments/unistring.py: 0
pygments/util.py: 3664   pygments/lexer.py: 3724   pygments/lexers/__init__.py: 2743   pygments/filter.py: 3024
pygments/token.py: 1525  pygments/regexopt.py: 268  pygments/formatter.py: 233  pygments/styles/__init__.py: 222
pygments/__init__.py: 31  pygments/lexers/python.py: 32  pygments/plugin.py: 27  pygments/lexers/diff.py: 18
pygments/modeline.py: 18  pygments/formatters/__init__.py: 13  pygments/filters/__init__.py: 11
pygments/console.py: 7  pygments/formatters/terminal.py: 6
```

The four modules with 0 records hold only module-level data. The others enter records through their functions'
blocks.

### Commands (what was run)

```
git -C ~/proviso-work/v2/pygments/src archive 28e58aa93c0d | tar -x -C /dev/shm/tmtrace/tree
cd /dev/shm/tmtrace/tree
PATH=~/proviso-work/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 \
PYTHONPATH=<tree>:~/proviso-dev/src:~/proviso-dev/research/v2/plug[:<probe dir>] \
  nice -n 19 ~/proviso-work/venv/bin/python [probe/run_probe.py | -m pytest] [-p tmprobe|tmprobe2|tmprobe3] \
  --testmon -p no:randomly --tb=no -q --continue-on-collection-errors tests/contrast
nice -n 19 python -X importtime -m pytest --testmon ... tests/contrast 2> imptime.txt
rm -rf /dev/shm/tmtrace
```
