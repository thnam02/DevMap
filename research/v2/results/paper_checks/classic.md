# Traditional test-selection metrics (v2.6.0)

Written 2026-12-20T07:23:52Z by `research/v2/stats_ab.py b` from the final rows (the same sets as results/stats/STATS.md), every tool, every project of B1 and held-out, and B1b. The earlier 5-project file is kept as results/classic.2026-11-27.md. Units: pair-scenarios (B1 and held-out: S and F; B1b: R); every changed pair is included, breaking or not, unless a column says otherwise.

**Definitions.**
- **Safety violations**: pair-scenarios with a failing test where a failing test is not selected (visible rule: `missed_visible`; original rule beside: `missed`), out of the pair-scenarios with a failing test, and out of all changed pair-scenarios.
- **SafeR (NameRTS's definition)**, reference = every test that ran a modified function (`skipped_func`): pair-scenarios that skip such a test (unsafe), such tests skipped of all such tests, and pair-scenarios that skip such a test file (NameRTS-style, file level).
- **Strict execution-based reference** = every test that executed changed code, import-time code included (`skipped_exec`), as in the old file: the same three counts.
- **Test selection ratio**: selected tests / all tests of the universe, mean and median.
- **Test time ratio**: call-phase time of the selected tests / that of the universe (`time_share`).
- **End-to-end time ratio**: (selection time + selected-test time) / universe time (END_TO_END.md), ValueRTS's cold call including the per-base part; where measured. *Provisional*: rows whose times were taken on the side slice or beside other timed work (END_TO_END.md's mark), counted per cell; B1b rows that ran through the disk freeze are left out of every time ratio.
- **NameRTS rows**: held-out rows are all one process (their isolation rerun waits for the user); the B1 and B1b projects marked *queued* are replaced by the NameRTS isolation rerun (nriso_full.sh) when it lands.

## Summary across projects

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 | ValueRTS | 1216 | 3 (3) of 134 / of 1216 | 130 of 1166 (11.1%); 119,146 of 1,944,684 tests; 116 file-level | 702 of 1216 (57.7%); 4,145,240 of 6,936,463 tests; 700 file-level | 28.5% / 10.7% | 36.2% / 18.3% | 50.5% / 40.6% (408 provisional) |
| B1 | traditional rule | 1216 | 0 (0) of 134 / of 1216 | 0 of 1166 (0.0%); 0 of 1,944,684 tests; 0 file-level | 0 of 1216 (0.0%); 0 of 6,936,463 tests; 0 file-level | 72.9% / 100.0% | 74.7% / 100.0% | 74.7% / 100.0% (408 provisional) |
| B1 | testmon | 1216 | 17 (28) of 134 / of 1216 | 253 of 881 (28.7%); 365,061 of 1,882,280 tests; 137 file-level | 731 of 927 (78.9%); 3,691,326 of 6,237,617 tests; 695 file-level | 33.7% / 11.7% | 40.8% / 23.2% | 45.9% / 27.4% (408 provisional) |
| B1 | NameRTS | 1214 | 27 (27) of 134 / of 1214 | 390 of 1150 (33.9%); 440,895 of 1,938,816 tests; 390 file-level | 955 of 1200 (79.6%); 3,600,402 of 6,749,355 tests; 955 file-level | 38.9% / 29.9% | 45.6% / 39.7% | 49.9% / 42.2% (406 provisional) |
| B1 | EkstaP | 1216 | 10 (10) of 134 / of 1216 | 27 of 1071 (2.5%); 56,234 of 1,909,216 tests; 27 file-level | 221 of 1117 (19.8%); 685,771 of 5,946,008 tests; 221 file-level | 85.5% / 100.0% | 85.4% / 100.0% | 87.3% / 100.6% (408 provisional) |
| B1 | TDAD | 1076 | 90 (90) of 110 / of 1076 | 664 of 939 (70.7%); 1,733,189 of 1,830,540 tests; 640 file-level | 908 of 973 (93.3%); 5,455,368 of 5,699,712 tests; 894 file-level | 5.0% / 2.4% | 5.9% / 1.0% | 6.6% / 1.8% (364 provisional) |
| held-out | ValueRTS | 600 | 0 (0) of 17 / of 600 | 43 of 598 (7.2%); 107,172 of 382,176 tests; 38 file-level | 237 of 600 (39.5%); 3,030,419 of 3,988,581 tests; 235 file-level | 25.4% / 5.4% | 28.9% / 7.1% | 42.4% / 19.3% (600 provisional) |
| held-out | traditional rule | 600 | 0 (0) of 17 / of 600 | 0 of 598 (0.0%); 0 of 382,176 tests; 0 file-level | 0 of 600 (0.0%); 0 of 3,988,581 tests; 0 file-level | 54.8% / 100.0% | 56.6% / 100.0% | 56.6% / 100.0% (600 provisional) |
| held-out | testmon | 600 | 0 (2) of 17 / of 600 | 63 of 598 (10.5%); 18,951 of 382,176 tests; 22 file-level | 401 of 600 (66.8%); 3,069,176 of 3,988,581 tests; 386 file-level | 15.0% / 7.7% | 28.0% / 7.0% | 58.7% / 19.0% (600 provisional) |
| held-out | NameRTS | 600 | 0 (0) of 17 / of 600 | 140 of 598 (23.4%); 23,100 of 382,176 tests; 140 file-level | 455 of 600 (75.8%); 2,875,442 of 3,988,581 tests; 455 file-level | 11.7% / 0.0% | 14.5% / 0.0% | 22.3% / 7.1% (600 provisional) |
| held-out | EkstaP | 598 | 0 (0) of 17 / of 598 | 56 of 596 (9.4%); 6,447 of 380,962 tests; 56 file-level | 113 of 598 (18.9%); 382,835 of 3,984,439 tests; 113 file-level | 74.4% / 100.0% | 75.0% / 100.0% | 80.8% / 102.0% (598 provisional) |
| held-out | TDAD | 600 | 15 (15) of 17 / of 600 | 263 of 598 (44.0%); 323,847 of 382,176 tests; 249 file-level | 506 of 600 (84.3%); 3,824,108 of 3,988,581 tests; 497 file-level | 4.1% / 0.9% | 3.6% / 0.1% | 5.5% / 1.5% (600 provisional) |
| B1b | ValueRTS | 184 | 0 (0) of 175 / of 184 | 1 of 181 (0.6%); 6,845 of 152,515 tests; 1 file-level | 74 of 184 (40.2%); 224,166 of 432,500 tests; 74 file-level | 27.8% / 8.7% | 43.8% / 28.2% | 63.4% / 51.0% (184 provisional) |
| B1b | traditional rule | 184 | 0 (0) of 175 / of 184 | 0 of 181 (0.0%); 0 of 152,515 tests; 0 file-level | 0 of 184 (0.0%); 0 of 432,500 tests; 0 file-level | 54.0% / 75.9% | 61.3% / 95.2% | 61.3% / 95.2% (32 provisional) |
| B1b | testmon | 183 | 3 (9) of 174 / of 183 | 22 of 111 (19.8%); 4,245 of 46,804 tests; 20 file-level | 81 of 113 (71.7%); 133,556 of 208,987 tests; 79 file-level | 34.7% / 24.3% | 46.1% / 37.1% | 51.8% / 42.2% (31 provisional) |
| B1b | NameRTS | 143 | 11 (11) of 135 / of 143 | 3 of 24 (12.5%); 14 of 13,073 tests; 3 file-level | 21 of 25 (84.0%); 78,230 of 113,459 tests; 21 file-level | 43.4% / 44.0% | 49.0% / 47.8% | 53.6% / 58.2% (25 provisional) |
| B1b | EkstaP | 184 | 4 (4) of 175 / of 184 | 0 of 24 (0.0%); 0 of 13,073 tests; 0 file-level | 6 of 25 (24.0%); 26,197 of 113,459 tests; 6 file-level | 93.4% / 100.0% | 92.9% / 100.0% | 93.4% / 101.8% (32 provisional) |
| B1b | TDAD | 159 | 100 (100) of 150 / of 159 | 106 of 116 (91.4%); 108,224 of 115,410 tests; 102 file-level | 114 of 118 (96.6%); 252,194 of 272,114 tests; 112 file-level | 4.0% / 2.9% | 4.5% / 2.2% | 5.7% / 3.3% (7 provisional) |

