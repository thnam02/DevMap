# B1c: every tool, descriptive (25 December 2026)

**Scoring rule: the visible rule is the main scoring (`missed_visible` empty: complete); the original rule (`missed` empty) is shown beside it in brackets.**

Written 2026-12-25T02:54:57Z by `research/v2/b1c_other_tools_20261225.py run` (numbers: `score_other_tools_20261225.json`). The separate dated file declared in SCORE_20261224.md: descriptive only, **no statistical test; H1 and H2 are not recomputed** (they stand as scored once in SCORE_20261224.md); no scored row changed. ValueRTS, testmon and the traditional rule: the scored rows of FREEZE_20261224.md (checked against the freeze line by line). The other tools: the later rounds' rows as they are now (more.jsonl, tools-nrek.jsonl; their frozen prefix checked unchanged), per pair the last ok row of the tool, as the scoring chose them. Definitions are the scoring's. Rows from the cloud machine: no timing claim.

Breaking pairs: complete and no failing test selected (every failing test missed). Core pairs: share of test time, median / mean.

| tool | pairs finished (of 657) | breaking n | complete | no failing test selected | core n | share median / mean |
|---|---|---|---|---|---|---|
| ValueRTS | 657 | 177 | 173 (173) | 1 (1) | 600 | 16.6% / 38.1% |
| testmon | 657 | 177 | 161 (146) | 13 (23) | 600 | 13.9% / 34.7% |
| traditional rule | 657 | 177 | 176 (176) | 1 (1) | 600 | 100.0% / 71.8% |
| ValueRTS order-in-file | 657 | 177 | 175 (175) | 1 (1) | 600 | 36.9% / 46.7% |
| pytest-impacted (default) | 604 | 167 | 135 (135) | 31 (31) | 552 | 100.0% / 79.3% |
| pytest-impacted (no-dep-files) | 604 | 167 | 134 (134) | 32 (32) | 552 | 99.8% / 78.7% |
| EkstaP | 614 | 167 | 152 (152) | 15 (15) | 565 | 100.0% / 81.6% |
| NameRTS (single-process) | 547 | 147 | 114 (114) | 29 (29) | 505 | 22.5% / 39.6% |

## Where each tool did not run, and why

