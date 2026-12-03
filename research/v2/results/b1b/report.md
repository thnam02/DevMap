# B1b: reversed SWE-bench fixes

**Not runnable here, counted as skipped for every tool** (user decision, 2026-11-30): 5 instances whose stored rows are install errors; no separate environment is made for them (results/b1b/ENV_NOTES.md). pylint-dev__pylint 3.0 (8683, 8757, 8799, 8819): the isolated build fails (setuptools~=62.6 uses pkgutil.ImpImporter, removed in 3.12); without build isolation the tree installs, but pylint does not import with the environment's astroid 3.0.1 (no nodes.TryExcept), and no astroid fits the whole group; pytest-dev__pytest 6.3 (8250): no setuptools both accepts the commit's setup.cfg (setup_requires >=>=42.0) and builds on 3.12; the other pytest 6.3 instances install but collect nothing on 3.12.

Counted instances: those the inclusion rule keeps (at most 10% of tests failing at base, universe at least 5 s; the same for every tool; excluded rows stay in the data, marked `inclusion`). A tool whose own run did not run (its pytest run interrupted at collection: `did_not_run` on its result) is left out of that tool's numbers, never counted as a miss; its column says over how many instances it ran.

Universe (until every instance is redone): every repository's rows use "map" (tests in ValueRTS's map minus tests failing, or in files failing to collect, at the fixed version); rows per definition: map 264, plain 7. The ValueRTS-only redo re-scores them on P's plain-run universe (results/UNIVERSE_AUDIT.md).

**Suite limit** (seconds per suite run; rows written before the field existed ran at 1800 s): mwaskom__seaborn 1800 s; pallets__flask 1800 s; pydata__xarray 1800 s; pylint-dev__pylint 1800 s; pytest-dev__pytest 1800 s; sphinx-doc__sphinx 1800 s; sympy__sympy 3600 s.

**sympy__sympy: a fixed-order subset**, the first 25 of its 85 sampled instances in the sample's own seeded order (results/b1b/sample_list.txt), not picked by version or result; the other 60 stay queued and are not run. 0 of the 25 have a row so far. Its earlier rows that timed out at the 1800 s limit are superseded by the limit (superseded.jsonl), not counted as errors.

## mwaskom__seaborn: 9 bugs counted (12 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 9

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 9 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 96.4 | 99.4 |
| namerts | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 13.3 | 8.1 |
| proviso | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 10.5 | 6.2 |
| proviso-v2.3.2 | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 10.5 | 6.2 |
| run_all | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 9 / 9 | 8/9 | 11/12 | 8 / 11 | 8 / 11 | 8 / 11 | 2.7 | 0.1 |
| testmon | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 10.5 | 6.2 |
| traditional | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 10.5 | 6.2 |

ValueRTS misses in the instances the inclusion rule excludes (12 excluded): none.

