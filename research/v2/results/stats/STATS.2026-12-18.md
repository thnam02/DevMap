# Statistics on the headline comparisons (v2.5.1)

Written 2026-12-18T07:38:05Z by `research/v2/stats_ab.py a` from the stored rows only (no tool or test run, no row changed). Plan: results/stats/PLAN.md (2082bae9; amendments 4b55a782), fixed before any number was computed. Environment: a separate venv for these scripts only, Python 3.12.3, scipy 1.18.1, numpy 2.5.5. Bootstrap: 10,000 resamples, seed 20261217, percentile intervals, clusters as in the plan. ¹ fewer than 20 clusters: percentile cluster-bootstrap intervals tend to be too narrow with this few clusters.

**Rows.** The same sets the benchmark reports use: B1 as results/b1/VALUERTS_V25.md and END_TO_END.md (the v2.5.1 redo rows for pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn, sympy; the rows run in full on v2.5.1 for sphinx, xarray, dask, sqlalchemy); B1b as VALUERTS_V25.md and results/b1b/report.md (the instances the inclusion rule keeps: 184; redo rows 270, rows run in full on v2.5.1 25); B3 as results/b3/report.md's counted cases (reproduced, inclusion rule: 322); held-out as results/heldout/b1/report.md (every pair). **Differences**: END_TO_END.md's B1b figures do not apply the inclusion rule (here they do, as the B1b report does); B1b rows that ran through the disk freeze of 2026-12-16 (sympy 20428, 23117, 24152; **pending their rerun**, user 2026-12-18) are left out of every time figure, their selections counted as stored (as VALUERTS_V25.md); a tool entry that did not run (`did_not_run`) or has an error is left out of that tool's pairs.

