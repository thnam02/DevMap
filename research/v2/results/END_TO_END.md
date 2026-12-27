# End-to-end time: selection plus the selected tests, against the universe (user, 2026-12-06)

Written 2026-12-15T13:12:05Z by `research/v2/end_to_end.py report` from the stored rows; data: `results/end_to_end.json`; gap run: `results/end_to_end_gap.json`.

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
    - loguru, pvlib, pygments, pylint, seaborn (user, 2026-12-06): by the gap run's main-slice measurement, the median of its 3 pairs, for each of the three ways, applied to every pair (‡, "3 pairs"). So far: loguru: warm 0.19 s, per change 0.21 s, incl. base 0.23 s (3 pairs); pvlib: warm 0.08 s, per change 0.08 s, incl. base 0.95 s (3 pairs); pygments: warm 2.8 s, per change 2.8 s, incl. base 11.12 s (3 pairs); pylint: warm 0.85 s, per change 1.03 s, incl. base 5.43 s (3 pairs); seaborn: warm 2.08 s, per change 2.24 s, incl. base 9.45 s (3 pairs).
    - datasette, sqlglot: cold incl. base only, by the main-slice TOOL_COST run (one cold call on one pair, its wall time including the step's process start and map load; §). So far: datasette: 0.5 s (a8e13cc489b4); sqlglot: 15.6 s (7f1cf60c8848). Their warm and per-change cells stay provisional.
    - Until replaced, the cells are provisional.

## 1a. B1

### B1, scenario S

| Project | Rows | ValueRTS, warm | ValueRTS, cold per change | ValueRTS, cold incl. base | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|---|
| pvlib | 50 | 0.4 / 9.4‡ (2) | 0.4 / 9.4‡ (2) | 2.3 / 11.2‡ (2) | 100.0 / 63.1† (0) | 5.7 / 22.3 (0) | 2.9 / 10.9 (1) | 101.7 / 93.8 (46) | 1.0 / 3.3 (0) | 100.0 / 100.0 (0) |
| pygments | 52 | 24.6 / 31.9‡ (3) | 24.6 / 31.9‡ (3) | 90.5 / 95.5‡ (16) | 100.0 / 90.0† (0) | 20.5 / 21.0 (0) | 13.9 / 14.2 (0) | 10.0 / 12.3 (0) | 0.9 / 1.8 (0) | 100.0 / 100.0 (0) |
| loguru | 50 | 16.4 / 39.4‡ (10) | 16.4 / 39.4‡ (10) | 16.5 / 39.4‡ (10) | 100.0 / 76.9† (0) | 83.0 / 57.9 (6) | 15.9 / 43.4 (6) | 96.2 / 73.1 (19) | 0.1 / 1.0 (0) | 100.0 / 100.0 (0) |
| datasette | 52 | 65.0 / 59.8* (13) | 64.9 / 59.8* (13) | 64.2 / 58.7§ (8) | 100.0 / 76.8† (0) | 100.6 / 100.1 (28) | 80.4 / 66.8 (1) | 101.4 / 99.4 (51) | 2.1 / 2.3 (0) | 100.0 / 100.0 (0) |
| sqlglot | 52 | 73.9 / 59.3* (15) | 73.9 / 59.3* (15) | 102.4 / 84.1§ (27) | 100.0 / 86.4† (0) | 50.7 / 56.4 (22) | 106.7 / 75.0 (31) | 102.6 / 99.0 (50) | 3.8 / 12.1 (0) | 100.0 / 100.0 (0) |
| pylint | 50 | 20.2 / 38.1‡ (6) | 20.4 / 38.3‡ (6) | 24.5 / 42.7‡ (6) | 100.0 / 66.3† (0) | 41.2 / 40.0 (0) | 93.7 / 67.0 (11) | 101.5 / 93.6 (46) | 16.4 / 12.2 (0) | 100.0 / 100.0 (0) |
| seaborn | 50 | 12.9 / 30.2‡ (3) | 12.9 / 30.3‡ (3) | 15.7 / 33.1‡ (3) | 100.0 / 64.5† (0) | 27.6 / 35.7 (0) | 30.8 / 39.9 (0) | 100.3 / 80.7 (36) | 0.6 / 2.9 (0) | 100.0 / 100.0 (0) |
| sympy (stored rows, no v2.5.1 yet; not pooled) | 50 | 5.7 / 24.7* (5) | 5.7 / 24.7* (5) | 8.7 / 26.5§ (5) | 100.0 / 74.7† (0) | 6.2 / 22.6 (0) | 54.7 / 51.8 (9) | 100.5 / 98.5 (49) | - | 100.0 / 100.0 (0) |
| sphinx | 50 | 24.6 / 42.4* (6) | 24.6 / 42.4* (6) | 47.1 / 58.6* (10) | 100.0 / 90.5† (0) | 21.5 / 38.8 (5) | 68.1 / 73.4 (18) | 102.0 / 94.1 (46) | 2.7 / 2.5 (0) | 100.0 / 100.0 (0) |
| xarray | 50 | 20.5 / 36.8* (9) | 20.5 / 36.8* (9) | 23.8 / 39.8* (11) | 100.0 / 64.3*† (0) | 21.6 / 39.6* (6) | 39.6 / 46.4* (10) | 101.0 / 94.9* (47) | 1.0 / 1.5* (0) | 100.0 / 100.0 (0) |
| dask | 50 | 25.0 / 42.3* (11) | 25.0 / 42.3* (11) | 26.7 / 43.6* (13) | 100.0 / 62.7*† (0) | 21.6 / 43.5* (5) | 68.6 / 57.1* (14) | 100.2 / 100.2* (50) | 0.9 / 1.9* (0) | 100.0 / 100.0 (0) |
| sqlalchemy | 52 | 3.3 / 28.6* (10) | 3.3 / 28.6* (10) | 3.7 / 29.1* (10) | 100.0 / 72.3*† (0) | 39.9 / 53.0* (14) | 2.7 / 35.3* (5) | 100.3 / 92.3* (34) | 1.3 / 7.6* (0) | 100.0 / 100.0 (0) |
| **pooled** | 558 | 23.1 / 38.1*‡ (88) | 23.1 / 38.2*‡ (88) | 36.6 / 49.0*‡§ (116) | 100.0 / 74.1*† (0) | 27.4 / 46.4* (86) | 39.2 / 48.5* (97) | 100.9 / 84.5* (425) | 1.3 / 4.6* (0) | 100.0 / 100.0 (0) |

### B1, scenario F

| Project | Rows | ValueRTS, warm | ValueRTS, cold per change | ValueRTS, cold incl. base | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|---|
| pvlib | 50 | 1.2 / 10.9‡ (2) | 1.2 / 10.9‡ (2) | 3.2 / 12.6‡ (2) | 100.0 / 63.2† (0) | 8.9 / 25.2 (0) | 4.5 / 12.6 (1) | 102.0 / 94.1 (46) | 2.0 / 4.2 (0) | 100.0 / 100.0 (0) |
| pygments | 52 | 24.9 / 39.7‡ (7) | 24.9 / 39.7‡ (7) | 90.8 / 103.3‡ (18) | 100.0 / 90.0† (0) | 19.2 / 21.2 (0) | 14.1 / 14.5 (0) | 10.3 / 12.0 (0) | 0.9 / 1.6 (0) | 100.0 / 100.0 (0) |
| loguru | 50 | 36.6 / 46.4‡ (12) | 36.6 / 46.5‡ (12) | 36.6 / 46.5‡ (12) | 100.0 / 80.7† (0) | 87.9 / 70.4 (13) | 44.0 / 48.6 (7) | 96.4 / 88.8 (24) | 0.4 / 6.7 (0) | 100.0 / 100.0 (0) |
| datasette | 52 | 77.6 / 62.3* (14) | 77.8 / 62.4* (15) | 77.1 / 61.2§ (11) | 100.0 / 78.9† (0) | 102.0 / 100.4 (31) | 81.3 / 67.2 (1) | 101.4 / 101.5 (52) | 3.8 / 5.6 (0) | 100.0 / 100.0 (0) |
| sqlglot | 52 | 76.3 / 61.1* (15) | 76.6 / 61.4* (15) | 104.0 / 86.0§ (28) | 100.0 / 86.9† (0) | 75.6 / 58.7 (24) | 106.6 / 76.2 (31) | 102.7 / 99.2 (50) | 5.1 / 16.0 (0) | 100.0 / 100.0 (0) |
| pylint | 50 | 50.2 / 47.2‡ (6) | 50.4 / 47.4‡ (6) | 55.2 / 51.7‡ (6) | 100.0 / 66.4† (0) | 45.7 / 41.4 (1) | 93.1 / 68.1 (10) | 101.5 / 95.5 (47) | 17.8 / 13.2 (0) | 100.0 / 100.0 (0) |
| seaborn | 50 | 25.9 / 34.9‡ (3) | 26.0 / 35.0‡ (3) | 28.7 / 37.7‡ (4) | 100.0 / 65.8† (0) | 30.9 / 39.2 (2) | 31.4 / 41.1 (1) | 100.4 / 81.1 (36) | 13.9 / 18.9 (0) | 100.0 / 100.0 (0) |
| sympy (stored rows, no v2.5.1 yet; not pooled) | 50 | 5.7 / 25.0* (5) | 5.9 / 25.1* (5) | 8.9 / 26.8§ (5) | 100.0 / 74.8† (0) | 6.4 / 22.9 (0) | 55.0 / 51.9 (9) | 100.5 / 100.5 (50) | - | 100.0 / 100.0 (0) |
| sphinx | 50 | 24.9 / 44.9* (7) | 25.1 / 45.1* (7) | 48.5 / 61.4* (11) | 100.0 / 92.9† (0) | 22.0 / 41.9 (7) | 69.0 / 76.1 (19) | 102.1 / 100.1 (49) | 4.3 / 4.3 (0) | 100.0 / 100.0 (0) |
| xarray | 50 | 27.6 / 40.8* (9) | 27.5 / 40.8* (10) | 31.3 / 43.8* (12) | 100.0 / 65.7*† (0) | 35.5 / 42.4* (9) | 40.8 / 49.2* (9) | 101.2 / 97.0* (48) | 3.2 / 9.2* (0) | 100.0 / 100.0 (0) |
| dask | 50 | 28.2 / 43.9* (11) | 28.3 / 43.9* (11) | 31.1 / 45.2* (13) | 100.0 / 64.2*† (0) | 32.3 / 47.3* (6) | 68.8 / 58.3* (14) | 100.2 / 100.2* (50) | 1.5 / 4.5* (0) | 100.0 / 100.0 (0) |
| sqlalchemy | 52 | 3.7 / 28.6* (10) | 3.8 / 28.7* (10) | 3.8 / 29.2* (10) | 100.0 / 72.4*† (0) | 43.8 / 54.5* (15) | 3.2 / 35.8* (5) | 100.3 / 92.3* (34) | 1.4 / 9.7* (0) | 100.0 / 100.0 (0) |
| **pooled** | 558 | 25.9 / 42.0*‡ (96) | 25.9 / 42.1*‡ (98) | 41.4 / 52.8*‡§ (127) | 100.0 / 75.3*† (0) | 35.0 / 49.5* (108) | 43.4 / 50.1* (98) | 101.0 / 87.1* (436) | 2.8 / 8.7* (0) | 100.0 / 100.0 (0) |

Pairs over 100% (pooled): S ValueRTS, warm 88 of 558; S ValueRTS, cold per change 88 of 558; S ValueRTS, cold incl. base 116 of 558; S ValueRTS traditional mode 0 of 558; S testmon 86 of 558; S NameRTS 97 of 542; S EkstaP 425 of 543; S TDAD 0 of 538; F ValueRTS, warm 96 of 558; F ValueRTS, cold per change 98 of 558; F ValueRTS, cold incl. base 127 of 558; F ValueRTS traditional mode 0 of 558; F testmon 108 of 558; F NameRTS 98 of 542; F EkstaP 436 of 543; F TDAD 0 of 538.

## 1b. B1b

### B1b, scenario R

| Project | Rows | ValueRTS, warm | ValueRTS, cold per change | ValueRTS, cold incl. base | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|---|
| mwaskom__seaborn | 21 | 3.9 / 7.6* (0) | 3.9 / 7.6* (0) | 4.1 / 8.4* (0) | 4.1 / 21.5† (0) | 5.3 / 9.3 (0) | 6.8 / 18.1 (0) | 99.5 / 73.7 (5) | 0.2 / 1.2 (0) | 100.0 / 100.0 (0) |
| pallets__flask | 10 | 140.3 / 156.6* (5) | 140.3 / 156.6* (5) | 397.1 / 570.0* (5) | 87.9 / 85.0† (0) | 282.4 / 313.3 (9) | 259.2 / 355.9 (10) | 313.8 / 368.4 (10) | 15.3 / 14.4 (0) | 100.0 / 100.0 (0) |
| pydata__xarray | 107 | 19.1 / 40.3* (23) | 19.1 / 40.2* (23) | 63.2 / 67.5* (43) | 100.0 / 58.3† (0) | 66.8 / 70.0 (37) | - | - | 6.1 / 8.5 (0) | 100.0 / 100.0 (0) |
| pylint-dev__pylint | 40 | 104.3 / 91.2* (27) | 104.3 / 91.2* (27) | 221.1 / 171.6* (28) | 100.0 / 87.1† (0) | 84.4 / 61.0 (2) | 96.4 / 76.5 (2) | 102.6 / 103.1 (10) | 2.1 / 2.8 (0) | 100.0 / 100.0 (0) |
| pytest-dev__pytest | 7 | 100.3 / 78.5* (4) | 100.3 / 78.5* (4) | 100.3 / 78.5* (4) | 100.0 / 78.1*† (0) | 68.1 / 56.6* (2) | - | 81.8 / 81.8* (0) | 1.9 / 2.1* (0) | 100.0 / 100.0 (0) |
| sphinx-doc__sphinx | 85 | 36.7 / 47.0* (2) | 36.7 / 46.9* (2) | 58.1 / 61.2* (15) | 95.9 / 67.1† (0) | 53.2 / 62.6 (25) | 70.8 / 61.2 (3) | 102.3 / 102.4 (47) | 6.5 / 7.0 (0) | 100.0 / 100.0 (0) |
| **pooled** | 270 | 36.0 / 52.7* (61) | 36.0 / 52.6* (61) | 72.1 / 95.2* (95) | 100.0 / 64.0*† (0) | 61.2 / 70.6* (75) | 70.3 / 86.2 (15) | 102.0 / 122.6* (72) | 4.8 / 6.7* (0) | 100.0 / 100.0 (0) |

Pairs over 100% (pooled): R ValueRTS, warm 61 of 270; R ValueRTS, cold per change 61 of 270; R ValueRTS, cold incl. base 95 of 270; R ValueRTS traditional mode 0 of 270; R testmon 75 of 268; R NameRTS 15 of 88; R EkstaP 72 of 95; R TDAD 0 of 270.

## 1c. held-out

### held-out, scenario S

| Project | Rows | ValueRTS, warm | ValueRTS, cold per change | ValueRTS, cold incl. base | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|---|
| boto3 | 50 | 0.1 / 2.1* (1) | 0.1 / 2.1* (1) | 0.3 / 2.2* (1) | 100.0 / 98.0*† (0) | 93.4 / 89.9* (0) | 0.2 / 2.1* (0) | 100.2 / 98.2* (49) | 0.0 / 2.0* (0) | 100.0 / 100.0 (0) |
| fsspec | 50 | 6.9 / 14.4* (0) | 6.7 / 14.3* (0) | 6.7 / 17.8* (0) | 6.3 / 32.9*† (0) | 3.4 / 11.4* (1) | 20.3 / 20.6* (0) | 101.7 / 84.2* (40) | 1.7 / 5.7* (0) | 100.0 / 100.0 (0) |
| networkx | 50 | 0.7 / 4.2* (0) | 0.6 / 4.2* (0) | 0.9 / 6.7* (0) | 0.0 / 22.5*† (0) | 3.0 / 8.5* (2) | 5.4 / 7.4* (1) | 4.1 / 25.5* (11) | 0.3 / 1.0* (0) | 100.0 / 100.0 (0) |
| packaging | 50 | 24.3 / 61.8* (4) | 21.2 / 60.0* (4) | 29.6 / 72.2* (4) | 63.0 / 53.1*† (0) | 164.2 / 181.8* (30) | 39.3 / 48.3* (7) | 118.2 / 99.4* (39) | 9.4 / 8.7* (0) | 100.0 / 100.0 (0) |
| s3transfer | 50 | 8.2 / 18.5* (1) | 8.2 / 18.5* (1) | 12.5 / 21.7* (1) | 100.0 / 78.1*† (0) | 1.8 / 18.1* (0) | 3.5 / 16.2* (0) | 102.8 / 82.8* (40) | 0.7 / 5.2* (0) | 100.0 / 100.0 (0) |
| urllib3 | 50 | 2.2 / 22.1* (1) | 2.2 / 22.1* (1) | 4.3 / 23.1* (1) | 54.8 / 51.2*† (0) | 31.8 / 35.9* (0) | 34.0 / 35.7* (0) | 105.8 / 89.2* (38) | 1.9 / 3.2* (0) | 100.0 / 100.0 (0) |
| **pooled** | 300 | 6.2 / 20.5* (7) | 6.0 / 20.2* (7) | 6.2 / 24.0* (7) | 100.0 / 56.0*† (0) | 17.8 / 57.6* (33) | 6.8 / 21.7* (8) | 101.8 / 79.8* (217) | 1.4 / 4.3* (0) | 100.0 / 100.0 (0) |

### held-out, scenario F

| Project | Rows | ValueRTS, warm | ValueRTS, cold per change | ValueRTS, cold incl. base | ValueRTS traditional mode | testmon | NameRTS | EkstaP | TDAD | run all |
|---|---|---|---|---|---|---|---|---|---|---|
| boto3 | 50 | 0.1 / 2.1* (1) | 0.1 / 2.1* (1) | 0.3 / 2.3* (1) | 100.0 / 98.0*† (0) | 93.4 / 89.9* (0) | 0.2 / 2.1* (0) | 100.2 / 98.2* (49) | 0.0 / 2.0* (0) | 100.0 / 100.0 (0) |
| fsspec | 50 | 8.9 / 16.9* (0) | 9.6 / 17.1* (0) | 15.9 / 20.6* (0) | 16.3 / 34.9*† (0) | 4.8 / 13.3* (1) | 19.5 / 21.2* (0) | 102.1 / 88.4* (42) | 3.9 / 7.8* (0) | 100.0 / 100.0 (0) |
| networkx | 50 | 0.9 / 6.5* (1) | 0.8 / 6.7* (1) | 1.1 / 9.2* (1) | 0.0 / 24.7*† (0) | 3.0 / 10.8* (3) | 5.6 / 8.2* (1) | 4.7 / 28.0* (12) | 0.3 / 1.5* (0) | 100.0 / 100.0 (0) |
| packaging | 50 | 25.7 / 64.9* (5) | 28.8 / 66.5* (5) | 38.5 / 78.6* (6) | 100.0 / 55.1*† (0) | 168.4 / 187.1* (32) | 42.5 / 52.5* (8) | 118.8 / 101.7* (39) | 11.0 / 14.3* (0) | 100.0 / 100.0 (0) |
| s3transfer | 50 | 9.9 / 20.2* (2) | 10.0 / 20.4* (2) | 13.0 / 23.6* (2) | 100.0 / 78.5*† (0) | 1.8 / 19.6* (1) | 3.5 / 16.8* (0) | 102.7 / 83.4* (40) | 0.7 / 9.1* (0) | 100.0 / 100.0 (0) |
| urllib3 | 50 | 8.1 / 23.4* (1) | 8.0 / 23.3* (1) | 8.0 / 24.3* (1) | 55.3 / 52.2*† (0) | 33.6 / 38.3* (1) | 34.4 / 36.9* (0) | 106.4 / 91.7* (38) | 2.8 / 5.6* (0) | 100.0 / 100.0 (0) |
| **pooled** | 300 | 6.9 / 22.3* (10) | 7.1 / 22.7* (10) | 7.5 / 26.4* (11) | 100.0 / 57.2*† (0) | 19.8 / 59.8* (38) | 7.4 / 22.9* (9) | 102.1 / 81.9* (220) | 1.8 / 6.7* (0) | 100.0 / 100.0 (0) |

Pairs over 100% (pooled): S ValueRTS, warm 7 of 300; S ValueRTS, cold per change 7 of 300; S ValueRTS, cold incl. base 7 of 300; S ValueRTS traditional mode 0 of 300; S testmon 33 of 300; S NameRTS 8 of 300; S EkstaP 217 of 299; S TDAD 0 of 300; F ValueRTS, warm 10 of 300; F ValueRTS, cold per change 10 of 300; F ValueRTS, cold incl. base 11 of 300; F ValueRTS traditional mode 0 of 300; F testmon 38 of 300; F NameRTS 9 of 300; F EkstaP 220 of 299; F TDAD 0 of 300.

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
| B1 | xarray (side: 18 of 50 rows) | 2.95 | 1.94 | **0.37** | 1.79 | 2.2 | 0.02 |
| B1 | dask | 1.69 | 1.73 | **0.04** | 2.09 | 2.12 | 0.04 |
| B1 | sqlalchemy (side: 21 of 52 rows) | 11.77 | 3.15 | **1.45** | 3.29 | 3.22 | 0.1 |
| B1b | mwaskom__seaborn (side: 21 of 21 rows) (R) | 0.21 | 0.24 | **0.0** | - | - | - |
| B1b | pallets__flask (side: 10 of 10 rows) (R) | 1.03 | 0.17 | **0.79** | - | - | - |
| B1b | pydata__xarray (side: 107 of 107 rows) (R) | 1.01 | 0.99 | **0.03** | - | - | - |
| B1b | pylint-dev__pylint (side: 40 of 40 rows) (R) | 43.31 | 1.89 | **41.36** | - | - | - |
| B1b | pytest-dev__pytest (side: 7 of 7 rows) (R) | 0.4 | 0.39 | **0.0** | - | - | - |
| B1b | sphinx-doc__sphinx (side: 85 of 85 rows) (R) | 0.55 | 0.61 | **0.21** | - | - | - |
| held-out | boto3 (side: 28 of 50 rows) | 1.39 | 0.29 | **1.09** | 0.34 | 0.29 | 0.04 |
| held-out | fsspec | 0.19 | 0.23 | **0.0** | 0.26 | 0.24 | 0.06 |
| held-out | networkx | 0.42 | 0.31 | **0.12** | 0.34 | 0.39 | -0.02 |
| held-out | packaging | 1.06 | 0.97 | **0.39** | 1.14 | 0.99 | 0.15 |
| held-out | s3transfer | 1.69 | 0.47 | **1.19** | 0.54 | 0.49 | 0.05 |
| held-out | urllib3 | 0.16 | 0.19 | **0.0** | 0.17 | 0.17 | 0.0 |

### From the gap run (main slice, scenario S): medians over each project's measured pairs, seconds

| Project | Pairs | Map load | Cold call | (a) base snapshot | (a) import pass | (a) base analyses | (b) changed snapshot | (c) rest | Warm call | warm (b) | warm (c) | Cold per change = cold - (a) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pvlib | 3 | 0.01 | 0.95 | 0.0 | 0.86 | 0.0 | 0.0 | 0.06 | 0.08 | 0.0 | 0.06 | 0.08 |
| pygments | 3 | 0.04 | 11.12 | 7.02 | 0.0 | 1.32 | 0.86 | 1.93 | 2.8 | 0.86 | 1.92 | 2.8 |
| loguru | 3 | 0.02 | 0.23 | 0.0 | 0.1 | 0.0 | 0.0 | 0.21 | 0.19 | 0.0 | 0.19 | 0.21 |
| datasette | 3 | 0.26 | 6.94 | 3.86 | 0.76 | 0.48 | 0.81 | 0.97 | 1.74 | 0.81 | 0.88 | 1.8 |
| sqlglot | 3 | 0.08 | 11.29 | 6.69 | 0.54 | 2.06 | 0.84 | 1.64 | 2.49 | 0.84 | 1.63 | 2.48 |
| pylint | 3 | 0.31 | 5.43 | 3.02 | 0.35 | 1.06 | 0.37 | 0.64 | 0.85 | 0.37 | 0.45 | 1.03 |
| seaborn | 3 | 0.07 | 9.45 | 5.59 | 1.12 | 0.37 | 1.16 | 1.06 | 2.08 | 1.16 | 0.9 | 2.24 |
| sphinx | 3 | 0.67 | 1.65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.99 | 1.46 | 0.0 | 0.83 | 1.65 |
| xarray | 3 | 2.01 | 2.45 | 0.0 | 0.78 | 0.0 | 0.0 | 2.3 | 1.52 | 0.0 | 1.52 | 2.3 |
| dask | 3 | 1.75 | 26.39 | 16.03 | 1.8 | 3.55 | 1.91 | 2.94 | 4.33 | 1.96 | 2.32 | 4.94 |
| sqlalchemy | 3 | 7.45 | 13.69 | 9.38 | 0.85 | 0.0 | 1.14 | 4.5 | 2.53 | 1.14 | 2.52 | 4.51 |

(b) includes keeping the clean snapshot; (c) is the call's time outside (a) and (b). In the warm call the base analyses are only read from `.dc-engine` (their time is in its (c)).

## 3. ValueRTS three ways: see the three ValueRTS columns of section 1

Warm, cold per change and cold incl. base are the first three columns of each table above. On the gap run's pairs they are also given with real wall times (section 4).

## 4. Real wall time against the call-phase ratio (gap run)

Scenario S, main slice. Real % = (selection time + wall time of pytest on the tool's selected tests, process start to exit) / wall time of pytest on the whole suite. Call-phase % = the stored ratio of section 1 for the same pairs. Medians over each project's measured pairs. ValueRTS's selection time: its cold call per change as measured; the other tools': their stored selection_s.

| Project | Pairs | Whole suite: wall s | of which start-up + collection | set-up + teardown | call | ValueRTS, warm: real % / call-phase % | ValueRTS traditional mode: real % / call-phase % | testmon: real % / call-phase % | NameRTS: real % / call-phase % | EkstaP: real % / call-phase % | TDAD: real % / call-phase % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pvlib | 3 | 35.24 | 1.29 | 2.41 | 30.35 | 3.7 / 0.4 | 3.4 / 0.2 | 9.4 / 5.0 | 6.3 / 3.2 | 102.2 / 101.7 | 3.5 / 0.3 |
| pygments | 3 | 11.43 | 1.45 | 0.8 | 7.24 | 49.8 / 23.7 | 100.0 / 100.0 | 113.6 / 15.2 | 16.7 / 15.1 | 15.7 / 10.1 | 5.8 / 0.8 |
| loguru | 3 | 70.82 | 0.65 | 0.54 | 67.78 | 5.6 / 6.5 | 100.0 / 100.0 | 80.4 / 95.8 | 1.7 / 1.4 | 79.8 / 94.9 | 0.6 / 0.1 |
| datasette | 3 | 120.78 | 2.63 | 56.47 | 59.26 | 39.1 / 54.3 | 100.0 / 100.0 | 105.6 / 103.8 | 57.8 / 75.0 | 101.0 / 100.9 | 2.4 / 2.4 |
| sqlglot | 3 | 58.87 | 1.14 | 1.39 | 55.34 | 57.4 / 84.2 | 100.0 / 100.0 | 103.3 / 71.2 | 73.0 / 105.7 | 103.4 / 105.0 | 42.9 / 64.7 |
| pylint | 3 | 86.93 | 1.22 | 13.07 | 60.82 | 22.0 / 26.4 | 100.0 / 100.0 | 21.3 / 18.2 | 6.4 / 95.4 | 4.9 / 101.7 | 4.1 / 4.3 |
| seaborn | 3 | 176.18 | 2.28 | 3.14 | 158.31 | 62.2 / 69.3 | 100.0 / 100.0 | 71.9 / 80.8 | 75.2 / 81.8 | 100.6 / 100.3 | 1.7 / 0.7 |
| sphinx | 3 | 86.19 | 2.36 | 25.42 | 56.13 | 100.5 / 100.7 | 100.0 / 100.0 | 94.3 / 100.3 | 55.3 / 65.1 | 101.4 / 102.2 | 24.8 / - |
| xarray | 3 | 449.18 | 7.21 | 117.4 | 312.44 | 28.9 / 31.9 | 100.0 / 100.0 | 86.3 / 95.9 | 100.9 / 100.7 | 100.3 / 100.4 | 1.7 / 1.0 |
| dask | 3 | 732.36 | 6.43 | 77.22 | 590.95 | 59.3 / 70.3 | 100.0 / 100.0 | 90.8 / 98.0 | 79.6 / 84.6 | 100.2 / 100.2 | 1.1 / 0.5 |
| sqlalchemy | 3 | 914.71 | 28.62 | 85.13 | 783.63 | 0.6 / 2.7 | 100.0 / 100.0 | 2.9 / 3.1 | 2.0 / - | 100.3 / - | 1.3 / 1.4 |

ValueRTS three ways on the same pairs (real %, medians): dask: warm 59.2, per change 59.3, incl. base 62.2; datasette: warm 38.9, per change 39.1, incl. base 43.3; loguru: warm 5.5, per change 5.6, incl. base 6.5; pvlib: warm 3.7, per change 3.7, incl. base 6.2; pygments: warm 49.4, per change 49.8, incl. base 122.6; pylint: warm 21.7, per change 22.0, incl. base 22.4; seaborn: warm 62.1, per change 62.2, incl. base 66.3; sphinx: warm 100.2, per change 100.5, incl. base 100.5; sqlalchemy: warm 0.4, per change 0.6, incl. base 1.6; sqlglot: warm 57.4, per change 57.4, incl. base 72.1; xarray: warm 28.5, per change 28.9, incl. base 33.8.

testmon: its selection_s is a `pytest --co --testmon` run (start-up and collection). Used as intended, testmon selects and runs in one pytest process, so that start-up and collection are paid once, not twice as here.

