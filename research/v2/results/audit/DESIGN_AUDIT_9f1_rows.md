# 9f-1 hub rows: top 5 entities per row

Companion to DESIGN_AUDIT.md (exploratory; held-out not read). Tests / seconds / alone tests / saving if the alone tests are dropped (points of test-time share, Track E scoring) / failing tests those alone tests catch (visible rule).

## b1 datasette `05ca128c028627c2c43261832377b14ed2b23898` F: 100.0% of test time, 82 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.telemetry:sql_operation_duration` | 2039 | 93.462 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:DB_NAMESPACE` | 2122 | 93.345 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:PARAM_SETS` | 2113 | 93.266 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:EXECUTEMANY` | 2113 | 93.266 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:EXECUTESCRIPT` | 2113 | 93.266 | 0 | 0.0 | 0 |

## b1 datasette `05ca128c028627c2c43261832377b14ed2b23898` S: 99.2% of test time, 81 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.telemetry:sql_operation_duration` | 2039 | 93.462 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:DB_NAMESPACE` | 2122 | 93.345 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:PARAM_SETS` | 2113 | 93.266 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:EXECUTEMANY` | 2113 | 93.266 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:EXECUTESCRIPT` | 2113 | 93.266 | 0 | 0.0 | 0 |

## b1 datasette `15388328307d20843820c56d96e3055f3868ccfa` F: 91.8% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:2684` | 1501 | 51.233 | 870 | 33.2 | 0 |
| `f:datasette/views/table.py:1956` | 415 | 19.386 | 0 | 0.0 | 0 |

## b1 datasette `15388328307d20843820c56d96e3055f3868ccfa` S: 91.8% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:2684` | 1501 | 51.233 | 870 | 33.2 | 0 |
| `f:datasette/views/table.py:1956` | 415 | 19.386 | 0 | 0.0 | 0 |

## b1 datasette `266eaddb7370fb9641c270daafd716f2f3402d16` F: 99.6% of test time, 8 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/database.py:53` | 2062 | 82.503 | 94 | 0.1 | 0 |
| `f:datasette/database.py:138` | 1761 | 75.696 | 0 | 0.0 | 0 |
| `f:datasette/database.py:461` | 1719 | 74.34 | 0 | 0.0 | 0 |
| `f:datasette/database.py:174` | 1736 | 69.477 | 36 | 0.0 | 0 |
| `f:datasette/database.py:314` | 90 | 6.206 | 0 | 0.0 | 0 |

## b1 datasette `266eaddb7370fb9641c270daafd716f2f3402d16` S: 99.6% of test time, 8 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/database.py:53` | 2062 | 82.503 | 94 | 0.1 | 0 |
| `f:datasette/database.py:138` | 1761 | 75.696 | 0 | 0.0 | 0 |
| `f:datasette/database.py:461` | 1719 | 74.34 | 0 | 0.0 | 0 |
| `f:datasette/database.py:174` | 1736 | 69.477 | 98 | 0.1 | 0 |
| `f:datasette/database.py:314` | 90 | 6.206 | 0 | 0.0 | 0 |

## b1 datasette `287e8ba3b298ab38585e98d08f755c75db439884` F: 99.3% of test time, 61 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.telemetry_registry:ERROR_TYPE` | 2073 | 88.212 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:ERROR_TYPE` | 2073 | 88.212 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:M_OPERATION_DURATION` | 2056 | 88.117 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:M_OPERATION_DURATION` | 2056 | 88.117 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:sql_operation_duration` | 2040 | 88.112 | 0 | 0.0 | 0 |

## b1 datasette `287e8ba3b298ab38585e98d08f755c75db439884` S: 99.3% of test time, 61 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.telemetry_registry:ERROR_TYPE` | 2073 | 88.212 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:ERROR_TYPE` | 2073 | 88.212 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:M_OPERATION_DURATION` | 2056 | 88.117 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:M_OPERATION_DURATION` | 2056 | 88.117 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:sql_operation_duration` | 2040 | 88.112 | 0 | 0.0 | 0 |

## b1 datasette `29a2e6605d5f51dd5c908b363acc1640aa90128a` F: 99.1% of test time, 12 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.telemetry:sql_operation_duration` | 2039 | 83.681 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:meter` | 2043 | 83.241 | 10 | 0.0 | 0 |
| `k:datasette.telemetry:M_OPERATION_DURATION` | 2033 | 83.24 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:OPERATION` | 2033 | 83.24 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:M_OPERATION_DURATION` | 2033 | 83.24 | 0 | 0.0 | 0 |

## b1 datasette `29a2e6605d5f51dd5c908b363acc1640aa90128a` S: 99.1% of test time, 12 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.telemetry:sql_operation_duration` | 2039 | 83.681 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:meter` | 2043 | 83.241 | 10 | 0.0 | 0 |
| `k:datasette.telemetry:M_OPERATION_DURATION` | 2033 | 83.24 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:OPERATION` | 2033 | 83.24 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:M_OPERATION_DURATION` | 2033 | 83.24 | 0 | 0.0 | 0 |

## b1 datasette `2eb2571fee3d4cdfab4086831c7a4a0800b15174` F: 99.8% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.app:__version__` | 2430 | 67.531 | 0 | 0.0 | 0 |
| `k:datasette:__version__` | 2430 | 67.531 | 0 | 0.0 | 0 |
| `k:datasette.views.index:__version__` | 2430 | 67.531 | 0 | 0.0 | 0 |
| `k:datasette.cli:__version__` | 2430 | 67.531 | 0 | 0.0 | 0 |
| `k:datasette.version:__version__` | 2430 | 67.531 | 0 | 0.0 | 0 |

## b1 datasette `2eb2571fee3d4cdfab4086831c7a4a0800b15174` S: 99.8% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.app:__version__` | 2430 | 67.531 | 0 | 0.0 | 0 |
| `k:datasette:__version__` | 2430 | 67.531 | 0 | 0.0 | 0 |
| `k:datasette.views.index:__version__` | 2430 | 67.531 | 0 | 0.0 | 0 |
| `k:datasette.cli:__version__` | 2430 | 67.531 | 0 | 0.0 | 0 |
| `k:datasette.version:__version__` | 2430 | 67.531 | 0 | 0.0 | 0 |

## b1 datasette `374b194ff51b66859adcff95eb13576fcb29af76` F: 99.1% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.app:Datasette._tasks` | 1987 | 66.829 | 146 | 0.5 | 0 |
| `k:datasette.background_tasks:_resolve_plugin_name` | 1833 | 66.376 | 19 | 0.0 | 0 |
| `f:datasette/app.py:2689` | 1511 | 61.341 | 0 | 0.0 | 0 |
| `k:datasette.background_tasks:inspect` | 14 | 0.552 | 0 | 0.0 | 0 |
| `f:datasette/background_tasks.py:95` | 14 | 0.552 | 0 | 0.0 | 0 |

## b1 datasette `374b194ff51b66859adcff95eb13576fcb29af76` S: 99.1% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.app:Datasette._tasks` | 1987 | 66.829 | 146 | 0.5 | 0 |
| `k:datasette.background_tasks:_resolve_plugin_name` | 1833 | 66.376 | 19 | 0.0 | 0 |
| `f:datasette/app.py:2689` | 1511 | 61.341 | 0 | 0.0 | 0 |
| `k:datasette.background_tasks:inspect` | 14 | 0.552 | 0 | 0.0 | 0 |
| `f:datasette/background_tasks.py:95` | 14 | 0.552 | 0 | 0.0 | 0 |

## b1 datasette `3f8d8417f6acccfba217774a24ec331afd91aa0b` F: 92.2% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:2044` | 1386 | 69.855 | 732 | 27.9 | 0 |
| `k:datasette.utils.sqlite:_VIRTUAL_TABLE_MODULE_RE` | 622 | 45.536 | 0 | 0.0 | 0 |
| `f:datasette/utils/sqlite.py:242` | 568 | 41.707 | 0 | 0.0 | 0 |
| `f:datasette/utils/sqlite.py:137` | 503 | 38.433 | 0 | 0.0 | 0 |
| `f:datasette/app.py:1765` | 469 | 29.961 | 3 | 0.1 | 0 |

## b1 datasette `3f8d8417f6acccfba217774a24ec331afd91aa0b` S: 92.2% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:2044` | 1386 | 69.855 | 732 | 27.9 | 0 |
| `k:datasette.utils.sqlite:_VIRTUAL_TABLE_MODULE_RE` | 622 | 45.536 | 0 | 0.0 | 0 |
| `f:datasette/utils/sqlite.py:242` | 568 | 41.707 | 0 | 0.0 | 0 |
| `f:datasette/utils/sqlite.py:137` | 503 | 38.433 | 0 | 0.0 | 0 |
| `f:datasette/app.py:1765` | 469 | 29.961 | 3 | 0.1 | 0 |

## b1 datasette `506c4bb522e857501ffaf9be68305648c9a39255` F: 92.5% of test time, 9 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/default_permissions/config.py:56` | 1367 | 76.927 | 1 | 0.0 | 0 |
| `f:datasette/app.py:2044` | 1339 | 76.146 | 2 | 0.0 | 0 |
| `f:datasette/utils/actions_sql.py:505` | 1337 | 76.145 | 0 | 0.0 | 0 |
| `f:datasette/app.py:318` | 1266 | 74.14 | 0 | 0.0 | 0 |
| `f:datasette/utils/actions_sql.py:132` | 481 | 34.81 | 0 | 0.0 | 0 |

## b1 datasette `506c4bb522e857501ffaf9be68305648c9a39255` S: 92.5% of test time, 9 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/default_permissions/config.py:56` | 1367 | 76.927 | 1 | 0.0 | 0 |
| `f:datasette/app.py:2044` | 1339 | 76.146 | 2 | 0.0 | 0 |
| `f:datasette/utils/actions_sql.py:505` | 1337 | 76.145 | 0 | 0.0 | 0 |
| `f:datasette/app.py:318` | 1266 | 74.14 | 0 | 0.0 | 0 |
| `f:datasette/utils/actions_sql.py:132` | 481 | 34.81 | 0 | 0.0 | 0 |

## b1 datasette `5e7cdaabbdda99257e5380a461bbea5d6cafcdb3` F: 99.8% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.app:__version__` | 2288 | 65.579 | 0 | 0.0 | 0 |
| `k:datasette:__version__` | 2288 | 65.579 | 0 | 0.0 | 0 |
| `k:datasette.views.index:__version__` | 2288 | 65.579 | 0 | 0.0 | 0 |
| `k:datasette.cli:__version__` | 2288 | 65.579 | 0 | 0.0 | 0 |
| `k:datasette.version:__version__` | 2288 | 65.579 | 0 | 0.0 | 0 |

## b1 datasette `5e7cdaabbdda99257e5380a461bbea5d6cafcdb3` S: 99.8% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.app:__version__` | 2288 | 65.579 | 0 | 0.0 | 0 |
| `k:datasette:__version__` | 2288 | 65.579 | 0 | 0.0 | 0 |
| `k:datasette.views.index:__version__` | 2288 | 65.579 | 0 | 0.0 | 0 |
| `k:datasette.cli:__version__` | 2288 | 65.579 | 0 | 0.0 | 0 |
| `k:datasette.version:__version__` | 2288 | 65.579 | 0 | 0.0 | 0 |

## b1 datasette `6dd5297b342916396bd34d592e5a80ee9bc739fa` F: 59.2% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:2534` | 598 | 34.137 | 598 | 43.2 | 0 |

## b1 datasette `6dd5297b342916396bd34d592e5a80ee9bc739fa` S: 57.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:2534` | 598 | 34.137 | 598 | 47.1 | 0 |

## b1 datasette `784695aea6dcb6a686b2b30bb1b4e20fecd127af` F: 92.6% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:3101` | 1499 | 58.516 | 1493 | 83.4 | 0 |

## b1 datasette `784695aea6dcb6a686b2b30bb1b4e20fecd127af` S: 92.5% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:3101` | 1499 | 58.516 | 1493 | 83.9 | 0 |

## b1 datasette `7deb302aea0f91442fc3a7bddd485a97d79332cf` F: 90.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:2734` | 1627 | 100.378 | 1262 | 39.7 | 0 |
| `f:datasette/views/special.py:90` | 4 | 0.104 | 0 | 0.0 | 0 |

## b1 datasette `7deb302aea0f91442fc3a7bddd485a97d79332cf` S: 90.4% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:2734` | 1627 | 100.378 | 1262 | 49.0 | 0 |
| `f:datasette/views/special.py:90` | 4 | 0.104 | 0 | 0.0 | 0 |

## b1 datasette `8e17729ff3cd751a8a653c02057e416689e5e74f` F: 100.0% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.telemetry_testing:otel_spans` | 2841 | 168.896 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_testing:otel_metrics` | 2841 | 168.896 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_testing:otel_reset` | 2841 | 168.896 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_testing:otel_provider` | 2841 | 168.896 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_testing:otel_meter_provider` | 2841 | 168.896 | 0 | 0.0 | 0 |

## b1 datasette `8e17729ff3cd751a8a653c02057e416689e5e74f` S: 100.0% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.telemetry_testing:otel_spans` | 2841 | 168.896 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_testing:otel_metrics` | 2841 | 168.896 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_testing:otel_reset` | 2841 | 168.896 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_testing:otel_provider` | 2841 | 168.896 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_testing:otel_meter_provider` | 2841 | 168.896 | 0 | 0.0 | 0 |

## b1 datasette `92c7d4b60888c34660afc336bd04c7dfa6fd98f2` F: 94.3% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.app:_derived_permission_stack` | 1484 | 62.81 | 18 | 0.5 | 0 |
| `f:datasette/app.py:2044` | 1466 | 62.351 | 0 | 0.0 | 0 |
| `f:datasette/utils/sqlite.py:164` | 528 | 32.934 | 18 | 0.0 | 0 |
| `f:datasette/app.py:1765` | 475 | 26.503 | 3 | 0.1 | 0 |

## b1 datasette `92c7d4b60888c34660afc336bd04c7dfa6fd98f2` S: 93.3% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.app:_derived_permission_stack` | 1484 | 62.81 | 18 | 0.6 | 0 |
| `f:datasette/app.py:2044` | 1466 | 62.351 | 0 | 0.0 | 0 |
| `f:datasette/utils/sqlite.py:164` | 528 | 32.934 | 18 | 0.0 | 0 |
| `f:datasette/app.py:1765` | 475 | 26.503 | 3 | 0.1 | 0 |

## b1 datasette `95dc7f90701e56fc1ad10f818cead19bb3a1ca2f` F: 70.3% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.utils:md5_not_usedforsecurity` | 957 | 86.153 | 419 | 16.8 | 0 |
| `k:datasette.database:md5_not_usedforsecurity` | 498 | 60.759 | 0 | 0.0 | 0 |
| `f:datasette/database.py:159` | 498 | 60.759 | 0 | 0.0 | 0 |
| `f:datasette/utils/__init__.py:1760` | 490 | 59.158 | 0 | 0.0 | 0 |
| `f:datasette/utils/__init__.py:949` | 374 | 50.613 | 0 | 0.0 | 0 |

## b1 datasette `95dc7f90701e56fc1ad10f818cead19bb3a1ca2f` S: 70.3% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.utils:md5_not_usedforsecurity` | 957 | 86.153 | 419 | 16.8 | 0 |
| `k:datasette.database:md5_not_usedforsecurity` | 498 | 60.759 | 0 | 0.0 | 0 |
| `f:datasette/database.py:159` | 498 | 60.759 | 0 | 0.0 | 0 |
| `f:datasette/utils/__init__.py:1760` | 490 | 59.158 | 0 | 0.0 | 0 |
| `f:datasette/utils/__init__.py:949` | 374 | 50.613 | 0 | 0.0 | 0 |

## b1 datasette `9bce2eec7c2b68dec545dcdd1810a5dcebf98d30` F: 100.0% of test time, 17 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.database:DB_QUERY` | 2080 | 86.704 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:DB_QUERY` | 2080 | 86.704 | 0 | 0.0 | 0 |
| `k:datasette.database:DB_QUERY_EXECUTE` | 2076 | 86.703 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:DB_QUERY_EXECUTE` | 2076 | 86.703 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:STARTUP` | 1873 | 85.312 | 0 | 0.0 | 0 |

## b1 datasette `9bce2eec7c2b68dec545dcdd1810a5dcebf98d30` S: 99.3% of test time, 16 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.database:DB_QUERY` | 2080 | 86.704 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:DB_QUERY` | 2080 | 86.704 | 0 | 0.0 | 0 |
| `k:datasette.database:DB_QUERY_EXECUTE` | 2076 | 86.703 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:DB_QUERY_EXECUTE` | 2076 | 86.703 | 0 | 0.0 | 0 |
| `k:datasette.telemetry_registry:STARTUP` | 1873 | 85.312 | 0 | 0.0 | 0 |

## b1 datasette `aa8c2e36f73ba65167cae9b6246af0a4addf24b3` F: 99.6% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.version:__version__` | 2739 | 103.517 | 0 | 0.0 | 0 |
| `k:datasette.app:__version__` | 2739 | 103.517 | 0 | 0.0 | 0 |
| `k:datasette:__version__` | 2739 | 103.517 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:__version__` | 2739 | 103.517 | 0 | 0.0 | 0 |
| `k:datasette.cli:__version__` | 2739 | 103.517 | 0 | 0.0 | 0 |

## b1 datasette `aa8c2e36f73ba65167cae9b6246af0a4addf24b3` S: 99.6% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.version:__version__` | 2739 | 103.517 | 0 | 0.0 | 0 |
| `k:datasette.app:__version__` | 2739 | 103.517 | 0 | 0.0 | 0 |
| `k:datasette:__version__` | 2739 | 103.517 | 0 | 0.0 | 0 |
| `k:datasette.telemetry:__version__` | 2739 | 103.517 | 0 | 0.0 | 0 |
| `k:datasette.cli:__version__` | 2739 | 103.517 | 0 | 0.0 | 0 |

## b1 datasette `b338c6f5f6b39dd3e0a341431f071d8cecb0d12b` F: 91.5% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.app:httpx` | 1486 | 59.377 | 0 | 0.0 | 0 |
| `f:datasette/app.py:3465` | 1139 | 32.633 | 0 | 0.0 | 0 |
| `f:datasette/app.py:3519` | 354 | 27.128 | 0 | 0.0 | 0 |

## b1 datasette `b338c6f5f6b39dd3e0a341431f071d8cecb0d12b` S: 90.9% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.app:httpx` | 1486 | 59.377 | 0 | 0.0 | 0 |
| `f:datasette/app.py:3465` | 1139 | 32.633 | 0 | 0.0 | 0 |
| `f:datasette/app.py:3519` | 354 | 27.128 | 0 | 0.0 | 0 |

## b1 datasette `b80535c48a2160e455d50e17b95fa6474acab792` F: 100.0% of test time, 0 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|

## b1 datasette `c435a800306987ef1d034f84f685b826153b55a5` F: 52.8% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.inspect:HASH_BLOCK_SIZE` | 518 | 60.953 | 0 | 0.0 | 0 |
| `f:datasette/database.py:827` | 518 | 60.953 | 0 | 0.0 | 0 |
| `k:datasette.inspect:inspect_hash` | 518 | 60.953 | 0 | 0.0 | 0 |
| `k:datasette.database:inspect_hash` | 518 | 60.953 | 0 | 0.0 | 0 |
| `k:datasette.inspect:hashlib` | 518 | 60.953 | 0 | 0.0 | 0 |

## b1 datasette `c435a800306987ef1d034f84f685b826153b55a5` S: 52.8% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.inspect:HASH_BLOCK_SIZE` | 518 | 60.953 | 0 | 0.0 | 0 |
| `f:datasette/database.py:827` | 518 | 60.953 | 0 | 0.0 | 0 |
| `k:datasette.inspect:inspect_hash` | 518 | 60.953 | 0 | 0.0 | 0 |
| `k:datasette.database:inspect_hash` | 518 | 60.953 | 0 | 0.0 | 0 |
| `k:datasette.inspect:hashlib` | 518 | 60.953 | 0 | 0.0 | 0 |

## b1 datasette `caf238aac86ebe370959b25384d6e05f6a1e2359` F: 83.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/utils/__init__.py:570` | 1510 | 75.35 | 1509 | 64.7 | 0 |

## b1 datasette `caf238aac86ebe370959b25384d6e05f6a1e2359` S: 82.8% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/utils/__init__.py:570` | 1510 | 75.35 | 1509 | 74.6 | 0 |

## b1 datasette `ceef3516226568b2913528110a69d16bcf5c3c2f` F: 94.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/utils/asgi.py:457` | 1413 | 77.059 | 23 | 0.5 | 0 |
| `f:datasette/app.py:3040` | 1390 | 76.549 | 0 | 0.0 | 0 |

## b1 datasette `ceef3516226568b2913528110a69d16bcf5c3c2f` S: 94.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/utils/asgi.py:457` | 1413 | 77.059 | 23 | 0.6 | 0 |
| `f:datasette/app.py:3040` | 1390 | 76.549 | 0 | 0.0 | 0 |

## b1 datasette `d334539a1e2dc9cb409e4b6a497f66a366cb9288` F: 100.0% of test time, 12 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.views.table_extras:pm` | 2422 | 63.887 | 0 | 0.0 | 0 |
| `k:datasette.views.special:pm` | 2422 | 63.887 | 0 | 0.0 | 0 |
| `k:datasette.utils.permissions:pm` | 2422 | 63.887 | 0 | 0.0 | 0 |
| `k:datasette.app:pm` | 2422 | 63.887 | 0 | 0.0 | 0 |
| `k:datasette.views.database:pm` | 2422 | 63.887 | 0 | 0.0 | 0 |

## b1 datasette `d334539a1e2dc9cb409e4b6a497f66a366cb9288` S: 100.0% of test time, 12 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:datasette.views.table_extras:pm` | 2422 | 63.887 | 0 | 0.0 | 0 |
| `k:datasette.views.special:pm` | 2422 | 63.887 | 0 | 0.0 | 0 |
| `k:datasette.utils.permissions:pm` | 2422 | 63.887 | 0 | 0.0 | 0 |
| `k:datasette.app:pm` | 2422 | 63.887 | 0 | 0.0 | 0 |
| `k:datasette.views.database:pm` | 2422 | 63.887 | 0 | 0.0 | 0 |

## b1 datasette `df4c0fde0f96c58fd6f4c61f53bb668b47e31ebd` F: 90.4% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/utils/asgi.py:113` | 1645 | 58.115 | 1645 | 80.9 | 0 |

## b1 datasette `df4c0fde0f96c58fd6f4c61f53bb668b47e31ebd` S: 90.4% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/utils/asgi.py:113` | 1645 | 58.115 | 1645 | 80.9 | 0 |

## b1 datasette `e1a4e036355db6e3bf55b3b0f1fe14ce8d060688` F: 91.9% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:2115` | 1592 | 99.596 | 1324 | 67.4 | 0 |
| `k:datasette.utils.sql_analysis:_allow_authorizer_action` | 106 | 7.237 | 0 | 0.0 | 0 |
| `k:datasette.utils.sql_analysis:_disable_authorizer` | 106 | 7.237 | 0 | 0.0 | 0 |
| `k:datasette.utils.sql_analysis:sys` | 106 | 7.237 | 0 | 0.0 | 0 |
| `f:datasette/utils/sql_analysis.py:200` | 106 | 7.237 | 0 | 0.0 | 0 |

## b1 datasette `e1a4e036355db6e3bf55b3b0f1fe14ce8d060688` S: 91.9% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:datasette/app.py:2115` | 1592 | 99.596 | 1324 | 67.8 | 0 |
| `k:datasette.utils.sql_analysis:_allow_authorizer_action` | 106 | 7.237 | 0 | 0.0 | 0 |
| `k:datasette.utils.sql_analysis:_disable_authorizer` | 106 | 7.237 | 0 | 0.0 | 0 |
| `k:datasette.utils.sql_analysis:sys` | 106 | 7.237 | 0 | 0.0 | 0 |
| `f:datasette/utils/sql_analysis.py:200` | 106 | 7.237 | 0 | 0.0 | 0 |