## Per project

### B1 dask

NameRTS: one process

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 dask | ValueRTS | 100 | 0 (0) of 8 / of 100 | 10 of 96 (10.4%); 20,802 of 427,630 tests; 10 file-level | 36 of 100 (36.0%); 417,569 of 1,043,873 tests; 36 file-level | 36.8% / 11.6% | 43.1% / 26.9% | 46.4% / 35.0% (100 provisional) |
| B1 dask | traditional rule | 100 | 0 (0) of 8 / of 100 | 0 of 96 (0.0%); 0 of 427,630 tests; 0 file-level | 0 of 100 (0.0%); 0 of 1,043,873 tests; 0 file-level | 60.8% / 100.0% | 63.4% / 100.0% | 63.4% / 100.0% (100 provisional) |
| B1 dask | testmon | 100 | 0 (0) of 8 / of 100 | 48 of 96 (50.0%); 12,445 of 427,630 tests; 16 file-level | 97 of 100 (97.0%); 405,432 of 1,043,873 tests; 97 file-level | 38.7% / 25.8% | 44.4% / 27.8% | 45.4% / 28.8% (100 provisional) |
| B1 dask | NameRTS | 100 | 0 (0) of 8 / of 100 | 15 of 96 (15.6%); 24,662 of 427,630 tests; 15 file-level | 78 of 100 (78.0%); 205,894 of 1,043,873 tests; 78 file-level | 62.3% / 69.7% | 62.5% / 83.8% | 63.6% / 84.6% (100 provisional) |
| B1 dask | EkstaP | 100 | 0 (0) of 8 / of 100 | 0 of 96 (0.0%); 0 of 427,630 tests; 0 file-level | 0 of 100 (0.0%); 0 of 1,043,873 tests; 0 file-level | 100.0% / 100.0% | 100.0% / 100.0% | 100.2% / 100.2% (100 provisional) |
| B1 dask | TDAD | 100 | 6 (6) of 8 / of 100 | 92 of 96 (95.8%); 404,791 of 427,630 tests; 91 file-level | 100 of 100 (100.0%); 984,458 of 1,043,873 tests; 100 file-level | 4.6% / 1.5% | 2.8% / 0.7% | 3.2% / 1.1% (100 provisional) |

### B1 datasette

NameRTS: one process; replaced by the isolation rerun when it lands (queued)

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 datasette | ValueRTS | 104 | 0 (0) of 6 / of 104 | 10 of 96 (10.4%); 643 of 73,698 tests; 5 file-level | 55 of 104 (52.9%); 71,884 of 198,500 tests; 55 file-level | 45.7% / 58.4% | 62.0% / 90.4% | 62.6% / 91.0% |
| B1 datasette | traditional rule | 104 | 0 (0) of 6 / of 104 | 0 of 96 (0.0%); 0 of 73,698 tests; 0 file-level | 0 of 104 (0.0%); 0 of 198,500 tests; 0 file-level | 71.7% / 100.0% | 77.8% / 100.0% | 77.8% / 100.0% |
| B1 datasette | testmon | 104 | 0 (1) of 6 / of 104 | 11 of 96 (11.5%); 407 of 73,698 tests; 4 file-level | 84 of 104 (80.8%); 7,841 of 198,500 tests; 63 file-level | 94.4% / 93.7% | 93.8% / 94.7% | 100.2% / 101.1% |
| B1 datasette | NameRTS | 104 | 0 (0) of 6 / of 104 | 53 of 96 (55.2%); 7,295 of 73,698 tests; 53 file-level | 102 of 104 (98.1%); 70,275 of 198,500 tests; 102 file-level | 55.8% / 62.5% | 64.3% / 77.7% | 67.0% / 80.5% |
| B1 datasette | EkstaP | 104 | 0 (0) of 6 / of 104 | 1 of 96 (1.0%); 1 of 73,698 tests; 1 file-level | 1 of 104 (1.0%); 11 of 198,500 tests; 1 file-level | 99.0% / 100.0% | 99.0% / 100.0% | 100.5% / 101.4% |
| B1 datasette | TDAD | 104 | 4 (4) of 6 / of 104 | 57 of 74 (77.0%); 50,178 of 52,438 tests; 57 file-level | 74 of 74 (100.0%); 127,112 of 132,010 tests; 74 file-level | 3.5% / 2.2% | 3.1% / 1.5% | 4.0% / 2.5% |

### B1 loguru

NameRTS: one process; replaced by the isolation rerun when it lands (queued)

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 loguru | ValueRTS | 100 | 0 (0) of 9 / of 100 | 21 of 98 (21.4%); 14,939 of 42,618 tests; 21 file-level | 53 of 100 (53.0%); 66,047 of 118,656 tests; 53 file-level | 34.9% / 13.3% | 42.6% / 18.1% | 43.0% / 18.4% |
| B1 loguru | traditional rule | 100 | 0 (0) of 9 / of 100 | 0 of 98 (0.0%); 0 of 42,618 tests; 0 file-level | 0 of 100 (0.0%); 0 of 118,656 tests; 0 file-level | 78.1% / 100.0% | 78.8% / 100.0% | 78.8% / 100.0% |
| B1 loguru | testmon | 100 | 0 (0) of 9 / of 100 | 8 of 98 (8.2%); 453 of 42,618 tests; 6 file-level | 67 of 100 (67.0%); 42,477 of 118,656 tests; 66 file-level | 56.2% / 67.4% | 62.6% / 82.1% | 64.2% / 84.2% |
| B1 loguru | NameRTS | 100 | 3 (3) of 9 / of 100 | 22 of 98 (22.4%); 13,107 of 42,618 tests; 22 file-level | 71 of 100 (71.0%); 54,482 of 118,656 tests; 71 file-level | 43.3% / 22.4% | 45.0% / 39.0% | 46.0% / 40.1% |
| B1 loguru | EkstaP | 100 | 2 (2) of 9 / of 100 | 2 of 98 (2.0%); 2,078 of 42,618 tests; 2 file-level | 40 of 100 (40.0%); 13,028 of 118,656 tests; 40 file-level | 81.3% / 98.2% | 80.0% / 95.4% | 80.9% / 96.3% |
| B1 loguru | TDAD | 100 | 7 (7) of 9 / of 100 | 68 of 93 (73.1%); 39,844 of 42,618 tests; 68 file-level | 83 of 93 (89.2%); 106,979 of 112,272 tests; 83 file-level | 4.7% / 1.7% | 3.8% / 0.1% | 3.8% / 0.2% |

