# testmon: where its selection was deactivated (audit, 2026-12-05)

Audit (user, 2026-12-05). The audit itself is read-only. The later B1b pylint re-scoring (its own section below) changes
testmon's entry in 19 B1b pylint rows, as the user decided.

- Scripts: `testmon_audit.py` (one pair per project, testmon's message) and `testmon_rowcfg.py` (every stored row's own
  configuration).
- Data: `TESTMON_DEACTIVATED.json` and `TESTMON_ROWS_CONFIG.json`.

## What deactivates testmon

pytest-testmon 2.2.0 (`testmon/configure.py`) turns its **selection** off whenever the pytest command line, after the
project's `addopts`, has `-k`, `-m`, `--lf`/`--last-failed`, a test named by node id (`file.py::test`) or
`--testmon-noselect`. It turns its **recording** off when coverage.py or a debugger is active. It says so only in its
`testmon:` header line ("selection automatically deactivated because -m was used"). The harness's selection command
(`pipeline.testmon_select`) ran with `-q`, which hides that line, so the harness's own "deactivated" check never fired.
A deactivated selection keeps every test: in a row it shows as testmon selecting the whole plain-run universe.

## How the audit was done

For every B1 project, every B1b repository and the 6 held-out projects:

- **options found**: `addopts` in the tree's pytest configuration (pyproject.toml, pytest.ini, tox.ini, setup.cfg),
  `PYTEST_ADDOPTS`, and the harness's arguments to testmon's runs;
