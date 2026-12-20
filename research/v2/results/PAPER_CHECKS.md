# Paper checks (stored data only)

Written 2026-12-20T07:23:55Z by `research/v2/paper_checks.py write` from results/paper_checks/paper_checks.json (2026-12-20T07:23:25Z). No tool or test was run; no row changed. Item 4 and 5 use the v2.6.0 default rows (Track E, rerun-v2.6.0) with the definitions already in results/stats/PLAN.md, as each item says.

## 1. Replayed selections (audit regeneration)

| Count | What it counts | Agree | Differ | Not regenerable | No result |
|---|---|---|---|---|---|
| 190 (regen_rows.jsonl rows) | every regeneration row written (a target redone counts again) | 186 | 1 | 3 | 0 |
| 186 (regen_rows.jsonl distinct targets) | one per target, its latest row | 184 | 1 | 1 | 0 |
| 105 (regen_rescore.jsonl rows) | the re-score rows (stored selection re-scored) | 103 | 2 | 0 | 0 |
| 295 (both files, rows) | rows of both files together | 289 | 3 | 3 | 0 |
| 186 (both files, distinct targets) | one per target over both files, its latest row | 183 | 2 | 1 | 0 |
| 295 (v2.5.1 plan entries) | regen_v251.json's 295 entries, each with its target's latest result | 182 | 2 | 0 | 111 |

Disagreements: B1b v2.5.1 redo pylint-dev__pylint pylint-dev__ R proviso (rows); B1 v2.5.1 redo pylint 38b63ac1d9c1 S proviso (rescore); B1 v2.5.1 redo pylint c66868215665 S proviso (rescore)

Which count is right, and why (added by hand 2026-12-20, after the numbers): the count for a claim about replayed selections is **distinct targets over both files: 186, of which 183 agree, 2 differ and 1 is not regenerable**. Row counts (190, 105, 295) count a target again each time it was redone, so they measure work done, not selections checked. The re-score file on its own is a narrower check (the stored selection scored again, not selected again); it is counted with the rows file because both end in the same agree/differ verdict for a target, and the latest result per target wins. The v2.5.1 plan row answers a different question, how much of the plan has been replayed: 184 of its 295 entries have a result (182 agree, 2 differ); the other 111 have **not been regenerated yet**, because stage 2 of the regeneration has no runner yet (no result at all for B1 dask, sqlalchemy and xarray, or for the v2.5.1 redo of pygments and sympy; part of the rest). It is not a failed replay and must not be reported as agreement. So the paper can say "183 of 186 replayed targets agree, 2 differ (pylint), 1 cannot be regenerated", and add "of 295 planned". It must not write 295 replayed. The two differing targets are both pylint; this file does not explain them.

(Correction in this run: the first write cut every target id to 12 characters, which merged B1b instances sharing a 12-character prefix. It reported 41 distinct targets. paper_checks.py 03160894 keeps B1b and B3 ids whole, which gives 186; only the distinct-target and plan rows changed.)

## 2. Sphinx shared state and the order-in-file mode

B3 sphinx cases classed "state shared across test files" (CAUSES_ALL_TOOLS): 15; complete under v2.6.0 default 0, under order-in-file 12.

How a within-file rule completes these cases (added by hand 2026-12-20, after the numbers): v2.6.0's order-in-file mode (impact.py F2, off in the default) uses the recorder's per-file run order. In each test file, after the first test whose record reaches a changed function, it also selects every later test of that file. The reason is that such a test can reuse a result an earlier test of its file computed, so its own record does not show the changed function. Twelve of the 15 sphinx cases classed "state shared across test files" are complete under this mode, and none under the default. Example: sphinx-doc__sphinx-10323 (patch from verified/20250112_ugaiforge) breaks `tests/test_build_html.py::test_html5_output[includes.html-expect21]`. The default selects 3 tests of that file, not this one; the order-in-file mode adds 708 later tests across the touched files, this one among them. The rule does not know the shared state: it buys completeness by selecting the rest of the file, which is the cost side reported in section 4 and in Track F (v2.6.0+order). The 3 cases it still misses (sphinx-9698 with patch lingma-swe-gpt-7b, sphinx-10323 with patch mini-v0.0.0-gpt-4o, sphinx-9591 with patch Co-PatcheR) break `test_build_all[...]` or several `includes.html` parameters; why the rule does not reach them is not established here. This reading is from the case lists in paper_checks.json; it was not re-run.