## b1 sqlglot `022bb41fc5f9b35ab303a5989edd1f9544ec11bb` F: 62.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.generators.duckdb:DuckDBGenerator.after_limit_modifiers` | 192 | 27.666 | 0 | 0.0 | 0 |
| `k:sqlglot.generators.duckdb:DuckDBGenerator.AFTER_HAVING_MODIFIER_TRANSFORMS` | 192 | 27.666 | 0 | 0.0 | 0 |

## b1 sqlglot `022bb41fc5f9b35ab303a5989edd1f9544ec11bb` S: 62.6% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.generators.duckdb:DuckDBGenerator.after_limit_modifiers` | 192 | 27.666 | 0 | 0.0 | 0 |
| `k:sqlglot.generators.duckdb:DuckDBGenerator.AFTER_HAVING_MODIFIER_TRANSFORMS` | 192 | 27.666 | 0 | 0.0 | 0 |

## b1 sqlglot `30958d61522b84765973a8fa6c76ea03d7f97373` F: 75.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/resolver.py:24` | 202 | 38.209 | 116 | 54.8 | 0 |
| `f:sqlglot/optimizer/resolver.py:91` | 86 | 9.943 | 0 | 0.0 | 0 |

## b1 sqlglot `30958d61522b84765973a8fa6c76ea03d7f97373` S: 72.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/resolver.py:24` | 202 | 38.209 | 116 | 54.8 | 0 |
| `f:sqlglot/optimizer/resolver.py:91` | 86 | 9.943 | 0 | 0.0 | 0 |

## b1 sqlglot `48beaa64b8d3348c31a8eab2e7daf90836d151b2` F: 64.4% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/pushdown_predicates.py:157` | 87 | 34.496 | 87 | 63.8 | 0 |

## b1 sqlglot `48beaa64b8d3348c31a8eab2e7daf90836d151b2` S: 64.4% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/pushdown_predicates.py:157` | 87 | 34.496 | 87 | 63.8 | 0 |

## b1 sqlglot `5b7b413451e2a7a35bfc8c076d3b3636f8a7b203` F: 71.2% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/qualify_tables.py:16` | 202 | 36.327 | 200 | 70.5 | 0 |

## b1 sqlglot `5b7b413451e2a7a35bfc8c076d3b3636f8a7b203` S: 71.2% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/qualify_tables.py:16` | 202 | 36.327 | 202 | 70.6 | 0 |

## b1 sqlglot `5fc93a9eab142393c0ef688c82d898329bcddb67` F: 100.0% of test time, 35 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.expressions:ALL_FUNCTIONS` | 1241 | 81.08 | 5 | 0.0 | 0 |
| `k:sqlglot.expressions:FUNCTION_BY_NAME` | 1186 | 80.742 | 0 | 0.0 | 0 |
| `k:sqlglot.parser:Parser.FUNCTIONS` | 1184 | 80.673 | 0 | 0.0 | 0 |
| `k:sqlglot.expressions:EXPR_CLASSES` | 1110 | 64.884 | 0 | 0.0 | 0 |
| `f:sqlglot/optimizer/qualify_tables.py:16` | 202 | 48.187 | 0 | 0.0 | 0 |

## b1 sqlglot `5fc93a9eab142393c0ef688c82d898329bcddb67` S: 100.0% of test time, 32 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.expressions:ALL_FUNCTIONS` | 1241 | 81.08 | 5 | 0.0 | 0 |
| `k:sqlglot.expressions:FUNCTION_BY_NAME` | 1186 | 80.742 | 0 | 0.0 | 0 |
| `k:sqlglot.parser:Parser.FUNCTIONS` | 1184 | 80.673 | 0 | 0.0 | 0 |
| `k:sqlglot.expressions:EXPR_CLASSES` | 1110 | 64.884 | 0 | 0.0 | 0 |
| `f:sqlglot/optimizer/qualify_tables.py:16` | 202 | 48.187 | 0 | 0.0 | 0 |

## b1 sqlglot `6aeb6a0ab705c5a4f07a4b6d3af8040c689c4f4b` F: 80.4% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.generators.mysql:MySQLGenerator.TRANSFORMS` | 218 | 10.993 | 113 | 11.5 | 0 |
| `k:sqlglot.generators.starrocks:StarRocksGenerator.TRANSFORMS` | 51 | 3.024 | 0 | 0.0 | 0 |
| `k:sqlglot.generators.mysql:MySQLGenerator.intdiv_sql` | 4 | 1.258 | 0 | 0.0 | 0 |
| `k:sqlglot.generators.doris:DorisGenerator.TRANSFORMS` | 36 | 0.868 | 0 | 0.0 | 0 |
| `k:sqlglot.generators.singlestore:SingleStoreGenerator.TRANSFORMS` | 33 | 0.811 | 0 | 0.0 | 0 |

## b1 sqlglot `74d8bec7ddbde6610e5b47a138bd96a85e2606aa` F: 99.3% of test time, 14 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.generators.clickhouse:_contains_sql` | 1137 | 51.99 | 754 | 10.3 | 0 |
| `f:sqlglot/parser.py:7829` | 276 | 50.758 | 7 | 9.7 | 0 |
| `f:sqlglot/parser.py:2938` | 251 | 13.51 | 0 | 0.0 | 0 |
| `f:sqlglot/parser.py:2907` | 193 | 13.218 | 0 | 0.0 | 0 |
| `k:sqlglot.parsers.mysql:MySQLParser.CONSTRAINT_PARSERS` | 125 | 12.607 | 0 | 0.0 | 0 |

## b1 sqlglot `74d8bec7ddbde6610e5b47a138bd96a85e2606aa` S: 99.3% of test time, 14 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.generators.clickhouse:_contains_sql` | 1137 | 51.99 | 754 | 10.3 | 0 |
| `f:sqlglot/parser.py:7829` | 276 | 50.758 | 7 | 9.7 | 0 |
| `f:sqlglot/parser.py:2938` | 251 | 13.51 | 0 | 0.0 | 0 |
| `f:sqlglot/parser.py:2907` | 193 | 13.218 | 0 | 0.0 | 0 |
| `k:sqlglot.parsers.mysql:MySQLParser.CONSTRAINT_PARSERS` | 125 | 12.607 | 0 | 0.0 | 0 |

## b1 sqlglot `7f1cf60c884868a295f76dfd42745b931dd9cfbb` F: 80.2% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.expressions.ddl:Alter.required_args` | 138 | 32.416 | 0 | 0.0 | 0 |
| `k:sqlglot.expressions.ddl:Alter.arg_types` | 138 | 32.416 | 0 | 0.0 | 0 |
| `f:sqlglot/parser.py:9406` | 136 | 8.849 | 2 | 0.0 | 0 |
| `k:sqlglot.parsers.mysql:MySQLParser.ALTER_PARSERS` | 104 | 7.965 | 0 | 0.0 | 0 |
| `f:sqlglot/generator.py:4417` | 44 | 1.708 | 0 | 0.0 | 0 |

## b1 sqlglot `7f1cf60c884868a295f76dfd42745b931dd9cfbb` S: 79.7% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.expressions.ddl:Alter.required_args` | 138 | 32.416 | 0 | 0.0 | 0 |
| `k:sqlglot.expressions.ddl:Alter.arg_types` | 138 | 32.416 | 0 | 0.0 | 0 |
| `f:sqlglot/parser.py:9406` | 136 | 8.849 | 2 | 0.0 | 0 |
| `k:sqlglot.parsers.mysql:MySQLParser.ALTER_PARSERS` | 104 | 7.965 | 0 | 0.0 | 0 |
| `f:sqlglot/generator.py:4417` | 44 | 1.708 | 0 | 0.0 | 0 |

## b1 sqlglot `818483464bf50a1b41d6982dbc172e7934141c52` F: 85.0% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.expressions.array:ArraySlice.arg_types` | 93 | 43.384 | 3 | 59.0 | 0 |
| `k:sqlglot.parsers.spark2:Spark2Parser.FUNCTIONS` | 238 | 14.509 | 2 | 0.0 | 0 |
| `k:sqlglot.parsers.spark:SparkParser.FUNCTIONS` | 236 | 14.489 | 0 | 0.0 | 0 |
| `k:sqlglot.parsers.databricks:DatabricksParser.FUNCTIONS` | 89 | 4.198 | 0 | 0.0 | 0 |
| `f:sqlglot/generators/duckdb.py:3572` | 3 | 0.31 | 0 | 0.0 | 0 |

## b1 sqlglot `818483464bf50a1b41d6982dbc172e7934141c52` S: 84.7% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.expressions.array:ArraySlice.arg_types` | 93 | 43.384 | 3 | 59.0 | 0 |
| `k:sqlglot.parsers.spark2:Spark2Parser.FUNCTIONS` | 238 | 14.509 | 2 | 0.0 | 0 |
| `k:sqlglot.parsers.spark:SparkParser.FUNCTIONS` | 236 | 14.489 | 0 | 0.0 | 0 |
| `k:sqlglot.parsers.databricks:DatabricksParser.FUNCTIONS` | 89 | 4.198 | 0 | 0.0 | 0 |
| `f:sqlglot/generators/duckdb.py:3572` | 3 | 0.31 | 0 | 0.0 | 0 |

## b1 sqlglot `971d004474ff010eaf247f186d71dc39ae1151f9` F: 80.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/scope.py:697` | 357 | 44.647 | 357 | 79.7 | 0 |

## b1 sqlglot `971d004474ff010eaf247f186d71dc39ae1151f9` S: 80.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/scope.py:697` | 357 | 44.647 | 357 | 79.7 | 0 |

## b1 sqlglot `a6698b765b006b4b3b181fcdc75319f7f990164f` F: 85.0% of test time, 18 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/dialects/dialect.py:1640` | 208 | 61.795 | 21 | 56.7 | 0 |
| `k:sqlglot.parsers.postgres:PostgresParser.FUNCTIONS` | 237 | 19.833 | 30 | 0.4 | 0 |
| `k:sqlglot.parsers.hive:HiveParser.FUNCTIONS` | 267 | 19.036 | 9 | 0.1 | 0 |
| `k:sqlglot.parsers.spark2:Spark2Parser.FUNCTIONS` | 237 | 18.821 | 0 | 0.0 | 0 |
| `k:sqlglot.parsers.spark:SparkParser.FUNCTIONS` | 235 | 18.782 | 0 | 0.0 | 0 |

## b1 sqlglot `a6698b765b006b4b3b181fcdc75319f7f990164f` S: 85.0% of test time, 18 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/dialects/dialect.py:1640` | 208 | 61.795 | 21 | 56.7 | 0 |
| `k:sqlglot.parsers.postgres:PostgresParser.FUNCTIONS` | 237 | 19.833 | 30 | 0.4 | 0 |
| `k:sqlglot.parsers.hive:HiveParser.FUNCTIONS` | 267 | 19.036 | 9 | 0.1 | 0 |
| `k:sqlglot.parsers.spark2:Spark2Parser.FUNCTIONS` | 237 | 18.821 | 0 | 0.0 | 0 |
| `k:sqlglot.parsers.spark:SparkParser.FUNCTIONS` | 235 | 18.782 | 0 | 0.0 | 0 |

## b1 sqlglot `aa64321744bcb38828146b33ead1c0529dd64652` F: 70.5% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/qualify_columns.py:29` | 205 | 27.829 | 0 | 0.0 | 0 |
| `f:sqlglot/optimizer/qualify_columns.py:996` | 205 | 27.829 | 0 | 0.0 | 0 |
| `f:sqlglot/optimizer/qualify_columns.py:210` | 205 | 27.829 | 0 | 0.0 | 0 |

## b1 sqlglot `aa64321744bcb38828146b33ead1c0529dd64652` S: 70.5% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/qualify_columns.py:29` | 205 | 27.829 | 0 | 0.0 | 0 |
| `f:sqlglot/optimizer/qualify_columns.py:996` | 205 | 27.829 | 0 | 0.0 | 0 |
| `f:sqlglot/optimizer/qualify_columns.py:210` | 205 | 27.829 | 0 | 0.0 | 0 |

## b1 sqlglot `af9915fa4cc1f20fcae8b09058be5b96b2cbc8b0` F: 100.0% of test time, 56 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.expressions:ALL_FUNCTIONS` | 1253 | 84.12 | 5 | 0.0 | 0 |
| `k:sqlglot.parser:Parser.FUNCTIONS` | 1197 | 83.919 | 0 | 0.0 | 0 |
| `k:sqlglot.expressions:FUNCTION_BY_NAME` | 1195 | 83.903 | 0 | 0.0 | 0 |
| `k:sqlglot.parser:Parser.FUNCTION_PARSERS` | 1126 | 83.813 | 0 | 0.0 | 0 |
| `k:sqlglot.expressions:EXPR_CLASSES` | 1121 | 64.287 | 0 | 0.0 | 0 |

## b1 sqlglot `af9915fa4cc1f20fcae8b09058be5b96b2cbc8b0` S: 100.0% of test time, 52 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.expressions:ALL_FUNCTIONS` | 1253 | 84.12 | 5 | 0.0 | 0 |
| `k:sqlglot.parser:Parser.FUNCTIONS` | 1197 | 83.919 | 0 | 0.0 | 0 |
| `k:sqlglot.expressions:FUNCTION_BY_NAME` | 1195 | 83.903 | 0 | 0.0 | 0 |
| `k:sqlglot.parser:Parser.FUNCTION_PARSERS` | 1126 | 83.813 | 0 | 0.0 | 0 |
| `k:sqlglot.expressions:EXPR_CLASSES` | 1121 | 64.287 | 0 | 0.0 | 0 |

## b1 sqlglot `b12b50fc068730fd04f864a3757cd8d356afccfa` F: 72.2% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/qualify_tables.py:16` | 202 | 60.363 | 102 | 53.3 | 0 |
| `k:sqlglot.dialects.snowflake:Snowflake.DEFAULT_FUNCTIONS_COLUMN_NAMES` | 100 | 17.26 | 0 | 0.0 | 0 |

## b1 sqlglot `b12b50fc068730fd04f864a3757cd8d356afccfa` S: 72.2% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/qualify_tables.py:16` | 202 | 60.363 | 102 | 53.3 | 0 |
| `k:sqlglot.dialects.snowflake:Snowflake.DEFAULT_FUNCTIONS_COLUMN_NAMES` | 100 | 17.26 | 0 | 0.0 | 0 |

## b1 sqlglot `b65592b45831df5e7f13d418e50f24c4cea118f0` F: 99.3% of test time, 16 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.parser:Parser.RANGE_PARSERS` | 1071 | 89.661 | 437 | 67.4 | 0 |
| `k:sqlglot.dialects.postgres:Postgres.Tokenizer.KEYWORDS` | 252 | 20.38 | 0 | 0.0 | 0 |
| `k:sqlglot.dialects.postgres:Postgres.Tokenizer._KEYWORD_TRIE` | 252 | 20.38 | 0 | 0.0 | 0 |
| `k:sqlglot.parsers.postgres:PostgresParser.RANGE_PARSERS` | 227 | 20.17 | 0 | 0.0 | 0 |
| `k:sqlglot.parsers.snowflake:SnowflakeParser.RANGE_PARSERS` | 264 | 19.339 | 0 | 0.0 | 0 |

## b1 sqlglot `b65592b45831df5e7f13d418e50f24c4cea118f0` S: 99.3% of test time, 16 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.parser:Parser.RANGE_PARSERS` | 1071 | 89.661 | 437 | 67.4 | 0 |
| `k:sqlglot.dialects.postgres:Postgres.Tokenizer.KEYWORDS` | 252 | 20.38 | 0 | 0.0 | 0 |
| `k:sqlglot.dialects.postgres:Postgres.Tokenizer._KEYWORD_TRIE` | 252 | 20.38 | 0 | 0.0 | 0 |
| `k:sqlglot.parsers.postgres:PostgresParser.RANGE_PARSERS` | 227 | 20.17 | 0 | 0.0 | 0 |
| `k:sqlglot.parsers.snowflake:SnowflakeParser.RANGE_PARSERS` | 264 | 19.339 | 0 | 0.0 | 0 |

## b1 sqlglot `d5d436bc32030c019ca07e1dcb4a247f5b4a0f53` F: 90.0% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/generator.py:910` | 1121 | 57.312 | 148 | 4.8 | 0 |
| `f:sqlglot/generator.py:2045` | 952 | 54.434 | 0 | 0.0 | 0 |
| `f:sqlglot/dialects/dialect.py:260` | 174 | 33.371 | 18 | 0.1 | 0 |

## b1 sqlglot `d5d436bc32030c019ca07e1dcb4a247f5b4a0f53` S: 90.0% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/generator.py:910` | 1121 | 57.312 | 148 | 4.8 | 0 |
| `f:sqlglot/generator.py:2045` | 952 | 54.434 | 0 | 0.0 | 0 |
| `f:sqlglot/dialects/dialect.py:260` | 174 | 33.371 | 18 | 0.1 | 0 |

## b1 sqlglot `ee7567c86d9a418cc517f80194e6fc35e075be4a` F: 81.5% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/scope.py:136` | 450 | 42.534 | 0 | 0.0 | 0 |
| `f:sqlglot/optimizer/scope.py:179` | 450 | 42.534 | 0 | 0.0 | 0 |
| `f:sqlglot/optimizer/scope.py:443` | 424 | 40.956 | 0 | 0.0 | 0 |

## b1 sqlglot `ee7567c86d9a418cc517f80194e6fc35e075be4a` S: 81.5% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/optimizer/scope.py:136` | 450 | 42.534 | 0 | 0.0 | 0 |
| `f:sqlglot/optimizer/scope.py:179` | 450 | 42.534 | 0 | 0.0 | 0 |
| `f:sqlglot/optimizer/scope.py:443` | 424 | 40.956 | 0 | 0.0 | 0 |

## b1 sqlglot `f2b81bfb2d2cf5b14b01be5211e022b23b6bec19` F: 78.4% of test time, 38 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.dialects.mysql:EXPRESSION_METADATA` | 307 | 31.113 | 0 | 0.0 | 0 |
| `k:sqlglot.typing:EXPRESSION_METADATA` | 307 | 31.113 | 0 | 0.0 | 0 |
| `k:sqlglot.dialects.spark:EXPRESSION_METADATA` | 307 | 31.113 | 0 | 0.0 | 0 |
| `k:sqlglot.dialects.redshift:EXPRESSION_METADATA` | 307 | 31.113 | 0 | 0.0 | 0 |
| `k:sqlglot.dialects.presto:EXPRESSION_METADATA` | 307 | 31.113 | 0 | 0.0 | 0 |

## b1 sqlglot `f2b81bfb2d2cf5b14b01be5211e022b23b6bec19` S: 78.4% of test time, 38 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.dialects.mysql:EXPRESSION_METADATA` | 307 | 31.113 | 0 | 0.0 | 0 |
| `k:sqlglot.typing:EXPRESSION_METADATA` | 307 | 31.113 | 0 | 0.0 | 0 |
| `k:sqlglot.dialects.spark:EXPRESSION_METADATA` | 307 | 31.113 | 0 | 0.0 | 0 |
| `k:sqlglot.dialects.redshift:EXPRESSION_METADATA` | 307 | 31.113 | 0 | 0.0 | 0 |
| `k:sqlglot.dialects.presto:EXPRESSION_METADATA` | 307 | 31.113 | 0 | 0.0 | 0 |

## b1 sqlglot `f337c70ee42614bb3224fe8c54b7af5be286eb85` F: 89.6% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.expressions:EXPR_CLASSES` | 1114 | 62.458 | 823 | 55.7 | 0 |
| `k:sqlglot.dialects.snowflake:Snowflake.Tokenizer.KEYWORDS` | 302 | 23.556 | 7 | 0.0 | 0 |
| `k:sqlglot.parsers.snowflake:SnowflakeParser.STATEMENT_PARSERS` | 295 | 23.543 | 0 | 0.0 | 0 |
| `k:sqlglot.expressions.query:ListStage` | 102 | 0.983 | 0 | 0.0 | 0 |
| `k:sqlglot.expressions:ListStage` | 102 | 0.983 | 0 | 0.0 | 0 |

## b1 sqlglot `f337c70ee42614bb3224fe8c54b7af5be286eb85` S: 89.6% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlglot.expressions:EXPR_CLASSES` | 1114 | 62.458 | 823 | 55.7 | 0 |
| `k:sqlglot.dialects.snowflake:Snowflake.Tokenizer.KEYWORDS` | 302 | 23.556 | 7 | 0.0 | 0 |
| `k:sqlglot.parsers.snowflake:SnowflakeParser.STATEMENT_PARSERS` | 295 | 23.543 | 0 | 0.0 | 0 |

## b1 sqlglot `f5dd70bff7ebce048d6bdd3f782328104c6c119d` F: 99.0% of test time, 13 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/generator.py:4530` | 40 | 37.526 | 15 | 6.1 | 0 |
| `k:sqlglot.executor.env:ENV` | 57 | 36.528 | 0 | 0.0 | 0 |
| `k:sqlglot.executor.python:ENV` | 57 | 36.528 | 0 | 0.0 | 0 |
| `k:sqlglot.executor.context:ENV` | 57 | 36.528 | 0 | 0.0 | 0 |
| `k:sqlglot.generators.mysql:MySQLGenerator.TRANSFORMS` | 218 | 9.757 | 85 | 0.6 | 0 |

## b1 sqlglot `f5dd70bff7ebce048d6bdd3f782328104c6c119d` S: 98.9% of test time, 13 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sqlglot/generator.py:4530` | 40 | 37.526 | 15 | 6.1 | 0 |
| `k:sqlglot.executor.env:ENV` | 57 | 36.528 | 0 | 0.0 | 0 |
| `k:sqlglot.executor.python:ENV` | 57 | 36.528 | 0 | 0.0 | 0 |
| `k:sqlglot.executor.context:ENV` | 57 | 36.528 | 0 | 0.0 | 0 |
| `k:sqlglot.generators.mysql:MySQLGenerator.TRANSFORMS` | 218 | 9.757 | 85 | 0.7 | 1 |

## b1 loguru `11cc211966bbdd8c8a98b541c5ed841574753c6d` F: 70.1% of test time, 0 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|

## b1 loguru `258326b747761a5c2430161b9f52b04bd7644014` F: 97.6% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_datetime.py:144` | 927 | 66.018 | 769 | 80.7 | 0 |

## b1 loguru `258326b747761a5c2430161b9f52b04bd7644014` S: 97.6% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_datetime.py:144` | 927 | 66.018 | 927 | 84.1 | 0 |

## b1 loguru `2e789f7a4bc8deb3e2e5e16cdc877dd31f83e0d4` F: 52.4% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_string_parsers.py:35` | 98 | 30.933 | 19 | 0.2 | 0 |
| `f:loguru/_string_parsers.py:57` | 92 | 30.838 | 13 | 0.1 | 0 |
| `f:loguru/_string_parsers.py:94` | 58 | 0.541 | 0 | 0.0 | 0 |
| `f:loguru/_string_parsers.py:106` | 48 | 0.427 | 0 | 0.0 | 0 |
| `f:loguru/_string_parsers.py:158` | 48 | 0.427 | 0 | 0.0 | 0 |

## b1 loguru `2e789f7a4bc8deb3e2e5e16cdc877dd31f83e0d4` S: 52.4% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_string_parsers.py:35` | 98 | 30.933 | 19 | 0.2 | 0 |
| `f:loguru/_string_parsers.py:57` | 92 | 30.838 | 13 | 0.1 | 0 |
| `f:loguru/_string_parsers.py:94` | 58 | 0.541 | 0 | 0.0 | 0 |
| `f:loguru/_string_parsers.py:106` | 48 | 0.427 | 0 | 0.0 | 0 |
| `f:loguru/_string_parsers.py:158` | 48 | 0.427 | 0 | 0.0 | 0 |

