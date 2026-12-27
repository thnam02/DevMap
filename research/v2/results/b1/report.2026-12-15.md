# B1: real consecutive history

**Scoring:** the visible rule is the main scoring (`missed_visible`: a test file that fails to import or collect counts as caught when the tool's own run of its selection shows the error; results/SCORING_VISIBLE.md); the original rule (`missed`: caught only when a test of that file in the universe is selected) is shown beside it. An entry without `missed_visible` is scored by `missed` and marked "not yet re-scored".

**Universe** (until every project is redone): "map" = tests in ValueRTS's map minus tests failing (or in files failing to collect) at P; "plain" = tests with an outcome in P's plain run, same filter (from sympy on; universe tests the map lacks count as selected by ValueRTS). Rows per project: dask plain 50; datasette map 52; loguru map 50; pvlib map 50; pygments map 52; pylint map 50; seaborn map 50; sphinx plain 50; sqlalchemy plain 52; sqlglot map 52; sympy plain 50; xarray plain 50. The ValueRTS-only redo re-scores every project on the plain-run universe (results/UNIVERSE_AUDIT.md).

**TDAD**: its selection is not deterministic at its cap of 50: indexing the same commit twice gave identical selections in 5 of 10 pair-scenarios (sqlglot, 5 pairs; results/b1/VALUERTS_ONLY_SELFTEST.md).

**Suite limit**: 1800 s per suite run (the plain run at P, each scenario's runs, confirmation re-runs), for every project and tool version. A pair in which a suite run hits it is rerun once, whole, at 3600 s (research/v2/b1_limit_rerun.py); the new row replaces the old one and says so (`limit_rerun`: both limits, what hit the first one), the old row goes to the project's superseded.jsonl. The pair is neither recorded as an error nor dropped: whatever the rerun gives, a second timeout included, is its row. Pairs rerun so far: sqlalchemy 4 (8b3f58444c: scenario F's run, then ok, 3c5e31f768: the plain run at P, then ok, baff8f671c: the plain run at P, then ok, 6dfabf42c6: scenario S's run, then ok). **sqlalchemy (user, 2026-12-07)**: from the pair after b4e04dc28f8e on, every suite run of every tool runs at 3600 s from the start, with the same outcome as the rule above (1800 s, then one whole rerun at 3600 s) but without the wasted first attempt; such a row says so (`suite_limit_s`: 3600) and is not rerun. The pairs whose run hit 1800 s before the change stay in the rerun queue. Rows run at 3600 s from the start so far: none yet.

## dask

Proviso: proviso-v2.5.1 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['c5efda39da68c6f2'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 50 pairs, 8 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/8 | 0/30 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.2 / 100.2*, 50 > 100% |
| namerts (provisional) | 49 | 0/7 | 0/19 | 0 / 0 | 0 / 0 | 0 / 0 | 38/47 | 15 | 67.7 | 67.8 | 57.9 | 0 | 68.6 / 57.1*, 14 > 100% |
| proviso | 50 | 0/8 | 0/30 | 0 / 0 | 0 / 0 | 0 / 0 | 43/48 | 0.0 | 11.5 | 24.4 | 57.7 | 9 | 25.0 / 42.3*, 11 > 100% |
| run_all | 50 | 0/8 | 0/30 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 6/8 | 27/30 | 6 / 27 | 6 / 27 | 6 / 27 | 2/48 | 16117.5 | 1.0 | 0.6 | 96.9 | 0 | 0.9 / 1.9*, 0 > 100% |
| testmon | 50 | 0/8 | 0/30 | 0 / 0 | 0 / 0 | 0 / 0 | 40/48 | 1990.5 | 17.7 | 20.5 | 59.4 | 0 | 21.6 / 43.5*, 5 > 100% |
| traditional | 50 | 0/8 | 0/30 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 36.3 | 29 | 100.0 / 62.7*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 50 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.2 / 100.2*, 50 > 100% |
| namerts (provisional) | 49 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 38/47 | 15 | 67.7 | 67.8 | 57.5 | 0 | 68.8 / 58.3*, 14 > 100% |
| proviso | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 43/48 | 0.0 | 15.8 | 27.6 | 57.6 | 9 | 28.2 / 43.9*, 11 > 100% |
| run_all | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 3/48 | 15890.0 | 5.1 | 1.1 | 96.0 | 0 | 1.5 / 4.5*, 0 > 100% |
| testmon | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 40/48 | 1788.5 | 28.1 | 31.4 | 57.3 | 0 | 32.3 / 47.3*, 6 > 100% |
| traditional | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 36.2 | 29 | 100.0 / 64.2*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 969.9 | 482.7 | 1.7 / 1.7 | 1600.8 | 1019.9 | 7.8 |

## datasette

Proviso: proviso-v2.3.2 (52 pairs).

Pairs: 52 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['83a6ccb73a54c1cd'].

Recorder stalls (recwatch): 1; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 52 pairs, 6 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 52 | 0/6 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 47/48 | 0.0 | 100.0 | 100.0 | 1.9 | 0 | 101.4 / 99.4, 51 > 100% |
| namerts (provisional) | 52 | 0/6 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 21/48 | 323.0 | 62.5 | 77.7 | 58.6 | 0 | 80.4 / 66.8, 1 > 100% |
| proviso | 52 | 0/6 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 45/48 | 567.5 | 28.8 | 63.7 | 48.7 | 5 | 65.6 / 60.3, 13 > 100% |
| proviso-fallbacks | 52 | 0/6 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 45/48 | 0.5 | 45.5 | 76.5 | 46.3 | 9 | 77.5 / 61.6, 14 > 100% |
| proviso-files | 52 | 0/6 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 45/48 | 117.0 | 28.5 | 63.1 | 48.7 | 7 | 64.7 / 60.5, 15 > 100% |
| proviso-nameindex | 52 | 0/6 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 45/48 | 318.5 | 45.5 | 76.5 | 47.8 | 5 | 77.5 / 61.4, 14 > 100% |
| proviso-nofixattr | 52 | 0/6 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 45/48 | 641.5 | 21.7 | 55.0 | 48.7 | 4 | 56.5 / 58.9, 13 > 100% |
| proviso-snapshot | 52 | 1/6 | 2/33 | 1 / 2 | 1 / 2 | 1 / 2 | 46/48 | 0.5 | 37.2 | 70.0 | 46.4 | 9 | 71.0 / 58.6, 15 > 100% |
| run_all | 52 | 0/6 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 52 | 4/6 | 31/33 | 4 / 31 | 4 / 31 | 4 / 31 | 8/48 | 2483.5 | 1.9 | 1.2 | 94.2 | 0 | 2.2 / 2.4, 0 > 100% |
| testmon | 52 | 0/6 | 0/33 | 0 / 0 | 1 / 1 | 1 / 1 | 46/48 | 4.0 | 92.6 | 93.7 | 5.4 | 0 | 100.6 / 100.1, 28 > 100% |
| traditional | 52 | 0/6 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 24.5 | 34 | 100.0 / 76.8†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 52 pairs, 0 break a test; flaky failures dropped 1, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 101.4 / 101.5, 52 > 100% |
| namerts (provisional) | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 22/48 | 338.0 | 62.5 | 77.7 | 58.3 | 0 | 81.3 / 67.2, 1 > 100% |
| proviso | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 46/48 | 0.5 | 46.5 | 76.7 | 45.8 | 5 | 77.9 / 62.6, 14 > 100% |
| proviso-fallbacks | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 46/48 | 0.0 | 58.4 | 86.3 | 44.0 | 9 | 87.8 / 64.0, 15 > 100% |
| proviso-files | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 46/48 | 0.0 | 46.2 | 76.5 | 45.7 | 7 | 77.5 / 63.0, 16 > 100% |
| proviso-nameindex | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 46/48 | 0.5 | 58.5 | 86.3 | 45.0 | 5 | 87.9 / 63.9, 15 > 100% |
| proviso-nofixattr | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 46/48 | 210.0 | 30.7 | 64.8 | 45.8 | 4 | 66.5 / 61.4, 14 > 100% |
| proviso-snapshot | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 47/48 | 0.0 | 53.3 | 83.6 | 44.1 | 9 | 84.7 / 61.0, 16 > 100% |
| run_all | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 10/48 | 2380.0 | 3.2 | 3.0 | 92.9 | 0 | 3.8 / 5.6, 0 > 100% |
| testmon | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 46/48 | 4.0 | 94.4 | 95.0 | 5.2 | 0 | 102.0 / 100.4, 31 > 100% |
| traditional | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 22.7 | 34 | 100.0 / 78.9†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 118.8 | 77.5 | 5.9 / 1.3 | 47.2 | 123.2 | 1.7 |

## loguru

Proviso: commit 9e6e45f6da7b (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['07ac6be4b356a695'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 50 pairs, 5 break a test; flaky failures dropped 23, flaky at parent 3

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/5 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 48/49 | 0.0 | 98.2 | 95.3 | 26.7 | 0 | 96.2 / 73.1, 19 > 100% |
| namerts (provisional) | 50 | 1/5 | 17/29 | 1 / 17 | 1 / 17 | 1 / 17 | 38/49 | 92.5 | 19.2 | 14.3 | 59.7 | 0 | 15.9 / 43.4, 6 > 100% |
| proviso | 50 | 0/5 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 38/49 | 513.0 | 12.2 | 30.0 | 62.2 | 9 | 30.3 / 45.6, 10 > 100% |
| proviso-fallbacks | 50 | 1/5 | 17/29 | 1 / 17 | 1 / 17 | 1 / 17 | 38/49 | 1231.5 | 10.6 | 27.0 | 67.6 | 6 | 27.8 / 40.0, 7 > 100% |
| proviso-files | 50 | 0/5 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 38/49 | 513.0 | 12.2 | 30.0 | 62.5 | 9 | 30.3 / 45.5, 10 > 100% |
| proviso-nameindex | 50 | 0/5 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 38/49 | 441.5 | 12.2 | 30.0 | 61.2 | 9 | 30.4 / 46.6, 10 > 100% |
| proviso-nofixattr | 50 | 0/5 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 38/49 | 513.0 | 12.2 | 30.0 | 62.2 | 9 | 30.3 / 45.5, 10 > 100% |
| proviso-snapshot | 50 | 0/5 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 43/49 | 163.0 | 59.5 | 81.1 | 46.4 | 9 | 81.7 / 59.7, 10 > 100% |
| proviso-v2.3.2 | 50 | 0/5 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | n/a | 12.2 | 30.0 | 62.2 | 9 | 30.0 / 45.2†, 0 > 100% |
| run_all | 50 | 0/5 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 3/5 | 26/29 | 3 / 26 | 3 / 26 | 3 / 26 | 15/49 | 1493.0 | 1.5 | 0.0 | 94.0 | 0 | 0.1 / 1.0, 0 > 100% |
| testmon | 50 | 0/5 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 46/49 | 260.0 | 62.5 | 81.5 | 42.1 | 0 | 83.0 / 57.9, 6 > 100% |
| traditional | 50 | 0/5 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 23.0 | 37 | 100.0 / 78.0†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 50 pairs, 4 break a test; flaky failures dropped 19, flaky at parent 4

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 2/4 | 31/33 | 2 / 31 | 2 / 31 | 2 / 31 | 48/49 | 0.0 | 98.2 | 95.5 | 10.9 | 0 | 96.4 / 88.8, 24 > 100% |
| namerts (provisional) | 50 | 2/4 | 31/33 | 2 / 31 | 2 / 31 | 2 / 31 | 38/49 | 120.5 | 26.2 | 42.6 | 56.8 | 0 | 44.0 / 48.6, 7 > 100% |
| proviso | 50 | 0/4 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 39/49 | 424.5 | 15.3 | 43.0 | 55.5 | 9 | 43.4 / 52.5, 12 > 100% |
| proviso-fallbacks | 50 | 0/4 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 39/49 | 697.0 | 14.6 | 32.5 | 58.8 | 6 | 32.9 / 49.0, 10 > 100% |
| proviso-files | 50 | 0/4 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 39/49 | 0.0 | 15.8 | 45.3 | 52.4 | 13 | 45.8 / 55.3, 15 > 100% |
| proviso-nameindex | 50 | 0/4 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 39/49 | 349.0 | 15.5 | 44.1 | 54.5 | 9 | 44.4 / 53.6, 12 > 100% |
| proviso-nofixattr | 50 | 0/4 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 39/49 | 424.5 | 15.3 | 43.0 | 55.5 | 9 | 43.4 / 52.6, 12 > 100% |
| proviso-snapshot | 50 | 0/4 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 44/49 | 53.5 | 67.8 | 92.6 | 40.2 | 9 | 92.8 / 65.7, 13 > 100% |
| proviso-v2.3.2 | 50 | 0/4 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | n/a | 15.3 | 43.0 | 55.5 | 9 | 43.0 / 52.2†, 0 > 100% |
| run_all | 50 | 0/4 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 4/4 | 33/33 | 4 / 33 | 4 / 33 | 4 / 33 | 15/49 | 1396.0 | 5.1 | 0.4 | 89.9 | 0 | 0.4 / 6.7, 0 > 100% |
| testmon | 50 | 0/4 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 46/49 | 74.0 | 70.8 | 86.0 | 30.3 | 0 | 87.9 / 70.4, 13 > 100% |
| traditional | 50 | 0/4 | 0/33 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 19.1 | 37 | 100.0 / 81.7†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 78.1 | 32.2 | 0.6 / 0.2 | 88.8 | 70.3 | 0.2 |

## pvlib

Proviso: proviso-v2.3.2 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['a22c8d188e303cdb'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 50 pairs, 14 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/14 | 0/54 | 0 / 0 | 0 / 0 | 0 / 0 | 45/45 | 0.0 | 100.0 | 100.0 | 8.0 | 0 | 101.7 / 93.8, 46 > 100% |
| namerts (provisional) | 50 | 3/14 | 3/54 | 3 / 3 | 3 / 3 | 3 / 3 | 32/45 | 944.5 | 0.9 | 0.3 | 95.2 | 0 | 2.9 / 10.9, 1 > 100% |
| proviso | 50 | 0/14 | 0/54 | 0 / 0 | 0 / 0 | 0 / 0 | 35/45 | 949.5 | 0.7 | 0.3 | 92.1 | 2 | 2.8 / 11.7, 2 > 100% |
| proviso-fallbacks | 50 | 0/14 | 0/54 | 0 / 0 | 0 / 0 | 0 / 0 | 34/45 | 373.5 | 0.9 | 0.4 | 84.3 | 6 | 3.0 / 17.9, 6 > 100% |
| proviso-files | 50 | 0/14 | 0/54 | 0 / 0 | 0 / 0 | 0 / 0 | 35/45 | 949.5 | 0.7 | 0.3 | 92.1 | 2 | 2.9 / 11.5, 2 > 100% |
| proviso-nameindex | 50 | 0/14 | 0/54 | 0 / 0 | 0 / 0 | 0 / 0 | 35/45 | 742.5 | 0.7 | 0.7 | 86.1 | 2 | 4.1 / 17.5, 5 > 100% |
| proviso-nofixattr | 50 | 0/14 | 0/54 | 0 / 0 | 0 / 0 | 0 / 0 | 35/45 | 949.5 | 0.7 | 0.3 | 92.1 | 2 | 2.9 / 11.6, 2 > 100% |
| proviso-snapshot | 50 | 2/14 | 2/54 | 2 / 2 | 2 / 2 | 2 / 2 | 40/45 | 31.5 | 1.5 | 1.5 | 78.3 | 8 | 2.6 / 28.7, 8 > 100% |
| run_all | 50 | 0/14 | 0/54 | 0 / 0 | 0 / 0 | 0 / 0 | 45/45 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 11/14 | 31/54 | 11 / 31 | 11 / 31 | 11 / 31 | 26/45 | 1293.5 | 0.6 | 0.7 | 96.9 | 0 | 1.0 / 3.3, 0 > 100% |
| testmon | 50 | 2/14 | 2/54 | 2 / 2 | 3 / 3 | 3 / 3 | 43/45 | 895.5 | 1.3 | 1.8 | 91.0 | 0 | 5.7 / 22.3, 0 > 100% |
| traditional | 50 | 0/14 | 0/54 | 0 / 0 | 0 / 0 | 0 / 0 | 45/45 | 0.0 | 100.0 | 100.0 | 37.0 | 31 | 100.0 / 63.1†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 50 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 45/45 | 0.0 | 100.0 | 100.0 | 8.0 | 0 | 102.0 / 94.1, 46 > 100% |
| namerts (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 35/45 | 944.5 | 2.4 | 1.1 | 94.5 | 0 | 4.5 / 12.6, 1 > 100% |
| proviso | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 37/45 | 948.0 | 1.4 | 0.9 | 91.7 | 2 | 4.0 / 13.5, 2 > 100% |
| proviso-fallbacks | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 36/45 | 350.5 | 2.0 | 1.0 | 83.9 | 6 | 3.0 / 19.1, 6 > 100% |
| proviso-files | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 37/45 | 928.0 | 2.7 | 1.9 | 83.8 | 6 | 5.0 / 20.6, 6 > 100% |
| proviso-nameindex | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 37/45 | 742.5 | 2.7 | 1.6 | 85.7 | 2 | 5.9 / 18.9, 5 > 100% |
| proviso-nofixattr | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 37/45 | 948.0 | 1.4 | 0.9 | 91.7 | 2 | 4.2 / 12.9, 2 > 100% |
| proviso-snapshot | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 40/45 | 30.0 | 2.7 | 2.8 | 78.2 | 8 | 3.9 / 29.1, 8 > 100% |
| run_all | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 45/45 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 27/45 | 1215.0 | 3.8 | 1.7 | 96.3 | 0 | 2.0 / 4.2, 0 > 100% |
| testmon | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 44/45 | 880.0 | 3.7 | 4.9 | 87.8 | 0 | 8.9 / 25.2, 0 > 100% |
| traditional | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 45/45 | 0.0 | 100.0 | 100.0 | 37.0 | 31 | 100.0 / 63.2†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 57.6 | 52.5 | 5.6 / 1.1 | 92.5 | 63.1 | 0.5 |

## pygments

Proviso: commit 9e6e45f6da7b (52 pairs).

Pairs: 52 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['7c1d39129f10abf7'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 52 pairs, 8 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 52 | 7/8 | 8/9 | 7 / 8 | 7 / 8 | 7 / 8 | 43/51 | 5301.5 | 0.0 | 0.0 | 99.8 | 0 | 10.0 / 12.3, 0 > 100% |
| namerts (provisional) | 52 | 7/8 | 8/9 | 7 / 8 | 7 / 8 | 7 / 8 | 43/51 | 5305.0 | 0.0 | 0.0 | 100.0 | 0 | 13.9 / 14.2, 0 > 100% |
| proviso | 52 | 0/8 | 0/9 | 0 / 0 | 0 / 0 | 0 / 0 | 50/51 | 5281.0 | 0.3 | 1.9 | 91.5 | 0 | 13.6 / 21.8, 3 > 100% |
| proviso-fallbacks | 52 | 0/8 | 0/9 | 0 / 0 | 0 / 0 | 0 / 0 | 50/51 | 5281.0 | 0.3 | 1.9 | 89.6 | 1 | 10.4 / 19.3, 3 > 100% |
| proviso-files | 52 | 0/8 | 0/9 | 0 / 0 | 0 / 0 | 0 / 0 | 50/51 | 5281.0 | 0.3 | 1.9 | 91.5 | 0 | 11.3 / 19.3, 3 > 100% |
| proviso-nameindex | 52 | 0/8 | 0/9 | 0 / 0 | 0 / 0 | 0 / 0 | 50/51 | 5281.0 | 0.3 | 1.9 | 91.2 | 0 | 10.9 / 19.0, 3 > 100% |
| proviso-nofixattr | 52 | 0/8 | 0/9 | 0 / 0 | 0 / 0 | 0 / 0 | 50/51 | 5281.0 | 0.3 | 1.9 | 91.5 | 0 | 10.9 / 18.1, 3 > 100% |
| proviso-snapshot | 52 | 0/8 | 0/9 | 0 / 0 | 0 / 0 | 0 / 0 | 51/51 | 5222.5 | 1.1 | 3.8 | 89.6 | 1 | 4.9 / 13.3, 1 > 100% |
| proviso-v2.3.2 | 52 | 0/8 | 0/9 | 0 / 0 | 0 / 0 | 0 / 0 | 51/51 | n/a | 0.3 | 1.9 | 91.5 | 0 | 1.9 / 10.4†, 0 > 100% |
| run_all | 52 | 0/8 | 0/9 | 0 / 0 | 0 / 0 | 0 / 0 | 51/51 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 52 | 8/8 | 9/9 | 8 / 9 | 8 / 9 | 8 / 9 | 42/51 | 5144.5 | 3.2 | 0.4 | 99.8 | 0 | 0.9 / 1.8, 0 > 100% |
| testmon | 52 | 4/8 | 4/9 | 4 / 4 | 4 / 4 | 4 / 4 | 49/51 | 5249.5 | 1.1 | 4.7 | 96.5 | 0 | 20.5 / 21.0, 0 > 100% |
| traditional | 52 | 0/8 | 0/9 | 0 / 0 | 0 / 0 | 0 / 0 | 51/51 | 0.0 | 100.0 | 100.0 | 10.3 | 46 | 100.0 / 90.0†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 52 pairs, 2 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 52 | 1/2 | 1/2 | 1 / 1 | 1 / 1 | 1 / 1 | 43/51 | 5301.0 | 0.0 | 0.0 | 99.8 | 0 | 10.3 / 12.0, 0 > 100% |
| namerts (provisional) | 52 | 1/2 | 1/2 | 1 / 1 | 1 / 1 | 1 / 1 | 43/51 | 5305.0 | 0.0 | 0.0 | 100.0 | 0 | 14.1 / 14.5, 0 > 100% |
| proviso | 52 | 0/2 | 0/2 | 0 / 0 | 0 / 0 | 0 / 0 | 50/51 | 5273.5 | 0.5 | 2.2 | 83.7 | 5 | 14.7 / 28.4, 7 > 100% |
| proviso-fallbacks | 52 | 0/2 | 0/2 | 0 / 0 | 0 / 0 | 0 / 0 | 50/51 | 5281.0 | 0.4 | 1.9 | 89.6 | 1 | 10.4 / 19.3, 3 > 100% |
| proviso-files | 52 | 0/2 | 0/2 | 0 / 0 | 0 / 0 | 0 / 0 | 50/51 | 0.0 | 58.2 | 82.7 | 47.7 | 25 | 84.5 / 57.6, 26 > 100% |
| proviso-nameindex | 52 | 0/2 | 0/2 | 0 / 0 | 0 / 0 | 0 / 0 | 50/51 | 5270.5 | 0.5 | 2.2 | 83.4 | 5 | 11.5 / 25.8, 7 > 100% |
| proviso-nofixattr | 52 | 0/2 | 0/2 | 0 / 0 | 0 / 0 | 0 / 0 | 50/51 | 5270.5 | 0.5 | 2.2 | 83.7 | 5 | 11.3 / 26.0, 7 > 100% |
| proviso-snapshot | 52 | 0/2 | 0/2 | 0 / 0 | 0 / 0 | 0 / 0 | 51/51 | 5116.0 | 2.9 | 4.2 | 80.1 | 6 | 6.1 / 22.9, 6 > 100% |
| proviso-v2.3.2 | 52 | 0/2 | 0/2 | 0 / 0 | 0 / 0 | 0 / 0 | 51/51 | n/a | 0.5 | 2.2 | 83.7 | 5 | 2.2 / 18.2†, 0 > 100% |
| run_all | 52 | 0/2 | 0/2 | 0 / 0 | 0 / 0 | 0 / 0 | 51/51 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 52 | 2/2 | 2/2 | 2 / 2 | 2 / 2 | 2 / 2 | 44/51 | 5144.5 | 3.2 | 0.4 | 99.8 | 0 | 0.9 / 1.6, 0 > 100% |
| testmon | 52 | 2/2 | 2/2 | 2 / 2 | 2 / 2 | 2 / 2 | 49/51 | 5249.5 | 1.1 | 4.7 | 96.5 | 0 | 19.2 / 21.2, 0 > 100% |
| traditional | 52 | 0/2 | 0/2 | 0 / 0 | 0 / 0 | 0 / 0 | 51/51 | 0.0 | 100.0 | 100.0 | 10.3 | 46 | 100.0 / 90.0†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 19.5 | 260.7 | 7.8 / 1.5 | 78.6 | 20.5 | 0.7 |

## pylint

Proviso: proviso-v2.3.2 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['bb3742ef662846f2'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 50 pairs, 10 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 2.0 | 99.9 | 100.0 | 9.2 | 0 | 101.5 / 93.6, 46 > 100% |
| namerts (provisional) | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 42/49 | 593.0 | 59.7 | 90.2 | 79.1 | 0 | 93.7 / 67.0, 11 > 100% |
| proviso | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 44/49 | 0.0 | 10.2 | 28.8 | 75.1 | 5 | 29.5 / 45.8, 6 > 100% |
| proviso-fallbacks | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 44/49 | 0.0 | 10.2 | 28.8 | 76.4 | 4 | 29.4 / 45.5, 5 > 100% |
| proviso-files | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 44/49 | 0.0 | 10.2 | 28.8 | 75.4 | 5 | 29.1 / 45.5, 6 > 100% |
| proviso-nameindex | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 44/49 | 0.0 | 25.8 | 50.9 | 70.7 | 5 | 51.2 / 52.4, 8 > 100% |
| proviso-nofixattr | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 44/49 | 0.0 | 10.2 | 28.8 | 75.1 | 5 | 29.4 / 45.6, 6 > 100% |
| proviso-snapshot | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 47/49 | 0.0 | 25.8 | 50.9 | 71.6 | 5 | 51.2 / 52.6, 6 > 100% |
| run_all | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 9/10 | 83/84 | 9 / 83 | 9 / 83 | 9 / 83 | 10/49 | 1478.5 | 3.8 | 16.1 | 92.1 | 0 | 16.4 / 12.2, 0 > 100% |
| testmon | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 48/49 | 430.5 | 28.7 | 39.4 | 78.2 | 0 | 41.2 / 40.0, 0 > 100% |
| traditional | 50 | 0/10 | 0/84 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 39.8 | 27 | 100.0 / 70.1†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 50 pairs, 2 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/2 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 2.0 | 99.9 | 100.0 | 7.2 | 0 | 101.5 / 95.5, 47 > 100% |
| namerts (provisional) | 50 | 0/2 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 42/49 | 593.0 | 59.7 | 90.2 | 79.0 | 0 | 93.1 / 68.1, 10 > 100% |
| proviso | 50 | 0/2 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 45/49 | 0.0 | 40.6 | 51.3 | 73.7 | 5 | 51.4 / 54.8, 6 > 100% |
| proviso-fallbacks | 50 | 1/2 | 4/5 | 1 / 4 | 1 / 4 | 1 / 4 | 45/49 | 0.0 | 33.6 | 48.1 | 75.2 | 4 | 48.2 / 52.2, 5 > 100% |
| proviso-files | 50 | 0/2 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 47/49 | 0.0 | 100.0 | 100.0 | 30.9 | 31 | 100.1 / 78.6, 32 > 100% |
| proviso-nameindex | 50 | 0/2 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 45/49 | 0.0 | 43.3 | 67.9 | 69.3 | 5 | 68.4 / 60.4, 8 > 100% |
| proviso-nofixattr | 50 | 0/2 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 45/49 | 0.0 | 40.6 | 51.3 | 73.7 | 5 | 51.4 / 54.6, 6 > 100% |
| proviso-snapshot | 50 | 0/2 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 48/49 | 0.0 | 43.2 | 66.2 | 70.3 | 5 | 66.7 / 59.5, 6 > 100% |
| run_all | 50 | 0/2 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 2/2 | 5/5 | 2 / 5 | 2 / 5 | 2 / 5 | 10/49 | 1457.5 | 5.4 | 17.5 | 91.5 | 0 | 17.8 / 13.2, 0 > 100% |
| testmon | 50 | 0/2 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 48/49 | 430.5 | 32.6 | 43.6 | 78.0 | 0 | 45.7 / 41.4, 1 > 100% |
| traditional | 50 | 0/2 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 39.8 | 27 | 100.0 / 70.2†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 146.9 | 89.3 | 0.8 / 0.8 | 226.1 | 150.9 | 2.3 |

## seaborn

Proviso: proviso-v2.3.2 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['e500703d5bb7602e'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 50 pairs, 9 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/9 | 0/64 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 26.8 | 0 | 100.3 / 80.7, 36 > 100% |
| namerts (provisional) | 50 | 3/9 | 3/64 | 3 / 3 | 3 / 3 | 3 / 3 | 40/50 | 510.5 | 26.1 | 30.1 | 83.9 | 0 | 30.8 / 39.9, 0 > 100% |
| proviso | 50 | 0/9 | 0/64 | 0 / 0 | 0 / 0 | 0 / 0 | 44/50 | 434.0 | 10.2 | 12.1 | 79.7 | 3 | 12.5 / 30.0, 3 > 100% |
| proviso-fallbacks | 50 | 0/9 | 0/64 | 0 / 0 | 0 / 0 | 0 / 0 | 42/50 | 700.5 | 10.2 | 12.1 | 82.6 | 1 | 12.5 / 28.9, 1 > 100% |
| proviso-files | 50 | 0/9 | 0/64 | 0 / 0 | 0 / 0 | 0 / 0 | 44/50 | 434.0 | 10.2 | 12.1 | 79.7 | 3 | 12.6 / 30.0, 3 > 100% |
| proviso-nameindex | 50 | 0/9 | 0/64 | 0 / 0 | 0 / 0 | 0 / 0 | 44/50 | 236.5 | 10.2 | 12.3 | 77.3 | 3 | 13.2 / 32.8, 4 > 100% |
| proviso-nofixattr | 50 | 0/9 | 0/64 | 0 / 0 | 0 / 0 | 0 / 0 | 44/50 | 434.0 | 10.2 | 12.1 | 79.7 | 3 | 12.5 / 30.0, 3 > 100% |
| proviso-snapshot | 50 | 0/9 | 0/64 | 0 / 0 | 0 / 0 | 0 / 0 | 48/50 | 131.5 | 18.8 | 25.4 | 73.7 | 4 | 25.6 / 36.2, 4 > 100% |
| run_all | 50 | 0/9 | 0/64 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 9/9 | 63/64 | 9 / 63 | 9 / 63 | 9 / 63 | 5/50 | 2199.0 | 2.3 | 0.4 | 94.9 | 0 | 0.6 / 2.9, 0 > 100% |
| testmon | 50 | 0/9 | 0/64 | 0 / 0 | 4 / 4 | 4 / 4 | 46/50 | 725.5 | 20.4 | 26.5 | 77.2 | 0 | 27.6 / 35.7, 0 > 100% |
| traditional | 50 | 0/9 | 0/64 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 39.1 | 28 | 100.0 / 64.5†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 50 pairs, 2 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 26.6 | 0 | 100.4 / 81.1, 36 > 100% |
| namerts (provisional) | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 42/50 | 422.0 | 26.1 | 30.8 | 82.9 | 0 | 31.4 / 41.1, 1 > 100% |
| proviso | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 44/50 | 101.0 | 25.8 | 25.1 | 79.1 | 3 | 26.1 / 34.6, 4 > 100% |
| proviso-fallbacks | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 42/50 | 634.5 | 25.8 | 25.1 | 81.8 | 1 | 26.0 / 33.4, 2 > 100% |
| proviso-files | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 44/50 | 101.0 | 25.8 | 25.1 | 79.1 | 3 | 25.9 / 34.6, 4 > 100% |
| proviso-nameindex | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 44/50 | 77.5 | 25.9 | 26.5 | 76.8 | 3 | 27.3 / 37.1, 4 > 100% |
| proviso-nofixattr | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 44/50 | 101.0 | 25.8 | 25.1 | 79.1 | 3 | 25.8 / 34.6, 4 > 100% |
| proviso-snapshot | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 48/50 | 1.0 | 26.1 | 29.5 | 73.3 | 4 | 29.8 / 39.3, 4 > 100% |
| run_all | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 15/50 | 1453.5 | 10.9 | 13.5 | 90.7 | 0 | 13.9 / 18.9, 0 > 100% |
| testmon | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 553.5 | 26.1 | 29.5 | 75.3 | 0 | 30.9 / 39.2, 2 > 100% |
| traditional | 50 | 0/2 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 38.9 | 28 | 100.0 / 65.8†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 283.9 | 129.0 | 4.2 / 1.4 | 447.4 | 278.8 | 1.3 |

## sphinx

Proviso: proviso-v2.5.1 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['07322e6247b0029e'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 50 pairs, 16 break a test; flaky failures dropped 1, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/16 | 0/813 | 0 / 0 | 0 / 0 | 0 / 0 | 42/42 | 0.0 | 100.0 | 100.0 | 8.0 | 0 | 102.0 / 94.1, 46 > 100% |
| namerts (provisional) | 50 | 3/16 | 3/813 | 0 / 0 | 3 / 3 | 0 / 0 | 15/42 | 1552.0 | 29.9 | 61.8 | 54.0 | 0 | 68.1 / 73.4, 18 > 100% |
| proviso | 50 | 3/16 | 3/813 | 0 / 0 | 3 / 3 | 0 / 0 | 39/42 | 2059.5 | 11.2 | 20.3 | 60.4 | 3 | 24.6 / 42.4*, 6 > 100% |
| run_all | 50 | 0/16 | 0/813 | 0 / 0 | 0 / 0 | 0 / 0 | 42/42 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 30 | 11/16 | 703/813 | 10 / 699 | 11 / 703 | 10 / 699 | 4/22 | 2280.0 | 2.1 | 1.7 | 98.6 | 0 | 2.7 / 2.5, 0 > 100% |
| testmon | 50 | 4/16 | 4/813 | 0 / 0 | 7 / 33 | 7 / 29 | 16/42 | 2066.5 | 11.2 | 19.1 | 65.7 | 0 | 21.5 / 38.8, 5 > 100% |
| traditional | 50 | 0/16 | 0/813 | 0 / 0 | 0 / 0 | 0 / 0 | 42/42 | 0.0 | 100.0 | 100.0 | 9.5 | 45 | 100.0 / 90.5†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 50 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 42/42 | 0.0 | 100.0 | 100.0 | 2.0 | 0 | 102.1 / 100.1, 49 > 100% |
| namerts (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 15/42 | 1552.0 | 30.8 | 62.0 | 51.6 | 0 | 69.0 / 76.1, 19 > 100% |
| proviso | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 39/42 | 2057.5 | 11.4 | 20.6 | 57.5 | 3 | 24.9 / 44.9*, 7 > 100% |
| run_all | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 42/42 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 30 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 4/22 | 2244.0 | 3.7 | 3.2 | 98.0 | 0 | 4.3 / 4.3, 0 > 100% |
| testmon | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 19/42 | 2066.0 | 11.3 | 19.6 | 62.5 | 0 | 22.0 / 41.9, 7 > 100% |
| traditional | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 42/42 | 0.0 | 100.0 | 100.0 | 6.9 | 45 | 100.0 / 92.9†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 100.3 | 107.1 | 14.0 / 2.0 | 192.1 | 114.1 | 2.5 |

## sqlalchemy

Proviso: proviso-v2.5.1 (52 pairs).

Pairs: 52 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['83a6ccb73a54c1cd'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 52 pairs, 5 break a test; flaky failures dropped 6, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 37 (+15 tool did not run) | 0/4 | 0/16 | 0 / 0 | 0 / 0 | 0 / 0 | 36/37 | 0 | 100.0 | 100.0 | 8.0 | 0 | 100.3 / 92.3*, 34 > 100% |
| namerts (provisional) | 37 (+15 tool did not run) | 1/4 | 13/16 | 1 / 13 | 1 / 13 | 1 / 13 | 16/37 | 10204 | 6.5 | 0.4 | 78.9 | 0 | 2.7 / 35.3*, 5 > 100% |
| proviso | 52 | 0/5 | 0/19 | 0 / 0 | 0 / 0 | 0 / 0 | 48/52 | 10056.0 | 6.1 | 2.5 | 64.7 | 9 | 3.3 / 28.6*, 10 > 100% |
| run_all | 52 | 0/5 | 0/19 | 0 / 0 | 0 / 0 | 0 / 0 | 52/52 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 52 | 5/5 | 19/19 | 5 / 19 | 5 / 19 | 5 / 19 | 14/52 | 27522.5 | 0.1 | 0.0 | 99.6 | 0 | 1.3 / 7.6*, 0 > 100% |
| testmon | 52 | 0/5 | 0/19 | 0 / 0 | 0 / 0 | 0 / 0 | 45/52 | 6395.5 | 16.3 | 28.5 | 50.3 | 0 | 39.9 / 53.0*, 14 > 100% |
| traditional | 52 | 0/5 | 0/19 | 0 / 0 | 0 / 0 | 0 / 0 | 52/52 | 0.0 | 100.0 | 100.0 | 25.5 | 37 | 100.0 / 72.3*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 52 pairs, 0 break a test; flaky failures dropped 2, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 37 (+15 tool did not run) | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 36/37 | 0 | 100.0 | 100.0 | 8.0 | 0 | 100.3 / 92.3*, 34 > 100% |
| namerts (provisional) | 37 (+15 tool did not run) | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 16/37 | 10204 | 6.5 | 1.7 | 77.9 | 0 | 3.2 / 35.8*, 5 > 100% |
| proviso | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 10056.0 | 6.3 | 2.7 | 64.6 | 9 | 3.7 / 28.6*, 10 > 100% |
| run_all | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 52/52 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 16/52 | 27408.5 | 0.5 | 0.0 | 99.1 | 0 | 1.4 / 9.7*, 0 > 100% |
| testmon | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 45/52 | 6373.5 | 21.2 | 29.5 | 50.1 | 0 | 43.8 / 54.5*, 15 > 100% |
| traditional | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 52/52 | 0.0 | 100.0 | 100.0 | 25.4 | 37 | 100.0 / 72.4*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 1256.1 | 252.6 | 11.8 / 3.2 | 2395.2 | 1439.5 | 21.8 |

## sqlglot

Proviso: commit 9e6e45f6da7b (52 pairs).

Pairs: 52 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['7c1d39129f10abf7'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 52 pairs, 15 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 52 | 0/15 | 0/21 | 0 / 0 | 0 / 0 | 0 / 0 | 50/52 | 0.0 | 100.0 | 100.0 | 3.8 | 0 | 102.6 / 99.0, 50 > 100% |
| namerts (provisional) | 52 | 2/15 | 2/21 | 2 / 2 | 2 / 2 | 2 / 2 | 13/52 | 129.0 | 84.5 | 97.7 | 61.0 | 0 | 106.7 / 75.0, 31 > 100% |
| proviso | 52 | 0/15 | 0/21 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 800.5 | 12.3 | 74.5 | 46.5 | 10 | 78.4 / 81.3, 16 > 100% |
| proviso-fallbacks | 52 | 0/15 | 0/21 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 800.5 | 12.3 | 74.5 | 46.5 | 10 | 78.0 / 80.8, 13 > 100% |
| proviso-files | 52 | 0/15 | 0/21 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 800.5 | 12.3 | 74.5 | 46.5 | 10 | 78.7 / 81.4, 16 > 100% |
| proviso-nameindex | 52 | 0/15 | 0/21 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 768.5 | 12.3 | 74.5 | 45.8 | 10 | 79.9 / 81.5, 14 > 100% |
| proviso-nofixattr | 52 | 0/15 | 0/21 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 800.5 | 12.3 | 74.5 | 46.5 | 10 | 78.4 / 81.2, 15 > 100% |
| proviso-snapshot | 52 | 0/15 | 0/21 | 0 / 0 | 0 / 0 | 0 / 0 | 50/52 | 85.0 | 26.0 | 84.8 | 36.1 | 10 | 85.0 / 84.2, 23 > 100% |
| proviso-v2.3.2 | 52 | 0/15 | 0/21 | 0 / 0 | 0 / 0 | 0 / 0 | 52/52 | n/a | 12.3 | 74.5 | 46.5 | 10 | 74.5 / 78.2†, 0 > 100% |
| run_all | 52 | 0/15 | 0/21 | 0 / 0 | 0 / 0 | 0 / 0 | 52/52 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 52 | 13/15 | 17/21 | 13 / 17 | 13 / 17 | 13 / 17 | 6/52 | 1249.0 | 3.8 | 1.4 | 97.0 | 0 | 3.8 / 12.1, 0 > 100% |
| testmon | 52 | 1/15 | 1/21 | 1 / 1 | 1 / 1 | 1 / 1 | 37/52 | 92.5 | 25.5 | 45.4 | 45.3 | 0 | 50.7 / 56.4, 22 > 100% |
| traditional | 52 | 0/15 | 0/21 | 0 / 0 | 0 / 0 | 0 / 0 | 52/52 | 0.0 | 100.0 | 100.0 | 13.3 | 44 | 100.0 / 94.5†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 52 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/52 | 0.0 | 100.0 | 100.0 | 3.8 | 0 | 102.7 / 99.2, 50 > 100% |
| namerts (provisional) | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/52 | 129.0 | 84.5 | 97.7 | 60.4 | 0 | 106.6 / 76.2, 31 > 100% |
| proviso | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 800.5 | 16.4 | 78.2 | 46.4 | 10 | 82.2 / 82.7, 16 > 100% |
| proviso-fallbacks | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 800.5 | 16.4 | 78.2 | 46.4 | 10 | 81.5 / 82.2, 16 > 100% |
| proviso-files | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 122.5 | 24.8 | 81.5 | 38.3 | 17 | 82.7 / 84.3, 22 > 100% |
| proviso-nameindex | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 768.5 | 16.4 | 78.2 | 45.7 | 10 | 82.2 / 82.6, 15 > 100% |
| proviso-nofixattr | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/52 | 800.5 | 16.4 | 78.2 | 46.4 | 10 | 82.0 / 82.1, 15 > 100% |
| proviso-snapshot | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/52 | 85.0 | 26.8 | 84.8 | 36.0 | 10 | 85.0 / 84.6, 22 > 100% |
| proviso-v2.3.2 | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 52/52 | n/a | 16.4 | 78.2 | 46.4 | 10 | 78.2 / 79.1†, 0 > 100% |
| run_all | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 52/52 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 10/52 | 1196.5 | 7.5 | 2.6 | 94.7 | 0 | 5.1 / 16.0, 0 > 100% |
| testmon | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 37/52 | 92.5 | 26.3 | 70.5 | 45.1 | 0 | 75.6 / 58.7, 24 > 100% |
| traditional | 52 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 52/52 | 0.0 | 100.0 | 100.0 | 13.3 | 44 | 100.0 / 94.9†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 74.6 | 114.1 | 6.0 / 1.5 | 161.1 | 87.2 | 2.4 |

## sympy

Proviso: proviso-v2.3.2 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['3e9a6f03c1f6e29e'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 50 pairs, 17 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/17 | 0/25 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 2.0 | 0 | 100.5 / 98.5, 49 > 100% |
| namerts (provisional) | 50 | 1/17 | 1/25 | 1 / 1 | 1 / 1 | 1 / 1 | 36/48 | 4318.5 | 24.2 | 48.5 | 74.6 | 0 | 54.7 / 51.8, 9 > 100% |
| proviso | 50 | 0/17 | 0/25 | 0 / 0 | 0 / 0 | 0 / 0 | 38/48 | 12118.5 | 1.6 | 4.2 | 80.8 | 0 | 5.7 / 24.7*, 5 > 100% |
| run_all | 50 | 0/17 | 0/25 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 0 | n/a: did not complete: TDAD's test linking ran out of memory (over 23 GB) | | | | | | | | | | | |
| testmon | 50 | 1/17 | 1/25 | 1 / 1 | 3 / 3 | 3 / 3 | 32/48 | 12741.0 | 0.8 | 3.2 | 86.4 | 0 | 6.2 / 22.6, 0 > 100% |
| traditional | 50 | 0/17 | 0/25 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 25.6 | 37 | 100.0 / 74.7†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 50 pairs, 7 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/7 | 0/14 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.5 / 100.5, 50 > 100% |
| namerts (provisional) | 50 | 3/7 | 3/14 | 3 / 3 | 3 / 3 | 3 / 3 | 40/48 | 4318.5 | 24.2 | 48.5 | 74.6 | 0 | 55.0 / 51.9, 9 > 100% |
| proviso | 50 | 0/7 | 0/14 | 0 / 0 | 0 / 0 | 0 / 0 | 43/48 | 11951.0 | 1.6 | 4.2 | 80.8 | 0 | 5.7 / 25.0*, 5 > 100% |
| run_all | 50 | 0/7 | 0/14 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 0 | n/a: did not complete: TDAD's test linking ran out of memory (over 23 GB) | | | | | | | | | | | |
| testmon | 50 | 3/7 | 3/14 | 3 / 3 | 3 / 3 | 3 / 3 | 34/48 | 12693.0 | 0.9 | 3.2 | 86.4 | 0 | 6.4 / 22.9, 0 > 100% |
| traditional | 50 | 0/7 | 0/14 | 0 / 0 | 0 / 0 | 0 / 0 | 48/48 | 0.0 | 100.0 | 100.0 | 25.6 | 37 | 100.0 / 74.8†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 1141.0 | 1207.8 | 17.0 / 4.6 | 3279.3 | 1429.3 | n/a |

## xarray

Proviso: proviso-v2.5.1 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['34ff57d58e4b01dc'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

### Scenario S (behaviour change): 50 pairs, 3 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/3 | 0/86 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 6.0 | 0 | 101.0 / 94.9*, 47 > 100% |
| namerts (provisional) | 50 | 0/3 | 0/86 | 0 / 0 | 0 / 0 | 0 / 0 | 39/49 | 13.0 | 21.0 | 38.0 | 68.4 | 0 | 39.6 / 46.4*, 10 > 100% |
| proviso | 50 | 0/3 | 0/86 | 0 / 0 | 0 / 0 | 0 / 0 | 46/49 | 0.0 | 8.1 | 15.8 | 65.9 | 8 | 20.5 / 36.8*, 9 > 100% |
| run_all | 50 | 0/3 | 0/86 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 3/3 | 86/86 | 3 / 86 | 3 / 86 | 3 / 86 | 12/49 | 20240.5 | 0.7 | 0.2 | 96.9 | 0 | 1.0 / 1.5*, 0 > 100% |
| testmon | 50 | 0/3 | 0/86 | 0 / 0 | 0 / 0 | 0 / 0 | 42/49 | 6063.0 | 8.1 | 18.3 | 66.0 | 0 | 21.6 / 39.6*, 6 > 100% |
| traditional | 50 | 0/3 | 0/86 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 35.6 | 31 | 100.0 / 64.3*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Scenario F (full commit): 50 pairs, 1 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap | 50 | 0/1 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 3.9 | 0 | 101.2 / 97.0*, 48 > 100% |
| namerts (provisional) | 50 | 0/1 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 40/49 | 13.0 | 21.7 | 38.8 | 67.2 | 0 | 40.8 / 49.2*, 9 > 100% |
| proviso | 50 | 0/1 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 47/49 | 0.0 | 12.9 | 26.3 | 63.6 | 8 | 27.6 / 40.8*, 9 > 100% |
| run_all | 50 | 0/1 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/1 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 13/49 | 17005.0 | 6.7 | 2.4 | 94.6 | 0 | 3.2 / 9.2*, 0 > 100% |
| testmon | 50 | 0/1 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 42/49 | 5664.0 | 12.3 | 32.7 | 64.9 | 0 | 35.5 / 42.4*, 9 > 100% |
| traditional | 50 | 0/1 | 0/4 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 35.3 | 31 | 100.0 / 65.7*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 542.8 | 951.4 | 3.0 / 1.9 | 845.3 | 628.8 | 10.9 |

## End-to-end column

End-to-end % = (selection time + test time of the selected tests) / test time of the universe, per pair; median / mean over the pairs, and how many exceed 100% (results/END_TO_END.md, research/v2/end_to_end.py). Test times are the call phase of each test in P's plain run; ValueRTS's selection time here is its warm call (END_TO_END.md also gives its cold call per change and with the per-base part). * some pairs' times were taken on the side slice or beside other timed work (provisional); † no selection time of its own (test time only); ‡ ValueRTS's selection time from the main-slice gap run (3 pairs); § from the main-slice TOOL_COST run (one pair).


## Adjustments made for other tools

This is the same table in the B1 and B1b reports, from `results/TOOL_ADJUSTMENTS.md` (user, 2026-12-05). It lists
every change the harness makes so that another tool can run, or run as designed, on a project. ValueRTS is never
adjusted (frozen). Where a row was re-scored, its as-is values stay in the row or in `superseded.jsonl`.

| Tool | Project | What was changed | Why | As-is result |
|---|---|---|---|---|
| NameRTS | B1b xarray, sphinx, pylint | Test files that fail to collect at the base are left out of its test-file list (`NAMERTS_EXCLUDE`, `namerts_rerun.py`, option a). Its own logic is unchanged. | Its run is `xargs pytest <test files>`, and pytest stops the whole run at a collection error | Tool did not run (`did_not_run`; left out of its numbers, never counted as a miss). Re-run with the list: 136 rows scored (xarray 104, sphinx 17, pylint 15); 39 still did not run (sphinx 21, pylint 15, xarray 3) |
| EkstaP | B1b xarray, sphinx, pylint | The same filtered test-file list | The same | Tool did not run. Re-run: 175 rows scored (xarray 107, sphinx 38, pylint 30) |
| NameRTS, EkstaP | Every project (the general rule; harness `cfg_excluded.py`, on since 2026-12-05 18:44Z, from each lane's next pair): B1 sqlalchemy from the pair after 91c835abb27b; B1 xarray and held-out networkx from their next pairs, where it leaves nothing out | A test file that the project's own configuration excludes from collection on this Python (conftest.py `collect_ignore` / `collect_ignore_glob`, `norecursedirs`, `--ignore` in addopts, `pytest_ignore_collect` hooks) is not passed to either tool by name. pytest itself is asked, with the tools' pytest command, which files a collection of the test directories reaches. What was left out is recorded per pair (`config_excluded.json`). | Both tools run `xargs -a tests_to_run.txt pytest`, naming each test file on the command line, and pytest collects a named file even when the configuration ignores it. Our own runs collect the directories, where the configuration holds. sqlalchemy's own `test/conftest.py` hides `*_py314.py` (t-strings) on Python below 3.14 (`collect_ignore_glob`). Named on our 3.12, `test/orm/test_tstring_py314.py` and `test/sql/test_tstrings_py314.py` are a SyntaxError that stops the tool's whole run at collection | Tool did not run on sqlalchemy (`did_not_run`, left out of its numbers): the 14 pairs written before the change and the pair in flight at it (91c835abb27b). These are rerun after sqlalchemy finishes, NameRTS in its isolation mode and EkstaP, scored against the stored outcomes (`results/b1/NAMERTS_DID_NOT_RUN.md`). At the stored projects' current commits the rule would also leave out sphinx's `tests/roots/test-inheritance/dummy/test_nested.py` (a test-root fixture, ignored by sphinx's conftest) and sympy's `sympy/plotting/pygletplot/tests/test_plotting.py`. Their finished runs are unchanged; the full rerun applies the rule. Settings reruns, the isolation pilot and the held-out self-test keep the old list, because they compare with the stored rows. |
| NameRTS | B1, every NameRTS project | `compute_coverage`, patched at runtime: a test file that imports nothing from the project depends on itself only (`namerts_driver.py`) | NameBDP fails on such a file's missing graph entry. Its own comment intends the entry to "include itself" | NameBDP stops with an error: no selection |
| NameRTS | B1 sqlalchemy | `test` added as a test directory (`NAMERTS_TEST_DIRS`) | NameRTS recognises test files only under `tests` / `testing` | No test files found: no selection |
| NameRTS | B1 sympy | `NAMERTS_SCOPE` (test files limited to the listed directories; the dependency analysis covers the whole tree). On B1 sympy the list is the whole `sympy` package, so in effect nothing is left out: checked by the verification (2026-12-06), our NameRTS log on 8fcd3ac17435 lists 612 test files, `sympy/testing` included, the same 612 that NameRTS's published run selects there. Not a setup difference; nothing to change for the rerun. (The narrower scopes, e.g. `sympy/functions`, belong to the earlier pipeline runs, not to B1.) | The comparison scores the listed directories' tests | Not run as is (no difference expected) |
| NameRTS | B1 sympy; every other project | Registry-decorator keywords: `{"register"}` for sympy (NameRTS's own per-repository value), empty for every other project | Setting taken from NameRTS's `REGISTRY_DECORATOR_KEYWORDS_REPO` | Not run as is. **dask differs from NameRTS's own value** (see the settings audit below) |
| NameRTS | B1 pvlib | Nothing changed (user, 2026-12-06): NameRTS's own instrumentation blacklist (`spa.py` not instrumented; see the settings audit below) is **not** applied | Our standard is NameRTS's published selection. As run (the blacklist never applied, because our tree folder is not named `pvlib-python`), our NameRTS selection equals the published one on 49 of 50 commits. The rerun with the blacklist (side lane, all 50 pairs, no process killed for memory, as-is check reproduced) gives identical selections on 49 of 50 pairs; on 62535f8cf5cc it selects more (F: 2 → 3 files, 58 → 65 tests; S: 8 → 15 tests) and moves away from the published selection (2 files) | The stored rows are the as-is run; the blacklist run is kept in `results/b1/pvlib/namerts_blacklist.json`, not applied |
| every tool (NameRTS's projects) | B1 loguru, pvlib, pylint, seaborn, sympy, sphinx, xarray, dask | Python 3.13 venvs, with NameRTS's pinned dependencies for 3.13 (`nr-deps-3.13`) | As in NameRTS's own evaluation: older commits break on newer Pythons | — (the same for every tool) |
| every tool (Python against NameRTS's own) | B1 seaborn; B1b xarray, pylint, sphinx | Nothing changed: the difference is recorded only (user, 2026-12-05: no rerun for it). B1 seaborn runs on Python 3.13.18; NameRTS's evaluation runs seaborn on 3.12 (its readme). B1b xarray, pylint and sphinx run on 3.12.16 (the SWE environments); NameRTS's evaluation runs these projects on 3.13 | B1 seaborn got the same 3.13 venv set-up as NameRTS's other projects (row above); B1b runs every SWE environment on one Python, 3.12 (b1b/ENV_NOTES.md, "Python per environment") | — (each project runs every tool on the same Python) |
| testmon | B1 pygments | Its 33 test files without an extension are `--ignore`d in testmon's runs, and their tests count as always selected by testmon (`testmon_ignore_noext`) | testmon 2.2.0 crashes on such a collected file (INTERNALERROR, IndexError in `source_tree.get_file`). These are 33 of 5,339 tests. | testmon crashes: no result |
| testmon | held-out packaging | `-p legacypath -W ignore::pytest.PytestAssertRewriteWarning` for testmon's runs | packaging disables pytest's legacypath plugin, which testmon needs (`config.rootdir`). The re-enabled plugin's rewrite warning is an error under packaging's `filterwarnings` | testmon stops at start-up: no result |
| testmon | held-out packaging | `-m ""` after the project's `-m "not property"` for testmon's runs. The selection is cut to the plain run's tests. | testmon 2.2.0 deactivates its selection whenever `-m` is used | Selection deactivated: all 64,206 tests selected (check pair 56402fd89388; `HELDOUT_REPORT.md`) |
| testmon | B1b pylint, 19 rows (pylint 2.8–2.11) | `-m ""` after setup.cfg's `-m "not acceptance"`. The selection was rerun from the stored databases and cut to the universe (`testmon_pylint_m.py`). | Same as above | Selection deactivated. Counted rows (21), median: 100% of tests and 100% of time (adjusted: 37.5% and 63.4%). Misses: 5 rows, 8 tests or files; visible rule 0 (adjusted: 6 rows, 9; visible rule 1. The new miss is pylint-5136 `test_pylint_config_attr`). The as-is values are in each row (`R.tools.testmon.as_is`). |
| testmon | B1b pytest, 5 rows | Each database re-recorded at F with F installed, then the selection rerun and cut to the universe (`testmon_pytest_rerecord.py`, user-approved, 2026-12-05). The redo rows follow once the redo writes them. | Each database was recorded with another pytest commit installed than at selection, so testmon's package check re-executed everything (`TESTMON_DEACTIVATED.md` c) | All tests selected in 5 of 6 rows. Counted rows (6), median: 100% of tests and 100% of time (adjusted: 47.1% and 65.5%). Misses: 0 rows (adjusted: 1 row, 1 test, also under the visible rule: pytest-11148 `test_doctest_and_normal_imports_with_importlib`). The as-is values are in each row (`R.tools.testmon.as_is`). |
| testmon (scoring) | B1b (the v2.5.1 redo; pylint's `-m` rerun) | Test ids that contain a tree's path are renamed to the plain run's tree before the cut (`TREE_PATH_IDS.md`) | Parametrized ids carry the tree's absolute path, so a selection made in another tree never matches them | Those tests count as not selected |
| TDAD | B1, B1b, B3: the scenarios and counted cases where it missed (an analysis, not a change to any row) | Nothing changed in the rows: TDAD runs with its default cap of 50 tests. Its uncapped selection (`tdad_select.select(..., cap=None)`) was computed beside them on the same base trees and changed files (`tdad_uncapped.py`, user, 2026-12-07) | To separate the cap's effect from TDAD's links | As run (cap 50): a miss in 80 B1 scenarios, 100 B1b and 71 B3 cases. Uncapped: still a miss in 35, 28 and 47, at a median 71%, 82% and 63-83% of the tests (`results/TDAD_UNCAPPED.md`; B1 sqlalchemy's 2 scenarios pending) |
| TDAD | B3 sympy, B1b sympy | Not run: B1's skip (`pipeline.TDAD_SKIP`) now also applies under B3's and B1b's project names (`b3-sympy__sympy`, `b1b-sympy__sympy`; `b3.configure`, `b1b.configure`, user, 2026-12-08), so TDAD's index is not attempted and its selection is recorded with B1's reason | B1 recorded TDAD as "did not complete: TDAD's test linking ran out of memory (over 23 GB)" on sympy. B3 and B1b named the project differently, so the skip did not match and they would have attempted the index (found before any B3 sympy instance reached TDAD: the first one stopped earlier, at the memory cap; no B1b sympy instance has run, so no result changes) | Did not complete (out of memory, B1); no B3 or B1b sympy row has a TDAD selection |
| every tool | B3 and B1b sympy (1.8 to 1.13) | The tests marked slow are left out of every run: `-o addopts= -p noslow` (plug/noslow.py) for the harness's runs (plain run, ValueRTS's and testmon's recordings and selections, ground truth, confirmation reruns); `-p noslow` through `NRTS_PYTEST_ARGS` for NameRTS's and EkstaP's own runs (noslow.py; an environment setting, made 2026-12-08 before any tool ran on these instances; ENV_NOTES.md) | With the whole suite the plain run at the base exceeds the 3,600 s suite limit (1.8, 1.9, 1.11, 1.12 measured); B1's sympy runs without these tests (its pyproject.toml addopts, and `-p noslow`), and SWE-bench's own `bin/test` skips them by default. 158 to 193 tests per version (first instance of each version) | Not run as is: the plain run alone exceeds the suite limit |
| every tool | held-out urllib3 (all 50 pairs, the check pairs included) | `src/urllib3/_version.py` is put into every tree a pair makes at its parent (the plain run, ValueRTS's map, testmon, NameRTS, EkstaP, TDAD), on both sides of the pair. The file is made once per pair at the parent by urllib3's own build hook (`hatchling build -t wheel --hooks-only`, hatch-vcs's `version-file`, in a scratch clone at the parent; build packages from pyproject's build-system, offline from uv's cache, `--exclude-newer 2026-12-01`), stored under `heldout/urllib3/generated/<parent>/` and copied byte for byte. It is kept through `to_parent` by `b1.KEEP_ON_CLEAN` and put back after scenario F's `put_current`. The file is untracked and git-ignored; no tracked file is edited (`heldout_b1.py gen`, user 2026-12-09) | urllib3 writes that file only when it is built, and `urllib3/__init__.py` imports it. A plain checkout lacks it. The selection probe's editable install had written it, so the probe collected; the B1 trees did not | The plain run at the parent stopped at conftest import (exit 4, `No module named 'urllib3._version'`) on all three check pairs, twice each. No tool ran. Each row carries `generated_files` (the file's hash and the trees at the parent that hold it at the pair's end) |

### NameRTS's settings against NameRTS's own configuration (audit, user, 2026-12-05)

This is a read-only comparison. For each per-project option, the settings our driver (`namerts_driver.py`,
`pipeline.nr_env`, the run scripts) passes are compared with NameRTS's own configuration for that project. The
sources are NameRTS @ f1acdae (the version we run): `src/config.py`, `src/evaluate.py` (how its own evaluation calls
NameBDP), `README.md` and `build_env.md`.

- **"Not configured"** means NameRTS has no entry for the project:
  - B1 sqlglot, pygments, datasette, sqlalchemy;
  - B1b flask, pytest;
  - all six held-out projects.
  For these the row gives NameRTS's own default and whether we used it.
- EkstaP is NameRTS's own baseline. Its evaluation runs it with `use_isolation=False`, and it does not use the
  registry keywords. Ours matches on both.

| Option (where in NameRTS) | NameRTS's own setting | Ours | Differs for |
|---|---|---|---|
| Registry-decorator keywords (`REGISTRY_DECORATOR_KEYWORDS_REPO`; used by NameBDP's bytecode analysis) | sympy `{"register"}`, **dask `{"register"}`**, mpl `{"export"}`; empty for xarray, sphinx, pylint, seaborn, pvlib, loguru. Not configured: empty (`REGISTRY_DECORATOR_KEYWORDS = set()`, its default) | sympy `{"register"}`, every other project empty | **B1 dask**. The not-configured projects (held-out included) use NameRTS's default, empty. |
| Isolation and pool size (`ISOLATION_MULTIPROC_N`, NameBDP's `n`: `-n N --dist=isolation` only when n ≠ 1) | Isolated, each test file in its own worker process: sympy 50, dask 40, xarray 40, loguru 40, sphinx 30, seaborn 30, pvlib 30. **pylint 1: one plain pytest process, not isolated.** Not configured: the class default, n = 60, isolated. | `NAMERTS_WORKERS=1` in every run script (B1, B1b, held-out). That is one plain pytest process, never isolated. The logs show `xargs -a tests_to_run.txt pytest` with no `-n`. The driver's docstring says "2 isolated workers", but 2 is only its default, and every run overrides it. | **Every project except pylint** (B1 and B1b pylint match). Held-out projects did *not* get NameRTS's default (isolated, 60). |
| Instrumentation blacklist (`INSTRUMENTATION_BLACKLIST`, keyed on the tree folder's name) | pvlib: `spa.py` is not instrumented (its numba `@jit` functions "can not be instrumented"). The key is the folder name `pvlib-python`. | Our tree folder is `pvlib/trees/b1-nr-w*`, so the blacklist never applied. numba 0.68.1 is installed, so `spa.py` was instrumented. | **B1 pvlib**: left as is (user, 2026-12-06): as run, ours equals the published selection on 49 of 50 commits, and the blacklist moves one commit away from it (row above) |
| Behaviour keyed on the tree's path (`get_test_command`: seaborn `-k "not test_load_datasets and not test_load_cached_datasets"`, sphinx `-k "not test_build_linkcheck"`; `compile_all` exclusions for pylint, loguru, sphinx; xarray's module reload; test-file rules for prefect and pandas) | Applied when the project's name is in the tree path | Our NameRTS trees are `<project>/trees/b1-nr-w*` and `b1b-<repo>/trees/b1-nr-w*`, so each configured project gets its own behaviour. Held-out and other not-configured projects get the defaults (`pytest`, full `compileall`), which are NameRTS's defaults. | none |
| Global options (`PRUNE_CRITICAL_FUNCTIONS`, `PRUNE_NAME_RESOLUTION`, `NUM_DYNAMIC_MONITOR` 500, `DIVIDE_DYNAMIC_IMPORTS`, `SELECT_USE_PARALLEL`) | RQ1 settings: True, True, 500, False, False | Unchanged (the same) | none |
| Python version (README) | 3.13 for every project except seaborn (3.12). Not configured: no setting (its general environment is 3.13). | B1 NameRTS projects 3.13, **seaborn included**. **B1b: 3.12** (the SWE environments). B1 sqlglot, pygments, datasette, sqlalchemy and held-out: 3.12. | **B1 seaborn** (3.13 against 3.12). **B1b xarray, pylint, sphinx** (3.12 against 3.13). |
| Test environment (`build_env.md`) | Its own per-project installs, e.g. dask `.[complete,test]`, pylint `.[all]`, pvlib `pytest==8.4.2` | Our environments (`results/env_check/PC_SETUP.md`); pytest 8.4.1 in the B1 NameRTS venvs | Not compared package by package |

Our own additions (the rows above this section: file list, `compute_coverage`, `NAMERTS_SCOPE`, `NAMERTS_TEST_DIRS`)
are not options of NameRTS.

