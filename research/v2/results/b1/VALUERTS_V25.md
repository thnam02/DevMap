# Phase 2: ValueRTS v2.3.2 beside v2.5.1 (proviso-v2.5.1, frozen)

**Failing tests missed by ValueRTS v2.5.1 so far: 3**: b1 sphinx fdf5411c1c32 S `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`; b1 sphinx dcfaa98e8072 S `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`; b1 sphinx 1156555fcc63 S `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`

Written 2026-12-18 07:38Z by `research/v2/vo_report.py`. v2.5.1 rows: the ValueRTS-only redo (`valuerts_only.py`, tag `v2.5.1`): the pair's map (see each project), the import-time snapshot taken fresh, ValueRTS's selection, its traditional mode and the reference sets from that map; every other tool re-scored from its saved data. Universe: P's plain run. v2.3.2 rows: the stored rows after the whole-file re-score (`wholefile_rescore.py`), on their stored universe (B1 projects finished before 2026-11-29 and B1b: the map's). Both columns expand whole-file entries. Projects run in full on v2.5.1 are read from their own rows. Pairs with a miss / tests missed counts scenario-pairs and failing tests; Full suite counts scenario-pairs that select every test.

End-to-end % = (selection time + test time of the selected tests) / test time of the universe, per pair; median / mean over the pairs, and how many exceed 100% (results/END_TO_END.md, research/v2/end_to_end.py). Test times are the call phase of each test in P's plain run; ValueRTS's selection time here is its warm call (END_TO_END.md also gives its cold call per change and with the per-base part). * some pairs' times were taken on the side slice or beside other timed work (provisional); † no selection time of its own (test time only); ‡ ValueRTS's selection time from the main-slice gap run (3 pairs); § from the main-slice TOOL_COST run (one pair).

