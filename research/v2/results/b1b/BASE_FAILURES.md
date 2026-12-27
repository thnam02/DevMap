# B1b environment quality: tests failing at base

Per B1b instance: tests at base (the fixed version), failing at base, universe (tests with a record, not failing at base) and its plain-run time, from the rows. Failure messages: per environment, the base-failing tests of the instance with most of them, run again in a scratch tree (at most 400; no environment change). `research/v2/b1b_base_failures.py`.

## Per SWE environment

| Environment | Instances (ok) | Median share failing at base | Median universe (tests) | Median universe time (s) | Three most common failure messages (re-run instance) |
|---|---|---|---|---|---|
| seaborn 0.12 | 12 | 35.6% | 1178 | 293.6 | 362 x `pandas._config.config.OptionError: No such keys(s): 'mode.use_inf_as_null'`; 17 x `AttributeError: 'DataFrame' object has no attribute 'iteritems'. Did you mean: 'isetitem'?`; 15 x `AttributeError: 'GrouperView' object has no attribute 'join'` |
| seaborn 0.13 | 5 | 1.2% | 2098 | 299.8 | 11 x `AssertionError:`; 3 x `FutureWarning: is_categorical_dtype is deprecated and will be removed in a future version.`; 3 x `TypeError: boolean value of NA is ambiguous` |
| flask 2.0 | 4 | 79.5% | 96 | 0.3 | 320 x `DeprecationWarning: 'pkgutil.get_loader' is deprecated and slated for removal in Python N;`; 34 x `DeprecationWarning: 'werkzeug.urls.url_parse'...'urllib.parse.urlsplit' instead.`; 8 x `AssertionError: assert N == N` |
| flask 2.2 | 2 | 76.4% | 114 | 0.3 | 326 x `DeprecationWarning: 'pkgutil.get_loader' is deprecated and slated for removal in Python N;`; 34 x `DeprecationWarning: 'werkzeug.urls.url_parse'...'urllib.parse.urlsplit' instead.`; 5 x `assert N == N` |
| flask 2.3 | 4 | 73.7% | 127 | 0.3 | 331 x `DeprecationWarning: 'pkgutil.get_loader' is deprecated and slated for removal in Python N;`; 32 x `DeprecationWarning: 'werkzeug.urls.url_parse'...'urllib.parse.urlsplit' instead.`; 5 x `assert N == N` |
| xarray 0.12 | 63 | 12.0% | 5986 | 17.7 | 121 x `ValueError: Replacing the dayofyr or dayofwk of a datetime is not supported.`; 33 x `AttributeError: 'CFTimeIndex' object has no attribute '_cache'`; 4 x `ValueError: unconverted data remains when parsing with format "%Y-%m-%d": "TN:N:N", at pos` |
| xarray 0.18 | 4 | 13.7% | 6107 | 21.7 | 243 x `TypeError: Grouper.__init__() got an unexpected keyword argument 'base'`; 67 x `TypeError: Index.get_loc() got an unexpected keyword argument 'method'`; 34 x `ValueError: For argument "skipna" expected type bool, received type NoneType.` |
| xarray 0.19 | 3 | 12.3% | 6340 | 20.1 | 243 x `TypeError: Grouper.__init__() got an unexpected keyword argument 'base'`; 67 x `TypeError: Index.get_loc() got an unexpected keyword argument 'method'`; 34 x `ValueError: For argument "skipna" expected type bool, received type NoneType.` |
| xarray 2022.03 | 8 | 9.0% | 6972 | 31.6 | 281 x `TypeError: Grouper.__init__() got an unexpected keyword argument 'base'`; 77 x `TypeError: Index.get_loc() got an unexpected keyword argument 'method'`; 26 x `TypeError: DatetimeArray._generate_range() got an unexpected keyword argument 'closed'` |
| xarray 2022.06 | 15 | 5.5% | 11697 | 132.8 | 383 x `ValueError: unrecognized chunk manager dask - must be one of: []`; 14 x `TypeError: Could not find a Chunk Manager which recognises type <class 'dask.array.core.Ar`; 2 x `AssertionError: Regex pattern did not match.` |
| xarray 2022.09 | 12 | 5.5% | 11811 | 125.8 | 337 x `TypeError: Grouper.__init__() got an unexpected keyword argument 'base'`; 38 x `TypeError: Index.get_loc() got an unexpected keyword argument 'method'`; 13 x `TypeError: DatetimeArray._generate_range() got an unexpected keyword argument 'closed'` |
| pylint 2.10 | 5 | 9.0% | 1328 | 33.0 | 31 x `AttributeError: 'TreeRebuilder' object has no attribute 'visit_typealias'`; 15 x `AssertionError: expected output status N, got N. Below pylint output:`; 3 x `AssertionError: Expected messages did not match actual.` |
| pylint 2.13 | 8 | 10.7% | 1292 | 35.5 | 50 x `AssertionError: Pylint analysis failed because of 'Fatal error while checking '...'. Pleas`; 2 x `AssertionError: Wrong results for file "deprecated_module_pyN":`; 1 x `AssertionError: assert not [Message(msg_id='CN', symbol='missing-final-newline', msg='Fina` |
| pylint 2.14 | 3 | 11.0% | 1383 | 43.5 | 58 x `AssertionError: Pylint analysis failed because of 'Fatal error while checking '...'. Pleas`; 2 x `AssertionError: Wrong results for file "deprecated_module_pyN":`; 1 x `AttributeError: 'TreeRebuilder' object has no attribute 'visit_typealias'` |
| pylint 2.9 | 4 | 8.8% | 1288 | 38.2 | 46 x `AttributeError: 'TreeRebuilder' object has no attribute 'visit_typealias'`; 15 x `AssertionError: expected output status N, got N. Below pylint output:`; 3 x `AssertionError: Expected messages did not match actual.` |
| pytest 7.4 | 1 | 0.1% | 3402 | 189.9 | (not re-run) |
| sphinx 4.0 | 5 | 5.4% | 1464 | 57.6 | (not re-run) |
| sphinx 4.3 | 12 | 1.4% | 1661 | 59.7 | 4 x `OSError: [Errno N] Address already in use`; 1 x `AssertionError: assert not '...'`; 1 x `AttributeError: module 'ssl' has no attribute 'wrap_socket'` |
| sphinx 5.1 | 3 | 0.6% | 1750 | 72.1 | 1 x `AssertionError: assert not '...'`; 1 x `assert N == N`; 1 x `sphinx.errors.VersionRequirementError: The alabaster extension used by this project needs ` |

