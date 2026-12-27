# Affected tests against failing tests (plain reference, fair variant pending)

**Regenerated again 2026-12-23T19:19:14Z by `research/v2/causes_regen_1224.py` (user, 24 Dec) with stats_causes.py 547d15b66**: on B3 a tool that selected nothing now misses every failing test (11 NameRTS cases with a session-level collection failure were read as complete); the cause class "failing test is not a Python test file, which the tool does not treat as a test" (NameRTS and EkstaP, PLAN.md 15) and the B3 session-level rule (PLAN.md 15a) are new. The version before this one: `AFFECTED_VS_FAILING_20261224a.md`.

**Regenerated 2026-12-23T19:19:14Z by `research/v2/papercheck1224_item2.py write` (user, 24 Dec) with NameRTS's final rows** (NAMERTS_FINAL.md: the isolated entry where the pair has one, else the stored single-process entry); NameRTS's affected-tests values for isolated entries are inferred from the single-process entry where the selections allow it (papercheck1224_item2.py docstring), else not computable; the reconciliation's "r1 isolated" column reads every isolated record (PC and cloud), the r1 final rows are in papercheck1224_item2.json. The 19 Dec version: `AFFECTED_VS_FAILING_20261219.md`.

Written 2026-12-23T19:19:13Z by `research/v2/stats_affected.py write` from `results/stats/explore_part8_affected.namerts_final.json`. PLAN.md section 8, 8a and 8b, Part 1: **exploratory, decided after the main results were seen**; stored data only; nothing about the tool is chosen because of it. Units: pair-scenarios (B1 and held-out S and F, B1b R, B3 A counted). ValueRTS is v2.6.0 default (Track E rows); the other tools are the v2.5.1 rows (NameRTS final rows).

**The affected-tests reference is derived from ValueRTS's recorded maps**: a test is affected when its recorded functions (own record or through a fixture record) include a function holding a changed line. It is NameRTS's SafeR reference computed on our maps, not NameRTS's ground truth (see the reconciliation).

