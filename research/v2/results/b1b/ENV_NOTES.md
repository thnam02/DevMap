# B1b environments: fixes and groups not runnable on Python 3.12 (2026-11-28)

Proviso needs Python 3.12 (sys.monitoring), so every SWE environment is a Python 3.12 one (swe_probe.py). Before B1b
reached them, `research/v2/b1b_preflight.py` collected the suite of one not-yet-run instance per environment (fixed
version on PYTHONPATH, no install). Candidate fixes were tested without touching an environment: pinned packages in a
scratch folder on PYTHONPATH, or a throwaway copy of the environment with the tree installed. Environments were changed
only while B1b was stopped between instances.

## Rule for environment changes (user decision, 2026-11-30; applies from then on, B1 and B1b alike)

An environment may be changed only to make a project install or collect on Python 3.12, only when no job uses it, never
for one tool only, and every change is listed in this file with the instances it affects. A candidate change is tested
first on a throwaway copy of the environment. The fixes listed in the next section predate this rule.

## Fixed (a test dependency was missing or too new)

| Environment | Symptom | Installed | After (collected tests, one instance) | Rows |
|---|---|---|---|---|
| pylint 2.13 | `No module named 'toml'` (older commits of the group import it); 7 of 8 instances skipped | toml 0.10.2 | 1,383-1,682 per instance (7 checked) | the group's 8 rows superseded and re-run (one dependencies hash) |
| pylint 2.10 | `No module named 'appdirs'` in tests/conftest.py | appdirs 1.4.4 | 1,693 | none yet (installed before the group ran) |
| sphinx 3.5 | `cannot import name 'environmentfilter' from 'jinja2'` (removed in Jinja2 3.1) | jinja2 3.0.3 | 1,624 | none yet |
| sphinx 4.0 | same | jinja2 3.0.3 | 1,528 | the group's earlier commits run (5 ok); its later 4.0.x commits fail on Python 3.12 (`from types import Union`, below): 11 skipped |

## Not runnable on Python 3.12 (their own code; no dependency fixes it): B1b skips them

| Environment | Instances in the sample | Verified cause |
|---|---|---|
| sphinx 4.1, and the later commits of 4.0 | 19 (+ 11 in 4.0) | `from types import Union` in sphinx's own code fails on Python 3.12 (unchanged with jinja2 3.0.3, markupsafe 2.0.1, docutils 0.17.1) |
| pytest 6.3 | 8 | its assertion rewriter fails on Python 3.12's AST (`TypeError: required field "lineno" missing from alias`), with the tree installed |
| pytest 7.0, 7.1, 7.4 | 11 + 5 + 6 | the assertion rewriter uses `ast.Str`, deprecated in 3.12; the project's own warnings-as-errors setting makes the conftest import fail |
| pytest 7.2 | 15 | the same (after `py` is added, which it also lacks) |

B1b records these as skipped ("the suite produced no outcomes at the fixed version"); the cause per environment is the
one above. pytest 8.0 collects (3,471 tests, with the tree installed, as B1b runs it).

## Harness fix: seaborn's test folder (2026-11-28)

seaborn 0.12's older commits keep their tests in `seaborn/tests`, B1b's configured target is `tests`: pytest collected
nothing and 4 instances were skipped (2813, 2576, 2389, 2457). b1b.py now uses `<package>/tests` when no configured
target exists at the commit (1,717 and 1,004 tests collect at 2813 and 2389); the 4 rows were superseded and re-run.
No environment change.

## flask: werkzeug pin and one warning filter, decided, tested, not applied (2026-11-28)

