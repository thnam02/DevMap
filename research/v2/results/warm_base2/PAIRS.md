# Warm base round 2: one pair per project (warm_pairs2.py)

18 of 18 projects. All four cache files byte-identical to v2.6.1's: 13. First selection after recording does none of the three steps: 18. Selection equal to v2.6.1's: 18.

| project | pair | importstate_base.json | import_funcs.json | lookup_patterns.json | names_index3.json | base samples | import-only passes | analyses | selection equal |
|---|---|---|---|---|---|---|---|---|---|
| pvlib | 1428b6b33b | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| loguru | 06e0d3adfe | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| datasette | 05ca128c02 | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| pygments | 19c581704c | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| sqlglot | 022bb41fc5 | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| seaborn | 01fddcfa87 | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| sphinx | 08c7ee36cf | differs (2 entries; v2.6.1 differs from itself in 2; only with the warmed one 0) | identical | identical | identical | 0 | 0 | 0 | yes |
| pylint | 0e406c1fa7 | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| xarray | 02e3ca2d0f | differs (7 entries; v2.6.1 differs from itself in 7; only with the warmed one 0) | identical | identical | identical | 0 | 0 | 0 | yes |
| dask | 0194ef495f | differs (3 entries; v2.6.1 differs from itself in 3; only with the warmed one 0) | identical | identical | identical | 0 | 0 | 0 | yes |
| sqlalchemy | 049ed1db16 | differs (6 entries; v2.6.1 differs from itself in 6; only with the warmed one 0) | identical | identical | identical | 0 | 0 | 0 | yes |
| sympy | 09f4667911 | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| networkx | 083e47255d | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| boto3 | 024beed3da | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| fsspec | 06f0a251c1 | differs (26 entries; v2.6.1 differs from itself in 26; only with the warmed one 0) | identical | identical | identical | 0 | 0 | 0 | yes |
| packaging | 0efe21aa39 | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| s3transfer | 077dddd830 | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| urllib3 | 01cd60b539 | identical | identical | identical | identical | 0 | 0 | 0 | yes |

## Seconds added to recording, per step (PC loaded with B1c runs; cloud where marked, never in a timing table; the paper's figures come from the quiet block)

| project | recording with warming | base snapshot | import-only pass | per-base analyses | all three | first selection |
|---|---|---|---|---|---|---|
| pvlib | 115.5 | 9.26 | 1.29 | 0.64 | 11.19 | 5.50 |
| loguru | 48.3 | 1.36 | 0.27 | 0.27 | 1.91 | 0.44 |
| datasette | 163.6 | 9.96 | 1.37 | 1.93 | 13.30 | 10.33 |
| pygments | 419.1 | 19.11 | 0.66 | 3.86 | 23.66 | 4.24 |
| sqlglot | 255.3 | 17.72 | 0.83 | 3.51 | 22.09 | 7.46 |
| seaborn | 366.5 | 18.03 | 2.33 | 1.01 | 21.42 | 3.55 |
| sphinx | 160.3 | 12.29 | 0.85 | 2.50 | 15.71 | 3.70 |
| pylint | 170.7 | 11.20 | 0.84 | 4.55 | 16.73 | 1.89 |
| xarray (cloud) | 586.7 | 13.30 | 1.23 | 7.72 | 22.72 | 5.81 |
| dask (cloud) | 707.3 | 32.30 | 3.93 | 9.42 | 46.17 | 10.77 |
| sqlalchemy (cloud) | 258.0 | 11.71 | 1.11 | 5.06 | 18.66 | 8.27 |
| sympy (cloud) | 1718.1 | 61.72 | 2.69 | 28.95 | 93.72 | 9.61 |
| networkx | 262.4 | 5.71 | 0.94 | 10.54 | 17.26 | 4.98 |
| boto3 | 641.2 | 2.12 | 0.32 | 0.28 | 2.73 | 0.40 |
| fsspec | 48.9 | 6.36 | 0.51 | 1.47 | 8.37 | 2.71 |
| packaging | 132.6 | 1.83 | 0.24 | 0.54 | 2.74 | 3.30 |
| s3transfer | 24.3 | 2.00 | 0.26 | 0.17 | 2.44 | 0.94 |
| urllib3 | 56.3 | 1.12 | 0.18 | 0.53 | 1.83 | 0.86 |

Median of all three: 16.2 s.