## 3. Agent regressions (B3 counted cases)

Counted cases: 322 (not matched to the sample: 0). `resolved` in sample.json: {'False': 322}; in regressions.jsonl: {'False': 322}. FAIL_TO_PASS all pass (`f2p_ok`): {'False': 268, 'True': 54} (by repository: {'pytest-dev__pytest': 1, 'pydata__xarray': 13, 'mwaskom__seaborn': 1, 'pylint-dev__pylint': 4, 'sphinx-doc__sphinx': 12, 'sympy__sympy': 23}).

Selection rule: swe_sample.py (results/swe/sample.json, seed proviso-swe-2026-11-06): every usable probe instance (some agent-broken tests pass at base under Python 3.12), in a fixed repository-balanced random order; per instance up to 5 cases, a case being one agent patch whose genuine broken pass-to-pass tests (p2p_failed_genuine), restricted to those passing at base here, form a set not seen for that instance yet. 181 instances, 449 cases. Counted (stats_ab.load): row status ok, reproduced (the patch breaks a test here, confirmed), and the instance included by B1b's inclusion rule (at most 10% of tests failing at base, universe at least 5 s).

## 4. v2.6.0 figures (v2.6.0 default rows, Track E)

Definitions unchanged (PLAN.md sections 1-5 and 9 Part B, as named per item). End-to-end figures are left out for v2.6.0: Track E's selection times were taken on the side slice (timing_unusable); Track F times v2.6.0.

**(a) STATS.md Part A on v2.6.0 rows**: results/paper_checks/STATS.md (the full tables). Main family:

