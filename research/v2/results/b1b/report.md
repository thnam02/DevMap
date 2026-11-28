# B1b: reversed SWE-bench fixes

Counted instances: those the inclusion rule keeps (at most 10% of tests failing at base, universe at least 5 s; the same for every tool; excluded rows stay in the data, marked `inclusion`). A tool whose own run did not run (its pytest run interrupted at collection: `did_not_run` on its result) is left out of that tool's numbers, never counted as a miss; its column says over how many instances it ran.

## mwaskom__seaborn: 9 bugs counted (8 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 9

| Tool | Bugs (ran / counted) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 9 / 9 | 0/9 | 0/12 | 96.4 | 99.4 |
| namerts | 9 / 9 | 0/9 | 0/12 | 13.3 | 8.1 |
| proviso | 9 / 9 | 0/9 | 0/12 | 10.5 | 6.2 |
| proviso-v2.3.2 | 9 / 9 | 0/9 | 0/12 | 10.5 | 6.2 |
| run_all | 9 / 9 | 0/9 | 0/12 | 100.0 | 100.0 |
| tdad | 9 / 9 | 8/9 | 11/12 | 2.7 | 0.1 |
| testmon | 9 / 9 | 0/9 | 0/12 | 10.5 | 6.2 |
| traditional | 9 / 9 | 0/9 | 0/12 | 10.5 | 6.2 |

## pallets__flask: 0 bugs counted (10 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 0

| Tool | Bugs (ran / counted) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|

## pydata__xarray: 34 bugs counted (70 excluded by the inclusion rule, 1 skipped, 0 errors); FAIL_TO_PASS reproduced in 32

| Tool | Bugs (ran / counted) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 0 / 34 | 0/0 | 0/0 | n/a | n/a |
| namerts | 0 / 34 | 0/0 | 0/0 | n/a | n/a |
| proviso | 34 / 34 | 0/32 | 0/107 | 8.1 | 15.5 |
| proviso-v2.3.2 | 7 / 34 | 0/7 | 0/28 | 13.5 | 27.7 |
| run_all | 34 / 34 | 0/32 | 0/107 | 100.0 | 100.0 |
| tdad | 34 / 34 | 25/32 | 94/107 | 2.8 | 1.0 |
| testmon | 34 / 34 | 1/32 | 1/107 | 8.7 | 16.6 |
| traditional | 34 / 34 | 0/32 | 0/107 | 9.4 | 18.7 |

## pylint-dev__pylint: 9 bugs counted (10 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 6

| Tool | Bugs (ran / counted) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 8 / 9 | 0/7 | 0/26 | 99.8 | 100.0 |
| namerts | 8 / 9 | 0/7 | 0/26 | 45.5 | 91.3 |
| proviso | 9 / 9 | 0/8 | 0/27 | 39.4 | 79.7 |
| run_all | 9 / 9 | 0/8 | 0/27 | 100.0 | 100.0 |
| tdad | 9 / 9 | 5/8 | 5/27 | 3.9 | 0.1 |
| testmon | 9 / 9 | 2/8 | 4/27 | 100.0 | 100.0 |
| traditional | 9 / 9 | 0/8 | 0/27 | 39.4 | 79.7 |

## pytest-dev__pytest: 1 bugs counted (0 excluded by the inclusion rule, 16 skipped, 0 errors); FAIL_TO_PASS reproduced in 0

| Tool | Bugs (ran / counted) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 1 / 1 | 0/0 | 0/0 | 82.4 | 80.3 |
| namerts | 0 / 1 | 0/0 | 0/0 | n/a | n/a |
| proviso | 1 / 1 | 0/0 | 0/0 | 100.0 | 100.0 |
| run_all | 1 / 1 | 0/0 | 0/0 | 100.0 | 100.0 |
| tdad | 1 / 1 | 0/0 | 0/0 | 1.6 | 1.8 |
| testmon | 0 / 1 | 0/0 | 0/0 | n/a | n/a |
| traditional | 1 / 1 | 0/0 | 0/0 | 100.0 | 100.0 |

## sphinx-doc__sphinx: 19 bugs counted (0 excluded by the inclusion rule, 11 skipped, 0 errors); FAIL_TO_PASS reproduced in 17

| Tool | Bugs (ran / counted) | Bugs with a missed failure | Failing tests missed | Median % tests | Median % time |
|---|---|---|---|---|---|
| ekstap | 2 / 19 | 0/2 | 0/2 | 99.9 | 100.0 |
| namerts | 2 / 19 | 0/2 | 0/2 | 73.7 | 77.9 |
| proviso | 19 / 19 | 0/17 | 0/23 | 76.1 | 95.9 |
| run_all | 19 / 19 | 0/17 | 0/23 | 100.0 | 100.0 |
| tdad | 19 / 19 | 9/17 | 12/23 | 2.9 | 2.9 |
| testmon | 19 / 19 | 0/17 | 0/23 | 23.7 | 44.4 |
| traditional | 19 / 19 | 0/17 | 0/23 | 76.1 | 97.1 |

## Inclusion rule per environment

| Repo | Version | Included | Excluded | Reasons for exclusion |
|---|---|---|---|---|
| mwaskom__seaborn | 0.12 | 4 | 8 | over 10% failing at base: 8 |
| mwaskom__seaborn | 0.13 | 5 | 0 | - |
| pallets__flask | 2.0 | 0 | 4 | over 10% failing at base and universe under 5 s: 4 |
| pallets__flask | 2.2 | 0 | 2 | over 10% failing at base and universe under 5 s: 2 |
| pallets__flask | 2.3 | 0 | 4 | over 10% failing at base and universe under 5 s: 4 |
| pydata__xarray | 0.12 | 1 | 62 | over 10% failing at base: 62 |
| pydata__xarray | 0.18 | 0 | 4 | over 10% failing at base: 4 |
| pydata__xarray | 0.19 | 0 | 3 | over 10% failing at base: 3 |
| pydata__xarray | 2022.03 | 8 | 0 | - |
| pydata__xarray | 2022.06 | 14 | 1 | over 10% failing at base: 1 |
| pydata__xarray | 2022.09 | 12 | 1 | status skip/error: 1 |
| pylint-dev__pylint | 2.10 | 5 | 0 | - |
| pylint-dev__pylint | 2.13 | 0 | 8 | over 10% failing at base: 8 |
| pylint-dev__pylint | 2.14 | 0 | 2 | over 10% failing at base: 2 |
| pylint-dev__pylint | 2.9 | 4 | 0 | - |
| pytest-dev__pytest | 7.0 | 0 | 11 | status skip/error: 11 |
| pytest-dev__pytest | 7.4 | 1 | 5 | status skip/error: 5 |
| sphinx-doc__sphinx | 4.0 | 5 | 11 | status skip/error: 11 |
| sphinx-doc__sphinx | 4.3 | 12 | 0 | - |
| sphinx-doc__sphinx | 5.1 | 2 | 0 | - |

## Environment check: one dependencies-only hash per SWE environment

`env_deps.hash`: the environment's packages without the project under test (whose own editable install changes per instance, and with it `env.hash`).

20 of 20 environments with rows have a single dependencies-only hash.