## flask

- pallets__flask 2.0: 377 failing at base on pallets__flask-4160; installed versions {'werkzeug': '2.3.8', 'flask': '2.0.2.dev0', 'jinja2': '3.1.2', 'markupsafe': '2.1.3', 'itsdangerous': '2.1.2', 'click': '8.1.7', 'pytest': '7.4.3'}; most common: 320 x `DeprecationWarning: 'pkgutil.get_loader' is deprecated and slated for removal in Python N; use importlib.util.`; 34 x `DeprecationWarning: 'werkzeug.urls.url_parse'...'urllib.parse.urlsplit' instead.`; 8 x `AssertionError: assert N == N`
- pallets__flask 2.2: 371 failing at base on pallets__flask-4642; installed versions {'werkzeug': '2.3.8', 'flask': '2.2.0.dev0', 'jinja2': '3.1.2', 'markupsafe': '2.1.3', 'itsdangerous': '2.1.2', 'click': '8.1.7', 'pytest': '7.4.3'}; most common: 326 x `DeprecationWarning: 'pkgutil.get_loader' is deprecated and slated for removal in Python N; use importlib.util.`; 34 x `DeprecationWarning: 'werkzeug.urls.url_parse'...'urllib.parse.urlsplit' instead.`; 5 x `assert N == N`
- pallets__flask 2.3: 373 failing at base on pallets__flask-4935; installed versions {'werkzeug': '2.3.8', 'flask': '2.3.0.dev0', 'jinja2': '3.1.2', 'markupsafe': '2.1.3', 'itsdangerous': '2.1.2', 'click': '8.1.7', 'pytest': '7.4.3'}; most common: 331 x `DeprecationWarning: 'pkgutil.get_loader' is deprecated and slated for removal in Python N; use importlib.util.`; 32 x `DeprecationWarning: 'werkzeug.urls.url_parse'...'urllib.parse.urlsplit' instead.`; 5 x `assert N == N`

**Cause.** Of 1121 re-run failures across the flask environments, 977 (87%) are `DeprecationWarning: 'pkgutil.get_loader' is deprecated`: flask's own code calls `pkgutil.get_loader`, which Python 3.12 deprecates, and flask's pytest configuration turns warnings into errors, so every test that builds an app fails. 100 (9%) are werkzeug's own deprecation of `werkzeug.urls.url_parse` (werkzeug 2.3.8 installed), failing the same way.