## b1 loguru `620772ad0209f8b369620f668c1550cd37f845a7` F: 94.1% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_logger.py:1516` | 1011 | 62.821 | 982 | 81.6 | 0 |
| `f:loguru/_string_parsers.py:158` | 48 | 0.251 | 19 | 0.0 | 0 |
| `f:loguru/_defaults.py:4` | 14 | 0.001 | 14 | 0.0 | 0 |

## b1 loguru `620772ad0209f8b369620f668c1550cd37f845a7` S: 94.1% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_logger.py:1516` | 1011 | 62.821 | 982 | 81.7 | 2 |
| `f:loguru/_string_parsers.py:158` | 48 | 0.251 | 19 | 0.0 | 0 |
| `f:loguru/_defaults.py:4` | 14 | 0.001 | 14 | 0.0 | 0 |

## b1 loguru `6219f2ffea51840ae859e002fed27b5b420e2f79` F: 97.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_logger.py:2017` | 947 | 66.191 | 909 | 81.1 | 0 |
| `f:loguru/_colorizer.py:389` | 38 | 0.136 | 0 | 0.0 | 0 |

## b1 loguru `6219f2ffea51840ae859e002fed27b5b420e2f79` S: 97.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_logger.py:2017` | 947 | 66.191 | 909 | 81.9 | 4 |
| `f:loguru/_colorizer.py:389` | 38 | 0.136 | 0 | 0.0 | 0 |

## b1 loguru `7608a014df0fa5c3322dec032345482aa5305a56` F: 100.0% of test time, 0 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|

## b1 loguru `940b7cfea0be455a3f060aaccd216871b41becd0` F: 51.5% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:loguru._better_exceptions:SyntaxHighlighter._punctation` | 60 | 0.318 | 60 | 0.5 | 0 |

## b1 loguru `a068c14ba6a5cdfb239b60e89e72262494ff653f` F: 100.0% of test time, 0 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|

## b1 loguru `ab33cc0101129721cd024b8a63c4059cbc8844d1` F: 97.4% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_logger.py:1930` | 915 | 65.924 | 897 | 81.4 | 0 |

## b1 loguru `ab33cc0101129721cd024b8a63c4059cbc8844d1` S: 97.4% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_logger.py:1930` | 915 | 65.924 | 915 | 83.0 | 0 |

## b1 loguru `b64e1d537ffb367e419eaab784920f7d1a809409` F: 59.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_file_sink.py:309` | 328 | 34.536 | 325 | 4.3 | 0 |

## b1 loguru `b64e1d537ffb367e419eaab784920f7d1a809409` S: 59.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:loguru/_file_sink.py:309` | 328 | 34.536 | 325 | 46.1 | 0 |

## b1 loguru `f3830e1cc6e288ddb0b14539d40d00ca1fdeb417` F: 100.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:loguru:logger` | 1568 | 84.471 | 44 | 0.0 | 0 |
| `k:loguru._defaults:LOGURU_FORMAT` | 1524 | 78.279 | 0 | 0.0 | 0 |

## b1 loguru `f3830e1cc6e288ddb0b14539d40d00ca1fdeb417` S: 100.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:loguru:logger` | 1568 | 84.471 | 44 | 0.0 | 0 |
| `k:loguru._defaults:LOGURU_FORMAT` | 1524 | 78.279 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-4330` R: 99.7% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1079 | 35.77 | 1 | 0.3 | 0 |
| `k:pylint.checkers.spelling:WordsWithDigitsFilter` | 1067 | 35.563 | 0 | 0.0 | 0 |
| `k:pylint.checkers.spelling:ForwardSlashChunker` | 1067 | 35.563 | 0 | 0.0 | 0 |
| `k:pylint.checkers.spelling:SpellingChecker.options` | 576 | 33.813 | 11 | 0.5 | 0 |
| `f:pylint/checkers/spelling.py:286` | 493 | 28.425 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-4339` R: 99.3% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1112 | 26.792 | 1044 | 70.8 | 0 |
| `f:pylint/lint/run.py:74` | 68 | 4.397 | 0 | 0.0 | 0 |
| `k:pylint.lint.run:Run.cb_set_output` | 68 | 4.397 | 0 | 0.0 | 0 |
| `f:pylint/lint/run.py:407` | 9 | 0.192 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-4421` R: 99.4% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1123 | 36.695 | 1121 | 81.6 | 0 |
| `k:pylint.__pkginfo__:get_numversion_from_version` | 11 | 0.001 | 0 | 0.0 | 0 |
| `f:pylint/__pkginfo__.py:13` | 11 | 0.001 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-4492` R: 99.8% of test time, 23 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1171 | 71.564 | 466 | 1.0 | 0 |
| `k:pylint.lint.pylinter:PyLinter._load_reporters` | 692 | 70.688 | 0 | 0.0 | 0 |
| `f:pylint/lint/pylinter.py:457` | 662 | 70.618 | 0 | 0.0 | 0 |
| `f:pylint/lint/pylinter.py:587` | 662 | 70.618 | 0 | 0.0 | 0 |
| `k:pylint.lint.pylinter:PyLinter._load_reporter_by_name` | 662 | 70.618 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-4516` R: 99.7% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1173 | 45.638 | 498 | 1.4 | 0 |
| `f:pylint/lint/pylinter.py:164` | 664 | 44.642 | 10 | 0.4 | 0 |
| `f:pylint/lint/expand_modules.py:32` | 591 | 42.149 | 0 | 0.0 | 0 |
| `f:pylint/lint/expand_modules.py:40` | 589 | 42.149 | 0 | 0.0 | 0 |
| `k:pylint.lint.expand_modules:_is_in_ignore_list_re` | 591 | 42.149 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-4551` R: 99.6% of test time, 14 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1194 | 50.102 | 1190 | 84.8 | 0 |
| `k:pylint.pyreverse.utils:get_annotation` | 35 | 0.061 | 0 | 0.0 | 0 |
| `k:pylint.pyreverse.utils:infer_node` | 35 | 0.061 | 0 | 0.0 | 0 |
| `k:pylint.pyreverse.utils:astroid` | 27 | 0.053 | 0 | 0.0 | 0 |
| `f:pylint/pyreverse/inspector.py:192` | 15 | 0.038 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-4604` R: 99.4% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1198 | 43.822 | 944 | 48.1 | 0 |
| `f:pylint/checkers/variables.py:1823` | 238 | 16.433 | 0 | 0.0 | 0 |
| `k:pylint.constants:IS_PYPY` | 21 | 0.021 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-4661` R: 99.8% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1230 | 38.501 | 1115 | 72.0 | 0 |
| `k:pylint.config:PYLINT_HOME` | 141 | 6.077 | 0 | 0.0 | 0 |
| `k:pylint.config:appdirs` | 93 | 5.807 | 0 | 0.0 | 0 |
| `k:pylint.config:old_home` | 51 | 0.344 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-4669` R: 75.9% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/similar.py:193` | 563 | 25.772 | 563 | 63.2 | 1 |

## b1b pylint-dev__pylint `pylint-dev__pylint-4858` R: 99.6% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1276 | 68.601 | 707 | 19.9 | 0 |
| `f:pylint/checkers/similar.py:558` | 569 | 52.051 | 1 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5136` R: 100.0% of test time, 28 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:PyLinter.disable` | 1338 | 44.8 | 0 | 0.0 | 0 |
| `k:pylint.lint.pylinter:PyLinter.enable` | 1338 | 44.8 | 0 | 0.0 | 0 |
| `k:pylint.lint.pylinter:MANAGER` | 1109 | 43.122 | 0 | 0.0 | 0 |
| `k:pylint.typing:ManagedMessage._make.__doc__` | 711 | 41.287 | 0 | 0.0 | 0 |
| `k:pylint.typing:ManagedMessage.__new__.__doc__` | 711 | 41.287 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5175` R: 99.4% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1120 | 49.311 | 885 | 76.6 | 0 |
| `k:pylint.extensions._check_docs_utils:SphinxDocstring.re_param_raw` | 232 | 0.269 | 0 | 0.0 | 0 |
| `f:pylint/extensions/docparams.py:475` | 127 | 0.191 | 0 | 0.0 | 0 |
| `k:pylint.extensions._check_docs_utils:GoogleDocstring.re_param_line` | 93 | 0.155 | 0 | 0.0 | 0 |
| `k:pylint.extensions._check_docs_utils:NumpyDocstring.re_param_line` | 49 | 0.109 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5201` R: 99.7% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1133 | 45.592 | 0 | 0.0 | 0 |
| `k:pylint.lint.pylinter:get_global_option` | 1132 | 45.259 | 0 | 0.0 | 0 |
| `k:pylint.config.option:_regexp_paths_csv_validator` | 1034 | 44.688 | 0 | 0.0 | 0 |
| `k:pylint.config.option:VALIDATORS` | 1034 | 44.688 | 0 | 0.0 | 0 |
| `f:pylint/utils/utils.py:249` | 832 | 44.556 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5231` R: 99.4% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1152 | 48.545 | 1100 | 83.8 | 0 |
| `k:pylint.extensions._check_docs_utils:NumpyDocstring.match_param_docs` | 49 | 0.073 | 0 | 0.0 | 0 |
| `k:pylint.extensions._check_docs_utils:NumpyDocstring.re_param_line` | 49 | 0.073 | 0 | 0.0 | 0 |
| `f:pylint/extensions/_check_docs_utils.py:774` | 36 | 0.049 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5446` R: 93.9% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/similar.py:373` | 719 | 46.377 | 719 | 83.3 | 4 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5595` R: 99.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 932 | 58.603 | 128 | 0.4 | 0 |
| `f:pylint/lint/pylinter.py:221` | 799 | 54.488 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5613` R: 99.7% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 933 | 45.76 | 926 | 82.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5730` R: 99.8% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1135 | 62.364 | 1131 | 91.1 | 0 |
| `f:pylint/lint/run.py:456` | 1 | 0.024 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5743` R: 97.2% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/lint/pylinter.py:1215` | 795 | 42.323 | 790 | 84.2 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5839` R: 99.6% of test time, 8 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1127 | 61.15 | 253 | 0.3 | 0 |
| `k:pylint.checkers:__doc__` | 882 | 57.087 | 14 | 0.1 | 0 |
| `k:pylint.constants:DeletedMessage._replace.__doc__` | 854 | 57.053 | 0 | 0.0 | 0 |
| `k:pylint.constants:DeletedMessage.__doc__` | 854 | 57.053 | 0 | 0.0 | 0 |
| `k:pylint.constants:DeletedMessage._make.__doc__` | 854 | 57.053 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5859` R: 91.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/misc.py:119` | 756 | 58.303 | 756 | 79.3 | 1 |

## b1b pylint-dev__pylint `pylint-dev__pylint-5951` R: 99.7% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.pyreverse.main:OPTIONS` | 1121 | 55.612 | 0 | 0.0 | 0 |
| `k:pylint.pyreverse.main:DIRECTLY_SUPPORTED_FORMATS` | 1121 | 55.612 | 0 | 0.0 | 0 |
| `k:pylint.lint.pylinter:MANAGER` | 1146 | 53.997 | 48 | 0.1 | 0 |
| `k:pylint.pyreverse.utils:subprocess` | 3 | 0.004 | 0 | 0.0 | 0 |
| `f:pylint/pyreverse/utils.py:287` | 3 | 0.004 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-6059` R: 99.4% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1173 | 63.636 | 281 | 0.4 | 0 |
| `k:pylint.checkers.base_checker:BaseChecker.__hash__` | 887 | 59.787 | 0 | 0.0 | 0 |
| `f:pylint/checkers/base_checker.py:70` | 877 | 59.267 | 0 | 0.0 | 0 |
| `k:pylint.checkers.base_checker:BaseChecker.__eq__` | 545 | 31.923 | 0 | 0.0 | 0 |
| `f:pylint/checkers/base_checker.py:66` | 3 | 0.42 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-6196` R: 99.5% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1217 | 71.248 | 392 | 6.2 | 0 |
| `k:pylint.checkers.utils:only_required_for_messages` | 825 | 58.676 | 0 | 0.0 | 0 |
| `f:pylint/checkers/utils.py:430` | 28 | 1.933 | 0 | 0.0 | 0 |
| `f:pylint/checkers/utils.py:448` | 26 | 1.932 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-6357` R: 100.0% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1538 | 68.072 | 774 | 12.9 | 0 |
| `f:pylint/checkers/similar.py:666` | 759 | 49.965 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:359` | 759 | 49.965 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:557` | 759 | 49.965 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-6358` R: 100.0% of test time, 8 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1538 | 69.965 | 650 | 4.0 | 0 |
| `k:pylint.checkers.similar:argparse` | 872 | 63.811 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:338` | 872 | 63.811 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:794` | 857 | 63.788 | 0 | 0.0 | 0 |
| `k:pylint.checkers.similar:SimilarChecker.set_option` | 836 | 63.29 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-6506` R: 88.2% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/config/config_initialization.py:20` | 819 | 71.406 | 819 | 77.8 | 2 |

## b1b pylint-dev__pylint `pylint-dev__pylint-6528` R: 100.0% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1579 | 114.229 | 687 | 4.2 | 0 |
| `k:pylint.lint.pylinter:PyLinter._discover_files` | 882 | 101.975 | 0 | 0.0 | 0 |
| `k:pylint.lint.expand_modules:_is_ignored_file` | 842 | 101.618 | 0 | 0.0 | 0 |
| `k:pylint.lint.pylinter:_is_ignored_file` | 838 | 101.616 | 0 | 0.0 | 0 |
| `f:pylint/lint/expand_modules.py:63` | 841 | 101.579 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-6556` R: 96.5% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/lint/pylinter.py:909` | 813 | 63.781 | 205 | 16.3 | 0 |
| `f:pylint/utils/file_state.py:127` | 612 | 53.901 | 0 | 0.0 | 0 |
| `f:pylint/utils/file_state.py:208` | 612 | 53.901 | 0 | 0.0 | 0 |
| `f:pylint/utils/file_state.py:91` | 612 | 53.901 | 0 | 0.0 | 0 |
| `f:pylint/utils/file_state.py:73` | 1 | 0.0 | 1 | 0.0 | 1 |

## b1b pylint-dev__pylint `pylint-dev__pylint-8898` R: 98.1% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.utils.utils:_check_regexp_csv` | 1160 | 74.911 | 0 | 0.0 | 0 |
| `f:pylint/utils/utils.py:257` | 1137 | 73.502 | 0 | 0.0 | 0 |
| `f:pylint/config/argument.py:114` | 1137 | 73.502 | 0 | 0.0 | 0 |
| `k:pylint.utils.utils:deque` | 1137 | 73.502 | 0 | 0.0 | 0 |
| `k:pylint.utils:__all__` | 1028 | 70.569 | 0 | 0.0 | 0 |

## b1b pylint-dev__pylint `pylint-dev__pylint-8929` R: 99.5% of test time, 25 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.reporters.json_reporter:JSON2Reporter` | 1219 | 83.024 | 0 | 0.0 | 0 |
| `f:pylint/lint/base_options.py:37` | 1440 | 75.695 | 252 | 0.2 | 0 |
| `k:pylint.reporters:__all__` | 1030 | 70.332 | 0 | 0.0 | 0 |
| `f:pylint/reporters/json_reporter.py:199` | 231 | 21.954 | 0 | 0.0 | 0 |
| `k:pylint.reporters.json_reporter:JSON2Reporter.name` | 143 | 16.538 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-4339::test/20250131_amazon-q-developer-ag` A: 99.8% of test time, 12 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1110 | 24.146 | 491 | 1.5 | 0 |
| `f:pylint/lint/pylinter.py:156` | 630 | 23.51 | 1 | 0.0 | 0 |
| `f:pylint/reporters/base_reporter.py:28` | 590 | 22.748 | 0 | 0.0 | 0 |
| `f:pylint/reporters/base_reporter.py:16` | 590 | 22.748 | 0 | 0.0 | 0 |
| `k:pylint.reporters.base_reporter:BaseReporter.close` | 579 | 22.229 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-4339::test/20250227_sweagent-claude-3-7-2` A: 99.8% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1110 | 24.146 | 491 | 1.5 | 0 |
| `f:pylint/lint/pylinter.py:543` | 630 | 23.51 | 1 | 0.0 | 0 |
| `f:pylint/reporters/base_reporter.py:16` | 590 | 22.748 | 2 | 0.0 | 0 |
| `k:pylint.reporters.base_reporter:BaseReporter.close` | 579 | 22.229 | 0 | 0.0 | 0 |
| `f:pylint/lint/run.py:74` | 68 | 3.945 | 1 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-4339::test/20251219_sonar-foundation-agen` A: 99.8% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1110 | 24.146 | 492 | 1.6 | 0 |
| `f:pylint/lint/pylinter.py:156` | 630 | 23.51 | 12 | 0.5 | 0 |
| `f:pylint/lint/run.py:74` | 68 | 3.945 | 1 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-4492::test/20240620_sweagent_claude3.5son` A: 99.8% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1168 | 24.899 | 509 | 1.7 | 0 |
| `f:pylint/lint/pylinter.py:449` | 670 | 24.55 | 12 | 0.5 | 0 |
| `k:pylint.lint.pylinter:PyLinter.load_default_plugins` | 106 | 5.102 | 2 | 0.0 | 0 |
| `f:pylint/lint/run.py:74` | 91 | 5.074 | 0 | 0.0 | 0 |
| `f:pylint/lint/pylinter.py:499` | 90 | 4.863 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-4492::test/20240728_sweagent_gpt4o` A: 99.8% of test time, 8 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1168 | 24.899 | 498 | 1.4 | 0 |
| `f:pylint/lint/pylinter.py:555` | 670 | 24.55 | 0 | 0.0 | 0 |
| `f:pylint/lint/pylinter.py:550` | 668 | 24.311 | 0 | 0.0 | 0 |
| `f:pylint/lint/pylinter.py:1028` | 624 | 23.609 | 0 | 0.0 | 0 |
| `f:pylint/lint/pylinter.py:530` | 92 | 4.863 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-4669::test/20240820_honeycomb` A: 99.4% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1203 | 31.963 | 624 | 21.2 | 0 |
| `f:pylint/checkers/similar.py:67` | 564 | 24.928 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:193` | 564 | 24.928 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:445` | 550 | 24.919 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:93` | 537 | 21.574 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-4669::test/20241121_autocoderover-v2.0-cl` A: 76.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/similar.py:193` | 564 | 24.928 | 564 | 62.8 | 1 |

## b3 pylint-dev__pylint `pylint-dev__pylint-4970::verified/20240820_honeycomb` A: 99.6% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1095 | 28.05 | 458 | 6.1 | 0 |
| `f:pylint/checkers/similar.py:356` | 631 | 26.552 | 8 | 0.3 | 0 |
| `f:pylint/checkers/similar.py:530` | 581 | 25.108 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:395` | 581 | 25.108 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:831` | 566 | 25.093 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-4970::verified/20250627_agentless_MCTS-Re` A: 99.4% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1095 | 28.05 | 1080 | 94.5 | 0 |
| `f:pylint/checkers/similar.py:391` | 15 | 0.015 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-5136::test/20250131_amazon-q-developer-ag` A: 100.0% of test time, 22 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:PyLinter.enable` | 1338 | 34.906 | 0 | 0.0 | 0 |
| `k:pylint.lint.pylinter:PyLinter.disable` | 1338 | 34.906 | 0 | 0.0 | 0 |
| `k:pylint.lint.pylinter:MANAGER` | 1109 | 33.44 | 0 | 0.0 | 0 |
| `k:pylint.lint.pylinter:PyLinter._set_msg_status` | 690 | 32.583 | 0 | 0.0 | 0 |
| `k:pylint.lint.pylinter:PyLinter._register_by_id_managed_msg` | 690 | 32.583 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-5175::test/20241103_OpenHands-CodeAct-2.1` A: 99.2% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1120 | 36.82 | 1024 | 85.9 | 0 |
| `k:pylint.extensions._check_docs_utils:GoogleDocstring.re_param_line` | 93 | 0.11 | 0 | 0.0 | 0 |
| `f:pylint/extensions/_check_docs_utils.py:637` | 82 | 0.088 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-5175::test/20250227_sweagent-claude-3-7-2` A: 99.2% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1120 | 36.82 | 1068 | 86.0 | 0 |
| `k:pylint.extensions._check_docs_utils:NumpyDocstring.re_param_line` | 49 | 0.067 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-5231::test/20240620_sweagent_claude3.5son` A: 99.4% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1152 | 37.235 | 1024 | 84.8 | 0 |
| `f:pylint/extensions/_check_docs_utils.py:637` | 82 | 0.087 | 0 | 0.0 | 0 |
| `k:pylint.extensions._check_docs_utils:NumpyDocstring._parse_section` | 81 | 0.083 | 0 | 0.0 | 0 |
| `k:pylint.extensions._check_docs_utils:NumpyDocstring.re_param_line` | 49 | 0.067 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-5231::test/20240820_honeycomb` A: 99.4% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1152 | 37.235 | 965 | 84.7 | 0 |
| `f:pylint/extensions/_check_docs_utils.py:680` | 139 | 0.12 | 0 | 0.0 | 0 |
| `f:pylint/extensions/_check_docs_utils.py:637` | 82 | 0.087 | 0 | 0.0 | 0 |
| `k:pylint.extensions._check_docs_utils:NumpyDocstring.match_param_docs` | 49 | 0.067 | 0 | 0.0 | 0 |
| `f:pylint/extensions/_check_docs_utils.py:373` | 38 | 0.036 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-5231::test/20241103_OpenHands-CodeAct-2.1` A: 99.4% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1152 | 37.235 | 1056 | 84.9 | 0 |
| `f:pylint/extensions/_check_docs_utils.py:637` | 82 | 0.087 | 0 | 0.0 | 0 |
| `k:pylint.extensions._check_docs_utils:NumpyDocstring.re_param_line` | 49 | 0.067 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-5231::test/20250131_amazon-q-developer-ag` A: 99.4% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.lint.pylinter:MANAGER` | 1152 | 37.235 | 1100 | 85.0 | 0 |
| `k:pylint.extensions._check_docs_utils:NumpyDocstring.re_param_line` | 49 | 0.067 | 0 | 0.0 | 0 |

## b3 pylint-dev__pylint `pylint-dev__pylint-6358::test/20240728_sweagent_gpt4o` A: 87.8% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/similar.py:652` | 761 | 37.991 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:549` | 761 | 37.991 | 0 | 0.0 | 0 |
| `f:pylint/checkers/similar.py:902` | 17 | 0.021 | 2 | 0.0 | 1 |

## b3 pylint-dev__pylint `pylint-dev__pylint-6556::test/20250227_sweagent-claude-3-7-2` A: 98.8% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/lint/message_state_handler.py:263` | 913 | 56.346 | 1 | 0.0 | 0 |
| `f:pylint/lint/message_state_handler.py:299` | 912 | 56.343 | 0 | 0.0 | 0 |
| `f:pylint/lint/pylinter.py:1131` | 827 | 54.335 | 0 | 0.0 | 0 |
| `f:pylint/lint/pylinter.py:1035` | 827 | 54.335 | 0 | 0.0 | 0 |
| `f:pylint/lint/message_state_handler.py:328` | 815 | 48.241 | 2 | 0.0 | 0 |

## b1b pytest-dev__pytest `pytest-dev__pytest-11143` R: 93.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:src/_pytest/assertion/rewrite.py:660` | 1628 | 75.755 | 1612 | 64.6 | 1 |

## b3 pytest-dev__pytest `pytest-dev__pytest-11148::lite/20241016_IBM-SWE-1.0` A: 100.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:_pytest.config:import_path` | 3415 | 143.224 | 3216 | 67.5 | 0 |