**Counts.** B1 pairs 608 (breaking in S: 116); B1b cases 184; B3 cases 322 (session-level collection failures 33: the B3 report's definition; >= 90% of tests failing: 33); held-out pairs 300 (release merges 70); cases with an order-dependent failing test 6.

**Release-merge pairs** (held-out; the held-out report states no definition, so the plan's is used): the row's `merge` is true and the commit subject names a release branch or tag (`release`, any case).

**Definitions.** Complete: no failing test missed (visible rule: `missed_visible` empty; B3: every broken test selected, session-level cases by whether the tool's own run shows the error). Share of test time: the selected tests' call-phase time over the universe's. End-to-end share: (selection time + selected-test time) / universe time (END_TO_END.md); ValueRTS with its cold call including the per-base part (B3: its cold call). Differences are ValueRTS minus the other tool: a negative cost difference means ValueRTS is cheaper; a positive safety difference means ValueRTS is complete more often.

**Holm families.** Main (visible rule; A1 and A2 together): 60 tests. Original rule: 28. Sensitivity: 67. A test with no discordant pair (McNemar) or no non-zero difference (Wilcoxon) is not testable and is not in a family.

## A1. Safety (visible rule; main family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A1 B1 ValueRTS vs testmon | 116 | 104 / 9 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 104 (89.7%; 82.8–94.0%) | +7.8 pp [+2.1, +15.3] pp ¹ | 0.0039 | 0.1172 |
| A1 B1 ValueRTS vs NameRTS | 116 | 95 / 18 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 95 (81.9%; 73.9–87.8%) | +15.5 pp [+5.7, +30.1] pp ¹ | <0.0001 | 0.0003 |
| A1 B1 ValueRTS vs EkstaP | 116 | 106 / 7 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 109 (94.0%; 88.1–97.0%) | +3.5 pp [-6.4, +20.0] pp ¹ | 0.3438 | 1.0000 |
| A1 B1 ValueRTS vs traditional rule | 116 | 113 / 0 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 116 (100.0%; 96.8–100.0%) | -2.6 pp [-7.6, +0.0] pp ¹ | 0.2500 | 1.0000 |
| A1 B1b ValueRTS vs testmon | 182 | 179 / 3 / 0 / 0 | 182 (100.0%; 97.9–100.0%) | 179 (98.4%; 95.3–99.4%) | +1.7 pp [+0.0, +3.9] pp | 0.2500 | 1.0000 |
| A1 B1b ValueRTS vs NameRTS | 142 | 131 / 11 / 0 / 0 | 142 (100.0%; 97.4–100.0%) | 131 (92.3%; 86.7–95.6%) | +7.8 pp [+3.5, +12.7] pp | 0.0010 | 0.0303 |
| A1 B1b ValueRTS vs EkstaP | 183 | 179 / 4 / 0 / 0 | 183 (100.0%; 97.9–100.0%) | 179 (97.8%; 94.5–99.2%) | +2.2 pp [+0.5, +4.4] pp | 0.1250 | 1.0000 |
| A1 B1b ValueRTS vs traditional rule | 184 | 184 / 0 / 0 / 0 | 184 (100.0%; 98.0–100.0%) | 184 (100.0%; 98.0–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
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
| A1 B3 pylint-dev__pylint ValueRTS vs NameRTS | 18 | 11 / 7 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 11 (61.1%; 38.6–79.7%) | +38.9 pp [+11.1, +70.0] pp ¹ | 0.0156 | 0.3906 |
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
| A1 B3 sympy__sympy ValueRTS vs NameRTS | 123 | 92 / 23 / 5 / 3 | 115 (93.5%; 87.7–96.7%) | 97 (78.9%; 70.8–85.2%) | +14.6 pp [+5.9, +23.6] pp | 0.0009 | 0.0297 |
| A1 B3 sympy__sympy ValueRTS vs EkstaP | 123 | 113 / 2 / 8 / 0 | 115 (93.5%; 87.7–96.7%) | 121 (98.4%; 94.3–99.6%) | -4.9 pp [-10.9, +0.8] pp | 0.1094 | 1.0000 |
| A1 B3 sympy__sympy ValueRTS vs traditional rule | 123 | 108 / 7 / 7 / 1 | 115 (93.5%; 87.7–96.7%) | 115 (93.5%; 87.7–96.7%) | +0.0 pp [-7.2, +7.0] pp | 1.0000 | 1.0000 |

### A1 under the original rule (its own Holm family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A1 B1 ValueRTS vs testmon | 116 | 93 / 20 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 93 (80.2%; 72.0–86.4%) | +17.2 pp [+8.6, +25.8] pp ¹ | <0.0001 | <0.0001 |
| A1 B1 ValueRTS vs NameRTS | 116 | 95 / 18 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 95 (81.9%; 73.9–87.8%) | +15.5 pp [+5.7, +30.1] pp ¹ | <0.0001 | 0.0002 |
| A1 B1 ValueRTS vs EkstaP | 116 | 106 / 7 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 109 (94.0%; 88.1–97.0%) | +3.5 pp [-6.4, +20.0] pp ¹ | 0.3438 | 1.0000 |
| A1 B1 ValueRTS vs traditional rule | 116 | 113 / 0 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 116 (100.0%; 96.8–100.0%) | -2.6 pp [-7.6, +0.0] pp ¹ | 0.2500 | 1.0000 |
| A1 B1b ValueRTS vs testmon | 182 | 173 / 9 / 0 / 0 | 182 (100.0%; 97.9–100.0%) | 173 (95.1%; 90.9–97.4%) | +5.0 pp [+2.2, +8.2] pp | 0.0039 | 0.0742 |
| A1 B1b ValueRTS vs NameRTS | 142 | 131 / 11 / 0 / 0 | 142 (100.0%; 97.4–100.0%) | 131 (92.3%; 86.7–95.6%) | +7.8 pp [+3.5, +12.7] pp | 0.0010 | 0.0195 |
| A1 B1b ValueRTS vs EkstaP | 183 | 179 / 4 / 0 / 0 | 183 (100.0%; 97.9–100.0%) | 179 (97.8%; 94.5–99.2%) | +2.2 pp [+0.5, +4.4] pp | 0.1250 | 1.0000 |
| A1 B1b ValueRTS vs traditional rule | 184 | 184 / 0 / 0 / 0 | 184 (100.0%; 98.0–100.0%) | 184 (100.0%; 98.0–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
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
| A2 B1 share ValueRTS vs testmon | 608 | 14.9% / 34.0% | 20.1% / 39.5% | +0.0 pp [-0.9, +1.0] pp ¹ | 244 / 87 / 277 | 0.1228 (approx) | -0.078 | 1.0000 |
| A2 B1 share ValueRTS vs NameRTS | 607 | 14.9% / 34.0% | 38.5% / 45.0% | +0.0 pp [-3.8, +0.8] pp ¹ | 297 / 73 / 237 | <0.0001 (approx) | -0.3314 | <0.0001 |
| A2 B1 share ValueRTS vs EkstaP | 608 | 14.9% / 34.0% | 100.0% / 84.1% | -65.1 pp [-82.6, -20.3] pp ¹ | 449 / 96 / 63 | <0.0001 (approx) | -0.9165 | <0.0001 |
| A2 B1 share ValueRTS vs traditional rule | 608 | 14.9% / 34.0% | 100.0% / 74.1% | -18.1 pp [-63.4, -0.5] pp ¹ | 356 / 222 / 30 | <0.0001 (approx) | -0.9832 | <0.0001 |
| A2 B1 e2e ValueRTS vs testmon | 608 | 35.3% / 47.3% | 23.6% / 44.4% | +2.4 pp [-1.8, +12.0] pp ¹ | 261 / 0 / 347 | 0.0003 (approx) | 0.1681 | 0.0115 |
| A2 B1 e2e ValueRTS vs NameRTS | 607 | 35.5% / 47.4% | 40.2% / 49.1% | -0.5 pp [-3.2, +3.7] pp ¹ | 339 / 2 / 266 | 0.0540 (approx) | -0.0904 | 1.0000 |
| A2 B1 e2e ValueRTS vs EkstaP | 608 | 35.3% / 47.3% | 100.6% / 86.0% | -55.7 pp [-76.8, -9.1] pp ¹ | 466 / 1 / 141 | <0.0001 (approx) | -0.6523 | <0.0001 |
| A2 B1 e2e ValueRTS vs traditional rule | 608 | 35.3% / 47.3% | 100.0% / 74.1% | -2.0 pp [-20.2, +0.2] pp ¹ | 312 / 0 / 296 | <0.0001 (approx) | -0.4555 | <0.0001 |
| A2 B1b share ValueRTS vs testmon | 180 | 29.1% / 44.0% | 38.3% / 46.8% | -0.2 pp [-0.6, +0.0] pp | 94 / 27 / 59 | 0.0053 (approx) | -0.2598 | 0.1486 |
| A2 B1b share ValueRTS vs NameRTS | 140 | 21.1% / 37.7% | 48.0% / 49.4% | -9.8 pp [-15.2, -3.2] pp | 97 / 1 / 42 | <0.0001 (approx) | -0.5181 | <0.0001 |
| A2 B1b share ValueRTS vs EkstaP | 181 | 29.4% / 44.4% | 100.0% / 93.3% | -61.1 pp [-72.9, -42.3] pp | 147 / 21 / 13 | <0.0001 (approx) | -0.9108 | <0.0001 |
| A2 B1b share ValueRTS vs traditional rule | 181 | 29.4% / 44.4% | 95.9% / 62.2% | +0.0 pp [+0.0, +0.0] pp | 62 / 99 / 20 | <0.0001 (approx) | -0.866 | <0.0001 |
| A2 B1b e2e ValueRTS vs testmon | 180 | 46.2% / 64.3% | 43.4% / 52.4% | -1.7 pp [-3.8, -0.8] pp | 110 / 0 / 70 | 0.9011 (approx) | -0.0107 | 1.0000 |
| A2 B1b e2e ValueRTS vs NameRTS | 88 | 27.4% / 52.9% | 61.7% / 54.1% | -6.5 pp [-16.4, -2.2] pp | 59 / 0 / 29 | 0.0105 (approx) | -0.3141 | 0.2730 |
| A2 B1b e2e ValueRTS vs EkstaP | 95 | 31.8% / 54.8% | 101.8% / 94.2% | -52.6 pp [-74.9, -34.5] pp | 74 / 0 / 21 | <0.0001 (approx) | -0.6667 | <0.0001 |
| A2 B1b e2e ValueRTS vs traditional rule | 181 | 46.8% / 64.5% | 95.9% / 62.2% | +0.4 pp [+0.4, +0.5] pp | 45 / 0 / 136 | 0.0044 (approx) | 0.2444 | 0.1263 |
| A2 B3 share ValueRTS vs testmon | 289 | 22.2% / 39.5% | 24.9% / 37.2% | +0.0 pp [+0.0, +0.3] pp | 110 / 42 / 137 | 0.1963 (approx) | 0.0948 | 1.0000 |
| A2 B3 share ValueRTS vs NameRTS | 314 | 26.8% / 44.7% | 61.1% / 55.9% | -9.2 pp [-13.5, -1.3] pp | 195 / 24 / 95 | <0.0001 (approx) | -0.4122 | <0.0001 |
| A2 B3 share ValueRTS vs EkstaP | 322 | 27.5% / 45.2% | 100.0% / 94.7% | -56.6 pp [-75.0, -32.1] pp | 241 / 72 / 9 | <0.0001 (approx) | -0.9546 | <0.0001 |
| A2 B3 share ValueRTS vs traditional rule | 322 | 27.5% / 45.2% | 100.0% / 68.9% | +0.0 pp [+0.0, +0.0] pp | 123 / 150 / 49 | <0.0001 (approx) | -0.8133 | <0.0001 |
| A2 B3 e2e ValueRTS vs testmon | 289 | 27.6% / 49.9% | 32.1% / 42.6% | -1.5 pp [-1.7, -0.9] pp | 175 / 0 / 114 | 0.8998 (approx) | -0.0085 | 1.0000 |
| A2 B3 e2e ValueRTS vs NameRTS | 314 | 32.7% / 55.9% | 68.6% / 62.0% | -9.9 pp [-15.3, -5.4] pp | 218 / 0 / 96 | <0.0001 (approx) | -0.331 | <0.0001 |
| A2 B3 e2e ValueRTS vs EkstaP | 322 | 34.2% / 56.1% | 101.8% / 97.0% | -50.7 pp [-72.9, -26.8] pp | 256 / 0 / 66 | <0.0001 (approx) | -0.6978 | <0.0001 |
| A2 B3 e2e ValueRTS vs traditional rule | 322 | 34.2% / 56.1% | 100.0% / 68.9% | +0.5 pp [+0.2, +0.8] pp | 106 / 0 / 216 | 0.7121 (approx) | -0.0237 | 1.0000 |
| A2 held-out share ValueRTS vs testmon | 300 | 1.4% / 11.4% | 3.8% / 27.0% | +0.0 pp [-52.1, +5.5] pp ¹ | 116 / 89 / 95 | <0.0001 (approx) | -0.3182 | 0.0022 |
| A2 held-out share ValueRTS vs NameRTS | 300 | 1.4% / 11.4% | 0.0% / 14.3% | +0.0 pp [-0.6, +0.0] pp ¹ | 99 / 118 / 83 | 0.0074 (approx) | -0.2288 | 0.2003 |
| A2 held-out share ValueRTS vs EkstaP | 299 | 1.4% / 11.2% | 100.0% / 74.3% | -90.5 pp [-100.0, -23.7] pp ¹ | 230 / 47 / 22 | <0.0001 (approx) | -0.963 | <0.0001 |
| A2 held-out share ValueRTS vs traditional rule | 300 | 1.4% / 11.4% | 100.0% / 56.0% | -22.2 pp [-100.0, +0.0] pp ¹ | 164 / 127 / 9 | <0.0001 (approx) | -0.9872 | <0.0001 |
| A2 held-out e2e ValueRTS vs testmon | 300 | 6.2% / 24.0% | 17.8% / 57.6% | -3.1 pp [-93.0, +2.6] pp ¹ | 207 / 0 / 93 | <0.0001 (approx) | -0.4837 | <0.0001 |
| A2 held-out e2e ValueRTS vs NameRTS | 300 | 6.2% / 24.0% | 6.8% / 21.7% | -0.7 pp [-6.3, +0.5] pp ¹ | 160 / 0 / 140 | 0.0009 (approx) | -0.2212 | 0.0297 |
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
| B1 share ValueRTS vs testmon | pylint | 50 | 18.8% | 39.4% | 10 / 4 / 36 |
| B1 share ValueRTS vs testmon | seaborn | 50 | 12.1% | 26.5% | 23 / 24 / 3 |
| B1 share ValueRTS vs testmon | sphinx | 50 | 20.3% | 19.1% | 12 / 3 / 35 |
| B1 share ValueRTS vs testmon | sqlalchemy | 52 | 2.5% | 28.5% | 18 / 5 / 29 |
| B1 share ValueRTS vs testmon | sqlglot | 52 | 70.9% | 45.4% | 12 / 1 / 39 |
| B1 share ValueRTS vs testmon | sympy | 50 | 4.2% | 3.2% | 10 / 1 / 39 |
| B1 share ValueRTS vs testmon | xarray | 50 | 15.8% | 18.3% | 13 / 21 / 16 |
| B1 share ValueRTS vs NameRTS | dask | 50 | 24.4% | 83.6% | 31 / 8 / 11 |
| B1 share ValueRTS vs NameRTS | datasette | 52 | 63.7% | 77.7% | 22 / 2 / 28 |
| B1 share ValueRTS vs NameRTS | loguru | 50 | 16.2% | 14.3% | 18 / 11 / 21 |
| B1 share ValueRTS vs NameRTS | pvlib | 50 | 0.3% | 0.4% | 18 / 22 / 10 |
| B1 share ValueRTS vs NameRTS | pygments | 52 | 1.9% | 0.0% | 0 / 1 / 51 |
| B1 share ValueRTS vs NameRTS | pylint | 50 | 18.8% | 90.2% | 30 / 4 / 16 |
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
| B1 share ValueRTS vs EkstaP | pylint | 50 | 18.8% | 100.0% | 41 / 9 / 0 |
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
| B1 share ValueRTS vs traditional rule | pylint | 50 | 18.8% | 100.0% | 23 / 25 / 2 |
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
| B1 e2e ValueRTS vs testmon | pylint | 50 | 23.9% | 41.2% | 9 / 0 / 41 |
| B1 e2e ValueRTS vs testmon | seaborn | 50 | 15.7% | 27.6% | 17 / 0 / 33 |
| B1 e2e ValueRTS vs testmon | sphinx | 50 | 47.1% | 21.5% | 13 / 0 / 37 |
| B1 e2e ValueRTS vs testmon | sqlalchemy | 52 | 3.7% | 39.9% | 38 / 0 / 14 |
| B1 e2e ValueRTS vs testmon | sqlglot | 52 | 102.4% | 50.7% | 6 / 0 / 46 |
| B1 e2e ValueRTS vs testmon | sympy | 50 | 11.5% | 6.2% | 17 / 0 / 33 |
| B1 e2e ValueRTS vs testmon | xarray | 50 | 23.8% | 21.6% | 27 / 0 / 23 |
| B1 e2e ValueRTS vs NameRTS | dask | 50 | 26.7% | 84.6% | 40 / 0 / 10 |
| B1 e2e ValueRTS vs NameRTS | datasette | 52 | 64.2% | 80.4% | 28 / 0 / 24 |
| B1 e2e ValueRTS vs NameRTS | loguru | 50 | 16.5% | 15.9% | 27 / 0 / 23 |
| B1 e2e ValueRTS vs NameRTS | pvlib | 50 | 2.3% | 2.9% | 42 / 1 / 7 |
| B1 e2e ValueRTS vs NameRTS | pygments | 52 | 90.5% | 13.9% | 0 / 0 / 52 |
| B1 e2e ValueRTS vs NameRTS | pylint | 50 | 23.9% | 93.7% | 30 / 0 / 20 |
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
| B1 e2e ValueRTS vs EkstaP | pylint | 50 | 23.9% | 101.5% | 40 / 0 / 10 |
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
| B1 e2e ValueRTS vs traditional rule | pylint | 50 | 23.9% | 100.0% | 22 / 0 / 28 |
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
| B1b share ValueRTS vs testmon | sympy__sympy | 22 | 1.6% | 1.5% | 6 / 0 / 16 |
| B1b share ValueRTS vs NameRTS | mwaskom__seaborn | 9 | 6.2% | 8.1% | 9 / 0 / 0 |
| B1b share ValueRTS vs NameRTS | pydata__xarray | 34 | 10.5% | 36.5% | 27 / 0 / 7 |
| B1b share ValueRTS vs NameRTS | pylint-dev__pylint | 11 | 100.0% | 92.7% | 4 / 0 / 7 |
| B1b share ValueRTS vs NameRTS | sphinx-doc__sphinx | 64 | 32.5% | 63.5% | 43 / 1 / 20 |
| B1b share ValueRTS vs NameRTS | sympy__sympy | 22 | 1.6% | 2.4% | 14 / 0 / 8 |
| B1b share ValueRTS vs EkstaP | mwaskom__seaborn | 9 | 6.2% | 99.4% | 9 / 0 / 0 |
| B1b share ValueRTS vs EkstaP | pydata__xarray | 37 | 10.5% | 100.0% | 29 / 8 / 0 |
| B1b share ValueRTS vs EkstaP | pylint-dev__pylint | 21 | 100.0% | 100.0% | 7 / 12 / 2 |
| B1b share ValueRTS vs EkstaP | pytest-dev__pytest | 7 | 100.0% | 80.9% | 2 / 0 / 5 |
| B1b share ValueRTS vs EkstaP | sphinx-doc__sphinx | 85 | 34.1% | 100.0% | 81 / 1 / 3 |
| B1b share ValueRTS vs EkstaP | sympy__sympy | 22 | 1.6% | 100.0% | 19 / 0 / 3 |
| B1b share ValueRTS vs traditional rule | mwaskom__seaborn | 9 | 6.2% | 6.2% | 0 / 9 / 0 |
| B1b share ValueRTS vs traditional rule | pydata__xarray | 37 | 10.5% | 19.7% | 9 / 28 / 0 |
| B1b share ValueRTS vs traditional rule | pylint-dev__pylint | 21 | 100.0% | 100.0% | 2 / 18 / 1 |
| B1b share ValueRTS vs traditional rule | pytest-dev__pytest | 7 | 100.0% | 100.0% | 0 / 5 / 2 |
| B1b share ValueRTS vs traditional rule | sphinx-doc__sphinx | 85 | 34.1% | 95.9% | 40 / 39 / 6 |
| B1b share ValueRTS vs traditional rule | sympy__sympy | 22 | 1.6% | 87.9% | 11 / 0 / 11 |
| B1b e2e ValueRTS vs testmon | mwaskom__seaborn | 9 | 6.3% | 7.0% | 9 / 0 / 0 |
| B1b e2e ValueRTS vs testmon | pydata__xarray | 37 | 18.0% | 37.7% | 27 / 0 / 10 |
| B1b e2e ValueRTS vs testmon | pylint-dev__pylint | 21 | 223.2% | 67.4% | 1 / 0 / 20 |
| B1b e2e ValueRTS vs testmon | pytest-dev__pytest | 6 | 96.9% | 68.1% | 2 / 0 / 4 |
| B1b e2e ValueRTS vs testmon | sphinx-doc__sphinx | 85 | 58.1% | 53.2% | 55 / 0 / 30 |
| B1b e2e ValueRTS vs testmon | sympy__sympy | 22 | 6.3% | 3.5% | 16 / 0 / 6 |
| B1b e2e ValueRTS vs NameRTS | mwaskom__seaborn | 9 | 6.3% | 8.8% | 9 / 0 / 0 |
| B1b e2e ValueRTS vs NameRTS | pylint-dev__pylint | 10 | 209.9% | 96.4% | 4 / 0 / 6 |
| B1b e2e ValueRTS vs NameRTS | sphinx-doc__sphinx | 47 | 49.8% | 70.8% | 31 / 0 / 16 |
| B1b e2e ValueRTS vs NameRTS | sympy__sympy | 22 | 6.3% | 7.9% | 15 / 0 / 7 |
| B1b e2e ValueRTS vs EkstaP | mwaskom__seaborn | 9 | 6.3% | 99.9% | 9 / 0 / 0 |
| B1b e2e ValueRTS vs EkstaP | pylint-dev__pylint | 10 | 209.9% | 102.6% | 4 / 0 / 6 |
| B1b e2e ValueRTS vs EkstaP | pytest-dev__pytest | 7 | 100.3% | 81.8% | 2 / 0 / 5 |
| B1b e2e ValueRTS vs EkstaP | sphinx-doc__sphinx | 47 | 49.8% | 102.4% | 41 / 0 / 6 |
| B1b e2e ValueRTS vs EkstaP | sympy__sympy | 22 | 6.3% | 100.6% | 18 / 0 / 4 |
| B1b e2e ValueRTS vs traditional rule | mwaskom__seaborn | 9 | 6.3% | 6.2% | 0 / 0 / 9 |
| B1b e2e ValueRTS vs traditional rule | pydata__xarray | 37 | 18.0% | 19.7% | 8 / 0 / 29 |
| B1b e2e ValueRTS vs traditional rule | pylint-dev__pylint | 21 | 223.2% | 100.0% | 0 / 0 / 21 |
| B1b e2e ValueRTS vs traditional rule | pytest-dev__pytest | 7 | 100.3% | 100.0% | 0 / 0 / 7 |
| B1b e2e ValueRTS vs traditional rule | sphinx-doc__sphinx | 85 | 58.1% | 95.9% | 26 / 0 / 59 |
| B1b e2e ValueRTS vs traditional rule | sympy__sympy | 22 | 6.3% | 87.9% | 11 / 0 / 11 |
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
| B1 order-dependent tests excluded, safety, ValueRTS vs NameRTS | 116 | 98 / 18 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 98 (84.5%; 76.8–90.0%) | +15.5 pp [+5.7, +30.1] pp ¹ | <0.0001 | 0.0003 |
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
| B1 breaking pairs only, share, ValueRTS vs testmon | 116 | 47.4% / 51.1% | 32.2% / 43.3% | +1.0 pp [-0.2, +4.3] pp ¹ | 40 / 7 / 69 | 0.0205 (approx) | 0.2557 | 0.4097 |
| B1 per-project medians, share, ValueRTS vs testmon | 12 projects | – | – | – | 8 / 0 / 4 | 0.1099 (exact) | -0.5385 | 1.0000 |
| held-out per-project medians, share, ValueRTS vs testmon | 6 projects | – | – | – | 4 / 0 / 2 | 0.5625 (exact) | -0.3333 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs testmon | 116 | 69.6% / 66.2% | 35.6% / 47.7% | +7.2 pp [-1.8, +24.9] pp ¹ | 38 / 0 / 78 | <0.0001 (approx) | 0.5057 | <0.0001 |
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
| B1 breaking pairs only, share, ValueRTS vs NameRTS | 116 | 47.4% / 51.1% | 77.9% / 60.3% | +0.0 pp [-8.6, +0.9] pp ¹ | 56 / 11 / 49 | 0.0137 (approx) | -0.2771 | 0.3154 |
| B1 per-project medians, share, ValueRTS vs NameRTS | 12 projects | – | – | – | 9 / 0 / 3 | 0.0161 (exact) | -0.7692 | 0.3438 |
| held-out per-project medians, share, ValueRTS vs NameRTS | 6 projects | – | – | – | 3 / 2 / 1 | 0.2500 (exact) | -0.8 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs NameRTS | 116 | 69.6% / 66.2% | 84.1% / 65.2% | -0.3 pp [-6.6, +5.9] pp ¹ | 63 / 0 / 53 | 0.7285 (approx) | -0.0371 | 1.0000 |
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
| B1 breaking pairs only, e2e, ValueRTS vs EkstaP | 116 | 69.6% / 66.2% | 101.2% / 94.7% | -26.8 pp [-60.2, -0.1] pp ¹ | 81 / 0 / 35 | <0.0001 (approx) | -0.5526 | <0.0001 |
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
| B1 breaking pairs only, share, ValueRTS vs traditional rule | 116 | 47.4% / 51.1% | 100.0% / 88.1% | -22.1 pp [-49.3, -1.4] pp ¹ | 79 / 34 / 3 | <0.0001 (approx) | -0.9941 | <0.0001 |
| B1 per-project medians, share, ValueRTS vs traditional rule | 12 projects | – | – | – | 12 / 0 / 0 | 0.0005 (exact) | -1.0 | 0.0166 |
| held-out per-project medians, share, ValueRTS vs traditional rule | 6 projects | – | – | – | 6 / 0 / 0 | 0.0312 (exact) | -1.0 | 0.5711 |
| B1 breaking pairs only, e2e, ValueRTS vs traditional rule | 116 | 69.6% / 66.2% | 100.0% / 88.1% | -5.3 pp [-28.1, +0.6] pp ¹ | 63 / 0 / 53 | <0.0001 (approx) | -0.44 | 0.0014 |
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
| B1 | ValueRTS | 605 of 608 | 14.9% / 34.0% (n 608) | 35.3% / 47.3% (n 608) |
| B1 | testmon | 596 of 608 | 20.1% / 39.5% (n 608) | 23.6% / 44.4% (n 608) |
| B1 | NameRTS | 586 of 607 | 38.5% / 45.0% (n 607) | 40.2% / 49.1% (n 607) |
| B1 | EkstaP | 601 of 608 | 100.0% / 84.1% (n 608) | 100.6% / 86.0% (n 608) |
| B1 | traditional rule | 608 of 608 | 100.0% / 74.1% (n 608) | 100.0% / 74.1% (n 608) |
| B1b | ValueRTS | 184 of 184 | 29.4% / 44.4% (n 181) | 46.8% / 64.5% (n 181) |
| B1b | testmon | 179 of 182 | 38.3% / 46.8% (n 180) | 43.4% / 52.4% (n 180) |
| B1b | NameRTS | 131 of 142 | 48.0% / 49.4% (n 140) | 61.7% / 54.1% (n 88) |
| B1b | EkstaP | 179 of 183 | 100.0% / 93.3% (n 181) | 101.8% / 94.2% (n 95) |
| B1b | traditional rule | 184 of 184 | 95.9% / 62.2% (n 181) | 95.9% / 62.2% (n 181) |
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

Written 2026-12-18T07:38:37Z by `research/v2/stats_explore.py` from stored data only.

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

<!-- X5-X9 -->

## Exploratory X5 to X9 (user, 2026-12-18; exploratory, decided after the main results were seen; outside every Holm family, raw p only)

Written 2026-12-18T08:24:43Z by `research/v2/stats_x59.py` from stored data only; definitions: results/stats/PLAN.md section 6 (committed before any number). Data: results/stats/explore_x59.json. Visible rule main, original rule beside. Held-out is reported like the rest.

### X5. Detection: does the selection reveal the regression?

Detected: at least one failing test (the benchmark's reference set) caught; undetected: none caught; complete: none missed. Wilson 95% intervals in brackets. [original rule: detected / complete]

**B1 (S, breaking)**

| Tool | n | Detected | Undetected | Complete | Original rule: detected / complete |
|---|---|---|---|---|---|
| ValueRTS | 116 | 116 [96.8, 100.0] | 0 | 113 [92.7, 99.1] | 116 / 113 |
| testmon | 116 | 109 [88.1, 97.0] | 7 | 104 [82.8, 94.0] | 101 / 93 |
| NameRTS | 116 | 102 [80.8, 92.7] | 14 | 95 [73.9, 87.8] | 102 / 95 |
| EkstaP | 116 | 109 [88.1, 97.0] | 7 | 109 [88.1, 97.0] | 109 / 109 |
| traditional rule | 116 | 116 [96.8, 100.0] | 0 | 116 [96.8, 100.0] | 116 / 116 |
| TDAD | 99 | 29 [21.2, 38.9] | 70 | 17 [11.0, 25.8] | 29 / 17 |

McNemar's exact test on detection (visible rule; original beside):

| ValueRTS against | n | both | ValueRTS only | other only | neither | p | original: VR only / other only, p |
|---|---|---|---|---|---|---|---|
| testmon | 116 | 109 | 7 | 0 | 0 | 0.0156 | 15 / 0, <0.0001 |
| NameRTS | 116 | 102 | 14 | 0 | 0 | 0.0001 | 14 / 0, 0.0001 |

**B1b**

| Tool | n | Detected | Undetected | Complete | Original rule: detected / complete |
|---|---|---|---|---|---|
| ValueRTS | 175 | 175 [97.9, 100.0] | 0 | 175 [97.9, 100.0] | 175 / 175 |
| testmon | 173 | 171 [95.9, 99.7] | 2 | 170 [95.0, 99.4] | 167 / 164 |
| NameRTS | 134 | 123 [85.9, 95.3] | 11 | 123 [85.9, 95.3] | 123 / 123 |
| EkstaP | 174 | 172 [95.9, 99.7] | 2 | 170 [94.2, 99.1] | 172 / 170 |
| traditional rule | 175 | 175 [97.9, 100.0] | 0 | 175 [97.9, 100.0] | 175 / 175 |
| TDAD | 150 | 57 [30.6, 46.0] | 93 | 50 [26.3, 41.2] | 57 / 50 |

McNemar's exact test on detection (visible rule; original beside):

| ValueRTS against | n | both | ValueRTS only | other only | neither | p | original: VR only / other only, p |
|---|---|---|---|---|---|---|---|
| testmon | 173 | 171 | 2 | 0 | 0 | 0.5000 | 6 / 0, 0.0312 |
| NameRTS | 134 | 123 | 11 | 0 | 0 | 0.0010 | 11 / 0, 0.0010 |

**B3**

| Tool | n | Detected | Undetected | Complete | Original rule: detected / complete |
|---|---|---|---|---|---|
| ValueRTS | 322 | 322 [98.8, 100.0] | 0 | 298 [89.1, 94.9] | 322 / 298 |
| testmon | 322 | 322 [98.8, 100.0] | 0 | 264 [77.4, 85.8] | 318 / 257 |
| NameRTS | 314 | 297 [91.5, 96.6] | 17 | 253 [75.8, 84.6] | 297 / 253 |
| EkstaP | 322 | 321 [98.3, 100.0] | 1 | 317 [96.4, 99.3] | 321 / 317 |
| traditional rule | 322 | 322 [98.8, 100.0] | 0 | 302 [90.6, 95.9] | 322 / 302 |
| TDAD | 199 | 120 [53.4, 66.8] | 79 | 42 [16.0, 27.3] | 120 / 42 |

McNemar's exact test on detection (visible rule; original beside):

| ValueRTS against | n | both | ValueRTS only | other only | neither | p | original: VR only / other only, p |
|---|---|---|---|---|---|---|---|
| testmon | 322 | 322 | 0 | 0 | 0 | – | 4 / 0, 0.1250 |
| NameRTS | 314 | 297 | 17 | 0 | 0 | <0.0001 | 17 / 0, <0.0001 |

**held-out (S, breaking)**

| Tool | n | Detected | Undetected | Complete | Original rule: detected / complete |
|---|---|---|---|---|---|
| ValueRTS | 17 | 17 [81.6, 100.0] | 0 | 17 [81.6, 100.0] | 17 / 17 |
| testmon | 17 | 17 [81.6, 100.0] | 0 | 17 [81.6, 100.0] | 15 / 15 |
| NameRTS | 17 | 17 [81.6, 100.0] | 0 | 17 [81.6, 100.0] | 17 / 17 |
| EkstaP | 17 | 17 [81.6, 100.0] | 0 | 17 [81.6, 100.0] | 17 / 17 |
| traditional rule | 17 | 17 [81.6, 100.0] | 0 | 17 [81.6, 100.0] | 17 / 17 |
| TDAD | 17 | 3 [6.2, 41.0] | 14 | 2 [3.3, 34.3] | 3 / 2 |

McNemar's exact test on detection (visible rule; original beside):

| ValueRTS against | n | both | ValueRTS only | other only | neither | p | original: VR only / other only, p |
|---|---|---|---|---|---|---|---|
| testmon | 17 | 17 | 0 | 0 | 0 | – | 2 / 0, 0.5000 |
| NameRTS | 17 | 17 | 0 | 0 | 0 | – | 0 / 0, – |

**B3 per project** (visible rule): detected of n per tool; McNemar ValueRTS against testmon and NameRTS.

| Project | ValueRTS | testmon | NameRTS | EkstaP | traditional rule | TDAD | vs testmon: VR only / other only, p | vs NameRTS |
|---|---|---|---|---|---|---|---|---|
| mwaskom__seaborn | 15 of 15 | 15 of 15 | 14 of 15 | 15 of 15 | 15 of 15 | 4 of 15 | 0 / 0, – | 1 / 0, 1.0000 |
| pydata__xarray | 74 of 74 | 74 of 74 | 69 of 74 | 74 of 74 | 74 of 74 | 41 of 74 | 0 / 0, – | 5 / 0, 0.0625 |
| pylint-dev__pylint | 18 of 18 | 18 of 18 | 17 of 18 | 18 of 18 | 18 of 18 | 9 of 18 | 0 / 0, – | 1 / 0, 1.0000 |
| pytest-dev__pytest | 8 of 8 | 8 of 8 | – | 7 of 8 | 8 of 8 | 5 of 8 | 0 / 0, – | 0 / 0, – |
| sphinx-doc__sphinx | 84 of 84 | 84 of 84 | 80 of 84 | 84 of 84 | 84 of 84 | 61 of 84 | 0 / 0, – | 4 / 0, 0.1250 |
| sympy__sympy | 123 of 123 | 123 of 123 | 117 of 123 | 123 of 123 | 123 of 123 | – | 0 / 0, – | 6 / 0, 0.0312 |

B1b instances with no failing test in the reference set (not breaking, left out of X5 and X6): 9 (pydata__xarray-7052, pydata__xarray-7393, pylint-dev__pylint-4330, pylint-dev__pylint-4703, sphinx-doc__sphinx-10614, sphinx-doc__sphinx-10757, sphinx-doc__sphinx-11489, sphinx-doc__sphinx-9665, sphinx-doc__sphinx-9797).

**Cases where ValueRTS detects nothing: 0 under the visible rule, 0 under the original rule.**

### X6. Escalate-on-failure policy

Policy, the same for every tool: run the selection; if a selected test fails (the tool detects the regression, X5, visible rule), run the rest of the suite. Cost: the selected share when nothing escalates, 100% when it does; end-to-end: the stored ratio, or (selection s + full suite s) / full suite s when it escalates (stored figures, to be replaced by Track F).

**B1, scenario S, every pair**

| Tool | n | Escalate (original) | Plain mean / median share | Policy mean / median share | End-to-end median, plain → policy (n) |
|---|---|---|---|---|---|
| ValueRTS | 608 | 116 (116) | 34.0% / 14.9% | 43.3% / 21.0% | 35.3% → 45.2% (608) |
| testmon | 608 | 109 (101) | 39.5% / 20.1% | 49.3% / 44.2% | 23.6% → 50.6% (608) |
| NameRTS | 607 | 102 (102) | 45.0% / 38.5% | 50.3% / 59.6% | 40.2% → 62.1% (607) |
| EkstaP | 608 | 109 (109) | 84.1% / 100.0% | 84.4% / 100.0% | 100.6% → 100.6% (608) |
| traditional rule | 608 | 116 (116) | 74.1% / 100.0% | 76.4% / 100.0% | 100.0% → 100.0% (608) |

Per project, policy mean / median share (escalations), plain mean beside:

| Project | ValueRTS | testmon | NameRTS | EkstaP | traditional rule |
|---|---|---|---|---|---|
| dask | 48.5% / 29.1% (8); plain 41.8% | 49.9% / 69.6% (8); plain 42.5% | 66.5% / 85.2% (8); plain 62.0% | 100.0% / 100.0% (8); plain 100.0% | 66.3% / 100.0% (8); plain 62.7% |
| datasette | 58.6% / 63.7% (6); plain 58.1% | 94.0% / 94.7% (6); plain 93.6% | 66.8% / 82.8% (6); plain 64.2% | 98.1% / 100.0% (6); plain 98.1% | 76.9% / 100.0% (6); plain 76.8% |
| loguru | 40.5% / 16.2% (5); plain 39.1% | 57.6% / 81.9% (5); plain 56.5% | 42.6% / 14.3% (4); plain 42.4% | 72.5% / 95.4% (5); plain 72.3% | 76.9% / 100.0% (5); plain 76.9% |
| pvlib | 35.2% / 3.7% (14); plain 9.3% | 38.9% / 18.8% (12); plain 18.3% | 28.2% / 1.3% (11); plain 8.6% | 92.0% / 100.0% (14); plain 92.0% | 73.1% / 100.0% (14); plain 63.1% |
| pygments | 21.7% / 2.1% (8); plain 10.5% | 14.2% / 4.7% (4); plain 6.9% | 2.3% / 0.0% (1); plain 0.6% | 4.0% / 0.0% (1); plain 2.6% | 90.0% / 100.0% (8); plain 90.0% |
| pylint | 47.1% / 39.7% (10); plain 36.8% | 49.9% / 51.2% (10); plain 38.0% | 69.7% / 95.4% (10); plain 64.3% | 92.0% / 100.0% (10); plain 92.0% | 72.0% / 100.0% (10); plain 66.0% |
| seaborn | 36.8% / 12.1% (9); plain 29.4% | 39.8% / 28.0% (9); plain 34.5% | 43.4% / 30.1% (8); plain 39.3% | 81.4% / 100.0% (9); plain 80.3% | 64.5% / 100.0% (9); plain 64.5% |
| sphinx | 52.0% / 22.9% (16); plain 38.6% | 57.3% / 57.6% (16); plain 35.9% | 73.4% / 98.2% (16); plain 67.5% | 92.0% / 100.0% (16); plain 92.0% | 90.5% / 100.0% (16); plain 90.5% |
| sqlalchemy | 32.1% / 2.5% (5); plain 27.9% | 41.5% / 30.9% (5); plain 38.2% | 35.5% / 0.7% (4); plain 35.1% | 93.8% / 100.0% (5); plain 93.8% | 74.2% / 100.0% (5); plain 72.3% |
| sqlglot | 64.1% / 87.3% (15); plain 55.1% | 61.7% / 98.7% (14); plain 52.6% | 67.7% / 99.3% (14); plain 64.4% | 96.2% / 100.0% (15); plain 96.2% | 88.3% / 100.0% (15); plain 86.4% |
| sympy | 44.2% / 17.3% (17); plain 24.3% | 45.1% / 16.8% (17); plain 19.0% | 60.5% / 89.4% (17); plain 46.2% | 98.0% / 100.0% (17); plain 98.0% | 78.6% / 100.0% (17); plain 74.7% |
| xarray | 38.4% / 15.8% (3); plain 35.8% | 41.1% / 26.1% (3); plain 36.6% | 48.3% / 38.8% (3); plain 45.1% | 94.0% / 100.0% (3); plain 94.0% | 64.3% / 100.0% (3); plain 64.3% |

Wilcoxon signed-rank on policy shares, paired by change (median difference with the project-cluster bootstrap 95% interval; raw p):

| ValueRTS against | n | clusters | VR median | other median | median difference | VR lower / equal / higher | p | rank-biserial |
|---|---|---|---|---|---|---|---|---|
| testmon | 608 | 12 (few) | 21.0% | 44.2% | +0.0 pp [+0.0, +0.0] | 204 / 189 / 215 | 0.0272 | -0.1245 |
| NameRTS | 607 | 12 (few) | 21.4% | 59.6% | +0.0 pp [+0.0, +0.0] | 241 / 164 / 202 | <0.0001 | -0.2624 |

**held-out, scenario S, every pair**

| Tool | n | Escalate (original) | Plain mean / median share | Policy mean / median share | End-to-end median, plain → policy (n) |
|---|---|---|---|---|---|
| ValueRTS | 300 | 17 (17) | 11.4% / 1.4% | 15.0% / 1.9% | 6.2% → 6.2% (300) |
| testmon | 300 | 17 (15) | 27.0% / 3.8% | 30.4% / 4.1% | 17.8% → 18.4% (300) |
| NameRTS | 300 | 17 (17) | 14.3% / 0.0% | 17.9% / 0.0% | 6.8% → 6.8% (300) |
| EkstaP | 299 | 17 (17) | 74.3% / 100.0% | 74.3% / 100.0% | 101.8% → 101.8% (299) |
| traditional rule | 300 | 17 (17) | 56.0% / 100.0% | 57.5% / 100.0% | 100.0% → 100.0% (300) |

Per project, policy mean / median share (escalations), plain mean beside:

| Project | ValueRTS | testmon | NameRTS | EkstaP | traditional rule |
|---|---|---|---|---|---|
| boto3 | 2.0% / 0.0% (0); plain 2.0% | 89.7% / 93.2% (0); plain 89.7% | 1.9% / 0.0% (0); plain 1.9% | 98.0% / 100.0% (0); plain 98.0% | 98.0% / 100.0% (0); plain 98.0% |
| fsspec | 14.6% / 5.7% (1); plain 13.0% | 9.1% / 0.1% (1); plain 7.4% | 16.6% / 14.5% (1); plain 15.6% | 80.6% / 98.1% (1); plain 80.5% | 34.5% / 6.2% (1); plain 32.9% |
| networkx | 4.4% / 0.0% (1); plain 2.4% | 7.1% / 0.0% (1); plain 5.1% | 3.9% / 0.0% (1); plain 1.9% | 22.0% / 0.0% (1); plain 22.0% | 24.5% / 0.0% (1); plain 22.5% |
| packaging | 18.1% / 8.4% (4); plain 12.3% | 20.6% / 9.3% (4); plain 14.0% | 30.0% / 16.2% (4); plain 25.0% | 81.5% / 100.0% (4); plain 81.5% | 54.5% / 100.0% (4); plain 53.1% |
| s3transfer | 25.4% / 6.6% (8); plain 17.2% | 23.3% / 0.1% (8); plain 16.4% | 22.6% / 0.0% (8); plain 12.8% | 80.0% / 100.0% (8); plain 80.0% | 80.0% / 100.0% (8); plain 78.1% |
| urllib3 | 25.4% / 1.2% (3); plain 21.2% | 32.5% / 26.3% (3); plain 29.2% | 32.2% / 26.9% (3); plain 28.4% | 83.7% / 100.0% (3); plain 83.7% | 53.4% / 58.8% (3); plain 51.2% |

Wilcoxon signed-rank on policy shares, paired by change (median difference with the project-cluster bootstrap 95% interval; raw p):

| ValueRTS against | n | clusters | VR median | other median | median difference | VR lower / equal / higher | p | rank-biserial |
|---|---|---|---|---|---|---|---|---|
| testmon | 300 | 6 (few) | 1.9% | 4.1% | +0.0 pp [-44.3, +5.2] | 107 / 103 / 90 | 0.0003 | -0.2975 |
| NameRTS | 300 | 6 (few) | 1.9% | 0.0% | +0.0 pp [-0.0, +0.0] | 90 / 134 / 76 | 0.0073 | -0.24 |

**B1b and B3** (every case breaking): under the policy the cost is 100% of the suite for every detected case.

| Tool | B1b detected / undetected (n) | B3 detected / undetected (n) |
|---|---|---|
| ValueRTS | 175 / 0 (175) | 322 / 0 (322) |
| testmon | 171 / 2 (173) | 322 / 0 (322) |
| NameRTS | 123 / 11 (134) | 297 / 17 (314) |
| EkstaP | 172 / 2 (174) | 321 / 1 (322) |
| traditional rule | 175 / 0 (175) | 322 / 0 (322) |
| TDAD | 57 / 93 (150) | 120 / 79 (199) |

### X7. Cost by suite size

Groups fixed first, from each project's median stored full-suite time (plain run, `universe_s`, scenario S):

| Project | Benchmark | Pairs | Median full suite, s | Group |
|---|---|---|---|---|
| packaging | held-out | 50 | 5.6 | under 1 min |
| pygments | B1 | 52 | 13.8 | under 1 min |
| urllib3 | held-out | 50 | 20.5 | under 1 min |
| fsspec | held-out | 50 | 29.2 | under 1 min |
| s3transfer | held-out | 50 | 29.4 | under 1 min |
| pvlib | B1 | 50 | 49.9 | under 1 min |
| networkx | held-out | 50 | 51.0 | under 1 min |
| sqlglot | B1 | 52 | 53.8 | under 1 min |
| sphinx | B1 | 50 | 63.3 | 1 to 10 min |
| loguru | B1 | 50 | 73.0 | 1 to 10 min |
| datasette | B1 | 52 | 87.9 | 1 to 10 min |
| pylint | B1 | 50 | 99.1 | 1 to 10 min |
| seaborn | B1 | 50 | 262.2 | 1 to 10 min |
| xarray | B1 | 50 | 385.5 | 1 to 10 min |
| boto3 | held-out | 50 | 542.1 | 1 to 10 min |
| dask | B1 | 50 | 809.5 | over 10 min |
| sympy | B1 | 50 | 1076.0 | over 10 min |
| sqlalchemy | B1 | 52 | 1132.1 | over 10 min |

Per group: median share of test time; median end-to-end share (stored figures, **to be replaced by Track F**); median seconds saved per change (full suite − selection − selected tests) and the share of changes with a negative saving. † no selection time (traditional rule).

| Group | Tool | n | Median share | Median end-to-end | Median s saved | Negative saving |
|---|---|---|---|---|---|---|
| under 1 min (8 projects) | ValueRTS | 404 | 4.4% | 17.6% | 21.2 | 12.6% |
| under 1 min (8 projects) | testmon | 404 | 3.8% | 15.2% | 21.8 | 13.6% |
| under 1 min (8 projects) | NameRTS | 404 | 0.1% | 13.9% | 19.6 | 9.9% |
| under 1 min (8 projects) | EkstaP | 403 | 100.0% | 101.8% | -0.8 | 65.5% |
| under 1 min (8 projects) | traditional rule † | 404 | 100.0% | 100.0% | 0.0 | 0.0% |
| 1 to 10 min (7 projects) | ValueRTS | 352 | 16.7% | 22.0% | 68.3 | 13.9% |
| 1 to 10 min (7 projects) | testmon | 352 | 73.2% | 75.1% | 41.9 | 12.8% |
| 1 to 10 min (7 projects) | NameRTS | 352 | 52.4% | 54.8% | 59.5 | 13.1% |
| 1 to 10 min (7 projects) | EkstaP | 352 | 100.0% | 100.9% | -1.1 | 83.5% |
| 1 to 10 min (7 projects) | traditional rule † | 352 | 100.0% | 100.0% | 0.0 | 0.0% |
| over 10 min (3 projects) | ValueRTS | 152 | 10.9% | 13.2% | 790.8 | 18.4% |
| over 10 min (3 projects) | testmon | 152 | 11.8% | 15.0% | 748.0 | 12.5% |
| over 10 min (3 projects) | NameRTS | 151 | 53.7% | 54.9% | 409.1 | 19.2% |
| over 10 min (3 projects) | EkstaP | 152 | 100.0% | 100.3% | -3.5 | 96.7% |
| over 10 min (3 projects) | traditional rule † | 152 | 100.0% | 100.0% | 0.0 | 0.0% |

Per project (same columns, median share / median end-to-end / median s saved / negative):

| Project | Group | ValueRTS | testmon | NameRTS | EkstaP | traditional rule |
|---|---|---|---|---|---|---|
| packaging | under 1 min | 7.2% / 29.6% / 3.9 / 8.0% | 9.3% / 164.2% / -3.6 / 60.0% | 15.0% / 39.3% / 3.7 / 14.0% | 100.0% / 118.2% / -1.0 / 78.0% | 63.0% / 63.0% / 2.0 / 0.0% |
| pygments | under 1 min | 1.9% / 90.5% / 1.2 / 30.8% | 4.7% / 20.5% / 10.9 / 0.0% | 0.0% / 13.9% / 12.0 / 0.0% | 0.0% / 10.0% / 12.1 / 0.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| urllib3 | under 1 min | 0.9% / 4.3% / 18.9 / 2.0% | 26.3% / 31.8% / 13.9 / 0.0% | 26.0% / 34.0% / 13.5 / 0.0% | 100.0% / 105.8% / -1.2 / 77.5% | 54.8% / 54.8% / 10.5 / 0.0% |
| fsspec | under 1 min | 5.7% / 6.7% / 27.1 / 0.0% | 0.1% / 3.4% / 28.2 / 2.0% | 14.5% / 20.3% / 23.5 / 0.0% | 98.1% / 101.7% / -0.5 / 80.0% | 6.2% / 6.2% / 27.3 / 0.0% |
| s3transfer | under 1 min | 6.6% / 12.5% / 26.0 / 2.0% | 0.1% / 1.8% / 27.5 / 0.0% | 0.0% / 3.5% / 26.7 / 0.0% | 100.0% / 102.8% / -0.8 / 80.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| pvlib | under 1 min | 0.3% / 2.3% / 45.9 / 4.0% | 1.8% / 5.7% / 42.1 / 0.0% | 0.4% / 2.9% / 46.0 / 2.0% | 100.0% / 101.7% / -0.8 / 92.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| networkx | under 1 min | 0.0% / 0.9% / 49.0 / 0.0% | 0.0% / 3.0% / 48.8 / 4.0% | 0.0% / 5.4% / 48.1 / 2.0% | 0.0% / 4.2% / 48.0 / 22.0% | 0.0% / 0.0% / 49.3 / 0.0% |
| sqlglot | under 1 min | 70.9% / 102.4% / -1.1 / 51.9% | 45.4% / 50.7% / 20.8 / 42.3% | 97.7% / 106.7% / -4.0 / 59.6% | 100.0% / 102.6% / -1.4 / 96.2% | 100.0% / 100.0% / 0.0 / 0.0% |
| sphinx | 1 to 10 min | 20.3% / 47.1% / 33.2 / 20.0% | 19.1% / 21.5% / 48.3 / 10.0% | 61.8% / 68.1% / 19.5 / 36.0% | 100.0% / 102.0% / -1.3 / 92.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| loguru | 1 to 10 min | 16.2% / 16.5% / 59.9 / 20.0% | 81.5% / 83.0% / 12.3 / 12.0% | 14.3% / 15.9% / 58.4 / 12.0% | 95.3% / 96.2% / 2.7 / 38.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| datasette | 1 to 10 min | 63.7% / 64.2% / 35.7 / 15.4% | 93.7% / 100.6% / -0.5 / 53.8% | 77.7% / 80.4% / 13.8 / 1.9% | 100.0% / 101.4% / -1.1 / 98.1% | 100.0% / 100.0% / 0.0 / 0.0% |
| pylint | 1 to 10 min | 18.8% / 23.9% / 76.6 / 12.0% | 39.4% / 41.2% / 61.5 / 0.0% | 90.2% / 93.7% / 7.1 / 22.0% | 100.0% / 101.5% / -1.6 / 92.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| seaborn | 1 to 10 min | 12.1% / 15.7% / 215.5 / 6.0% | 26.5% / 27.6% / 200.8 / 0.0% | 30.1% / 30.8% / 179.9 / 0.0% | 100.0% / 100.4% / -0.9 / 72.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| xarray | 1 to 10 min | 15.8% / 23.8% / 312.3 / 22.0% | 18.3% / 21.6% / 297.5 / 12.0% | 38.0% / 39.6% / 251.6 / 20.0% | 100.0% / 101.0% / -4.3 / 94.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| boto3 | 1 to 10 min | 0.0% / 0.3% / 539.8 / 2.0% | 93.2% / 93.4% / 35.5 / 0.0% | 0.0% / 0.2% / 540.4 / 0.0% | 100.0% / 100.2% / -0.8 / 98.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| dask | over 10 min | 24.4% / 26.7% / 611.4 / 26.0% | 20.5% / 21.6% / 659.1 / 10.0% | 83.6% / 84.6% / 115.5 / 30.0% | 100.0% / 100.2% / -1.7 / 100.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| sympy | over 10 min | 4.2% / 11.5% / 877.9 / 10.0% | 3.2% / 6.2% / 927.8 / 0.0% | 48.5% / 54.7% / 501.1 / 18.0% | 100.0% / 100.5% / -5.7 / 98.0% | 100.0% / 100.0% / 0.0 / 0.0% |
| sqlalchemy | over 10 min | 2.5% / 3.7% / 943.2 / 19.2% | 28.5% / 39.9% / 648.6 / 26.9% | 0.7% / 3.3% / 912.8 / 9.8% | 100.0% / 100.3% / -3.7 / 92.3% | 100.0% / 100.0% / 0.0 / 0.0% |

Seconds per project (medians over its S pairs). Marks: ‡ ValueRTS selection time from the gap run (median of its measured pairs, applied to every pair); § from TOOL_COST's main-slice run (one pair); * provisional rows (side slice or beside other timed work), counted.

| Project | Full suite s | ValueRTS selection s | testmon selection s | Saved by ValueRTS s | Saved by testmon s | Marks (ValueRTS) |
|---|---|---|---|---|---|---|
| packaging | 5.6 | 1.1 | 7.9 | 3.9 | -3.6 | * 50 |
| pygments | 13.8 | 11.1 | 1.9 | 1.2 | 10.9 | ‡ 52 |
| urllib3 | 20.5 | 0.2 | 1.4 | 18.9 | 13.9 | * 50 |
| fsspec | 29.2 | 0.2 | 0.9 | 27.1 | 28.2 | * 50 |
| s3transfer | 29.4 | 1.7 | 0.5 | 26.0 | 27.5 | * 50 |
| pvlib | 49.9 | 0.9 | 1.9 | 45.9 | 42.1 | ‡ 50 |
| networkx | 51.0 | 0.4 | 1.4 | 49.0 | 48.8 | * 50 |
| sqlglot | 53.8 | 15.6 | 2.2 | -1.1 | 20.8 | § 52 |
| sphinx | 63.3 | 14.0 | 1.8 | 33.2 | 48.3 | * 28 |
| loguru | 73.0 | 0.2 | 1.1 | 59.9 | 12.3 | ‡ 50 |
| datasette | 87.9 | 0.5 | 5.5 | 35.7 | -0.5 | § 52 |
| pylint | 99.1 | 5.4 | 1.9 | 76.6 | 61.5 | ‡ 50 |
| seaborn | 262.2 | 9.4 | 3.2 | 215.5 | 200.8 | ‡ 50 |
| xarray | 385.5 | 3.0 | 11.3 | 312.3 | 297.5 | * 50 |
| boto3 | 542.1 | 1.4 | 1.1 | 539.8 | 35.5 | * 50 |
| dask | 809.5 | 1.7 | 7.7 | 611.4 | 659.1 | * 8 |
| sympy | 1076.0 | 55.1 | 33.7 | 877.9 | 927.8 | § 2, * 2 |
| sqlalchemy | 1132.1 | 11.8 | 115.8 | 943.2 | 648.6 | * 52 |

### X8. F2's cost split (Track C's records, B1, scenarios S and F)

Partial (still being measured when computed): dask 30 of 100, xarray 84 of 100.

**F2** against off: extra share of test time per pair-scenario; pair-scenarios whose selection changes at all.

| Project | n | Mean extra | Median extra | Selection changed |
|---|---|---|---|---|
| dask | 30 | +7.85 pp | +2.83 pp | 18 |
| datasette | 104 | +10.10 pp | +2.84 pp | 72 |
| loguru | 100 | +4.70 pp | +0.00 pp | 42 |
| pvlib | 100 | +0.45 pp | +0.00 pp | 41 |
| pygments | 104 | +0.45 pp | +0.00 pp | 14 |
| pylint | 100 | +12.35 pp | +1.47 pp | 65 |
| seaborn | 100 | +7.18 pp | +4.25 pp | 82 |
| sphinx | 100 | +26.55 pp | +40.33 pp | 82 |
| sqlalchemy | 104 | +13.40 pp | +0.00 pp | 48 |
| sqlglot | 104 | +4.01 pp | +0.05 pp | 56 |
| sympy | 100 | +11.29 pp | +2.41 pp | 80 |
| xarray | 84 | +5.33 pp | +0.57 pp | 56 |
| **all** | 1130 | +8.71 pp | +0.03 pp | 656 |

Concentration: of the total extra cost (596 pair-scenarios with a positive extra share; sum 9842.9 pp), the top 5 hold 3.8% and the top 10 7.4%; in seconds (extra share × the pair's suite time, total 38529 s), the top 5 hold 13.2% and the top 10 23.8%.

The ten largest (tests added over off; files with tests added, up to 5: tests added / file size):

- sqlalchemy f1693787ade6 S: +77.7 pp, 380 → 3095 (+2715 in 30 files): `test/orm/inheritance/test_polymorphic_rel.py` 570 / 575, `test/orm/test_expire.py` 241 / 289, `test/orm/test_events.py` 207 / 209, `test/orm/test_session.py` 200 / 201, `test/ext/test_horizontal_shard.py` 142 / 159 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy f1693787ade6 F: +77.4 pp, 958 → 3506 (+2715 in 30 files): `test/orm/inheritance/test_polymorphic_rel.py` 570 / 575, `test/orm/test_expire.py` 241 / 289, `test/orm/test_events.py` 207 / 209, `test/orm/test_session.py` 200 / 201, `test/ext/test_horizontal_shard.py` 142 / 159 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy 36e47d3a2818 S: +73.6 pp, 4670 → 17200 (+12532 in 124 files): `test/dialect/test_suite.py` 1639 / 1669, `test/sql/test_metadata.py` 633 / 641, `test/orm/declarative/test_tm_future_annotations_sync.py` 609 / 613, `test/orm/declarative/test_typed_mapping.py` 609 / 613, `test/sql/test_operators.py` 455 / 475 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy 36e47d3a2818 F: +73.6 pp, 4670 → 17200 (+12532 in 124 files): `test/dialect/test_suite.py` 1639 / 1669, `test/sql/test_metadata.py` 633 / 641, `test/orm/declarative/test_tm_future_annotations_sync.py` 609 / 613, `test/orm/declarative/test_typed_mapping.py` 609 / 613, `test/sql/test_operators.py` 455 / 475 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy 049ed1db162a S: +73.2 pp, 4993 → 9512 (+4519 in 58 files): `test/dialect/test_suite.py` 583 / 586, `test/orm/test_query.py` 467 / 482, `test/orm/test_events.py` 213 / 281, `test/orm/test_core_compilation.py` 202 / 255, `test/ext/test_mutable.py` 201 / 226 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy 049ed1db162a F: +73.2 pp, 5046 → 9512 (+4519 in 58 files): `test/dialect/test_suite.py` 583 / 586, `test/orm/test_query.py` 467 / 482, `test/orm/test_events.py` 213 / 281, `test/orm/test_core_compilation.py` 202 / 255, `test/ext/test_mutable.py` 201 / 226 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy baff8f671c24 S: +70.8 pp, 6466 → 10637 (+4171 in 55 files): `test/orm/test_query.py` 467 / 482, `test/orm/test_events.py` 213 / 281, `test/ext/test_mutable.py` 211 / 237, `test/orm/test_core_compilation.py` 202 / 255, `test/orm/test_relationships.py` 198 / 259 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy baff8f671c24 F: +70.8 pp, 6472 → 10637 (+4171 in 55 files): `test/orm/test_query.py` 467 / 482, `test/orm/test_events.py` 213 / 281, `test/ext/test_mutable.py` 211 / 237, `test/orm/test_core_compilation.py` 202 / 255, `test/orm/test_relationships.py` 198 / 259 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy a38c6af9ca88 S: +68.7 pp, 2567 → 10918 (+8351 in 60 files): `test/dialect/test_suite.py` 1554 / 1684, `test/dialect/postgresql/test_types.py` 662 / 664, `test/orm/test_query.py` 626 / 636, `test/orm/inheritance/test_polymorphic_rel.py` 625 / 674, `test/sql/test_compiler.py` 369 / 426 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy a38c6af9ca88 F: +68.6 pp, 3061 → 10998 (+8351 in 60 files): `test/dialect/test_suite.py` 1554 / 1684, `test/dialect/postgresql/test_types.py` 662 / 664, `test/orm/test_query.py` 626 / 636, `test/orm/inheritance/test_polymorphic_rel.py` 625 / 674, `test/sql/test_compiler.py` 369 / 426 (size: lower bound: the file's tests in F2's selection)

**default+F2** against off: extra share of test time per pair-scenario; pair-scenarios whose selection changes at all.

| Project | n | Mean extra | Median extra | Selection changed |
|---|---|---|---|---|
| dask | 30 | +7.85 pp | +2.83 pp | 18 |
| datasette | 104 | +12.72 pp | +3.52 pp | 78 |
| loguru | 100 | +4.70 pp | +0.00 pp | 42 |
| pvlib | 100 | +0.45 pp | +0.00 pp | 41 |
| pygments | 104 | +0.74 pp | +0.00 pp | 16 |
| pylint | 100 | +12.35 pp | +1.47 pp | 65 |
| seaborn | 100 | +9.31 pp | +5.00 pp | 82 |
| sphinx | 100 | +26.55 pp | +40.33 pp | 82 |
| sqlalchemy | 104 | +13.43 pp | +0.01 pp | 58 |
| sqlglot | 104 | +4.01 pp | +0.05 pp | 56 |
| sympy | 100 | +11.29 pp | +2.41 pp | 80 |
| xarray | 84 | +5.34 pp | +0.57 pp | 58 |
| **all** | 1130 | +9.17 pp | +0.10 pp | 676 |

Concentration: of the total extra cost (620 pair-scenarios with a positive extra share; sum 10361.1 pp), the top 5 hold 3.7% and the top 10 7.2%; in seconds (extra share × the pair's suite time, total 39328 s), the top 5 hold 13.0% and the top 10 23.3%.

The ten largest (tests added over off; files with tests added, up to 5: tests added / file size):

- seaborn acbb9cf8d447 S: +83.6 pp, 146 → 1832 (+1686 in 19 files): `tests/test_categorical.py` 468 / 614, `tests/test_distributions.py` 224 / 257, `tests/_core/test_plot.py` 199 / 199, `tests/test_base.py` 153 / 165, `tests/test_axisgrid.py` 123 / 123
- sqlalchemy f1693787ade6 S: +77.7 pp, 380 → 3095 (+2715 in 30 files): `test/orm/inheritance/test_polymorphic_rel.py` 570 / 575, `test/orm/test_expire.py` 241 / 289, `test/orm/test_events.py` 207 / 209, `test/orm/test_session.py` 200 / 201, `test/ext/test_horizontal_shard.py` 142 / 159 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy f1693787ade6 F: +77.4 pp, 958 → 3506 (+2715 in 30 files): `test/orm/inheritance/test_polymorphic_rel.py` 570 / 575, `test/orm/test_expire.py` 241 / 289, `test/orm/test_events.py` 207 / 209, `test/orm/test_session.py` 200 / 201, `test/ext/test_horizontal_shard.py` 142 / 159 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy 36e47d3a2818 S: +73.6 pp, 4670 → 17200 (+12532 in 124 files): `test/dialect/test_suite.py` 1639 / 1669, `test/sql/test_metadata.py` 633 / 641, `test/orm/declarative/test_tm_future_annotations_sync.py` 609 / 613, `test/orm/declarative/test_typed_mapping.py` 609 / 613, `test/sql/test_operators.py` 455 / 475 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy 36e47d3a2818 F: +73.6 pp, 4670 → 17200 (+12532 in 124 files): `test/dialect/test_suite.py` 1639 / 1669, `test/sql/test_metadata.py` 633 / 641, `test/orm/declarative/test_tm_future_annotations_sync.py` 609 / 613, `test/orm/declarative/test_typed_mapping.py` 609 / 613, `test/sql/test_operators.py` 455 / 475 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy 049ed1db162a S: +73.2 pp, 4993 → 9512 (+4519 in 58 files): `test/dialect/test_suite.py` 583 / 586, `test/orm/test_query.py` 467 / 482, `test/orm/test_events.py` 213 / 281, `test/orm/test_core_compilation.py` 202 / 255, `test/ext/test_mutable.py` 201 / 226 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy 049ed1db162a F: +73.2 pp, 5046 → 9512 (+4519 in 58 files): `test/dialect/test_suite.py` 583 / 586, `test/orm/test_query.py` 467 / 482, `test/orm/test_events.py` 213 / 281, `test/orm/test_core_compilation.py` 202 / 255, `test/ext/test_mutable.py` 201 / 226 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy baff8f671c24 S: +70.8 pp, 6466 → 10637 (+4171 in 55 files): `test/orm/test_query.py` 467 / 482, `test/orm/test_events.py` 213 / 281, `test/ext/test_mutable.py` 211 / 237, `test/orm/test_core_compilation.py` 202 / 255, `test/orm/test_relationships.py` 198 / 259 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy baff8f671c24 F: +70.8 pp, 6472 → 10637 (+4171 in 55 files): `test/orm/test_query.py` 467 / 482, `test/orm/test_events.py` 213 / 281, `test/ext/test_mutable.py` 211 / 237, `test/orm/test_core_compilation.py` 202 / 255, `test/orm/test_relationships.py` 198 / 259 (size: lower bound: the file's tests in F2's selection)
- sqlalchemy a38c6af9ca88 S: +68.7 pp, 2567 → 10918 (+8351 in 60 files): `test/dialect/test_suite.py` 1554 / 1684, `test/dialect/postgresql/test_types.py` 662 / 664, `test/orm/test_query.py` 626 / 636, `test/orm/inheritance/test_polymorphic_rel.py` 625 / 674, `test/sql/test_compiler.py` 369 / 426 (size: lower bound: the file's tests in F2's selection)

### X9. Payback, provisional

**Every figure provisional; recomputed from Track F.** One-time recording time (median of the project's S rows), mean seconds saved per change (X7) and the changes needed to pay the recording back (recording / mean saving; "never" when the mean saving is not positive).

| Project | ValueRTS recording s (source) | ValueRTS mean saved s | ValueRTS payback, changes | testmon recording s | testmon mean saved s | testmon payback, changes |
|---|---|---|---|---|---|---|
| boto3 | 512.3 (v2.5.1 row 50) | 531.6 | 1.0 | 653.8 | 56.0 | 11.7 |
| dask | 482.7 (v2.5.1 row 50) | 466.8 | 1.0 | 1600.8 | 471.6 | 3.4 |
| datasette | 96.5 (v2.5.1 row 27; earlier recorder (stored row) 25) | 38.6 | 2.5 | 47.1 | 0.2 | 260.8 |
| fsspec | 29.6 (v2.5.1 row 50) | 24.1 | 1.2 | 76.0 | 26.0 | 2.9 |
| loguru | 32.2 (earlier recorder (stored row) 50) | 44.5 | 0.7 | 88.8 | 31.0 | 2.9 |
| networkx | 96.4 (v2.5.1 row 50) | 47.5 | 2.0 | 229.2 | 46.6 | 4.9 |
| packaging | 108.5 (v2.5.1 row 50) | 1.7 | 62.6 | 290.9 | -4.8 | never |
| pvlib | 52.5 (earlier recorder (stored row) 50) | 46.5 | 1.1 | 92.5 | 40.3 | 2.3 |
| pygments | 260.7 (earlier recorder (stored row) 52) | 0.8 | 336.5 | 78.5 | 10.7 | 7.3 |
| pylint | 90.7 (earlier recorder (stored row) 43; v2.5.1 row 7) | 58.8 | 1.5 | 226.1 | 61.8 | 3.7 |
| s3transfer | 18.8 (v2.5.1 row 50) | 24.0 | 0.8 | 37.9 | 25.1 | 1.5 |
| seaborn | 280.6 (v2.5.1 row 50) | 174.4 | 1.6 | 447.4 | 166.9 | 2.7 |
| sphinx | 107.0 (v2.5.1 row 50) | 26.5 | 4.0 | 192.1 | 39.7 | 4.8 |
| sqlalchemy | 252.6 (v2.5.1 row 52) | 830.0 | 0.3 | 2395.2 | 553.8 | 4.3 |
| sqlglot | 114.1 (earlier recorder (stored row) 52) | 9.5 | 12.0 | 161.1 | 25.1 | 6.4 |
| sympy | 615.2 (v2.5.1 row 50) | 795.0 | 0.8 | 3279.3 | 864.4 | 3.8 |
| urllib3 | 31.9 (v2.5.1 row 50) | 15.7 | 2.0 | 53.2 | 13.1 | 4.1 |
| xarray | 951.4 (v2.5.1 row 50) | 243.3 | 3.9 | 845.3 | 243.6 | 3.5 |

<!-- /X5-X9 -->
