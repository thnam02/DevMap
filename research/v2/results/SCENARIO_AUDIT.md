# Scenario audit: did each scenario run the suite?

Written 2026-12-03 01:43Z by `research/v2/scenario_audit.py` (read-only). Every row with status ok in the B1 and B1b row files and the ValueRTS-only redo's row files, every scenario it has: its run's outcomes against the universe at the parent (B1) or fixed version (B1b), and its run time against the base suite's. Listed: under 90% of the universe's tests with an outcome, or under 5% of the base suite's time. **A listed row is invalid until explained.** The counts compare numbers of tests (a scenario can add tests, so a share near the line is checked by hand).

**13 scenario runs listed**, in 13 rows.

| Group | Project | Scenario | Scenario runs checked | Listed |
|---|---|---|---|---|
| B1 | dask | F | 49 | 2 |
| B1 | dask | S | 49 | 0 |
| B1 | datasette | F | 52 | 0 |
| B1 | datasette | S | 52 | 0 |
| B1 | loguru | F | 50 | 0 |
| B1 | loguru | S | 50 | 0 |
| B1 | pvlib | F | 50 | 0 |
| B1 | pvlib | S | 50 | 0 |
| B1 | pygments | F | 52 | 0 |
| B1 | pygments | S | 52 | 0 |
| B1 | pylint | F | 50 | 0 |
| B1 | pylint | S | 50 | 0 |
| B1 | seaborn | F | 50 | 0 |
| B1 | seaborn | S | 50 | 0 |
| B1 | sphinx | F | 50 | 0 |
| B1 | sphinx | S | 50 | 0 |
| B1 | sqlglot | F | 52 | 0 |
| B1 | sqlglot | S | 52 | 0 |
| B1 | sympy | F | 50 | 0 |
| B1 | sympy | S | 50 | 0 |
| B1 redo | datasette | F | 104 | 0 |
| B1 redo | datasette | S | 104 | 0 |
| B1 redo | loguru | F | 100 | 0 |
| B1 redo | loguru | S | 100 | 0 |
| B1 redo | pvlib | F | 100 | 0 |
| B1 redo | pvlib | S | 100 | 0 |
| B1 redo | pygments | F | 105 | 0 |
| B1 redo | pygments | S | 105 | 0 |
| B1 redo | pylint | F | 93 | 0 |
| B1 redo | pylint | S | 93 | 0 |
| B1 redo | seaborn | F | 50 | 0 |
| B1 redo | seaborn | S | 50 | 0 |
| B1 redo | sphinx | F | 28 | 0 |
| B1 redo | sphinx | S | 28 | 0 |
| B1 redo | sqlglot | F | 110 | 0 |
| B1 redo | sqlglot | S | 110 | 0 |
| B1 redo | sympy | F | 2 | 0 |
| B1 redo | sympy | S | 2 | 0 |
| B1b | mwaskom__seaborn | R | 21 | 0 |
| B1b | pallets__flask | R | 10 | 0 |
| B1b | pydata__xarray | R | 107 | 2 |
| B1b | pylint-dev__pylint | R | 40 | 0 |
| B1b | pytest-dev__pytest | R | 7 | 7 |
| B1b | sphinx-doc__sphinx | R | 85 | 0 |
| B1b redo | mwaskom__seaborn | R | 21 | 0 |
| B1b redo | pallets__flask | R | 10 | 0 |
| B1b redo | pydata__xarray | R | 107 | 2 |
| B1b redo | pylint-dev__pylint | R | 40 | 0 |
| B1b redo | sphinx-doc__sphinx | R | 28 | 0 |

## Listed scenario runs (invalid until explained)