## b1b pallets__flask `pallets__flask-4045` R: 75.5% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:src/flask/blueprints.py:357` | 11 | 0.018 | 0 | 0.0 | 0 |
| `f:src/flask/blueprints.py:171` | 11 | 0.018 | 0 | 0.0 | 0 |

## b1b pallets__flask `pallets__flask-4074` R: 69.8% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:src/flask/blueprints.py:269` | 11 | 0.012 | 0 | 0.0 | 0 |
| `f:src/flask/blueprints.py:32` | 11 | 0.012 | 0 | 0.0 | 0 |
| `f:src/flask/blueprints.py:78` | 11 | 0.012 | 0 | 0.0 | 0 |
| `k:flask.helpers:_split_blueprint_path` | 1 | 0.0 | 0 | 0.0 | 0 |
| `k:flask.app:_split_blueprint_path` | 1 | 0.0 | 0 | 0.0 | 0 |

## b1b pallets__flask `pallets__flask-4160` R: 71.8% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:src/flask/json/__init__.py:43` | 5 | 0.001 | 0 | 0.0 | 0 |
| `k:flask.json:decimal` | 5 | 0.001 | 0 | 0.0 | 0 |

## b1b pallets__flask `pallets__flask-4169` R: 73.6% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:src/flask/cli.py:337` | 1 | 0.001 | 0 | 0.0 | 0 |
| `f:src/flask/cli.py:345` | 1 | 0.001 | 0 | 0.0 | 0 |
| `f:src/flask/cli.py:325` | 1 | 0.001 | 0 | 0.0 | 0 |
| `f:src/flask/cli.py:311` | 1 | 0.001 | 0 | 0.0 | 0 |

## b1b pallets__flask `pallets__flask-4575` R: 77.0% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:flask.app:Flask.redirect` | 66 | 0.029 | 0 | 0.0 | 0 |
| `k:flask.helpers:redirect` | 66 | 0.029 | 0 | 0.0 | 0 |
| `k:flask.helpers:_wz_redirect` | 1 | 0.0 | 0 | 0.0 | 0 |
| `f:src/flask/helpers.py:345` | 1 | 0.0 | 0 | 0.0 | 0 |
| `k:flask.app:_wz_redirect` | 1 | 0.0 | 0 | 0.0 | 0 |

## b1b pallets__flask `pallets__flask-4642` R: 99.1% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:flask.cli:cli` | 175 | 0.255 | 96 | 27.7 | 0 |
| `k:flask.cli:FlaskGroup.make_context` | 55 | 0.043 | 0 | 0.0 | 0 |
| `f:src/flask/cli.py:556` | 11 | 0.026 | 0 | 0.0 | 0 |
| `f:src/flask/cli.py:468` | 9 | 0.024 | 0 | 0.0 | 0 |
| `f:src/flask/cli.py:271` | 1 | 0.0 | 0 | 0.0 | 0 |

## b1b pallets__flask `pallets__flask-4935` R: 75.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:src/flask/blueprints.py:350` | 13 | 0.012 | 13 | 0.6 | 0 |

## b1b pallets__flask `pallets__flask-4992` R: 65.6% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:src/flask/config.py:232` | 3 | 0.003 | 3 | 1.0 | 1 |

## b1b pallets__flask `pallets__flask-5014` R: 62.9% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:src/flask/blueprints.py:172` | 13 | 0.05 | 13 | 16.3 | 0 |

## b1b pallets__flask `pallets__flask-5063` R: 99.5% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:flask.cli:cli` | 172 | 0.349 | 133 | 50.5 | 0 |
| `k:flask.cli:routes_command` | 11 | 0.024 | 0 | 0.0 | 0 |
| `k:flask.cli:itemgetter` | 6 | 0.013 | 0 | 0.0 | 0 |
| `f:src/flask/cli.py:988` | 6 | 0.013 | 0 | 0.0 | 0 |

## b1 dask `0194ef495f500af130426f5cc547ce79008e3f89` F: 100.0% of test time, 42 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:dask.blockwise:_blockwise_unpack_collections_task_spec` | 17092 | 763.584 | 0 | 0.0 | 0 |
| `k:dask.array.blockwise:_blockwise_unpack_collections_task_spec` | 17092 | 763.584 | 0 | 0.0 | 0 |
| `k:dask.delayed:_fuse_delayed` | 12150 | 736.11 | 0 | 0.0 | 0 |
| `k:dask.delayed:unique` | 11869 | 720.981 | 0 | 0.0 | 0 |
| `k:dask.array._array_expr._blockwise:_blockwise_unpack_collections_task_spec` | 7708 | 510.713 | 0 | 0.0 | 0 |

## b1 dask `0194ef495f500af130426f5cc547ce79008e3f89` S: 100.0% of test time, 40 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:dask.blockwise:_blockwise_unpack_collections_task_spec` | 17092 | 763.584 | 0 | 0.0 | 0 |
| `k:dask.array.blockwise:_blockwise_unpack_collections_task_spec` | 17092 | 763.584 | 0 | 0.0 | 0 |
| `k:dask.delayed:_fuse_delayed` | 12150 | 736.11 | 0 | 0.0 | 0 |
| `k:dask.delayed:unique` | 11869 | 720.981 | 0 | 0.0 | 0 |
| `k:dask.array._array_expr._blockwise:_blockwise_unpack_collections_task_spec` | 7708 | 510.713 | 0 | 0.0 | 0 |

## b1 dask `02a9e85487286063ea098590439709cf4ee59e6d` F: 97.0% of test time, 21 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:dask._task_spec:NestedContainer.__class__` | 11878 | 768.132 | 0 | 0.0 | 0 |
| `k:dask._task_spec:NestedContainer.__mro__` | 11863 | 768.128 | 0 | 0.0 | 0 |
| `k:dask._task_spec:NestedContainer.__iter__` | 11804 | 766.37 | 0 | 0.0 | 0 |
| `k:dask._task_spec:List.__class__` | 11922 | 764.955 | 0 | 0.0 | 0 |
| `k:dask._task_spec:List.__mro__` | 11852 | 764.935 | 0 | 0.0 | 0 |

## b1 dask `02a9e85487286063ea098590439709cf4ee59e6d` S: 96.8% of test time, 21 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:dask._task_spec:NestedContainer.__class__` | 11878 | 768.132 | 0 | 0.0 | 0 |
| `k:dask._task_spec:NestedContainer.__mro__` | 11863 | 768.128 | 0 | 0.0 | 0 |
| `k:dask._task_spec:NestedContainer.__iter__` | 11804 | 766.37 | 0 | 0.0 | 0 |
| `k:dask._task_spec:List.__class__` | 11922 | 764.955 | 0 | 0.0 | 0 |
| `k:dask._task_spec:List.__mro__` | 11852 | 764.935 | 0 | 0.0 | 0 |

## b1 dask `3a810721c0d6bba760cbf472f9ae907e809de92c` F: 70.8% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:dask/dataframe/dask_expr/io/io.py:94` | 7550 | 400.248 | 2669 | 14.5 | 0 |
| `f:dask/dataframe/dask_expr/_repartition.py:177` | 4869 | 305.67 | 13 | 0.4 | 0 |
| `f:dask/dataframe/dask_expr/io/io.py:140` | 48 | 4.021 | 0 | 0.0 | 0 |
| `k:dask.dataframe.dask_expr.io.io:FusedIO._fusion_buckets` | 48 | 4.021 | 0 | 0.0 | 0 |

## b1 dask `3a810721c0d6bba760cbf472f9ae907e809de92c` S: 70.3% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:dask/dataframe/dask_expr/io/io.py:94` | 7550 | 400.248 | 2669 | 14.6 | 0 |
| `f:dask/dataframe/dask_expr/_repartition.py:177` | 4869 | 305.67 | 13 | 0.4 | 0 |
| `f:dask/dataframe/dask_expr/io/io.py:140` | 48 | 4.021 | 0 | 0.0 | 0 |
| `k:dask.dataframe.dask_expr.io.io:FusedIO._fusion_buckets` | 48 | 4.021 | 0 | 0.0 | 0 |

## b1 dask `4914f2f58df72dbaf1036ee2c69b6372bc60f3d1` F: 97.5% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:dask._expr:Expr.__dask_keys__` | 14257 | 708.454 | 14249 | 90.5 | 0 |

## b1 dask `4914f2f58df72dbaf1036ee2c69b6372bc60f3d1` S: 97.5% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:dask._expr:Expr.__dask_keys__` | 14257 | 708.454 | 14249 | 90.5 | 0 |

## b1 dask `7751beb21807fa7f206079b8f69bf887ec16a199` F: 100.0% of test time, 8 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:dask.dataframe.utils:__annotations__` | 17120 | 692.822 | 7222 | 27.4 | 0 |
| `f:dask/dataframe/backends.py:189` | 9663 | 458.308 | 0 | 0.0 | 0 |
| `f:dask/dataframe/backends.py:568` | 6120 | 422.444 | 0 | 0.0 | 0 |
| `f:dask/dataframe/io/parquet/arrow.py:639` | 233 | 20.793 | 0 | 0.0 | 0 |
| `k:dask.dataframe._compat:PYARROW_GE_2101` | 247 | 17.09 | 0 | 0.0 | 0 |

## b1 dask `7751beb21807fa7f206079b8f69bf887ec16a199` S: 100.0% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:dask.dataframe.utils:__annotations__` | 17120 | 692.822 | 7280 | 27.9 | 0 |
| `f:dask/dataframe/backends.py:189` | 9663 | 458.308 | 0 | 0.0 | 0 |
| `f:dask/dataframe/backends.py:568` | 6120 | 422.444 | 0 | 0.0 | 0 |
| `f:dask/dataframe/io/parquet/arrow.py:639` | 233 | 20.793 | 0 | 0.0 | 0 |
| `f:dask/tokenize.py:372` | 31 | 11.847 | 0 | 0.0 | 0 |

## b1 dask `8639b6e7edbb75f92218e35a8b4292a0b2485b0c` F: 69.9% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:dask/_expr.py:837` | 9988 | 508.912 | 9988 | 62.8 | 0 |

## b1 dask `8639b6e7edbb75f92218e35a8b4292a0b2485b0c` S: 69.9% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:dask/_expr.py:837` | 9988 | 508.912 | 9988 | 62.8 | 0 |

## b1 dask `9f2d9046a29cfa6ff7a20c263d64b26dc5b8d381` F: 76.3% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:dask/dataframe/backends.py:190` | 9663 | 617.476 | 9653 | 62.5 | 0 |
| `f:dask/dataframe/backends.py:240` | 15 | 5.471 | 5 | 0.1 | 0 |

## b1 dask `9f2d9046a29cfa6ff7a20c263d64b26dc5b8d381` S: 75.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:dask/dataframe/backends.py:190` | 9663 | 617.476 | 9653 | 65.3 | 0 |
| `f:dask/dataframe/backends.py:240` | 15 | 5.471 | 5 | 0.1 | 0 |

## b1 dask `ef66102072b52c4650221bdec22fc2b764fd83c6` F: 100.0% of test time, 116 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:dask.array._array_expr:isnan` | 17090 | 690.795 | 0 | 0.0 | 0 |
| `k:dask.array._array_expr:add` | 17090 | 690.795 | 0 | 0.0 | 0 |
| `k:dask.array._array_expr:mod` | 17090 | 690.795 | 0 | 0.0 | 0 |
| `k:dask.array._array_expr:ufunc` | 17090 | 690.795 | 0 | 0.0 | 0 |
| `k:dask.array._array_expr:sqrt` | 17090 | 690.795 | 0 | 0.0 | 0 |

## b1 dask `ef66102072b52c4650221bdec22fc2b764fd83c6` S: 100.0% of test time, 116 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:dask.array._array_expr:isnan` | 17090 | 690.795 | 0 | 0.0 | 0 |
| `k:dask.array._array_expr:add` | 17090 | 690.795 | 0 | 0.0 | 0 |
| `k:dask.array._array_expr:mod` | 17090 | 690.795 | 0 | 0.0 | 0 |
| `k:dask.array._array_expr:ufunc` | 17090 | 690.795 | 0 | 0.0 | 0 |
| `k:dask.array._array_expr:sqrt` | 17090 | 690.795 | 0 | 0.0 | 0 |

## b1 pvlib `5953f82f30df3d33d536fff2b16ca3674fe53a54` F: 53.4% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pvlib/singlediode.py:894` | 35 | 19.773 | 35 | 45.7 | 0 |

## b1 pygments `7a45519e886fb5bda97830535720c7a56d9bf150` F: 97.3% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pygments.lexers.kusto:KUSTO_PUNCTUATION` | 4531 | 17.024 | 4525 | 96.3 | 0 |
| `k:pygments.lexers.kusto:KustoLexer.tokens` | 6 | 0.166 | 0 | 0.0 | 0 |

## b1 pygments `7a45519e886fb5bda97830535720c7a56d9bf150` S: 97.3% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pygments.lexers.kusto:KUSTO_PUNCTUATION` | 4531 | 17.024 | 4525 | 96.3 | 0 |
| `k:pygments.lexers.kusto:KustoLexer.tokens` | 6 | 0.166 | 0 | 0.0 | 0 |

## b1 pygments `ba6c1d6d6c1545b383e74c0d8eed9cc5ca780c6c` S: 97.7% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pygments.lexers._vim_builtins:command` | 4513 | 17.764 | 0 | 0.0 | 0 |
| `k:pygments.lexers._vim_builtins:auto` | 4512 | 17.762 | 0 | 0.0 | 0 |
| `k:pygments.lexers._vim_builtins:option` | 4512 | 17.762 | 0 | 0.0 | 0 |
| `k:pygments.lexers.textedit:VimLexer.tokens` | 6 | 0.222 | 0 | 0.0 | 0 |
| `f:pygments/lexers/_vim_builtins.py:2176` | 3 | 0.045 | 0 | 0.0 | 0 |

## b1 pygments `ce720cb816140beeb1414435cf197756aa1de1f1` F: 68.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pygments/regexopt.py:93` | 1652 | 9.6 | 1652 | 67.3 | 0 |

## b1 pygments `ce720cb816140beeb1414435cf197756aa1de1f1` S: 68.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pygments/regexopt.py:93` | 1652 | 9.6 | 1652 | 68.1 | 0 |

## b1 pygments `d3441d00a33467255b8b3ae9862f454e3aa58e3d` F: 100.0% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pygments.lexers:LEXERS` | 4639 | 14.692 | 0 | 0.0 | 0 |
| `k:pygments.lexers:__all__` | 4639 | 14.692 | 0 | 0.0 | 0 |
| `k:pygments.lexers.configs:__all__` | 4639 | 14.692 | 0 | 0.0 | 0 |

## b1 pygments `d3441d00a33467255b8b3ae9862f454e3aa58e3d` S: 100.0% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pygments.lexers:LEXERS` | 5326 | 14.938 | 0 | 0.0 | 0 |
| `k:pygments.lexers:__all__` | 5326 | 14.938 | 0 | 0.0 | 0 |
| `k:pygments.lexers.configs:__all__` | 5326 | 14.938 | 0 | 0.0 | 0 |

## b1 pylint `1812899d04b535e2099ea0f9b8814ff3b266d9a9` F: 66.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/variables.py:2435` | 101 | 6.361 | 88 | 5.1 | 0 |

## b1 pylint `1812899d04b535e2099ea0f9b8814ff3b266d9a9` S: 55.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/variables.py:2435` | 748 | 44.305 | 748 | 44.9 | 0 |

## b1 pylint `1e0844804b8780864ce3a160c0866c7016c5b20d` F: 99.5% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.pyreverse.main:OPTIONS` | 1556 | 118.266 | 1516 | 90.1 | 0 |
| `k:pylint.pyreverse.main:Run.options` | 37 | 1.404 | 0 | 0.0 | 0 |

## b1 pylint `1e0844804b8780864ce3a160c0866c7016c5b20d` S: 99.5% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.pyreverse.main:OPTIONS` | 1556 | 118.266 | 1516 | 90.1 | 0 |
| `k:pylint.pyreverse.main:Run.options` | 37 | 1.404 | 0 | 0.0 | 0 |

## b1 pylint `31cf98e81f249e76893d62d7de21473bbc92e5a6` F: 57.8% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/nested_min_max.py:74` | 663 | 47.013 | 663 | 43.3 | 0 |
| `f:pylint/reporters/json_reporter.py:168` | 7 | 0.246 | 7 | 0.1 | 0 |

## b1 pylint `31cf98e81f249e76893d62d7de21473bbc92e5a6` S: 53.3% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/nested_min_max.py:74` | 663 | 47.013 | 663 | 45.8 | 0 |
| `f:pylint/reporters/json_reporter.py:168` | 7 | 0.246 | 7 | 0.2 | 0 |

## b1 pylint `553fd50d7c9bb3f29521d590f376535d9cb3fd22` F: 67.5% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/base/name_checker/checker.py:396` | 102 | 9.143 | 102 | 6.8 | 0 |

## b1 pylint `553fd50d7c9bb3f29521d590f376535d9cb3fd22` S: 61.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/base/name_checker/checker.py:396` | 800 | 69.802 | 800 | 51.4 | 4 |

## b1 pylint `58092f5273a8581ee39750ec10e4332dc14cb112` F: 60.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.pyreverse.utils:Optional` | 38 | 0.947 | 38 | 1.0 | 0 |

## b1 pylint `77481a6e36fa7fa6b8530e9a300af840867e4df4` F: 65.4% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/utils.py:862` | 89 | 7.046 | 70 | 4.5 | 0 |
| `f:pylint/checkers/deprecated.py:129` | 18 | 2.376 | 2 | 0.0 | 0 |

## b1 pylint `77481a6e36fa7fa6b8530e9a300af840867e4df4` S: 53.5% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/utils.py:862` | 658 | 41.85 | 474 | 28.4 | 0 |
| `f:pylint/checkers/deprecated.py:129` | 185 | 13.448 | 2 | 0.0 | 0 |

## b1 pylint `78666e488de130712c1084acaec6da39192a4edf` F: 56.4% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/variables.py:2218` | 760 | 42.446 | 759 | 47.8 | 0 |

## b1 pylint `78666e488de130712c1084acaec6da39192a4edf` S: 56.4% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/variables.py:2218` | 760 | 42.446 | 760 | 48.0 | 0 |

## b1 pylint `7f5e9965f01a767490c2c9ae69e3150ba03999eb` F: 60.4% of test time, 0 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|

## b1 pylint `85c8f50f7803e237619b506811cb467b9e77ea93` F: 78.8% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/config/config_initialization.py:26` | 1126 | 72.971 | 1117 | 69.0 | 0 |
| `f:pylint/reporters/text.py:221` | 2 | 0.157 | 0 | 0.0 | 0 |
| `f:pylint/reporters/text.py:240` | 2 | 0.157 | 0 | 0.0 | 0 |
| `k:pylint.reporters.text:ColorizedTextReporter.COLOR_MAPPING` | 2 | 0.157 | 0 | 0.0 | 0 |

## b1 pylint `85c8f50f7803e237619b506811cb467b9e77ea93` S: 78.8% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/config/config_initialization.py:26` | 1126 | 72.971 | 1117 | 69.0 | 0 |
| `f:pylint/reporters/text.py:221` | 2 | 0.157 | 0 | 0.0 | 0 |
| `f:pylint/reporters/text.py:240` | 2 | 0.157 | 0 | 0.0 | 0 |
| `k:pylint.reporters.text:ColorizedTextReporter.COLOR_MAPPING` | 2 | 0.157 | 0 | 0.0 | 0 |

## b1 pylint `8d4c687fc411adecd6876130ae9cd1c653e6ace4` F: 66.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/deprecated.py:96` | 110 | 8.632 | 96 | 6.5 | 0 |

## b1 pylint `8d4c687fc411adecd6876130ae9cd1c653e6ace4` S: 53.7% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/deprecated.py:96` | 683 | 45.376 | 682 | 43.2 | 0 |

## b1 pylint `945880e00d0668b045fc62b4f914fe92dfee4c18` F: 57.6% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.checkers.base.basic_error_checker:TYPING_FORWARD_REF_QNAME` | 710 | 54.107 | 0 | 0.0 | 0 |
| `f:pylint/checkers/base/basic_error_checker.py:515` | 710 | 54.107 | 0 | 0.0 | 0 |

## b1 pylint `945880e00d0668b045fc62b4f914fe92dfee4c18` S: 57.6% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.checkers.base.basic_error_checker:TYPING_FORWARD_REF_QNAME` | 710 | 54.107 | 0 | 0.0 | 0 |
| `f:pylint/checkers/base/basic_error_checker.py:515` | 710 | 54.107 | 0 | 0.0 | 0 |

## b1 pylint `9e72867c1ac46cb0a2f88abf6f596530c2fa1708` F: 77.8% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/variables.py:3248` | 1081 | 70.124 | 751 | 45.7 | 0 |
| `f:pylint/checkers/variables.py:2750` | 328 | 23.656 | 1 | 0.0 | 0 |

## b1 pylint `9e72867c1ac46cb0a2f88abf6f596530c2fa1708` S: 77.8% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/variables.py:3248` | 1081 | 70.124 | 752 | 45.7 | 0 |
| `f:pylint/checkers/variables.py:2750` | 328 | 23.656 | 1 | 0.0 | 0 |

## b1 pylint `b0c50ba7bc2e7fb639f569c58a82e4234eadae9f` F: 61.3% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.checkers.typecheck:PY310_PLUS` | 3 | 0.345 | 0 | 0.0 | 0 |
| `k:pylint.constants:PY310_PLUS` | 3 | 0.345 | 0 | 0.0 | 0 |
| `f:pylint/checkers/typecheck.py:797` | 1 | 0.043 | 0 | 0.0 | 0 |

## b1 pylint `ba26b715e1cfe9dc2d8b5b89c2713f8ed70a804c` F: 83.1% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.checkers.variables:VariablesChecker.open` | 349 | 24.916 | 77 | 2.2 | 0 |
| `k:pylint.checkers.typecheck:TypeChecker.visit_module` | 248 | 22.341 | 0 | 0.0 | 0 |
| `f:pylint/checkers/typecheck.py:975` | 250 | 22.291 | 1 | 0.4 | 0 |
| `f:pylint/checkers/variables.py:1373` | 246 | 21.749 | 0 | 0.0 | 0 |
| `k:pylint.checkers.variables:VariablesChecker._is_first_level_self_reference` | 122 | 8.698 | 0 | 0.0 | 0 |

## b1 pylint `ba26b715e1cfe9dc2d8b5b89c2713f8ed70a804c` S: 82.9% of test time, 12 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.checkers.variables:VariablesChecker.open` | 1209 | 77.889 | 97 | 2.7 | 0 |
| `k:pylint.checkers.typecheck:TypeChecker.visit_module` | 1087 | 74.791 | 0 | 0.0 | 0 |
| `f:pylint/checkers/variables.py:1373` | 1084 | 74.173 | 0 | 0.0 | 0 |
| `f:pylint/checkers/typecheck.py:975` | 1090 | 74.077 | 1 | 0.4 | 0 |
| `k:pylint.checkers.variables:VariablesChecker._is_first_level_self_reference` | 845 | 56.808 | 0 | 0.0 | 0 |

## b1 pylint `c23674554a7fac2fbb390cb6712a51bcc44451a6` F: 58.6% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/logging.py:321` | 3 | 0.816 | 0 | 0.0 | 0 |

## b1 pylint `c66868215665ec107b16a7a6a0b4bd52eaaaec16` F: 63.8% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/base/name_checker/checker.py:395` | 800 | 77.36 | 357 | 18.6 | 0 |
| `f:pylint/checkers/base/name_checker/checker.py:607` | 352 | 36.165 | 0 | 0.0 | 0 |
| `f:pylint/checkers/utils.py:2107` | 176 | 28.634 | 7 | 0.4 | 0 |

