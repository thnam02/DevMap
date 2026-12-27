# Statistics on the headline comparisons (v2.6.0)

Written 2026-12-20T07:23:28Z by `research/v2/stats_ab.py a` from the stored rows only (no tool or test run, no row changed). Plan: results/stats/PLAN.md (2082bae9; amendments 4b55a782), fixed before any number was computed. Environment: a separate venv for these scripts only, Python 3.12.3, scipy 1.18.1, numpy 2.5.5. Bootstrap: 10,000 resamples, seed 20261217, percentile intervals, clusters as in the plan. ¹ fewer than 20 clusters: percentile cluster-bootstrap intervals tend to be too narrow with this few clusters.

**Rows.** The same sets the benchmark reports use: B1 as results/b1/VALUERTS_V25.md and END_TO_END.md (the v2.5.1 redo rows for pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn, sympy; the rows run in full on v2.5.1 for sphinx, xarray, dask, sqlalchemy); B1b as VALUERTS_V25.md and results/b1b/report.md (the instances the inclusion rule keeps: 184; redo rows 270, rows run in full on v2.5.1 25); B3 as results/b3/report.md's counted cases (reproduced, inclusion rule: 322); held-out as results/heldout/b1/report.md (every pair). **Differences**: END_TO_END.md's B1b figures do not apply the inclusion rule (here they do, as the B1b report does); the three B1b rows that ran through the disk freeze of 2026-12-16 (sympy 20428, 23117, 24152) were run again on 2026-12-18 and the reruns are counted like every row; the freeze rows are kept in results/b1b/superseded.jsonl (user, 2026-12-17/18); a tool entry that did not run (`did_not_run`) or has an error is left out of that tool's pairs.

