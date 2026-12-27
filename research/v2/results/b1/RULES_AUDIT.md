# Rules audit: which rules cost time and which do nothing (frozen v2.3.2)

Selection only, from the saved maps of every finished B1 pair (scenarios S and F) and every B1b instance; scored against the confirmed failures in the rows (b1.score: the selection within the item's universe, plus the tests of edited test files in F). Frozen Proviso v2.3.2 (src/ unchanged). `research/v2/rules_audit.py`.

8 items were rerun after being frozen during run (old records kept in audit/superseded/). The freezes were caused by a guard that counted page cache, not by memory pressure.

Reproduction: 982 items audited; the normal selection recomputed here equals the stored v2.3.2 one in 982; 0 do not and are left out.

## A. Why the full suite ran

Items whose normal selection is the full suite or more than 90% of test time. Reason: the selection's own `reason` field (empty when the selection is not a fallback, i.e. selected tests that happen to cover most of the time).

Table 1: per reason. 'Off' is the selection with the fallback that matches the reason switched off (newfiles for new/deleted source files, config, data, syntax); other reasons have no switch of their own.

| Reason | Items | Median % time, on | Switch | Median % time, off | Median % tests, off | Failing tests missed with it off |
|---|---|---|---|---|---|---|
| no fallback reason (reason field empty: a selection over 90% of time) | 157 | 98.0 | (none) | - | - | - |
| 90% shortcut (edited functions reach most test time) | 76 | 100.0 | (none) | - | - | - |
| config file changed | 18 | 100.0 | config | 60.8 | 45.9 | 17 |
| data file with no record | 7 | 100.0 | data | 1.1 | 0.2 | 0 |

Every fallback switched off alone, on all these items (not only the matching reason):

| Switch | Items where it changes the selection | Median % time off (those items) | Failing tests missed off |
|---|---|---|---|
| newfiles | 7 | 100.0 | 0 |
| config | 15 | 42.4 | 17 |
| data | 12 | 46.0 | 0 |
| syntax | 0 | 0.0 | 0 |

Table 2: items where switching a fallback off loses a failing test (the cases that justify the rule).

| Set | Project | Pair | Scenario | Switch off | Failing test no longer selected | Reason |
|---|---|---|---|---|---|---|
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_compression[compression_function]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_compression[gz]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_compression[tar]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_compression[zip]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_retention[10 days]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_retention[1000]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_retention[retention1]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_retention[retention_function]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_rotation[1000]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_rotation[10:00]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_rotation[200 MB]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_rotation[5 hours]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_rotation[daily]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_rotation[rotation2]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_rotation[rotation3]` | config file changed |
| b1 | loguru | 9311c763bb | S | config | `tests/test_pickling.py::test_pickling_file_handler_rotation[rotation_function]` | config file changed |

## B. Always-selected tests

The map records that a test is always selected but not why. Grouped by what the test's code does (its function; else its file's helpers and fixtures), on each project's first pair's map.

| Project | Group | Tests | Share of suite time |
|---|---|---|---|
| sqlglot | worker processes (in the file's helpers or fixtures) | 3 | 15.7% |
| sqlglot | Python subprocess | 1 | 0.1% |
| pygments | not recorded (the test's recording was lost) | 3 | 0.0% |
| pygments | other | 1 | 0.1% |
| loguru | Python subprocess (in the file's helpers or fixtures) | 89 | 11.2% |
| loguru | worker processes (in the file's helpers or fixtures) | 22 | 10.7% |
| loguru | worker processes | 7 | 1.0% |
| datasette | Python subprocess (in the file's helpers or fixtures) | 7 | 5.2% |
| datasette | Python subprocess | 4 | 2.4% |
| datasette | other | 1 | 0.2% |
| pvlib | (none) | 0 | 0% |
| pylint | worker processes (in the file's helpers or fixtures) | 34 | 2.1% |
| pylint | not recorded (the test's recording was lost) | 30 | 0.0% |
| pylint | Python subprocess | 18 | 6.6% |
| pylint | other | 7 | 5.4% |
| pylint | Python subprocess (in the file's helpers or fixtures) | 4 | 0.9% |
| pylint | worker processes | 2 | 0.1% |
| seaborn | (none) | 0 | 0% |

The three slowest always-selected tests per project:

- sqlglot: `tests/test_executor.py::TestExecutor::test_execute_tpcds` (23.5 s): worker processes (in the file's helpers or fixtures) (`ProcessPoolExecutor` in its code)
- sqlglot: `tests/test_executor.py::TestExecutor::test_execute_tpch` (2.5 s): worker processes (in the file's helpers or fixtures) (`ProcessPoolExecutor` in its code)
- sqlglot: `tests/test_optimizer.py::TestOptimizer::test_canonicalize` (1.2 s): worker processes (in the file's helpers or fixtures) (`ProcessPoolExecutor` in its code)
- pygments: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt` (0.0 s): other
- pygments: `tests/examplefiles/python/linecontinuation.py::` (0.0 s): not recorded (the test's recording was lost) (`no record` in its code)
- pygments: `tests/examplefiles/python/switch_case.py::` (0.0 s): not recorded (the test's recording was lost) (`no record` in its code)
- loguru: `tests/test_multiprocessing.py::test_no_deadlock_if_internal_lock_in_use[True-True]` (1.0 s): worker processes (in the file's helpers or fixtures) (`multiprocessing` in its code)
- loguru: `tests/test_multiprocessing.py::test_no_deadlock_if_internal_lock_in_use[True-False]` (1.0 s): worker processes (in the file's helpers or fixtures) (`multiprocessing` in its code)
- loguru: `tests/test_multiprocessing.py::test_no_deadlock_if_internal_lock_in_use[False-False]` (1.0 s): worker processes (in the file's helpers or fixtures) (`multiprocessing` in its code)
- datasette: `tests/test_pytest_autoclose_plugin.py::test_auto_close_of_instances_made_in_test_body` (2.5 s): Python subprocess (in the file's helpers or fixtures) (`subprocess` in its code)
- datasette: `tests/test_pytest_autoclose_plugin.py::test_opt_out_via_ini` (2.2 s): Python subprocess (in the file's helpers or fixtures) (`subprocess` in its code)
- datasette: `tests/test_pytest_autoclose_plugin.py::test_fixture_scoped_instance_is_not_closed` (2.1 s): Python subprocess (in the file's helpers or fixtures) (`subprocess` in its code)
- pylint: `tests/benchmark/test_baseline_benchmarks.py::TestEstablishBaselineBenchmarks::test_baseline_benchmark_j2_single_working_checker` (3.9 s): other
- pylint: `tests/benchmark/test_baseline_benchmarks.py::TestEstablishBaselineBenchmarks::test_baseline_lots_of_files_j2` (1.7 s): other
- pylint: `tests/test_self.py::TestRunTC::test_do_not_import_files_from_local_directory[args0]` (1.4 s): Python subprocess (`sys.executable` in its code)

## C. Precision rules, one at a time

Each rule switched off alone (PROVISO_OFF=<rule>) on every item. Differs: items whose selection changes. Median change in % tests and % time over the items that differ. Missed: confirmed failing tests not selected, with the rule on (normal) and off.

| Rule | Project | Items | Differs | Median change % tests | Median change % time | Missed on | Missed off | Verdict |
|---|---|---|---|---|---|---|---|---|
| hints | datasette | 104 | 0 | +0.00 | +0.00 | 0 | 0 | |
| hints | loguru | 100 | 0 | +0.00 | +0.00 | 0 | 0 | |
| hints | mwaskom__seaborn | 21 | 0 | +0.00 | +0.00 | 0 | 0 | |
| hints | pallets__flask | 10 | 0 | +0.00 | +0.00 | 0 | 0 | |
| hints | pvlib | 100 | 0 | +0.00 | +0.00 | 0 | 0 | |
| hints | pydata__xarray | 107 | 1 | +8.30 | +6.11 | 2 | 2 | |
| hints | pygments | 104 | 0 | +0.00 | +0.00 | 0 | 0 | |
| hints | pylint | 100 | 4 | +72.99 | +76.56 | 4 | 4 | |
| hints | pylint-dev__pylint | 40 | 0 | +0.00 | +0.00 | 0 | 0 | |
| hints | pytest-dev__pytest | 7 | 0 | +0.00 | +0.00 | 0 | 0 | |
| hints | seaborn | 100 | 2 | +12.73 | +11.87 | 0 | 0 | |
| hints | sphinx-doc__sphinx | 85 | 0 | +0.00 | +0.00 | 0 | 0 | |
| hints | sqlglot | 104 | 0 | +0.00 | +0.00 | 0 | 0 | |
| docs | datasette | 104 | 10 | +0.17 | +0.31 | 0 | 0 | |
| docs | loguru | 100 | 21 | +63.13 | +53.04 | 0 | 0 | |
| docs | mwaskom__seaborn | 21 | 2 | +0.72 | +2.01 | 0 | 0 | |
| docs | pallets__flask | 10 | 0 | +0.00 | +0.00 | 0 | 0 | |
| docs | pvlib | 100 | 24 | +4.35 | +2.67 | 0 | 0 | |
| docs | pydata__xarray | 107 | 5 | +0.24 | +0.08 | 2 | 2 | |
| docs | pygments | 104 | 2 | +3.22 | +2.80 | 0 | 0 | |
| docs | pylint | 100 | 13 | +1.79 | +1.32 | 4 | 4 | |
| docs | pylint-dev__pylint | 40 | 0 | +0.00 | +0.00 | 0 | 0 | |
| docs | pytest-dev__pytest | 7 | 0 | +0.00 | +0.00 | 0 | 0 | |
| docs | seaborn | 100 | 14 | +9.44 | +6.70 | 0 | 0 | |
| docs | sphinx-doc__sphinx | 85 | 0 | +0.00 | +0.00 | 0 | 0 | |
| docs | sqlglot | 104 | 6 | +2.23 | +68.50 | 0 | 0 | |
| callers | datasette | 104 | 4 | +0.06 | +0.00 | 0 | 0 | |
| callers | loguru | 100 | 0 | +0.00 | +0.00 | 0 | 0 | |
| callers | mwaskom__seaborn | 21 | 0 | +0.00 | +0.00 | 0 | 0 | |
| callers | pallets__flask | 10 | 0 | +0.00 | +0.00 | 0 | 0 | |
| callers | pvlib | 100 | 0 | +0.00 | +0.00 | 0 | 0 | |
| callers | pydata__xarray | 107 | 38 | +82.64 | +64.69 | 2 | 0 | |
| callers | pygments | 104 | 5 | +1.21 | +0.05 | 0 | 0 | |
| callers | pylint | 100 | 2 | +3.77 | +0.09 | 4 | 4 | |
| callers | pylint-dev__pylint | 40 | 5 | +4.03 | +0.09 | 0 | 0 | |
| callers | pytest-dev__pytest | 7 | 0 | +0.00 | +0.00 | 0 | 0 | |
| callers | seaborn | 100 | 6 | +6.93 | +9.81 | 0 | 0 | |
| callers | sphinx-doc__sphinx | 85 | 37 | +7.07 | +2.88 | 0 | 0 | |
| callers | sqlglot | 104 | 4 | +11.71 | +4.64 | 0 | 0 | |
| bindings | datasette | 104 | 10 | +7.77 | +0.58 | 0 | 0 | |
| bindings | loguru | 100 | 2 | +64.51 | +50.94 | 0 | 0 | |
| bindings | mwaskom__seaborn | 21 | 1 | +20.23 | +0.09 | 0 | 0 | |
| bindings | pallets__flask | 10 | 0 | +0.00 | +0.00 | 0 | 0 | |
| bindings | pvlib | 100 | 10 | +98.25 | +98.48 | 0 | 0 | |
| bindings | pydata__xarray | 107 | 16 | +40.96 | +38.37 | 2 | 0 | |
| bindings | pygments | 104 | 0 | +0.00 | +0.00 | 0 | 0 | |
| bindings | pylint | 100 | 10 | +57.80 | +63.52 | 4 | 4 | |
| bindings | pylint-dev__pylint | 40 | 9 | +1.52 | +0.08 | 0 | 0 | |
| bindings | pytest-dev__pytest | 7 | 0 | +0.00 | +0.00 | 0 | 0 | |
| bindings | seaborn | 100 | 9 | +12.50 | +8.81 | 0 | 0 | |
| bindings | sphinx-doc__sphinx | 85 | 17 | +7.26 | +3.55 | 0 | 0 | |
| bindings | sqlglot | 104 | 0 | +0.00 | +0.00 | 0 | 0 | |

Verdicts (nothing deleted):

- hints: keep: switching it off costs +29.35 points of median % time over 7 items
- docs: keep: switching it off costs +4.02 points of median % time over 97 items
- callers: keep: switching it off changes the missed count (2)
- bindings: keep: switching it off changes the missed count (2)

## D. The pydantic special case (datasette, v2.3.2 baseline)

No-change check (ValueRTS's base snapshot of the unchanged parent against a snapshot of it in a second folder) with v2.3.2 as is: values reported per pair: a8e13cc489 0, 9bce2eec7c 0, 1538832830 0 (expected 0). The comparison with the v2.5 mechanism comes from the v2.5 worktree.

## Summary

1. Costliest full-suite reason: no fallback reason (reason field empty: a selection over 90% of time) (157 items); switching its fallback off never lost a failing test.
2. Fallbacks: switching one off lost 17 failing test(s) over all items (config).
3. Share of suite time in always-selected tests: sqlglot 15.8%; pygments 0.1%; loguru 22.9%; datasette 7.8%; pvlib 0.0%; pylint 15.1%; seaborn 0.0%.
4. Precision rules: keep: hints, docs, callers, bindings.
5. pydantic case (datasette, v2.3.2): values that differ with no change, per pair: 0, 0, 0 (expected 0).