About 77% of flask's tests fail at the fixed version in every flask environment (2.0, 2.2, 2.3), as errors raised by
warnings: flask's own pytest configuration turns warnings into errors. The decided fix (pin `werkzeug<2.3` and stop
turning only the `pkgutil.get_loader` deprecation into an error, for every tool alike) was tested first, without
changing any environment (werkzeug 2.2.3 in a scratch folder on PYTHONPATH; the filter through `PYTEST_ADDOPTS`, which
reaches every tool's pytest run), on one instance per environment. It does not remove the failures, so it was not
applied:

| Variant (flask 2.0 / 2.2 / 2.3 instance) | Result (failed + errors, re-run of the instance's suite) | What fails now |
|---|---|---|
| as is (werkzeug 2.3.8) | 375 / 366 / 373 | `pkgutil.get_loader` deprecated (Python 3.12) 320-331; werkzeug `url_parse` deprecated 32-34 |
| werkzeug 2.2.3 | 409 / 409 / 421 (more) | `pkgutil.get_loader` 320-331; werkzeug 2.2.3's own `ast.Str` use, deprecated in 3.12, 72-81 |
| werkzeug 2.2.3 + ignore `pkgutil.get_loader` (the decided fix) | 409 / 409 / 421 | `pkgutil.find_loader` deprecated (flask calls it too) 320-331; `ast.Str` 72-81 |
| werkzeug 2.3.8 + ignore `pkgutil.get_loader` and `find_loader` | 277 / 263 / 264 | werkzeug 2.3's deprecations and removals (`url_parse`, `URL`, `cookie_jar`, `as_tuple`) 250 |
| werkzeug 2.2.3 + ignore `get_loader`, `find_loader`, `ast.Str` | 409 / 409 / 421 | Python 3.12's `ast` deprecation ("Attribute s is deprecated") 392-412 |

Each warning ignored exposes the next deprecation: these flask commits predate Python 3.12 and need a werkzeug older
than 2.3, which itself uses APIs Python 3.12 deprecates. No narrow pin or single-warning filter makes them pass; only
not turning DeprecationWarning into errors at all would, a broader change, left to the decision of the user. The flask
rows stay as they are; the inclusion rule (at most 10% failing at base) excludes them.

## pandas too new (seaborn 0.12, xarray 0.18 to 2022.03): no pin

Their base failures come from APIs removed in pandas 2.x (`mode.use_inf_as_null`, `Grouper(base=...)`,
`Index.get_loc(method=...)`). No pandas release older than 2.1 has a Python 3.12 wheel (`uv pip install --dry-run
--only-binary :all:` finds none for `pandas<2.0` or `pandas>=2.0,<2.1`), and pandas 2.1 and later no longer have these
APIs. So no pandas pin both supports Python 3.12 and removes the failures: left as they are; the inclusion rule decides.

## Collect, with a few test files failing to import (kept as they are)

pylint 2.11 (`py._path`), pylint 2.14 (`git`, `py._path`), pylint 3.0 (`git`, `pytest_benchmark`), sphinx 4.2 and 4.3
(`_testcapi`): 1,583-2,095 tests collect; the files that fail to import are excluded at the fixed version like any
collection error.

## pylint 3.0 and pytest 6.3: decided install fix tested, not applied (2026-11-30)

Decided: install these trees without build isolation, with a setuptools that works on Python 3.12, and setuptools<77
for pytest 6.3, then run the 5 instances. Before changing anything, it was tested on throwaway copies of the two
environments, as B1b installs a tree (`uv pip install --no-deps -e`). Nothing was changed in either environment, and
the 5 rows stay as they are (install errors).

| Instances | As B1b ran them | Test on a copy | Result |
|---|---|---|---|
| pylint 3.0: 8683, 8757, 8799, 8819 (base commits 2023-05-12 to 2023-07-03) | install fails: the isolated build installs the project's pinned `setuptools~=62.6`, whose `pkg_resources` uses `pkgutil.ImpImporter`, removed in Python 3.12 | no build isolation, the environment's setuptools 68.2.2: uv asks for `wheel`, which the environment lacks; with `wheel` 0.41.3 added, the tree (8799) installs | collection fails when pylint itself is imported: `module 'astroid.nodes' has no attribute 'TryExcept'` |
| pytest 6.3: 8250 | install fails: the newest setuptools rejects the license metadata | isolated build with a build constraint (no change to the environment): `setuptools<77`, `<67`, `<66.1`, `<66` | still fails. With setuptools 66.1 to 76, the commit's own `setup.cfg` is rejected (`setup_requires = setuptools>=>=42.0`: "no such comparison operator `>=>=`"). With setuptools before 66.1, the build backend fails (exit status 1) |

- **pylint 3.0.** The environment has astroid 3.0.1. The 4 commits accept `astroid>=3.0.0a2` to `a5`, `<=3.1.0-dev0`, but
  they still use `nodes.TryExcept`, which astroid 3.0.0 removed. On the same copy, with astroid 3.0.0a6 (installed only
  to find the cause), 8799 collects 2,082 tests, with 4 collection errors (`git`, `pytest_benchmark`, as for the rest
  of the group).
  - No single astroid fits the whole group: the 2 pylint 3.0 instances that ran (8898, 8929) require astroid 3.0.0a8
    or a9 or later and use the new node names.
  - astroid is not a Python 3.12 problem, so the rule above does not allow pinning it.
  - `wheel` alone was not applied either. It would make the 4 trees install but not collect, so their rows would only
    change from install error to skipped, and the group's dependencies hash would change.
- **pytest 6.3.** No setuptools both accepts 8250's `setup.cfg` and builds on Python 3.12. Its 7 siblings in the
  environment install but collect nothing on Python 3.12 (above), so 8250 would be skipped like them even if it
  installed. It is not runnable here; its row stays an install error.

**Decision (user, 2026-11-30).** The 5 rows stay install errors as stored; no separate environment is made for them.
The report counts them as skipped for every tool, with the cause above (`b1b.NOT_RUNNABLE`).

## Python per environment, B1 and B1b (2026-12-01)

Proviso needs Python 3.12 or later (it records with `sys.monitoring`). Which interpreter each project runs on:

| Set | Project | Python | Environment | Why this version |
|---|---|---|---|---|
| B1 | sqlglot, pygments, datasette | 3.12.16 (uv's CPython) | the shared venv `~/proviso-work/venv` | the history projects' shared venv (results/env_check/PC_SETUP.md); uv's build bundles its own SQLite, because the system python3.12 (SQLite 3.45.1) segfaults in sqlite3 during sqlalchemy's suite |
| B1 | sqlalchemy | 3.12.16 | `nrbench-venvs/sqlalchemy` | a history project, kept on the same 3.12.16 as the shared venv |
| B1 | loguru, pvlib, pylint, seaborn, sympy, sphinx, xarray, dask | 3.13.18 (uv's CPython) | `nrbench-venvs/<project>`, NameRTS's pinned deps in `nr-deps-3.13` | NameRTS's projects: their venvs use Python 3.13 as NameRTS's own evaluation does (`research/v2/run_nrbench.sh`: older commits break on newer Pythons, e.g. 3.14's deprecation warnings turned into errors by a project's filterwarnings) |
| B1b | every repository (seaborn, flask, requests, xarray, pylint, pytest, sphinx, sympy) | 3.12.16 | the SWE environments (`swe_probe.py`) | the oldest Python Proviso runs on, closest to the instances' own Pythons (the groups that still fail on 3.12 are listed above) |

Sphinx in B1 is therefore on 3.13, not 3.12, because it is one of NameRTS's projects, not because sphinx needs it (its
`requires-python` is >=3.11). One consequence found on 2026-12-01: sphinx's test root `test-ext-apidoc-duplicates`
ships its native module only as `halibut.cpython-38-x86_64-linux-gnu.so` (with `halibut.pyi`), which no Python after 3.8
loads, so `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` fails when run alone on
3.13, and would on 3.12 too (results/b1/MISS_DIAGNOSIS_SPHINX.md).

**Against NameRTS's own Pythons (recorded 2026-12-05, user; no rerun for it).** NameRTS's readme runs every one of its projects on Python 3.13 except seaborn, on 3.12. Two of our choices differ from that:
- B1 seaborn runs on 3.13.18 (NameRTS: 3.12). It got the same 3.13 venv set-up as NameRTS's other projects.
- B1b xarray, pylint and sphinx run on 3.12.16 (NameRTS: 3.13), as every SWE environment does.
- B1b seaborn (3.12) and every other B1 NameRTS project (3.13) match NameRTS.
- The projects NameRTS never configured (B1 sqlglot, pygments, datasette, sqlalchemy; B1b flask, requests, pytest, sympy; held-out) have no Python setting of its own to compare with.

Every tool runs on the same Python within a project, so the comparison between tools is not affected. The row "Python against NameRTS's own" in results/TOOL_ADJUSTMENTS.md records the same.

## B1b groups that gave no outcomes in 1-5 s: why (2026-12-02)

One instance of each collected once on one CPU in the tree B1b builds (`collect_once.py`, output in
`<work>/collect/<instance>.txt`); no tool ran.

| Group | Instances | Instance collected | What fails | Cause |
|---|---|---|---|---|
| pytest 7.2 | 15 | pytest-dev__pytest-10051 | `src/_pytest/compat.py`: `import py` -> `ModuleNotFoundError: No module named 'py'` (exit 1, 0.1 s) | the 7.2 environment lacks the `py` library that these commits still import (the 7.0 and 7.1 environments have py 1.11.0); not Python 3.12. Installing `py` 1.11.0 there would be an environment change, made only when no job uses it and only if decided |
| sphinx 4.2 | 2 | sphinx-doc__sphinx-9464 | `sphinx/util/typing.py`: `from types import Union` -> ImportError (exit 1, 0.4 s) | sphinx's own code on Python 3.12, as for 4.0 and 4.1 above |

The address-space cap plays no part in either (each fails at import, in under a second). From 2026-12-02 a plain run
that gives no outcomes keeps its exit status and last 50 lines (`pipeline.run_tests`), in the skipped row
(`plain_run_tail`) and next to its outcomes file.

## pytest 7.2 with `py` added: probe in a scratch copy (2026-12-02)

A scratch copy of the 7.2 environment (`<work>/pytest72/env-7.2-py`) with py 1.11.0 added; the real environment is
unchanged. One instance's plain suite as B1b runs it (`pytest72_probe.py`: `b1b.fixed_tree`, `pipeline.run_tests`, the
repository's suite limit), output in `<work>/pytest72/pytest-dev__pytest-10051.json`. No tool ran.

| Instance | Collects | Tests | Failing at base | Suite seconds | B1b inclusion |
|---|---|---|---|---|---|
| pytest-dev__pytest-10051 | no (exit 4) | 0 | - | 0.3 | not included (status skip) |

With `py` present the import gets past `_pytest/compat.py` and stops at the next cause, the one the 7.0, 7.1 and 7.4
groups have: loading `testing/conftest.py` raises `DeprecationWarning: ast.Str is deprecated and will be removed in
Python 3.14`, which the project's own `filterwarnings = ["error", ...]` (pyproject.toml) turns into an error. So adding
`py` alone would not bring the 15 instances in; the second cause is Python 3.12, as for the other pytest groups above.
The entry "not Python 3.12" in the table above holds for the first failure only.

## B1: workers and recording processes per project (2026-12-03)

A worker is a lane over different pairs; each pair's map is recorded with PROVISO_WORKERS / workers processes (one
test file per forked process, so the number changes how many files record at once, not what a file records).

| Project | Workers | Recording processes in all (PROVISO_WORKERS) | Per map | Proviso |
|---|---|---|---|---|
| sqlglot, pygments, datasette, loguru, pvlib, pylint, seaborn, sympy | 3 | 12 | 4 | v2.3.2 |
| sphinx, xarray, dask | 3 | 12 | 4 | v2.5.1 |
| sqlalchemy, first run (2026-12-02, ended by the OOM killer, no rows) | 3 | 12 | 4 | v2.5.1 |
| sqlalchemy, 2026-12-03 01:42Z to 03:04Z (stopped at 20,740 MB with no row: the 20 GB rule) | 2 | 8 | 4 | v2.5.1 |
| sqlalchemy, from 2026-12-03 03:05Z | 1 | 4 | 4 | v2.5.1 |

sqlalchemy's memory: results/b1/SQLALCHEMY_OOM.md.

## B1 sqlalchemy: the worker keeps memory between pairs; restart at a pair boundary (2026-12-03, user)

With one worker, b1.py (the harness) runs all of a project's pairs in one process, and that process keeps memory from
one pair to the next: unit b1 at the start of a pair went 0.7, 7.1, 10.6 and 11.2 GB over sqlalchemy's first four pairs.
So a pair's peak includes the earlier pairs' leftovers, and the rows' `worker_maxrss_mb` is the process's maximum since
it started. The per-pair cost figure to report is from a pair run in a fresh process.

Rule, from 2026-12-03 10:33Z (`sqla_lane.sh`): when a pair ends with the worker's resident memory above 9 GB, the worker
stops at that pair boundary (its stop file, read by b1.py right after it writes a row) and the lane is relaunched, so
the next pair runs in a fresh process, bound to CPUs 0-5, with the same setup (1 worker, 4 recording processes,
v2.5.1). No pair in progress is interrupted. A fresh worker records, selects and scores a pair exactly as before (same
b1.py, tool and environment; it resumes with the first pair without a row), and its rows have the same format. Each
restart, with the worker's memory before and the fresh worker's after, is in overnight.log ("B1 SQLALCHEMY RESTART")
and in SQLALCHEMY_OOM.md, which marks the pairs run in a fresh process. First fired after row 5 (6721d16d5ff2) at
2026-12-03 10:57Z: worker 11,295 MB before (unit b1 13,955 MB, 11,261 MB without page cache); the fresh worker, on
CPUs 0-5, started pair ca87553c6aa3 at 29 MB (unit b1 87 MB).

Rule changed 2026-12-07 08:53Z (user; this lane only, the 9 GB threshold no longer applies to it): from the end of pair
529fa3520bcc on, the worker restarts after every pair, whatever its memory. The stop file is set as soon as the worker
has started its pair and stays set (b1.py reads it before each pair), so each worker runs exactly one pair and the lane
is relaunched at every pair boundary, same setup (CPUs 0-5, 1 worker, 4 recording processes, v2.5.1); no pair in
progress is interrupted. Each restart is in overnight.log ("B1 SQLALCHEMY RESTART n (every pair)") and
sqla_restarts.log (`rule every_pair`); each row's time and the worker's RSS at its start: "B1 SQLALCHEMY PAIR". The
same `sqla_lane.sh`, after the 50 pairs and before `overnight/sqla.done`, reruns once, whole, at 3600 s each pair in
which a suite run hit 1800 s (the existing suite-limit rule, `b1_limit_rerun.py` with `B1_LIMIT_RERUN_ONLY`), one pair
per fresh process, one at a time, in unit b1 on CPUs 0-5 with 4 recording processes; so they run before every step that
waits for sqlalchemy, the quiet-machine window included. Hit so far: 8b3f58444cfc (F), 3c5e31f76855 and baff8f671c24
(the plain run at P), 6dfabf42c6de (S). Kept before `sqla.done` (user, 2026-12-07 ~10:40Z); if the two plain-run-at-P
pairs come back ok, all of them are kept (up to 52 ok rows), none dropped.

B3 moved off sqlalchemy's cores, 2026-12-07 10:51Z (user). The machine has 6 physical cores, 2 CPUs each (0,1 / 2,3 /
4,5 / 6,7 / 8,9 / 10,11). B3 worker 0 ran on CPUs 3,7 then 3,6 from 2026-12-06 08:09Z and on 2,4 from 2026-12-07
02:44Z, so always on a CPU inside sqlalchemy's set 0-5 and on its physical cores. It moves to CPUs 10,11 (core 5),
between two B3 cases (`b3_move.sh`, `overnight/b3.cpus.b3`; "B3 MOVE" in overnight.log). Those are two idle CPUs of
the held-out lane's set 6-8,10,11; the held-out worker's own binding, TDAD's core 8 (CPUs 8,9 with xarray on 9),
sqlalchemy's binding and its pair in progress are unchanged. Run-queue wait of sqlalchemy's test process was 0.00 s
over 30 s before the move; it ran on B3's CPU 4 and on 3, the sibling of B3's 2. sqlalchemy's pairs from rank 23
(8b3f58444cfc, started 2026-12-06 14:46Z) on are marked contended for absolute times
(`results/contention/b1-sqlalchemy.json`): the same tests ran 33-57% slower per test (40 ms at ranks 20-22, 53 at 23,
61-63 from 26) with the test count unchanged. The step at 14:46Z has no CPU event in the logs (B3 was already on CPU 3
for ranks 20-22), so the move is not known to undo it.

One-pair test with the other lanes paused, 2026-12-07 (user). Read first, at 12:51Z during pair ad395ad4998d: unit
b1's cpu, io and memory pressure all 0.00 (avg60 and avg300; totals 7.4 s, 12.1 s and 0.2 s since the lane's 09:25Z
start); the machine's cpu "some" 0.97 / 3.43 %, io 0.65 / 0.26 % (full 0.63 / 0.25 %), memory 0.03 / 0.04 % (avg60 /
avg300); load 4.15, 4.53, 5.30 on 12 CPUs; no CPU steal; disk 23 % used; the lane's temp folder
(/tmp/proviso-tmp-b1-sqlalchemy) holds an empty w0 and no pytest leftovers; tree b1-w0 35 MB, 1,077 files. WSL shows
no CPU frequency (cpuinfo 2,496 MHz is nominal); the host (i5-14400F: 6 performance cores with 2 threads each and 4
efficiency cores, 16 threads; WSL has 12) reports ~163 % processor performance on the High performance plan, and
Windows decides which host threads WSL's CPUs run on, which pressure inside WSL does not show. Pair ad395ad4998d's
plain run at P: ~1,640 s (its base outcomes 1,632 s after the pair folder; ~59 ms per test), the same band as ranks
26-29. Test (`b1_lanepause_test.sh`, "B1 TEST" in overnight.log; pressure every 30 s in
~/proviso-logs/b1test_pressure.log): when ad395ad4998d's row is written, B3 pauses between cases (`overnight/b3.pause`)
and the held-out lane stops at its pair boundary (`boto3/b1-stop-boto3`); sqlalchemy's next pair is not held for them.
That pair is marked "test: other lanes paused"; when its row is written both are resumed, whatever the result. xarray
is not paused; nothing is killed.

