# Checks on existing results (2026-11-28)

Read-only (rows, caches and logs already on disk); `research/v2/checks_1128.py`.

## a) NameRTS on xarray in B1b

NameRTS's exit status and output are not stored in the rows (the harness keeps them only when NameRTS raises). Its own per-run logs are (`$PROVISO_WORK/b1b-pydata__xarray/nr-logs/NameBDP_trees/`): each instance's initial run was matched to its log by worker tree and time (the B1b worker logs time NameRTS's init). NameRTS's initial run is a pytest run of the suite while it records its dependency data; when that run executes no test, its data describes no test run.

### installed (85 instances)

- NameRTS's pytest run interrupted at collection (`Interrupted: N error(s) during collection`, nothing run): **85**; ran tests: 0; log not matched: 0.
- NameRTS raised (row has an error): 0.
- Init time: median 20.1 s (the plain suite: median 157.4 s).
- Selected 0 tests: 49; bugs with a missed failing test: 60 of 82; failing tests missed 1300 of 1658.

Collection errors that stopped NameRTS's run (first per instance): 42 x `xarray/tests/test_dask.py - TypeError: descriptor '__call__' for 'type'...`; 16 x `xarray/tests/test_accessor_dt.py - ValueError: unconverted data remains...`; 5 x `xarray/tests/test_backends.py - ValueError: unconverted data remains wh...`

| Instance | Version | NameRTS pytest outcome | Return codes | Init s | Selected / tests | Data file (dep_dict files) | Failing / missed |
|---|---|---|---|---|---|---|---|
| pydata__xarray-2905 | 0.12 | 4 skipped, 20 warnings, 1 error in 5.47s (interrupted) | 0,0,123 | 16.4 | 9148 / 9148 | 152 (written, no test run) | 1 / 0 |
| pydata__xarray-2922 | 0.12 | 3 skipped, 14 warnings, 8 errors in 8.51s (interrupted) | 0,0,123 | 19.4 | 0 / 6099 | 143 (written, no test run) | 952 / 952 |
| pydata__xarray-3733 | 0.12 | 3 skipped, 14 warnings, 8 errors in 3.08s (interrupted) | 0,0,123 | 11.6 | 0 / 6299 | 143 (written, no test run) | 1 / 1 |
| pydata__xarray-3812 | 0.12 | 3 skipped, 14 warnings, 8 errors in 2.70s (interrupted) | 0,0,123 | 11.3 | 44 / 5108 | 141 (written, no test run) | 1 / 0 |
| pydata__xarray-3905 | 0.12 | 3 skipped, 13 warnings, 8 errors in 4.91s (interrupted) | 0,0,123 | 12.9 | 0 / 5768 | 144 (written, no test run) | 1 / 1 |
| pydata__xarray-3976 | 0.12 | 3 skipped, 16 warnings, 8 errors in 5.90s (interrupted) | 0,0,123 | 12.6 | 0 / 6360 | 143 (written, no test run) | 1 / 1 |
| pydata__xarray-3979 | 0.12 | 3 skipped, 16 warnings, 8 errors in 2.51s (interrupted) | 0,0,123 | 11.6 | 0 / 6360 | 143 (written, no test run) | 1 / 1 |
| pydata__xarray-3993 | 0.12 | 4 skipped, 18 warnings, 1 error in 6.27s (interrupted) | 0,0,123 | 17.8 | 917 / 8792 | 151 (written, no test run) | 2 / 0 |
| pydata__xarray-4075 | 0.12 | 3 skipped, 14 warnings, 9 errors in 13.89s (interrupted) | 0,0,123 | 35.9 | 0 / 5644 | 143 (written, no test run) | 2 / 2 |
| pydata__xarray-4094 | 0.12 | 3 skipped, 13 warnings, 8 errors in 7.49s (interrupted) | 0,0,123 | 17.6 | 851 / 5760 | 144 (written, no test run) | 1 / 0 |
| pydata__xarray-4098 | 0.12 | 3 skipped, 14 warnings, 9 errors in 13.50s (interrupted) | 0,0,123 | 30.2 | 0 / 5684 | 143 (written, no test run) | 1 / 1 |
| pydata__xarray-4182 | 0.12 | 3 skipped, 13 warnings, 8 errors in 3.16s (interrupted) | 0,0,123 | 13.1 | 0 / 5760 | 144 (written, no test run) | 1 / 1 |
| pydata__xarray-4184 | 0.12 | 3 skipped, 13 warnings, 8 errors in 5.86s (interrupted) | 0,0,123 | 15.2 | 1640 / 5762 | 145 (written, no test run) | 2 / 0 |
| pydata__xarray-4248 | 0.12 | 4 skipped, 13 warnings, 8 errors in 8.53s (interrupted) | 0,0,123 | 18.8 | 0 / 5775 | 146 (written, no test run) | 1 / 1 |
| pydata__xarray-4339 | 0.12 | 4 skipped, 13 warnings, 8 errors in 6.01s (interrupted) | 0,0,123 | 15.9 | 0 / 5940 | 146 (written, no test run) | 3 / 3 |
| pydata__xarray-4356 | 0.12 | 4 skipped, 15 warnings, 8 errors in 5.64s (interrupted) | 0,0,123 | 15.1 | 0 / 5986 | 146 (written, no test run) | 16 / 16 |
| pydata__xarray-4419 | 0.12 | 4 skipped, 10 warnings, 8 errors in 10.09s (interrupted) | 0,0,123 | 24.9 | 0 / 6001 | 146 (written, no test run) | 1 / 1 |
| pydata__xarray-4423 | 0.12 | 4 skipped, 10 warnings, 8 errors in 22.52s (interrupted) | 0,0,123 | 65.5 | 5629 / 6178 | 146 (written, no test run) | 128 / 0 |
| pydata__xarray-4442 | 0.12 | 4 skipped, 20 warnings, 1 error in 11.04s (interrupted) | 0,0,123 | 30.5 | 0 / 9163 | 152 (written, no test run) | 2 / 2 |
| pydata__xarray-4493 | 0.12 | 4 skipped, 18 warnings, 1 error in 6.99s (interrupted) | 0,0,123 | 19.8 | 8792 / 8792 | 152 (written, no test run) | 1 / 0 |
| pydata__xarray-4510 | 0.12 | 4 skipped, 12 warnings, 6 errors in 8.54s (interrupted) | 0,0,123 | 23.4 | 2237 / 7194 | 148 (written, no test run) | 58 / 0 |
| pydata__xarray-4629 | 0.12 | 4 skipped, 12 warnings, 6 errors in 5.36s (interrupted) | 0,0,123 | 16.0 | 115 / 6513 | 149 (written, no test run) | 1 / 1 |
| pydata__xarray-4683 | 0.12 | 4 skipped, 12 warnings, 6 errors in 3.79s (interrupted) | 0,0,123 | 14.4 | 0 / 6521 | 150 (written, no test run) | 2 / 2 |
| pydata__xarray-4684 | 0.12 | 4 skipped, 18 warnings, 1 error in 5.06s (interrupted) | 0,0,123 | 14.9 | 401 / 8763 | 151 (written, no test run) | 31 / 0 |
| pydata__xarray-4687 | 0.12 | 4 skipped, 1 warning, 11 errors in 5.33s (interrupted) | 0,0,123 | 15.0 | 0 / 6437 | 165 (written, no test run) | 1 / 1 |
| pydata__xarray-4695 | 0.12 | 4 skipped, 12 warnings, 6 errors in 6.02s (interrupted) | 0,0,123 | 16.7 | 0 / 6519 | 150 (written, no test run) | 1 / 1 |
| pydata__xarray-4750 | 0.12 | 4 skipped, 12 warnings, 6 errors in 5.34s (interrupted) | 0,0,123 | 15.1 | 2538 / 6526 | 151 (written, no test run) | 4 / 4 |
| pydata__xarray-4758 | 0.12 | 4 skipped, 20 warnings, 1 error in 5.34s (interrupted) | 0,0,123 | 16.1 | 457 / 9044 | 152 (written, no test run) | 20 / 2 |
| pydata__xarray-4759 | 0.12 | 4 skipped, 18 warnings, 1 error in 4.95s (interrupted) | 0,0,123 | 15.3 | 115 / 8787 | 151 (written, no test run) | 19 / 19 |
| pydata__xarray-4767 | 0.12 | 4 skipped, 18 warnings, 1 error in 2.22s (interrupted) | 0,0,123 | 12.7 | 91 / 8767 | 151 (written, no test run) | 4 / 4 |
| pydata__xarray-4802 | 0.12 | 4 skipped, 18 warnings, 1 error in 5.39s (interrupted) | 0,0,123 | 15.8 | 0 / 8791 | 151 (written, no test run) | 3 / 3 |
| pydata__xarray-4819 | 0.12 | 4 skipped, 18 warnings, 1 error in 5.61s (interrupted) | 0,0,123 | 16.8 | 1749 / 8793 | 151 (written, no test run) | 3 / 0 |
| pydata__xarray-4827 | 0.12 | 4 skipped, 18 warnings, 1 error in 7.65s (interrupted) | 0,0,123 | 20.7 | 116 / 8805 | 152 (written, no test run) | 5 / 4 |
| pydata__xarray-4879 | 0.12 | 4 skipped, 1 warning, 1 error in 6.60s (interrupted) | 0,0,123 | 21.9 | 1543 / 11747 | 172 (written, no test run) | 1 / 0 |
| pydata__xarray-4911 | 0.12 | 4 skipped, 20 warnings, 1 error in 10.02s (interrupted) | 0,0,123 | 27.0 | 9161 / 9161 | 152 (written, no test run) | 60 / 0 |
| pydata__xarray-4939 | 0.12 | 4 skipped, 20 warnings, 1 error in 5.89s (interrupted) | 0,0,123 | 17.9 | 0 / 9251 | 152 (written, no test run) | 84 / 84 |
| pydata__xarray-4940 | 0.12 | 4 skipped, 20 warnings, 1 error in 5.54s (interrupted) | 0,0,123 | 15.9 | 2860 / 9251 | 153 (written, no test run) | 1 / 0 |
| pydata__xarray-4966 | 0.12 | 4 skipped, 20 warnings, 1 error in 7.76s (interrupted) | 0,0,123 | 25.0 | 0 / 9259 | 153 (written, no test run) | 4 / 4 |
| pydata__xarray-4994 | 0.12 | 4 skipped, 22 warnings, 1 error in 5.58s (interrupted) | 0,0,123 | 24.5 | 0 / 9405 | 152 (written, no test run) | 9 / 9 |
| pydata__xarray-5033 | 0.12 | 4 skipped, 20 warnings, 10 errors in 6.45s (interrupted) | 0,0,123 | 18.2 | 0 / 5981 | 152 (written, no test run) | 1 / 1 |
| pydata__xarray-5126 | 0.12 | 4 skipped, 18 warnings, 10 errors in 11.28s (interrupted) | 0,0,123 | 29.3 | 845 / 5986 | 154 (written, no test run) | 7 / 2 |
| pydata__xarray-5131 | 0.12 | 4 skipped, 20 warnings, 10 errors in 5.68s (interrupted) | 0,0,123 | 13.1 | 0 / 5979 | 152 (written, no test run) | 10 / 10 |
| pydata__xarray-5180 | 0.12 | 4 skipped, 18 warnings, 10 errors in 4.73s (interrupted) | 0,0,123 | 18.0 | 0 / 5984 | 154 (written, no test run) | 2 / 2 |
| pydata__xarray-5187 | 0.12 | 4 skipped, 18 warnings, 10 errors in 17.77s (interrupted) | 0,0,123 | 45.8 | 14 / 5986 | 154 (written, no test run) | 3 / 1 |
| pydata__xarray-5233 | 0.12 | 4 skipped, 1 warning, 11 errors in 7.01s (interrupted) | 0,0,123 | 21.4 | 0 / 6433 | 165 (written, no test run) | 71 / 71 |
| pydata__xarray-5362 | 0.18 | 4 skipped, 15 warnings, 10 errors in 9.28s (interrupted) | 0,0,123 | 25.2 | 0 / 6051 | 154 (written, no test run) | 2 / 2 |
| pydata__xarray-5365 | 0.18 | 4 skipped, 1 warning, 11 errors in 6.16s (interrupted) | 0,0,123 | 20.4 | 0 / 6407 | 164 (written, no test run) | 14 / 14 |
| pydata__xarray-5455 | 0.18 | 4 skipped, 15 warnings, 10 errors in 11.58s (interrupted) | 0,0,123 | 35.2 | 10 / 6102 | 156 (written, no test run) | 2 / 0 |
| pydata__xarray-5580 | 0.18 | 4 skipped, 70 warnings, 11 errors in 5.75s (interrupted) | 0,0,123 | 16.7 | 0 / 6112 | 156 (written, no test run) | 3 / 3 |
| pydata__xarray-5662 | 0.19 | 4 skipped, 1 warning, 11 errors in 7.54s (interrupted) | 0,0,123 | 26.9 | 0 / 6408 | 163 (written, no test run) | 5 / 5 |
| pydata__xarray-5682 | 0.19 | 4 skipped, 70 warnings, 11 errors in 3.00s (interrupted) | 0,0,123 | 15.8 | 0 / 6118 | 156 (written, no test run) | 0 / 0 |
| pydata__xarray-5731 | 0.19 | 4 skipped, 58 warnings, 11 errors in 15.44s (interrupted) | 0,0,123 | 44.5 | 224 / 6340 | 164 (written, no test run) | 3 / 0 |
| pydata__xarray-6386 | 2022.03 | 4 skipped, 1 warning, 11 errors in 6.03s (interrupted) | 0,0,123 | 19.1 | 0 / 6830 | 165 (written, no test run) | 1 / 1 |
| pydata__xarray-6394 | 2022.03 | 4 skipped, 1 warning, 11 errors in 12.44s (interrupted) | 0,0,123 | 33.1 | 0 / 6831 | 165 (written, no test run) | 1 / 1 |
| pydata__xarray-6400 | 2022.03 | 4 skipped, 1 warning, 11 errors in 9.40s (interrupted) | 0,0,123 | 31.0 | 1628 / 6987 | 165 (written, no test run) | 1 / 1 |
| pydata__xarray-6461 | 2022.03 | 4 skipped, 1 warning, 11 errors in 7.09s (interrupted) | 0,0,123 | 25.7 | 0 / 7011 | 165 (written, no test run) | 1 / 1 |
| pydata__xarray-6548 | 2022.03 | 4 skipped, 1 warning, 11 errors in 7.92s (interrupted) | 0,0,123 | 23.8 | 263 / 6969 | 165 (written, no test run) | 19 / 0 |
| pydata__xarray-6598 | 2022.03 | 4 skipped, 1 warning, 11 errors in 5.58s (interrupted) | 0,0,123 | 18.2 | 0 / 6975 | 165 (written, no test run) | 3 / 3 |
| pydata__xarray-6599 | 2022.03 | 4 skipped, 1 warning, 11 errors in 6.17s (interrupted) | 0,0,123 | 20.9 | 265 / 6972 | 165 (written, no test run) | 2 / 0 |
| pydata__xarray-6601 | 2022.03 | 4 skipped, 1 warning, 11 errors in 14.79s (interrupted) | 0,0,123 | 40.0 | 265 / 6972 | 165 (written, no test run) | 2 / 0 |
| pydata__xarray-6744 | 2022.06 | 4 skipped, 1 warning, 1 error in 6.38s (interrupted) | 0,0,123 | 22.9 | 0 / 11672 | 167 (written, no test run) | 6 / 6 |
| pydata__xarray-6798 | 2022.06 | 4 skipped, 2 warnings, 1 error in 8.49s (interrupted) | 0,0,123 | 28.9 | 1766 / 11688 | 168 (written, no test run) | 2 / 1 |
| pydata__xarray-6823 | 2022.06 | 4 skipped, 2 warnings, 1 error in 5.72s (interrupted) | 0,0,123 | 20.1 | 0 / 11689 | 168 (written, no test run) | 2 / 2 |
| pydata__xarray-6857 | 2022.06 | 4 skipped, 2 warnings, 1 error in 5.44s (interrupted) | 0,0,123 | 20.2 | 0 / 11697 | 170 (written, no test run) | 2 / 2 |
| pydata__xarray-6882 | 2022.06 | 4 skipped, 2 warnings, 1 error in 6.00s (interrupted) | 0,0,123 | 20.2 | 0 / 11691 | 168 (written, no test run) | 1 / 1 |
| pydata__xarray-6889 | 2022.06 | 4 skipped, 2 warnings, 1 error in 7.24s (interrupted) | 0,0,123 | 23.4 | 0 / 11695 | 170 (written, no test run) | 1 / 1 |
| pydata__xarray-6938 | 2022.06 | 4 skipped, 2 warnings, 1 error in 9.86s (interrupted) | 0,0,123 | 37.7 | 11557 / 11694 | 170 (written, no test run) | 1 / 0 |
| pydata__xarray-6971 | 2022.06 | 4 skipped, 1 warning, 1 error in 5.36s (interrupted) | 0,0,123 | 20.0 | 11591 / 11728 | 170 (written, no test run) | 9 / 0 |
| pydata__xarray-6992 | 2022.06 | 4 skipped, 1 warning, 1 error in 5.93s (interrupted) | 0,0,123 | 21.3 | 0 / 11723 | 169 (written, no test run) | 12 / 12 |
| pydata__xarray-7003 | 2022.06 | 4 skipped, 1 warning, 1 error in 5.16s (interrupted) | 0,0,123 | 18.8 | 1713 / 11710 | 170 (written, no test run) | 3 / 3 |
| pydata__xarray-7019 | 2022.06 | 4 skipped, 1 warning, 1 error in 6.62s (interrupted) | 0,0,123 | 22.7 | 10466 / 10610 | 174 (written, no test run) | 1 / 0 |
| pydata__xarray-7052 | 2022.06 | 4 skipped, 1 warning, 1 error in 4.83s (interrupted) | 0,0,123 | 18.6 | 4094 / 11742 | 171 (written, no test run) | 0 / 0 |
| pydata__xarray-7101 | 2022.06 | 4 skipped, 1 warning, 1 error in 5.41s (interrupted) | 0,0,123 | 20.3 | 0 / 11728 | 170 (written, no test run) | 2 / 2 |
| pydata__xarray-7105 | 2022.06 | 4 skipped, 1 warning, 1 error in 5.86s (interrupted) | 0,0,123 | 20.2 | 11605 / 11739 | 170 (written, no test run) | 2 / 0 |
| pydata__xarray-7112 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.62s (interrupted) | 0,0,123 | 22.1 | 110 / 11738 | 170 (written, no test run) | 6 / 6 |
| pydata__xarray-7120 | 2022.09 | 4 skipped, 1 warning, 1 error in 6.06s (interrupted) | 0,0,123 | 22.5 | 0 / 11732 | 170 (written, no test run) | 1 / 1 |
| pydata__xarray-7147 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.65s (interrupted) | 0,0,123 | 20.1 | 0 / 11740 | 170 (written, no test run) | 1 / 1 |
| pydata__xarray-7150 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.05s (interrupted) | 0,0,123 | 20.7 | 0 / 11741 | 170 (written, no test run) | 1 / 1 |
| pydata__xarray-7203 | 2022.09 | 4 skipped, 1 warning, 1 error in 3.19s (interrupted) | 0,0,123 | 18.0 | 0 / 11753 | 172 (written, no test run) | 2 / 2 |
| pydata__xarray-7229 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.46s (interrupted) | 0,0,123 | 20.0 | 0 / 11826 | 173 (written, no test run) | 1 / 1 |
| pydata__xarray-7233 | 2022.09 | 4 skipped, 1 warning, 1 error in 3.46s (interrupted) | 0,0,123 | 20.1 | 0 / 11812 | 173 (written, no test run) | 1 / 1 |
| pydata__xarray-7347 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.95s (interrupted) | 0,0,123 | 17.9 | 1748 / 11848 | 174 (written, no test run) | 1 / 1 |
| pydata__xarray-7391 | 2022.09 | 4 skipped, 1 warning, 1 error in 9.80s (interrupted) | 0,0,123 | 33.3 | 0 / 11968 | 174 (written, no test run) | 1 / 1 |
| pydata__xarray-7393 | 2022.09 | 4 skipped, 1 warning, 1 error in 5.29s (interrupted) | 0,0,123 | 19.2 | 0 / 11950 | 174 (written, no test run) | 0 / 0 |
| pydata__xarray-7400 | 2022.09 | 4 skipped, 1 warning, 1 error in 6.02s (interrupted) | 0,0,123 | 21.9 | 0 / 11966 | 174 (written, no test run) | 16 / 16 |

### no install (18 instances, versions 0.12-0.14)

- NameRTS's pytest run interrupted at collection (`Interrupted: N error(s) during collection`, nothing run): **18**; ran tests: 0; log not matched: 0.
- NameRTS raised (row has an error): 0.
- Init time: median 13.05 s (the plain suite: median 24.450000000000003 s).
- Selected 0 tests: 8; bugs with a missed failing test: 10 of 18; failing tests missed 26 of 38.

Collection errors that stopped NameRTS's run (first per instance): 15 x `xarray/tests/test_backends.py - ValueError: unconverted data remains wh...`; 3 x `xarray/tests/test_accessor_dt.py - ValueError: unconverted data remains...`

| Instance | Version | NameRTS pytest outcome | Return codes | Init s | Selected / tests | Data file (dep_dict files) | Failing / missed |
|---|---|---|---|---|---|---|---|
| pydata__xarray-3095 | 0.12 | 1 skipped, 26 warnings, 7 errors in 4.55s (interrupted) | 0,0,123 | 11.5 | 4025 / 4025 | 135 (written, no test run) | 1 / 0 |
| pydata__xarray-3114 | 0.12 | 1 skipped, 26 warnings, 7 errors in 4.86s (interrupted) | 0,0,123 | 12.2 | 0 / 4012 | 135 (written, no test run) | 1 / 1 |
| pydata__xarray-3151 | 0.12 | 1 skipped, 26 warnings, 7 errors in 5.10s (interrupted) | 0,0,123 | 12.7 | 58 / 4014 | 135 (written, no test run) | 1 / 0 |
| pydata__xarray-3156 | 0.12 | 1 skipped, 26 warnings, 7 errors in 4.38s (interrupted) | 0,0,123 | 10.9 | 0 / 4014 | 135 (written, no test run) | 1 / 1 |
| pydata__xarray-3159 | 0.12 | 2 skipped, 28 warnings, 7 errors in 5.66s (interrupted) | 0,0,123 | 15.8 | 4048 / 4048 | 137 (written, no test run) | 1 / 0 |
| pydata__xarray-3239 | 0.12 | 2 skipped, 28 warnings, 7 errors in 4.86s (interrupted) | 0,0,123 | 9.2 | 63 / 4058 | 137 (written, no test run) | 6 / 5 |
| pydata__xarray-3302 | 0.12 | 3 skipped, 10 warnings, 7 errors in 2.40s (interrupted) | 0,0,123 | 11.5 | 20 / 5046 | 144 (written, no test run) | 1 / 0 |
| pydata__xarray-3305 | 0.12 | 2 skipped, 28 warnings, 7 errors in 5.57s (interrupted) | 0,0,123 | 15.9 | 0 / 4058 | 137 (written, no test run) | 1 / 1 |
| pydata__xarray-3338 | 0.12 | 2 skipped, 8 warnings, 7 errors in 5.37s (interrupted) | 0,0,123 | 14.1 | 4048 / 4048 | 137 (written, no test run) | 3 / 0 |
| pydata__xarray-3364 | 0.12 | 2 skipped, 10 warnings, 7 errors in 4.85s (interrupted) | 0,0,123 | 13.0 | 0 / 4050 | 139 (written, no test run) | 2 / 2 |
| pydata__xarray-3406 | 0.12 | 3 skipped, 11 warnings, 7 errors in 2.09s (interrupted) | 0,0,123 | 10.0 | 0 / 5055 | 142 (written, no test run) | 1 / 1 |
| pydata__xarray-3520 | 0.12 | 3 skipped, 10 warnings, 7 errors in 4.37s (interrupted) | 0,0,123 | 18.6 | 1422 / 5064 | 144 (written, no test run) | 1 / 0 |
| pydata__xarray-3527 | 0.12 | 3 skipped, 10 warnings, 7 errors in 2.36s (interrupted) | 0,0,123 | 10.7 | 1702 / 5065 | 144 (written, no test run) | 2 / 0 |
| pydata__xarray-3631 | 0.12 | 3 skipped, 14 warnings, 8 errors in 7.18s (interrupted) | 0,0,123 | 17.8 | 14 / 5096 | 144 (written, no test run) | 1 / 1 |
| pydata__xarray-3635 | 0.12 | 3 skipped, 10 warnings, 7 errors in 12.25s (interrupted) | 0,0,123 | 33.9 | 0 / 5090 | 144 (written, no test run) | 4 / 4 |
| pydata__xarray-3637 | 0.12 | 3 skipped, 10 warnings, 7 errors in 5.48s (interrupted) | 0,0,123 | 14.1 | 0 / 5096 | 144 (written, no test run) | 9 / 9 |
| pydata__xarray-3649 | 0.12 | 3 skipped, 10 warnings, 8 errors in 4.99s (interrupted) | 0,0,123 | 13.6 | 64 / 5085 | 144 (written, no test run) | 1 / 0 |
| pydata__xarray-3677 | 0.12 | 3 skipped, 14 warnings, 8 errors in 4.79s (interrupted) | 0,0,123 | 13.1 | 0 / 5093 | 144 (written, no test run) | 1 / 1 |

### Conclusion

NameRTS **failed to run** on 103 of 103 xarray instances: its own pytest run stops at the first test file that fails to collect (it does not pass `--continue-on-collection-errors`, which the harness's runs use), so it ran no test; its data file is written but describes no test run, and its selection is mostly nothing. These rows are marked **tool did not run** and are never counted as NameRTS misses; NameRTS's numbers are reported over the instances where it ran, with that count:

- tool did not run: 103 instances (85 installed, 18 no install); their 'missed' failing tests: 1326 of 1696.
- instances where NameRTS's run executed tests: 0.
- instances whose NameRTS log could not be matched: 0.

Other repositories, NameRTS initial runs interrupted at collection / all initial runs: seaborn 0/36; flask 0/20; pylint 22/38; sphinx 34/36.

## b) B1b skips

Current rows: 200; skipped: 32. The rise from 5 to 32 is the pytest and sphinx 4.1 environments, whose code does not run on Python 3.12 (results/b1b/ENV_NOTES.md). Superseded rows (kept in superseded.jsonl): 22.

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
| sqlglot | 52 | 9e6e45f6da7b | proviso-v2.3.1 | v2.3.2: recorded on v2.3.1 (before the switch at 04:56 UTC) and re-scored offline with v2.3.2 (tools[proviso-v2.3.2], 104 pair-scenarios), selections identical |
| pygments | 52 | 9e6e45f6da7b | proviso-v2.3.1 | v2.3.2: recorded on v2.3.1 (before the switch at 04:56 UTC) and re-scored offline with v2.3.2 (tools[proviso-v2.3.2], 104 pair-scenarios), selections identical |
| loguru | 50 | 9e6e45f6da7b | proviso-v2.3.1 | v2.3.2: recorded on v2.3.1 (before the switch at 04:56 UTC) and re-scored offline with v2.3.2 (tools[proviso-v2.3.2], 100 pair-scenarios), selections identical |
| datasette | 52 | a36ffe0eb513 | proviso-v2.3.2 | v2.3.2: ran on v2.3.2 |
| pvlib | 50 | a36ffe0eb513 | proviso-v2.3.2 | v2.3.2: ran on v2.3.2 |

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

## d) NameRTS and EkstaP in the finished B1 projects

Per pair: the outcome of each tool's own initial pytest run (its log in `$PROVISO_WORK/<project>/nr-logs`, matched by worker tree and time of day), tests it selected (scenario S), and whether its cache was written (`dependencies.json` with its static graph `dep_dict`). A tool **ran** when its pytest run executed tests (passed or failed ones, not interrupted at collection). Their `dynamic_deps` (dynamic imports seen while the tests ran) held only pytest's own module loader in the caches looked at (pygments, where both tools ran, and xarray), so it is not a sign of failure either way.

### sqlglot (52 pairs)

- ekstap ran: 52; namerts ran: 52

| Pair | NameRTS: run / pytest outcome | NameRTS selected (S) | NameRTS data (dep_dict files) | EkstaP: run / pytest outcome | EkstaP selected (S) | EkstaP data | Failing (S) |
|---|---|---|---|---|---|---|---|
| 7f1cf60c88 | ran (log not kept; data written and tests selected) / - | 662 / 1321 | 255 | ran / 2 failed, 1324 passed in 98.73s (0:01:38) | 1321 / 1321 | 255 | 1 |
| f2b81bfb2d | ran (log not kept; data written and tests selected) / - | 1076 / 1321 | 255 | ran / 2 failed, 1324 passed in 110.12s (0:01:50) | 1321 / 1321 | 255 | 1 |
| 022bb41fc5 | ran (log not kept; data written and tests selected) / - | 110 / 1321 | 255 | ran / 2 failed, 1324 passed in 88.65s (0:01:28) | 1321 / 1321 | 255 | 0 |
| aa64321744 | ran (log not kept; data written and tests selected) / - | 472 / 1321 | 255 | ran / 2 failed, 1324 passed in 116.07s (0:01:56) | 1321 / 1321 | 255 | 1 |
| b7e515399a | ran (log not kept; data written and tests selected) / - | 268 / 1320 | 255 | ran / 2 failed, 1323 passed in 83.15s (0:01:23) | 1320 / 1320 | 255 | 0 |
| 6aeb6a0ab7 | ran / 2 failed, 1321 passed in 77.52s (0:01:17) | 849 / 1318 | 255 | ran / 2 failed, 1321 passed in 69.30s (0:01:09) | 1318 / 1318 | 255 | 0 |
| 3096a591d6 | ran / 2 failed, 1318 passed in 75.03s (0:01:15) | 0 / 1315 | 255 | ran / 2 failed, 1318 passed in 71.75s (0:01:11) | 1315 / 1315 | 255 | 0 |
| f8606fe8f9 | ran / 2 failed, 1318 passed in 76.70s (0:01:16) | 1186 / 1315 | 255 | ran / 2 failed, 1318 passed in 67.42s (0:01:07) | 1315 / 1315 | 255 | 0 |
| f5dd70bff7 | ran / 2 failed, 1317 passed in 74.90s (0:01:14) | 845 / 1314 | 255 | ran / 2 failed, 1317 passed in 69.40s (0:01:09) | 1314 / 1314 | 255 | 4 |
| e1e0d2e52f | ran / 2 failed, 1317 passed in 75.30s (0:01:15) | 1185 / 1314 | 255 | ran / 2 failed, 1317 passed in 80.87s (0:01:20) | 1314 / 1314 | 255 | 0 |
| 818483464b | ran / 2 failed, 1315 passed in 74.37s (0:01:14) | 1183 / 1312 | 255 | ran / 2 failed, 1315 passed in 68.39s (0:01:08) | 1312 / 1312 | 255 | 0 |
| af9915fa4c | ran / 2 failed, 1314 passed in 74.61s (0:01:14) | 1211 / 1311 | 255 | ran / 2 failed, 1314 passed in 71.04s (0:01:11) | 1311 / 1311 | 255 | 0 |
| 48beaa64b8 | ran / 2 failed, 1314 passed in 72.68s (0:01:12) | 99 / 1311 | 255 | ran / 2 failed, 1314 passed in 77.67s (0:01:17) | 1311 / 1311 | 255 | 0 |
| 30958d6152 | ran / 2 failed, 1314 passed in 72.28s (0:01:12) | 471 / 1311 | 255 | ran / 2 failed, 1314 passed in 81.37s (0:01:21) | 1311 / 1311 | 255 | 0 |
| 6de29fdce7 | ran / 2 failed, 1314 passed in 85.64s (0:01:25) | 1182 / 1311 | 255 | ran / 2 failed, 1314 passed in 69.07s (0:01:09) | 1311 / 1311 | 255 | 1 |
| 5b7b413451 | ran / 2 failed, 1314 passed in 68.22s (0:01:08) | 471 / 1311 | 255 | ran / 2 failed, 1314 passed in 67.23s (0:01:07) | 1311 / 1311 | 255 | 0 |
| d5d436bc32 | ran / 2 failed, 1314 passed in 72.67s (0:01:12) | 1235 / 1311 | 255 | ran / 2 failed, 1314 passed in 76.28s (0:01:16) | 1311 / 1311 | 255 | 0 |
| e3ed74860f | ran / 2 failed, 1312 passed in 82.71s (0:01:22) | 1185 / 1309 | 255 | ran / 2 failed, 1312 passed in 75.43s (0:01:15) | 1309 / 1309 | 255 | 0 |
| fc8178edd3 | ran / 2 failed, 1312 passed in 84.33s (0:01:24) | 0 / 1309 | 255 | ran / 2 failed, 1312 passed in 68.95s (0:01:08) | 1309 / 1309 | 255 | 0 |
| ee7567c86d | ran / 2 failed, 1312 passed in 84.53s (0:01:24) | 1042 / 1309 | 255 | ran / 2 failed, 1312 passed in 87.85s (0:01:27) | 1309 / 1309 | 255 | 2 |
| 971d004474 | ran / 2 failed, 1312 passed in 78.36s (0:01:18) | 1146 / 1309 | 255 | ran / 2 failed, 1312 passed in 79.01s (0:01:19) | 1309 / 1309 | 255 | 0 |
| 50d7ce4a98 | ran / 2 failed, 1312 passed in 83.74s (0:01:23) | 0 / 1309 | 255 | ran / 2 failed, 1312 passed in 66.58s (0:01:06) | 1309 / 1309 | 255 | 0 |
| 51587ffdec | ran / 2 failed, 1312 passed in 79.79s (0:01:19) | 294 / 1309 | 255 | ran / 2 failed, 1312 passed in 86.28s (0:01:26) | 1309 / 1309 | 255 | 0 |
| c7957e8c86 | ran / 2 failed, 1312 passed in 75.75s (0:01:15) | 210 / 1309 | 255 | ran / 2 failed, 1312 passed in 74.08s (0:01:14) | 1309 / 1309 | 255 | 0 |
| 74d8bec7dd | ran / 2 failed, 1312 passed in 77.09s (0:01:17) | 1180 / 1309 | 255 | ran / 2 failed, 1312 passed in 67.34s (0:01:07) | 1309 / 1309 | 255 | 0 |
| a980f01713 | ran / 2 failed, 1311 passed in 76.41s (0:01:16) | 1179 / 1308 | 255 | ran / 2 failed, 1311 passed in 103.24s (0:01:43) | 1308 / 1308 | 255 | 0 |
| 47b94d424a | ran / 2 failed, 1311 passed in 92.22s (0:01:32) | 1194 / 1308 | 255 | ran / 2 failed, 1311 passed in 69.30s (0:01:09) | 1308 / 1308 | 255 | 0 |
| 7fb054f17f | ran / 2 failed, 1311 passed in 75.22s (0:01:15) | 0 / 1308 | 255 | ran / 2 failed, 1311 passed in 66.90s (0:01:06) | 1308 / 1308 | 255 | 0 |
| f337c70ee4 | ran / 2 failed, 1306 passed in 75.67s (0:01:15) | 1227 / 1303 | 255 | ran / 2 failed, 1306 passed in 89.38s (0:01:29) | 1303 / 1303 | 255 | 0 |
| a7fcf9e07f | ran / 2 failed, 1306 passed in 99.73s (0:01:39) | 1174 / 1303 | 255 | ran / 2 failed, 1306 passed in 69.89s (0:01:09) | 1303 / 1303 | 255 | 1 |
| 5e6887adc8 | ran / 2 failed, 1305 passed in 94.89s (0:01:34) | 1173 / 1302 | 255 | ran / 2 failed, 1305 passed in 91.96s (0:01:31) | 1302 / 1302 | 255 | 1 |
| fc4964bbe8 | ran / 2 failed, 1302 passed in 94.66s (0:01:34) | 1170 / 1299 | 255 | ran / 2 failed, 1302 passed in 76.65s (0:01:16) | 1299 / 1299 | 255 | 0 |
| 8a713b6e49 | ran / 2 failed, 1302 passed in 75.59s (0:01:15) | 0 / 1299 | 255 | ran / 2 failed, 1302 passed in 68.80s (0:01:08) | 0 / 1299 | 255 | 0 |
| a6698b765b | ran / 2 failed, 1302 passed in 99.86s (0:01:39) | 1170 / 1299 | 255 | ran / 2 failed, 1302 passed in 66.36s (0:01:06) | 1299 / 1299 | 255 | 0 |
| 0ceaf1319e | ran / 2 failed, 1302 passed in 105.70s (0:01:45) | 105 / 1299 | 255 | ran / 2 failed, 1302 passed in 70.72s (0:01:10) | 1299 / 1299 | 255 | 0 |
| bffcdefc16 | ran / 2 failed, 1301 passed in 67.40s (0:01:07) | 1222 / 1298 | 255 | ran / 2 failed, 1301 passed in 71.37s (0:01:11) | 1298 / 1298 | 255 | 0 |
| b65592b458 | ran / 2 failed, 1301 passed in 74.50s (0:01:14) | 1222 / 1298 | 255 | ran / 2 failed, 1301 passed in 67.29s (0:01:07) | 1298 / 1298 | 255 | 0 |
| b12b50fc06 | ran / 2 failed, 1301 passed in 74.62s (0:01:14) | 463 / 1298 | 255 | ran / 2 failed, 1301 passed in 69.29s (0:01:09) | 1298 / 1298 | 255 | 1 |
| 5fc93a9eab | ran / 2 failed, 1301 passed in 72.47s (0:01:12) | 463 / 1298 | 255 | ran / 2 failed, 1301 passed in 84.97s (0:01:24) | 1298 / 1298 | 255 | 0 |
| 1d2a99b9cc | ran / 2 failed, 1302 passed in 67.31s (0:01:07) | 1170 / 1299 | 255 | ran / 2 failed, 1302 passed in 66.57s (0:01:06) | 1299 / 1299 | 255 | 0 |
| 268ad021b8 | ran / 2 failed, 1301 passed in 83.33s (0:01:23) | 0 / 1298 | 255 | ran / 2 failed, 1301 passed in 70.41s (0:01:10) | 1298 / 1298 | 255 | 0 |
| 5fe5606b90 | ran / 2 failed, 1301 passed in 91.48s (0:01:31) | 1222 / 1298 | 255 | ran / 2 failed, 1301 passed in 76.28s (0:01:16) | 1298 / 1298 | 255 | 1 |
| 13463de608 | ran / 2 failed, 1301 passed in 70.71s (0:01:10) | 105 / 1298 | 255 | ran / 2 failed, 1301 passed in 70.08s (0:01:10) | 1298 / 1298 | 255 | 0 |
| 06fdfb4d20 | ran / 2 failed, 1301 passed in 90.36s (0:01:30) | 0 / 1298 | 255 | ran / 2 failed, 1301 passed in 70.32s (0:01:10) | 0 / 1298 | 255 | 0 |
| 5cc5ef046e | ran / 2 failed, 1301 passed in 76.58s (0:01:16) | 1222 / 1298 | 255 | ran / 2 failed, 1301 passed in 69.64s (0:01:09) | 1298 / 1298 | 255 | 1 |
| db3931c8ba | ran / 2 failed, 1301 passed in 91.75s (0:01:31) | 1222 / 1298 | 255 | ran / 2 failed, 1301 passed in 67.67s (0:01:07) | 1298 / 1298 | 255 | 0 |
| fdc0339b21 | ran / 2 failed, 1300 passed in 97.73s (0:01:37) | 1221 / 1297 | 255 | ran / 2 failed, 1300 passed in 71.88s (0:01:11) | 1297 / 1297 | 255 | 1 |
| 49d6ed4366 | ran / 2 failed, 1299 passed, 300 warnings in 61.61s (0:01:01) | 1220 / 1296 | 255 | ran / 2 failed, 1299 passed, 300 warnings in 77.84s (0:01:17) | 1296 / 1296 | 255 | 2 |
| 15a77f1d89 | ran / 2 failed, 1298 passed, 300 warnings in 62.89s (0:01:02) | 1234 / 1295 | 255 | ran / 2 failed, 1298 passed, 300 warnings in 60.29s (0:01:00) | 1295 / 1295 | 255 | 2 |
| c7778cf56d | ran / 2 failed, 1298 passed, 300 warnings in 64.92s (0:01:04) | 0 / 1295 | 255 | ran / 2 failed, 1298 passed, 300 warnings in 75.89s (0:01:15) | 1295 / 1295 | 255 | 0 |
| 5d997d94d8 | ran / 2 failed, 1296 passed, 300 warnings in 65.72s (0:01:05) | 1164 / 1293 | 255 | ran / 2 failed, 1296 passed, 300 warnings in 62.04s (0:01:02) | 1293 / 1293 | 255 | 0 |
| cb5d8da1ba | ran / 2 failed, 1296 passed, 300 warnings in 62.62s (0:01:02) | 0 / 1293 | 255 | ran / 2 failed, 1296 passed, 300 warnings in 72.14s (0:01:12) | 1293 / 1293 | 255 | 1 |

### pygments (52 pairs)

- ekstap ran: 52; namerts ran: 52

| Pair | NameRTS: run / pytest outcome | NameRTS selected (S) | NameRTS data (dep_dict files) | EkstaP: run / pytest outcome | EkstaP selected (S) | EkstaP data | Failing (S) |
|---|---|---|---|---|---|---|---|
| a43b45dcf0 | ran / 3822 passed, 16 skipped, 3 warnings in 9.13s | 0 / 5343 | 404 | ran / 3822 passed, 16 skipped, 3 warnings in 8.92s | 3831 / 5343 | 404 | 0 |
| d8f14cb395 | ran / 3822 passed, 16 skipped, 3 warnings in 9.18s | 0 / 5343 | 404 | ran / 3822 passed, 16 skipped, 3 warnings in 8.91s | 0 / 5343 | 404 | 0 |
| 19c581704c | ran / 3822 passed, 16 skipped, 3 warnings in 9.01s | 0 / 5343 | 404 | ran / 3822 passed, 16 skipped, 3 warnings in 8.88s | 178 / 5343 | 404 | 0 |
| 9992e0992a | ran / 3822 passed, 16 skipped, 3 warnings in 10.61s | 0 / 5343 | 404 | ran / 3822 passed, 16 skipped, 3 warnings in 9.31s | 706 / 5343 | 404 | 0 |
| bd225771e8 | ran / 3822 passed, 16 skipped, 3 warnings in 10.62s | 0 / 5343 | 404 | ran / 3822 passed, 16 skipped, 3 warnings in 10.05s | 18 / 5343 | 404 | 0 |
| 6a62df1d1f | ran / 3822 passed, 16 skipped, 3 warnings in 10.44s | 0 / 5343 | 404 | ran / 3822 passed, 16 skipped, 3 warnings in 11.19s | 0 / 5343 | 404 | 1 |
| aabba32860 | ran / 3822 passed, 16 skipped, 3 warnings in 12.78s | 0 / 5343 | 404 | ran / 3822 passed, 16 skipped, 3 warnings in 11.20s | 18 / 5343 | 404 | 0 |
| d3441d00a3 | ran / 3817 passed, 16 skipped, 3 warnings in 13.13s | 3170 / 5329 | 404 | ran / 3817 passed, 16 skipped, 3 warnings in 12.15s | 3826 / 5329 | 404 | 0 |
| 8549c5a796 | ran / 3817 passed, 16 skipped, 3 warnings in 12.09s | 30 / 5329 | 404 | ran / 3817 passed, 16 skipped, 3 warnings in 11.41s | 30 / 5329 | 404 | 0 |
| bc57a65d61 | ran / 3817 passed, 16 skipped, 3 warnings in 10.21s | 0 / 5328 | 404 | ran / 3817 passed, 16 skipped, 3 warnings in 8.35s | 18 / 5328 | 404 | 0 |
| 82e3442fa3 | ran / 3816 passed, 16 skipped, 3 warnings in 10.17s | 0 / 5326 | 404 | ran / 3816 passed, 16 skipped, 3 warnings in 9.61s | 0 / 5326 | 404 | 0 |
| 2f0d713b39 | ran / 3815 passed, 16 skipped, 3 warnings in 9.76s | 0 / 5325 | 404 | ran / 3815 passed, 16 skipped, 3 warnings in 9.22s | 0 / 5325 | 404 | 0 |
| 6a7aa837d5 | ran / 3815 passed, 16 skipped, 3 warnings in 10.92s | 0 / 5324 | 404 | ran / 3815 passed, 16 skipped, 3 warnings in 9.72s | 18 / 5324 | 404 | 0 |
| 5b57beacc2 | ran / 3815 passed, 16 skipped, 3 warnings in 10.60s | 0 / 5323 | 404 | ran / 3815 passed, 16 skipped, 3 warnings in 9.89s | 0 / 5323 | 404 | 0 |
| 57c3727829 | ran / 3815 passed, 16 skipped, 3 warnings in 10.28s | 0 / 5322 | 404 | ran / 3815 passed, 16 skipped, 3 warnings in 8.61s | 0 / 5322 | 404 | 0 |
| 7a45519e88 | ran / 3815 passed, 16 skipped, 3 warnings in 9.68s | 0 / 5322 | 404 | ran / 3815 passed, 16 skipped, 3 warnings in 8.38s | 0 / 5322 | 404 | 1 |
| 5b7a089b15 | ran / 3815 passed, 16 skipped, 3 warnings in 8.61s | 0 / 5321 | 404 | ran / 3815 passed, 16 skipped, 3 warnings in 9.31s | 0 / 5321 | 404 | 0 |
| f05190042c | ran / 3815 passed, 16 skipped, 3 warnings in 9.88s | 0 / 5320 | 404 | ran / 3815 passed, 16 skipped, 3 warnings in 8.23s | 18 / 5320 | 404 | 0 |
| e1d0cd038c | ran / 3815 passed, 16 skipped, 3 warnings in 14.40s | 0 / 5319 | 404 | ran / 3815 passed, 16 skipped, 3 warnings in 13.89s | 0 / 5319 | 404 | 0 |
| 86ee7c61a5 | ran / 3815 passed, 16 skipped, 3 warnings in 14.48s | 0 / 5318 | 404 | ran / 3815 passed, 16 skipped, 3 warnings in 11.94s | 18 / 5318 | 404 | 0 |
| ee289546df | ran / 3809 passed, 16 skipped, 3 warnings in 12.37s | 0 / 5312 | 404 | ran / 3809 passed, 16 skipped, 3 warnings in 10.72s | 3 / 5312 | 404 | 0 |
| 8c7866d226 | ran / 3809 passed, 16 skipped, 3 warnings in 11.63s | 0 / 5311 | 404 | ran / 3809 passed, 16 skipped, 3 warnings in 8.97s | 0 / 5311 | 404 | 0 |
| b6aaaca75f | ran / 3808 passed, 16 skipped, 3 warnings in 11.31s | 0 / 5310 | 404 | ran / 3808 passed, 16 skipped, 3 warnings in 9.23s | 0 / 5310 | 404 | 0 |
| 9c436b34cc | ran / 3807 passed, 16 skipped, 3 warnings in 12.34s | 0 / 5308 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 10.29s | 0 / 5308 | 404 | 1 |
| 6c2cf2819a | ran / 3807 passed, 16 skipped, 3 warnings in 11.20s | 0 / 5308 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 10.05s | 0 / 5308 | 404 | 0 |
| 6ea4ac5192 | ran / 3807 passed, 16 skipped, 3 warnings in 11.31s | 0 / 5307 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 10.88s | 0 / 5307 | 404 | 0 |
| 1d0e749f63 | ran / 3807 passed, 16 skipped, 3 warnings in 14.15s | 0 / 5307 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 9.52s | 0 / 5307 | 404 | 0 |
| 38c6c59e3f | ran / 3807 passed, 16 skipped, 3 warnings in 11.26s | 0 / 5307 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 11.32s | 0 / 5307 | 404 | 0 |
| f1a9151581 | ran / 3807 passed, 16 skipped, 3 warnings in 11.36s | 0 / 5306 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 9.65s | 0 / 5306 | 404 | 0 |
| 8882fe3238 | ran / 3807 passed, 16 skipped, 3 warnings in 9.84s | 0 / 5305 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 9.51s | 69 / 5305 | 404 | 0 |
| 7de59ba70c | ran / 3807 passed, 16 skipped, 3 warnings in 12.96s | 0 / 5305 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 10.76s | 0 / 5305 | 404 | 0 |
| 7701d32e46 | ran / 3807 passed, 16 skipped, 3 warnings in 13.54s | 0 / 5304 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 10.61s | 9 / 5304 | 404 | 0 |
| 8cc5e980a0 | ran / 3807 passed, 16 skipped, 3 warnings in 11.36s | 0 / 5304 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 10.39s | 720 / 5304 | 404 | 0 |
| 7c19615049 | ran / 3807 passed, 16 skipped, 3 warnings in 12.59s | 0 / 5305 | 404 | ran / 3807 passed, 16 skipped, 3 warnings in 11.81s | 0 / 5305 | 404 | 1 |
| ce720cb816 | ran / 3805 passed, 16 skipped, 3 warnings in 11.35s | 17 / 5303 | 404 | ran / 3805 passed, 16 skipped, 3 warnings in 11.09s | 3814 / 5303 | 404 | 0 |
| c97c0b54f5 | ran / 3804 passed, 16 skipped, 3 warnings in 11.60s | 0 / 5302 | 404 | ran / 3804 passed, 16 skipped, 3 warnings in 10.69s | 0 / 5302 | 404 | 1 |
| 53750ec8de | ran / 3804 passed, 16 skipped, 3 warnings in 12.96s | 0 / 5302 | 404 | ran / 3804 passed, 16 skipped, 3 warnings in 10.67s | 0 / 5302 | 404 | 0 |
| 2cad264205 | ran / 3804 passed, 16 skipped, 3 warnings in 14.55s | 0 / 5302 | 404 | ran / 3804 passed, 16 skipped, 3 warnings in 13.07s | 0 / 5302 | 404 | 0 |
| 5b198488bb | ran / 3804 passed, 16 skipped, 3 warnings in 14.48s | 0 / 5302 | 404 | ran / 3804 passed, 16 skipped, 3 warnings in 13.22s | 0 / 5302 | 404 | 0 |
| dab45b6e44 | ran / 3804 passed, 16 skipped, 3 warnings in 10.84s | 0 / 5301 | 404 | ran / 3804 passed, 16 skipped, 3 warnings in 8.83s | 0 / 5301 | 404 | 1 |
| f7c11a0ff9 | ran / 3804 passed, 16 skipped, 3 warnings in 11.40s | 0 / 5301 | 404 | ran / 3804 passed, 16 skipped, 3 warnings in 9.29s | 0 / 5301 | 404 | 0 |
| 85ded1d005 | ran / 3804 passed, 16 skipped, 3 warnings in 11.72s | 0 / 5301 | 404 | ran / 3804 passed, 16 skipped, 3 warnings in 9.69s | 0 / 5301 | 404 | 0 |
| ba6c1d6d6c | ran / 3804 passed, 16 skipped, 3 warnings in 12.46s | 0 / 5301 | 404 | ran / 3804 passed, 16 skipped, 3 warnings in 10.37s | 0 / 5301 | 404 | 2 |
| a21449839c | ran / 1 failed, 3803 passed, 16 skipped, 3 warnings in 13.40s | 0 / 5299 | 404 | ran / 1 failed, 3803 passed, 16 skipped, 3 warnings in 13.73s | 0 / 5299 | 404 | 0 |
| a0204f6906 | ran / 1 failed, 3803 passed, 16 skipped, 3 warnings in 15.20s | 0 / 5298 | 404 | ran / 1 failed, 3803 passed, 16 skipped, 3 warnings in 11.75s | 0 / 5298 | 404 | 0 |
| fa42af4eba | ran / 1 failed, 3803 passed, 16 skipped, 3 warnings in 14.46s | 0 / 5298 | 404 | ran / 1 failed, 3803 passed, 16 skipped, 3 warnings in 12.07s | 0 / 5298 | 404 | 0 |
| 4a8a7b2c28 | ran / 3804 passed, 16 skipped, 3 warnings in 11.30s | 2498 / 5299 | 403 | ran / 3804 passed, 16 skipped, 3 warnings in 9.37s | 3813 / 5299 | 403 | 1 |
| 28e58aa93c | ran / 3804 passed, 16 skipped, 3 warnings in 10.45s | 0 / 5298 | 403 | ran / 3804 passed, 16 skipped, 3 warnings in 12.67s | 0 / 5298 | 403 | 0 |
| 312dd03faf | ran / 3803 passed, 16 skipped, 3 warnings in 12.62s | 0 / 5296 | 403 | ran / 3803 passed, 16 skipped, 3 warnings in 10.32s | 3 / 5296 | 403 | 0 |
| 857e46ae5b | ran / 3803 passed, 16 skipped, 3 warnings in 12.47s | 0 / 5295 | 403 | ran / 3803 passed, 16 skipped, 3 warnings in 11.28s | 0 / 5295 | 403 | 0 |
| 760627e545 | ran / 3803 passed, 16 skipped, 3 warnings in 12.03s | 0 / 5294 | 403 | ran / 3803 passed, 16 skipped, 3 warnings in 9.93s | 0 / 5294 | 403 | 0 |
| 328319ca34 | ran / 3803 passed, 16 skipped, 3 warnings in 9.50s | 0 / 5291 | 403 | ran / 3803 passed, 16 skipped, 3 warnings in 7.75s | 0 / 5291 | 403 | 0 |

### loguru (50 pairs)

- ekstap ran: 50; namerts ran: 50

| Pair | NameRTS: run / pytest outcome | NameRTS selected (S) | NameRTS data (dep_dict files) | EkstaP: run / pytest outcome | EkstaP selected (S) | EkstaP data | Failing (S) |
|---|---|---|---|---|---|---|---|
| 940b7cfea0 | ran / 97 failed, 1376 passed, 28 skipped in 64.21s (0:01:04) | 0 / 1446 | 73 | ran / 54 failed, 1419 passed, 28 skipped in 68.14s (0:01:08) | 1418 / 1446 | 73 | 0 |
| dcf42d9625 | ran / 97 failed, 1376 passed, 28 skipped in 64.63s (0:01:04) | 1418 / 1446 | 73 | ran / 55 failed, 1418 passed, 28 skipped in 68.54s (0:01:08) | 1418 / 1446 | 73 | 0 |
| 76355dd97c | ran / 97 failed, 1377 passed, 28 skipped, 1 warning in 64.62s (0:0 | 25 / 1446 | 73 | ran / 55 failed, 1419 passed, 28 skipped, 1 warning in 68.44s (0:0 | 1419 / 1446 | 73 | 0 |
| 268bd3c163 | ran / 96 failed, 1378 passed, 28 skipped in 65.22s (0:01:05) | 0 / 1447 | 73 | ran / 55 failed, 1419 passed, 28 skipped in 68.08s (0:01:08) | 0 / 1447 | 73 | 0 |
| 9311c763bb | ran / 97 failed, 1374 passed, 28 skipped in 64.04s (0:01:04) | 329 / 1443 | 73 | ran / 55 failed, 1416 passed, 28 skipped in 68.41s (0:01:08) | 1416 / 1443 | 73 | 17 |
| 83c9d11899 | ran / 92 failed, 1379 passed, 28 skipped in 65.04s (0:01:05) | 1471 / 1498 | 73 | ran / 1 failed, 1470 passed, 28 skipped in 68.21s (0:01:08) | 1471 / 1498 | 73 | 1 |
| 6af1cafaa2 | ran / 93 failed, 1378 passed, 28 skipped in 68.55s (0:01:08) | 0 / 1498 | 73 | ran / 1471 passed, 28 skipped in 68.04s (0:01:08) | 0 / 1498 | 73 | 0 |
| 80f05fd263 | ran / 92 failed, 1379 passed, 28 skipped in 70.55s (0:01:10) | 669 / 1497 | 72 | ran / 1471 passed, 28 skipped in 68.38s (0:01:08) | 1470 / 1497 | 72 | 0 |
| 91e3646e8c | ran / 93 failed, 1378 passed, 28 skipped in 65.78s (0:01:05) | 1470 / 1497 | 72 | ran / 1 failed, 1470 passed, 28 skipped in 66.64s (0:01:06) | 1470 / 1497 | 72 | 0 |
| 3a901de465 | ran / 92 failed, 1381 passed, 28 skipped in 69.96s (0:01:09) | 1472 / 1499 | 72 | ran / 1 failed, 1472 passed, 28 skipped in 71.13s (0:01:11) | 1472 / 1499 | 72 | 0 |
| 46fd1b3c59 | ran / 93 failed, 1380 passed, 28 skipped in 73.11s (0:01:13) | 1472 / 1499 | 72 | ran / 1 failed, 1472 passed, 28 skipped in 75.50s (0:01:15) | 1472 / 1499 | 72 | 0 |
| 08e7ccc8c7 | ran / 92 failed, 1381 passed, 28 skipped in 70.48s (0:01:10) | 160 / 1500 | 72 | ran / 1473 passed, 28 skipped in 78.19s (0:01:18) | 1473 / 1500 | 72 | 0 |
| 8c3c8e4544 | ran / 92 failed, 1381 passed, 28 skipped in 68.66s (0:01:08) | 1472 / 1499 | 72 | ran / 1473 passed, 28 skipped in 71.78s (0:01:11) | 1472 / 1499 | 72 | 0 |
| 636666265c | ran / 92 failed, 1389 passed, 28 skipped in 67.90s (0:01:07) | 1481 / 1508 | 72 | ran / 1 failed, 1480 passed, 28 skipped in 70.04s (0:01:10) | 1481 / 1508 | 72 | 0 |
| 620772ad02 | ran / 93 failed, 1388 passed, 28 skipped in 69.18s (0:01:09) | 1480 / 1507 | 72 | ran / 1481 passed, 28 skipped in 71.85s (0:01:11) | 1480 / 1507 | 72 | 2 |
| 11cc211966 | ran / 93 failed, 1388 passed, 28 skipped in 70.18s (0:01:10) | 0 / 1507 | 72 | ran / 1 failed, 1480 passed, 28 skipped in 79.15s (0:01:19) | 0 / 1507 | 72 | 0 |
| 31d02f046d | ran / 92 failed, 1396 passed, 28 skipped in 68.16s (0:01:08) | 0 / 1514 | 72 | ran / 1488 passed, 28 skipped in 72.04s (0:01:12) | 1487 / 1514 | 72 | 0 |
| 280e584e94 | ran / 93 failed, 1395 passed, 28 skipped in 66.33s (0:01:06) | 1197 / 1514 | 72 | ran / 1488 passed, 28 skipped in 72.03s (0:01:12) | 1487 / 1514 | 72 | 0 |
| ed0daf8b63 | ran / 93 failed, 1395 passed, 28 skipped in 71.40s (0:01:11) | 1488 / 1515 | 72 | ran / 1488 passed, 28 skipped in 78.37s (0:01:18) | 1488 / 1515 | 72 | 0 |
| a486a6c004 | ran / 94 failed, 1403 passed, 28 skipped in 72.22s (0:01:12) | 393 / 1523 | 72 | ran / 1497 passed, 28 skipped in 78.80s (0:01:18) | 1496 / 1523 | 72 | 0 |
| 296af975d8 | ran / 97 failed, 1403 passed, 28 skipped in 73.67s (0:01:13) | 0 / 1529 | 72 | ran / 1500 passed, 28 skipped in 80.28s (0:01:20) | 0 / 1529 | 72 | 0 |
| 06e0d3adfe | ran / 97 failed, 1403 passed, 28 skipped in 73.27s (0:01:13) | 0 / 1530 | 71 | ran / 1 failed, 1499 passed, 28 skipped in 71.31s (0:01:11) | 0 / 1530 | 71 | 0 |
| a068c14ba6 | ran / 97 failed, 1403 passed, 28 skipped in 71.76s (0:01:11) | 0 / 1529 | 71 | ran / 1500 passed, 28 skipped in 78.38s (0:01:18) | 0 / 1529 | 71 | 0 |
| 5f3c3e9687 | ran / 96 failed, 1404 passed, 28 skipped in 75.90s (0:01:15) | 0 / 1500 | 71 | ran / 1500 passed, 28 skipped in 77.03s (0:01:17) | 0 / 1500 | 71 | 0 |
| ab33cc0101 | ran / 97 failed, 1403 passed, 28 skipped in 73.92s (0:01:13) | 1210 / 1500 | 71 | ran / 1 failed, 1499 passed, 28 skipped in 76.97s (0:01:16) | 1500 / 1500 | 71 | 0 |
| 24c551305f | ran / 97 failed, 1423 passed, 28 skipped in 79.83s (0:01:19) | 0 / 1519 | 71 | ran / 1520 passed, 28 skipped in 81.28s (0:01:21) | 0 / 1519 | 71 | 0 |
| 57dbda17cf | ran / 96 failed, 1424 passed, 28 skipped in 74.74s (0:01:14) | 0 / 1519 | 71 | ran / 1 failed, 1519 passed, 28 skipped in 73.27s (0:01:13) | 0 / 1519 | 71 | 0 |
| ef12cbbaf5 | ran / 96 failed, 1424 passed, 28 skipped in 74.17s (0:01:14) | 0 / 1519 | 71 | ran / 1 failed, 1519 passed, 28 skipped in 82.23s (0:01:22) | 0 / 1519 | 71 | 0 |
| dfe9607a23 | ran / 96 failed, 1424 passed, 28 skipped in 75.07s (0:01:15) | 290 / 1519 | 71 | ran / 1 failed, 1519 passed, 28 skipped in 78.56s (0:01:18) | 1519 / 1519 | 71 | 0 |
| c490ce0534 | ran / 96 failed, 1424 passed, 28 skipped in 73.81s (0:01:13) | 398 / 1519 | 71 | ran / 1520 passed, 28 skipped in 79.07s (0:01:19) | 1519 / 1519 | 71 | 0 |
| 7455a070e5 | ran / 97 failed, 1425 passed, 28 skipped in 69.01s (0:01:09) | 0 / 1521 | 71 | ran / 1 failed, 1521 passed, 28 skipped in 72.30s (0:01:12) | 0 / 1521 | 71 | 0 |
| 148da56181 | ran / 97 failed, 1425 passed, 28 skipped in 79.84s (0:01:19) | 0 / 1522 | 71 | ran / 1 failed, 1521 passed, 28 skipped in 78.87s (0:01:18) | 0 / 1522 | 71 | 0 |
| b64e1d537f | ran / 97 failed, 1425 passed, 28 skipped in 72.18s (0:01:12) | 675 / 1522 | 71 | ran / 1 failed, 1521 passed, 28 skipped in 84.77s (0:01:24) | 1522 / 1522 | 71 | 0 |
| f3830e1cc6 | ran / 96 failed, 1428 passed, 28 skipped in 71.45s (0:01:11) | 1523 / 1523 | 71 | ran / 1524 passed, 28 skipped in 75.36s (0:01:15) | 1523 / 1523 | 71 | 0 |
| 3ace6db5a8 | ran / 96 failed, 1428 passed, 28 skipped in 74.01s (0:01:14) | 295 / 1524 | 71 | ran / 1524 passed, 28 skipped in 77.22s (0:01:17) | 1524 / 1524 | 71 | 0 |
| 2f7007afcb | ran / 96 failed, 1428 passed, 28 skipped in 72.01s (0:01:12) | 1524 / 1524 | 71 | ran / 1 failed, 1523 passed, 28 skipped in 80.30s (0:01:20) | 1524 / 1524 | 71 | 0 |
| b2a5f7328b | ran / 97 failed, 1427 passed, 28 skipped in 70.32s (0:01:10) | 1523 / 1523 | 71 | ran / 1524 passed, 28 skipped in 77.22s (0:01:17) | 1523 / 1523 | 71 | 0 |
| 258326b747 | ran / 96 failed, 1433 passed, 28 skipped in 72.23s (0:01:12) | 1254 / 1529 | 71 | ran / 1 failed, 1528 passed, 28 skipped in 76.00s (0:01:16) | 1529 / 1529 | 71 | 0 |
| e17479bd07 | ran / 96 failed, 1437 passed, 28 skipped in 74.07s (0:01:14) | 0 / 1532 | 71 | ran / 1533 passed, 28 skipped in 81.25s (0:01:21) | 0 / 1532 | 71 | 0 |
| 7b6f6e3741 | ran / 96 failed, 1437 passed, 28 skipped in 77.96s (0:01:17) | 1533 / 1533 | 71 | ran / 1533 passed, 28 skipped in 83.09s (0:01:23) | 1533 / 1533 | 71 | 0 |
| 7748b6cde6 | ran / 97 failed, 1442 passed, 28 skipped in 73.04s (0:01:13) | 67 / 1538 | 71 | ran / 1 failed, 1538 passed, 28 skipped in 76.89s (0:01:16) | 1538 / 1538 | 71 | 0 |
| f64b9e37ab | ran / 99 failed, 1442 passed, 28 skipped in 74.35s (0:01:14) | 67 / 1540 | 71 | ran / 1 failed, 1540 passed, 28 skipped in 75.97s (0:01:15) | 1540 / 1540 | 71 | 0 |
| ab794fe877 | ran / 98 failed, 1444 passed, 28 skipped in 79.27s (0:01:19) | 0 / 1542 | 71 | ran / 1542 passed, 28 skipped in 81.04s (0:01:21) | 1542 / 1542 | 71 | 0 |
| bc2ec9abe9 | ran / 98 failed, 1446 passed, 28 skipped in 76.55s (0:01:16) | 1543 / 1543 | 72 | ran / 1544 passed, 28 skipped in 91.25s (0:01:31) | 1543 / 1543 | 72 | 0 |
| 8854a12c8a | ran / 99 failed, 1460 passed, 28 skipped in 71.53s (0:01:11) | 2 / 1558 | 72 | ran / 1 failed, 1558 passed, 28 skipped in 87.25s (0:01:27) | 1558 / 1558 | 72 | 0 |
| 6219f2ffea | ran / 98 failed, 1463 passed, 28 skipped in 68.91s (0:01:08) | 1245 / 1561 | 72 | ran / 1561 passed, 28 skipped in 70.56s (0:01:10) | 1561 / 1561 | 72 | 7 |
| 7608a014df | ran / 98 failed, 1467 passed, 28 skipped in 78.53s (0:01:18) | 0 / 1565 | 72 | ran / 1565 passed, 28 skipped in 89.92s (0:01:29) | 1565 / 1565 | 72 | 0 |
| 2e789f7a4b | ran / 98 failed, 1467 passed, 28 skipped in 81.89s (0:01:21) | 294 / 1565 | 72 | ran / 1565 passed, 28 skipped in 85.23s (0:01:25) | 1565 / 1565 | 72 | 0 |
| 8a4e85993a | ran / 98 failed, 1467 passed, 28 skipped in 71.44s (0:01:11) | 139 / 1565 | 72 | ran / 1565 passed, 28 skipped in 72.10s (0:01:12) | 1565 / 1565 | 72 | 0 |
| 92952b912c | ran / 98 failed, 1467 passed, 28 skipped in 77.18s (0:01:17) | 1565 / 1565 | 72 | ran / 1565 passed, 28 skipped in 82.12s (0:01:22) | 1565 / 1565 | 72 | 2 |

### datasette (52 pairs)

- ekstap ran: 52; namerts ran: 52

| Pair | NameRTS: run / pytest outcome | NameRTS selected (S) | NameRTS data (dep_dict files) | EkstaP: run / pytest outcome | EkstaP selected (S) | EkstaP data | Failing (S) |
|---|---|---|---|---|---|---|---|
| a8e13cc489 | ran / 5 failed, 2823 passed, 86 skipped, 6 xfailed, 15 xpassed in  | 33 / 2844 | 182 | ran / 5 failed, 2823 passed, 86 skipped, 6 xfailed, 15 xpassed in  | 2844 / 2844 | 182 | 0 |
| c435a80030 | ran / 5 failed, 2823 passed, 86 skipped, 6 xfailed, 15 xpassed in  | 1636 / 2844 | 182 | ran / 5 failed, 2823 passed, 86 skipped, 6 xfailed, 15 xpassed in  | 2844 / 2844 | 182 | 0 |
| 95dc7f9070 | ran / 5 failed, 2823 passed, 86 skipped, 6 xfailed, 15 xpassed in  | 1785 / 2844 | 182 | ran / 5 failed, 2823 passed, 86 skipped, 6 xfailed, 15 xpassed in  | 2844 / 2844 | 182 | 0 |
| d0836ddedc | ran / 5 failed, 2823 passed, 86 skipped, 6 xfailed, 15 xpassed in  | 0 / 2844 | 183 | ran / 5 failed, 2823 passed, 86 skipped, 6 xfailed, 15 xpassed in  | 2844 / 2844 | 183 | 0 |
| e1a4e03635 | ran / 5 failed, 2823 passed, 86 skipped, 6 xfailed, 15 xpassed in  | 2179 / 2844 | 183 | ran / 5 failed, 2823 passed, 86 skipped, 6 xfailed, 15 xpassed in  | 2844 / 2844 | 183 | 0 |
| 7deb302aea | ran / 5 failed, 2815 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2026 / 2836 | 183 | ran / 5 failed, 2815 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2836 / 2836 | 183 | 0 |
| 8e17729ff3 | ran / 5 failed, 2815 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2475 / 2836 | 183 | ran / 5 failed, 2815 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2836 / 2836 | 183 | 0 |
| 90f2f1910f | ran / 5 failed, 2815 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2498 / 2836 | 183 | ran / 5 failed, 2815 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2836 / 2836 | 183 | 0 |
| 34a7c28ba3 | ran / 4 failed, 2815 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 1067 / 2836 | 183 | ran / 4 failed, 2815 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2836 / 2836 | 183 | 0 |
| aa8c2e36f7 | ran / 4 failed, 2815 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 0 / 2836 | 183 | ran / 4 failed, 2815 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2836 / 2836 | 183 | 0 |
| 5c9aa3e52a | ran / 4 failed, 2814 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 1247 / 2835 | 183 | ran / 4 failed, 2814 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2835 / 2835 | 183 | 0 |
| 83cef452ea | ran / 2 failed, 2811 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 1064 / 2831 | 183 | ran / 2 failed, 2811 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2831 / 2831 | 183 | 0 |
| d9f9ed5027 | ran / 2 failed, 2803 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 1381 / 2824 | 183 | ran / 2 failed, 2803 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2824 / 2824 | 183 | 0 |
| 287e8ba3b2 | ran / 2 failed, 2803 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2485 / 2823 | 183 | ran / 2 failed, 2803 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2823 / 2823 | 183 | 0 |
| d9457d782e | ran / 2 failed, 2801 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2484 / 2822 | 183 | ran / 2 failed, 2801 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2822 / 2822 | 183 | 0 |
| 2588634358 | ran / 2 failed, 2796 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 56 / 2817 | 183 | ran / 2 failed, 2796 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2817 / 2817 | 183 | 1 |
| b80535c48a | ran / 2 failed, 2796 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 0 / 2817 | 183 | ran / 2 failed, 2796 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 0 / 2817 | 183 | 0 |
| 29a2e6605d | ran / 2 failed, 2787 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2470 / 2808 | 183 | ran / 2 failed, 2787 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2808 / 2808 | 183 | 0 |
| 05ca128c02 | ran / 2 failed, 2775 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2458 / 2796 | 181 | ran / 2 failed, 2775 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2796 / 2796 | 181 | 0 |
| 8614bb7779 | ran / 2 failed, 2751 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2464 / 2772 | 180 | ran / 2 failed, 2751 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2772 / 2772 | 180 | 0 |
| 9bce2eec7c | ran / 2 failed, 2728 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2441 / 2749 | 179 | ran / 2 failed, 2728 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2749 / 2749 | 179 | 3 |
| daf1989ebe | ran / 2 failed, 2676 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2400 / 2697 | 174 | ran / 2 failed, 2676 passed, 55 skipped, 6 xfailed, 15 xpassed in  | 2697 / 2697 | 174 | 0 |
| 9cdf95ac2c | ran / 2 failed, 2672 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 1675 / 2693 | 173 | ran / 2 failed, 2672 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2693 / 2693 | 173 | 0 |
| 2eb2571fee | ran / 2 failed, 2672 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 0 / 2693 | 173 | ran / 2 failed, 2672 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2693 / 2693 | 173 | 0 |
| caf238aac8 | ran / 2 failed, 2667 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2263 / 2688 | 173 | ran / 2 failed, 2667 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2688 / 2688 | 173 | 0 |
| d2098e9f84 | ran / 2 failed, 2656 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 1321 / 2677 | 173 | ran / 2 failed, 2656 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2677 / 2677 | 173 | 0 |
| 266eaddb73 | ran / 2 failed, 2643 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2457 / 2664 | 173 | ran / 2 failed, 2643 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2664 / 2664 | 173 | 0 |
| 926c6ed2cb | ran / 2 failed, 2627 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 281 / 2648 | 173 | ran / 2 failed, 2627 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2648 / 2648 | 173 | 0 |
| 6dd5297b34 | ran / 2 failed, 2618 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 1589 / 2639 | 173 | ran / 2 failed, 2618 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2639 / 2639 | 173 | 0 |
| df4c0fde0f | ran / 2 failed, 2605 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 1999 / 2626 | 173 | ran / 2 failed, 2605 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2626 / 2626 | 173 | 0 |
| faff4c8820 | ran / 2 failed, 2590 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 1221 / 2611 | 173 | ran / 2 failed, 2590 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2611 / 2611 | 173 | 0 |
| 4bf30aaf8e | ran / 2 failed, 2590 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 48 / 2611 | 173 | ran / 2 failed, 2590 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2611 / 2611 | 173 | 0 |
| 27b7240f30 | ran / 2 failed, 2590 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 1168 / 2611 | 173 | ran / 2 failed, 2590 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2611 / 2611 | 173 | 0 |
| 82ed8d47f9 | ran / 2 failed, 2581 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 454 / 2602 | 172 | ran / 2 failed, 2581 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2602 / 2602 | 172 | 0 |
| 920adc6880 | ran / 2 failed, 2580 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 1515 / 2601 | 172 | ran / 2 failed, 2580 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2601 / 2601 | 172 | 0 |
| 374b194ff5 | ran / 2 failed, 2546 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 1840 / 2567 | 170 | ran / 2 failed, 2546 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2567 / 2567 | 170 | 0 |
| 784695aea6 | ran / 2 failed, 2544 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 1838 / 2565 | 170 | ran / 2 failed, 2544 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2565 / 2565 | 170 | 0 |
| cca08d2886 | ran / 2 failed, 2535 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2281 / 2556 | 169 | ran / 2 failed, 2535 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2556 / 2556 | 169 | 0 |
| 0c31778580 | ran / 2 failed, 2524 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2271 / 2545 | 167 | ran / 2 failed, 2524 passed, 44 skipped, 6 xfailed, 15 xpassed in  | 2545 / 2545 | 167 | 0 |
| 1538832830 | ran / 2 failed, 2524 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2271 / 2545 | 167 | ran / 2 failed, 2524 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2545 / 2545 | 167 | 0 |
| b338c6f5f6 | ran / 2 failed, 2524 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 1821 / 2545 | 167 | ran / 2 failed, 2524 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2545 / 2545 | 167 | 22 |
| 5e7cdaabbd | ran / 2 failed, 2524 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 0 / 2545 | 167 | ran / 2 failed, 2524 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2545 / 2545 | 167 | 0 |
| 92c7d4b608 | ran / 2 failed, 2511 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2097 / 2532 | 167 | ran / 2 failed, 2511 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2532 / 2532 | 167 | 5 |
| f70edbfa60 | ran / 2 failed, 2510 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 1045 / 2531 | 167 | ran / 2 failed, 2510 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2531 / 2531 | 167 | 0 |
| e036907fc3 | ran / 2 failed, 2436 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 453 / 2457 | 167 | ran / 2 failed, 2436 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2457 / 2457 | 167 | 0 |
| 3f8d8417f6 | ran / 2 failed, 2413 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2069 / 2434 | 166 | ran / 2 failed, 2413 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2434 / 2434 | 166 | 0 |
| d334539a1e | ran / 2 failed, 2399 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2420 / 2420 | 164 | ran / 2 failed, 2399 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2420 / 2420 | 164 | 1 |
| 628cec8f0c | ran / 2 failed, 2399 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 1266 / 2420 | 164 | ran / 2 failed, 2399 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2420 / 2420 | 164 | 0 |
| 506c4bb522 | ran / 2 failed, 2363 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 1725 / 2384 | 163 | ran / 2 failed, 2363 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2384 / 2384 | 163 | 0 |
| e429bd2efa | ran / 2 failed, 2363 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 1266 / 2384 | 163 | ran / 2 failed, 2363 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2384 / 2384 | 163 | 0 |
| c6ba7b3298 | ran / 2 failed, 2355 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 42 / 2376 | 163 | ran / 2 failed, 2355 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2376 / 2376 | 163 | 0 |
| ceef351622 | ran / 2 failed, 2355 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 1719 / 2376 | 163 | ran / 2 failed, 2355 passed, 42 skipped, 6 xfailed, 15 xpassed in  | 2376 / 2376 | 163 | 1 |

### pvlib (50 pairs)

- ekstap ran: 50; namerts ran: 50

| Pair | NameRTS: run / pytest outcome | NameRTS selected (S) | NameRTS data (dep_dict files) | EkstaP: run / pytest outcome | EkstaP selected (S) | EkstaP data | Failing (S) |
|---|---|---|---|---|---|---|---|
| b4916e11dd | ran / 10 failed, 1324 passed, 59 skipped, 2 xfailed, 36 warnings,  | 159 / 1375 | 169 | ran / 5 failed, 1373 passed, 59 skipped, 2 xfailed, 35 warnings in | 1375 / 1375 | 169 | 4 |
| 4b25801587 | ran / 10 failed, 1321 passed, 59 skipped, 2 xfailed, 36 warnings,  | 13 / 1372 | 169 | ran / 5 failed, 1370 passed, 59 skipped, 2 xfailed, 35 warnings in | 1372 / 1372 | 169 | 0 |
| 40a213b741 | ran / 10 failed, 1323 passed, 59 skipped, 2 xfailed, 36 warnings,  | 0 / 1374 | 169 | ran / 5 failed, 1372 passed, 59 skipped, 2 xfailed, 35 warnings in | 1374 / 1374 | 169 | 0 |
| ae7de9738e | ran / 10 failed, 1323 passed, 59 skipped, 2 xfailed, 36 warnings,  | 0 / 1374 | 169 | ran / 5 failed, 1372 passed, 59 skipped, 2 xfailed, 35 warnings in | 1374 / 1374 | 169 | 1 |
| 432c3b32bb | ran / 10 failed, 1322 passed, 59 skipped, 2 xfailed, 36 warnings,  | 70 / 1373 | 169 | ran / 5 failed, 1371 passed, 59 skipped, 2 xfailed, 35 warnings in | 1373 / 1373 | 169 | 3 |
| 9f5ac3f19d | ran / 10 failed, 1319 passed, 59 skipped, 2 xfailed, 36 warnings,  | 0 / 1370 | 169 | ran / 5 failed, 1368 passed, 59 skipped, 2 xfailed, 35 warnings in | 1370 / 1370 | 169 | 0 |
| c18c796705 | ran / 10 failed, 1319 passed, 59 skipped, 2 xfailed, 36 warnings,  | 0 / 1370 | 169 | ran / 5 failed, 1368 passed, 59 skipped, 2 xfailed, 35 warnings in | 1370 / 1370 | 169 | 1 |
| 0b6e1690a6 | ran / 10 failed, 1318 passed, 59 skipped, 2 xfailed, 36 warnings,  | 51 / 1369 | 169 | ran / 5 failed, 1367 passed, 59 skipped, 2 xfailed, 35 warnings in | 1369 / 1369 | 169 | 0 |
| 56911eea99 | ran / 10 failed, 1318 passed, 59 skipped, 2 xfailed, 36 warnings,  | 33 / 1369 | 169 | ran / 5 failed, 1367 passed, 59 skipped, 2 xfailed, 35 warnings in | 1369 / 1369 | 169 | 24 |
| 7e34a320c4 | ran / 9 failed, 1320 passed, 59 skipped, 2 xfailed, 36 warnings, 4 | 477 / 1371 | 177 | ran / 4 failed, 1369 passed, 59 skipped, 2 xfailed, 35 warnings in | 1371 / 1371 | 177 | 0 |
| 7fb818b43f | ran / 9 failed, 1320 passed, 59 skipped, 2 xfailed, 36 warnings, 4 | 0 / 1371 | 177 | ran / 4 failed, 1369 passed, 59 skipped, 2 xfailed, 35 warnings in | 0 / 1371 | 177 | 0 |
| 665a076ca7 | ran / 9 failed, 1320 passed, 59 skipped, 2 xfailed, 36 warnings, 4 | 0 / 1371 | 177 | ran / 4 failed, 1369 passed, 59 skipped, 2 xfailed, 35 warnings in | 1371 / 1371 | 177 | 0 |
| 496b568199 | ran / 9 failed, 1323 passed, 59 skipped, 2 xfailed, 36 warnings, 4 | 435 / 1374 | 177 | ran / 4 failed, 1372 passed, 59 skipped, 2 xfailed, 35 warnings in | 1374 / 1374 | 177 | 0 |
| 1428b6b33b | ran / 9 failed, 1323 passed, 59 skipped, 2 xfailed, 36 warnings, 4 | 0 / 1374 | 177 | ran / 4 failed, 1372 passed, 59 skipped, 2 xfailed, 35 warnings in | 1374 / 1374 | 177 | 0 |
| 47b8df2ad5 | ran / 9 failed, 1326 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 435 / 1377 | 179 | ran / 4 failed, 1375 passed, 69 skipped, 2 xfailed, 35 warnings in | 1377 / 1377 | 179 | 0 |
| cb8be87666 | ran / 9 failed, 1327 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 9 / 1378 | 179 | ran / 4 failed, 1376 passed, 69 skipped, 2 xfailed, 35 warnings in | 1378 / 1378 | 179 | 1 |
| 2093264f6f | ran / 9 failed, 1327 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 3 / 1378 | 179 | ran / 4 failed, 1376 passed, 69 skipped, 2 xfailed, 35 warnings in | 1378 / 1378 | 179 | 1 |
| a89e3c46ca | ran / 9 failed, 1328 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 468 / 1379 | 179 | ran / 4 failed, 1377 passed, 69 skipped, 2 xfailed, 35 warnings in | 1379 / 1379 | 179 | 0 |
| bedd9e13e3 | ran / 9 failed, 1328 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 0 / 1379 | 179 | ran / 4 failed, 1377 passed, 69 skipped, 2 xfailed, 35 warnings in | 1379 / 1379 | 179 | 0 |
| f33be832ec | ran / 9 failed, 1328 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 12 / 1379 | 179 | ran / 4 failed, 1377 passed, 69 skipped, 2 xfailed, 35 warnings in | 1379 / 1379 | 179 | 0 |
| 3b352617b6 | ran / 9 failed, 1330 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 10 / 1381 | 179 | ran / 4 failed, 1379 passed, 69 skipped, 2 xfailed, 35 warnings in | 1381 / 1381 | 179 | 0 |
| 904faee333 | ran / 9 failed, 1330 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 0 / 1381 | 179 | ran / 4 failed, 1379 passed, 69 skipped, 2 xfailed, 35 warnings in | 0 / 1381 | 179 | 0 |
| e711e9e78d | ran / 9 failed, 1330 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 1381 / 1381 | 179 | ran / 4 failed, 1379 passed, 69 skipped, 2 xfailed, 35 warnings in | 1381 / 1381 | 179 | 0 |
| 7b7e3c7b25 | ran / 9 failed, 1330 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 19 / 1381 | 180 | ran / 4 failed, 1379 passed, 69 skipped, 2 xfailed, 35 warnings in | 1381 / 1381 | 180 | 8 |
| 5be6b7f7a0 | ran / 9 failed, 1330 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 19 / 1381 | 180 | ran / 4 failed, 1379 passed, 69 skipped, 2 xfailed, 35 warnings in | 1381 / 1381 | 180 | 1 |
| 15d09111e2 | ran / 9 failed, 1330 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 5 / 1381 | 180 | ran / 4 failed, 1379 passed, 69 skipped, 2 xfailed, 35 warnings in | 1381 / 1381 | 180 | 0 |
| 3bc67a2389 | ran / 9 failed, 1332 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 436 / 1383 | 180 | ran / 4 failed, 1381 passed, 69 skipped, 2 xfailed, 35 warnings in | 1383 / 1383 | 180 | 0 |
| 49528aa33d | ran / 9 failed, 1332 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 72 / 1383 | 180 | ran / 4 failed, 1381 passed, 69 skipped, 2 xfailed, 35 warnings in | 1383 / 1383 | 180 | 0 |
| 6e6a71bd32 | ran / 9 failed, 1334 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 0 / 1385 | 180 | ran / 4 failed, 1383 passed, 69 skipped, 2 xfailed, 35 warnings in | 0 / 1385 | 180 | 0 |
| d7023536c4 | ran / 9 failed, 1334 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 19 / 1385 | 180 | ran / 4 failed, 1383 passed, 69 skipped, 2 xfailed, 35 warnings in | 1385 / 1385 | 180 | 4 |
| e4d3aa4f30 | ran / 9 failed, 1334 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 0 / 1385 | 180 | ran / 4 failed, 1383 passed, 69 skipped, 2 xfailed, 35 warnings in | 1385 / 1385 | 180 | 0 |
| 4ef2813867 | ran / 9 failed, 1334 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 0 / 1385 | 180 | ran / 4 failed, 1383 passed, 69 skipped, 2 xfailed, 35 warnings in | 1385 / 1385 | 180 | 0 |
| 62535f8cf5 | ran / 9 failed, 1334 passed, 69 skipped, 2 xfailed, 36 warnings, 4 | 8 / 1385 | 180 | ran / 4 failed, 1383 passed, 69 skipped, 2 xfailed, 35 warnings in | 1385 / 1385 | 180 | 0 |
| b8c56c5e72 | ran / 9 failed, 1334 passed, 69 skipped, 2 xfailed, 32 warnings, 4 | 301 / 1385 | 180 | ran / 4 failed, 1383 passed, 69 skipped, 2 xfailed, 31 warnings in | 1385 / 1385 | 180 | 0 |
| c1633dfcc4 | ran / 9 failed, 1334 passed, 69 skipped, 2 xfailed, 32 warnings, 4 | 510 / 1385 | 180 | ran / 4 failed, 1383 passed, 69 skipped, 2 xfailed, 31 warnings in | 1385 / 1385 | 180 | 0 |
| 908d3da1f8 | ran / 9 failed, 1334 passed, 69 skipped, 2 xfailed, 16 warnings, 4 | 299 / 1385 | 180 | ran / 4 failed, 1383 passed, 69 skipped, 2 xfailed, 15 warnings in | 1385 / 1385 | 180 | 0 |
| 59d2e8ed7d | ran / 9 failed, 1334 passed, 69 skipped, 2 xfailed, 17 warnings, 4 | 0 / 1385 | 180 | ran / 4 failed, 1383 passed, 69 skipped, 2 xfailed, 16 warnings in | 1385 / 1385 | 180 | 0 |
| ded286719f | ran / 9 failed, 1334 passed, 74 skipped, 2 xfailed, 17 warnings, 4 | 483 / 1385 | 182 | ran / 4 failed, 1383 passed, 74 skipped, 2 xfailed, 16 warnings in | 1385 / 1385 | 182 | 2 |
| 39867da0c6 | ran / 9 failed, 1334 passed, 74 skipped, 2 xfailed, 15 warnings, 4 | 157 / 1385 | 182 | ran / 4 failed, 1383 passed, 74 skipped, 2 xfailed, 14 warnings in | 1385 / 1385 | 182 | 0 |
| 2aa17b4f0b | ran / 9 failed, 1334 passed, 82 skipped, 2 xfailed, 15 warnings, 4 | 146 / 1385 | 184 | ran / 4 failed, 1383 passed, 82 skipped, 2 xfailed, 14 warnings in | 1385 / 1385 | 184 | 0 |
| 73b828da98 | ran / 9 failed, 1335 passed, 82 skipped, 2 xfailed, 15 warnings, 4 | 32 / 1386 | 184 | ran / 4 failed, 1384 passed, 82 skipped, 2 xfailed, 14 warnings in | 1386 / 1386 | 184 | 0 |
| 41d6022c27 | ran / 9 failed, 1336 passed, 82 skipped, 2 xfailed, 15 warnings, 4 | 50 / 1387 | 184 | ran / 4 failed, 1385 passed, 82 skipped, 2 xfailed, 14 warnings in | 1387 / 1387 | 184 | 0 |
| a994fb7e63 | ran / 9 failed, 1337 passed, 82 skipped, 2 xfailed, 14 warnings, 4 | 4 / 1388 | 184 | ran / 4 failed, 1386 passed, 82 skipped, 2 xfailed, 13 warnings in | 1388 / 1388 | 184 | 1 |
| 72404a872a | ran / 9 failed, 1339 passed, 82 skipped, 2 xfailed, 14 warnings, 4 | 0 / 1390 | 184 | ran / 4 failed, 1388 passed, 82 skipped, 2 xfailed, 13 warnings in | 1390 / 1390 | 184 | 0 |
| 74ded02044 | ran / 9 failed, 1339 passed, 82 skipped, 2 xfailed, 14 warnings, 4 | 320 / 1390 | 184 | ran / 4 failed, 1388 passed, 82 skipped, 2 xfailed, 13 warnings in | 1390 / 1390 | 184 | 0 |
| bc67019578 | ran / 9 failed, 1374 passed, 82 skipped, 2 xfailed, 14 warnings, 4 | 0 / 1425 | 184 | ran / 4 failed, 1423 passed, 82 skipped, 2 xfailed, 13 warnings in | 0 / 1425 | 184 | 0 |
| 258f78f61c | ran / 9 failed, 1374 passed, 82 skipped, 2 xfailed, 14 warnings, 4 | 0 / 1425 | 184 | ran / 4 failed, 1423 passed, 82 skipped, 2 xfailed, 13 warnings in | 1425 / 1425 | 184 | 1 |
| 5953f82f30 | ran / 9 failed, 1370 passed, 73 skipped, 2 xfailed, 14 warnings, 4 | 521 / 1421 | 182 | ran / 4 failed, 1419 passed, 73 skipped, 2 xfailed, 13 warnings in | 1421 / 1421 | 182 | 2 |
| 90af1f286f | ran / 9 failed, 1370 passed, 73 skipped, 2 xfailed, 32 warnings, 4 | 0 / 1421 | 182 | ran / 4 failed, 1419 passed, 73 skipped, 2 xfailed, 31 warnings in | 1421 / 1421 | 182 | 0 |
| b70fb0f70d | ran / 9 failed, 1375 passed, 73 skipped, 2 xfailed, 32 warnings, 4 | 0 / 1426 | 182 | ran / 4 failed, 1424 passed, 73 skipped, 2 xfailed, 31 warnings in | 1426 / 1426 | 182 | 0 |

