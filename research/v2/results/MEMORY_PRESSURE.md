# Rows written under memory pressure

Written 2026-12-26 18:23Z by `research/v2/mempressure.py` (user, 2026-12-06).

Each new row's window gets its unit's change in swap-ins (`pswpin`), major faults and memory stall time (`memory.pressure`), sampled every 10 s (sidecar `results/mempressure/<lane>.jsonl`, keyed by row id). A row is **under memory pressure** when its full stall is above 1% of its window (stall time only; swap-ins and major faults are information, not a flag). Absolute times of flagged rows are reported apart below; shares computed from one plain run (% of tests, % of time) are kept for all rows. A unit running several workers gives each pair the whole unit's change over its window (unit_workers). Rows written before the watcher started have no entry.

B1 sqlalchemy's rows written before the watcher: see `results/b1/SQLALCHEMY_OOM.md` (totals only).

| Lane | Rows with an entry | Flagged | Partial windows | Median secs / base_s / record_s (not flagged) | Median secs / base_s / record_s (flagged) |
|---|---|---|---|---|---|
| b1-sqlalchemy | 33 | 0 | 16 | 10352.8 / 1418.5 / 235.6 | - / - / - |
| b1-xarray | 24 | 0 | 1 | 5140.3 / 590.7 / 1017.5 | - / - / - |
| heldout | 250 | 0 | 9 | 605.5 / 48.8 / 32.4 | - / - / - |
| heldout-check | 9 | 0 | 0 | 335.2 / 54.5 / 39.5 | - / - / - |
| b3 | 313 | 2 | 6 | 216.8 / 106.5 / 86.7 | 3.0 / 529.7 / 935.5 |
| b3-w1 | 92 | 1 | 1 | 320.9 / 255.4 / 264.6 | 0.1 / 1458.5 / 4449.8 |
| b3-w2 | 48 | 0 | 0 | 1655.4 / 1193.3 / 2053.4 | - / - / - |
| b3-measure | 4 | 0 | 1 | 89.2 / 59.5 / 68.1 | - / - / - |

## b3: flagged rows

| Row | Window s | Swap-ins (pages) | Major faults | Full stall s | Why |
|---|---|---|---|---|---|
| pallets__flask-4642::test/20240728_sweag | 5.9 | 0 | 18 | 0.1 | full memory stall 0.1 s, above 1% of the 6 s window (information: 0 pages swapped in, 18 major faults) |
| sympy__sympy-23262::verified/20250120_Br | 0.1 | 0 | 0 | 0.0 | full memory stall 0.0 s, above 1% of the 0 s window (information: 0 pages swapped in, 0 major faults) |

## b3-w1: flagged rows

| Row | Window s | Swap-ins (pages) | Major faults | Full stall s | Why |
|---|---|---|---|---|---|
| sympy__sympy-21055::lite/20241016_IBM-SW | 0.1 | 0 | 7 | 0.1 | full memory stall 0.1 s, above 1% of the 0 s window (information: 0 pages swapped in, 7 major faults) |

