# Recording and first selection with `proviso-v2.6.2` (warm_timing.py)

Quiet block on the PC (W20261222T034926Z), Track F's rules, 4 recording processes; 18 of 18 projects, one pair each, a pair Track F timed whose change reads the base snapshot. Seconds; medians of 3, the runs in brackets. Matches: within 10% or 0.1 s of the stored figure (rule fixed before the block).

## 1. Does the first selection with the warmed base match Track F's stored figure? 15 of 18 projects

| project | pair | Track F, base already analysed | first selection, warmed base | first selection, no warming | warmed against stored | difference, s | selections equal | read the cached base |
|---|---|---|---|---|---|---|---|---|
| pvlib | 1428b6b33b | 3.18 | 3.31 (3.32, 3.31, 3.31) | 7.16 (6.08, 7.16, 7.17) | matches | +0.13 | yes | yes |
| loguru | 06e0d3adfe | 0.20 | 0.23 (0.23, 0.23, 0.23) | 0.78 (0.78, 0.78, 0.80) | matches | +0.03 | yes | yes |
| datasette | 05ca128c02 | 6.50 | 6.90 (5.68, 6.90, 6.91) | 10.81 (11.90, 10.81, 10.75) | matches | +0.40 | yes | yes |
| pygments | 19c581704c | 3.48 | 3.06 (3.06, 3.07, 3.05) | 10.36 (11.63, 10.31, 10.36) | DOES NOT MATCH | -0.41 | yes | yes |
| sqlglot | 022bb41fc5 | 3.39 | 3.51 (3.53, 3.51, 3.48) | 12.44 (11.24, 12.44, 12.49) | matches | +0.12 | yes | yes |
| seaborn | 01fddcfa87 | 1.91 | 2.08 (2.08, 2.03, 2.08) | 9.47 (9.34, 9.47, 9.48) | matches | +0.17 | yes | yes |
| sphinx | 08c7ee36cf | 1.84 | 2.53 (2.53, 2.56, 1.33) | 11.38 (11.38, 11.44, 11.28) | DOES NOT MATCH | +0.69 | yes | yes |
| pylint | 0e406c1fa7 | 0.80 | 0.82 (0.82, 0.83, 0.82) | 5.08 (5.08, 5.13, 4.99) | matches | +0.03 | yes | yes |
| xarray | 02e3ca2d0f | 3.52 | 3.35 (3.35, 2.15, 3.37) | 11.93 (11.90, 11.93, 12.02) | matches | -0.17 | yes | yes |
| dask | 0194ef495f | 5.66 | 8.55 (8.70, 7.30, 8.55) | 28.95 (29.34, 28.95, 28.73) | DOES NOT MATCH | +2.89 | yes | yes |
| sqlalchemy | 049ed1db16 | 5.54 | 5.71 (6.61, 5.71, 4.51) | 15.63 (16.89, 15.63, 15.56) | matches | +0.16 | yes | yes |
| sympy | 09f4667911 | 5.97 | 5.38 (5.27, 5.38, 6.67) | 67.83 (67.83, 68.40, 67.48) | matches | -0.59 | yes | yes |
| networkx | 083e47255d | 3.19 | 3.29 (3.23, 3.30, 3.29) | 7.96 (7.96, 9.25, 7.95) | matches | +0.09 | yes | yes |
| boto3 | 024beed3da | 0.23 | 0.26 (0.32, 0.26, 0.25) | 1.31 (1.33, 1.31, 1.31) | matches | +0.03 | yes | yes |
| fsspec | 06f0a251c1 | 1.15 | 1.22 (1.30, 1.21, 1.22) | 4.83 (4.83, 4.88, 4.81) | matches | +0.07 | yes | yes |
| packaging | 0efe21aa39 | 1.58 | 1.67 (1.67, 1.61, 1.68) | 2.66 (2.65, 2.66, 2.67) | matches | +0.09 | yes | yes |
| s3transfer | 077dddd830 | 0.66 | 0.66 (0.67, 0.66, 0.66) | 1.55 (1.55, 1.55, 1.56) | matches | +0.00 | yes | yes |
| urllib3 | 01cd60b539 | 0.29 | 0.31 (0.36, 0.31, 0.31) | 0.84 (0.84, 0.84, 0.84) | matches | +0.03 | yes | yes |

## 2. Controls: warmed against stored + the two steps v2.6.1 did not warm 6, no warming against Track F's whole call 16, second selection against stored 13 (of 18)

Designed for v2.6.1, which warmed the base snapshot only. v2.6.2 also warms the import-only pass and the per-base analyses, so its expectation is section 1 (stored per-change figure); the first column is kept as designed, for reference.

