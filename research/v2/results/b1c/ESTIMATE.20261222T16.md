# B1c estimate update 20261222T16

Written 2026-12-22T16:18:21Z by `b1c_estimate.py` (method in its docstring). Hours only; no tool is compared.

| Project | Machine | Pairs | Rows used | ValueRTS+testmon s/pair | V+T run-h | NameRTS run-h (x V+T) | NameRTS fits memory | NameRTS included | EkstaP run-h | impacted run-h | order run-h | all run-h | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| datasette | cloud | 55 | 46 | 195 | 3.0 | 3.0 (1.02) | yes | yes | 2.8 | 1.8 | 1.8 | 12.5 |  |
| loguru | cloud | 57 | 40 | 176 | 2.8 | 1.6 (0.58) | yes | yes | 1.7 | 1.9 | 1.9 | 9.9 |  |
| pvlib | cloud | 55 | 32 | 231 | 3.5 | 1.5 (0.43) | yes | yes | 1.4 | 1.8 | 1.8 | 10.2 |  |
| pygments | cloud | 57 | 2 | 413 | 6.5 | 0.5 (0.07) | yes | yes | 0.3 | 1.9 | 1.9 | 11.1 |  |
| pylint | cloud | 52 | 23 | 524 | 7.6 | 3.5 (0.47) | yes | yes | 3.3 | 1.7 | 1.7 | 17.9 |  |
| seaborn | cloud | 51 | 37 | 808 | 11.4 | 5.6 (0.49) | yes | yes | 4.8 | 1.7 | 1.7 | 25.2 |  |
| sphinx | cloud | 51 | 22 | 634 | 9.0 | 3.7 (0.41) | yes | yes | 3.0 | 1.7 | 1.7 | 19.1 |  |
| sqlalchemy | cloud | 56 | 11 | 5020 | 78.1 | 29.0 (0.37) | yes | yes | 26.1 | 1.9 | 1.9 | 136.8 |  |
| sqlglot | cloud | 57 | 20 | 647 | 10.2 | 3.5 (0.35) | yes | yes | 2.6 | 1.9 | 1.9 | 20.2 |  |
| xarray | cloud | 56 | 7 | 2872 | 44.7 | 15.5 (0.35) | yes | yes | 14.4 | 1.9 | 1.9 | 78.2 |  |
| dask | pc | 80 | 0 | 3133 | 69.6 | 35.1 (0.50) | yes | yes | 31.6 | 2.7 | 2.7 | 141.7 | list not frozen (80 pairs assumed); B1 tool time x 1.52 |
| sympy | pc | 60 | 0 | 7004 | 116.7 | 38.6 (0.33) | yes | yes | 27.4 | 2.0 | 2.0 | 186.8 | list not frozen (60 pairs assumed); B1 tool time x 1.52 |

| | Cloud run-h | Cloud wall-h | Cloud USD | PC run-h | PC wall-h | Days (longer machine) |
|---|---|---|---|---|---|---|
| ValueRTS + testmon | 177 | 15.3 | 22 | 186 | 31.1 | 1.29 |
| Everything | 341 | 26.9 | 39 | 328 | 54.7 | 2.28 |

Stop rule: ValueRTS + testmon over 5 days: False; everything over 10 days: False.
