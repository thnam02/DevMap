# Reports regenerated 2026-12-18 07:38Z: before / after of every headline number that moved

Before:
- VALUERTS_V25.md as of 602d37c1 (2026-12-17 06:08Z, the last version reported).
- STATS.md and stats.json as of 94f24bad / 8bea0194 (2026-12-17).
- b1b/report.md as of 0ad6d7b1 (2026-12-17 06:08Z).

After: the regeneration of 2026-12-18 07:38Z (lanes/rescore_reports.sh). Old versions are kept dated beside each file.

What came in:
- B1b sympy v2.5.1: 12 → 25 instances. 20428, 23117 and 24152 are pending their disk-freeze rerun, under the rule of 2026-12-17: the timed-out tool's entry is left out, the other selections are counted as stored, and the timings are in no time figure.
- The pylint re-score (pylint_rescore.py).
- B1 dask: NameRTS's entries with its own registry keyword `register` (queue item nrkwapply, 2026-12-17 21:45Z; rows.w0/w1/w2 efb5a1f5, 8cda1b0d, 9e25b5e3; old rows in superseded.jsonl e609f2ad).

**Correction (2026-12-18 08:2xZ):** the first version of this file listed the NameRTS move under pylint, as means. It is in the B1 dask section of VALUERTS_V25.md, and the two figures are medians. Pylint's NameRTS figures did not change.

## B1b: counts per tool

B1b sympy (b1b/report.md), bugs ran / instances, bugs with a missed failure (visible rule), median % tests / % time:

| Tool | Before (12 instances) | After (25 instances) |
|---|---|---|
| ValueRTS (proviso) | 12/12, 0 missed, 0.8 / 1.0 | 25/25, 0 missed, 1.0 / 1.6 |
| testmon | 11/12, 0 missed, 0.8 / 0.1 | 24/25, **1 missed (1 test)**, 1.0 / 1.5 |
| NameRTS (provisional) | 11/12, 0 missed, 9.0 / 3.0 | 24/25, **4 missed (4 tests)**, 8.9 / 2.4 |
| EkstaP (provisional) | 11/12, 0 missed, 100.0 / 100.0 | 24/25, 0 missed, 100.0 / 100.0 |
| TDAD | 0/12 | 0/25 |
| run all | 12/12 | 25/25 |

- VALUERTS_V25.md, B1b sympy run in full on v2.5.1: ValueRTS median % tests / % time 0.8 / 1.0 → 1.0 / 1.6. Traditional mode 0.9 / 1.3 → 3.7 / 87.9, full suite 2 of 12 → 11 of 25.
- B1b instances counted, all repositories: 177 → 184 (STATS) and 171 → 184 (VALUERTS: of 364 → 377 rows).
- Other B1b repositories: unchanged.

## Pylint (B1, VALUERTS_V25.md)

| Row | Before | After |
|---|---|---|
| S, ValueRTS v2.5.1 median / mean % tests | 8.4 / 19.4 | 7.9 / 18.8 |
| F, ValueRTS v2.5.1 median / mean % tests | 38.7 / 49.3 | 38.4 / 48.8 |
| S, traditional mode mean (†) | 66.3 | 66.0 |
| F, traditional mode mean (†) | 66.4 | 66.1 |

Misses: unchanged.

## B1 dask, NameRTS (VALUERTS_V25.md; was wrongly listed under pylint)

| Row | Before | After |
|---|---|---|
| S, median % tests / median % time (NameRTS entries with a share) | 67.7 / 67.8 (49) | 69.7 / 83.6 (50) |
| F, median % tests / median % time | 67.7 / 67.8 (49) | 69.8 / 84.1 (50) |

9 rows changed, the same in S and F; per row, S time share (selected tests):

| Pair | Before | After |
|---|---|---|
| 8f730a3a395e | error (own test run recorded nothing) | 1.000 (17382) |
| 7073bd348ab1 | 0.000 (0) | 0.996 (16939) |
| 9f2d9046a29c | 0.000 (0) | 0.878 (12105) |
| 7751beb21807 | 0.067 (451) | 0.848 (12122) |
| 9606e8806110 | 0.756 (11594) | 0.606 (10507) |
| 6b27fbaabe50 | 0.946 (15989) | 0.950 (16026) |
| a10e2acf53ad | 0.943 (15989) | 0.946 (16026) |
| bb3302e8ddae | 0.947 (15990) | 0.952 (16027) |
| f7a40bab22e6 | 0.856 (12232) | 0.856 (12231) |

S mean 56.1 → 62.0 %. The median moves 16 points because three near-zero rows went to 85-100 %, and the dask shares bunch around 0 and around 85-95 %, so the median jumps between the two groups.

## STATS.md main family (stats.json `main`): 25 of 68 results moved

Holm-adjusted p crossing 0.05:
- **A1 B1b ValueRTS vs NameRTS** (safety): p_holm 0.117 → **0.030**, now significant. n 135 → 142; ValueRTS complete 135 → 142, NameRTS 126 → 131; difference 6.7 → 7.8 pp.
- **A2 B1b end-to-end ValueRTS vs traditional rule**: p_holm 0.021 → **0.126**, no longer significant. n 174 → 181; ValueRTS mean 65.6 → 64.5 %, traditional 61.8 → 62.2 %.

Other results moved, with no change of verdict at 0.05:
- A1 B1b vs testmon: n 175 → 182, difference 1.7 → 1.7 pp.
- A1 B1b vs EkstaP: n 176 → 183, difference 2.3 → 2.2 pp.
- A1 B1b vs traditional: n 177 → 184.
- A1 B1 vs NameRTS: n 115 → 116, difference 15.7 → 15.5 pp.
- A2 B1b end-to-end vs EkstaP: n 88 → 95; ValueRTS mean 56.2 → 54.8 %, median 33.6 → 31.8 %; p_holm 7.0e-6 → 7.2e-7.
- A2 B1b end-to-end vs NameRTS: n 81 → 88; p_holm 0.473 → 0.273.
- A2 B1b end-to-end vs testmon: n 173 → 180; p 0.904 → 0.901.
- A2 B1b share vs testmon: n 173 → 180; p_holm 0.229 → 0.149.
- A2 B1b share vs NameRTS, EkstaP and traditional: n +7, ValueRTS mean 44.8 → 44.4 %; all stay significant.
- A2 B1 share and end-to-end: ValueRTS mean 34.0 → 34.0 %, median 15.0 → 14.9 %. vs NameRTS: n 606 → 607, end-to-end p 0.106 → 0.054 (unadjusted). Verdicts unchanged.
- A1 B3 sympy vs NameRTS and A2 held-out vs NameRTS: p_holm 0.0288 → 0.0297 (the family grew); verdicts unchanged.
