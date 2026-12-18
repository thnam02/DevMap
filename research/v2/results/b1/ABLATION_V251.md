# RQ2 ablation on v2.5.1 (proviso-v2.5.1, frozen)

Written 2026-12-18 07:41Z by `research/v2/abl251.py`. Selection only, from each pair's v2.5.1 map (a pair re-selected at v2.5.1 on its v2.5 redo map uses that map: the recorder is the same), on the row's universe and confirmed failures, one part off at a time. `all on` is v2.5.1 itself; its check against the row's own ValueRTS selection is given per project. Per scenario: median % of tests and % of test time selected; Full suite: scenario-pairs that select every test (S / F); Missed: scenario-pairs with a missed failing test / failing tests missed (S and F together). The v2.3.2 ablation (tools `proviso-<variant>` in the B1 rows) is not used for this table (ABLATION.md).

For sphinx, xarray, dask and sqlalchemy (run in full on v2.5.1) the `volatile off` row against `all on` is the comparison that shows what the run-varying mechanism does on real commits.

## pvlib

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

50 of 50 pairs; maps: its v2.5 redo map (same recorder) 50. All on reproduces the row's ValueRTS selection in 100 of 100 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 0.8 | 0.3 | 1.7 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 |
| import-time snapshot | 1.5 | 1.5 | 2.7 | 2.8 | 8 / 8 | 2 / 2 | 2 / 2 |
| per-test file records | 0.8 | 0.3 | 3.0 | 2.3 | 2 / 6 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 0.8 | 0.7 | 3.0 | 2.3 | 5 / 5 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 1.1 | 0.4 | 2.4 | 1.2 | 6 / 6 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 0.8 | 0.3 | 1.7 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 31 / 31 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 0.8 | 0.3 | 1.4 | 0.9 | 2 / 2 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 0.8 | 0.3 | 1.7 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 0.8 | 0.3 | 1.7 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 0.8 | 0.3 | 1.7 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 0.7 | 0.3 | 1.6 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 |

Volatile off against all on: 0 of 100 scenario-pairs select differently.

## pygments

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

52 of 52 pairs; maps: its v2.5 redo map (same recorder) 52. All on reproduces the row's ValueRTS selection in 104 of 104 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 0.3 | 1.9 | 0.5 | 2.2 | 1 / 6 | 0 / 0 | 0 / 0 |
| import-time snapshot | 1.0 | 3.8 | 2.9 | 4.2 | 1 / 6 | 0 / 0 | 0 / 0 |
| per-test file records | 0.3 | 1.9 | 69.7 | 82.7 | 1 / 25 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 0.3 | 1.9 | 0.5 | 2.2 | 1 / 6 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 0.3 | 1.9 | 0.4 | 1.9 | 2 / 2 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 0.3 | 1.9 | 0.5 | 2.2 | 0 / 5 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 46 / 46 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 0.3 | 1.9 | 0.5 | 2.2 | 1 / 6 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 0.3 | 1.9 | 0.5 | 2.2 | 1 / 6 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 0.3 | 1.9 | 0.5 | 2.2 | 1 / 6 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 0.3 | 1.9 | 0.5 | 2.2 | 1 / 6 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 0.3 | 1.9 | 0.5 | 2.2 | 1 / 6 | 0 / 0 | 0 / 0 |

Volatile off against all on: 0 of 104 scenario-pairs select differently.

## loguru

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

50 of 50 pairs; maps: its v2.5 redo map (same recorder) 50. All on reproduces the row's ValueRTS selection in 100 of 100 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 |
| import-time snapshot | 59.5 | 74.9 | 67.8 | 92.4 | 10 / 12 | 0 / 0 | 0 / 0 |
| per-test file records | 10.3 | 16.2 | 14.7 | 38.6 | 10 / 15 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 10.3 | 16.2 | 14.3 | 37.4 | 11 / 13 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 8.7 | 14.5 | 13.5 | 18.5 | 7 / 10 | 1 / 17 | 1 / 17 |
| fixture attribution (map emulated) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 37 / 38 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 |

Volatile off against all on: 0 of 100 scenario-pairs select differently.

## datasette

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 1; a stalled pair's timing is not used for overhead.