## b1 pylint `c66868215665ec107b16a7a6a0b4bd52eaaaec16` S: 63.7% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/base/name_checker/checker.py:395` | 800 | 77.36 | 359 | 18.7 | 1 |
| `f:pylint/checkers/base/name_checker/checker.py:607` | 352 | 36.165 | 0 | 0.0 | 0 |
| `f:pylint/checkers/utils.py:2107` | 176 | 28.634 | 7 | 0.4 | 0 |

## b1 pylint `d363fca110725ac58a009a01a2c505b867bed1d3` F: 63.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/variables.py:1797` | 845 | 55.536 | 845 | 55.2 | 0 |

## b1 pylint `d363fca110725ac58a009a01a2c505b867bed1d3` S: 63.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:pylint/checkers/variables.py:1797` | 845 | 55.536 | 845 | 55.2 | 0 |

## b1 pylint `d69d13a459d7947af33fe835bbe4a31a854b16c2` F: 53.4% of test time, 0 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|

## b1 pylint `f98805e130f5b7c6b9eee0d4439963c3351058b8` F: 81.7% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.checkers.typecheck:TypeChecker.options` | 1158 | 72.099 | 1156 | 71.0 | 0 |

## b1 pylint `f98805e130f5b7c6b9eee0d4439963c3351058b8` S: 81.7% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:pylint.checkers.typecheck:TypeChecker.options` | 1158 | 72.099 | 1156 | 71.0 | 0 |

## b1 seaborn `23860365816440b050e9211e1c395a966de3c403` F: 62.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:1099` | 875 | 172.546 | 875 | 60.7 | 0 |
| `f:seaborn/_core/plot.py:1570` | 154 | 6.064 | 154 | 2.2 | 0 |

## b1 seaborn `23860365816440b050e9211e1c395a966de3c403` S: 62.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:1099` | 875 | 172.546 | 875 | 60.7 | 0 |
| `f:seaborn/_core/plot.py:1570` | 154 | 6.064 | 154 | 2.2 | 0 |

## b1 seaborn `3d3d715989d1a9cecc2b08fb23c695b6bb686754` F: 73.5% of test time, 56 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:638` | 1131 | 151.76 | 0 | 0.0 | 0 |
| `k:seaborn._base:VectorPlotter._semantic_mappings` | 1131 | 151.76 | 0 | 0.0 | 0 |
| `k:seaborn._base:partial` | 1131 | 151.76 | 0 | 0.0 | 0 |
| `k:seaborn._base:SizeMapping.map` | 1135 | 151.749 | 0 | 0.0 | 0 |
| `k:seaborn._base:SemanticMapping.map` | 1135 | 151.749 | 0 | 0.0 | 0 |

## b1 seaborn `3d3d715989d1a9cecc2b08fb23c695b6bb686754` S: 73.5% of test time, 56 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:638` | 1131 | 151.76 | 0 | 0.0 | 0 |
| `k:seaborn._base:VectorPlotter._semantic_mappings` | 1131 | 151.76 | 0 | 0.0 | 0 |
| `k:seaborn._base:partial` | 1131 | 151.76 | 0 | 0.0 | 0 |
| `k:seaborn._base:SizeMapping.map` | 1135 | 151.749 | 0 | 0.0 | 0 |
| `k:seaborn._base:SemanticMapping.map` | 1135 | 151.749 | 0 | 0.0 | 0 |

## b1 seaborn `58cf6285d7299ac6dda83bbd4af8dbd019c58058` F: 82.9% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:694` | 1120 | 193.454 | 0 | 0.0 | 0 |
| `k:seaborn._base:VectorPlotter._assign_variables_longform` | 1120 | 193.454 | 0 | 0.0 | 0 |
| `f:seaborn/_base.py:864` | 959 | 178.118 | 0 | 0.0 | 0 |
| `f:seaborn/axisgrid.py:366` | 296 | 110.991 | 50 | 1.7 | 0 |
| `f:seaborn/axisgrid.py:1186` | 46 | 26.366 | 28 | 0.0 | 0 |

## b1 seaborn `58cf6285d7299ac6dda83bbd4af8dbd019c58058` S: 82.9% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:694` | 1120 | 193.454 | 0 | 0.0 | 0 |
| `k:seaborn._base:VectorPlotter._assign_variables_longform` | 1120 | 193.454 | 0 | 0.0 | 0 |
| `f:seaborn/_base.py:864` | 959 | 178.118 | 0 | 0.0 | 0 |
| `f:seaborn/axisgrid.py:366` | 296 | 110.991 | 50 | 6.8 | 0 |
| `f:seaborn/axisgrid.py:1186` | 46 | 26.366 | 28 | 4.1 | 0 |

## b1 seaborn `67a777a54dd1064c3f9038733b1ed71c6d50a6af` F: 62.1% of test time, 34 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:1046` | 949 | 130.823 | 386 | 32.6 | 0 |
| `f:seaborn/categorical.py:2718` | 144 | 30.611 | 1 | 0.0 | 0 |
| `f:seaborn/categorical.py:1694` | 79 | 13.608 | 1 | 0.0 | 0 |
| `f:seaborn/categorical.py:2302` | 83 | 9.127 | 1 | 0.0 | 0 |
| `f:seaborn/categorical.py:2442` | 72 | 7.974 | 1 | 0.0 | 0 |

## b1 seaborn `67a777a54dd1064c3f9038733b1ed71c6d50a6af` S: 61.9% of test time, 34 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:1046` | 949 | 130.823 | 386 | 33.9 | 0 |
| `f:seaborn/categorical.py:2718` | 144 | 30.611 | 1 | 0.0 | 0 |
| `f:seaborn/categorical.py:1694` | 79 | 13.608 | 1 | 0.0 | 0 |
| `f:seaborn/categorical.py:2302` | 83 | 9.127 | 1 | 0.0 | 0 |
| `f:seaborn/categorical.py:2442` | 72 | 7.974 | 1 | 0.0 | 0 |

## b1 seaborn `785708f4a4b5a4497958fa611df78da96b311879` F: 78.6% of test time, 27 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn.utils:_normalize_kwargs` | 1085 | 190.436 | 0 | 0.0 | 0 |
| `k:seaborn._compat:MarkerStyle` | 1666 | 189.043 | 156 | 0.2 | 0 |
| `f:seaborn/_base.py:1028` | 1030 | 175.259 | 0 | 0.0 | 0 |
| `f:seaborn/utils.py:92` | 954 | 160.206 | 0 | 0.0 | 0 |
| `k:seaborn.relational:_normalize_kwargs` | 720 | 148.689 | 0 | 0.0 | 0 |

## b1 seaborn `785708f4a4b5a4497958fa611df78da96b311879` S: 77.4% of test time, 27 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn.utils:_normalize_kwargs` | 1085 | 190.436 | 0 | 0.0 | 0 |
| `k:seaborn._compat:MarkerStyle` | 1666 | 189.043 | 156 | 0.2 | 0 |
| `f:seaborn/_base.py:1028` | 1030 | 175.259 | 0 | 0.0 | 0 |
| `f:seaborn/utils.py:92` | 954 | 160.206 | 0 | 0.0 | 0 |
| `k:seaborn.relational:_normalize_kwargs` | 720 | 148.689 | 0 | 0.0 | 0 |

## b1 seaborn `9a2196d42a53272e135809f1b042130d0875739a` F: 67.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:849` | 924 | 171.045 | 924 | 56.7 | 0 |

## b1 seaborn `9a2196d42a53272e135809f1b042130d0875739a` S: 63.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:849` | 924 | 171.045 | 924 | 63.3 | 0 |

## b1 seaborn `acbb9cf8d447266021d873e06b6c119dae966a9b` F: 95.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn:__version__` | 1832 | 262.157 | 1686 | 64.7 | 0 |
| `f:seaborn/categorical.py:2731` | 146 | 33.201 | 0 | 0.0 | 0 |

## b1 seaborn `acbb9cf8d447266021d873e06b6c119dae966a9b` S: 95.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn:__version__` | 1832 | 262.157 | 1686 | 83.6 | 0 |
| `f:seaborn/categorical.py:2731` | 146 | 33.201 | 0 | 0.0 | 0 |

## b1 seaborn `af613f1db95e2ebc02810a985723f7fab19ff01c` F: 68.5% of test time, 23 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn._base:VectorPlotter._log_scaled` | 949 | 193.699 | 13 | 0.1 | 0 |
| `f:seaborn/_base.py:978` | 867 | 178.274 | 0 | 0.0 | 0 |
| `f:seaborn/_base.py:1099` | 875 | 175.745 | 0 | 0.0 | 0 |
| `f:seaborn/_base.py:1303` | 512 | 115.784 | 0 | 0.0 | 0 |
| `f:seaborn/distributions.py:228` | 200 | 65.875 | 0 | 0.0 | 0 |

## b1 seaborn `af613f1db95e2ebc02810a985723f7fab19ff01c` S: 68.5% of test time, 22 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn._base:VectorPlotter._log_scaled` | 1080 | 194.134 | 154 | 0.5 | 0 |
| `f:seaborn/_base.py:978` | 867 | 178.274 | 0 | 0.0 | 0 |
| `f:seaborn/_base.py:1099` | 875 | 175.745 | 0 | 0.0 | 0 |
| `f:seaborn/_base.py:1303` | 512 | 115.784 | 0 | 0.0 | 0 |
| `f:seaborn/distributions.py:228` | 200 | 65.875 | 0 | 0.0 | 0 |

## b1 seaborn `c01e103d79de4f46313abc70df08c8c2ad54bf33` F: 66.5% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:1027` | 1016 | 163.114 | 888 | 47.0 | 0 |
| `f:seaborn/_stats/counting.py:121` | 154 | 27.869 | 26 | 0.1 | 0 |

## b1 seaborn `c01e103d79de4f46313abc70df08c8c2ad54bf33` S: 66.5% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:1027` | 1016 | 163.114 | 888 | 55.2 | 0 |
| `f:seaborn/_stats/counting.py:121` | 154 | 27.869 | 26 | 0.1 | 0 |

## b1 seaborn `ce02525ef40f8291165d705343c7cda87981484a` F: 69.9% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:97` | 969 | 199.051 | 969 | 68.2 | 0 |

## b1 seaborn `ce02525ef40f8291165d705343c7cda87981484a` S: 68.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:97` | 969 | 199.051 | 969 | 68.3 | 0 |

## b1 seaborn `d00a27df750130e28e4801caaedc782433863a37` F: 99.2% of test time, 62 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn:__version__` | 1743 | 236.378 | 162 | 0.6 | 0 |
| `f:seaborn/_base.py:1475` | 1240 | 203.009 | 0 | 0.0 | 0 |
| `k:seaborn._compat:MarkerStyle` | 1659 | 192.208 | 5 | 0.0 | 0 |
| `k:seaborn.utils:_normalize_kwargs` | 1077 | 189.064 | 0 | 0.0 | 0 |
| `f:seaborn/_base.py:1027` | 1023 | 174.629 | 0 | 0.0 | 0 |

## b1 seaborn `d00a27df750130e28e4801caaedc782433863a37` S: 95.8% of test time, 62 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn:__version__` | 1832 | 243.921 | 207 | 9.3 | 0 |
| `f:seaborn/_base.py:1475` | 1240 | 203.009 | 0 | 0.0 | 0 |
| `k:seaborn._compat:MarkerStyle` | 1659 | 192.208 | 5 | 0.0 | 0 |
| `k:seaborn.utils:_normalize_kwargs` | 1077 | 189.064 | 0 | 0.0 | 0 |
| `f:seaborn/_base.py:1027` | 1023 | 174.629 | 0 | 0.0 | 0 |

## b1 seaborn `d657c54add9ebd45018fbe9a17a5eafa4bf1d1b0` F: 94.6% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn:__version__` | 1830 | 233.314 | 1384 | 52.4 | 0 |
| `f:seaborn/categorical.py:2723` | 146 | 34.359 | 0 | 0.0 | 0 |
| `f:seaborn/distributions.py:1581` | 94 | 26.506 | 4 | 0.2 | 0 |
| `f:seaborn/categorical.py:457` | 104 | 11.221 | 0 | 0.0 | 0 |
| `f:seaborn/categorical.py:505` | 87 | 8.122 | 0 | 0.0 | 0 |

## b1 seaborn `d657c54add9ebd45018fbe9a17a5eafa4bf1d1b0` S: 94.6% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn:__version__` | 1830 | 233.314 | 1384 | 62.0 | 0 |
| `f:seaborn/categorical.py:2723` | 146 | 34.359 | 0 | 0.0 | 0 |
| `f:seaborn/distributions.py:1581` | 94 | 26.506 | 4 | 0.2 | 0 |
| `f:seaborn/categorical.py:457` | 104 | 11.221 | 0 | 0.0 | 0 |
| `f:seaborn/categorical.py:505` | 87 | 8.122 | 0 | 0.0 | 0 |

## b1 seaborn `ea51c41b51e3cd7da2d431688fce36f329c5b84d` F: 83.3% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:1475` | 1241 | 185.407 | 1241 | 78.0 | 0 |
| `f:seaborn/_core/rules.py:38` | 445 | 8.835 | 445 | 3.8 | 0 |

## b1 seaborn `ea51c41b51e3cd7da2d431688fce36f329c5b84d` S: 83.3% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_base.py:1475` | 1241 | 185.407 | 1241 | 79.5 | 0 |
| `f:seaborn/_core/rules.py:38` | 445 | 8.835 | 445 | 3.8 | 0 |

## b1 seaborn `fbc44d57b34dadbea765da3ae3d52cf4fa6effbf` F: 82.1% of test time, 23 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn._base:VectorPlotter.add_legend_data` | 875 | 174.54 | 209 | 14.7 | 0 |
| `k:seaborn.relational:locator_to_legend_entries` | 598 | 133.996 | 36 | 1.9 | 0 |
| `k:seaborn._base:VectorPlotter._update_legend_data` | 668 | 130.69 | 0 | 0.0 | 0 |
| `k:seaborn.relational:_RelationalPlotter._update_legend_data` | 662 | 126.384 | 0 | 0.0 | 0 |
| `k:seaborn.relational:_RelationalPlotter.add_legend_data` | 661 | 126.218 | 0 | 0.0 | 0 |

## b1 seaborn `fbc44d57b34dadbea765da3ae3d52cf4fa6effbf` S: 68.4% of test time, 23 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:seaborn._base:VectorPlotter.add_legend_data` | 887 | 174.599 | 209 | 16.1 | 0 |
| `k:seaborn.relational:locator_to_legend_entries` | 598 | 133.996 | 36 | 4.7 | 0 |
| `k:seaborn._base:VectorPlotter._update_legend_data` | 668 | 130.69 | 0 | 0.0 | 0 |
| `k:seaborn.relational:_RelationalPlotter._update_legend_data` | 662 | 126.384 | 0 | 0.0 | 0 |
| `k:seaborn.relational:_RelationalPlotter.add_legend_data` | 673 | 126.277 | 0 | 0.0 | 0 |

## b1 sphinx `1156555fcc63a065424ee5718ea037884745943a` F: 95.9% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc:__all__` | 1704 | 59.049 | 3 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:autodoc_attrgetter` | 1701 | 59.034 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:Documenter.get_attr` | 256 | 12.71 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/directive.py:46` | 252 | 12.618 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/_documenters.py:93` | 252 | 12.618 | 0 | 0.0 | 0 |

## b1 sphinx `1156555fcc63a065424ee5718ea037884745943a` S: 95.9% of test time, 9 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc:__all__` | 1704 | 59.049 | 3 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:autodoc_attrgetter` | 1701 | 59.034 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:Documenter.get_attr` | 256 | 12.71 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/directive.py:46` | 252 | 12.618 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/_documenters.py:93` | 252 | 12.618 | 0 | 0.0 | 0 |

## b1 sphinx `2b5c693c86cfa5beb35b924d8530e8b48eb16df4` F: 63.5% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.directives.patches:set_classes` | 756 | 37.921 | 676 | 43.2 | 0 |
| `f:sphinx/directives/patches.py:217` | 50 | 10.46 | 0 | 0.0 | 0 |
| `f:sphinx/roles.py:578` | 19 | 1.821 | 0 | 0.0 | 0 |
| `f:sphinx/directives/patches.py:100` | 10 | 0.085 | 0 | 0.0 | 0 |

## b1 sphinx `2b5c693c86cfa5beb35b924d8530e8b48eb16df4` S: 63.5% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.directives.patches:set_classes` | 756 | 37.921 | 676 | 43.2 | 0 |
| `f:sphinx/directives/patches.py:217` | 50 | 10.46 | 0 | 0.0 | 0 |
| `f:sphinx/roles.py:578` | 19 | 1.821 | 0 | 0.0 | 0 |
| `f:sphinx/directives/patches.py:100` | 10 | 0.085 | 0 | 0.0 | 0 |

## b1 sphinx `342b30e1de39074496f870803e7aceeab580be98` F: 51.5% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/transforms/__init__.py:274` | 601 | 29.005 | 265 | 6.7 | 0 |
| `f:sphinx/transforms/__init__.py:398` | 358 | 23.488 | 33 | 0.1 | 0 |
| `f:sphinx/directives/patches.py:38` | 55 | 10.565 | 0 | 0.0 | 0 |
| `f:sphinx/directives/patches.py:64` | 11 | 1.267 | 0 | 0.0 | 0 |

## b1 sphinx `342b30e1de39074496f870803e7aceeab580be98` S: 51.5% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/transforms/__init__.py:274` | 601 | 29.005 | 265 | 6.7 | 0 |
| `f:sphinx/transforms/__init__.py:398` | 358 | 23.488 | 33 | 0.1 | 0 |
| `f:sphinx/directives/patches.py:38` | 55 | 10.565 | 0 | 0.0 | 0 |
| `f:sphinx/directives/patches.py:64` | 11 | 1.267 | 0 | 0.0 | 0 |

## b1 sphinx `465b758a35f6cb5be066997ef970ad69fe879cf8` F: 100.0% of test time, 54 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc._documenters:logger` | 2338 | 75.107 | 1373 | 29.5 | 0 |
| `k:sphinx.ext.autodoc._documenters:_AutodocAttrGetter` | 841 | 51.384 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.directive:_AutodocAttrGetter` | 756 | 48.555 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:_docstring_source_name` | 251 | 15.078 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:ModuleAnalyzer` | 251 | 15.078 | 0 | 0.0 | 0 |

## b1 sphinx `465b758a35f6cb5be066997ef970ad69fe879cf8` S: 100.0% of test time, 54 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc._documenters:logger` | 2338 | 75.107 | 1374 | 29.5 | 0 |
| `k:sphinx.ext.autodoc._documenters:_AutodocAttrGetter` | 841 | 51.384 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.directive:_AutodocAttrGetter` | 756 | 48.555 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:_docstring_source_name` | 251 | 15.078 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:ModuleAnalyzer` | 251 | 15.078 | 0 | 0.0 | 0 |

## b1 sphinx `4c89a82c1db13a12a5423b12595e646dc7a58583` F: 96.0% of test time, 81 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc._documenters:py_ext_sig_re` | 1701 | 59.299 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:py_ext_sig_re` | 1701 | 59.299 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/_documenters.py:151` | 268 | 12.843 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:Documenter.format_signature` | 255 | 12.094 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/importer.py:879` | 253 | 12.033 | 0 | 0.0 | 0 |

## b1 sphinx `4c89a82c1db13a12a5423b12595e646dc7a58583` S: 96.0% of test time, 81 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc._documenters:py_ext_sig_re` | 1701 | 59.299 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:py_ext_sig_re` | 1701 | 59.299 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/_documenters.py:151` | 268 | 12.843 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:Documenter.format_signature` | 255 | 12.094 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/importer.py:879` | 253 | 12.033 | 0 | 0.0 | 0 |

## b1 sphinx `4d2bd1e86243b005fde6fe238a1e58bb2c910512` F: 95.9% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc.importer:py_ext_sig_re` | 1713 | 66.183 | 1447 | 76.4 | 0 |
| `f:sphinx/ext/autodoc/importer.py:936` | 252 | 13.599 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:_resolve_name` | 252 | 13.599 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/importer.py:1019` | 252 | 13.599 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:_parse_name` | 252 | 13.599 | 0 | 0.0 | 0 |

## b1 sphinx `4d2bd1e86243b005fde6fe238a1e58bb2c910512` S: 95.9% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc.importer:py_ext_sig_re` | 1713 | 66.183 | 1447 | 76.4 | 0 |
| `f:sphinx/ext/autodoc/importer.py:936` | 252 | 13.599 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:_resolve_name` | 252 | 13.599 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/importer.py:1019` | 252 | 13.599 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:_parse_name` | 252 | 13.599 | 0 | 0.0 | 0 |

## b1 sphinx `6127d76bb47036a9c23d5fab7cc9663953acecd7` F: 95.9% of test time, 23 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc.type_comment:setup` | 1849 | 65.027 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.typehints:setup` | 1849 | 65.027 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.preserve_defaults:setup` | 1849 | 65.027 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.type_comment:sphinx` | 1655 | 64.861 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.preserve_defaults:update_defvalue` | 1655 | 64.861 | 0 | 0.0 | 0 |

## b1 sphinx `6127d76bb47036a9c23d5fab7cc9663953acecd7` S: 95.9% of test time, 23 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc.type_comment:setup` | 1849 | 65.027 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.typehints:setup` | 1849 | 65.027 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.preserve_defaults:setup` | 1849 | 65.027 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.type_comment:sphinx` | 1655 | 64.861 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.preserve_defaults:update_defvalue` | 1655 | 64.861 | 0 | 0.0 | 0 |

## b1 sphinx `90192fc7635dba51933ea56f779cf5ca77a29bc9` F: 81.2% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc._documenters:_load_object_by_name` | 772 | 60.541 | 520 | 62.1 | 0 |
| `k:sphinx.ext.autodoc._documenters:Documenter._load_object_by_name` | 256 | 14.316 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/importer.py:486` | 252 | 14.225 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/_documenters.py:125` | 252 | 14.225 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:Documenter.generate` | 252 | 14.225 | 0 | 0.0 | 0 |

## b1 sphinx `90192fc7635dba51933ea56f779cf5ca77a29bc9` S: 81.2% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc._documenters:_load_object_by_name` | 772 | 60.541 | 520 | 62.1 | 0 |
| `k:sphinx.ext.autodoc._documenters:Documenter.generate` | 256 | 14.316 | 4 | 0.1 | 0 |
| `f:sphinx/ext/autodoc/importer.py:486` | 252 | 14.225 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/_documenters.py:125` | 252 | 14.225 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:Documenter._load_object_by_name` | 252 | 14.225 | 0 | 0.0 | 0 |

## b1 sphinx `ad3f3cc062edc6f5f5bc5efb5e9213c686f29f8d` F: 54.1% of test time, 13 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/ext/autodoc/__init__.py:107` | 708 | 32.446 | 441 | 34.6 | 0 |
| `k:sphinx.util.typing:typing_extensions` | 308 | 11.706 | 9 | 0.0 | 0 |
| `k:sphinx.util.typing:__annotations__` | 279 | 11.633 | 0 | 0.0 | 0 |
| `f:sphinx/pycode/parser.py:424` | 233 | 11.273 | 1 | 0.0 | 0 |
| `f:sphinx/pycode/parser.py:364` | 227 | 11.152 | 0 | 0.0 | 0 |

## b1 sphinx `ad3f3cc062edc6f5f5bc5efb5e9213c686f29f8d` S: 54.1% of test time, 13 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/ext/autodoc/__init__.py:107` | 708 | 32.446 | 443 | 34.6 | 0 |
| `k:sphinx.util.typing:typing_extensions` | 308 | 11.706 | 9 | 0.0 | 0 |
| `k:sphinx.util.typing:__annotations__` | 279 | 11.633 | 0 | 0.0 | 0 |
| `f:sphinx/pycode/parser.py:424` | 233 | 11.273 | 1 | 0.0 | 0 |
| `f:sphinx/pycode/parser.py:364` | 227 | 11.152 | 0 | 0.0 | 0 |

