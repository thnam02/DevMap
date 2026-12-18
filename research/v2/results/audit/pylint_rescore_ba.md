# Pylint re-score: before and after

Written by `research/v2/pylint_rescore.py beforeafter` (2026-12-18 05:15Z). Before: the stored rows (now in `results/b1/pylint/valuerts-v2.5.1/superseded.jsonl`); after: the re-scored counted rows. All B1: the 12 projects' v2.5.1 rows (`abl251.v251_rows`); only pylint's rows changed. Per scenario entry; share of test time in percent. Visible rule (missed_visible) main, original rule beside.

| Set | Tool | Entries | Mean share | Median share | Mean selected | Full suite | With a visible miss | With a miss (original) |
|---|---|---|---|---|---|---|---|---|
| pylint before | ValueRTS | 100 | 41.829 | 32.525 | 622.60 | 10 | 0 | 0 |
| pylint after | ValueRTS | 100 | 41.349 | 31.945 | 614.85 | 10 | 0 | 0 |
| pylint before | traditional | 100 | 66.364 | 100.000 | 1243.77 | 54 | 0 | 0 |
| pylint after | traditional | 100 | 66.054 | 100.000 | 1239.28 | 54 | 0 | 0 |
| all B1 before | ValueRTS | 1216 | 35.767 | 18.225 | 2239.87 | 131 | 3 | 3 |
| all B1 after | ValueRTS | 1216 | 35.728 | 18.225 | 2239.23 | 131 | 3 | 3 |
| all B1 before | traditional | 1216 | 74.688 | 100.000 | 5720.33 | 852 | 0 | 0 |
| all B1 after | traditional | 1216 | 74.662 | 100.000 | 5719.96 | 852 | 0 | 0 |