### B1 pvlib

NameRTS: one process; replaced by the isolation rerun when it lands (queued)

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 pvlib | ValueRTS | 100 | 0 (0) of 14 / of 100 | 20 of 90 (22.2%); 1,019 of 3,486 tests; 18 file-level | 64 of 100 (64.0%); 72,989 of 86,941 tests; 62 file-level | 10.1% / 1.3% | 10.0% / 0.9% | 11.9% / 2.6% |
| B1 pvlib | traditional rule | 100 | 0 (0) of 14 / of 100 | 0 of 90 (0.0%); 0 of 3,486 tests; 0 file-level | 0 of 100 (0.0%); 0 of 86,941 tests; 0 file-level | 62.8% / 100.0% | 63.2% / 100.0% | 63.2% / 100.0% |
| B1 pvlib | testmon | 100 | 2 (3) of 14 / of 100 | 3 of 90 (3.3%); 10 of 3,486 tests; 3 file-level | 62 of 100 (62.0%); 71,810 of 86,941 tests; 62 file-level | 11.8% / 1.6% | 19.5% / 3.0% | 23.7% / 6.9% |
| B1 pvlib | NameRTS | 100 | 3 (3) of 14 / of 100 | 23 of 90 (25.6%); 1,311 of 3,486 tests; 23 file-level | 67 of 100 (67.0%); 76,359 of 86,941 tests; 67 file-level | 10.5% / 1.4% | 9.2% / 0.9% | 11.8% / 3.6% |
| B1 pvlib | EkstaP | 100 | 0 (0) of 14 / of 100 | 0 of 90 (0.0%); 0 of 3,486 tests; 0 file-level | 0 of 100 (0.0%); 0 of 86,941 tests; 0 file-level | 92.0% / 100.0% | 92.0% / 100.0% | 94.0% / 101.8% |
| B1 pvlib | TDAD | 100 | 11 (11) of 14 / of 100 | 45 of 82 (54.9%); 1,473 of 2,580 tests; 31 file-level | 65 of 90 (72.2%); 70,924 of 75,776 tests; 58 file-level | 4.4% / 1.5% | 3.4% / 1.4% | 3.7% / 1.7% |

### B1 pygments

NameRTS: one process; replaced by the isolation rerun when it lands (queued)

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 pygments | ValueRTS | 104 | 0 (0) of 10 / of 104 | 2 of 102 (2.0%); 342 of 4,656 tests; 2 file-level | 85 of 104 (81.7%); 421,825 of 492,503 tests; 85 file-level | 12.8% / 0.4% | 14.7% / 2.2% | 99.7% / 91.0% |
| B1 pygments | traditional rule | 104 | 0 (0) of 10 / of 104 | 0 of 102 (0.0%); 0 of 4,656 tests; 0 file-level | 0 of 104 (0.0%); 0 of 492,503 tests; 0 file-level | 89.2% / 100.0% | 90.0% / 100.0% | 90.0% / 100.0% |
| B1 pygments | testmon | 104 | 6 (6) of 10 / of 104 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 1.8% / 1.1% | 6.9% / 4.7% | 21.1% / 20.2% |
| B1 pygments | NameRTS | 104 | 8 (8) of 10 / of 104 | 16 of 102 (15.7%); 4,565 of 4,656 tests; 16 file-level | 104 of 104 (100.0%); 481,055 of 492,503 tests; 104 file-level | 2.1% / 0.0% | 0.7% / 0.0% | 14.4% / 14.0% |
| B1 pygments | EkstaP | 104 | 8 (8) of 10 / of 104 | 16 of 102 (15.7%); 3,149 of 4,656 tests; 16 file-level | 104 of 104 (100.0%); 464,446 of 492,503 tests; 104 file-level | 6.2% / 0.0% | 2.7% / 0.0% | 12.1% / 10.1% |
| B1 pygments | TDAD | 104 | 10 (10) of 10 / of 104 | 16 of 102 (15.7%); 4,016 of 4,656 tests; 16 file-level | 104 of 104 (100.0%); 470,239 of 492,503 tests; 104 file-level | 5.8% / 3.2% | 1.4% / 0.4% | 1.7% / 0.9% |

### B1 pylint

NameRTS: one process

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 pylint | ValueRTS | 100 | 0 (0) of 12 / of 100 | 11 of 98 (11.2%); 565 of 36,026 tests; 9 file-level | 46 of 100 (46.0%); 67,504 of 123,894 tests; 46 file-level | 30.3% / 18.2% | 41.3% / 31.9% | 46.7% / 37.6% |
| B1 pylint | traditional rule | 100 | 0 (0) of 12 / of 100 | 0 of 98 (0.0%); 0 of 36,026 tests; 0 file-level | 0 of 100 (0.0%); 0 of 123,894 tests; 0 file-level | 61.0% / 100.0% | 66.0% / 100.0% | 66.0% / 100.0% |
| B1 pylint | testmon | 100 | 0 (0) of 12 / of 100 | 1 of 19 (5.3%); 1 of 13,610 tests; 0 file-level | 19 of 19 (100.0%); 11,259 of 33,471 tests; 16 file-level | 30.5% / 32.3% | 38.7% / 42.5% | 40.7% / 44.3% |
| B1 pylint | NameRTS | 100 | 0 (0) of 12 / of 100 | 14 of 98 (14.3%); 1,710 of 36,026 tests; 14 file-level | 68 of 100 (68.0%); 61,528 of 123,894 tests; 68 file-level | 45.5% / 59.7% | 64.8% / 90.2% | 67.6% / 93.2% |
| B1 pylint | EkstaP | 100 | 0 (0) of 12 / of 100 | 0 of 98 (0.0%); 0 of 36,026 tests; 0 file-level | 54 of 100 (54.0%); 108 of 123,894 tests; 54 file-level | 92.9% / 99.9% | 93.0% / 100.0% | 94.6% / 101.5% |
| B1 pylint | TDAD | 100 | 11 (11) of 12 / of 100 | 54 of 72 (75.0%); 19,909 of 24,484 tests; 54 file-level | 66 of 74 (89.2%); 89,927 of 97,820 tests; 66 file-level | 6.2% / 4.7% | 12.3% / 17.4% | 12.7% / 17.7% |

### B1 seaborn

NameRTS: one process; replaced by the isolation rerun when it lands (queued)

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 seaborn | ValueRTS | 100 | 0 (0) of 11 / of 100 | 14 of 100 (14.0%); 2,682 of 48,518 tests; 12 file-level | 52 of 100 (52.0%); 79,945 of 146,850 tests; 52 file-level | 28.8% / 12.1% | 34.5% / 18.1% | 38.1% / 21.6% |
| B1 seaborn | traditional rule | 100 | 0 (0) of 11 / of 100 | 0 of 100 (0.0%); 0 of 48,518 tests; 0 file-level | 0 of 100 (0.0%); 0 of 146,850 tests; 0 file-level | 63.0% / 100.0% | 65.1% / 100.0% | 65.1% / 100.0% |
| B1 seaborn | testmon | 100 | 0 (4) of 11 / of 100 | 9 of 100 (9.0%); 1,218 of 48,518 tests; 5 file-level | 57 of 100 (57.0%); 80,427 of 146,850 tests; 57 file-level | 28.7% / 25.9% | 36.2% / 28.5% | 37.5% / 29.5% |
| B1 seaborn | NameRTS | 100 | 3 (3) of 11 / of 100 | 18 of 100 (18.0%); 2,167 of 48,518 tests; 18 file-level | 58 of 100 (58.0%); 80,232 of 146,850 tests; 58 file-level | 32.3% / 26.1% | 39.9% / 30.6% | 40.5% / 31.2% |
| B1 seaborn | EkstaP | 100 | 0 (0) of 11 / of 100 | 0 of 100 (0.0%); 0 of 48,518 tests; 0 file-level | 6 of 100 (6.0%); 9,510 of 146,850 tests; 6 file-level | 78.0% / 100.0% | 80.5% / 100.0% | 80.9% / 100.4% |
| B1 seaborn | TDAD | 100 | 9 (9) of 11 / of 100 | 54 of 74 (73.0%); 19,808 of 26,432 tests; 54 file-level | 61 of 74 (82.4%); 82,366 of 95,776 tests; 61 file-level | 9.8% / 2.4% | 10.7% / 5.6% | 10.9% / 5.8% |

