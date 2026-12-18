# B1b: reversed SWE-bench fixes

**Scoring:** the visible rule is the main scoring (`missed_visible`: a test file that fails to import or collect counts as caught when the tool's own run of its selection shows the error; results/SCORING_VISIBLE.md); the original rule (`missed`: caught only when a test of that file in the universe is selected) is shown beside it. An entry without `missed_visible` is scored by `missed` and marked "not yet re-scored".

**Not runnable here, counted as skipped for every tool** (user decision, 2026-11-30): 5 instances whose stored rows are install errors; no separate environment is made for them (results/b1b/ENV_NOTES.md). pylint-dev__pylint 3.0 (8683, 8757, 8799, 8819): the isolated build fails (setuptools~=62.6 uses pkgutil.ImpImporter, removed in 3.12); without build isolation the tree installs, but pylint does not import with the environment's astroid 3.0.1 (no nodes.TryExcept), and no astroid fits the whole group; pytest-dev__pytest 6.3 (8250): no setuptools both accepts the commit's setup.cfg (setup_requires >=>=42.0) and builds on 3.12; the other pytest 6.3 instances install but collect nothing on 3.12.

Counted instances: those the inclusion rule keeps (at most 10% of tests failing at base, universe at least 5 s; the same for every tool; excluded rows stay in the data, marked `inclusion`). A tool whose own run did not run (its pytest run interrupted at collection: `did_not_run` on its result) is left out of that tool's numbers, never counted as a miss; its column says over how many instances it ran.

Universe (until every instance is redone): every repository's rows use "map" (tests in ValueRTS's map minus tests failing, or in files failing to collect, at the fixed version); rows per definition: map 264, plain 32. The ValueRTS-only redo re-scores them on P's plain-run universe (results/UNIVERSE_AUDIT.md).

**Suite limit** (seconds per suite run; rows written before the field existed ran at 1800 s): mwaskom__seaborn 1800 s; pallets__flask 1800 s; pydata__xarray 1800 s; pylint-dev__pylint 1800 s; pytest-dev__pytest 1800 s; sphinx-doc__sphinx 1800 s; sympy__sympy 3600 s.

**sympy__sympy: a fixed-order subset**, the first 25 of its 85 sampled instances in the sample's own seeded order (results/b1b/sample_list.txt), not picked by version or result; the other 60 stay queued and are not run. 25 of the 25 have a row so far. Its earlier rows that timed out at the 1800 s limit are superseded by the limit (superseded.jsonl), not counted as errors.

**sympy's suite excludes its slow-marked tests** (user, 2026-12-08; environment setting made before any tool ran on a sympy instance of B3 or B1b; noslow.py, ENV_NOTES.md, TOOL_ADJUSTMENTS.md): every run of every tool leaves out the tests marked slow, as B1 runs sympy and as SWE-bench's own `bin/test` does by default. Tests left out, of those collected, at the first instance of each version (results/b3/measure_sympy/noslow_check.json): 1.8 158 of 10,132; 1.9 182 of 10,540; 1.10 180 of 10,651; 1.11 181 of 10,820; 1.12 188 of 11,061; 1.13 193 of 11,165.

