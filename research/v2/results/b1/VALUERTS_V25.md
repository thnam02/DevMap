# Phase 2: ValueRTS v2.3.2 beside v2.5.1 (proviso-v2.5.1, frozen)

**Failing tests missed by ValueRTS v2.5.1 so far: 3**: b1 sphinx fdf5411c1c32 S `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`; b1 sphinx dcfaa98e8072 S `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`; b1 sphinx 1156555fcc63 S `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`

Written 2026-12-05 19:48Z by `research/v2/vo_report.py`. v2.5.1 rows: the ValueRTS-only redo (`valuerts_only.py`, tag `v2.5.1`): the pair's map (see each project), the import-time snapshot taken fresh, ValueRTS's selection, its traditional mode and the reference sets from that map; every other tool re-scored from its saved data. Universe: P's plain run. v2.3.2 rows: the stored rows after the whole-file re-score (`wholefile_rescore.py`), on their stored universe (B1 projects finished before 2026-11-29 and B1b: the map's). Both columns expand whole-file entries. Projects run in full on v2.5.1 are read from their own rows. Pairs with a miss / tests missed counts scenario-pairs and failing tests; Full suite counts scenario-pairs that select every test.

**v2.5 is superseded by v2.5.1.** The v2.5 rows (`valuerts-v2.5/`, proviso-v2.5 = 91cdb64) stay on disk, each directory marked `SUPERSEDED.md`, and are not read here. Why: v2.5 counted a name that an imported test helper binds itself as a read of the package's changed value, so it selected tests the change cannot reach. In datasette, `tests/fixtures.py` defines its own `cli`, which matched the changed `datasette.cli` values (3 pairs selected every test at v2.5 against 20%, 20% and 80% at v2.5.1; scenario S median 28.8% of tests at v2.5.1 against 57.2% at v2.5). In pygments, `tests/conftest.py` has its own parameter and local `tokens`, which matched the lexer classes' changed `tokens` (10 scenario-pairs, up to 884 extra tests each). v2.5.1 (proviso-v2.5.1 = 6de5486) no longer counts such names (results/v25/V251_EVAL.md: no failing test lost, every v2.5.1 selection equal to or a subset of v2.5's). It changes the selection only; the recorder is the same, so a pair already redone on v2.5 is re-selected at v2.5.1 on its v2.5 map, and the others record a new map with v2.5.1.

## B1 pvlib

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows on v2.5.1 (of 50 stored): 50 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.7 | 0.3 | 2 of 50 |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.8 | 0.3 | 2 of 50 |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.4 | 0.9 | 2 of 50 |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.7 | 1.0 | 2 of 50 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 31 of 50 | 50 of 50 |
| S | testmon | 3 / 3 | 3 / 3 | 2 / 2 | 2 / 2 | 1.3 | 1.8 | 0 of 50 | 50 of 50 |
| S | NameRTS | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 0.9 | 0.3 | 1 of 50 | 50 of 50 |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 50 | 50 of 50 |
| S | TDAD | 11 / 31 | 11 / 31 | 11 / 31 | 11 / 31 | 0.6 | 0.7 | 0 of 50 | 45 of 50 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 31 of 50 | 50 of 50 |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.7 | 4.9 | 0 of 50 | 50 of 50 |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 2.4 | 1.1 | 1 of 50 | 50 of 50 |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 50 | 50 of 50 |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.8 | 1.7 | 0 of 50 | 45 of 50 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 pygments

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

52 rows on v2.5.1 (of 52 stored): 52 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.3 | 1.9 | 1 of 52 |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.3 | 1.9 | 1 of 52 |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.5 | 2.2 | 6 of 52 |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.5 | 2.2 | 6 of 52 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 52 | 52 of 52 |
| S | testmon | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 | 1.1 | 4.7 | 0 of 52 | 0 of 52 |
| S | NameRTS | 7 / 8 | 7 / 8 | 7 / 8 | 7 / 8 | 0.0 | 0.0 | 0 of 52 | 52 of 52 |
| S | EkstaP | 7 / 8 | 7 / 8 | 7 / 8 | 7 / 8 | 0.0 | 0.0 | 0 of 52 | 52 of 52 |
| S | TDAD | 8 / 9 | 8 / 9 | 8 / 9 | 8 / 9 | 3.2 | 0.4 | 0 of 52 | 52 of 52 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 52 | 52 of 52 |
| F | testmon | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 1.1 | 4.7 | 0 of 52 | 0 of 52 |
| F | NameRTS | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 0.0 | 0.0 | 0 of 52 | 52 of 52 |
| F | EkstaP | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 0.0 | 0.0 | 0 of 52 | 52 of 52 |
| F | TDAD | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 3.2 | 0.4 | 0 of 52 | 52 of 52 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 loguru

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows on v2.5.1 (of 50 stored): 50 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 12.2 | 30.0 | 10 of 50 |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 10.3 | 16.2 | 10 of 50 |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 15.3 | 43.0 | 12 of 50 |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 14.0 | 36.3 | 12 of 50 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 37 of 50 | 50 of 50 |
| S | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 62.5 | 81.5 | 6 of 50 | 50 of 50 |
| S | NameRTS | 1 / 17 | 1 / 17 | 1 / 17 | 1 / 17 | 19.2 | 14.3 | 6 of 50 | 50 of 50 |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 98.2 | 95.3 | 20 of 50 | 50 of 50 |
| S | TDAD | 3 / 26 | 3 / 26 | 3 / 26 | 3 / 26 | 1.5 | 0.0 | 0 of 50 | 49 of 50 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 38 of 50 | 50 of 50 |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 70.8 | 86.0 | 12 of 50 | 50 of 50 |
| F | NameRTS | 2 / 31 | 2 / 31 | 2 / 31 | 2 / 31 | 26.2 | 42.6 | 6 of 50 | 50 of 50 |
| F | EkstaP | 2 / 31 | 2 / 31 | 2 / 31 | 2 / 31 | 98.2 | 95.5 | 24 of 50 | 50 of 50 |
| F | TDAD | 4 / 33 | 4 / 33 | 4 / 33 | 4 / 33 | 5.1 | 0.4 | 0 of 50 | 44 of 50 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 datasette

Recorder stalls (recwatch): 1; a stalled pair's timing is not used for overhead. Pairs marked recorder stalled: 0.

52 rows on v2.5.1 (of 52 stored): 27 on a map recorded with v2.5.1; 25 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 28.8 | 63.7 | 6 of 52 |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 28.8 | 63.7 | 7 of 52 |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 46.5 | 76.7 | 10 of 52 |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 46.5 | 76.7 | 10 of 52 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 34 of 52 | 52 of 52 |
| S | testmon | 1 / 1 | 1 / 1 | 0 / 0 | 0 / 0 | 92.6 | 93.7 | 1 of 52 | 52 of 52 |
| S | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 62.5 | 77.7 | 1 of 52 | 52 of 52 |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 51 of 52 | 52 of 52 |
| S | TDAD | 4 / 31 | 4 / 31 | 4 / 31 | 4 / 31 | 1.9 | 1.1 | 0 of 52 | 37 of 52 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 35 of 52 | 52 of 52 |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 94.4 | 95.0 | 1 of 52 | 52 of 52 |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 62.5 | 77.7 | 1 of 52 | 52 of 52 |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.2 | 3.0 | 0 of 52 | 37 of 52 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead; side slice (nice 19, CPU weight 1): record_s, secs and selection times are not used for overhead.

## B1 sqlglot

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

52 rows on v2.5.1 (of 52 stored): 52 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 12.3 | 74.5 | 10 of 52 |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 15.5 | 70.9 | 10 of 52 |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 16.4 | 78.2 | 10 of 52 |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 21.6 | 71.7 | 10 of 52 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 44 of 52 | 52 of 52 |
| S | testmon | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 25.5 | 45.4 | 0 of 52 | 0 of 52 |
| S | NameRTS | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 84.5 | 97.7 | 0 of 52 | 52 of 52 |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 52 | 52 of 52 |
| S | TDAD | 13 / 17 | 13 / 17 | 13 / 17 | 13 / 17 | 3.8 | 1.4 | 0 of 52 | 50 of 52 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 44 of 52 | 52 of 52 |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 26.3 | 70.5 | 0 of 52 | 0 of 52 |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 84.5 | 97.7 | 0 of 52 | 52 of 52 |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 52 | 52 of 52 |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 7.5 | 2.6 | 0 of 52 | 50 of 52 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 pylint

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows on v2.5.1 (of 50 stored): 7 on a map recorded with v2.5.1; 43 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 10.2 | 28.8 | 5 of 50 |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 8.4 | 19.4 | 5 of 50 |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 40.6 | 51.3 | 5 of 50 |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 38.7 | 49.3 | 5 of 50 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 27 of 50 | 50 of 50 |
| S | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 28.7 | 39.4 | 0 of 50 | 9 of 50 |
| S | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 59.7 | 90.2 | 0 of 50 | 50 of 50 |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 99.9 | 100.0 | 0 of 50 | 50 of 50 |
| S | TDAD | 9 / 83 | 9 / 83 | 9 / 83 | 9 / 83 | 3.8 | 16.1 | 0 of 50 | 37 of 50 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 27 of 50 | 50 of 50 |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 32.6 | 43.6 | 0 of 50 | 10 of 50 |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 59.7 | 90.2 | 0 of 50 | 50 of 50 |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 99.9 | 100.0 | 0 of 50 | 50 of 50 |
| F | TDAD | 2 / 5 | 2 / 5 | 2 / 5 | 2 / 5 | 5.4 | 17.5 | 0 of 50 | 37 of 50 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |

Timing: side slice (1 CPU, nice 19, 2 GB) beside B1 sqlalchemy: record_s, secs and selection times are not used for overhead.

## B1 seaborn

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows on v2.5.1 (of 50 stored): 50 on a map recorded with v2.5.1.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 10.2 | 12.1 | 3 of 50 |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 10.2 | 12.1 | 3 of 50 |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 25.8 | 25.1 | 3 of 50 |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 25.8 | 25.1 | 3 of 50 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 28 of 50 | 50 of 50 |
| S | testmon | 4 / 4 | 4 / 4 | 0 / 0 | 0 / 0 | 20.4 | 26.5 | 0 of 50 | 50 of 50 |
| S | NameRTS | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 26.1 | 30.1 | 0 of 50 | 50 of 50 |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 36 of 50 | 50 of 50 |
| S | TDAD | 9 / 63 | 9 / 63 | 9 / 63 | 9 / 63 | 2.3 | 0.4 | 0 of 50 | 37 of 50 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 28 of 50 | 50 of 50 |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 26.1 | 29.5 | 1 of 50 | 50 of 50 |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 26.1 | 30.8 | 0 of 50 | 50 of 50 |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 36 of 50 | 50 of 50 |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 10.9 | 13.5 | 0 of 50 | 37 of 50 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 sympy

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

v2.5.1 rows: none yet (of 50 stored); queued.

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.6 | 4.2 | 5 of 50 |
| S | v2.5.1 (plain-run universe) | - | - | - | - | - | - | - |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.6 | 4.2 | 5 of 50 |
| F | v2.5.1 (plain-run universe) | - | - | - | - | - | - | - |

## B1 sphinx (run in full on v2.5.1)

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.

**Failing tests missed by ValueRTS v2.5.1: 3** (blocker list below)

- MISS v2.5.1 fdf5411c1c32 S: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- MISS v2.5.1 dcfaa98e8072 S: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- MISS v2.5.1 1156555fcc63 S: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.5.1 (its own run) | 3 / 3 | 0 / 0 | 3 / 3 | 0 / 0 | 11.2 | 20.3 | 4 of 50 |
| F | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 11.4 | 20.6 | 5 of 50 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 45 of 50 | 50 of 50 |
| S | testmon | 7 / 33 | 7 / 29 | 4 / 4 | 0 / 0 | 11.2 | 19.1 | 0 of 50 | 50 of 50 |
| S | NameRTS | 3 / 3 | 0 / 0 | 3 / 3 | 0 / 0 | 29.9 | 61.8 | 16 of 50 | 50 of 50 |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 50 | 50 of 50 |
| S | TDAD | 7 / 591 | 7 / 589 | 7 / 591 | 7 / 589 | 2.1 | 1.7 | 0 of 23 | 50 of 50 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 50 | 50 of 50 |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 11.3 | 19.6 | 2 of 50 | 50 of 50 |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 30.8 | 62.0 | 17 of 50 | 50 of 50 |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 49 of 50 | 50 of 50 |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.7 | 3.3 | 0 of 23 | 50 of 50 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |

Timing: side slice (nice 19, CPU weight 1): record_s, secs and selection times are not used for overhead.

## B1 xarray (run in full on v2.5.1)

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

18 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 10.6 | 31.3 | 2 of 18 |
| F | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 13.1 | 32.0 | 2 of 18 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 13 of 18 | 18 of 18 |
| S | testmon | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 14.4 | 35.5 | 0 of 18 | 18 of 18 |
| S | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 40.2 | 62.5 | 0 of 18 | 18 of 18 |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 17 of 18 | 18 of 18 |
| S | TDAD | 2 / 59 | 2 / 59 | 2 / 59 (9 not yet re-scored) | 2 / 59 | 0.5 | 0.2 | 0 of 18 | 18 of 18 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 18 of 18 | 18 of 18 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 13 of 18 | 18 of 18 |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 19.1 | 36.4 | 0 of 18 | 18 of 18 |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 40.2 | 62.5 | 0 of 18 | 18 of 18 |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 17 of 18 | 18 of 18 |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 4.9 | 1.3 | 0 of 18 | 18 of 18 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 (9 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 18 of 18 | 18 of 18 |

## B1 dask (run in full on v2.5.1)

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

49 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 11.5 | 23.2 | 11 of 49 |
| F | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 15.7 | 28.2 | 11 of 49 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 28 of 49 | 49 of 49 |
| S | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 9.6 | 13.5 | 0 of 49 | 49 of 49 |
| S | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 67.7 | 71.7 | 10 of 48 | 49 of 49 |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 49 of 49 | 49 of 49 |
| S | TDAD | 5 / 25 | 5 / 25 | 5 / 25 | 5 / 25 | 1.0 | 0.5 | 0 of 49 | 49 of 49 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 49 of 49 | 49 of 49 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 28 of 49 | 49 of 49 |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 30.4 | 48.5 | 1 of 49 | 49 of 49 |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 67.7 | 71.7 | 10 of 48 | 49 of 49 |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 49 of 49 | 49 of 49 |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 5.5 | 1.1 | 0 of 49 | 49 of 49 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 49 of 49 | 49 of 49 |

## B1 sqlalchemy (run in full on v2.5.1)

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

15 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| S | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 6.3 | 3.7 | 2 of 15 |
| F | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 6.4 | 3.8 | 2 of 15 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 10 of 15 | 15 of 15 |
| S | testmon | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 29.7 | 32.3 | 2 of 15 | 15 of 15 |
| S | NameRTS | 1 / 3 | 1 / 3 | 1 / 3 (7 not yet re-scored) | 1 / 3 | 0.0 | 0.0 | 0 of 15 | 15 of 15 |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 14 of 15 | 15 of 15 |
| S | TDAD | 1 / 3 | 1 / 3 | 1 / 3 (7 not yet re-scored) | 1 / 3 | 0.2 | 0.0 | 0 of 15 | 15 of 15 |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 15 of 15 | 15 of 15 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 10 of 15 | 15 of 15 |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 31.2 | 32.4 | 2 of 15 | 15 of 15 |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 1.3 | 0.3 | 0 of 15 | 15 of 15 |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 14 of 15 | 15 of 15 |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 0.7 | 0.1 | 0 of 15 | 15 of 15 |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 (7 not yet re-scored) | 0 / 0 | 100.0 | 100.0 | 15 of 15 | 15 of 15 |

## B1b (all repositories)

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

264 rows on v2.5.1 (of 270 stored): 264 on a map recorded with v2.5.1.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|---|---|---|
| R | v2.3.2 (stored universe) | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 16.0 | 56.1 | 42 of 270 |
| R | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 9.4 | 33.4 | 49 of 264 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|---|---|---|
| R | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 137 of 264 | 264 of 264 |
| R | testmon | 17 / 26 | 17 / 26 | 3 / 4 | 3 / 4 | 24.9 | 41.1 | 0 of 262 | 138 of 264 |
| R | NameRTS | 45 / 1130 | 45 / 1130 | 45 / 1130 | 45 / 1130 | 30.6 | 38.1 | 6 of 263 | 0 of 264 |
| R | EkstaP | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 100.0 | 100.0 | 136 of 264 | 0 of 264 |
| R | TDAD | 177 / 1841 | 177 / 1841 | 177 / 1841 | 177 / 1841 | 2.9 | 2.0 | 0 of 264 | 204 of 264 |
| R | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 264 of 264 | 264 of 264 |

Timing: side slice (1 CPU, nice 19, 2 GB) beside B1 sqlalchemy: record_s, secs and selection times are not used for overhead; side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead; side slice lane 2 (1 CPU, nice 19, 2 GB, 1 recording process) beside B1 sqlalchemy: record_s, secs and selection times are not used for overhead.