### B1 sphinx

NameRTS: one process; replaced by the isolation rerun when it lands (queued)

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 sphinx | ValueRTS | 100 | 3 (3) of 16 / of 100 | 9 of 84 (10.7%); 3,871 of 31,002 tests; 6 file-level | 82 of 100 (82.0%); 147,010 of 213,013 tests; 82 file-level | 28.4% / 11.2% | 39.9% / 20.5% | 68.2% / 55.9% (100 provisional) |
| B1 sphinx | traditional rule | 100 | 0 (0) of 16 / of 100 | 0 of 84 (0.0%); 0 of 31,002 tests; 0 file-level | 0 of 100 (0.0%); 0 of 213,013 tests; 0 file-level | 91.4% / 100.0% | 91.7% / 100.0% | 91.7% / 100.0% (100 provisional) |
| B1 sphinx | testmon | 100 | 4 (7) of 16 / of 100 | 55 of 84 (65.5%); 740 of 31,002 tests; 49 file-level | 92 of 100 (92.0%); 156,876 of 213,013 tests; 92 file-level | 25.5% / 11.3% | 37.3% / 19.6% | 40.4% / 21.9% (100 provisional) |
| B1 sphinx | NameRTS | 100 | 3 (3) of 16 / of 100 | 54 of 84 (64.3%); 4,582 of 31,002 tests; 54 file-level | 63 of 100 (63.0%); 92,239 of 213,013 tests; 63 file-level | 52.4% / 29.9% | 68.6% / 61.9% | 74.8% / 68.7% (100 provisional) |
| B1 sphinx | EkstaP | 100 | 0 (0) of 16 / of 100 | 0 of 84 (0.0%); 0 of 31,002 tests; 0 file-level | 2 of 100 (2.0%); 4,636 of 213,013 tests; 2 file-level | 95.0% / 100.0% | 95.0% / 100.0% | 97.1% / 102.1% (100 provisional) |
| B1 sphinx | TDAD | 60 | 11 (11) of 16 / of 60 | 36 of 44 (81.8%); 8,904 of 10,940 tests; 36 file-level | 57 of 60 (95.0%); 129,149 of 133,096 tests; 57 file-level | 2.9% / 2.1% | 2.3% / 1.9% | 3.4% / 2.9% (60 provisional) |

### B1 sqlalchemy

NameRTS: one process

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 sqlalchemy | ValueRTS | 104 | 0 (0) of 5 / of 104 | 7 of 104 (6.7%); 48,601 of 688,858 tests; 7 file-level | 54 of 104 (51.9%); 1,234,049 of 2,070,860 tests; 54 file-level | 29.3% / 14.4% | 28.0% / 2.6% | 30.1% / 6.2% (104 provisional) |
| B1 sqlalchemy | traditional rule | 104 | 0 (0) of 5 / of 104 | 0 of 104 (0.0%); 0 of 688,858 tests; 0 file-level | 0 of 104 (0.0%); 0 of 2,070,860 tests; 0 file-level | 72.2% / 100.0% | 72.4% / 100.0% | 72.4% / 100.0% (104 provisional) |
| B1 sqlalchemy | testmon | 104 | 0 (0) of 5 / of 104 | 38 of 104 (36.5%); 209,154 of 688,858 tests; 14 file-level | 90 of 104 (86.5%); 1,174,233 of 2,070,860 tests; 82 file-level | 35.8% / 18.6% | 38.7% / 29.4% | 53.7% / 41.7% (104 provisional) |
| B1 sqlalchemy | NameRTS | 102 | 1 (1) of 5 / of 102 | 57 of 102 (55.9%); 308,930 of 688,846 tests; 57 file-level | 96 of 102 (94.1%); 1,335,154 of 2,070,786 tests; 96 file-level | 28.5% / 6.4% | 35.3% / 1.7% | 37.5% / 3.6% (102 provisional) |
| B1 sqlalchemy | EkstaP | 104 | 0 (0) of 5 / of 104 | 4 of 104 (3.8%); 48,368 of 688,858 tests; 4 file-level | 8 of 104 (7.7%); 147,412 of 2,070,860 tests; 8 file-level | 93.0% / 100.0% | 93.8% / 100.0% | 94.2% / 100.3% (104 provisional) |
| B1 sqlalchemy | TDAD | 104 | 5 (5) of 5 / of 104 | 75 of 104 (72.1%); 680,656 of 688,858 tests; 74 file-level | 104 of 104 (100.0%); 2,056,121 of 2,070,860 tests; 104 file-level | 0.7% / 0.2% | 7.4% / 0.0% | 8.6% / 1.3% (104 provisional) |

### B1 sqlglot

NameRTS: one process; replaced by the isolation rerun when it lands (queued)

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 sqlglot | ValueRTS | 104 | 0 (0) of 15 / of 104 | 6 of 104 (5.8%); 2,640 of 35,332 tests; 6 file-level | 68 of 104 (65.4%); 61,180 of 115,920 tests; 68 file-level | 40.3% / 16.3% | 56.0% / 71.2% | 85.1% / 102.7% |
| B1 sqlglot | traditional rule | 104 | 0 (0) of 15 / of 104 | 0 of 104 (0.0%); 0 of 35,332 tests; 0 file-level | 0 of 104 (0.0%); 0 of 115,920 tests; 0 file-level | 85.4% / 100.0% | 86.6% / 100.0% | 86.6% / 100.0% |
| B1 sqlglot | testmon | 104 | 1 (1) of 15 / of 104 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 48.4% / 25.7% | 53.7% / 65.7% | 57.6% / 71.2% |
| B1 sqlglot | NameRTS | 104 | 2 (2) of 15 / of 104 | 79 of 104 (76.0%); 4,986 of 35,332 tests; 79 file-level | 102 of 104 (98.1%); 38,261 of 115,920 tests; 102 file-level | 58.3% / 84.5% | 64.7% / 97.7% | 75.6% / 106.7% |
| B1 sqlglot | EkstaP | 104 | 0 (0) of 15 / of 104 | 4 of 104 (3.8%); 2,638 of 35,332 tests; 4 file-level | 4 of 104 (3.8%); 5,194 of 115,920 tests; 4 file-level | 96.2% / 100.0% | 96.2% / 100.0% | 99.1% / 102.6% |
| B1 sqlglot | TDAD | 104 | 13 (13) of 15 / of 104 | 86 of 100 (86.0%); 30,309 of 32,512 tests; 86 file-level | 100 of 100 (100.0%); 103,312 of 110,728 tests; 100 file-level | 6.1% / 3.9% | 11.7% / 2.0% | 14.1% / 4.3% |