| Comparison | n | ValueRTS / other | ValueRTS only / other only | p |
|---|---|---|---|---|
| A1 B1 ValueRTS vs testmon | 116 | 113 / 104 | 9 / 0 | 0.00390625 |
| A1 B1 ValueRTS vs NameRTS | 116 | 113 / 95 | 18 / 0 | 7.62939453125e-06 |
| A1 B1 ValueRTS vs EkstaP | 116 | 113 / 109 | 7 / 3 | 0.34375 |
| A1 B1 ValueRTS vs traditional rule | 116 | 113 / 116 | 0 / 3 | 0.25 |
| A1 B1b ValueRTS vs testmon | 183 | 183 / 180 | 3 / 0 | 0.25 |
| A1 B1b ValueRTS vs NameRTS | 143 | 143 / 132 | 11 / 0 | 0.0009765625 |
| A1 B1b ValueRTS vs EkstaP | 184 | 184 / 180 | 4 / 0 | 0.125 |
| A1 B1b ValueRTS vs traditional rule | 184 | 184 / 184 | 0 / 0 | None |
| A1 B3 ValueRTS vs testmon | 322 | 298 / 264 | 43 / 9 | 2.0377698612961126e-06 |
| A1 B3 ValueRTS vs NameRTS | 314 | 290 / 253 | 52 / 15 | 6.4590727912378805e-06 |
| A1 B3 ValueRTS vs EkstaP | 322 | 298 / 317 | 5 / 24 | 0.0005461126565933228 |
| A1 B3 ValueRTS vs traditional rule | 322 | 298 / 302 | 7 / 11 | 0.480682373046875 |
| A1 B3 mwaskom__seaborn ValueRTS vs testmon | 15 | 15 / 13 | 2 / 0 | 0.5 |
| A1 B3 mwaskom__seaborn ValueRTS vs NameRTS | 15 | 15 / 14 | 1 / 0 | 1.0 |
| A1 B3 mwaskom__seaborn ValueRTS vs EkstaP | 15 | 15 / 15 | 0 / 0 | None |
| A1 B3 mwaskom__seaborn ValueRTS vs traditional rule | 15 | 15 / 15 | 0 / 0 | None |
| A1 B3 pydata__xarray ValueRTS vs testmon | 74 | 74 / 73 | 1 / 0 | 1.0 |
| A1 B3 pydata__xarray ValueRTS vs NameRTS | 74 | 74 / 69 | 5 / 0 | 0.0625 |
| A1 B3 pydata__xarray ValueRTS vs EkstaP | 74 | 74 / 74 | 0 / 0 | None |
| A1 B3 pydata__xarray ValueRTS vs traditional rule | 74 | 74 / 74 | 0 / 0 | None |
| A1 B3 pylint-dev__pylint ValueRTS vs testmon | 18 | 18 / 16 | 2 / 0 | 0.5 |
| A1 B3 pylint-dev__pylint ValueRTS vs NameRTS | 18 | 18 / 11 | 7 / 0 | 0.015625 |
| A1 B3 pylint-dev__pylint ValueRTS vs EkstaP | 18 | 18 / 17 | 1 / 0 | 1.0 |
| A1 B3 pylint-dev__pylint ValueRTS vs traditional rule | 18 | 18 / 18 | 0 / 0 | None |
| A1 B3 pytest-dev__pytest ValueRTS vs testmon | 8 | 8 / 6 | 2 / 0 | 0.5 |
| A1 B3 pytest-dev__pytest ValueRTS vs EkstaP | 8 | 8 / 6 | 2 / 0 | 0.5 |
| A1 B3 pytest-dev__pytest ValueRTS vs traditional rule | 8 | 8 / 8 | 0 / 0 | None |
| A1 B3 sphinx-doc__sphinx ValueRTS vs testmon | 84 | 68 / 74 | 1 / 7 | 0.0703125 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs NameRTS | 84 | 68 / 62 | 16 / 10 | 0.32693958282470703 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs EkstaP | 84 | 68 / 84 | 0 / 16 | 3.0517578125e-05 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs traditional rule | 84 | 68 / 72 | 0 / 4 | 0.125 |
| A1 B3 sympy__sympy ValueRTS vs testmon | 123 | 115 / 82 | 35 / 2 | 1.0244548320770264e-08 |
| A1 B3 sympy__sympy ValueRTS vs NameRTS | 123 | 115 / 97 | 23 / 5 | 0.0009122341871261597 |
| A1 B3 sympy__sympy ValueRTS vs EkstaP | 123 | 115 / 121 | 2 / 8 | 0.109375 |
| A1 B3 sympy__sympy ValueRTS vs traditional rule | 123 | 115 / 115 | 7 / 7 | 1.0 |
| A2 B1 share ValueRTS vs testmon | 608 | median 15.1% / 20.1%, mean 34.5% / 39.5% | lower 239, equal 86, higher 283 | 0.32150748106997507 |
| A2 B1 share ValueRTS vs NameRTS | 607 | median 15.2% / 38.5%, mean 34.6% / 45.0% | lower 294, equal 72, higher 241 | 7.189013552384137e-10 |
| A2 B1 share ValueRTS vs EkstaP | 608 | median 15.1% / 100.0%, mean 34.5% / 84.1% | lower 448, equal 97, higher 63 | 1.2702249840513265e-71 |
| A2 B1 share ValueRTS vs traditional rule | 608 | median 15.1% / 100.0%, mean 34.5% / 74.1% | lower 355, equal 223, higher 30 | 1.5077438880418256e-62 |
| A2 B1b share ValueRTS vs testmon | 183 | median 27.6% / 37.1%, mean 43.5% / 46.1% | lower 94, equal 27, higher 62 | 0.006822506266772664 |
| A2 B1b share ValueRTS vs NameRTS | 143 | median 21.1% / 47.8%, mean 37.1% / 49.0% | lower 99, equal 1, higher 43 | 7.028131459934044e-08 |
| A2 B1b share ValueRTS vs EkstaP | 184 | median 28.2% / 100.0%, mean 43.8% / 92.9% | lower 160, equal 11, higher 13 | 4.867684196411785e-25 |
| A2 B1b share ValueRTS vs traditional rule | 184 | median 28.2% / 95.2%, mean 43.8% / 61.3% | lower 74, equal 87, higher 23 | 1.7338892801042216e-12 |
| A2 B3 share ValueRTS vs testmon | 289 | median 24.2% / 24.9%, mean 39.9% / 37.2% | lower 110, equal 41, higher 138 | 0.13795972543639282 |
| A2 B3 share ValueRTS vs NameRTS | 314 | median 27.2% / 61.1%, mean 45.1% / 55.9% | lower 194, equal 25, higher 95 | 1.4329775813157566e-09 |
| A2 B3 share ValueRTS vs EkstaP | 322 | median 28.7% / 100.0%, mean 45.5% / 94.7% | lower 250, equal 63, higher 9 | 1.528015914328501e-40 |
| A2 B3 share ValueRTS vs traditional rule | 322 | median 28.7% / 100.0%, mean 45.5% / 68.9% | lower 138, equal 135, higher 49 | 5.5113927225275355e-21 |
| A2 held-out share ValueRTS vs testmon | 300 | median 6.2% / 3.8%, mean 28.0% / 27.0% | lower 67, equal 85, higher 148 | 4.402210067655058e-06 |
| A2 held-out share ValueRTS vs NameRTS | 300 | median 6.2% / 0.0%, mean 28.0% / 14.3% | lower 99, equal 65, higher 136 | 0.0014287023492602381 |
| A2 held-out share ValueRTS vs EkstaP | 299 | median 6.2% / 100.0%, mean 27.9% / 74.3% | lower 182, equal 94, higher 23 | 9.1066404657448e-31 |
| A2 held-out share ValueRTS vs traditional rule | 300 | median 6.2% / 100.0%, mean 28.0% / 56.0% | lower 116, equal 175, higher 9 | 3.190932846205714e-21 |

