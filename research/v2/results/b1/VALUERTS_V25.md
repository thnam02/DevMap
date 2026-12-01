# Phase 2: ValueRTS v2.3.2 beside v2.5.1 (proviso-v2.5.1, frozen)

**Failing tests missed by ValueRTS v2.5.1 so far: 0**

Written 2026-12-01 05:42Z by `research/v2/vo_report.py`. v2.5.1 rows: the ValueRTS-only redo (`valuerts_only.py`, tag `v2.5.1`): the pair's map (see each project), the import-time snapshot taken fresh, ValueRTS's selection, its traditional mode and the reference sets from that map; every other tool re-scored from its saved data. Universe: P's plain run. v2.3.2 rows: the stored rows after the whole-file re-score (`wholefile_rescore.py`), on their stored universe (B1 projects finished before 2026-11-29 and B1b: the map's). Both columns expand whole-file entries. Projects run in full on v2.5.1 are read from their own rows. Pairs with a miss / tests missed counts scenario-pairs and failing tests; Full suite counts scenario-pairs that select every test.

**v2.5 is superseded by v2.5.1.** The v2.5 rows (`valuerts-v2.5/`, proviso-v2.5 = 91cdb64) stay on disk, each directory marked `SUPERSEDED.md`, and are not read here. Why: v2.5 counted a name that an imported test helper binds itself as a read of the package's changed value, so it selected tests the change cannot reach. In datasette, `tests/fixtures.py` defines its own `cli`, which matched the changed `datasette.cli` values (3 pairs selected every test at v2.5 against 20%, 20% and 80% at v2.5.1; scenario S median 28.8% of tests at v2.5.1 against 57.2% at v2.5). In pygments, `tests/conftest.py` has its own parameter and local `tokens`, which matched the lexer classes' changed `tokens` (10 scenario-pairs, up to 884 extra tests each). v2.5.1 (proviso-v2.5.1 = 6de5486) no longer counts such names (results/v25/V251_EVAL.md: no failing test lost, every v2.5.1 selection equal to or a subset of v2.5's). It changes the selection only; the recorder is the same, so a pair already redone on v2.5 is re-selected at v2.5.1 on its v2.5 map, and the others record a new map with v2.5.1.

## B1 pvlib

v2.5.1 rows: none yet (of 50 stored); queued.

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0.7 | 0.3 | 2 of 50 |
| S | v2.5.1 (plain-run universe) | - | - | - | - |
| F | v2.3.2 (stored universe) | 0 / 0 | 1.4 | 0.9 | 2 of 50 |
| F | v2.5.1 (plain-run universe) | - | - | - | - |

## B1 pygments

v2.5.1 rows: none yet (of 52 stored); queued.

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 0.3 | 1.9 | 1 of 52 |
| S | v2.5.1 (plain-run universe) | - | - | - | - |
| F | v2.3.2 (stored universe) | 0 / 0 | 0.5 | 2.2 | 6 of 52 |
| F | v2.5.1 (plain-run universe) | - | - | - | - |

## B1 loguru

v2.5.1 rows: none yet (of 50 stored); queued.

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 12.2 | 30.0 | 10 of 50 |
| S | v2.5.1 (plain-run universe) | - | - | - | - |
| F | v2.3.2 (stored universe) | 0 / 0 | 15.3 | 43.0 | 12 of 50 |
| F | v2.5.1 (plain-run universe) | - | - | - | - |

## B1 datasette

27 rows on v2.5.1 (of 52 stored): 27 on a map recorded with v2.5.1.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 28.8 | 63.7 | 6 of 52 |
| S | v2.5.1 (plain-run universe) | 0 / 0 | 34.5 | 70.3 | 2 of 27 |
| F | v2.3.2 (stored universe) | 0 / 0 | 46.5 | 76.7 | 10 of 52 |
| F | v2.5.1 (plain-run universe) | 0 / 0 | 58.6 | 83.0 | 6 of 27 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 19 of 27 | 27 of 27 |
| S | testmon | 1 / 1 | 91.4 | 92.3 | 1 of 27 | 27 of 27 |
| S | NameRTS | 0 / 0 | 62.8 | 80.2 | 0 of 27 | 27 of 27 |
| S | EkstaP | 0 / 0 | 100.0 | 100.0 | 26 of 27 | 27 of 27 |
| S | TDAD | 1 / 3 | 1.8 | 1.1 | 0 of 27 | 25 of 27 |
| S | run all | 0 / 0 | 100.0 | 100.0 | 27 of 27 | 27 of 27 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 20 of 27 | 27 of 27 |
| F | testmon | 0 / 0 | 94.7 | 95.0 | 1 of 27 | 27 of 27 |
| F | NameRTS | 0 / 0 | 62.8 | 80.2 | 0 of 27 | 27 of 27 |
| F | EkstaP | 0 / 0 | 100.0 | 100.0 | 27 of 27 | 27 of 27 |
| F | TDAD | 0 / 0 | 3.2 | 3.3 | 0 of 27 | 25 of 27 |
| F | run all | 0 / 0 | 100.0 | 100.0 | 27 of 27 | 27 of 27 |

Timing: side slice (nice 19, CPU weight 1) beside B1 on the main slice: record_s, secs and selection times are not used for overhead.

## B1 sqlglot

v2.5.1 rows: none yet (of 52 stored); queued.

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 12.3 | 74.5 | 10 of 52 |
| S | v2.5.1 (plain-run universe) | - | - | - | - |
| F | v2.3.2 (stored universe) | 0 / 0 | 16.4 | 78.2 | 10 of 52 |
| F | v2.5.1 (plain-run universe) | - | - | - | - |

## B1 pylint

v2.5.1 rows: none yet (of 50 stored); queued.

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 10.2 | 28.8 | 5 of 50 |
| S | v2.5.1 (plain-run universe) | - | - | - | - |
| F | v2.3.2 (stored universe) | 1 / 4 | 8.3 | 25.0 | 5 of 50 |
| F | v2.5.1 (plain-run universe) | - | - | - | - |

## B1 seaborn

v2.5.1 rows: none yet (of 50 stored); queued.

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 10.2 | 12.1 | 3 of 50 |
| S | v2.5.1 (plain-run universe) | - | - | - | - |
| F | v2.3.2 (stored universe) | 0 / 0 | 25.8 | 25.1 | 3 of 50 |
| F | v2.5.1 (plain-run universe) | - | - | - | - |

## B1 sympy

v2.5.1 rows: none yet (of 50 stored); queued.

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.3.2 (stored universe) | 0 / 0 | 1.6 | 4.2 | 5 of 50 |
| S | v2.5.1 (plain-run universe) | - | - | - | - |
| F | v2.3.2 (stored universe) | 0 / 0 | 1.6 | 4.2 | 5 of 50 |
| F | v2.5.1 (plain-run universe) | - | - | - | - |

## B1 sphinx (run in full on v2.5.1)

9 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.

**Failing tests missed by ValueRTS v2.5.1: 0**

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| S | v2.5.1 (its own run) | 0 / 0 | 27.1 | 51.5 | 3 of 9 |
| F | v2.5.1 (its own run) | 0 / 0 | 27.3 | 51.5 | 3 of 9 |

Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

| Scenario | Tool | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite | Re-scored |
|---|---|---|---|---|---|---|
| S | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 7 of 9 | 9 of 9 |
| S | testmon | 0 / 0 | 70.9 | 95.4 | 0 of 9 | 9 of 9 |
| S | NameRTS | 0 / 0 | 28.0 | 58.1 | 1 of 9 | 9 of 9 |
| S | EkstaP | 0 / 0 | 100.0 | 100.0 | 8 of 9 | 9 of 9 |
| S | TDAD | - | - | - | - | 9 of 9 |
| S | run all | 0 / 0 | 100.0 | 100.0 | 9 of 9 | 9 of 9 |
| F | ValueRTS traditional mode (from the new map) | 0 / 0 | 100.0 | 100.0 | 7 of 9 | 9 of 9 |
| F | testmon | 0 / 0 | 70.9 | 95.4 | 1 of 9 | 9 of 9 |
| F | NameRTS | 0 / 0 | 28.0 | 58.1 | 1 of 9 | 9 of 9 |
| F | EkstaP | 0 / 0 | 100.0 | 100.0 | 8 of 9 | 9 of 9 |
| F | TDAD | - | - | - | - | 9 of 9 |
| F | run all | 0 / 0 | 100.0 | 100.0 | 9 of 9 | 9 of 9 |

## B1b (all repositories)

v2.5.1 rows: none yet (of 270 stored); queued.

| Scenario | ValueRTS | Pairs with a miss / tests missed | Median % tests | Median % time | Full suite |
|---|---|---|---|---|---|
| R | v2.3.2 (stored universe) | 2 / 2 | 16.0 | 56.1 | 42 of 270 |
| R | v2.5.1 (plain-run universe) | - | - | - | - |