- **Per test**: the tool skips no affected test (`skipped_func` = 0, as classic.md). **Per file** (NameRTS's SafeR definition): every file holding an affected test is selected (`skipped_func_files` = 0).
- **Fair**: skipped affected tests whose reached modified functions all compile to the same code (X3's check) do not count.
- **Safe by failing tests**: no unselected confirmed failing test, visible rule (original rule in brackets).

## 2x2 per tool and benchmark, per test, plain (plain reference, fair variant pending)

| Benchmark | Tool | Pair-scenarios | Safe by both | Affected only | Failing only | Neither | Not computable |
|---|---|---|---|---|---|---|---|
| B1 | ValueRTS v2.6.0 | 1166 | 1033 [1033] | 3 [3] | 130 [130] | 0 [0] | 50 |
| B1 | testmon | 881 | 626 [625] | 2 [3] | 247 [239] | 6 [14] | 335 |
| B1 | NameRTS | 994 | 739 [739] | 15 [15] | 234 [234] | 6 [6] | 220 |
| B1 | EkstaP | 1071 | 1036 [1036] | 8 [8] | 25 [25] | 2 [2] | 145 |
| B1 | traditional rule | 1166 | 1166 [1166] | 0 [0] | 0 [0] | 0 [0] | 50 |
| held-out | ValueRTS v2.6.0 | 598 | 555 [555] | 0 [0] | 43 [43] | 0 [0] | 2 |
| held-out | testmon | 598 | 535 [535] | 0 [0] | 63 [61] | 0 [2] | 2 |
| held-out | NameRTS | 598 | 458 [458] | 0 [0] | 140 [140] | 0 [0] | 2 |
| held-out | EkstaP | 596 | 540 [540] | 0 [0] | 56 [56] | 0 [0] | 2 |
| held-out | traditional rule | 598 | 598 [598] | 0 [0] | 0 [0] | 0 [0] | 2 |
| B1b | ValueRTS v2.6.0 | 181 | 180 [180] | 0 [0] | 1 [1] | 0 [0] | 3 |
| B1b | testmon | 111 | 89 [89] | 0 [0] | 22 [19] | 0 [3] | 72 |
| B1b | NameRTS | 24 | 20 [20] | 1 [1] | 1 [1] | 2 [2] | 143 |
| B1b | EkstaP | 24 | 24 [24] | 0 [0] | 0 [0] | 0 [0] | 160 |
| B1b | traditional rule | 181 | 181 [181] | 0 [0] | 0 [0] | 0 [0] | 3 |
| B3 | ValueRTS v2.6.0 | 314 | 268 [265] | 22 [25] | 22 [22] | 2 [2] | 8 |
| B3 | testmon | 283 | 189 [188] | 21 [22] | 37 [31] | 36 [42] | 6 |
| B3 | NameRTS | 274 | 196 [190] | 16 [22] | 25 [21] | 37 [41] | 40 |
| B3 | EkstaP | 314 | 305 [301] | 2 [6] | 4 [2] | 3 [5] | 8 |
| B3 | traditional rule | 314 | 294 [292] | 20 [22] | 0 [0] | 0 [0] | 8 |

## 2x2 per tool and benchmark, per file, plain (plain reference, fair variant pending)

| Benchmark | Tool | Pair-scenarios | Safe by both | Affected only | Failing only | Neither | Not computable |
|---|---|---|---|---|---|---|---|
| B1 | ValueRTS v2.6.0 | 1166 | 1047 [1047] | 3 [3] | 116 [116] | 0 [0] | 50 |
| B1 | testmon | 881 | 741 [740] | 3 [4] | 132 [124] | 5 [13] | 335 |
| B1 | NameRTS | 994 | 739 [739] | 15 [15] | 234 [234] | 6 [6] | 220 |
| B1 | EkstaP | 1071 | 1036 [1036] | 8 [8] | 25 [25] | 2 [2] | 145 |
| B1 | traditional rule | 1166 | 1166 [1166] | 0 [0] | 0 [0] | 0 [0] | 50 |
| held-out | ValueRTS v2.6.0 | 598 | 560 [560] | 0 [0] | 38 [38] | 0 [0] | 2 |
| held-out | testmon | 598 | 576 [576] | 0 [0] | 22 [20] | 0 [2] | 2 |
| held-out | NameRTS | 598 | 458 [458] | 0 [0] | 140 [140] | 0 [0] | 2 |
| held-out | EkstaP | 596 | 540 [540] | 0 [0] | 56 [56] | 0 [0] | 2 |
| held-out | traditional rule | 598 | 598 [598] | 0 [0] | 0 [0] | 0 [0] | 2 |
| B1b | ValueRTS v2.6.0 | 181 | 180 [180] | 0 [0] | 1 [1] | 0 [0] | 3 |
| B1b | testmon | 111 | 91 [91] | 0 [0] | 20 [17] | 0 [3] | 72 |
| B1b | NameRTS | 24 | 20 [20] | 1 [1] | 1 [1] | 2 [2] | 143 |
| B1b | EkstaP | 24 | 24 [24] | 0 [0] | 0 [0] | 0 [0] | 160 |
| B1b | traditional rule | 181 | 181 [181] | 0 [0] | 0 [0] | 0 [0] | 3 |
| B3 | ValueRTS v2.6.0 | 314 | 278 [275] | 23 [26] | 12 [12] | 1 [1] | 8 |
| B3 | testmon | 283 | 193 [192] | 23 [24] | 33 [27] | 34 [40] | 6 |
| B3 | NameRTS | 274 | 196 [190] | 16 [22] | 25 [21] | 37 [41] | 40 |
| B3 | EkstaP | 314 | 305 [301] | 2 [6] | 4 [2] | 3 [5] | 8 |
| B3 | traditional rule | 314 | 294 [292] | 20 [22] | 0 [0] | 0 [0] | 8 |

## Breaking pair-scenarios: safe by affected tests and still an unselected failing test (of all breaking) (plain reference, fair variant pending)

| Benchmark | Tool | per test, plain | per file, plain |
|---|---|---|---|
| B1 | ValueRTS v2.6.0 | 3 / 122 = 2.5% [0.8, 7.0] | 3 / 122 = 2.5% [0.8, 7.0] |
| B1 | testmon | 2 / 90 = 2.2% [0.6, 7.7] | 3 / 90 = 3.3% [1.1, 9.3] |
| B1 | NameRTS | 15 / 98 = 15.3% [9.5, 23.7] | 15 / 98 = 15.3% [9.5, 23.7] |
| B1 | EkstaP | 8 / 99 = 8.1% [4.2, 15.1] | 8 / 99 = 8.1% [4.2, 15.1] |
| B1 | traditional rule | 0 / 122 = 0.0% [-0.0, 3.0] | 0 / 122 = 0.0% [-0.0, 3.0] |
| held-out | ValueRTS v2.6.0 | 0 / 17 = 0.0% [0.0, 18.4] | 0 / 17 = 0.0% [0.0, 18.4] |
| held-out | testmon | 0 / 17 = 0.0% [0.0, 18.4] | 0 / 17 = 0.0% [0.0, 18.4] |
| held-out | NameRTS | 0 / 17 = 0.0% [0.0, 18.4] | 0 / 17 = 0.0% [0.0, 18.4] |
| held-out | EkstaP | 0 / 17 = 0.0% [0.0, 18.4] | 0 / 17 = 0.0% [0.0, 18.4] |
| held-out | traditional rule | 0 / 17 = 0.0% [0.0, 18.4] | 0 / 17 = 0.0% [0.0, 18.4] |
| B1b | ValueRTS v2.6.0 | 0 / 173 = 0.0% [0.0, 2.2] | 0 / 173 = 0.0% [0.0, 2.2] |
| B1b | testmon | 0 / 107 = 0.0% [0.0, 3.5] | 0 / 107 = 0.0% [0.0, 3.5] |
| B1b | NameRTS | 1 / 24 = 4.2% [0.7, 20.2] | 1 / 24 = 4.2% [0.7, 20.2] |
| B1b | EkstaP | 0 / 24 = 0.0% [0.0, 13.8] | 0 / 24 = 0.0% [0.0, 13.8] |
| B1b | traditional rule | 0 / 173 = 0.0% [0.0, 2.2] | 0 / 173 = 0.0% [0.0, 2.2] |
| B3 | ValueRTS v2.6.0 | 22 / 314 = 7.0% [4.7, 10.4] | 23 / 314 = 7.3% [4.9, 10.8] |
| B3 | testmon | 21 / 283 = 7.4% [4.9, 11.1] | 23 / 283 = 8.1% [5.5, 11.9] |
| B3 | NameRTS | 16 / 274 = 5.8% [3.6, 9.3] | 16 / 274 = 5.8% [3.6, 9.3] |
| B3 | EkstaP | 2 / 314 = 0.6% [0.2, 2.3] | 2 / 314 = 0.6% [0.2, 2.3] |
| B3 | traditional rule | 20 / 314 = 6.4% [4.2, 9.6] | 20 / 314 = 6.4% [4.2, 9.6] |

## Incomplete breaking cases that are safe by the affected-tests measure (of the tool's incomplete ones) (plain reference, fair variant pending)

| Benchmark | Tool | Incomplete (visible) | per test, plain | per file, plain |
|---|---|---|---|---|
| B1 | ValueRTS v2.6.0 | 3 | 3 / 3 = 100.0% [43.9, 100.0] | 3 / 3 = 100.0% [43.9, 100.0] |
| B1 | testmon | 17 | 2 / 8 = 25.0% [7.1, 59.1] (9 n/c) | 3 / 8 = 37.5% [13.7, 69.4] (9 n/c) |
| B1 | NameRTS | 26 | 15 / 21 = 71.4% [50.0, 86.2] (5 n/c) | 15 / 21 = 71.4% [50.0, 86.2] (5 n/c) |
| B1 | EkstaP | 10 | 8 / 10 = 80.0% [49.0, 94.3] | 8 / 10 = 80.0% [49.0, 94.3] |
| B1b | testmon | 3 | — (3 n/c) | — (3 n/c) |
| B1b | NameRTS | 12 | 1 / 3 = 33.3% [6.2, 79.2] (9 n/c) | 1 / 3 = 33.3% [6.2, 79.2] (9 n/c) |
| B1b | EkstaP | 4 | — (4 n/c) | — (4 n/c) |
| B3 | ValueRTS v2.6.0 | 24 | 22 / 24 = 91.7% [74.2, 97.7] | 23 / 24 = 95.8% [79.8, 99.3] |
| B3 | testmon | 58 | 21 / 57 = 36.8% [25.5, 49.8] (1 n/c) | 23 / 57 = 40.4% [28.6, 53.3] (1 n/c) |
| B3 | NameRTS | 59 | 16 / 53 = 30.2% [19.5, 43.5] (6 n/c) | 16 / 53 = 30.2% [19.5, 43.5] (6 n/c) |
| B3 | EkstaP | 5 | 2 / 5 = 40.0% [11.8, 76.9] | 2 / 5 = 40.0% [11.8, 76.9] |
| B3 | traditional rule | 20 | 20 / 20 = 100.0% [83.9, 100.0] | 20 / 20 = 100.0% [83.9, 100.0] |

## NameRTS on B1: share of safe pair-scenarios under each measure (plain reference, fair variant pending)

| Scenario | Pairs | per test, plain | per file, plain |
|---|---|---|---|
| F | all | 384 / 498 = 77.1% [73.2, 80.6] | 384 / 498 = 77.1% [73.2, 80.6] |
| F | breaking | 13 / 16 = 81.2% [57.0, 93.4] | 13 / 16 = 81.2% [57.0, 93.4] |
| S | all | 370 / 496 = 74.6% [70.6, 78.2] | 370 / 496 = 74.6% [70.6, 78.2] |
| S | breaking | 51 / 82 = 62.2% [51.4, 71.9] | 51 / 82 = 62.2% [51.4, 71.9] |

## Reconciliation with NameRTS's paper (SafeR 99.6%), B1 F, commits in its published dataset (plain reference, fair variant pending)

(r1) its definition and its ground truth with our selection; (r2) its published selection, same ground truth; (r3) our file-level reference from ValueRTS's maps with our selection. Safe commits / commits.

| Project | Commits | Our parent = its true_parent | Paper SafeR | r2 published | r1 one process | r1 one process, parent matches | r1 isolated |
|---|---|---|---|---|---|---|---|
| dask | 50 | 50 | 100.0 | 50/50 (100.0%) | 46/49 (93.9%) | 46/49 (93.9%) | 7/7 (100.0%) |
| loguru | 50 | 50 | 100.0 | 50/50 (100.0%) | 48/50 (96.0%) | 48/50 (96.0%) | 50/50 (100.0%) |
| pvlib | 50 | 50 | 100.0 | 50/50 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) |
| pylint | 50 | 50 | 98.0 | 49/50 (98.0%) | 49/50 (98.0%) | 49/50 (98.0%) | — |
| seaborn | 50 | 50 | 100.0 | 50/50 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) |
| sphinx | 50 | 50 | 98.0 | 49/50 (98.0%) | 25/50 (50.0%) | 25/50 (50.0%) | 47/50 (94.0%) |
| sympy | 50 | 50 | 100.0 | 50/50 (100.0%) | 43/50 (86.0%) | 43/50 (86.0%) | — |
| xarray | 50 | 50 | 100.0 | 50/50 (100.0%) | 47/50 (94.0%) | 47/50 (94.0%) | 15/15 (100.0%) |
| **pooled** | 400 | 400 | 99.6 (paper, over its projects) | 398/400 (99.5%) | 358/399 (89.7%) | 358/399 (89.7%) | 219/222 (98.6%) |