Test changed twice the same day (user). (1) Pair ad395ad4998d (the first fresh-worker pair) took 12,789.4 s. Its row
came at 12:58:56Z and the pauses were requested at 12:59:04Z. Pair b4e04dc28f8e started at 12:59:09Z with neither lane
at a boundary: B3 paused between cases at 13:06:20Z, and the held-out lane was still in its pair (end about 13:55Z).
b4e04dc28f8e is therefore marked "partly paused", not a test. (2) The test pair is the next one. It is held
(`overnight/b1-pause-sqlalchemy`, which b1.py reads before each pair) until both lanes have stopped, at most 75 minutes
after b4e04dc28f8e's row; a lane not stopped by then is noted and the pair starts anyway. Both lanes stay paused
through b4e04dc28f8e and resume as soon as the test pair's plain run at P ends. That plain run, with both lanes stopped
from its first second, is the clean measurement; xarray keeps running. Every 30 s, b1test_pressure.log adds runnable
and blocked tasks to the pressure and load readings. Host side, read-only: Windows' Hyper-V counters give guest run
time per host logical processor (LP 0-11 are 6 performance cores with 2 threads each, LP 12-15 efficiency cores, from
GetSystemCpuSetInformation), the WSL virtual processors' wait per dispatch, and processor performance. They are logged
every 30 s by `hvsample.ps1` to `hv_b1test.log` on the Windows side; no power or affinity setting was changed. From
13:09Z, with B3 paused and the held-out lane, xarray and sqlalchemy running, WSL's guest code ran about 99% on
performance cores (efficiency cores 1-4% guest time), mostly one thread per core, with about 2.2 us of wait per
dispatch. Load average during b4e04dc28f8e's plain run: 5.4 at its start, about 3.0-3.5 after B3 paused. Its plain run
was still running at 13:25Z (over 1,500 s). Still to report: b4e04dc28f8e's plain run and total, and the test pair's
plain run, each against 1,100 s and 8,209 / 8,231 s, with the load during each plain run.

## B1 xarray beside B1 sqlalchemy; dask's 3 pairs after it (2026-12-03, user)

From its pair after the 2nd row of the 1-worker run, B1 sqlalchemy's worker and every process it starts are bound to
CPUs 0-5 (`taskset`, `beside.sh`). Beside it, as unit b1x: B1 xarray, 1 worker bound to CPU 9, 4 recording
processes, at most 4 GB for its first pair; more workers (CPUs 10, 11) only if sqlalchemy's peak plus every xarray
worker's first-pair peak stays under 19 GB. Side lanes stay on CPUs 6-8. b1x's workers wait between pairs while unit
b1 + unit b1x pass 19 GB (`overnight/b1-pause-<project>`, b1.py); sqlalchemy is never paused for them. Every row
written while both ran carries `timing_note_beside` (`overlap_note.py`, windows in `overnight/main_overlap.json`):
absolute seconds of those rows are not comparable with pairs run alone. When sqlalchemy finishes, xarray stops at its
next pair boundary; B1 dask's 3 pairs (c68e71d204b3, bd14af0a9757, 46751674abfc) then run again alone on the main
slice with dask's normal setup (3 workers, 12 recording processes, 4 per map, not bound), as its other 47 pairs, their
old rows superseded when that rerun starts; then the rest of xarray runs with 3 workers, one CPU each
(`after_sqla2.sh`). From xarray's pair boundary after its 5th row beside sqlalchemy (2026-12-03 12:25:00Z, user; `xr_cap.sh`):
unit b1x's limit 5.5 GB (5,632 MB, was 4,523 MB: its pair peaks reached 4,364 MB), and only one side lane (1 CPU,
2 GB) while the two run side by side; the 19 GB guard for unit b1 + unit b1x and sqlalchemy's priority are unchanged.

## B1 xarray: each worker bound to one CPU (2026-12-03, user)

B1 xarray's rerun (after B1 sqlalchemy and the 3 dask pairs, on the main slice) runs with `B1_BIND_xarray=1`
(`b1.worker`, `B1_BIND_CORE`): each of the 3 workers, and every process it starts (plain runs, recording, every tool),
is allowed one CPU of its own (`sched_setaffinity`, a binding, not a CPU quota). It applies to every tool equally. The
reason is xarray's crash under several CPUs (results/b1/XARRAY_SEGFAULT.md). Condition met on 2026-12-03: 3 full plain
runs at 60bc816cd1, each bound to one core (9, 10, 11), all completed without a crash. Expected time for the 50 pairs:
about 50-65 h. Its timings are measured on one CPU per worker; they compare with each other and with other tools on
xarray, not with the other projects' times.

## TOOL_COST memory runs (2026-12-03, user)

TOOL_COST (`research/v2/tool_cost.py`, results/TOOL_COST.md) measures each tool's memory once per B1 project (first ok
pair, scenario S, proviso-v2.5.1, each step in a fresh process); its times come from the B1 rows, nothing is timed
again. It is the one side lane while B1 sqlalchemy and xarray run side by side (`toolcost_side.sh`, from 13:46Z): one
unit per project in app-side.slice, 1 CPU (CPUQuota 100%), 2 GB, no swap, nice 19, under the side lock, exempt from
side.hold (which holds the other side lanes until sqlalchemy ends), paused by the 18 GB guard between steps. Order:
loguru, sqlglot, pygments, datasette, pvlib, seaborn, sphinx, pylint. A step killed at 2 GB is not retried there; the
project joins the main-slice list (sqlalchemy, xarray, dask, sympy), run after B1 sqlalchemy and xarray end with no
limit below the guard (`toolcost_main.sh`). It uses trees and a work folder of its own (no B1 map or cache reused),
temporary files on disk (/tmp), and its recordings are not registered with the stall watchdog.

## The stop of 2026-12-03 17:31Z: PC switched off by accident (user)