**(b) B1 scenario S test-time share against testmon, by kind of change** (A2's test, PLAN.md 2; kind: import_split.classify, PLAN.md 5):

| Kind | n | ValueRTS mean / median | testmon mean / median | lower / equal / higher | p |
|---|---|---|---|---|---|
| both | 257 | 48.1% / 33.7% | 55.1% / 59.6% | 124 / 13 / 120 | 0.027519107606017675 |
| docstring/formatting only | 11 | 2.4% / 0.0% | 52.5% / 70.8% | 8 / 1 / 2 | 0.013671875 |
| function body only | 197 | 29.6% / 13.3% | 31.3% / 9.3% | 32 / 45 / 120 | 4.3996759878432973e-05 |
| import-time only | 115 | 22.1% / 2.7% | 26.9% / 5.9% | 72 / 5 / 38 | 0.02089954200047684 |
| no package source file | 28 | 7.6% / 0.0% | 1.0% / 0.0% | 3 / 22 / 3 | 0.344118496135312 |
| all | 608 | 34.5% / 15.1% | 39.5% / 20.1% | 239 / 86 / 283 | 0.32150748106997507 |

**(c) The 90% shortcut on B1 scenario S** (PLAN.md 9 Part B's reason text): 51 of 608 rows; ValueRTS's mean share 34.5%, of which these rows make up 24.3% of the summed share (mean without them 28.5%); testmon on the same rows: mean 89.0%, median 98.0%.

**(d) Traditional safety (classic.md, PLAN.md 1 Part B)**: results/paper_checks/classic.md; ValueRTS B1:

| B1 | ValueRTS | 1216 | 3 (3) of 134 / of 1216 | 130 of 1166 (11.1%); 119,146 of 1,944,684 tests; 116 file-level | 702 of 1216 (57.7%); 4,145,240 of 6,936,463 tests; 700 file-level | 28.5% / 10.7% | 36.2% / 18.3% | 50.5% / 40.6% (408 provisional) |

## 5. Held-out cost, v2.6.0 against testmon (A2's paired test, PLAN.md 2; release merges PLAN.md 4, 3.4)

| Set | n | ValueRTS mean / median | testmon mean / median | lower / equal / higher | p |
|---|---|---|---|---|---|
| S | 300 | 28.0% / 6.2% | 27.0% / 3.8% | 67 / 85 / 148 | 4.402210067655058e-06 |
| S, without release merges | 230 | 14.4% / 5.5% | 15.0% / 0.7% | 65 / 85 / 80 | 0.5129081592790727 |
| S and F | 600 | 28.9% / 7.1% | 28.0% / 7.0% | 136 / 172 / 292 | 7.55321260291408e-12 |
| S and F, without release merges | 460 | 15.6% / 5.6% | 16.3% / 1.5% | 132 / 172 / 156 | 0.2724172397830974 |

Release merges: S 70, S and F 140 (undecided: 0)

## 6. NameRTS on B1 scenario S (partly isolated; seaborn and pygments pending; sympy, dask, xarray, sqlalchemy in one process)

One process: mean 45.0%, median 38.5% (n 607). Isolated rows substituted for datasette, loguru, pvlib, sphinx, sqlglot (254 rows): mean 45.2%, median 38.5%.

## 7. Memory of a sqlalchemy selection

| File | Code measured | Peaks stored (max / median) |
|---|---|---|
| valuerts_memory/sqlalchemy-f6.json | commit 72496f9be0 (tags at it: none; ancestor of v2.5.1 False, of v2.6.0 True) | load_largest_rss_mb|F6: 1557 / 1550.5; load_largest_rss_mb|off: 3595 / 3557.0; load_pss_sum_peak_mb|F6: 1549 / 1541.5; load_pss_sum_peak_mb|off: 3587 / 3549.0; load_rss_sum_peak_mb|F6: 1557 / 1550.5; load_rss_sum_peak_mb|off: 3595 / 3557.0; maxrss_self_mb|F6: 1713 / 1552.0; maxrss_self_mb|off: 4315 / 4109.0; rest_largest_rss_mb|F6: 1706 / 1545.0; rest_largest_rss_mb|off: 4304 / 4109.0; rest_pss_sum_peak_mb|F6: 3349 / 1578.0; rest_pss_sum_peak_mb|off: 4551 / 4143.5; rest_rss_sum_peak_mb|F6: 3386 / 1598.0; rest_rss_sum_peak_mb|off: 4607 / 4163.0; rss_after_imports_mb|F6: 21 / 21.0; rss_after_imports_mb|off: 21 / 21.0; vmhwm_after_load_mb|F6: 1567 / 1552.0; vmhwm_after_load_mb|off: 3597 / 3559.0; vmhwm_end_mb|F6: 1713 / 1552.0; vmhwm_end_mb|off: 4315 / 4109.0; vmrss_after_load_mb|F6: 761 / 751.0; vmrss_after_load_mb|off: 2829 / 2798.0; vmrss_end_mb|F6: 1490 / 1384.0; vmrss_end_mb|off: 3599 / 3465.0 |
| valuerts_memory/sqlalchemy.json | proviso-v2.5.1 | load_largest_rss_mb|: 3596 / 3558.0; load_pss_sum_peak_mb|: 3588 / 3548.5; load_rss_sum_peak_mb|: 3596 / 3558.0; maxrss_children_mb|: 4317 / 4108.5; maxrss_self_mb|: 4317 / 4109.0; rest_largest_rss_mb|: 4304 / 4110.0; rest_pss_sum_peak_mb|: 4540 / 4142.0; rest_rss_sum_peak_mb|: 4598 / 4163.0; rss_after_imports_mb|: 21 / 21.0; vmhwm_after_load_mb|: 3598 / 3559.0; vmhwm_end_mb|: 4317 / 4109.0; vmrss_after_load_mb|: 2829 / 2798.5; vmrss_end_mb|: 3606 / 3465.5 |