## b1 sphinx `dcfaa98e80727418b3f5ad631ecdf82507180584` F: 95.9% of test time, 15 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc:__all__` | 1704 | 67.619 | 3 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:DocstringSignatureMixin` | 1701 | 67.604 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:ModuleLevelDocumenter` | 1701 | 67.604 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:ClassLevelDocumenter` | 1701 | 67.604 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:Documenter.documenters` | 269 | 15.101 | 0 | 0.0 | 0 |

## b1 sphinx `dcfaa98e80727418b3f5ad631ecdf82507180584` S: 95.9% of test time, 15 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc:__all__` | 1704 | 67.619 | 3 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:DocstringSignatureMixin` | 1701 | 67.604 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:ModuleLevelDocumenter` | 1701 | 67.604 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:ClassLevelDocumenter` | 1701 | 67.604 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:Documenter.documenters` | 265 | 15.019 | 0 | 0.0 | 0 |

## b1 sphinx `de745a9eaa2c1b40a70d835e7a99a832f405afb6` F: 95.0% of test time, 31 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc:__all__` | 1701 | 68.705 | 2 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:DataDocumenter` | 1698 | 68.695 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:PropertyDocumenter` | 1698 | 68.695 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:FunctionDocumenter` | 1698 | 68.695 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:DecoratorDocumenter` | 1698 | 68.695 | 0 | 0.0 | 0 |

## b1 sphinx `de745a9eaa2c1b40a70d835e7a99a832f405afb6` S: 95.0% of test time, 32 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc:__all__` | 1701 | 68.705 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:DataDocumenter` | 1698 | 68.695 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:PropertyDocumenter` | 1698 | 68.695 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:FunctionDocumenter` | 1698 | 68.695 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc._documenters:DecoratorDocumenter` | 1698 | 68.695 | 0 | 0.0 | 0 |

## b1 sphinx `f7b98a03c631ea5ea970ba9ece562a2fde888e80` F: 68.1% of test time, 30 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc.importer:_load_object_by_name` | 957 | 48.236 | 16 | 0.1 | 0 |
| `k:sphinx.ext.autodoc.directive:_load_object_by_name` | 756 | 44.637 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:stringify_annotation` | 251 | 14.146 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:_ModuleProperties` | 251 | 14.146 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:__` | 251 | 14.146 | 0 | 0.0 | 0 |

## b1 sphinx `f7b98a03c631ea5ea970ba9ece562a2fde888e80` S: 68.1% of test time, 30 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc.importer:_load_object_by_name` | 957 | 48.236 | 16 | 0.1 | 0 |
| `k:sphinx.ext.autodoc.directive:_load_object_by_name` | 756 | 44.637 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:stringify_annotation` | 251 | 14.146 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:_ModuleProperties` | 251 | 14.146 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.importer:__` | 251 | 14.146 | 0 | 0.0 | 0 |

## b1 sphinx `fcc9ca037d53f257b7c01df94893aaf022860da8` F: 100.0% of test time, 0 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|

## b1 sphinx `fdf5411c1c329c8242eef939dfc639e03f1ba42c` F: 66.9% of test time, 15 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autosummary:DocumenterBridge` | 756 | 43.51 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.directive:DocumenterBridge` | 756 | 43.51 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.directive:DocumenterBridge.__mro__` | 245 | 13.415 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/directive.py:49` | 245 | 13.415 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/_documenters.py:139` | 245 | 13.415 | 0 | 0.0 | 0 |

## b1 sphinx `fdf5411c1c329c8242eef939dfc639e03f1ba42c` S: 66.9% of test time, 15 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc.directive:DocumenterBridge` | 946 | 47.234 | 6 | 0.1 | 0 |
| `k:sphinx.ext.autosummary:DocumenterBridge` | 756 | 43.51 | 0 | 0.0 | 0 |
| `k:sphinx.ext.autodoc.directive:DocumenterBridge.__mro__` | 245 | 13.415 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/directive.py:49` | 245 | 13.415 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/_documenters.py:139` | 245 | 13.415 | 0 | 0.0 | 0 |

## b1 sqlalchemy `2f1c80e3cde1d6aa4e32f36409a1f2039378c9e5` F: 57.2% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlalchemy.sql.dml:Insert._traverse_internals` | 10385 | 455.49 | 2846 | 22.7 | 0 |
| `k:sqlalchemy.sql.dml:Delete._traverse_internals` | 8837 | 273.265 | 1338 | 1.2 | 0 |
| `k:sqlalchemy.sql.dml:Update._traverse_internals` | 4765 | 241.061 | 107 | 0.0 | 0 |

## b1 sqlalchemy `2f1c80e3cde1d6aa4e32f36409a1f2039378c9e5` S: 57.2% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlalchemy.sql.dml:Insert._traverse_internals` | 10385 | 455.49 | 2846 | 22.7 | 0 |
| `k:sqlalchemy.sql.dml:Delete._traverse_internals` | 8837 | 273.265 | 1338 | 1.2 | 0 |
| `k:sqlalchemy.sql.dml:Update._traverse_internals` | 4765 | 241.061 | 107 | 0.0 | 0 |

## b1 sqlalchemy `3c689822e2273ff44d394221931db6e962304559` F: 100.0% of test time, 12 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlalchemy.sql.expression:text.__doc__` | 27431 | 1160.43 | 0 | 0.0 | 0 |
| `k:sqlalchemy.sql:text.__doc__` | 27431 | 1160.43 | 0 | 0.0 | 0 |
| `k:sqlalchemy.sql._elements_constructors:text.__doc__` | 27431 | 1160.43 | 0 | 0.0 | 0 |
| `k:sqlalchemy.dialects.mssql.base:text.__doc__` | 27431 | 1160.43 | 0 | 0.0 | 0 |
| `k:sqlalchemy:text.__doc__` | 27431 | 1160.43 | 0 | 0.0 | 0 |

## b1 sqlalchemy `3c689822e2273ff44d394221931db6e962304559` S: 100.0% of test time, 12 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlalchemy.sql.expression:text.__doc__` | 27431 | 1160.43 | 0 | 0.0 | 0 |
| `k:sqlalchemy.sql:text.__doc__` | 27431 | 1160.43 | 0 | 0.0 | 0 |
| `k:sqlalchemy.sql._elements_constructors:text.__doc__` | 27431 | 1160.43 | 0 | 0.0 | 0 |
| `k:sqlalchemy.dialects.mssql.base:text.__doc__` | 27431 | 1160.43 | 0 | 0.0 | 0 |
| `k:sqlalchemy:text.__doc__` | 27431 | 1160.43 | 0 | 0.0 | 0 |

## b1 sqlalchemy `beed5129329480632ace20c70d5f1bbef917ccc6` F: 53.5% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:lib/sqlalchemy/sql/elements.py:2782` | 10 | 0.021 | 10 | 0.0 | 0 |

## b1 sqlalchemy `beed5129329480632ace20c70d5f1bbef917ccc6` S: 53.5% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:lib/sqlalchemy/sql/elements.py:2782` | 10 | 0.021 | 10 | 0.0 | 0 |

## b1 sqlalchemy `f46ead8007f8f814f0639b785c637b29afdaec79` F: 75.4% of test time, 24 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlalchemy.util.langhelpers:_warning_tags` | 15139 | 739.062 | 3328 | 6.3 | 0 |
| `f:lib/sqlalchemy/orm/mapper.py:1639` | 11457 | 671.767 | 0 | 0.0 | 0 |
| `f:lib/sqlalchemy/orm/mapper.py:3280` | 11445 | 671.65 | 0 | 0.0 | 0 |
| `k:sqlalchemy.orm.decl_base:_DeclarativeMapperConfig.__slots__` | 8855 | 512.834 | 0 | 0.0 | 0 |
| `k:sqlalchemy.orm.util:de_stringify_annotation` | 5053 | 114.57 | 0 | 0.0 | 0 |

## b1 sqlalchemy `f46ead8007f8f814f0639b785c637b29afdaec79` S: 75.4% of test time, 24 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sqlalchemy.util.langhelpers:_warning_tags` | 15139 | 739.062 | 3328 | 6.3 | 0 |
| `f:lib/sqlalchemy/orm/mapper.py:1639` | 11457 | 671.767 | 0 | 0.0 | 0 |
| `f:lib/sqlalchemy/orm/mapper.py:3280` | 11445 | 671.65 | 0 | 0.0 | 0 |
| `k:sqlalchemy.orm.decl_base:_DeclarativeMapperConfig.__slots__` | 8855 | 512.834 | 0 | 0.0 | 0 |
| `k:sqlalchemy.orm.util:de_stringify_annotation` | 5053 | 114.57 | 0 | 0.0 | 0 |

## b1 sympy `09f466791138546881871bdeee2c352d03f7abba` F: 100.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.core.evalf:evalf_table` | 13362 | 963.485 | 13164 | 89.3 | 0 |
| `f:sympy/core/evalf.py:896` | 194 | 94.472 | 0 | 0.0 | 0 |

## b1 sympy `09f466791138546881871bdeee2c352d03f7abba` S: 100.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.core.evalf:evalf_table` | 13362 | 963.485 | 13164 | 89.5 | 0 |
| `f:sympy/core/evalf.py:896` | 194 | 94.472 | 0 | 0.0 | 0 |

## b1 sympy `13bb6ab638b2c81a47c3f588130993730d54dd2b` F: 54.7% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/functions/elementary/integers.py:26` | 1587 | 642.65 | 0 | 0.0 | 0 |
| `f:sympy/functions/elementary/integers.py:302` | 1318 | 597.341 | 0 | 0.0 | 0 |
| `f:sympy/functions/elementary/integers.py:134` | 589 | 253.043 | 0 | 0.0 | 0 |
| `f:sympy/core/evalf.py:363` | 106 | 13.127 | 1 | 0.0 | 0 |

## b1 sympy `13bb6ab638b2c81a47c3f588130993730d54dd2b` S: 54.0% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/functions/elementary/integers.py:26` | 1587 | 642.65 | 0 | 0.0 | 0 |
| `f:sympy/functions/elementary/integers.py:302` | 1318 | 597.341 | 0 | 0.0 | 0 |
| `f:sympy/functions/elementary/integers.py:134` | 589 | 253.043 | 0 | 0.0 | 0 |
| `f:sympy/core/evalf.py:363` | 106 | 13.127 | 1 | 0.0 | 0 |

## b1 sympy `16872fde0eca364c7855f5dadc0a9ae61c8827e3` F: 100.0% of test time, 71 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.assumptions.handlers.sets:_` | 13362 | 1021.18 | 13127 | 96.1 | 0 |
| `k:sympy.assumptions.predicates.sets:TranscendentalPredicate.handler` | 231 | 30.41 | 0 | 0.0 | 0 |
| `f:sympy/assumptions/handlers/sets.py:240` | 56 | 22.995 | 0 | 0.0 | 0 |
| `f:sympy/assumptions/handlers/sets.py:49` | 38 | 17.319 | 0 | 0.0 | 0 |
| `f:sympy/assumptions/handlers/sets.py:201` | 33 | 15.501 | 0 | 0.0 | 0 |

## b1 sympy `16872fde0eca364c7855f5dadc0a9ae61c8827e3` S: 100.0% of test time, 71 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.assumptions.handlers.sets:_` | 13362 | 1021.18 | 13127 | 96.1 | 0 |
| `k:sympy.assumptions.predicates.sets:TranscendentalPredicate.handler` | 231 | 30.41 | 0 | 0.0 | 0 |
| `f:sympy/assumptions/handlers/sets.py:240` | 56 | 22.995 | 0 | 0.0 | 0 |
| `f:sympy/assumptions/handlers/sets.py:49` | 38 | 17.319 | 0 | 0.0 | 0 |
| `f:sympy/assumptions/handlers/sets.py:201` | 33 | 15.501 | 0 | 0.0 | 0 |

## b1 sympy `1bc499bbceab1b3f58ad4ab64454d3bf01441258` F: 65.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/core/function.py:1260` | 2469 | 682.287 | 2469 | 63.9 | 0 |

## b1 sympy `1bc499bbceab1b3f58ad4ab64454d3bf01441258` S: 65.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/core/function.py:1260` | 2469 | 682.287 | 2469 | 64.1 | 0 |

## b1 sympy `363f2937d49fb9ab3cc2bf8ce36731f697049d84` F: 100.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.core.evalf:evalf_table` | 13361 | 1139.026 | 13357 | 98.8 | 0 |

## b1 sympy `363f2937d49fb9ab3cc2bf8ce36731f697049d84` S: 100.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.core.evalf:evalf_table` | 13361 | 1139.026 | 13357 | 99.0 | 0 |

## b1 sympy `77dde9dddd5cc5cc5f3aca40c59f475a18469cec` F: 100.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.printing.rust:known_functions` | 13361 | 1069.293 | 13357 | 99.0 | 0 |

## b1 sympy `77dde9dddd5cc5cc5f3aca40c59f475a18469cec` S: 100.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.printing.rust:known_functions` | 13361 | 1069.293 | 13357 | 99.0 | 1 |

## b1 sympy `8e48eb8dfb4dcaccc42c93e98dfd1ebcf5d8eb4a` F: 100.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.printing.rust:known_functions` | 13362 | 970.98 | 13358 | 99.3 | 0 |

## b1 sympy `8e48eb8dfb4dcaccc42c93e98dfd1ebcf5d8eb4a` S: 100.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.printing.rust:known_functions` | 13362 | 970.98 | 13358 | 99.3 | 1 |

## b1 sympy `a96ca753d2064264e7e3e8b13810fc15ed611b3e` F: 67.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/functions/elementary/integers.py:26` | 1587 | 505.436 | 1212 | 28.1 | 2 |
| `f:sympy/core/mod.py:54` | 628 | 353.021 | 253 | 12.0 | 1 |

## b1 sympy `a96ca753d2064264e7e3e8b13810fc15ed611b3e` S: 66.6% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/functions/elementary/integers.py:26` | 1587 | 505.436 | 1212 | 28.2 | 2 |
| `f:sympy/core/mod.py:54` | 628 | 353.021 | 253 | 12.0 | 1 |

## b1 sympy `d8c57107dfde59840716efc0b50f636a57ad91e9` F: 59.1% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/functions/elementary/integers.py:338` | 1317 | 636.984 | 909 | 22.0 | 0 |
| `f:sympy/functions/elementary/integers.py:135` | 818 | 376.052 | 410 | 6.5 | 1 |

## b1 sympy `d8c57107dfde59840716efc0b50f636a57ad91e9` S: 58.4% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/functions/elementary/integers.py:338` | 1317 | 636.984 | 909 | 27.5 | 0 |
| `f:sympy/functions/elementary/integers.py:135` | 818 | 376.052 | 410 | 6.5 | 1 |

## b1 sympy `fe5acc309a24b24d39e4687b9bb3746f401d69a5` F: 58.2% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/functions/elementary/integers.py:335` | 1314 | 516.099 | 906 | 21.8 | 0 |
| `f:sympy/functions/elementary/integers.py:135` | 818 | 303.237 | 410 | 6.2 | 0 |

## b1 sympy `fe5acc309a24b24d39e4687b9bb3746f401d69a5` S: 57.6% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/functions/elementary/integers.py:335` | 1314 | 516.099 | 906 | 27.1 | 0 |
| `f:sympy/functions/elementary/integers.py:135` | 818 | 303.237 | 410 | 6.3 | 0 |

## b1 xarray `24e83ac253d21ba4f896c67d73918676e7c69e59` F: 94.5% of test time, 27 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/structure/alignment.py:613` | 10776 | 353.681 | 3551 | 11.7 | 0 |
| `f:xarray/namedarray/core.py:757` | 3550 | 250.98 | 782 | 2.8 | 0 |
| `f:xarray/core/indexes.py:1945` | 4353 | 107.282 | 16 | 0.0 | 0 |
| `f:xarray/structure/chunks.py:65` | 642 | 90.419 | 0 | 0.0 | 0 |
| `k:xarray.plot:imshow` | 2370 | 30.07 | 0 | 0.0 | 0 |

## b1 xarray `24e83ac253d21ba4f896c67d73918676e7c69e59` S: 93.8% of test time, 27 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/structure/alignment.py:613` | 10776 | 353.681 | 3551 | 11.7 | 0 |
| `f:xarray/namedarray/core.py:757` | 3550 | 250.98 | 782 | 2.8 | 0 |
| `f:xarray/core/indexes.py:1945` | 4353 | 107.282 | 16 | 0.0 | 0 |
| `f:xarray/structure/chunks.py:65` | 642 | 90.419 | 0 | 0.0 | 0 |
| `k:xarray.plot:imshow` | 2370 | 30.07 | 0 | 0.0 | 0 |

## b1 xarray `28a6b63a0c8b154440c6f91fde8898e26b602892` F: 58.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/structure/merge.py:639` | 7950 | 202.404 | 6847 | 37.3 | 0 |
| `f:xarray/core/coordinates.py:782` | 1125 | 73.661 | 22 | 0.0 | 0 |

## b1 xarray `28a6b63a0c8b154440c6f91fde8898e26b602892` S: 58.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/structure/merge.py:639` | 7950 | 202.404 | 6847 | 37.3 | 0 |
| `f:xarray/core/coordinates.py:782` | 1125 | 73.661 | 22 | 0.0 | 0 |

## b1 xarray `30743945538ca2d276fc28eb221afa7bcb03978a` F: 100.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/coding/times.py:1501` | 2642 | 155.822 | 0 | 0.0 | 0 |
| `k:xarray.indexes:__all__` | 126 | 0.14 | 0 | 0.0 | 0 |

## b1 xarray `3a75f6f9266dc3c5173f10b45243e511bed30ae9` F: 97.5% of test time, 15 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/testing/assertions.py:23` | 11072 | 335.856 | 545 | 1.1 | 0 |
| `f:xarray/testing/assertions.py:332` | 8628 | 310.556 | 0 | 0.0 | 0 |
| `f:xarray/testing/assertions.py:376` | 8593 | 310.456 | 0 | 0.0 | 0 |
| `f:xarray/testing/assertions.py:86` | 6788 | 170.68 | 0 | 0.0 | 0 |
| `f:xarray/testing/assertions.py:403` | 5151 | 167.013 | 0 | 0.0 | 0 |

## b1 xarray `3a75f6f9266dc3c5173f10b45243e511bed30ae9` S: 97.5% of test time, 15 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/testing/assertions.py:23` | 11072 | 335.856 | 545 | 1.1 | 0 |
| `f:xarray/testing/assertions.py:332` | 8628 | 310.556 | 0 | 0.0 | 0 |
| `f:xarray/testing/assertions.py:376` | 8593 | 310.456 | 0 | 0.0 | 0 |
| `f:xarray/testing/assertions.py:86` | 6788 | 170.68 | 0 | 0.0 | 0 |
| `f:xarray/testing/assertions.py:403` | 5151 | 167.013 | 0 | 0.0 | 0 |

## b1 xarray `4d0300e00c5f50a6590f818524b77177b4fedffe` F: 89.2% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/structure/alignment.py:97` | 11289 | 324.77 | 11289 | 88.2 | 0 |

## b1 xarray `4d0300e00c5f50a6590f818524b77177b4fedffe` S: 89.2% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/structure/alignment.py:97` | 11289 | 324.77 | 11289 | 89.2 | 0 |

## b1 xarray `a8de733b0ab95b3ec99515b1ee99c66fec7d2a6a` F: 91.5% of test time, 9 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/structure/merge.py:202` | 11418 | 332.143 | 9924 | 78.0 | 0 |
| `f:xarray/plot/utils.py:390` | 318 | 13.387 | 69 | 1.0 | 0 |
| `f:xarray/core/indexes.py:1233` | 692 | 7.424 | 43 | 0.0 | 0 |
| `f:xarray/core/resample_cftime.py:76` | 563 | 5.34 | 13 | 0.0 | 0 |
| `f:xarray/core/formatting.py:1016` | 43 | 3.319 | 1 | 0.0 | 0 |

## b1 xarray `a8de733b0ab95b3ec99515b1ee99c66fec7d2a6a` S: 90.6% of test time, 9 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/structure/merge.py:202` | 11418 | 332.143 | 9924 | 82.8 | 0 |
| `f:xarray/plot/utils.py:390` | 318 | 13.387 | 69 | 1.0 | 0 |
| `f:xarray/core/indexes.py:1233` | 692 | 7.424 | 43 | 0.0 | 0 |
| `f:xarray/core/resample_cftime.py:76` | 563 | 5.34 | 13 | 0.0 | 0 |
| `f:xarray/core/formatting.py:1016` | 43 | 3.319 | 1 | 0.0 | 0 |

## b1 xarray `f1738a0d276b158c9be5d334741304c57b3effdd` F: 87.0% of test time, 13 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/indexes.py:685` | 9276 | 304.545 | 8299 | 52.6 | 0 |
| `k:xarray.conventions:is_duck_dask_array` | 2208 | 130.116 | 16 | 0.0 | 0 |
| `f:xarray/conventions.py:109` | 2192 | 130.045 | 0 | 0.0 | 0 |
| `k:xarray.coding.common:_ElementwiseFunctionArray.transpose` | 1074 | 96.793 | 30 | 0.0 | 0 |
| `k:xarray.coding.strings:StackedBytesArray.get_duck_array` | 184 | 20.322 | 2 | 0.0 | 0 |

## b1 xarray `f1738a0d276b158c9be5d334741304c57b3effdd` S: 86.9% of test time, 13 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/indexes.py:685` | 9276 | 304.545 | 8299 | 53.1 | 0 |
| `k:xarray.conventions:is_duck_dask_array` | 2208 | 130.116 | 16 | 0.0 | 0 |
| `f:xarray/conventions.py:109` | 2192 | 130.045 | 0 | 0.0 | 0 |
| `k:xarray.coding.common:_ElementwiseFunctionArray.transpose` | 1074 | 96.793 | 30 | 0.0 | 0 |
| `k:xarray.coding.strings:StackedBytesArray.get_duck_array` | 184 | 20.322 | 2 | 0.0 | 0 |

## b1 xarray `f77862414d7d078f2214d4a546d7fe778d621203` F: 100.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.indexes.range_index:normalize_slice` | 20989 | 382.604 | 20987 | 100.0 | 0 |
| `f:xarray/indexes/range_index.py:81` | 2 | 0.006 | 0 | 0.0 | 0 |

## b1 xarray `f77862414d7d078f2214d4a546d7fe778d621203` S: 100.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.indexes.range_index:normalize_slice` | 20989 | 382.604 | 20987 | 100.0 | 0 |
| `f:xarray/indexes/range_index.py:81` | 2 | 0.006 | 0 | 0.0 | 0 |

## b1b mwaskom__seaborn `mwaskom__seaborn-3394` R: 80.1% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:seaborn/_oldcore.py:1475` | 1133 | 194.467 | 323 | 21.2 | 0 |
| `f:seaborn/_oldcore.py:1099` | 810 | 137.19 | 0 | 0.0 | 0 |
| `f:seaborn/_core/plot.py:1277` | 231 | 22.407 | 25 | 1.1 | 0 |
| `f:seaborn/_core/rules.py:38` | 442 | 21.154 | 236 | 0.7 | 1 |

