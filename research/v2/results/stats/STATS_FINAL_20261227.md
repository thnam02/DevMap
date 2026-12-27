# Statistics on the headline comparisons (final rows)

**One entry added (user, 2026-12-27).** As STATS_FINAL.md (25 Dec), plus testmon's entry for B1b `pytest-dev__pytest-11125`, scenario R (stored as "not installed"): 3,309 tests selected, 98.3% of test time, 0 failing tests missed (original rule 0), from `results/b1b/testmon-11125-trial-20261227/result.json`. Written by `stats_final_20261227.py`, which runs `stats_final.py` unchanged. No stored row was changed.

**Scoring rule: the visible rule (`missed_visible`) is the main figure; the original rule (`missed`) beside it in brackets [orig. …] in the main A1 tables, and in full in its own Holm family below.**

Written 2026-12-27T04:07:56Z by `research/v2/stats_final.py` (stats_ab.py's own part_a and write_a, unchanged, on the final rows) from the stored rows only (no tool or test run, no row changed). Plan: results/stats/PLAN.md (2082bae9; amendments 4b55a782), fixed before any number was computed. Environment: a separate venv for these scripts only, Python 3.12.3, scipy 1.18.1, numpy 2.5.5. Bootstrap: 10,000 resamples, seed 20261217, percentile intervals, clusters as in the plan. ¹ fewer than 20 clusters: percentile cluster-bootstrap intervals tend to be too narrow with this few clusters.

**Rows (final).** The paper's case set (stats_ab.load: B1 608 pairs, B1b 184, B3 322, held-out 300), one row per case as paper_numbers_20261224.load_paper reads it: **ValueRTS** = the v2.6.0 default rows (Track E, `rerun-v2.6.0`), whose selections equal the final tool's (cases without one: 0); **testmon** = the 24 Dec re-recorded entries substituted (cwdguard-20261224: B1 datasette 52, B1b sphinx-doc__sphinx 85, B1b pylint-dev__pylint 1, B3 sphinx-doc__sphinx 84; other fields differing from the counted row: 0; B1 dask's 2 short pairs as recorded); **NameRTS** = the final rows (isolated entry where the pair has one: B1 S 378, B1 F 378, B1b R 131, B3 A 173, held-out S 300, held-out F 300); **EkstaP, traditional rule** = the counted entries. A tool entry that did not run or has an error is left out of that tool's pairs.

**Counts.** B1 pairs 608 (breaking in S: 116); B1b cases 184; B3 cases 322 (session-level collection failures 33: the B3 report's definition; >= 90% of tests failing: 33); held-out pairs 300 (release merges 70); cases with an order-dependent failing test 6.

**Release-merge pairs** (held-out; the held-out report states no definition, so the plan's is used): the row's `merge` is true and the commit subject names a release branch or tag (`release`, any case).

**Definitions.** Complete: no failing test missed (visible rule: `missed_visible` empty; B3: every broken test selected, session-level cases by whether the tool's own run shows the error). Share of test time: the selected tests' call-phase time over the universe's. End-to-end share: (selection time + selected-test time) / universe time (PLAN "Cost"); final times, see below. Differences are ValueRTS minus the other tool: a negative cost difference means ValueRTS is cheaper; a positive safety difference means ValueRTS is complete more often.

**End-to-end, final times** (B1 scenario S only): ValueRTS = the first selection after a v2.6.2 recording (`results/papercheck1224/e2e_final_rows.jsonl`, block E20261224T092109Z, 608 items, `select.first_s`) + the Track E row's `test_s`, over its `universe_s`; testmon = Track F's selection time (datasette's 52: `tm_ds_timing_rows.jsonl`, block M20261224T184118Z, 52 items) + the re-recorded `test_s`, over the v2.5.1 row's `universe_s` (as `results/trackf_e2e_final.json`; check: ValueRTS median/mean 23.58% / 38.01% n 608, testmon 20.02% / 39.28% n 608; equal to the json: True). **Inferred input:** NameRTS, EkstaP and the traditional rule have no final-condition time; their B1 end-to-end shares are their stored ones (`end_to_end.ratio` on the final row; the traditional rule has no selection time), set against ValueRTS's final time. **B1b, B3 and held-out have no final-tool end-to-end time** (Track E's selection times are timing_unusable; the final timing block covers B1 S only), so their A2 end-to-end tests are not testable and are not in the family (PLAN section 2, Holm). PLAN's "cold incl. base" variant is not used: the final tool's first selection after a recording is the timed final setting (TRACKF_E2E_FINAL.md).

**Holm families.** Main (visible rule; A1 and A2 together): 48 tests. Original rule: 28. Sensitivity: 47. A test with no discordant pair (McNemar) or no non-zero difference (Wilcoxon) is not testable and is not in a family. STATS.md (v2.5.1 rows, stored times): main 60, original 28, sensitivity 67. The main family here is the plan's family (A1 + A2 share + A2 e2e) on the final rows: the 12 e2e tests without a final time are not testable.

## A1. Safety (visible rule; main family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A1 B1 ValueRTS vs testmon | 116 | 103 / 10 / 0 / 3 | 113 (97.4%; 92.7–99.1%) [orig. 113] | 103 (88.8%; 81.8–93.3%) [orig. 92] | +8.6 pp [+3.2, +16.4] pp ¹ | 0.0020 | 0.0430 [orig. <0.0001] |
| A1 B1 ValueRTS vs NameRTS | 116 | 96 / 17 / 0 / 3 | 113 (97.4%; 92.7–99.1%) [orig. 113] | 96 (82.8%; 74.9–88.5%) [orig. 96] | +14.7 pp [+4.9, +29.6] pp ¹ | <0.0001 | 0.0005 [orig. 0.0004] |
| A1 B1 ValueRTS vs EkstaP | 116 | 106 / 7 / 3 / 0 | 113 (97.4%; 92.7–99.1%) [orig. 113] | 109 (94.0%; 88.1–97.0%) [orig. 109] | +3.5 pp [-6.4, +20.0] pp ¹ | 0.3438 | 1.0000 [orig. 1.0000] |
| A1 B1 ValueRTS vs traditional rule | 116 | 113 / 0 / 3 / 0 | 113 (97.4%; 92.7–99.1%) [orig. 113] | 116 (100.0%; 96.8–100.0%) [orig. 116] | -2.6 pp [-7.6, +0.0] pp ¹ | 0.2500 | 1.0000 [orig. 1.0000] |
| A1 B1b ValueRTS vs testmon | 184 | 181 / 3 / 0 / 0 | 184 (100.0%; 98.0–100.0%) [orig. 184] | 181 (98.4%; 95.3–99.4%) [orig. 175] | +1.6 pp [+0.0, +3.8] pp | 0.2500 | 1.0000 [orig. 0.0742] |
| A1 B1b ValueRTS vs NameRTS | 167 | 155 / 12 / 0 / 0 | 167 (100.0%; 97.8–100.0%) [orig. 167] | 155 (92.8%; 87.9–95.8%) [orig. 155] | +7.2 pp [+3.6, +11.4] pp | 0.0005 | 0.0127 [orig. 0.0103] |
| A1 B1b ValueRTS vs EkstaP | 184 | 180 / 4 / 0 / 0 | 184 (100.0%; 98.0–100.0%) [orig. 184] | 180 (97.8%; 94.5–99.2%) [orig. 180] | +2.2 pp [+0.5, +4.3] pp | 0.1250 | 1.0000 [orig. 1.0000] |
| A1 B1b ValueRTS vs traditional rule | 184 | 184 / 0 / 0 / 0 | 184 (100.0%; 98.0–100.0%) [orig. 184] | 184 (100.0%; 98.0–100.0%) [orig. 184] | +0.0 pp [+0.0, +0.0] pp | – | – [orig. –] |
| A1 B3 ValueRTS vs testmon | 322 | 251 / 47 / 9 / 15 | 298 (92.5%; 89.1–94.9%) [orig. 298] | 260 (80.7%; 76.1–84.7%) [orig. 254] | +11.8 pp [+7.0, +16.9] pp | <0.0001 | <0.0001 [orig. <0.0001] |
| A1 B3 ValueRTS vs NameRTS | 314 | 238 / 52 / 17 / 7 | 290 (92.4%; 88.9–94.8%) [orig. 290] | 255 (81.2%; 76.5–85.1%) [orig. 243] | +11.2 pp [+5.4, +16.9] pp | <0.0001 | 0.0008 [orig. <0.0001] |
| A1 B3 ValueRTS vs EkstaP | 322 | 293 / 5 / 24 / 0 | 298 (92.5%; 89.1–94.9%) [orig. 298] | 317 (98.4%; 96.4–99.3%) [orig. 317] | -5.9 pp [-9.9, -2.2] pp | 0.0005 | 0.0137 [orig. 0.0109] |
| A1 B3 ValueRTS vs traditional rule | 322 | 291 / 7 / 11 / 13 | 298 (92.5%; 89.1–94.9%) [orig. 298] | 302 (93.8%; 90.6–95.9%) [orig. 302] | -1.2 pp [-4.4, +1.8] pp | 0.4807 | 1.0000 [orig. 1.0000] |

### A1, B3 per project (visible rule; main family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A1 B3 mwaskom__seaborn ValueRTS vs testmon | 15 | 13 / 2 / 0 / 0 | 15 (100.0%; 79.6–100.0%) [orig. 15] | 13 (86.7%; 62.1–96.3%) [orig. 13] | +13.3 pp [+0.0, +28.6] pp ¹ | 0.5000 | 1.0000 [orig. 1.0000] |
| A1 B3 mwaskom__seaborn ValueRTS vs NameRTS | 15 | 14 / 1 / 0 / 0 | 15 (100.0%; 79.6–100.0%) [orig. 15] | 14 (93.3%; 70.2–98.8%) [orig. 14] | +6.7 pp [+0.0, +15.0] pp ¹ | 1.0000 | 1.0000 [orig. 1.0000] |
| A1 B3 mwaskom__seaborn ValueRTS vs EkstaP | 15 | 15 / 0 / 0 / 0 | 15 (100.0%; 79.6–100.0%) [orig. 15] | 15 (100.0%; 79.6–100.0%) [orig. 15] | +0.0 pp [+0.0, +0.0] pp ¹ | – | – [orig. –] |
| A1 B3 mwaskom__seaborn ValueRTS vs traditional rule | 15 | 15 / 0 / 0 / 0 | 15 (100.0%; 79.6–100.0%) [orig. 15] | 15 (100.0%; 79.6–100.0%) [orig. 15] | +0.0 pp [+0.0, +0.0] pp ¹ | – | – [orig. –] |
| A1 B3 pydata__xarray ValueRTS vs testmon | 74 | 73 / 1 / 0 / 0 | 74 (100.0%; 95.1–100.0%) [orig. 74] | 73 (98.6%; 92.7–99.8%) [orig. 68] | +1.4 pp [+0.0, +4.4] pp | 1.0000 | 1.0000 [orig. 0.5000] |
| A1 B3 pydata__xarray ValueRTS vs NameRTS | 74 | 69 / 5 / 0 / 0 | 74 (100.0%; 95.1–100.0%) [orig. 74] | 69 (93.2%; 85.1–97.1%) [orig. 65] | +6.8 pp [+1.5, +12.4] pp | 0.0625 | 1.0000 [orig. 0.0742] |
| A1 B3 pydata__xarray ValueRTS vs EkstaP | 74 | 74 / 0 / 0 / 0 | 74 (100.0%; 95.1–100.0%) [orig. 74] | 74 (100.0%; 95.1–100.0%) [orig. 74] | +0.0 pp [+0.0, +0.0] pp | – | – [orig. –] |
| A1 B3 pydata__xarray ValueRTS vs traditional rule | 74 | 74 / 0 / 0 / 0 | 74 (100.0%; 95.1–100.0%) [orig. 74] | 74 (100.0%; 95.1–100.0%) [orig. 74] | +0.0 pp [+0.0, +0.0] pp | – | – [orig. –] |
| A1 B3 pylint-dev__pylint ValueRTS vs testmon | 18 | 16 / 2 / 0 / 0 | 18 (100.0%; 82.4–100.0%) [orig. 18] | 16 (88.9%; 67.2–96.9%) [orig. 16] | +11.1 pp [+0.0, +36.4] pp ¹ | 0.5000 | 1.0000 [orig. 1.0000] |
| A1 B3 pylint-dev__pylint ValueRTS vs NameRTS | 18 | 11 / 7 / 0 / 0 | 18 (100.0%; 82.4–100.0%) [orig. 18] | 11 (61.1%; 38.6–79.7%) [orig. 9] | +38.9 pp [+11.1, +70.0] pp ¹ | 0.0156 | 0.3281 [orig. 0.0742] |
| A1 B3 pylint-dev__pylint ValueRTS vs EkstaP | 18 | 17 / 1 / 0 / 0 | 18 (100.0%; 82.4–100.0%) [orig. 18] | 17 (94.4%; 74.2–99.0%) [orig. 17] | +5.6 pp [+0.0, +13.6] pp ¹ | 1.0000 | 1.0000 [orig. 1.0000] |
| A1 B3 pylint-dev__pylint ValueRTS vs traditional rule | 18 | 18 / 0 / 0 / 0 | 18 (100.0%; 82.4–100.0%) [orig. 18] | 18 (100.0%; 82.4–100.0%) [orig. 18] | +0.0 pp [+0.0, +0.0] pp ¹ | – | – [orig. –] |
| A1 B3 pytest-dev__pytest ValueRTS vs testmon | 8 | 6 / 2 / 0 / 0 | 8 (100.0%; 67.6–100.0%) [orig. 8] | 6 (75.0%; 40.9–92.8%) [orig. 6] | +25.0 pp [+0.0, +50.0] pp ¹ | 0.5000 | 1.0000 [orig. 1.0000] |
| A1 B3 pytest-dev__pytest ValueRTS vs NameRTS | 0 | – | – | – | – | – | – |
| A1 B3 pytest-dev__pytest ValueRTS vs EkstaP | 8 | 6 / 2 / 0 / 0 | 8 (100.0%; 67.6–100.0%) [orig. 8] | 6 (75.0%; 40.9–92.8%) [orig. 6] | +25.0 pp [+0.0, +50.0] pp ¹ | 0.5000 | 1.0000 [orig. 1.0000] |
| A1 B3 pytest-dev__pytest ValueRTS vs traditional rule | 8 | 8 / 0 / 0 / 0 | 8 (100.0%; 67.6–100.0%) [orig. 8] | 8 (100.0%; 67.6–100.0%) [orig. 8] | +0.0 pp [+0.0, +0.0] pp ¹ | – | – [orig. –] |
| A1 B3 sphinx-doc__sphinx ValueRTS vs testmon | 84 | 63 / 5 / 7 / 9 | 68 (81.0%; 71.3–87.9%) [orig. 68] | 70 (83.3%; 74.0–89.8%) [orig. 70] | -2.4 pp [-9.9, +4.7] pp | 0.7744 | 1.0000 [orig. 1.0000] |
| A1 B3 sphinx-doc__sphinx ValueRTS vs NameRTS | 84 | 52 / 16 / 12 / 4 | 68 (81.0%; 71.3–87.9%) [orig. 68] | 64 (76.2%; 66.1–84.0%) [orig. 63] | +4.8 pp [-8.5, +18.8] pp | 0.5716 | 1.0000 [orig. 1.0000] |
| A1 B3 sphinx-doc__sphinx ValueRTS vs EkstaP | 84 | 68 / 0 / 16 / 0 | 68 (81.0%; 71.3–87.9%) [orig. 68] | 84 (100.0%; 95.6–100.0%) [orig. 84] | -19.1 pp [-28.4, -9.5] pp | <0.0001 | 0.0008 [orig. 0.0007] |
| A1 B3 sphinx-doc__sphinx ValueRTS vs traditional rule | 84 | 68 / 0 / 4 / 12 | 68 (81.0%; 71.3–87.9%) [orig. 68] | 72 (85.7%; 76.7–91.6%) [orig. 72] | -4.8 pp [-10.6, +0.0] pp | 0.1250 | 1.0000 [orig. 1.0000] |
| A1 B3 sympy__sympy ValueRTS vs testmon | 123 | 80 / 35 / 2 / 6 | 115 (93.5%; 87.7–96.7%) [orig. 115] | 82 (66.7%; 57.9–74.4%) [orig. 81] | +26.8 pp [+17.8, +35.9] pp | <0.0001 | <0.0001 [orig. <0.0001] |
| A1 B3 sympy__sympy ValueRTS vs NameRTS | 123 | 92 / 23 / 5 / 3 | 115 (93.5%; 87.7–96.7%) [orig. 115] | 97 (78.9%; 70.8–85.2%) [orig. 92] | +14.6 pp [+5.9, +23.6] pp | 0.0009 | 0.0219 [orig. 0.0015] |
| A1 B3 sympy__sympy ValueRTS vs EkstaP | 123 | 113 / 2 / 8 / 0 | 115 (93.5%; 87.7–96.7%) [orig. 115] | 121 (98.4%; 94.3–99.6%) [orig. 121] | -4.9 pp [-10.9, +0.8] pp | 0.1094 | 1.0000 [orig. 1.0000] |
| A1 B3 sympy__sympy ValueRTS vs traditional rule | 123 | 108 / 7 / 7 / 1 | 115 (93.5%; 87.7–96.7%) [orig. 115] | 115 (93.5%; 87.7–96.7%) [orig. 115] | +0.0 pp [-7.2, +7.0] pp | 1.0000 | 1.0000 [orig. 1.0000] |

### A1 under the original rule (its own Holm family)

| Comparison | n | both / VR only / other only / neither | ValueRTS complete (Wilson 95%) | other complete (Wilson 95%) | difference (95% bootstrap) | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A1 B1 ValueRTS vs testmon | 116 | 92 / 21 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 92 (79.3%; 71.1–85.7%) | +18.1 pp [+9.5, +26.9] pp ¹ | <0.0001 | <0.0001 |
| A1 B1 ValueRTS vs NameRTS | 116 | 96 / 17 / 0 / 3 | 113 (97.4%; 92.7–99.1%) | 96 (82.8%; 74.9–88.5%) | +14.7 pp [+4.9, +29.6] pp ¹ | <0.0001 | 0.0004 |
| A1 B1 ValueRTS vs EkstaP | 116 | 106 / 7 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 109 (94.0%; 88.1–97.0%) | +3.5 pp [-6.4, +20.0] pp ¹ | 0.3438 | 1.0000 |
| A1 B1 ValueRTS vs traditional rule | 116 | 113 / 0 / 3 / 0 | 113 (97.4%; 92.7–99.1%) | 116 (100.0%; 96.8–100.0%) | -2.6 pp [-7.6, +0.0] pp ¹ | 0.2500 | 1.0000 |
| A1 B1b ValueRTS vs testmon | 184 | 175 / 9 / 0 / 0 | 184 (100.0%; 98.0–100.0%) | 175 (95.1%; 91.0–97.4%) | +4.9 pp [+2.2, +8.2] pp | 0.0039 | 0.0742 |
| A1 B1b ValueRTS vs NameRTS | 167 | 155 / 12 / 0 / 0 | 167 (100.0%; 97.8–100.0%) | 155 (92.8%; 87.9–95.8%) | +7.2 pp [+3.6, +11.4] pp | 0.0005 | 0.0103 |
| A1 B1b ValueRTS vs EkstaP | 184 | 180 / 4 / 0 / 0 | 184 (100.0%; 98.0–100.0%) | 180 (97.8%; 94.5–99.2%) | +2.2 pp [+0.5, +4.3] pp | 0.1250 | 1.0000 |
| A1 B1b ValueRTS vs traditional rule | 184 | 184 / 0 / 0 / 0 | 184 (100.0%; 98.0–100.0%) | 184 (100.0%; 98.0–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
| A1 B3 ValueRTS vs testmon | 322 | 245 / 53 / 9 / 15 | 298 (92.5%; 89.1–94.9%) | 254 (78.9%; 74.1–83.0%) | +13.7 pp [+8.6, +19.1] pp | <0.0001 | <0.0001 |
| A1 B3 ValueRTS vs NameRTS | 314 | 226 / 64 / 17 / 7 | 290 (92.4%; 88.9–94.8%) | 243 (77.4%; 72.5–81.7%) | +15.0 pp [+8.8, +21.3] pp | <0.0001 | <0.0001 |
| A1 B3 ValueRTS vs EkstaP | 322 | 293 / 5 / 24 / 0 | 298 (92.5%; 89.1–94.9%) | 317 (98.4%; 96.4–99.3%) | -5.9 pp [-9.9, -2.2] pp | 0.0005 | 0.0109 |
| A1 B3 ValueRTS vs traditional rule | 322 | 291 / 7 / 11 / 13 | 298 (92.5%; 89.1–94.9%) | 302 (93.8%; 90.6–95.9%) | -1.2 pp [-4.4, +1.8] pp | 0.4807 | 1.0000 |
| A1 B3 mwaskom__seaborn ValueRTS vs testmon | 15 | 13 / 2 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 13 (86.7%; 62.1–96.3%) | +13.3 pp [+0.0, +28.6] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 mwaskom__seaborn ValueRTS vs NameRTS | 15 | 14 / 1 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 14 (93.3%; 70.2–98.8%) | +6.7 pp [+0.0, +15.0] pp ¹ | 1.0000 | 1.0000 |
| A1 B3 mwaskom__seaborn ValueRTS vs EkstaP | 15 | 15 / 0 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 15 (100.0%; 79.6–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 mwaskom__seaborn ValueRTS vs traditional rule | 15 | 15 / 0 / 0 / 0 | 15 (100.0%; 79.6–100.0%) | 15 (100.0%; 79.6–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 pydata__xarray ValueRTS vs testmon | 74 | 68 / 6 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 68 (91.9%; 83.4–96.2%) | +8.1 pp [+1.3, +17.9] pp | 0.0312 | 0.5000 |
| A1 B3 pydata__xarray ValueRTS vs NameRTS | 74 | 65 / 9 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 65 (87.8%; 78.5–93.5%) | +12.2 pp [+5.8, +20.0] pp | 0.0039 | 0.0742 |
| A1 B3 pydata__xarray ValueRTS vs EkstaP | 74 | 74 / 0 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 74 (100.0%; 95.1–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
| A1 B3 pydata__xarray ValueRTS vs traditional rule | 74 | 74 / 0 / 0 / 0 | 74 (100.0%; 95.1–100.0%) | 74 (100.0%; 95.1–100.0%) | +0.0 pp [+0.0, +0.0] pp | – | – |
| A1 B3 pylint-dev__pylint ValueRTS vs testmon | 18 | 16 / 2 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 16 (88.9%; 67.2–96.9%) | +11.1 pp [+0.0, +36.4] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pylint-dev__pylint ValueRTS vs NameRTS | 18 | 9 / 9 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 9 (50.0%; 29.0–71.0%) | +50.0 pp [+23.5, +77.8] pp ¹ | 0.0039 | 0.0742 |
| A1 B3 pylint-dev__pylint ValueRTS vs EkstaP | 18 | 17 / 1 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 17 (94.4%; 74.2–99.0%) | +5.6 pp [+0.0, +13.6] pp ¹ | 1.0000 | 1.0000 |
| A1 B3 pylint-dev__pylint ValueRTS vs traditional rule | 18 | 18 / 0 / 0 / 0 | 18 (100.0%; 82.4–100.0%) | 18 (100.0%; 82.4–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 pytest-dev__pytest ValueRTS vs testmon | 8 | 6 / 2 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 6 (75.0%; 40.9–92.8%) | +25.0 pp [+0.0, +50.0] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pytest-dev__pytest ValueRTS vs NameRTS (original rule) | 0 | – | – | – | – | – | – |
| A1 B3 pytest-dev__pytest ValueRTS vs EkstaP | 8 | 6 / 2 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 6 (75.0%; 40.9–92.8%) | +25.0 pp [+0.0, +50.0] pp ¹ | 0.5000 | 1.0000 |
| A1 B3 pytest-dev__pytest ValueRTS vs traditional rule | 8 | 8 / 0 / 0 / 0 | 8 (100.0%; 67.6–100.0%) | 8 (100.0%; 67.6–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| A1 B3 sphinx-doc__sphinx ValueRTS vs testmon | 84 | 63 / 5 / 7 / 9 | 68 (81.0%; 71.3–87.9%) | 70 (83.3%; 74.0–89.8%) | -2.4 pp [-9.9, +4.7] pp | 0.7744 | 1.0000 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs NameRTS | 84 | 51 / 17 / 12 / 4 | 68 (81.0%; 71.3–87.9%) | 63 (75.0%; 64.8–83.0%) | +5.9 pp [-7.6, +20.2] pp | 0.4583 | 1.0000 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs EkstaP | 84 | 68 / 0 / 16 / 0 | 68 (81.0%; 71.3–87.9%) | 84 (100.0%; 95.6–100.0%) | -19.1 pp [-28.4, -9.5] pp | <0.0001 | 0.0007 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs traditional rule | 84 | 68 / 0 / 4 / 12 | 68 (81.0%; 71.3–87.9%) | 72 (85.7%; 76.7–91.6%) | -4.8 pp [-10.6, +0.0] pp | 0.1250 | 1.0000 |
| A1 B3 sympy__sympy ValueRTS vs testmon | 123 | 79 / 36 / 2 / 6 | 115 (93.5%; 87.7–96.7%) | 81 (65.9%; 57.1–73.6%) | +27.6 pp [+18.6, +36.8] pp | <0.0001 | <0.0001 |
| A1 B3 sympy__sympy ValueRTS vs NameRTS | 123 | 87 / 28 / 5 / 3 | 115 (93.5%; 87.7–96.7%) | 92 (74.8%; 66.5–81.6%) | +18.7 pp [+9.2, +29.1] pp | <0.0001 | 0.0015 |
| A1 B3 sympy__sympy ValueRTS vs EkstaP | 123 | 113 / 2 / 8 / 0 | 115 (93.5%; 87.7–96.7%) | 121 (98.4%; 94.3–99.6%) | -4.9 pp [-10.9, +0.8] pp | 0.1094 | 1.0000 |
| A1 B3 sympy__sympy ValueRTS vs traditional rule | 123 | 108 / 7 / 7 / 1 | 115 (93.5%; 87.7–96.7%) | 115 (93.5%; 87.7–96.7%) | +0.0 pp [-7.2, +7.0] pp | 1.0000 | 1.0000 |

## A2. Cost (main family)

B1 and held-out: every changed pair in scenario S (amendment 3.2); B1b: scenario R; B3: scenario A. `share`: share of test time; `e2e`: end-to-end share.

| Comparison | n | ValueRTS median / mean | other median / mean | median difference (95% bootstrap) | VR lower / equal / higher | Wilcoxon p (method) | rank-biserial | Holm p |
|---|---|---|---|---|---|---|---|---|
| A2 B1 share ValueRTS vs testmon | 608 | 15.1% / 34.5% | 17.3% / 35.6% | +0.2 pp [+0.0, +1.9] pp ¹ | 213 / 84 / 311 | 0.0275 (approx) | 0.1111 | 0.5507 |
| A2 B1 share ValueRTS vs NameRTS | 607 | 15.2% / 34.6% | 38.5% / 45.3% | +0.0 pp [-3.2, +0.8] pp ¹ | 297 / 72 / 238 | <0.0001 (approx) | -0.3138 | <0.0001 |
| A2 B1 share ValueRTS vs EkstaP | 608 | 15.1% / 34.5% | 100.0% / 84.1% | -63.8 pp [-82.5, -17.2] pp ¹ | 448 / 97 / 63 | <0.0001 (approx) | -0.9137 | <0.0001 |
| A2 B1 share ValueRTS vs traditional rule | 608 | 15.1% / 34.5% | 100.0% / 74.1% | -15.2 pp [-62.2, -0.1] pp ¹ | 355 / 223 / 30 | <0.0001 (approx) | -0.9816 | <0.0001 |
| A2 B1 e2e ValueRTS vs testmon | 608 | 23.6% / 38.0% | 20.0% / 39.3% | +0.2 pp [-1.0, +5.3] pp ¹ | 297 / 0 / 311 | 0.0488 (approx) | 0.0922 | 0.9275 |
| A2 B1 e2e ValueRTS vs NameRTS | 607 | 23.6% / 38.1% | 40.2% / 46.3% | -0.3 pp [-5.6, +1.4] pp ¹ | 316 / 0 / 291 | <0.0001 (approx) | -0.2015 | 0.0005 |
| A2 B1 e2e ValueRTS vs EkstaP | 608 | 23.6% / 38.0% | 100.6% / 86.0% | -63.3 pp [-81.2, -12.8] pp ¹ | 509 / 0 / 99 | <0.0001 (approx) | -0.8345 | <0.0001 |
| A2 B1 e2e ValueRTS vs traditional rule | 608 | 23.6% / 38.0% | 100.0% / 74.1% | -10.2 pp [-52.5, +0.1] pp ¹ | 334 / 0 / 274 | <0.0001 (approx) | -0.5809 | <0.0001 |
| A2 B1b share ValueRTS vs testmon | 184 | 28.2% / 43.8% | 25.3% / 40.0% | +1.1 pp [+0.3, +4.2] pp | 46 / 27 / 111 | <0.0001 (approx) | 0.3867 | 0.0008 |
| A2 B1b share ValueRTS vs NameRTS | 167 | 25.4% / 39.0% | 48.7% / 48.6% | -5.3 pp [-13.4, -1.9] pp | 108 / 1 / 58 | <0.0001 (approx) | -0.4291 | <0.0001 |
| A2 B1b share ValueRTS vs EkstaP | 184 | 28.2% / 43.8% | 100.0% / 92.9% | -61.4 pp [-73.0, -42.7] pp | 160 / 11 / 13 | <0.0001 (approx) | -0.9061 | <0.0001 |
| A2 B1b share ValueRTS vs traditional rule | 184 | 28.2% / 43.8% | 95.2% / 61.3% | +0.0 pp [+0.0, +0.0] pp | 74 / 87 / 23 | <0.0001 (approx) | -0.825 | <0.0001 |
| A2 B1b e2e ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| A2 B1b e2e ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| A2 B1b e2e ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| A2 B1b e2e ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| A2 B3 share ValueRTS vs testmon | 289 | 24.2% / 39.9% | 12.3% / 33.8% | +1.0 pp [+0.3, +1.9] pp | 58 / 41 / 190 | <0.0001 (approx) | 0.4982 | <0.0001 |
| A2 B3 share ValueRTS vs NameRTS | 314 | 27.2% / 45.1% | 64.7% / 56.0% | -9.9 pp [-13.4, -1.1] pp | 194 / 25 / 95 | <0.0001 (approx) | -0.4134 | <0.0001 |
| A2 B3 share ValueRTS vs EkstaP | 322 | 28.7% / 45.5% | 100.0% / 94.7% | -55.6 pp [-74.6, -28.5] pp | 250 / 63 / 9 | <0.0001 (approx) | -0.9556 | <0.0001 |
| A2 B3 share ValueRTS vs traditional rule | 322 | 28.7% / 45.5% | 100.0% / 68.9% | +0.0 pp [+0.0, +0.0] pp | 138 / 135 / 49 | <0.0001 (approx) | -0.7926 | <0.0001 |
| A2 B3 e2e ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| A2 B3 e2e ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| A2 B3 e2e ValueRTS vs EkstaP | 0 | – | – | – | – | – | – | – |
| A2 B3 e2e ValueRTS vs traditional rule | 0 | – | – | – | – | – | – | – |
| A2 held-out share ValueRTS vs testmon | 300 | 6.2% / 28.0% | 3.8% / 27.0% | +0.0 pp [+0.0, +6.5] pp ¹ | 67 / 85 / 148 | <0.0001 (approx) | 0.3612 | 0.0001 |
| A2 held-out share ValueRTS vs NameRTS | 300 | 6.2% / 28.0% | 0.0% / 14.3% | +0.0 pp [-0.7, +19.2] pp ¹ | 100 / 65 / 135 | 0.0017 (approx) | 0.2353 | 0.0402 |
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
| B1 share ValueRTS vs testmon | datasette | 52 | 86.6% | 45.5% | 11 / 1 / 40 |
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
| B1 share ValueRTS vs NameRTS | sphinx | 50 | 20.3% | 64.2% | 36 / 5 / 9 |
| B1 share ValueRTS vs NameRTS | sqlalchemy | 51 | 2.6% | 0.7% | 13 / 0 / 38 |
| B1 share ValueRTS vs NameRTS | sqlglot | 52 | 70.9% | 99.4% | 23 / 2 / 27 |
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
| B1 e2e ValueRTS vs testmon | dask | 50 | 25.2% | 21.5% | 12 / 0 / 38 |
| B1 e2e ValueRTS vs testmon | datasette | 52 | 87.4% | 48.6% | 12 / 0 / 40 |
| B1 e2e ValueRTS vs testmon | loguru | 50 | 16.7% | 82.7% | 29 / 0 / 21 |
| B1 e2e ValueRTS vs testmon | pvlib | 50 | 3.6% | 3.9% | 34 / 0 / 16 |
| B1 e2e ValueRTS vs testmon | pygments | 52 | 28.9% | 15.6% | 6 / 0 / 46 |
| B1 e2e ValueRTS vs testmon | pylint | 50 | 19.2% | 40.6% | 16 / 0 / 34 |
| B1 e2e ValueRTS vs testmon | seaborn | 50 | 12.6% | 27.3% | 42 / 0 / 8 |
| B1 e2e ValueRTS vs testmon | sphinx | 50 | 25.3% | 20.8% | 14 / 0 / 36 |
| B1 e2e ValueRTS vs testmon | sqlalchemy | 52 | 4.2% | 38.8% | 37 / 0 / 15 |
| B1 e2e ValueRTS vs testmon | sqlglot | 52 | 74.0% | 50.8% | 20 / 0 / 32 |
| B1 e2e ValueRTS vs testmon | sympy | 50 | 6.9% | 5.6% | 34 / 0 / 16 |
| B1 e2e ValueRTS vs testmon | xarray | 50 | 19.5% | 21.1% | 41 / 0 / 9 |
| B1 e2e ValueRTS vs NameRTS | dask | 50 | 25.2% | 84.1% | 40 / 0 / 10 |
| B1 e2e ValueRTS vs NameRTS | datasette | 52 | 87.4% | 77.7% | 21 / 0 / 31 |
| B1 e2e ValueRTS vs NameRTS | loguru | 50 | 16.7% | 14.3% | 17 / 0 / 33 |
| B1 e2e ValueRTS vs NameRTS | pvlib | 50 | 3.6% | 0.4% | 13 / 0 / 37 |
| B1 e2e ValueRTS vs NameRTS | pygments | 52 | 28.9% | 0.0% | 0 / 0 / 52 |
| B1 e2e ValueRTS vs NameRTS | pylint | 50 | 19.2% | 93.7% | 36 / 0 / 14 |
| B1 e2e ValueRTS vs NameRTS | seaborn | 50 | 12.6% | 30.1% | 30 / 0 / 20 |
| B1 e2e ValueRTS vs NameRTS | sphinx | 50 | 25.3% | 64.2% | 34 / 0 / 16 |
| B1 e2e ValueRTS vs NameRTS | sqlalchemy | 51 | 4.3% | 3.3% | 18 / 0 / 33 |
| B1 e2e ValueRTS vs NameRTS | sqlglot | 52 | 74.0% | 99.4% | 19 / 0 / 33 |
| B1 e2e ValueRTS vs NameRTS | sympy | 50 | 6.9% | 54.7% | 48 / 0 / 2 |
| B1 e2e ValueRTS vs NameRTS | xarray | 50 | 19.5% | 38.9% | 40 / 0 / 10 |
| B1 e2e ValueRTS vs EkstaP | dask | 50 | 25.2% | 100.2% | 42 / 0 / 8 |
| B1 e2e ValueRTS vs EkstaP | datasette | 52 | 87.4% | 101.4% | 44 / 0 / 8 |
| B1 e2e ValueRTS vs EkstaP | loguru | 50 | 16.7% | 96.2% | 39 / 0 / 11 |
| B1 e2e ValueRTS vs EkstaP | pvlib | 50 | 3.6% | 101.7% | 50 / 0 / 0 |
| B1 e2e ValueRTS vs EkstaP | pygments | 52 | 28.9% | 10.0% | 6 / 0 / 46 |
| B1 e2e ValueRTS vs EkstaP | pylint | 50 | 19.2% | 101.5% | 50 / 0 / 0 |
| B1 e2e ValueRTS vs EkstaP | seaborn | 50 | 12.6% | 100.4% | 50 / 0 / 0 |
| B1 e2e ValueRTS vs EkstaP | sphinx | 50 | 25.3% | 102.0% | 47 / 0 / 3 |
| B1 e2e ValueRTS vs EkstaP | sqlalchemy | 52 | 4.2% | 100.3% | 44 / 0 / 8 |
| B1 e2e ValueRTS vs EkstaP | sqlglot | 52 | 74.0% | 102.6% | 45 / 0 / 7 |
| B1 e2e ValueRTS vs EkstaP | sympy | 50 | 6.9% | 100.5% | 46 / 0 / 4 |
| B1 e2e ValueRTS vs EkstaP | xarray | 50 | 19.5% | 101.0% | 46 / 0 / 4 |
| B1 e2e ValueRTS vs traditional rule | dask | 50 | 25.2% | 100.0% | 17 / 0 / 33 |
| B1 e2e ValueRTS vs traditional rule | datasette | 52 | 87.4% | 100.0% | 19 / 0 / 33 |
| B1 e2e ValueRTS vs traditional rule | loguru | 50 | 16.7% | 100.0% | 27 / 0 / 23 |
| B1 e2e ValueRTS vs traditional rule | pvlib | 50 | 3.6% | 100.0% | 32 / 0 / 18 |
| B1 e2e ValueRTS vs traditional rule | pygments | 52 | 28.9% | 100.0% | 43 / 0 / 9 |
| B1 e2e ValueRTS vs traditional rule | pylint | 50 | 19.2% | 100.0% | 22 / 0 / 28 |
| B1 e2e ValueRTS vs traditional rule | seaborn | 50 | 12.6% | 100.0% | 26 / 0 / 24 |
| B1 e2e ValueRTS vs traditional rule | sphinx | 50 | 25.3% | 100.0% | 39 / 0 / 11 |
| B1 e2e ValueRTS vs traditional rule | sqlalchemy | 52 | 4.2% | 100.0% | 27 / 0 / 25 |
| B1 e2e ValueRTS vs traditional rule | sqlglot | 52 | 74.0% | 100.0% | 29 / 0 / 23 |
| B1 e2e ValueRTS vs traditional rule | sympy | 50 | 6.9% | 100.0% | 32 / 0 / 18 |
| B1 e2e ValueRTS vs traditional rule | xarray | 50 | 19.5% | 100.0% | 21 / 0 / 29 |
| B1b share ValueRTS vs testmon | mwaskom__seaborn | 9 | 6.2% | 6.2% | 0 / 9 / 0 |
| B1b share ValueRTS vs testmon | pydata__xarray | 37 | 10.5% | 17.6% | 10 / 18 / 9 |
| B1b share ValueRTS vs testmon | pylint-dev__pylint | 21 | 99.4% | 63.4% | 1 / 0 / 20 |
| B1b share ValueRTS vs testmon | pytest-dev__pytest | 7 | 100.0% | 65.6% | 0 / 0 / 7 |
| B1b share ValueRTS vs testmon | sphinx-doc__sphinx | 85 | 34.1% | 32.5% | 29 / 0 / 56 |
| B1b share ValueRTS vs testmon | sympy__sympy | 25 | 1.5% | 1.2% | 6 / 0 / 19 |
| B1b share ValueRTS vs NameRTS | mwaskom__seaborn | 9 | 6.2% | 8.1% | 9 / 0 / 0 |
| B1b share ValueRTS vs NameRTS | pydata__xarray | 37 | 10.5% | 41.6% | 28 / 0 / 9 |
| B1b share ValueRTS vs NameRTS | pylint-dev__pylint | 11 | 99.4% | 92.7% | 4 / 0 / 7 |
| B1b share ValueRTS vs NameRTS | sphinx-doc__sphinx | 85 | 34.1% | 51.9% | 51 / 1 / 33 |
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
| B3 share ValueRTS vs testmon | sphinx-doc__sphinx | 82 | 31.0% | 31.6% | 17 / 0 / 65 |
| B3 share ValueRTS vs testmon | sympy__sympy | 107 | 2.9% | 1.0% | 13 / 0 / 94 |
| B3 share ValueRTS vs NameRTS | mwaskom__seaborn | 15 | 4.3% | 4.4% | 11 / 2 / 2 |
| B3 share ValueRTS vs NameRTS | pydata__xarray | 74 | 28.7% | 62.4% | 57 / 3 / 14 |
| B3 share ValueRTS vs NameRTS | pylint-dev__pylint | 18 | 99.5% | 90.3% | 1 / 0 / 17 |
| B3 share ValueRTS vs NameRTS | sphinx-doc__sphinx | 84 | 31.2% | 68.3% | 59 / 0 / 25 |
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
| held-out share ValueRTS vs NameRTS | fsspec | 50 | 5.7% | 14.6% | 19 / 0 / 31 |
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
| B1 order-dependent tests excluded, safety, ValueRTS vs testmon | 116 | 107 / 9 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 107 (92.2%; 85.9–95.9%) | +7.8 pp [+2.0, +15.8] pp ¹ | 0.0039 | 0.0703 |
| B3 order-dependent tests excluded, safety, ValueRTS vs testmon | 322 | 251 / 47 / 9 / 15 | 298 (92.5%; 89.1–94.9%) | 260 (80.7%; 76.1–84.7%) | +11.8 pp [+7.0, +16.9] pp | <0.0001 | <0.0001 |
| B3 without session-level cases, safety, ValueRTS vs testmon | 289 | 218 / 47 / 9 / 15 | 265 (91.7%; 87.9–94.4%) | 227 (78.5%; 73.5–82.9%) | +13.2 pp [+7.7, +18.8] pp | <0.0001 | <0.0001 |
| B1 order-dependent tests excluded, safety, ValueRTS vs NameRTS | 116 | 99 / 17 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 99 (85.3%; 77.8–90.6%) | +14.7 pp [+4.9, +29.6] pp ¹ | <0.0001 | 0.0005 |
| B3 order-dependent tests excluded, safety, ValueRTS vs NameRTS | 314 | 239 / 51 / 17 / 7 | 290 (92.4%; 88.9–94.8%) | 256 (81.5%; 76.9–85.4%) | +10.8 pp [+5.1, +16.5] pp | <0.0001 | 0.0013 |
| B3 without session-level cases, safety, ValueRTS vs NameRTS | 284 | 219 / 41 / 17 / 7 | 260 (91.5%; 87.7–94.3%) | 236 (83.1%; 78.3–87.0%) | +8.5 pp [+2.5, +14.8] pp | 0.0022 | 0.0424 |
| B1 order-dependent tests excluded, safety, ValueRTS vs EkstaP | 116 | 109 / 7 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 109 (94.0%; 88.1–97.0%) | +6.0 pp [+0.0, +21.2] pp ¹ | 0.0156 | 0.2188 |
| B3 order-dependent tests excluded, safety, ValueRTS vs EkstaP | 322 | 293 / 5 / 24 / 0 | 298 (92.5%; 89.1–94.9%) | 317 (98.4%; 96.4–99.3%) | -5.9 pp [-9.9, -2.2] pp | 0.0005 | 0.0132 |
| B3 without session-level cases, safety, ValueRTS vs EkstaP | 289 | 260 / 5 / 24 / 0 | 265 (91.7%; 87.9–94.4%) | 284 (98.3%; 96.0–99.3%) | -6.6 pp [-11.0, -2.5] pp | 0.0005 | 0.0132 |
| B1 order-dependent tests excluded, safety, ValueRTS vs traditional rule | 116 | 116 / 0 / 0 / 0 | 116 (100.0%; 96.8–100.0%) | 116 (100.0%; 96.8–100.0%) | +0.0 pp [+0.0, +0.0] pp ¹ | – | – |
| B3 order-dependent tests excluded, safety, ValueRTS vs traditional rule | 322 | 291 / 7 / 11 / 13 | 298 (92.5%; 89.1–94.9%) | 302 (93.8%; 90.6–95.9%) | -1.2 pp [-4.4, +1.8] pp | 0.4807 | 1.0000 |
| B3 without session-level cases, safety, ValueRTS vs traditional rule | 289 | 258 / 7 / 11 / 13 | 265 (91.7%; 87.9–94.4%) | 269 (93.1%; 89.5–95.5%) | -1.4 pp [-4.9, +1.9] pp | 0.4807 | 1.0000 |

| Comparison | n | ValueRTS median / mean | other median / mean | median difference (95% bootstrap) | VR lower / equal / higher | Wilcoxon p (method) | rank-biserial | Holm p |
|---|---|---|---|---|---|---|---|---|
| B1 breaking pairs only, share, ValueRTS vs testmon | 116 | 47.4% / 51.2% | 31.0% / 42.3% | +1.1 pp [+0.0, +6.0] pp ¹ | 39 / 7 / 70 | 0.0055 (approx) | 0.3064 | 0.0933 |
| B1 per-project medians, share, ValueRTS vs testmon | 12 projects | – | – | – | 7 / 0 / 5 | 0.4697 (exact) | -0.2564 | 1.0000 |
| held-out per-project medians, share, ValueRTS vs testmon | 6 projects | – | – | – | 3 / 0 / 3 | 0.8438 (exact) | 0.1429 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs testmon | 116 | 54.2% / 55.1% | 34.7% / 46.0% | +0.8 pp [-0.8, +7.1] pp ¹ | 47 / 0 / 69 | 0.0075 (approx) | 0.2859 | 0.1206 |
| B1 per-project medians, e2e, ValueRTS vs testmon | 12 projects | – | – | – | 6 / 0 / 6 | 0.9097 (exact) | -0.0513 | 1.0000 |
| held-out per-project medians, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| B3 without session-level cases, share, ValueRTS vs testmon | 289 | 24.2% / 39.9% | 12.3% / 33.8% | +1.0 pp [+0.3, +1.9] pp | 58 / 41 / 190 | <0.0001 (approx) | 0.4982 | <0.0001 |
| held-out without release merges, share, ValueRTS vs testmon | 230 | 5.5% / 14.4% | 0.7% / 15.0% | +0.0 pp [+0.0, +5.5] pp ¹ | 65 / 85 / 80 | 0.5129 (approx) | 0.0626 | 1.0000 |
| held-out without fsspec, share, ValueRTS vs testmon | 250 | 7.0% / 31.0% | 8.4% / 30.9% | +0.0 pp [+0.0, +6.6] pp ¹ | 63 / 85 / 102 | 0.0164 (approx) | 0.2153 | 0.2188 |
| held-out without release merges and fsspec, share, ValueRTS vs testmon | 180 | 0.2% / 14.8% | 2.7% / 17.1% | +0.0 pp [+0.0, +0.0] pp ¹ | 61 / 85 / 34 | 0.0005 (approx) | -0.4088 | 0.0132 |
| B3 without session-level cases, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| held-out without release merges, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| held-out without fsspec, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| held-out without release merges and fsspec, e2e, ValueRTS vs testmon | 0 | – | – | – | – | – | – | – |
| B1 breaking pairs only, share, ValueRTS vs NameRTS | 116 | 47.4% / 51.2% | 77.9% / 60.6% | -0.1 pp [-5.3, +0.8] pp ¹ | 59 / 11 / 46 | 0.0112 (approx) | -0.2852 | 0.1679 |
| B1 per-project medians, share, ValueRTS vs NameRTS | 12 projects | – | – | – | 8 / 0 / 4 | 0.0522 (exact) | -0.641 | 0.6270 |
| held-out per-project medians, share, ValueRTS vs NameRTS | 6 projects | – | – | – | 3 / 1 / 2 | 0.8125 (exact) | -0.2 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs NameRTS | 116 | 54.2% / 55.1% | 84.1% / 61.8% | -0.3 pp [-7.4, +3.2] pp ¹ | 63 / 0 / 53 | 0.1132 (approx) | -0.1695 | 1.0000 |
| B1 per-project medians, e2e, ValueRTS vs NameRTS | 12 projects | – | – | – | 7 / 0 / 5 | 0.1099 (exact) | -0.5385 | 1.0000 |
| held-out per-project medians, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| B3 without session-level cases, share, ValueRTS vs NameRTS | 284 | 22.0% / 39.6% | 66.2% / 57.0% | -12.0 pp [-18.1, -4.5] pp | 194 / 18 / 72 | <0.0001 (approx) | -0.593 | <0.0001 |
| held-out without release merges, share, ValueRTS vs NameRTS | 230 | 5.5% / 14.4% | 0.7% / 18.2% | +0.0 pp [-1.1, +0.0] pp ¹ | 99 / 65 / 66 | <0.0001 (approx) | -0.3582 | 0.0018 |
| held-out without fsspec, share, ValueRTS vs NameRTS | 250 | 7.0% / 31.0% | 0.0% / 14.0% | +0.0 pp [-0.7, +100.0] pp ¹ | 81 / 65 / 104 | 0.0005 (approx) | 0.2939 | 0.0132 |
| held-out without release merges and fsspec, share, ValueRTS vs NameRTS | 180 | 0.2% / 14.8% | 0.1% / 18.9% | +0.0 pp [-3.1, +0.0] pp ¹ | 80 / 65 / 35 | <0.0001 (approx) | -0.5354 | <0.0001 |
| B3 without session-level cases, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| held-out without release merges, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| held-out without fsspec, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| held-out without release merges and fsspec, e2e, ValueRTS vs NameRTS | 0 | – | – | – | – | – | – | – |
| B1 breaking pairs only, share, ValueRTS vs EkstaP | 116 | 47.4% / 51.2% | 100.0% / 92.8% | -32.5 pp [-70.9, -6.0] pp ¹ | 86 / 21 / 9 | <0.0001 (approx) | -0.9044 | <0.0001 |
| B1 per-project medians, share, ValueRTS vs EkstaP | 12 projects | – | – | – | 11 / 0 / 1 | 0.0010 (exact) | -0.9744 | 0.0205 |
| held-out per-project medians, share, ValueRTS vs EkstaP | 6 projects | – | – | – | 4 / 2 / 0 | 0.1250 (exact) | -1.0 | 1.0000 |
| B1 breaking pairs only, e2e, ValueRTS vs EkstaP | 116 | 54.2% / 55.1% | 101.2% / 94.7% | -31.3 pp [-70.3, -2.8] pp ¹ | 93 / 0 / 23 | <0.0001 (approx) | -0.7896 | <0.0001 |
| B1 per-project medians, e2e, ValueRTS vs EkstaP | 12 projects | – | – | – | 11 / 0 / 1 | 0.0015 (exact) | -0.9487 | 0.0293 |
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
| B1 per-project medians, share, ValueRTS vs traditional rule | 12 projects | – | – | – | 12 / 0 / 0 | 0.0005 (exact) | -1.0 | 0.0132 |
| held-out per-project medians, share, ValueRTS vs traditional rule | 6 projects | – | – | – | 5 / 1 / 0 | 0.0625 (exact) | -1.0 | 0.6875 |
| B1 breaking pairs only, e2e, ValueRTS vs traditional rule | 116 | 54.2% / 55.1% | 100.0% / 88.1% | -18.8 pp [-41.1, +0.1] pp ¹ | 74 / 0 / 42 | <0.0001 (approx) | -0.6891 | <0.0001 |
| B1 per-project medians, e2e, ValueRTS vs traditional rule | 12 projects | – | – | – | 12 / 0 / 0 | 0.0005 (exact) | -1.0 | 0.0132 |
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

B3 without the cases where at least 90% of the universe's tests fail (33 left out, 289 kept): complete (visible rule) ValueRTS 265 of 289; testmon 227 of 289; NameRTS 236 of 284; EkstaP 284 of 289; traditional rule 269 of 289; median share of test time ValueRTS 24.2%; testmon 12.3%; NameRTS 66.2%; EkstaP 100.0%; traditional rule 100.0%.

## Every tool, descriptive

| Bench | Tool | complete (visible) | share median / mean | e2e median / mean |
|---|---|---|---|---|
| B1 | ValueRTS | 605 of 608 | 15.1% / 34.5% (n 608) | 23.6% / 38.0% (n 608) |
| B1 | testmon | 595 of 608 | 17.3% / 35.6% (n 608) | 20.0% / 39.3% (n 608) |
| B1 | NameRTS | 587 of 607 | 38.5% / 45.3% (n 607) | 40.2% / 46.3% (n 607) |
| B1 | EkstaP | 601 of 608 | 100.0% / 84.1% (n 608) | 100.6% / 86.0% (n 608) |
| B1 | traditional rule | 608 of 608 | 100.0% / 74.1% (n 608) | 100.0% / 74.1% (n 608) |
| B1b | ValueRTS | 184 of 184 | 28.2% / 43.8% (n 184) | – / – (n 0) |
| B1b | testmon | 181 of 184 | 25.3% / 40.0% (n 184) | – / – (n 0) |
| B1b | NameRTS | 155 of 167 | 48.7% / 48.6% (n 167) | – / – (n 0) |
| B1b | EkstaP | 180 of 184 | 100.0% / 92.9% (n 184) | – / – (n 0) |
| B1b | traditional rule | 184 of 184 | 95.2% / 61.3% (n 184) | – / – (n 0) |
| B3 | ValueRTS | 298 of 322 | 28.7% / 45.5% (n 322) | – / – (n 0) |
| B3 | testmon | 260 of 322 | 12.3% / 33.8% (n 289) | – / – (n 0) |
| B3 | NameRTS | 255 of 314 | 64.7% / 56.0% (n 314) | – / – (n 0) |
| B3 | EkstaP | 317 of 322 | 100.0% / 94.7% (n 322) | – / – (n 0) |
| B3 | traditional rule | 302 of 322 | 100.0% / 68.9% (n 322) | – / – (n 0) |
| held-out | ValueRTS | – | 6.2% / 28.0% (n 300) | – / – (n 0) |
| held-out | testmon | – | 3.8% / 27.0% (n 300) | – / – (n 0) |
| held-out | NameRTS | – | 0.0% / 14.3% (n 300) | – / – (n 0) |
| held-out | EkstaP | – | 100.0% / 74.3% (n 299) | – / – (n 0) |
| held-out | traditional rule | – | 100.0% / 56.0% (n 300) | – / – (n 0) |

## Final against STATS.md

Main family: 48 testable tests here (STATS.md 60); original rule 28 (28); sensitivity 47 (67).

A2 end-to-end tests of the plan on the final rows:

| Test | n | testable | p | Holm p | STATS.md Holm p |
|---|---|---|---|---|---|
| A2 B1 e2e ValueRTS vs testmon | 608 | yes | 0.0488 | 0.9275 | <0.0001 |
| A2 B1 e2e ValueRTS vs NameRTS | 607 | yes | <0.0001 | 0.0005 | 1.0000 |
| A2 B1 e2e ValueRTS vs EkstaP | 608 | yes | <0.0001 | <0.0001 | <0.0001 |
| A2 B1 e2e ValueRTS vs traditional rule | 608 | yes | <0.0001 | <0.0001 | <0.0001 |
| A2 B1b e2e ValueRTS vs testmon | 0 | no | – | – | <0.0001 |
| A2 B1b e2e ValueRTS vs NameRTS | 0 | no | – | – | 0.1410 |
| A2 B1b e2e ValueRTS vs EkstaP | 0 | no | – | – | <0.0001 |
| A2 B1b e2e ValueRTS vs traditional rule | 0 | no | – | – | 0.0727 |
| A2 B3 e2e ValueRTS vs testmon | 0 | no | – | – | 0.0005 |
| A2 B3 e2e ValueRTS vs NameRTS | 0 | no | – | – | <0.0001 |
| A2 B3 e2e ValueRTS vs EkstaP | 0 | no | – | – | <0.0001 |
| A2 B3 e2e ValueRTS vs traditional rule | 0 | no | – | – | 1.0000 |
| A2 held-out e2e ValueRTS vs testmon | 0 | no | – | – | <0.0001 |
| A2 held-out e2e ValueRTS vs NameRTS | 0 | no | – | – | 0.0261 |
| A2 held-out e2e ValueRTS vs EkstaP | 0 | no | – | – | <0.0001 |
| A2 held-out e2e ValueRTS vs traditional rule | 0 | no | – | – | <0.0001 |

A1 B1 ValueRTS vs testmon (visible): raw p 0.0020, Holm 0.0430 in this family (48 tests); STATS.md 0.0508 (60 tests). Narrower families, for comparison only: share only (no e2e test): 44 tests, Holm 0.0410; share + B1 e2e ValueRTS vs testmon only: 45 tests, Holm 0.0430.

Tests whose decision at 0.05 after Holm differs from STATS.md (every family):

| Family | Test | STATS.md Holm p | final Holm p | STATS.md | final |
|---|---|---|---|---|---|
| main | A1 B1 ValueRTS vs testmon | 0.0508 | 0.0430 | not significant | significant |
| main | A2 B1 e2e ValueRTS vs NameRTS | 1.0000 | 0.0005 | not significant | significant |
| main | A2 B1 e2e ValueRTS vs testmon | <0.0001 | 0.9275 | significant | not significant |
| main | A2 B1b e2e ValueRTS vs EkstaP | <0.0001 | – | significant | not testable |
| main | A2 B1b e2e ValueRTS vs NameRTS | 0.1410 | – | not significant | not testable |
| main | A2 B1b e2e ValueRTS vs testmon | <0.0001 | – | significant | not testable |
| main | A2 B1b e2e ValueRTS vs traditional rule | 0.0727 | – | not significant | not testable |
| main | A2 B3 e2e ValueRTS vs EkstaP | <0.0001 | – | significant | not testable |
| main | A2 B3 e2e ValueRTS vs NameRTS | <0.0001 | – | significant | not testable |
| main | A2 B3 e2e ValueRTS vs testmon | 0.0005 | – | significant | not testable |
| main | A2 B3 e2e ValueRTS vs traditional rule | 1.0000 | – | not significant | not testable |
| main | A2 held-out e2e ValueRTS vs EkstaP | <0.0001 | – | significant | not testable |
| main | A2 held-out e2e ValueRTS vs NameRTS | 0.0261 | – | significant | not testable |
| main | A2 held-out e2e ValueRTS vs testmon | <0.0001 | – | significant | not testable |
| main | A2 held-out e2e ValueRTS vs traditional rule | <0.0001 | – | significant | not testable |
| main | A2 held-out share ValueRTS vs NameRTS | 0.1707 | 0.0402 | not significant | significant |
| sensitivity | B1 breaking pairs only, e2e, ValueRTS vs testmon | <0.0001 | 0.1206 | significant | not significant |
| sensitivity | B1 per-project medians, e2e, ValueRTS vs EkstaP | 0.2563 | 0.0293 | not significant | significant |
| sensitivity | B3 without session-level cases, e2e, ValueRTS vs EkstaP | <0.0001 | – | significant | not testable |
| sensitivity | B3 without session-level cases, e2e, ValueRTS vs NameRTS | <0.0001 | – | significant | not testable |
| sensitivity | B3 without session-level cases, e2e, ValueRTS vs testmon | 0.0005 | – | significant | not testable |
| sensitivity | B3 without session-level cases, e2e, ValueRTS vs traditional rule | 0.8750 | – | not significant | not testable |
| sensitivity | held-out per-project medians, e2e, ValueRTS vs EkstaP | 0.5110 | – | not significant | not testable |
| sensitivity | held-out per-project medians, e2e, ValueRTS vs NameRTS | 1.0000 | – | not significant | not testable |
| sensitivity | held-out per-project medians, e2e, ValueRTS vs testmon | 1.0000 | – | not significant | not testable |
| sensitivity | held-out per-project medians, e2e, ValueRTS vs traditional rule | 1.0000 | – | not significant | not testable |
| sensitivity | held-out without fsspec, e2e, ValueRTS vs EkstaP | <0.0001 | – | significant | not testable |
| sensitivity | held-out without fsspec, e2e, ValueRTS vs NameRTS | 0.0166 | – | significant | not testable |
| sensitivity | held-out without fsspec, e2e, ValueRTS vs testmon | <0.0001 | – | significant | not testable |
| sensitivity | held-out without fsspec, e2e, ValueRTS vs traditional rule | <0.0001 | – | significant | not testable |
| sensitivity | held-out without fsspec, share, ValueRTS vs testmon | <0.0001 | 0.2188 | significant | not significant |
| sensitivity | held-out without release merges and fsspec, e2e, ValueRTS vs EkstaP | <0.0001 | – | significant | not testable |
| sensitivity | held-out without release merges and fsspec, e2e, ValueRTS vs NameRTS | <0.0001 | – | significant | not testable |
| sensitivity | held-out without release merges and fsspec, e2e, ValueRTS vs testmon | <0.0001 | – | significant | not testable |
| sensitivity | held-out without release merges and fsspec, e2e, ValueRTS vs traditional rule | 0.1840 | – | not significant | not testable |
| sensitivity | held-out without release merges, e2e, ValueRTS vs EkstaP | <0.0001 | – | significant | not testable |
| sensitivity | held-out without release merges, e2e, ValueRTS vs NameRTS | <0.0001 | – | significant | not testable |
| sensitivity | held-out without release merges, e2e, ValueRTS vs testmon | <0.0001 | – | significant | not testable |
| sensitivity | held-out without release merges, e2e, ValueRTS vs traditional rule | 0.5110 | – | not significant | not testable |

## Against STATS_FINAL.md (25 Dec)

testmon on B1b, with the added entry:

| Cases | n | complete, main rule | complete, original rule | share mean | share median |
|---|---|---|---|---|---|
| breaking | 175 of 175 | 172 | 166 | 39.45% | 24.67% |
| all | 184 of 184 | 181 | 175 | 40.03% | 25.34% |

Tests that change at all (every family; every other test is identical):

| Family | Test | n | p | Holm p | decision changes |
|---|---|---|---|---|---|
| main | A1 B1b ValueRTS vs testmon | 183 → 184 | 0.2500 → 0.2500 | 1.0000 → 1.0000 | no |
| main | A1 B3 ValueRTS vs NameRTS | 314 → 314 | <0.0001 → <0.0001 | 0.0008 → 0.0008 | no |
| main | A1 B3 sphinx-doc__sphinx ValueRTS vs EkstaP | 84 → 84 | <0.0001 → <0.0001 | 0.0009 → 0.0008 | no |
| main | A2 B1b share ValueRTS vs testmon | 183 → 184 | <0.0001 → <0.0001 | 0.0009 → 0.0008 | no |
| original | A1 B1b ValueRTS vs testmon (original rule) | 183 → 184 | 0.0039 → 0.0039 | 0.0742 → 0.0742 | no |