At about 17:31Z on 2026-12-03 the PC was switched off by accident (user, 2026-12-05). It was not a crash: Windows'
Kernel-Power event 41 has no bugcheck, and no dump or resource-exhaustion event was written. At that moment B1 xarray
had already stopped at a pair boundary (row 9, rank 8, 99a1ad2144cf, 17:25:20Z; stop file set for a planned WSL
restart), and B1 sqlalchemy's pair 93b3ac6aba15 (rank 8) was in progress (it had reached its F selection): no row. Its
pair folder, with a 761 MB map possibly not fully written, is kept aside as `93b3ac6aba15.interrupted-20261203T1731Z`,
so the pair is run again from scratch (b1.py would otherwise reuse a map recorded at the same commit). Windows booted at
17:37Z, restarted for an update, and stayed off until 2026-12-05 00:18Z; another unclean restart followed at 04:45Z.
WSL came back at 04:48Z with the 28 GB setting of `.wslconfig`; it is set back to 25,400 MB, the setting of every
earlier run, before anything resumes. No row, map of a finished pair, commit or push was lost (all 1,085 JSONL files end
with a complete line; git matched origin/eval-pc at 4e4f50d). Lost: the interrupted pair's 1 h 28 min and the time the
PC was off (17:31Z 12-03 to the resume on 12-05).

## WSL stops its distribution when no Windows wsl.exe process is attached (2026-12-05)

