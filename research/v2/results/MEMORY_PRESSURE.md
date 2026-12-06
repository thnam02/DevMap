# Rows written under memory pressure

Written 2026-12-06 13:02Z by `research/v2/mempressure.py` (user, 2026-12-06).

Each new row's window gets its unit's change in swap-ins (`pswpin`), major faults and memory stall time (`memory.pressure`), sampled every 10 s (sidecar `results/mempressure/<lane>.jsonl`, keyed by row id). A row is **under memory pressure** when its full stall is above 1% of its window (stall time only; swap-ins and major faults are information, not a flag). Absolute times of flagged rows are reported apart below; shares computed from one plain run (% of tests, % of time) are kept for all rows. A unit running several workers gives each pair the whole unit's change over its window (unit_workers). Rows written before the watcher started have no entry.

B1 sqlalchemy's rows written before the watcher: see `results/b1/SQLALCHEMY_OOM.md` (totals only).

| Lane | Rows with an entry | Flagged | Partial windows | Median secs / base_s / record_s (not flagged) | Median secs / base_s / record_s (flagged) |
|---|---|---|---|---|---|
| b1-sqlalchemy | 3 | 0 | 1 | 8360.1 / 1120.8 / 284.4 | - / - / - |
| b1-xarray | 5 | 0 | 1 | 4689.0 / 529.5 / 930.4 | - / - / - |
| b3 | 25 | 0 | 1 | 117.1 / 60.4 / 65.0 | - / - / - |
| b3-measure | 3 | 0 | 1 | 89.2 / 59.5 / 68.1 | - / - / - |