- **testmon's message**: from the harness's own selection command without `-q`, run on one stored pair with a copy of
  that pair's testmon database, on a scratch tree:
  - B1: the newest result row, scenario S;
  - B1b: the newest row, scenario R (base + test patch + fix, then the fix's source part reversed);
  - held-out: the newest result row, or for packaging the newest check row;
- **every stored row's configuration**: the pytest addopts at the row's own commit (B1 and held-out: the pair's
  parent; B1b: the instance's base commit), because a repository's configuration changes over its history. One
  audit pair alone would have hidden that for B1b pylint;
- **"all selected"**: how many stored rows have testmon's selection equal to run-all's (the whole universe).

The message and testmon's own status (`select`, `collect`) are read from the run itself: `plug/collected.py` writes
`config.testmon_config` for that run.

## Results

The **all selected** column gives all-selected rows / rows where testmon ran, per scenario.

| Project | Options found that deactivate selection | testmon's message on the audit pair | Selection | All selected |
|---|---|---|---|---|
| B1 dask | none | changed files: 25, unchanged files: 269 | on | S 0/49, F 1/49 |
| B1 datasette | none | changed files: 69, unchanged files: 94 | on | S 1/52, F 1/52 |
| B1 loguru | none | changed files: 43, unchanged files: 26 | on | S 6/50, F 12/50 |
| B1 pvlib | none | changed files: 0, unchanged files: 109 | on | S 0/50, F 0/50 |
| B1 pygments | none | "The packages installed in your Python environment have been changed. All tests have to be re-executed." (a) | on | S 0/52, F 0/52 |
| B1 pylint | none | changed files: 16, unchanged files: 227 | on | S 0/50, F 0/50 |
| B1 seaborn | none | changed files: tests/test_matrix.py, unchanged files: 77 | on | S 0/50, F 1/50 |
| B1 sphinx | none | changed files: 46, unchanged files: 334 | on | S 0/50, F 2/50 |
| B1 sqlalchemy | none | changed files: 223, unchanged files: 209 | on | S 2/12, F 2/12 |
| B1 sqlglot | none | packages changed (a) | on | S 0/52, F 0/52 |
| B1 sympy | project addopts `-m 'not slow and not tooslow'` (all 50 rows), but the harness passes `-o addopts=` (b) | changed files: 142, unchanged files: 1124 | on | S 0/50, F 0/50 |
| B1 xarray | none | changed files: 41, unchanged files: 150 | on | S 0/15, F 0/15 |
| B1b mwaskom__seaborn | none | changed files: 6, unchanged files: 74 | on | R 0/20 |
| B1b pallets__flask | none | changed files: 5, unchanged files: 41 | on | R 0/10 |
| B1b pydata__xarray | none | packages changed (a) | on | R 0/107 |
| **B1b pylint-dev__pylint** | **setup.cfg addopts `-m "not acceptance"` in 19 of 40 rows (pylint 2.8 to 2.11); `--strict-markers` only in the other 21 (2.13, 2.14, 3.0)** | **"selection automatically deactivated because -m was used"** (pair 4703, a 2.9 row) | **off in 19 rows** | **R 15/40, all 15 among the 19** |
| **B1b pytest-dev__pytest** | none | packages changed (c) | **off in 5 rows (c)** | **R 5/6 (c)** |
| B1b sphinx-doc__sphinx | none | changed files: 54, unchanged files: 181 | on | R 0/85 |
| held-out networkx | none | changed files: 0, unchanged files: 477 (the stored row selects 0 too) | on | S 0/6, F 0/6 |
| **held-out packaging, as is** | **pyproject addopts `-m "not property"`** | **"selection automatically deactivated because -m was used"** (check pair 56402fd89388, rank 3) | **off** | S 1/2, F 1/2 (check rows) |
| held-out packaging, as adjusted | the harness adds `-m ""` to testmon's runs (d) | changed files: 0, unchanged files: 57 (check pair 641a31f7efd7, rank 4) | on | — |
| held-out boto3 | none (no addopts; markers only) | no rows yet | — | — |
| held-out urllib3 | none (no addopts) | no rows yet | — | — |
| held-out s3transfer | none (no addopts; markers only) | no rows yet | — | — |
| held-out fsspec | none (no addopts; markers only) | no rows yet | — | — |

The audit's pattern also flags `--cov` and pytest_cov, which would deactivate the recording. Neither was found in any
project's addopts or in the harness's arguments.

### Notes

(a) **"Packages changed" (testmon's "The packages installed in your Python environment have been changed. All tests
have to be re-executed.") occurred only in the audit's scratch run for these three projects, never in their stored
rows' selection runs.** This was checked by `tm_envcheck.py`, with the data in `TESTMON_ENVCHECK.json`.

| Project | Where it occurred | Evidence |
|---|---|---|
| B1 pygments | only the audit's scratch run | 0 of 52 stored rows have testmon selecting everything (S or F) |
| B1 sqlglot | only the audit's scratch run | 0 of 52 stored rows have testmon selecting everything |
| B1b pydata__xarray | only the audit's scratch run | 0 of 107 stored rows have testmon selecting everything. For the 89 instances B1b installed, each pair's database was recorded with that pair's F installed (the `+g<commit>` of xarray's recorded version is F). The 18 old-build instances were not installed, so their environment did not change. |

- The audit's message comes from the environment as it is now. For B1, the shared environment was reinstalled or
  updated after those pairs were recorded. For B1b xarray, other instances have been installed since. The pairs'
  databases no longer match, so the audit's scratch run re-executes everything. The stored rows were not affected.
- B1 and its v2.5.1 redo rows were checked the same way in every project where testmon selected everything:
  dask 1; datasette 1 + 1 redo; loguru 12 + 12 redo; seaborn 1 + 1 redo; sphinx 2; sqlalchemy 2.
  - In each, the pair's database records the same environment as rows of the same project, run in the same row
    environment, whose testmon selection worked.
  - So no package change occurred in these rows: they are genuinely wide selections, not deactivations.

(b) **sympy:** the harness runs sympy with `-o addopts= -p noslow` (its own `noslow` plugin replaces the `-m`). No `-m`
reaches testmon, and its message confirms selection is on.

(c) **B1b pytest-dev__pytest: "packages changed" occurred in the stored rows' own selection runs. This is a second
kind of deactivation.**

No option deactivates selection here. Instead, the package under test is pytest itself, and B1b installs each
instance's tree into the environment. In 5 of the 6 rows where testmon ran, the pair's database was recorded while
another pytest commit was installed than the pair's F, which is what was installed when the row's selection ran.
testmon compares the installed packages with its database's, finds them changed, and re-executes everything. All 5 are
exactly the rows that selected everything:

| Row | pytest version in the pair's database | The pair's F | Selection |
|---|---|---|---|
| pytest-dev__pytest-8428 | 8.0.dev6+gea9b53366 | 4888491e8b2b | all (deactivated) |
| pytest-dev__pytest-11143 | 8.0.dev54+g4368d7b61 | eed8a44d2bd6 | all (deactivated) |
| pytest-dev__pytest-11148 | 8.0.dev47+g9bd491bca | b84ca34b1361 | all (deactivated) |
| pytest-dev__pytest-11160 | 8.0.dev54+g86c63c6c9 | 2e410a7e53fa | all (deactivated) |
| pytest-dev__pytest-11217 | 8.0.dev114+gdc34e8125 | 3e112ec0c9f4 | all (deactivated) |
| pytest-dev__pytest-11178 | recorded with F installed | — | on, not all |

- The seventh row has no stored database.
- The commits in the databases are neither F nor the instance's base commit. Which earlier install they come from was
  not traced.
- The audit's first run did not collect, because the scratch tree lacked the install-generated
  `src/_pytest/_version.py`. Its re-run used a copy of B1b's own tree.

**Rerun (approved by the user and done, 2026-12-05; `testmon_pytest_rerecord.py`, `b1b/testmon_pytest_rerecord.json`).**
- Scope: the 5 rows, in the B1b result rows and the v2.5.1 redo rows. None of the 5 has a redo row yet (the redo
  runs them after sqlalchemy, from the stored databases); their redo rows are re-scored the same way once written.
- For each pair:
  1. Install F (editable, `--no-deps`) into the pytest environment, as B1b does per instance.
  2. Re-record testmon's database at F. This is a full pytest run of the suite with `--testmon`; recording is what
     B1b did, but this time with F installed.
  3. Reverse the fix (R) and run testmon's selection.
  4. Cut the selection to the plain-run universe and re-score testmon only.
- The old rows go to `superseded.jsonl`, and the as-is values stay in the row, as for B1b pylint.
- Afterwards each environment's previous install is restored.
- Cost: 5 recordings of pytest's whole suite (about 3,600 test functions at the repository's HEAD). Nothing paid.
- Unlike B1b pylint, the stored databases cannot be reused: the code they were recorded on is not F.

Result. In each pair the new database records the installed pytest as F (for example 8.0.dev6+g4888491e8 for 8428),
testmon's selection ran with no package message, and the pytest environment was put back as it was (editable from
`trees/w0`, 8.0.0.dev114+g3e112ec0c):

