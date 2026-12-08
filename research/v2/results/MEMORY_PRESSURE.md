# Rows written under memory pressure

Written 2026-12-08 00:41Z by `research/v2/mempressure.py` (user, 2026-12-06).

Each new row's window gets its unit's change in swap-ins (`pswpin`), major faults and memory stall time (`memory.pressure`), sampled every 10 s (sidecar `results/mempressure/<lane>.jsonl`, keyed by row id). A row is **under memory pressure** when its full stall is above 1% of its window (stall time only; swap-ins and major faults are information, not a flag). Absolute times of flagged rows are reported apart below; shares computed from one plain run (% of tests, % of time) are kept for all rows. A unit running several workers gives each pair the whole unit's change over its window (unit_workers). Rows written before the watcher started have no entry.

B1 sqlalchemy's rows written before the watcher: see `results/b1/SQLALCHEMY_OOM.md` (totals only).

| Lane | Rows with an entry | Flagged | Partial windows | Median secs / base_s / record_s (not flagged) | Median secs / base_s / record_s (flagged) |
|---|---|---|---|---|---|
| b1-sqlalchemy | 14 | 0 | 4 | 11109.7 / 1495.7 / 279.2 | - / - / - |
| b1-xarray | 24 | 0 | 1 | 5140.3 / 590.7 / 1017.5 | - / - / - |
| heldout | 36 | 0 | 3 | 4084.0 / 561.5 / 552.8 | - / - / - |
| b3 | 250 | 1 | 3 | 157.1 / 91.8 / 74.6 | 5.9 / 3.6 / 8.0 |
| b3-w1 | 39 | 0 | 1 | 197.4 / 99.7 / 141.1 | - / - / - |
| b3-measure | 3 | 0 | 1 | 89.2 / 59.5 / 68.1 | - / - / - |

## b3: flagged rows

| Row | Window s | Swap-ins (pages) | Major faults | Full stall s | Why |
|---|---|---|---|---|---|
| pallets__flask-4642::test/20240728_sweag | 5.9 | 0 | 18 | 0.1 | full memory stall 0.1 s, above 1% of the 6 s window (information: 0 pages swapped in, 18 major faults) |

