# End-to-end time: selection plus the selected tests, against the universe (user, 2026-12-06)

Written 2026-12-06T03:40:48Z by `research/v2/end_to_end.py report` from the stored rows; data: `results/end_to_end.json`; gap run: `results/end_to_end_gap.json`.

## 1. What is computed

Per tool and per pair-scenario: **(selection_s + test_s) / universe_s**, in % (100% = the time of running every test). Cells: median / mean % over the pairs, and in brackets how many pairs exceed 100%.

- **test_s** (b1.score): the sum, over the tool's selected tests (in F plus the tests of edited test files, as scored), of each test's duration in **P's plain run**, as the outcomes plugin (`research/v2/plug/outcomes.py`) records it: the **call phase only**. A test's set-up and teardown are counted only when they fail.
- **It leaves out**:
  - pytest's start-up (interpreter, plugins, conftest imports);
  - collection;
  - every fixture set-up and teardown, per-test fixtures included. Module, class and session fixtures that the selected tests share with unselected ones are therefore not in it either;
  - the session's end.
- **universe_s**: the same sum over the universe. It leaves out the same things, so the ratio compares call-phase time with call-phase time. Section 4 measures the real wall times.
- **selection_s**: the tool's selection call in the scenario, as recorded. Set-up at P is left out for every tool: ValueRTS's and testmon's recordings, NameRTS's and EkstaP's set-up runs, and TDAD's index.
- **ValueRTS three ways** (section 2 explains the parts):
  - **warm**: selection_s, a second call on the same change with every per-base cache built;
  - **cold per change**: the cold call without its per-base part. From stored rows: per-base part a = cold - warm of the pair's first scenario (S; B1b: R). Per change = cold - a there (= warm), and F's cold in F;
  - **cold incl. base**: the cold call with the per-base part: cold in S and R, F's cold + a in F.
- **testmon, NameRTS, EkstaP, TDAD: no per-base part inside their selection time**, so one way each.
  - testmon's select is a `pytest --co --testmon` run against the database recorded at P: start-up, collection and its fingerprint check, the same on every change.
  - NameRTS's and EkstaP's select restores the caches of their set-up at P and computes the changed names; their per-base cost is the set-up itself, left out above.
  - TDAD's select queries the index built at P.