52 of 52 pairs; maps: its v2.5 redo map (same recorder) 25, recorded with v2.5.1 27. All on reproduces the row's ValueRTS selection in 104 of 104 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 28.8 | 63.7 | 46.5 | 76.7 | 7 / 10 | 0 / 0 | 0 / 0 |
| import-time snapshot | 37.2 | 70.0 | 53.3 | 83.6 | 9 / 11 | 1 / 2 | 1 / 2 |
| per-test file records | 28.5 | 63.1 | 46.2 | 76.5 | 9 / 12 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 45.5 | 76.5 | 58.5 | 86.7 | 9 / 11 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 45.5 | 76.5 | 58.4 | 86.7 | 9 / 11 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 21.7 | 55.0 | 30.7 | 64.8 | 5 / 9 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 34 / 35 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 28.8 | 63.7 | 46.5 | 76.7 | 6 / 9 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 28.8 | 63.7 | 46.5 | 76.7 | 7 / 10 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 57.2 | 86.6 | 58.6 | 90.6 | 10 / 13 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 28.8 | 63.7 | 46.5 | 76.7 | 7 / 10 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 28.8 | 63.7 | 46.5 | 76.7 | 7 / 10 | 0 / 0 | 0 / 0 |

Volatile off against all on: 0 of 104 scenario-pairs select differently.

## sqlglot

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

52 of 52 pairs; maps: its v2.5 redo map (same recorder) 52. All on reproduces the row's ValueRTS selection in 104 of 104 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 |
| import-time snapshot | 28.8 | 82.0 | 29.7 | 82.1 | 10 / 10 | 0 / 0 | 0 / 0 |
| per-test file records | 15.5 | 70.9 | 25.0 | 80.3 | 10 / 17 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 12.4 | 63.2 | 16.3 | 64.0 | 10 / 10 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 44 / 44 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 15.5 | 70.9 | 21.5 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 |

Volatile off against all on: 0 of 104 scenario-pairs select differently.

## pylint

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

50 of 50 pairs; maps: its v2.5 redo map (same recorder) 43, recorded with v2.5.1 7. All on reproduces the row's ValueRTS selection in 100 of 100 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 8.4 | 19.4 | 38.7 | 49.3 | 5 / 5 | 0 / 0 | 0 / 0 |
| import-time snapshot | 23.9 | 40.0 | 43.5 | 56.0 | 5 / 5 | 0 / 0 | 0 / 0 |
| per-test file records | 8.4 | 19.4 | 100.0 | 100.0 | 5 / 31 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 23.9 | 40.0 | 43.5 | 58.0 | 7 / 7 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 8.4 | 19.4 | 31.8 | 46.4 | 4 / 4 | 1 / 4 | 1 / 4 |
| fixture attribution (map emulated) | 8.4 | 19.4 | 38.7 | 49.3 | 5 / 5 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 27 / 27 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 8.4 | 19.4 | 38.7 | 49.3 | 5 / 5 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 8.4 | 19.4 | 38.7 | 49.3 | 5 / 5 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 8.4 | 19.4 | 38.7 | 49.3 | 5 / 5 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 8.4 | 19.4 | 38.7 | 49.3 | 5 / 5 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 8.4 | 19.4 | 38.7 | 49.3 | 5 / 5 | 0 / 0 | 0 / 0 |

Volatile off against all on: 0 of 100 scenario-pairs select differently.

## seaborn

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

50 of 50 pairs; maps: recorded with v2.5.1 50. All on reproduces the row's ValueRTS selection in 100 of 100 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 10.2 | 12.1 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 |
| import-time snapshot | 18.8 | 25.4 | 26.1 | 29.5 | 4 / 4 | 0 / 0 | 0 / 0 |
| per-test file records | 10.2 | 12.1 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 10.2 | 12.3 | 25.9 | 26.5 | 4 / 4 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 10.2 | 12.1 | 25.8 | 25.1 | 1 / 1 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 10.2 | 12.1 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 28 / 28 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 10.2 | 12.1 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 10.2 | 12.1 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 10.2 | 12.1 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 10.2 | 12.1 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 10.2 | 12.1 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 |

Volatile off against all on: 0 of 100 scenario-pairs select differently.

## sympy

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

Not run yet (50 v2.5.1 rows).

## sphinx

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

50 of 50 pairs; maps: the pair's own map (run in full on v2.5.1) 50. All on reproduces the row's ValueRTS selection in 100 of 100 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 11.2 | 20.3 | 11.4 | 20.6 | 4 / 5 | 3 / 3 | 0 / 0 |
| import-time snapshot | 11.7 | 23.6 | 12.2 | 24.8 | 11 / 12 | 3 / 3 | 0 / 0 |
| per-test file records | 11.2 | 20.6 | 12.0 | 21.5 | 6 / 9 | 3 / 3 | 0 / 0 |
| name index (callers, bindings) | 14.1 | 22.9 | 18.0 | 25.8 | 9 / 10 | 3 / 3 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 11.1 | 20.9 | 11.4 | 21.3 | 10 / 11 | 3 / 3 | 0 / 0 |
| fixture attribution (map emulated) | 11.2 | 20.3 | 11.4 | 20.6 | 3 / 4 | 3 / 3 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 45 / 46 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 11.2 | 20.3 | 11.4 | 20.6 | 4 / 5 | 3 / 3 | 0 / 0 |
| class names a test names (v2.5) | 11.2 | 20.3 | 11.4 | 20.6 | 4 / 5 | 3 / 3 | 0 / 0 |
| test helper's own names (v2.5.1) | 11.2 | 20.3 | 11.4 | 20.6 | 4 / 5 | 3 / 3 | 0 / 0 |
| run-varying values (v2.5) | 39.6 | 92.3 | 39.7 | 92.4 | 4 / 5 | 3 / 3 | 0 / 0 |
| docstrings made at import (v2.5) | 11.2 | 20.3 | 11.4 | 20.6 | 4 / 5 | 3 / 3 | 0 / 0 |