## b1b pydata__xarray `pydata__xarray-3239` R: 100.0% of test time, 13 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.merge:_VALID_COMPAT` | 5721 | 12.004 | 3548 | 22.5 | 0 |
| `f:xarray/core/merge.py:74` | 1590 | 7.001 | 0 | 0.0 | 0 |
| `k:xarray.core.concat:_VALID_COMPAT` | 495 | 3.012 | 0 | 0.0 | 0 |
| `f:xarray/core/concat.py:12` | 193 | 1.422 | 0 | 0.0 | 0 |
| `k:xarray.core.concat:unique_variable` | 193 | 1.422 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-3338` R: 64.4% of test time, 8 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.groupby:ALL_DIMS` | 1672 | 8.61 | 1646 | 62.6 | 0 |
| `k:xarray.core.groupby:GroupBy.dims` | 73 | 0.321 | 0 | 0.0 | 0 |
| `k:xarray.core.groupby:GroupBy._dims` | 73 | 0.321 | 0 | 0.0 | 0 |
| `f:xarray/core/groupby.py:254` | 73 | 0.321 | 0 | 0.0 | 0 |
| `f:xarray/core/groupby.py:760` | 13 | 0.079 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-3733` R: 68.2% of test time, 14 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.dataset:Dataset.polyfit` | 1814 | 8.098 | 0 | 0.0 | 0 |
| `k:xarray.core.dataarray:DataArray.polyfit` | 1814 | 8.098 | 0 | 0.0 | 0 |
| `k:xarray.core.dask_array_ops:least_squares` | 792 | 4.959 | 0 | 0.0 | 0 |
| `k:xarray.core.nputils:least_squares` | 792 | 4.959 | 0 | 0.0 | 0 |
| `k:xarray.core.duck_array_ops:least_squares` | 792 | 4.959 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-3812` R: 100.0% of test time, 9 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.dataset:OPTIONS` | 5864 | 14.018 | 0 | 0.0 | 0 |
| `k:xarray.core.computation:OPTIONS` | 5864 | 14.018 | 0 | 0.0 | 0 |
| `k:xarray.core.arithmetic:OPTIONS` | 5864 | 14.018 | 0 | 0.0 | 0 |
| `k:xarray.core.common:OPTIONS` | 5864 | 14.018 | 0 | 0.0 | 0 |
| `k:xarray.backends.file_manager:OPTIONS` | 5864 | 14.018 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-3976` R: 74.2% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.dataarray:MergeError` | 2954 | 9.726 | 2954 | 74.2 | 1 |

## b1b pydata__xarray `pydata__xarray-4423` R: 100.0% of test time, 83 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.duck_array_ops:var` | 7095 | 57.883 | 0 | 0.0 | 0 |
| `k:xarray.core.duck_array_ops:min` | 7095 | 57.883 | 0 | 0.0 | 0 |
| `k:xarray.core.duck_array_ops:_mean` | 7095 | 57.883 | 0 | 0.0 | 0 |
| `k:xarray.core.duck_array_ops:sum` | 7095 | 57.883 | 0 | 0.0 | 0 |
| `k:xarray.core.duck_array_ops:prod` | 7095 | 57.883 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-4442` R: 100.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.coordinates:np` | 10310 | 60.197 | 9628 | 91.5 | 0 |
| `f:xarray/core/coordinates.py:80` | 682 | 5.275 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-4510` R: 51.8% of test time, 38 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.rolling:Rolling.mean.__doc__` | 2003 | 14.588 | 0 | 0.0 | 0 |
| `k:xarray.core.rolling:Rolling.count.__doc__` | 2003 | 14.588 | 0 | 0.0 | 0 |
| `k:xarray.core.rolling:Rolling.var.__doc__` | 2003 | 14.588 | 0 | 0.0 | 0 |
| `k:xarray.core.rolling:Rolling.min.__doc__` | 2003 | 14.588 | 0 | 0.0 | 0 |
| `k:xarray.core.rolling:Rolling.prod.__doc__` | 2003 | 14.588 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-4750` R: 100.0% of test time, 13 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.dataset:OPTIONS` | 7421 | 33.587 | 0 | 0.0 | 0 |
| `k:xarray.core.computation:OPTIONS` | 7421 | 33.587 | 0 | 0.0 | 0 |
| `k:xarray.core.arithmetic:OPTIONS` | 7421 | 33.587 | 0 | 0.0 | 0 |
| `k:xarray.core.common:OPTIONS` | 7421 | 33.587 | 0 | 0.0 | 0 |
| `k:xarray.backends.file_manager:OPTIONS` | 7421 | 33.587 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-4767` R: 57.4% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/utils.py:793` | 2060 | 21.255 | 1057 | 22.6 | 3 |
| `f:xarray/core/utils.py:841` | 1538 | 14.406 | 0 | 0.0 | 0 |
| `f:xarray/core/utils.py:747` | 1540 | 14.406 | 0 | 0.0 | 0 |
| `k:xarray.core.utils:drop_missing_dims` | 1540 | 14.406 | 0 | 0.0 | 0 |
| `f:xarray/core/dataarray.py:2123` | 249 | 2.062 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-4819` R: 61.9% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.dataarray:DataArray.drop_isel` | 2557 | 32.027 | 0 | 0.0 | 0 |
| `k:xarray.core.dataset:Dataset.drop_isel` | 2557 | 32.027 | 0 | 0.0 | 0 |
| `f:xarray/core/dataset.py:4002` | 6 | 0.021 | 2 | 0.0 | 1 |
| `f:xarray/core/dataset.py:4063` | 1 | 0.003 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-4827` R: 66.4% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.merge:equivalent` | 2997 | 42.259 | 3 | 0.0 | 0 |
| `f:xarray/core/merge.py:495` | 2994 | 42.257 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-5233` R: 100.0% of test time, 43 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.coding.cftime_offsets:date_range` | 7297 | 24.913 | 0 | 0.0 | 0 |
| `k:xarray.coding.cftime_offsets:_is_standard_calendar` | 7297 | 24.913 | 0 | 0.0 | 0 |
| `k:xarray.coding.cftime_offsets:pd` | 7297 | 24.913 | 0 | 0.0 | 0 |
| `k:xarray.core.dataset:CFTimeIndex` | 655 | 6.139 | 0 | 0.0 | 0 |
| `k:xarray.coding.times:_should_cftime_be_used` | 1660 | 2.868 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-5731` R: 90.9% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.pycompat:is_dask_collection` | 2529 | 18.492 | 30 | 0.1 | 0 |
| `f:xarray/core/pycompat.py:55` | 2495 | 18.472 | 0 | 0.0 | 0 |
| `f:xarray/core/pycompat.py:46` | 2433 | 18.447 | 0 | 0.0 | 0 |
| `k:xarray.core.parallel:is_dask_collection` | 696 | 9.469 | 0 | 0.0 | 0 |
| `f:xarray/core/computation.py:1339` | 129 | 3.085 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-6400` R: 100.0% of test time, 23 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.dataset:OPTIONS` | 7671 | 37.516 | 0 | 0.0 | 0 |
| `k:xarray.core.computation:OPTIONS` | 7671 | 37.516 | 0 | 0.0 | 0 |
| `k:xarray.core.arithmetic:OPTIONS` | 7671 | 37.516 | 0 | 0.0 | 0 |
| `k:xarray.core.common:OPTIONS` | 7671 | 37.516 | 0 | 0.0 | 0 |
| `k:xarray.backends.file_manager:OPTIONS` | 7671 | 37.516 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-6798` R: 94.5% of test time, 13 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.coordinates:Coordinates._maybe_drop_multiindex_coords` | 6891 | 133.946 | 0 | 0.0 | 0 |
| `k:xarray.core.indexes:Indexes.copy` | 6539 | 132.187 | 263 | 0.4 | 0 |
| `k:xarray.core.coordinates:drop_coords` | 4715 | 118.553 | 115 | 0.3 | 0 |
| `k:xarray.core.coordinates:DataArrayCoordinates._maybe_drop_multiindex_coords` | 5576 | 115.434 | 0 | 0.0 | 0 |
| `k:xarray.core.coordinates:DatasetCoordinates._maybe_drop_multiindex_coords` | 3863 | 97.289 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-6857` R: 80.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/alignment.py:491` | 4296 | 110.653 | 4294 | 80.6 | 1 |
| `f:xarray/core/alignment.py:457` | 5 | 0.045 | 3 | 0.0 | 1 |

## b1b pydata__xarray `pydata__xarray-6971` R: 100.0% of test time, 16 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray:indexes` | 12412 | 123.083 | 4720 | 5.8 | 0 |
| `k:xarray.core.dataarray:DataArray.drop_indexes` | 5919 | 107.495 | 0 | 0.0 | 0 |
| `k:xarray.core.dataset:Dataset.drop_indexes` | 5908 | 107.473 | 0 | 0.0 | 0 |
| `f:xarray/core/indexes.py:975` | 5846 | 93.919 | 0 | 0.0 | 0 |
| `f:xarray/core/indexes.py:258` | 5702 | 93.563 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-7052` R: 94.0% of test time, 23 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.plot.utils:T` | 11342 | 125.282 | 7986 | 39.4 | 0 |
| `k:xarray.plot:__doc__` | 2071 | 63.115 | 0 | 0.0 | 0 |
| `k:xarray.plot.dataset_plot:_Dataset_PlotMethods.streamplot.__doc__` | 1902 | 62.383 | 0 | 0.0 | 0 |
| `k:xarray.plot.dataset_plot:streamplot.__doc__` | 1902 | 62.383 | 0 | 0.0 | 0 |
| `k:xarray.plot:contour.__doc__` | 1902 | 62.383 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-7105` R: 95.8% of test time, 17 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.indexes:safe_cast_to_index` | 7746 | 178.12 | 40 | 0.1 | 0 |
| `k:xarray.core.indexes:_maybe_cast_to_cftimeindex` | 7706 | 177.938 | 0 | 0.0 | 0 |
| `k:xarray.core.variable:Variable._to_index` | 7654 | 177.886 | 7 | 0.0 | 0 |
| `k:xarray.core.dataarray:DataArray._to_index` | 7024 | 172.131 | 0 | 0.0 | 0 |
| `k:xarray.core.alignment:safe_cast_to_index` | 5724 | 165.458 | 0 | 0.0 | 0 |

## b1b pydata__xarray `pydata__xarray-7347` R: 62.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/merge.py:319` | 4343 | 73.719 | 3510 | 51.4 | 0 |
| `f:xarray/core/merge.py:545` | 833 | 13.443 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-10048` R: 56.8% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/writers/html5.py:386` | 166 | 32.428 | 166 | 47.6 | 1 |
| `f:sphinx/writers/html.py:431` | 2 | 1.209 | 2 | 1.9 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-10067` R: 95.9% of test time, 20 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.config:Config.config_values` | 1369 | 53.587 | 48 | 0.0 | 0 |
| `f:sphinx/environment/__init__.py:260` | 1319 | 53.565 | 0 | 0.0 | 0 |
| `f:sphinx/application.py:265` | 1320 | 53.524 | 0 | 0.0 | 0 |
| `k:sphinx.util.i18n:warnings` | 1319 | 53.522 | 0 | 0.0 | 0 |
| `k:sphinx.util.i18n:RemovedInSphinx70Warning` | 1319 | 53.522 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-10207` R: 76.3% of test time, 11 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.writers.html:HTMLWriter.settings_spec` | 170 | 28.463 | 158 | 38.9 | 0 |
| `k:sphinx.ext.autodoc.directive:AUTODOC_DEFAULT_OPTIONS` | 200 | 11.929 | 60 | 0.9 | 0 |
| `f:sphinx/ext/autodoc/__init__.py:1772` | 116 | 11.379 | 0 | 0.0 | 0 |
| `f:sphinx/util/typing.py:53` | 104 | 9.266 | 0 | 0.0 | 0 |
| `f:sphinx/util/typing.py:116` | 44 | 7.64 | 1 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-10481` R: 94.8% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/config.py:158` | 1338 | 55.518 | 1338 | 87.0 | 2 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-10492` R: 94.6% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/config.py:158` | 1338 | 63.731 | 1338 | 78.7 | 1 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-10504` R: 57.7% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/builders/html/transforms.py:41` | 196 | 28.546 | 196 | 49.0 | 1 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-10807` R: 95.2% of test time, 32 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.config:Config.config_values` | 1404 | 70.092 | 721 | 2.0 | 0 |
| `k:sphinx.domains.javascript:nested_parse_with_titles` | 525 | 64.626 | 0 | 0.0 | 0 |
| `k:sphinx.domains.javascript:switch_source_input` | 525 | 64.626 | 0 | 0.0 | 0 |
| `k:sphinx.domains.python:switch_source_input` | 525 | 64.626 | 0 | 0.0 | 0 |
| `k:sphinx.domains.python:nested_parse_with_titles` | 525 | 64.626 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-10819` R: 58.4% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.search:split_into` | 182 | 41.363 | 15 | 3.1 | 0 |
| `f:sphinx/search/__init__.py:238` | 168 | 36.079 | 1 | 0.0 | 0 |
| `f:sphinx/search/__init__.py:416` | 167 | 36.078 | 0 | 0.0 | 0 |
| `f:sphinx/search/__init__.py:369` | 163 | 35.358 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-11109` R: 93.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/domains/python.py:1513` | 1367 | 67.871 | 1321 | 74.1 | 0 |
| `f:sphinx/domains/python.py:131` | 46 | 14.168 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-11192` R: 59.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/builders/html/__init__.py:674` | 181 | 35.299 | 0 | 0.0 | 0 |
| `f:sphinx/builders/html/__init__.py:657` | 181 | 35.299 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-11311` R: 93.8% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.addnodes:SIG_ELEMENTS` | 1515 | 60.35 | 898 | 4.6 | 0 |
| `f:sphinx/transforms/post_transforms/__init__.py:239` | 439 | 54.676 | 0 | 0.0 | 0 |
| `k:sphinx.addnodes:__annotations__` | 235 | 14.427 | 13 | 0.0 | 0 |
| `f:sphinx/transforms/post_transforms/__init__.py:262` | 11 | 0.007 | 0 | 0.0 | 0 |
| `k:sphinx.addnodes:desc_sig_element.__init_subclass__` | 1 | 0.0 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-11445` R: 56.2% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.util.rst:FIELD_NAME_RE` | 444 | 57.03 | 0 | 0.0 | 0 |
| `f:sphinx/util/rst.py:73` | 444 | 57.03 | 0 | 0.0 | 0 |
| `k:sphinx.util.rst:Body` | 444 | 57.03 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-11489` R: 95.7% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/builders/linkcheck.py:605` | 1443 | 66.161 | 1409 | 91.7 | 0 |
| `f:sphinx/builders/linkcheck.py:255` | 34 | 2.866 | 0 | 0.0 | 0 |
| `f:sphinx/builders/linkcheck.py:362` | 28 | 2.853 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-11502` R: 68.0% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/transforms/i18n.py:339` | 442 | 58.646 | 442 | 68.0 | 1 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-11503` R: 99.8% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.util.requests:_Session` | 1605 | 91.781 | 1562 | 89.4 | 0 |
| `k:sphinx.util.requests:_Session.request` | 37 | 9.551 | 0 | 0.0 | 0 |
| `f:sphinx/util/requests.py:49` | 37 | 9.551 | 0 | 0.0 | 0 |
| `f:sphinx/util/requests.py:32` | 10 | 6.902 | 0 | 0.0 | 0 |
| `k:sphinx.util.requests:_Session.__mro__` | 9 | 6.899 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-11510` R: 88.4% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.directives.other:StateMachine` | 668 | 52.54 | 0 | 0.0 | 0 |
| `k:sphinx.directives.other:os_path` | 668 | 52.54 | 0 | 0.0 | 0 |
| `f:sphinx/directives/other.py:373` | 15 | 9.043 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-7961` R: 95.9% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/ext/mathjax.py:91` | 1126 | 52.915 | 1126 | 86.9 | 1 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-8284` R: 97.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/builders/manpage.py:118` | 1143 | 65.693 | 1143 | 79.6 | 5 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-8599` R: 96.5% of test time, 8 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/builders/html/__init__.py:1225` | 1222 | 58.697 | 2 | 0.0 | 0 |
| `f:sphinx/builders/html/__init__.py:1208` | 1220 | 58.684 | 0 | 0.0 | 0 |
| `f:sphinx/writers/html5.py:358` | 142 | 28.826 | 0 | 0.0 | 0 |
| `f:sphinx/writers/html5.py:60` | 142 | 28.826 | 0 | 0.0 | 0 |
| `f:sphinx/writers/html5.py:301` | 130 | 27.346 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-8620` R: 53.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/builders/html/transforms.py:42` | 135 | 31.163 | 135 | 39.9 | 2 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-8621` R: 87.6% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.builders.html.transforms:KeyboardTransform.pattern` | 340 | 39.455 | 340 | 62.4 | 2 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-8627` R: 52.4% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.util.typing:Struct` | 210 | 20.695 | 135 | 21.2 | 0 |
| `f:sphinx/util/typing.py:90` | 30 | 6.395 | 0 | 0.0 | 0 |
| `f:sphinx/util/typing.py:288` | 51 | 4.313 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-8674` R: 96.2% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.config:convert_highlight_options` | 1214 | 60.75 | 1 | 0.0 | 0 |
| `f:sphinx/config.py:500` | 1213 | 60.731 | 0 | 0.0 | 0 |
| `f:sphinx/config.py:370` | 1211 | 60.72 | 0 | 0.0 | 0 |
| `f:sphinx/writers/html5.py:384` | 30 | 11.187 | 0 | 0.0 | 0 |
| `f:sphinx/writers/latex.py:1738` | 30 | 4.369 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-8679` R: 69.5% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/domains/std.py:725` | 323 | 34.547 | 323 | 60.5 | 1 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-8697` R: 67.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.environment:posixpath` | 324 | 30.568 | 268 | 34.0 | 0 |
| `f:sphinx/environment/__init__.py:346` | 56 | 12.577 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-8707` R: 95.0% of test time, 17 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.viewcode:ViewcodeAnchorTransform` | 1219 | 59.93 | 783 | 8.2 | 0 |
| `k:sphinx.ext.viewcode:is_supported_builder` | 438 | 54.626 | 2 | 0.0 | 0 |
| `k:sphinx.ext.viewcode:ViewcodeAnchorTransform.__mro__` | 12 | 1.286 | 0 | 0.0 | 0 |
| `f:sphinx/ext/viewcode.py:156` | 12 | 1.286 | 0 | 0.0 | 0 |
| `k:sphinx.ext.viewcode:viewcode_anchor` | 12 | 1.286 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-8719` R: 84.6% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.builders.html.transforms:KeyboardTransform.is_multiwords_key` | 350 | 46.07 | 204 | 31.6 | 0 |
| `f:sphinx/builders/html/transforms.py:49` | 146 | 25.347 | 0 | 0.0 | 0 |
| `k:sphinx.builders.html.transforms:KeyboardTransform.multiwords_keys` | 146 | 25.347 | 0 | 0.0 | 0 |
| `f:sphinx/builders/html/transforms.py:73` | 4 | 0.008 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-9711` R: 94.8% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/extension.py:44` | 1286 | 59.128 | 0 | 0.0 | 0 |
| `k:sphinx.extension:Version` | 1286 | 59.128 | 0 | 0.0 | 0 |
| `k:sphinx.extension:InvalidVersion` | 1286 | 59.128 | 0 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-9828` R: 95.8% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.config:Config.config_values` | 1341 | 52.821 | 49 | 0.1 | 0 |
| `f:sphinx/application.py:272` | 1292 | 52.777 | 0 | 0.0 | 0 |
| `f:sphinx/builders/__init__.py:209` | 163 | 20.473 | 0 | 0.0 | 0 |
| `f:sphinx/util/i18n.py:62` | 11 | 3.239 | 1 | 0.0 | 0 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-9829` R: 62.5% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/ext/mathjax.py:73` | 161 | 31.181 | 161 | 52.6 | 1 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-9982` R: 65.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/util/logging.py:114` | 212 | 37.936 | 212 | 54.6 | 2 |

## b1b sphinx-doc__sphinx `sphinx-doc__sphinx-9997` R: 55.2% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/domains/python.py:1480` | 106 | 25.413 | 69 | 27.2 | 0 |
| `f:sphinx/util/inspect.py:746` | 155 | 11.21 | 91 | 2.4 | 0 |
| `f:sphinx/domains/python.py:128` | 39 | 8.341 | 0 | 0.0 | 0 |
| `f:sphinx/domains/python.py:83` | 39 | 8.341 | 0 | 0.0 | 0 |
| `f:sphinx/util/typing.py:302` | 72 | 2.384 | 14 | 0.0 | 0 |

## b1b sympy__sympy `sympy__sympy-21432` R: 84.5% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/functions/elementary/complexes.py:528` | 1336 | 1254.695 | 534 | 7.7 | 0 |
| `f:sympy/simplify/powsimp.py:487` | 1035 | 1187.375 | 325 | 4.1 | 0 |
| `f:sympy/functions/elementary/complexes.py:747` | 630 | 949.731 | 121 | 0.7 | 1 |

## b1b sympy__sympy `sympy__sympy-21586` R: 59.8% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/core/assumptions.py:352` | 1012 | 840.989 | 917 | 32.2 | 1 |
| `f:sympy/parsing/sympy_parser.py:540` | 523 | 430.005 | 0 | 0.0 | 0 |
| `f:sympy/parsing/sympy_parser.py:916` | 524 | 430.005 | 1 | 0.0 | 0 |
| `k:sympy.parsing.sympy_parser:Function` | 523 | 430.005 | 0 | 0.0 | 0 |
| `k:sympy.abc:_clash2` | 51 | 0.083 | 0 | 0.0 | 0 |

## b1b sympy__sympy `sympy__sympy-21614` R: 72.1% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.core.function:Derivative.kind` | 1921 | 1184.658 | 1918 | 71.9 | 0 |
| `f:sympy/core/function.py:1710` | 2 | 0.007 | 0 | 0.0 | 0 |

## b1b sympy__sympy `sympy__sympy-22706` R: 76.9% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/printing/str.py:265` | 1382 | 1222.516 | 1382 | 75.7 | 1 |

## b3 pydata__xarray `pydata__xarray-4759::test/20250131_amazon-q-developer-agent-` A: 62.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/merge.py:462` | 2906 | 24.328 | 2504 | 46.0 | 12 |
| `f:xarray/core/variable.py:1699` | 432 | 6.068 | 30 | 0.3 | 3 |

## b3 pydata__xarray `pydata__xarray-4759::test/20251027_salesforce_SAGE` A: 80.6% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/indexing.py:1396` | 4972 | 31.523 | 4687 | 74.4 | 4 |
| `f:xarray/core/variable.py:2496` | 140 | 1.51 | 0 | 0.0 | 0 |
| `f:xarray/core/alignment.py:484` | 175 | 0.877 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-4940::test/20240620_sweagent_claude3.5sonnet` A: 88.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/dataset.py:187` | 4582 | 40.928 | 4452 | 84.7 | 4 |
| `f:xarray/core/dataset.py:4629` | 130 | 1.472 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-5126::test/20240728_sweagent_gpt4o` A: 100.0% of test time, 12 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.formatting:OPTIONS` | 6944 | 15.314 | 0 | 0.0 | 0 |
| `k:xarray.coding.cftimeindex:OPTIONS` | 6944 | 15.314 | 0 | 0.0 | 0 |
| `k:xarray.core.arithmetic:OPTIONS` | 6944 | 15.314 | 0 | 0.0 | 0 |
| `k:xarray.core.options:OPTIONS` | 6944 | 15.314 | 0 | 0.0 | 0 |
| `k:xarray.core.computation:OPTIONS` | 6944 | 15.314 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-6386::test/20240820_honeycomb` A: 100.0% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:xarray.core.dataset:xr` | 7514 | 24.423 | 7419 | 93.8 | 8 |
| `k:xarray.core.dataset:Dataset._groupby_cls` | 95 | 1.618 | 0 | 0.0 | 0 |
| `f:xarray/core/groupby.py:989` | 35 | 0.798 | 0 | 0.0 | 0 |
| `f:xarray/core/resample.py:255` | 6 | 0.433 | 0 | 0.0 | 0 |
| `k:xarray.core.resample:DatasetResample.__getattr__` | 6 | 0.433 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-6798::test/20251219_sonar-foundation-agent_cl` A: 87.8% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/merge.py:208` | 5622 | 80.424 | 0 | 0.0 | 0 |
| `f:xarray/core/merge.py:176` | 5622 | 80.424 | 0 | 0.0 | 0 |
| `f:xarray/core/coordinates.py:284` | 618 | 10.228 | 0 | 0.0 | 0 |
| `f:xarray/core/coordinates.py:357` | 360 | 1.988 | 0 | 0.0 | 0 |
| `f:xarray/core/coordinates.py:386` | 36 | 0.524 | 1 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-6857::test/20240620_sweagent_claude3.5sonnet` A: 76.3% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/dataarray.py:447` | 5826 | 65.771 | 5826 | 76.3 | 5034 |