Beside it: every instance that ran (21, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 21 / 21 | 0/21 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 92.2 | 99.2 |
| namerts | 21 / 21 | 0/21 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 10.1 | 6.3 |
| proviso | 21 / 21 | 0/21 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 5.5 | 3.8 |
| proviso-v2.3.2 | 17 / 21 | 0/17 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 5.5 | 3.8 |
| run_all | 21 / 21 | 0/21 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 21 / 21 | 19/21 | 31/34 | 19 / 31 | 19 / 31 | 19 / 31 | 2.8 | 0.1 |
| testmon | 20 / 21 | 0/20 | 0/32 | 0 / 0 | 0 / 0 | 0 / 0 | 6.6 | 4.1 |
| traditional | 21 / 21 | 0/21 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 5.5 | 4.1 |

## pallets__flask: 0 bugs counted (10 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 0

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 0 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|

ValueRTS misses in the instances the inclusion rule excludes (10 excluded): none.

Beside it: every instance that ran (10, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| namerts | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 13.1 | 6.1 |
| proviso | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 49.3 | 87.5 |
| proviso-v2.3.2 | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 49.3 | 87.5 |
| run_all | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 10 / 10 | 2/4 | 2/5 | 2 / 2 | 2 / 2 | 2 / 2 | 22.5 | 8.1 |
| testmon | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 20.7 | 13.2 |
| traditional | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 54.9 | 87.8 |

## pydata__xarray: 37 bugs counted (70 excluded by the inclusion rule, 1 skipped, 0 errors); FAIL_TO_PASS reproduced in 35

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 37 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 37 / 37 | 0/35 | 0/113 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| namerts | 34 / 37 | 0/32 | 0/107 | 0 / 0 | 0 / 0 | 0 / 0 | 19.7 | 36.5 |
| proviso | 37 / 37 | 0/35 | 0/113 | 0 / 0 | 0 / 0 | 0 / 0 | 9.3 | 17.5 |
| proviso-v2.3.2 | 7 / 37 | 0/7 | 0/28 | 0 / 0 | 0 / 0 | 0 / 0 | 13.5 | 27.7 |
| run_all | 37 / 37 | 0/35 | 0/113 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 37 / 37 | 28/35 | 100/113 | 28 / 100 | 28 / 100 | 28 / 100 | 3.0 | 0.9 |
| testmon | 37 / 37 | 1/35 | 1/113 | 1 / 1 | 0 / 0 | 0 / 0 | 9.3 | 17.6 |
| traditional | 37 / 37 | 0/35 | 0/113 | 0 / 0 | 0 / 0 | 0 / 0 | 9.6 | 19.7 |

EkstaP rerun: 4 instances were rerun after being frozen during run (old records kept in ekfix/superseded/). The freezes were caused by a guard that counted page cache, not by memory pressure. 4 of them were rerun once more, with the frozen run's EkstaP cache moved aside: the first rerun had reused it and ran no tests.

ValueRTS misses in the instances the inclusion rule excludes (70 excluded): `pydata__xarray-4758` (proviso, proviso-v2.3.2: `xarray/tests/test_missing.py`); `pydata__xarray-4911` (proviso: `xarray/tests/test_duck_array_ops.py::test_docs`) (results/b1b/MISS_DIAGNOSIS.md).

Beside it: every instance that ran (107, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 107 / 107 | 0/104 | 0/1704 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| namerts | 104 / 107 | 8/101 | 1058/1698 | 8 / 1058 | 8 / 1058 | 8 / 1058 | 30.5 | 43.9 |
| proviso | 107 / 107 | 2/104 | 2/1704 | 2 / 2 | 2 / 2 | 2 / 2 | 7.0 | 14.0 |
| proviso-v2.3.2 | 54 / 107 | 1/53 | 1/1386 | 1 / 1 | 1 / 1 | 1 / 1 | 7.9 | 14.1 |
| run_all | 107 / 107 | 0/104 | 0/1704 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 107 / 107 | 83/104 | 1625/1704 | 83 / 1625 | 83 / 1625 | 83 / 1625 | 1.3 | 0.9 |
| testmon | 107 / 107 | 9/104 | 15/1704 | 9 / 15 | 2 / 3 | 2 / 3 | 13.7 | 33.5 |
| traditional | 107 / 107 | 0/104 | 0/1704 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |

## pylint-dev__pylint: 21 bugs counted (19 excluded by the inclusion rule, 4 skipped, 0 errors); FAIL_TO_PASS reproduced in 15

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 21 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 21 / 21 | 1/19 | 1/73 | 1 / 1 | 1 / 1 | 1 / 1 | 99.8 | 100.0 |
| namerts | 11 / 21 | 0/10 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 47.2 | 92.7 |
| proviso | 21 / 21 | 0/19 | 0/73 | 0 / 0 | 0 / 0 | 0 / 0 | 87.3 | 99.8 |
| run_all | 21 / 21 | 0/19 | 0/73 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 21 / 21 | 12/19 | 40/73 | 12 / 40 | 12 / 40 | 12 / 40 | 3.9 | 0.2 |
| testmon | 21 / 21 | 5/19 | 8/73 | 5 / 8 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| traditional | 21 / 21 | 0/19 | 0/73 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |

ValueRTS misses in the instances the inclusion rule excludes (19 excluded): none.

Beside it: every instance that ran (40, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 40 / 40 | 1/36 | 1/106 | 1 / 1 | 1 / 1 | 1 / 1 | 99.8 | 100.0 |
| namerts | 25 / 40 | 2/22 | 2/51 | 2 / 2 | 2 / 2 | 2 / 2 | 54.6 | 87.5 |
| proviso | 40 / 40 | 0/36 | 0/106 | 0 / 0 | 0 / 0 | 0 / 0 | 85.0 | 99.8 |
| run_all | 40 / 40 | 0/36 | 0/106 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 40 / 40 | 25/36 | 66/106 | 25 / 66 | 25 / 66 | 25 / 66 | 3.9 | 1.7 |
| testmon | 40 / 40 | 7/36 | 10/106 | 7 / 10 | 0 / 0 | 0 / 0 | 77.9 | 95.3 |
| traditional | 40 / 40 | 0/36 | 0/106 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |

## pytest-dev__pytest: 7 bugs counted (0 excluded by the inclusion rule, 44 skipped, 0 errors); FAIL_TO_PASS reproduced in 7

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 7 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 7 / 7 | 3/7 | 5/26 | 3 / 5 | 3 / 5 | 3 / 5 | 82.4 | 80.9 |
| namerts | 0 / 7 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a |
| proviso | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| run_all | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 7 / 7 | 5/7 | 22/26 | 5 / 22 | 5 / 22 | 5 / 22 | 1.6 | 1.0 |
| testmon | 6 / 7 | 0/6 | 0/10 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| traditional | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |

ValueRTS misses in the instances the inclusion rule excludes (0 excluded): none.

Beside it: every instance that ran (7, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 7 / 7 | 3/7 | 5/26 | 3 / 5 | 3 / 5 | 3 / 5 | 82.4 | 80.9 |
| namerts | 0 / 7 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a |
| proviso | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| run_all | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 7 / 7 | 5/7 | 22/26 | 5 / 22 | 5 / 22 | 5 / 22 | 1.6 | 1.0 |
| testmon | 6 / 7 | 0/6 | 0/10 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| traditional | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |

## sphinx-doc__sphinx: 85 bugs counted (0 excluded by the inclusion rule, 32 skipped, 0 errors); FAIL_TO_PASS reproduced in 78

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 85 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 99.9 | 100.0 |
| namerts | 64 / 85 | 7/59 | 13/136 | 7 / 13 | 7 / 13 | 7 / 13 | 57.4 | 63.5 |
| proviso | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 35.1 | 90.1 |
| run_all | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 85 / 85 | 47/80 | 101/165 | 47 / 101 | 47 / 101 | 47 / 101 | 2.9 | 5.6 |
| testmon | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 36.3 | 48.3 |
| traditional | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 76.1 | 95.9 |

ValueRTS misses in the instances the inclusion rule excludes (0 excluded): none.

Beside it: every instance that ran (85, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Visible rule (bugs / tests) | Visible, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 99.9 | 100.0 |
| namerts | 64 / 85 | 7/59 | 13/136 | 7 / 13 | 7 / 13 | 7 / 13 | 57.4 | 63.5 |
| proviso | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 35.1 | 90.1 |
| run_all | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 85 / 85 | 47/80 | 101/165 | 47 / 101 | 47 / 101 | 47 / 101 | 2.9 | 5.6 |
| testmon | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 36.3 | 48.3 |
| traditional | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 76.1 | 95.9 |

## Inclusion rule per environment

Over the instances that ran (status ok). Criteria: A = over 10% of tests fail at base; B = universe under 5 s. "A only" / "B only": excluded by that criterion alone (the other one passes); "A and B": both fail; "A (any)" / "B (any)": excluded by that criterion whatever the other. Share failing at base = tests failing at base / tests at base, per instance.

| Repo | Version | Ran | Included | A only | B only | A and B | A (any) | B (any) | Excluded | Share failing at base: min / median / max | Skipped or error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mwaskom__seaborn | 0.12 | 16 | 4 | 12 | 0 | 0 | 12 | 0 | 12 | 1.4% / 35.6% / 44.3% | 0 |
| mwaskom__seaborn | 0.13 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0.9% / 1.2% / 1.4% | 0 |
| pallets__flask | 2.0 | 4 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 79.3% / 79.5% / 79.6% | 0 |
| pallets__flask | 2.2 | 2 | 0 | 0 | 0 | 2 | 2 | 2 | 2 | 76.3% / 76.4% / 76.4% | 0 |
| pallets__flask | 2.3 | 4 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 70.0% / 73.7% / 77.2% | 0 |
| pydata__xarray | 0.12 | 63 | 1 | 62 | 0 | 0 | 62 | 0 | 62 | 5.5% / 12.0% / 31.3% | 0 |
| pydata__xarray | 0.18 | 4 | 0 | 4 | 0 | 0 | 4 | 0 | 4 | 11.6% / 13.7% / 13.9% | 0 |
| pydata__xarray | 0.19 | 3 | 0 | 3 | 0 | 0 | 3 | 0 | 3 | 11.6% / 12.3% / 13.9% | 0 |
| pydata__xarray | 2022.03 | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 9.0% / 9.0% / 9.2% | 0 |
| pydata__xarray | 2022.06 | 18 | 17 | 1 | 0 | 0 | 1 | 0 | 1 | 5.5% / 5.5% / 18.2% | 0 |
| pydata__xarray | 2022.09 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 5.2% / 5.5% / 7.1% | 1 |
| pylint-dev__pylint | 2.10 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 8.8% / 9.0% / 9.3% | 0 |
| pylint-dev__pylint | 2.11 | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 9.5% / 9.5% / 9.6% | 0 |
| pylint-dev__pylint | 2.13 | 8 | 0 | 8 | 0 | 0 | 8 | 0 | 8 | 10.7% / 10.7% / 12.5% | 0 |
| pylint-dev__pylint | 2.14 | 11 | 0 | 11 | 0 | 0 | 11 | 0 | 11 | 11.0% / 11.2% / 11.3% | 0 |
| pylint-dev__pylint | 2.8 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 7.7% / 8.7% / 9.3% | 0 |
| pylint-dev__pylint | 2.9 | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 8.8% / 8.8% / 8.9% | 0 |
| pylint-dev__pylint | 3.0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0.8% / 0.9% / 0.9% | 4 |
| pytest-dev__pytest | 6.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | 8 |
| pytest-dev__pytest | 7.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | 11 |
| pytest-dev__pytest | 7.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | 5 |
| pytest-dev__pytest | 7.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | 15 |
| pytest-dev__pytest | 7.4 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0.1% / 0.1% / 0.1% | 5 |
| pytest-dev__pytest | 8.0 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0.1% / 0.1% / 0.1% | 0 |
| sphinx-doc__sphinx | 3.5 | 18 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 9.0% / 9.3% / 9.7% | 0 |
| sphinx-doc__sphinx | 4.0 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 5.0% / 5.4% / 5.7% | 11 |
| sphinx-doc__sphinx | 4.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | 19 |
| sphinx-doc__sphinx | 4.2 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 1.4% / 1.6% / 1.6% | 2 |
| sphinx-doc__sphinx | 4.3 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 1.2% / 1.4% / 1.5% | 0 |
| sphinx-doc__sphinx | 4.4 | 7 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 1.0% / 1.0% / 1.5% | 0 |
| sphinx-doc__sphinx | 5.0 | 16 | 16 | 0 | 0 | 0 | 0 | 0 | 0 | 0.6% / 0.7% / 1.8% | 0 |
| sphinx-doc__sphinx | 5.1 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0.6% / 0.6% / 0.6% | 0 |
| sphinx-doc__sphinx | 5.2 | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0.6% / 0.6% / 0.6% | 0 |
| sphinx-doc__sphinx | 5.3 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0.6% / 0.6% / 0.6% | 0 |
| sphinx-doc__sphinx | 6.2 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2% / 0.2% / 0.4% | 0 |
| sphinx-doc__sphinx | 7.1 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3% / 0.3% / 0.3% | 0 |
| sphinx-doc__sphinx | 7.2 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0.1% / 0.2% / 0.3% | 0 |
| **all** | | **271** | **160** | **101** | **0** | **10** | **111** | **10** | **111** | | **81** |

## Environment check: one dependencies-only hash per SWE environment

`env_deps.hash`: the environment's packages without the project under test (whose own editable install changes per instance, and with it `env.hash`).

37 of 37 environments with rows have a single dependencies-only hash.

