# End-to-end time: selection plus the selected tests, against the universe (user, 2026-12-06)

Written 2026-12-06T03:31:12Z by `research/v2/end_to_end.py report` from the stored rows (no new runs); data: `results/end_to_end.json`.

## 1. What is computed

Per tool and per pair-scenario: **(selection_s + test_s) / universe_s**, in % (100% = the time of running every test). Cells: median / mean % over the pairs, and in brackets how many pairs exceed 100%.

- **test_s** (b1.score): the sum, over the tool's selected tests (in F plus the tests of edited test files, as scored), of each test's duration in **P's plain run**, as the outcomes plugin (`research/v2/plug/outcomes.py`) records it: the **call phase only**. A test's set-up and teardown are counted only when they fail.
- **It leaves out**:
  - pytest's start-up (interpreter, plugins, conftest imports);
  - collection;
  - every fixture set-up and teardown, per-test fixtures included. Module, class and session fixtures that the selected tests share with unselected ones are therefore not in it either;
  - the session's end.
- **universe_s**: the same sum over the universe. It leaves out the same things, so the ratio compares call-phase time with call-phase time. Section 2 measures what is left out.
- **selection_s**: the tool's selection call in the scenario, as recorded.
  - ValueRTS: warm, a second call with its cache in use. The **cold** line uses selection_cold_s, the first call after the change, which takes the new commit's import-time snapshot. That is what one run per change costs.
  - testmon, NameRTS, EkstaP and TDAD: their select step.
  - Set-up at P is left out for every tool: ValueRTS's and testmon's recordings, NameRTS's and EkstaP's set-up runs, and TDAD's index.
  - ValueRTS's traditional mode has no selection time of its own; its cells are test time only (†).
  - run all: 0, so 100% by definition.
