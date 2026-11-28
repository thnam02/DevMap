> PARTIAL, status check 20261128T1425Z: Task 4 audit over the projects finished so far (sqlglot, pygments); loguru, datasette, pvlib and B1b still running. The final report will be results/b1/RULES_AUDIT.md.

# Rules audit: which rules cost time and which do nothing (frozen v2.3.2)

Selection only, from the saved maps of every finished B1 pair (scenarios S and F) and every B1b instance; scored against the confirmed failures in the rows (b1.score: the selection within the item's universe, plus the tests of edited test files in F). Frozen Proviso v2.3.2 (src/ unchanged). `research/v2/rules_audit.py`.

Reproduction: 208 items audited; the normal selection recomputed here equals the stored v2.3.2 one in 208; 0 do not and are left out.

## A. Why the full suite ran

Items whose normal selection is the full suite or more than 90% of test time. Reason: the selection's own `reason` field (empty when the selection is not a fallback, i.e. selected tests that happen to cover most of the time).

Table 1: per reason. 'Off' is the selection with the fallback that matches the reason switched off (newfiles for new/deleted source files, config, data, syntax); other reasons have no switch of their own.

| Reason | Items | Median % time, on | Switch | Median % time, off | Median % tests, off | Failing tests missed with it off |
|---|---|---|---|---|---|---|
| 90% shortcut (edited functions reach most test time) | 20 | 100.0 | (none) | - | - | - |
| no fallback reason (reason field empty: a selection over 90% of time) | 19 | 98.4 | (none) | - | - | - |
| data file with no record | 5 | 100.0 | data | 1.1 | 0.2 | 0 |

Every fallback switched off alone, on all these items (not only the matching reason):

| Switch | Items where it changes the selection | Median % time off (those items) | Failing tests missed off |
|---|---|---|---|
| newfiles | 0 | 0.0 | 0 |
| config | 0 | 0.0 | 0 |
| data | 6 | 1.3 | 0 |
| syntax | 0 | 0.0 | 0 |

Table 2: items where switching a fallback off loses a failing test (the cases that justify the rule).

| Set | Project | Pair | Scenario | Switch off | Failing test no longer selected | Reason |
|---|---|---|---|---|---|---|
| none | | | | | | |

## B. Always-selected tests

The map records that a test is always selected but not why. Grouped by what the test's code does (its function; else its file's helpers and fixtures), on each project's first pair's map.

| Project | Group | Tests | Share of suite time |
|---|---|---|---|
| sqlglot | worker processes (in the file's helpers or fixtures) | 3 | 15.7% |
| sqlglot | Python subprocess | 1 | 0.1% |
| pygments | not recorded (the test's recording was lost) | 3 | 0.0% |
| pygments | other | 1 | 0.1% |

The three slowest always-selected tests per project:

- sqlglot: `tests/test_executor.py::TestExecutor::test_execute_tpcds` (23.5 s): worker processes (in the file's helpers or fixtures) (`ProcessPoolExecutor` in its code)
- sqlglot: `tests/test_executor.py::TestExecutor::test_execute_tpch` (2.5 s): worker processes (in the file's helpers or fixtures) (`ProcessPoolExecutor` in its code)
- sqlglot: `tests/test_optimizer.py::TestOptimizer::test_canonicalize` (1.2 s): worker processes (in the file's helpers or fixtures) (`ProcessPoolExecutor` in its code)
- pygments: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt` (0.0 s): other
- pygments: `tests/examplefiles/python/linecontinuation.py::` (0.0 s): not recorded (the test's recording was lost) (`no record` in its code)
- pygments: `tests/examplefiles/python/switch_case.py::` (0.0 s): not recorded (the test's recording was lost) (`no record` in its code)

## C. Precision rules, one at a time

Each rule switched off alone (PROVISO_OFF=<rule>) on every item. Differs: items whose selection changes. Median change in % tests and % time over the items that differ. Missed: confirmed failing tests not selected, with the rule on (normal) and off.

| Rule | Project | Items | Differs | Median change % tests | Median change % time | Missed on | Missed off | Verdict |
|---|---|---|---|---|---|---|---|---|
| hints | pygments | 104 | 0 | +0.00 | +0.00 | 0 | 0 | |
| hints | sqlglot | 104 | 0 | +0.00 | +0.00 | 0 | 0 | |
| docs | pygments | 104 | 2 | +3.22 | +2.80 | 0 | 0 | |
| docs | sqlglot | 104 | 6 | +2.23 | +68.50 | 0 | 0 | |
| callers | pygments | 104 | 5 | +1.21 | +0.05 | 0 | 0 | |
| callers | sqlglot | 104 | 4 | +11.71 | +4.64 | 0 | 0 | |
| bindings | pygments | 104 | 0 | +0.00 | +0.00 | 0 | 0 | |
| bindings | sqlglot | 104 | 0 | +0.00 | +0.00 | 0 | 0 | |

Verdicts (nothing deleted):

- hints: no measured effect (changes the selection in no item): candidate to delete
- docs: keep: switching it off costs +35.65 points of median % time over 8 items
- callers: keep: switching it off costs +1.03 points of median % time over 9 items
- bindings: no measured effect (changes the selection in no item): candidate to delete

## D. The pydantic special case (datasette, v2.3.2 baseline)

No-change check (ValueRTS's base snapshot of the unchanged parent against a snapshot of it in a second folder) with v2.3.2 as is: values reported per pair: a8e13cc489 0, 9bce2eec7c 0, 1538832830 0 (expected 0). The comparison with the v2.5 mechanism comes from the v2.5 worktree.

## Summary

1. Costliest full-suite reason: 90% shortcut (edited functions reach most test time) (20 items); switching its fallback off never lost a failing test.
2. Fallbacks: switching one off lost 0 failing test(s) over all items.
3. Share of suite time in always-selected tests: sqlglot 15.8%; pygments 0.1%.
4. Precision rules: keep: docs, callers; no measured effect: hints, bindings.
5. pydantic case (datasette, v2.3.2): values that differ with no change, per pair: 0, 0, 0 (expected 0).
