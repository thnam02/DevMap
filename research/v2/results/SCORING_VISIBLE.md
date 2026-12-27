# Scoring: the original rule and the visible rule, every tool

Written 2026-12-18 13:21Z by `research/v2/visible.py write`. Re-score only: nothing is rerun and no stored row is replaced; the visible rule's result is stored beside the original (`missed_visible` on each tool's entry, `visible_rule` on each scenario).

**(a) Original rule** (`rts.missed`): a failing test file (a file that fails to import or collect in the changed state) is caught when the tool's scored set, cut to the universe, holds a test of that file.

**(b) Visible rule**: a file-level failure is caught when the tool's own run of its selection shows the error. ValueRTS, traditional, TDAD: at least one selected test id of that file, before the cut to the universe where the selection is stored (the pair's side file), else as scored. NameRTS, EkstaP: the file is selected. testmon: the file was collected by testmon in its selection run (among that run's collection errors or items), not ignored as stable; from the run itself for rows written from 2026-12-03 on, for earlier rows from a re-run of the same selection on the pair's stored testmondata, collection only (TESTMON_FILE_LEVEL.md). A failing test id is scored as before.

**(c)** (b) with the pair's order-dependent failing tests excluded (ORDER_DEPENDENT.md).

Each cell: breaking pairs with a missed failure / failing tests missed. Rows are counted as each benchmark's own report counts them: B1 every ok pair (report.md); the B1 redo and B1b redo the ValueRTS-only redo's v2.5.1 rows (VALUERTS_V25.md; B1b: the instances the inclusion rule keeps, from 2026-12-17); B1b the instances the inclusion rule keeps (b1b/report.md); held-out every ok pair of results/heldout/b1/<project>/ (heldout/b1/report.md); B3 in its own section, case-level as b3/report.md scores it. Held-out and B3 rows carry the fields from the start; before 2026-12-17 this file had neither (audit A3). "not yet re-scored": rows of a project still running (sqlalchemy, xarray), annotated when it ends; until then counted under (a).

## B1

### Scenario S

| Project | Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|---|
| pvlib | ValueRTS (the row's version) | 14 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | traditional | 14 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | testmon | 14 | 3 / 3 | 2 / 2 | 2 / 2 |
| pvlib | NameRTS | 14 | 3 / 3 | 3 / 3 | 3 / 3 |
| pvlib | EkstaP | 14 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | TDAD | 14 | 11 / 31 | 11 / 31 | 11 / 31 |
| pygments | ValueRTS (the row's version) | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | ValueRTS v2.3.2 (whole-file re-score) | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | traditional | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | testmon | 8 | 4 / 4 | 4 / 4 | 4 / 4 |
| pygments | NameRTS | 8 | 7 / 8 | 7 / 8 | 7 / 8 |
| pygments | EkstaP | 8 | 7 / 8 | 7 / 8 | 7 / 8 |
| pygments | TDAD | 8 | 8 / 9 | 8 / 9 | 8 / 9 |
| loguru | ValueRTS (the row's version) | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | ValueRTS v2.3.2 (whole-file re-score) | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | traditional | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | testmon | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | NameRTS | 5 | 1 / 17 | 1 / 17 | 1 / 17 |
| loguru | EkstaP | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | TDAD | 5 | 3 / 26 | 3 / 26 | 3 / 26 |
| datasette | ValueRTS (the row's version) | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | traditional | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | testmon | 6 | 1 / 1 | 0 / 0 | 0 / 0 |
| datasette | NameRTS | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | EkstaP | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | TDAD | 6 | 4 / 31 | 4 / 31 | 4 / 31 |
| sqlglot | ValueRTS (the row's version) | 15 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | ValueRTS v2.3.2 (whole-file re-score) | 15 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | traditional | 15 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | testmon | 15 | 1 / 1 | 1 / 1 | 1 / 1 |
| sqlglot | NameRTS | 15 | 2 / 2 | 2 / 2 | 2 / 2 |
| sqlglot | EkstaP | 15 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | TDAD | 15 | 13 / 17 | 13 / 17 | 13 / 17 |
| pylint | ValueRTS (the row's version) | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | traditional | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | testmon | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | NameRTS | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | EkstaP | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | TDAD | 10 | 9 / 83 | 9 / 83 | 9 / 83 |
| seaborn | ValueRTS (the row's version) | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | traditional | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | testmon | 9 | 4 / 4 | 0 / 0 | 0 / 0 |
| seaborn | NameRTS | 9 | 3 / 3 | 3 / 3 | 3 / 3 |
| seaborn | EkstaP | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | TDAD | 9 | 9 / 63 | 9 / 63 | 9 / 63 |
| sympy | ValueRTS (the row's version) | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy | traditional | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy | testmon | 17 | 3 / 3 | 1 / 1 | 1 / 1 |
| sympy | NameRTS | 17 | 1 / 1 | 1 / 1 | 1 / 1 |
| sympy | EkstaP | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx | ValueRTS (the row's version) | 16 | 3 / 3 | 3 / 3 | 0 / 0 |
| sphinx | traditional | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx | testmon | 16 | 7 / 33 | 4 / 4 | 0 / 0 |
| sphinx | NameRTS | 16 | 3 / 3 | 3 / 3 | 0 / 0 |
| sphinx | EkstaP | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx | TDAD | 16 | 11 / 703 | 11 / 703 | 10 / 699 |
| xarray | ValueRTS (the row's version) | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | traditional | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | testmon | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | NameRTS | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | EkstaP | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | TDAD | 3 | 3 / 86 | 3 / 86 | 3 / 86 |
| dask | ValueRTS (the row's version) | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | traditional | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | testmon | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | NameRTS | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | EkstaP | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | TDAD | 8 | 6 / 27 | 6 / 27 | 6 / 27 |
| sqlalchemy | ValueRTS (the row's version) | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | traditional | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | testmon | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | NameRTS | 5 | 1 / 13 | 1 / 13 | 1 / 13 |
| sqlalchemy | EkstaP | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | TDAD | 5 | 5 / 19 | 5 / 19 | 5 / 19 |

Total, B1 scenario S:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 116 | 3 / 3 | 3 / 3 | 0 / 0 |
| ValueRTS v2.3.2 (whole-file re-score) | 28 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 116 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 116 | 23 / 49 | 12 / 12 | 8 / 8 |
| NameRTS | 116 | 21 / 50 | 21 / 50 | 18 / 47 |
| EkstaP | 116 | 7 / 8 | 7 / 8 | 7 / 8 |
| TDAD | 99 | 82 / 1095 | 82 / 1095 | 81 / 1091 |

### Scenario F

| Project | Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|---|
| pvlib | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | ValueRTS (the row's version) | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | ValueRTS v2.3.2 (whole-file re-score) | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | traditional | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | testmon | 2 | 2 / 2 | 2 / 2 | 2 / 2 |
| pygments | NameRTS | 2 | 1 / 1 | 1 / 1 | 1 / 1 |
| pygments | EkstaP | 2 | 1 / 1 | 1 / 1 | 1 / 1 |
| pygments | TDAD | 2 | 2 / 2 | 2 / 2 | 2 / 2 |
| loguru | ValueRTS (the row's version) | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | ValueRTS v2.3.2 (whole-file re-score) | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | traditional | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | testmon | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | NameRTS | 4 | 2 / 31 | 2 / 31 | 2 / 31 |
| loguru | EkstaP | 4 | 2 / 31 | 2 / 31 | 2 / 31 |
| loguru | TDAD | 4 | 4 / 33 | 4 / 33 | 4 / 33 |
| datasette | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | ValueRTS v2.3.2 (whole-file re-score) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | ValueRTS (the row's version) | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | traditional | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | testmon | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | NameRTS | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | EkstaP | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | TDAD | 2 | 2 / 5 | 2 / 5 | 2 / 5 |
| seaborn | ValueRTS (the row's version) | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | traditional | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | testmon | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | NameRTS | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | EkstaP | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | TDAD | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy | ValueRTS (the row's version) | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy | traditional | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy | testmon | 7 | 3 / 3 | 3 / 3 | 3 / 3 |
| sympy | NameRTS | 7 | 3 / 3 | 3 / 3 | 3 / 3 |
| sympy | EkstaP | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | ValueRTS (the row's version) | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | traditional | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | testmon | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | NameRTS | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | EkstaP | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| xarray | TDAD | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Total, B1 scenario F:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 18 | 0 / 0 | 0 / 0 | 0 / 0 |
| ValueRTS v2.3.2 (whole-file re-score) | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 18 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 18 | 5 / 5 | 5 / 5 | 5 / 5 |
| NameRTS | 18 | 6 / 35 | 6 / 35 | 6 / 35 |
| EkstaP | 18 | 3 / 32 | 3 / 32 | 3 / 32 |
| TDAD | 11 | 8 / 40 | 8 / 40 | 8 / 40 |

## B1 redo

### Scenario S

| Project | Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|---|
| pvlib | ValueRTS (the row's version) | 14 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | traditional | 14 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | testmon | 14 | 3 / 3 | 2 / 2 | 2 / 2 |
| pvlib | NameRTS | 14 | 3 / 3 | 3 / 3 | 3 / 3 |
| pvlib | EkstaP | 14 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | TDAD | 14 | 11 / 31 | 11 / 31 | 11 / 31 |
| pygments | ValueRTS (the row's version) | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | traditional | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | testmon | 8 | 4 / 4 | 4 / 4 | 4 / 4 |
| pygments | NameRTS | 8 | 7 / 8 | 7 / 8 | 7 / 8 |
| pygments | EkstaP | 8 | 7 / 8 | 7 / 8 | 7 / 8 |
| pygments | TDAD | 8 | 8 / 9 | 8 / 9 | 8 / 9 |
| loguru | ValueRTS (the row's version) | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | traditional | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | testmon | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | NameRTS | 5 | 1 / 17 | 1 / 17 | 1 / 17 |
| loguru | EkstaP | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | TDAD | 5 | 3 / 26 | 3 / 26 | 3 / 26 |
| datasette | ValueRTS (the row's version) | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | traditional | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | testmon | 6 | 1 / 1 | 0 / 0 | 0 / 0 |
| datasette | NameRTS | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | EkstaP | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | TDAD | 6 | 4 / 31 | 4 / 31 | 4 / 31 |
| sqlglot | ValueRTS (the row's version) | 15 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | traditional | 15 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | testmon | 15 | 1 / 1 | 1 / 1 | 1 / 1 |
| sqlglot | NameRTS | 15 | 2 / 2 | 2 / 2 | 2 / 2 |
| sqlglot | EkstaP | 15 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | TDAD | 15 | 13 / 17 | 13 / 17 | 13 / 17 |
| pylint | ValueRTS (the row's version) | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | traditional | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | testmon | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | NameRTS | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | EkstaP | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | TDAD | 10 | 9 / 83 | 9 / 83 | 9 / 83 |
| seaborn | ValueRTS (the row's version) | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | traditional | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | testmon | 9 | 4 / 4 | 0 / 0 | 0 / 0 |
| seaborn | NameRTS | 9 | 3 / 3 | 3 / 3 | 3 / 3 |
| seaborn | EkstaP | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | TDAD | 9 | 9 / 63 | 9 / 63 | 9 / 63 |
| sympy | ValueRTS (the row's version) | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy | traditional | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy | testmon | 17 | 3 / 3 | 1 / 1 | 1 / 1 |
| sympy | NameRTS | 17 | 1 / 1 | 1 / 1 | 1 / 1 |
| sympy | EkstaP | 17 | 0 / 0 | 0 / 0 | 0 / 0 |

Total, B1 redo scenario S:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 84 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 84 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 84 | 16 / 16 | 8 / 8 | 8 / 8 |
| NameRTS | 84 | 17 / 34 | 17 / 34 | 17 / 34 |
| EkstaP | 84 | 7 / 8 | 7 / 8 | 7 / 8 |
| TDAD | 67 | 57 / 260 | 57 / 260 | 57 / 260 |

### Scenario F

| Project | Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|---|
| pvlib | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pvlib | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | ValueRTS (the row's version) | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | traditional | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pygments | testmon | 2 | 2 / 2 | 2 / 2 | 2 / 2 |
| pygments | NameRTS | 2 | 1 / 1 | 1 / 1 | 1 / 1 |
| pygments | EkstaP | 2 | 1 / 1 | 1 / 1 | 1 / 1 |
| pygments | TDAD | 2 | 2 / 2 | 2 / 2 | 2 / 2 |
| loguru | ValueRTS (the row's version) | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | traditional | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | testmon | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| loguru | NameRTS | 4 | 2 / 31 | 2 / 31 | 2 / 31 |
| loguru | EkstaP | 4 | 2 / 31 | 2 / 31 | 2 / 31 |
| loguru | TDAD | 4 | 4 / 33 | 4 / 33 | 4 / 33 |
| datasette | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| datasette | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlglot | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | ValueRTS (the row's version) | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | traditional | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | testmon | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | NameRTS | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | EkstaP | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint | TDAD | 2 | 2 / 5 | 2 / 5 | 2 / 5 |
| seaborn | ValueRTS (the row's version) | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | traditional | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | testmon | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | NameRTS | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | EkstaP | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| seaborn | TDAD | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy | ValueRTS (the row's version) | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy | traditional | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy | testmon | 7 | 3 / 3 | 3 / 3 | 3 / 3 |
| sympy | NameRTS | 7 | 3 / 3 | 3 / 3 | 3 / 3 |
| sympy | EkstaP | 7 | 0 / 0 | 0 / 0 | 0 / 0 |

Total, B1 redo scenario F:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 17 | 5 / 5 | 5 / 5 | 5 / 5 |
| NameRTS | 17 | 6 / 35 | 6 / 35 | 6 / 35 |
| EkstaP | 17 | 3 / 32 | 3 / 32 | 3 / 32 |
| TDAD | 10 | 8 / 40 | 8 / 40 | 8 / 40 |

## B1b

### Scenario R

| Project | Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|---|
| mwaskom__seaborn | ValueRTS (the row's version) | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | ValueRTS v2.3.2 (whole-file re-score) | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | traditional | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | testmon | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | NameRTS | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | EkstaP | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | TDAD | 9 | 8 / 11 | 8 / 11 | 8 / 11 |
| pydata__xarray | ValueRTS (the row's version) | 35 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | ValueRTS v2.3.2 (whole-file re-score) | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | traditional | 35 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | testmon | 35 | 1 / 1 | 0 / 0 | 0 / 0 |
| pydata__xarray | NameRTS | 32 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | EkstaP | 35 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | TDAD | 35 | 28 / 100 | 28 / 100 | 28 / 100 |
| pylint-dev__pylint | ValueRTS (the row's version) | 19 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint-dev__pylint | traditional | 19 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint-dev__pylint | testmon | 19 | 6 / 9 | 1 / 1 | 1 / 1 |
| pylint-dev__pylint | NameRTS | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint-dev__pylint | EkstaP | 19 | 1 / 1 | 1 / 1 | 1 / 1 |
| pylint-dev__pylint | TDAD | 19 | 12 / 40 | 12 / 40 | 12 / 40 |
| sphinx-doc__sphinx | ValueRTS (the row's version) | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | traditional | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | testmon | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | NameRTS | 59 | 7 / 13 | 7 / 13 | 7 / 13 |
| sphinx-doc__sphinx | EkstaP | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | TDAD | 80 | 47 / 101 | 47 / 101 | 47 / 101 |
| pytest-dev__pytest | ValueRTS (the row's version) | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| pytest-dev__pytest | traditional | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| pytest-dev__pytest | testmon | 6 | 1 / 1 | 1 / 1 | 1 / 1 |
| pytest-dev__pytest | EkstaP | 7 | 3 / 5 | 3 / 5 | 3 / 5 |
| pytest-dev__pytest | TDAD | 7 | 5 / 22 | 5 / 22 | 5 / 22 |
| sympy__sympy | ValueRTS (the row's version) | 25 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy__sympy | traditional | 25 | 0 / 0 | 0 / 0 | 0 / 0 |
| sympy__sympy | testmon | 25 | 1 / 1 | 1 / 1 | 1 / 1 |
| sympy__sympy | NameRTS | 25 | 4 / 4 | 4 / 4 | 4 / 4 |
| sympy__sympy | EkstaP | 25 | 0 / 0 | 0 / 0 | 0 / 0 |

Total, B1b scenario R:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 175 | 0 / 0 | 0 / 0 | 0 / 0 |
| ValueRTS v2.3.2 (whole-file re-score) | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 175 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 174 | 9 / 12 | 3 / 3 | 3 / 3 |
| NameRTS | 135 | 11 / 17 | 11 / 17 | 11 / 17 |
| EkstaP | 175 | 4 / 6 | 4 / 6 | 4 / 6 |
| TDAD | 150 | 100 / 274 | 100 / 274 | 100 / 274 |

## B1b redo

### Scenario R

| Project | Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|---|
| mwaskom__seaborn | ValueRTS (the row's version) | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | traditional | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | testmon | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | NameRTS | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | EkstaP | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | TDAD | 9 | 8 / 11 | 8 / 11 | 8 / 11 |
| pydata__xarray | ValueRTS (the row's version) | 35 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | traditional | 35 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | testmon | 35 | 1 / 1 | 0 / 0 | 0 / 0 |
| pydata__xarray | NameRTS | 32 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | EkstaP | 35 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | TDAD | 35 | 28 / 100 | 28 / 100 | 28 / 100 |
| sphinx-doc__sphinx | ValueRTS (the row's version) | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | traditional | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | testmon | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | NameRTS | 59 | 7 / 13 | 7 / 13 | 7 / 13 |
| sphinx-doc__sphinx | EkstaP | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | TDAD | 80 | 47 / 101 | 47 / 101 | 47 / 101 |
| pylint-dev__pylint | ValueRTS (the row's version) | 19 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint-dev__pylint | traditional | 19 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint-dev__pylint | testmon | 19 | 6 / 9 | 1 / 1 | 1 / 1 |
| pylint-dev__pylint | NameRTS | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint-dev__pylint | EkstaP | 19 | 1 / 1 | 1 / 1 | 1 / 1 |
| pylint-dev__pylint | TDAD | 19 | 12 / 40 | 12 / 40 | 12 / 40 |
| pytest-dev__pytest | ValueRTS (the row's version) | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| pytest-dev__pytest | traditional | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| pytest-dev__pytest | testmon | 6 | 1 / 1 | 1 / 1 | 1 / 1 |
| pytest-dev__pytest | EkstaP | 7 | 3 / 5 | 3 / 5 | 3 / 5 |
| pytest-dev__pytest | TDAD | 7 | 5 / 22 | 5 / 22 | 5 / 22 |

Total, B1b redo scenario R:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 150 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 150 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 149 | 8 / 11 | 2 / 2 | 2 / 2 |
| NameRTS | 110 | 7 / 13 | 7 / 13 | 7 / 13 |
| EkstaP | 150 | 4 / 6 | 4 / 6 | 4 / 6 |
| TDAD | 150 | 100 / 274 | 100 / 274 | 100 / 274 |

## held-out

### Scenario S

| Project | Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|---|
| boto3 | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| boto3 | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| boto3 | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| boto3 | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| boto3 | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| boto3 | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | ValueRTS (the row's version) | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | traditional | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | testmon | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | NameRTS | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | EkstaP | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | TDAD | 1 | 1 / 5 | 1 / 5 | 1 / 5 |
| networkx | ValueRTS (the row's version) | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | traditional | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | testmon | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | NameRTS | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | EkstaP | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | TDAD | 1 | 1 / 1 | 1 / 1 | 1 / 1 |
| packaging | ValueRTS (the row's version) | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| packaging | traditional | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| packaging | testmon | 4 | 1 / 2 | 0 / 0 | 0 / 0 |
| packaging | NameRTS | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| packaging | EkstaP | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| packaging | TDAD | 4 | 4 / 29 | 4 / 29 | 4 / 29 |
| s3transfer | ValueRTS (the row's version) | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| s3transfer | traditional | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| s3transfer | testmon | 8 | 1 / 1 | 0 / 0 | 0 / 0 |
| s3transfer | NameRTS | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| s3transfer | EkstaP | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| s3transfer | TDAD | 8 | 6 / 10 | 6 / 10 | 6 / 10 |
| urllib3 | ValueRTS (the row's version) | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | traditional | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | testmon | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | NameRTS | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | EkstaP | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | TDAD | 3 | 3 / 25 | 3 / 25 | 3 / 25 |

Total, held-out scenario S:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 17 | 2 / 3 | 0 / 0 | 0 / 0 |
| NameRTS | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| EkstaP | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| TDAD | 17 | 15 / 70 | 15 / 70 | 15 / 70 |

### Scenario F

| Project | Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|---|
| boto3 | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| boto3 | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| boto3 | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| boto3 | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| boto3 | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| boto3 | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fsspec | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| networkx | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| packaging | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| packaging | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| packaging | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| packaging | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| packaging | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| packaging | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| s3transfer | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| s3transfer | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| s3transfer | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| s3transfer | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| s3transfer | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| s3transfer | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| urllib3 | TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Total, held-out scenario F:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| NameRTS | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| EkstaP | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| TDAD | 0 | 0 / 0 | 0 / 0 | 0 / 0 |

## B3

Counted cases as results/b3/report.md counts them: status ok, reproduced, included by the inclusion rule. Each tool over the counted cases where it has a result (as the report's per-tool table; its three main tables keep only the cases where every tool has one). Each cell: cases with a missed failure / cases. (a) the original rule: the row's stored summary (`b3`, from `missed`). (b) the visible rule: b3.py's view (`missed_visible`; a session-level case is scored the same way under both). (c) (b) with the case's order-dependent tests left out (a case whose broken tests are all order-dependent is left out of (c)).

| Repository | Tool | Counted cases | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|---|
| mwaskom__seaborn | run_all | 15 | 0 / 15 | 0 / 15 | 0 / 15 |
| mwaskom__seaborn | proviso | 15 | 0 / 15 | 0 / 15 | 0 / 15 |
| mwaskom__seaborn | traditional | 15 | 0 / 15 | 0 / 15 | 0 / 15 |
| mwaskom__seaborn | testmon | 15 | 2 / 15 | 2 / 15 | 2 / 15 |
| mwaskom__seaborn | namerts | 15 | 1 / 15 | 1 / 15 | 1 / 15 |
| mwaskom__seaborn | ekstap | 15 | 0 / 15 | 0 / 15 | 0 / 15 |
| mwaskom__seaborn | tdad | 15 | 15 / 15 | 15 / 15 | 15 / 15 |
| pydata__xarray | run_all | 74 | 0 / 74 | 0 / 74 | 0 / 74 |
| pydata__xarray | proviso | 74 | 0 / 74 | 0 / 74 | 0 / 74 |
| pydata__xarray | traditional | 74 | 0 / 74 | 0 / 74 | 0 / 74 |
| pydata__xarray | testmon | 74 | 6 / 74 | 1 / 74 | 1 / 74 |
| pydata__xarray | namerts | 74 | 5 / 74 | 5 / 74 | 5 / 74 |
| pydata__xarray | ekstap | 74 | 0 / 74 | 0 / 74 | 0 / 74 |
| pydata__xarray | tdad | 74 | 58 / 74 | 58 / 74 | 58 / 74 |
| pylint-dev__pylint | run_all | 18 | 0 / 18 | 0 / 18 | 0 / 18 |
| pylint-dev__pylint | proviso | 18 | 0 / 18 | 0 / 18 | 0 / 18 |
| pylint-dev__pylint | traditional | 18 | 0 / 18 | 0 / 18 | 0 / 18 |
| pylint-dev__pylint | testmon | 18 | 2 / 18 | 2 / 18 | 2 / 18 |
| pylint-dev__pylint | namerts | 18 | 7 / 18 | 7 / 18 | 7 / 18 |
| pylint-dev__pylint | ekstap | 18 | 1 / 18 | 1 / 18 | 1 / 18 |
| pylint-dev__pylint | tdad | 18 | 14 / 18 | 14 / 18 | 14 / 18 |
| pytest-dev__pytest | run_all | 8 | 0 / 8 | 0 / 8 | 0 / 8 |
| pytest-dev__pytest | proviso | 8 | 0 / 8 | 0 / 8 | 0 / 8 |
| pytest-dev__pytest | traditional | 8 | 0 / 8 | 0 / 8 | 0 / 8 |
| pytest-dev__pytest | testmon | 8 | 2 / 8 | 2 / 8 | 2 / 8 |
| pytest-dev__pytest | ekstap | 8 | 2 / 8 | 2 / 8 | 2 / 8 |
| pytest-dev__pytest | tdad | 8 | 5 / 8 | 5 / 8 | 5 / 8 |
| sphinx-doc__sphinx | run_all | 84 | 0 / 84 | 0 / 84 | 0 / 84 |
| sphinx-doc__sphinx | proviso | 84 | 16 / 84 | 16 / 84 | 16 / 84 |
| sphinx-doc__sphinx | traditional | 84 | 12 / 84 | 12 / 84 | 12 / 84 |
| sphinx-doc__sphinx | testmon | 84 | 11 / 84 | 10 / 84 | 10 / 84 |
| sphinx-doc__sphinx | namerts | 84 | 22 / 84 | 22 / 84 | 21 / 84 |
| sphinx-doc__sphinx | ekstap | 84 | 0 / 84 | 0 / 84 | 0 / 84 |
| sphinx-doc__sphinx | tdad | 84 | 65 / 84 | 65 / 84 | 65 / 84 |
| sympy__sympy | run_all | 123 | 0 / 123 | 0 / 123 | 0 / 123 |
| sympy__sympy | proviso | 123 | 8 / 123 | 8 / 123 | 8 / 123 |
| sympy__sympy | traditional | 123 | 8 / 123 | 8 / 123 | 8 / 123 |
| sympy__sympy | testmon | 123 | 42 / 123 | 41 / 123 | 41 / 123 |
| sympy__sympy | namerts | 123 | 26 / 123 | 26 / 123 | 26 / 123 |
| sympy__sympy | ekstap | 123 | 2 / 123 | 2 / 123 | 2 / 123 |

Total, B3:

| Tool | Counted cases | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| run_all | 322 | 0 / 322 | 0 / 322 | 0 / 322 |
| proviso | 322 | 24 / 322 | 24 / 322 | 24 / 322 |
| traditional | 322 | 20 / 322 | 20 / 322 | 20 / 322 |
| testmon | 322 | 65 / 322 | 58 / 322 | 58 / 322 |
| namerts | 314 | 61 / 314 | 61 / 314 | 60 / 314 |
| ekstap | 322 | 5 / 322 | 5 / 322 | 5 / 322 |
| tdad | 199 | 157 / 199 | 157 / 199 | 157 / 199 |

## How each file-level miss was decided

Per group and tool, over the counted rows: file-level failures the original rule counts as missed, of them shown by the tool's own run (caught under the visible rule), not shown (missed under both), and decided as scored for want of stored data (no selection before the cut kept; testmon: no record of its collection).

| Group | Tool | File-level missed (a) | Shown by the run | Not shown | As scored (no data) | Entries as scored |
|---|---|---|---|---|---|---|
| B1 | testmon | 37 | 37 | 0 | 0 |  |
| B1 | NameRTS | 4 | 0 | 3 | 1 | 258f78f61c3c tests/iotools/test_psm3.py |
| B1 | TDAD | 26 | 0 | 26 | 0 |  |
| B1 redo | testmon | 8 | 8 | 0 | 0 |  |
| B1 redo | NameRTS | 4 | 0 | 4 | 0 |  |
| B1 redo | TDAD | 3 | 0 | 3 | 0 |  |
| B1b | testmon | 9 | 9 | 0 | 0 |  |
| B1b | NameRTS | 1 | 0 | 1 | 0 |  |
| B1b | TDAD | 1 | 0 | 0 | 1 | pydata__xarray-7105 xarray/tests/test_indexes.py |
| B1b redo | testmon | 9 | 9 | 0 | 0 |  |
| B1b redo | NameRTS | 1 | 0 | 1 | 0 |  |
| B1b redo | TDAD | 1 | 0 | 1 | 0 |  |
| held-out | testmon | 3 | 3 | 0 | 0 |  |
| held-out | TDAD | 2 | 0 | 2 | 0 |  |