### B1 sympy

NameRTS: one process

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 sympy | ValueRTS | 100 | 0 (0) of 24 / of 100 | 15 of 96 (15.6%); 2,421 of 35,468 tests; 15 file-level | 64 of 100 (64.0%); 812,544 of 990,455 tests; 64 file-level | 13.3% / 1.6% | 24.4% / 4.2% | 29.3% / 9.2% (4 provisional) |
| B1 sympy | traditional rule | 100 | 0 (0) of 24 / of 100 | 0 of 96 (0.0%); 0 of 35,468 tests; 0 file-level | 0 of 100 (0.0%); 0 of 990,455 tests; 0 file-level | 74.1% / 100.0% | 74.7% / 100.0% | 74.7% / 100.0% (4 provisional) |
| B1 sympy | testmon | 100 | 4 (6) of 24 / of 100 | 46 of 96 (47.9%); 6,968 of 35,468 tests; 26 file-level | 98 of 100 (98.0%); 927,648 of 990,455 tests; 98 file-level | 4.7% / 0.9% | 19.2% / 3.2% | 22.7% / 6.3% (4 provisional) |
| B1 sympy | NameRTS | 100 | 4 (4) of 24 / of 100 | 20 of 82 (24.4%); 2,413 of 29,612 tests; 20 file-level | 84 of 86 (97.7%); 529,438 of 803,421 tests; 84 file-level | 35.9% / 24.2% | 46.2% / 48.5% | 51.8% / 54.7% (4 provisional) |
| B1 sympy | EkstaP | 100 | 0 (0) of 24 / of 100 | 0 of 1 (0.0%); 0 of 0 tests; 0 file-level | 0 of 1 (0.0%); 0 of 0 tests; 0 file-level | 99.0% / 100.0% | 99.0% / 100.0% | 99.5% / 100.5% (4 provisional) |
| B1 sympy | TDAD | 0 | 0 (0) of 0 / of 0 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | – | – | – |

### B1 xarray

NameRTS: one process; replaced by the isolation rerun when it lands (queued)

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1 xarray | ValueRTS | 100 | 0 (0) of 4 / of 100 | 5 of 98 (5.1%); 20,621 of 517,392 tests; 5 file-level | 43 of 100 (43.0%); 692,694 of 1,334,998 tests; 43 file-level | 30.5% / 10.9% | 37.8% / 21.4% | 42.0% / 28.9% (100 provisional) |
| B1 xarray | traditional rule | 100 | 0 (0) of 4 / of 100 | 0 of 98 (0.0%); 0 of 517,392 tests; 0 file-level | 0 of 100 (0.0%); 0 of 1,334,998 tests; 0 file-level | 63.4% / 100.0% | 65.0% / 100.0% | 65.0% / 100.0% (100 provisional) |
| B1 xarray | testmon | 100 | 0 (0) of 4 / of 100 | 34 of 98 (34.7%); 133,665 of 517,392 tests; 14 file-level | 65 of 100 (65.0%); 813,323 of 1,334,998 tests; 62 file-level | 26.4% / 11.6% | 38.0% / 27.1% | 41.0% / 29.9% (100 provisional) |
| B1 xarray | NameRTS | 100 | 0 (0) of 4 / of 100 | 19 of 98 (19.4%); 65,167 of 517,392 tests; 19 file-level | 62 of 100 (62.0%); 575,485 of 1,334,998 tests; 62 file-level | 39.9% / 21.1% | 46.5% / 38.5% | 47.8% / 40.1% (100 provisional) |
| B1 xarray | EkstaP | 100 | 0 (0) of 4 / of 100 | 0 of 98 (0.0%); 0 of 517,392 tests; 0 file-level | 2 of 100 (2.0%); 41,426 of 1,334,998 tests; 2 file-level | 95.0% / 100.0% | 95.0% / 100.0% | 96.0% / 101.1% (100 provisional) |
| B1 xarray | TDAD | 100 | 3 (3) of 4 / of 100 | 81 of 98 (82.7%); 473,301 of 517,392 tests; 73 file-level | 94 of 100 (94.0%); 1,234,781 of 1,334,998 tests; 87 file-level | 5.4% / 2.5% | 4.6% / 0.4% | 5.3% / 1.2% (100 provisional) |

### B1b mwaskom__seaborn

NameRTS: one process; replaced by the isolation rerun when it lands (queued)

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1b mwaskom__seaborn | ValueRTS | 9 | 0 (0) of 9 / of 9 | 0 of 9 (0.0%); 0 of 2,692 tests; 0 file-level | 0 of 9 (0.0%); 0 of 2,692 tests; 0 file-level | 14.4% / 10.5% | 13.8% / 6.2% | 14.1% / 6.7% (9 provisional) |
| B1b mwaskom__seaborn | traditional rule | 9 | 0 (0) of 9 / of 9 | 0 of 9 (0.0%); 0 of 2,692 tests; 0 file-level | 0 of 9 (0.0%); 0 of 2,692 tests; 0 file-level | 14.4% / 10.5% | 13.8% / 6.2% | 13.8% / 6.2% |
| B1b mwaskom__seaborn | testmon | 9 | 0 (0) of 9 / of 9 | 0 of 9 (0.0%); 0 of 2,692 tests; 0 file-level | 0 of 9 (0.0%); 0 of 2,692 tests; 0 file-level | 14.4% / 10.5% | 13.8% / 6.2% | 14.8% / 7.0% |
| B1b mwaskom__seaborn | NameRTS | 9 | 0 (0) of 9 / of 9 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 22.4% / 13.3% | 25.2% / 8.1% | 25.7% / 8.8% |
| B1b mwaskom__seaborn | EkstaP | 9 | 0 (0) of 9 / of 9 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 87.8% / 96.4% | 89.3% / 99.4% | 89.7% / 99.9% |
| B1b mwaskom__seaborn | TDAD | 9 | 8 (8) of 9 / of 9 | 8 of 8 (100.0%); 2,598 of 2,654 tests; 8 file-level | 8 of 8 (100.0%); 2,598 of 2,654 tests; 8 file-level | 3.1% / 2.7% | 0.9% / 0.1% | 1.1% / 0.3% |

### B1b pydata__xarray

NameRTS: one process

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1b pydata__xarray | ValueRTS | 37 | 0 (0) of 35 / of 37 | 0 of 36 (0.0%); 0 of 92,331 tests; 0 file-level | 9 of 37 (24.3%); 69,939 of 199,439 tests; 9 file-level | 31.0% / 4.8% | 36.6% / 10.5% | 46.6% / 18.5% (37 provisional) |
| B1b pydata__xarray | traditional rule | 37 | 0 (0) of 35 / of 37 | 0 of 36 (0.0%); 0 of 92,331 tests; 0 file-level | 0 of 37 (0.0%); 0 of 199,439 tests; 0 file-level | 48.1% / 9.6% | 50.7% / 19.7% | 50.7% / 19.7% |
| B1b pydata__xarray | testmon | 37 | 0 (1) of 35 / of 37 | 1 of 3 (33.3%); 3,984 of 11,897 tests; 1 file-level | 2 of 3 (66.7%); 9,853 of 18,847 tests; 2 file-level | 25.9% / 9.3% | 43.0% / 17.6% | 55.4% / 37.7% |
| B1b pydata__xarray | NameRTS | 34 | 0 (0) of 32 / of 34 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 36.2% / 19.7% | 46.6% / 36.5% | – |
| B1b pydata__xarray | EkstaP | 37 | 0 (0) of 35 / of 37 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 100.0% / 100.0% | 100.0% / 100.0% | – |
| B1b pydata__xarray | TDAD | 37 | 28 (28) of 35 / of 37 | 31 of 32 (96.9%); 74,072 of 79,869 tests; 28 file-level | 32 of 33 (97.0%); 170,231 of 186,977 tests; 30 file-level | 6.1% / 2.9% | 4.1% / 0.9% | 6.8% / 2.7% |

