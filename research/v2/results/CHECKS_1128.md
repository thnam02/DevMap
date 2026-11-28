# Checks on existing results (2026-11-28)

Read-only (rows, caches and logs already on disk); `research/v2/checks_1128.py`.

## a) NameRTS on xarray in B1b

NameRTS's exit status and output are not stored in the rows (the harness keeps them only when NameRTS raises). Its own per-run logs are (`$PROVISO_WORK/b1b-pydata__xarray/nr-logs/NameBDP_trees/`): each instance's initial run was matched to its log by worker tree and time (the B1b worker logs time NameRTS's init). NameRTS's initial run is a pytest run of the suite that records which test runs which code (its dynamic dependency data, `dynamic_deps` in its cache).

### installed (84 instances)

- NameRTS's pytest run interrupted at collection (`Interrupted: N error(s) during collection`, nothing run): **84**; ran tests: 0; log not matched: 0.
- NameRTS raised (row has an error): 0.
- Init time: median 20.05 s (the plain suite: median 154.0 s).
- Dynamic dependency data with project source files: 0 of 84 (it holds only pytest's own file otherwise).
- Selected 0 tests: 49; bugs with a missed failing test: 60 of 81; failing tests missed 1300 of 1657.

Collection errors that stopped NameRTS's run (first per instance): 41 x `xarray/tests/test_dask.py - TypeError: descriptor '__call__' for 'type'...`; 16 x `xarray/tests/test_accessor_dt.py - ValueError: unconverted data remains...`; 5 x `xarray/tests/test_backends.py - ValueError: unconverted data remains wh...`

| Instance | Version | NameRTS pytest outcome | Return codes | Init s | Selected / tests | Dynamic data (source files) | Failing / missed |
|---|---|---|---|---|---|---|---|
| pydata__xarray-2905 | 0.12 | 4 skipped, 20 warnings, 1 error in 5.47s (interrupted) | 0,0,123 | 16.4 | 9148 / 9148 | 0 | 1 / 0 |
| pydata__xarray-2922 | 0.12 | 3 skipped, 14 warnings, 8 errors in 8.51s (interrupted) | 0,0,123 | 19.4 | 0 / 6099 | 0 | 952 / 952 |
| pydata__xarray-3733 | 0.12 | 3 skipped, 14 warnings, 8 errors in 3.08s (interrupted) | 0,0,123 | 11.6 | 0 / 6299 | 0 | 1 / 1 |
| pydata__xarray-3812 | 0.12 | 3 skipped, 14 warnings, 8 errors in 2.70s (interrupted) | 0,0,123 | 11.3 | 44 / 5108 | 0 | 1 / 0 |
| pydata__xarray-3905 | 0.12 | 3 skipped, 13 warnings, 8 errors in 4.91s (interrupted) | 0,0,123 | 12.9 | 0 / 5768 | 0 | 1 / 1 |
| pydata__xarray-3976 | 0.12 | 3 skipped, 16 warnings, 8 errors in 5.90s (interrupted) | 0,0,123 | 12.6 | 0 / 6360 | 0 | 1 / 1 |
| pydata__xarray-3979 | 0.12 | 3 skipped, 16 warnings, 8 errors in 2.51s (interrupted) | 0,0,123 | 11.6 | 0 / 6360 | 0 | 1 / 1 |
| pydata__xarray-3993 | 0.12 | 4 skipped, 18 warnings, 1 error in 6.27s (interrupted) | 0,0,123 | 17.8 | 917 / 8792 | 0 | 2 / 0 |
| pydata__xarray-4075 | 0.12 | 3 skipped, 14 warnings, 9 errors in 13.89s (interrupted) | 0,0,123 | 35.9 | 0 / 5644 | 0 | 2 / 2 |
| pydata__xarray-4094 | 0.12 | 3 skipped, 13 warnings, 8 errors in 7.49s (interrupted) | 0,0,123 | 17.6 | 851 / 5760 | 0 | 1 / 0 |
| pydata__xarray-4098 | 0.12 | 3 skipped, 14 warnings, 9 errors in 13.50s (interrupted) | 0,0,123 | 30.2 | 0 / 5684 | 0 | 1 / 1 |
| pydata__xarray-4182 | 0.12 | 3 skipped, 13 warnings, 8 errors in 3.16s (interrupted) | 0,0,123 | 13.1 | 0 / 5760 | 0 | 1 / 1 |
| pydata__xarray-4184 | 0.12 | 3 skipped, 13 warnings, 8 errors in 5.86s (interrupted) | 0,0,123 | 15.2 | 1640 / 5762 | 0 | 2 / 0 |
| pydata__xarray-4248 | 0.12 | 4 skipped, 13 warnings, 8 errors in 8.53s (interrupted) | 0,0,123 | 18.8 | 0 / 5775 | 0 | 1 / 1 |
| pydata__xarray-4339 | 0.12 | 4 skipped, 13 warnings, 8 errors in 6.01s (interrupted) | 0,0,123 | 15.9 | 0 / 5940 | 0 | 3 / 3 |
| pydata__xarray-4356 | 0.12 | 4 skipped, 15 warnings, 8 errors in 5.64s (interrupted) | 0,0,123 | 15.1 | 0 / 5986 | 0 | 16 / 16 |
| pydata__xarray-4419 | 0.12 | 4 skipped, 10 warnings, 8 errors in 10.09s (interrupted) | 0,0,123 | 24.9 | 0 / 6001 | 0 | 1 / 1 |
| pydata__xarray-4423 | 0.12 | 4 skipped, 10 warnings, 8 errors in 22.52s (interrupted) | 0,0,123 | 65.5 | 5629 / 6178 | 0 | 128 / 0 |
| pydata__xarray-4442 | 0.12 | 4 skipped, 20 warnings, 1 error in 11.04s (interrupted) | 0,0,123 | 30.5 | 0 / 9163 | 0 | 2 / 2 |
| pydata__xarray-4493 | 0.12 | 4 skipped, 18 warnings, 1 error in 6.99s (interrupted) | 0,0,123 | 19.8 | 8792 / 8792 | 0 | 1 / 0 |
| pydata__xarray-4510 | 0.12 | 4 skipped, 12 warnings, 6 errors in 8.54s (interrupted) | 0,0,123 | 23.4 | 2237 / 7194 | 0 | 58 / 0 |
| pydata__xarray-4629 | 0.12 | 4 skipped, 12 warnings, 6 errors in 5.36s (interrupted) | 0,0,123 | 16.0 | 115 / 6513 | 0 | 1 / 1 |
| pydata__xarray-4683 | 0.12 | 4 skipped, 12 warnings, 6 errors in 3.79s (interrupted) | 0,0,123 | 14.4 | 0 / 6521 | 0 | 2 / 2 |
| pydata__xarray-4684 | 0.12 | 4 skipped, 18 warnings, 1 error in 5.06s (interrupted) | 0,0,123 | 14.9 | 401 / 8763 | 0 | 31 / 0 |
| pydata__xarray-4687 | 0.12 | 4 skipped, 1 warning, 11 errors in 5.33s (interrupted) | 0,0,123 | 15.0 | 0 / 6437 | 0 | 1 / 1 |
| pydata__xarray-4695 | 0.12 | 4 skipped, 12 warnings, 6 errors in 6.02s (interrupted) | 0,0,123 | 16.7 | 0 / 6519 | 0 | 1 / 1 |
| pydata__xarray-4750 | 0.12 | 4 skipped, 12 warnings, 6 errors in 5.34s (interrupted) | 0,0,123 | 15.1 | 2538 / 6526 | 0 | 4 / 4 |
| pydata__xarray-4758 | 0.12 | 4 skipped, 20 warnings, 1 error in 5.34s (interrupted) | 0,0,123 | 16.1 | 457 / 9044 | 0 | 20 / 2 |
| pydata__xarray-4759 | 0.12 | 4 skipped, 18 warnings, 1 error in 4.95s (interrupted) | 0,0,123 | 15.3 | 115 / 8787 | 0 | 19 / 19 |
| pydata__xarray-4767 | 0.12 | 4 skipped, 18 warnings, 1 error in 2.22s (interrupted) | 0,0,123 | 12.7 | 91 / 8767 | 0 | 4 / 4 |
| pydata__xarray-4802 | 0.12 | 4 skipped, 18 warnings, 1 error in 5.39s (interrupted) | 0,0,123 | 15.8 | 0 / 8791 | 0 | 3 / 3 |
| pydata__xarray-4819 | 0.12 | 4 skipped, 18 warnings, 1 error in 5.61s (interrupted) | 0,0,123 | 16.8 | 1749 / 8793 | 0 | 3 / 0 |
| pydata__xarray-4827 | 0.12 | 4 skipped, 18 warnings, 1 error in 7.65s (interrupted) | 0,0,123 | 20.7 | 116 / 8805 | 0 | 5 / 4 |
| pydata__xarray-4879 | 0.12 | 4 skipped, 1 warning, 1 error in 6.60s (interrupted) | 0,0,123 | 21.9 | 1543 / 11747 | 0 | 1 / 0 |
| pydata__xarray-4911 | 0.12 | 4 skipped, 20 warnings, 1 error in 10.02s (interrupted) | 0,0,123 | 27.0 | 9161 / 9161 | 0 | 60 / 0 |
| pydata__xarray-4939 | 0.12 | 4 skipped, 20 warnings, 1 error in 5.89s (interrupted) | 0,0,123 | 17.9 | 0 / 9251 | 0 | 84 / 84 |
| pydata__xarray-4940 | 0.12 | 4 skipped, 20 warnings, 1 error in 5.54s (interrupted) | 0,0,123 | 15.9 | 2860 / 9251 | 0 | 1 / 0 |
| pydata__xarray-4966 | 0.12 | 4 skipped, 20 warnings, 1 error in 7.76s (interrupted) | 0,0,123 | 25.0 | 0 / 9259 | 0 | 4 / 4 |
| pydata__xarray-4994 | 0.12 | 4 skipped, 22 warnings, 1 error in 5.58s (interrupted) | 0,0,123 | 24.5 | 0 / 9405 | 0 | 9 / 9 |
| pydata__xarray-5033 | 0.12 | 4 skipped, 20 warnings, 10 errors in 6.45s (interrupted) | 0,0,123 | 18.2 | 0 / 5981 | 0 | 1 / 1 |
| pydata__xarray-5126 | 0.12 | 4 skipped, 18 warnings, 10 errors in 11.28s (interrupted) | 0,0,123 | 29.3 | 845 / 5986 | 0 | 7 / 2 |
| pydata__xarray-5131 | 0.12 | 4 skipped, 20 warnings, 10 errors in 5.68s (interrupted) | 0,0,123 | 13.1 | 0 / 5979 | 0 | 10 / 10 |
| pydata__xarray-5180 | 0.12 | 4 skipped, 18 warnings, 10 errors in 4.73s (interrupted) | 0,0,123 | 18.0 | 0 / 5984 | 0 | 2 / 2 |
| pydata__xarray-5187 | 0.12 | 4 skipped, 18 warnings, 10 errors in 17.77s (interrupted) | 0,0,123 | 45.8 | 14 / 5986 | 0 | 3 / 1 |
| pydata__xarray-5233 | 0.12 | 4 skipped, 1 warning, 11 errors in 7.01s (interrupted) | 0,0,123 | 21.4 | 0 / 6433 | 0 | 71 / 71 |
| pydata__xarray-5362 | 0.18 | 4 skipped, 15 warnings, 10 errors in 9.28s (interrupted) | 0,0,123 | 25.2 | 0 / 6051 | 0 | 2 / 2 |
| pydata__xarray-5365 | 0.18 | 4 skipped, 1 warning, 11 errors in 6.16s (interrupted) | 0,0,123 | 20.4 | 0 / 6407 | 0 | 14 / 14 |
| pydata__xarray-5455 | 0.18 | 4 skipped, 15 warnings, 10 errors in 11.58s (interrupted) | 0,0,123 | 35.2 | 10 / 6102 | 0 | 2 / 0 |
| pydata__xarray-5580 | 0.18 | 4 skipped, 70 warnings, 11 errors in 5.75s (interrupted) | 0,0,123 | 16.7 | 0 / 6112 | 0 | 3 / 3 |
| pydata__xarray-5662 | 0.19 | 4 skipped, 1 warning, 11 errors in 7.54s (interrupted) | 0,0,123 | 26.9 | 0 / 6408 | 0 | 5 / 5 |
| pydata__xarray-5682 | 0.19 | 4 skipped, 70 warnings, 11 errors in 3.00s (interrupted) | 0,0,123 | 15.8 | 0 / 6118 | 0 | 0 / 0 |
| pydata__xarray-5731 | 0.19 | 4 skipped, 58 warnings, 11 errors in 15.44s (interrupted) | 0,0,123 | 44.5 | 224 / 6340 | 0 | 3 / 0 |
| pydata__xarray-6386 | 2022.03 | 4 skipped, 1 warning, 11 errors in 6.03s (interrupted) | 0,0,123 | 19.1 | 0 / 6830 | 0 | 1 / 1 |
| pydata__xarray-6394 | 2022.03 | 4 skipped, 1 warning, 11 errors in 12.44s (interrupted) | 0,0,123 | 33.1 | 0 / 6831 | 0 | 1 / 1 |
| pydata__xarray-6400 | 2022.03 | 4 skipped, 1 warning, 11 errors in 9.40s (interrupted) | 0,0,123 | 31.0 | 1628 / 6987 | 0 | 1 / 1 |
| pydata__xarray-6461 | 2022.03 | 4 skipped, 1 warning, 11 errors in 7.09s (interrupted) | 0,0,123 | 25.7 | 0 / 7011 | 0 | 1 / 1 |
| pydata__xarray-6548 | 2022.03 | 4 skipped, 1 warning, 11 errors in 7.92s (interrupted) | 0,0,123 | 23.8 | 263 / 6969 | 0 | 19 / 0 |
| pydata__xarray-6598 | 2022.03 | 4 skipped, 1 warning, 11 errors in 5.58s (interrupted) | 0,0,123 | 18.2 | 0 / 6975 | 0 | 3 / 3 |
| pydata__xarray-6599 | 2022.03 | 4 skipped, 1 warning, 11 errors in 6.17s (interrupted) | 0,0,123 | 20.9 | 265 / 6972 | 0 | 2 / 0 |
| pydata__xarray-6601 | 2022.03 | 4 skipped, 1 warning, 11 errors in 14.79s (interrupted) | 0,0,123 | 40.0 | 265 / 6972 | 0 | 2 / 0 |
| pydata__xarray-6744 | 2022.06 | 4 skipped, 1 warning, 1 error in 6.38s (interrupted) | 0,0,123 | 22.9 | 0 / 11672 | 0 | 6 / 6 |
| pydata__xarray-6798 | 2022.06 | 4 skipped, 2 warnings, 1 error in 8.49s (interrupted) | 0,0,123 | 28.9 | 1766 / 11688 | 0 | 2 / 1 |
| pydata__xarray-6823 | 2022.06 | 4 skipped, 2 warnings, 1 error in 5.72s (interrupted) | 0,0,123 | 20.1 | 0 / 11689 | 0 | 2 / 2 |
| pydata__xarray-6857 | 2022.06 | 4 skipped, 2 warnings, 1 error in 5.44s (interrupted) | 0,0,123 | 20.2 | 0 / 11697 | 0 | 2 / 2 |
| pydata__xarray-6882 | 2022.06 | 4 skipped, 2 warnings, 1 error in 6.00s (interrupted) | 0,0,123 | 20.2 | 0 / 11691 | 0 | 1 / 1 |
| pydata__xarray-6889 | 2022.06 | 4 skipped, 2 warnings, 1 error in 7.24s (interrupted) | 0,0,123 | 23.4 | 0 / 11695 | 0 | 1 / 1 |
| pydata__xarray-6971 | 2022.06 | 4 skipped, 1 warning, 1 error in 5.36s (interrupted) | 0,0,123 | 20.0 | 11591 / 11728 | 0 | 9 / 0 |
| pydata__xarray-6992 | 2022.06 | 4 skipped, 1 warning, 1 error in 5.93s (interrupted) | 0,0,123 | 21.3 | 0 / 11723 | 0 | 12 / 12 |
| pydata__xarray-7003 | 2022.06 | 4 skipped, 1 warning, 1 error in 5.16s (interrupted) | 0,0,123 | 18.8 | 1713 / 11710 | 0 | 3 / 3 |
| pydata__xarray-7019 | 2022.06 | 4 skipped, 1 warning, 1 error in 6.62s (interrupted) | 0,0,123 | 22.7 | 10466 / 10610 | 0 | 1 / 0 |
| pydata__xarray-7052 | 2022.06 | 4 skipped, 1 warning, 1 error in 4.83s (interrupted) | 0,0,123 | 18.6 | 4094 / 11742 | 0 | 0 / 0 |
| pydata__xarray-7101 | 2022.06 | 4 skipped, 1 warning, 1 error in 5.41s (interrupted) | 0,0,123 | 20.3 | 0 / 11728 | 0 | 2 / 2 |
| pydata__xarray-7105 | 2022.06 | 4 skipped, 1 warning, 1 error in 5.86s (interrupted) | 0,0,123 | 20.2 | 11605 / 11739 | 0 | 2 / 0 |
| pydata__xarray-7112 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.62s (interrupted) | 0,0,123 | 22.1 | 110 / 11738 | 0 | 6 / 6 |
| pydata__xarray-7120 | 2022.09 | 4 skipped, 1 warning, 1 error in 6.06s (interrupted) | 0,0,123 | 22.5 | 0 / 11732 | 0 | 1 / 1 |
| pydata__xarray-7147 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.65s (interrupted) | 0,0,123 | 20.1 | 0 / 11740 | 0 | 1 / 1 |
| pydata__xarray-7150 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.05s (interrupted) | 0,0,123 | 20.7 | 0 / 11741 | 0 | 1 / 1 |
| pydata__xarray-7203 | 2022.09 | 4 skipped, 1 warning, 1 error in 3.19s (interrupted) | 0,0,123 | 18.0 | 0 / 11753 | 0 | 2 / 2 |
| pydata__xarray-7229 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.46s (interrupted) | 0,0,123 | 20.0 | 0 / 11826 | 0 | 1 / 1 |
| pydata__xarray-7233 | 2022.09 | 4 skipped, 1 warning, 1 error in 3.46s (interrupted) | 0,0,123 | 20.1 | 0 / 11812 | 0 | 1 / 1 |
| pydata__xarray-7347 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.95s (interrupted) | 0,0,123 | 17.9 | 1748 / 11848 | 0 | 1 / 1 |
| pydata__xarray-7391 | 2022.09 | 4 skipped, 1 warning, 1 error in 9.80s (interrupted) | 0,0,123 | 33.3 | 0 / 11968 | 0 | 1 / 1 |
| pydata__xarray-7393 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.29s (interrupted) | 0,0,123 | 19.2 | 0 / 11950 | 0 | 0 / 0 |
| pydata__xarray-7400 | 2022.09 | 4 skipped, 1 warning, 1 error in 6.02s (interrupted) | 0,0,123 | 21.9 | 0 / 11966 | 0 | 16 / 16 |

### no install (18 instances, versions 0.12-0.14)

- NameRTS's pytest run interrupted at collection (`Interrupted: N error(s) during collection`, nothing run): **18**; ran tests: 0; log not matched: 0.
- NameRTS raised (row has an error): 0.
- Init time: median 13.05 s (the plain suite: median 24.450000000000003 s).
- Dynamic dependency data with project source files: 0 of 18 (it holds only pytest's own file otherwise).
- Selected 0 tests: 8; bugs with a missed failing test: 10 of 18; failing tests missed 26 of 38.

Collection errors that stopped NameRTS's run (first per instance): 15 x `xarray/tests/test_backends.py - ValueError: unconverted data remains wh...`; 3 x `xarray/tests/test_accessor_dt.py - ValueError: unconverted data remains...`

| Instance | Version | NameRTS pytest outcome | Return codes | Init s | Selected / tests | Dynamic data (source files) | Failing / missed |
|---|---|---|---|---|---|---|---|
| pydata__xarray-3095 | 0.12 | 1 skipped, 26 warnings, 7 errors in 4.55s (interrupted) | 0,0,123 | 11.5 | 4025 / 4025 | 0 | 1 / 0 |
| pydata__xarray-3114 | 0.12 | 1 skipped, 26 warnings, 7 errors in 4.86s (interrupted) | 0,0,123 | 12.2 | 0 / 4012 | 0 | 1 / 1 |
| pydata__xarray-3151 | 0.12 | 1 skipped, 26 warnings, 7 errors in 5.10s (interrupted) | 0,0,123 | 12.7 | 58 / 4014 | 0 | 1 / 0 |
| pydata__xarray-3156 | 0.12 | 1 skipped, 26 warnings, 7 errors in 4.38s (interrupted) | 0,0,123 | 10.9 | 0 / 4014 | 0 | 1 / 1 |
| pydata__xarray-3159 | 0.12 | 2 skipped, 28 warnings, 7 errors in 5.66s (interrupted) | 0,0,123 | 15.8 | 4048 / 4048 | 0 | 1 / 0 |
| pydata__xarray-3239 | 0.12 | 2 skipped, 28 warnings, 7 errors in 4.86s (interrupted) | 0,0,123 | 9.2 | 63 / 4058 | 0 | 6 / 5 |
| pydata__xarray-3302 | 0.12 | 3 skipped, 10 warnings, 7 errors in 2.40s (interrupted) | 0,0,123 | 11.5 | 20 / 5046 | 0 | 1 / 0 |
| pydata__xarray-3305 | 0.12 | 2 skipped, 28 warnings, 7 errors in 5.57s (interrupted) | 0,0,123 | 15.9 | 0 / 4058 | 0 | 1 / 1 |
| pydata__xarray-3338 | 0.12 | 2 skipped, 8 warnings, 7 errors in 5.37s (interrupted) | 0,0,123 | 14.1 | 4048 / 4048 | 0 | 3 / 0 |
| pydata__xarray-3364 | 0.12 | 2 skipped, 10 warnings, 7 errors in 4.85s (interrupted) | 0,0,123 | 13.0 | 0 / 4050 | 0 | 2 / 2 |
| pydata__xarray-3406 | 0.12 | 3 skipped, 11 warnings, 7 errors in 2.09s (interrupted) | 0,0,123 | 10.0 | 0 / 5055 | 0 | 1 / 1 |
| pydata__xarray-3520 | 0.12 | 3 skipped, 10 warnings, 7 errors in 4.37s (interrupted) | 0,0,123 | 18.6 | 1422 / 5064 | 0 | 1 / 0 |
| pydata__xarray-3527 | 0.12 | 3 skipped, 10 warnings, 7 errors in 2.36s (interrupted) | 0,0,123 | 10.7 | 1702 / 5065 | 0 | 2 / 0 |
| pydata__xarray-3631 | 0.12 | 3 skipped, 14 warnings, 8 errors in 7.18s (interrupted) | 0,0,123 | 17.8 | 14 / 5096 | 0 | 1 / 1 |
| pydata__xarray-3635 | 0.12 | 3 skipped, 10 warnings, 7 errors in 12.25s (interrupted) | 0,0,123 | 33.9 | 0 / 5090 | 0 | 4 / 4 |
| pydata__xarray-3637 | 0.12 | 3 skipped, 10 warnings, 7 errors in 5.48s (interrupted) | 0,0,123 | 14.1 | 0 / 5096 | 0 | 9 / 9 |
| pydata__xarray-3649 | 0.12 | 3 skipped, 10 warnings, 8 errors in 4.99s (interrupted) | 0,0,123 | 13.6 | 64 / 5085 | 0 | 1 / 0 |
| pydata__xarray-3677 | 0.12 | 3 skipped, 14 warnings, 8 errors in 4.79s (interrupted) | 0,0,123 | 13.1 | 0 / 5093 | 0 | 1 / 1 |

### Conclusion

NameRTS **failed to run** on 102 of 102 xarray instances: its own pytest run stops at the first test file that fails to collect (it does not pass `--continue-on-collection-errors`, which the harness's runs use), so it ran no test and its dynamic dependency data holds no project file. Its selection then comes from static data only, mostly nothing. These rows are marked **tool did not run** below and are not counted as NameRTS misses:

- tool did not run: 102 instances (84 installed, 18 no install); their 'missed' failing tests: 1326 of 1695.
- instances where NameRTS's run executed tests: 0.
- instances whose NameRTS log could not be matched: 0.

Other repositories, NameRTS initial runs interrupted at collection / all initial runs: seaborn 0/36; flask 0/20; pylint 20/36; sphinx 34/36.

## b) B1b skips

Current rows: 198; skipped: 32. The rise from 5 to 32 is the pytest and sphinx 4.1 environments, whose code does not run on Python 3.12 (results/b1b/ENV_NOTES.md). Superseded rows (kept in superseded.jsonl): 22.

| Reason recorded | Cause | Instances | Fixable by an environment change? |
|---|---|---|---|
| the suite produced no outcomes at the fixed version | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors | 16 | no (Python 3.12 is required by Proviso; the project's own code) |
| the suite produced no outcomes at the fixed version | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; the group's  | 11 | no (Python 3.12 is required by Proviso; the project's own code) |
| the suite produced no outcomes at the fixed version | harness: B1b's test target `tests` does not exist at these commits (their tests are in seaborn/tests); pytest  | 4 | no environment fix; a harness fix (test target per commit, as B1's use_targets) would remove it |
| the suite produced no outcomes at the fixed version | not reproduced: run alone, the suite gives 12,840 outcomes (542 s; one test file fails to collect, which the r | 1 | unknown (not reproduced) |

| Instance | Repo | Version | Reason |
|---|---|---|---|
| pytest-dev__pytest-10893 | pytest-dev__pytest | 7.4 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-10988 | pytest-dev__pytest | 7.4 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-11041 | pytest-dev__pytest | 7.4 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-11044 | pytest-dev__pytest | 7.4 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-11047 | pytest-dev__pytest | 7.4 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-8861 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-8906 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-8950 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-8952 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-8987 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-9064 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-9066 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-9133 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-9249 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-9279 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| pytest-dev__pytest-9359 | pytest-dev__pytest | 7.0 | not runnable on Python 3.12: ast.Str deprecation + the project's warnings-as-errors |
| sphinx-doc__sphinx-8539 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| sphinx-doc__sphinx-8771 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| sphinx-doc__sphinx-8863 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| sphinx-doc__sphinx-8951 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| sphinx-doc__sphinx-8969 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| sphinx-doc__sphinx-9015 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| sphinx-doc__sphinx-9053 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| sphinx-doc__sphinx-9104 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| sphinx-doc__sphinx-9128 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| sphinx-doc__sphinx-9207 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| sphinx-doc__sphinx-9246 | sphinx-doc__sphinx | 4.0 | not runnable on Python 3.12: `from types import Union` in sphinx's own code (later 4.0.x commits; th |
| mwaskom__seaborn-2389 | mwaskom__seaborn | 0.12 | harness: B1b's test target `tests` does not exist at these commits (their tests are in seaborn/tests |
| mwaskom__seaborn-2457 | mwaskom__seaborn | 0.12 | harness: B1b's test target `tests` does not exist at these commits (their tests are in seaborn/tests |
| mwaskom__seaborn-2576 | mwaskom__seaborn | 0.12 | harness: B1b's test target `tests` does not exist at these commits (their tests are in seaborn/tests |
| mwaskom__seaborn-2813 | mwaskom__seaborn | 0.12 | harness: B1b's test target `tests` does not exist at these commits (their tests are in seaborn/tests |
| pydata__xarray-7444 | pydata__xarray | 2022.09 | not reproduced: run alone, the suite gives 12,840 outcomes (542 s; one test file fails to collect, w |

Environment fixes already applied (before or after the group ran): pylint 2.13: fixed: toml installed, group re-run; pylint 2.10: fixed before it ran: appdirs; sphinx 3.5: fixed before it ran: jinja2 3.0.3; sphinx 4.0: fixed before it ran: jinja2 3.0.3.

## c) Proviso version per finished B1 project

From the rows (`proviso` field, written by each worker from the checkout it ran: the tag whose src/ matches, else the last commit that changed src/):

| Project | Rows | proviso.commit | proviso.tag | Note |
|---|---|---|---|---|
| sqlglot | 52 | 9e6e45f6da7b | proviso-v2.3.1 | ran before the switch (04:56 UTC); tools[proviso-v2.3.2] added offline to 104 pair-scenarios |
| pygments | 52 | 9e6e45f6da7b | proviso-v2.3.1 | ran before the switch (04:56 UTC); tools[proviso-v2.3.2] added offline to 104 pair-scenarios |
| loguru | 50 | 9e6e45f6da7b | proviso-v2.3.1 | ran before the switch (04:56 UTC); tools[proviso-v2.3.2] added offline to 100 pair-scenarios |
| datasette | 52 | a36ffe0eb513 | proviso-v2.3.2 | ran on v2.3.2 |
| pvlib | 50 | a36ffe0eb513 | proviso-v2.3.2 | ran on v2.3.2 |

The datasette re-run's commit message says "Proviso v2.3.1" because the B1 runner's commit message is fixed text in the runner script (`~/proviso-logs/bin/b1run.sh`), not read from the rows; its rows record tag proviso-v2.3.2, and so do pvlib's (whose commit message says the same). The runner script now writes the tag whose src/ matches; the runner already running keeps its old text until it next starts, so the remaining projects of this run (pylint, seaborn, sympy) will also say v2.3.1 in their commit message while their rows record v2.3.2.

### loguru: failures dropped as flaky

A failure counts only if it fails in all 3 re-runs of the scenario and passes in all 3 at the parent; otherwise it is dropped as flaky. loguru: 42 dropped (pair-scenario x test), 6 distinct tests, in 31 pairs. By scenario: S 23 in 23 pairs, F 19 in 19 pairs. By test function (parameters dropped): `tests/test_filesink_rotation.py::test_time_rotation_reopening_native` 16; `tests/test_filesink_rotation.py::test_time_rotation_reopening_xattr_attributeerror` 15; `tests/test_filesink_rotation.py::test_time_rotation_reopening_xattr_oserror` 11.

| Test | Times dropped (S + F) | Pairs |
|---|---|---|
| `tests/test_filesink_rotation.py::test_time_rotation_reopening_xattr_attributeerror[True]` | 9 | 9 |
| `tests/test_filesink_rotation.py::test_time_rotation_reopening_native[True]` | 8 | 8 |
| `tests/test_filesink_rotation.py::test_time_rotation_reopening_native[False]` | 8 | 8 |
| `tests/test_filesink_rotation.py::test_time_rotation_reopening_xattr_oserror[False]` | 7 | 7 |
| `tests/test_filesink_rotation.py::test_time_rotation_reopening_xattr_attributeerror[False]` | 6 | 6 |
| `tests/test_filesink_rotation.py::test_time_rotation_reopening_xattr_oserror[True]` | 4 | 3 |

Most common: `tests/test_filesink_rotation.py::test_time_rotation_reopening_xattr_attributeerror[True]`, 9 of 42 (21%).

