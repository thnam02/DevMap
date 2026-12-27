# v2.6 gate table (Track C, real code)

Written 2026-12-18T13:48:42Z by `research/v2/v26_write.py` from Track C's records (`v26_eval.py`, selection only, on the stored maps). **Scoring rule: missed_visible (the visible rule) is the main scoring.** A case is complete when no confirmed failure is missed by the visible rule.

Measured (scenario rows with every configuration scored, of counted): B1 1216 of 1216; B1B 184 of 184; B3 84 of 84.

## Identity check: every switch off gives the stored v2.5.1 selection

Every measured scenario row is checked (PROVISO_FIX="", the v26 code): its raw selection against the stored v2.5.1 one, and its visible misses against the stored entry's. Records made before the Track C interpreter fix (pvlib and pygments, kept apart in v26eval-wrongpy-20261216) are not read.

**After the path rename** (user, 2026-12-17/18; pylint identity cause (b)): a test id that holds the absolute path of the tree it ran in (pylint's `test_crash[...]`, `test_package[...]`) names the stored run's worker tree on one side and Track C's tree on the other. Each row whose raw selection differs is compared again with every such path (`<work>/<project>/trees/<tree>`) replaced by one placeholder, as the redo's `valuerts_only._retree` renames them; a row still different after that is an identity mismatch the rename does not explain.

**Not comparable** (user, 2026-12-18): a B3 row whose instance map was recorded again on 12-14/15 (results/audit/b3_mapcommit.md) was selected with the stored row's own map, which no longer exists; Track C selects it at the re-recorded map's own commit. Such a row is neither matched nor failed: the identity counts are over the comparable rows, the non-comparable ones are counted beside and listed with their selection difference (results/audit/b3_mapcommit_identity.md). They stay in the cost and benefit figures, where each configuration is compared with off on the same map.

| Benchmark | Rows checked (comparable) | Not comparable | Selection equal | Equal after the path rename | Visible misses equal | All matched (after the rename) |
|---|---|---|---|---|---|---|
| B1 | 1216 | 0 | 1206 | 1216 | 1216 | yes |
| B1b | 184 | 0 | 166 | 183 | 184 | yes |
| B3 | 78 | 6 | 78 | 78 | 78 | yes |

- B1 equal only after the path rename (10): pylint 85c8f50f78 S, pylint 85c8f50f78 F, pylint 8d4c687fc4 S, pylint 8d4c687fc4 F, pylint 9e72867c1a S, pylint 9e72867c1a F, pylint ba26b715e1 S, pylint ba26b715e1 F, pylint d363fca110 S, pylint d363fca110 F
- B1b equal only after the path rename (17): pylint-dev__pylint-4330, pylint-dev__pylint-4339, pylint-dev__pylint-4421, pylint-dev__pylint-4516, pylint-dev__pylint-4551, pylint-dev__pylint-4604, pylint-dev__pylint-4661, pylint-dev__pylint-4669, pylint-dev__pylint-4703, pylint-dev__pylint-4812, pylint-dev__pylint-4858, pylint-dev__pylint-5136 ...
- B1b pylint-dev__pylint-4492 (full suite on one side): explained (closed 2026-12-18): the stored v2.5.1 redo renamed the map's tree-path fixture keys but not the references inside 8 test_crash/test_package entries, which moved the 90% early full-suite shortcut's figure from 90.356% to 89.740%, so the stored row went past the shortcut (all 1,364 tests listed) where Track C's off run falls back to the full suite; v2.5.1 and v2.6 code agree with each other (2 cold + 1 warm runs each, results/v26/identity_pylint_b1b-4492_*.json, identity_pylint_b1b-4492_share.txt); the scored result is the same
- B3 not comparable (6): the stored row's own map no longer exists (instance map re-recorded 12-14/15); selected new / stored, tests only in the stored / only in the new selection, verdict new / stored: sympy__sympy-21379::verified/20241202_amazon-q-developer-agent-20241202-dev 2059 / 2060, 1 / 0, incomplete / incomplete; sympy__sympy-22402::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022 639 / 636, 1 / 4, incomplete / incomplete; sympy__sympy-22456::verified/20250214_agentless_lite_o3_mini 28 / 28, 0 / 0, complete / complete; sympy__sympy-22714::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20 155 / 155, 0 / 0, complete / complete; sympy__sympy-24562::verified/20250110_blackboxai_agent_v1.1 3054 / 3047, 1 / 8, complete / complete; sympy__sympy-24661::verified/20250726_mini-v1.0.0_gemini-2.0-flash 602 / 600, 4 / 6, complete / complete

### Which commit each number came from

The v26 src commit of the checkout each Track C record was made in (scenario rows):

| Benchmark | Project | Commit (rows) |
|---|---|---|
| B1 | dask | 72496f9be0 (100) |
| B1 | datasette | 72496f9be0 (104) |
| B1 | loguru | 72496f9be0 (100) |
| B1 | pvlib | 72496f9be0 (100) |
| B1 | pygments | 72496f9be0 (104) |
| B1 | pylint | 72496f9be0 (100) |
| B1 | seaborn | 72496f9be0 (100) |
| B1 | sphinx | 72496f9be0 (100) |
| B1 | sqlalchemy | 72496f9be0 (104) |
| B1 | sqlglot | 72496f9be0 (104) |
| B1 | sympy | 72496f9be0 (100) |
| B1 | xarray | 72496f9be0 (100) |
| B1b | mwaskom__seaborn | 72496f9be0 (9) |
| B1b | pydata__xarray | 72496f9be0 (37) |
| B1b | pylint-dev__pylint | 72496f9be0 (21) |
| B1b | pytest-dev__pytest | 72496f9be0 (7) |
| B1b | sphinx-doc__sphinx | 72496f9be0 (85) |
| B1b | sympy__sympy | 72496f9be0 (25) |
| B3 | mwaskom__seaborn | 72496f9be0 (1) |
| B3 | pydata__xarray | 72496f9be0 (19) |
| B3 | pylint-dev__pylint | 72496f9be0 (3) |
| B3 | pytest-dev__pytest | 72496f9be0 (1) |
| B3 | sphinx-doc__sphinx | 72496f9be0 (23) |
| B3 | sympy__sympy | 72496f9be0 (37) |

## Gate table

‡ B3 includes 6 rows on an instance map recorded again on 12-14/15 (the stored v2.5.1 row's own map no longer exists): each configuration is compared with off on the same re-recorded map, so they stay in the B3 cost and benefit figures; they are not comparable in the identity check (user, 2026-12-18).

Time share: mean (median) share of test time per scenario row, off → configuration. pp: change of the mean.
Ship rule: (a) no case made incomplete on any benchmark; (b) B1 mean change at most +3 pp alone (+5 pp for the default set). F6 is exempt from (b) and must leave every selection unchanged.

Peak memory: the selection step's peak (cgroup memory.peak, MB), largest over the scenario rows where it was recorded (B1 dask, user 2026-12-17), off → configuration; see the memory section below.

| Row | What | B1 time share | B1b time share | B3 time share ‡ | Completed (B1 / B1b / B3) | Made incomplete | Rule (a) | Rule (b) | Ship by the rule | Peak memory |
|---|---|---|---|---|---|---|---|---|---|---|
| F1 | pylint base copy (top-level files) | 35.8 → 35.8 (+0.0 pp); median 18.2 → 18.2; 1216 rows | 43.8 → 43.8 (-0.0 pp); median 28.2 → 28.2; 184 rows | 41.8 → 41.8 (-0.0 pp); median 29.0 → 29.0; 84 rows | 0 of 3 / 0 of 0 / 0 of 24 | 0 | yes | +0.0 pp ≤ 3 | **ship** | 6,144 → 6,144 |
| F3 | dunder names compared (untracked-file values skipped) | 35.8 → 36.3 (+0.5 pp); median 18.2 → 18.3; 1216 rows | 43.8 → 43.8 (+0.0 pp); median 28.2 → 28.2; 184 rows | 41.8 → 41.8 (+0.0 pp); median 29.0 → 29.0; 84 rows | 0 of 3 / 0 of 0 / 0 of 24 | 0 | yes | +0.5 pp ≤ 3 | **ship** | 6,144 → 6,144 |
| F5 | name collision in test-side imports | 35.8 → 35.8 (+0.0 pp); median 18.2 → 18.2; 1216 rows | 43.8 → 43.8 (+0.0 pp); median 28.2 → 28.2; 184 rows | 41.8 → 41.8 (+0.0 pp); median 29.0 → 29.0; 84 rows | 0 of 3 / 0 of 0 / 0 of 24 | 0 | yes | +0.0 pp ≤ 3 | **ship** | 6,144 → 5,981 |
| F6 | compact map loader | 35.8 → 35.8 (+0.0 pp); median 18.2 → 18.2; 1216 rows | 43.8 → 43.8 (+0.0 pp); median 28.2 → 28.2; 184 rows | 41.8 → 41.8 (+0.0 pp); median 29.0 → 29.0; 84 rows | 0 of 3 / 0 of 0 / 0 of 24 | 0 | yes | exempt; every selection unchanged | **ship** | 6,144 → 5,993 |
| default | the default set F1+F3+F5+F6 | 35.8 → 36.3 (+0.5 pp); median 18.2 → 18.3; 1216 rows | 43.8 → 43.8 (-0.0 pp); median 28.2 → 28.2; 184 rows | 41.8 → 41.8 (-0.0 pp); median 29.0 → 29.0; 84 rows | 0 of 3 / 0 of 0 / 0 of 24 | 0 | yes | +0.5 pp ≤ 5 | **ship** | 6,144 → 5,996 |
| F2 | order-in-file mode (optional) | 35.8 → 44.5 (+8.7 pp); median 18.2 → 35.8; 1216 rows | 43.8 → 53.8 (+10.0 pp); median 28.2 → 57.6; 184 rows | 41.8 → 53.8 (+12.0 pp); median 29.0 → 59.1; 84 rows | 0 of 3 / 0 of 0 / 19 of 24 | 0 | yes | +8.7 pp > 3 | over the rule; optional mode, off by default (user) | 6,144 → 5,981 |
| default+F2 | the default set + F2's mode | 35.8 → 44.9 (+9.2 pp); median 18.2 → 36.7; 1216 rows | 43.8 → 53.8 (+10.0 pp); median 28.2 → 57.6; 184 rows | 41.8 → 53.8 (+12.0 pp); median 29.0 → 59.1; 84 rows | 0 of 3 / 0 of 0 / 19 of 24 | 0 | yes | +9.2 pp > 5 | over the rule; optional mode, off by default (user) | 6,144 → 5,684 |

## Peak memory of the selection step

Recorded per configuration where Track C ran with V26_MEMPEAK=1 (B1 dask, on the main slice at 6 GB, after its side-slice run was killed at 2 GB): the unit's cgroup memory.peak reset at the start of each configuration's step (page cache included, as MemoryMax counts it), and the summed RSS of the process tree sampled every 0.2 s. The plain map is read once before the configurations and stays in memory through them (F6 reads its compact map inside its own step, after the plain one is dropped).

| Configuration | Scenario rows | Peak MB, max | Peak MB, median | RSS tree MB, max | Rows over 2,048 MB |
|---|---|---|---|---|---|
| off | 116 | 6,144 | 5,330 | 3,489 | 116 |
| F1 | 116 | 6,144 | 5,330 | 3,471 | 116 |
| F3 | 116 | 6,144 | 5,344 | 4,311 | 116 |
| F5 | 116 | 5,981 | 5,318 | 3,349 | 116 |
| F6 | 116 | 5,993 | 5,106 | 2,567 | 113 |
| default | 116 | 5,996 | 4,906 | 2,718 | 106 |
| F2 | 116 | 5,981 | 5,318 | 3,360 | 116 |
| default+F2 | 116 | 5,684 | 4,834 | 2,558 | 99 |

The plain map's load alone: peak 6,045 MB max, 5,134 MB median.

Every switch off (v2.5.1 behaviour) itself goes over 2 GB (largest 6,144 MB), so the 2 GB kill is not caused by a fix.

For comparison, the peak the systemd journal recorded for each Track C selection unit (the whole `v26_eval.py select` process for that project, every configuration together, page cache included; side-slice units are capped at 2 GB, so 2,048 MB there means the cap was reached):

| Unit | Ended (UTC) | Peak MB | Killed |
|---|---|---|---|
| v26eval-select-b1-loguru | 2026-12-16 08:28:52 | 165 | no |
| v26eval-select-b1-loguru | 2026-12-16 08:36:23 | 310 | no |
| v26eval-select-b1-pvlib | 2026-12-16 08:56:08 | 479 | no |
| v26eval-select-b1-pygments | 2026-12-16 11:27:00 | 848 | no |
| v26eval-select-b1-pvlib | 2026-12-16 12:18:58 | 734 | no |
| v26x-test | 2026-12-16 12:43:20 | 725 | no |
| v26eval-select-b1-pygments | 2026-12-16 14:50:13 | 832 | no |
| v26eval-select-b1-loguru | 2026-12-16 14:59:26 | 336 | no |
| v26eval-select-b1-datasette | 2026-12-16 15:49:16 | 1,741 | no |
| v26eval-select-b1-sqlglot | 2026-12-16 17:23:08 | 1,024 | no |
| v26eval-select-b1-pylint | 2026-12-16 17:56:41 | 2,048 | no |
| v26eval-select-b1-seaborn | 2026-12-16 19:08:24 | 1,024 | no |
| v26eval-select-b1-sphinx | 2026-12-17 03:05:13 | 2,048 | no |
| v26eval-select-b1-xarray | 2026-12-17 05:45:05 | 2,048 | **yes (oom-kill)** |
| v26eval-select-b1b | 2026-12-17 08:53:37 | 2,048 | no |
| v26eval-select-b3-mwaskom__seaborn | 2026-12-17 08:55:02 | 672 | no |
| v26eval-select-b3-pydata__xarray | 2026-12-17 09:18:01 | 2,048 | no |
| v26eval-select-b3-pylint-dev__pylint | 2026-12-17 09:26:04 | 441 | no |
| v26eval-select-b3-pytest-dev__pytest | 2026-12-17 09:26:09 | 334 | no |
| v26eval-select-b3-sphinx-doc__sphinx | 2026-12-17 09:40:36 | 1,126 | no |
| v26eval-select-b1-dask | 2026-12-17 09:41:38 | 2,048 | **yes (oom-kill)** |
| v26x-v26_explainpy-pick | 2026-12-17 09:44:50 | 423 | no |
| v26x-v26_explainpy-run-pygments | 2026-12-17 09:46:38 | 534 | no |
| v26x-v26_explainpy-run-datasette | 2026-12-17 09:48:11 | 716 | no |
| v26x-v26_explainpy-run-seaborn | 2026-12-17 09:50:53 | 772 | no |
| v26x-v26_explainpy-run-xarray | 2026-12-17 09:52:41 | 2,048 | **yes (oom-kill)** |
| v26x-v26_writepy---preliminary | 2026-12-17 09:52:45 | 1 | no |
| v26c-b1-sympy | 2026-12-17 16:16:01 | 6,144 | no |
| v26c-b1-sqlalchemy | 2026-12-17 19:49:14 | 6,144 | no |
| v26c-f6mem | 2026-12-17 20:00:07 | 6,144 | no |
| v26c-b3-sympy | 2026-12-17 22:12:45 | 6,144 | no |
| v26c-b3-mapcommit-sample | 2026-12-18 05:35:08 | 3,482 | no |
| v26c-b1b-sympy | 2026-12-18 07:04:08 | 5,427 | no |
| v26c-b1b-sympy | 2026-12-18 07:14:45 | 3,072 | no |
| v26c-b3-mapcommit-rest | 2026-12-18 08:13:32 | 3,482 | no |
| v26c-b1-dask | 2026-12-18 09:26:51 | 6,144 | no |
| v26c-b1-xarray | 2026-12-18 09:38:14 | 3,584 | no |
| v26c-explain-xarray | 2026-12-18 09:41:37 | 3,174 | no |
| v26c-explain-pick | 2026-12-18 09:41:40 | 0 | no |
| v26c-explain-run | 2026-12-18 09:45:21 | 6,144 | **yes (oom-kill)** |
| v26c-write | 2026-12-18 09:45:30 | 1,434 | no |
| v26c-b1b-sympy-final | 2026-12-18 13:15:01 | 1,843 | no |
| v26c-write-final | 2026-12-18 13:15:07 | 2,253 | no |
| v26x-3e4da2348053-S | 2026-12-18 13:35:59 | 2,662 | no |
| v26x-7b95e267c867-S | 2026-12-18 13:38:30 | 2,560 | no |
| v26x-8b3f58444cfc-S | 2026-12-18 13:41:07 | 2,560 | no |
| v26x-a4ceb755ab60-S | 2026-12-18 13:44:02 | 2,560 | no |
| v26x-36e47d3a2818-S | 2026-12-18 13:45:49 | 2,765 | no |
| v26x-ca87553c6aa3-S | 2026-12-18 13:48:09 | 2,765 | no |
| v26x-write | 2026-12-18 13:48:12 | 0 | no |

## B1 per development project (mean time share change, pp; cases completed)

| Project | Rows | Off mean | F1 | F3 | F5 | F6 | default | F2 | default+F2 |
|---|---|---|---|---|---|---|---|---|---|
| dask | 100 | 42.6 | +0.0 | +0.6 | +0.0 | +0.0 | +0.6 | +8.9 | +9.3 |
| datasette | 104 | 59.4 | +0.0 | +2.6 | +0.0 | +0.0 | +2.6 | +10.1 | +12.7 |
| loguru | 100 | 42.6 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +4.7 | +4.7 |
| pvlib | 100 | 10.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.4 | +0.4 |
| pygments | 104 | 14.4 | +0.0 | +0.3 | +0.0 | +0.0 | +0.3 | +0.5 | +0.7 |
| pylint | 100 | 41.8 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +12.3 | +12.3 |
| seaborn | 100 | 31.8 | +0.0 | +2.7 | +0.0 | +0.0 | +2.7 | +7.2 | +9.3 |
| sphinx | 100 | 39.9 | +0.0 (0/3) | +0.0 (0/3) | +0.0 (0/3) | +0.0 (0/3) | +0.0 (0/3) | +26.6 (0/3) | +26.6 (0/3) |
| sqlalchemy | 104 | 27.9 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +13.4 | +13.4 |
| sqlglot | 104 | 56.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +4.0 | +4.0 |
| sympy | 100 | 24.4 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +11.3 | +11.3 |
| xarray | 100 | 37.8 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +5.4 | +5.4 |

## Benefit side: cases completed and made incomplete, per configuration

‡ B3 includes 6 rows on an instance map recorded again on 12-14/15 (the stored v2.5.1 row's own map no longer exists): each configuration is compared with off on the same re-recorded map, so they stay in the B3 cost and benefit figures; they are not comparable in the identity check (user, 2026-12-18).

A case is incomplete when the visible rule finds a confirmed failure missed. Completed: incomplete with off, complete with the configuration. Made incomplete: complete with off, incomplete with the configuration. Over the parts measured so far.

| Configuration | B1 completed / made incomplete (incomplete with off) | B1b | B3 ‡ |
|---|---|---|---|
| F1 | 0 / 0 (3 of 1216) | 0 / 0 (0 of 184) | 0 / 0 (24 of 84) |
| F3 | 0 / 0 (3 of 1216) | 0 / 0 (0 of 184) | 0 / 0 (24 of 84) |
| F5 | 0 / 0 (3 of 1216) | 0 / 0 (0 of 184) | 0 / 0 (24 of 84) |
| F6 | 0 / 0 (3 of 1216) | 0 / 0 (0 of 184) | 0 / 0 (24 of 84) |
| default | 0 / 0 (3 of 1216) | 0 / 0 (0 of 184) | 0 / 0 (24 of 84) |
| F2 | 0 / 0 (3 of 1216) | 0 / 0 (0 of 184) | 19 / 0 (24 of 84) |
| default+F2 | 0 / 0 (3 of 1216) | 0 / 0 (0 of 184) | 19 / 0 (24 of 84) |

Case ids:

- F2, B3 completed: sphinx-doc__sphinx sphinx-doc__sphinx-10323::verified/20250112_ugaiforge A, sphinx-doc__sphinx sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano A, sphinx-doc__sphinx sphinx-doc__sphinx-10449::verified/20241120_artemis_agent A, sphinx-doc__sphinx sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent_v1.1 A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20250410_cortexa A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6 A, sphinx-doc__sphinx sphinx-doc__sphinx-10807::test/20240620_sweagent_claude3.5sonnet A, sphinx-doc__sphinx sphinx-doc__sphinx-10807::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 A, sphinx-doc__sphinx sphinx-doc__sphinx-11510::verified/20250822_mini-v1.9.1_glm-4.5 A, sphinx-doc__sphinx sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16 A, sphinx-doc__sphinx sphinx-doc__sphinx-9902::test/20240820_honeycomb A, sympy__sympy sympy__sympy-21379::lite/20240806_SuperCoder2.0 A, sympy__sympy sympy__sympy-21379::verified/20241202_amazon-q-developer-agent-20241202-dev A, sympy__sympy sympy__sympy-21932::test/20240620_sweagent_claude3.5sonnet A, sympy__sympy sympy__sympy-22402::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022 A, sympy__sympy sympy__sympy-22402::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 A, sympy__sympy sympy__sympy-23950::verified/20240918_lingma-agent_lingma-swe-gpt-7b A, sympy__sympy sympy__sympy-24661::verified/20241106_navie-2-gpt4o-sonnet A
- default+F2, B3 completed: sphinx-doc__sphinx sphinx-doc__sphinx-10323::verified/20250112_ugaiforge A, sphinx-doc__sphinx sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano A, sphinx-doc__sphinx sphinx-doc__sphinx-10449::verified/20241120_artemis_agent A, sphinx-doc__sphinx sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent_v1.1 A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20250410_cortexa A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6 A, sphinx-doc__sphinx sphinx-doc__sphinx-10807::test/20240620_sweagent_claude3.5sonnet A, sphinx-doc__sphinx sphinx-doc__sphinx-10807::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 A, sphinx-doc__sphinx sphinx-doc__sphinx-11510::verified/20250822_mini-v1.9.1_glm-4.5 A, sphinx-doc__sphinx sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16 A, sphinx-doc__sphinx sphinx-doc__sphinx-9902::test/20240820_honeycomb A, sympy__sympy sympy__sympy-21379::lite/20240806_SuperCoder2.0 A, sympy__sympy sympy__sympy-21379::verified/20241202_amazon-q-developer-agent-20241202-dev A, sympy__sympy sympy__sympy-21932::test/20240620_sweagent_claude3.5sonnet A, sympy__sympy sympy__sympy-22402::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022 A, sympy__sympy sympy__sympy-22402::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 A, sympy__sympy sympy__sympy-23950::verified/20240918_lingma-agent_lingma-swe-gpt-7b A, sympy__sympy sympy__sympy-24661::verified/20241106_navie-2-gpt4o-sonnet A

By project (completed / made incomplete; incomplete with off in brackets):

| Bench | Project | F1 | F3 | F5 | F6 | default | F2 | default+F2 |
|---|---|---|---|---|---|---|---|---|
| B1 | dask | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | datasette | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | loguru | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | pvlib | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | pygments | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | pylint | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | seaborn | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | sphinx | 0 / 0 (3) | 0 / 0 (3) | 0 / 0 (3) | 0 / 0 (3) | 0 / 0 (3) | 0 / 0 (3) | 0 / 0 (3) |
| B1 | sqlalchemy | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | sqlglot | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | sympy | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | xarray | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | mwaskom__seaborn | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | pydata__xarray | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | pylint-dev__pylint | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | pytest-dev__pytest | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | sphinx-doc__sphinx | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | sympy__sympy | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B3 | mwaskom__seaborn | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B3 | pydata__xarray | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B3 | pylint-dev__pylint | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B3 | pytest-dev__pytest | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B3 | sphinx-doc__sphinx | 0 / 0 (16) | 0 / 0 (16) | 0 / 0 (16) | 0 / 0 (16) | 0 / 0 (16) | 12 / 0 (16) | 12 / 0 (16) |
| B3 | sympy__sympy | 0 / 0 (8) | 0 / 0 (8) | 0 / 0 (8) | 0 / 0 (8) | 0 / 0 (8) | 7 / 0 (8) | 7 / 0 (8) |

## F2: the cases it leaves incomplete, and why

Cases incomplete with off and still incomplete with F2 (order-in-file mode), with the cause of the tests it still misses, from the stored diagnosis (`results/b3/MISS_DIAGNOSIS_B3.notes.md`). F2 orders the tests that share a build; it does not reach a test whose miss has another cause.

| Bench | Case | Missed with off | Missed with F2 | Cause |
|---|---|---|---|---|
| B1 | sphinx 1156555fcc63 S | 1 | 1 | order-dependent (results/ORDER_DEPENDENT.md; diagnosed in results/b1/MISS_DIAGNOSIS_SPHINX.md): `test_import_native_module_stubs` fails alone at the parent and at the commit (the stub of the native test module is found only through pyximport's finder, which `tests/test_ext_autodoc/test_ext_autodoc.py` installs when it is imported); in scenario S that file does not collect, so the finder is never installed. ValueRTS selects that file; the test's own record never holds the changed code. No shared build: F2 does not reach it |
| B1 | sphinx dcfaa98e8072 S | 1 | 1 | order-dependent (results/ORDER_DEPENDENT.md; diagnosed in results/b1/MISS_DIAGNOSIS_SPHINX.md): `test_import_native_module_stubs` fails alone at the parent and at the commit (the stub of the native test module is found only through pyximport's finder, which `tests/test_ext_autodoc/test_ext_autodoc.py` installs when it is imported); in scenario S that file does not collect, so the finder is never installed. ValueRTS selects that file; the test's own record never holds the changed code. No shared build: F2 does not reach it |
| B1 | sphinx fdf5411c1c32 S | 1 | 1 | order-dependent (results/ORDER_DEPENDENT.md; diagnosed in results/b1/MISS_DIAGNOSIS_SPHINX.md): `test_import_native_module_stubs` fails alone at the parent and at the commit (the stub of the native test module is found only through pyximport's finder, which `tests/test_ext_autodoc/test_ext_autodoc.py` installs when it is imported); in scenario S that file does not collect, so the finder is never installed. ValueRTS selects that file; the test's own record never holds the changed code. No shared build: F2 does not reach it |
| B3 | sphinx-doc__sphinx-10323::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20 | 27 | 2 | name lookup in code the tests ran (notes, section G): the patch renames a method of LiteralIncludeReader; the `warnings` test root's tests look it up (`self.prepend_filter`) in `read` before the encoding error, so after the patch they fail with AttributeError. Their base records hold `read` and `read_file`, never the removed filter: no rule links them. Not a shared build, so F2's order does not reach them |
| B3 | sphinx-doc__sphinx-10449::verified/20240918_lingma-agent_lingma-swe-gpt-72b | 481 | 246 | name lookup at import time (notes, section H): the patch annotates a parameter of `augment_descriptions_with_types` with `Config`, which `sphinx/ext/autodoc/typehints.py` never imports, so the module raises NameError when imported (mostly in setup). The tests' records hold the changed function only in their fixtures' setup, or not at all; F2 completes those reached through a shared build only |
| B3 | sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-PatcheR | 196 | 2 | cross-file state (notes, section H's table: 2 cross-file; the same two apidoc tests as sphinx-9698 lingma, traced in section F, not traced for this case): a module cached by an earlier test file in the same session lets `autodoc_target` import; alone, the tests never run the changed function, so their records hold none of it. No shared build: F2 does not reach them |
| B3 | sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_lingma-swe-gpt-7b | 196 | 2 | cross-file state (notes, section F, traced 2026-12-07): `test_ext_apidoc.py::test_simple` and `::test_multibyte_parameters` reach `PyProperty.get_index_text` only through a module cached by an earlier test file in the session; alone and with their file they pass and never call it. No shared build: F2 does not reach them |
| B3 | sympy__sympy-23534::verified/20240920_solver | 32 | 19 | not diagnosed |

Tests F2 still misses (first 3 per case):

- 1156555fcc63a065424ee5718ea037884745943a: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- dcfaa98e80727418b3f5ad631ecdf82507180584: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- fdf5411c1c329c8242eef939dfc639e03f1ba42c: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- sphinx-doc__sphinx-10323::verified/20250720_mini-v0.0.0-gpt-: `tests/test_build_html.py::test_html_warnings`, `tests/test_build_texinfo.py::test_texinfo_warnings`
- sphinx-doc__sphinx-10449::verified/20240918_lingma-agent_lin: `tests/test_api_translator.py::test_html_translator`, `tests/test_application.py::test_build_specific`, `tests/test_application.py::test_emit_with_nonascii_name_node`
- sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-Pat: `tests/test_ext_apidoc.py::test_multibyte_parameters`, `tests/test_ext_apidoc.py::test_simple`
- sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_ling: `tests/test_ext_apidoc.py::test_multibyte_parameters`, `tests/test_ext_apidoc.py::test_simple`
- sympy__sympy-23534::verified/20240920_solver: `sympy/algebras/tests/test_quaternion.py::test_quaternion_construction`, `sympy/core/tests/test_noncommutative.py::test_adjoint`, `sympy/matrices/expressions/tests/test_applyfunc.py`

## F3: dunders not compared because their value comes from a file git does not track

How it is detected: before each snapshot the tool lists the tree's untracked .py files (`git ls-files --others -- '*.py'`, ignored files included; an export has none). In the snapshot process, a module-level dunder is skipped when its value is the very object that one of those modules holds (`from ._version import version as __version__`). None, booleans and numbers are never matched. The skip applies to both sides of the comparison.

| Benchmark | Project | Dunder | Untracked file | Scenario rows |
|---|---|---|---|---|
| b1 | pvlib | `pvlib.ivtools.sdm:__doc__` | pvlib/ivtools/sdm/__init__.py | 2 |
| b1 | pvlib | `pvlib.ivtools.sdm:__name__` | pvlib/ivtools/sdm/__init__.py | 2 |
| b1 | pvlib | `pvlib.ivtools.sdm:__package__` | pvlib/ivtools/sdm/__init__.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._docstrings:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._docstrings:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._docstrings:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._docstrings:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._docstrings:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._documenters:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._generate:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._generate:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._generate:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._generate:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._names:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._names:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._signatures:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._signatures:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._signatures:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._type_comments:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.importer:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.importer:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.importer:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.importer:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.importer:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.type_comment:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.type_comment:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.type_comment:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.type_comment:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_type_comments.py | 2 |

Dunders that F3 compared and found changed (scenario rows):

- b1 dask: `dask.dataframe.utils:__annotations__` in 2 rows
- b1 dask: `dask:__git_revision__` in 40 rows
- b1 datasette: `datasette.app:__version__` in 6 rows
- b1 datasette: `datasette.cli:__version__` in 6 rows
- b1 datasette: `datasette.telemetry:__doc__` in 2 rows
- b1 datasette: `datasette.telemetry:__version__` in 2 rows
- b1 datasette: `datasette.telemetry_registry:__doc__` in 2 rows
- b1 datasette: `datasette.telemetry_testing:__doc__` in 2 rows
- b1 datasette: `datasette.version:__version__` in 6 rows
- b1 datasette: `datasette.version:__version_info__` in 6 rows
- b1 datasette: `datasette.views.index:__version__` in 6 rows
- b1 datasette: `datasette:__version__` in 6 rows
- b1 datasette: `datasette:__version_info__` in 6 rows
- b1 loguru: `loguru._logger:__doc__` in 6 rows
- b1 loguru: `loguru:__version__` in 2 rows
- b1 pvlib: `pvlib.bifacial.pvfactors:__doc__` in 2 rows
- b1 pygments: `pygments.cmdline:__version__` in 2 rows
- b1 pygments: `pygments.lexers.configs:__all__` in 2 rows
- b1 pygments: `pygments.lexers:__all__` in 2 rows
- b1 pygments: `pygments:__version__` in 2 rows
- b1 pylint: `pylint.checkers.classes.class_checker:__annotations__` in 2 rows
- b1 pylint: `pylint.checkers.refactoring.refactoring_checker:__annotations__` in 2 rows
- b1 pylint: `pylint.checkers.symilar:__annotations__` in 2 rows
- b1 pylint: `pylint.checkers.typecheck:__annotations__` in 2 rows
- b1 pylint: `pylint.extensions.mccabe:__annotations__` in 2 rows
- b1 seaborn: `seaborn:__version__` in 6 rows
- b1 sphinx: `sphinx.ext.autodoc._directive_options:__annotations__` in 2 rows
- b1 sphinx: `sphinx.ext.autodoc.importer:__annotations__` in 4 rows
- b1 sphinx: `sphinx.ext.autodoc:__all__` in 6 rows
- b1 sphinx: `sphinx.util.typing:__annotations__` in 2 rows
- b1 sqlalchemy: `sqlalchemy:__version__` in 10 rows
- b1 sqlglot: `sqlglot.typing:__annotations__` in 2 rows
- b1 sympy: `sympy.utilities.lambdify:__annotations__` in 4 rows
- b1 xarray: `xarray.indexes:__all__` in 6 rows
- b1 xarray: `xarray:__all__` in 2 rows
- b1b pydata__xarray: `xarray.backends.file_manager:__annotations__` in 1 rows
- b1b pydata__xarray: `xarray.plot:__doc__` in 1 rows
- b1b pylint-dev__pylint: `pylint.message:__all__` in 1 rows
- b1b pylint-dev__pylint: `pylint.reporters:__all__` in 1 rows
- b1b pylint-dev__pylint: `pylint.utils:__all__` in 1 rows
- b1b sphinx-doc__sphinx: `sphinx.addnodes:__annotations__` in 1 rows
- b3 pydata__xarray: `xarray.backends.file_manager:__annotations__` in 1 rows
- b3 pydata__xarray: `xarray.coding:__all__` in 1 rows
- b3 pydata__xarray: `xarray.coding:__doc__` in 1 rows
- b3 sphinx-doc__sphinx: `sphinx.util:__all__` in 1 rows

F6's map load: median 0.45 s, max 11.91 s (1484 loads; the memory is measured separately on sqlalchemy).

## F6: in the default set, on two conditions

User, 2026-12-16: the memory condition is met (VALUERTS_MEMORY.md, 6f291835: ValueRTS's own peak on sqlalchemy 3,836 to 4,540 MB PSS over 10 cold v2.5.1 selections, 6 of 10 above 4,096 MB). F6 goes into the default set provided (1) its selection equals off's on every Track C row (the F6 row of the gate table: every selection unchanged) and (2) its memory and time are reported before and after (below). It stays exempt from the +3 pp rule, since it selects nothing.

Before and after on sqlalchemy (`v26_f6mem.py`, src commit 72496f9be0, status done): per pair and scenario, one fresh process each, a cold selection; off = PROVISO_FIX="" (json.load), F6 = PROVISO_FIX=F6 (the compact loader). PSS and RSS are summed over the process tree, sampled every 0.2 s; MB is MiB.

| Pair | Sc | Map MB | Load s off → F6 | Select s off → F6 | Peak PSS MB off → F6 | VmHWM MB off → F6 | Same selection |
|---|---|---|---|---|---|---|---|
| 6721d16d5ff2 | F | 767.0 | 3.56 → 6.52 | 6.59 → 3.83 | 4191 → 1595 | 4156 → 1567 | yes |
| 6721d16d5ff2 | S | 767.0 | 7.01 → 6.69 | 6.97 → 3.95 | 4192 → 1594 | 4156 → 1567 | yes |
| 6dfabf42c6de | F | 759.2 | 4.51 → 6.9 | 62.45 → 57.82 | 4143 → 1578 | 4109 → 1552 | yes |
| 6dfabf42c6de | S | 759.2 | 6.99 → 7.16 | 61.94 → 55.78 | 4144 → 1578 | 4109 → 1552 | yes |
| 6f8998793074 | F | 756.2 | 3.86 → 6.78 | 7.9 → 5.14 | 3961 → 1541 | 4068 → 1552 | yes |
| 6f8998793074 | S | 756.2 | 6.53 → 7.83 | 7.81 → 5.0 | 4034 → 1534 | 4067 → 1552 | yes |
| a38c6af9ca88 | F | 764.5 | 4.37 → 7.01 | 57.31 → 54.08 | 4551 → 1947 | 4315 → 1713 | yes |
| a38c6af9ca88 | S | 764.5 | 4.69 → 9.04 | 54.87 → 52.15 | 4547 → 3349 | 4315 → 1713 | yes |
| a9956b1ab725 | F | 722.3 | 4.31 → 6.5 | 3.66 → 2.35 | 3855 → 1457 | 3904 → 1468 | yes |
| a9956b1ab725 | S | 722.3 | 4.22 → 8.34 | 4.07 → 2.2 | 3850 → 1457 | 3903 → 1468 | yes |

- peak PSS MB: median 4,143.5 → 1,578.0; max 4,551.0 → 3,349.0 (10 selections)
- VmHWM MB: median 4,109.0 → 1,552.0; max 4,315.0 → 1,713.0 (10 selections)
- map load s: median 4.4 → 7.0; max 7.0 → 9.0 (10 selections)
- selection s: median 7.9 → 5.1; max 62.5 → 57.8 (10 selections)

## Per fix: the 5 development pairs with the largest increase in tests selected

From `v26_explain.py` (its pick rule is fixed in the script: B1 development projects only, the increase over off in selected tests, the larger of the pair's scenarios). The reason is the tool's own: its full-suite reason when it runs everything, otherwise its impact report (edited functions, import-time values that changed, the tests that depend on it) and the order-in-file count. Each pair is selected again for this; "same as Track C" says whether that gave Track C's selection.

Picked 2026-12-18T09:41:40Z from the records then measured; pairs with any increase: F1 0, F3 24, F5 0, F6 0, F2 361, default 24, default+F2 371.

**F1** (pylint base copy (top-level files)): no development pair selects more tests than off.

**F3** (dunder names compared (untracked-file values skipped))
- dask 7751beb21807 S: 10129 → 17389 (+7260). edited functions: _ (dask/dataframe/backends.py), concat_pandas (dask/dataframe/backends.py), ArrowDatasetEngine.initialize_write (dask/dataframe/io/parquet/arrow.py), register_pandas (dask/tokenize.py), register_pyarrow (dask/tokenize.py); module values __git_revision__ changed at import (dask); module values PYARROW_GE_2101 changed at import (dask.dataframe._compat); module values __annotations__, _object changed at import (dask.dataframe.utils); tests that depend on it: 17155 in 149 files, e.g. dask/dataframe/dask_expr/tests/test_collection.py (2865), dask/dataframe/tests/test_groupby.py (1916), dask/array/tests/test_creation.py (1499), dask/dataframe/tests/test_ufunc.py (927), dask/array/tests/test_routines.py (727), dask/dataframe/tests/test_dataframe.py (624); import-time values changed only with the fix: `dask.dataframe.utils:__annotations__`, `dask:__git_revision__`; added over off: 7280 tests in 120 files (dask/array/tests/test_creation.py 1499, dask/array/tests/test_routines.py 727, dask/array/tests/test_array_core.py 571) [explained at src 72496f9be0]
  - `__version__`: generated or computed file (dask/__init__.py:20:__version__ = versions["version"]); the pair's diff does not change it
- sqlalchemy a4ceb755ab60 S: 61 → 5962 (+5901). module values __version__ changed at import (sqlalchemy); tests that depend on it: 6012 in 49 files, e.g. test/sql/test_types.py (3135), test/dialect/postgresql/test_types.py (687), test/sql/test_compiler.py (456), test/dialect/postgresql/test_compiler.py (322), test/dialect/mssql/test_types.py (183), test/dialect/mssql/test_compiler.py (173); import-time values changed only with the fix: `sqlalchemy:__version__`; added over off: 5901 tests in 44 files (test/sql/test_types.py 3113, test/dialect/postgresql/test_types.py 687, test/sql/test_compiler.py 456) [explained at src 72496f9be0]
  - `__version__`: tracked file (lib/sqlalchemy/__init__.py:288:__version__ = "2.1.7"); the pair's own diff changes it (-__version__ = "2.1.6" → +__version__ = "2.1.7")
- sqlalchemy 7b95e267c867 S: 61 → 5928 (+5867). module values __version__ changed at import (sqlalchemy); tests that depend on it: 5978 in 49 files, e.g. test/sql/test_types.py (3135), test/dialect/postgresql/test_types.py (687), test/sql/test_compiler.py (447), test/dialect/postgresql/test_compiler.py (322), test/dialect/mssql/test_types.py (183), test/dialect/mssql/test_compiler.py (173); import-time values changed only with the fix: `sqlalchemy:__version__`; added over off: 5867 tests in 44 files (test/sql/test_types.py 3113, test/dialect/postgresql/test_types.py 687, test/sql/test_compiler.py 447) [explained at src 72496f9be0]
  - `__version__`: tracked file (lib/sqlalchemy/__init__.py:288:__version__ = "2.1.6"); the pair's own diff changes it (-__version__ = "2.1.5" → +__version__ = "2.1.6")
- sqlalchemy 8b3f58444cfc S: 100 → 5965 (+5865). module values __version__ changed at import (sqlalchemy); tests that depend on it: 6014 in 49 files, e.g. test/sql/test_types.py (3135), test/dialect/postgresql/test_types.py (687), test/sql/test_compiler.py (447), test/dialect/postgresql/test_compiler.py (322), test/dialect/mssql/test_types.py (183), test/dialect/mssql/test_compiler.py (173); import-time values changed only with the fix: `sqlalchemy:__version__`; added over off: 5865 tests in 44 files (test/sql/test_types.py 3113, test/dialect/postgresql/test_types.py 687, test/sql/test_compiler.py 447) [explained at src 72496f9be0]
  - `__version__`: tracked file (lib/sqlalchemy/__init__.py:288:__version__ = "2.1.5"); the pair's own diff changes it (-__version__ = "2.1.4" → +__version__ = "2.1.5")
- sqlalchemy 3e4da2348053 S: 98 → 5945 (+5847). module values __version__ changed at import (sqlalchemy); tests that depend on it: 5994 in 50 files, e.g. test/sql/test_types.py (3133), test/dialect/postgresql/test_types.py (677), test/sql/test_compiler.py (447), test/dialect/postgresql/test_compiler.py (322), test/dialect/mssql/test_types.py (183), test/dialect/mssql/test_compiler.py (169); import-time values changed only with the fix: `sqlalchemy:__version__`; added over off: 5847 tests in 44 files (test/sql/test_types.py 3111, test/dialect/postgresql/test_types.py 677, test/sql/test_compiler.py 447) [explained at src 72496f9be0]
  - `__version__`: tracked file (lib/sqlalchemy/__init__.py:288:__version__ = "2.1.4"); the pair's own diff changes it (-__version__ = "2.1.3" → +__version__ = "2.1.4")

**F5** (name collision in test-side imports): no development pair selects more tests than off.

**F6** (compact map loader): no development pair selects more tests than off.

**default** (the default set F1+F3+F5+F6)
- dask 7751beb21807 S: 10129 → 17389 (+7260). edited functions: _ (dask/dataframe/backends.py), concat_pandas (dask/dataframe/backends.py), ArrowDatasetEngine.initialize_write (dask/dataframe/io/parquet/arrow.py), register_pandas (dask/tokenize.py), register_pyarrow (dask/tokenize.py); module values __git_revision__ changed at import (dask); module values PYARROW_GE_2101 changed at import (dask.dataframe._compat); module values __annotations__, _object changed at import (dask.dataframe.utils); tests that depend on it: 17155 in 149 files, e.g. dask/dataframe/dask_expr/tests/test_collection.py (2865), dask/dataframe/tests/test_groupby.py (1916), dask/array/tests/test_creation.py (1499), dask/dataframe/tests/test_ufunc.py (927), dask/array/tests/test_routines.py (727), dask/dataframe/tests/test_dataframe.py (624); import-time values changed only with the fix: `dask.dataframe.utils:__annotations__`, `dask:__git_revision__`; added over off: 7280 tests in 120 files (dask/array/tests/test_creation.py 1499, dask/array/tests/test_routines.py 727, dask/array/tests/test_array_core.py 571) [explained at src 72496f9be0]
  - `__version__`: generated or computed file (dask/__init__.py:20:__version__ = versions["version"]); the pair's diff does not change it
- sqlalchemy a4ceb755ab60 S: 61 → 5962 (+5901). module values __version__ changed at import (sqlalchemy); tests that depend on it: 6012 in 49 files, e.g. test/sql/test_types.py (3135), test/dialect/postgresql/test_types.py (687), test/sql/test_compiler.py (456), test/dialect/postgresql/test_compiler.py (322), test/dialect/mssql/test_types.py (183), test/dialect/mssql/test_compiler.py (173); import-time values changed only with the fix: `sqlalchemy:__version__`; added over off: 5901 tests in 44 files (test/sql/test_types.py 3113, test/dialect/postgresql/test_types.py 687, test/sql/test_compiler.py 456) [explained at src 72496f9be0]
  - `__version__`: tracked file (lib/sqlalchemy/__init__.py:288:__version__ = "2.1.7"); the pair's own diff changes it (-__version__ = "2.1.6" → +__version__ = "2.1.7")
- sqlalchemy 7b95e267c867 S: 61 → 5928 (+5867). module values __version__ changed at import (sqlalchemy); tests that depend on it: 5978 in 49 files, e.g. test/sql/test_types.py (3135), test/dialect/postgresql/test_types.py (687), test/sql/test_compiler.py (447), test/dialect/postgresql/test_compiler.py (322), test/dialect/mssql/test_types.py (183), test/dialect/mssql/test_compiler.py (173); import-time values changed only with the fix: `sqlalchemy:__version__`; added over off: 5867 tests in 44 files (test/sql/test_types.py 3113, test/dialect/postgresql/test_types.py 687, test/sql/test_compiler.py 447) [explained at src 72496f9be0]
  - `__version__`: tracked file (lib/sqlalchemy/__init__.py:288:__version__ = "2.1.6"); the pair's own diff changes it (-__version__ = "2.1.5" → +__version__ = "2.1.6")
- sqlalchemy 8b3f58444cfc S: 100 → 5965 (+5865). module values __version__ changed at import (sqlalchemy); tests that depend on it: 6014 in 49 files, e.g. test/sql/test_types.py (3135), test/dialect/postgresql/test_types.py (687), test/sql/test_compiler.py (447), test/dialect/postgresql/test_compiler.py (322), test/dialect/mssql/test_types.py (183), test/dialect/mssql/test_compiler.py (173); import-time values changed only with the fix: `sqlalchemy:__version__`; added over off: 5865 tests in 44 files (test/sql/test_types.py 3113, test/dialect/postgresql/test_types.py 687, test/sql/test_compiler.py 447) [explained at src 72496f9be0]
  - `__version__`: tracked file (lib/sqlalchemy/__init__.py:288:__version__ = "2.1.5"); the pair's own diff changes it (-__version__ = "2.1.4" → +__version__ = "2.1.5")
- sqlalchemy 3e4da2348053 S: 98 → 5945 (+5847). module values __version__ changed at import (sqlalchemy); tests that depend on it: 5994 in 50 files, e.g. test/sql/test_types.py (3133), test/dialect/postgresql/test_types.py (677), test/sql/test_compiler.py (447), test/dialect/postgresql/test_compiler.py (322), test/dialect/mssql/test_types.py (183), test/dialect/mssql/test_compiler.py (169); import-time values changed only with the fix: `sqlalchemy:__version__`; added over off: 5847 tests in 44 files (test/sql/test_types.py 3111, test/dialect/postgresql/test_types.py 677, test/sql/test_compiler.py 447) [explained at src 72496f9be0]
  - `__version__`: tracked file (lib/sqlalchemy/__init__.py:288:__version__ = "2.1.4"); the pair's own diff changes it (-__version__ = "2.1.3" → +__version__ = "2.1.4")

**F2** (order-in-file mode (optional))
- sqlalchemy ca87553c6aa3 S: 9032 → 22641 (+13609). edited functions: _ORMSelectCompileState._create_orm_context (lib/sqlalchemy/orm/context.py), _ORMSelectCompileState._adjust_for_extra_criteria (lib/sqlalchemy/orm/context.py), SQLCompiler._display_froms_for_select (lib/sqlalchemy/sql/compiler.py), SQLCompiler.visit_select (lib/sqlalchemy/sql/compiler.py), SQLCompiler._setup_select_stack (lib/sqlalchemy/sql/compiler.py), SelectState._get_display_froms (lib/sqlalchemy/sql/selectable.py); SQLCompiler.{_enclosing_correlate_froms} changed at import (sqlalchemy.sql.compiler); inherited by MSSQLCompiler, MSSQLStrictCompiler, MariaDBSQLCompilerShim, MySQLCompiler, MySQLCompiler_mariadbconnector, MySQLCompiler_mysqlconnector (+9); SelectState.{_correlate_froms} changed at import (sqlalchemy.sql.selectable); inherited by _ORMSelectCompileState; _ORMSelectCompileState.{_explicit_correlate_froms, _get_correlated_froms, _implicit_correlate_froms} changed at import (sqlalchemy.orm.context); tests that depend on it: 22693 in 160 files, e.g. test/sql/test_types.py (2168), test/dialect/test_suite.py (1769), test/sql/test_operators.py (725), test/orm/inheritance/test_polymorphic_rel.py (690), test/dialect/postgresql/test_types.py (674), test/sql/test_metadata.py (669); order in file: 13611 tests added in 159 files; added over off: 13611 tests in 138 files (test/sql/test_types.py 2046, test/dialect/test_suite.py 1320, test/sql/test_metadata.py 643) [explained at src 72496f9be0]
- sqlalchemy 36e47d3a2818 S: 4670 → 17200 (+12530). edited functions: FromClause._setup_collections (lib/sqlalchemy/sql/selectable.py); tests that depend on it: 17250 in 142 files, e.g. test/dialect/test_suite.py (1669), test/orm/inheritance/test_polymorphic_rel.py (690), test/sql/test_metadata.py (641), test/orm/test_query.py (628), test/orm/declarative/test_tm_future_annotations_sync.py (613), test/orm/declarative/test_typed_mapping.py (613); order in file: 12532 tests added in 139 files; added over off: 12532 tests in 124 files (test/dialect/test_suite.py 1639, test/sql/test_metadata.py 633, test/orm/declarative/test_tm_future_annotations_sync.py 609) [explained at src 72496f9be0]
- sqlalchemy 0950f18cd301 S: 1569 → 11242 (+9673). edited functions: SQLCompiler.visit_unary (lib/sqlalchemy/sql/compiler.py); tests that depend on it: 11291 in 62 files, e.g. test/sql/test_types.py (2001), test/dialect/test_suite.py (1742), test/sql/test_operators.py (801), test/orm/inheritance/test_polymorphic_rel.py (686), test/dialect/postgresql/test_types.py (671), test/orm/test_query.py (633); order in file: 9673 tests added in 58 files; added over off: 9673 tests in 58 files (test/sql/test_types.py 1973, test/dialect/test_suite.py 978, test/orm/inheritance/test_polymorphic_rel.py 653) [explained at src 72496f9be0]
- xarray 7a654ad54af9 S: 7064 → 15685 (+8621). edited functions: attempt_import (xarray/core/utils.py); tests that depend on it: 15716 in 41 files, e.g. xarray/tests/test_cftime_offsets.py (2445), xarray/tests/test_backends.py (2248), xarray/tests/test_rolling.py (1310), xarray/tests/test_duck_array_ops.py (1211), xarray/tests/test_coding_times.py (1112), xarray/tests/test_cftimeindex.py (934); order in file: 8628 tests added in 41 files; added over off: 8628 tests in 40 files (xarray/tests/test_rolling.py 1284, xarray/tests/test_duck_array_ops.py 1203, xarray/tests/test_backends.py 974) [explained at src 72496f9be0]
- dask 267272a71604 S: 2032 → 10528 (+8496). edited functions: Expr.__reduce__ (dask/_expr.py), boundaries (dask/array/_array_expr/_overlap.py), overlap (dask/array/_array_expr/_overlap.py), map_overlap (dask/array/_array_expr/_overlap.py), einsum (dask/array/einsumfuncs.py), boundaries (dask/array/overlap.py) and 10 more; tests that depend on it: 10275 in 64 files, e.g. dask/dataframe/dask_expr/tests/test_collection.py (2841), dask/dataframe/tests/test_groupby.py (1888), dask/array/tests/test_routines.py (727), dask/dataframe/tests/test_dataframe.py (574), dask/array/tests/test_array_core.py (559), dask/dataframe/tests/test_ufunc.py (438); order in file: 8510 tests added in 62 files; added over off: 8509 tests in 53 files (dask/dataframe/dask_expr/tests/test_collection.py 2808, dask/dataframe/tests/test_groupby.py 1758, dask/dataframe/tests/test_dataframe.py 543) [explained at src 72496f9be0]

**default+F2** (the default set + F2's mode)
- sqlalchemy ca87553c6aa3 S: 9032 → 22641 (+13609). edited functions: _ORMSelectCompileState._create_orm_context (lib/sqlalchemy/orm/context.py), _ORMSelectCompileState._adjust_for_extra_criteria (lib/sqlalchemy/orm/context.py), SQLCompiler._display_froms_for_select (lib/sqlalchemy/sql/compiler.py), SQLCompiler.visit_select (lib/sqlalchemy/sql/compiler.py), SQLCompiler._setup_select_stack (lib/sqlalchemy/sql/compiler.py), SelectState._get_display_froms (lib/sqlalchemy/sql/selectable.py); SQLCompiler.{_enclosing_correlate_froms} changed at import (sqlalchemy.sql.compiler); inherited by MSSQLCompiler, MSSQLStrictCompiler, MariaDBSQLCompilerShim, MySQLCompiler, MySQLCompiler_mariadbconnector, MySQLCompiler_mysqlconnector (+9); SelectState.{_correlate_froms} changed at import (sqlalchemy.sql.selectable); inherited by _ORMSelectCompileState; _ORMSelectCompileState.{_explicit_correlate_froms, _get_correlated_froms, _implicit_correlate_froms} changed at import (sqlalchemy.orm.context); tests that depend on it: 22693 in 160 files, e.g. test/sql/test_types.py (2168), test/dialect/test_suite.py (1769), test/sql/test_operators.py (725), test/orm/inheritance/test_polymorphic_rel.py (690), test/dialect/postgresql/test_types.py (674), test/sql/test_metadata.py (669); order in file: 13611 tests added in 159 files; added over off: 13611 tests in 138 files (test/sql/test_types.py 2046, test/dialect/test_suite.py 1320, test/sql/test_metadata.py 643) [explained at src 72496f9be0]
- sqlalchemy 36e47d3a2818 S: 4670 → 17200 (+12530). edited functions: FromClause._setup_collections (lib/sqlalchemy/sql/selectable.py); tests that depend on it: 17250 in 142 files, e.g. test/dialect/test_suite.py (1669), test/orm/inheritance/test_polymorphic_rel.py (690), test/sql/test_metadata.py (641), test/orm/test_query.py (628), test/orm/declarative/test_tm_future_annotations_sync.py (613), test/orm/declarative/test_typed_mapping.py (613); order in file: 12532 tests added in 139 files; added over off: 12532 tests in 124 files (test/dialect/test_suite.py 1639, test/sql/test_metadata.py 633, test/orm/declarative/test_tm_future_annotations_sync.py 609) [explained at src 72496f9be0]
- sqlalchemy 0950f18cd301 S: 1569 → 11242 (+9673). edited functions: SQLCompiler.visit_unary (lib/sqlalchemy/sql/compiler.py); tests that depend on it: 11291 in 62 files, e.g. test/sql/test_types.py (2001), test/dialect/test_suite.py (1742), test/sql/test_operators.py (801), test/orm/inheritance/test_polymorphic_rel.py (686), test/dialect/postgresql/test_types.py (671), test/orm/test_query.py (633); order in file: 9673 tests added in 58 files; added over off: 9673 tests in 58 files (test/sql/test_types.py 1973, test/dialect/test_suite.py 978, test/orm/inheritance/test_polymorphic_rel.py 653) [explained at src 72496f9be0]
- xarray 7a654ad54af9 S: 7064 → 15685 (+8621). edited functions: attempt_import (xarray/core/utils.py); tests that depend on it: 15716 in 41 files, e.g. xarray/tests/test_cftime_offsets.py (2445), xarray/tests/test_backends.py (2248), xarray/tests/test_rolling.py (1310), xarray/tests/test_duck_array_ops.py (1211), xarray/tests/test_coding_times.py (1112), xarray/tests/test_cftimeindex.py (934); order in file: 8628 tests added in 41 files; added over off: 8628 tests in 40 files (xarray/tests/test_rolling.py 1284, xarray/tests/test_duck_array_ops.py 1203, xarray/tests/test_backends.py 974) [explained at src 72496f9be0]
- dask 267272a71604 S: 2032 → 10528 (+8496). edited functions: Expr.__reduce__ (dask/_expr.py), boundaries (dask/array/_array_expr/_overlap.py), overlap (dask/array/_array_expr/_overlap.py), map_overlap (dask/array/_array_expr/_overlap.py), einsum (dask/array/einsumfuncs.py), boundaries (dask/array/overlap.py) and 10 more; tests that depend on it: 10275 in 64 files, e.g. dask/dataframe/dask_expr/tests/test_collection.py (2841), dask/dataframe/tests/test_groupby.py (1888), dask/array/tests/test_routines.py (727), dask/dataframe/tests/test_dataframe.py (574), dask/array/tests/test_array_core.py (559), dask/dataframe/tests/test_ufunc.py (438); order in file: 8510 tests added in 62 files; added over off: 8509 tests in 53 files (dask/dataframe/dask_expr/tests/test_collection.py 2808, dask/dataframe/tests/test_groupby.py 1758, dask/dataframe/tests/test_dataframe.py 543) [explained at src 72496f9be0]

**F3: pairs per B1 project whose `__version__` changes** (`v26_f3version.py`, results/v26/f3_version.json): F3 compares a changed `__version__` / the pair's diff changes a tracked `__version__` assignment, of the project's measured pairs; and the pairs in which F3 compares another changed value that carries a version (`__git_revision__`, `__version_info__`, `__version_tuple__`, `__display_version__`).

| Project | Pairs | F3 compares a changed `__version__` | Diff changes a tracked assignment | F3 compares another changed version value |
|---|---|---|---|---|
| pvlib | 50 | 0 | 0 | 0 |
| pygments | 52 | 1 | 1 | 0 |
| loguru | 50 | 1 | 1 | 0 |
| datasette | 52 | 3 | 3 | `__version_info__` 3 |
| sqlglot | 52 | 0 | 0 | 0 |
| pylint | 50 | 0 | 0 | 0 |
| seaborn | 50 | 3 | 3 | 0 |
| sympy | 50 | 0 | 0 | 0 |
| sphinx | 50 | 0 | 0 | 0 |
| xarray | 50 | 0 | 0 | 0 |
| dask | 50 | 0 | 0 | `__git_revision__` 20 |
| sqlalchemy | 52 | 5 | 5 | 0 |