## b3 pydata__xarray `pydata__xarray-6857::test/20240820_honeycomb` A: 59.0% of test time, 19 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/dataarray.py:3523` | 2570 | 50.219 | 0 | 0.0 | 0 |
| `f:xarray/core/_typed_ops.py:244` | 1616 | 31.969 | 0 | 0.0 | 0 |
| `f:xarray/core/_typed_ops.py:217` | 509 | 15.603 | 0 | 0.0 | 0 |
| `f:xarray/core/_typed_ops.py:211` | 346 | 10.751 | 0 | 0.0 | 0 |
| `f:xarray/core/_typed_ops.py:208` | 427 | 9.985 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-6889::test/20240620_sweagent_claude3.5sonnet` A: 88.4% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/alignment.py:181` | 5694 | 71.64 | 0 | 0.0 | 0 |
| `f:xarray/core/alignment.py:243` | 5694 | 71.64 | 0 | 0.0 | 0 |
| `f:xarray/core/alignment.py:768` | 5427 | 65.81 | 0 | 0.0 | 0 |
| `f:xarray/core/concat.py:288` | 539 | 7.306 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-6889::test/20240820_honeycomb` A: 88.4% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/alignment.py:181` | 5694 | 71.64 | 0 | 0.0 | 0 |
| `f:xarray/core/alignment.py:243` | 5694 | 71.64 | 0 | 0.0 | 0 |
| `f:xarray/core/alignment.py:359` | 5694 | 71.64 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-6889::test/20241103_OpenHands-CodeAct-2.1-son` A: 89.5% of test time, 8 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/alignment.py:287` | 5694 | 71.64 | 2048 | 18.4 | 0 |
| `f:xarray/core/indexes.py:430` | 3660 | 53.108 | 305 | 1.1 | 302 |
| `f:xarray/core/alignment.py:328` | 2703 | 48.432 | 0 | 0.0 | 0 |
| `f:xarray/core/indexes.py:1296` | 2703 | 48.432 | 0 | 0.0 | 0 |
| `f:xarray/core/indexes.py:1257` | 1843 | 34.725 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-6938::verified/20241125_enginelabs` A: 74.1% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/variable.py:547` | 5715 | 69.251 | 5713 | 74.1 | 3187 |
| `f:xarray/core/dataset.py:3688` | 2 | 0.006 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-6992::verified/20240820_honeycomb` A: 55.3% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/dataset.py:360` | 2945 | 53.934 | 1851 | 32.4 | 575 |
| `f:xarray/core/dataset.py:367` | 1106 | 22.185 | 12 | 0.0 | 5 |
| `f:xarray/core/dataset.py:378` | 1 | 0.001 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-7101::test/20240728_sweagent_gpt4o` A: 64.9% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/dataset.py:576` | 4170 | 61.887 | 3774 | 61.3 | 0 |
| `f:xarray/core/coordinates.py:389` | 346 | 2.283 | 25 | 0.1 | 22 |
| `f:xarray/core/common.py:468` | 303 | 1.665 | 2 | 0.0 | 0 |
| `f:xarray/core/dataset.py:1363` | 56 | 0.616 | 2 | 0.0 | 0 |
| `f:xarray/core/dataset.py:4458` | 45 | 0.42 | 4 | 0.0 | 3 |

## b3 pydata__xarray `pydata__xarray-7112::test/20241121_autocoderover-v2.0-claude` A: 50.3% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/dataarray.py:1104` | 2798 | 48.028 | 2782 | 50.3 | 2744 |
| `f:xarray/core/dataarray.py:1187` | 16 | 0.029 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-7150::test/20241103_OpenHands-CodeAct-2.1-son` A: 88.2% of test time, 5 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/variable.py:2788` | 6467 | 80.609 | 3809 | 28.9 | 0 |
| `k:xarray.coding:__doc__` | 2071 | 37.176 | 77 | 0.1 | 0 |
| `f:xarray/backends/api.py:235` | 1091 | 19.15 | 0 | 0.0 | 0 |
| `f:xarray/backends/api.py:338` | 1091 | 19.15 | 0 | 0.0 | 0 |
| `f:xarray/core/variable.py:2808` | 4 | 0.003 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-7229::verified/20241105_nfactorial` A: 54.7% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/computation.py:214` | 2842 | 56.185 | 0 | 0.0 | 0 |
| `f:xarray/core/computation.py:285` | 2779 | 55.851 | 0 | 0.0 | 0 |
| `f:xarray/core/computation.py:446` | 186 | 7.841 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-7229::verified/20241212_google_jules_gemini_2` A: 54.4% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/computation.py:285` | 2779 | 55.851 | 2779 | 54.4 | 7 |

## b3 pydata__xarray `pydata__xarray-7229::verified/20250726_mini-v1.0.0_gemini-2.` A: 54.7% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/computation.py:285` | 2779 | 55.851 | 2656 | 47.0 | 12 |
| `f:xarray/core/computation.py:446` | 186 | 7.841 | 63 | 0.3 | 12 |

## b3 pydata__xarray `pydata__xarray-7347::test/20250605_atlassian-rovo-dev` A: 89.8% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/indexes.py:1275` | 5638 | 90.258 | 1824 | 20.6 | 0 |
| `f:xarray/core/indexes.py:540` | 3641 | 69.189 | 2 | 0.0 | 0 |
| `f:xarray/core/coordinates.py:166` | 833 | 12.101 | 14 | 0.0 | 4 |

## b3 pydata__xarray `pydata__xarray-7393::verified/20240728_sweagent_gpt4o` A: 83.3% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/indexes.py:158` | 6831 | 97.072 | 6759 | 82.7 | 70 |
| `f:xarray/core/variable.py:1677` | 74 | 0.711 | 4 | 0.0 | 2 |
| `f:xarray/core/indexes.py:686` | 49 | 0.634 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-7393::verified/20241125_marscode-agent-dev` A: 83.3% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/indexes.py:158` | 6831 | 97.072 | 6782 | 82.8 | 41 |
| `f:xarray/core/indexes.py:686` | 49 | 0.634 | 0 | 0.0 | 0 |

## b3 pydata__xarray `pydata__xarray-7393::verified/20250715_qodo_command` A: 74.4% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:xarray/core/indexes.py:290` | 6246 | 86.857 | 6157 | 73.7 | 5 |
| `f:xarray/core/indexes.py:686` | 49 | 0.634 | 0 | 0.0 | 0 |
| `f:xarray/core/indexing.py:1533` | 53 | 0.262 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-10325::lite/20240725_opendevin_codeact_v1` A: 100.0% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/ext/autodoc/__init__.py:667` | 130 | 9.316 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/__init__.py:1698` | 108 | 9.072 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/__init__.py:112` | 19 | 5.493 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-` A: 81.7% of test time, 41 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/writers/html5.py:650` | 170 | 20.381 | 82 | 15.5 | 6 |
| `f:sphinx/transforms/post_transforms/code.py:70` | 97 | 15.789 | 0 | 0.0 | 0 |
| `f:sphinx/transforms/post_transforms/code.py:106` | 97 | 15.789 | 0 | 0.0 | 0 |
| `f:sphinx/writers/html5.py:461` | 75 | 12.568 | 0 | 0.0 | 0 |
| `f:sphinx/writers/html5.py:403` | 34 | 6.924 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-10481::test/20240728_sweagent_gpt4o` A: 94.8% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/config.py:145` | 1384 | 42.061 | 28 | 0.1 | 0 |
| `f:sphinx/config.py:158` | 1338 | 42.023 | 1 | 0.0 | 0 |
| `f:sphinx/config.py:412` | 1349 | 42.018 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-10481::test/20240820_honeycomb` A: 94.8% of test time, 14 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.config:Config.config_values` | 1385 | 42.061 | 24 | 0.0 | 0 |
| `f:sphinx/config.py:224` | 1359 | 42.045 | 0 | 0.0 | 0 |
| `f:sphinx/application.py:130` | 1332 | 42.02 | 0 | 0.0 | 0 |
| `f:sphinx/application.py:258` | 1332 | 42.02 | 0 | 0.0 | 0 |
| `f:sphinx/config.py:412` | 1349 | 42.018 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent` A: 93.7% of test time, 6 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/environment/__init__.py:513` | 419 | 43.423 | 56 | 7.4 | 0 |
| `f:sphinx/environment/__init__.py:522` | 285 | 35.15 | 0 | 0.0 | 0 |
| `f:sphinx/environment/__init__.py:626` | 290 | 31.87 | 0 | 0.0 | 0 |
| `f:sphinx/environment/__init__.py:94` | 620 | 27.024 | 384 | 5.4 | 0 |
| `f:sphinx/environment/adapters/toctree.py:41` | 147 | 20.965 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20250226_swerl_llama3_70b` A: 54.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/environment/adapters/toctree.py:41` | 147 | 20.965 | 53 | 9.7 | 4 |
| `f:sphinx/directives/other.py:79` | 142 | 19.218 | 48 | 6.3 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm` A: 54.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/environment/adapters/toctree.py:41` | 147 | 20.965 | 53 | 9.7 | 6 |
| `f:sphinx/directives/other.py:79` | 142 | 19.218 | 48 | 6.3 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-10807::test/20241103_OpenHands-CodeAct-2.` A: 94.8% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.domains.python:PythonDomain.directives` | 1350 | 42.608 | 1237 | 65.2 | 2 |
| `f:sphinx/ext/autodoc/__init__.py:1016` | 87 | 8.628 | 0 | 0.0 | 0 |
| `f:sphinx/domains/python.py:981` | 56 | 8.339 | 0 | 0.0 | 0 |
| `k:sphinx.domains.python:PyModule.make_old_id` | 44 | 7.735 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11109::test/20240820_honeycomb` A: 94.9% of test time, 8 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/domains/python.py:1509` | 1367 | 45.875 | 1238 | 65.5 | 0 |
| `f:sphinx/domains/python.py:496` | 106 | 13.513 | 0 | 0.0 | 0 |
| `f:sphinx/domains/python.py:256` | 62 | 12.026 | 0 | 0.0 | 0 |
| `f:sphinx/domains/python.py:131` | 46 | 8.469 | 0 | 0.0 | 0 |
| `f:sphinx/domains/python.py:923` | 26 | 7.667 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11109::test/20241103_OpenHands-CodeAct-2.` A: 94.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/domains/python.py:1509` | 1367 | 45.875 | 1321 | 77.3 | 0 |
| `f:sphinx/domains/python.py:131` | 46 | 8.469 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11109::test/20250227_sweagent-claude-3-7-` A: 94.9% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/domains/python.py:1509` | 1367 | 45.875 | 1270 | 74.5 | 0 |
| `f:sphinx/domains/python.py:131` | 46 | 8.469 | 0 | 0.0 | 0 |
| `f:sphinx/util/typing.py:213` | 77 | 1.938 | 18 | 0.0 | 1 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11109::test/20250605_atlassian-rovo-dev` A: 94.9% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/domains/python.py:1509` | 1367 | 45.875 | 1321 | 77.3 | 0 |
| `f:sphinx/domains/python.py:131` | 46 | 8.469 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11311::test/20241103_OpenHands-CodeAct-2.` A: 87.4% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/transforms/post_transforms/__init__.py:239` | 439 | 39.723 | 428 | 87.4 | 0 |
| `f:sphinx/transforms/post_transforms/__init__.py:260` | 11 | 0.007 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11445::lite/20241208_gru` A: 67.8% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/util/rst.py:78` | 447 | 45.741 | 447 | 67.8 | 1 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11445::verified/20241125_enginelabs` A: 67.8% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.util.rst:docinfo_re` | 447 | 45.741 | 447 | 67.8 | 2 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11445::verified/20250520_openhands_devstr` A: 67.8% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/util/rst.py:78` | 447 | 45.741 | 447 | 67.8 | 2 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11445::verified/20250807_mini-v1.7.0_gpt-` A: 94.9% of test time, 90 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.util:__all__` | 1467 | 64.171 | 37 | 0.2 | 0 |
| `k:sphinx.registry:setup` | 1541 | 64.047 | 0 | 0.0 | 0 |
| `k:sphinx.builders.html:setup` | 1541 | 64.047 | 0 | 0.0 | 0 |
| `k:sphinx.registry:SphinxComponentRegistry.create_domains` | 1417 | 63.994 | 0 | 0.0 | 0 |
| `k:sphinx.registry:SphinxComponentRegistry.get_envversion` | 1417 | 63.994 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11503::test/20250131_amazon-q-developer-a` A: 100.0% of test time, 19 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.util.requests:get` | 1701 | 47.838 | 66 | 0.2 | 0 |
| `k:sphinx.util.requests:_USER_AGENT` | 1605 | 47.74 | 0 | 0.0 | 0 |
| `k:sphinx.util.requests:ignore_insecure_warning` | 1605 | 47.74 | 0 | 0.0 | 0 |
| `k:sphinx.util.requests:_get_tls_cacert` | 1605 | 47.74 | 0 | 0.0 | 0 |
| `k:sphinx.util.requests:sphinx` | 1605 | 47.74 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11510::verified/20241212_epam-ai-run-clau` A: 95.2% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/transforms/post_transforms/__init__.py:278` | 1498 | 53.765 | 0 | 0.0 | 0 |
| `k:sphinx.application:builtin_extensions` | 1498 | 53.765 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-11510::verified/20250122_autocoderover-v2` A: 71.5% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/io.py:95` | 521 | 40.28 | 0 | 0.0 | 0 |
| `f:sphinx/io.py:108` | 521 | 40.28 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-9547::test/20250227_sweagent-claude-3-7-2` A: 96.5% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.domains.c:_macroKeywords` | 1296 | 37.546 | 1243 | 60.0 | 0 |
| `k:sphinx.domains.c:DefinitionParser._simple_fundamental_types` | 53 | 11.319 | 0 | 0.0 | 0 |
| `f:sphinx/domains/c.py:2558` | 31 | 5.125 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-9602::test/20250227_sweagent-claude-3-7-2` A: 50.0% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/domains/python.py:1383` | 104 | 14.98 | 80 | 26.0 | 3 |
| `f:sphinx/domains/python.py:83` | 37 | 5.043 | 13 | 0.9 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-9828::test/20240728_sweagent_gpt4o` A: 96.1% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/application.py:272` | 1292 | 40.617 | 1126 | 51.6 | 39 |
| `f:sphinx/builders/__init__.py:209` | 163 | 16.33 | 0 | 0.0 | 0 |
| `f:sphinx/util/i18n.py:62` | 11 | 2.17 | 1 | 0.0 | 1 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-9828::test/20240820_honeycomb` A: 96.2% of test time, 10 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.config:Config.config_values` | 1341 | 40.652 | 22 | 0.0 | 0 |
| `f:sphinx/config.py:231` | 1317 | 40.639 | 0 | 0.0 | 0 |
| `f:sphinx/application.py:272` | 1292 | 40.617 | 0 | 0.0 | 0 |
| `f:sphinx/util/i18n.py:115` | 794 | 38.3 | 0 | 0.0 | 0 |
| `f:sphinx/util/i18n.py:80` | 794 | 38.3 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-9829::test/20240820_honeycomb` A: 96.1% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sphinx/ext/mathjax.py:101` | 1290 | 37.518 | 1129 | 35.3 | 65 |
| `f:sphinx/ext/mathjax.py:73` | 161 | 21.813 | 0 | 0.0 | 0 |
| `f:sphinx/builders/html/__init__.py:985` | 161 | 21.813 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-9931::test/20240620_sweagent_claude3.5son` A: 96.3% of test time, 7 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.ext.autodoc.typehints:setup` | 1485 | 45.191 | 119 | 0.1 | 0 |
| `k:sphinx.config:Config.config_values` | 1360 | 40.44 | 1 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/__init__.py:2811` | 597 | 13.152 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/typehints.py:176` | 597 | 13.152 | 0 | 0.0 | 0 |
| `f:sphinx/ext/autodoc/typehints.py:40` | 88 | 7.148 | 0 | 0.0 | 0 |

## b3 sphinx-doc__sphinx `sphinx-doc__sphinx-9982::test/20240820_honeycomb` A: 99.5% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sphinx.util.logging:COLOR_MAP` | 1427 | 44.143 | 110 | 5.0 | 0 |
| `f:sphinx/util/logging.py:533` | 1317 | 41.845 | 0 | 0.0 | 0 |

## b3 sympy__sympy `sympy__sympy-20741::test/20240620_sweagent_claude3.5sonnet` A: 99.6% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.matrices.expressions.matadd:rules` | 6563 | 1465.7 | 3671 | 9.9 | 0 |
| `k:sympy.matrices.expressions.matadd:canonicalize` | 2894 | 1320.113 | 3 | 0.0 | 0 |

## b3 sympy__sympy `sympy__sympy-20741::test/20241103_OpenHands-CodeAct-2.1-sonn` A: 99.6% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.matrices.expressions.matadd:rules` | 6563 | 1465.7 | 3671 | 9.9 | 0 |
| `k:sympy.matrices.expressions.matadd:canonicalize` | 2894 | 1320.113 | 3 | 0.0 | 0 |
| `f:sympy/matrices/expressions/matexpr.py:99` | 62 | 4.343 | 0 | 0.0 | 0 |
| `f:sympy/matrices/expressions/matexpr.py:203` | 4 | 0.057 | 0 | 0.0 | 0 |

## b3 sympy__sympy `sympy__sympy-21379::lite/20240806_SuperCoder2.0` A: 57.8% of test time, 21 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.functions.elementary.hyperbolic:cosh.eval` | 452 | 850.653 | 1 | 0.0 | 1 |
| `k:sympy.functions.elementary.hyperbolic:cosh._nargs` | 439 | 850.617 | 0 | 0.0 | 0 |
| `f:sympy/functions/elementary/hyperbolic.py:107` | 429 | 848.681 | 7 | 0.0 | 0 |
| `f:sympy/functions/elementary/hyperbolic.py:301` | 420 | 846.756 | 0 | 0.0 | 0 |
| `k:sympy.functions.elementary.hyperbolic:tanh.eval` | 239 | 226.011 | 157 | 0.3 | 1 |

## b3 sympy__sympy `sympy__sympy-21379::verified/20241202_amazon-q-developer-age` A: 86.0% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/polys/polyutils.py:180` | 1884 | 1298.126 | 975 | 13.1 | 1 |
| `f:sympy/polys/polytools.py:4343` | 1071 | 1160.81 | 60 | 0.6 | 36 |
| `f:sympy/polys/polytools.py:5280` | 598 | 975.733 | 12 | 0.2 | 0 |

## b3 sympy__sympy `sympy__sympy-21432::test/20240728_sweagent_gpt4o` A: 82.9% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/simplify/powsimp.py:595` | 1583 | 1313.477 | 1583 | 82.7 | 9 |

## b3 sympy__sympy `sympy__sympy-21596::verified/20241030_nfactorial` A: 96.3% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.sets.fancysets:Tuple` | 4587 | 1523.065 | 4565 | 95.9 | 0 |
| `f:sympy/sets/fancysets.py:416` | 21 | 3.732 | 0 | 0.0 | 0 |

## b3 sympy__sympy `sympy__sympy-21596::verified/20250117_wandb_programmer_o1_cr` A: 95.6% of test time, 26 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.multipledispatch.core:global_namespace` | 3903 | 1511.02 | 3298 | 74.9 | 0 |
| `k:sympy.sets.handlers.intersection:intersection_sets` | 603 | 314.753 | 0 | 0.0 | 0 |
| `k:sympy.geometry.entity:intersection_sets` | 603 | 314.753 | 0 | 0.0 | 0 |
| `f:sympy/sets/handlers/intersection.py:392` | 384 | 249.475 | 0 | 0.0 | 0 |
| `f:sympy/sets/handlers/intersection.py:458` | 107 | 77.237 | 0 | 0.0 | 0 |

## b3 sympy__sympy `sympy__sympy-22236::test/20240820_honeycomb` A: 75.6% of test time, 2 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/printing/str.py:265` | 1384 | 876.174 | 1381 | 74.6 | 37 |
| `f:sympy/printing/str.py:381` | 20 | 0.035 | 17 | 0.0 | 11 |

## b3 sympy__sympy `sympy__sympy-22456::verified/20250522_tools_claude-4-opus` A: 100.0% of test time, 96 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.codegen.ast:real` | 10228 | 1106.516 | 0 | 0.0 | 0 |
| `k:sympy.printing.fortran:real` | 10228 | 1106.516 | 0 | 0.0 | 0 |
| `k:sympy.printing.c:real` | 10228 | 1106.516 | 0 | 0.0 | 0 |
| `k:sympy.printing.c:integer` | 10228 | 1106.516 | 0 | 0.0 | 0 |
| `k:sympy.codegen.ast:stderr` | 10228 | 1106.516 | 0 | 0.0 | 0 |

## b3 sympy__sympy `sympy__sympy-22706::test/20240820_honeycomb` A: 76.2% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/printing/str.py:265` | 1382 | 881.262 | 1382 | 75.2 | 1 |

## b3 sympy__sympy `sympy__sympy-23534::verified/20240920_solver` A: 78.8% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/core/symbol.py:586` | 2919 | 821.141 | 2919 | 77.7 | 761 |

## b3 sympy__sympy `sympy__sympy-24152::test/20240620_sweagent_claude3.5sonnet` A: 100.0% of test time, 34 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.physics.quantum.tensorproduct:__doc__` | 10638 | 1258.644 | 10324 | 97.7 | 0 |
| `k:sympy.physics.quantum.tensorproduct:TensorProduct.doit` | 269 | 11.428 | 0 | 0.0 | 0 |
| `k:sympy.physics.quantum.tensorproduct:Tr` | 46 | 5.584 | 0 | 0.0 | 0 |
| `k:sympy.physics.quantum.tensorproduct:TensorProduct.flatten` | 208 | 5.361 | 0 | 0.0 | 0 |
| `k:sympy.physics.quantum.tensorproduct:TensorProduct._latex` | 40 | 3.776 | 0 | 0.0 | 0 |

## b3 sympy__sympy `sympy__sympy-24562::verified/20241113_nebius-search-open-wei` A: 82.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/core/numbers.py:1588` | 3053 | 953.302 | 3052 | 81.4 | 7 |

## b3 sympy__sympy `sympy__sympy-24562::verified/20250110_blackboxai_agent_v1.1` A: 82.1% of test time, 1 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/core/numbers.py:1588` | 3053 | 953.302 | 3052 | 81.4 | 2 |

## b3 sympy__sympy `sympy__sympy-24661::verified/20241106_navie-2-gpt4o-sonnet` A: 82.4% of test time, 3 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `f:sympy/core/relational.py:612` | 2606 | 869.578 | 1361 | 28.8 | 29 |
| `f:sympy/core/relational.py:150` | 1564 | 544.545 | 375 | 1.7 | 311 |
| `f:sympy/core/relational.py:763` | 412 | 271.309 | 18 | 0.1 | 2 |

## b3 sympy__sympy `sympy__sympy-24661::verified/20250110_blackboxai_agent_v1.1` A: 99.4% of test time, 4 entities

| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |
|---|---|---|---|---|---|
| `k:sympy.parsing.sympy_parser:standard_transformations` | 9120 | 1074.348 | 5788 | 13.9 | 32 |
| `k:sympy.core.relational:StrictLessThan.__new__` | 2728 | 857.781 | 28 | 0.0 | 0 |
| `f:sympy/core/relational.py:150` | 1564 | 544.545 | 0 | 0.0 | 0 |
| `f:sympy/parsing/sympy_parser.py:911` | 604 | 270.878 | 0 | 0.0 | 0 |