- **Rows**:
  - B1: the v2.5.1 rows (the ValueRTS-only redo rows, or the project's own rows where it ran in full on v2.5.1). sympy has no v2.5.1 rows yet; its stored rows are shown but left out of the pooled line.
  - B1b: the v2.5.1 redo rows, scenario R.
  - Held-out: the rows so far.
  - A redo row's tool entry that was not re-scored is divided by the stored row's universe_s.
- **Provisional (\*)**: a pair whose time was taken on the side slice or beside other timed work (timing_unusable, timing_note, timing_note_beside).
  - In a redo row, ValueRTS's own times come from the redo row; every other tool's come from the stored row it was re-scored from.
  - **The 7 projects whose v2.5.1 selection times came from the side lane**: datasette, loguru, pvlib, pygments, pylint, seaborn, sqlglot.
  - For these, ValueRTS's selection time is taken from the main-slice TOOL_COST run when it exists: one cold call on one pair, its wall time including the step's process start and map load, applied to every pair.
  - Until then their ValueRTS cells are provisional.
  - Main-slice TOOL_COST so far: datasette: none; loguru: none; pvlib: none; pygments: none; pylint: none; seaborn: none; sqlglot: none.
  - Queued on the main slice: datasette and sqlglot (toolcost_main.sh). loguru, pvlib, pygments, pylint and seaborn completed TOOL_COST on the side lane, so no main-slice run of theirs is queued.

## B1

### Scenario S

| Project | Rows | ValueRTS | ValueRTS, cold selection | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|
| pvlib | 50 | 3.6 / 11.8* (2) | 19.9 / 21.7* (2) | 100.0 / 63.1† (0) | 5.7 / 22.3 (0) | 2.9 / 10.9 (1) | 101.7 / 93.8 (46) | 1.0 / 3.3 (0) | 100.0 / 100.0 (0) |
| pygments | 52 | 27.2 / 33.5* (3) | 144.7 / 141.0* (46) | 100.0 / 90.0† (0) | 20.5 / 21.0 (0) | 13.9 / 14.2 (0) | 10.0 / 12.3 (0) | 0.9 / 1.8 (0) | 100.0 / 100.0 (0) |
| loguru | 50 | 16.8 / 39.6* (10) | 18.0 / 40.3* (10) | 100.0 / 76.9† (0) | 83.0 / 57.9 (6) | 15.9 / 43.4 (6) | 96.2 / 73.1 (19) | 0.1 / 1.0 (0) | 100.0 / 100.0 (0) |
| datasette | 52 | 65.0 / 59.8* (13) | 68.9 / 64.5* (20) | 100.0 / 76.8† (0) | 100.6 / 100.1 (28) | 80.4 / 66.8 (1) | 101.4 / 99.4 (51) | 2.1 / 2.3 (0) | 100.0 / 100.0 (0) |
| sqlglot | 52 | 73.9 / 59.3* (15) | 99.0 / 77.3* (25) | 100.0 / 86.4† (0) | 50.7 / 56.4 (22) | 106.7 / 75.0 (31) | 102.6 / 99.0 (50) | 3.8 / 12.1 (0) | 100.0 / 100.0 (0) |
| pylint | 50 | 19.7 / 37.9* (6) | 24.5 / 42.2* (6) | 100.0 / 66.3† (0) | 41.2 / 40.0 (0) | 93.7 / 67.0 (11) | 101.5 / 93.6 (46) | 16.4 / 12.2 (0) | 100.0 / 100.0 (0) |
| seaborn | 50 | 12.5 / 30.0* (3) | 14.3 / 32.3* (3) | 100.0 / 64.5† (0) | 27.6 / 35.7 (0) | 30.8 / 39.9 (0) | 100.3 / 80.7 (36) | 0.6 / 2.9 (0) | 100.0 / 100.0 (0) |
| sympy (stored rows, no v2.5.1 yet; not pooled) | 50 | 5.7 / 24.7* (5) | 8.7 / 26.3* (5) | 100.0 / 74.7† (0) | 6.2 / 22.6 (0) | 54.7 / 51.8 (9) | 100.5 / 98.5 (49) | - | 100.0 / 100.0 (0) |
| sphinx | 50 | 24.6 / 42.4* (6) | 47.1 / 58.6* (10) | 100.0 / 90.5† (0) | 21.5 / 38.8 (5) | 68.1 / 73.4 (18) | 102.0 / 94.1 (46) | 2.8 / 2.5 (0) | 100.0 / 100.0 (0) |
| xarray | 24 | 32.6 / 41.4 (4) | 39.5 / 45.1 (6) | 100.0 / 75.4† (0) | 39.3 / 45.4 (3) | 63.2 / 57.0 (7) | 100.4 / 96.5 (23) | 1.0 / 1.9 (0) | 100.0 / 100.0 (0) |
| dask | 49 | 23.5 / 42.6* (11) | 23.5 / 43.8* (13) | 100.0 / 61.9*† (0) | 14.6 / 45.3* (7) | 72.6 / 57.2* (14) | 100.2 / 100.2* (49) | 0.9 / 1.9* (0) | 100.0 / 100.0 (0) |
| sqlalchemy | 18 | 4.1 / 28.3 (3) | 4.7 / 28.9 (3) | 100.0 / 74.5† (0) | 62.8 / 59.8 (5) | 2.7 / 29.5 (0) | 100.4 / 100.4 (3) | 1.3 / 8.1 (0) | 100.0 / 100.0 (0) |
| **pooled** | 497 | 24.9 / 39.4* (76) | 40.3 / 56.8* (144) | 100.0 / 75.3*† (0) | 27.8 / 47.0* (76) | 44.8 / 50.0* (89) | 101.0 / 83.5* (369) | 1.4 / 4.6* (0) | 100.0 / 100.0 (0) |

### Scenario F

| Project | Rows | ValueRTS | ValueRTS, cold selection | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|
| pvlib | 50 | 4.8 / 13.2* (2) | 5.2 / 13.5* (2) | 100.0 / 63.2† (0) | 8.9 / 25.2 (0) | 4.5 / 12.6 (1) | 102.0 / 94.1 (46) | 2.0 / 4.2 (0) | 100.0 / 100.0 (0) |
| pygments | 52 | 28.5 / 38.3* (7) | 30.1 / 39.4* (7) | 100.0 / 90.0† (0) | 19.2 / 21.2 (0) | 14.1 / 14.5 (0) | 10.3 / 12.0 (0) | 0.9 / 1.6 (0) | 100.0 / 100.0 (0) |
| loguru | 50 | 36.7 / 46.7* (12) | 36.7 / 46.7* (12) | 100.0 / 80.7† (0) | 87.9 / 70.4 (13) | 44.0 / 48.6 (7) | 96.4 / 88.8 (24) | 0.4 / 6.7 (0) | 100.0 / 100.0 (0) |
| datasette | 52 | 77.6 / 62.3* (14) | 77.8 / 62.4* (15) | 100.0 / 78.9† (0) | 102.0 / 100.4 (31) | 81.3 / 67.2 (1) | 101.4 / 101.5 (52) | 3.8 / 5.6 (0) | 100.0 / 100.0 (0) |
| sqlglot | 52 | 76.3 / 61.1* (15) | 76.6 / 61.4* (15) | 100.0 / 86.9† (0) | 75.6 / 58.7 (24) | 106.6 / 76.2 (31) | 102.7 / 99.2 (50) | 5.1 / 16.0 (0) | 100.0 / 100.0 (0) |
| pylint | 50 | 49.4 / 46.9* (6) | 49.5 / 47.0* (6) | 100.0 / 66.4† (0) | 45.7 / 41.4 (1) | 93.1 / 68.1 (10) | 101.5 / 95.5 (47) | 17.8 / 13.2 (0) | 100.0 / 100.0 (0) |
| seaborn | 50 | 25.8 / 34.6* (4) | 25.8 / 34.6* (4) | 100.0 / 65.8† (0) | 30.9 / 39.2 (2) | 31.4 / 41.1 (1) | 100.4 / 81.1 (36) | 13.9 / 18.9 (0) | 100.0 / 100.0 (0) |
| sympy (stored rows, no v2.5.1 yet; not pooled) | 50 | 5.7 / 25.0* (5) | 5.9 / 25.1* (5) | 100.0 / 74.8† (0) | 6.4 / 22.9 (0) | 55.0 / 51.9 (9) | 100.5 / 100.5 (50) | - | 100.0 / 100.0 (0) |
| sphinx | 50 | 24.9 / 44.9* (7) | 25.1 / 45.1* (7) | 100.0 / 92.9† (0) | 22.0 / 41.9 (7) | 69.0 / 76.1 (19) | 102.1 / 100.1 (49) | 4.2 / 4.3 (0) | 100.0 / 100.0 (0) |
| xarray | 24 | 33.0 / 43.3 (3) | 33.4 / 43.4 (4) | 100.0 / 76.9† (0) | 39.6 / 47.6 (4) | 63.2 / 58.5 (6) | 100.4 / 96.5 (23) | 3.0 / 8.9 (0) | 100.0 / 100.0 (0) |
| dask | 49 | 28.7 / 44.2* (11) | 28.7 / 44.2* (11) | 100.0 / 63.4*† (0) | 49.6 / 49.2* (8) | 72.7 / 58.4* (14) | 100.2 / 100.2* (49) | 1.6 / 4.5* (0) | 100.0 / 100.0 (0) |
| sqlalchemy | 18 | 4.0 / 28.3 (3) | 4.4 / 28.4 (3) | 100.0 / 74.6† (0) | 64.0 / 60.7 (5) | 3.0 / 29.6 (0) | 100.4 / 100.5 (3) | 1.6 / 8.8 (0) | 100.0 / 100.0 (0) |
| **pooled** | 497 | 28.5 / 43.1* (84) | 29.2 / 43.4* (86) | 100.0 / 76.5*† (0) | 36.8 / 50.2* (95) | 47.5 / 51.6* (90) | 101.0 / 86.2* (379) | 2.8 / 8.6* (0) | 100.0 / 100.0 (0) |

Pairs over 100% (pooled): S ValueRTS 76 of 497; S ValueRTS, cold selection 144 of 497; S ValueRTS traditional mode 0 of 497; S testmon 76 of 497; S NameRTS 89 of 481; S EkstaP 369 of 482; S TDAD 0 of 470; F ValueRTS 84 of 497; F ValueRTS, cold selection 86 of 497; F ValueRTS traditional mode 0 of 497; F testmon 95 of 497; F NameRTS 90 of 481; F EkstaP 379 of 482; F TDAD 0 of 470.

## B1b

### Scenario R

| Project | Rows | ValueRTS | ValueRTS, cold selection | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|
| mwaskom__seaborn | 21 | 3.9 / 7.6* (0) | 4.1 / 8.4* (0) | 4.1 / 21.5† (0) | 5.3 / 9.3 (0) | 6.8 / 18.1 (0) | 99.5 / 73.7 (5) | 0.2 / 1.2 (0) | 100.0 / 100.0 (0) |
| pallets__flask | 10 | 140.3 / 156.6* (5) | 397.1 / 570.0* (5) | 87.9 / 85.0† (0) | 282.4 / 313.3 (9) | 259.2 / 355.9 (10) | 313.8 / 368.4 (10) | 15.3 / 14.4 (0) | 100.0 / 100.0 (0) |
| pydata__xarray | 107 | 19.1 / 40.3* (23) | 63.2 / 67.5* (43) | 100.0 / 58.3† (0) | 66.8 / 70.0 (37) | - | - | 6.1 / 8.5 (0) | 100.0 / 100.0 (0) |
| pylint-dev__pylint | 40 | 104.3 / 91.2* (27) | 221.1 / 171.6* (28) | 100.0 / 87.1† (0) | 84.4 / 61.0 (2) | 96.4 / 76.5 (2) | 102.6 / 103.1 (10) | 2.1 / 2.8 (0) | 100.0 / 100.0 (0) |
| pytest-dev__pytest | 1 | 100.3 / 100.3* (1) | 100.3 / 100.3* (1) | 100.0 / 100.0*† (0) | - | - | 82.0 / 82.0* (0) | 2.5 / 2.5* (0) | 100.0 / 100.0 (0) |
| sphinx-doc__sphinx | 85 | 36.7 / 47.0* (2) | 58.1 / 61.2* (15) | 95.9 / 67.1† (0) | 53.2 / 62.6 (25) | 70.8 / 61.2 (3) | 102.3 / 102.4 (47) | 6.5 / 7.0 (0) | 100.0 / 100.0 (0) |
| **pooled** | 264 | 35.1 / 52.2* (58) | 70.8 / 95.7* (92) | 100.0 / 63.7*† (0) | 61.1 / 70.9 (73) | 70.3 / 86.2 (15) | 102.1 / 125.3* (72) | 5.0 / 6.8* (0) | 100.0 / 100.0 (0) |

Pairs over 100% (pooled): R ValueRTS 58 of 264; R ValueRTS, cold selection 92 of 264; R ValueRTS traditional mode 0 of 264; R testmon 73 of 262; R NameRTS 15 of 88; R EkstaP 72 of 89; R TDAD 0 of 264.

## held-out

### Scenario S

| Project | Rows | ValueRTS | ValueRTS, cold selection | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|
| networkx | 50 | 0.7 / 4.2* (0) | 0.9 / 6.7* (0) | 0.0 / 22.5*† (0) | 3.0 / 8.5* (2) | 5.4 / 7.4* (1) | 4.1 / 25.5* (11) | 0.3 / 1.0* (0) | 100.0 / 100.0 (0) |
| **pooled** | 50 | 0.7 / 4.2* (0) | 0.9 / 6.7* (0) | 0.0 / 22.5*† (0) | 3.0 / 8.5* (2) | 5.4 / 7.4* (1) | 4.1 / 25.5* (11) | 0.3 / 1.0* (0) | 100.0 / 100.0 (0) |

### Scenario F

| Project | Rows | ValueRTS | ValueRTS, cold selection | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|
| networkx | 50 | 0.9 / 6.5* (1) | 0.8 / 6.7* (1) | 0.0 / 24.7*† (0) | 3.0 / 10.8* (3) | 5.6 / 8.2* (1) | 4.7 / 28.0* (12) | 0.3 / 1.5* (0) | 100.0 / 100.0 (0) |
| **pooled** | 50 | 0.9 / 6.5* (1) | 0.8 / 6.7* (1) | 0.0 / 24.7*† (0) | 3.0 / 10.8* (3) | 5.6 / 8.2* (1) | 4.7 / 28.0* (12) | 0.3 / 1.5* (0) | 100.0 / 100.0 (0) |

Pairs over 100% (pooled): S ValueRTS 0 of 50; S ValueRTS, cold selection 0 of 50; S ValueRTS traditional mode 0 of 50; S testmon 2 of 50; S NameRTS 1 of 50; S EkstaP 11 of 50; S TDAD 0 of 50; F ValueRTS 1 of 50; F ValueRTS, cold selection 1 of 50; F ValueRTS traditional mode 0 of 50; F testmon 3 of 50; F NameRTS 1 of 50; F EkstaP 12 of 50; F TDAD 0 of 50.

## 2. What test time leaves out, measured

Not measured yet: queued on the main slice (`~/proviso-logs/bin/e2e_main.sh`, after NameRTS's isolation work in the held-out step), 3 pairs per B1 project with v2.5.1 rows.