| Group | Project | Row | Scenario | Row format | Why listed | Finding |
|---|---|---|---|---|---|---|
| B1 | dask | bd14af0a9757d786685fbe57cc3f416b459b5542 | F | 23/2.5.1 | outcomes 0 = 0.0% of the universe's 17361 | NOT explained: F's suite run ended after 313 s (S's took 906 s) with no outcomes and no output kept (before the 50-line rule); F's failing set is empty for want of outcomes. Invalid; F is run again (retry rule) after B1 sqlalchemy |
| B1 | dask | 46751674abfca8032012380cdd692b021a0f5401 | F | 23/2.5.1 | outcomes 0 = 0.0% of the universe's 17383 | NOT explained: F's suite run ended after 308 s (S's took 934 s) with no outcomes and no output kept; invalid; F is run again (retry rule) after B1 sqlalchemy |
| B1b | pytest-dev__pytest | pytest-dev__pytest-11125 | R | 23/2.3 | outcomes 0 = 0.0% of the universe's 3402; ran 0.2 s = 0.1% of the base suite's 209.8 s | not valid: the clean before R removed src/_pytest/_version.py (written by the install), so pytest did not import; the instance is run again with the file kept (b1.KEEP_ON_CLEAN), the old row superseded |
| B1b | pydata__xarray | pydata__xarray-5233 | R | 23/2.3 | outcomes 3663 = 56.9% of the universe's 6433 | explained, valid: every missing outcome is a test in one of the 16 test files that fail to collect once the reference fix is reversed (they import what the fix adds; 3,650 tests, 0 missing elsewhere); each such file is a failing entry of R |
| B1b | pydata__xarray | pydata__xarray-4758 | R | 23/2.3 | outcomes 7901 = 87.4% of the universe's 9044 | explained, valid: every missing outcome is a test in one of the 3 test files that fail to collect once the reference fix is reversed (2,334 tests, 0 missing elsewhere); each such file is a failing entry of R |
| B1b | pytest-dev__pytest | pytest-dev__pytest-11160 | R | 23/2.3 | outcomes 0 = 0.0% of the universe's 3418; ran 0.2 s = 0.1% of the base suite's 173.6 s | not valid: the clean before R removed src/_pytest/_version.py (written by the install), so pytest did not import; the instance is run again with the file kept (b1.KEEP_ON_CLEAN), the old row superseded |
| B1b | pytest-dev__pytest | pytest-dev__pytest-11148 | R | 23/2.3 | outcomes 0 = 0.0% of the universe's 3414; ran 0.1 s = 0.1% of the base suite's 145.8 s | not valid: the clean before R removed src/_pytest/_version.py (written by the install), so pytest did not import; the instance is run again with the file kept (b1.KEEP_ON_CLEAN), the old row superseded |
| B1b | pytest-dev__pytest | pytest-dev__pytest-11178 | R | 23/2.3 | outcomes 0 = 0.0% of the universe's 3419; ran 0.3 s = 0.2% of the base suite's 145.3 s | not valid: the clean before R removed src/_pytest/_version.py (written by the install), so pytest did not import; the instance is run again with the file kept (b1.KEEP_ON_CLEAN), the old row superseded |
| B1b | pytest-dev__pytest | pytest-dev__pytest-11143 | R | 23/2.3 | outcomes 0 = 0.0% of the universe's 3416; ran 0.1 s = 0.1% of the base suite's 172.9 s | not valid: the clean before R removed src/_pytest/_version.py (written by the install), so pytest did not import; the instance is run again with the file kept (b1.KEEP_ON_CLEAN), the old row superseded |
| B1b | pytest-dev__pytest | pytest-dev__pytest-8428 | R | 23/2.3 | outcomes 0 = 0.0% of the universe's 3409; ran 0.2 s = 0.1% of the base suite's 144.7 s | not valid: the clean before R removed src/_pytest/_version.py (written by the install), so pytest did not import; the instance is run again with the file kept (b1.KEEP_ON_CLEAN), the old row superseded |
| B1b | pytest-dev__pytest | pytest-dev__pytest-11217 | R | 23/2.3 | outcomes 0 = 0.0% of the universe's 3419; ran 0.1 s = 0.1% of the base suite's 161.7 s | not valid: the clean before R removed src/_pytest/_version.py (written by the install), so pytest did not import; the instance is run again with the file kept (b1.KEEP_ON_CLEAN), the old row superseded |
| B1b redo | pydata__xarray | pydata__xarray-4758 | R | 23/2.5.1 | outcomes 7901 = 87.4% of the universe's 9044 | explained, valid: every missing outcome is a test in one of the 3 test files that fail to collect once the reference fix is reversed (2,334 tests, 0 missing elsewhere); each such file is a failing entry of R |
| B1b redo | pydata__xarray | pydata__xarray-5233 | R | 23/2.5.1 | outcomes 3663 = 56.9% of the universe's 6433 | explained, valid: every missing outcome is a test in one of the 16 test files that fail to collect once the reference fix is reversed (they import what the fix adds; 3,650 tests, 0 missing elsewhere); each such file is a failing entry of R |

## Does b1.to_parent's clean delete generated files? (2026-12-03)

`b1.to_parent` runs `git clean -fdqx` (ignored files too) before scenario F in B1 and before scenario R in B1b.

- **B1** (all 12 projects): the project is installed (editable) from its own checkout, `nrbench/<project>/repo`, not
  from the B1 worker trees; the trees are first on PYTHONPATH. So no install ever writes into a B1 tree and the clean
  removes nothing an install made. What an install generates exists only in the installed checkout, and every run in
  a pair (parent, S, F) sees the same tree without it: sqlglot's `sqlglot/_version.py` (setuptools_scm `version_file`),
  sqlalchemy's and pvlib's compiled extensions (sqlalchemy falls back to pure Python, pvlib's `spa` to numpy). dask's
  versioneer `_version.py` is tracked. Ignored files the B1 trees held: one test artefact (sqlalchemy's
  `pysqlite_test_schema.db`, written by its tests and remade by them).
- **B1b**: each instance's tree is installed into its environment (`b1b.fixed_tree`), so what the install writes is
  in the tree for the plain run and the map, and the clean before R removed it. Found in the worker trees:
  pytest's `src/_pytest/_version.py` (pytest did not import in R: 7 rows, below) and `Sphinx.egg-info/` (sphinx
  versions built with setup.py: package metadata; sphinx's version is a constant in its code, and its R runs are
  checked below). No B1b repository builds a compiled extension. Since 2026-12-03 `b1.KEEP_ON_CLEAN` keeps pytest's
  file through R and `b1b.side_tree` copies it into the other tools' trees; the 7 pytest instances are run again.

