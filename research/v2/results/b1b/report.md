# B1b: reversed SWE-bench fixes

Counted instances: those the inclusion rule keeps (at most 10% of tests failing at base, universe at least 5 s; the same for every tool; excluded rows stay in the data, marked `inclusion`). A tool whose own run did not run (its pytest run interrupted at collection: `did_not_run` on its result) is left out of that tool's numbers, never counted as a miss; its column says over how many instances it ran.

## mwaskom__seaborn: 9 bugs counted (9 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 9

Main table: the 9 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 9 / 9 | 0/9 | 0/12 | 96.4 | 99.4 |
| namerts | 9 / 9 | 0/9 | 0/12 | 13.3 | 8.1 |
| proviso | 9 / 9 | 0/9 | 0/12 | 10.5 | 6.2 |
| proviso-v2.3.2 | 9 / 9 | 0/9 | 0/12 | 10.5 | 6.2 |
| run_all | 9 / 9 | 0/9 | 0/12 | 100.0 | 100.0 |
| tdad | 9 / 9 | 8/9 | 11/12 | 2.7 | 0.1 |
| testmon | 9 / 9 | 0/9 | 0/12 | 10.5 | 6.2 |
| traditional | 9 / 9 | 0/9 | 0/12 | 10.5 | 6.2 |

