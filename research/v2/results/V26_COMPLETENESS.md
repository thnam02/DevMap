# Track C completeness (user, 2026-12-17)

Written 2026-12-17T11:31:37Z by `research/v2/v26_completeness.py` from Track C's records and the systemd journal. Planned: counted scenario rows (B1 every v2.5.1 scenario row, B1b the counted instances, B3 the sample). Measured: rows with a score for the configuration. Errors: rows whose record for the configuration is an error. Main-slice items still queued (b1 sympy running; sqlalchemy, b3 sympy, b1b sympy, dask, xarray's 16 rows) are counted as they stand now.

| Bench | Project | Planned | All configurations | off | F1 | F3 | F5 | F6 | default | F2 | default+F2 | Missing |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | dask | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 100 |
| B1 | datasette | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 |  |
| B1 | loguru | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |  |
| B1 | pvlib | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |  |
| B1 | pygments | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 |  |
| B1 | pylint | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |  |
| B1 | seaborn | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |  |
| B1 | sphinx | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |  |
| B1 | sqlalchemy | 104 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 104 |
| B1 | sqlglot | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 |  |
| B1 | sympy | 100 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 80 |
| B1 | xarray | 100 | 84 | 84 | 84 | 84 | 84 | 84 | 84 | 84 | 84 | 16 |
| B1B | mwaskom__seaborn | 9 | 9 | 9 | 9 | 9 | 9 | 9 | 9 | 9 | 9 |  |
| B1B | pydata__xarray | 37 | 37 | 37 | 37 | 37 | 37 | 37 | 37 | 37 | 37 |  |
| B1B | pylint-dev__pylint | 21 | 21 | 21 | 21 | 21 | 21 | 21 | 21 | 21 | 21 |  |
| B1B | pytest-dev__pytest | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |  |
| B1B | sphinx-doc__sphinx | 85 | 85 | 85 | 85 | 85 | 85 | 85 | 85 | 85 | 85 |  |
| B3 | mwaskom__seaborn | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |  |
| B3 | pydata__xarray | 19 | 19 | 19 | 19 | 19 | 19 | 19 | 19 | 19 | 19 |  |
| B3 | pylint-dev__pylint | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |  |
| B3 | pytest-dev__pytest | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |  |
| B3 | sphinx-doc__sphinx | 23 | 23 | 23 | 23 | 23 | 23 | 23 | 23 | 23 | 23 |  |
| B3 | sympy__sympy | 37 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 37 |

## Runs that reached the 2 GB cap (side slice; the journal's memory peak)

| Unit | Ended (UTC) | Peak MB | Outcome | Rows missing in its project(s) |
|---|---|---|---|---|
| v26eval-select-b1-pylint | 2026-12-16 17:56:41 | 2,048 | finished | none |
| v26eval-select-b1-sphinx | 2026-12-17 03:05:13 | 2,048 | finished | none |
| v26eval-select-b1-xarray | 2026-12-17 05:45:05 | 2,048 | killed (oom-kill) | b1 xarray: 16 |
| v26eval-select-b1b | 2026-12-17 08:53:37 | 2,048 | finished | none |
| v26eval-select-b3-pydata__xarray | 2026-12-17 09:18:01 | 2,048 | finished | none |
| v26eval-select-b1-dask | 2026-12-17 09:41:38 | 2,048 | killed (oom-kill) | b1 dask: 100 |
| v26x-v26_explainpy-run-xarray | 2026-12-17 09:52:41 | 2,048 | killed (oom-kill) | none |