**v2.5 is superseded by v2.5.1.** The v2.5 rows (`valuerts-v2.5/`, proviso-v2.5 = 91cdb64) stay on disk, each directory marked `SUPERSEDED.md`, and are not read here. Why: v2.5 counted a name that an imported test helper binds itself as a read of the package's changed value, so it selected tests the change cannot reach. In datasette, `tests/fixtures.py` defines its own `cli`, which matched the changed `datasette.cli` values (3 pairs selected every test at v2.5 against 20%, 20% and 80% at v2.5.1; scenario S median 28.8% of tests at v2.5.1 against 57.2% at v2.5). In pygments, `tests/conftest.py` has its own parameter and local `tokens`, which matched the lexer classes' changed `tokens` (10 scenario-pairs, up to 884 extra tests each). v2.5.1 (proviso-v2.5.1 = 6de5486) no longer counts such names (results/v25/V251_EVAL.md: no failing test lost, every v2.5.1 selection equal to or a subset of v2.5's). It changes the selection only; the recorder is the same, so a pair already redone on v2.5 is re-selected at v2.5.1 on its v2.5 map, and the others record a new map with v2.5.1.

**Not-run entries** (from 2026-12-17, audit A1): a tool whose own run did not run (`did_not_run` on its entry: NameRTS's run interrupted at collection) is left out of that tool's numbers, never counted as a miss, as in every other report; this file counted those entries before.

## B1 pvlib

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows on v2.5.1 (of 50 stored): 50 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.7 | 0.3 | 2 of 50 | 2.8 / 11.7, 2 > 100% |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.8 | 0.3 | 2 of 50 | 0.4 / 9.4‡, 2 > 100% |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.4 | 0.9 | 2 of 50 | 4.0 / 13.5, 2 > 100% |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.7 | 1.0 | 2 of 50 | 1.2 / 10.9‡, 2 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 31 of 50 | 50 of 50 | 100.0 / 63.1†, 0 > 100% |
| S | testmon | 3 / 3 | 3 / 3 | 2 / 2 | 2 / 2 | 1.3 | 1.8 | 0 of 50 | 50 of 50 | 5.7 / 22.3, 0 > 100% |
| S | NameRTS | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 0.9 | 0.3 | 1 of 50 | 50 of 50 | 2.9 / 10.9, 1 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 50 | 50 of 50 | 101.7 / 93.8, 46 > 100% |
| S | TDAD | 11 / 31 | 11 / 31 | 11 / 31 | 11 / 31 | 0.6 | 0.7 | 0 of 50 | 45 of 50 | 1.0 / 3.3, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 31 of 50 | 50 of 50 | 100.0 / 63.2†, 0 > 100% |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.7 | 4.9 | 0 of 50 | 50 of 50 | 8.9 / 25.2, 0 > 100% |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 2.4 | 1.1 | 1 of 50 | 50 of 50 | 4.5 / 12.6, 1 > 100% |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 50 | 50 of 50 | 102.0 / 94.1, 46 > 100% |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.8 | 1.7 | 0 of 50 | 45 of 50 | 2.0 / 4.2, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 pygments

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

52 rows on v2.5.1 (of 52 stored): 52 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.3 | 1.9 | 1 of 52 | 1.9 / 10.4†, 0 > 100% |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.3 | 1.9 | 1 of 52 | 24.6 / 31.9‡, 3 > 100% |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.5 | 2.2 | 6 of 52 | 2.2 / 18.2†, 0 > 100% |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.5 | 2.2 | 6 of 52 | 24.9 / 39.7‡, 7 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 52 | 52 of 52 | 100.0 / 90.0†, 0 > 100% |
| S | testmon | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 | 1.1 | 4.7 | 0 of 52 | 0 of 52 | 20.5 / 21.0, 0 > 100% |
| S | NameRTS | 7 / 8 | 7 / 8 | 7 / 8 | 7 / 8 | 0.0 | 0.0 | 0 of 52 | 52 of 52 | 13.9 / 14.2, 0 > 100% |
| S | EkstaP | 7 / 8 | 7 / 8 | 7 / 8 | 7 / 8 | 0.0 | 0.0 | 0 of 52 | 52 of 52 | 10.0 / 12.3, 0 > 100% |
| S | TDAD | 8 / 9 | 8 / 9 | 8 / 9 | 8 / 9 | 3.2 | 0.4 | 0 of 52 | 52 of 52 | 0.9 / 1.8, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 52 | 52 of 52 | 100.0 / 90.0†, 0 > 100% |
| F | testmon | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 1.1 | 4.7 | 0 of 52 | 0 of 52 | 19.2 / 21.2, 0 > 100% |
| F | NameRTS | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 0.0 | 0.0 | 0 of 52 | 52 of 52 | 14.1 / 14.5, 0 > 100% |
| F | EkstaP | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 0.0 | 0.0 | 0 of 52 | 52 of 52 | 10.3 / 12.0, 0 > 100% |
| F | TDAD | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 3.2 | 0.4 | 0 of 52 | 52 of 52 | 0.9 / 1.6, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 | 100.0 / 100.0, 0 > 100% |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 loguru

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows on v2.5.1 (of 50 stored): 50 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 12.2 | 30.0 | 10 of 50 | 30.0 / 45.2†, 0 > 100% |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 10.3 | 16.2 | 10 of 50 | 16.4 / 39.4‡, 10 > 100% |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 15.3 | 43.0 | 12 of 50 | 43.0 / 52.2†, 0 > 100% |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 14.0 | 36.3 | 12 of 50 | 36.6 / 46.4‡, 12 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 37 of 50 | 50 of 50 | 100.0 / 76.9†, 0 > 100% |
| S | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 62.5 | 81.5 | 6 of 50 | 50 of 50 | 83.0 / 57.9, 6 > 100% |
| S | NameRTS | 1 / 17 | 1 / 17 | 1 / 17 | 1 / 17 | 19.2 | 14.3 | 6 of 50 | 50 of 50 | 15.9 / 43.4, 6 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 98.2 | 95.3 | 20 of 50 | 50 of 50 | 96.2 / 73.1, 19 > 100% |
| S | TDAD | 3 / 26 | 3 / 26 | 3 / 26 | 3 / 26 | 1.5 | 0.0 | 0 of 50 | 49 of 50 | 0.1 / 1.0, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 38 of 50 | 50 of 50 | 100.0 / 80.7†, 0 > 100% |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 70.8 | 86.0 | 12 of 50 | 50 of 50 | 87.9 / 70.4, 13 > 100% |
| F | NameRTS | 2 / 31 | 2 / 31 | 2 / 31 | 2 / 31 | 26.2 | 42.6 | 6 of 50 | 50 of 50 | 44.0 / 48.6, 7 > 100% |
| F | EkstaP | 2 / 31 | 2 / 31 | 2 / 31 | 2 / 31 | 98.2 | 95.5 | 24 of 50 | 50 of 50 | 96.4 / 88.8, 24 > 100% |
| F | TDAD | 4 / 33 | 4 / 33 | 4 / 33 | 4 / 33 | 5.1 | 0.4 | 0 of 50 | 44 of 50 | 0.4 / 6.7, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 datasette

Recorder stalls (recwatch): 1; a stalled pair's timing is not used for overhead. Pairs marked recorder stalled: 0.

52 rows on v2.5.1 (of 52 stored): 27 on a map recorded with v2.5.1; 25 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 28.8 | 63.7 | 6 of 52 | 65.6 / 60.3, 13 > 100% |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 28.8 | 63.7 | 7 of 52 | 65.0 / 59.8*, 13 > 100% |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 46.5 | 76.7 | 10 of 52 | 77.9 / 62.6, 14 > 100% |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 46.5 | 76.7 | 10 of 52 | 77.6 / 62.3*, 14 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 34 of 52 | 52 of 52 | 100.0 / 76.8†, 0 > 100% |
| S | testmon | 1 / 1 | 1 / 1 | 0 / 0 | 0 / 0 | 92.6 | 93.7 | 1 of 52 | 52 of 52 | 100.6 / 100.1, 28 > 100% |
| S | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 62.5 | 77.7 | 1 of 52 | 52 of 52 | 80.4 / 66.8, 1 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 51 of 52 | 52 of 52 | 101.4 / 99.4, 51 > 100% |
| S | TDAD | 4 / 31 | 4 / 31 | 4 / 31 | 4 / 31 | 1.9 | 1.1 | 0 of 52 | 37 of 52 | 2.1 / 2.3, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 35 of 52 | 52 of 52 | 100.0 / 78.9†, 0 > 100% |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 94.4 | 95.0 | 1 of 52 | 52 of 52 | 102.0 / 100.4, 31 > 100% |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 62.5 | 77.7 | 1 of 52 | 52 of 52 | 81.3 / 67.2, 1 > 100% |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 | 101.4 / 101.5, 52 > 100% |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.2 | 3.0 | 0 of 52 | 37 of 52 | 3.8 / 5.6, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 | 100.0 / 100.0, 0 > 100% |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead; side slice (nice 19, CPU weight 1): record_s, secs and selection times are not used for overhead.

## B1 sqlglot

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

52 rows on v2.5.1 (of 52 stored): 52 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 12.3 | 74.5 | 10 of 52 | 74.5 / 78.2†, 0 > 100% |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 15.5 | 70.9 | 10 of 52 | 73.9 / 59.3*, 15 > 100% |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 16.4 | 78.2 | 10 of 52 | 78.2 / 79.1†, 0 > 100% |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 21.6 | 71.7 | 10 of 52 | 76.3 / 61.1*, 15 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 44 of 52 | 52 of 52 | 100.0 / 86.4†, 0 > 100% |
| S | testmon | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 25.5 | 45.4 | 0 of 52 | 0 of 52 | 50.7 / 56.4, 22 > 100% |
| S | NameRTS | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 84.5 | 97.7 | 0 of 52 | 52 of 52 | 106.7 / 75.0, 31 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 52 | 52 of 52 | 102.6 / 99.0, 50 > 100% |
| S | TDAD | 13 / 17 | 13 / 17 | 13 / 17 | 13 / 17 | 3.8 | 1.4 | 0 of 52 | 50 of 52 | 3.8 / 12.1, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 44 of 52 | 52 of 52 | 100.0 / 86.9†, 0 > 100% |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 26.3 | 70.5 | 0 of 52 | 0 of 52 | 75.6 / 58.7, 24 > 100% |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 84.5 | 97.7 | 0 of 52 | 52 of 52 | 106.6 / 76.2, 31 > 100% |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 52 | 52 of 52 | 102.7 / 99.2, 50 > 100% |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 7.5 | 2.6 | 0 of 52 | 50 of 52 | 5.1 / 16.0, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 | 100.0 / 100.0, 0 > 100% |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 pylint

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows on v2.5.1 (of 50 stored): 7 on a map recorded with v2.5.1; 43 re-selected on the pair's v2.5 redo map (same recorder).

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 10.2 | 28.8 | 5 of 50 | 29.5 / 45.8, 6 > 100% |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 7.9 | 18.8 | 5 of 50 | 19.6 / 37.7‡, 6 > 100% |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 40.6 | 51.3 | 5 of 50 | 51.4 / 54.8, 6 > 100% |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 38.4 | 48.8 | 5 of 50 | 49.7 / 46.7‡, 6 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 27 of 50 | 50 of 50 | 100.0 / 66.0†, 0 > 100% |
| S | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 28.7 | 39.4 | 0 of 50 | 9 of 50 | 41.2 / 40.0, 0 > 100% |
| S | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 59.7 | 90.2 | 0 of 50 | 50 of 50 | 93.7 / 67.0, 11 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 99.9 | 100.0 | 0 of 50 | 50 of 50 | 101.5 / 93.6, 46 > 100% |
| S | TDAD | 9 / 83 | 9 / 83 | 9 / 83 | 9 / 83 | 3.8 | 16.1 | 0 of 50 | 37 of 50 | 16.4 / 12.2, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 27 of 50 | 50 of 50 | 100.0 / 66.1†, 0 > 100% |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 32.6 | 43.6 | 0 of 50 | 10 of 50 | 45.7 / 41.4, 1 > 100% |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 59.7 | 90.2 | 0 of 50 | 50 of 50 | 93.1 / 68.1, 10 > 100% |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 99.9 | 100.0 | 0 of 50 | 50 of 50 | 101.5 / 95.5, 47 > 100% |
| F | TDAD | 2 / 5 | 2 / 5 | 2 / 5 | 2 / 5 | 5.4 | 17.5 | 0 of 50 | 37 of 50 | 17.8 / 13.2, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |

Timing: side slice (1 CPU, nice 19, 2 GB) beside B1 sqlalchemy: record_s, secs and selection times are not used for overhead.

## B1 seaborn

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows on v2.5.1 (of 50 stored): 50 on a map recorded with v2.5.1.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 10.2 | 12.1 | 3 of 50 | 12.5 / 30.0, 3 > 100% |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 10.2 | 12.1 | 3 of 50 | 12.9 / 30.2‡, 3 > 100% |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 25.8 | 25.1 | 3 of 50 | 26.1 / 34.6, 4 > 100% |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 25.8 | 25.1 | 3 of 50 | 25.9 / 34.9‡, 3 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 28 of 50 | 50 of 50 | 100.0 / 64.5†, 0 > 100% |
| S | testmon | 4 / 4 | 4 / 4 | 0 / 0 | 0 / 0 | 20.4 | 26.5 | 0 of 50 | 50 of 50 | 27.6 / 35.7, 0 > 100% |
| S | NameRTS | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 26.1 | 30.1 | 0 of 50 | 50 of 50 | 30.8 / 39.9, 0 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 36 of 50 | 50 of 50 | 100.3 / 80.7, 36 > 100% |
| S | TDAD | 9 / 63 | 9 / 63 | 9 / 63 | 9 / 63 | 2.3 | 0.4 | 0 of 50 | 37 of 50 | 0.6 / 2.9, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 28 of 50 | 50 of 50 | 100.0 / 65.8†, 0 > 100% |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 26.1 | 29.5 | 1 of 50 | 50 of 50 | 30.9 / 39.2, 2 > 100% |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 26.1 | 30.8 | 0 of 50 | 50 of 50 | 31.4 / 41.1, 1 > 100% |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 36 of 50 | 50 of 50 | 100.4 / 81.1, 36 > 100% |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 10.9 | 13.5 | 0 of 50 | 37 of 50 | 13.9 / 18.9, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 sympy

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows on v2.5.1 (of 50 stored): 50 on a map recorded with v2.5.1.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.6 | 4.2 | 5 of 50 | 5.7 / 24.7*, 5 > 100% |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.6 | 4.2 | 5 of 50 | 6.0 / 24.9*, 5 > 100% |
| F | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.6 | 4.2 | 5 of 50 | 5.7 / 25.0*, 5 > 100% |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.6 | 4.2 | 5 of 50 | 6.1 / 25.2*, 5 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 37 of 50 | 50 of 50 | 100.0 / 74.7*†, 0 > 100% |
| S | testmon | 3 / 3 | 3 / 3 | 1 / 1 | 1 / 1 | 0.8 | 3.2 | 0 of 50 | 50 of 50 | 6.2 / 22.6*, 0 > 100% |
| S | NameRTS | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 24.2 | 48.5 | 7 of 50 | 43 of 50 | 54.7 / 51.8*, 9 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 49 of 50 | 1 of 50 | 100.5 / 98.5*, 49 > 100% |
| S | TDAD | - | - | - | - | - | - | - | 0 of 50 | - |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 37 of 50 | 50 of 50 | 100.0 / 74.8*†, 0 > 100% |
| F | testmon | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 0.9 | 3.2 | 0 of 50 | 50 of 50 | 6.4 / 22.9*, 0 > 100% |
| F | NameRTS | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 | 24.2 | 48.5 | 7 of 50 | 43 of 50 | 55.0 / 51.9*, 9 > 100% |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 0 of 50 | 100.5 / 100.5*, 50 > 100% |
| F | TDAD | - | - | - | - | - | - | - | 0 of 50 | - |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |

Timing: side slice (nice 19, CPU weight 1): record_s, secs and selection times are not used for overhead.

## B1 sphinx (run in full on v2.5.1)

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.

**Failing tests missed by ValueRTS v2.5.1: 3** (blocker list below)

- MISS v2.5.1 fdf5411c1c32 S: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- MISS v2.5.1 dcfaa98e8072 S: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- MISS v2.5.1 1156555fcc63 S: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.5.1 (its own run) | 3 / 3 | 0 / 0 | 3 / 3 | 0 / 0 | 11.2 | 20.3 | 4 of 50 | 24.6 / 42.4*, 6 > 100% |
| F | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 11.4 | 20.6 | 5 of 50 | 24.9 / 44.9*, 7 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 45 of 50 | 50 of 50 | 100.0 / 90.5†, 0 > 100% |
| S | testmon | 7 / 33 | 7 / 29 | 4 / 4 | 0 / 0 | 11.2 | 19.1 | 0 of 50 | 50 of 50 | 21.5 / 38.8, 5 > 100% |
| S | NameRTS | 3 / 3 | 0 / 0 | 3 / 3 | 0 / 0 | 29.9 | 61.8 | 16 of 50 | 50 of 50 | 68.1 / 73.4, 18 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 50 | 50 of 50 | 102.0 / 94.1, 46 > 100% |
| S | TDAD | 11 / 703 | 10 / 699 | 11 / 703 | 10 / 699 | 2.1 | 1.7 | 0 of 30 | 50 of 50 | 2.7 / 2.5, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 46 of 50 | 50 of 50 | 100.0 / 92.9†, 0 > 100% |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 11.3 | 19.6 | 2 of 50 | 50 of 50 | 22.0 / 41.9, 7 > 100% |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 30.8 | 62.0 | 17 of 50 | 50 of 50 | 69.0 / 76.1, 19 > 100% |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 49 of 50 | 50 of 50 | 102.1 / 100.1, 49 > 100% |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.7 | 3.2 | 0 of 30 | 50 of 50 | 4.3 / 4.3, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |

Timing: side slice (nice 19, CPU weight 1): record_s, secs and selection times are not used for overhead.

## B1 xarray (run in full on v2.5.1)

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 8.1 | 15.8 | 9 of 50 | 20.5 / 36.8*, 9 > 100% |
| F | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 12.9 | 26.3 | 10 of 50 | 27.6 / 40.8*, 9 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 31 of 50 | 50 of 50 | 100.0 / 64.3*†, 0 > 100% |
| S | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 8.1 | 18.3 | 0 of 50 | 50 of 50 | 21.6 / 39.6*, 6 > 100% |
| S | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 21.0 | 38.0 | 0 of 50 | 50 of 50 | 39.6 / 46.4*, 10 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 47 of 50 | 50 of 50 | 101.0 / 94.9*, 47 > 100% |
| S | TDAD | 3 / 86 | 3 / 86 | 3 / 86 | 3 / 86 | 0.7 | 0.2 | 0 of 50 | 50 of 50 | 1.0 / 1.5*, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 31 of 50 | 50 of 50 | 100.0 / 65.7*†, 0 > 100% |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 12.3 | 32.7 | 0 of 50 | 50 of 50 | 35.5 / 42.4*, 9 > 100% |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 21.7 | 38.8 | 0 of 50 | 50 of 50 | 40.8 / 49.2*, 9 > 100% |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 48 of 50 | 50 of 50 | 101.2 / 97.0*, 48 > 100% |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 6.7 | 2.4 | 0 of 50 | 50 of 50 | 3.2 / 9.2*, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |

## B1 dask (run in full on v2.5.1)

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

50 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 11.5 | 24.4 | 11 of 50 | 25.0 / 42.3*, 11 > 100% |
| F | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 15.8 | 27.6 | 11 of 50 | 28.2 / 43.9*, 11 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 29 of 50 | 50 of 50 | 100.0 / 62.7*†, 0 > 100% |
| S | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 17.7 | 20.5 | 0 of 50 | 50 of 50 | 21.6 / 43.5*, 5 > 100% |
| S | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 69.7 | 83.6 | 11 of 50 | 50 of 50 | 84.6 / 63.1*, 15 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.2 / 100.2*, 50 > 100% |
| S | TDAD | 6 / 27 | 6 / 27 | 6 / 27 | 6 / 27 | 1.0 | 0.6 | 0 of 50 | 50 of 50 | 0.9 / 1.9*, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 29 of 50 | 50 of 50 | 100.0 / 64.2*†, 0 > 100% |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 28.1 | 31.4 | 1 of 50 | 50 of 50 | 32.3 / 47.3*, 6 > 100% |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 69.8 | 84.1 | 11 of 50 | 50 of 50 | 85.1 / 64.1*, 15 > 100% |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.2 / 100.2*, 50 > 100% |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 5.1 | 1.1 | 0 of 50 | 50 of 50 | 1.5 / 4.5*, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 | 100.0 / 100.0, 0 > 100% |

## B1 sqlalchemy (run in full on v2.5.1)

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

52 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| S | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 6.1 | 2.5 | 10 of 52 | 3.3 / 28.6*, 10 > 100% |
| F | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 6.3 | 2.7 | 10 of 52 | 3.7 / 28.6*, 10 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 37 of 52 | 52 of 52 | 100.0 / 72.3*†, 0 > 100% |
| S | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 16.3 | 28.5 | 6 of 52 | 52 of 52 | 39.9 / 53.0*, 14 > 100% |
| S | NameRTS | 1 / 13 | 1 / 13 | 1 / 13 | 1 / 13 | 6.4 | 0.7 | 3 of 51 | 52 of 52 | 3.3 / 37.4*, 5 > 100% |
| S | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 48 of 52 | 52 of 52 | 100.3 / 94.2*, 48 > 100% |
| S | TDAD | 5 / 19 | 5 / 19 | 5 / 19 | 5 / 19 | 0.1 | 0.0 | 0 of 52 | 52 of 52 | 1.3 / 7.6*, 0 > 100% |
| S | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 | 100.0 / 100.0, 0 > 100% |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 37 of 52 | 52 of 52 | 100.0 / 72.4*†, 0 > 100% |
| F | testmon | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 21.2 | 29.5 | 6 of 52 | 52 of 52 | 43.8 / 54.5*, 15 > 100% |
| F | NameRTS | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 6.4 | 1.7 | 3 of 51 | 52 of 52 | 4.0 / 37.7*, 5 > 100% |
| F | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 48 of 52 | 52 of 52 | 100.4 / 94.2*, 48 > 100% |
| F | TDAD | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.5 | 0.0 | 0 of 52 | 52 of 52 | 1.4 / 9.7*, 0 > 100% |
| F | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 | 100.0 / 100.0, 0 > 100% |

## B1b: which instances are counted

**Counted: the instances the inclusion rule keeps** (b1b.py `inclusion`: at most 10% of tests failing at base and a universe of at least 5 s; the same rule and the same set as results/b1b/report.md). Of 377 B1b rows (status ok or not), 184 are included. The ValueRTS-only redo: 159 counted of 270 redo rows; run in full on v2.5.1: 25 counted of 25. Not counted though they ran: excluded by the rule, and 1 with no tool results because the fixed version's suite run hit the time limit (pydata__xarray-7179). Before 2026-12-17 this file counted every redo row, the inclusion rule not applied.

**Disk freeze 2026-12-16** (results/disk_freeze_20261216.json): sympy__sympy-20428, sympy__sympy-23117, sympy__sympy-24152 ran through the freeze; a tool of each hit its time limit inside it: **pending their rerun** (after B1b, both rows kept; user, 2026-12-18). Until it lands their selections are counted as stored (rule of 2026-12-17) and their timings are in no time figure (median % time, end-to-end).

## B1b (all repositories)

Recorder stalls (recwatch): 0. Pairs marked recorder stalled: 0.

159 rows on v2.5.1 (of 159 stored): 159 on a map recorded with v2.5.1.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| R | v2.3.2 (stored universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 34.1 | 80.7 | 18 of 159 | 81.1 / 61.8*, 45 > 100% |
| R | v2.5.1 (plain-run universe) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 9.8 | 34.1 | 27 of 159 | 37.1 / 50.2*, 30 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| R | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 76.1 | 95.9 | 78 of 159 | 159 of 159 | 95.9 / 63.2*†, 0 > 100% |
| R | testmon | 8 / 11 | 8 / 11 | 2 / 2 | 2 / 2 | 27.7 | 43.7 | 0 of 158 | 99 of 159 | 50.1 / 56.7*, 37 > 100% |
| R | NameRTS | 7 / 13 | 7 / 13 | 7 / 13 | 7 / 13 | 47.9 | 48.7 | 0 of 118 | 0 of 159 | 70.3 / 58.7, 5 > 100% |
| R | EkstaP | 4 / 6 | 4 / 6 | 4 / 6 | 4 / 6 | 99.9 | 100.0 | 55 of 159 | 0 of 159 | 102.0 / 98.9*, 61 > 100% |
| R | TDAD | 100 / 274 | 100 / 274 | 100 / 274 | 100 / 274 | 2.9 | 2.2 | 0 of 159 | 118 of 159 | 3.3 / 5.7*, 0 > 100% |
| R | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 159 of 159 | 159 of 159 | 100.0 / 100.0, 0 > 100% |

Timing: side slice (1 CPU, nice 19, 2 GB) beside B1 sqlalchemy: record_s, secs and selection times are not used for overhead; side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead; side slice lane 2 (1 CPU, nice 19, 2 GB, 1 recording process) beside B1 sqlalchemy: record_s, secs and selection times are not used for overhead.

## B1b (run in full on v2.5.1)

25 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|
| R | v2.5.1 (its own run) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.0 | 1.6 | 0 of 25 | 1.9 / 16.3, 0 > 100% |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Same, order-dependent tests excluded | Visible rule | Visible, order-dependent excluded | Median % tests | Median % time | Full suite | Re-scored | End-to-end % |
|---|---|---|---|---|---|---|---|---|---|---|
| R | ValueRTS traditional mode (from the new map) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.7 | 87.9 | 11 of 25 | 25 of 25 | 87.9 / 54.8†, 0 > 100% |
| R | testmon | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 1.0 | 1.5 | 0 of 24 | 25 of 25 | 3.5 / 22.3, 2 > 100% |
| R | NameRTS | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 | 8.9 | 2.4 | 4 of 24 | 25 of 25 | 7.9 / 40.3, 5 > 100% |
| R | EkstaP | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 19 of 24 | 25 of 25 | 100.6 / 78.3, 17 > 100% |
| R | TDAD | - | - | - | - | - | - | - | 25 of 25 | - |
| R | run all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 | 25 of 25 | 25 of 25 | 100.0 / 100.0, 0 > 100% |