| project | stored + import-only pass + base analyses | warmed | Track F, whole call | no warming | second selection, against stored per-change |
|---|---|---|---|---|---|
| pvlib | 3.18 | 3.31: matches | 6.89 | 7.16: matches | 3.29: matches |
| loguru | 0.30 | 0.23: matches | 0.75 | 0.78: matches | 0.23: matches |
| datasette | 7.88 | 6.90: does not match | 11.27 | 10.81: matches | 6.79: matches |
| pygments | 5.03 | 3.06: does not match | 12.11 | 10.36: does not match | 2.98: does not match |
| sqlglot | 5.50 | 3.51: does not match | 12.29 | 12.44: matches | 3.25: matches |
| seaborn | 3.56 | 2.08: does not match | 8.58 | 9.47: does not match | 1.85: matches |
| sphinx | 4.54 | 2.53: does not match | 10.43 | 11.38: matches | 2.29: does not match |
| pylint | 1.90 | 0.82: does not match | 5.10 | 5.08: matches | 0.81: matches |
| xarray | 4.42 | 3.35: does not match | 11.19 | 11.93: matches | 3.35: matches |
| dask | 10.79 | 8.55: does not match | 26.77 | 28.95: matches | 7.83: does not match |
| sqlalchemy | 5.61 | 5.71: matches | 15.12 | 15.63: matches | 5.82: matches |
| sympy | 23.64 | 5.38: does not match | 68.98 | 67.83: matches | 6.61: does not match |
| networkx | 5.89 | 3.29: does not match | 8.11 | 7.96: matches | 2.67: does not match |
| boto3 | 0.33 | 0.26: matches | 1.25 | 1.31: matches | 0.26: matches |
| fsspec | 2.38 | 1.22: does not match | 4.75 | 4.83: matches | 1.07: matches |
| packaging | 1.96 | 1.67: does not match | 2.62 | 2.66: matches | 1.53: matches |
| s3transfer | 0.74 | 0.66: matches | 1.58 | 1.55: matches | 0.60: matches |
| urllib3 | 0.39 | 0.31: matches | 0.83 | 0.84: matches | 0.31: matches |

## 3. Recording

Without warming: a recording of its own with PROVISO_WARM_BASE=0, measured. Derived: the warmed recording less the warming timed inside it (warming runs after the map is written).

| project | without warming, measured | without warming, derived | added by warming | with warming | with less measured without | added, % | Track F recording (v2.5.1) |
|---|---|---|---|---|---|---|---|
| pvlib | 36.3 | 33.8 | 5.7 | 39.5 | +3.2 | 16.9 | other pair |
| loguru | 35.4 | 36.1 | 0.7 | 36.8 | +1.4 | 2.0 | 37.4 |
| datasette | 50.4 | 50.7 | 5.4 | 56.1 | +5.7 | 10.7 | 50.0 |
| pygments | 119.9 | 120.3 | 9.7 | 129.9 | +10.0 | 8.0 | 126.3 |
| sqlglot | 83.6 | 82.1 | 9.7 | 91.8 | +8.2 | 11.8 | 82.6 |
| seaborn | 86.2 | 80.2 | 6.7 | 86.9 | +0.7 | 8.3 | 85.4 |
| sphinx | 50.2 | 49.1 | 9.0 | 58.1 | +7.9 | 18.4 | other pair |
| pylint | 60.5 | 60.7 | 4.8 | 65.5 | +5.0 | 7.9 | other pair |
| xarray | 313.4 | 309.5 | 12.3 | 321.8 | +8.4 | 4.0 | 321.2 |
| dask | 399.5 | 397.7 | 21.9 | 419.5 | +20.0 | 5.5 | other pair |
| sqlalchemy | 198.0 | 198.7 | 13.2 | 212.0 | +13.9 | 6.7 | 192.9 |
| sympy | 798.9 | 775.5 | 64.3 | 839.7 | +40.9 | 8.3 | 766.1 |
| networkx | 81.8 | 79.9 | 6.2 | 86.1 | +4.3 | 7.7 | other pair |
| boto3 | 396.5 | 414.7 | 1.4 | 416.2 | +19.7 | 0.3 | 381.7 |
| fsspec | 24.6 | 24.5 | 3.7 | 28.2 | +3.6 | 15.3 | other pair |
| packaging | 77.6 | 77.7 | 1.2 | 78.8 | +1.3 | 1.5 | 76.9 |
| s3transfer | 10.2 | 11.3 | 1.2 | 12.6 | +2.4 | 11.0 | 11.5 |
| urllib3 | 37.3 | 35.6 | 0.8 | 36.4 | -0.9 | 2.2 | 37.8 |
| sum | 2860.2 | 2838.1 | 177.8 | 3015.9 | +155.7 | 6.3 | |
