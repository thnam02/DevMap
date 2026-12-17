# Statistics on the headline comparisons (v2.5.1)

Written 2026-12-17T14:28:10Z by `research/v2/stats_ab.py a` from the stored rows only (no tool or test run, no row changed). Plan: results/stats/PLAN.md (2082bae9; amendments 4b55a782), fixed before any number was computed. Environment: a separate venv for these scripts only, Python 3.12.3, scipy 1.18.1, numpy 2.5.5. Bootstrap: 10,000 resamples, seed 20261217, percentile intervals, clusters as in the plan. ¹ fewer than 20 clusters: percentile cluster-bootstrap intervals tend to be too narrow with this few clusters.

**Rows.** The same sets the benchmark reports use: B1 as results/b1/VALUERTS_V25.md and END_TO_END.md (the v2.5.1 redo rows for pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn, sympy; the rows run in full on v2.5.1 for sphinx, xarray, dask, sqlalchemy); B1b as VALUERTS_V25.md and results/b1b/report.md (the instances the inclusion rule keeps: 177; redo rows 270, rows run in full on v2.5.1 18); B3 as results/b3/report.md's counted cases (reproduced, inclusion rule: 322); held-out as results/heldout/b1/report.md (every pair). **Differences**: END_TO_END.md's B1b figures do not apply the inclusion rule (here they do, as the B1b report does); B1b rows that ran through the disk freeze of 2026-12-16 are left out of every time figure (as VALUERTS_V25.md); a tool entry that did not run (`did_not_run`) or has an error is left out of that tool's pairs.