Per project: pairs without a counted entry, by cause (from the rows: no row = not run; otherwise the row's error or status as written). Declared decisions are named.

**ValueRTS**: every pair of every project counted.

**testmon**: every pair of every project counted.

**traditional rule**: every pair of every project counted.

**ValueRTS order-in-file**: every pair of every project counted.

**pytest-impacted (default)**: 
- pvlib: 2 of 55 counted; row has no entry for the tool: 53

**pytest-impacted (no-dep-files)**: 
- pvlib: 2 of 55 counted; row has no entry for the tool: 53

**EkstaP**: 
- dask: 15 of 58 counted; row has no entry for the tool: 43

**NameRTS (single-process)**: 
- dask: 5 of 58 counted; row has no entry for the tool: 53
- loguru: 0 of 57 counted; row has no entry for the tool: 57

## Per project

| tool | project | pairs finished | breaking n | complete | no failing test selected | core n | share median / mean |
|---|---|---|---|---|---|---|---|
| ValueRTS | dask | 58 of 58 | 15 | 14 (14) | 0 (0) | 50 | 17.6% / 42.6% |
| ValueRTS | datasette | 55 of 55 | 15 | 14 (14) | 0 (0) | 50 | 58.7% / 57.8% |
| ValueRTS | loguru | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 32.4% / 46.1% |
| ValueRTS | pvlib | 55 of 55 | 12 | 12 (12) | 0 (0) | 50 | 0.0% / 10.0% |
| ValueRTS | pygments | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 2.3% / 28.9% |
| ValueRTS | pylint | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 76.1% / 57.4% |
| ValueRTS | seaborn | 51 of 51 | 15 | 15 (15) | 0 (0) | 50 | 8.9% / 27.6% |
| ValueRTS | sphinx | 51 of 51 | 15 | 14 (14) | 0 (0) | 50 | 18.7% / 42.7% |
| ValueRTS | sqlalchemy | 56 of 56 | 15 | 14 (14) | 1 (1) | 50 | 51.0% / 48.1% |
| ValueRTS | sqlglot | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 58.3% / 52.2% |
| ValueRTS | sympy | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 1.4% / 13.3% |
| ValueRTS | xarray | 56 of 56 | 15 | 15 (15) | 0 (0) | 50 | 9.2% / 30.2% |
| testmon | dask | 58 of 58 | 15 | 15 (12) | 0 (1) | 50 | 60.2% / 46.2% |
| testmon | datasette | 55 of 55 | 15 | 14 (14) | 1 (1) | 50 | 71.0% / 56.6% |
| testmon | loguru | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 76.0% / 49.3% |
| testmon | pvlib | 55 of 55 | 12 | 11 (11) | 1 (1) | 50 | 0.4% / 12.3% |
| testmon | pygments | 57 of 57 | 15 | 7 (6) | 7 (8) | 50 | 4.6% / 10.6% |
| testmon | pylint | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 73.6% / 46.9% |
| testmon | seaborn | 51 of 51 | 15 | 15 (13) | 0 (2) | 50 | 7.8% / 30.8% |
| testmon | sphinx | 51 of 51 | 15 | 14 (12) | 0 (0) | 50 | 17.0% / 37.7% |
| testmon | sqlalchemy | 56 of 56 | 15 | 15 (13) | 0 (1) | 50 | 47.5% / 47.0% |
| testmon | sqlglot | 57 of 57 | 15 | 11 (11) | 3 (3) | 50 | 9.6% / 28.1% |
| testmon | sympy | 52 of 52 | 15 | 14 (12) | 1 (3) | 50 | 0.8% / 16.4% |
| testmon | xarray | 56 of 56 | 15 | 15 (12) | 0 (3) | 50 | 20.2% / 34.4% |
| traditional rule | dask | 58 of 58 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 83.9% |
| traditional rule | datasette | 55 of 55 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 75.8% |
| traditional rule | loguru | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 74.5% |
| traditional rule | pvlib | 55 of 55 | 12 | 12 (12) | 0 (0) | 50 | 2.1% / 35.2% |
| traditional rule | pygments | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 90.2% |
| traditional rule | pylint | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 80.0% |
| traditional rule | seaborn | 51 of 51 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 63.9% |
| traditional rule | sphinx | 51 of 51 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 80.4% |
| traditional rule | sqlalchemy | 56 of 56 | 15 | 14 (14) | 1 (1) | 50 | 100.0% / 87.8% |
| traditional rule | sqlglot | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 79.5% |
| traditional rule | sympy | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 31.3% / 49.5% |
| traditional rule | xarray | 56 of 56 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 61.4% |
| ValueRTS order-in-file | dask | 58 of 58 | 15 | 15 (15) | 0 (0) | 50 | 28.5% / 48.6% |
| ValueRTS order-in-file | datasette | 55 of 55 | 15 | 14 (14) | 0 (0) | 50 | 86.6% / 68.4% |
| ValueRTS order-in-file | loguru | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 48.2% / 49.7% |
| ValueRTS order-in-file | pvlib | 55 of 55 | 12 | 12 (12) | 0 (0) | 50 | 0.0% / 11.5% |
| ValueRTS order-in-file | pygments | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 3.3% / 29.5% |
| ValueRTS order-in-file | pylint | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 90.1% / 78.6% |
| ValueRTS order-in-file | seaborn | 51 of 51 | 15 | 15 (15) | 0 (0) | 50 | 27.1% / 35.9% |
| ValueRTS order-in-file | sphinx | 51 of 51 | 15 | 15 (15) | 0 (0) | 50 | 63.2% / 57.0% |
| ValueRTS order-in-file | sqlalchemy | 56 of 56 | 15 | 14 (14) | 1 (1) | 50 | 95.6% / 60.2% |
| ValueRTS order-in-file | sqlglot | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 79.6% / 63.4% |
| ValueRTS order-in-file | sympy | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 3.5% / 19.0% |
| ValueRTS order-in-file | xarray | 56 of 56 | 15 | 15 (15) | 0 (0) | 50 | 19.3% / 38.4% |
| pytest-impacted (default) | dask | 58 of 58 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 100.0% |
| pytest-impacted (default) | datasette | 55 of 55 | 15 | 15 (15) | 0 (0) | 50 | 94.5% / 92.1% |
| pytest-impacted (default) | loguru | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 81.7% / 83.8% |
| pytest-impacted (default) | pvlib | 2 of 55 | 2 | 2 (2) | 0 (0) | 2 | 100.0% / 100.0% |
| pytest-impacted (default) | pygments | 57 of 57 | 15 | 1 (1) | 14 (14) | 50 | 0.0% / 7.3% |
| pytest-impacted (default) | pylint | 52 of 52 | 15 | 5 (5) | 10 (10) | 50 | 1.0% / 43.4% |
| pytest-impacted (default) | seaborn | 51 of 51 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 98.0% |
| pytest-impacted (default) | sphinx | 51 of 51 | 15 | 14 (14) | 0 (0) | 50 | 100.0% / 90.6% |
| pytest-impacted (default) | sqlalchemy | 56 of 56 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 94.9% |
| pytest-impacted (default) | sqlglot | 57 of 57 | 15 | 8 (8) | 7 (7) | 50 | 100.0% / 72.0% |
| pytest-impacted (default) | sympy | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 99.3% / 91.7% |
| pytest-impacted (default) | xarray | 56 of 56 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 98.0% |
| pytest-impacted (no-dep-files) | dask | 58 of 58 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 100.0% |
| pytest-impacted (no-dep-files) | datasette | 55 of 55 | 15 | 15 (15) | 0 (0) | 50 | 94.3% / 90.4% |
| pytest-impacted (no-dep-files) | loguru | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 81.7% / 83.1% |
| pytest-impacted (no-dep-files) | pvlib | 2 of 55 | 2 | 2 (2) | 0 (0) | 2 | 100.0% / 100.0% |
| pytest-impacted (no-dep-files) | pygments | 57 of 57 | 15 | 1 (1) | 14 (14) | 50 | 0.0% / 7.3% |
| pytest-impacted (no-dep-files) | pylint | 52 of 52 | 15 | 4 (4) | 11 (11) | 50 | 0.0% / 41.4% |
| pytest-impacted (no-dep-files) | seaborn | 51 of 51 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 98.0% |
| pytest-impacted (no-dep-files) | sphinx | 51 of 51 | 15 | 14 (14) | 0 (0) | 50 | 100.0% / 88.6% |
| pytest-impacted (no-dep-files) | sqlalchemy | 56 of 56 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 94.9% |
| pytest-impacted (no-dep-files) | sqlglot | 57 of 57 | 15 | 8 (8) | 7 (7) | 50 | 100.0% / 72.0% |
| pytest-impacted (no-dep-files) | sympy | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 99.3% / 91.6% |
| pytest-impacted (no-dep-files) | xarray | 56 of 56 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 98.0% |
| EkstaP | dask | 15 of 58 | 5 | 5 (5) | 0 (0) | 15 | 100.0% / 100.0% |
| EkstaP | datasette | 55 of 55 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 100.0% |
| EkstaP | loguru | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 90.7% / 92.1% |
| EkstaP | pvlib | 55 of 55 | 12 | 11 (11) | 1 (1) | 50 | 50.0% / 50.0% |
| EkstaP | pygments | 57 of 57 | 15 | 1 (1) | 14 (14) | 50 | 0.0% / 7.0% |
| EkstaP | pylint | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 90.0% |
| EkstaP | seaborn | 51 of 51 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 86.1% |
| EkstaP | sphinx | 51 of 51 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 94.0% |
| EkstaP | sqlalchemy | 56 of 56 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 95.7% |
| EkstaP | sqlglot | 57 of 57 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 94.9% |
| EkstaP | sympy | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 88.2% |
| EkstaP | xarray | 56 of 56 | 15 | 15 (15) | 0 (0) | 50 | 100.0% / 94.0% |
| NameRTS (single-process) | dask | 5 of 58 | 0 | 0 (0) | 0 (0) | 5 | 82.0% / 70.0% |
| NameRTS (single-process) | datasette | 55 of 55 | 15 | 12 (12) | 1 (1) | 50 | 74.7% / 54.1% |
| NameRTS (single-process) | loguru | 0 of 57 | 0 | 0 (0) | 0 (0) | 0 | - / - |
| NameRTS (single-process) | pvlib | 55 of 55 | 12 | 10 (10) | 2 (2) | 50 | 0.0% / 5.8% |
| NameRTS (single-process) | pygments | 57 of 57 | 15 | 1 (1) | 14 (14) | 50 | 0.0% / 2.4% |
| NameRTS (single-process) | pylint | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 94.7% / 69.5% |
| NameRTS (single-process) | seaborn | 51 of 51 | 15 | 15 (15) | 0 (0) | 50 | 24.1% / 34.9% |
| NameRTS (single-process) | sphinx | 51 of 51 | 15 | 13 (13) | 1 (1) | 50 | 61.2% / 56.5% |
| NameRTS (single-process) | sqlalchemy | 56 of 56 | 15 | 12 (12) | 3 (3) | 50 | 2.3% / 41.6% |
| NameRTS (single-process) | sqlglot | 57 of 57 | 15 | 6 (6) | 8 (8) | 50 | 44.7% / 50.5% |
| NameRTS (single-process) | sympy | 52 of 52 | 15 | 15 (15) | 0 (0) | 50 | 5.3% / 33.9% |
| NameRTS (single-process) | xarray | 56 of 56 | 15 | 15 (15) | 0 (0) | 50 | 30.8% / 43.2% |

## Later-round files read

| file | rows | bytes (frozen prefix) | sha256 |
|---|---|---|---|
| results/b1c/dask/more.jsonl | 174 | 1937588 (1937588) | d89d5ad25434755d |
| results/b1c/dask/tools-nrek.jsonl | 58 | 553944 (553944) | f95c52b584e10a88 |
| results/b1c/datasette/more.jsonl | 328 | 1849087 (1849087) | 2226aace42664695 |
| results/b1c/datasette/tools-nrek.jsonl | 123 | 825279 (825279) | 69c9d76523f6a6aa |
| results/b1c/loguru/more.jsonl | 183 | 2108317 (2108317) | bdbc56e292257d4f |
| results/b1c/loguru/tools-nrek.jsonl | 61 | 501816 (501816) | ee440210dd99909b |
| results/b1c/pvlib/more.jsonl | 165 | 447111 (447111) | 145188a201119d2b |
| results/b1c/pvlib/tools-nrek.jsonl | 57 | 336871 (336871) | a0990cff6ea93a2c |
| results/b1c/pygments/more.jsonl | 171 | 401813 (401813) | 2711902de0e3fd2e |
| results/b1c/pygments/tools-nrek.jsonl | 57 | 353942 (353942) | 9837fa8749c0ab57 |
| results/b1c/pylint/more.jsonl | 276 | 1370172 (1370172) | f1a79907a3e8a6ae |
| results/b1c/pylint/tools-nrek.jsonl | 92 | 592247 (567097) | ab22d50b9e1db303 |
| results/b1c/seaborn/more.jsonl | 153 | 547069 (547069) | c4d829bd2ba793b1 |
| results/b1c/seaborn/tools-nrek.jsonl | 52 | 318412 (318412) | 980eadadb8eabf6d |
| results/b1c/sphinx/more.jsonl | 153 | 4963909 (4963909) | c8ecb8970a790e5b |
| results/b1c/sphinx/tools-nrek.jsonl | 54 | 332524 (332524) | 56c90e42bdf921aa |
| results/b1c/sqlalchemy/more.jsonl | 168 | 2802353 (2802353) | 8f6e285ea560ae3a |
| results/b1c/sqlalchemy/tools-nrek.jsonl | 61 | 466890 (None) | 31e5a745471525da |
| results/b1c/sqlglot/more.jsonl | 171 | 614489 (614489) | 6698f2835eda5dd3 |
| results/b1c/sqlglot/tools-nrek.jsonl | 59 | 353542 (353542) | 97419e9952609e5d |
| results/b1c/sympy/more.jsonl | 168 | 5894515 (5894515) | 28f1d1f0f951957a |
| results/b1c/sympy/tools-nrek.jsonl | 56 | 355726 (355726) | 6a375fc3031490a0 |
| results/b1c/xarray/more.jsonl | 168 | 928993 (928993) | 15a1068bf98e44ac |
| results/b1c/xarray/tools-nrek.jsonl | 56 | 349382 (85642) | e77910c0e6a1398f |
