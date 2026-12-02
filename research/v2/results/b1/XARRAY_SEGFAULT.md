# B1 xarray on v2.5.1: every pair skipped (plain run killed by SIGSEGV)

Written 2026-12-02 by `research/v2/xarray_segfault.py` and by hand (read-only; the tool and the harness are not changed).

## What happened

B1 xarray ran on proviso-v2.5.1 from 2026-12-01 08:57Z to 10:13Z (main slice, 3 workers). All 50 pairs were written as
`skip`, "does not build here: 0 of 0 test files fail to collect at the parent": the plain run at the parent wrote no
outcomes, so the pair folders are empty and the project has no B1 row.

## Reproductions

| Run | Where | CPU | Address-space cap | Result |
|---|---|---|---|---|
| Full plain run, as B1 runs it (2026-12-01 ~11:55Z) | parent of the first pair | no CPU limit, nice 19 (dask on the main slice beside it) | 10 GB (B1's) | **SIGSEGV** (exit -11) after 330 s, at 55% of the suite; no outcomes written; only the end of stderr was kept (the "Extension modules" list: numpy, scipy.ndimage, scipy.sparse, ...), so the crashing test and frame are not known |
| Full plain run, pytest -v, faulthandler on (2026-12-02 08:27Z) | same parent, 60bc816cd1 | **one CPU** (CPUQuota 100%), nice 19 | 10 GB | **completes**: exit 1 (ordinary failures), 20,892 outcomes, 55 failing, 1,363 s; no fatal error, no segfault in dmesg |
| `xarray/tests/test_duck_array_wrapping.py` alone (the tests at the 55% mark) | same parent | one CPU | 10 GB / none / 32 GB | passes all three: 206 passed, 196 skipped, 85 xfailed; peak RSS 609 / 609 / 616 MB |
| `xarray/tests/test_duck_array_ops.py` alone (the tests just before) | same parent | one CPU | 10 GB / none / 32 GB | passes all three: 1,044 passed, 209 skipped; peak RSS 495 / 493 / 496 MB |

**The cap is not shown to be the cause:** with the same 10 GB cap the whole suite completes on one CPU, and the files at
the crash point pass under every cap with about 0.5 GB resident. The crash appears only when the suite runs with several
CPUs free (B1's three workers each run the suite in one process; the first reproduction had no CPU limit). That points to
a race in native code under concurrency (xarray's tests drive dask's threaded scheduler, numpy, scipy and the I/O
libraries together), not to memory. The crashing test and native frame are **not yet identified**: no debugger is
installed (nothing was installed), Python 3.13's faulthandler prints Python frames only, and the one run that crashed kept
only the tail of stderr. The xarray environment is Python 3.13.18 (`nrbench-venvs/xarray`, ENV_NOTES.md).

The 11-28 B1 run never ran xarray (its xarray step exited at once: another B1 run held the project lock), so there is no
earlier B1 xarray run to compare. B1b's xarray instances (Python 3.12, other commits) ran: 108 of 109 have rows.

## Skipped pairs and instances, and whether the cap could be the reason

Every B1 project except datasette runs its test suites under the 10 GB address-space cap (`pipeline.mem_limit_gb`;
datasette is configured with no cap); every B1b repository runs under it too.

| Set | Project / repository | Rows | Skipped or error | Reason given | Could the cap be the reason? |
|---|---|---|---|---|---|
| B1 | dask | 35 (v2.5.1 35) | 1 | 1 x does not build here: N of M test files fail to collect at the parent | open: same empty plain run as xarray |
| B1 | datasette | 52 (v2.3 52) | 0 | - | no: datasette runs without the cap |
| B1 | loguru | 50 (v2.3 50) | 0 | - | no: no empty plain run |
| B1 | pvlib | 50 (v2.3 50) | 0 | - | no: no empty plain run |
| B1 | pygments | 52 (v2.3 52) | 0 | - | no: no empty plain run |
| B1 | pylint | 50 (v2.3 50) | 0 | - | no: no empty plain run |
| B1 | seaborn | 50 (v2.3 50) | 0 | - | no: no empty plain run |
| B1 | sphinx | 50 (v2.5.1 50) | 0 | - | no: no empty plain run |
| B1 | sqlglot | 52 (v2.3 52) | 0 | - | no: no empty plain run |
| B1 | sympy | 50 (v2.3 50) | 0 | - | no: no empty plain run |
| B1 | xarray | 50 (v2.5.1 50) | 50 | 50 x does not build here: N of M test files fail to collect at the parent | open: the suite segfaults under B1's conditions; at one CPU it completes with the 10 GB cap |
| B1b | mwaskom__seaborn | 21 | 0 | - | no |
| B1b | pallets__flask | 10 | 0 | - | no |
| B1b | pydata__xarray | 109 | 1 | 1 x 2022.09: the suite produced no outcomes at the fixed version | open: 2022.09 no outcomes, to test without the cap |
| B1b | pylint-dev__pylint | 44 | 4 | 4 x 3.0: RuntimeError("install:       register_finder(pkgutil.ImpImporter, find | no: install or Python 3.12 (ENV_NOTES.md) |
| B1b | pytest-dev__pytest | 51 | 44 | 15 x 7.2: the suite produced no outcomes at the fixed version; 11 x 7.0: the suite produced no outcomes at the fixed version; 7 x 6.3: the suite produced no outcomes at the fixed version; 5 x 7.4: the suite produced no outcomes at the fixed version; 5 x 7.1: the suite produced no outcomes at the fixed version; 1 x 6.3: RuntimeError('install: uides/writing-pyproject-toml/#license for detai | no: Python 3.12 incompatibility (ENV_NOTES.md); no: install or Python 3.12 (ENV_NOTES.md); open: 7.2 no outcomes, to test without the cap |
| B1b | sphinx-doc__sphinx | 117 | 32 | 19 x 4.1: the suite produced no outcomes at the fixed version; 11 x 4.0: the suite produced no outcomes at the fixed version; 2 x 4.2: the suite produced no outcomes at the fixed version | no: Python 3.12 incompatibility (ENV_NOTES.md); open: 4.2 no outcomes, to test without the cap |

"open": an empty plain run whose cause is not known yet. The dask pair c68e71d204b3 has xarray's symptom ("0 of 0 test
files"); the B1b groups pytest 7.2 (15), sphinx 4.2 (2) and xarray 2022.09 (1) produced no outcomes and are not among
the groups ENV_NOTES.md explains. They were to be rerun without the cap if the cap were the cause; it is not shown to be,
so they are not rerun yet.

## Alarm (added 2026-12-02)

`b1.skip_alarm` / B1b per repository: a project whose first 3 finished pairs of a run are all unusable (skip or error)
stops, with a GUARD EVENT in overnight.log and a stop file (`<work>/b1-stop-<project>`), so a whole project cannot be
skipped silently again. It applies to runs started after 2026-12-02 08:4xZ (from B1 sqlalchemy on; dask started before
it). Dask's rows so far are real: 34 ok, 1 skip, about 17,360 tests in each universe.

## No change proposed yet

Since the cap is not shown to be the cause, no harness change is proposed. Any change, once approved, will apply to every
tool on xarray equally and be listed in ENV_NOTES.md; xarray reruns after sqlalchemy on the main slice once approved.