**Counts.** B1 pairs 608 (breaking in S: 116); B1b cases 184; B3 cases 322 (session-level collection failures 33: the B3 report's definition; >= 90% of tests failing: 33); held-out pairs 300 (release merges 70); cases with an order-dependent failing test 6.

**Release-merge pairs** (held-out; the held-out report states no definition, so the plan's is used): the row's `merge` is true and the commit subject names a release branch or tag (`release`, any case).

**Definitions.** Complete: no failing test missed (visible rule: `missed_visible` empty; B3: every broken test selected, session-level cases by whether the tool's own run shows the error). Share of test time: the selected tests' call-phase time over the universe's. End-to-end share: (selection time + selected-test time) / universe time (END_TO_END.md); ValueRTS with its cold call including the per-base part (B3: its cold call). Differences are ValueRTS minus the other tool: a negative cost difference means ValueRTS is cheaper; a positive safety difference means ValueRTS is complete more often.

**Holm families.** Main (visible rule; A1 and A2 together): 44 tests. Original rule: 28. Sensitivity: 39. A test with no discordant pair (McNemar) or no non-zero difference (Wilcoxon) is not testable and is not in a family.

## A1. Safety (visible rule; main family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A1 B1 ValueRTS vs testmon | 116 | 104 / 9 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 104 (89.7%; 82.8–94.0%) | +7.8 pp [+2.1, +15.3] pp ¹ | 0.0039 | 0.0898 |
| A1 B1 ValueRTS vs NameRTS | 116 | 95 / 18 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 95 (81.9%; 73.9–87.8%) | +15.5 pp [+5.7, +30.1] pp ¹ | <0.0001 | 0.0002 |
| A1 B1 ValueRTS vs EkstaP | 116 | 106 / 7 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 109 (94.0%; 88.1–97.0%) | +3.5 pp [-6.4, +20.0] pp ¹ | 0.3438 | 1.0000 |
| A1 B1 ValueRTS vs traditional rule | 116 | 113 / 0 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 116 (100.0%; 96.8–100.0%) | -2.6 pp [-7.6, +0.0] pp ¹ | 0.2500 | 1.0000 |
| A1 B1b ValueRTS vs testmon | 183 | 180 / 3 / 0 / 0 | 183 (100.0%; 97.9–100.0%) | 180 (98.4%; 95.3–99.4%) | +1.6 pp [+0.0, +3.8] pp | 0.2500 | 1.0000 |
| A1 B1b ValueRTS vs NameRTS | 143 | 132 / 11 / 0 / 0 | 143 (100.0%; 97.4–100.0%) | 132 (92.3%; 86.8–95.7%) | +7.7 pp [+3.5, +12.6] pp | 0.0010 | 0.0244 |
| A1 B1b ValueRTS vs EkstaP | 184 | 180 / 4 / 0 / 0 | 184 (100.0%; 98.0–100.0%) | 180 (97.8%; 94.5–99.2%) | +2.2 pp [+0.5, +4.3] pp | 0.1250 | 1.0000 |
| A1 B1b ValueRTS vs traditional rule | 184 | 184 / 0 / 0 / 0 | 184 (100.0%; 98.0–100.0%) | 184 (100.0%; 98.0–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
| A1 B3 ValueRTS vs testmon | 322 | 255 / 43 / 9 / 15 | 298 (92.5%; 89.1–94.9%) | 264 (82.0%; 77.4–85.8%) | +10.6 pp [+5.6, +15.9] pp | <0.0001 | <0.0001 |
| A1 B3 ValueRTS vs NameRTS | 314 | 238 / 52 / 15 / 9 | 290 (92.4%; 88.9–94.8%) | 253 (80.6%; 75.8–84.6%) | +11.8 pp [+6.3, +17.3] pp | <0.0001 | 0.0002 |
| A1 B3 ValueRTS vs EkstaP | 322 | 293 / 5 / 24 / 0 | 298 (92.5%; 89.1–94.9%) | 317 (98.4%; 96.4–99.3%) | -5.9 pp [-9.9, -2.2] pp | 0.0005 | 0.0147 |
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
| A1 B3 pylint-dev__pylint ValueRTS vs NameRTS | 18 | 11 / 7 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 11 (61.1%; 38.6–79.7%) | +38.9 pp [+11.1, +70.0] pp ¹ | 0.0156 | 0.3281 |
| A1 B3 pylint-dev__pylint ValueRTS vs EkstaP | 18 | 17 / 1 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 17 (94.4%; 74.2–99.0%) | +5.6 pp [+0.0, +13.6] pp ¹ | 1.0000 | 1.0000 |
| A1 B3 pylint-dev__pylint ValueRTS vs traditional rule | 18 | 18 / 0 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 18 (100.0%; 82.4–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 pytest-dev__pytest ValueRTS vs testmon | 8 | 6 / 2 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 6 (75.0%; 40.9–92.8%) | +25.0 pp [+0.0, +50.0] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pytest-dev__pytest ValueRTS vs NameRTS | 0 | – | – | – | – | – | – |
| A1 B3 pytest-dev__pytest ValueRTS vs EkstaP | 8 | 6 / 2 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 6 (75.0%; 40.9–92.8%) | +25.0 pp [+0.0, +50.0] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pytest-dev__pytest ValueRTS vs traditional rule | 8 | 8 / 0 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 8 (100.0%; 67.6–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 sphinx-doc__sphinx ValueRTS vs testmon | 84 | 67 / 1 / 7 / 9 | 68 (81.0%; 71.3–87.9%) | 74 (88.1%; 79.5–93.4%) | -7.1 pp [-14.0, -1.1] pp | 0.0703 | 1.0000 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs NameRTS | 84 | 52 / 16 / 10 / 6 | 68 (81.0%; 71.3–87.9%) | 62 (73.8%; 63.5–82.0%) | +7.1 pp [-4.8, +20.0] pp | 0.3269 | 1.0000 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs EkstaP | 84 | 68 / 0 / 16 / 0 | 68 (81.0%; 71.3–87.9%) | 84 (100.0%; 95.6–100.0%) | -19.1 pp [-28.4, -9.5] pp | <0.0001 | 0.0009 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs traditional rule | 84 | 68 / 0 / 4 / 12 | 68 (81.0%; 71.3–87.9%) | 72 (85.7%; 76.7–91.6%) | -4.8 pp [-10.6, +0.0] pp | 0.1250 | 1.0000 |
| A1 B3 sympy__sympy ValueRTS vs testmon | 123 | 80 / 35 / 2 / 6 | 115 (93.5%; 87.7–96.7%) | 82 (66.7%; 57.9–74.4%) | +26.8 pp [+17.8, +35.9] pp | <0.0001 | <0.0001 |
| A1 B3 sympy__sympy ValueRTS vs NameRTS | 123 | 92 / 23 / 5 / 3 | 115 (93.5%; 87.7–96.7%) | 97 (78.9%; 70.8–85.2%) | +14.6 pp [+5.9, +23.6] pp | 0.0009 | 0.0237 |
| A1 B3 sympy__sympy ValueRTS vs EkstaP | 123 | 113 / 2 / 8 / 0 | 115 (93.5%; 87.7–96.7%) | 121 (98.4%; 94.3–99.6%) | -4.9 pp [-10.9, +0.8] pp | 0.1094 | 1.0000 |
| A1 B3 sympy__sympy ValueRTS vs traditional rule | 123 | 108 / 7 / 7 / 1 | 115 (93.5%; 87.7–96.7%) | 115 (93.5%; 87.7–96.7%) | +0.0 pp [-7.2, +7.0] pp | 1.0000 | 1.0000 |

### A1 under the original rule (its own Holm family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A1 B1 ValueRTS vs testmon | 116 | 93 / 20 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 93 (80.2%; 72.0–86.4%) | +17.2 pp [+8.6, +25.8] pp ¹ | <0.0001 | <0.0001 |
| A1 B1 ValueRTS vs NameRTS | 116 | 95 / 18 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 95 (81.9%; 73.9–87.8%) | +15.5 pp [+5.7, +30.1] pp ¹ | <0.0001 | 0.0002 |
| A1 B1 ValueRTS vs EkstaP | 116 | 106 / 7 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 109 (94.0%; 88.1–97.0%) | +3.5 pp [-6.4, +20.0] pp ¹ | 0.3438 | 1.0000 |
| A1 B1 ValueRTS vs traditional rule | 116 | 113 / 0 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 116 (100.0%; 96.8–100.0%) | -2.6 pp [-7.6, +0.0] pp ¹ | 0.2500 | 1.0000 |
| A1 B1b ValueRTS vs testmon | 183 | 174 / 9 / 0 / 0 | 183 (100.0%; 97.9–100.0%) | 174 (95.1%; 90.9–97.4%) | +4.9 pp [+2.2, +8.2] pp | 0.0039 | 0.0742 |
| A1 B1b ValueRTS vs NameRTS | 143 | 132 / 11 / 0 / 0 | 143 (100.0%; 97.4–100.0%) | 132 (92.3%; 86.8–95.7%) | +7.7 pp [+3.5, +12.6] pp | 0.0010 | 0.0195 |
| A1 B1b ValueRTS vs EkstaP | 184 | 180 / 4 / 0 / 0 | 184 (100.0%; 98.0–100.0%) | 180 (97.8%; 94.5–99.2%) | +2.2 pp [+0.5, +4.3] pp | 0.1250 | 1.0000 |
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
| A2 B1 share ValueRTS vs testmon | 608 | 15.1% / 34.5% | 20.1% / 39.5% | +0.0 pp [-0.5, +1.0] pp ¹ | 239 / 86 / 283 | 0.3215 (approx) | -0.0501 | 1.0000 |
| A2 B1 share ValueRTS vs NameRTS | 607 | 15.2% / 34.6% | 38.5% / 45.0% | +0.0 pp [-3.0, +0.8] pp ¹ | 294 / 72 / 241 | <0.0001 (approx) | -0.3075 | <0.0001 |
| A2 B1 share ValueRTS vs EkstaP | 608 | 15.1% / 34.5% | 100.0% / 84.1% | -63.8 pp [-82.5, -17.2] pp ¹ | 448 / 97 / 63 | <0.0001 (approx) | -0.9137 | <0.0001 |
| A2 B1 share ValueRTS vs traditional rule | 608 | 15.1% / 34.5% | 100.0% / 74.1% | -15.2 pp [-62.2, -0.1] pp ¹ | 355 / 223 / 30 | <0.0001 (approx) | -0.9816 | <0.0001 |
| A2 B1 e2e ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| A2 B1 e2e ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| A2 B1 e2e ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| A2 B1 e2e ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| A2 B1b share ValueRTS vs testmon | 183 | 27.6% / 43.5% | 37.1% / 46.1% | -0.1 pp [-0.5, +0.0] pp | 94 / 27 / 62 | 0.0068 (approx) | -0.2497 | 0.1501 |
| A2 B1b share ValueRTS vs NameRTS | 143 | 21.1% / 37.1% | 47.8% / 49.0% | -9.5 pp [-15.2, -2.9] pp | 99 / 1 / 43 | <0.0001 (approx) | -0.5214 | <0.0001 |
| A2 B1b share ValueRTS vs EkstaP | 184 | 28.2% / 43.8% | 100.0% / 92.9% | -61.4 pp [-73.0, -42.7] pp | 160 / 11 / 13 | <0.0001 (approx) | -0.9061 | <0.0001 |
| A2 B1b share ValueRTS vs traditional rule | 184 | 28.2% / 43.8% | 95.2% / 61.3% | +0.0 pp [+0.0, +0.0] pp | 74 / 87 / 23 | <0.0001 (approx) | -0.825 | <0.0001 |
| A2 B1b e2e ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| A2 B1b e2e ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| A2 B1b e2e ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| A2 B1b e2e ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| A2 B3 share ValueRTS vs testmon | 289 | 24.2% / 39.9% | 24.9% / 37.2% | +0.0 pp [+0.0, +0.3] pp | 110 / 41 / 138 | 0.1380 (approx) | 0.1087 | 1.0000 |
| A2 B3 share ValueRTS vs NameRTS | 314 | 27.2% / 45.1% | 61.1% / 55.9% | -8.1 pp [-13.4, -1.1] pp | 194 / 25 / 95 | <0.0001 (approx) | -0.4107 | <0.0001 |
| A2 B3 share ValueRTS vs EkstaP | 322 | 28.7% / 45.5% | 100.0% / 94.7% | -55.6 pp [-74.6, -28.5] pp | 250 / 63 / 9 | <0.0001 (approx) | -0.9556 | <0.0001 |
| A2 B3 share ValueRTS vs traditional rule | 322 | 28.7% / 45.5% | 100.0% / 68.9% | +0.0 pp [+0.0, +0.0] pp | 138 / 135 / 49 | <0.0001 (approx) | -0.7926 | <0.0001 |
| A2 B3 e2e ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| A2 B3 e2e ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| A2 B3 e2e ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| A2 B3 e2e ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| A2 held-out share ValueRTS vs testmon | 300 | 6.2% / 28.0% | 3.8% / 27.0% | +0.0 pp [+0.0, +6.5] pp ¹ | 67 / 85 / 148 | <0.0001 (approx) | 0.3612 | 0.0001 |
| A2 held-out share ValueRTS vs NameRTS | 300 | 6.2% / 28.0% | 0.0% / 14.3% | +0.0 pp [-0.6, +19.2] pp ¹ | 99 / 65 / 136 | 0.0014 (approx) | 0.2397 | 0.0343 |
| A2 held-out share ValueRTS vs EkstaP | 299 | 6.2% / 27.9% | 100.0% / 74.3% | -48.3 pp [-89.9, +0.0] pp ¹ | 182 / 94 / 23 | <0.0001 (approx) | -0.9288 | <0.0001 |
| A2 held-out share ValueRTS vs traditional rule | 300 | 6.2% / 28.0% | 100.0% / 56.0% | +0.0 pp [-35.5, +0.0] pp ¹ | 116 / 175 / 9 | <0.0001 (approx) | -0.9745 | <0.0001 |
| A2 held-out e2e ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| A2 held-out e2e ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| A2 held-out e2e ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| A2 held-out e2e ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |

### A2 per project (no tests)

| Comparison | Project | n | ValueRTS median | other median | VR lower / equal / higher |
|---|---|---|---|---|---|
| B1 share ValueRTS vs testmon | dask | 50 | 24.4% | 20.5% | 11 / 0 / 39 |
| B1 share ValueRTS vs testmon | datasette | 52 | 86.6% | 93.7% | 37 / 3 / 12 |
| B1 share ValueRTS vs testmon | loguru | 50 | 16.2% | 81.5% | 24 / 5 / 21 |
| B1 share ValueRTS vs testmon | pvlib | 50 | 0.3% | 1.8% | 25 / 20 / 5 |
| B1 share ValueRTS vs testmon | pygments | 52 | 1.9% | 4.7% | 45 / 0 / 7 |
| B1 share ValueRTS vs testmon | pylint | 50 | 18.8% | 39.4% | 10 / 4 / 36 |
| B1 share ValueRTS vs testmon | seaborn | 50 | 12.3% | 26.5% | 22 / 23 / 5 |
| B1 share ValueRTS vs testmon | sphinx | 50 | 20.3% | 19.1% | 12 / 3 / 35 |
| B1 share ValueRTS vs testmon | sqlalchemy | 52 | 2.6% | 28.5% | 18 / 5 / 29 |
| B1 share ValueRTS vs testmon | sqlglot | 52 | 70.9% | 45.4% | 12 / 1 / 39 |
| B1 share ValueRTS vs testmon | sympy | 50 | 4.2% | 3.2% | 10 / 1 / 39 |
| B1 share ValueRTS vs testmon | xarray | 50 | 15.8% | 18.3% | 13 / 21 / 16 |
| B1 share ValueRTS vs NameRTS | dask | 50 | 24.4% | 83.6% | 30 / 8 / 12 |
| B1 share ValueRTS vs NameRTS | datasette | 52 | 86.6% | 77.7% | 22 / 2 / 28 |
| B1 share ValueRTS vs NameRTS | loguru | 50 | 16.2% | 14.3% | 18 / 11 / 21 |
| B1 share ValueRTS vs NameRTS | pvlib | 50 | 0.3% | 0.4% | 18 / 22 / 10 |
| B1 share ValueRTS vs NameRTS | pygments | 52 | 1.9% | 0.0% | 0 / 1 / 51 |
| B1 share ValueRTS vs NameRTS | pylint | 50 | 18.8% | 90.2% | 30 / 4 / 16 |
| B1 share ValueRTS vs NameRTS | seaborn | 50 | 12.3% | 30.1% | 39 / 5 / 6 |
| B1 share ValueRTS vs NameRTS | sphinx | 50 | 20.3% | 61.8% | 35 / 5 / 10 |
| B1 share ValueRTS vs NameRTS | sqlalchemy | 51 | 2.6% | 0.7% | 13 / 0 / 38 |
| B1 share ValueRTS vs NameRTS | sqlglot | 52 | 70.9% | 97.7% | 21 / 2 / 29 |
| B1 share ValueRTS vs NameRTS | sympy | 50 | 4.2% | 48.5% | 35 / 4 / 11 |
| B1 share ValueRTS vs NameRTS | xarray | 50 | 15.8% | 38.0% | 33 / 8 / 9 |
| B1 share ValueRTS vs EkstaP | dask | 50 | 24.4% | 100.0% | 38 / 12 / 0 |
| B1 share ValueRTS vs EkstaP | datasette | 52 | 86.6% | 100.0% | 44 / 8 / 0 |
| B1 share ValueRTS vs EkstaP | loguru | 50 | 16.2% | 95.3% | 29 / 10 / 11 |
| B1 share ValueRTS vs EkstaP | pvlib | 50 | 0.3% | 100.0% | 44 / 6 / 0 |
| B1 share ValueRTS vs EkstaP | pygments | 52 | 1.9% | 0.0% | 2 / 1 / 49 |
| B1 share ValueRTS vs EkstaP | pylint | 50 | 18.8% | 100.0% | 41 / 9 / 0 |
| B1 share ValueRTS vs EkstaP | seaborn | 50 | 12.3% | 100.0% | 44 / 6 / 0 |
| B1 share ValueRTS vs EkstaP | sphinx | 50 | 20.3% | 100.0% | 43 / 6 / 1 |
| B1 share ValueRTS vs EkstaP | sqlalchemy | 52 | 2.6% | 100.0% | 40 / 10 / 2 |
| B1 share ValueRTS vs EkstaP | sqlglot | 52 | 70.9% | 100.0% | 40 / 12 / 0 |
| B1 share ValueRTS vs EkstaP | sympy | 50 | 4.2% | 100.0% | 44 / 6 / 0 |
| B1 share ValueRTS vs EkstaP | xarray | 50 | 15.8% | 100.0% | 39 / 11 / 0 |
| B1 share ValueRTS vs traditional rule | dask | 50 | 24.4% | 100.0% | 18 / 26 / 6 |
| B1 share ValueRTS vs traditional rule | datasette | 52 | 86.6% | 100.0% | 28 / 17 / 7 |
| B1 share ValueRTS vs traditional rule | loguru | 50 | 16.2% | 100.0% | 27 / 22 / 1 |
| B1 share ValueRTS vs traditional rule | pvlib | 50 | 0.3% | 100.0% | 32 / 18 / 0 |
| B1 share ValueRTS vs traditional rule | pygments | 52 | 1.9% | 100.0% | 45 / 7 / 0 |
| B1 share ValueRTS vs traditional rule | pylint | 50 | 18.8% | 100.0% | 23 / 25 / 2 |
| B1 share ValueRTS vs traditional rule | seaborn | 50 | 12.3% | 100.0% | 26 / 24 / 0 |
| B1 share ValueRTS vs traditional rule | sphinx | 50 | 20.3% | 100.0% | 41 / 9 / 0 |
| B1 share ValueRTS vs traditional rule | sqlalchemy | 52 | 2.6% | 100.0% | 27 / 23 / 2 |
| B1 share ValueRTS vs traditional rule | sqlglot | 52 | 70.9% | 100.0% | 34 / 18 / 0 |
| B1 share ValueRTS vs traditional rule | sympy | 50 | 4.2% | 100.0% | 32 / 6 / 12 |
| B1 share ValueRTS vs traditional rule | xarray | 50 | 15.8% | 100.0% | 22 / 28 / 0 |
| B1b share ValueRTS vs testmon | mwaskom__seaborn | 9 | 6.2% | 6.2% | 0 / 9 / 0 |
| B1b share ValueRTS vs testmon | pydata__xarray | 37 | 10.5% | 17.6% | 10 / 18 / 9 |
| B1b share ValueRTS vs testmon | pylint-dev__pylint | 21 | 99.4% | 63.4% | 1 / 0 / 20 |
| B1b share ValueRTS vs testmon | pytest-dev__pytest | 6 | 96.5% | 65.5% | 0 / 0 / 6 |
| B1b share ValueRTS vs testmon | sphinx-doc__sphinx | 85 | 34.1% | 48.3% | 77 / 0 / 8 |
| B1b share ValueRTS vs testmon | sympy__sympy | 25 | 1.5% | 1.2% | 6 / 0 / 19 |
| B1b share ValueRTS vs NameRTS | mwaskom__seaborn | 9 | 6.2% | 8.1% | 9 / 0 / 0 |
| B1b share ValueRTS vs NameRTS | pydata__xarray | 34 | 10.5% | 36.5% | 27 / 0 / 7 |
| B1b share ValueRTS vs NameRTS | pylint-dev__pylint | 11 | 99.4% | 92.7% | 4 / 0 / 7 |
| B1b share ValueRTS vs NameRTS | sphinx-doc__sphinx | 64 | 32.5% | 63.5% | 43 / 1 / 20 |
| B1b share ValueRTS vs NameRTS | sympy__sympy | 25 | 1.5% | 2.3% | 16 / 0 / 9 |
| B1b share ValueRTS vs EkstaP | mwaskom__seaborn | 9 | 6.2% | 99.4% | 9 / 0 / 0 |
| B1b share ValueRTS vs EkstaP | pydata__xarray | 37 | 10.5% | 100.0% | 29 / 8 / 0 |
| B1b share ValueRTS vs EkstaP | pylint-dev__pylint | 21 | 99.4% | 100.0% | 17 / 2 / 2 |
| B1b share ValueRTS vs EkstaP | pytest-dev__pytest | 7 | 100.0% | 80.9% | 2 / 0 / 5 |
| B1b share ValueRTS vs EkstaP | sphinx-doc__sphinx | 85 | 34.1% | 100.0% | 81 / 1 / 3 |
| B1b share ValueRTS vs EkstaP | sympy__sympy | 25 | 1.5% | 100.0% | 22 / 0 / 3 |
| B1b share ValueRTS vs traditional rule | mwaskom__seaborn | 9 | 6.2% | 6.2% | 0 / 9 / 0 |
| B1b share ValueRTS vs traditional rule | pydata__xarray | 37 | 10.5% | 19.7% | 9 / 28 / 0 |
| B1b share ValueRTS vs traditional rule | pylint-dev__pylint | 21 | 99.4% | 100.0% | 14 / 6 / 1 |
| B1b share ValueRTS vs traditional rule | pytest-dev__pytest | 7 | 100.0% | 100.0% | 0 / 5 / 2 |
| B1b share ValueRTS vs traditional rule | sphinx-doc__sphinx | 85 | 34.1% | 95.9% | 40 / 39 / 6 |
| B1b share ValueRTS vs traditional rule | sympy__sympy | 25 | 1.5% | 26.2% | 11 / 0 / 14 |
| B3 share ValueRTS vs testmon | mwaskom__seaborn | 15 | 4.3% | 4.2% | 5 / 8 / 2 |
| B3 share ValueRTS vs testmon | pydata__xarray | 65 | 12.3% | 54.7% | 23 / 33 / 9 |
| B3 share ValueRTS vs testmon | pylint-dev__pylint | 15 | 99.4% | 62.8% | 0 / 0 / 15 |
| B3 share ValueRTS vs testmon | pytest-dev__pytest | 5 | 34.2% | 21.2% | 0 / 0 / 5 |
| B3 share ValueRTS vs testmon | sphinx-doc__sphinx | 82 | 31.0% | 46.0% | 69 / 0 / 13 |
| B3 share ValueRTS vs testmon | sympy__sympy | 107 | 2.9% | 1.0% | 13 / 0 / 94 |
| B3 share ValueRTS vs NameRTS | mwaskom__seaborn | 15 | 4.3% | 4.4% | 11 / 2 / 2 |
| B3 share ValueRTS vs NameRTS | pydata__xarray | 74 | 28.7% | 62.4% | 57 / 3 / 14 |
| B3 share ValueRTS vs NameRTS | pylint-dev__pylint | 18 | 99.5% | 90.3% | 1 / 0 / 17 |
| B3 share ValueRTS vs NameRTS | sphinx-doc__sphinx | 84 | 31.2% | 68.5% | 59 / 0 / 25 |
| B3 share ValueRTS vs NameRTS | sympy__sympy | 123 | 3.4% | 53.4% | 66 / 20 / 37 |
| B3 share ValueRTS vs EkstaP | mwaskom__seaborn | 15 | 4.3% | 99.2% | 12 / 3 / 0 |
| B3 share ValueRTS vs EkstaP | pydata__xarray | 74 | 28.7% | 100.0% | 57 / 17 / 0 |
| B3 share ValueRTS vs EkstaP | pylint-dev__pylint | 18 | 99.5% | 100.0% | 13 / 3 / 2 |
| B3 share ValueRTS vs EkstaP | pytest-dev__pytest | 8 | 67.1% | 80.5% | 4 / 0 / 4 |
| B3 share ValueRTS vs EkstaP | sphinx-doc__sphinx | 84 | 31.2% | 100.0% | 75 / 8 / 1 |
| B3 share ValueRTS vs EkstaP | sympy__sympy | 123 | 3.4% | 100.0% | 89 / 32 / 2 |
| B3 share ValueRTS vs traditional rule | mwaskom__seaborn | 15 | 4.3% | 100.0% | 6 / 9 / 0 |
| B3 share ValueRTS vs traditional rule | pydata__xarray | 74 | 28.7% | 100.0% | 29 / 45 / 0 |
| B3 share ValueRTS vs traditional rule | pylint-dev__pylint | 18 | 99.5% | 100.0% | 12 / 6 / 0 |
| B3 share ValueRTS vs traditional rule | pytest-dev__pytest | 8 | 67.1% | 100.0% | 1 / 5 / 2 |
| B3 share ValueRTS vs traditional rule | sphinx-doc__sphinx | 84 | 31.2% | 100.0% | 42 / 38 / 4 |
| B3 share ValueRTS vs traditional rule | sympy__sympy | 123 | 3.4% | 100.0% | 48 / 32 / 43 |
| held-out share ValueRTS vs testmon | boto3 | 50 | 100.0% | 93.2% | 0 / 1 / 49 |
| held-out share ValueRTS vs testmon | fsspec | 50 | 5.7% | 0.1% | 4 / 0 / 46 |
| held-out share ValueRTS vs testmon | networkx | 50 | 0.0% | 0.0% | 14 / 30 / 6 |
| held-out share ValueRTS vs testmon | packaging | 50 | 7.2% | 9.3% | 13 / 17 / 20 |
| held-out share ValueRTS vs testmon | s3transfer | 50 | 6.6% | 0.1% | 14 / 13 / 23 |
| held-out share ValueRTS vs testmon | urllib3 | 50 | 0.9% | 26.3% | 22 / 24 / 4 |
| held-out share ValueRTS vs NameRTS | boto3 | 50 | 100.0% | 0.0% | 0 / 1 / 49 |
| held-out share ValueRTS vs NameRTS | fsspec | 50 | 5.7% | 14.5% | 18 / 0 / 32 |
| held-out share ValueRTS vs NameRTS | networkx | 50 | 0.0% | 0.0% | 3 / 27 / 20 |
| held-out share ValueRTS vs NameRTS | packaging | 50 | 7.2% | 15.0% | 39 / 11 / 0 |
| held-out share ValueRTS vs NameRTS | s3transfer | 50 | 6.6% | 0.0% | 11 / 13 / 26 |
| held-out share ValueRTS vs NameRTS | urllib3 | 50 | 0.9% | 26.0% | 28 / 13 / 9 |
| held-out share ValueRTS vs EkstaP | boto3 | 50 | 100.0% | 100.0% | 0 / 50 / 0 |
| held-out share ValueRTS vs EkstaP | fsspec | 50 | 5.7% | 98.1% | 42 / 0 / 8 |
| held-out share ValueRTS vs EkstaP | networkx | 50 | 0.0% | 0.0% | 12 / 25 / 13 |
| held-out share ValueRTS vs EkstaP | packaging | 50 | 7.2% | 100.0% | 45 / 5 / 0 |
| held-out share ValueRTS vs EkstaP | s3transfer | 50 | 6.6% | 100.0% | 42 / 8 / 0 |
| held-out share ValueRTS vs EkstaP | urllib3 | 49 | 0.7% | 100.0% | 41 / 6 / 2 |
| held-out share ValueRTS vs traditional rule | boto3 | 50 | 100.0% | 100.0% | 0 / 50 / 0 |
| held-out share ValueRTS vs traditional rule | fsspec | 50 | 5.7% | 6.2% | 13 / 35 / 2 |
| held-out share ValueRTS vs traditional rule | networkx | 50 | 0.0% | 0.0% | 19 / 31 / 0 |
| held-out share ValueRTS vs traditional rule | packaging | 50 | 7.2% | 63.0% | 25 / 21 / 4 |
| held-out share ValueRTS vs traditional rule | s3transfer | 50 | 6.6% | 100.0% | 39 / 10 / 1 |
| held-out share ValueRTS vs traditional rule | urllib3 | 50 | 0.9% | 54.8% | 20 / 28 / 2 |

## A4. Sensitivity (its own Holm family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| B1 order-dependent tests excluded, safety, ValueRTS vs testmon | 116 | 108 / 8 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 108 (93.1%; 87.0–96.5%) | +6.9 pp [+1.0, +14.9] pp ¹ | 0.0078 | 0.1172 |
| B3 order-dependent tests excluded, safety, ValueRTS vs testmon | 322 | 255 / 43 / 9 / 15 | 298 (92.5%; 89.1–94.9%) | 264 (82.0%; 77.4–85.8%) | +10.6 pp [+5.6, +15.9] pp | <0.0001 | <0.0001 |
| B3 without session-level cases, safety, ValueRTS vs testmon | 289 | 222 / 43 / 9 / 15 | 265 (91.7%; 87.9–94.4%) | 231 (79.9%; 74.9–84.1%) | +11.8 pp [+6.2, +17.6] pp | <0.0001 | <0.0001 |
| B1 order-dependent tests excluded, safety, ValueRTS vs NameRTS | 116 | 98 / 18 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 98 (84.5%; 76.8–90.0%) | +15.5 pp [+5.7, +30.1] pp ¹ | <0.0001 | 0.0002 |
| B3 order-dependent tests excluded, safety, ValueRTS vs NameRTS | 314 | 239 / 51 / 15 / 9 | 290 (92.4%; 88.9–94.8%) | 254 (80.9%; 76.2–84.9%) | +11.5 pp [+6.1, +17.0] pp | <0.0001 | 0.0002 |
| B3 without session-level cases, safety, ValueRTS vs NameRTS | 284 | 219 / 41 / 15 / 9 | 260 (91.5%; 87.7–94.3%) | 234 (82.4%; 77.5–86.4%) | +9.2 pp [+3.5, +15.2] pp | 0.0007 | 0.0117 |
| B1 order-dependent tests excluded, safety, ValueRTS vs EkstaP | 116 | 109 / 7 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 109 (94.0%; 88.1–97.0%) | +6.0 pp [+0.0, +21.2] pp ¹ | 0.0156 | 0.2188 |
| B3 order-dependent tests excluded, safety, ValueRTS vs EkstaP | 322 | 293 / 5 / 24 / 0 | 298 (92.5%; 89.1–94.9%) | 317 (98.4%; 96.4–99.3%) | -5.9 pp [-9.9, -2.2] pp | 0.0005 | 0.0108 |
| B3 without session-level cases, safety, ValueRTS vs EkstaP | 289 | 260 / 5 / 24 / 0 | 265 (91.7%; 87.9–94.4%) | 284 (98.3%; 96.0–99.3%) | -6.6 pp [-11.0, -2.5] pp | 0.0005 | 0.0108 |
| B1 order-dependent tests excluded, safety, ValueRTS vs traditional rule | 116 | 116 / 0 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 116 (100.0%; 96.8–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| B3 order-dependent tests excluded, safety, ValueRTS vs traditional rule | 322 | 291 / 7 / 11 / 13 | 298 (92.5%; 89.1–94.9%) | 302 (93.8%; 90.6–95.9%) | -1.2 pp [-4.4, +1.8] pp | 0.4807 | 1.0000 |
| B3 without session-level cases, safety, ValueRTS vs traditional rule | 289 | 258 / 7 / 11 / 13 | 265 (91.7%; 87.9–94.4%) | 269 (93.1%; 89.5–95.5%) | -1.4 pp [-4.9, +1.9] pp | 0.4807 | 1.0000 |

| Comparison | n | ValueRTS median / mean | other median / mean | median difference (95% bootstrap) | VR lower / equal / higher | Wilcoxon p (method) | rank-biserial | Holm p |
|---|---|---|---|---|---|---|---|---|
| B1 breaking pairs only, share, ValueRTS vs testmon | 116 | 47.4% / 51.2% | 32.2% / 43.3% | +1.0 pp [-0.2, +4.3] pp ¹ | 40 / 7 / 69 | 0.0169 (approx) | 0.2637 | 0.2188 |
| B1 per-project medians, share, ValueRTS vs testmon | 12 projects | – | – | – | 8 / 0 / 4 | 0.1294 (exact) | -0.5128 | 1.0000 |
| held-out per-project medians, share, ValueRTS vs testmon | 6 projects | – | – | – | 3 / 0 / 3 | 0.8438 (exact) | 0.1429 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| B1 per-project medians, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| held-out per-project medians, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| B3 without session-level cases, share, ValueRTS vs testmon | 289 | 24.2% / 39.9% | 24.9% / 37.2% | +0.0 pp [+0.0, +0.3] pp | 110 / 41 / 138 | 0.1380 (approx) | 0.1087 | 1.0000 |
| held-out without release merges, share, ValueRTS vs testmon | 230 | 5.5% / 14.4% | 0.7% / 15.0% | +0.0 pp [+0.0, +5.5] pp ¹ | 65 / 85 / 80 | 0.5129 (approx) | 0.0626 | 1.0000 |
| held-out without fsspec, share, ValueRTS vs testmon | 250 | 7.0% / 31.0% | 8.4% / 30.9% | +0.0 pp [+0.0, +6.6] pp ¹ | 63 / 85 / 102 | 0.0164 (approx) | 0.2153 | 0.2188 |
| held-out without release merges and fsspec, share, ValueRTS vs testmon | 180 | 0.2% / 14.8% | 2.7% / 17.1% | +0.0 pp [+0.0, +0.0] pp ¹ | 61 / 85 / 34 | 0.0005 (approx) | -0.4088 | 0.0108 |
| B3 without session-level cases, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| held-out without release merges, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| held-out without fsspec, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| held-out without release merges and fsspec, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| B1 breaking pairs only, share, ValueRTS vs NameRTS | 116 | 47.4% / 51.2% | 77.9% / 60.3% | +0.0 pp [-5.3, +0.9] pp ¹ | 56 / 11 / 49 | 0.0186 (approx) | -0.2645 | 0.2188 |
| B1 per-project medians, share, ValueRTS vs NameRTS | 12 projects | – | – | – | 8 / 0 / 4 | 0.0522 (exact) | -0.641 | 0.5225 |
| held-out per-project medians, share, ValueRTS vs NameRTS | 6 projects | – | – | – | 3 / 1 / 2 | 0.8125 (exact) | -0.2 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| B1 per-project medians, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| held-out per-project medians, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| B3 without session-level cases, share, ValueRTS vs NameRTS | 284 | 22.0% / 39.6% | 65.2% / 56.9% | -11.9 pp [-17.1, -4.5] pp | 194 / 18 / 72 | <0.0001 (approx) | -0.5901 | <0.0001 |
| held-out without release merges, share, ValueRTS vs NameRTS | 230 | 5.5% / 14.4% | 0.7% / 18.2% | +0.0 pp [-1.1, +0.0] pp ¹ | 98 / 65 / 67 | <0.0001 (approx) | -0.3497 | 0.0022 |
| held-out without fsspec, share, ValueRTS vs NameRTS | 250 | 7.0% / 31.0% | 0.0% / 14.0% | +0.0 pp [-0.7, +100.0] pp ¹ | 81 / 65 / 104 | 0.0005 (approx) | 0.2939 | 0.0108 |
| held-out without release merges and fsspec, share, ValueRTS vs NameRTS | 180 | 0.2% / 14.8% | 0.1% / 18.9% | +0.0 pp [-3.1, +0.0] pp ¹ | 80 / 65 / 35 | <0.0001 (approx) | -0.5354 | <0.0001 |
| B3 without session-level cases, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| held-out without release merges, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| held-out without fsspec, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| held-out without release merges and fsspec, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| B1 breaking pairs only, share, ValueRTS vs EkstaP | 116 | 47.4% / 51.2% | 100.0% / 92.8% | -32.5 pp [-70.9, -6.0] pp ¹ | 86 / 21 / 9 | <0.0001 (approx) | -0.9044 | <0.0001 |
| B1 per-project medians, share, ValueRTS vs EkstaP | 12 projects | – | – | – | 11 / 0 / 1 | 0.0010 (exact) | -0.9744 | 0.0156 |
| held-out per-project medians, share, ValueRTS vs EkstaP | 6 projects | – | – | – | 4 / 2 / 0 | 0.1250 (exact) | -1.0 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| B1 per-project medians, e2e, ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| held-out per-project medians, e2e, ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| B3 without session-level cases, share, ValueRTS vs EkstaP | 289 | 24.2% / 39.9% | 100.0% / 94.3% | -71.1 pp [-85.3, -50.0] pp | 247 / 35 / 7 | <0.0001 (approx) | -0.9624 | <0.0001 |
| held-out without release merges, share, ValueRTS vs EkstaP | 229 | 5.5% / 14.3% | 98.3% / 66.4% | -74.3 pp [-87.8, +0.0] pp ¹ | 160 / 46 / 23 | <0.0001 (approx) | -0.9159 | <0.0001 |
| held-out without fsspec, share, ValueRTS vs EkstaP | 249 | 7.0% / 30.9% | 100.0% / 73.0% | -23.7 pp [-88.0, +0.0] pp ¹ | 140 / 94 / 15 | <0.0001 (approx) | -0.9272 | <0.0001 |
| held-out without release merges and fsspec, share, ValueRTS vs EkstaP | 179 | 0.1% / 14.6% | 100.0% / 62.4% | -48.8 pp [-87.2, +0.0] pp ¹ | 118 / 46 / 15 | <0.0001 (approx) | -0.9111 | <0.0001 |
| B3 without session-level cases, e2e, ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| held-out without release merges, e2e, ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| held-out without fsspec, e2e, ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| held-out without release merges and fsspec, e2e, ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| B1 breaking pairs only, share, ValueRTS vs traditional rule | 116 | 47.4% / 51.2% | 100.0% / 88.1% | -22.1 pp [-49.3, -1.4] pp ¹ | 79 / 34 / 3 | <0.0001 (approx) | -0.9941 | <0.0001 |
| B1 per-project medians, share, ValueRTS vs traditional rule | 12 projects | – | – | – | 12 / 0 / 0 | 0.0005 (exact) | -1.0 | 0.0107 |
| held-out per-project medians, share, ValueRTS vs traditional rule | 6 projects | – | – | – | 5 / 1 / 0 | 0.0625 (exact) | -1.0 | 0.5625 |
| B1 breaking pairs only, e2e, ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| B1 per-project medians, e2e, ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| held-out per-project medians, e2e, ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| B3 without session-level cases, share, ValueRTS vs traditional rule | 289 | 24.2% / 39.9% | 100.0% / 65.9% | +0.0 pp [-0.6, +0.0] pp | 137 / 105 / 47 | <0.0001 (approx) | -0.8051 | <0.0001 |
| held-out without release merges, share, ValueRTS vs traditional rule | 230 | 5.5% / 14.4% | 10.2% / 42.6% | +0.0 pp [-3.8, +0.0] pp ¹ | 94 / 127 / 9 | <0.0001 (approx) | -0.9625 | <0.0001 |
| held-out without fsspec, share, ValueRTS vs traditional rule | 250 | 7.0% / 31.0% | 100.0% / 60.6% | +0.0 pp [-44.1, +0.0] pp ¹ | 103 / 140 / 7 | <0.0001 (approx) | -0.9792 | <0.0001 |
| held-out without release merges and fsspec, share, ValueRTS vs traditional rule | 180 | 0.2% / 14.8% | 17.5% / 45.2% | +0.0 pp [-15.1, +0.0] pp ¹ | 81 / 92 / 7 | <0.0001 (approx) | -0.9676 | <0.0001 |
| B3 without session-level cases, e2e, ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| held-out without release merges, e2e, ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| held-out without fsspec, e2e, ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| held-out without release merges and fsspec, e2e, ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |

## Exploratory (no tests)

B3 without the cases where at least 90% of the universe's tests fail (33 left out, 289 kept): complete (visible rule) ValueRTS 265 of 289; testmon 231 of 289; NameRTS 234 of 284; EkstaP 284 of 289; traditional rule 269 of 289; median share of test time ValueRTS 24.2%; testmon 24.9%; NameRTS 65.2%; EkstaP 100.0%; traditional rule 100.0%.

## Every tool, descriptive

| Bench | Tool | complete (visible) | share median / mean | e2e median / mean |
|---|---|---|---|---|
| B1 | ValueRTS | 605 of 608 | 15.1% / 34.5% (n 608) | – / – (n 0) |
| B1 | testmon | 596 of 608 | 20.1% / 39.5% (n 608) | – / – (n 0) |
| B1 | NameRTS | 586 of 607 | 38.5% / 45.0% (n 607) | – / – (n 0) |
| B1 | EkstaP | 601 of 608 | 100.0% / 84.1% (n 608) | – / – (n 0) |
| B1 | traditional rule | 608 of 608 | 100.0% / 74.1% (n 608) | – / – (n 0) |
| B1b | ValueRTS | 184 of 184 | 28.2% / 43.8% (n 184) | – / – (n 0) |
| B1b | testmon | 180 of 183 | 37.1% / 46.1% (n 183) | – / – (n 0) |
| B1b | NameRTS | 132 of 143 | 47.8% / 49.0% (n 143) | – / – (n 0) |
| B1b | EkstaP | 180 of 184 | 100.0% / 92.9% (n 184) | – / – (n 0) |
| B1b | traditional rule | 184 of 184 | 95.2% / 61.3% (n 184) | – / – (n 0) |
| B3 | ValueRTS | 298 of 322 | 28.7% / 45.5% (n 322) | – / – (n 0) |
| B3 | testmon | 264 of 322 | 24.9% / 37.2% (n 289) | – / – (n 0) |
| B3 | NameRTS | 253 of 314 | 61.1% / 55.9% (n 314) | – / – (n 0) |
| B3 | EkstaP | 317 of 322 | 100.0% / 94.7% (n 322) | – / – (n 0) |
| B3 | traditional rule | 302 of 322 | 100.0% / 68.9% (n 322) | – / – (n 0) |
| held-out | ValueRTS | – | 6.2% / 28.0% (n 300) | – / – (n 0) |
| held-out | testmon | – | 3.8% / 27.0% (n 300) | – / – (n 0) |
| held-out | NameRTS | – | 0.0% / 14.3% (n 300) | – / – (n 0) |
| held-out | EkstaP | – | 100.0% / 74.3% (n 299) | – / – (n 0) |
| held-out | traditional rule | – | 100.0% / 56.0% (n 300) | – / – (n 0) |