- ValueRTS's traditional mode has no selection time of its own; its cells are test time only (†). run all: 0, so 100% by definition.
- **Rows**:
  - B1: the v2.5.1 rows (the ValueRTS-only redo rows, or the project's own rows where it ran in full on v2.5.1). sympy has no v2.5.1 rows yet; its stored rows are shown but left out of the pooled line.
  - B1b: the v2.5.1 redo rows, scenario R.
  - Held-out: the rows so far.
  - A redo row's tool entry that was not re-scored is divided by the stored row's universe_s.
- **Provisional (\*)**: a pair whose time was taken on the side slice or beside other timed work (timing_unusable, timing_note, timing_note_beside).
  - In a redo row, ValueRTS's own times come from the redo row; every other tool's come from the stored row it was re-scored from.
  - **The 7 projects whose v2.5.1 selection times came from the side lane**: datasette, loguru, pvlib, pygments, pylint, seaborn, sqlglot. Their ValueRTS selection times are replaced:
    - loguru, pvlib, pygments, pylint, seaborn (user, 2026-12-06): by the gap run's main-slice measurement, the median of its 3 pairs, for each of the three ways, applied to every pair (‡, "3 pairs"). So far: loguru: not measured yet; pvlib: not measured yet; pygments: not measured yet; pylint: not measured yet; seaborn: not measured yet.
    - datasette, sqlglot: cold incl. base only, by the main-slice TOOL_COST run (one cold call on one pair, its wall time including the step's process start and map load; §). So far: datasette: none; sqlglot: none. Their warm and per-change cells stay provisional.
    - Until replaced, the cells are provisional.

## 1a. B1

### B1, scenario S

| Project | Rows | ValueRTS, warm | ValueRTS, cold per change | ValueRTS, cold incl. base | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|---|
| pvlib | 50 | 3.6 / 11.8* (2) | 3.6 / 11.8* (2) | 19.9 / 21.7* (2) | 100.0 / 63.1† (0) | 5.7 / 22.3 (0) | 2.9 / 10.9 (1) | 101.7 / 93.8 (46) | 1.0 / 3.3 (0) | 100.0 / 100.0 (0) |
| pygments | 52 | 27.2 / 33.5* (3) | 27.2 / 33.5* (3) | 144.7 / 141.0* (46) | 100.0 / 90.0† (0) | 20.5 / 21.0 (0) | 13.9 / 14.2 (0) | 10.0 / 12.3 (0) | 0.9 / 1.8 (0) | 100.0 / 100.0 (0) |
| loguru | 50 | 16.8 / 39.6* (10) | 16.8 / 39.6* (10) | 18.0 / 40.3* (10) | 100.0 / 76.9† (0) | 83.0 / 57.9 (6) | 15.9 / 43.4 (6) | 96.2 / 73.1 (19) | 0.1 / 1.0 (0) | 100.0 / 100.0 (0) |
| datasette | 52 | 65.0 / 59.8* (13) | 64.9 / 59.8* (13) | 68.9 / 64.5* (20) | 100.0 / 76.8† (0) | 100.6 / 100.1 (28) | 80.4 / 66.8 (1) | 101.4 / 99.4 (51) | 2.1 / 2.3 (0) | 100.0 / 100.0 (0) |
| sqlglot | 52 | 73.9 / 59.3* (15) | 73.9 / 59.3* (15) | 99.0 / 77.3* (25) | 100.0 / 86.4† (0) | 50.7 / 56.4 (22) | 106.7 / 75.0 (31) | 102.6 / 99.0 (50) | 3.8 / 12.1 (0) | 100.0 / 100.0 (0) |
| pylint | 50 | 19.7 / 37.9* (6) | 19.7 / 37.9* (6) | 24.5 / 42.2* (6) | 100.0 / 66.3† (0) | 41.2 / 40.0 (0) | 93.7 / 67.0 (11) | 101.5 / 93.6 (46) | 16.4 / 12.2 (0) | 100.0 / 100.0 (0) |
| seaborn | 50 | 12.5 / 30.0* (3) | 12.5 / 29.9* (3) | 14.3 / 32.3* (3) | 100.0 / 64.5† (0) | 27.6 / 35.7 (0) | 30.8 / 39.9 (0) | 100.3 / 80.7 (36) | 0.6 / 2.9 (0) | 100.0 / 100.0 (0) |
| sympy (stored rows, no v2.5.1 yet; not pooled) | 50 | 5.7 / 24.7* (5) | 5.7 / 24.7* (5) | 8.7 / 26.3* (5) | 100.0 / 74.7† (0) | 6.2 / 22.6 (0) | 54.7 / 51.8 (9) | 100.5 / 98.5 (49) | - | 100.0 / 100.0 (0) |
| sphinx | 50 | 24.6 / 42.4* (6) | 24.6 / 42.4* (6) | 47.1 / 58.6* (10) | 100.0 / 90.5† (0) | 21.5 / 38.8 (5) | 68.1 / 73.4 (18) | 102.0 / 94.1 (46) | 2.8 / 2.5 (0) | 100.0 / 100.0 (0) |
| xarray | 24 | 32.6 / 41.4 (4) | 32.6 / 41.3 (4) | 39.5 / 45.1 (6) | 100.0 / 75.4† (0) | 39.3 / 45.4 (3) | 63.2 / 57.0 (7) | 100.4 / 96.5 (23) | 1.0 / 1.9 (0) | 100.0 / 100.0 (0) |
| dask | 49 | 23.5 / 42.6* (11) | 23.5 / 42.6* (11) | 23.5 / 43.8* (13) | 100.0 / 61.9*† (0) | 14.6 / 45.3* (7) | 72.6 / 57.2* (14) | 100.2 / 100.2* (49) | 0.9 / 1.9* (0) | 100.0 / 100.0 (0) |
| sqlalchemy | 18 | 4.1 / 28.3 (3) | 4.1 / 28.3 (3) | 4.7 / 28.9 (3) | 100.0 / 74.5† (0) | 62.8 / 59.8 (5) | 2.7 / 29.5 (0) | 100.4 / 100.4 (3) | 1.3 / 8.1 (0) | 100.0 / 100.0 (0) |
| **pooled** | 497 | 24.9 / 39.4* (76) | 24.9 / 39.4* (76) | 40.3 / 56.8* (144) | 100.0 / 75.3*† (0) | 27.8 / 47.0* (76) | 44.8 / 50.0* (89) | 101.0 / 83.5* (369) | 1.4 / 4.6* (0) | 100.0 / 100.0 (0) |

### B1, scenario F

| Project | Rows | ValueRTS, warm | ValueRTS, cold per change | ValueRTS, cold incl. base | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|---|
| pvlib | 50 | 4.8 / 13.2* (2) | 5.2 / 13.5* (2) | 20.5 / 23.4* (2) | 100.0 / 63.2† (0) | 8.9 / 25.2 (0) | 4.5 / 12.6 (1) | 102.0 / 94.1 (46) | 2.0 / 4.2 (0) | 100.0 / 100.0 (0) |
| pygments | 52 | 28.5 / 38.3* (7) | 30.1 / 39.4* (7) | 147.4 / 146.9* (46) | 100.0 / 90.0† (0) | 19.2 / 21.2 (0) | 14.1 / 14.5 (0) | 10.3 / 12.0 (0) | 0.9 / 1.6 (0) | 100.0 / 100.0 (0) |
| loguru | 50 | 36.7 / 46.7* (12) | 36.7 / 46.7* (12) | 38.0 / 47.5* (12) | 100.0 / 80.7† (0) | 87.9 / 70.4 (13) | 44.0 / 48.6 (7) | 96.4 / 88.8 (24) | 0.4 / 6.7 (0) | 100.0 / 100.0 (0) |
| datasette | 52 | 77.6 / 62.3* (14) | 77.8 / 62.4* (15) | 80.6 / 67.1* (21) | 100.0 / 78.9† (0) | 102.0 / 100.4 (31) | 81.3 / 67.2 (1) | 101.4 / 101.5 (52) | 3.8 / 5.6 (0) | 100.0 / 100.0 (0) |
| sqlglot | 52 | 76.3 / 61.1* (15) | 76.6 / 61.4* (15) | 100.4 / 79.5* (27) | 100.0 / 86.9† (0) | 75.6 / 58.7 (24) | 106.6 / 76.2 (31) | 102.7 / 99.2 (50) | 5.1 / 16.0 (0) | 100.0 / 100.0 (0) |
| pylint | 50 | 49.4 / 46.9* (6) | 49.5 / 47.0* (6) | 49.5 / 51.3* (6) | 100.0 / 66.4† (0) | 45.7 / 41.4 (1) | 93.1 / 68.1 (10) | 101.5 / 95.5 (47) | 17.8 / 13.2 (0) | 100.0 / 100.0 (0) |
| seaborn | 50 | 25.8 / 34.6* (4) | 25.8 / 34.6* (4) | 28.3 / 36.9* (4) | 100.0 / 65.8† (0) | 30.9 / 39.2 (2) | 31.4 / 41.1 (1) | 100.4 / 81.1 (36) | 13.9 / 18.9 (0) | 100.0 / 100.0 (0) |
| sympy (stored rows, no v2.5.1 yet; not pooled) | 50 | 5.7 / 25.0* (5) | 5.9 / 25.1* (5) | 8.9 / 26.7* (5) | 100.0 / 74.8† (0) | 6.4 / 22.9 (0) | 55.0 / 51.9 (9) | 100.5 / 100.5 (50) | - | 100.0 / 100.0 (0) |
| sphinx | 50 | 24.9 / 44.9* (7) | 25.1 / 45.1* (7) | 48.5 / 61.4* (11) | 100.0 / 92.9† (0) | 22.0 / 41.9 (7) | 69.0 / 76.1 (19) | 102.1 / 100.1 (49) | 4.2 / 4.3 (0) | 100.0 / 100.0 (0) |
| xarray | 24 | 33.0 / 43.3 (3) | 33.4 / 43.4 (4) | 40.3 / 47.1 (6) | 100.0 / 76.9† (0) | 39.6 / 47.6 (4) | 63.2 / 58.5 (6) | 100.4 / 96.5 (23) | 3.0 / 8.9 (0) | 100.0 / 100.0 (0) |
| dask | 49 | 28.7 / 44.2* (11) | 28.7 / 44.2* (11) | 31.3 / 45.5* (13) | 100.0 / 63.4*† (0) | 49.6 / 49.2* (8) | 72.7 / 58.4* (14) | 100.2 / 100.2* (49) | 1.6 / 4.5* (0) | 100.0 / 100.0 (0) |
| sqlalchemy | 18 | 4.0 / 28.3 (3) | 4.4 / 28.4 (3) | 4.7 / 29.0 (3) | 100.0 / 74.6† (0) | 64.0 / 60.7 (5) | 3.0 / 29.6 (0) | 100.4 / 100.5 (3) | 1.6 / 8.8 (0) | 100.0 / 100.0 (0) |
| **pooled** | 497 | 28.5 / 43.1* (84) | 29.2 / 43.4* (86) | 46.1 / 60.7* (151) | 100.0 / 76.5*† (0) | 36.8 / 50.2* (95) | 47.5 / 51.6* (90) | 101.0 / 86.2* (379) | 2.8 / 8.6* (0) | 100.0 / 100.0 (0) |

Pairs over 100% (pooled): S ValueRTS, warm 76 of 497; S ValueRTS, cold per change 76 of 497; S ValueRTS, cold incl. base 144 of 497; S ValueRTS traditional mode 0 of 497; S testmon 76 of 497; S NameRTS 89 of 481; S EkstaP 369 of 482; S TDAD 0 of 470; F ValueRTS, warm 84 of 497; F ValueRTS, cold per change 86 of 497; F ValueRTS, cold incl. base 151 of 497; F ValueRTS traditional mode 0 of 497; F testmon 95 of 497; F NameRTS 90 of 481; F EkstaP 379 of 482; F TDAD 0 of 470.

## 1b. B1b

### B1b, scenario R

| Project | Rows | ValueRTS, warm | ValueRTS, cold per change | ValueRTS, cold incl. base | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|---|
| mwaskom__seaborn | 21 | 3.9 / 7.6* (0) | 3.9 / 7.6* (0) | 4.1 / 8.4* (0) | 4.1 / 21.5† (0) | 5.3 / 9.3 (0) | 6.8 / 18.1 (0) | 99.5 / 73.7 (5) | 0.2 / 1.2 (0) | 100.0 / 100.0 (0) |
| pallets__flask | 10 | 140.3 / 156.6* (5) | 140.3 / 156.6* (5) | 397.1 / 570.0* (5) | 87.9 / 85.0† (0) | 282.4 / 313.3 (9) | 259.2 / 355.9 (10) | 313.8 / 368.4 (10) | 15.3 / 14.4 (0) | 100.0 / 100.0 (0) |
| pydata__xarray | 107 | 19.1 / 40.3* (23) | 19.1 / 40.2* (23) | 63.2 / 67.5* (43) | 100.0 / 58.3† (0) | 66.8 / 70.0 (37) | - | - | 6.1 / 8.5 (0) | 100.0 / 100.0 (0) |
| pylint-dev__pylint | 40 | 104.3 / 91.2* (27) | 104.3 / 91.2* (27) | 221.1 / 171.6* (28) | 100.0 / 87.1† (0) | 84.4 / 61.0 (2) | 96.4 / 76.5 (2) | 102.6 / 103.1 (10) | 2.1 / 2.8 (0) | 100.0 / 100.0 (0) |
| pytest-dev__pytest | 1 | 100.3 / 100.3* (1) | 100.3 / 100.3* (1) | 100.3 / 100.3* (1) | 100.0 / 100.0*† (0) | - | - | 82.0 / 82.0* (0) | 2.5 / 2.5* (0) | 100.0 / 100.0 (0) |
| sphinx-doc__sphinx | 85 | 36.7 / 47.0* (2) | 36.7 / 46.9* (2) | 58.1 / 61.2* (15) | 95.9 / 67.1† (0) | 53.2 / 62.6 (25) | 70.8 / 61.2 (3) | 102.3 / 102.4 (47) | 6.5 / 7.0 (0) | 100.0 / 100.0 (0) |
| **pooled** | 264 | 35.1 / 52.2* (58) | 35.1 / 52.1* (58) | 70.8 / 95.7* (92) | 100.0 / 63.7*† (0) | 61.1 / 70.9 (73) | 70.3 / 86.2 (15) | 102.1 / 125.3* (72) | 5.0 / 6.8* (0) | 100.0 / 100.0 (0) |

Pairs over 100% (pooled): R ValueRTS, warm 58 of 264; R ValueRTS, cold per change 58 of 264; R ValueRTS, cold incl. base 92 of 264; R ValueRTS traditional mode 0 of 264; R testmon 73 of 262; R NameRTS 15 of 88; R EkstaP 72 of 89; R TDAD 0 of 264.

## 1c. held-out

### held-out, scenario S

| Project | Rows | ValueRTS, warm | ValueRTS, cold per change | ValueRTS, cold incl. base | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|---|
| networkx | 50 | 0.7 / 4.2* (0) | 0.6 / 4.2* (0) | 0.9 / 6.7* (0) | 0.0 / 22.5*† (0) | 3.0 / 8.5* (2) | 5.4 / 7.4* (1) | 4.1 / 25.5* (11) | 0.3 / 1.0* (0) | 100.0 / 100.0 (0) |
| **pooled** | 50 | 0.7 / 4.2* (0) | 0.6 / 4.2* (0) | 0.9 / 6.7* (0) | 0.0 / 22.5*† (0) | 3.0 / 8.5* (2) | 5.4 / 7.4* (1) | 4.1 / 25.5* (11) | 0.3 / 1.0* (0) | 100.0 / 100.0 (0) |

### held-out, scenario F

| Project | Rows | ValueRTS, warm | ValueRTS, cold per change | ValueRTS, cold incl. base | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|---|
| networkx | 50 | 0.9 / 6.5* (1) | 0.8 / 6.7* (1) | 1.1 / 9.2* (1) | 0.0 / 24.7*† (0) | 3.0 / 10.8* (3) | 5.6 / 8.2* (1) | 4.7 / 28.0* (12) | 0.3 / 1.5* (0) | 100.0 / 100.0 (0) |
| **pooled** | 50 | 0.9 / 6.5* (1) | 0.8 / 6.7* (1) | 1.1 / 9.2* (1) | 0.0 / 24.7*† (0) | 3.0 / 10.8* (3) | 5.6 / 8.2* (1) | 4.7 / 28.0* (12) | 0.3 / 1.5* (0) | 100.0 / 100.0 (0) |

Pairs over 100% (pooled): S ValueRTS, warm 0 of 50; S ValueRTS, cold per change 0 of 50; S ValueRTS, cold incl. base 0 of 50; S ValueRTS traditional mode 0 of 50; S testmon 2 of 50; S NameRTS 1 of 50; S EkstaP 11 of 50; S TDAD 0 of 50; F ValueRTS, warm 1 of 50; F ValueRTS, cold per change 1 of 50; F ValueRTS, cold incl. base 1 of 50; F ValueRTS traditional mode 0 of 50; F testmon 3 of 50; F NameRTS 1 of 50; F EkstaP 12 of 50; F TDAD 0 of 50.

## 2. ValueRTS's cold selection, split into its parts

What a selection call does (src/dc_engine/impact.py, importstate.py; v2.5.1):

- **(a) Per base commit**, cached in the repository's `.dc-engine/` and keyed on the base commit:
  - the base snapshot (`importstate.base_snapshot`: the parent's import-time state, exported to a temporary directory and sampled several times);
  - the import-only pass at the base (`import_funcs_of`), when only function bodies changed;
  - the analyses of the base sources (`_head_cached`: the name index and the lookup patterns).
  - The recording does not take the base snapshot: the first selection after a new base does.
- **(b) Per change**: the changed tree's snapshot (`importstate.snapshot`). It is never cached, so every selection call takes it again, the warm one included. It is taken only when the change touches import-time state (module-level edits, or an edited function that runs at import).
- **(c) Per change**: reading the per-base caches, the index lookups and the selection itself.

**Why cold and warm differ a lot in S and hardly in F.** The harness runs S first, on a fresh `.dc-engine` (the ValueRTS-only redo removes it before each pair; in the B1 runs the cached base is the previous pair's). S's cold call therefore pays (a). F runs next, on the same base, after `to_parent`, whose clean keeps `.dc-engine`. Its cold call finds (a) cached and pays only (b) + (c), like a warm call. So **yes: the base snapshot and the other per-base work are charged to S because S runs first.** S's cold - warm is the per-base part, and F's cold is close to F's warm.

**What a user pays.**
- On every change: (b) + (c), plus starting ValueRTS and loading the map (the harness loads the map once per pair, outside the timed call; the gap run times the load apart).
- Once per base commit: (a). In an agent session that is once per session; in CI, once per base commit.
- So the warm call is a fair per-change cost, except that it runs in a process that already holds what the cold call loaded: in-process caches (file names, parsed sources) are warm. The gap run measures (b) and (c) inside the cold call itself.

### From the stored rows: medians in seconds

Per-base part = cold - warm in the first scenario (S; B1b: R). F's cold - warm is what is left once (a) is cached. Projects marked side: their ValueRTS times were taken on the side slice (1 CPU, nice 19), so they are slow and provisional.

| Set | Project | S cold | S warm | **S cold - warm (per-base part)** | F cold | F warm | F cold - warm |
|---|---|---|---|---|---|---|---|
| B1 | pvlib (side: 50 of 50 rows) | 9.22 | 1.38 | **7.77** | 1.54 | 1.35 | 0.05 |
| B1 | pygments (side: 52 of 52 rows) | 18.8 | 3.38 | **15.36** | 3.41 | 3.29 | 0.14 |
| B1 | loguru (side: 50 of 50 rows) | 0.95 | 0.25 | **0.75** | 0.27 | 0.27 | 0.01 |
| B1 | datasette (side: 52 of 52 rows) | 7.58 | 1.44 | **5.49** | 1.48 | 1.36 | 0.05 |
| B1 | sqlglot (side: 52 of 52 rows) | 17.34 | 2.41 | **14.83** | 2.87 | 2.5 | 0.09 |
| B1 | pylint (side: 50 of 50 rows) | 0.49 | 0.51 | **0.01** | 0.53 | 0.49 | 0.01 |
| B1 | seaborn (side: 50 of 50 rows) | 6.19 | 1.22 | **5.0** | 1.08 | 1.19 | 0.01 |
| B1 | sympy (side: 2 of 50 rows) | 17.03 | 4.57 | **13.06** | 4.68 | 4.58 | 0.02 |
| B1 | sphinx (side: 28 of 50 rows) | 14.02 | 2.01 | **10.85** | 2.28 | 2.06 | 0.03 |
| B1 | xarray | 22.66 | 2.11 | **20.8** | 2.02 | 2.24 | 0.02 |
| B1 | dask | 1.56 | 1.54 | **0.04** | 2.07 | 2.0 | 0.03 |
| B1 | sqlalchemy | 9.12 | 2.92 | **4.67** | 3.18 | 3.1 | 0.1 |
| B1b | mwaskom__seaborn (side: 21 of 21 rows) (R) | 0.21 | 0.24 | **0.0** | - | - | - |
| B1b | pallets__flask (side: 10 of 10 rows) (R) | 1.03 | 0.17 | **0.79** | - | - | - |
| B1b | pydata__xarray (side: 107 of 107 rows) (R) | 1.01 | 0.99 | **0.03** | - | - | - |
| B1b | pylint-dev__pylint (side: 40 of 40 rows) (R) | 43.31 | 1.89 | **41.36** | - | - | - |
| B1b | pytest-dev__pytest (side: 1 of 1 rows) (R) | 0.4 | 0.39 | **0.01** | - | - | - |
| B1b | sphinx-doc__sphinx (side: 85 of 85 rows) (R) | 0.55 | 0.61 | **0.21** | - | - | - |
| held-out | networkx | 0.42 | 0.31 | **0.12** | 0.34 | 0.39 | -0.02 |

### From the gap run (main slice, scenario S): medians over each project's measured pairs, seconds

Not measured yet (queued: `e2e_main.sh`).

## 3. ValueRTS three ways: see the three ValueRTS columns of section 1

Warm, cold per change and cold incl. base are the first three columns of each table above. On the gap run's pairs they are also given with real wall times (section 4).

## 4. Real wall time against the call-phase ratio (gap run)

Not measured yet: queued on the main slice (`~/proviso-logs/bin/e2e_main.sh`, after NameRTS's isolation work in the held-out step), 3 pairs per B1 project with v2.5.1 rows (sympy has none yet). It runs pytest on the whole suite and on each tool's selected tests, each timed from process start to exit.