Beside it: every instance that ran (18, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 18 / 18 | 0/18 | 0/28 | 94.3 | 99.2 |
| namerts | 18 / 18 | 0/18 | 0/28 | 10.8 | 6.4 |
| proviso | 18 / 18 | 0/18 | 0/28 | 4.8 | 3.6 |
| proviso-v2.3.2 | 17 / 18 | 0/17 | 0/26 | 5.5 | 3.8 |
| run_all | 18 / 18 | 0/18 | 0/28 | 100.0 | 100.0 |
| tdad | 18 / 18 | 16/18 | 25/28 | 2.7 | 0.0 |
| testmon | 17 / 18 | 0/17 | 0/26 | 4.1 | 4.1 |
| traditional | 18 / 18 | 0/18 | 0/28 | 4.8 | 4.1 |

## pallets__flask: 0 bugs counted (10 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 0

Main table: the 0 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|

Beside it: every instance that ran (10, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 10 / 10 | 0/4 | 0/5 | 100.0 | 100.0 |
| namerts | 10 / 10 | 0/4 | 0/5 | 13.1 | 6.1 |
| proviso | 10 / 10 | 0/4 | 0/5 | 49.3 | 87.5 |
| proviso-v2.3.2 | 10 / 10 | 0/4 | 0/5 | 49.3 | 87.5 |
| run_all | 10 / 10 | 0/4 | 0/5 | 100.0 | 100.0 |
| tdad | 10 / 10 | 2/4 | 2/5 | 22.5 | 8.1 |
| testmon | 10 / 10 | 0/4 | 0/5 | 20.7 | 13.2 |
| traditional | 10 / 10 | 0/4 | 0/5 | 54.9 | 87.8 |

## pydata__xarray: 34 bugs counted (70 excluded by the inclusion rule, 1 skipped, 0 errors); FAIL_TO_PASS reproduced in 32

Main table: the 34 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 0 / 34 | 0/0 | 0/0 | n/a | n/a |
| namerts | 0 / 34 | 0/0 | 0/0 | n/a | n/a |
| proviso | 34 / 34 | 0/32 | 0/107 | 8.1 | 15.5 |
| proviso-v2.3.2 | 7 / 34 | 0/7 | 0/28 | 13.5 | 27.7 |
| run_all | 34 / 34 | 0/32 | 0/107 | 100.0 | 100.0 |
| tdad | 34 / 34 | 25/32 | 94/107 | 2.8 | 1.0 |
| testmon | 34 / 34 | 1/32 | 1/107 | 8.7 | 16.6 |
| traditional | 34 / 34 | 0/32 | 0/107 | 9.4 | 18.7 |

Beside it: every instance that ran (104, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 0 / 104 | 0/0 | 0/0 | n/a | n/a |
| namerts | 0 / 104 | 0/0 | 0/0 | n/a | n/a |
| proviso | 104 / 104 | 2/101 | 2/1698 | 6.6 | 13.8 |
| proviso-v2.3.2 | 54 / 104 | 1/53 | 1/1386 | 7.9 | 14.1 |
| run_all | 104 / 104 | 0/101 | 0/1698 | 100.0 | 100.0 |
| tdad | 104 / 104 | 80/101 | 1619/1698 | 1.3 | 0.9 |
| testmon | 104 / 104 | 9/101 | 15/1698 | 13.0 | 33.3 |
| traditional | 104 / 104 | 0/101 | 0/1698 | 100.0 | 100.0 |

## pylint-dev__pylint: 9 bugs counted (15 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 6

Main table: the 9 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 8 / 9 | 0/7 | 0/26 | 99.8 | 100.0 |
| namerts | 8 / 9 | 0/7 | 0/26 | 45.5 | 91.3 |
| proviso | 9 / 9 | 0/8 | 0/27 | 39.4 | 79.7 |
| run_all | 9 / 9 | 0/8 | 0/27 | 100.0 | 100.0 |
| tdad | 9 / 9 | 5/8 | 5/27 | 3.9 | 0.1 |
| testmon | 9 / 9 | 2/8 | 4/27 | 100.0 | 100.0 |
| traditional | 9 / 9 | 0/8 | 0/27 | 39.4 | 79.7 |

Beside it: every instance that ran (24, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 8 / 24 | 0/7 | 0/26 | 99.8 | 100.0 |
| namerts | 8 / 24 | 0/7 | 0/26 | 45.5 | 91.3 |
| proviso | 24 / 24 | 0/21 | 0/52 | 79.4 | 99.8 |
| run_all | 24 / 24 | 0/21 | 0/52 | 100.0 | 100.0 |
| tdad | 24 / 24 | 17/21 | 28/52 | 4.0 | 0.6 |
| testmon | 24 / 24 | 4/21 | 6/52 | 70.0 | 90.3 |
| traditional | 24 / 24 | 0/21 | 0/52 | 100.0 | 100.0 |

## pytest-dev__pytest: 1 bugs counted (0 excluded by the inclusion rule, 16 skipped, 0 errors); FAIL_TO_PASS reproduced in 0

Main table: the 1 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 1 / 1 | 0/0 | 0/0 | 82.4 | 80.3 |
| namerts | 0 / 1 | 0/0 | 0/0 | n/a | n/a |
| proviso | 1 / 1 | 0/0 | 0/0 | 100.0 | 100.0 |
| run_all | 1 / 1 | 0/0 | 0/0 | 100.0 | 100.0 |
| tdad | 1 / 1 | 0/0 | 0/0 | 1.6 | 1.8 |
| testmon | 0 / 1 | 0/0 | 0/0 | n/a | n/a |
| traditional | 1 / 1 | 0/0 | 0/0 | 100.0 | 100.0 |

Beside it: every instance that ran (1, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 1 / 1 | 0/0 | 0/0 | 82.4 | 80.3 |
| namerts | 0 / 1 | 0/0 | 0/0 | n/a | n/a |
| proviso | 1 / 1 | 0/0 | 0/0 | 100.0 | 100.0 |
| run_all | 1 / 1 | 0/0 | 0/0 | 100.0 | 100.0 |
| tdad | 1 / 1 | 0/0 | 0/0 | 1.6 | 1.8 |
| testmon | 0 / 1 | 0/0 | 0/0 | n/a | n/a |
| traditional | 1 / 1 | 0/0 | 0/0 | 100.0 | 100.0 |

## sphinx-doc__sphinx: 22 bugs counted (0 excluded by the inclusion rule, 11 skipped, 0 errors); FAIL_TO_PASS reproduced in 20

Main table: the 22 included instances.

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 5 / 22 | 0/5 | 0/12 | 99.9 | 100.0 |
| namerts | 5 / 22 | 1/5 | 7/12 | 77.6 | 73.6 |
| proviso | 22 / 22 | 0/20 | 0/33 | 75.5 | 94.9 |
| run_all | 22 / 22 | 0/20 | 0/33 | 100.0 | 100.0 |
| tdad | 22 / 22 | 12/20 | 17/33 | 2.9 | 3.0 |
| testmon | 22 / 22 | 0/20 | 0/33 | 23.6 | 43.5 |
| traditional | 22 / 22 | 0/20 | 0/33 | 75.5 | 95.3 |

Beside it: every instance that ran (22, included or not; the inclusion rule not applied).

| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 5 / 22 | 0/5 | 0/12 | 99.9 | 100.0 |
| namerts | 5 / 22 | 1/5 | 7/12 | 77.6 | 73.6 |
| proviso | 22 / 22 | 0/20 | 0/33 | 75.5 | 94.9 |
| run_all | 22 / 22 | 0/20 | 0/33 | 100.0 | 100.0 |
| tdad | 22 / 22 | 12/20 | 17/33 | 2.9 | 3.0 |
| testmon | 22 / 22 | 0/20 | 0/33 | 23.6 | 43.5 |
| traditional | 22 / 22 | 0/20 | 0/33 | 75.5 | 95.3 |

## Inclusion rule per environment

Over the instances that ran (status ok). Criteria: A = over 10% of tests fail at base; B = universe under 5 s. "A only" / "B only": excluded by that criterion alone (the other one passes); "A and B": both fail; "A (any)" / "B (any)": excluded by that criterion whatever the other. Share failing at base = tests failing at base / tests at base, per instance.

| Repo | Version | Ran | Included | A only | B only | A and B | A (any) | B (any) | Excluded | Share failing at base: min / median / max | Skipped or error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mwaskom__seaborn | 0.12 | 13 | 4 | 9 | 0 | 0 | 9 | 0 | 9 | 1.4% / 35.6% / 36.4% | 0 |
| mwaskom__seaborn | 0.13 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0.9% / 1.2% / 1.4% | 0 |
| pallets__flask | 2.0 | 4 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 79.3% / 79.5% / 79.6% | 0 |
| pallets__flask | 2.2 | 2 | 0 | 0 | 0 | 2 | 2 | 2 | 2 | 76.3% / 76.4% / 76.4% | 0 |
| pallets__flask | 2.3 | 4 | 0 | 0 | 0 | 4 | 4 | 4 | 4 | 70.0% / 73.7% / 77.2% | 0 |
| pydata__xarray | 0.12 | 63 | 1 | 62 | 0 | 0 | 62 | 0 | 62 | 5.5% / 12.0% / 31.3% | 0 |
| pydata__xarray | 0.18 | 4 | 0 | 4 | 0 | 0 | 4 | 0 | 4 | 11.6% / 13.7% / 13.9% | 0 |
| pydata__xarray | 0.19 | 3 | 0 | 3 | 0 | 0 | 3 | 0 | 3 | 11.6% / 12.3% / 13.9% | 0 |
| pydata__xarray | 2022.03 | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 9.0% / 9.0% / 9.2% | 0 |
| pydata__xarray | 2022.06 | 15 | 14 | 1 | 0 | 0 | 1 | 0 | 1 | 5.5% / 5.5% / 18.2% | 0 |
| pydata__xarray | 2022.09 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 5.2% / 5.5% / 7.1% | 1 |
| pylint-dev__pylint | 2.10 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 8.8% / 9.0% / 9.3% | 0 |
| pylint-dev__pylint | 2.13 | 8 | 0 | 8 | 0 | 0 | 8 | 0 | 8 | 10.7% / 10.7% / 12.5% | 0 |
| pylint-dev__pylint | 2.14 | 7 | 0 | 7 | 0 | 0 | 7 | 0 | 7 | 11.0% / 11.1% / 11.2% | 0 |
| pylint-dev__pylint | 2.9 | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 8.8% / 8.8% / 8.9% | 0 |
| pytest-dev__pytest | 7.0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - | 11 |
| pytest-dev__pytest | 7.4 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0.1% / 0.1% / 0.1% | 5 |
| sphinx-doc__sphinx | 4.0 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 5.0% / 5.4% / 5.7% | 11 |
| sphinx-doc__sphinx | 4.3 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 1.2% / 1.4% / 1.5% | 0 |
| sphinx-doc__sphinx | 5.1 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0.6% / 0.6% / 0.6% | 0 |
| **all** | | **180** | **76** | **94** | **0** | **10** | **104** | **10** | **104** | | **28** |

## Environment check: one dependencies-only hash per SWE environment

`env_deps.hash`: the environment's packages without the project under test (whose own editable install changes per instance, and with it `env.hash`).

20 of 20 environments with rows have a single dependencies-only hash.

