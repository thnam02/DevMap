> Predates the 24 Dec 2026 testmon re-recordings. It holds no testmon figures (ValueRTS v2.5.1 against v2.6.0 only), so none of it changes; for testmon's figures see results/stats/STATS.md (52d8d9a69) and results/TESTMON_FIGURES_20261224.md.

# v2.6.0 beside v2.5.1 (Track E)

**Scoring rule: missed_visible (the visible rule) is the main scoring; the original rule (missed) is beside it.**

Written 2026-12-19T09:37:15Z by `research/v2/v26_report.py` from the v2.5.1 rows and Track E's rows (`v26_rerun.py`: ValueRTS's selection redone on the stored maps with the tagged src; no test run, no recording). Columns: v2.5.1; v2.6.0 (the default set as released); v2.6.0 + order-in-file (F2's optional mode, off by default). Every column covers the same rows: a v2.5.1 row is compared only when both of its Track E rows exist.

## Check: every switch off on the tagged src gives the stored v2.5.1 entry

- **B1 (development projects):** 1194 of 1216 scenario rows equal (every comparable Track E row, counted or not)
- **Held-out:** 600 of 600 scenario rows equal (every comparable Track E row, counted or not)
- **B1b:** 295 of 295 scenario rows equal (every comparable Track E row, counted or not)
- **B3:** 339 of 343 scenario rows equal (every comparable Track E row, counted or not); 23 not comparable (instance map re-recorded 12-14/15, flagged below)

Every differing check row with its class (user, 2026-12-19; 49 rows: a 22, b 21, c 6, outside 0; verdict changed on 0). Track F starts when every row is in (a), (b) or (c) and no verdict changed; otherwise it is held for the user. Rows on a re-recorded B3 map (‡) are classified too.

- (a) identical after the tree-path rename
- (b) identical selection, another field differs
- (c) selection differs by at most 1% of the universe, same verdict under both rules
- outside (a)-(c)

| Bench | Project | Row | Scenario | Class | Detail |
|---|---|---|---|---|---|
| b1 | pylint | 1812899d04b5 | F | a | 160 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w1 |
| b1 | pylint | 1e0844804b87 | S | a | 1601 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w0 |
| b1 | pylint | 1e0844804b87 | F | a | 1601 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w0 |
| b1 | pylint | 2bb1a4494899 | F | a | 74 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w1 |
| b1 | pylint | 31cf98e81f24 | S | a | 688 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w0 |
| b1 | pylint | 31cf98e81f24 | F | a | 689 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w0 |
| b1 | pylint | 48473141e7bd | F | a | 24 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w1 |
| b1 | pylint | 512c8bee6cd2 | F | a | 92 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w1 |
| b1 | pylint | 58092f5273a8 | F | a | 111 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w1 |
| b1 | pylint | 77481a6e36fa | F | a | 151 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w0 |
| b1 | pylint | 7d6f3f230e03 | F | a | 83 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w2 |
| b1 | pylint | 7f5e9965f01a | F | a | 45 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w2 |
| b1 | pylint | a964b20b3a50 | F | a | 26 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w2 |
| b1 | pylint | b0c50ba7bc2e | F | a | 78 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w2 |
| b1 | pylint | c23674554a7f | F | a | 80 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w2 |
| b1 | pylint | cd7c012ea726 | F | a | 24 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w0 |
| b1 | pylint | d69d13a459d7 | F | a | 27 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w0 |
| b1 | pylint | e6cbd41e9322 | S | a | 559 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w0 |
| b1 | pylint | e6cbd41e9322 | F | a | 560 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w0 |
| b1 | pylint | ed5963235706 | F | a | 97 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w2 |
| b1 | pylint | f98805e130f5 | S | a | 1204 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w1 |
| b1 | pylint | f98805e130f5 | F | a | 1204 tests; stored ids renamed from trees/vo* to pylint/trees/b1-w1 |
| b3 | pydata__xarray | pydata__xarray-6744::verified/20241001_nfactorial ‡ | A | b | time_share 0.0224 -> 0.0215, test_s 2.28 -> 2.39 |
| b3 | sphinx-doc__sphinx | sphinx-doc__sphinx-11445::verified/20241125_enginelabs | A | c | 0 added, 1 dropped of universe 1851 (0.05%) |
| b3 | sphinx-doc__sphinx | sphinx-doc__sphinx-9602::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022 ‡ | A | b | time_share 0.2465 -> 0.242, test_s 10.79 -> 8.9 |
| b3 | sphinx-doc__sphinx | sphinx-doc__sphinx-9602::test/20250227_sweagent-claude-3-7-20250219 ‡ | A | b | time_share 0.5245 -> 0.5, test_s 22.96 -> 18.39 |
| b3 | sphinx-doc__sphinx | sphinx-doc__sphinx-9602::verified/20240918_lingma-agent_lingma-swe-gpt-72b ‡ | A | b | test_s 43.77 -> 36.79 |
| b3 | sphinx-doc__sphinx | sphinx-doc__sphinx-9602::verified/20251124_mini-v1.16.0_claude-opus-4-5-20251101 ‡ | A | b | time_share 0.2633 -> 0.2541, test_s 11.52 -> 9.35 |
| b3 | sympy__sympy | sympy__sympy-20801::verified/20241120_artemis_agent | A | b | test_s 1526.33 -> 1422.42 |
| b3 | sympy__sympy | sympy__sympy-20801::verified/20250520_openhands_devstral_small | A | b | test_s 1526.33 -> 1422.42 |
| b3 | sympy__sympy | sympy__sympy-20801::verified/20250901_entroPO_R2E_QwenCoder30BA3B | A | b | test_s 1526.33 -> 1422.42 |
| b3 | sympy__sympy | sympy__sympy-21379::verified/20240820_epam-ai-run-gpt-4o ‡ | A | b | test_s 1596.84 -> 1603.84 |
| b3 | sympy__sympy | sympy__sympy-21379::verified/20241202_amazon-q-developer-agent-20241202-dev ‡ | A | c | 0 added, 1 dropped of universe 9848 (0.01%) |
| b3 | sympy__sympy | sympy__sympy-21379::verified/20250726_mini-v1.0.0_gemini-2.5-pro ‡ | A | b | test_s 1596.84 -> 1603.84 |
| b3 | sympy__sympy | sympy__sympy-21596::verified/20241023_emergent ‡ | A | b | test_s 1547.81 -> 1576.44 |
| b3 | sympy__sympy | sympy__sympy-22402::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022 ‡ | A | c | 4 added, 1 dropped of universe 10211 (0.05%) |
| b3 | sympy__sympy | sympy__sympy-22456::verified/20250214_agentless_lite_o3_mini ‡ | A | b | time_share 0.0034 -> 0.0032, test_s 3.88 -> 3.59 |
| b3 | sympy__sympy | sympy__sympy-22456::verified/20250522_tools_claude-4-opus ‡ | A | b | test_s 1141.39 -> 1106.5 |
| b3 | sympy__sympy | sympy__sympy-22714::lite/20241203_KortixAI-AgentPress-sonnet-20241022 ‡ | A | b | time_share 0.0353 -> 0.0339, test_s 40.6 -> 37.33 |
| b3 | sympy__sympy | sympy__sympy-22714::verified/20240620_sweagent_claude3.5sonnet ‡ | A | b | time_share 0.0353 -> 0.0339, test_s 40.6 -> 37.33 |
| b3 | sympy__sympy | sympy__sympy-22714::verified/20240918_lingma-agent_lingma-swe-gpt-72b ‡ | A | b | time_share 0.0355 -> 0.0341, test_s 40.86 -> 37.59 |
| b3 | sympy__sympy | sympy__sympy-22714::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20 ‡ | A | b | time_share 0.0353 -> 0.0339, test_s 40.6 -> 37.33 |
| b3 | sympy__sympy | sympy__sympy-23534::verified/20240918_lingma-agent_lingma-swe-gpt-72b ‡ | A | b | test_s 1061.05 -> 1056.7 |
| b3 | sympy__sympy | sympy__sympy-24213::lite/20240728_sweagent_gpt4o ‡ | A | b | time_share 0.0119 -> 0.0106, test_s 15.93 -> 12.36 |
| b3 | sympy__sympy | sympy__sympy-24213::verified/20240820_epam-ai-run-gpt-4o ‡ | A | b | time_share 0.0119 -> 0.0106, test_s 15.93 -> 12.36 |
| b3 | sympy__sympy | sympy__sympy-24213::verified/20250527_amazon.nova-premier-v1.0 ‡ | A | b | time_share 0.0119 -> 0.0106, test_s 15.93 -> 12.36 |
| b3 | sympy__sympy | sympy__sympy-24562::verified/20241113_nebius-search-open-weight-models-11-24 ‡ | A | c | 8 added, 1 dropped of universe 10656 (0.08%) |
| b3 | sympy__sympy | sympy__sympy-24562::verified/20250110_blackboxai_agent_v1.1 ‡ | A | c | 8 added, 1 dropped of universe 10656 (0.08%) |
| b3 | sympy__sympy | sympy__sympy-24661::verified/20250726_mini-v1.0.0_gemini-2.0-flash ‡ | A | c | 6 added, 4 dropped of universe 10677 (0.09%) |

## B1 (development projects)

Per project: rows with a visible miss (missed tests), original rule beside in brackets; mean (median) share of test time, %.

| Project | Rows | v2.5.1: misses | v2.6.0: misses | v2.6.0 + order-in-file: misses | v2.5.1: time | v2.6.0: time | v2.6.0 + order-in-file: time |
|---|---|---|---|---|---|---|---|
| dask | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 42.6 (26.9) | 43.1 (26.9) | 51.8 (47.2) |
| datasette | 104 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 59.4 (70.3) | 62.0 (90.4) | 72.1 (94.1) |
| loguru | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 42.6 (18.1) | 42.6 (18.1) | 47.3 (49.9) |
| pvlib | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 10.0 (0.9) | 10.0 (0.9) | 10.5 (0.9) |
| pygments | 104 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 14.4 (2.1) | 14.7 (2.2) | 15.2 (2.2) |
| pylint | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 41.3 (31.9) | 41.3 (31.9) | 53.7 (64.3) |
| seaborn | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 31.8 (17.3) | 34.5 (18.1) | 41.1 (29.4) |
| sphinx | 100 | 3 (3) [3] | 3 (3) [3] | 3 (3) [3] | 39.9 (20.5) | 39.9 (20.5) | 66.5 (63.5) |
| sqlalchemy | 104 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 27.9 (2.5) | 28.0 (2.6) | 41.4 (3.9) |
| sqlglot | 104 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 56.0 (71.2) | 56.0 (71.2) | 60.0 (82.7) |
| sympy | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 24.4 (4.2) | 24.4 (4.2) | 35.7 (10.0) |
| xarray | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 37.8 (21.4) | 37.8 (21.4) | 43.1 (34.2) |
| **all** | 1216 | 3 (3) [3] | 3 (3) [3] | 3 (3) [3] | 35.7 (18.2) | 36.3 (18.3) | 44.9 (36.7) |

Pooled over the rows of every project: v2.5.1: complete 1213 of 1216 [original rule 1213], full suite 131; v2.6.0: complete 1213 of 1216 [original rule 1213], full suite 131; v2.6.0 + order-in-file: complete 1213 of 1216 [original rule 1213], full suite 131.
Order-in-file added tests on 822 scenario rows.

## Held-out

Per project: rows with a visible miss (missed tests), original rule beside in brackets; mean (median) share of test time, %.

| Project | Rows | v2.5.1: misses | v2.6.0: misses | v2.6.0 + order-in-file: misses | v2.5.1: time | v2.6.0: time | v2.6.0 + order-in-file: time |
|---|---|---|---|---|---|---|---|
| boto3 | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 2.0 (0.0) | 98.0 (100.0) | 98.0 (100.0) |
| fsspec | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 14.2 (6.3) | 14.2 (6.3) | 17.5 (7.5) |
| networkx | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 3.5 (0.0) | 7.5 (0.0) | 8.2 (0.0) |
| packaging | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 13.8 (8.4) | 13.8 (8.4) | 21.0 (13.7) |
| s3transfer | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 18.0 (7.8) | 18.0 (7.8) | 19.3 (8.0) |
| urllib3 | 100 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 21.8 (2.7) | 21.8 (2.7) | 28.3 (21.8) |
| **all** | 600 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 12.2 (3.6) | 28.9 (7.1) | 32.0 (11.4) |

Pooled over the rows of every project: v2.5.1: complete 600 of 600 [original rule 600], full suite 4; v2.6.0: complete 600 of 600 [original rule 600], full suite 4; v2.6.0 + order-in-file: complete 600 of 600 [original rule 600], full suite 4.
Order-in-file added tests on 330 scenario rows.

## B1b

Per project: rows with a visible miss (missed tests), original rule beside in brackets; mean (median) share of test time, %.

| Project | Rows | v2.5.1: misses | v2.6.0: misses | v2.6.0 + order-in-file: misses | v2.5.1: time | v2.6.0: time | v2.6.0 + order-in-file: time |
|---|---|---|---|---|---|---|---|
| mwaskom__seaborn | 9 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 13.7 (6.2) | 13.7 (6.2) | 23.0 (8.1) |
| pydata__xarray | 37 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 36.6 (10.5) | 36.6 (10.5) | 47.8 (32.3) |
| pylint-dev__pylint | 21 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 85.3 (100.0) | 85.1 (99.4) | 90.7 (99.6) |
| pytest-dev__pytest | 7 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 78.2 (100.0) | 78.2 (100.0) | 78.6 (100.0) |
| sphinx-doc__sphinx | 85 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 45.4 (34.1) | 45.4 (34.1) | 57.7 (59.9) |
| sympy__sympy | 25 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 15.1 (1.5) | 15.1 (1.5) | 22.5 (2.4) |
| **all** | 184 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 43.8 (28.2) | 43.8 (28.2) | 53.8 (57.6) |

Pooled over the rows of every project: v2.5.1: complete 184 of 184 [original rule 184], full suite 12; v2.6.0: complete 184 of 184 [original rule 184], full suite 12; v2.6.0 + order-in-file: complete 184 of 184 [original rule 184], full suite 12.
Order-in-file added tests on 165 scenario rows.

## B3

Per project: rows with a visible miss (missed tests), original rule beside in brackets; mean (median) share of test time, %.

| Project | Rows | v2.5.1: misses | v2.6.0: misses | v2.6.0 + order-in-file: misses | v2.5.1: time | v2.6.0: time | v2.6.0 + order-in-file: time |
|---|---|---|---|---|---|---|---|
| mwaskom__seaborn | 15 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 17.4 (4.3) | 17.4 (4.3) | 18.4 (4.3) |
| pydata__xarray (flagged rows ‡) | 74 | 0 (0) [0] | 0 (0) [0] | 0 (0) [0] | 44.6 (28.7) | 44.6 (28.7) | 59.2 (53.4) |
| pylint-dev__pylint | 18 | 0 (0) [0] | 0 (0) [1] | 0 (0) [1] | 88.9 (100.0) | 88.6 (99.5) | 92.8 (99.7) |
| pytest-dev__pytest | 8 | 0 (0) [1] | 0 (0) [1] | 0 (0) [1] | 64.7 (67.1) | 64.7 (67.1) | 67.6 (73.0) |
| sphinx-doc__sphinx (flagged rows ‡) | 84 | 16 (1715) [16] | 16 (1715) [16] | 4 (252) [4] | 49.8 (31.2) | 49.9 (31.2) | 62.5 (61.7) |
| sympy__sympy (flagged rows ‡) | 123 | 8 (449) [9] | 8 (449) [9] | 1 (19) [2] | 38.2 (3.5) | 39.0 (3.4) | 45.4 (16.2) |
| **all** | 322 | 24 (2164) [26] | 24 (2164) [27] | 5 (271) [8] | 45.2 (27.5) | 45.5 (28.7) | 55.0 (58.8) |

Pooled over the rows of every project: v2.5.1: complete 298 of 322 [original rule 296], full suite 60; v2.6.0: complete 298 of 322 [original rule 295], full suite 60; v2.6.0 + order-in-file: complete 317 of 322 [original rule 314], full suite 60.
Order-in-file added tests on 256 scenario rows.

**‡ Flagged: 23 rows (23 counted, in the table above) whose instance map was recorded again on 12-14/15.** The stored v2.5.1 row was selected with a map that no longer exists, so a v2.5.1 against v2.6.0 difference on them mixes the code change with the map change. Beside the stored row: every switch off on the same re-recorded map (Track E's check run); v2.6.0 against that column is the code change alone (user, 2026-12-18).

| Row | Counted | v2.5.1 stored: selected, visible misses | off, same map | v2.6.0 |
|---|---|---|---|---|
| pydata__xarray-6744::verified/20241001_nfactorial | yes | 26, 0 [0] | 26, 0 [0] | 26, 0 [0] |
| sphinx-doc__sphinx-9602::test/20241103_OpenHands-CodeAct-2.1 | yes | 57, 0 [0] | 57, 0 [0] | 57, 0 [0] |
| sphinx-doc__sphinx-9602::test/20250227_sweagent-claude-3-7-2 | yes | 121, 0 [0] | 121, 0 [0] | 121, 0 [0] |
| sphinx-doc__sphinx-9602::verified/20240918_lingma-agent_ling | yes | full suite, 0 [0] | full suite, 0 [0] | full suite, 0 [0] |
| sphinx-doc__sphinx-9602::verified/20251124_mini-v1.16.0_clau | yes | 77, 0 [0] | 77, 0 [0] | 77, 0 [0] |
| sympy__sympy-21379::verified/20240820_epam-ai-run-gpt-4o | yes | full suite, 0 [0] | full suite, 0 [0] | full suite, 0 [0] |
| sympy__sympy-21379::verified/20241202_amazon-q-developer-age | yes | 2060, 3 [3] | 2059, 3 [3] | 2059, 3 [3] |
| sympy__sympy-21379::verified/20250726_mini-v1.0.0_gemini-2.5 | yes | full suite, 0 [0] | full suite, 0 [0] | full suite, 0 [0] |
| sympy__sympy-21596::verified/20241023_emergent | yes | full suite, 0 [0] | full suite, 0 [0] | full suite, 0 [0] |
| sympy__sympy-22402::test/20241103_OpenHands-CodeAct-2.1-sonn | yes | 636, 16 [16] | 639, 16 [16] | 639, 16 [16] |
| sympy__sympy-22456::verified/20250214_agentless_lite_o3_mini | yes | 28, 0 [0] | 28, 0 [0] | 28, 0 [0] |
| sympy__sympy-22456::verified/20250522_tools_claude-4-opus | yes | 10220, 0 [0] | 10220, 0 [0] | 10220, 0 [0] |
| sympy__sympy-22714::lite/20241203_KortixAI-AgentPress-sonnet | yes | 155, 0 [0] | 155, 0 [0] | 155, 0 [0] |
| sympy__sympy-22714::verified/20240620_sweagent_claude3.5sonn | yes | 155, 0 [0] | 155, 0 [0] | 155, 0 [0] |
| sympy__sympy-22714::verified/20240918_lingma-agent_lingma-sw | yes | 171, 0 [0] | 171, 0 [0] | 171, 0 [0] |
| sympy__sympy-22714::verified/20250720_mini-v0.0.0-gpt-4o-202 | yes | 155, 0 [0] | 155, 0 [0] | 155, 0 [0] |
| sympy__sympy-23534::verified/20240918_lingma-agent_lingma-sw | yes | full suite, 0 [0] | full suite, 0 [0] | full suite, 0 [0] |
| sympy__sympy-24213::lite/20240728_sweagent_gpt4o | yes | 11, 0 [0] | 11, 0 [0] | 11, 0 [0] |
| sympy__sympy-24213::verified/20240820_epam-ai-run-gpt-4o | yes | 11, 0 [0] | 11, 0 [0] | 11, 0 [0] |
| sympy__sympy-24213::verified/20250527_amazon.nova-premier-v1 | yes | 11, 0 [0] | 11, 0 [0] | 11, 0 [0] |
| sympy__sympy-24562::verified/20241113_nebius-search-open-wei | yes | 3047, 0 [0] | 3054, 0 [0] | 3054, 0 [0] |
| sympy__sympy-24562::verified/20250110_blackboxai_agent_v1.1 | yes | 3047, 0 [0] | 3054, 0 [0] | 3054, 0 [0] |
| sympy__sympy-24661::verified/20250726_mini-v1.0.0_gemini-2.0 | yes | 600, 0 [0] | 602, 0 [0] | 602, 0 [0] |

## F3: dunders not compared because their value comes from a file git does not track (v2.6.0)

- B1 (development projects), pvlib: `pvlib.ivtools.sdm:__doc__ (pvlib/ivtools/sdm/__init__.py)` on 2 scenario rows
- B1 (development projects), pvlib: `pvlib.ivtools.sdm:__name__ (pvlib/ivtools/sdm/__init__.py)` on 2 scenario rows
- B1 (development projects), pvlib: `pvlib.ivtools.sdm:__package__ (pvlib/ivtools/sdm/__init__.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx._cli:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx._cli:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx._cli:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx._cli:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx._cli:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx._cli:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.application:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.application:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.application:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.application:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.application:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.application:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders._epub_base:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders._epub_base:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders._epub_base:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders._epub_base:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders._epub_base:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders._epub_base:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.changes:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.changes:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.changes:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.changes:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.changes:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.changes:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.dummy:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.dummy:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.dummy:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.dummy:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.dummy:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.dummy:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.epub3:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.epub3:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.epub3:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.epub3:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.epub3:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.epub3:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.gettext:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.gettext:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.gettext:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.gettext:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.gettext:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.gettext:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html._build_info:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html._build_info:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html._build_info:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html._build_info:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html._build_info:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html._build_info:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.html:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.theming:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.theming:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.theming:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.theming:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.theming:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.theming:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.transforms:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.transforms:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.transforms:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.transforms:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.transforms:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex.transforms:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.latex:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.linkcheck:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.linkcheck:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.linkcheck:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.linkcheck:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.linkcheck:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.linkcheck:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.manpage:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.manpage:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.manpage:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.manpage:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.manpage:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.manpage:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.singlehtml:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.singlehtml:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.singlehtml:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.singlehtml:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.singlehtml:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.singlehtml:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.texinfo:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.texinfo:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.texinfo:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.texinfo:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.texinfo:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.texinfo:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.text:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.text:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.text:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.text:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.text:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.text:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.xml:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.xml:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.xml:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.xml:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.xml:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders.xml:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.builders:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.build:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.build:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.build:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.build:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.build:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.build:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.quickstart:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.quickstart:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.quickstart:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.quickstart:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.quickstart:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.cmd.quickstart:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.config:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.config:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.config:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.config:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.config:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.config:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.code:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.code:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.code:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.code:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.code:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.code:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.other:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.other:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.other:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.other:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.other:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.other:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.patches:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.patches:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.patches:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.patches:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.patches:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.directives.patches:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c._symbol:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c._symbol:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c._symbol:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c._symbol:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c._symbol:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c._symbol:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.c:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.citation:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.citation:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.citation:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.citation:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.citation:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.citation:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp._symbol:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp._symbol:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp._symbol:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp._symbol:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp._symbol:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp._symbol:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.cpp:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.javascript:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.javascript:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.javascript:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.javascript:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.javascript:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.javascript:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.math:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.math:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.math:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.math:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.math:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.math:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.python:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.python:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.python:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.python:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.python:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.python:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.rst:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.rst:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.rst:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.rst:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.rst:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.rst:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.std:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.std:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.std:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.std:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.std:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.domains.std:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.indexentries:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.indexentries:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.indexentries:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.indexentries:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.indexentries:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.indexentries:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.toctree:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.toctree:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.toctree:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.toctree:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.toctree:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.adapters.toctree:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.asset:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.asset:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.asset:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.asset:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.asset:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.asset:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.toctree:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.toctree:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.toctree:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.toctree:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.toctree:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment.collectors.toctree:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.environment:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.events:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.events:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.events:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.events:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.events:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.events:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._cli:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._cli:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._cli:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._cli:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._cli:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._cli:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._extension:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._extension:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._extension:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._extension:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._extension:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._extension:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._generate:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._generate:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._generate:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._generate:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._generate:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._generate:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._shared:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._shared:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._shared:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._shared:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._shared:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.apidoc._shared:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._directive_options:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._directive_options:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._directive_options:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._directive_options:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._directive_options:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._directive_options:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._docstrings:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._docstrings:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._docstrings:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._docstrings:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._docstrings:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._documenters:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._generate:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._generate:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._generate:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._generate:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._member_finder:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._member_finder:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._member_finder:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._member_finder:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._member_finder:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._member_finder:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._names:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._names:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._signatures:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._signatures:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._signatures:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc._type_comments:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.importer:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.importer:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.importer:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.importer:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.importer:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.preserve_defaults:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.preserve_defaults:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.preserve_defaults:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.preserve_defaults:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.preserve_defaults:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.preserve_defaults:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.type_comment:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.type_comment:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.type_comment:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autodoc.type_comment:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosectionlabel:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosectionlabel:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosectionlabel:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosectionlabel:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosectionlabel:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosectionlabel:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary.generate:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary.generate:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary.generate:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary.generate:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary.generate:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary.generate:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.autosummary:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.coverage:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.coverage:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.coverage:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.coverage:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.coverage:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.coverage:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.doctest:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.doctest:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.doctest:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.doctest:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.doctest:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.doctest:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.duration:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.duration:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.duration:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.duration:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.duration:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.duration:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.extlinks:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.extlinks:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.extlinks:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.extlinks:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.extlinks:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.extlinks:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.graphviz:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.graphviz:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.graphviz:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.graphviz:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.graphviz:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.graphviz:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.imgmath:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.imgmath:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.imgmath:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.imgmath:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.imgmath:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.imgmath:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._load:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._load:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._load:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._load:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._load:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._load:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._resolve:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._resolve:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._resolve:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._resolve:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._resolve:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.intersphinx._resolve:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.napoleon.docstring:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.napoleon.docstring:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.napoleon.docstring:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.napoleon.docstring:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.napoleon.docstring:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.napoleon.docstring:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.todo:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.todo:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.todo:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.todo:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.todo:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.todo:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.viewcode:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.viewcode:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.viewcode:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.viewcode:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.viewcode:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.ext.viewcode:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.extension:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.extension:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.extension:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.extension:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.extension:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.extension:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.highlighting:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.highlighting:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.highlighting:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.highlighting:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.highlighting:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.highlighting:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.locale:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.locale:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.locale:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.locale:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.locale:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.locale:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.project:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.project:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.project:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.project:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.project:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.project:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.registry:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.registry:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.registry:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.registry:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.registry:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.registry:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.roles:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.roles:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.roles:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.roles:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.roles:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.roles:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.theming:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.theming:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.theming:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.theming:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.theming:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.theming:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.i18n:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.i18n:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.i18n:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.i18n:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.i18n:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.i18n:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms.images:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms.images:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms.images:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms.images:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms.images:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms.images:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms.post_transforms:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.transforms:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.display:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.display:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.display:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.display:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.display:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.display:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docfields:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docfields:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docfields:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docfields:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docfields:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docfields:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docutils:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docutils:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docutils:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docutils:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docutils:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.docutils:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.fileutil:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.fileutil:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.fileutil:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.fileutil:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.fileutil:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.fileutil:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.i18n:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.i18n:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.i18n:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.i18n:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.i18n:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.i18n:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.inventory:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.inventory:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.inventory:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.inventory:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.inventory:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.inventory:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.nodes:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.nodes:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.nodes:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.nodes:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.nodes:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.nodes:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.osutil:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.osutil:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.osutil:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.osutil:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.osutil:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.osutil:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.rst:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.rst:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.rst:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.rst:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.rst:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.util.rst:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.html5:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.html5:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.html5:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.html5:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.html5:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.html5:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.latex:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.latex:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.latex:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.latex:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.latex:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.latex:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.texinfo:__ (sphinx/ext/autodoc/_docstrings.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.texinfo:__ (sphinx/ext/autodoc/_generate.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.texinfo:__ (sphinx/ext/autodoc/_loader.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.texinfo:__ (sphinx/ext/autodoc/_names.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.texinfo:__ (sphinx/ext/autodoc/_signatures.py)` on 2 scenario rows
- B1 (development projects), sphinx: `sphinx.writers.texinfo:__ (sphinx/ext/autodoc/_type_comments.py)` on 2 scenario rows
- Held-out, urllib3: `urllib3._version:__all__ (src/urllib3/_version.py)` on 38 scenario rows
- Held-out, urllib3: `urllib3._version:__annotations__ (src/urllib3/_version.py)` on 38 scenario rows
- Held-out, urllib3: `urllib3._version:__name__ (src/urllib3/_version.py)` on 38 scenario rows
- Held-out, urllib3: `urllib3._version:__package__ (src/urllib3/_version.py)` on 38 scenario rows
- Held-out, urllib3: `urllib3._version:__version__ (src/urllib3/_version.py)` on 38 scenario rows
- Held-out, urllib3: `urllib3._version:__version_tuple__ (src/urllib3/_version.py)` on 38 scenario rows
- Held-out, urllib3: `urllib3.connection:__version__ (src/urllib3/_version.py)` on 38 scenario rows
- Held-out, urllib3: `urllib3:__version__ (src/urllib3/_version.py)` on 38 scenario rows