r3 (our file-level reference from ValueRTS's maps, plain and fair) is pending with the fair recomputation; r1 isolated uses the isolation rerun's rows where they exist (loguru, pvlib).

Reading the gap: r2 against the paper checks we read its files as it did; r1 against r2 is the selection (our runs of NameRTS); one process against isolated is the process mode; r1 against r3 plain is the reference (its ground truth against ValueRTS's maps, function against file granularity); r3 plain against fair is comment-only and formatting edits; the parent-match column is the commit pairing.

- dask 7073bd348ab1 (r1, one process): ground-truth files not selected: `dask/array/_array_expr/tests/test_collection.py`, `dask/array/tests/test_array_core.py`, `dask/array/tests/test_array_function.py`, `dask/array/tests/test_array_utils.py`, `dask/array/tests/test_atop.py`, `dask/array/tests/test_chunk.py`, `dask/array/tests/test_creation.py`, `dask/array/tests/test_dispatch.py`, `dask/array/tests/test_fft.py`, `dask/array/tests/test_gufunc.py`
- dask 7751beb21807 (r1, one process): ground-truth files not selected: `dask/array/tests/test_array_core.py`, `dask/array/tests/test_rechunk.py`, `dask/bag/tests/test_bag.py`, `dask/dataframe/dask_expr/io/tests/test_delayed.py`, `dask/dataframe/dask_expr/tests/test_align_partitions.py`, `dask/dataframe/dask_expr/tests/test_categorical.py`, `dask/dataframe/dask_expr/tests/test_concat.py`, `dask/dataframe/dask_expr/tests/test_core.py`, `dask/dataframe/dask_expr/tests/test_cumulative.py`, `dask/dataframe/dask_expr/tests/test_datetime.py`
- dask 9f2d9046a29c (r1, one process): ground-truth files not selected: `dask/array/tests/test_array_core.py`, `dask/array/tests/test_rechunk.py`, `dask/bag/tests/test_bag.py`, `dask/dataframe/dask_expr/io/tests/test_delayed.py`, `dask/dataframe/dask_expr/io/tests/test_distributed.py`, `dask/dataframe/dask_expr/io/tests/test_from_pandas.py`, `dask/dataframe/dask_expr/io/tests/test_io.py`, `dask/dataframe/dask_expr/io/tests/test_parquet.py`, `dask/dataframe/dask_expr/tests/test_align_partitions.py`, `dask/dataframe/dask_expr/tests/test_categorical.py`
- loguru 3ace6db5a8d7 (r1, one process): ground-truth files not selected: `tests/test_add_option_enqueue.py`, `tests/test_coroutine_sink.py`, `tests/test_exceptions_catch.py`, `tests/test_filesink_delay.py`, `tests/test_filesink_permissions.py`, `tests/test_filesink_watch.py`, `tests/test_formatting.py`, `tests/test_locks.py`, `tests/test_opt.py`, `tests/test_standard_handler.py`
- loguru dfe9607a233f (r1, one process): ground-truth files not selected: `tests/test_add_option_enqueue.py`, `tests/test_coroutine_sink.py`, `tests/test_exceptions_catch.py`, `tests/test_filesink_delay.py`, `tests/test_filesink_permissions.py`, `tests/test_filesink_watch.py`, `tests/test_formatting.py`, `tests/test_locks.py`, `tests/test_opt.py`, `tests/test_standard_handler.py`
- pylint 7d6f3f230e03 (r1, one process): ground-truth files not selected: `tests/pyreverse/test_inspector.py`, `tests/pyreverse/test_main.py`, `tests/pyreverse/test_writer.py`, `tests/test_pylint_runners.py`
- sphinx 08c7ee36cf56 (r1, one process): ground-truth files not selected: `tests/test_builders/test_build_html_download.py`, `tests/test_builders/test_build_manpage.py`, `tests/test_builders/test_build_texinfo.py`, `tests/test_environment/test_environment.py`
- sphinx 10a7a6c56919 (r1, one process): ground-truth files not selected: `tests/test_builders/test_build_html_download.py`, `tests/test_builders/test_build_manpage.py`, `tests/test_builders/test_build_texinfo.py`, `tests/test_environment/test_environment.py`
- sphinx 1156555fcc63 (r1, one process): ground-truth files not selected: `tests/test_builders/test_build_manpage.py`, `tests/test_builders/test_build_texinfo.py`
- sphinx 2b5c693c86cf (r1, one process): ground-truth files not selected: `tests/test_builders/test_build_html_download.py`, `tests/test_builders/test_build_texinfo.py`, `tests/test_directives/test_directive_code.py`, `tests/test_environment/test_environment.py`, `tests/test_extensions/test_ext_coverage.py`
- sphinx 342b30e1de39 (r1, one process): ground-truth files not selected: `tests/test_builders/test_build_html_download.py`, `tests/test_builders/test_build_html_image.py`, `tests/test_builders/test_build_texinfo.py`, `tests/test_environment/test_environment.py`, `tests/test_extensions/test_ext_coverage.py`, `tests/test_extensions/test_ext_inheritance_diagram.py`
- sphinx 4c89a82c1db1 (r1, one process): ground-truth files not selected: `tests/test_builders/test_build_html_download.py`, `tests/test_builders/test_build_manpage.py`, `tests/test_builders/test_build_texinfo.py`, `tests/test_environment/test_environment.py`
- sphinx 54e80f70ae29 (r1, one process): ground-truth files not selected: `tests/test_builders/test_build_html_download.py`, `tests/test_builders/test_build_manpage.py`, `tests/test_builders/test_build_texinfo.py`, `tests/test_environment/test_environment.py`
- sphinx 6083b5a550d0 (r1, one process): ground-truth files not selected: `tests/test_builders/test_build_html_download.py`, `tests/test_builders/test_build_manpage.py`, `tests/test_builders/test_build_texinfo.py`, `tests/test_environment/test_environment.py`
- sphinx 7121e990e418 (r1, one process): ground-truth files not selected: `tests/test_builders/test_build_html_download.py`, `tests/test_builders/test_build_manpage.py`, `tests/test_builders/test_build_texinfo.py`, `tests/test_environment/test_environment.py`
- sphinx 8923f086769e (r1, one process): ground-truth files not selected: `tests/test_builders/test_build_html_download.py`, `tests/test_builders/test_build_manpage.py`, `tests/test_builders/test_build_texinfo.py`, `tests/test_environment/test_environment.py`
- sympy 09f466791138 (r1, one process): ground-truth files not selected: `sympy/plotting/pygletplot/tests/test_plotting.py`
- sympy 13bb6ab638b2 (r1, one process): ground-truth files not selected: `sympy/geometry/tests/test_curve.py`, `sympy/series/tests/test_fourier.py`, `sympy/tensor/tests/test_tensor.py`
- sympy 363f2937d49f (r1, one process): ground-truth files not selected: `sympy/plotting/pygletplot/tests/test_plotting.py`
- sympy a96ca753d206 (r1, one process): ground-truth files not selected: `sympy/geometry/tests/test_curve.py`, `sympy/series/tests/test_fourier.py`, `sympy/tensor/tests/test_tensor.py`
- sympy d8c57107dfde (r1, one process): ground-truth files not selected: `sympy/geometry/tests/test_curve.py`, `sympy/series/tests/test_fourier.py`, `sympy/tensor/tests/test_tensor.py`
- sympy f08d10cd2d88 (r1, one process): ground-truth files not selected: `sympy/core/tests/test_power.py`
- sympy fe5acc309a24 (r1, one process): ground-truth files not selected: `sympy/geometry/tests/test_curve.py`, `sympy/series/tests/test_fourier.py`, `sympy/tensor/tests/test_tensor.py`
- xarray 30743945538c (r1, one process): ground-truth files not selected: `xarray/tests/test_dataarray.py`
- xarray 516ec07ef222 (r1, one process): ground-truth files not selected: `xarray/tests/test_dataarray.py`
- xarray c43a3749b3ae (r1, one process): ground-truth files not selected: `xarray/tests/test_dataarray.py`

## Every such case for NameRTS and testmon (per test, fair; plain-only cases marked) (plain reference, fair variant pending)

### NameRTS, B1 (0 fair, 15 plain only)

- pvlib `ae7de9738e9714c5a87faece94f5f202486499ce` S (plain reference only): 1 missed: `tests/test_atmosphere.py::test_first_solar_spectral_correction_deprecated`; cause: removed or renamed name
- pvlib `c18c79670528172194608ca60f84e517350fb94e` S (plain reference only): 1 missed: `tests/test_pvsystem.py::test_sapm_spectral_loss_deprecated`; cause: removed or renamed name
- pygments `6a62df1d1fc77af7e9fc61325ef376297cadffbb` S (plain reference only): 1 missed: `tests/examplefiles/vim/phpcomplete.vim::`; cause: failing test is not a Python test file, which the tool does not treat as a test
- pygments `7a45519e886fb5bda97830535720c7a56d9bf150` S (plain reference only): 1 missed: `tests/snippets/kusto/test_kusto.txt::`; cause: failing test is not a Python test file, which the tool does not treat as a test
- pygments `9c436b34ccafdf9376527f66c6e587ffe0d1b84c` S (plain reference only): 1 missed: `tests/examplefiles/go/generics.go::`; cause: failing test is not a Python test file, which the tool does not treat as a test
- pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` S (plain reference only): 1 missed: `tests/examplefiles/fstar/example.fst::`; cause: failing test is not a Python test file, which the tool does not treat as a test
- pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` F (plain reference only): 1 missed: `tests/examplefiles/fstar/example.fst::`; cause: failing test is not a Python test file, which the tool does not treat as a test
- pygments `dab45b6e440a4b3bd05439b425858d94ddb4a5d8` S (plain reference only): 1 missed: `tests/examplefiles/swift/test.swift::`; cause: failing test is not a Python test file, which the tool does not treat as a test
- loguru `dcf42d962567723c0195bb8b2bb6fd764ecf41ae` F (plain reference only): 1 missed: `tests/typesafety/test_logger.yml::invalid_add_argument`; cause: failing test is not a Python test file, which the tool does not treat as a test
- loguru `9311c763bb3528f87c3c5a13a25ec7387f2cc545` S (plain reference only): 17 missed: `tests/test_pickling.py::test_pickling_file_handler`, `tests/test_pickling.py::test_pickling_file_handler_compression[compression_function]`, `tests/test_pickling.py::test_pickling_file_handler_compression[gz]`, `tests/test_pickling.py::test_pickling_file_handler_compression[tar]`, `tests/test_pickling.py::test_pickling_file_handler_compression[zip]`, `tests/test_pickling.py::test_pickling_file_handler_retention[10 days]`, `tests/test_pickling.py::test_pickling_file_handler_retention[1000]`, `tests/test_pickling.py::test_pickling_file_handler_retention[retention1]` … (+9); cause: tool-specific (NameRTS: does not track pytest's configuration)
- loguru `a068c14ba6a5cdfb239b60e89e72262494ff653f` F (plain reference only): 30 missed: `tests/typesafety/test_logger.yml::async_sink_options`, `tests/typesafety/test_logger.yml::await_completion`, `tests/typesafety/test_logger.yml::basic_logger_usage[method=critical]`, `tests/typesafety/test_logger.yml::basic_logger_usage[method=debug]`, `tests/typesafety/test_logger.yml::basic_logger_usage[method=error]`, `tests/typesafety/test_logger.yml::basic_logger_usage[method=exception]`, `tests/typesafety/test_logger.yml::basic_logger_usage[method=info]`, `tests/typesafety/test_logger.yml::basic_logger_usage[method=success]` … (+22); cause: failing test is not a Python test file, which the tool does not treat as a test
- seaborn `03d703b80f0fcc20a037d476af0d1fb25b5f3870` S (plain reference only): 1 missed: `tests/test_statistics.py`; cause: file that fails to import or collect
- sympy `8fcd3ac17435863ffe007ee62e7e8aca997e082b` S (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed
- sympy `8fcd3ac17435863ffe007ee62e7e8aca997e082b` F (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed
- sympy `f340d66ac76531c8d9e89c67cee6938d1d83f46c` F (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed

### NameRTS, B1b (0 fair, 1 plain only)

- sympy__sympy `sympy__sympy-21769` R (plain reference only): 1 missed: `sympy/physics/quantum/tests/test_printing.py::test_cg`; cause: not diagnosed

### NameRTS, B3 (0 fair, 16 plain only)

- pylint-dev__pylint `pylint-dev__pylint-4492::test/20240728_s` A (plain reference only): 2 missed: `tests/test_epylint.py::test_epylint_good_command`, `tests/test_epylint.py::test_epylint_strange_command`; cause: not diagnosed
- pylint-dev__pylint `pylint-dev__pylint-5136::test/20250131_a` A (plain reference only): 2 missed: `tests/test_epylint.py::test_epylint_good_command`, `tests/test_epylint.py::test_epylint_strange_command`; cause: not diagnosed
- pydata__xarray `pydata__xarray-6721::verified/20250726_m` A (plain reference only): 11643 missed: `xarray/tests/test_accessor_dt.py::TestDatetimeAccessor::test_accessor_method[ceil-D]`, `xarray/tests/test_accessor_dt.py::TestDatetimeAccessor::test_accessor_method[floor-D]`, `xarray/tests/test_accessor_dt.py::TestDatetimeAccessor::test_accessor_method[round-D]`, `xarray/tests/test_accessor_dt.py::TestDatetimeAccessor::test_calendar`, `xarray/tests/test_accessor_dt.py::TestDatetimeAccessor::test_dask_accessor_method[ceil-D]`, `xarray/tests/test_accessor_dt.py::TestDatetimeAccessor::test_dask_accessor_method[floor-D]`, `xarray/tests/test_accessor_dt.py::TestDatetimeAccessor::test_dask_accessor_method[round-D]`, `xarray/tests/test_accessor_dt.py::TestDatetimeAccessor::test_dask_accessor_method[strftime-%Y-%m-%d %H:%M:%S]` … (+11635); cause: file that fails to import or collect
- sphinx-doc__sphinx `sphinx-doc__sphinx-9602::verified/202409` A (plain reference only): 5 missed: `tests/test_build_linkcheck.py::test_limit_rate_bails_out_after_waiting_max_time`, `tests/test_build_linkcheck.py::test_limit_rate_clips_wait_time_to_max_time`, `tests/test_build_linkcheck.py::test_limit_rate_default_sleep`, `tests/test_build_linkcheck.py::test_limit_rate_doubles_previous_wait_time`, `tests/test_build_linkcheck.py::test_limit_rate_user_max_delay`; cause: not diagnosed
- sympy__sympy `sympy__sympy-21596::verified/20250117_wa` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed
- sympy__sympy `sympy__sympy-23808::test/20250227_sweage` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed
- sympy__sympy `sympy__sympy-23808::test/20250131_amazon` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed
- sympy__sympy `sympy__sympy-23262::verified/20241002_li` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed
- sympy__sympy `sympy__sympy-21286::test/20250131_amazon` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed
- sphinx-doc__sphinx `sphinx-doc__sphinx-10449::verified/20240` A (plain reference only): 5 missed: `tests/test_build_linkcheck.py::test_limit_rate_bails_out_after_waiting_max_time`, `tests/test_build_linkcheck.py::test_limit_rate_clips_wait_time_to_max_time`, `tests/test_build_linkcheck.py::test_limit_rate_default_sleep`, `tests/test_build_linkcheck.py::test_limit_rate_doubles_previous_wait_time`, `tests/test_build_linkcheck.py::test_limit_rate_user_max_delay`; cause: not diagnosed
- sympy__sympy `sympy__sympy-22714::lite/20241203_Kortix` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed
- sympy__sympy `sympy__sympy-22914::verified/20241001_nf` A (plain reference only): 10353 missed: `sympy/algebras/tests/test_quaternion.py::test_issue_16318`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_axis_angle`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_axis_angle_simplification`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_complex_real_addition`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_construction`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_conversions`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_evalf`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_functions` … (+10345); cause: file that fails to import or collect
- sympy__sympy `sympy__sympy-21101::test/20250131_amazon` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed
- sympy__sympy `sympy__sympy-21436::test/20241121_autoco` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed
- sympy__sympy `sympy__sympy-21614::lite/20241117_reprod` A (plain reference only): 9915 missed: `sympy/algebras/tests/test_quaternion.py::test_issue_16318`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_complex_real_addition`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_construction`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_conversions`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_functions`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_multiplication`, `sympy/algebras/tests/test_quaternion.py::test_quaternion_rotation_iss1593`, `sympy/assumptions/tests/test_assumptions_2.py::test_equal` … (+9907); cause: file that fails to import or collect
- sympy__sympy `sympy__sympy-22080::verified/20250405_am` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: not diagnosed

### testmon, B1 (0 fair, 2 plain only)

- pvlib `ae7de9738e9714c5a87faece94f5f202486499ce` S (plain reference only): 1 missed: `tests/test_atmosphere.py::test_first_solar_spectral_correction_deprecated`; cause: removed or renamed name
- pvlib `c18c79670528172194608ca60f84e517350fb94e` S (plain reference only): 1 missed: `tests/test_pvsystem.py::test_sapm_spectral_loss_deprecated`; cause: removed or renamed name

### testmon, B3 (0 fair, 21 plain only)

- pylint-dev__pylint `pylint-dev__pylint-4492::test/20240728_s` A (plain reference only): 4 missed: `tests/test_epylint.py::test_epylint_good_command`, `tests/test_epylint.py::test_epylint_strange_command`, `tests/test_self.py::TestRunTC::test_can_list_directories_without_dunder_init`, `tests/test_self.py::TestRunTC::test_do_not_import_files_from_local_directory`; cause: not diagnosed
- pylint-dev__pylint `pylint-dev__pylint-5136::test/20250131_a` A (plain reference only): 2 missed: `tests/test_epylint.py::test_epylint_good_command`, `tests/test_epylint.py::test_epylint_strange_command`; cause: not diagnosed
- sphinx-doc__sphinx `sphinx-doc__sphinx-10435::verified/20250` A (plain reference only): 27 missed: `tests/test_build_html.py::test_html5_output[includes.html-expect14]`, `tests/test_build_html.py::test_html5_output[includes.html-expect15]`, `tests/test_build_html.py::test_html5_output[includes.html-expect16]`, `tests/test_build_html.py::test_html5_output[includes.html-expect17]`, `tests/test_build_html.py::test_html5_output[includes.html-expect18]`, `tests/test_build_html.py::test_html5_output[includes.html-expect19]`, `tests/test_build_html.py::test_html5_output[includes.html-expect20]`, `tests/test_build_html.py::test_html5_output[includes.html-expect21]` … (+19); cause: state shared across test files
- sympy__sympy `sympy__sympy-21596::verified/20250117_wa` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-23808::test/20250227_sweage` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-23808::test/20250131_amazon` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-23262::verified/20241002_li` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-21370::test/20241121_autoco` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-22236::test/20240820_honeyc` A (plain reference only): 1 missed: `sympy/utilities/tests/test_misc.py::test_debug_output`; cause: state shared within a test file
- sympy__sympy `sympy__sympy-22714::lite/20241203_Kortix` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-22914::verified/20250720_mi` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-23950::verified/20240918_li` A (plain reference only): 5 missed: `sympy/stats/tests/test_finite_rv.py::test_binomial_numeric`, `sympy/stats/tests/test_finite_rv.py::test_cdf`, `sympy/stats/tests/test_finite_rv.py::test_given`, `sympy/stats/tests/test_finite_rv.py::test_symbolic_conditions`, `sympy/stats/tests/test_rv.py::test_issue_6810`; cause: state shared within a test file
- sympy__sympy `sympy__sympy-22840::test/20241121_autoco` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-22840::lite/20241220_PatchK` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-21101::test/20241103_OpenHa` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-21101::test/20250131_amazon` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-21436::test/20241121_autoco` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-22080::verified/20251110_fr` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-22080::verified/20250930_za` A (plain reference only): 1 missed: `sympy/testing/tests/test_code_quality.py::test_files`; cause: file read as data
- sympy__sympy `sympy__sympy-22080::verified/20240728_sw` A (plain reference only): 1 missed: `sympy/utilities/tests/test_lambdify.py::test_math_transl`; cause: state shared within a test file
- sympy__sympy `sympy__sympy-23413::verified/20240728_sw` A (plain reference only): 4 missed: `sympy/combinatorics/tests/test_pc_groups.py::test_exponent_vector`, `sympy/combinatorics/tests/test_pc_groups.py::test_induced_pcgs`, `sympy/combinatorics/tests/test_pc_groups.py::test_pc_presentation`, `sympy/combinatorics/tests/test_rewriting.py`; cause: tool-specific (testmon: no record holds the changed block)

## Rows with no stored reference, per tool, and why

| Benchmark | Tool | Reason | Pair-scenarios |
|---|---|---|---|
| B1b | EkstaP | the tool's entry was scored without one | 160 |
| B1b | NameRTS | isolated entry (final rows): reference count not stored and not inferable (single-process entry has no reference count) | 131 |
| B1b | NameRTS | the tool has no result (did not run, error or no row) | 17 |
| B1b | NameRTS | the tool's entry was scored without one | 12 |
| B1b | ValueRTS v2.6.0 | the tool's entry was scored without one | 3 |
| B1b | testmon | the tool's entry was scored without one | 72 |
| B1b | testmon | the tool has no result (did not run, error or no row) | 1 |
| B1b | traditional rule | the tool's entry was scored without one | 3 |
| B1 | EkstaP | the tool's entry was scored without one | 143 |
| B1 | EkstaP | the pair's new map is missing | 2 |
| B1 | NameRTS | isolated entry (final rows): reference count not stored and not inferable (files differ, not inferable) | 156 |
| B1 | NameRTS | isolated entry (final rows): reference count not stored and not inferable (single-process entry has no reference count) | 38 |
| B1 | NameRTS | the tool's entry was scored without one | 24 |
| B1 | NameRTS | the pair's new map is missing | 2 |
| B1 | NameRTS | the tool has no result (did not run, error or no row) | 2 |
| B1 | ValueRTS v2.6.0 | the tool's entry was scored without one | 48 |
| B1 | ValueRTS v2.6.0 | the pair's new map is missing | 2 |
| B1 | testmon | the tool's entry was scored without one | 331 |
| B1 | testmon | the pair's new map is missing | 4 |
| B1 | traditional rule | the tool's entry was scored without one | 48 |
| B1 | traditional rule | the pair's new map is missing | 2 |
| B3 | EkstaP | the tool's entry was scored without one | 8 |
| B3 | NameRTS | isolated entry (final rows): reference count not stored and not inferable (files differ, not inferable) | 32 |
| B3 | NameRTS | the tool has no result (did not run, error or no row) | 8 |
| B3 | NameRTS | isolated entry (final rows): reference count not stored and not inferable (single-process entry has no reference count) | 6 |
| B3 | NameRTS | the tool's entry was scored without one | 2 |
| B3 | ValueRTS v2.6.0 | the tool's entry was scored without one | 8 |
| B3 | testmon | the tool has no result (did not run, error or no row) | 33 |
| B3 | testmon | the tool's entry was scored without one | 6 |
| B3 | traditional rule | the tool's entry was scored without one | 8 |
| held-out | EkstaP | the tool's entry was scored without one | 2 |
| held-out | EkstaP | the tool has no result (did not run, error or no row) | 2 |
| held-out | NameRTS | the tool's entry was scored without one | 2 |
| held-out | ValueRTS v2.6.0 | the tool's entry was scored without one | 2 |
| held-out | testmon | the tool's entry was scored without one | 2 |
| held-out | traditional rule | the tool's entry was scored without one | 2 |

## B3: what can and cannot be computed

- The plain reference is stored for B3 (each row's `skipped_func`, from the instance's base map and the agent's patch applied forward), so the plain measures are computed for every counted case whose tool entry has it.
- The fair variant needs the base map and the patch's old and new sources (import_split.b3_changes): 0 B3 cases recomputed, 0 not computable .
- Cases on a map re-recorded on 12-14/15 (flagged, their reference is that map's): 23.
- What cannot be computed: a per-test execution reference at the patched state (the maps are recorded at the base, as for every benchmark), and NameRTS's own ground truth, which exists only for its 8 projects.

Recomputed reference against stored `skipped_func`: 0 mismatches; fair recomputation errors: 0.

