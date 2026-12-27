# v2.5-dev worker recording (mprecord): completeness, safety and saving

Recorder: branch v2.5-dev (d67b35b), run in a separate checkout (eval-pc's harness with v2.5-dev's covplugin.py); B1 and B1b stayed on the frozen tool. Selection-only scoring on saved B1 data; no test was run for scoring. `research/v2/mprecord_eval.py`.

## A. Completeness (sqlglot, one parent commit)

Parent 1b7cd17877 (pair 7f1cf60c88). `tests/test_executor.py` recorded whole with v2.5-dev (59 tests, 71.3 s).

| Test | always | functions (own record) | functions (with fixtures) | always fixture records |
|---|---|---|---|---|
| test_execute_tpcds | False | 1087 | 1087 | - |
| test_execute_tpch | False | 198 | 201 | - |

Worker record files of that recording (per owner = recording target that started them): owner 27: 12 files, 0 incomplete, 0 'always' lines, 2143 functions; owner 28: 6 files, 0 incomplete, 0 'always' lines, 1250 functions.

Each test alone, with the pool and with the same queries run in-process (no pool):

| Test | pool: always | pool: functions | worker files (incomplete) | in-process: functions | only with the pool | only in-process |
|---|---|---|---|---|---|---|
| test_execute_tpcds | False | 1087 | 12 (0) | 1082 | 5 | 0 |
| test_execute_tpch | False | 201 | 6 (0) | 194 | 7 | 0 |

test_execute_tpcds: functions only with the pool: `sqlglot/expressions/core.py:889`, `sqlglot/serde.py:1`, `sqlglot/serde.py:23`, `sqlglot/serde.py:77`, `sqlglot/serde.py:108`; only in-process: none

test_execute_tpch: functions only with the pool: `sqlglot/expressions/core.py:889`, `sqlglot/expressions/core.py:968`, `sqlglot/expressions/functions.py:49`, `sqlglot/serde.py:1`, `sqlglot/serde.py:23`, `sqlglot/serde.py:77`, `sqlglot/serde.py:108`; only in-process: none

## B. Safety and saving (every finished B1 pair)

Per pair: the test files that start worker processes and hold an always test in the saved map are recorded again at the parent with v2.5-dev; in a copy of the map, the records of their tests (and the files' fixture records) are replaced; ValueRTS's selection for S and F is computed with the original and the new map and scored against the B1 row's confirmed failures. Median % tests = selected / universe; % test time = the selection's share of the universe's plain-run time.

### Whole test files re-recorded (every test of the file gets its v2.5 record; this includes v2.5's leak rule)

| Project | Pairs | Tests released from always (median per pair; distinct) | Still always | Newly always (median per pair; pairs) | Pair-scenarios where a released test is skipped | Missed failures before -> after | Median % tests before -> after | Median % test time before -> after | Errors |
|---|---|---|---|---|---|---|---|---|---|
| sqlglot | 52 | 2.0 (24) | 1 | 85.0 (47) | 69 | 0 -> 0 | 15.3 -> 19.9 | 76.0 -> 72.1 | 0 |
|  | still always: tests/test_optimizer.py::TestOptimizer::test_canonicalize | | | | | | | | |
| loguru | 50 | 29.0 (33) | 0 | 0.0 (0) | 74 | 0 -> 0 | 13.9 -> 13.3 | 31.8 -> 17.7 | 0 |

### For comparison: only the always tests re-recorded (misses the leak rule's effect on the file's other tests)

| Project | Pairs | Tests released from always (median per pair; distinct) | Still always | Newly always (median per pair; pairs) | Pair-scenarios where a released test is skipped | Missed failures before -> after | Median % tests before -> after | Median % test time before -> after | Errors |
|---|---|---|---|---|---|---|---|---|---|
| sqlglot | 52 | 2.0 (24) | 1 | 0.0 (0) | 69 | 0 -> 0 | 15.3 -> 14.8 | 76.0 -> 64.0 | 0 |
|  | still always: tests/test_optimizer.py::TestOptimizer::test_canonicalize | | | | | | | | |
| loguru | 50 | 29.0 (33) | 0 | 0.0 (0) | 74 | 0 -> 0 | 13.9 -> 13.3 | 31.8 -> 17.7 | 0 |

### Why test_canonicalize stays always (sqlglot)

At most sqlglot parents, TestOptimizer creates one process pool in `setUpClass` (`ProcessPoolExecutor(mp_context=get_context("spawn"))`, shut down at class cleanup). The first test that submits work (test_canonicalize) starts the workers, which outlive it: v2.5 keeps that test always (its workers are still alive when it ends) and, by its leak rule, every later test of the process. v2.3 marked only the test that started the workers; the other tests ran their optimizer work in those workers unseen. Whole-file recordings of tests/test_optimizer.py with v2.5:

| Pair (parent) | Tests in the file | Always, v2.3 map | Always, v2.5 | Their time / file time (s) |
|---|---|---|---|---|
| 022bb41fc5 (aa64321744) | 101 | 1 | 87 | 24.0 / 29.7 |
| 15a77f1d89 (c7778cf56d) | 100 | 22 | 0 | 0 / 23.6 |

Missed failures gained: none.
