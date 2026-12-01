# Phase 2: ValueRTS v2.3.2 beside v2.5 (proviso-v2.5, frozen) and v2.5.1 (proviso-v2.5.1)

**Failing tests missed by ValueRTS v2.5 so far: 0**

Written 2026-12-01 00:43Z by `research/v2/vo_report.py`. v2.5 rows: the ValueRTS-only redo (`valuerts_only.py`, tag `v2.5`): a new map recorded at P with v2.5, the import-time snapshot taken fresh, ValueRTS's selection, its traditional mode and the reference sets from the new map; every other tool re-scored from its saved data. Universe: P's plain run. v2.3.2 rows: the stored rows after the whole-file re-score (`wholefile_rescore.py`), on their stored universe (B1 projects finished before 2026-11-29 and B1b: the map's). Both columns expand whole-file entries. Pairs with a miss / tests missed counts scenario-pairs and failing tests; Full suite counts scenario-pairs that select every test. v2.5.1 rows: the same redo on proviso-v2.5.1 (6de5486, `valuerts_only.py`, tag `v2.5.1`), for the projects where v2.5.1 selects differently from v2.5 (results/v25/V251_EVAL.md); a project marked identical at 2.5.1 keeps its v2.5 rows. Projects run in full on v2.5.1 are read from their own rows.

## B1 pvlib

**Identical at 2.5.1:** all 100 items select the same tests at v2.5.1 (6de5486) as at v2.5 (91cdb64), on the same maps (v2.5 redo 100); results/v25/V251_EVAL.md.

50 rows on v2.5 (of 50 stored).

**Failing tests missed by ValueRTS v2.5: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0.7 | 0.3 | 2 of 50 |
| S | v2.5 (plain-run universe) | 0 / 0 | 0.8 | 0.3 | 2 of 50 |
| F | v2.3.2 (stored universe) | 0 / 0 | 1.4 | 0.9 | 2 of 50 |
| F | v2.5 (plain-run universe) | 0 / 0 | 1.7 | 1.0 | 2 of 50 |

Other tools (from the v2.5 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 31 of 50 | 50 of 50 |
| S | testmon | 3 / 3 | 1.3 | 1.8 | 0 of 50 | 50 of 50 |
| S | NameRTS | 3 / 3 | 0.9 | 0.3 | 1 of 50 | 50 of 50 |
| S | EkstaP | 0 / 0 | 100.0 | 100.0 | 46 of 50 | 50 of 50 |
| S | TDAD | 11 / 31 | 0.6 | 0.7 | 0 of 50 | 49 of 50 |
| S | run all | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 31 of 50 | 50 of 50 |
| F | testmon | 0 / 0 | 3.7 | 4.9 | 0 of 50 | 50 of 50 |
| F | NameRTS | 0 / 0 | 2.4 | 1.1 | 1 of 50 | 50 of 50 |
| F | EkstaP | 0 / 0 | 100.0 | 100.0 | 46 of 50 | 50 of 50 |
| F | TDAD | 0 / 0 | 3.8 | 1.7 | 0 of 50 | 49 of 50 |
| F | run all | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 pygments

**Not identical at 2.5.1:** 10 of 104 items select fewer tests at v2.5.1 (results/v25/V251_EVAL.md); the v2.5.1 redo rows are beside the v2.5 rows.

52 rows on v2.5 (of 52 stored).

**Failing tests missed by ValueRTS v2.5: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0.3 | 1.9 | 1 of 52 |
| S | v2.5 (plain-run universe) | 0 / 0 | 0.3 | 1.9 | 1 of 52 |
| F | v2.3.2 (stored universe) | 0 / 0 | 0.5 | 2.2 | 6 of 52 |
| F | v2.5 (plain-run universe) | 0 / 0 | 0.5 | 2.2 | 6 of 52 |

Other tools (from the v2.5 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 46 of 52 | 52 of 52 |
| S | testmon | 4 / 4 | 1.1 | 4.7 | 0 of 52 | 0 of 52 |
| S | NameRTS | 7 / 8 | 0.0 | 0.0 | 0 of 52 | 52 of 52 |
| S | EkstaP | 7 / 8 | 0.0 | 0.0 | 0 of 52 | 52 of 52 |
| S | TDAD | 8 / 9 | 3.2 | 0.4 | 0 of 52 | 49 of 52 |
| S | run all | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 46 of 52 | 52 of 52 |
| F | testmon | 2 / 2 | 1.1 | 4.7 | 0 of 52 | 0 of 52 |
| F | NameRTS | 1 / 1 | 0.0 | 0.0 | 0 of 52 | 52 of 52 |
| F | EkstaP | 1 / 1 | 0.0 | 0.0 | 0 of 52 | 52 of 52 |
| F | TDAD | 2 / 2 | 3.2 | 0.4 | 0 of 52 | 49 of 52 |
| F | run all | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 loguru

**Identical at 2.5.1:** all 100 items select the same tests at v2.5.1 (6de5486) as at v2.5 (91cdb64), on the same maps (v2.5 redo 100); results/v25/V251_EVAL.md.

50 rows on v2.5 (of 50 stored).

**Failing tests missed by ValueRTS v2.5: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 12.2 | 30.0 | 10 of 50 |
| S | v2.5 (plain-run universe) | 0 / 0 | 10.3 | 16.2 | 10 of 50 |
| F | v2.3.2 (stored universe) | 0 / 0 | 15.3 | 43.0 | 12 of 50 |
| F | v2.5 (plain-run universe) | 0 / 0 | 14.0 | 36.3 | 12 of 50 |

Other tools (from the v2.5 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 37 of 50 | 50 of 50 |
| S | testmon | 0 / 0 | 62.5 | 81.5 | 6 of 50 | 50 of 50 |
| S | NameRTS | 1 / 17 | 19.2 | 14.3 | 6 of 50 | 50 of 50 |
| S | EkstaP | 0 / 0 | 98.2 | 95.3 | 20 of 50 | 50 of 50 |
| S | TDAD | 3 / 26 | 1.5 | 0.0 | 0 of 50 | 49 of 50 |
| S | run all | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 38 of 50 | 50 of 50 |
| F | testmon | 0 / 0 | 70.8 | 86.0 | 12 of 50 | 50 of 50 |
| F | NameRTS | 2 / 31 | 26.2 | 42.6 | 6 of 50 | 50 of 50 |
| F | EkstaP | 2 / 31 | 98.2 | 95.5 | 24 of 50 | 50 of 50 |
| F | TDAD | 4 / 33 | 5.1 | 0.4 | 0 of 50 | 43 of 50 |
| F | run all | 0 / 0 | 100.0 | 100.0 | 50 of 50 | 50 of 50 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 datasette

**Not identical at 2.5.1:** 6 of 104 items select fewer tests at v2.5.1 (results/v25/V251_EVAL.md); the v2.5.1 redo rows are beside the v2.5 rows.

52 rows on v2.5 (of 52 stored).

**Failing tests missed by ValueRTS v2.5: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 28.8 | 63.7 | 6 of 52 |
| S | v2.5 (plain-run universe) | 0 / 0 | 57.2 | 86.6 | 9 of 52 |
| F | v2.3.2 (stored universe) | 0 / 0 | 46.5 | 76.7 | 10 of 52 |
| F | v2.5 (plain-run universe) | 0 / 0 | 58.6 | 90.6 | 13 of 52 |

Other tools (from the v2.5 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 34 of 52 | 52 of 52 |
| S | testmon | 1 / 1 | 92.6 | 93.7 | 1 of 52 | 52 of 52 |
| S | NameRTS | 0 / 0 | 62.5 | 77.7 | 1 of 52 | 52 of 52 |
| S | EkstaP | 0 / 0 | 100.0 | 100.0 | 51 of 52 | 52 of 52 |
| S | TDAD | 4 / 31 | 1.9 | 1.2 | 0 of 52 | 37 of 52 |
| S | run all | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 35 of 52 | 52 of 52 |
| F | testmon | 0 / 0 | 94.4 | 95.0 | 1 of 52 | 52 of 52 |
| F | NameRTS | 0 / 0 | 62.5 | 77.7 | 1 of 52 | 52 of 52 |
| F | EkstaP | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |
| F | TDAD | 0 / 0 | 3.2 | 3.0 | 0 of 52 | 37 of 52 |
| F | run all | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 sqlglot

**Identical at 2.5.1:** all 104 items select the same tests at v2.5.1 (6de5486) as at v2.5 (91cdb64), on the same maps (v2.5 redo 104); results/v25/V251_EVAL.md.

52 rows on v2.5 (of 52 stored).

**Failing tests missed by ValueRTS v2.5: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 12.3 | 74.5 | 10 of 52 |
| S | v2.5 (plain-run universe) | 0 / 0 | 15.5 | 70.9 | 10 of 52 |
| F | v2.3.2 (stored universe) | 0 / 0 | 16.4 | 78.2 | 10 of 52 |
| F | v2.5 (plain-run universe) | 0 / 0 | 21.6 | 71.7 | 10 of 52 |

Other tools (from the v2.5 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 44 of 52 | 52 of 52 |
| S | testmon | 1 / 1 | 25.5 | 45.4 | 0 of 52 | 0 of 52 |
| S | NameRTS | 2 / 2 | 84.5 | 97.7 | 0 of 52 | 52 of 52 |
| S | EkstaP | 0 / 0 | 100.0 | 100.0 | 50 of 52 | 52 of 52 |
| S | TDAD | 13 / 17 | 3.8 | 1.4 | 0 of 52 | 50 of 52 |
| S | run all | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 44 of 52 | 52 of 52 |
| F | testmon | 0 / 0 | 26.3 | 70.5 | 0 of 52 | 0 of 52 |
| F | NameRTS | 0 / 0 | 84.5 | 97.7 | 0 of 52 | 52 of 52 |
| F | EkstaP | 0 / 0 | 100.0 | 100.0 | 50 of 52 | 52 of 52 |
| F | TDAD | 0 / 0 | 7.5 | 2.6 | 0 of 52 | 50 of 52 |
| F | run all | 0 / 0 | 100.0 | 100.0 | 52 of 52 | 52 of 52 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 pylint

**Identical at 2.5.1:** all 100 items select the same tests at v2.5.1 (6de5486) as at v2.5 (91cdb64), on the same maps (stored 14, v2.5 redo 86); results/v25/V251_EVAL.md.

43 rows on v2.5 (of 50 stored).

**Failing tests missed by ValueRTS v2.5: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 10.2 | 28.8 | 5 of 50 |
| S | v2.5 (plain-run universe) | 0 / 0 | 5.1 | 14.1 | 4 of 43 |
| F | v2.3.2 (stored universe) | 1 / 4 | 8.3 | 25.0 | 5 of 50 |
| F | v2.5 (plain-run universe) | 0 / 0 | 20.3 | 35.5 | 4 of 43 |

Other tools (from the v2.5 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 42.3 | 61.6 | 21 of 43 | 43 of 43 |
| S | testmon | 0 / 0 | 8.2 | 14.9 | 0 of 43 | 28 of 43 |
| S | NameRTS | 0 / 0 | 58.7 | 85.0 | 0 of 43 | 43 of 43 |
| S | EkstaP | 0 / 0 | 99.9 | 100.0 | 0 of 43 | 43 of 43 |
| S | TDAD | 8 / 82 | 4.0 | 14.9 | 0 of 43 | 33 of 43 |
| S | run all | 0 / 0 | 100.0 | 100.0 | 43 of 43 | 43 of 43 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 42.3 | 61.6 | 21 of 43 | 43 of 43 |
| F | testmon | 0 / 0 | 15.8 | 20.9 | 0 of 43 | 27 of 43 |
| F | NameRTS | 0 / 0 | 58.7 | 85.0 | 0 of 43 | 43 of 43 |
| F | EkstaP | 0 / 0 | 99.9 | 100.0 | 0 of 43 | 43 of 43 |
| F | TDAD | 2 / 5 | 5.6 | 17.4 | 0 of 43 | 33 of 43 |
| F | run all | 0 / 0 | 100.0 | 100.0 | 43 of 43 | 43 of 43 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 seaborn

**Identical at 2.5.1:** all 100 items select the same tests at v2.5.1 (6de5486) as at v2.5 (91cdb64), on the same maps (stored 100); results/v25/V251_EVAL.md.

Not run yet.

## B1 sympy

**Identical at 2.5.1:** all 84 items select the same tests at v2.5.1 (6de5486) as at v2.5 (91cdb64), on the same maps (stored 84); results/v25/V251_EVAL.md.

Not run yet.

## B1b (all repositories)

**Identical at 2.5.1:** all 270 items select the same tests at v2.5.1 (6de5486) as at v2.5 (91cdb64), on the same maps (stored 270); results/v25/V251_EVAL.md.

Not run yet.