**Proposed fix (not applied; no environment changed).**
- werkzeug: pin `werkzeug<2.3` (e.g. 2.2.3, the last release before `url_parse` was deprecated) in the flask environments: removes the werkzeug part only.
- `pkgutil.get_loader`: no package pin removes it; it comes from Python 3.12 itself, and Proviso needs 3.12. It would need the test run to stop turning that one warning into an error (e.g. pytest `-W "ignore:'pkgutil.get_loader' is deprecated:DeprecationWarning"` for flask), a change to how B1b runs flask's tests, for you to decide.

Other environments with many base failures (not asked to fix; for the record): mwaskom__seaborn 0.12: pandas too new for these commits (`mode.use_inf_as_null` removed in pandas 2.x): a pin such as `pandas<2.1` would address most; pydata__xarray 0.18: pandas too new (`Grouper(base=...)`, `Index.get_loc(method=...)` removed in pandas 2.x); pydata__xarray 0.19: pandas too new (same); pydata__xarray 2022.03: pandas too new (same).

## Proposed rule (not applied)

An instance counts only if at most 10% of its tests fail at base and its universe takes at least 5 s. It would exclude 99 of 173 ok instances:

| Instance | Environment | Failing at base | Universe time (s) | Why |
|---|---|---|---|---|
| mwaskom__seaborn-2846 | seaborn 0.12 | 622/1745 (36%) | 301.63 | over 10% failing |
| mwaskom__seaborn-2848 | seaborn 0.12 | 622/1747 (36%) | 194.74 | over 10% failing |
| mwaskom__seaborn-2853 | seaborn 0.12 | 623/1747 (36%) | 254.31 | over 10% failing |
| mwaskom__seaborn-2946 | seaborn 0.12 | 659/1817 (36%) | 285.49 | over 10% failing |
| mwaskom__seaborn-2979 | seaborn 0.12 | 666/1831 (36%) | 197.99 | over 10% failing |
| mwaskom__seaborn-2996 | seaborn 0.12 | 654/1832 (36%) | 373.96 | over 10% failing |
| mwaskom__seaborn-3010 | seaborn 0.12 | 654/1833 (36%) | 210.09 | over 10% failing |
| mwaskom__seaborn-3069 | seaborn 0.12 | 650/1861 (35%) | 207.74 | over 10% failing |
| pallets__flask-4045 | flask 2.0 | 368/464 (79%) | 0.29 | over 10% failing and universe under 5 s |
| pallets__flask-4074 | flask 2.0 | 375/471 (80%) | 0.39 | over 10% failing and universe under 5 s |
| pallets__flask-4160 | flask 2.0 | 377/474 (80%) | 0.22 | over 10% failing and universe under 5 s |
| pallets__flask-4169 | flask 2.0 | 377/475 (79%) | 0.35 | over 10% failing and universe under 5 s |
| pallets__flask-4575 | flask 2.2 | 366/479 (76%) | 0.4 | over 10% failing and universe under 5 s |
| pallets__flask-4642 | flask 2.2 | 371/486 (76%) | 0.2 | over 10% failing and universe under 5 s |
| pallets__flask-4935 | flask 2.3 | 373/483 (77%) | 0.39 | over 10% failing and universe under 5 s |
| pallets__flask-4992 | flask 2.3 | 371/482 (77%) | 0.29 | over 10% failing and universe under 5 s |
| pallets__flask-5014 | flask 2.3 | 340/483 (70%) | 0.3 | over 10% failing and universe under 5 s |
| pallets__flask-5063 | flask 2.3 | 336/480 (70%) | 0.33 | over 10% failing and universe under 5 s |
| pydata__xarray-2905 | xarray 0.12 | 1148/10296 (11%) | 64.49 | over 10% failing |
| pydata__xarray-2922 | xarray 0.12 | 772/6871 (11%) | 12.95 | over 10% failing |
| pydata__xarray-3095 | xarray 0.12 | 1804/5829 (31%) | 12.43 | over 10% failing |
| pydata__xarray-3114 | xarray 0.12 | 1801/5813 (31%) | 13.34 | over 10% failing |
| pydata__xarray-3151 | xarray 0.12 | 1802/5816 (31%) | 15.5 | over 10% failing |
| pydata__xarray-3156 | xarray 0.12 | 1802/5816 (31%) | 17.11 | over 10% failing |
| pydata__xarray-3159 | xarray 0.12 | 1817/5865 (31%) | 13.64 | over 10% failing |
| pydata__xarray-3239 | xarray 0.12 | 1817/5875 (31%) | 11.32 | over 10% failing |
| pydata__xarray-3302 | xarray 0.12 | 880/5926 (15%) | 11.54 | over 10% failing |
| pydata__xarray-3305 | xarray 0.12 | 1817/5875 (31%) | 15.17 | over 10% failing |
| pydata__xarray-3338 | xarray 0.12 | 1841/5889 (31%) | 13.39 | over 10% failing |
| pydata__xarray-3364 | xarray 0.12 | 1841/5891 (31%) | 15.52 | over 10% failing |
| pydata__xarray-3406 | xarray 0.12 | 855/5910 (14%) | 14.63 | over 10% failing |
| pydata__xarray-3520 | xarray 0.12 | 848/5912 (14%) | 11.26 | over 10% failing |
| pydata__xarray-3527 | xarray 0.12 | 848/5913 (14%) | 10.89 | over 10% failing |
| pydata__xarray-3631 | xarray 0.12 | 763/5859 (13%) | 14.1 | over 10% failing |
| pydata__xarray-3635 | xarray 0.12 | 881/5971 (15%) | 12.55 | over 10% failing |
| pydata__xarray-3637 | xarray 0.12 | 881/5977 (15%) | 14.88 | over 10% failing |
| pydata__xarray-3649 | xarray 0.12 | 742/5827 (13%) | 11.4 | over 10% failing |
| pydata__xarray-3677 | xarray 0.12 | 742/5835 (13%) | 10.52 | over 10% failing |
| pydata__xarray-3733 | xarray 0.12 | 779/7078 (11%) | 18.63 | over 10% failing |
| pydata__xarray-3812 | xarray 0.12 | 764/5872 (13%) | 12.79 | over 10% failing |
| pydata__xarray-3905 | xarray 0.12 | 705/6473 (11%) | 13.58 | over 10% failing |
| pydata__xarray-3976 | xarray 0.12 | 781/7141 (11%) | 12.89 | over 10% failing |
| pydata__xarray-3979 | xarray 0.12 | 781/7141 (11%) | 14.87 | over 10% failing |
| pydata__xarray-3993 | xarray 0.12 | 1189/9981 (12%) | 77.92 | over 10% failing |
| pydata__xarray-4075 | xarray 0.12 | 733/6377 (11%) | 15.52 | over 10% failing |
| pydata__xarray-4094 | xarray 0.12 | 701/6461 (11%) | 15.85 | over 10% failing |
| pydata__xarray-4098 | xarray 0.12 | 744/6428 (12%) | 17.71 | over 10% failing |
| pydata__xarray-4182 | xarray 0.12 | 701/6461 (11%) | 24.92 | over 10% failing |
| pydata__xarray-4184 | xarray 0.12 | 701/6463 (11%) | 12.69 | over 10% failing |
| pydata__xarray-4248 | xarray 0.12 | 701/6476 (11%) | 12.46 | over 10% failing |
| pydata__xarray-4339 | xarray 0.12 | 767/6707 (11%) | 17.08 | over 10% failing |
| pydata__xarray-4356 | xarray 0.12 | 768/6754 (11%) | 18.76 | over 10% failing |
| pydata__xarray-4419 | xarray 0.12 | 776/6777 (11%) | 36.63 | over 10% failing |
| pydata__xarray-4423 | xarray 0.12 | 925/7103 (13%) | 53.9 | over 10% failing |
| pydata__xarray-4442 | xarray 0.12 | 1148/10311 (11%) | 57.54 | over 10% failing |
| pydata__xarray-4493 | xarray 0.12 | 1189/9981 (12%) | 71.32 | over 10% failing |
| pydata__xarray-4510 | xarray 0.12 | 1023/8217 (12%) | 35.98 | over 10% failing |
| pydata__xarray-4629 | xarray 0.12 | 944/7457 (13%) | 25.49 | over 10% failing |
| pydata__xarray-4683 | xarray 0.12 | 944/7465 (13%) | 25.54 | over 10% failing |
| pydata__xarray-4684 | xarray 0.12 | 1186/9949 (12%) | 51.29 | over 10% failing |
| pydata__xarray-4687 | xarray 0.12 | 899/7336 (12%) | 21.43 | over 10% failing |
| pydata__xarray-4695 | xarray 0.12 | 944/7463 (13%) | 21.79 | over 10% failing |
| pydata__xarray-4750 | xarray 0.12 | 950/7476 (13%) | 31.3 | over 10% failing |
| pydata__xarray-4758 | xarray 0.12 | 1189/10233 (12%) | 37.11 | over 10% failing |
| pydata__xarray-4759 | xarray 0.12 | 1188/9975 (12%) | 48.76 | over 10% failing |
| pydata__xarray-4767 | xarray 0.12 | 1186/9953 (12%) | 39.93 | over 10% failing |
| pydata__xarray-4802 | xarray 0.12 | 1188/9979 (12%) | 44.66 | over 10% failing |
| pydata__xarray-4819 | xarray 0.12 | 1188/9981 (12%) | 46.23 | over 10% failing |
| pydata__xarray-4827 | xarray 0.12 | 1189/9994 (12%) | 57.72 | over 10% failing |
| pydata__xarray-4911 | xarray 0.12 | 1148/10309 (11%) | 44.55 | over 10% failing |
| pydata__xarray-4939 | xarray 0.12 | 1148/10399 (11%) | 80.22 | over 10% failing |
| pydata__xarray-4940 | xarray 0.12 | 1148/10399 (11%) | 53.77 | over 10% failing |
| pydata__xarray-4966 | xarray 0.12 | 1148/10407 (11%) | 56.17 | over 10% failing |
| pydata__xarray-4994 | xarray 0.12 | 1142/10547 (11%) | 52.3 | over 10% failing |
| pydata__xarray-5033 | xarray 0.12 | 968/6949 (14%) | 20.24 | over 10% failing |
| pydata__xarray-5126 | xarray 0.12 | 968/6954 (14%) | 16.33 | over 10% failing |
| pydata__xarray-5131 | xarray 0.12 | 968/6947 (14%) | 17.6 | over 10% failing |
| pydata__xarray-5180 | xarray 0.12 | 968/6952 (14%) | 13.76 | over 10% failing |
| pydata__xarray-5187 | xarray 0.12 | 968/6954 (14%) | 18.96 | over 10% failing |
| pydata__xarray-5233 | xarray 0.12 | 875/7308 (12%) | 23.72 | over 10% failing |
| pydata__xarray-5362 | xarray 0.18 | 968/7019 (14%) | 21.88 | over 10% failing |
| pydata__xarray-5365 | xarray 0.18 | 844/7251 (12%) | 21.61 | over 10% failing |
| pydata__xarray-5455 | xarray 0.18 | 967/7069 (14%) | 23.49 | over 10% failing |
| pydata__xarray-5580 | xarray 0.18 | 987/7099 (14%) | 15.71 | over 10% failing |
| pydata__xarray-5662 | xarray 0.19 | 844/7252 (12%) | 27.16 | over 10% failing |
| pydata__xarray-5682 | xarray 0.19 | 988/7106 (14%) | 19.98 | over 10% failing |
| pydata__xarray-5731 | xarray 0.19 | 892/7232 (12%) | 20.08 | over 10% failing |
| pydata__xarray-7019 | xarray 2022.06 | 2353/12963 (18%) | 56.94 | over 10% failing |
| pylint-dev__pylint-5446 | pylint 2.13 | 155/1455 (11%) | 36.06 | over 10% failing |
| pylint-dev__pylint-5595 | pylint 2.13 | 145/1156 (13%) | 35.01 | over 10% failing |
| pylint-dev__pylint-5613 | pylint 2.13 | 145/1157 (13%) | 27.16 | over 10% failing |
| pylint-dev__pylint-5730 | pylint 2.13 | 155/1450 (11%) | 39.15 | over 10% failing |
| pylint-dev__pylint-5743 | pylint 2.13 | 155/1451 (11%) | 28.05 | over 10% failing |
| pylint-dev__pylint-5839 | pylint 2.13 | 155/1444 (11%) | 39.34 | over 10% failing |
| pylint-dev__pylint-5859 | pylint 2.13 | 155/1445 (11%) | 39.5 | over 10% failing |
| pylint-dev__pylint-5951 | pylint 2.13 | 168/1470 (11%) | 32.77 | over 10% failing |
| pylint-dev__pylint-6196 | pylint 2.14 | 171/1550 (11%) | 43.55 | over 10% failing |
| pylint-dev__pylint-6358 | pylint 2.14 | 171/1554 (11%) | 41.43 | over 10% failing |
| pylint-dev__pylint-6528 | pylint 2.14 | 178/1596 (11%) | 73.42 | over 10% failing |

## Tool version of each B1b row's main `proviso` column

| proviso.commit | Tag | Rows |
|---|---|---|
| a36ffe0eb513 | proviso-v2.3.2 | 118 |
| 9e6e45f6da7b | proviso-v2.3.1 | 83 |

Rows with both the main column and the offline v2.3.2 selection (tools[proviso-v2.3.2]): 81; selected tests differ in 0; missed tests differ in 0. Rows recorded after the switch (v2.3.2) have no separate offline column: their main column is v2.3.2.

