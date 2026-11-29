# v2.5-dev 28cdcbe: shared worker groups (mpshare), three ways from the same parents

Recorder: v2.5-dev 28cdcbe (workers that outlive their test become a shared group, listed by every test they overlap; PROVISO_OFF=mpshare restores the previous v2.5, where such a worker makes every later test of the process always), run in its own worktree with eval-pc's harness; B1 and B1b stayed on the frozen tool. Per B1 pair, the test files that start worker processes and hold an always test in the stored map are recorded whole at the parent with each setting and replace those files' records in a copy of the stored map (part B, whole-file variant). The three maps are scored with the same selection code (this checkout's) against the row's confirmed failures. Selection only, no test run for scoring. `research/v2/mpshare_eval.py`.

5 pairs were rerun after being frozen during run (old records kept in v25/mpshare/superseded/). The freezes were caused by a guard that counted page cache, not by memory pressure.

## sqlglot: 52 of 52 pairs (0 errors)

| Variant | Always tests (median per pair) | Their share of suite time (median) | Groups per pair (median) | Tests listing a group (median per group) | Functions per group (median) | Groups marked always | S: median % tests / % time | F: median % tests / % time | Missed failing tests (S+F, pairs) |
|---|---|---|---|---|---|---|---|---|---|
| v2.3.2 map as stored | 4.0 | 63.7% | 0.0 | - | - | 0 of 0 | 12.3 / 74.5 | 16.4 / 78.2 | 0 |
| v2.5, PROVISO_OFF=mpshare | 86.0 | 16.3% | 0.0 | - | - | 0 of 0 | 15.5 / 71.6 | 21.8 / 73.6 | 0 |
| v2.5 default (28cdcbe) | 1.0 | 0.6% | 1.0 | 86 | 1383 | 0 of 47 | 15.5 / 70.9 | 21.5 / 71.7 | 0 |

Groups marked always (default): none.

## loguru: 50 of 50 pairs (0 errors)

| Variant | Always tests (median per pair) | Their share of suite time (median) | Groups per pair (median) | Tests listing a group (median per group) | Functions per group (median) | Groups marked always | S: median % tests / % time | F: median % tests / % time | Missed failing tests (S+F, pairs) |
|---|---|---|---|---|---|---|---|---|---|
| v2.3.2 map as stored | 122.0 | 25.9% | 0.0 | - | - | 0 of 0 | 12.2 / 30.0 | 15.3 / 43.0 | 0 |
| v2.5, PROVISO_OFF=mpshare | 93.0 | 12.6% | 0.0 | - | - | 0 of 0 | 10.3 / 16.2 | 14.0 / 36.3 | 0 |
| v2.5 default (28cdcbe) | 93.0 | 12.6% | 0.0 | - | - | 0 of 0 | 10.3 / 16.2 | 14.0 / 36.3 | 0 |

Groups marked always (default): none.

## Blockers: a confirmed failing test missed by a v2.5 map and not by the stored one (0)

None.

## Completeness: sqlglot parent aa64321744, TestOptimizer tests that use the pool

tests/test_optimizer.py recorded whole with the default (28cdcbe), 209.8 s: 1 group(s) `<workers>@tests/test_optimizer.py::TestOptimizer::test_canonicalize` (87 tests, 1383 functions, always False). Of 22 tests that call check_file (which submits to the pool), 22 list a group; the first 5 were run alone in-process (the pool replaced by direct calls, a helper test file not counted) and every function each ran is looked up in its own record plus its group's record.

| Test | Groups listed | Functions run in-process | Own record | Group record | Missing from own + group | Missing from all its records | In-process exit |
|---|---|---|---|---|---|---|---|
| `test_optimize` | 1 | 1272 | 617 | 1383 | 16 | 15 | 0 |
| `test_isolate_table_selects` | 1 | 279 | 114 | 1383 | 0 | 0 | 0 |
| `test_qualify_tables` | 1 | 715 | 465 | 1383 | 15 | 15 | 0 |
| `test_normalize` | 1 | 425 | 249 | 1383 | 13 | 13 | 0 |
| `test_qualify_columns` | 1 | 1128 | 849 | 1383 | 4 | 4 | 1 |

Functions missing: test_optimize: `sqlglot/dialects/dialect.py:169`; test_optimize: `sqlglot/dialects/dialect.py:273`; test_optimize: `sqlglot/dialects/dialect.py:329`; test_optimize: `sqlglot/dialects/dialect.py:331`; test_optimize: `sqlglot/generator.py:34`; test_optimize: `sqlglot/generator.py:48`; test_optimize: `sqlglot/optimizer/__init__.py:50`; test_optimize: `sqlglot/parser.py:68`; test_optimize: `sqlglot/parser.py:110`; test_optimize: `sqlglot/tokens.py:32`; test_optimize: `sqlglot/tokens.py:33`; test_optimize: `sqlglot/tokens.py:36`; test_optimize: `sqlglot/tokens.py:82`; test_optimize: `sqlglot/tokens.py:100`; test_optimize: `sqlglot/tokens.py:114`; test_optimize: `sqlglot/tokens.py:122`; test_qualify_tables: `sqlglot/dialects/dialect.py:169`; test_qualify_tables: `sqlglot/dialects/dialect.py:273`; test_qualify_tables: `sqlglot/dialects/dialect.py:329`; test_qualify_tables: `sqlglot/dialects/dialect.py:331`; test_qualify_tables: `sqlglot/generator.py:34`; test_qualify_tables: `sqlglot/generator.py:48`; test_qualify_tables: `sqlglot/parser.py:68`; test_qualify_tables: `sqlglot/parser.py:110`; test_qualify_tables: `sqlglot/tokens.py:32`; test_qualify_tables: `sqlglot/tokens.py:33`; test_qualify_tables: `sqlglot/tokens.py:36`; test_qualify_tables: `sqlglot/tokens.py:82`; test_qualify_tables: `sqlglot/tokens.py:100`; test_qualify_tables: `sqlglot/tokens.py:114`
