# Held-out: share of test time in Track E's three columns (reporting only)

Written 2026-12-19T04:29:53Z by `research/v2/v26_heldout_shares.py` (user, 2026-12-19). Mean / median share of test time, %, over every scenario row (S and F) of the pairs with both Track E rows, as V26_RESULTS.md. Release-merge pairs: `merge` true and the commit subject names a release branch or tag (stats_ab.py, PLAN 4, 3.4). Nothing about the tool is chosen because of these figures.

## All pairs

| Project | Pairs | Scenario rows | v2.5.1 | v2.6.0 | v2.6.0 + order-in-file |
|---|---|---|---|---|---|
| boto3 | 50 | 100 | 2.0 / 0.0 | 98.0 / 100.0 | 98.0 / 100.0 |
| fsspec | 50 | 100 | 14.2 / 6.3 | 14.2 / 6.3 | 17.5 / 7.5 |
| networkx | 50 | 100 | 3.5 / 0.0 | 7.5 / 0.0 | 8.2 / 0.0 |
| packaging | 50 | 100 | 13.8 / 8.4 | 13.8 / 8.4 | 21.0 / 13.7 |
| s3transfer | 50 | 100 | 18.0 / 7.8 | 18.0 / 7.8 | 19.3 / 8.0 |
| urllib3 | 50 | 100 | 21.8 / 2.7 | 21.8 / 2.7 | 28.3 / 21.8 |
| **all** | 300 | 600 | 12.2 / 3.6 | 28.9 / 7.1 | 32.0 / 11.4 |

## Release-merge pairs left out

| Project | Pairs | Scenario rows | v2.5.1 | v2.6.0 | v2.6.0 + order-in-file |
|---|---|---|---|---|---|
| boto3 | 2 | 4 | 50.0 / 50.0 | 50.0 / 50.0 | 50.0 / 50.0 |
| fsspec | 50 | 100 | 14.2 / 6.3 | 14.2 / 6.3 | 17.5 / 7.5 |
| networkx | 50 | 100 | 3.5 / 0.0 | 7.5 / 0.0 | 8.2 / 0.0 |
| packaging | 50 | 100 | 13.8 / 8.4 | 13.8 / 8.4 | 21.0 / 13.7 |
| s3transfer | 28 | 56 | 22.1 / 7.9 | 22.1 / 7.9 | 24.3 / 8.7 |
| urllib3 | 50 | 100 | 21.8 / 2.7 | 21.8 / 2.7 | 28.3 / 21.8 |
| **all** | 230 | 460 | 14.7 / 5.6 | 15.6 / 5.6 | 19.7 / 6.4 |

Release-merge pairs: 70 of 300.
