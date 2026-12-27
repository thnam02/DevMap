# Break-even per project: recording cost against the time saved per change (B1, Track F)

**Exploratory (user, 24 Dec item 5).** Stored data only; no run. This file reports seconds, not completeness (the visible-rule scoring does not enter).

Written 2026-12-24T21:28:24Z by `research/v2/breakeven_1225.py`. Recording cost: `TRACKF_RECORDINGS.md` at 4a58fe3bf (ValueRTS: the final-tool column, v2.5.1's recording plus v2.6.2's warm-base step; testmon: its column). Saving per change: full-suite time (`universe_s`) minus the tool's end-to-end time (selection s + `test_s`) on each Track F item, B1 scenario S, the items of `TRACKF_E2E_FINAL.md` (f4b6869b0) / `trackf_e2e_final.json` (452de2b5f): ValueRTS "v2.6.2, per change", testmon "24 Dec re-recorded rows". Items: 608 (missing 0). Check: the per-project median shares rebuilt here equal the stored json's: yes.

Break-even = recording s / saving per change s = changes needed to pay back one recording, from the project's median saving and (beside) its mean saving. "never": the saving is zero or negative (the tool costs more than running the full suite).

Clocks: recording seconds are wall clock as Track F ran them (ValueRTS with B1's 4 recording processes, testmon in one process); full-suite and test seconds are summed per-test durations of the plain run (`universe_s`, `test_s`), selection seconds wall clock. A break-even below 1 means one recording costs less than the time one selection saves.

| Project | Items | full suite median s | ValueRTS recording s | ValueRTS saving median / mean s (items < 0) | ValueRTS break-even, median / mean | testmon recording s | testmon saving median / mean s (items < 0) | testmon break-even, median / mean |
|---|---|---|---|---|---|---|---|---|
| dask | 50 | 809.5 | 425.0 | 623.7 / 472.1 (12) | 0.7 / 0.9 | 1,160.9 | 660.2 / 472.9 (5) | 1.8 / 2.5 |
| datasette | 52 | 87.9 | 55.7 | 13.5 / 35.8 (16) | 4.1 / 1.6 | 92.5 | 37.9 / 45.6 (1) | 2.4 / 2.0 |
| loguru | 50 | 73.0 | 38.2 | 59.5 / 44.5 (10) | 0.6 / 0.9 | 80.0 | 12.9 / 31.3 (6) | 6.2 / 2.6 |
| pvlib | 50 | 49.9 | 40.7 | 45.8 / 46.3 (2) | 0.9 / 0.9 | 54.1 | 42.6 / 41.1 (0) | 1.3 / 1.3 |
| pygments | 52 | 13.8 | 137.4 | 9.2 / 9.3 (3) | 14.9 / 14.8 | 49.4 | 11.2 / 11.2 (0) | 4.4 / 4.4 |
| pylint | 50 | 99.1 | 67.5 | 81.3 / 63.5 (6) | 0.8 / 1.1 | 132.0 | 62.3 / 62.6 (0) | 2.1 / 2.1 |
| seaborn | 50 | 262.2 | 93.7 | 222.1 / 174.6 (3) | 0.4 / 0.5 | 260.4 | 201.6 / 168.0 (0) | 1.3 / 1.6 |
| sphinx | 50 | 63.3 | 59.6 | 46.3 / 36.8 (6) | 1.3 / 1.6 | 158.5 | 48.5 / 39.9 (4) | 3.3 / 4.0 |
| sqlalchemy | 52 | 1132.1 | 209.8 | 952.2 / 833.5 (10) | 0.2 / 0.3 | 2,229.1 | 663.3 / 570.2 (14) | 3.4 / 3.9 |
| sqlglot | 52 | 53.8 | 93.4 | 13.3 / 22.9 (14) | 7.0 / 4.1 | 124.0 | 20.6 / 25.6 (21) | 6.0 / 4.8 |
| sympy | 50 | 1076.0 | 840.8 | 934.1 / 841.1 (5) | 0.9 / 1.0 | 2,562.2 | 931.1 / 871.5 (0) | 2.8 / 2.9 |
| xarray | 50 | 385.5 | 333.7 | 324.0 / 253.8 (10) | 1.0 / 1.3 | 757.7 | 299.2 / 245.0 (5) | 2.5 / 3.1 |

Medians over the 12 projects (a "never" counts as infinitely many changes):

- **ValueRTS**: break-even from the median saving 0.9 changes (12 of 12 projects pay back); from the mean saving 1.0 (12 of 12); median saving per change 70.4 s.
- **testmon**: break-even from the median saving 2.6 changes (12 of 12 projects pay back); from the mean saving 2.7 (12 of 12); median saving per change 55.4 s.

Where the saving is negative (median or mean per change at or below zero): none.
Items with a negative saving (the tool's end-to-end time above the full suite's) are counted per project in the table.