| Row | Universe | Selected, stored → re-recorded | % of time | Missed |
|---|---|---|---|---|
| pytest-dev__pytest-8428 | 3,409 | 3,409 → 3,320 | 100 → 98.4 | none |
| pytest-dev__pytest-11143 | 3,416 | 3,416 → 1,598 | 100 → 65.6 | none |
| pytest-dev__pytest-11148 | 3,414 | 3,414 → 1,616 | 100 → 65.4 | `testing/acceptance_test.py::test_doctest_and_normal_imports_with_importlib` (also under the visible rule) |
| pytest-dev__pytest-11160 | 3,418 | 3,418 → 8 | 100 → 0.03 | none |
| pytest-dev__pytest-11217 | 3,419 | 3,419 → 2,730 | 100 → 97.5 | none |

- The new database's raw selection is cut to the plain-run universe, as every tool's is.
- 11148's other failing test, `testing/test_pathlib.py::TestImportPath::test_remembers_previous_imports`, is selected.
- EkstaP misses the same acceptance test in that row. ValueRTS v2.3.2 selects every test there.
- The rows keep the stored values under `R.tools.testmon.as_is`; the old rows are in `b1b/superseded.jsonl`.

(d) **Held-out packaging is adjusted as the user decided (2026-12-05):**
- testmon's runs on packaging get `-m ""` after the project's `-m "not property"`, so selection stays on.
- Its selection is cut to the plain run's tests like every tool's, so the property tests the empty `-m` would add are
  not scored.