### B1b pylint-dev__pylint

NameRTS: one process

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1b pylint-dev__pylint | ValueRTS | 21 | 0 (0) of 19 / of 21 | 0 of 20 (0.0%); 0 of 7,501 tests; 0 file-level | 14 of 21 (66.7%); 3,243 of 22,085 tests; 14 file-level | 68.6% / 84.5% | 85.1% / 99.4% | 163.2% / 194.2% (21 provisional) |
| B1b pylint-dev__pylint | traditional rule | 21 | 0 (0) of 19 / of 21 | 0 of 20 (0.0%); 0 of 7,501 tests; 0 file-level | 0 of 21 (0.0%); 0 of 22,085 tests; 0 file-level | 79.7% / 100.0% | 85.4% / 100.0% | 85.4% / 100.0% |
| B1b pylint-dev__pylint | testmon | 21 | 1 (6) of 19 / of 21 | 3 of 8 (37.5%); 167 of 1,700 tests; 3 file-level | 9 of 9 (100.0%); 6,796 of 9,404 tests; 8 file-level | 33.6% / 37.5% | 49.4% / 63.4% | 52.7% / 67.4% |
| B1b pylint-dev__pylint | NameRTS | 11 | 0 (0) of 10 / of 11 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 39.7% / 47.2% | 65.1% / 92.7% | 76.5% / 96.4% |
| B1b pylint-dev__pylint | EkstaP | 21 | 1 (1) of 19 / of 21 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 92.3% / 99.8% | 90.5% / 100.0% | 103.1% / 102.6% |
| B1b pylint-dev__pylint | TDAD | 21 | 12 (12) of 19 / of 21 | 14 of 16 (87.5%); 6,553 of 6,804 tests; 13 file-level | 17 of 17 (100.0%); 19,382 of 20,162 tests; 17 file-level | 3.6% / 3.9% | 1.5% / 0.2% | 1.9% / 0.8% |

### B1b pytest-dev__pytest

NameRTS: one process

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1b pytest-dev__pytest | ValueRTS | 7 | 0 (0) of 7 / of 7 | 0 of 7 (0.0%); 0 of 14,778 tests; 0 file-level | 0 of 7 (0.0%); 0 of 15,841 tests; 0 file-level | 66.4% / 100.0% | 78.2% / 100.0% | 78.7% / 100.3% (7 provisional) |
| B1b pytest-dev__pytest | traditional rule | 7 | 0 (0) of 7 / of 7 | 0 of 7 (0.0%); 0 of 14,778 tests; 0 file-level | 0 of 7 (0.0%); 0 of 15,841 tests; 0 file-level | 66.3% / 100.0% | 78.1% / 100.0% | 78.1% / 100.0% (7 provisional) |
| B1b pytest-dev__pytest | testmon | 6 | 1 (1) of 6 / of 6 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 45.3% / 47.1% | 54.5% / 65.5% | 56.5% / 68.1% (6 provisional) |
| B1b pytest-dev__pytest | NameRTS | 0 | 0 (0) of 0 / of 0 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | – | – | – |
| B1b pytest-dev__pytest | EkstaP | 7 | 3 (3) of 7 / of 7 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 82.3% / 82.4% | 80.8% / 80.9% | 81.8% / 81.8% (7 provisional) |
| B1b pytest-dev__pytest | TDAD | 7 | 5 (5) of 7 / of 7 | 6 of 7 (85.7%); 14,510 of 14,778 tests; 6 file-level | 7 of 7 (100.0%); 15,560 of 15,841 tests; 7 file-level | 1.7% / 1.6% | 1.2% / 1.0% | 2.1% / 1.8% (7 provisional) |

### B1b sphinx-doc__sphinx

NameRTS: one process; replaced by the isolation rerun when it lands (queued)

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1b sphinx-doc__sphinx | ValueRTS | 85 | 0 (0) of 80 / of 85 | 0 of 85 (0.0%); 0 of 22,140 tests; 0 file-level | 40 of 85 (47.1%); 48,673 of 78,984 tests; 40 file-level | 21.4% / 8.5% | 45.4% / 34.1% | 63.1% / 61.1% (85 provisional) |
| B1b sphinx-doc__sphinx | traditional rule | 85 | 0 (0) of 80 / of 85 | 0 of 85 (0.0%); 0 of 22,140 tests; 0 file-level | 0 of 85 (0.0%); 0 of 78,984 tests; 0 file-level | 56.1% / 76.1% | 67.1% / 95.9% | 67.1% / 95.9% |
| B1b sphinx-doc__sphinx | testmon | 85 | 0 (0) of 80 / of 85 | 15 of 67 (22.4%); 74 of 17,442 tests; 14 file-level | 45 of 67 (67.2%); 24,089 of 64,585 tests; 44 file-level | 48.0% / 36.3% | 57.7% / 48.3% | 62.6% / 53.2% |
| B1b sphinx-doc__sphinx | NameRTS | 64 | 7 (7) of 59 / of 64 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 55.1% / 57.4% | 56.2% / 63.5% | 61.3% / 70.8% |
| B1b sphinx-doc__sphinx | EkstaP | 85 | 0 (0) of 80 / of 85 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | 96.7% / 100.0% | 96.5% / 100.0% | 102.4% / 102.4% |
| B1b sphinx-doc__sphinx | TDAD | 85 | 47 (47) of 80 / of 85 | 47 of 53 (88.7%); 10,491 of 11,305 tests; 47 file-level | 50 of 53 (94.3%); 44,423 of 46,480 tests; 50 file-level | 3.5% / 2.9% | 6.1% / 5.6% | 7.0% / 6.5% |

### B1b sympy__sympy

