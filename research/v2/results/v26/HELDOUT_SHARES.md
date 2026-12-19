# Held-out: share of test time in Track E's three columns (reporting only)

Written 2026-12-19T04:46:46Z by `research/v2/v26_heldout_shares.py` (user, 2026-12-19). Mean / median share of test time, %, over every scenario row (S and F) of the pairs with both Track E rows, as V26_RESULTS.md. Release-merge pairs: `merge` true and the commit subject names a release branch or tag (stats_ab.py, PLAN 4, 3.4). Nothing about the tool is chosen because of these figures.

## All pairs

| Project | Pairs | Scenario rows | ValueRTS v2.5.1 | ValueRTS v2.6.0 | ValueRTS v2.6.0 + order-in-file | testmon | NameRTS | EkstaP | traditional rule |
|---|---|---|---|---|---|---|---|---|---|
| boto3 | 50 | 100 | 2.0 / 0.0 | 98.0 / 100.0 | 98.0 / 100.0 | 89.7 / 93.2 | 1.9 / 0.0 | 98.0 / 100.0 | 98.0 / 100.0 |
| fsspec | 50 | 100 | 14.2 / 6.3 | 14.2 / 6.3 | 17.5 / 7.5 | 8.4 / 0.4 | 15.8 / 14.5 | 82.5 / 98.1 | 33.9 / 7.6 |
| networkx | 50 | 100 | 3.5 / 0.0 | 7.5 / 0.0 | 8.2 / 0.0 | 6.1 / 0.0 | 2.2 / 0.0 | 23.2 / 0.0 | 23.6 / 0.0 |
| packaging | 50 | 100 | 13.8 / 8.4 | 13.8 / 8.4 | 21.0 / 13.7 | 15.7 / 9.6 | 25.1 / 15.0 | 81.7 / 100.0 | 54.1 / 100.0 |
| s3transfer | 50 | 100 | 18.0 / 7.8 | 18.0 / 7.8 | 19.3 / 8.0 | 17.2 / 0.1 | 13.2 / 0.0 | 80.3 / 100.0 | 78.3 / 100.0 |
| urllib3 | 50 | 100 | 21.8 / 2.7 | 21.8 / 2.7 | 28.3 / 21.8 | 30.5 / 26.9 | 29.0 / 26.2 | 84.8 / 100.0 (n 98) | 51.7 / 55.2 |
| **all** | 300 | 600 | 12.2 / 3.6 | 28.9 / 7.1 | 32.0 / 11.4 | 28.0 / 7.0 | 14.5 / 0.0 | 75.0 / 100.0 (n 598) | 56.6 / 100.0 |

## Release-merge pairs left out

| Project | Pairs | Scenario rows | ValueRTS v2.5.1 | ValueRTS v2.6.0 | ValueRTS v2.6.0 + order-in-file | testmon | NameRTS | EkstaP | traditional rule |
|---|---|---|---|---|---|---|---|---|---|
| boto3 | 2 | 4 | 50.0 / 50.0 | 50.0 / 50.0 | 50.0 / 50.0 | 4.9 / 4.9 | 47.5 / 47.5 | 50.0 / 50.0 | 50.0 / 50.0 |
| fsspec | 50 | 100 | 14.2 / 6.3 | 14.2 / 6.3 | 17.5 / 7.5 | 8.4 / 0.4 | 15.8 / 14.5 | 82.5 / 98.1 | 33.9 / 7.6 |
| networkx | 50 | 100 | 3.5 / 0.0 | 7.5 / 0.0 | 8.2 / 0.0 | 6.1 / 0.0 | 2.2 / 0.0 | 23.2 / 0.0 | 23.6 / 0.0 |
| packaging | 50 | 100 | 13.8 / 8.4 | 13.8 / 8.4 | 21.0 / 13.7 | 15.7 / 9.6 | 25.1 / 15.0 | 81.7 / 100.0 | 54.1 / 100.0 |
| s3transfer | 28 | 56 | 22.1 / 7.9 | 22.1 / 7.9 | 24.3 / 8.7 | 24.9 / 12.4 | 19.8 / 9.5 | 64.8 / 100.0 | 61.3 / 100.0 |
| urllib3 | 50 | 100 | 21.8 / 2.7 | 21.8 / 2.7 | 28.3 / 21.8 | 30.5 / 26.9 | 29.0 / 26.2 | 84.8 / 100.0 (n 98) | 51.7 / 55.2 |
| **all** | 230 | 460 | 14.7 / 5.6 | 15.6 / 5.6 | 19.7 / 6.4 | 16.3 / 1.5 | 18.5 / 2.4 | 67.4 / 98.3 (n 458) | 43.4 / 14.3 |

Release-merge pairs: 70 of 300.
