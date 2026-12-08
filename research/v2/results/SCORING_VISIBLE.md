# Scoring: the original rule and the visible rule, every tool

Written 2026-12-08 02:34Z by `research/v2/visible.py write`. Re-score only: nothing is rerun and no stored row is replaced; the visible rule's result is stored beside the original (`missed_visible` on each tool's entry, `visible_rule` on each scenario).

**(a) Original rule** (`rts.missed`): a failing test file (a file that fails to import or collect in the changed state) is caught when the tool's scored set, cut to the universe, holds a test of that file.

**(b) Visible rule**: a file-level failure is caught when the tool's own run of its selection shows the error. ValueRTS, traditional, TDAD: at least one selected test id of that file, before the cut to the universe where the selection is stored (the pair's side file), else as scored. NameRTS, EkstaP: the file is selected. testmon: the file was collected by testmon in its selection run (among that run's collection errors or items), not ignored as stable; from the run itself for rows written from 2026-12-03 on, for earlier rows from a re-run of the same selection on the pair's stored testmondata, collection only (TESTMON_FILE_LEVEL.md). A failing test id is scored as before.

**(c)** (b) with the pair's order-dependent failing tests excluded (ORDER_DEPENDENT.md).

Each cell: breaking pairs with a missed failure / failing tests missed. Rows are counted as each benchmark's own report counts them: B1 every ok pair (report.md); the B1 redo and B1b redo the ValueRTS-only redo's v2.5.1 rows (VALUERTS_V25.md); B1b the instances the inclusion rule keeps (b1b/report.md). Held-out and B3 rows are added when they run (their rows carry the fields from the start). "not yet re-scored": rows of a project still running (sqlalchemy, xarray), annotated when it ends; until then counted under (a).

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
| xarray | ValueRTS (the row's version) | 3 | 0 / 0 | 0 / 0 (2 not yet re-scored) | 0 / 0 (2 not yet re-scored) |
| xarray | traditional | 3 | 0 / 0 | 0 / 0 (2 not yet re-scored) | 0 / 0 (2 not yet re-scored) |
| xarray | testmon | 3 | 0 / 0 | 0 / 0 (2 not yet re-scored) | 0 / 0 (2 not yet re-scored) |
| xarray | NameRTS | 3 | 0 / 0 | 0 / 0 (2 not yet re-scored) | 0 / 0 (2 not yet re-scored) |
| xarray | EkstaP | 3 | 0 / 0 | 0 / 0 (2 not yet re-scored) | 0 / 0 (2 not yet re-scored) |
| xarray | TDAD | 3 | 3 / 86 | 3 / 86 (2 not yet re-scored) | 3 / 86 (2 not yet re-scored) |
| dask | ValueRTS (the row's version) | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | traditional | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | testmon | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | NameRTS | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | EkstaP | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| dask | TDAD | 7 | 5 / 25 | 5 / 25 | 5 / 25 |
| sqlalchemy | ValueRTS (the row's version) | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | traditional | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | testmon | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | NameRTS | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | EkstaP | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| sqlalchemy | TDAD | 2 | 2 / 4 | 2 / 4 | 2 / 4 |

Total, B1 scenario S:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 112 | 3 / 3 | 3 / 3 (2 not yet re-scored) | 0 / 0 |
| ValueRTS v2.3.2 (whole-file re-score) | 28 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 112 | 0 / 0 | 0 / 0 (2 not yet re-scored) | 0 / 0 |
| testmon | 112 | 23 / 49 | 12 / 12 (2 not yet re-scored) | 8 / 8 |
| NameRTS | 110 | 20 / 37 | 20 / 37 (2 not yet re-scored) | 17 / 34 |
| EkstaP | 111 | 7 / 8 | 7 / 8 (2 not yet re-scored) | 7 / 8 |
| TDAD | 95 | 78 / 1078 | 78 / 1078 (2 not yet re-scored) | 77 / 1074 |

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

Total, B1 redo scenario S:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 67 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 67 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 67 | 13 / 13 | 7 / 7 | 7 / 7 |
| NameRTS | 67 | 16 / 33 | 16 / 33 | 16 / 33 |
| EkstaP | 67 | 7 / 8 | 7 / 8 | 7 / 8 |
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

Total, B1 redo scenario F:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 10 | 2 / 2 | 2 / 2 | 2 / 2 |
| NameRTS | 10 | 3 / 32 | 3 / 32 | 3 / 32 |
| EkstaP | 10 | 3 / 32 | 3 / 32 | 3 / 32 |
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

Total, B1b scenario R:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 150 | 0 / 0 | 0 / 0 | 0 / 0 |
| ValueRTS v2.3.2 (whole-file re-score) | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 150 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 149 | 8 / 11 | 2 / 2 | 2 / 2 |
| NameRTS | 110 | 7 / 13 | 7 / 13 | 7 / 13 |
| EkstaP | 150 | 4 / 6 | 4 / 6 | 4 / 6 |
| TDAD | 150 | 100 / 274 | 100 / 274 | 100 / 274 |

## B1b redo

### Scenario R

| Project | Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|---|
| mwaskom__seaborn | ValueRTS (the row's version) | 21 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | traditional | 21 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | testmon | 20 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | NameRTS | 21 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | EkstaP | 21 | 0 / 0 | 0 / 0 | 0 / 0 |
| mwaskom__seaborn | TDAD | 21 | 19 / 31 | 19 / 31 | 19 / 31 |
| pallets__flask | ValueRTS (the row's version) | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| pallets__flask | traditional | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| pallets__flask | testmon | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| pallets__flask | NameRTS | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| pallets__flask | EkstaP | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| pallets__flask | TDAD | 4 | 2 / 2 | 2 / 2 | 2 / 2 |
| pydata__xarray | ValueRTS (the row's version) | 104 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | traditional | 104 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | testmon | 104 | 9 / 15 | 2 / 3 | 2 / 3 |
| pydata__xarray | NameRTS | 101 | 8 / 1058 | 8 / 1058 | 8 / 1058 |
| pydata__xarray | EkstaP | 104 | 0 / 0 | 0 / 0 | 0 / 0 |
| pydata__xarray | TDAD | 104 | 83 / 1625 | 83 / 1625 | 83 / 1625 |
| sphinx-doc__sphinx | ValueRTS (the row's version) | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | traditional | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | testmon | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | NameRTS | 59 | 7 / 13 | 7 / 13 | 7 / 13 |
| sphinx-doc__sphinx | EkstaP | 80 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx | TDAD | 80 | 47 / 101 | 47 / 101 | 47 / 101 |
| pylint-dev__pylint | ValueRTS (the row's version) | 36 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint-dev__pylint | traditional | 36 | 0 / 0 | 0 / 0 | 0 / 0 |
| pylint-dev__pylint | testmon | 36 | 8 / 11 | 1 / 1 | 1 / 1 |
| pylint-dev__pylint | NameRTS | 22 | 2 / 2 | 2 / 2 | 2 / 2 |
| pylint-dev__pylint | EkstaP | 36 | 1 / 1 | 1 / 1 | 1 / 1 |
| pylint-dev__pylint | TDAD | 36 | 25 / 66 | 25 / 66 | 25 / 66 |
| pytest-dev__pytest | ValueRTS (the row's version) | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| pytest-dev__pytest | traditional | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| pytest-dev__pytest | EkstaP | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| pytest-dev__pytest | TDAD | 1 | 1 / 16 | 1 / 16 | 1 / 16 |

Total, B1b redo scenario R:

| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |
|---|---|---|---|---|
| ValueRTS (the row's version) | 246 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional | 246 | 0 / 0 | 0 / 0 | 0 / 0 |
| testmon | 244 | 17 / 26 | 3 / 4 | 3 / 4 |
| NameRTS | 207 | 17 / 1073 | 17 / 1073 | 17 / 1073 |
| EkstaP | 246 | 1 / 1 | 1 / 1 | 1 / 1 |
| TDAD | 246 | 177 / 1841 | 177 / 1841 | 177 / 1841 |

## How each file-level miss was decided

Per group and tool, over the counted rows: file-level failures the original rule counts as missed, of them shown by the tool's own run (caught under the visible rule), not shown (missed under both), and decided as scored for want of stored data (no selection before the cut kept; testmon: no record of its collection).

| Group | Tool | File-level missed (a) | Shown by the run | Not shown | As scored (no data) | Entries as scored |
|---|---|---|---|---|---|---|
| B1 | testmon | 37 | 37 | 0 | 0 |  |
| B1 | NameRTS | 4 | 0 | 3 | 1 | 258f78f61c3c tests/iotools/test_psm3.py |
| B1 | TDAD | 26 | 0 | 26 | 0 |  |
| B1 redo | testmon | 6 | 6 | 0 | 0 |  |
| B1 redo | NameRTS | 4 | 0 | 4 | 0 |  |
| B1 redo | TDAD | 3 | 0 | 3 | 0 |  |
| B1b | testmon | 9 | 9 | 0 | 0 |  |
| B1b | NameRTS | 1 | 0 | 1 | 0 |  |
| B1b | TDAD | 1 | 0 | 0 | 1 | pydata__xarray-7105 xarray/tests/test_indexes.py |
| B1b redo | testmon | 23 | 22 | 1 | 0 |  |
| B1b redo | NameRTS | 6 | 0 | 1 | 5 | pydata__xarray-3733 xarray/tests/test_duck_array_ops.py, pydata__xarray-5187 xarray/tests/test_duck_array_ops.py, pydata__xarray-5233 xarray/tests/test_calendar_ops.py, pydata__xarray-5233 xarray/tests/test_utils.py, pylint-dev__pylint-6196 tests/utils/unittest_ast_walker.py |
| B1b redo | TDAD | 10 | 0 | 9 | 1 | pylint-dev__pylint-5839 tests/message/test_no_removed_msgid_or_symbol_used.py |