NameRTS: one process

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| B1b sympy__sympy | ValueRTS | 25 | 0 (0) of 25 / of 25 | 1 of 24 (4.2%); 6,845 of 13,073 tests; 1 file-level | 11 of 25 (44.0%); 102,311 of 113,459 tests; 11 file-level | 4.4% / 1.0% | 15.1% / 1.5% | 18.8% / 7.2% (25 provisional) |
| B1b sympy__sympy | traditional rule | 25 | 0 (0) of 25 / of 25 | 0 of 24 (0.0%); 0 of 13,073 tests; 0 file-level | 0 of 25 (0.0%); 0 of 113,459 tests; 0 file-level | 45.0% / 3.7% | 49.3% / 26.2% | 49.3% / 26.2% (25 provisional) |
| B1b sympy__sympy | testmon | 25 | 1 (1) of 25 / of 25 | 3 of 24 (12.5%); 20 of 13,073 tests; 2 file-level | 25 of 25 (100.0%); 92,818 of 113,459 tests; 25 file-level | 8.3% / 1.0% | 18.4% / 1.2% | 21.0% / 3.4% (25 provisional) |
| B1b sympy__sympy | NameRTS | 25 | 4 (4) of 25 / of 25 | 3 of 24 (12.5%); 14 of 13,073 tests; 3 file-level | 21 of 25 (84.0%); 78,230 of 113,459 tests; 21 file-level | 32.1% / 9.0% | 35.5% / 2.3% | 40.2% / 8.3% (25 provisional) |
| B1b sympy__sympy | EkstaP | 25 | 0 (0) of 25 / of 25 | 0 of 24 (0.0%); 0 of 13,073 tests; 0 file-level | 6 of 25 (24.0%); 26,197 of 113,459 tests; 6 file-level | 78.4% / 100.0% | 76.6% / 100.0% | 77.3% / 100.6% (25 provisional) |
| B1b sympy__sympy | TDAD | 0 | 0 (0) of 0 / of 0 | –; 0 of 0 tests; 0 file-level | –; 0 of 0 tests; 0 file-level | – | – | – |

### held-out boto3

NameRTS: one process; its rerun waits for the user

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| held-out boto3 | ValueRTS | 100 | 0 (0) of 0 / of 100 | 0 of 100 (0.0%); 0 of 3,068 tests; 0 file-level | 0 of 100 (0.0%); 0 of 150,436 tests; 0 file-level | 98.0% / 100.0% | 98.0% / 100.0% | 98.5% / 100.5% (100 provisional) |
| held-out boto3 | traditional rule | 100 | 0 (0) of 0 / of 100 | 0 of 100 (0.0%); 0 of 3,068 tests; 0 file-level | 0 of 100 (0.0%); 0 of 150,436 tests; 0 file-level | 98.0% / 100.0% | 98.0% / 100.0% | 98.0% / 100.0% (100 provisional) |
| held-out boto3 | testmon | 100 | 0 (0) of 0 / of 100 | 2 of 100 (2.0%); 2,932 of 3,068 tests; 2 file-level | 98 of 100 (98.0%); 102,300 of 150,436 tests; 98 file-level | 31.4% / 32.6% | 89.7% / 93.2% | 89.9% / 93.4% (100 provisional) |
| held-out boto3 | NameRTS | 100 | 0 (0) of 0 / of 100 | 2 of 100 (2.0%); 1,160 of 3,068 tests; 2 file-level | 98 of 100 (98.0%); 148,528 of 150,436 tests; 98 file-level | 1.2% / 0.0% | 1.9% / 0.0% | 2.1% / 0.2% (100 provisional) |
| held-out boto3 | EkstaP | 100 | 0 (0) of 0 / of 100 | 0 of 100 (0.0%); 0 of 3,068 tests; 0 file-level | 0 of 100 (0.0%); 0 of 150,436 tests; 0 file-level | 98.0% / 100.0% | 98.0% / 100.0% | 98.2% / 100.2% (100 provisional) |
| held-out boto3 | TDAD | 100 | 0 (0) of 0 / of 100 | 2 of 100 (2.0%); 2,060 of 3,068 tests; 2 file-level | 98 of 100 (98.0%); 149,428 of 150,436 tests; 98 file-level | 0.7% / 0.0% | 1.9% / 0.0% | 2.0% / 0.0% (100 provisional) |

### held-out fsspec

NameRTS: one process; its rerun waits for the user

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| held-out fsspec | ValueRTS | 100 | 0 (0) of 1 / of 100 | 2 of 100 (2.0%); 54 of 10,034 tests; 2 file-level | 26 of 100 (26.0%); 71,889 of 105,097 tests; 26 file-level | 9.6% / 3.4% | 14.2% / 6.3% | 23.1% / 9.0% (100 provisional) |
| held-out fsspec | traditional rule | 100 | 0 (0) of 1 / of 100 | 0 of 100 (0.0%); 0 of 10,034 tests; 0 file-level | 0 of 100 (0.0%); 0 of 105,097 tests; 0 file-level | 30.4% / 7.0% | 33.9% / 7.6% | 33.9% / 7.6% (100 provisional) |
| held-out fsspec | testmon | 100 | 0 (0) of 1 / of 100 | 8 of 100 (8.0%); 197 of 10,034 tests; 7 file-level | 98 of 100 (98.0%); 82,985 of 105,097 tests; 98 file-level | 8.0% / 1.9% | 8.5% / 0.4% | 12.3% / 4.3% (100 provisional) |
| held-out fsspec | NameRTS | 100 | 0 (0) of 1 / of 100 | 35 of 100 (35.0%); 1,650 of 10,034 tests; 35 file-level | 100 of 100 (100.0%); 82,525 of 105,097 tests; 100 file-level | 13.0% / 6.6% | 15.8% / 14.5% | 20.9% / 20.0% (100 provisional) |
| held-out fsspec | EkstaP | 100 | 0 (0) of 1 / of 100 | 6 of 100 (6.0%); 1,266 of 10,034 tests; 6 file-level | 46 of 100 (46.0%); 21,572 of 105,097 tests; 46 file-level | 77.7% / 92.0% | 82.5% / 98.1% | 86.3% / 101.9% (100 provisional) |
| held-out fsspec | TDAD | 100 | 1 (1) of 1 / of 100 | 55 of 100 (55.0%); 7,009 of 10,034 tests; 52 file-level | 100 of 100 (100.0%); 96,473 of 105,097 tests; 100 file-level | 3.9% / 3.0% | 5.4% / 0.8% | 6.7% / 2.1% (100 provisional) |

### held-out networkx

NameRTS: one process; its rerun waits for the user

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| held-out networkx | ValueRTS | 100 | 0 (0) of 1 / of 100 | 27 of 98 (27.6%); 358 of 28,106 tests; 25 file-level | 45 of 100 (45.0%); 155,720 of 223,264 tests; 43 file-level | 7.2% / 0.0% | 7.5% / 0.0% | 13.1% / 1.6% (100 provisional) |
| held-out networkx | traditional rule | 100 | 0 (0) of 1 / of 100 | 0 of 98 (0.0%); 0 of 28,106 tests; 0 file-level | 0 of 100 (0.0%); 0 of 223,264 tests; 0 file-level | 23.8% / 0.1% | 23.6% / 0.0% | 23.6% / 0.0% (100 provisional) |
| held-out networkx | testmon | 100 | 0 (0) of 1 / of 100 | 4 of 98 (4.1%); 278 of 28,106 tests; 0 file-level | 22 of 100 (22.0%); 170,284 of 223,264 tests; 22 file-level | 5.7% / 0.1% | 6.1% / 0.0% | 9.7% / 3.0% (100 provisional) |
| held-out networkx | NameRTS | 100 | 0 (0) of 1 / of 100 | 49 of 98 (50.0%); 16,655 of 28,106 tests; 49 file-level | 63 of 100 (63.0%); 202,269 of 223,264 tests; 63 file-level | 2.3% / 0.0% | 2.2% / 0.0% | 7.8% / 5.5% (100 provisional) |
| held-out networkx | EkstaP | 100 | 0 (0) of 1 / of 100 | 43 of 98 (43.9%); 3,030 of 28,106 tests; 43 file-level | 47 of 100 (47.0%); 77,391 of 223,264 tests; 47 file-level | 23.3% / 0.0% | 23.2% / 0.0% | 26.8% / 4.3% (100 provisional) |
| held-out networkx | TDAD | 100 | 1 (1) of 1 / of 100 | 46 of 98 (46.9%); 26,815 of 28,106 tests; 39 file-level | 61 of 100 (61.0%); 218,255 of 223,264 tests; 54 file-level | 0.6% / 0.0% | 0.9% / 0.0% | 1.2% / 0.3% (100 provisional) |

