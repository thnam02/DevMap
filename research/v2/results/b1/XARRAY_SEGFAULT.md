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

**The cap alone, on one CPU, does not crash it; the cap with several CPUs is not yet tested.** With the same 10 GB cap the whole suite completes on one CPU, and the files at the earlier crash point pass under every cap with about 0.5 GB resident. Every crash so far was with several CPUs available.

**With 4 CPUs (2026-12-02, CPUQuota 400%, 10 GB cap)** the full plain run at 60bc816cd1 crashed again (exit -11, 229 s, at 12%) in `xarray/tests/test_backends.py::TestDask::test_load_dataset`: a dask worker thread writing a chunk through `xarray/backends/netCDF4_.py` line 82 (`BaseNetCDF4Array.__setitem__`, inside the datastore's lock) into netCDF4's C extension. The native frame is not available (no debugger; Python 3.13's faulthandler prints Python frames only). The earlier crash was at 55%, elsewhere in the suite: the crash point moves.

**Two HDF5 libraries in one process:** the B1 xarray environment (Python 3.13.18) has netCDF4 1.7.5.1.post1, which bundles HDF5 2.2.0 (netcdf-c 4.10.1), and h5py 3.16.0, which bundles HDF5 2.0.0; xarray's tests load both. B1b's xarray environments (Python 3.12.16, where 108 of 109 instances ran) have netCDF4 1.6.5 with HDF5 1.12.2. Three arms, `test_backends.py` alone, 4 CPUs, at 60bc816cd1 (2026-12-02):

| Arm | Runs | Crashed (SIGSEGV, in a dask worker thread) |
|---|---|---|
| as is, 10 GB cap | 2 | 0 (21 and 20 failed, 2,005 and 2,006 passed) |
| h5py and h5netcdf blocked (stubs first on the path; collection unchanged at 2,300 tests), 10 GB cap | 2 | 2 (after 192 s and 293 s) |
| as is, no cap | 5 | 3 |

Blocking h5py alone stopped collection (`xarray/tests/__init__.py` imports h5py whenever h5netcdf is importable), so h5netcdf was blocked too. **The crash happens with h5py's HDF5 never loaded and with no address-space cap: neither the two-HDF5 clash nor the cap explains it.** It is a race in native code under dask's threads; which library is not identified (no native frame). With one CPU it has not crashed.

**Next (user, 2026-12-02):** between dask and sqlalchemy, with the main slice to itself, the plain run exactly as B1 runs it (12-CPU allowance, its command and environment) at 60bc816cd1: (a) 10 GB cap, (b) no cap, (c) 32 GB if only (a) crashes; per run the exit code, crashing test, peak thread count, VmPeak and peak resident memory. Hypothesis: the cap is reached through per-thread address-space reservations (thread stacks, malloc arenas) when many CPUs are available, not through real memory use.

The 11-28 B1 run never ran xarray (its xarray step exited at once: another B1 run held the project lock), so there is no
earlier B1 xarray run to compare. B1b's xarray instances (Python 3.12, other commits) ran: 108 of 109 have rows.

## Single-core binding (2026-12-03): applied to the B1 xarray rerun

The 1-CPU runs above used a CPU quota (CPUQuota 100%: all CPUs visible, time limited), not a binding. Three full plain
runs at 60bc816cd1 were then made each bound to one core (`taskset`, `cpus_allowed` recorded in each result), 10 GB cap,
nice 19, side slice beside B1 sqlalchemy:

| Run | Core | Exit | Fatal error / segfault | Time |
|---|---|---|---|---|
| 1 | 9 | 1 (ordinary failures) | none | 485 s |
| 2 | 10 | 1 (ordinary failures) | none | 501 s |
| 3 | 11 | 1 (ordinary failures) | none | 473 s |

Run 3's outcomes: 20,892, 55 failed (20,166 passed, 1,751 skipped, 307 xfailed, 30 xpassed), the same counts as the
CPU-quota run. Runs 1 and 2 wrote their outcomes and stdout to the same files, so only run 3's counts are kept; their
results record exit 1 and no fatal error. **The no-crash result therefore rests on the three runs' exit codes (1,
ordinary test failures; a crash gives -11) and their recorded fatal-error field (none), and on run 3's counts; runs
1 and 2's outcome counts and output were overwritten by the next run and cannot be checked.** All three are clean, so B1 xarray reruns with each worker bound to one CPU
(`B1_BIND_xarray=1`; ENV_NOTES.md), after B1 sqlalchemy and the 3 dask pairs, its 50 skipped rows of 2026-12-01
superseded. This is a run setting for every tool on xarray, not a fix of the crash, whose cause stays unknown.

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
| B1 | xarray | 50 (v2.5.1 50) | 50 | 50 x does not build here: N of M test files fail to collect at the parent | open: segfaults with several CPUs; with one CPU it completes under the 10 GB cap; cap with many CPUs being tested |
| B1b | mwaskom__seaborn | 21 | 0 | - | no |
| B1b | pallets__flask | 10 | 0 | - | no |
| B1b | pydata__xarray | 109 | 1 | 1 x 2022.09: the suite produced no outcomes at the fixed version | open: 2022.09 no outcomes, to test without the cap |
| B1b | pylint-dev__pylint | 44 | 4 | 4 x 3.0: RuntimeError("install:       register_finder(pkgutil.ImpImporter, find | no: install or Python 3.12 (ENV_NOTES.md) |
| B1b | pytest-dev__pytest | 51 | 44 | 15 x 7.2: the suite produced no outcomes at the fixed version; 11 x 7.0: the suite produced no outcomes at the fixed version; 7 x 6.3: the suite produced no outcomes at the fixed version; 5 x 7.4: the suite produced no outcomes at the fixed version; 5 x 7.1: the suite produced no outcomes at the fixed version; 1 x 6.3: RuntimeError('install: uides/writing-pyproject-toml/#license for detai | no: Python 3.12 incompatibility (ENV_NOTES.md); no: install or Python 3.12 (ENV_NOTES.md); open: 7.2 no outcomes, to test without the cap |
| B1b | sphinx-doc__sphinx | 117 | 32 | 19 x 4.1: the suite produced no outcomes at the fixed version; 11 x 4.0: the suite produced no outcomes at the fixed version; 2 x 4.2: the suite produced no outcomes at the fixed version | no: Python 3.12 incompatibility (ENV_NOTES.md); open: 4.2 no outcomes, to test without the cap |

"open": an empty plain run whose cause is not known yet. Their plain-run output was not kept (the harness captures and discards it), but each row records how long it took: pytest 7.2 (15) and sphinx 4.2 (2) took 1-5 s for the whole instance, so pytest failed at startup or collection (not a crash mid-run, not a timeout; the cap is not a plausible cause); xarray-7444 (2022.09) stopped after 36 s; the dask pair c68e71d204b3 ran about 5 min before giving no outcomes, as xarray's crash does. The dask pair c68e71d204b3 has xarray's symptom ("0 of 0 test
files"); the B1b groups pytest 7.2 (15), sphinx 4.2 (2) and xarray 2022.09 (1) produced no outcomes and are not among
the groups ENV_NOTES.md explains. They were to be rerun without the cap if the cap were the cause; it is not shown to be,
so they are not rerun yet; they will be, without the cap, if (a) crashes and (b) does not.

## Alarm (added 2026-12-02)

`b1.skip_alarm` / B1b per repository: a project whose first 3 finished pairs of a run are all unusable (skip or error)
stops, with a GUARD EVENT in overnight.log and a stop file (`<work>/b1-stop-<project>`), so a whole project cannot be
skipped silently again. It applies to runs started after 2026-12-02 08:4xZ (from B1 sqlalchemy on; dask started before
it). Dask's rows so far are real: 34 ok, 1 skip, about 17,360 tests in each universe.

## No change proposed yet

No harness change is proposed until the cap runs (a)-(c) are done. Any change, once approved, will apply to every
tool on xarray equally and be listed in ENV_NOTES.md; xarray reruns after sqlalchemy on the main slice once approved.