**Disk freeze 2026-12-16** (results/disk_freeze_20261216.json): sympy__sympy-20428, sympy__sympy-23117, sympy__sympy-24152 ran through the freeze; a tool of each hit its time limit inside it (that tool's entry is an error, left out of its numbers), so each is run again after B1b ends, both rows kept. Their other tools' selections are counted as stored; their timings are in no time figure (Median % time).

## mwaskom__seaborn: 9 bugs counted (12 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 9

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 9 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 96.4 | 99.4 |
| namerts (provisional) | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 13.3 | 8.1 |
| proviso | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 10.5 | 6.2 |
| proviso-v2.3.2 | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 10.5 | 6.2 |
| run_all | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 9 / 9 | 8/9 | 11/12 | 8 / 11 | 8 / 11 | 8 / 11 | 2.7 | 0.1 |
| testmon | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 10.5 | 6.2 |
| traditional | 9 / 9 | 0/9 | 0/12 | 0 / 0 | 0 / 0 | 0 / 0 | 10.5 | 6.2 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

ValueRTS misses in the instances the inclusion rule excludes (12 excluded): none.

Beside it: every instance that ran (21, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 21 / 21 | 0/21 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 92.2 | 99.2 |
| namerts (provisional) | 21 / 21 | 0/21 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 10.1 | 6.3 |
| proviso | 21 / 21 | 0/21 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 5.5 | 3.8 |
| proviso-v2.3.2 | 17 / 21 | 0/17 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 5.5 | 3.8 |
| run_all | 21 / 21 | 0/21 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 21 / 21 | 19/21 | 31/34 | 19 / 31 | 19 / 31 | 19 / 31 | 2.8 | 0.1 |
| testmon | 20 / 21 | 0/20 | 0/32 | 0 / 0 | 0 / 0 | 0 / 0 | 6.6 | 4.1 |
| traditional | 21 / 21 | 0/21 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 5.5 | 4.1 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

## pallets__flask: 0 bugs counted (10 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 0

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 0 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

ValueRTS misses in the instances the inclusion rule excludes (10 excluded): none.

Beside it: every instance that ran (10, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| namerts (provisional) | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 13.1 | 6.1 |
| proviso | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 49.3 | 87.5 |
| proviso-v2.3.2 | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 49.3 | 87.5 |
| run_all | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 10 / 10 | 2/4 | 2/5 | 2 / 2 | 2 / 2 | 2 / 2 | 22.5 | 8.1 |
| testmon | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 20.7 | 13.2 |
| traditional | 10 / 10 | 0/4 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 54.9 | 87.8 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

## pydata__xarray: 37 bugs counted (70 excluded by the inclusion rule, 1 excluded with no tool results, 1 skipped, 0 errors); FAIL_TO_PASS reproduced in 35

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Excluded with no tool results: `pydata__xarray-7179` (the fixed version's suite run hit the time limit; suite limit 1800 s). Its row stays in the data; no tool was scored on it.

Main table: the 37 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 37 / 37 | 0/35 | 0/113 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| namerts (provisional) | 34 / 37 | 0/32 | 0/107 | 0 / 0 | 0 / 0 | 0 / 0 | 19.7 | 36.5 |
| proviso | 37 / 37 | 0/35 | 0/113 | 0 / 0 | 0 / 0 | 0 / 0 | 9.3 | 17.5 |
| proviso-v2.3.2 | 7 / 37 | 0/7 | 0/28 | 0 / 0 | 0 / 0 | 0 / 0 | 13.5 | 27.7 |
| run_all | 37 / 37 | 0/35 | 0/113 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 37 / 37 | 28/35 | 100/113 | 28 / 100 | 28 / 100 | 28 / 100 | 3.0 | 0.9 |
| testmon | 37 / 37 | 0/35 | 0/113 | 0 / 0 | 1 / 1 | 1 / 1 | 9.3 | 17.6 |
| traditional | 37 / 37 | 0/35 | 0/113 | 0 / 0 | 0 / 0 | 0 / 0 | 9.6 | 19.7 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

EkstaP rerun: 4 instances were rerun after being frozen during run (old records kept in ekfix/superseded/). The freezes were caused by a guard that counted page cache, not by memory pressure. 4 of them were rerun once more, with the frozen run's EkstaP cache moved aside: the first rerun had reused it and ran no tests.

ValueRTS misses in the instances the inclusion rule excludes (70 excluded): `pydata__xarray-4758` (proviso, proviso-v2.3.2: `xarray/tests/test_missing.py`); `pydata__xarray-4911` (proviso: `xarray/tests/test_duck_array_ops.py::test_docs`) (results/b1b/MISS_DIAGNOSIS.md).

Beside it: every instance that ran (107, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 107 / 107 | 0/104 | 0/1704 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| namerts (provisional) | 104 / 107 | 8/101 | 1058/1698 | 8 / 1058 | 8 / 1058 | 8 / 1058 | 30.5 | 43.9 |
| proviso | 107 / 107 | 2/104 | 2/1704 | 2 / 2 | 2 / 2 | 2 / 2 | 7.0 | 14.0 |
| proviso-v2.3.2 | 54 / 107 | 1/53 | 1/1386 | 1 / 1 | 1 / 1 | 1 / 1 | 7.9 | 14.1 |
| run_all | 107 / 107 | 0/104 | 0/1704 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 107 / 107 | 83/104 | 1625/1704 | 83 / 1625 | 83 / 1625 | 83 / 1625 | 1.3 | 0.9 |
| testmon | 107 / 107 | 2/104 | 3/1704 | 2 / 3 | 9 / 15 | 9 / 15 | 13.7 | 33.5 |
| traditional | 107 / 107 | 0/104 | 0/1704 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

## pylint-dev__pylint: 21 bugs counted (19 excluded by the inclusion rule, 4 skipped, 0 errors); FAIL_TO_PASS reproduced in 15

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 21 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 21 / 21 | 1/19 | 1/73 | 1 / 1 | 1 / 1 | 1 / 1 | 99.8 | 100.0 |
| namerts (provisional) | 11 / 21 | 0/10 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 47.2 | 92.7 |
| proviso | 21 / 21 | 0/19 | 0/73 | 0 / 0 | 0 / 0 | 0 / 0 | 87.3 | 99.8 |
| run_all | 21 / 21 | 0/19 | 0/73 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 21 / 21 | 12/19 | 40/73 | 12 / 40 | 12 / 40 | 12 / 40 | 3.9 | 0.2 |
| testmon | 21 / 21 | 1/19 | 1/73 | 1 / 1 | 6 / 9 | 6 / 9 | 37.5 | 63.4 |
| traditional | 21 / 21 | 0/19 | 0/73 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

ValueRTS misses in the instances the inclusion rule excludes (19 excluded): none.

Beside it: every instance that ran (40, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 40 / 40 | 1/36 | 1/106 | 1 / 1 | 1 / 1 | 1 / 1 | 99.8 | 100.0 |
| namerts (provisional) | 25 / 40 | 2/22 | 2/51 | 2 / 2 | 2 / 2 | 2 / 2 | 54.6 | 87.5 |
| proviso | 40 / 40 | 0/36 | 0/106 | 0 / 0 | 0 / 0 | 0 / 0 | 85.0 | 99.8 |
| run_all | 40 / 40 | 0/36 | 0/106 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 40 / 40 | 25/36 | 66/106 | 25 / 66 | 25 / 66 | 25 / 66 | 3.9 | 1.7 |
| testmon | 40 / 40 | 1/36 | 1/106 | 1 / 1 | 8 / 11 | 8 / 11 | 47.5 | 79.8 |
| traditional | 40 / 40 | 0/36 | 0/106 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

## pytest-dev__pytest: 7 bugs counted (0 excluded by the inclusion rule, 44 skipped, 0 errors); FAIL_TO_PASS reproduced in 7

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 7 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 7 / 7 | 3/7 | 5/26 | 3 / 5 | 3 / 5 | 3 / 5 | 82.4 | 80.9 |
| namerts (provisional) | 0 / 7 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a |
| proviso | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| run_all | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 7 / 7 | 5/7 | 22/26 | 5 / 22 | 5 / 22 | 5 / 22 | 1.6 | 1.0 |
| testmon | 6 / 7 | 1/6 | 1/10 | 1 / 1 | 1 / 1 | 1 / 1 | 47.1 | 65.5 |
| traditional | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

ValueRTS misses in the instances the inclusion rule excludes (0 excluded): none.

Beside it: every instance that ran (7, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 7 / 7 | 3/7 | 5/26 | 3 / 5 | 3 / 5 | 3 / 5 | 82.4 | 80.9 |
| namerts (provisional) | 0 / 7 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a |
| proviso | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| run_all | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 7 / 7 | 5/7 | 22/26 | 5 / 22 | 5 / 22 | 5 / 22 | 1.6 | 1.0 |
| testmon | 6 / 7 | 1/6 | 1/10 | 1 / 1 | 1 / 1 | 1 / 1 | 47.1 | 65.5 |
| traditional | 7 / 7 | 0/7 | 0/26 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

## sphinx-doc__sphinx: 85 bugs counted (0 excluded by the inclusion rule, 32 skipped, 0 errors); FAIL_TO_PASS reproduced in 78

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Main table: the 85 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 99.9 | 100.0 |
| namerts (provisional) | 64 / 85 | 7/59 | 13/136 | 7 / 13 | 7 / 13 | 7 / 13 | 57.4 | 63.5 |
| proviso | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 35.1 | 90.1 |
| run_all | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 85 / 85 | 47/80 | 101/165 | 47 / 101 | 47 / 101 | 47 / 101 | 2.9 | 5.6 |
| testmon | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 36.3 | 48.3 |
| traditional | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 76.1 | 95.9 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

ValueRTS misses in the instances the inclusion rule excludes (0 excluded): none.

Beside it: every instance that ran (85, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 99.9 | 100.0 |
| namerts (provisional) | 64 / 85 | 7/59 | 13/136 | 7 / 13 | 7 / 13 | 7 / 13 | 57.4 | 63.5 |
| proviso | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 35.1 | 90.1 |
| run_all | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 85 / 85 | 47/80 | 101/165 | 47 / 101 | 47 / 101 | 47 / 101 | 2.9 | 5.6 |
| testmon | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 36.3 | 48.3 |
| traditional | 85 / 85 | 0/80 | 0/165 | 0 / 0 | 0 / 0 | 0 / 0 | 76.1 | 95.9 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

## sympy__sympy: 25 bugs counted (0 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 25

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

Suite limit 3600 s; a fixed-order subset of 25 of 85 sampled instances (above).

Main table: the 25 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 24 / 25 | 0/24 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| namerts (provisional) | 24 / 25 | 4/24 | 4/33 | 4 / 4 | 4 / 4 | 4 / 4 | 8.9 | 2.4 |
| proviso | 25 / 25 | 0/25 | 0/35 | 0 / 0 | 0 / 0 | 0 / 0 | 1.0 | 1.6 |
| run_all | 25 / 25 | 0/25 | 0/35 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 0 / 25 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a |
| testmon | 24 / 25 | 1/24 | 1/34 | 1 / 1 | 1 / 1 | 1 / 1 | 1.0 | 1.5 |
| traditional | 25 / 25 | 0/25 | 0/35 | 0 / 0 | 0 / 0 | 0 / 0 | 3.7 | 87.9 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

ValueRTS misses in the instances the inclusion rule excludes (0 excluded): none.

Beside it: every instance that ran (25, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | Median % tests | Median % time |
|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 24 / 25 | 0/24 | 0/34 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| namerts (provisional) | 24 / 25 | 4/24 | 4/33 | 4 / 4 | 4 / 4 | 4 / 4 | 8.9 | 2.4 |
| proviso | 25 / 25 | 0/25 | 0/35 | 0 / 0 | 0 / 0 | 0 / 0 | 1.0 | 1.6 |
| run_all | 25 / 25 | 0/25 | 0/35 | 0 / 0 | 0 / 0 | 0 / 0 | 100.0 | 100.0 |
| tdad | 0 / 25 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | n/a | n/a |
| testmon | 24 / 25 | 1/24 | 1/34 | 1 / 1 | 1 / 1 | 1 / 1 | 1.0 | 1.5 |
| traditional | 25 / 25 | 0/25 | 0/35 | 0 / 0 | 0 / 0 | 0 / 0 | 3.7 | 87.9 |

*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.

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
| sympy__sympy | 1.10 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0.1% / 0.1% / 0.1% | 0 |
| sympy__sympy | 1.11 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0.1% / 0.1% / 0.1% | 0 |
| sympy__sympy | 1.12 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0% / 0.0% / 0.0% | 0 |
| sympy__sympy | 1.8 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0.5% / 0.5% / 0.5% | 0 |
| sympy__sympy | 1.9 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0.1% / 0.5% / 0.5% | 0 |
| **all** | | **296** | **185** | **101** | **0** | **10** | **111** | **10** | **111** | | **81** |

## Environment check: one dependencies-only hash per SWE environment

`env_deps.hash`: the environment's packages without the project under test (whose own editable install changes per instance, and with it `env.hash`).

42 of 42 environments with rows have a single dependencies-only hash.


## Adjustments made for other tools

This is the same table in the B1 and B1b reports, from `results/TOOL_ADJUSTMENTS.md` (user, 2026-12-05). It lists
every change the harness makes so that another tool can run, or run as designed, on a project. ValueRTS is never
adjusted (frozen). Where a row was re-scored, its as-is values stay in the row or in `superseded.jsonl`.

| Tool | Project | What was changed | Why | As-is result |
|---|---|---|---|---|
| NameRTS | B1b xarray, sphinx, pylint | Test files that fail to collect at the base are left out of its test-file list (`NAMERTS_EXCLUDE`, `namerts_rerun.py`, option a). Its own logic is unchanged. | Its run is `xargs pytest <test files>`, and pytest stops the whole run at a collection error | Tool did not run (`did_not_run`; left out of its numbers, never counted as a miss). Re-run with the list: 136 rows scored (xarray 104, sphinx 17, pylint 15); 39 still did not run (sphinx 21, pylint 15, xarray 3) |
| EkstaP | B1b xarray, sphinx, pylint | The same filtered test-file list | The same | Tool did not run. Re-run: 175 rows scored (xarray 107, sphinx 38, pylint 30) |
| NameRTS, EkstaP | Every project (the general rule; harness `cfg_excluded.py`, on since 2026-12-05 18:44Z, from each lane's next pair): B1 sqlalchemy from the pair after 91c835abb27b; B1 xarray and held-out networkx from their next pairs, where it leaves nothing out | A test file that the project's own configuration excludes from collection on this Python (conftest.py `collect_ignore` / `collect_ignore_glob`, `norecursedirs`, `--ignore` in addopts, `pytest_ignore_collect` hooks) is not passed to either tool by name. pytest itself is asked, with the tools' pytest command, which files a collection of the test directories reaches. What was left out is recorded per pair (`config_excluded.json`). | Both tools run `xargs -a tests_to_run.txt pytest`, naming each test file on the command line, and pytest collects a named file even when the configuration ignores it. Our own runs collect the directories, where the configuration holds. sqlalchemy's own `test/conftest.py` hides `*_py314.py` (t-strings) on Python below 3.14 (`collect_ignore_glob`). Named on our 3.12, `test/orm/test_tstring_py314.py` and `test/sql/test_tstrings_py314.py` are a SyntaxError that stops the tool's whole run at collection | Tool did not run on sqlalchemy (`did_not_run`, left out of its numbers): the 14 pairs written before the change and the pair in flight at it (91c835abb27b). These are rerun after sqlalchemy finishes, NameRTS in its isolation mode and EkstaP, scored against the stored outcomes (`results/b1/NAMERTS_DID_NOT_RUN.md`). At the stored projects' current commits the rule would also leave out sphinx's `tests/roots/test-inheritance/dummy/test_nested.py` (a test-root fixture, ignored by sphinx's conftest) and sympy's `sympy/plotting/pygletplot/tests/test_plotting.py`. Their finished runs are unchanged; the full rerun applies the rule. Settings reruns, the isolation pilot and the held-out self-test keep the old list, because they compare with the stored rows. |
| NameRTS | B1, every NameRTS project | `compute_coverage`, patched at runtime: a test file that imports nothing from the project depends on itself only (`namerts_driver.py`) | NameBDP fails on such a file's missing graph entry. Its own comment intends the entry to "include itself" | NameBDP stops with an error: no selection |
| NameRTS | B1 sqlalchemy | `test` added as a test directory (`NAMERTS_TEST_DIRS`) | NameRTS recognises test files only under `tests` / `testing` | No test files found: no selection |
| NameRTS | B1 sympy | `NAMERTS_SCOPE` (test files limited to the listed directories; the dependency analysis covers the whole tree). On B1 sympy the list is the whole `sympy` package, so in effect nothing is left out: checked by the verification (2026-12-06), our NameRTS log on 8fcd3ac17435 lists 612 test files, `sympy/testing` included, the same 612 that NameRTS's published run selects there. Not a setup difference; nothing to change for the rerun. (The narrower scopes, e.g. `sympy/functions`, belong to the earlier pipeline runs, not to B1.) | The comparison scores the listed directories' tests | Not run as is (no difference expected) |
| NameRTS | B1 sympy; every other project | Registry-decorator keywords: `{"register"}` for sympy (NameRTS's own per-repository value), empty for every other project | Setting taken from NameRTS's `REGISTRY_DECORATOR_KEYWORDS_REPO` | **B1 dask: NameRTS's own value `{"register"}` applied (user, 2026-12-17)**: the rerun results/b1/dask/namerts_kwregister.json (main slice, one process) replaces NameRTS's S and F entries; the old entries stay under `as_is`, the old rows in b1/dask/superseded.jsonl (lanes/nrdask_kw_apply.sh, after the freeze pair 267272a71604 is rerun). 3 pairs are not covered yet: c68e71d204b3, bd14af0a9757, 46751674abfc, left out of the keyword run because their rows wait for dask's suite-limit reruns. Before/after: results/b1/dask/namerts_kwregister_beforeafter.json |
| NameRTS | B1 pvlib | Nothing changed (user, 2026-12-06): NameRTS's own instrumentation blacklist (`spa.py` not instrumented; see the settings audit below) is **not** applied | Our standard is NameRTS's published selection. As run (the blacklist never applied, because our tree folder is not named `pvlib-python`), our NameRTS selection equals the published one on 49 of 50 commits. The rerun with the blacklist (side lane, all 50 pairs, no process killed for memory, as-is check reproduced) gives identical selections on 49 of 50 pairs; on 62535f8cf5cc it selects more (F: 2 → 3 files, 58 → 65 tests; S: 8 → 15 tests) and moves away from the published selection (2 files) | The stored rows are the as-is run; the blacklist run is kept in `results/b1/pvlib/namerts_blacklist.json`, not applied |
| every tool (NameRTS's projects) | B1 loguru, pvlib, pylint, seaborn, sympy, sphinx, xarray, dask | Python 3.13 venvs, with NameRTS's pinned dependencies for 3.13 (`nr-deps-3.13`) | As in NameRTS's own evaluation: older commits break on newer Pythons | — (the same for every tool) |
| every tool (Python against NameRTS's own) | B1 seaborn; B1b xarray, pylint, sphinx | Nothing changed: the difference is recorded only (user, 2026-12-05: no rerun for it). B1 seaborn runs on Python 3.13.18; NameRTS's evaluation runs seaborn on 3.12 (its readme). B1b xarray, pylint and sphinx run on 3.12.16 (the SWE environments); NameRTS's evaluation runs these projects on 3.13 | B1 seaborn got the same 3.13 venv set-up as NameRTS's other projects (row above); B1b runs every SWE environment on one Python, 3.12 (b1b/ENV_NOTES.md, "Python per environment") | — (each project runs every tool on the same Python) |
| testmon | B1 pygments | Its 33 test files without an extension are `--ignore`d in testmon's runs, and their tests count as always selected by testmon (`testmon_ignore_noext`) | testmon 2.2.0 crashes on such a collected file (INTERNALERROR, IndexError in `source_tree.get_file`). These are 33 of 5,339 tests. | testmon crashes: no result |
| testmon | held-out packaging | `-p legacypath -W ignore::pytest.PytestAssertRewriteWarning` for testmon's runs | packaging disables pytest's legacypath plugin, which testmon needs (`config.rootdir`). The re-enabled plugin's rewrite warning is an error under packaging's `filterwarnings` | testmon stops at start-up: no result |
| testmon | held-out packaging | `-m ""` after the project's `-m "not property"` for testmon's runs. The selection is cut to the plain run's tests. | testmon 2.2.0 deactivates its selection whenever `-m` is used | Selection deactivated: all 64,206 tests selected (check pair 56402fd89388; `HELDOUT_REPORT.md`) |
| testmon | B1b pylint, 19 rows (pylint 2.8–2.11) | `-m ""` after setup.cfg's `-m "not acceptance"`. The selection was rerun from the stored databases and cut to the universe (`testmon_pylint_m.py`). | Same as above | Selection deactivated. Counted rows (21), median: 100% of tests and 100% of time (adjusted: 37.5% and 63.4%). Misses: 5 rows, 8 tests or files; visible rule 0 (adjusted: 6 rows, 9; visible rule 1. The new miss is pylint-5136 `test_pylint_config_attr`). The as-is values are in each row (`R.tools.testmon.as_is`). |
| testmon | B1b pytest, 5 rows | Each database re-recorded at F with F installed, then the selection rerun and cut to the universe (`testmon_pytest_rerecord.py`, user-approved, 2026-12-05). The redo rows follow once the redo writes them. | Each database was recorded with another pytest commit installed than at selection, so testmon's package check re-executed everything (`TESTMON_DEACTIVATED.md` c) | All tests selected in 5 of 6 rows. Counted rows (6), median: 100% of tests and 100% of time (adjusted: 47.1% and 65.5%). Misses: 0 rows (adjusted: 1 row, 1 test, also under the visible rule: pytest-11148 `test_doctest_and_normal_imports_with_importlib`). The as-is values are in each row (`R.tools.testmon.as_is`). |
| testmon (scoring) | B1b (the v2.5.1 redo; pylint's `-m` rerun) | Test ids that contain a tree's path are renamed to the plain run's tree before the cut (`TREE_PATH_IDS.md`) | Parametrized ids carry the tree's absolute path, so a selection made in another tree never matches them | Those tests count as not selected |
| TDAD | B1, B1b, B3: the scenarios and counted cases where it missed (an analysis, not a change to any row) | Nothing changed in the rows: TDAD runs with its default cap of 50 tests. Its uncapped selection (`tdad_select.select(..., cap=None)`) was computed beside them on the same base trees and changed files (`tdad_uncapped.py`, user, 2026-12-07) | To separate the cap's effect from TDAD's links | As run (cap 50): a miss in 80 B1 scenarios, 100 B1b and 71 B3 cases. Uncapped: still a miss in 35, 28 and 47, at a median 71%, 82% and 63-83% of the tests (`results/TDAD_UNCAPPED.md`; B1 sqlalchemy's 2 scenarios pending) |
| TDAD | B3 sympy, B1b sympy | Not run: B1's skip (`pipeline.TDAD_SKIP`) now also applies under B3's and B1b's project names (`b3-sympy__sympy`, `b1b-sympy__sympy`; `b3.configure`, `b1b.configure`, user, 2026-12-08), so TDAD's index is not attempted and its selection is recorded with B1's reason | B1 recorded TDAD as "did not complete: TDAD's test linking ran out of memory (over 23 GB)" on sympy. B3 and B1b named the project differently, so the skip did not match and they would have attempted the index (found before any B3 sympy instance reached TDAD: the first one stopped earlier, at the memory cap; no B1b sympy instance has run, so no result changes) | Did not complete (out of memory, B1); no B3 or B1b sympy row has a TDAD selection |
| every tool | B3 and B1b sympy (1.8 to 1.13) | The tests marked slow are left out of every run: `-o addopts= -p noslow` (plug/noslow.py) for the harness's runs (plain run, ValueRTS's and testmon's recordings and selections, ground truth, confirmation reruns); `-p noslow` through `NRTS_PYTEST_ARGS` for NameRTS's and EkstaP's own runs (noslow.py; an environment setting, made 2026-12-08 before any tool ran on these instances; ENV_NOTES.md) | With the whole suite the plain run at the base exceeds the 3,600 s suite limit (1.8, 1.9, 1.11, 1.12 measured); B1's sympy runs without these tests (its pyproject.toml addopts, and `-p noslow`), and SWE-bench's own `bin/test` skips them by default. 158 to 193 tests per version (first instance of each version) | Not run as is: the plain run alone exceeds the suite limit |
| every tool | held-out urllib3 (all 50 pairs, the check pairs included) | `src/urllib3/_version.py` is put into every tree a pair makes at its parent (the plain run, ValueRTS's map, testmon, NameRTS, EkstaP, TDAD), on both sides of the pair. The file is made once per pair at the parent by urllib3's own build hook (`hatchling build -t wheel --hooks-only`, hatch-vcs's `version-file`, in a scratch clone at the parent; build packages from pyproject's build-system, offline from uv's cache, `--exclude-newer 2026-12-01`), stored under `heldout/urllib3/generated/<parent>/` and copied byte for byte. It is kept through `to_parent` by `b1.KEEP_ON_CLEAN` and put back after scenario F's `put_current`. The file is untracked and git-ignored; no tracked file is edited (`heldout_b1.py gen`, user 2026-12-09) | urllib3 writes that file only when it is built, and `urllib3/__init__.py` imports it. A plain checkout lacks it. The selection probe's editable install had written it, so the probe collected; the B1 trees did not | The plain run at the parent stopped at conftest import (exit 4, `No module named 'urllib3._version'`) on all three check pairs, twice each. No tool ran. Each row carries `generated_files` (the file's hash and the trees at the parent that hold it at the pair's end) |

### NameRTS's settings against NameRTS's own configuration (audit, user, 2026-12-05)

This is a read-only comparison. For each per-project option, the settings our driver (`namerts_driver.py`,
`pipeline.nr_env`, the run scripts) passes are compared with NameRTS's own configuration for that project. The
sources are NameRTS @ f1acdae (the version we run): `src/config.py`, `src/evaluate.py` (how its own evaluation calls
NameBDP), `README.md` and `build_env.md`.

- **"Not configured"** means NameRTS has no entry for the project:
  - B1 sqlglot, pygments, datasette, sqlalchemy;
  - B1b flask, pytest;
  - all six held-out projects.
  For these the row gives NameRTS's own default and whether we used it.
- EkstaP is NameRTS's own baseline. Its evaluation runs it with `use_isolation=False`, and it does not use the
  registry keywords. Ours matches on both.

| Option (where in NameRTS) | NameRTS's own setting | Ours | Differs for |
|---|---|---|---|
| Registry-decorator keywords (`REGISTRY_DECORATOR_KEYWORDS_REPO`; used by NameBDP's bytecode analysis) | sympy `{"register"}`, **dask `{"register"}`**, mpl `{"export"}`; empty for xarray, sphinx, pylint, seaborn, pvlib, loguru. Not configured: empty (`REGISTRY_DECORATOR_KEYWORDS = set()`, its default) | sympy `{"register"}`, every other project empty | **B1 dask**. The not-configured projects (held-out included) use NameRTS's default, empty. |
| Isolation and pool size (`ISOLATION_MULTIPROC_N`, NameBDP's `n`: `-n N --dist=isolation` only when n ≠ 1) | Isolated, each test file in its own worker process: sympy 50, dask 40, xarray 40, loguru 40, sphinx 30, seaborn 30, pvlib 30. **pylint 1: one plain pytest process, not isolated.** Not configured: the class default, n = 60, isolated. | `NAMERTS_WORKERS=1` in every run script (B1, B1b, held-out). That is one plain pytest process, never isolated. The logs show `xargs -a tests_to_run.txt pytest` with no `-n`. The driver's docstring says "2 isolated workers", but 2 is only its default, and every run overrides it. | **Every project except pylint** (B1 and B1b pylint match). Held-out projects did *not* get NameRTS's default (isolated, 60). |
| Instrumentation blacklist (`INSTRUMENTATION_BLACKLIST`, keyed on the tree folder's name) | pvlib: `spa.py` is not instrumented (its numba `@jit` functions "can not be instrumented"). The key is the folder name `pvlib-python`. | Our tree folder is `pvlib/trees/b1-nr-w*`, so the blacklist never applied. numba 0.68.1 is installed, so `spa.py` was instrumented. | **B1 pvlib**: left as is (user, 2026-12-06): as run, ours equals the published selection on 49 of 50 commits, and the blacklist moves one commit away from it (row above) |
| Behaviour keyed on the tree's path (`get_test_command`: seaborn `-k "not test_load_datasets and not test_load_cached_datasets"`, sphinx `-k "not test_build_linkcheck"`; `compile_all` exclusions for pylint, loguru, sphinx; xarray's module reload; test-file rules for prefect and pandas) | Applied when the project's name is in the tree path | Our NameRTS trees are `<project>/trees/b1-nr-w*` and `b1b-<repo>/trees/b1-nr-w*`, so each configured project gets its own behaviour. Held-out and other not-configured projects get the defaults (`pytest`, full `compileall`), which are NameRTS's defaults. | none |
| Global options (`PRUNE_CRITICAL_FUNCTIONS`, `PRUNE_NAME_RESOLUTION`, `NUM_DYNAMIC_MONITOR` 500, `DIVIDE_DYNAMIC_IMPORTS`, `SELECT_USE_PARALLEL`) | RQ1 settings: True, True, 500, False, False | Unchanged (the same) | none |
| Python version (README) | 3.13 for every project except seaborn (3.12). Not configured: no setting (its general environment is 3.13). | B1 NameRTS projects 3.13, **seaborn included**. **B1b: 3.12** (the SWE environments). B1 sqlglot, pygments, datasette, sqlalchemy and held-out: 3.12. | **B1 seaborn** (3.13 against 3.12). **B1b xarray, pylint, sphinx** (3.12 against 3.13). |
| Test environment (`build_env.md`) | Its own per-project installs, e.g. dask `.[complete,test]`, pylint `.[all]`, pvlib `pytest==8.4.2` | Our environments (`results/env_check/PC_SETUP.md`); pytest 8.4.1 in the B1 NameRTS venvs | Not compared package by package |

Our own additions (the rows above this section: file list, `compute_coverage`, `NAMERTS_SCOPE`, `NAMERTS_TEST_DIRS`)
are not options of NameRTS.

