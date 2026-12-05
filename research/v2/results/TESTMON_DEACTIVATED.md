# testmon: where its selection was deactivated (audit, 2026-12-05)

Read-only audit (user, 2026-12-05). Nothing stored was changed.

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
| **B1b pylint-dev__pylint** | **setup.cfg addopts `-m "not acceptance"` in 19 of 40 rows (pylint 2.8 and 2.9); `--strict-markers` only in the other 21 (2.13, 2.14, 3.0)** | **"selection automatically deactivated because -m was used"** (pair 4703, a 2.9 row) | **off in 19 rows** | **R 15/40, all 15 among the 19** |
| B1b pytest-dev__pytest | none | packages changed (a), (c) | on | R 5/6 (c) |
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

(a) **"Packages changed" is an artefact of the audit, not of the stored rows.**
- The shared environment was reinstalled or updated after those pairs were recorded, so their stored databases no
  longer match it, and testmon re-runs everything.
- In the stored rows of B1 pygments, B1 sqlglot and B1b xarray, testmon never selected all tests (0 rows). Their
  selection was on when the rows were made.

(b) **sympy:** the harness runs sympy with `-o addopts= -p noslow` (its own `noslow` plugin replaces the `-m`). No `-m`
reaches testmon, and its message confirms selection is on.

(c) **B1b pytest-dev__pytest: 5 of 6 rows show all selected, but no option deactivates selection.**
- The rows are 8428, 11143, 11148, 11160 and 11217.
- The first audit run did not collect: the scratch tree lacked the install-generated `src/_pytest/_version.py`. The
  re-run (copied from B1b's own tree) is not deactivated.
- Its "packages changed" message is the same artefact as (a). Each pair's database records a different pytest version
  (8.0.dev6+gea9b53366 to 8.0.dev114+gdc34e8125), because the package under test is pytest itself and the environment
  is reinstalled per instance.
- Why those 5 rows selected everything was not recorded when they were made (the `-q` above). It may be this same
  package check (pytest's own version changing between testmon's recording and selection), or a genuinely wide
  change. **Open; not settled by this audit.**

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
| B1b pylint-dev__pylint | setup.cfg `addopts = -m "not acceptance"` (pylint 2.8 and 2.9) | 19 of 40 R rows | 15 (e) |
| Held-out packaging, as is | pyproject `addopts = ... -m "not property" ...` | 1 of 2 check rows where testmon ran (rank 3, 56402fd89388); adjusted from rank 4 on | 1 (all 64,206) |

No B1 project was deactivated.

(e) The other 4 of the 19 B1b pylint rows (4421, 4516, 4551, 4604) select 1,196 of 1,207, 1,239 of 1,243, 1,246 of
1,281 and 1,264 of 1,285 universe tests. With selection off, testmon keeps every test it collects; the shortfall is
universe tests missing from testmon's collection, which this audit does not explain. **Read these 4 rows as
deactivated too.**

The 21 B1b pylint rows at 2.13 and later have selection on (0 all selected).

Stored rows are not changed.

## From now on

The harness records testmon's own status in each row (`extra.testmon.status`: its message, `select`, `collect`),
read from the selection run itself:
- `plug/collected.py` writes `config.testmon_config` (90a9040);
- `pipeline.testmon_select` reads it (6cd672d);
- `b1.py` puts it in the row (d626182).

A row can now show whether testmon's selection was on. The held-out lane picks this up from the next project it
starts (its networkx run had already started).