Volatile off against all on: 82 of 100 scenario-pairs select differently (median +662 tests where they differ).

## xarray

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

50 of 50 pairs; maps: the pair's own map (run in full on v2.5.1) 50. All on reproduces the row's ValueRTS selection in 100 of 100 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 |
| import-time snapshot | 12.3 | 33.7 | 13.9 | 33.8 | 9 / 10 | 0 / 0 | 0 / 0 |
| per-test file records | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 10.7 | 31.3 | 13.4 | 32.1 | 13 / 14 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 9.6 | 23.5 | 13.0 | 31.1 | 10 / 11 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 4.5 | 13.3 | 11.4 | 21.0 | 5 / 6 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 31 / 31 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 11.0 | 33.4 | 13.2 | 33.9 | 9 / 10 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 |

Volatile off against all on: 43 of 100 scenario-pairs select differently (median +141 tests where they differ).

## dask

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

50 of 50 pairs; maps: the pair's own map (run in full on v2.5.1) 50. All on reproduces the row's ValueRTS selection in 100 of 100 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 11.5 | 24.4 | 15.8 | 27.6 | 11 / 11 | 0 / 0 | 0 / 0 |
| import-time snapshot | 47.8 | 72.3 | 47.8 | 72.3 | 11 / 11 | 0 / 0 | 0 / 0 |
| per-test file records | 11.5 | 24.3 | 15.7 | 27.6 | 11 / 11 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 11.5 | 24.4 | 15.8 | 27.6 | 11 / 11 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 11.5 | 24.4 | 15.8 | 27.6 | 11 / 11 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 11.5 | 24.4 | 15.7 | 27.6 | 10 / 10 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 29 / 29 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 11.5 | 24.4 | 15.8 | 27.6 | 11 / 11 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 11.5 | 24.4 | 15.8 | 27.6 | 11 / 11 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 11.5 | 24.4 | 15.8 | 27.6 | 11 / 11 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 100.0 | 100.0 | 100.0 | 100.0 | 27 / 27 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 11.5 | 24.4 | 14.8 | 27.6 | 11 / 11 | 0 / 0 | 0 / 0 |

Volatile off against all on: 36 of 100 scenario-pairs select differently (median +14094 tests where they differ).

## sqlalchemy

Recorder stalls (recwatch, results/recorder_stalls.jsonl): 0.

1 of 52 pairs; maps: the pair's own map (run in full on v2.5.1) 1. All on reproduces the row's ValueRTS selection in 2 of 2 scenario-pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | Missed, order-dependent tests excluded |
|---|---|---|---|---|---|---|---|
| all on | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| per-test file records | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 0.2 | 2.0 | 0.7 | 2.3 | 0 / 0 | 0 / 0 | 0 / 0 |

Volatile off against all on: 0 of 2 scenario-pairs select differently.

## Worker recording (mprecord): not switchable offline

Worker recording is a recorder part, so it cannot be turned off on a saved map. The result already measured with three maps recorded from the same parents (results/v25/mpshare_eval.md; recorder v2.5-dev 28cdcbe, not v2.5.1) is repeated here:

| Project | Variant | S: median % tests / % time | F: median % tests / % time | Missed failing tests (S+F, pairs) |
|---|---|---|---|---|
| sqlglot | v2.3.2 map as stored | 0 of 0 | 12.3 / 74.5 | 16.4 / 78.2 |
| sqlglot | v2.5, PROVISO_OFF=mpshare | 0 of 0 | 15.5 / 71.6 | 21.8 / 73.6 |
| sqlglot | v2.5 default (28cdcbe) | 0 of 47 | 15.5 / 70.9 | 21.5 / 71.7 |
| loguru | v2.3.2 map as stored | 0 of 0 | 12.2 / 30.0 | 15.3 / 43.0 |
| loguru | v2.5, PROVISO_OFF=mpshare | 0 of 0 | 10.3 / 16.2 | 14.0 / 36.3 |
| loguru | v2.5 default (28cdcbe) | 0 of 0 | 10.3 / 16.2 | 14.0 / 36.3 |