**Counts.** B1 pairs 608 (breaking in S: 116); B1b cases 177; B3 cases 322 (session-level collection failures 33: the B3 report's definition; >= 90% of tests failing: 33); held-out pairs 300 (release merges 70); cases with an order-dependent failing test 6.

**Release-merge pairs** (held-out; the held-out report states no definition, so the plan's is used): the row's `merge` is true and the commit subject names a release branch or tag (`release`, any case).

**Definitions.** Complete: no failing test missed (visible rule: `missed_visible` empty; B3: every broken test selected, session-level cases by whether the tool's own run shows the error). Share of test time: the selected tests' call-phase time over the universe's. End-to-end share: (selection time + selected-test time) / universe time (END_TO_END.md); ValueRTS with its cold call including the per-base part (B3: its cold call). Differences are ValueRTS minus the other tool: a negative cost difference means ValueRTS is cheaper; a positive safety difference means ValueRTS is complete more often.

**Holm families.** Main (visible rule; A1 and A2 together): 60 tests. Original rule: 28. Sensitivity: 67. A test with no discordant pair (McNemar) or no non-zero difference (Wilcoxon) is not testable and is not in a family.

## A1. Safety (visible rule; main family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A1 B1 ValueRTS vs testmon | 116 | 104 / 9 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 104 (89.7%; 82.8–94.0%) | +7.8 pp [+2.1, +15.3] pp ¹ | 0.0039 | 0.1172 |
| A1 B1 ValueRTS vs NameRTS | 115 | 94 / 18 / 0 / 3 | 112 (97.4%; 92.6–99.1%) | 94 (81.7%; 73.7–87.7%) | +15.7 pp [+5.8, +30.4] pp ¹ | <0.0001 | 0.0003 |
| A1 B1 ValueRTS vs EkstaP | 116 | 106 / 7 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 109 (94.0%; 88.1–97.0%) | +3.5 pp [-6.4, +20.0] pp ¹ | 0.3438 | 1.0000 |
| A1 B1 ValueRTS vs traditional rule | 116 | 113 / 0 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 116 (100.0%; 96.8–100.0%) | -2.6 pp [-7.6, +0.0] pp ¹ | 0.2500 | 1.0000 |
| A1 B1b ValueRTS vs testmon | 175 | 172 / 3 / 0 / 0 | 175 (100.0%; 97.9–100.0%) | 172 (98.3%; 95.1–99.4%) | +1.7 pp [+0.0, +4.0] pp | 0.2500 | 1.0000 |
| A1 B1b ValueRTS vs NameRTS | 135 | 126 / 9 / 0 / 0 | 135 (100.0%; 97.2–100.0%) | 126 (93.3%; 87.8–96.5%) | +6.7 pp [+3.0, +11.1] pp | 0.0039 | 0.1172 |
| A1 B1b ValueRTS vs EkstaP | 176 | 172 / 4 / 0 / 0 | 176 (100.0%; 97.9–100.0%) | 172 (97.7%; 94.3–99.1%) | +2.3 pp [+0.6, +4.5] pp | 0.1250 | 1.0000 |
| A1 B1b ValueRTS vs traditional rule | 177 | 177 / 0 / 0 / 0 | 177 (100.0%; 97.9–100.0%) | 177 (100.0%; 97.9–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
| A1 B3 ValueRTS vs testmon | 322 | 255 / 43 / 9 / 15 | 298 (92.5%; 89.1–94.9%) | 264 (82.0%; 77.4–85.8%) | +10.6 pp [+5.6, +15.9] pp | <0.0001 | <0.0001 |
| A1 B3 ValueRTS vs NameRTS | 314 | 238 / 52 / 15 / 9 | 290 (92.4%; 88.9–94.8%) | 253 (80.6%; 75.8–84.6%) | +11.8 pp [+6.3, +17.3] pp | <0.0001 | 0.0003 |
| A1 B3 ValueRTS vs EkstaP | 322 | 293 / 5 / 24 / 0 | 298 (92.5%; 89.1–94.9%) | 317 (98.4%; 96.4–99.3%) | -5.9 pp [-9.9, -2.2] pp | 0.0005 | 0.0186 |
| A1 B3 ValueRTS vs traditional rule | 322 | 291 / 7 / 11 / 13 | 298 (92.5%; 89.1–94.9%) | 302 (93.8%; 90.6–95.9%) | -1.2 pp [-4.4, +1.8] pp | 0.4807 | 1.0000 |

### A1, B3 per project (visible rule; main family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A1 B3 mwaskom__seaborn ValueRTS vs testmon | 15 | 13 / 2 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 13 (86.7%; 62.1–96.3%) | +13.3 pp [+0.0, +28.6] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 mwaskom__seaborn ValueRTS vs NameRTS | 15 | 14 / 1 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 14 (93.3%; 70.2–98.8%) | +6.7 pp [+0.0, +15.0] pp ¹ | 1.0000 | 1.0000 |
| A1 B3 mwaskom__seaborn ValueRTS vs EkstaP | 15 | 15 / 0 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 15 (100.0%; 79.6–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 mwaskom__seaborn ValueRTS vs traditional rule | 15 | 15 / 0 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 15 (100.0%; 79.6–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 pydata__xarray ValueRTS vs testmon | 74 | 73 / 1 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 73 (98.6%; 92.7–99.8%) | +1.4 pp [+0.0, +4.4] pp | 1.0000 | 1.0000 |
| A1 B3 pydata__xarray ValueRTS vs NameRTS | 74 | 69 / 5 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 69 (93.2%; 85.1–97.1%) | +6.8 pp [+1.5, +12.4] pp | 0.0625 | 1.0000 |
| A1 B3 pydata__xarray ValueRTS vs EkstaP | 74 | 74 / 0 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 74 (100.0%; 95.1–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
| A1 B3 pydata__xarray ValueRTS vs traditional rule | 74 | 74 / 0 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 74 (100.0%; 95.1–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
| A1 B3 pylint-dev__pylint ValueRTS vs testmon | 18 | 16 / 2 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 16 (88.9%; 67.2–96.9%) | +11.1 pp [+0.0, +36.4] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pylint-dev__pylint ValueRTS vs NameRTS | 18 | 11 / 7 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 11 (61.1%; 38.6–79.7%) | +38.9 pp [+11.1, +70.0] pp ¹ | 0.0156 | 0.4062 |
| A1 B3 pylint-dev__pylint ValueRTS vs EkstaP | 18 | 17 / 1 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 17 (94.4%; 74.2–99.0%) | +5.6 pp [+0.0, +13.6] pp ¹ | 1.0000 | 1.0000 |
| A1 B3 pylint-dev__pylint ValueRTS vs traditional rule | 18 | 18 / 0 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 18 (100.0%; 82.4–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 pytest-dev__pytest ValueRTS vs testmon | 8 | 6 / 2 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 6 (75.0%; 40.9–92.8%) | +25.0 pp [+0.0, +50.0] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pytest-dev__pytest ValueRTS vs NameRTS | 0 | – | – | – | – | – | – |
| A1 B3 pytest-dev__pytest ValueRTS vs EkstaP | 8 | 6 / 2 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 6 (75.0%; 40.9–92.8%) | +25.0 pp [+0.0, +50.0] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pytest-dev__pytest ValueRTS vs traditional rule | 8 | 8 / 0 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 8 (100.0%; 67.6–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 sphinx-doc__sphinx ValueRTS vs testmon | 84 | 67 / 1 / 7 / 9 | 68 (81.0%; 71.3–87.9%) | 74 (88.1%; 79.5–93.4%) | -7.1 pp [-14.0, -1.1] pp | 0.0703 | 1.0000 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs NameRTS | 84 | 52 / 16 / 10 / 6 | 68 (81.0%; 71.3–87.9%) | 62 (73.8%; 63.5–82.0%) | +7.1 pp [-4.8, +20.0] pp | 0.3269 | 1.0000 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs EkstaP | 84 | 68 / 0 / 16 / 0 | 68 (81.0%; 71.3–87.9%) | 84 (100.0%; 95.6–100.0%) | -19.1 pp [-28.4, -9.5] pp | <0.0001 | 0.0011 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs traditional rule | 84 | 68 / 0 / 4 / 12 | 68 (81.0%; 71.3–87.9%) | 72 (85.7%; 76.7–91.6%) | -4.8 pp [-10.6, +0.0] pp | 0.1250 | 1.0000 |
| A1 B3 sympy__sympy ValueRTS vs testmon | 123 | 80 / 35 / 2 / 6 | 115 (93.5%; 87.7–96.7%) | 82 (66.7%; 57.9–74.4%) | +26.8 pp [+17.8, +35.9] pp | <0.0001 | <0.0001 |
| A1 B3 sympy__sympy ValueRTS vs NameRTS | 123 | 92 / 23 / 5 / 3 | 115 (93.5%; 87.7–96.7%) | 97 (78.9%; 70.8–85.2%) | +14.6 pp [+5.9, +23.6] pp | 0.0009 | 0.0288 |
| A1 B3 sympy__sympy ValueRTS vs EkstaP | 123 | 113 / 2 / 8 / 0 | 115 (93.5%; 87.7–96.7%) | 121 (98.4%; 94.3–99.6%) | -4.9 pp [-10.9, +0.8] pp | 0.1094 | 1.0000 |
| A1 B3 sympy__sympy ValueRTS vs traditional rule | 123 | 108 / 7 / 7 / 1 | 115 (93.5%; 87.7–96.7%) | 115 (93.5%; 87.7–96.7%) | +0.0 pp [-7.2, +7.0] pp | 1.0000 | 1.0000 |

### A1 under the original rule (its own Holm family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A1 B1 ValueRTS vs testmon | 116 | 93 / 20 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 93 (80.2%; 72.0–86.4%) | +17.2 pp [+8.6, +25.8] pp ¹ | <0.0001 | <0.0001 |
| A1 B1 ValueRTS vs NameRTS | 115 | 94 / 18 / 0 / 3 | 112 (97.4%; 92.6–99.1%) | 94 (81.7%; 73.7–87.7%) | +15.7 pp [+5.8, +30.4] pp ¹ | <0.0001 | 0.0002 |
| A1 B1 ValueRTS vs EkstaP | 116 | 106 / 7 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 109 (94.0%; 88.1–97.0%) | +3.5 pp [-6.4, +20.0] pp ¹ | 0.3438 | 1.0000 |
| A1 B1 ValueRTS vs traditional rule | 116 | 113 / 0 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 116 (100.0%; 96.8–100.0%) | -2.6 pp [-7.6, +0.0] pp ¹ | 0.2500 | 1.0000 |
| A1 B1b ValueRTS vs testmon | 175 | 166 / 9 / 0 / 0 | 175 (100.0%; 97.9–100.0%) | 166 (94.9%; 90.5–97.3%) | +5.1 pp [+2.3, +8.6] pp | 0.0039 | 0.0781 |
| A1 B1b ValueRTS vs NameRTS | 135 | 126 / 9 / 0 / 0 | 135 (100.0%; 97.2–100.0%) | 126 (93.3%; 87.8–96.5%) | +6.7 pp [+3.0, +11.1] pp | 0.0039 | 0.0781 |
| A1 B1b ValueRTS vs EkstaP | 176 | 172 / 4 / 0 / 0 | 176 (100.0%; 97.9–100.0%) | 172 (97.7%; 94.3–99.1%) | +2.3 pp [+0.6, +4.5] pp | 0.1250 | 1.0000 |
| A1 B1b ValueRTS vs traditional rule | 177 | 177 / 0 / 0 / 0 | 177 (100.0%; 97.9–100.0%) | 177 (100.0%; 97.9–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
| A1 B3 ValueRTS vs testmon | 322 | 248 / 50 / 9 / 15 | 298 (92.5%; 89.1–94.9%) | 257 (79.8%; 75.1–83.8%) | +12.7 pp [+7.5, +18.4] pp | <0.0001 | <0.0001 |
| A1 B3 ValueRTS vs NameRTS | 314 | 238 / 52 / 15 / 9 | 290 (92.4%; 88.9–94.8%) | 253 (80.6%; 75.8–84.6%) | +11.8 pp [+6.3, +17.3] pp | <0.0001 | 0.0002 |
| A1 B3 ValueRTS vs EkstaP | 322 | 293 / 5 / 24 / 0 | 298 (92.5%; 89.1–94.9%) | 317 (98.4%; 96.4–99.3%) | -5.9 pp [-9.9, -2.2] pp | 0.0005 | 0.0120 |
| A1 B3 ValueRTS vs traditional rule | 322 | 291 / 7 / 11 / 13 | 298 (92.5%; 89.1–94.9%) | 302 (93.8%; 90.6–95.9%) | -1.2 pp [-4.4, +1.8] pp | 0.4807 | 1.0000 |
| A1 B3 mwaskom__seaborn ValueRTS vs testmon | 15 | 13 / 2 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 13 (86.7%; 62.1–96.3%) | +13.3 pp [+0.0, +28.6] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 mwaskom__seaborn ValueRTS vs NameRTS | 15 | 14 / 1 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 14 (93.3%; 70.2–98.8%) | +6.7 pp [+0.0, +15.0] pp ¹ | 1.0000 | 1.0000 |
| A1 B3 mwaskom__seaborn ValueRTS vs EkstaP | 15 | 15 / 0 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 15 (100.0%; 79.6–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 mwaskom__seaborn ValueRTS vs traditional rule | 15 | 15 / 0 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 15 (100.0%; 79.6–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 pydata__xarray ValueRTS vs testmon | 74 | 68 / 6 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 68 (91.9%; 83.4–96.2%) | +8.1 pp [+1.3, +17.9] pp | 0.0312 | 0.5312 |
| A1 B3 pydata__xarray ValueRTS vs NameRTS | 74 | 69 / 5 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 69 (93.2%; 85.1–97.1%) | +6.8 pp [+1.5, +12.4] pp | 0.0625 | 1.0000 |
| A1 B3 pydata__xarray ValueRTS vs EkstaP | 74 | 74 / 0 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 74 (100.0%; 95.1–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
| A1 B3 pydata__xarray ValueRTS vs traditional rule | 74 | 74 / 0 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 74 (100.0%; 95.1–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
| A1 B3 pylint-dev__pylint ValueRTS vs testmon | 18 | 16 / 2 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 16 (88.9%; 67.2–96.9%) | +11.1 pp [+0.0, +36.4] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pylint-dev__pylint ValueRTS vs NameRTS | 18 | 11 / 7 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 11 (61.1%; 38.6–79.7%) | +38.9 pp [+11.1, +70.0] pp ¹ | 0.0156 | 0.2812 |
| A1 B3 pylint-dev__pylint ValueRTS vs EkstaP | 18 | 17 / 1 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 17 (94.4%; 74.2–99.0%) | +5.6 pp [+0.0, +13.6] pp ¹ | 1.0000 | 1.0000 |
| A1 B3 pylint-dev__pylint ValueRTS vs traditional rule | 18 | 18 / 0 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 18 (100.0%; 82.4–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 pytest-dev__pytest ValueRTS vs testmon | 8 | 6 / 2 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 6 (75.0%; 40.9–92.8%) | +25.0 pp [+0.0, +50.0] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pytest-dev__pytest ValueRTS vs NameRTS (original rule) | 0 | – | – | – | – | – | – |
| A1 B3 pytest-dev__pytest ValueRTS vs EkstaP | 8 | 6 / 2 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 6 (75.0%; 40.9–92.8%) | +25.0 pp [+0.0, +50.0] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pytest-dev__pytest ValueRTS vs traditional rule | 8 | 8 / 0 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 8 (100.0%; 67.6–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 sphinx-doc__sphinx ValueRTS vs testmon | 84 | 66 / 2 / 7 / 9 | 68 (81.0%; 71.3–87.9%) | 73 (86.9%; 78.0–92.5%) | -5.9 pp [-13.2, +1.3] pp | 0.1797 | 1.0000 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs NameRTS | 84 | 52 / 16 / 10 / 6 | 68 (81.0%; 71.3–87.9%) | 62 (73.8%; 63.5–82.0%) | +7.1 pp [-4.8, +20.0] pp | 0.3269 | 1.0000 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs EkstaP | 84 | 68 / 0 / 16 / 0 | 68 (81.0%; 71.3–87.9%) | 84 (100.0%; 95.6–100.0%) | -19.1 pp [-28.4, -9.5] pp | <0.0001 | 0.0007 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs traditional rule | 84 | 68 / 0 / 4 / 12 | 68 (81.0%; 71.3–87.9%) | 72 (85.7%; 76.7–91.6%) | -4.8 pp [-10.6, +0.0] pp | 0.1250 | 1.0000 |
| A1 B3 sympy__sympy ValueRTS vs testmon | 123 | 79 / 36 / 2 / 6 | 115 (93.5%; 87.7–96.7%) | 81 (65.9%; 57.1–73.6%) | +27.6 pp [+18.6, +36.8] pp | <0.0001 | <0.0001 |
| A1 B3 sympy__sympy ValueRTS vs NameRTS | 123 | 92 / 23 / 5 / 3 | 115 (93.5%; 87.7–96.7%) | 97 (78.9%; 70.8–85.2%) | +14.6 pp [+5.9, +23.6] pp | 0.0009 | 0.0192 |
| A1 B3 sympy__sympy ValueRTS vs EkstaP | 123 | 113 / 2 / 8 / 0 | 115 (93.5%; 87.7–96.7%) | 121 (98.4%; 94.3–99.6%) | -4.9 pp [-10.9, +0.8] pp | 0.1094 | 1.0000 |
| A1 B3 sympy__sympy ValueRTS vs traditional rule | 123 | 108 / 7 / 7 / 1 | 115 (93.5%; 87.7–96.7%) | 115 (93.5%; 87.7–96.7%) | +0.0 pp [-7.2, +7.0] pp | 1.0000 | 1.0000 |

## A2. Cost (main family)

B1 and held-out: every changed pair in scenario S (amendment 3.2); B1b: scenario R; B3: scenario A. `share`: share of test time; `e2e`: end-to-end share.

| Comparison | n | ValueRTS median / mean | other median / mean | median difference (95% bootstrap) | VR lower / equal / higher | Wilcoxon p (method) | rank-biserial | Holm p |
|---|---|---|---|---|---|---|---|---|
| A2 B1 share ValueRTS vs testmon | 608 | 15.0% / 34.0% | 20.1% / 39.5% | +0.0 pp [-0.9, +1.0] pp ¹ | 244 / 83 / 281 | 0.1464 (approx) | -0.0731 | 1.0000 |
| A2 B1 share ValueRTS vs NameRTS | 606 | 15.0% / 33.9% | 37.4% / 44.4% | +0.0 pp [-3.5, +0.8] pp ¹ | 295 / 68 / 243 | <0.0001 (approx) | -0.3109 | <0.0001 |
| A2 B1 share ValueRTS vs EkstaP | 608 | 15.0% / 34.0% | 100.0% / 84.1% | -64.8 pp [-82.6, -20.3] pp ¹ | 449 / 92 / 67 | <0.0001 (approx) | -0.9135 | <0.0001 |
| A2 B1 share ValueRTS vs traditional rule | 608 | 15.0% / 34.0% | 100.0% / 74.1% | -18.1 pp [-63.4, -0.5] pp ¹ | 356 / 222 / 30 | <0.0001 (approx) | -0.9832 | <0.0001 |
| A2 B1 e2e ValueRTS vs testmon | 608 | 35.4% / 47.3% | 23.6% / 44.4% | +2.4 pp [-1.8, +12.1] pp ¹ | 261 / 0 / 347 | 0.0003 (approx) | 0.1689 | 0.0108 |
| A2 B1 e2e ValueRTS vs NameRTS | 606 | 35.4% / 47.3% | 39.3% / 48.6% | -0.5 pp [-2.9, +4.1] pp ¹ | 333 / 2 / 271 | 0.1062 (approx) | -0.0759 | 1.0000 |
| A2 B1 e2e ValueRTS vs EkstaP | 608 | 35.4% / 47.3% | 100.6% / 86.0% | -55.7 pp [-76.8, -9.1] pp ¹ | 466 / 1 / 141 | <0.0001 (approx) | -0.6521 | <0.0001 |
| A2 B1 e2e ValueRTS vs traditional rule | 608 | 35.4% / 47.3% | 100.0% / 74.1% | -2.0 pp [-20.2, +0.2] pp ¹ | 312 / 0 / 296 | <0.0001 (approx) | -0.4555 | <0.0001 |
| A2 B1b share ValueRTS vs testmon | 173 | 29.4% / 44.5% | 38.5% / 46.9% | -0.2 pp [-0.6, +0.0] pp | 91 / 27 / 55 | 0.0085 (approx) | -0.2511 | 0.2289 |
| A2 B1b share ValueRTS vs NameRTS | 133 | 21.2% / 38.0% | 47.8% / 49.4% | -9.5 pp [-14.7, -3.2] pp | 92 / 1 / 40 | <0.0001 (approx) | -0.5216 | <0.0001 |
| A2 B1b share ValueRTS vs EkstaP | 174 | 29.9% / 44.8% | 100.0% / 93.5% | -61.4 pp [-72.9, -43.0] pp | 140 / 21 / 13 | <0.0001 (approx) | -0.9065 | <0.0001 |
| A2 B1b share ValueRTS vs traditional rule | 174 | 29.9% / 44.8% | 95.2% / 61.8% | +0.0 pp [+0.0, +0.0] pp | 57 / 99 / 18 | <0.0001 (approx) | -0.8681 | <0.0001 |
| A2 B1b e2e ValueRTS vs testmon | 173 | 46.8% / 65.4% | 44.1% / 52.7% | -1.5 pp [-3.8, -0.7] pp | 105 / 0 / 68 | 0.9041 (approx) | 0.0106 | 1.0000 |
| A2 B1b e2e ValueRTS vs NameRTS | 81 | 27.5% / 54.3% | 65.1% / 54.2% | -6.3 pp [-16.3, -1.2] pp | 54 / 0 / 27 | 0.0189 (approx) | -0.3002 | 0.4730 |
| A2 B1b e2e ValueRTS vs EkstaP | 88 | 33.6% / 56.2% | 101.8% / 94.7% | -53.1 pp [-75.0, -37.7] pp | 67 / 0 / 21 | <0.0001 (approx) | -0.643 | <0.0001 |
| A2 B1b e2e ValueRTS vs traditional rule | 174 | 47.9% / 65.6% | 95.2% / 61.8% | +0.4 pp [+0.4, +0.5] pp | 40 / 0 / 134 | 0.0006 (approx) | 0.2985 | 0.0210 |
| A2 B3 share ValueRTS vs testmon | 289 | 22.2% / 39.5% | 24.9% / 37.2% | +0.0 pp [+0.0, +0.3] pp | 110 / 42 / 137 | 0.1963 (approx) | 0.0948 | 1.0000 |
| A2 B3 share ValueRTS vs NameRTS | 314 | 26.8% / 44.7% | 61.1% / 55.9% | -9.2 pp [-13.5, -1.3] pp | 195 / 24 / 95 | <0.0001 (approx) | -0.4122 | <0.0001 |
| A2 B3 share ValueRTS vs EkstaP | 322 | 27.5% / 45.2% | 100.0% / 94.7% | -56.6 pp [-75.0, -32.1] pp | 241 / 72 / 9 | <0.0001 (approx) | -0.9546 | <0.0001 |
| A2 B3 share ValueRTS vs traditional rule | 322 | 27.5% / 45.2% | 100.0% / 68.9% | +0.0 pp [+0.0, +0.0] pp | 123 / 150 / 49 | <0.0001 (approx) | -0.8133 | <0.0001 |
| A2 B3 e2e ValueRTS vs testmon | 289 | 27.6% / 49.9% | 32.1% / 42.6% | -1.5 pp [-1.7, -0.9] pp | 175 / 0 / 114 | 0.8998 (approx) | -0.0085 | 1.0000 |
| A2 B3 e2e ValueRTS vs NameRTS | 314 | 32.7% / 55.9% | 68.6% / 62.0% | -9.9 pp [-15.3, -5.4] pp | 218 / 0 / 96 | <0.0001 (approx) | -0.331 | <0.0001 |
| A2 B3 e2e ValueRTS vs EkstaP | 322 | 34.2% / 56.1% | 101.8% / 97.0% | -50.7 pp [-72.9, -26.8] pp | 256 / 0 / 66 | <0.0001 (approx) | -0.6978 | <0.0001 |
| A2 B3 e2e ValueRTS vs traditional rule | 322 | 34.2% / 56.1% | 100.0% / 68.9% | +0.5 pp [+0.2, +0.8] pp | 106 / 0 / 216 | 0.7121 (approx) | -0.0237 | 1.0000 |
| A2 held-out share ValueRTS vs testmon | 300 | 1.4% / 11.4% | 3.8% / 27.0% | +0.0 pp [-52.1, +5.5] pp ¹ | 116 / 89 / 95 | <0.0001 (approx) | -0.3182 | 0.0022 |
| A2 held-out share ValueRTS vs NameRTS | 300 | 1.4% / 11.4% | 0.0% / 14.3% | +0.0 pp [-0.6, +0.0] pp ¹ | 99 / 118 / 83 | 0.0074 (approx) | -0.2288 | 0.2078 |
| A2 held-out share ValueRTS vs EkstaP | 299 | 1.4% / 11.2% | 100.0% / 74.3% | -90.5 pp [-100.0, -23.7] pp ¹ | 230 / 47 / 22 | <0.0001 (approx) | -0.963 | <0.0001 |
| A2 held-out share ValueRTS vs traditional rule | 300 | 1.4% / 11.4% | 100.0% / 56.0% | -22.2 pp [-100.0, +0.0] pp ¹ | 164 / 127 / 9 | <0.0001 (approx) | -0.9872 | <0.0001 |
| A2 held-out e2e ValueRTS vs testmon | 300 | 6.2% / 24.0% | 17.8% / 57.6% | -3.1 pp [-93.0, +2.6] pp ¹ | 207 / 0 / 93 | <0.0001 (approx) | -0.4837 | <0.0001 |
| A2 held-out e2e ValueRTS vs NameRTS | 300 | 6.2% / 24.0% | 6.8% / 21.7% | -0.7 pp [-6.3, +0.5] pp ¹ | 160 / 0 / 140 | 0.0009 (approx) | -0.2212 | 0.0288 |
| A2 held-out e2e ValueRTS vs EkstaP | 299 | 6.2% / 23.9% | 101.8% / 79.8% | -86.8 pp [-99.9, -15.1] pp ¹ | 274 / 0 / 25 | <0.0001 (approx) | -0.9266 | <0.0001 |
| A2 held-out e2e ValueRTS vs traditional rule | 300 | 6.2% / 24.0% | 100.0% / 56.0% | -11.7 pp [-96.0, +0.6] pp ¹ | 153 / 0 / 147 | <0.0001 (approx) | -0.5055 | <0.0001 |

### A2 per project (no tests)

| Comparison | Project | n | ValueRTS median | other median | VR lower / equal / higher |
|---|---|---|---|---|---|
| B1 share ValueRTS vs testmon | dask | 50 | 24.4% | 20.5% | 12 / 0 / 38 |
| B1 share ValueRTS vs testmon | datasette | 52 | 63.7% | 93.7% | 39 / 3 / 10 |
| B1 share ValueRTS vs testmon | loguru | 50 | 16.2% | 81.5% | 24 / 5 / 21 |
| B1 share ValueRTS vs testmon | pvlib | 50 | 0.3% | 1.8% | 25 / 20 / 5 |
| B1 share ValueRTS vs testmon | pygments | 52 | 1.9% | 4.7% | 46 / 0 / 6 |
| B1 share ValueRTS vs testmon | pylint | 50 | 19.4% | 39.4% | 10 / 0 / 40 |
| B1 share ValueRTS vs testmon | seaborn | 50 | 12.1% | 26.5% | 23 / 24 / 3 |
| B1 share ValueRTS vs testmon | sphinx | 50 | 20.3% | 19.1% | 12 / 3 / 35 |
| B1 share ValueRTS vs testmon | sqlalchemy | 52 | 2.5% | 28.5% | 18 / 5 / 29 |
| B1 share ValueRTS vs testmon | sqlglot | 52 | 70.9% | 45.4% | 12 / 1 / 39 |
| B1 share ValueRTS vs testmon | sympy | 50 | 4.2% | 3.2% | 10 / 1 / 39 |
| B1 share ValueRTS vs testmon | xarray | 50 | 15.8% | 18.3% | 13 / 21 / 16 |
| B1 share ValueRTS vs NameRTS | dask | 49 | 23.2% | 67.8% | 29 / 7 / 13 |
| B1 share ValueRTS vs NameRTS | datasette | 52 | 63.7% | 77.7% | 22 / 2 / 28 |
| B1 share ValueRTS vs NameRTS | loguru | 50 | 16.2% | 14.3% | 18 / 11 / 21 |
| B1 share ValueRTS vs NameRTS | pvlib | 50 | 0.3% | 0.4% | 18 / 22 / 10 |
| B1 share ValueRTS vs NameRTS | pygments | 52 | 1.9% | 0.0% | 0 / 1 / 51 |
| B1 share ValueRTS vs NameRTS | pylint | 50 | 19.4% | 90.2% | 30 / 0 / 20 |
| B1 share ValueRTS vs NameRTS | seaborn | 50 | 12.1% | 30.1% | 41 / 5 / 4 |
| B1 share ValueRTS vs NameRTS | sphinx | 50 | 20.3% | 61.8% | 35 / 5 / 10 |
| B1 share ValueRTS vs NameRTS | sqlalchemy | 51 | 2.5% | 0.7% | 13 / 0 / 38 |
| B1 share ValueRTS vs NameRTS | sqlglot | 52 | 70.9% | 97.7% | 21 / 2 / 29 |
| B1 share ValueRTS vs NameRTS | sympy | 50 | 4.2% | 48.5% | 35 / 4 / 11 |
| B1 share ValueRTS vs NameRTS | xarray | 50 | 15.8% | 38.0% | 33 / 9 / 8 |
| B1 share ValueRTS vs EkstaP | dask | 50 | 24.4% | 100.0% | 39 / 11 / 0 |
| B1 share ValueRTS vs EkstaP | datasette | 52 | 63.7% | 100.0% | 44 / 8 / 0 |
| B1 share ValueRTS vs EkstaP | loguru | 50 | 16.2% | 95.3% | 29 / 10 / 11 |
| B1 share ValueRTS vs EkstaP | pvlib | 50 | 0.3% | 100.0% | 44 / 6 / 0 |
| B1 share ValueRTS vs EkstaP | pygments | 52 | 1.9% | 0.0% | 2 / 1 / 49 |
| B1 share ValueRTS vs EkstaP | pylint | 50 | 19.4% | 100.0% | 41 / 5 / 4 |
| B1 share ValueRTS vs EkstaP | seaborn | 50 | 12.1% | 100.0% | 44 / 6 / 0 |
| B1 share ValueRTS vs EkstaP | sphinx | 50 | 20.3% | 100.0% | 43 / 6 / 1 |
| B1 share ValueRTS vs EkstaP | sqlalchemy | 52 | 2.5% | 100.0% | 40 / 10 / 2 |
| B1 share ValueRTS vs EkstaP | sqlglot | 52 | 70.9% | 100.0% | 40 / 12 / 0 |
| B1 share ValueRTS vs EkstaP | sympy | 50 | 4.2% | 100.0% | 44 / 6 / 0 |
| B1 share ValueRTS vs EkstaP | xarray | 50 | 15.8% | 100.0% | 39 / 11 / 0 |
| B1 share ValueRTS vs traditional rule | dask | 50 | 24.4% | 100.0% | 19 / 25 / 6 |
| B1 share ValueRTS vs traditional rule | datasette | 52 | 63.7% | 100.0% | 28 / 17 / 7 |
| B1 share ValueRTS vs traditional rule | loguru | 50 | 16.2% | 100.0% | 27 / 22 / 1 |
| B1 share ValueRTS vs traditional rule | pvlib | 50 | 0.3% | 100.0% | 32 / 18 / 0 |
| B1 share ValueRTS vs traditional rule | pygments | 52 | 1.9% | 100.0% | 45 / 7 / 0 |
| B1 share ValueRTS vs traditional rule | pylint | 50 | 19.4% | 100.0% | 23 / 25 / 2 |
| B1 share ValueRTS vs traditional rule | seaborn | 50 | 12.1% | 100.0% | 26 / 24 / 0 |
| B1 share ValueRTS vs traditional rule | sphinx | 50 | 20.3% | 100.0% | 41 / 9 / 0 |
| B1 share ValueRTS vs traditional rule | sqlalchemy | 52 | 2.5% | 100.0% | 27 / 23 / 2 |
| B1 share ValueRTS vs traditional rule | sqlglot | 52 | 70.9% | 100.0% | 34 / 18 / 0 |
| B1 share ValueRTS vs traditional rule | sympy | 50 | 4.2% | 100.0% | 32 / 6 / 12 |
| B1 share ValueRTS vs traditional rule | xarray | 50 | 15.8% | 100.0% | 22 / 28 / 0 |
| B1 e2e ValueRTS vs testmon | dask | 50 | 26.7% | 21.6% | 11 / 0 / 39 |
| B1 e2e ValueRTS vs testmon | datasette | 52 | 64.2% | 100.6% | 48 / 0 / 4 |
| B1 e2e ValueRTS vs testmon | loguru | 50 | 16.5% | 83.0% | 29 / 0 / 21 |
| B1 e2e ValueRTS vs testmon | pvlib | 50 | 2.3% | 5.7% | 46 / 0 / 4 |
| B1 e2e ValueRTS vs testmon | pygments | 52 | 90.5% | 20.5% | 0 / 0 / 52 |
| B1 e2e ValueRTS vs testmon | pylint | 50 | 24.5% | 41.2% | 9 / 0 / 41 |
| B1 e2e ValueRTS vs testmon | seaborn | 50 | 15.7% | 27.6% | 17 / 0 / 33 |
| B1 e2e ValueRTS vs testmon | sphinx | 50 | 47.1% | 21.5% | 13 / 0 / 37 |
| B1 e2e ValueRTS vs testmon | sqlalchemy | 52 | 3.7% | 39.9% | 38 / 0 / 14 |
| B1 e2e ValueRTS vs testmon | sqlglot | 52 | 102.4% | 50.7% | 6 / 0 / 46 |
| B1 e2e ValueRTS vs testmon | sympy | 50 | 11.5% | 6.2% | 17 / 0 / 33 |
| B1 e2e ValueRTS vs testmon | xarray | 50 | 23.8% | 21.6% | 27 / 0 / 23 |
| B1 e2e ValueRTS vs NameRTS | dask | 49 | 23.5% | 68.6% | 34 / 0 / 15 |
| B1 e2e ValueRTS vs NameRTS | datasette | 52 | 64.2% | 80.4% | 28 / 0 / 24 |
| B1 e2e ValueRTS vs NameRTS | loguru | 50 | 16.5% | 15.9% | 27 / 0 / 23 |
| B1 e2e ValueRTS vs NameRTS | pvlib | 50 | 2.3% | 2.9% | 42 / 1 / 7 |
| B1 e2e ValueRTS vs NameRTS | pygments | 52 | 90.5% | 13.9% | 0 / 0 / 52 |
| B1 e2e ValueRTS vs NameRTS | pylint | 50 | 24.5% | 93.7% | 30 / 0 / 20 |
| B1 e2e ValueRTS vs NameRTS | seaborn | 50 | 15.7% | 30.8% | 31 / 0 / 19 |
| B1 e2e ValueRTS vs NameRTS | sphinx | 50 | 47.1% | 68.1% | 37 / 0 / 13 |
| B1 e2e ValueRTS vs NameRTS | sqlalchemy | 51 | 3.7% | 3.3% | 19 / 1 / 31 |
| B1 e2e ValueRTS vs NameRTS | sqlglot | 52 | 102.4% | 106.7% | 11 / 0 / 41 |
| B1 e2e ValueRTS vs NameRTS | sympy | 50 | 11.5% | 54.7% | 38 / 0 / 12 |
| B1 e2e ValueRTS vs NameRTS | xarray | 50 | 23.8% | 39.6% | 36 / 0 / 14 |
| B1 e2e ValueRTS vs EkstaP | dask | 50 | 26.7% | 100.2% | 45 / 0 / 5 |
| B1 e2e ValueRTS vs EkstaP | datasette | 52 | 64.2% | 101.4% | 52 / 0 / 0 |
| B1 e2e ValueRTS vs EkstaP | loguru | 50 | 16.5% | 96.2% | 39 / 0 / 11 |
| B1 e2e ValueRTS vs EkstaP | pvlib | 50 | 2.3% | 101.7% | 45 / 0 / 5 |
| B1 e2e ValueRTS vs EkstaP | pygments | 52 | 90.5% | 10.0% | 0 / 0 / 52 |
| B1 e2e ValueRTS vs EkstaP | pylint | 50 | 24.5% | 101.5% | 40 / 0 / 10 |
| B1 e2e ValueRTS vs EkstaP | seaborn | 50 | 15.7% | 100.4% | 42 / 0 / 8 |
| B1 e2e ValueRTS vs EkstaP | sphinx | 50 | 47.1% | 102.0% | 41 / 0 / 9 |
| B1 e2e ValueRTS vs EkstaP | sqlalchemy | 52 | 3.7% | 100.3% | 47 / 0 / 5 |
| B1 e2e ValueRTS vs EkstaP | sqlglot | 52 | 102.4% | 102.6% | 25 / 0 / 27 |
| B1 e2e ValueRTS vs EkstaP | sympy | 50 | 11.5% | 100.5% | 45 / 0 / 5 |
| B1 e2e ValueRTS vs EkstaP | xarray | 50 | 23.8% | 101.0% | 45 / 1 / 4 |
| B1 e2e ValueRTS vs traditional rule | dask | 50 | 26.7% | 100.0% | 16 / 0 / 34 |
| B1 e2e ValueRTS vs traditional rule | datasette | 52 | 64.2% | 100.0% | 27 / 0 / 25 |
| B1 e2e ValueRTS vs traditional rule | loguru | 50 | 16.5% | 100.0% | 27 / 0 / 23 |
| B1 e2e ValueRTS vs traditional rule | pvlib | 50 | 2.3% | 100.0% | 31 / 0 / 19 |
| B1 e2e ValueRTS vs traditional rule | pygments | 52 | 90.5% | 100.0% | 32 / 0 / 20 |
| B1 e2e ValueRTS vs traditional rule | pylint | 50 | 24.5% | 100.0% | 22 / 0 / 28 |
| B1 e2e ValueRTS vs traditional rule | seaborn | 50 | 15.7% | 100.0% | 26 / 0 / 24 |
| B1 e2e ValueRTS vs traditional rule | sphinx | 50 | 47.1% | 100.0% | 35 / 0 / 15 |
| B1 e2e ValueRTS vs traditional rule | sqlalchemy | 52 | 3.7% | 100.0% | 27 / 0 / 25 |
| B1 e2e ValueRTS vs traditional rule | sqlglot | 52 | 102.4% | 100.0% | 17 / 0 / 35 |
| B1 e2e ValueRTS vs traditional rule | sympy | 50 | 11.5% | 100.0% | 32 / 0 / 18 |
| B1 e2e ValueRTS vs traditional rule | xarray | 50 | 23.8% | 100.0% | 20 / 0 / 30 |
| B1b share ValueRTS vs testmon | mwaskom__seaborn | 9 | 6.2% | 6.2% | 0 / 9 / 0 |
| B1b share ValueRTS vs testmon | pydata__xarray | 37 | 10.5% | 17.6% | 10 / 18 / 9 |
| B1b share ValueRTS vs testmon | pylint-dev__pylint | 21 | 100.0% | 63.4% | 1 / 0 / 20 |
| B1b share ValueRTS vs testmon | pytest-dev__pytest | 6 | 96.5% | 65.5% | 0 / 0 / 6 |
| B1b share ValueRTS vs testmon | sphinx-doc__sphinx | 85 | 34.1% | 48.3% | 77 / 0 / 8 |
| B1b share ValueRTS vs testmon | sympy__sympy | 15 | 1.0% | 0.1% | 3 / 0 / 12 |
| B1b share ValueRTS vs NameRTS | mwaskom__seaborn | 9 | 6.2% | 8.1% | 9 / 0 / 0 |
| B1b share ValueRTS vs NameRTS | pydata__xarray | 34 | 10.5% | 36.5% | 27 / 0 / 7 |
| B1b share ValueRTS vs NameRTS | pylint-dev__pylint | 11 | 100.0% | 92.7% | 4 / 0 / 7 |
| B1b share ValueRTS vs NameRTS | sphinx-doc__sphinx | 64 | 32.5% | 63.5% | 43 / 1 / 20 |
| B1b share ValueRTS vs NameRTS | sympy__sympy | 15 | 1.0% | 1.8% | 9 / 0 / 6 |
| B1b share ValueRTS vs EkstaP | mwaskom__seaborn | 9 | 6.2% | 99.4% | 9 / 0 / 0 |
| B1b share ValueRTS vs EkstaP | pydata__xarray | 37 | 10.5% | 100.0% | 29 / 8 / 0 |
| B1b share ValueRTS vs EkstaP | pylint-dev__pylint | 21 | 100.0% | 100.0% | 7 / 12 / 2 |
| B1b share ValueRTS vs EkstaP | pytest-dev__pytest | 7 | 100.0% | 80.9% | 2 / 0 / 5 |
| B1b share ValueRTS vs EkstaP | sphinx-doc__sphinx | 85 | 34.1% | 100.0% | 81 / 1 / 3 |
| B1b share ValueRTS vs EkstaP | sympy__sympy | 15 | 1.0% | 100.0% | 12 / 0 / 3 |
| B1b share ValueRTS vs traditional rule | mwaskom__seaborn | 9 | 6.2% | 6.2% | 0 / 9 / 0 |
| B1b share ValueRTS vs traditional rule | pydata__xarray | 37 | 10.5% | 19.7% | 9 / 28 / 0 |
| B1b share ValueRTS vs traditional rule | pylint-dev__pylint | 21 | 100.0% | 100.0% | 2 / 18 / 1 |
| B1b share ValueRTS vs traditional rule | pytest-dev__pytest | 7 | 100.0% | 100.0% | 0 / 5 / 2 |
| B1b share ValueRTS vs traditional rule | sphinx-doc__sphinx | 85 | 34.1% | 95.9% | 40 / 39 / 6 |
| B1b share ValueRTS vs traditional rule | sympy__sympy | 15 | 1.0% | 14.2% | 6 / 0 / 9 |
| B1b e2e ValueRTS vs testmon | mwaskom__seaborn | 9 | 6.3% | 7.0% | 9 / 0 / 0 |
| B1b e2e ValueRTS vs testmon | pydata__xarray | 37 | 18.0% | 37.7% | 27 / 0 / 10 |
| B1b e2e ValueRTS vs testmon | pylint-dev__pylint | 21 | 223.2% | 67.4% | 1 / 0 / 20 |
| B1b e2e ValueRTS vs testmon | pytest-dev__pytest | 6 | 96.9% | 68.1% | 2 / 0 / 4 |
| B1b e2e ValueRTS vs testmon | sphinx-doc__sphinx | 85 | 58.1% | 53.2% | 55 / 0 / 30 |
| B1b e2e ValueRTS vs testmon | sympy__sympy | 15 | 5.3% | 2.6% | 11 / 0 / 4 |
| B1b e2e ValueRTS vs NameRTS | mwaskom__seaborn | 9 | 6.3% | 8.8% | 9 / 0 / 0 |
| B1b e2e ValueRTS vs NameRTS | pylint-dev__pylint | 10 | 209.9% | 96.4% | 4 / 0 / 6 |
| B1b e2e ValueRTS vs NameRTS | sphinx-doc__sphinx | 47 | 49.8% | 70.8% | 31 / 0 / 16 |
| B1b e2e ValueRTS vs NameRTS | sympy__sympy | 15 | 5.3% | 7.6% | 10 / 0 / 5 |
| B1b e2e ValueRTS vs EkstaP | mwaskom__seaborn | 9 | 6.3% | 99.9% | 9 / 0 / 0 |
| B1b e2e ValueRTS vs EkstaP | pylint-dev__pylint | 10 | 209.9% | 102.6% | 4 / 0 / 6 |
| B1b e2e ValueRTS vs EkstaP | pytest-dev__pytest | 7 | 100.3% | 81.8% | 2 / 0 / 5 |
| B1b e2e ValueRTS vs EkstaP | sphinx-doc__sphinx | 47 | 49.8% | 102.4% | 41 / 0 / 6 |
| B1b e2e ValueRTS vs EkstaP | sympy__sympy | 15 | 5.3% | 100.5% | 11 / 0 / 4 |
| B1b e2e ValueRTS vs traditional rule | mwaskom__seaborn | 9 | 6.3% | 6.2% | 0 / 0 / 9 |
| B1b e2e ValueRTS vs traditional rule | pydata__xarray | 37 | 18.0% | 19.7% | 8 / 0 / 29 |
| B1b e2e ValueRTS vs traditional rule | pylint-dev__pylint | 21 | 223.2% | 100.0% | 0 / 0 / 21 |
| B1b e2e ValueRTS vs traditional rule | pytest-dev__pytest | 7 | 100.3% | 100.0% | 0 / 0 / 7 |
| B1b e2e ValueRTS vs traditional rule | sphinx-doc__sphinx | 85 | 58.1% | 95.9% | 26 / 0 / 59 |
| B1b e2e ValueRTS vs traditional rule | sympy__sympy | 15 | 5.3% | 14.2% | 6 / 0 / 9 |
| B3 share ValueRTS vs testmon | mwaskom__seaborn | 15 | 4.3% | 4.2% | 5 / 8 / 2 |
| B3 share ValueRTS vs testmon | pydata__xarray | 65 | 12.3% | 54.7% | 22 / 34 / 9 |
| B3 share ValueRTS vs testmon | pylint-dev__pylint | 15 | 100.0% | 62.8% | 0 / 0 / 15 |
| B3 share ValueRTS vs testmon | pytest-dev__pytest | 5 | 34.2% | 21.2% | 0 / 0 / 5 |
| B3 share ValueRTS vs testmon | sphinx-doc__sphinx | 82 | 31.0% | 46.0% | 70 / 0 / 12 |
| B3 share ValueRTS vs testmon | sympy__sympy | 107 | 2.9% | 1.0% | 13 / 0 / 94 |
| B3 share ValueRTS vs NameRTS | mwaskom__seaborn | 15 | 4.3% | 4.4% | 11 / 2 / 2 |
| B3 share ValueRTS vs NameRTS | pydata__xarray | 74 | 28.7% | 62.4% | 57 / 3 / 14 |
| B3 share ValueRTS vs NameRTS | pylint-dev__pylint | 18 | 100.0% | 90.3% | 1 / 0 / 17 |
| B3 share ValueRTS vs NameRTS | sphinx-doc__sphinx | 84 | 31.2% | 68.5% | 59 / 0 / 25 |
| B3 share ValueRTS vs NameRTS | sympy__sympy | 123 | 3.5% | 53.4% | 67 / 19 / 37 |
| B3 share ValueRTS vs EkstaP | mwaskom__seaborn | 15 | 4.3% | 99.2% | 12 / 3 / 0 |
| B3 share ValueRTS vs EkstaP | pydata__xarray | 74 | 28.7% | 100.0% | 57 / 17 / 0 |
| B3 share ValueRTS vs EkstaP | pylint-dev__pylint | 18 | 100.0% | 100.0% | 3 / 13 / 2 |
| B3 share ValueRTS vs EkstaP | pytest-dev__pytest | 8 | 67.1% | 80.5% | 4 / 0 / 4 |
| B3 share ValueRTS vs EkstaP | sphinx-doc__sphinx | 84 | 31.2% | 100.0% | 75 / 8 / 1 |
| B3 share ValueRTS vs EkstaP | sympy__sympy | 123 | 3.5% | 100.0% | 90 / 31 / 2 |
| B3 share ValueRTS vs traditional rule | mwaskom__seaborn | 15 | 4.3% | 100.0% | 6 / 9 / 0 |
| B3 share ValueRTS vs traditional rule | pydata__xarray | 74 | 28.7% | 100.0% | 28 / 46 / 0 |
| B3 share ValueRTS vs traditional rule | pylint-dev__pylint | 18 | 100.0% | 100.0% | 0 / 18 / 0 |
| B3 share ValueRTS vs traditional rule | pytest-dev__pytest | 8 | 67.1% | 100.0% | 1 / 5 / 2 |
| B3 share ValueRTS vs traditional rule | sphinx-doc__sphinx | 84 | 31.2% | 100.0% | 39 / 41 / 4 |
| B3 share ValueRTS vs traditional rule | sympy__sympy | 123 | 3.5% | 100.0% | 49 / 31 / 43 |
| B3 e2e ValueRTS vs testmon | mwaskom__seaborn | 15 | 6.8% | 5.4% | 8 / 0 / 7 |
| B3 e2e ValueRTS vs testmon | pydata__xarray | 65 | 23.9% | 60.6% | 49 / 0 / 16 |
| B3 e2e ValueRTS vs testmon | pylint-dev__pylint | 15 | 206.2% | 67.3% | 0 / 0 / 15 |
| B3 e2e ValueRTS vs testmon | pytest-dev__pytest | 5 | 35.0% | 23.2% | 1 / 0 / 4 |
| B3 e2e ValueRTS vs testmon | sphinx-doc__sphinx | 82 | 50.2% | 51.2% | 55 / 0 / 27 |
| B3 e2e ValueRTS vs testmon | sympy__sympy | 107 | 7.8% | 3.7% | 62 / 0 / 45 |
| B3 e2e ValueRTS vs NameRTS | mwaskom__seaborn | 15 | 6.8% | 5.0% | 11 / 0 / 4 |
| B3 e2e ValueRTS vs NameRTS | pydata__xarray | 74 | 50.2% | 66.1% | 58 / 0 / 16 |
| B3 e2e ValueRTS vs NameRTS | pylint-dev__pylint | 18 | 219.8% | 98.4% | 2 / 0 / 16 |
| B3 e2e ValueRTS vs NameRTS | sphinx-doc__sphinx | 84 | 50.3% | 76.3% | 54 / 0 / 30 |
| B3 e2e ValueRTS vs NameRTS | sympy__sympy | 123 | 12.4% | 61.1% | 93 / 0 / 30 |
| B3 e2e ValueRTS vs EkstaP | mwaskom__seaborn | 15 | 6.8% | 99.7% | 13 / 0 / 2 |
| B3 e2e ValueRTS vs EkstaP | pydata__xarray | 74 | 50.2% | 102.3% | 66 / 0 / 8 |
| B3 e2e ValueRTS vs EkstaP | pylint-dev__pylint | 18 | 219.8% | 106.8% | 4 / 0 / 14 |
| B3 e2e ValueRTS vs EkstaP | pytest-dev__pytest | 8 | 67.7% | 81.3% | 4 / 0 / 4 |
| B3 e2e ValueRTS vs EkstaP | sphinx-doc__sphinx | 84 | 50.3% | 103.4% | 69 / 0 / 15 |
| B3 e2e ValueRTS vs EkstaP | sympy__sympy | 123 | 12.4% | 100.7% | 100 / 0 / 23 |
| B3 e2e ValueRTS vs traditional rule | mwaskom__seaborn | 15 | 6.8% | 100.0% | 6 / 0 / 9 |
| B3 e2e ValueRTS vs traditional rule | pydata__xarray | 74 | 50.2% | 100.0% | 25 / 0 / 49 |
| B3 e2e ValueRTS vs traditional rule | pylint-dev__pylint | 18 | 219.8% | 100.0% | 0 / 0 / 18 |
| B3 e2e ValueRTS vs traditional rule | pytest-dev__pytest | 8 | 67.7% | 100.0% | 1 / 0 / 7 |
| B3 e2e ValueRTS vs traditional rule | sphinx-doc__sphinx | 84 | 50.3% | 100.0% | 28 / 0 / 56 |
| B3 e2e ValueRTS vs traditional rule | sympy__sympy | 123 | 12.4% | 100.0% | 46 / 0 / 77 |
| held-out share ValueRTS vs testmon | boto3 | 50 | 0.0% | 93.2% | 48 / 1 / 1 |
| held-out share ValueRTS vs testmon | fsspec | 50 | 5.7% | 0.1% | 4 / 0 / 46 |
| held-out share ValueRTS vs testmon | networkx | 50 | 0.0% | 0.0% | 15 / 34 / 1 |
| held-out share ValueRTS vs testmon | packaging | 50 | 7.2% | 9.3% | 13 / 17 / 20 |
| held-out share ValueRTS vs testmon | s3transfer | 50 | 6.6% | 0.1% | 14 / 13 / 23 |
| held-out share ValueRTS vs testmon | urllib3 | 50 | 0.9% | 26.3% | 22 / 24 / 4 |
| held-out share ValueRTS vs NameRTS | boto3 | 50 | 0.0% | 0.0% | 0 / 49 / 1 |
| held-out share ValueRTS vs NameRTS | fsspec | 50 | 5.7% | 14.5% | 18 / 0 / 32 |
| held-out share ValueRTS vs NameRTS | networkx | 50 | 0.0% | 0.0% | 3 / 32 / 15 |
| held-out share ValueRTS vs NameRTS | packaging | 50 | 7.2% | 15.0% | 39 / 11 / 0 |
| held-out share ValueRTS vs NameRTS | s3transfer | 50 | 6.6% | 0.0% | 11 / 13 / 26 |
| held-out share ValueRTS vs NameRTS | urllib3 | 50 | 0.9% | 26.0% | 28 / 13 / 9 |
| held-out share ValueRTS vs EkstaP | boto3 | 50 | 0.0% | 100.0% | 48 / 2 / 0 |
| held-out share ValueRTS vs EkstaP | fsspec | 50 | 5.7% | 98.1% | 42 / 0 / 8 |
| held-out share ValueRTS vs EkstaP | networkx | 50 | 0.0% | 0.0% | 12 / 26 / 12 |
| held-out share ValueRTS vs EkstaP | packaging | 50 | 7.2% | 100.0% | 45 / 5 / 0 |
| held-out share ValueRTS vs EkstaP | s3transfer | 50 | 6.6% | 100.0% | 42 / 8 / 0 |
| held-out share ValueRTS vs EkstaP | urllib3 | 49 | 0.7% | 100.0% | 41 / 6 / 2 |
| held-out share ValueRTS vs traditional rule | boto3 | 50 | 0.0% | 100.0% | 48 / 2 / 0 |
| held-out share ValueRTS vs traditional rule | fsspec | 50 | 5.7% | 6.2% | 13 / 35 / 2 |
| held-out share ValueRTS vs traditional rule | networkx | 50 | 0.0% | 0.0% | 19 / 31 / 0 |
| held-out share ValueRTS vs traditional rule | packaging | 50 | 7.2% | 63.0% | 25 / 21 / 4 |
| held-out share ValueRTS vs traditional rule | s3transfer | 50 | 6.6% | 100.0% | 39 / 10 / 1 |
| held-out share ValueRTS vs traditional rule | urllib3 | 50 | 0.9% | 54.8% | 20 / 28 / 2 |
| held-out e2e ValueRTS vs testmon | boto3 | 50 | 0.3% | 93.4% | 49 / 0 / 1 |
| held-out e2e ValueRTS vs testmon | fsspec | 50 | 6.7% | 3.4% | 5 / 0 / 45 |
| held-out e2e ValueRTS vs testmon | networkx | 50 | 0.9% | 3.0% | 40 / 0 / 10 |
| held-out e2e ValueRTS vs testmon | packaging | 50 | 29.6% | 164.2% | 44 / 0 / 6 |
| held-out e2e ValueRTS vs testmon | s3transfer | 50 | 12.5% | 1.8% | 22 / 0 / 28 |
| held-out e2e ValueRTS vs testmon | urllib3 | 50 | 4.3% | 31.8% | 47 / 0 / 3 |
| held-out e2e ValueRTS vs NameRTS | boto3 | 50 | 0.3% | 0.2% | 5 / 0 / 45 |
| held-out e2e ValueRTS vs NameRTS | fsspec | 50 | 6.7% | 20.3% | 21 / 0 / 29 |
| held-out e2e ValueRTS vs NameRTS | networkx | 50 | 0.9% | 5.4% | 41 / 0 / 9 |
| held-out e2e ValueRTS vs NameRTS | packaging | 50 | 29.6% | 39.3% | 30 / 0 / 20 |
| held-out e2e ValueRTS vs NameRTS | s3transfer | 50 | 12.5% | 3.5% | 17 / 0 / 33 |
| held-out e2e ValueRTS vs NameRTS | urllib3 | 50 | 4.3% | 34.0% | 46 / 0 / 4 |
| held-out e2e ValueRTS vs EkstaP | boto3 | 50 | 0.3% | 100.2% | 50 / 0 / 0 |
| held-out e2e ValueRTS vs EkstaP | fsspec | 50 | 6.7% | 101.7% | 42 / 0 / 8 |
| held-out e2e ValueRTS vs EkstaP | networkx | 50 | 0.9% | 4.2% | 43 / 0 / 7 |
| held-out e2e ValueRTS vs EkstaP | packaging | 50 | 29.6% | 118.2% | 44 / 0 / 6 |
| held-out e2e ValueRTS vs EkstaP | s3transfer | 50 | 12.5% | 102.8% | 47 / 0 / 3 |
| held-out e2e ValueRTS vs EkstaP | urllib3 | 49 | 4.3% | 105.8% | 48 / 0 / 1 |
| held-out e2e ValueRTS vs traditional rule | boto3 | 50 | 0.3% | 100.0% | 48 / 0 / 2 |
| held-out e2e ValueRTS vs traditional rule | fsspec | 50 | 6.7% | 6.2% | 13 / 0 / 37 |
| held-out e2e ValueRTS vs traditional rule | networkx | 50 | 0.9% | 0.0% | 11 / 0 / 39 |
| held-out e2e ValueRTS vs traditional rule | packaging | 50 | 29.6% | 63.0% | 22 / 0 / 28 |
| held-out e2e ValueRTS vs traditional rule | s3transfer | 50 | 12.5% | 100.0% | 39 / 0 / 11 |
| held-out e2e ValueRTS vs traditional rule | urllib3 | 50 | 4.3% | 54.8% | 20 / 0 / 30 |

## A4. Sensitivity (its own Holm family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| B1 order-dependent tests excluded, safety, ValueRTS vs testmon | 116 | 108 / 8 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 108 (93.1%; 87.0–96.5%) | +6.9 pp [+1.0, +14.9] pp ¹ | 0.0078 | 0.2031 |
| B3 order-dependent tests excluded, safety, ValueRTS vs testmon | 322 | 255 / 43 / 9 / 15 | 298 (92.5%; 89.1–94.9%) | 264 (82.0%; 77.4–85.8%) | +10.6 pp [+5.6, +15.9] pp | <0.0001 | <0.0001 |
| B3 without session-level cases, safety, ValueRTS vs testmon | 289 | 222 / 43 / 9 / 15 | 265 (91.7%; 87.9–94.4%) | 231 (79.9%; 74.9–84.1%) | +11.8 pp [+6.2, +17.6] pp | <0.0001 | <0.0001 |
| B1 order-dependent tests excluded, safety, ValueRTS vs NameRTS | 115 | 97 / 18 / 0 / 0 | 115 (100.0%; 96.8–100.0%) | 97 (84.3%; 76.6–89.9%) | +15.7 pp [+5.8, +30.4] pp ¹ | <0.0001 | 0.0003 |
| B3 order-dependent tests excluded, safety, ValueRTS vs NameRTS | 314 | 239 / 51 / 15 / 9 | 290 (92.4%; 88.9–94.8%) | 254 (80.9%; 76.2–84.9%) | +11.5 pp [+6.1, +17.0] pp | <0.0001 | 0.0004 |
| B3 without session-level cases, safety, ValueRTS vs NameRTS | 284 | 219 / 41 / 15 / 9 | 260 (91.5%; 87.7–94.3%) | 234 (82.4%; 77.5–86.4%) | +9.2 pp [+3.5, +15.2] pp | 0.0007 | 0.0206 |
| B1 order-dependent tests excluded, safety, ValueRTS vs EkstaP | 116 | 109 / 7 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 109 (94.0%; 88.1–97.0%) | +6.0 pp [+0.0, +21.2] pp ¹ | 0.0156 | 0.3438 |
| B3 order-dependent tests excluded, safety, ValueRTS vs EkstaP | 322 | 293 / 5 / 24 / 0 | 298 (92.5%; 89.1–94.9%) | 317 (98.4%; 96.4–99.3%) | -5.9 pp [-9.9, -2.2] pp | 0.0005 | 0.0177 |
| B3 without session-level cases, safety, ValueRTS vs EkstaP | 289 | 260 / 5 / 24 / 0 | 265 (91.7%; 87.9–94.4%) | 284 (98.3%; 96.0–99.3%) | -6.6 pp [-11.0, -2.5] pp | 0.0005 | 0.0177 |
| B1 order-dependent tests excluded, safety, ValueRTS vs traditional rule | 116 | 116 / 0 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 116 (100.0%; 96.8–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| B3 order-dependent tests excluded, safety, ValueRTS vs traditional rule | 322 | 291 / 7 / 11 / 13 | 298 (92.5%; 89.1–94.9%) | 302 (93.8%; 90.6–95.9%) | -1.2 pp [-4.4, +1.8] pp | 0.4807 | 1.0000 |
| B3 without session-level cases, safety, ValueRTS vs traditional rule | 289 | 258 / 7 / 11 / 13 | 265 (91.7%; 87.9–94.4%) | 269 (93.1%; 89.5–95.5%) | -1.4 pp [-4.9, +1.9] pp | 0.4807 | 1.0000 |

| Comparison | n | ValueRTS median / mean | other median / mean | median difference (95% bootstrap) | VR lower / equal / higher | Wilcoxon p (method) | rank-biserial | Holm p |
|---|---|---|---|---|---|---|---|---|
| B1 breaking pairs only, share, ValueRTS vs testmon | 116 | 47.4% / 51.1% | 32.2% / 43.3% | +1.0 pp [-0.2, +4.3] pp ¹ | 40 / 7 / 69 | 0.0197 (approx) | 0.2574 | 0.3936 |
| B1 per-project medians, share, ValueRTS vs testmon | 12 projects | – | – | – | 8 / 0 / 4 | 0.1099 (exact) | -0.5385 | 1.0000 |
| held-out per-project medians, share, ValueRTS vs testmon | 6 projects | – | – | – | 4 / 0 / 2 | 0.5625 (exact) | -0.3333 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs testmon | 116 | 69.9% / 66.3% | 35.6% / 47.7% | +7.2 pp [-1.8, +24.9] pp ¹ | 38 / 0 / 78 | <0.0001 (approx) | 0.5075 | <0.0001 |
| B1 per-project medians, e2e, ValueRTS vs testmon | 12 projects | – | – | – | 6 / 0 / 6 | 0.9097 (exact) | -0.0513 | 1.0000 |
| held-out per-project medians, e2e, ValueRTS vs testmon | 6 projects | – | – | – | 4 / 0 / 2 | 0.3125 (exact) | -0.5238 | 1.0000 |
| B3 without session-level cases, share, ValueRTS vs testmon | 289 | 22.2% / 39.5% | 24.9% / 37.2% | +0.0 pp [+0.0, +0.3] pp | 110 / 42 / 137 | 0.1963 (approx) | 0.0948 | 1.0000 |
| held-out without release merges, share, ValueRTS vs testmon | 230 | 5.5% / 13.6% | 0.7% / 15.0% | +0.0 pp [+0.0, +5.5] pp ¹ | 66 / 89 / 75 | 0.7654 (approx) | 0.029 | 1.0000 |
| held-out without fsspec, share, ValueRTS vs testmon | 250 | 0.0% / 11.0% | 8.4% / 30.9% | +0.0 pp [-93.0, +0.0] pp ¹ | 112 / 89 / 49 | <0.0001 (approx) | -0.5961 | <0.0001 |
| held-out without release merges and fsspec, share, ValueRTS vs testmon | 180 | 0.1% / 13.8% | 2.7% / 17.1% | +0.0 pp [+0.0, +0.0] pp ¹ | 62 / 89 / 29 | <0.0001 (approx) | -0.4704 | 0.0034 |
| B3 without session-level cases, e2e, ValueRTS vs testmon | 289 | 27.6% / 49.9% | 32.1% / 42.6% | -1.5 pp [-1.7, -0.9] pp | 175 / 0 / 114 | 0.8998 (approx) | -0.0085 | 1.0000 |
| held-out without release merges, e2e, ValueRTS vs testmon | 230 | 6.7% / 29.4% | 9.4% / 54.7% | -2.1 pp [-16.8, +3.2] pp ¹ | 157 / 0 / 73 | <0.0001 (approx) | -0.4021 | <0.0001 |
| held-out without fsspec, e2e, ValueRTS vs testmon | 250 | 3.9% / 25.2% | 26.2% / 66.8% | -6.2 pp [-93.1, -1.5] pp ¹ | 202 / 0 / 48 | <0.0001 (approx) | -0.6623 | <0.0001 |
| held-out without release merges and fsspec, e2e, ValueRTS vs testmon | 180 | 6.8% / 32.6% | 17.8% / 66.8% | -4.0 pp [-37.7, -1.5] pp ¹ | 152 / 0 / 28 | <0.0001 (approx) | -0.6879 | <0.0001 |
| B1 breaking pairs only, share, ValueRTS vs NameRTS | 115 | 47.3% / 50.7% | 77.8% / 60.0% | +0.0 pp [-8.6, +0.9] pp ¹ | 56 / 10 / 49 | 0.0140 (approx) | -0.2764 | 0.3210 |
| B1 per-project medians, share, ValueRTS vs NameRTS | 12 projects | – | – | – | 9 / 0 / 3 | 0.0161 (exact) | -0.7692 | 0.3438 |
| held-out per-project medians, share, ValueRTS vs NameRTS | 6 projects | – | – | – | 3 / 2 / 1 | 0.2500 (exact) | -0.8 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs NameRTS | 115 | 67.9% / 66.0% | 84.0% / 64.9% | -0.2 pp [-6.6, +6.1] pp ¹ | 62 / 0 / 53 | 0.7567 (approx) | -0.0333 | 1.0000 |
| B1 per-project medians, e2e, ValueRTS vs NameRTS | 12 projects | – | – | – | 9 / 0 / 3 | 0.0771 (exact) | -0.5897 | 1.0000 |
| held-out per-project medians, e2e, ValueRTS vs NameRTS | 6 projects | – | – | – | 4 / 0 / 2 | 0.2188 (exact) | -0.619 | 1.0000 |
| B3 without session-level cases, share, ValueRTS vs NameRTS | 284 | 21.8% / 39.2% | 65.2% / 56.9% | -12.0 pp [-17.1, -4.5] pp | 195 / 17 / 72 | <0.0001 (approx) | -0.5906 | <0.0001 |
| held-out without release merges, share, ValueRTS vs NameRTS | 230 | 5.5% / 13.6% | 0.7% / 18.2% | +0.0 pp [-1.1, +0.0] pp ¹ | 98 / 70 / 62 | <0.0001 (approx) | -0.3874 | 0.0008 |
| held-out without fsspec, share, ValueRTS vs NameRTS | 250 | 0.0% / 11.0% | 0.0% / 14.0% | +0.0 pp [-0.7, +0.0] pp ¹ | 81 / 118 / 51 | 0.0012 (approx) | -0.3257 | 0.0315 |
| held-out without release merges and fsspec, share, ValueRTS vs NameRTS | 180 | 0.1% / 13.8% | 0.1% / 18.9% | +0.0 pp [-3.1, +0.0] pp ¹ | 80 / 70 / 30 | <0.0001 (approx) | -0.5946 | <0.0001 |
| B3 without session-level cases, e2e, ValueRTS vs NameRTS | 284 | 27.0% / 49.7% | 71.1% / 62.9% | -12.0 pp [-19.6, -6.9] pp | 213 / 0 / 71 | <0.0001 (approx) | -0.5034 | <0.0001 |
| held-out without release merges, e2e, ValueRTS vs NameRTS | 230 | 6.7% / 29.4% | 20.6% / 27.5% | -3.5 pp [-7.5, +0.1] pp ¹ | 155 / 0 / 75 | <0.0001 (approx) | -0.3899 | <0.0001 |
| held-out without fsspec, e2e, ValueRTS vs NameRTS | 250 | 3.9% / 25.2% | 6.8% / 21.9% | -1.9 pp [-6.5, +0.1] pp ¹ | 139 / 0 / 111 | 0.0005 (approx) | -0.2526 | 0.0177 |
| held-out without release merges and fsspec, e2e, ValueRTS vs NameRTS | 180 | 6.8% / 32.6% | 21.3% / 29.4% | -4.3 pp [-10.1, -2.8] pp ¹ | 134 / 0 / 46 | <0.0001 (approx) | -0.464 | <0.0001 |
| B1 breaking pairs only, share, ValueRTS vs EkstaP | 116 | 47.4% / 51.1% | 100.0% / 92.8% | -32.5 pp [-70.9, -6.0] pp ¹ | 86 / 21 / 9 | <0.0001 (approx) | -0.9053 | <0.0001 |
| B1 per-project medians, share, ValueRTS vs EkstaP | 12 projects | – | – | – | 11 / 0 / 1 | 0.0010 (exact) | -0.9744 | 0.0283 |
| held-out per-project medians, share, ValueRTS vs EkstaP | 6 projects | – | – | – | 5 / 1 / 0 | 0.0625 (exact) | -1.0 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs EkstaP | 116 | 69.9% / 66.3% | 101.2% / 94.7% | -26.8 pp [-60.2, -0.1] pp ¹ | 81 / 0 / 35 | <0.0001 (approx) | -0.5526 | <0.0001 |
| B1 per-project medians, e2e, ValueRTS vs EkstaP | 12 projects | – | – | – | 11 / 0 / 1 | 0.0122 (exact) | -0.7949 | 0.2930 |
| held-out per-project medians, e2e, ValueRTS vs EkstaP | 6 projects | – | – | – | 6 / 0 / 0 | 0.0312 (exact) | -1.0 | 0.5711 |
| B3 without session-level cases, share, ValueRTS vs EkstaP | 289 | 22.2% / 39.5% | 100.0% / 94.3% | -72.5 pp [-85.4, -51.7] pp | 239 / 43 / 7 | <0.0001 (approx) | -0.9607 | <0.0001 |
| held-out without release merges, share, ValueRTS vs EkstaP | 229 | 5.5% / 13.4% | 98.3% / 66.4% | -74.8 pp [-87.8, +0.0] pp ¹ | 160 / 47 / 22 | <0.0001 (approx) | -0.9347 | <0.0001 |
| held-out without fsspec, share, ValueRTS vs EkstaP | 249 | 0.0% / 10.8% | 100.0% / 73.0% | -90.5 pp [-100.0, +0.0] pp ¹ | 188 / 47 / 14 | <0.0001 (approx) | -0.9672 | <0.0001 |
| held-out without release merges and fsspec, share, ValueRTS vs EkstaP | 179 | 0.1% / 13.5% | 100.0% / 62.4% | -49.4 pp [-87.2, +0.0] pp ¹ | 118 / 47 / 14 | <0.0001 (approx) | -0.9339 | <0.0001 |
| B3 without session-level cases, e2e, ValueRTS vs EkstaP | 289 | 27.6% / 49.9% | 101.9% / 96.6% | -68.1 pp [-80.2, -46.2] pp | 241 / 0 / 48 | <0.0001 (approx) | -0.7714 | <0.0001 |
| held-out without release merges, e2e, ValueRTS vs EkstaP | 229 | 6.7% / 29.3% | 102.0% / 73.4% | -56.2 pp [-79.3, -3.5] pp ¹ | 204 / 0 / 25 | <0.0001 (approx) | -0.882 | <0.0001 |
| held-out without fsspec, e2e, ValueRTS vs EkstaP | 249 | 3.9% / 25.1% | 102.2% / 79.0% | -87.4 pp [-99.9, -3.8] pp ¹ | 232 / 0 / 17 | <0.0001 (approx) | -0.9255 | <0.0001 |
| held-out without release merges and fsspec, e2e, ValueRTS vs EkstaP | 179 | 6.7% / 32.5% | 102.9% / 70.4% | -44.5 pp [-75.0, -3.4] pp ¹ | 162 / 0 / 17 | <0.0001 (approx) | -0.8675 | <0.0001 |
| B1 breaking pairs only, share, ValueRTS vs traditional rule | 116 | 47.4% / 51.1% | 100.0% / 88.2% | -22.1 pp [-49.3, -1.4] pp ¹ | 79 / 34 / 3 | <0.0001 (approx) | -0.9941 | <0.0001 |
| B1 per-project medians, share, ValueRTS vs traditional rule | 12 projects | – | – | – | 12 / 0 / 0 | 0.0005 (exact) | -1.0 | 0.0166 |
| held-out per-project medians, share, ValueRTS vs traditional rule | 6 projects | – | – | – | 6 / 0 / 0 | 0.0312 (exact) | -1.0 | 0.5711 |
| B1 breaking pairs only, e2e, ValueRTS vs traditional rule | 116 | 69.9% / 66.3% | 100.0% / 88.2% | -5.3 pp [-28.1, +0.6] pp ¹ | 63 / 0 / 53 | <0.0001 (approx) | -0.44 | 0.0014 |
| B1 per-project medians, e2e, ValueRTS vs traditional rule | 12 projects | – | – | – | 11 / 0 / 1 | 0.0010 (exact) | -0.9744 | 0.0283 |
| held-out per-project medians, e2e, ValueRTS vs traditional rule | 6 projects | – | – | – | 4 / 0 / 2 | 0.1562 (exact) | -0.7143 | 1.0000 |
| B3 without session-level cases, share, ValueRTS vs traditional rule | 289 | 22.2% / 39.5% | 100.0% / 65.9% | +0.0 pp [-0.0, +0.0] pp | 123 / 119 / 47 | <0.0001 (approx) | -0.8236 | <0.0001 |
| held-out without release merges, share, ValueRTS vs traditional rule | 230 | 5.5% / 13.6% | 10.2% / 42.6% | +0.0 pp [-3.8, +0.0] pp ¹ | 94 / 127 / 9 | <0.0001 (approx) | -0.964 | <0.0001 |
| held-out without fsspec, share, ValueRTS vs traditional rule | 250 | 0.0% / 11.0% | 100.0% / 60.6% | -48.5 pp [-100.0, +0.0] pp ¹ | 151 / 92 / 7 | <0.0001 (approx) | -0.9899 | <0.0001 |
| held-out without release merges and fsspec, share, ValueRTS vs traditional rule | 180 | 0.1% / 13.8% | 17.5% / 45.2% | +0.0 pp [-15.1, +0.0] pp ¹ | 81 / 92 / 7 | <0.0001 (approx) | -0.9676 | <0.0001 |
| B3 without session-level cases, e2e, ValueRTS vs traditional rule | 289 | 27.6% / 49.9% | 100.0% / 65.9% | +0.5 pp [+0.1, +0.7] pp | 106 / 0 / 183 | 0.0662 (approx) | -0.1247 | 1.0000 |
| held-out without release merges, e2e, ValueRTS vs traditional rule | 230 | 6.7% / 29.4% | 10.2% / 42.6% | +0.4 pp [+0.0, +0.7] pp ¹ | 83 / 0 / 147 | 0.0301 (approx) | -0.165 | 0.5711 |
| held-out without fsspec, e2e, ValueRTS vs traditional rule | 250 | 3.9% / 25.2% | 100.0% / 60.6% | -31.6 pp [-99.7, +0.6] pp ¹ | 140 / 0 / 110 | <0.0001 (approx) | -0.5939 | <0.0001 |
| held-out without release merges and fsspec, e2e, ValueRTS vs traditional rule | 180 | 6.8% / 32.6% | 17.4% / 45.2% | +0.3 pp [-10.5, +0.8] pp ¹ | 70 / 0 / 110 | 0.0084 (approx) | -0.2266 | 0.2091 |

## Exploratory (no tests)

B3 without the cases where at least 90% of the universe's tests fail (33 left out, 289 kept): complete (visible rule) ValueRTS 265 of 289; testmon 231 of 289; NameRTS 234 of 284; EkstaP 284 of 289; traditional rule 269 of 289; median share of test time ValueRTS 22.2%; testmon 24.9%; NameRTS 65.2%; EkstaP 100.0%; traditional rule 100.0%.

## Every tool, descriptive

| Bench | Tool | complete (visible) | share median / mean | e2e median / mean |
|---|---|---|---|---|
| B1 | ValueRTS | 605 of 608 | 15.0% / 34.0% (n 608) | 35.4% / 47.3% (n 608) |
| B1 | testmon | 596 of 608 | 20.1% / 39.5% (n 608) | 23.6% / 44.4% (n 608) |
| B1 | NameRTS | 585 of 606 | 37.4% / 44.4% (n 606) | 39.3% / 48.6% (n 606) |
| B1 | EkstaP | 601 of 608 | 100.0% / 84.1% (n 608) | 100.6% / 86.0% (n 608) |
| B1 | traditional rule | 608 of 608 | 100.0% / 74.1% (n 608) | 100.0% / 74.1% (n 608) |
| B1b | ValueRTS | 177 of 177 | 29.9% / 44.8% (n 174) | 47.9% / 65.6% (n 174) |
| B1b | testmon | 172 of 175 | 38.5% / 46.9% (n 173) | 44.1% / 52.7% (n 173) |
| B1b | NameRTS | 126 of 135 | 47.8% / 49.4% (n 133) | 65.1% / 54.2% (n 81) |
| B1b | EkstaP | 172 of 176 | 100.0% / 93.5% (n 174) | 101.8% / 94.7% (n 88) |
| B1b | traditional rule | 177 of 177 | 95.2% / 61.8% (n 174) | 95.2% / 61.8% (n 174) |
| B3 | ValueRTS | 298 of 322 | 27.5% / 45.2% (n 322) | 34.2% / 56.1% (n 322) |
| B3 | testmon | 264 of 322 | 24.9% / 37.2% (n 289) | 32.1% / 42.6% (n 289) |
| B3 | NameRTS | 253 of 314 | 61.1% / 55.9% (n 314) | 68.6% / 62.0% (n 314) |
| B3 | EkstaP | 317 of 322 | 100.0% / 94.7% (n 322) | 101.8% / 97.0% (n 322) |
| B3 | traditional rule | 302 of 322 | 100.0% / 68.9% (n 322) | 100.0% / 68.9% (n 322) |
| held-out | ValueRTS | – | 1.4% / 11.4% (n 300) | 6.2% / 24.0% (n 300) |
| held-out | testmon | – | 3.8% / 27.0% (n 300) | 17.8% / 57.6% (n 300) |
| held-out | NameRTS | – | 0.0% / 14.3% (n 300) | 6.8% / 21.7% (n 300) |
| held-out | EkstaP | – | 100.0% / 74.3% (n 299) | 101.8% / 79.8% (n 299) |
| held-out | traditional rule | – | 100.0% / 56.0% (n 300) | 100.0% / 56.0% (n 300) |

<!-- exploratory follow-ups -->
## Exploratory follow-ups (user, 2026-12-17; outside every Holm family, raw p only)

Written 2026-12-17T15:24:27Z by `research/v2/stats_explore.py` from stored data only.

### X1. End-to-end share on B1: ValueRTS (cold, incl. base) against testmon

n = 608 pairs (scenario S), projects: dask, datasette, loguru, pvlib, pygments, pylint, seaborn, sphinx, sqlalchemy, sqlglot, sympy, xarray; none excluded (a pair counts where both tools have an end-to-end figure). Recording time (ValueRTS's map, testmon's database) is in neither figure: END_TO_END.md leaves every tool's set-up at P out.

| Project | n | provisional rows | ValueRTS selection time from | map | testmon selection time from |
|---|---|---|---|---|---|
| dask | 50 | 8 | the row's own cold call (its B1 run on v2.5.1) | v2.5.1 (the row's own run) 50 | the row's own testmon selection call (its B1 run on v2.5.1) |
| datasette | 52 | 0 | TOOL_COST main-slice run (one pair, applied to every pair) | v2.5.1 (recorded in the redo) 27; v2.5 redo map (same recorder), selected by v2.5.1 25 | the stored row's testmon selection call (B1's own run) |
| loguru | 50 | 0 | gap run (main slice, second quiet window; median of its 3 measured pairs, applied to every pair) | v2.5 redo map (same recorder), selected by v2.5.1 50 | the stored row's testmon selection call (B1's own run) |
| pvlib | 50 | 0 | gap run (main slice, second quiet window; median of its 3 measured pairs, applied to every pair) | v2.5 redo map (same recorder), selected by v2.5.1 50 | the stored row's testmon selection call (B1's own run) |
| pygments | 52 | 0 | gap run (main slice, second quiet window; median of its 3 measured pairs, applied to every pair) | v2.5 redo map (same recorder), selected by v2.5.1 52 | the stored row's testmon selection call (B1's own run) |
| pylint | 50 | 0 | gap run (main slice, second quiet window; median of its 3 measured pairs, applied to every pair) | v2.5 redo map (same recorder), selected by v2.5.1 50 | the stored row's testmon selection call (B1's own run) |
| seaborn | 50 | 0 | gap run (main slice, second quiet window; median of its 3 measured pairs, applied to every pair) | v2.5.1 (recorded in the redo) 50 | the stored row's testmon selection call (B1's own run) |
| sphinx | 50 | 28 | the row's own cold call (its B1 run on v2.5.1) | v2.5.1 (the row's own run) 50 | the row's own testmon selection call (its B1 run on v2.5.1) |
| sqlalchemy | 52 | 52 | the row's own cold call (its B1 run on v2.5.1) | v2.5.1 (the row's own run) 52 | the row's own testmon selection call (its B1 run on v2.5.1) |
| sqlglot | 52 | 0 | TOOL_COST main-slice run (one pair, applied to every pair) | v2.5 redo map (same recorder), selected by v2.5.1 52 | the stored row's testmon selection call (B1's own run) |
| sympy | 50 | 2 | TOOL_COST main-slice run (one pair, applied to every pair); the redo row's own cold call (valuerts_only redo) | v2.5.1 (recorded in the redo) 50 | the stored row's testmon selection call (B1's own run) |
| xarray | 50 | 50 | the row's own cold call (its B1 run on v2.5.1) | v2.5.1 (the row's own run) 50 | the row's own testmon selection call (its B1 run on v2.5.1) |

Datasette's slow runs (TMPDIR on the ext4 disk, not tmpfs as in B1): the gap run's datasette entries marked not used (3: B1/datasette/95dc7f90701e@20261211-tmp-on-disk, B1/datasette/a8e13cc489b4@20261211-tmp-on-disk, B1/datasette/c435a8003069@20261211-tmp-on-disk) are left out of every number by end_to_end.py, so they are not in this figure. Datasette's ValueRTS selection time here comes from the TOOL_COST main-slice run (a selection call only, no test run, so TMPDIR does not enter it); its test times are B1's own plain run (tmpfs).

Projects without a v2.5.1 map when their pairs were selected (selected by v2.5.1 on the pair's v2.5 redo map, same recorder): pvlib, pygments, loguru, sqlglot (all pairs), pylint (43 of 50), datasette (25 of 52) (results/b1/MAP_SOURCE_V251.md); here datasette, loguru, pvlib, pygments, pylint, sqlglot. Projects whose ValueRTS selection time is substituted (gap run or TOOL_COST, main slice, because the redo's own time was taken on the side slice): datasette, loguru, pvlib, pygments, pylint, seaborn, sqlglot, sympy.

| Set | n | ValueRTS median | testmon median | median difference | VR lower / higher | Wilcoxon p (raw) | rank-biserial |
|---|---|---|---|---|---|---|---|
| all B1 pairs | 608 | 35.4% | 23.6% | +2.4 pp | 261 / 347 | 0.0003 | 0.1689 |
| dask | 50 | 26.7% | 21.6% | +6.6 pp | 11 / 39 | 0.0031 | 0.4729 |
| datasette | 52 | 64.2% | 100.6% | -37.2 pp | 48 / 4 | <0.0001 | -0.9463 |
| loguru | 50 | 16.5% | 83.0% | -1.3 pp | 29 / 21 | 0.0840 | -0.2816 |
| pvlib | 50 | 2.3% | 5.7% | -2.1 pp | 46 / 4 | <0.0001 | -0.8008 |
| pygments | 52 | 90.5% | 20.5% | +69.6 pp | 0 / 52 | <0.0001 | 1.0 |
| pylint | 50 | 24.5% | 41.2% | +11.6 pp | 9 / 41 | 0.0112 | 0.4086 |
| seaborn | 50 | 15.7% | 27.6% | +2.2 pp | 17 / 33 | 0.8633 | 0.029 |
| sphinx | 50 | 47.1% | 21.5% | +20.3 pp | 13 / 37 | 0.0001 | 0.6063 |
| sqlalchemy | 52 | 3.7% | 39.9% | -2.8 pp | 38 / 14 | 0.0001 | -0.611 |
| sqlglot | 52 | 102.4% | 50.7% | +27.7 pp | 6 / 46 | <0.0001 | 0.6473 |
| sympy | 50 | 11.5% | 6.2% | +2.4 pp | 17 / 33 | 0.0007 | 0.5388 |
| xarray | 50 | 23.8% | 21.6% | -1.0 pp | 27 / 23 | 0.2955 | 0.1718 |
| without the projects that lacked a v2.5.1 map (datasette, loguru, pvlib, pygments, pylint, sqlglot) | 302 | 22.6% | 20.5% | +2.1 pp | 123 / 179 | 0.0025 | 0.2004 |
|   same, and without provisional rows | 162 | 21.3% | 18.1% | +2.6 pp | 46 / 116 | <0.0001 | 0.4688 |
| without the projects with a substituted selection time (datasette, loguru, pvlib, pygments, pylint, seaborn, sqlglot, sympy) | 202 | 33.4% | 22.2% | +0.8 pp | 89 / 113 | 0.0859 | 0.1393 |
| without either (only dask, sphinx, sqlalchemy, xarray) | 202 | 33.4% | 22.2% | +0.8 pp | 89 / 113 | 0.0859 | 0.1393 |
| without provisional rows | 468 | 36.3% | 23.1% | +3.1 pp | 184 / 284 | <0.0001 | 0.2388 |
| without either, and without provisional rows | 64 | 35.3% | 20.2% | +7.7 pp | 12 / 52 | <0.0001 | 0.6788 |

Provisional rows (taken on the side slice or beside other timed work): 140 (listed in results/stats/explore_e2e.json).

### X2. What ValueRTS skips under NameRTS's SafeR (sample of 40)

Frame: B1 pair-scenarios (S, F) of the v2.5.1 rows where ValueRTS's skipped_func > 0 (results/classic.md: 131 of 1166) (131 pair-scenarios); sample of 40, seed 20261217, ids committed before classifying (results/stats/safer_sample.json). Reference recomputed from each pair's map and the git diff; it matches the stored skipped_func count in 38 of 40 (differs: pylint 21cf77eb4e4c F: 107 against stored 106; pylint 21cf77eb4e4c S: 107 against stored 106). 10 of the 40 pair-scenarios have a confirmed failing test; 40 failing tests are in the reference. Classes per skipped test, from ValueRTS's own comparison of the changed functions (impact._func_code: code without docstrings, comments and formatting, as its impact report lists edited functions). ValueRTS's map is function-level, so "changed lines not reached" cannot apply to it; "value comparison found no difference" concerns import-time values, not function code, and does not arise for this reference.

| Tool | pairs with a skip | tests skipped | class: tests (pairs) | failing tests among the skipped, by class |
|---|---|---|---|---|
| ValueRTS | 40 | 8,223 | no compiled change (docstrings, comments, formatting): 8,223 (40) | none |
| testmon | 16 | 985 | no compiled change (docstrings, comments, formatting): 679 (10); other: 144 (3); changed lines not reached (testmon's recorded blocks unchanged): 139 (5); reached only through a fixture record: 23 (1) | none |

The strict execution reference (b1.affected "exec": the traditional rule's file-level set, every test that ran any code of a changed file) counts a skip in 704 of 1216 ValueRTS pair-scenarios; in 573 of them every skipped test ran only other functions of the changed files (skipped_func = 0), so the skip is of a test that never ran the changed code. The other skips are the SafeR skips above. ValueRTS missed a confirmed failing test in 3 pair-scenarios (the A1 figures).

Per pair: results/stats/explore_safer.json. testmon is classified on the same sample ids where it also skips; "changed lines not reached" for testmon is read from its own block fingerprints (the test's recorded blocks of each changed file are all still in the new file). testmon's "other" (144 tests, 3 pairs) are tests that ran a changed function whose code did change and whose recorded blocks do not all survive in the new file: my reading of its stored fingerprints does not say why testmon left them out (the database at the pair is the one recorded at the parent: pipeline.testmon_select selects on a copy of it).

### X3. Every SafeR skip of ValueRTS on B1 (all pair-scenarios, not a sample)

Frame: the 131 B1 pair-scenarios where ValueRTS's skipped_func > 0; 131 classified, errors: none. The recomputed skip count matches the stored one in 129 of 131 (differs: pylint 21cf77eb4e4c F: 107 against stored 106; pylint 21cf77eb4e4c S: 107 against stored 106; reason below).

For each skipped test, every modified function it reached (own record or fixture record) is compared old against new by a check written here, independent of ValueRTS's code: the function's AST with docstrings removed (ast.dump, no positions), and the code object compiled from it (bytecode, constants with nested code objects, names, variables, flags and argument counts; line numbers and positions left out; set-literal constants compared sorted). A function is unchanged only if both agree. The check is conservative: a reordered set literal or a renamed local variable counts as a difference.

- Pair-scenarios where every modified function a skipped test reached is unchanged after compilation: **131 of 131**; tests: **119,151 of 119,151**.
- Pair-scenarios with at least one such function that differs: 0 (none to list).
- Failing tests among the skipped: 0 (25 of the 131 pair-scenarios have a confirmed failing test).
- ValueRTS's own verdict (impact._docstring_only_edits) and the independent check disagree on 0 functions.
- No explain output is stored for these rows (ValueRTS's rows keep only counts: changed_functions, import_state_changed); per function, results/stats/explore_safer_all.json keeps both verdicts and, where a function differs, its diff.

| Project | pair-scenarios | tests skipped | all modified functions unchanged | with a failing test |
|---|---|---|---|---|
| dask | 10 | 20,802 | 20,802 | 0 |
| datasette | 10 | 643 | 643 | 2 |
| loguru | 21 | 14,939 | 14,939 | 1 |
| pvlib | 20 | 1,019 | 1,019 | 6 |
| pygments | 2 | 342 | 342 | 0 |
| pylint | 11 | 565 | 565 | 1 |
| seaborn | 14 | 2,685 | 2,685 | 4 |
| sphinx | 10 | 3,872 | 3,872 | 1 |
| sqlalchemy | 7 | 48,601 | 48,601 | 1 |
| sqlglot | 6 | 2,640 | 2,640 | 1 |
| sympy | 15 | 2,421 | 2,421 | 8 |
| xarray | 5 | 20,622 | 20,622 | 0 |

pylint 21cf77eb4e4c (S and F), 107 recomputed against 106 stored: the extra test is `tests/test_self.py::TestRunTC::test_stdin[<tree>/tests/mymodule.py-mymodule-<tree>/tests/mymodule.py]`, whose parametrised id holds the worker tree's path. The map recorded it under another tree folder than the plain run's (b1-w2), so b1 found no map entry for it, listed it in new_map_missing and counted it as selected (stored ref func 109); this check normalises tree folders, finds its map entry (ref 110) and counts it as skipped. Its modified function is unchanged after compilation like the others. The stored figure stands; the difference is an id-matching artifact of tree paths in parametrised ids.

<!-- X4 import-time -->
## X4. The import-time split (exploratory; user, 2026-12-18; outside every Holm family, raw p only)

Written 2026-12-17T19:02:25Z by `research/v2/stats_import.py` from stored rows, by PLAN.md section 5 (committed before computing). Complete: the visible rule (the original rule's counts in the last column). Import-time: `results/b1/IMPORT_TIME_RULE.md` as `import_split.py` applies it: a change is in the import-time subset when it changes module-level statements, class bodies, the decorators, signatures or defaults of a `def`, a class's decorators, bases or keywords, or adds or removes a `def`, class or file (class "import-time only" or "both"); the rest are "function body only", "docstring/formatting only" and "no package source file". Undecided changes (a package file that does not parse on one side) are in neither subset.

**Counts.** B1: 116 cases (both 77, function body only 23, import-time only 16); B1b: 179 cases (both 73, function body only 94, import-time only 12); B3: 322 cases (both 132, function body only 160, import-time only 16, undecided 14).

Undecided in B3 (14): `pylint-dev__pylint-4970::verified/20250726_mini-v1.0.0_gemini-2.5-flash` (pylint/checkers/similar.py); `mwaskom__seaborn-3187::verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct` (seaborn/_core/scales.py); `sphinx-doc__sphinx-10673::verified/20241120_artemis_agent` (sphinx/directives/other.py); `pydata__xarray-6938::verified/20240820_epam-ai-run-gpt-4o` (xarray/core/dataset.py); `pydata__xarray-7393::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20` (xarray/core/dataset.py); `sphinx-doc__sphinx-10451::lite/20240725_opendevin_codeact_v1.8_claude35sonnet` (sphinx/ext/autodoc/__init__.py); `sympy__sympy-23117::lite/20250207_aegis_o3mini` (sympy/tensor/array/ndim_array.py); `sympy__sympy-23262::verified/20241105_nfactorial` (sympy/utilities/lambdify.py); `sphinx-doc__sphinx-9602::verified/20250726_mini-v1.0.0_gemini-2.5-pro` (sphinx/util/typing.py); `pydata__xarray-7233::verified/20250726_mini-v1.0.0_gemini-2.0-flash` (xarray/core/rolling.py); `pydata__xarray-7229::verified/20250726_mini-v1.0.0_gemini-2.0-flash` (xarray/core/computation.py); `sympy__sympy-24539::verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct` (sympy/polys/rings.py); `sympy__sympy-22914::verified/20241001_nfactorial` (sympy/printing/pycode.py); `sympy__sympy-21930::verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct` (sympy/printing/latex.py).

### X4.1 B1 (breaking pairs, scenario S) and B1b (scenario R)

| Benchmark | Subset | Cases | ValueRTS complete (Wilson 95%) | testmon complete (Wilson 95%) | NameRTS complete (Wilson 95%) | EkstaP complete (Wilson 95%) | traditional rule complete (Wilson 95%) | ValueRTS vs testmon: n: both/VR only/testmon only/neither, McNemar p | ValueRTS vs NameRTS: n: both/VR only/NameRTS only/neither, McNemar p | Original rule: complete ValueRTS / testmon / NameRTS |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 | import-time | 93 | 90/93 (96.8%; 90.9–98.9%) | 82/93 (88.2%; 80.0–93.3%) | 73/92 (79.3%; 70.0–86.4%) | 86/93 (92.5%; 85.3–96.3%) | 93/93 (100.0%; 96.0–100.0%) | 93: 82/8/0/3, p 0.0078 | 92: 73/16/0/3, p <0.0001 | 90 / 71 / 73 |
| B1 | rest | 23 | 23/23 (100.0%; 85.7–100.0%) | 22/23 (95.7%; 79.0–99.2%) | 21/23 (91.3%; 73.2–97.6%) | 23/23 (100.0%; 85.7–100.0%) | 23/23 (100.0%; 85.7–100.0%) | 23: 22/1/0/0, p 1.0000 | 23: 21/2/0/0, p 0.5000 | 23 / 22 / 21 |
| B1b | import-time | 85 | 85/85 (100.0%; 95.7–100.0%) | 82/84 (97.6%; 91.7–99.3%) | 52/57 (91.2%; 81.1–96.2%) | 83/85 (97.6%; 91.8–99.4%) | 85/85 (100.0%; 95.7–100.0%) | 84: 82/2/0/0, p 0.5000 | 57: 52/5/0/0, p 0.0625 | 85 / 76 / 52 |
| B1b | rest | 94 | 94/94 (100.0%; 96.1–100.0%) | 92/93 (98.9%; 94.2–99.8%) | 76/80 (95.0%; 87.8–98.0%) | 91/93 (97.8%; 92.5–99.4%) | 94/94 (100.0%; 96.1–100.0%) | 93: 92/1/0/0, p 1.0000 | 80: 76/4/0/0, p 0.1250 | 94 / 92 / 76 |

### X4.2 B3 (counted cases, scenario A), overall and per project

| Benchmark | Subset | Cases | ValueRTS complete (Wilson 95%) | testmon complete (Wilson 95%) | NameRTS complete (Wilson 95%) | EkstaP complete (Wilson 95%) | traditional rule complete (Wilson 95%) | ValueRTS vs testmon: n: both/VR only/testmon only/neither, McNemar p | ValueRTS vs NameRTS: n: both/VR only/NameRTS only/neither, McNemar p | Original rule: complete ValueRTS / testmon / NameRTS |
|---|---|---|---|---|---|---|---|---|---|---|
| B3 | import-time | 148 | 137/148 (92.6%; 87.2–95.8%) | 122/148 (82.4%; 75.5–87.7%) | 117/144 (81.2%; 74.1–86.8%) | 145/148 (98.0%; 94.2–99.3%) | 145/148 (98.0%; 94.2–99.3%) | 148: 113/24/9/2, p 0.0135 | 144: 109/24/8/3, p 0.0070 | 137 / 117 / 117 |
| B3 | rest | 160 | 147/160 (91.9%; 86.6–95.2%) | 130/160 (81.2%; 74.5–86.5%) | 135/156 (86.5%; 80.3–91.0%) | 158/160 (98.8%; 95.6–99.7%) | 143/160 (89.4%; 83.6–93.3%) | 160: 130/17/0/13, p <0.0001 | 156: 128/15/7/6, p 0.1338 | 147 / 129 / 135 |
| B3 mwaskom__seaborn | import-time | 7 | 7/7 (100.0%; 64.6–100.0%) | 6/7 (85.7%; 48.7–97.4%) | 7/7 (100.0%; 64.6–100.0%) | 7/7 (100.0%; 64.6–100.0%) | 7/7 (100.0%; 64.6–100.0%) | 7: 6/1/0/0, p 1.0000 | 7: 7/0/0/0, p – | 7 / 6 / 7 |
| B3 mwaskom__seaborn | rest | 7 | 7/7 (100.0%; 64.6–100.0%) | 7/7 (100.0%; 64.6–100.0%) | 7/7 (100.0%; 64.6–100.0%) | 7/7 (100.0%; 64.6–100.0%) | 7/7 (100.0%; 64.6–100.0%) | 7: 7/0/0/0, p – | 7: 7/0/0/0, p – | 7 / 7 / 7 |
| B3 pydata__xarray | import-time | 28 | 28/28 (100.0%; 87.9–100.0%) | 27/28 (96.4%; 82.3–99.4%) | 27/28 (96.4%; 82.3–99.4%) | 28/28 (100.0%; 87.9–100.0%) | 28/28 (100.0%; 87.9–100.0%) | 28: 27/1/0/0, p 1.0000 | 28: 27/1/0/0, p 1.0000 | 28 / 24 / 27 |
| B3 pydata__xarray | rest | 42 | 42/42 (100.0%; 91.6–100.0%) | 42/42 (100.0%; 91.6–100.0%) | 42/42 (100.0%; 91.6–100.0%) | 42/42 (100.0%; 91.6–100.0%) | 42/42 (100.0%; 91.6–100.0%) | 42: 42/0/0/0, p – | 42: 42/0/0/0, p – | 42 / 41 / 42 |
| B3 pylint-dev__pylint | import-time | 12 | 12/12 (100.0%; 75.8–100.0%) | 10/12 (83.3%; 55.2–95.3%) | 7/12 (58.3%; 31.9–80.7%) | 11/12 (91.7%; 64.6–98.5%) | 12/12 (100.0%; 75.8–100.0%) | 12: 10/2/0/0, p 0.5000 | 12: 7/5/0/0, p 0.0625 | 12 / 10 / 7 |
| B3 pylint-dev__pylint | rest | 5 | 5/5 (100.0%; 56.5–100.0%) | 5/5 (100.0%; 56.5–100.0%) | 4/5 (80.0%; 37.5–96.4%) | 5/5 (100.0%; 56.5–100.0%) | 5/5 (100.0%; 56.5–100.0%) | 5: 5/0/0/0, p – | 5: 4/1/0/0, p 1.0000 | 5 / 5 / 4 |
| B3 pytest-dev__pytest | import-time | 4 | 4/4 (100.0%; 51.0–100.0%) | 4/4 (100.0%; 51.0–100.0%) | – (0) | 3/4 (75.0%; 30.1–95.4%) | 4/4 (100.0%; 51.0–100.0%) | 4: 4/0/0/0, p – | 0: 0/0/0/0, p – | 4 / 4 / 0 |
| B3 pytest-dev__pytest | rest | 4 | 4/4 (100.0%; 51.0–100.0%) | 2/4 (50.0%; 15.0–85.0%) | – (0) | 3/4 (75.0%; 30.1–95.4%) | 4/4 (100.0%; 51.0–100.0%) | 4: 2/2/0/0, p 0.5000 | 0: 0/0/0/0, p – | 4 / 2 / 0 |
| B3 sphinx-doc__sphinx | import-time | 41 | 34/41 (82.9%; 68.7–91.5%) | 41/41 (100.0%; 91.4–100.0%) | 29/41 (70.7%; 55.5–82.4%) | 41/41 (100.0%; 91.4–100.0%) | 38/41 (92.7%; 80.6–97.5%) | 41: 34/0/7/0, p 0.0156 | 41: 24/10/5/2, p 0.3018 | 34 / 40 / 29 |
| B3 sphinx-doc__sphinx | rest | 40 | 31/40 (77.5%; 62.5–87.7%) | 31/40 (77.5%; 62.5–87.7%) | 33/40 (82.5%; 68.0–91.2%) | 40/40 (100.0%; 91.2–100.0%) | 31/40 (77.5%; 62.5–87.7%) | 40: 31/0/0/9, p – | 40: 28/3/5/4, p 0.7266 | 31 / 31 / 33 |
| B3 sympy__sympy | import-time | 56 | 52/56 (92.9%; 83.0–97.2%) | 34/56 (60.7%; 47.6–72.4%) | 47/56 (83.9%; 72.2–91.3%) | 55/56 (98.2%; 90.5–99.7%) | 56/56 (100.0%; 93.6–100.0%) | 56: 32/20/2/2, p 0.0001 | 56: 44/8/3/1, p 0.2266 | 52 / 33 / 47 |
| B3 sympy__sympy | rest | 62 | 58/62 (93.5%; 84.5–97.5%) | 43/62 (69.4%; 57.0–79.4%) | 49/62 (79.0%; 67.4–87.3%) | 61/62 (98.4%; 91.4–99.7%) | 54/62 (87.1%; 76.5–93.3%) | 62: 43/15/0/4, p <0.0001 | 62: 47/11/2/2, p 0.0225 | 58 / 43 / 49 |

### X4.3 B3: every incomplete case, one cause and one subset (visible rule)

| Tool | Cause | Import-time | Rest | Undecided | All |
|---|---|---|---|---|---|
| ValueRTS | name lookup | 1 | 0 | 0 | 1 |
| ValueRTS | not linked | 1 | 0 | 0 | 1 |
| ValueRTS | per-file cache | 3 | 4 | 0 | 7 |
| ValueRTS | shared build | 6 | 9 | 0 | 15 |
| testmon | cache | 7 | 7 | 0 | 14 |
| testmon | file-level ids | 1 | 0 | 0 | 1 |
| testmon | no record | 5 | 0 | 0 | 5 |
| testmon | not diagnosed | 4 | 11 | 2 | 17 |
| testmon | test_files | 9 | 12 | 0 | 21 |

Cases (cause: the one holding most missed tests; mixed cases show every count):

- ValueRTS `sphinx-doc__sphinx-10449::verified/20240918_lingma-agent_lingma-swe-gpt-72b`: name lookup; import-time (both); mixed: cross-file state 3, name lookup 478
- ValueRTS `sympy__sympy-23534::verified/20240920_solver`: not linked; import-time (both); mixed: per-file cache 13, not linked 14, file-level id 5
- ValueRTS `sympy__sympy-21379::lite/20240806_SuperCoder2.0`: per-file cache; import-time (both); mixed: per-file cache 80, not traced 1
- ValueRTS `sympy__sympy-21379::verified/20241202_amazon-q-developer-agent-20241202-dev`: per-file cache; rest (function body only)
- ValueRTS `sympy__sympy-21932::test/20240620_sweagent_claude3.5sonnet`: per-file cache; import-time (both)
- ValueRTS `sympy__sympy-22402::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022`: per-file cache; import-time (both)
- ValueRTS `sympy__sympy-22402::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022`: per-file cache; rest (function body only)
- ValueRTS `sympy__sympy-23950::verified/20240918_lingma-agent_lingma-swe-gpt-7b`: per-file cache; rest (function body only)
- ValueRTS `sympy__sympy-24661::verified/20241106_navie-2-gpt4o-sonnet`: per-file cache; rest (function body only)
- ValueRTS `sphinx-doc__sphinx-10323::verified/20250112_ugaiforge`: shared build; rest (function body only)
- ValueRTS `sphinx-doc__sphinx-10323::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20`: shared build; import-time (both); mixed: shared build 24, name lookup 3
- ValueRTS `sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano`: shared build; rest (function body only)
- ValueRTS `sphinx-doc__sphinx-10449::verified/20241120_artemis_agent`: shared build; rest (function body only)
- ValueRTS `sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev`: shared build; rest (function body only)
- ValueRTS `sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent_v1.1`: shared build; import-time (both)
- ValueRTS `sphinx-doc__sphinx-10673::verified/20250410_cortexa`: shared build; rest (function body only)
- ValueRTS `sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6`: shared build; rest (function body only)
- ValueRTS `sphinx-doc__sphinx-10807::test/20240620_sweagent_claude3.5sonnet`: shared build; import-time (both)
- ValueRTS `sphinx-doc__sphinx-10807::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022`: shared build; import-time (both)
- ValueRTS `sphinx-doc__sphinx-11510::verified/20250822_mini-v1.9.1_glm-4.5`: shared build; import-time (both); mixed: shared build 197, name lookup 1
- ValueRTS `sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-PatcheR`: shared build; rest (function body only); mixed: shared build 194, cross-file state 2
- ValueRTS `sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16`: shared build; rest (function body only)
- ValueRTS `sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_lingma-swe-gpt-7b`: shared build; rest (function body only); mixed: shared build 194, cross-file state 2
- ValueRTS `sphinx-doc__sphinx-9902::test/20240820_honeycomb`: shared build; import-time (both)
- testmon `sympy__sympy-20801::verified/20250627_agentless_MCTS-Refine-7B`: cache; rest (function body only); mixed: file-level ids 35, cache 136, no record 11
- testmon `sympy__sympy-21379::lite/20240806_SuperCoder2.0`: cache; import-time (both); mixed: cache 88, no record 14, test_files 1
- testmon `sympy__sympy-21379::verified/20241202_amazon-q-developer-agent-20241202-dev`: cache; rest (function body only); mixed: cache 3, test_files 1
- testmon `sympy__sympy-21379::verified/20250726_mini-v1.0.0_gemini-2.5-pro`: cache; rest (function body only); mixed: cache 3, no record 1
- testmon `sympy__sympy-22080::verified/20240728_sweagent_gpt4o`: cache; import-time (both)
- testmon `sympy__sympy-22236::test/20240820_honeycomb`: cache; import-time (both)
- testmon `sympy__sympy-22402::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022`: cache; rest (function body only); mixed: cache 264, no record 30
- testmon `sympy__sympy-22456::verified/20241016_epam-ai-run-gpt-4o`: cache; import-time (import-time only); mixed: file-level ids 12, cache 126, no record 56
- testmon `sympy__sympy-22714::verified/20250527_amazon.nova-premier-v1.0`: cache; rest (function body only); mixed: file-level ids 70, cache 407, no record 365
- testmon `sympy__sympy-23534::verified/20240920_solver`: cache; import-time (both)
- testmon `sympy__sympy-23950::verified/20240918_lingma-agent_lingma-swe-gpt-7b`: cache; rest (function body only)
- testmon `sympy__sympy-24661::verified/20241106_navie-2-gpt4o-sonnet`: cache; rest (function body only); mixed: cache 18, no record 2
- testmon `sympy__sympy-24661::verified/20241212_google_jules_gemini_2.0_flash_experimental`: cache; import-time (both); mixed: file-level ids 2, cache 12, no record 4
- testmon `sympy__sympy-24661::verified/20250110_blackboxai_agent_v1.1`: cache; import-time (both); mixed: cache 12, no record 1, test_files 1
- testmon `sympy__sympy-22456::verified/20240620_sweagent_claude3.5sonnet`: file-level ids; import-time (import-time only); mixed: file-level ids 2, no record 1, test_files 1
- testmon `sympy__sympy-22098::test/20240820_honeycomb`: no record; import-time (both); mixed: file-level ids 66, cache 382, no record 428
- testmon `sympy__sympy-23413::test/20240820_honeycomb`: no record; import-time (both); mixed: file-level ids 1, no record 3, test_files 1
- testmon `sympy__sympy-23413::verified/20240728_sweagent_gpt4o`: no record; import-time (import-time only); mixed: file-level ids 1, no record 3
- testmon `sympy__sympy-24213::verified/20241016_epam-ai-run-gpt-4o`: no record; import-time (import-time only); mixed: file-level ids 78, cache 97, no record 718
- testmon `sympy__sympy-24909::test/20240728_sweagent_gpt4o`: no record; import-time (both); mixed: file-level ids 72, cache 148, no record 669
- testmon `mwaskom__seaborn-3187::verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct`: not diagnosed; undecided (undecided)
- testmon `mwaskom__seaborn-3276::test/20240728_sweagent_gpt4o`: not diagnosed; import-time (both)
- testmon `pydata__xarray-6857::test/20240728_sweagent_gpt4o`: not diagnosed; import-time (both)
- testmon `pylint-dev__pylint-4492::test/20240728_sweagent_gpt4o`: not diagnosed; import-time (both)
- testmon `pylint-dev__pylint-5136::test/20250131_amazon-q-developer-agent-20241202-dev`: not diagnosed; import-time (both)
- testmon `pytest-dev__pytest-11148::lite/20241128_SWE-Fixer_Qwen2.5-7b-retriever_Qwen2.5-72b-editor_20241128`: not diagnosed; rest (function body only)
- testmon `pytest-dev__pytest-11148::lite/20250214_agentless_lite_o3_mini`: not diagnosed; rest (function body only)
- testmon `sphinx-doc__sphinx-10323::verified/20250112_ugaiforge`: not diagnosed; rest (function body only)
- testmon `sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano`: not diagnosed; rest (function body only)
- testmon `sphinx-doc__sphinx-10449::verified/20241120_artemis_agent`: not diagnosed; rest (function body only)
- testmon `sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev`: not diagnosed; rest (function body only)
- testmon `sphinx-doc__sphinx-10451::lite/20240725_opendevin_codeact_v1.8_claude35sonnet`: not diagnosed; undecided (undecided)
- testmon `sphinx-doc__sphinx-10673::verified/20250410_cortexa`: not diagnosed; rest (function body only)
- testmon `sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6`: not diagnosed; rest (function body only)
- testmon `sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-PatcheR`: not diagnosed; rest (function body only)
- testmon `sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16`: not diagnosed; rest (function body only)
- testmon `sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_lingma-swe-gpt-7b`: not diagnosed; rest (function body only)
- testmon `sympy__sympy-21101::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022`: test_files; import-time (both)
- testmon `sympy__sympy-21101::test/20250131_amazon-q-developer-agent-20241202-dev`: test_files; rest (function body only)
- testmon `sympy__sympy-21286::test/20250131_amazon-q-developer-agent-20241202-dev`: test_files; rest (function body only)
- testmon `sympy__sympy-21370::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022`: test_files; import-time (both)
- testmon `sympy__sympy-21432::test/20240728_sweagent_gpt4o`: test_files; rest (function body only)
- testmon `sympy__sympy-21436::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022`: test_files; import-time (both)
- testmon `sympy__sympy-21596::verified/20250117_wandb_programmer_o1_crosscheck5`: test_files; import-time (both)
- testmon `sympy__sympy-21952::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022`: test_files; rest (function body only)
- testmon `sympy__sympy-22080::verified/20250405_amazon-q-developer-agent-20250405-dev`: test_files; rest (function body only)
- testmon `sympy__sympy-22080::verified/20250930_zai_glm4-6`: test_files; import-time (both)
- testmon `sympy__sympy-22080::verified/20251110_frogboss-32b`: test_files; import-time (both)
- testmon `sympy__sympy-22714::lite/20241203_KortixAI-AgentPress-sonnet-20241022`: test_files; rest (function body only)
- testmon `sympy__sympy-22840::lite/20241220_PatchKitty-0.9_claude-3.5-sonnet-20241022`: test_files; rest (function body only)
- testmon `sympy__sympy-22840::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022`: test_files; rest (function body only)
- testmon `sympy__sympy-22914::verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct`: test_files; import-time (both)
- testmon `sympy__sympy-23262::verified/20241002_lingma-agent_lingma-swe-gpt-72b`: test_files; rest (function body only)
- testmon `sympy__sympy-23808::test/20250131_amazon-q-developer-agent-20241202-dev`: test_files; import-time (both)
- testmon `sympy__sympy-23808::test/20250227_sweagent-claude-3-7-20250219`: test_files; rest (function body only)
- testmon `sympy__sympy-24066::verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct`: test_files; import-time (both)
- testmon `sympy__sympy-24152::lite/20250515_codartai`: test_files; rest (function body only)
- testmon `sympy__sympy-24562::verified/20250110_blackboxai_agent_v1.1`: test_files; rest (function body only)

### X4.4 Share of ValueRTS's advantage over testmon in the import-time subset

| Benchmark | Import-time: VR only / testmon only (net) | Rest: VR only / testmon only (net) | Undecided (net) | Share of the net advantage in the import-time subset |
|---|---|---|---|---|
| B1 | 8 / 0 (+8) | 1 / 0 (+1) | 0 / 0 (+0) | 89% |
| B1b | 2 / 0 (+2) | 1 / 0 (+1) | 0 / 0 (+0) | 67% |
| B3 | 24 / 9 (+15) | 17 / 0 (+17) | 2 / 0 (+2) | 47% |

<!-- /X4 -->