### held-out packaging

NameRTS: one process; its rerun waits for the user

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| held-out packaging | ValueRTS | 100 | 0 (0) of 4 / of 100 | 6 of 100 (6.0%); 105,251 of 313,420 tests; 6 file-level | 50 of 100 (50.0%); 2,689,282 of 3,358,860 tests; 50 file-level | 10.5% / 3.8% | 13.8% / 8.4% | 69.6% / 35.4% (100 provisional) |
| held-out packaging | traditional rule | 100 | 0 (0) of 4 / of 100 | 0 of 100 (0.0%); 0 of 313,420 tests; 0 file-level | 0 of 100 (0.0%); 0 of 3,358,860 tests; 0 file-level | 52.5% / 100.0% | 54.1% / 100.0% | 54.1% / 100.0% (100 provisional) |
| held-out packaging | testmon | 100 | 0 (1) of 4 / of 100 | 35 of 100 (35.0%); 14,983 of 313,420 tests; 3 file-level | 63 of 100 (63.0%); 2,609,450 of 3,358,860 tests; 50 file-level | 12.0% / 3.4% | 15.7% / 9.7% | 184.4% / 167.3% (100 provisional) |
| held-out packaging | NameRTS | 100 | 0 (0) of 4 / of 100 | 6 of 100 (6.0%); 730 of 313,420 tests; 6 file-level | 53 of 100 (53.0%); 2,333,403 of 3,358,860 tests; 53 file-level | 21.1% / 9.1% | 25.1% / 15.0% | 50.4% / 39.8% (100 provisional) |
| held-out packaging | EkstaP | 100 | 0 (0) of 4 / of 100 | 2 of 100 (2.0%); 648 of 313,420 tests; 2 file-level | 6 of 100 (6.0%); 269,202 of 3,358,860 tests; 6 file-level | 81.8% / 100.0% | 81.7% / 100.0% | 100.5% / 118.7% (100 provisional) |
| held-out packaging | TDAD | 100 | 4 (4) of 4 / of 100 | 68 of 100 (68.0%); 265,885 of 313,420 tests; 65 file-level | 82 of 100 (82.0%); 3,224,520 of 3,358,860 tests; 80 file-level | 2.3% / 0.0% | 3.4% / 0.0% | 11.5% / 9.8% (100 provisional) |

### held-out s3transfer

NameRTS: one process; its rerun waits for the user

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| held-out s3transfer | ValueRTS | 100 | 0 (0) of 8 / of 100 | 4 of 100 (4.0%); 305 of 3,612 tests; 3 file-level | 76 of 100 (76.0%); 45,399 of 53,906 tests; 76 file-level | 12.3% / 7.4% | 18.0% / 7.8% | 25.2% / 16.3% (100 provisional) |
| held-out s3transfer | traditional rule | 100 | 0 (0) of 8 / of 100 | 0 of 100 (0.0%); 0 of 3,612 tests; 0 file-level | 0 of 100 (0.0%); 0 of 53,906 tests; 0 file-level | 77.4% / 100.0% | 78.3% / 100.0% | 78.3% / 100.0% (100 provisional) |
| held-out s3transfer | testmon | 100 | 0 (1) of 8 / of 100 | 4 of 100 (4.0%); 341 of 3,612 tests; 4 file-level | 79 of 100 (79.0%); 44,169 of 53,906 tests; 79 file-level | 14.1% / 8.3% | 17.2% / 0.1% | 18.9% / 1.8% (100 provisional) |
| held-out s3transfer | NameRTS | 100 | 0 (0) of 8 / of 100 | 13 of 100 (13.0%); 707 of 3,612 tests; 13 file-level | 79 of 100 (79.0%); 47,888 of 53,906 tests; 79 file-level | 9.1% / 0.0% | 13.2% / 0.0% | 16.5% / 3.5% (100 provisional) |
| held-out s3transfer | EkstaP | 100 | 0 (0) of 8 / of 100 | 3 of 100 (3.0%); 301 of 3,612 tests; 3 file-level | 7 of 100 (7.0%); 2,885 of 53,906 tests; 7 file-level | 80.7% / 100.0% | 80.3% / 100.0% | 83.1% / 102.8% (100 provisional) |
| held-out s3transfer | TDAD | 100 | 6 (6) of 8 / of 100 | 30 of 100 (30.0%); 2,534 of 3,612 tests; 29 file-level | 85 of 100 (85.0%); 49,260 of 53,906 tests; 85 file-level | 7.1% / 7.1% | 6.6% / 0.1% | 7.1% / 0.7% (100 provisional) |

### held-out urllib3

NameRTS: one process; its rerun waits for the user

| Set | Tool | Pair-scenarios | Safety violations visible (original) of breaking / of all | SafeR (func reference) | Strict (exec reference) | Selection ratio mean / median | Time ratio mean / median | End-to-end mean / median |
|---|---|---|---|---|---|---|---|---|
| held-out urllib3 | ValueRTS | 100 | 0 (0) of 3 / of 100 | 4 of 100 (4.0%); 1,204 of 23,936 tests; 2 file-level | 40 of 100 (40.0%); 68,129 of 97,018 tests; 40 file-level | 14.7% / 4.3% | 21.8% / 2.7% | 25.0% / 7.7% (100 provisional) |
| held-out urllib3 | traditional rule | 100 | 0 (0) of 3 / of 100 | 0 of 100 (0.0%); 0 of 23,936 tests; 0 file-level | 0 of 100 (0.0%); 0 of 97,018 tests; 0 file-level | 46.9% / 29.5% | 51.7% / 55.2% | 51.7% / 55.2% (100 provisional) |
| held-out urllib3 | testmon | 100 | 0 (0) of 3 / of 100 | 10 of 100 (10.0%); 220 of 23,936 tests; 6 file-level | 41 of 100 (41.0%); 59,988 of 97,018 tests; 39 file-level | 18.9% / 12.9% | 30.5% / 26.9% | 37.1% / 33.4% (100 provisional) |
| held-out urllib3 | NameRTS | 100 | 0 (0) of 3 / of 100 | 35 of 100 (35.0%); 2,198 of 23,936 tests; 35 file-level | 62 of 100 (62.0%); 60,829 of 97,018 tests; 62 file-level | 23.4% / 18.3% | 29.0% / 26.2% | 36.3% / 34.2% (100 provisional) |
| held-out urllib3 | EkstaP | 98 | 0 (0) of 3 / of 98 | 2 of 98 (2.0%); 1,202 of 22,722 tests; 2 file-level | 7 of 98 (7.1%); 11,785 of 92,876 tests; 7 file-level | 85.0% / 100.0% | 84.8% / 100.0% | 90.5% / 106.0% (98 provisional) |
| held-out urllib3 | TDAD | 100 | 3 (3) of 3 / of 100 | 62 of 100 (62.0%); 19,544 of 23,936 tests; 62 file-level | 80 of 100 (80.0%); 86,172 of 97,018 tests; 80 file-level | 10.2% / 6.4% | 3.2% / 1.1% | 4.4% / 2.3% (100 provisional) |