- The as-is observation (selection deactivated by the project's `-m`, all 64,206 selected) is in HELDOUT_REPORT.md
  beside the adjusted result.

## Where testmon was deactivated

Every stored row's own configuration agrees with the table above (`TESTMON_ROWS_CONFIG.json`):
- sympy's `-m` is in all 50 parents' addopts, but the harness clears addopts;
- no other B1 project, B1b repository or held-out project has `-k`, `-m`, `--lf`, a node id or `--testmon-noselect`
  in any row's addopts;
- the harness's own arguments have none either, except the empty `-m ""` now given to testmon on packaging.

| Project | Cause | Rows deactivated | Of those, all selected |
|---|---|---|---|
| B1b pylint-dev__pylint | setup.cfg `addopts = -m "not acceptance"` (pylint 2.8 to 2.11) | 19 of 40 R rows | 15 (e) |
| B1b pytest-dev__pytest | not an option: the database was recorded with another pytest commit installed than at selection, so testmon's package check re-executed everything (c) | 5 of 6 R rows where testmon ran | 5 (re-recorded and re-scored, c) |
| Held-out packaging, as is | pyproject `addopts = ... -m "not property" ...` | 1 of 2 check rows where testmon ran (rank 3, 56402fd89388); adjusted from rank 4 on | 1 (all 64,206) |

No B1 project was deactivated.

(e) The other 4 of the 19 B1b pylint rows (4421, 4516, 4551, 4604) select 1,196 of 1,207, 1,239 of 1,243, 1,246 of
1,281 and 1,264 of 1,285 universe tests. With selection off, testmon keeps every test it collects; the shortfall is
universe tests missing from testmon's collection, which this audit does not explain. **Read these 4 rows as
deactivated too.**

The 21 B1b pylint rows at 2.13 and later have selection on (0 all selected).

The rerun below confirms (e): in all 19 rows, testmon's own status for the as-is selection is `select: false`.

## B1b pylint: testmon re-scored with `-m ""` (user, 2026-12-05)

**Method.**
- Script: `testmon_pylint_m.py`; data: `b1b/testmon_pylint_m.json`. The environment steps are in `b1b/ENV_NOTES.md`.
- For each of the 19 rows, testmon's selection was rerun from the pair's stored database, in a scratch tree at R:
  - once as is;
  - once with `-m ""` after the project's `-m "not acceptance"`, for testmon's run only, as on held-out packaging.
- The selection was cut to the plain run's universe and re-scored for testmon only, in the B1b result rows and the
  v2.5.1 redo rows.
- The recording was not redone.
- Checks:
  - the as-is rerun reproduces every stored row's testmon numbers (19 of 19, both row sets);
  - every adjusted run reports selection on, with no "packages changed".
- The old values stay in each row under `R.tools.testmon.as_is`, and the whole old rows are in `superseded.jsonl` beside
  each rows file.

**Results.** The result rows and the redo rows give the same figures.

| B1b pylint, testmon | Rows | Median % of tests, before → after | Median % of time, before → after | Misses, original rule: rows / tests or files, before → after | Misses, visible rule (`SCORING_VISIBLE.md`), before → after |
|---|---|---|---|---|---|
| Counted rows (inclusion rule; the report's figures) | 21 | 100.0 → **37.5** | 100.0 → **63.4** | 5 / 8 → **6 / 9** | 0 / 0 → **1 / 1** |
| All rows | 40 | 77.9 → 47.5 | 95.3 → 79.8 | 7 / 10 → 8 / 11 | 0 / 0 → 1 / 1 |
| The 19 re-scored rows (all counted) | 19 | 100.0 → 21.0 | 100.0 → 36.5 | 4 / 6 → 5 / 7 | 0 / 0 → 1 / 1 |

The visible-rule fields (`missed_visible`) of the 19 new entries were added by `visible.py annotate`, from the
adjusted run's own collection errors. That pass changed nothing else in any row.

**Misses: one new, the rest unchanged.**
- **pylint-5136, `tests/test_regr.py::test_pylint_config_attr`**, is now missed by testmon. ValueRTS selected it.
  - The test parses `pylint/lint/pylinter.py` with astroid and checks `PyLinter`'s base classes.
  - The fix changes those bases, so R changes them back.
  - The test inspects the changed class statement through astroid's parser and does not run it. testmon's
    coverage-based record therefore links no changed block to it.
  - With selection deactivated, testmon had kept it by keeping everything.
- The misses of 4421, 4516, 4551 and 4604 are unchanged. Each is a failing test file whose collection error shows in
  testmon's own run, both as is and adjusted, so the visible rule does not count it.

Stored rows are changed only for testmon, and only in these 19 B1b pylint rows (×2 row sets). Every other row is
unchanged.

## From now on

The harness records testmon's own status in each row (`extra.testmon.status`: its message, `select`, `collect`),
read from the selection run itself:
- `plug/collected.py` writes `config.testmon_config` (90a9040);
- `pipeline.testmon_select` reads it (6cd672d);
- `b1.py` puts it in the row (d626182).

A row can now show whether testmon's selection was on. The held-out lane picks this up from the next project it
starts (its networkx run had already started).