After the user's `wsl --shutdown` (memory back to 25,400 MB: MemTotal 24,844 MB), WSL was started at 05:56Z by a
command from Windows; `proviso-resume.service` resumed both runs and every helper at 05:57Z ("RESUMED AFTER BOOT").
The distribution then stopped by itself about a minute after the last Windows-side `wsl.exe` command ended (06:00Z and
06:03Z; `/sbin/init` restarted, the VM's own uptime unchanged): systemd units, linger and tmux do not keep it running.
Each start re-ran the boot service, which moved the unfinished sqlalchemy pair's folder aside
(`93b3ac6aba15.interrupted-20261205T0600Z`, `...T0603Z`) and restarted the pair; xarray's rank-9 pair restarted the
same way. Lost: a few minutes of each pair, no rows. Before the 12-03 stop something on the Windows side held a
`wsl.exe` open, so this did not show.

Since 06:04:27Z a hidden `wsl.exe -d Ubuntu-24.04 --exec /bin/sleep infinity`, started outside any terminal (WMI
Win32_Process.Create), keeps the distribution running; it does not survive a Windows restart. The Windows boot task
(the user's step) starts the same command at boot.

At about 12:42Z the keep-alive `wsl.exe` of 06:04Z ended (cause not known) and
the distribution stopped at 12:42:42Z, then twice more right after a restart (about 12:46:46Z and 12:47:45Z) before the
new keep-alives were in place. Each start re-ran the boot service: sqlalchemy's pair 2f1c80e3cde1 (rank 12) was moved
aside three times (`2f1c80e3cde1.interrupted-20261205T1244Z`, `...T1247Z`, `...T1248Z`) and xarray's pair 7a654ad54af9
(rank 14) twice (`...T1244Z`, `...T1247Z`); both run again from scratch since the resume at 12:48:21Z (sqlalchemy from
ok row 12, xarray from ok row 14). Lost: the part of each pair run before 12:42Z, no rows. Since 12:48Z three
keep-alives run side by side, so one ending does not stop the distribution: two hidden `wsl.exe` started from Windows
(one by Start-Process, one by WMI), and the user service `wsl-keepalive.service` (`wsl.exe -d Ubuntu-24.04 --exec
/bin/sleep infinity` through WSL's Windows interop, `Restart=always`), which starts again whenever its `wsl.exe` exits
while the distribution is up. None of them survives a Windows restart; the Windows boot task does.

## Held-out packaging: testmon's runs re-enable pytest's legacypath plugin (2026-12-05, user)

A per-tool adjustment for one tool on one project: testmon's own runs on packaging (its recording run and its
selection runs) get `-p legacypath -W ignore::pytest.PytestAssertRewriteWarning` (`heldout_b1.py` TESTMON_EXTRA,
e68d8ea). Reason: packaging's `pyproject.toml` disables pytest's legacypath plugin (`-p no:legacypath` in addopts),
testmon 2.2.0 reads `config.rootdir`, which that plugin provides, and stops at start-up without it, so testmon could
not run on packaging at all. With `-p legacypath` alone pytest warns that `_pytest.legacypath` is already imported and
cannot be rewritten (PytestAssertRewriteWarning), and packaging's `filterwarnings = ["error"]` turns that warning into
a start-up error; the warning is ignored for testmon's runs only. No other tool's run changes (the plain run, ValueRTS's
recording and every other selector run with packaging's own options). Verified on one check pair (packaging 56402fd89388, rank 3 of the check rows, 2026-12-05): testmon's recording run with the adjustment gives every test the plain run's outcome (64,206 tests on both sides, 0 outcome differences, 0 tests on one side only; all pass), and testmon's selection runs in S and F complete without collection errors. Its selection, however, keeps every test: packaging's addopts also has `-m "not property"`, and testmon 2.2.0 deactivates selection whenever -m (or -k, --lf) is used (testmon/configure.py; its status line "selection automatically deactivated because -m was used" is hidden by the harness's -q, so the harness's deactivation check does not fire). That is independent of the legacypath adjustment.

(2026-12-05, user) The adjustment now also adds `-m ""` to testmon's runs on packaging (02b3efa): the empty -m overrides the project's `-m "not property"`, so testmon's selection is active; testmon then also runs the 446 property tests, and its selection is cut to the plain run's tests. Check pair 641a31f7efd7: every plain-run test has the plain run's outcome in testmon's recording run (64,206, 0 differ), selection active; on 56402fd89388 testmon keeps 8,736 tests instead of all. The as-is result (all 64,206 selected, selection deactivated by -m) is in results/heldout/HELDOUT_REPORT.md.

## B1b pylint: testmon re-scored with `-m ""`; pylint environments reinstalled per pair (2026-12-05, user)

`testmon_pylint_m.py` (results in `results/b1b/testmon_pylint_m.json`) reran testmon's selection for the 19 B1b pylint
rows whose setup.cfg addopts has `-m "not acceptance"` (pylint 2.8 to 2.11).

**How the selection was rerun.**
- Each pair used its stored testmon database. testmon works on a copy in the tree, so the stored databases are
  unchanged (their mtimes are still 2026-11-28).
- Each selection ran twice, in a scratch tree at F with the fix reversed (R):
  - as is;
  - with `-m ""` after the project's options.
- Before each selection, F was installed (editable, `--no-deps`) into the pair's environment, as B1b does per
  instance, so testmon finds the environment its database recorded. No adjusted run reported "packages changed".
- testmon's ids that contain the tree's path (pylint's `test_regr.py` / `test_self.py` parameters, 9 per pair; see
  `TREE_PATH_IDS.md`) were renamed from the scratch tree to the pair's worker tree before the cut.
- With the renaming, the as-is selection reproduces every stored row's testmon numbers (selected and missed), in the
  result rows and the v2.5.1 redo rows alike, 19 of 19.

**Rows changed.**
- Only testmon's entry, in the 19 result rows (rows.w0/w1/w2) and the 19 redo rows. Each entry carries:
  - `adjustment`;
  - `as_is` (the old selected, time_share, missed, and the as-is status "selection automatically deactivated because
    -m was used");
  - the row's `testmon_rescored`.
- The old rows are in `superseded.jsonl` beside each rows file.
- No other tool's numbers change.

**Environments.** Each environment's editable install was pointed back at the directory it had before. Where that
directory's current checkout differs from when it was installed, the metadata cannot be exactly as before:
- **2.8**: back to `trees/w0` (2.8.3.dev10+g18b912bb9), as before.
- **2.9**: back to `trees/w1` (2.9.0.dev1), as before.
- **2.10**:
  - Before this work it was editable from `trees/w2` (2.10.0.dev0). `trees/w2` now holds pylint-8819 (pylint 3.0),
    which does not build in that environment (setuptools on Python 3.12: `pkgutil.ImpImporter`), so the first restore
    failed.
  - It is now editable from the scratch tree `trees/dunder-gap`, at the F of the last 2.11 pair (metadata
    2.11.2.dev0).
  - Do not remove `trees/dunder-gap` without reinstalling this environment.
- **2.11**: back to `trees/w0`, as before. That checkout is now a 2.8 commit, so its metadata says
  2.8.3.dev10+g18b912bb9; before, it said 2.11.2.dev0.

B1b installs each instance's tree before using an environment, so no stored or future B1b result depends on these
between-run states. No other job used the pylint environments during this work (16:09–16:17Z).

## Pylint 2.10 and 2.11 environments: back to a known state (2026-12-05 16:55Z, user)

After testmon's `-m` rerun, the 2.10 environment was editable from the scratch tree `trees/dunder-gap`, and the 2.11
environment was editable from `trees/w0`, whose checkout is a 2.8 commit. Both are now reinstalled from trees of their
own that no run uses or moves:

| Environment | Editable from | Checkout | Installed version |
|---|---|---|---|
| `swe/envs/pylint-dev__pylint__2.10` | `b1b-pylint-dev__pylint/trees/env-2.10` | bc95cd3407 (SWE-bench's `environment_setup_commit` for 2.10, 2021-09-14) | 2.10.3.dev0 |
| `swe/envs/pylint-dev__pylint__2.11` | `b1b-pylint-dev__pylint/trees/env-2.11` | 2c687133e4 (SWE-bench's `environment_setup_commit` for 2.11, 2021-11-23) | 2.11.2.dev0 |

How:
- `uv pip install --no-deps -e <tree>`, the same command B1b uses.
- Nothing used these environments at the time (no process ran their Python).
- `import pylint` resolves to the new tree in both; astroid is unchanged (2.8.6 and 2.9.3).
- No environment depends on `trees/dunder-gap` any more. That tree stays a scratch tree of `dunder_gap.py` only.
- The 2.8 and 2.9 environments are as B1b left them (`trees/w0`, `trees/w1`).

**B3 reinstalls per instance, as B1b does.** B3's runner (`b3_run.sh`, started by `after_sqla3.sh` on `b3.ready`)
is not built yet. Its evaluation, `swe_eval.py`, installs each instance's tree before using an environment:
- `prepare_tree()` checks out the base commit with SWE-bench's reference tests, commits it, then runs
  `uv pip install -q --no-deps -e <tree>` into the instance's SWE environment;
- the map recording and the test runs also put the tree first on PYTHONPATH.

So B3, like B1b, does not depend on an environment's between-run state.


## Network: held-out projects offline, B1 online (2026-12-06, user)

**Held-out projects.** From 2026-12-06 every held-out project except networkx runs its suite and every tool offline:
in a network namespace with loopback only, exactly as the selection probe's offline runs
(`unshare -rn sh -c 'ip link set lo up && exec "$@"'`, as `heldout_select.py` and `heldout_precheck.py` run it).
`research/v2/heldout_b1.py` (960ebbe) first clones the project and fetches the pairs' commits online, then starts the
run again inside the namespace. Every row run this way carries `"network": {"mode": "offline", ...}`. The environment
build (`heldout_b1.py env`) and the report step stay online.

- **Reason:** boto3's suite at its newest qualifying commit takes 2,708 s online and 556 s offline, with identical
  outcomes, test by test (1,627 tests: 1,515 passed, 37 failed, 52 errors, 23 skipped, in both runs; the selection
  probe's C4 runs, 2026-12-02). Online, every boto3 check pair timed out at the parent (about 1,700 s each,
  2026-12-06 03:42Z). Each held-out project was accepted on its offline suite (C3, C6 and C7 were measured offline).
- **Decided before any tool's result on boto3 existed:** the three online check pairs stopped at the plain run, so no
  tool ran on boto3. Those rows are kept as `results/heldout/check/b1/boto3/online-20261206-rows.w0.jsonl`.
- **networkx** ran online, before this rule, and its rows stay.
- **Before each project's timed run:** `research/v2/heldout_offline_confirm.py` checks the project's offline check pair
  (`results/heldout/OFFLINE_CONFIRM_<PROJECT>.md`): every tool ran to the end offline. It also compares the plain
  run's failing tests with the probe's offline run, a pass condition when the check pair is the probe's commit
  (boto3's is).
- **C4, test by test** (the probe's online and offline runs at the newest qualifying commit):

| Project | Outcomes online and offline |
|---|---|
| networkx, boto3, packaging, s3transfer | identical for every test |
| urllib3 | 32 of 3,047 tests pass online and skip themselves offline (27: "Can't run the test because the network is unreachable"; 5: "Can't resolve localhost."). Corrected 2026-12-06 (below): the namespace caused them, not a need for the outside network; in the namespace used from packaging on, urllib3's outcomes equal the online run's |
| fsspec | 1 of 3,753 tests passes online and fails offline: `test_reference::test_async_cat_file_ranges` (`ReferenceNotReachable`, fetching an https target on S3). ~~C4 did not count it as a network error, so fsspec passed C4~~ Corrected 2026-12-06: the underlying error is a DNS failure (`socket.gaierror: [Errno -3] Temporary failure in name resolution`), which the probe missed because it read only the last 2,000 characters of the error text; fsspec fails C4 as written and stays on the locked list (`results/heldout/SELECTION.md`, correction of 2026-12-06; `results/heldout/C4_RECHECK.md`) |

**B1 development projects** (loguru, pvlib, seaborn, sphinx, sympy, dask, xarray, datasette, pygments, sqlglot,
sqlalchemy, pylint) ran online. Two of them have tests that wait on the network during the plain run:

| Project | Tests that use the network and ran online | Their call-phase time per plain run | Suite (universe_s, median) |
|---|---|---|---|
| seaborn | 4 tests in `tests/test_utils.py` download from github.com/mwaskom/seaborn-data: `test_load_cached_datasets`, `test_load_datasets`, `test_get_dataset_names`, `test_load_dataset_string_error`. They pass in all 50 stored plain runs. Their `_network` decorator skips them when offline | about 19 s (medians 11.2, 7.0, 0.4 and 0.4 s) | 262 s |
| dask | 9 tests marked `network`: the ORC tests in `dataframe/io/tests/test_orc.py` and `bytes/tests/test_http.py::test_parquet[pyarrow]`, `test_read_csv` and `test_bag`. Their data comes from GitHub; the ORC file is downloaded by a module-scoped fixture. `test_http.py::test_bag` fails at every parent, so it is outside the universe | about 10 s in the call phase. The fixture's download is set-up time, which the outcomes plugin does not record | 810 s |

The others:
- **pvlib:** 88 tests are marked `remote_data`; pytest-remotedata, one of pvlib's test dependencies, skips them
  without `--remote-data`. None ran.
- **xarray:** 6 tests or classes are marked `network`; xarray's conftest skips them without `--run-network-tests`.
  None ran.
- **sphinx and datasette:** they start local servers and connect on loopback only.
- **loguru, sympy, pygments, sqlglot, sqlalchemy, pylint:** no network use found. pylint's matches are functional-test
  input files that pylint lints and never runs.

Method:
- A scan of each project's test files and conftests at its clone's HEAD for network markers and network calls
  (`urlopen`, `requests`, `socket.create_connection`, `http.client`, `aiohttp`, `httpx`, `pooch`, `s3fs` and similar).
- Then the marked tests' outcomes and call times in every stored B1 plain run (`base_outcomes.json`).
- A test that reaches the network with no marker and none of these calls would not be found.

No B1 row changes. Their times include these tests' waits on the network, as the suite ran then.

### Namespace with loopback name resolution, from packaging on (2026-12-06, user)

**Cause of urllib3's 32 offline skips: the namespace, not the outside network.**
- 5 tests ("Can't resolve localhost."): a skip marker resolves `localhost.` (with the trailing dot). On the host,
  `/etc/hosts` does not list it and systemd-resolved (127.0.0.53) answers. Inside `unshare -rn` the resolver is not
  reachable, so the name does not resolve.
- 27 tests ("Can't run the test because the network is unreachable"): urllib3's `requires_network` connects to
  240.0.0.0 (non-routable) and expects a timeout. With only `lo` up there is no route, so the connect fails at once
  with ENETUNREACH and the test skips itself in its body.
- A SOCKS test check (23 tests, `test_socks.py`) on the host, in the first namespace and in the new one: all passed.

**New namespace (`NETNS2` in `research/v2/heldout_b1.py`, 5b24984, eece720 and 8b15bc2):**
`unshare -rnm`; `lo` up; a dummy device `nsdrop` with the address 192.0.2.1/32 (TEST-NET-1) and a route for
240.0.0.0/4 (reserved, unroutable) through it, so a connect to urllib3's tarpit 240.0.0.0 times out as on the host.
Every other outside address has no route, as in the first namespace, and a connect to it fails at once; `/etc/hosts` bind-mounted from `~/proviso-work/v2/heldout/netns-hosts`, a copy of the host's `/etc/hosts`
with `127.0.0.1 localhost.` and `::1 localhost.` added. Names outside still do not resolve.
- The IPv4 address is needed: with only the dummy device's IPv6 link-local address, glibc's `AI_ADDRCONFIG` drops
  IPv4 answers, and `localhost` lookups with it (aiohttp in fsspec, urllib3's SOCKS `test_local_dns`) failed. The first
  run of the check below (without the address) showed this and was stopped and discarded.
- Checked against the host: `localhost` and `localhost.` give the host's answers, with and without `AI_ADDRCONFIG`;
  the tarpit times out; outside names fail.
- A first version routed **every** outside address to the dummy device (a default route). Outcomes matched, but every
  outside connection then timed out as online: botocore's credential lookup (instance metadata, 169.254.169.254)
  waited about 2 s per client. s3transfer's suite took 58 s of test time against 29 s in the first namespace (14
  tests), and boto3's reached 17% in 1,877 s. The route was narrowed to 240.0.0.0/4 before any project ran in NETNS2;
  no row used the first version.

**Check** (`research/v2/netns_verify.py`, `results/heldout/NETNS2_VERIFY.md`): each project's suite at its newest commit
inside the new namespace, compared test by test with the probe's online run.
- urllib3: identical to online (2,433 passed, 612 skipped, 2 xfailed); the 32 tests run. Suite 58 s (online 59 s).
- packaging, s3transfer: identical to online. s3transfer's suite 34 s, as in the first namespace (35 s; online 63 s).
- fsspec: identical to online except `test_async_cat_file_ranges`, which still fails (a real fetch from S3).
- boto3: not checked in NETNS2. Its suite needs more than the side lane's 2 GB memory limit (killed by the OOM killer
  both times). boto3 runs in the first namespace, where its outcomes equal online for every test.

**Where each is used.** packaging, urllib3, s3transfer and fsspec run in the new namespace (rows carry
`"network": {"mode": "offline", "namespace": "NETNS2", ...}`; boto3's carry `"NETNS"`). boto3 had started in the first namespace; it stays there. The first namespace
fails `AF_INET` + `AI_ADDRCONFIG` lookups of `localhost`, but boto3's suite in it gives the same outcome for every test
as online (the probe's C4 runs), so boto3's rows are not affected. networkx ran online.

**Harness for packaging on** (`~/devmap-v251-heldout`, a second worktree of the frozen commit 6de5486): the same files as
the B1 worktree except `research/v2/b1.py` and `pipeline.py` (memory-kill detection, committed on eval-pc) and
`plug/outcomes.py` (also writes the plain run's skips by phase; outcomes unchanged). B1 sqlalchemy and xarray keep the
files they started with. Rows run there carry `"harness": {"memory_kill_detection": true}` and `"parent_skips"`
(setup, call, teardown, xfail counts). A skip at set-up leaves a test outside the universe; a `pytest.skip()` in the
test's body and an expected failure are recorded by the outcomes plugin as passed calls, so those tests are inside it.

## Held-out lane: workers by memory per project (2026-12-06, user)

To use the cores that B1 sqlalchemy (CPUs 0-5) and B1 xarray (CPU 9) leave idle, each held-out project's result run picks its number of pairs in parallel from the memory of its first pair (its check pair, which runs at 1 worker). It uses the latest ok check row's `mem.pair_peak_mb`:

| First pair's peak | Workers |
|---|---|
| under 1.5 GB | 3 |
| 1.5 to 2.5 GB | 2 |
| above 2.5 GB | 1 |

- **Recording processes:** each map is recorded by 4 processes, as in B1's normal set-up (`PROVISO_WORKERS` = 4 × workers, `B1_PAIR_WORKERS` = workers).
- **CPUs and memory:** the lane stays on CPUs 6, 7, 8, 10 and 11 (CPUQuota 500%). Its MemoryMax is 5 GB above 1 worker and 3.5 GB at 1 worker. There is no swap, and OOMScoreAdjust stays 700, so the kill order is side 900, B3 800, held-out 700, xarray 500, sqlalchemy 200.
- **Where the count is recorded:**
  - in `overnight/heldout-workers-<project>` (with `.why`);
  - in the lane's log ("HELDOUT WORKERS");
  - in every row's `lane_workers`: workers, recording processes per map, memory cap and why (heldout_b1.py, b2bd31f).
- **Timing notes:** a row's timing note says how many pairs ran at once in the lane. Times of pairs run at once share the lane's CPUs and memory, so they are not one pair's times alone.
- **boto3:** its offline check pair 8367ea93808b peaked at 2,324 MB (recording 2,141 MB with 4 processes), so it runs with 2 workers. The pair took 3,288.9 s. Its steps:

  | Step | Time |
  |---|---|
  | plain run | 512.9 s |
  | recording | 504.3 s |
  | testmon recording | 651.1 s |
  | NameRTS set-up | 545.2 s |
  | TDAD index | 1.3 s |

  No time series of that pair's memory was kept, so only the recording peak and the pair peak exist for its steps. From the switch on, the lane logs its units' memory every 5 s to `~/proviso-logs/heldout_mem_<project>.log`, so `phase_peaks.py` can give per-step peaks for later pairs.
- **When it takes effect:** at boto3's next pair boundary. The lane script's old run (1 worker) finishes boto3's checks and offline confirmation. Its result run is then stopped before its first pair (`b1-stop-boto3`), and the lane restarts on the new script (`heldout_switch.sh`).
- **Side lane:** while a run has more than 1 worker, the side lane's failure-message runner (unit `mc-b1b-23`, miss_causes.py) is frozen between items. It is thawed when B1 xarray finishes (50 ok rows), when the lane is back at 1 worker, or when the lane stops. Other side jobs are not touched.
- **Guard:** it is unchanged. The lanes together (b1 + b1x + held-out, page cache included) above 22 GB make held-out wait between pairs, until they fall below 21 GB. If the guard pauses held-out more than twice within an hour, the project drops one worker: its workers stop at their next pair boundary and the run restarts with one fewer. The lower count is kept for that project.
- **When xarray finishes:** the user said to report the freed memory first, then start the B3 lane and a third held-out worker if they fit, by the rules already given. The steps:
  1. The lane writes `overnight/xarray_freed.json`: b1x's last memory, its anon memory and its peak, and MemAvailable.
  2. It logs "XARRAY FINISHED".
  3. It decides on a third held-out worker. A third worker is added only if all of these hold:
     - the project's first pair peaked under 1.5 GB;
     - the guard total plus one more pair stays under 22 GB;
     - MemAvailable minus the B3 lane's 4 GB cap is above one more pair.

     The decision goes into the JSON's `heldout_third_worker` and into a "HELDOUT WORKERS: ... third worker after B1 xarray finished" line.
  4. A raise restarts the run at its next pair boundary.

  For boto3 (2,324 MB) the rule gives no third worker. The B3 lane is started separately, once the JSON's `heldout_third_worker` exists.

WSL stopped by the user at about 13:52Z, 2026-12-07 (`wsl --shutdown`), so the lane-pause test is incomplete. Cut in
progress: sqlalchemy pair b4e04dc28f8e (marked "partly paused"; its plain run at P ended at 13:25:48Z, about 1,609 s from
its pair folder, with load1 averaging 3.77 over its plain run, 2.90 to 5.88; no row, so no total), xarray pair
d6fae2e860f1, and the held-out lane's boto3 pair (not yet at its boundary; `heldout.paused` absent). B3 was paused
between cases (since 13:06:20Z), so no B3 case was cut. The test pair never started. Left on disk on purpose, to be
handled before the lanes restart: `overnight/b1-pause-sqlalchemy` (holds sqlalchemy before its next pair),
`overnight/b3.pause` (B3 waits) and `boto3/b1-stop-boto3` (the held-out lane stops at its next boundary). The test script
`b1_lanepause_test.sh` (tmux b1test) does not survive the shutdown. Host sampler `hvsample.ps1` stopped at the same time.

WSL started again at 15:40Z ("continue", user). resume_all.sh (boot) moved the three cut pair folders aside
(`*.interrupted-20261207T1540Z`) and resumed every lane. The hold and `b3.pause` stayed in force: sqlalchemy's worker
waits before its next pair (the rerun of b4e04dc28f8e), and B3 waits before its first case. The held-out lane cleared
`b1-stop-boto3` at its run's start (heldout_lane.sh does this) and reran its cut pair fd4bd17d9501. The stop file was set
again at 15:41:58Z, so the lane stops at that pair's end; nothing was killed. The test was re-armed at 15:42:29Z with the
same rule: hold until both lanes have stopped (at most 75 minutes from the re-arm), resume both when the test pair's plain
run at P ends, xarray keeps running. The host sampler restarted against the WSL VM's new id
(82D0EA12-9EB0-44CE-B2E0-D65AF2720677; it changes at each WSL start). b4e04dc28f8e's cut run counts only for its plain
run (about 1,609 s, lanes partly running); it has no total.

Test pair b4e04dc28f8e (rerun), "test: other lanes paused". The hold was released at 16:36:09Z after 3,220 s. B3 had been
paused since 15:42:49Z and the held-out lane stopped since 16:35:59Z; only xarray ran beside it. Its pair folder was
created at 16:36:21Z and base_outcomes.json written at 16:59:31Z: plain run at P about 1,400 s (1,390 s plus about 10;
base_s comes with the row). That is about 300 s above 1,100 s and the first 19 pairs (930 to 1,222 s), and about 200 to
340 s below the last 6 (1,643 to 1,738 s) and the cut partly-paused run (about 1,609 s). During it: load1 mean 2.41
(2.06 to 3.16) against 3.77 in the partly-paused run; runnable tasks 3.5 against 3.3; unit b1's CPU pressure (some,
avg60) 0.00 in both, the machine's 8.9 against 6.4; IO some 0.5, memory 0. Host: guest code ran about 96% on
performance cores (260 against 11, summed % over logical processors), wait per dispatch about 2.3 us, as before.
Both lanes resumed at 16:59:35-37Z (b3.pause removed; held-out restarted with resume_all's tsess command). The rest of
the pair runs beside them, so its total is not a clean measurement.

Decision (user, 2026-12-07, about 17:10Z): the sqlalchemy slowdown is no longer investigated, and all lanes keep running
as before. Finding: the other lanes account for about half of it (plain run at P about 1,400 s with B3 and the held-out
lane stopped, against 1,640 to 1,740 s with them running; about 1,100 s in the first 19 pairs). The rest is unexplained.
There was no CPU pressure (unit b1's CPU pressure 0.00 in both runs), and about 96% of WSL's guest time ran on
performance cores. The test script (tmux b1test) and the host sampler were stopped at 17:13Z, before the test pair's
row, so b4e04dc28f8e's total is not reported as part of the test. No hold, pause or stop file is left.

Suite limit, sqlalchemy only (user, 2026-12-07, about 17:10Z): from the pair after b4e04dc28f8e on, every suite run of
every tool runs at 3600 s from the start (PROVISO_TEST_TIMEOUT=3600 in sqla_lane.sh's relaunch and in resume_all.sh).
The outcome is the same as the standing rule (1800 s, then one whole rerun at 3600 s), without the wasted first attempt.
Each such row says so (`suite_limit_s`: 3600; b1.py writes it when the lane sets B1_MARK_SUITE_LIMIT) and is not rerun
(b1_limit_rerun.py and sqla_lane.sh's queue skip it). The four pairs that hit 1800 s before the change stay in the rerun
queue: 8b3f58444cfc, 3c5e31f76855, baff8f671c24, 6dfabf42c6de. b4e04dc28f8e itself runs at 1800 s. The watcher
(tmux sqlarestart) was restarted mid-pair at 17:12Z to load the new launch line, and nothing running was touched. The
every-pair worker restart stays. No other project changes. The B1 report's suite-limit paragraph says the same.

## sympy without its slow-marked tests, B3 and B1b (2026-12-08, user)

What: every run of every tool on a sympy instance of B3 and of B1b leaves out the tests marked slow (or tooslow).
The harness's own runs (the plain run, ValueRTS's and testmon's recordings and selections, the ground truth, the
confirmation reruns) take `-o addopts= -p noslow` (plug/noslow.py, the setting B1 uses for sympy). NameRTS's and
EkstaP's own pytest runs take `-p noslow` through `NRTS_PYTEST_ARGS` (nrts-bin/pytest). TDAD runs no tests. Code:
noslow.py, called by b3.configure and b1b.configure (commits 59aab34, 82e97dc, 1644367); every sympy row carries
`suite_excludes`. It is an environment setting; no tool is changed.

Why: with the whole suite, the plain run at the base exceeds the 3,600 s suite limit. Measured on the first instance
of each version in SYMPY_ORDER.json (one CPU each, results/b3/measure_sympy/plain.jsonl): 1.8, 1.9, 1.11 and 1.12
over 3,600 s (peaks 1,418 to 1,899 MB); 1.10 and 1.13 not run that way. B1 runs sympy without these tests: its
sympy (1.14-dev) has `addopts = "-m 'not slow and not tooslow'"` in pyproject.toml, and B1's harness passes
`-p noslow`. SWE-bench's own command for every sympy version, `bin/test -C --verbose` on the instance's test files
(harness constants, tag v3.0.0), skips @slow tests by default (runtests.py: `if getattr(f, '_slow', False) and not
slow: raise Skipped("Slow")`). sympy 1.8 to 1.13 have no such addopts, so the setting is given by the harness.

Checked before it was applied (results/b3/measure_sympy/noslow_check.json; collect-only, Python 3.12.16, pytest
7.4.3): in each version `slow` is a pytest mark (`slow = pytest.mark.slow`; no version defines `tooslow`), and noslow
deselects exactly the slow-marked tests and nothing else:

| Version | Collected | Deselected (slow-marked) | Plain run with noslow | Tests with an outcome | Peak (MB) |
|---|---|---|---|---|---|
| 1.8 | 10,132 | 158 | 1,951 s | 9,764 | 999 |
| 1.9 | 10,540 | 182 | 1,378 s | 10,125 | 868 |
| 1.10 | 10,651 | 180 | 1,491 s | 10,235 | 1,032 |
| 1.11 | 10,820 | 181 | 1,708 s | 10,404 | 1,041 |
| 1.12 | 11,061 | 188 | 1,504 s | 10,638 | 1,042 |
| 1.13 | 11,165 | 193 | 1,262 s | 10,737 | 793 |

(Plain-run times on the monotonic clock; WSL's wall clock gave about 5% less over each run.)

When: decided by the user on 2026-12-08 and in the code from 2026-12-08 about 05:20Z, before any tool ran on a sympy
instance of B3 (its only sympy rows are the measurements in measure_sympy/) or on the 25 queued B1b sympy instances
(none has a row). No stored result changes.

Tool check (user, 2026-12-08): on the first sympy instance each lane runs, after the tools' set-up, every tool's own
record is read: the plain run's outcomes, ValueRTS's map, testmon's database, and NameRTS's and EkstaP's own pytest
processes (plug/runlist.py, passed through NRTS_PYTEST_ARGS for that instance only). No slow-marked test may appear in
any of them, and each count must equal the plain run's matching set (ValueRTS: the tests with an outcome; testmon,
NameRTS, EkstaP: every collected test, skips at set-up included) within the number of test files that fail to collect.
The counts go into the row (`noslow_toolcheck`) and noslow_toolcheck.json; a failed check writes no row and stops the
lane (B3: overnight/b3.stopped; B1b: its sympy stop file).

Rule (user, 2026-12-08): a sympy instance whose plain run still exceeds 3,600 s with this setting is recorded as "not
runnable within the suite limit" (B3: status not_runnable, in the report's "not runnable" line; B1b: counted as skipped
with that cause, as its other not-runnable instances).

## B3 sympy phase: memory cap 10 GB (2026-12-08, user)

What: B3's unit for the sympy phase (3,600 s limit) runs with MemoryMax 10 GB instead of 4 GB, swap still 0. It is
written in `overnight/b3.memmax.sympy` (`10G`), read by lanes/b3_run.sh (B3_MEMMAX) and applied by lanes/b3_unit.sh
(commits 5f8b804, eb9b239). The cap is the unit's, so it applies to every tool: the harness process (b3.py) and every
tool's set-up and selection run in the same unit. Each row carries the cap it ran under in `timing_note_beside`
("MemoryMax 10G"); the non-sympy rows ran under 4 GB. The memory guard and the kill order (OOMScoreAdjust 800) are
unchanged. A process killed for memory stops that worker for good (`overnight/b3.memkill.<UNIT>`, no automatic
restart) and the cap is not raised again without the user's reply. b3.py's own stop message still names "the 4 GB
cap" (its text is not changed); the cap in force is the one in the row's note.

Why: the 4 GB cap was a sharing limit, chosen so that B3 fits beside the other lanes, not a limit of any tool. It was
exceeded on the first sympy instance (sympy-22005, 1.9) at 10:11:50Z, during the instance's set-up, after the
ValueRTS recording, testmon's recording and NameRTS's set-up had finished. The process killed was the harness process
itself: b3.py, anonymous RSS 4.18 GB, holding the instance's ValueRTS map (covmap.json, 142 MB on disk) while it read
NameRTS's output (dependencies.json, 29 MB). No tool process went over the cap, no case ran and no row was written.

How it was chosen: by the user, without per-step memory data. B1's sympy rows record each step's time, not its memory
(record_s, testmon_record_s, namerts_init_s, ekstap_init_s), and the only B1 memory record is mem.log's per-minute
reading of the whole B1 unit, with 3 sympy workers at once and page cache included (hourly maxima 7.5 to 16.6 GB,
peak 16.6 GB). B3's rows record peak memory per step (`instance_steps` for the set-up, `steps` for the case: PSS of b3.py and its children, and the unit's cgroup
memory), so the first sympy instance run at 10 GB is its own measurement.

When: set on 2026-12-08 while no sympy job ran (B3 worker 0 killed at 10:11:50Z, worker 1 stopped by hand at
10:29Z during sympy-21313's set-up; B1b's sympy instances have not started). No row ran under it before this note.
The two set-ups that did not finish are logged in overnight.log, not as case kills: their in-progress files were
moved to `overnight/b3.inprogress-stale/` so that the restart takes SYMPY_ORDER from its first instance
(sympy-22005), in order.

Correction (2026-12-08 12:20Z): the cause given above for the 4 GB kill is wrong. At 10 GB, sympy-22005's set-up was
killed again at 12:06:42Z, 7 s after NameRTS's set-up ended, as at 4 GB (6 s after it). The kernel's report names
b3.py itself, anonymous RSS 10.46 GB. What b3.py does in those seconds is `b1.tool_run_interrupted`, which reads
NameRTS's own run log whole into memory (`open(f).read()`, then a copy from the `xargs ... pytest` line on and a
colour-stripped copy of that). On this instance that log is 1.69 GB (NameBDP_trees_*.log; B1's sympy logs were
103 MB). NameRTS's dependencies.json is read before that step ends and is not the cause. The map (covmap.json) is held
in the same process but is not what grew. Before the read, the instance's set-up peaked at 1.77 GB (plain run and
ValueRTS recording) and 4.87 GB (NameRTS's set-up, unit memory with page cache; b3_memwatch.b3.log). The 10 GB cap
stays; worker 0 is stopped (overnight/b3.memkill.b3) until the user replies.

## b1.tool_run_interrupted reads each log line by line; the held-out lane keeps the earlier b1.py (2026-12-08, user)

What: from commit dd7d46e, `b1.tool_run_interrupted` (whether NameRTS's or EkstaP's own pytest run stopped at
collection, ended without a pytest summary, or lost a pytest-xdist worker) reads each tool run log line by line, with
the same patterns and the same decisions. Before, it read the whole log into memory, which took B3's harness process
over its 10 GB cap on sympy 1.9, where NameRTS's run log is 1.69 GB. B1 sqlalchemy uses the new function from its pair
39 on (pair 38 started at 11:41:33Z with the earlier file and keeps it in memory), and B3 from worker 0's restart at
12:50Z (sympy-22005). The earlier file is kept as research/v2/b1.py.bak-20261208 until two sqlalchemy pairs have
finished cleanly with the new one.

The held-out lane does not take the change and runs the earlier b1.py. That lane never loads the development copy of
b1.py: boto3 runs from ~/devmap-v251-6de5486 (b1.py of 2026-12-05), and packaging, urllib3, s3transfer and fsspec run
from the lane's own worktree ~/devmap-v251-heldout (b1.py of 2026-12-06). Each project runs as one process that
imports b1.py once at its start. The lane's harness stays fixed after its first project, so the new function is not
copied into either worktree (user, 2026-12-08).

Why this does not affect results: the equivalence test (research/v2/tri_equiv.py, ae817cd; output
results/tri_equiv/full.json, 858fffd) ran the earlier and the new function on every stored tool run log. That is
11,136 logs (B1 all projects, B1b, B3, held-out), with every tree each log names, and 20 synthetic logs for the cases
the stored logs may lack, such as a summary whose "(...)" spans lines, "\r" line breaks and colour codes. It made
11,369 comparisons with 0 differences: 10,846 "ran", 418 "stopped at collection", 85 "did not run". For the two
1.69 GB sympy logs, the earlier function's result was taken from grep, which searched the same patterns line by line
(valid because the files have no "\r" and no summary line with an open "("). Both agree with the new function: the
tool ran. So the two versions give the same decision on every log, and the held-out rows would be the same under
either. The held-out logs are small: the largest of the 27 stored is 20.8 MB, and the lane's cap is 3.5 GB at
1 worker and 5 GB above that.

Stop rule (user, 2026-12-08): if a held-out harness process (heldout_b1.py, or a b1.py worker it starts) is ever
killed for memory, the lane stops and the user is told. lanes/heldout_memstop.sh (tmux heldoutmemstop, in
resume_all.sh) follows the kernel log. It touches b1-stop-<p> so that the project's workers stop at their next pair
boundary, after which heldout_lane.sh pauses the lane (heldout.paused, restarted by hand). It writes
overnight/heldout.memkill and a "HELDOUT STOP" line. A tool's or the plain run's own process killed for memory is not
this; b1.py records those as before. A dry run with stubbed inputs passed: a killed pytest process did not stop the
lane; a killed harness process did.

## NameRTS's run log on sympy 1.8 to 1.12: about 1.7 GB (2026-12-08)

On sympy 1.9, NameRTS's own run log (nr-logs/NameBDP_trees_*.log) is 1.69 GB; on B1's sympy checkout (2025) it was
103 MB. About 1.59 GB (94%) of it is NameRTS's INFO-level dump of Python bytecode for sympy's Rubi integration rules
(sympy/integrals/rubi: constraints.py with 2,060 CustomConstraint calls, and 19 rule files of about 4 MB). Its most
repeated lines are instruction lines such as `CALL:1;` and `LOAD_NAME:'CustomConstraint';`. It is not a warning
repeated per test. The Rubi rules are in sympy 1.8 to 1.12 (the B3 nscheck trees) and not in 1.13, nor in B1's
checkout. So 1.8, 1.10, 1.11 and 1.12 are expected to give logs of about the same size, but only 1.9 was measured.
The log size affected only the harness's reading of it (see "b1.tool_run_interrupted reads each log line by line"
above). NameRTS and its options were not changed.

## B3 sympy: the second worker judged by PSS, without waiting for sqlalchemy (2026-12-09, user)

What: B3's second worker (unit b3-w1, CPU 9, the sympy cap of 10 GB from `overnight/b3.memmax.sympy`) now starts on
two conditions (`lanes/b3_w1wait.py`).
1. Twice the first sympy instance's peak fits under 12 GB. The peak is now the PSS peak of b3.py and its children
   (`pss_peak_mb` over the set-up's `instance_steps` and the first case's `steps`). Before, it was the unit's cgroup
   peak (`cgroup_peak_mb`), which counts page cache.
2. MemAvailable is above 12 GB at three checks a minute apart.
The condition "after B1 sqlalchemy has finished" (`overnight/sqla.done`) is dropped. The memory guard is unchanged:
b3.py pauses a worker at a case boundary when MemAvailable falls below 5 GB, resumes it above 7 GB, and stops it after
a pause of over 30 min. A memory kill stops that worker for good (`overnight/b3.memkill.b3-w1`).

Why: on the old rule the waiter started nothing. sympy-22005 (1.9, the first instance, worker 0) peaked at
**cgroup 6,212 MB** (EkstaP's set-up) and **PSS 3,933 MB** (NameRTS's set-up), and 2 x 6,212 MB is over 12 GB. The
cgroup figure includes the page cache of a 142 MB map, a 35 MB testmon database and NameRTS's 1.7 GB run log. The
kernel can drop that cache under pressure, so it is not memory two workers need at once. Other per-step peaks of
that instance, PSS / cgroup in MB:

| Step | PSS | cgroup |
|---|---|---|
| plain run | 928 | 953 |
| ValueRTS recording | 1,680 | 1,827 |
| NameRTS set-up | 3,933 | 5,229 |
| EkstaP set-up | 3,347 | 6,212 |
| case selections | 1,232 to 2,151 | 3,773 to 5,001 |
| full run | 1,762 | 4,036 |

When: the waiter was restarted at 2026-12-08T20:05:31Z. It started worker 1 at 20:07:26Z, with MemAvailable at
13,054 MB at the third check, beside B1 sqlalchemy (not finished), B1 xarray and B3 worker 0 (on sympy-21313). The
two workers take different instances and different SWE environments (claims and environment locks, as before). Rows
from worker 1 carry its unit and cap in `timing_note_beside`.

## Held-out urllib3: its generated _version.py in every tree (2026-12-09, user)

What: `src/urllib3/_version.py`, which urllib3's own build writes (hatch-vcs's `version-file`, set in pyproject.toml's
`[tool.hatch.build.hooks.vcs]`), is put into every tree each held-out urllib3 pair makes at its parent. That covers the
plain run, ValueRTS's map, testmon, NameRTS, EkstaP and TDAD, on both sides of the pair, scenarios S and F.
`heldout_b1.py gen urllib3` makes one file per pair parent:
- urllib3's own build hook, `hatchling build -t wheel --hooks-only`, runs in a scratch clone at the parent
  (`heldout/urllib3/vgen-tree`; the version comes from that commit's history and tags);
- the build packages are those pyproject's build-system names: hatchling 1.33.0, hatch-vcs 0.5.0, setuptools-scm 10.3.4
  and vcs-versioning 2.6.0. They were installed into `heldout/urllib3/vgen-venv` from uv's cache, offline, with
  `--exclude-newer 2026-12-01`, the probe's date;
- the files are kept in `heldout/urllib3/generated/<parent>/` (index.json: hash and version per parent).
The 50 files are 50 different versions, one per parent (for example `2.8.1.dev40` at rank 0's parent 01f386e3fa31).
`heldout_b1.py` copies the parent's file byte for byte into each tree that `pipeline.make_tree` makes at the parent.
`b1.KEEP_ON_CLEAN` keeps it through `to_parent`. It is put back after scenario F's `nrbench.put_current`, whose clean
has no keep list. A tree made at any commit without a stored file, such as a pair's child commit, is refused.
The file is untracked and ignored by git (urllib3's .gitignore), so no tracked file is edited. No urllib3 pair changes
that path: `gen` checks each pair's diff and stops if one does.

Why: `urllib3/__init__.py` imports `._version`, so a plain checkout does not import. All three check pairs of
2026-12-08 gave no outcomes (exit 4, `ModuleNotFoundError: No module named 'urllib3._version'`, twice each), and no tool
ran (CHECKS_URLLIB3.md of 18:05Z). The selection probe (heldout_select.py) passed "installs and collects" because it
installs the project editable (`uv pip install -e .`, newest commit, then again at the oldest). That install builds the
project, and the hatch-vcs hook writes the file into the checkout. The probe's file at d9f9b0ad5b99 (2.8.1.dev41) is byte
for byte the one `gen`'s hook writes at that commit.

The same file on both sides: the file is made at the parent only and never at the child. Every tree of the pair, and
both sides of it, has that one file, which `generated_files` in each row records (hash, trees at the parent that hold it
at the pair's end, and any that differ). A dry run on rank 0's pair (scratch work folder, no network) showed:
- the identical file after make_tree, scenario S, to_parent, scenario F, reset and to_parent again;
- collect-only at the parent and on the changed side: 3,037 tests each, exit 0;
- a tree at the child commit refused.

When: made on 2026-12-08 (UTC) while no urllib3 job ran (the lane stopped at 18:05Z). This was before any tool ran on
urllib3: the three check pairs stopped at the plain run, before the recording. Their three skip rows were moved aside
before the checks were rerun.

s3transfer and fsspec, checked the same day: s3transfer sets `__version__` in its `__init__.py` (setuptools, no
generated file). fsspec has the same kind of file (`fsspec/_version.py`, hatch-vcs), but at all 50 pairs, parent and
child, its `__init__` falls back to `__version__ = "unknown"` on ImportError. No commit tracks the file, and no test
reads fsspec's own version (`fsspec.fuse` imports `__version__`, which the fallback provides). So both import and collect
without a generated file, and nothing was changed for them.
