# B1c step-3 estimate

Written 2026-12-22T12:58:59Z by `b1c_estimate.py` (method in its docstring). Hours only; no tool is compared.

| Project | Machine | Pairs | Rows used | ValueRTS+testmon s/pair | V+T run-h | NameRTS run-h (x V+T) | NameRTS fits memory | NameRTS included | EkstaP run-h | impacted run-h | order run-h | all run-h | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| datasette | cloud | 55 | 2 | 214 | 3.3 | 3.3 (1.02) | yes | yes | 3.0 | 1.8 | 1.8 | 13.3 |  |
| loguru | cloud | 57 | 2 | 182 | 2.9 | 1.7 (0.58) | yes | yes | 1.7 | 1.9 | 1.9 | 10.1 |  |
| pvlib | cloud | 55 | 2 | 235 | 3.6 | 1.5 (0.43) | yes | yes | 1.5 | 1.8 | 1.8 | 10.3 |  |
| pygments | cloud | 57 | 2 | 413 | 6.5 | 0.5 (0.07) | yes | yes | 0.3 | 1.9 | 1.9 | 11.1 |  |
| pylint | cloud | 52 | 2 | 373 | 5.4 | 2.5 (0.47) | yes | yes | 2.3 | 1.7 | 1.7 | 13.7 |  |
| seaborn | cloud | 51 | 1 | 907 | 12.8 | 6.2 (0.49) | yes | yes | 5.4 | 1.7 | 1.7 | 27.9 |  |
| sphinx | cloud | 51 | 2 | 676 | 9.6 | 4.0 (0.41) | yes | yes | 3.3 | 1.7 | 1.7 | 20.2 |  |
| sqlalchemy | cloud | 56 | 0 | 4304 | 67.0 | 24.8 (0.37) | yes | yes | 22.3 | 1.9 | 1.9 | 117.9 | no row yet: B1 tool time x 1.49 |
| sqlglot | cloud | 57 | 2 | 538 | 8.5 | 2.9 (0.35) | yes | yes | 2.2 | 1.9 | 1.9 | 17.4 |  |
| xarray | cloud | 56 | 0 | 2771 | 43.1 | 14.9 (0.35) | yes | yes | 13.9 | 1.9 | 1.9 | 75.6 | no row yet: B1 tool time x 1.49 |
| dask | pc | 80 | 0 | 3070 | 68.2 | 34.4 (0.50) | yes | yes | 31.0 | 2.7 | 2.7 | 138.9 | list not frozen (80 pairs assumed); B1 tool time x 1.49 |
| sympy | pc | 60 | 0 | 6864 | 114.4 | 37.9 (0.33) | yes | yes | 26.9 | 2.0 | 2.0 | 183.2 | list not frozen (60 pairs assumed); B1 tool time x 1.49 |

| | Cloud run-h | Cloud wall-h | Cloud USD | PC run-h | PC wall-h | Days (longer machine) |
|---|---|---|---|---|---|---|
| ValueRTS + testmon | 163 | 13.8 | 20 | 183 | 30.4 | 1.27 |
| Everything | 318 | 24.2 | 35 | 322 | 53.7 | 2.24 |

Stop rule: ValueRTS + testmon over 5 days: False; everything over 10 days: False.
