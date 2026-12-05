## Adjustments made for other tools

This is the same table in the B1 and B1b reports, from `results/TOOL_ADJUSTMENTS.md` (user, 2026-12-05). It lists
every change the harness makes so that another tool can run, or run as designed, on a project. ValueRTS is never
adjusted (frozen). Where a row was re-scored, its as-is values stay in the row or in `superseded.jsonl`.

| Tool | Project | What was changed | Why | As-is result |
|---|---|---|---|---|
| NameRTS | B1b xarray, sphinx, pylint | Test files that fail to collect at the base are left out of its test-file list (`NAMERTS_EXCLUDE`, `namerts_rerun.py`, option a). Its own logic is unchanged. | Its run is `xargs pytest <test files>`, and pytest stops the whole run at a collection error | Tool did not run (`did_not_run`; left out of its numbers, never counted as a miss). Re-run with the list: 136 rows scored (xarray 104, sphinx 17, pylint 15); 39 still did not run (sphinx 21, pylint 15, xarray 3) |
| EkstaP | B1b xarray, sphinx, pylint | The same filtered test-file list | The same | Tool did not run. Re-run: 175 rows scored (xarray 107, sphinx 38, pylint 30) |
| NameRTS | B1, every NameRTS project | `compute_coverage`, patched at runtime: a test file that imports nothing from the project depends on itself only (`namerts_driver.py`) | NameBDP fails on such a file's missing graph entry. Its own comment intends the entry to "include itself" | NameBDP stops with an error: no selection |
| NameRTS | B1 sqlalchemy | `test` added as a test directory (`NAMERTS_TEST_DIRS`) | NameRTS recognises test files only under `tests` / `testing` | No test files found: no selection |
| NameRTS | B1 sympy | Test files limited to the scored subpackages' test directories (`NAMERTS_SCOPE`). The dependency analysis still covers the whole tree. | The comparison scores those subpackages' tests only | Not run as is |
| NameRTS | B1 sympy; every other project | Registry-decorator keywords: `{"register"}` for sympy (NameRTS's own per-repository value), empty for every other project | Setting taken from NameRTS's `REGISTRY_DECORATOR_KEYWORDS_REPO` | Not run as is. **dask differs from NameRTS's own value** (see the settings audit below) |
| every tool (NameRTS's projects) | B1 loguru, pvlib, pylint, seaborn, sympy, sphinx, xarray, dask | Python 3.13 venvs, with NameRTS's pinned dependencies for 3.13 (`nr-deps-3.13`) | As in NameRTS's own evaluation: older commits break on newer Pythons | — (the same for every tool) |
| every tool (Python against NameRTS's own) | B1 seaborn; B1b xarray, pylint, sphinx | Nothing changed: the difference is recorded only (user, 2026-12-05: no rerun for it). B1 seaborn runs on Python 3.13.18; NameRTS's evaluation runs seaborn on 3.12 (its readme). B1b xarray, pylint and sphinx run on 3.12.16 (the SWE environments); NameRTS's evaluation runs these projects on 3.13 | B1 seaborn got the same 3.13 venv set-up as NameRTS's other projects (row above); B1b runs every SWE environment on one Python, 3.12 (b1b/ENV_NOTES.md, "Python per environment") | — (each project runs every tool on the same Python) |
| testmon | B1 pygments | Its 33 test files without an extension are `--ignore`d in testmon's runs, and their tests count as always selected by testmon (`testmon_ignore_noext`) | testmon 2.2.0 crashes on such a collected file (INTERNALERROR, IndexError in `source_tree.get_file`). These are 33 of 5,339 tests. | testmon crashes: no result |
| testmon | held-out packaging | `-p legacypath -W ignore::pytest.PytestAssertRewriteWarning` for testmon's runs | packaging disables pytest's legacypath plugin, which testmon needs (`config.rootdir`). The re-enabled plugin's rewrite warning is an error under packaging's `filterwarnings` | testmon stops at start-up: no result |
| testmon | held-out packaging | `-m ""` after the project's `-m "not property"` for testmon's runs. The selection is cut to the plain run's tests. | testmon 2.2.0 deactivates its selection whenever `-m` is used | Selection deactivated: all 64,206 tests selected (check pair 56402fd89388; `HELDOUT_REPORT.md`) |
| testmon | B1b pylint, 19 rows (pylint 2.8–2.11) | `-m ""` after setup.cfg's `-m "not acceptance"`. The selection was rerun from the stored databases and cut to the universe (`testmon_pylint_m.py`). | Same as above | Selection deactivated. Counted rows (21), median: 100% of tests and 100% of time (adjusted: 37.5% and 63.4%). Misses: 5 rows, 8 tests or files; visible rule 0 (adjusted: 6 rows, 9; visible rule 1. The new miss is pylint-5136 `test_pylint_config_attr`). The as-is values are in each row (`R.tools.testmon.as_is`). |
| testmon | B1b pytest, 5 rows | Each database re-recorded at F with F installed, then the selection rerun and cut to the universe (`testmon_pytest_rerecord.py`, user-approved, 2026-12-05). The redo rows follow once the redo writes them. | Each database was recorded with another pytest commit installed than at selection, so testmon's package check re-executed everything (`TESTMON_DEACTIVATED.md` c) | All tests selected in 5 of 6 rows. Counted rows (6), median: 100% of tests and 100% of time (adjusted: 47.1% and 65.5%). Misses: 0 rows (adjusted: 1 row, 1 test, also under the visible rule: pytest-11148 `test_doctest_and_normal_imports_with_importlib`). The as-is values are in each row (`R.tools.testmon.as_is`). |
| testmon (scoring) | B1b (the v2.5.1 redo; pylint's `-m` rerun) | Test ids that contain a tree's path are renamed to the plain run's tree before the cut (`TREE_PATH_IDS.md`) | Parametrized ids carry the tree's absolute path, so a selection made in another tree never matches them | Those tests count as not selected |

### NameRTS's settings against NameRTS's own configuration (audit, user, 2026-12-05)

This is a read-only comparison. For each per-project option, the settings our driver (`namerts_driver.py`,
`pipeline.nr_env`, the run scripts) passes are compared with NameRTS's own configuration for that project. The
sources are NameRTS @ f1acdae (the version we run): `src/config.py`, `src/evaluate.py` (how its own evaluation calls
NameBDP), `README.md` and `build_env.md`.

- **"Not configured"** means NameRTS has no entry for the project:
  - B1 sqlglot, pygments, datasette, sqlalchemy;
  - B1b flask, pytest;
  - all six held-out projects.
  For these the row gives NameRTS's own default and whether we used it.
- EkstaP is NameRTS's own baseline. Its evaluation runs it with `use_isolation=False`, and it does not use the
  registry keywords. Ours matches on both.

| Option (where in NameRTS) | NameRTS's own setting | Ours | Differs for |
|---|---|---|---|
| Registry-decorator keywords (`REGISTRY_DECORATOR_KEYWORDS_REPO`; used by NameBDP's bytecode analysis) | sympy `{"register"}`, **dask `{"register"}`**, mpl `{"export"}`; empty for xarray, sphinx, pylint, seaborn, pvlib, loguru. Not configured: empty (`REGISTRY_DECORATOR_KEYWORDS = set()`, its default) | sympy `{"register"}`, every other project empty | **B1 dask**. The not-configured projects (held-out included) use NameRTS's default, empty. |
| Isolation and pool size (`ISOLATION_MULTIPROC_N`, NameBDP's `n`: `-n N --dist=isolation` only when n ≠ 1) | Isolated, each test file in its own worker process: sympy 50, dask 40, xarray 40, loguru 40, sphinx 30, seaborn 30, pvlib 30. **pylint 1: one plain pytest process, not isolated.** Not configured: the class default, n = 60, isolated. | `NAMERTS_WORKERS=1` in every run script (B1, B1b, held-out). That is one plain pytest process, never isolated. The logs show `xargs -a tests_to_run.txt pytest` with no `-n`. The driver's docstring says "2 isolated workers", but 2 is only its default, and every run overrides it. | **Every project except pylint** (B1 and B1b pylint match). Held-out projects did *not* get NameRTS's default (isolated, 60). |
| Instrumentation blacklist (`INSTRUMENTATION_BLACKLIST`, keyed on the tree folder's name) | pvlib: `spa.py` is not instrumented (its numba `@jit` functions "can not be instrumented"). The key is the folder name `pvlib-python`. | Our tree folder is `pvlib/trees/b1-nr-w*`, so the blacklist never applied. numba 0.68.1 is installed, so `spa.py` was instrumented. | **B1 pvlib** |
| Behaviour keyed on the tree's path (`get_test_command`: seaborn `-k "not test_load_datasets and not test_load_cached_datasets"`, sphinx `-k "not test_build_linkcheck"`; `compile_all` exclusions for pylint, loguru, sphinx; xarray's module reload; test-file rules for prefect and pandas) | Applied when the project's name is in the tree path | Our NameRTS trees are `<project>/trees/b1-nr-w*` and `b1b-<repo>/trees/b1-nr-w*`, so each configured project gets its own behaviour. Held-out and other not-configured projects get the defaults (`pytest`, full `compileall`), which are NameRTS's defaults. | none |
| Global options (`PRUNE_CRITICAL_FUNCTIONS`, `PRUNE_NAME_RESOLUTION`, `NUM_DYNAMIC_MONITOR` 500, `DIVIDE_DYNAMIC_IMPORTS`, `SELECT_USE_PARALLEL`) | RQ1 settings: True, True, 500, False, False | Unchanged (the same) | none |
| Python version (README) | 3.13 for every project except seaborn (3.12). Not configured: no setting (its general environment is 3.13). | B1 NameRTS projects 3.13, **seaborn included**. **B1b: 3.12** (the SWE environments). B1 sqlglot, pygments, datasette, sqlalchemy and held-out: 3.12. | **B1 seaborn** (3.13 against 3.12). **B1b xarray, pylint, sphinx** (3.12 against 3.13). |
| Test environment (`build_env.md`) | Its own per-project installs, e.g. dask `.[complete,test]`, pylint `.[all]`, pvlib `pytest==8.4.2` | Our environments (`results/env_check/PC_SETUP.md`); pytest 8.4.1 in the B1 NameRTS venvs | Not compared package by package |

Our own additions (the rows above this section: file list, `compute_coverage`, `NAMERTS_SCOPE`, `NAMERTS_TEST_DIRS`)
are not options of NameRTS.
