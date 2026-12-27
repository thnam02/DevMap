# testmon figures after the re-recordings, old beside new (24 Dec 2026)

Written 2026-12-24T06:36:18Z by `research/v2/stats_tmcg_20261224.py` (numbers: `results/TESTMON_FIGURES_20261224.json`). Stored data only; no tool or test run; no row file changed; nothing of B1c read. stats_ab.py's own code (PLAN.md parts A and B), run on the counted rows as they are (**old**) and with the counted rows of the re-recorded cases replaced by their cwdguard-20261224 rows (**new**). Every other tool's entry in a replaced row was checked equal to the counted row's (0 differ). Replaced: B1 datasette 156 case-scenarios, B1b sphinx-doc__sphinx 255 case-scenarios, B1b pylint-dev__pylint 3 case-scenarios, B3 sphinx-doc__sphinx 252 case-scenarios. B1 dask's 2 pairs are not re-recorded (flagged "testmon recording short"). Holm p-values: the full PLAN families, recomputed in each run; "Holm(2)": H1 and H2 together. Bootstrap: seed 20261217, 10000 resamples. Visible rule main, original rule beside.

## 1. Figures that moved by more than 0.5 percentage points

| Figure | old | new | change (pp) |
|---|---|---|---|
| /main/A1 B1 ValueRTS vs testmon/diff | 7.8% | 8.6% | +0.86 |
| /main/A1 B1 ValueRTS vs testmon/other_complete/n | 89.7% | 88.8% | -0.86 |
| /main/A1 B3 ValueRTS vs testmon/diff | 10.6% | 11.8% | +1.24 |
| /main/A1 B3 ValueRTS vs testmon/other_complete/n | 82.0% | 80.8% | -1.24 |
| /main/A1 B3 sphinx-doc__sphinx ValueRTS vs testmon/diff | -7.1% | -2.4% | +4.76 |
| /main/A1 B3 sphinx-doc__sphinx ValueRTS vs testmon/other_complete/n | 88.1% | 83.3% | -4.76 |
| /main/A2 B1 share ValueRTS vs testmon/other_median | 20.1% | 17.3% | -2.74 |
| /main/A2 B1 share ValueRTS vs testmon/other_mean | 39.5% | 35.6% | -3.89 |
| /main/A2 B1 share ValueRTS vs testmon/per_project/datasette/other_median | 93.7% | 45.5% | -48.22 |
| /main/A2 B1 e2e ValueRTS vs testmon/other_median | 23.6% | 21.9% | -1.69 |
| /main/A2 B1 e2e ValueRTS vs testmon/other_mean | 44.4% | 40.2% | -4.17 |
| /main/A2 B1 e2e ValueRTS vs testmon/median_diff | 2.4% | 3.3% | +0.91 |
| /main/A2 B1 e2e ValueRTS vs testmon/per_project/datasette/other_median | 100.6% | 50.0% | -50.65 |
| /main/A2 B1b share ValueRTS vs testmon/other_median | 37.1% | 24.7% | -12.45 |
| /main/A2 B1b share ValueRTS vs testmon/other_mean | 46.1% | 39.7% | -6.41 |
| /main/A2 B1b share ValueRTS vs testmon/median_diff | -0.1% | 1.0% | +1.19 |
| /main/A2 B1b share ValueRTS vs testmon/per_project/sphinx-doc__sphinx/other_median | 48.3% | 32.5% | -15.78 |
| /main/A2 B1b e2e ValueRTS vs testmon/other_median | 42.2% | 33.0% | -9.12 |
| /main/A2 B1b e2e ValueRTS vs testmon/other_mean | 51.8% | 44.5% | -7.29 |
| /main/A2 B1b e2e ValueRTS vs testmon/median_diff | -1.7% | 6.6% | +8.32 |
| /main/A2 B1b e2e ValueRTS vs testmon/per_project/sphinx-doc__sphinx/other_median | 53.2% | 36.4% | -16.87 |
| /main/A2 B3 share ValueRTS vs testmon/other_median | 24.9% | 12.3% | -12.59 |
| /main/A2 B3 share ValueRTS vs testmon/other_mean | 37.2% | 33.8% | -3.40 |
| /main/A2 B3 share ValueRTS vs testmon/median_diff | 0.0% | 1.0% | +0.99 |
| /main/A2 B3 share ValueRTS vs testmon/per_project/sphinx-doc__sphinx/other_median | 46.0% | 31.6% | -14.40 |
| /main/A2 B3 e2e ValueRTS vs testmon/other_median | 32.1% | 20.7% | -11.41 |
| /main/A2 B3 e2e ValueRTS vs testmon/other_mean | 42.6% | 38.9% | -3.65 |
| /main/A2 B3 e2e ValueRTS vs testmon/median_diff | -1.5% | 2.8% | +4.22 |
| /main/A2 B3 e2e ValueRTS vs testmon/per_project/sphinx-doc__sphinx/other_median | 51.2% | 35.9% | -15.31 |
| /original/A1 B1 ValueRTS vs testmon (original rule)/diff | 17.2% | 18.1% | +0.86 |
| /original/A1 B1 ValueRTS vs testmon (original rule)/other_complete/n | 80.2% | 79.3% | -0.86 |
| /original/A1 B3 ValueRTS vs testmon (original rule)/diff | 12.7% | 13.7% | +0.93 |
| /original/A1 B3 ValueRTS vs testmon (original rule)/other_complete/n | 79.8% | 78.9% | -0.93 |
| /original/A1 B3 sphinx-doc__sphinx ValueRTS vs testmon (original rule)/diff | -5.9% | -2.4% | +3.57 |
| /original/A1 B3 sphinx-doc__sphinx ValueRTS vs testmon (original rule)/other_complete/n | 86.9% | 83.3% | -3.57 |
| /sensitivity/B1 breaking pairs only, share, ValueRTS vs testmon/other_median | 32.2% | 31.0% | -1.18 |
| /sensitivity/B1 breaking pairs only, share, ValueRTS vs testmon/other_mean | 43.3% | 42.3% | -1.00 |
| /sensitivity/B1 breaking pairs only, share, ValueRTS vs testmon/per_project/datasette/other_median | 98.0% | 92.5% | -5.48 |
| /sensitivity/B1 breaking pairs only, e2e, ValueRTS vs testmon/other_median | 35.6% | 35.0% | -0.62 |
| /sensitivity/B1 breaking pairs only, e2e, ValueRTS vs testmon/other_mean | 47.7% | 46.6% | -1.11 |
| /sensitivity/B1 breaking pairs only, e2e, ValueRTS vs testmon/per_project/datasette/other_median | 105.7% | 97.0% | -8.66 |
| /sensitivity/B1 order-dependent tests excluded, safety, ValueRTS vs testmon/diff | 6.9% | 7.8% | +0.86 |
| /sensitivity/B1 order-dependent tests excluded, safety, ValueRTS vs testmon/other_complete/n | 93.1% | 92.2% | -0.86 |
| /sensitivity/B3 order-dependent tests excluded, safety, ValueRTS vs testmon/diff | 10.6% | 11.8% | +1.24 |
| /sensitivity/B3 order-dependent tests excluded, safety, ValueRTS vs testmon/other_complete/n | 82.0% | 80.8% | -1.24 |
| /sensitivity/B3 without session-level cases, safety, ValueRTS vs testmon/diff | 11.8% | 13.2% | +1.39 |
| /sensitivity/B3 without session-level cases, safety, ValueRTS vs testmon/other_complete/n | 79.9% | 78.5% | -1.38 |
| /sensitivity/B3 without session-level cases, share, ValueRTS vs testmon/other_median | 24.9% | 12.3% | -12.59 |
| /sensitivity/B3 without session-level cases, share, ValueRTS vs testmon/other_mean | 37.2% | 33.8% | -3.40 |
| /sensitivity/B3 without session-level cases, share, ValueRTS vs testmon/median_diff | 0.0% | 1.0% | +0.99 |
| /sensitivity/B3 without session-level cases, share, ValueRTS vs testmon/per_project/sphinx-doc__sphinx/other_median | 46.0% | 31.6% | -14.40 |
| /sensitivity/B3 without session-level cases, e2e, ValueRTS vs testmon/other_median | 32.1% | 20.7% | -11.41 |
| /sensitivity/B3 without session-level cases, e2e, ValueRTS vs testmon/other_mean | 42.6% | 38.9% | -3.65 |
| /sensitivity/B3 without session-level cases, e2e, ValueRTS vs testmon/median_diff | -1.5% | 2.8% | +4.22 |
| /sensitivity/B3 without session-level cases, e2e, ValueRTS vs testmon/per_project/sphinx-doc__sphinx/other_median | 51.2% | 35.9% | -15.31 |
| /descriptive/B1/testmon/share/median | 20.1% | 17.3% | -2.74 |
| /descriptive/B1/testmon/share/mean | 39.5% | 35.6% | -3.89 |
| /descriptive/B1/testmon/e2e/median | 23.6% | 21.9% | -1.69 |
| /descriptive/B1/testmon/e2e/mean | 44.4% | 40.2% | -4.17 |
| /descriptive/B1b/testmon/share/median | 37.1% | 24.7% | -12.45 |
| /descriptive/B1b/testmon/share/mean | 46.1% | 39.7% | -6.41 |
| /descriptive/B1b/testmon/e2e/median | 42.2% | 33.0% | -9.12 |
| /descriptive/B1b/testmon/e2e/mean | 51.8% | 44.5% | -7.29 |
| /descriptive/B3/testmon/complete/complete/n | 82.0% | 80.8% | -1.24 |
| /descriptive/B3/testmon/share/median | 24.9% | 12.3% | -12.59 |
| /descriptive/B3/testmon/share/mean | 37.2% | 33.8% | -3.40 |
| /descriptive/B3/testmon/e2e/median | 32.1% | 20.7% | -11.41 |
| /descriptive/B3/testmon/e2e/mean | 42.6% | 38.9% | -3.65 |
| /classic_summary/B1/testmon/selection_ratio/mean | 33.7% | 28.9% | -4.80 |
| /classic_summary/B1/testmon/selection_ratio/median | 11.7% | 11.1% | -0.63 |
| /classic_summary/B1/testmon/time_ratio/mean | 40.8% | 37.1% | -3.77 |
| /classic_summary/B1/testmon/time_ratio/median | 23.2% | 18.7% | -4.51 |
| /classic_summary/B1/testmon/e2e_ratio/mean | 45.9% | 41.8% | -4.05 |
| /classic_summary/B1/testmon/e2e_ratio/median | 27.4% | 22.7% | -4.71 |
| /classic_summary/B1/testmon/viol_visible/breaking | 12.7% | 13.4% | +0.75 |
| /classic_summary/B1/testmon/viol_original/breaking | 20.9% | 21.6% | +0.75 |
| /classic_summary/B1b/testmon/selection_ratio/mean | 34.7% | 28.3% | -6.42 |
| /classic_summary/B1b/testmon/selection_ratio/median | 24.3% | 11.1% | -13.28 |
| /classic_summary/B1b/testmon/time_ratio/mean | 46.1% | 39.7% | -6.41 |
| /classic_summary/B1b/testmon/time_ratio/median | 37.1% | 24.7% | -12.45 |
| /classic_summary/B1b/testmon/e2e_ratio/mean | 51.8% | 44.5% | -7.29 |
| /classic_summary/B1b/testmon/e2e_ratio/median | 42.2% | 33.0% | -9.12 |
| /classic_per_project/B1 datasette/testmon/selection_ratio/mean | 94.4% | 38.3% | -56.08 |
| /classic_per_project/B1 datasette/testmon/selection_ratio/median | 93.7% | 26.4% | -67.37 |
| /classic_per_project/B1 datasette/testmon/time_ratio/mean | 93.8% | 49.7% | -44.05 |
| /classic_per_project/B1 datasette/testmon/time_ratio/median | 94.7% | 48.1% | -46.56 |
| /classic_per_project/B1 datasette/testmon/e2e_ratio/mean | 100.2% | 52.9% | -47.31 |
| /classic_per_project/B1 datasette/testmon/e2e_ratio/median | 101.1% | 52.3% | -48.75 |
| /classic_per_project/B1 datasette/testmon/viol_original/breaking | 16.7% | 33.3% | +16.67 |
| /classic_per_project/B1b sphinx-doc__sphinx/testmon/selection_ratio/mean | 48.0% | 34.2% | -13.78 |
| /classic_per_project/B1b sphinx-doc__sphinx/testmon/selection_ratio/median | 36.3% | 19.3% | -16.99 |
| /classic_per_project/B1b sphinx-doc__sphinx/testmon/time_ratio/mean | 57.7% | 43.9% | -13.79 |
| /classic_per_project/B1b sphinx-doc__sphinx/testmon/time_ratio/median | 48.3% | 32.5% | -15.78 |
| /classic_per_project/B1b sphinx-doc__sphinx/testmon/e2e_ratio/mean | 62.6% | 46.9% | -15.68 |
| /classic_per_project/B1b sphinx-doc__sphinx/testmon/e2e_ratio/median | 53.2% | 36.4% | -16.87 |
| /h1h2/all/B1/H1/diff | 7.8% | 8.6% | +0.86 |
| /h1h2/all/B1/H1/other_complete/n | 89.7% | 88.8% | -0.86 |
| /h1h2/all/B1/H1_original/diff | 17.2% | 18.1% | +0.86 |
| /h1h2/all/B1/H1_original/other_complete/n | 80.2% | 79.3% | -0.86 |
| /h1h2/all/B1/H2/other_median | 36.1% | 29.1% | -7.00 |
| /h1h2/all/B1/H2/other_mean | 46.4% | 43.0% | -3.34 |
| /h1h2/all/B1b/H2/other_median | 79.8% | 77.5% | -2.29 |
| /h1h2/all/B1b/H2/other_mean | 61.7% | 55.1% | -6.58 |
| /h1h2/all/B1b/H2/median_diff | -2.0% | 1.1% | +3.13 |
| /h1h2/all/B3/H1/diff | 10.6% | 11.8% | +1.24 |
| /h1h2/all/B3/H1/other_complete/n | 82.0% | 80.8% | -1.24 |
| /h1h2/all/B3/H1_original/diff | 12.7% | 13.7% | +0.93 |
| /h1h2/all/B3/H1_original/other_complete/n | 79.8% | 78.9% | -0.93 |
| /h1h2/all/B3/H2/other_median | 46.0% | 31.7% | -14.30 |
| /h1h2/all/B3/H2/other_mean | 47.8% | 44.6% | -3.16 |
| /h1h2/without_short_dask/B1/H1/diff | 7.8% | 8.6% | +0.86 |
| /h1h2/without_short_dask/B1/H1/other_complete/n | 89.7% | 88.8% | -0.86 |
| /h1h2/without_short_dask/B1/H1_original/diff | 17.2% | 18.1% | +0.86 |
| /h1h2/without_short_dask/B1/H1_original/other_complete/n | 80.2% | 79.3% | -0.86 |
| /h1h2/without_short_dask/B1/H2/other_median | 35.8% | 28.8% | -6.97 |
| /h1h2/without_short_dask/B1/H2/other_mean | 46.2% | 42.9% | -3.35 |
| /h1h2/without_short_dask/B1b/H2/other_median | 79.8% | 77.5% | -2.29 |
| /h1h2/without_short_dask/B1b/H2/other_mean | 61.7% | 55.1% | -6.58 |
| /h1h2/without_short_dask/B1b/H2/median_diff | -2.0% | 1.1% | +3.13 |
| /h1h2/without_short_dask/B3/H1/diff | 10.6% | 11.8% | +1.24 |
| /h1h2/without_short_dask/B3/H1/other_complete/n | 82.0% | 80.8% | -1.24 |
| /h1h2/without_short_dask/B3/H1_original/diff | 12.7% | 13.7% | +0.93 |
| /h1h2/without_short_dask/B3/H1_original/other_complete/n | 79.8% | 78.9% | -0.93 |
| /h1h2/without_short_dask/B3/H2/other_median | 46.0% | 31.7% | -14.30 |
| /h1h2/without_short_dask/B3/H2/other_mean | 47.8% | 44.6% | -3.16 |
| /h1h2/without_short_dask_and_pylint4339/B1/H1/diff | 7.8% | 8.6% | +0.86 |
| /h1h2/without_short_dask_and_pylint4339/B1/H1/other_complete/n | 89.7% | 88.8% | -0.86 |
| /h1h2/without_short_dask_and_pylint4339/B1/H1_original/diff | 17.2% | 18.1% | +0.86 |
| /h1h2/without_short_dask_and_pylint4339/B1/H1_original/other_complete/n | 80.2% | 79.3% | -0.86 |
| /h1h2/without_short_dask_and_pylint4339/B1/H2/other_median | 35.8% | 28.8% | -6.97 |
| /h1h2/without_short_dask_and_pylint4339/B1/H2/other_mean | 46.2% | 42.9% | -3.35 |
| /h1h2/without_short_dask_and_pylint4339/B1b/H2/other_median | 80.1% | 79.5% | -0.59 |
| /h1h2/without_short_dask_and_pylint4339/B1b/H2/other_mean | 62.2% | 55.6% | -6.65 |
| /h1h2/without_short_dask_and_pylint4339/B1b/H2/median_diff | -3.0% | 0.9% | +3.97 |
| /h1h2/without_short_dask_and_pylint4339/B3/H1/diff | 10.6% | 11.8% | +1.24 |
| /h1h2/without_short_dask_and_pylint4339/B3/H1/other_complete/n | 82.0% | 80.8% | -1.24 |
| /h1h2/without_short_dask_and_pylint4339/B3/H1_original/diff | 12.7% | 13.7% | +0.93 |
| /h1h2/without_short_dask_and_pylint4339/B3/H1_original/other_complete/n | 79.8% | 78.9% | -0.93 |
| /h1h2/without_short_dask_and_pylint4339/B3/H2/other_median | 46.0% | 31.7% | -14.30 |
| /h1h2/without_short_dask_and_pylint4339/B3/H2/other_mean | 47.8% | 44.6% | -3.16 |
| /item7/All short/selected_share/mean | 58.6% | 35.4% | -23.20 |
| /item7/All short/selected_share/median | 79.4% | 23.1% | -56.29 |
| /item7/All short/time_share/mean | 65.8% | 45.4% | -20.36 |
| /item7/All short/time_share/median | 80.3% | 32.2% | -48.05 |
| /item7/All short/complete_visible/complete/n | 95.5% | 93.2% | -2.25 |
| /item7/All short/complete_original/complete/n | 94.6% | 92.8% | -1.80 |
| /item7/B1 datasette, short/selected_share/mean | 94.3% | 37.0% | -57.24 |
| /item7/B1 datasette, short/selected_share/median | 92.6% | 24.4% | -68.25 |
| /item7/B1 datasette, short/time_share/mean | 93.6% | 48.2% | -45.47 |
| /item7/B1 datasette, short/time_share/median | 93.7% | 45.5% | -48.22 |
| /item7/B1 datasette, short/complete_visible/complete/n | 100.0% | 98.1% | -1.92 |
| /item7/B1 datasette, short/complete_original/complete/n | 98.1% | 96.2% | -1.92 |
| /item7/B1b pylint-4339, short/selected_share/mean | 12.2% | 9.2% | -2.93 |
| /item7/B1b pylint-4339, short/selected_share/median | 12.2% | 9.2% | -2.93 |
| /item7/B1b sphinx, short/selected_share/mean | 48.0% | 34.2% | -13.78 |
| /item7/B1b sphinx, short/selected_share/median | 36.3% | 19.3% | -16.99 |
| /item7/B1b sphinx, short/time_share/mean | 57.7% | 43.9% | -13.79 |
| /item7/B1b sphinx, short/time_share/median | 48.3% | 32.5% | -15.78 |
| /item7/B3 sphinx, short/selected_share/mean | 46.6% | 34.4% | -12.20 |
| /item7/B3 sphinx, short/selected_share/median | 40.1% | 24.5% | -15.57 |
| /item7/B3 sphinx, short/time_share/mean | 56.3% | 44.3% | -11.97 |
| /item7/B3 sphinx, short/time_share/median | 46.0% | 31.6% | -14.40 |
| /item7/B3 sphinx, short/complete_visible/complete/n | 87.8% | 82.9% | -4.88 |
| /item7/B3 sphinx, short/complete_original/complete/n | 86.6% | 82.9% | -3.66 |

## 2. Re-recorded cases whose testmon verdict changed (breaking cases)

| Bench | Case | visible old→new | original old→new | failing | new missed (visible) |
|---|---|---|---|---|---|
| B1 | 9bce2eec7c2b68dec545dcdd1810a5dcebf98d30 | True→False | True→False | 3 | tests/test_telemetry_registry.py::test_registry_matches_the_expected_names |
| B3 | sphinx-doc__sphinx-10673::verified/20241120_artemis_agent | True→False | True→False | 1343 | tests/test_setup_command.py::test_build_sphinx, tests/test_setup_command.py::test_build_sphinx_multiple_builders, tests/test_setup_command.py::test_build_sphinx_warning_return_zero_status, tests/test_setup_command.py::test_build_sphinx_with_nonascii_path, tests/test_versioning.py::test_add_uids, tests/test_versioning.py::test_added |
| B3 | sphinx-doc__sphinx-11445::verified/20250807_mini-v1.7.0_gpt-oss-120b | True→False | True→False | 1410 | tests/test_versioning.py::test_add_uids, tests/test_versioning.py::test_added, tests/test_versioning.py::test_deleted, tests/test_versioning.py::test_deleted_end, tests/test_versioning.py::test_insert, tests/test_versioning.py::test_insert_beginning |
| B3 | sphinx-doc__sphinx-11510::verified/20241212_epam-ai-run-claude-3-5-sonnet | True→False | True→False | 1493 | tests/test_versioning.py::test_add_uids, tests/test_versioning.py::test_added, tests/test_versioning.py::test_deleted, tests/test_versioning.py::test_deleted_end, tests/test_versioning.py::test_insert, tests/test_versioning.py::test_insert_beginning |
| B3 | sphinx-doc__sphinx-11544::test/20240728_sweagent_gpt4o | True→False | False→False | 1410 | tests/test_versioning.py::test_add_uids, tests/test_versioning.py::test_added, tests/test_versioning.py::test_deleted, tests/test_versioning.py::test_deleted_end, tests/test_versioning.py::test_insert, tests/test_versioning.py::test_insert_beginning |

## 3. Headline comparisons, ValueRTS against testmon (PLAN A1, A2)

### B1

| Statistic | old | new |
|---|---|---|
| A1 safety, visible (main) | n 116: testmon 104 (89.7%), ValueRTS 113 (97.4%); only VR 9, only tm 0; diff +7.8 pp (+2.1 to +15.3); p 0.004, Holm 0.113 | n 116: testmon 103 (88.8%), ValueRTS 113 (97.4%); only VR 10, only tm 0; diff +8.6 pp (+3.2 to +16.4); p 0.002, Holm 0.051 |
| A1 safety, original | n 116: testmon 93 (80.2%), ValueRTS 113 (97.4%); only VR 20, only tm 0; diff +17.2 pp (+8.6 to +25.8); p 1.9e-06, Holm 5e-05 | n 116: testmon 92 (79.3%), ValueRTS 113 (97.4%); only VR 21, only tm 0; diff +18.1 pp (+9.5 to +26.9); p 9.5e-07, Holm 2.5e-05 |
| A2 share | n 608: testmon median 20.1% / mean 39.5%; ValueRTS 14.9% / 34.0%; median diff +0.0 pp (-0.9 to +1.0); VR lower/equal/higher 244/87/277; p 0.123, Holm 1.000; r -0.078 | n 608: testmon median 17.3% / mean 35.6%; ValueRTS 14.9% / 34.0%; median diff +0.0 pp (+0.0 to +1.8); VR lower/equal/higher 216/85/307; p 0.069, Holm 1.000; r 0.0918 |
| A2 e2e | n 608: testmon median 23.6% / mean 44.4%; ValueRTS 35.3% / 47.3%; median diff +2.4 pp (-1.8 to +12.0); VR lower/equal/higher 261/0/347; p 0.00033, Holm 0.012; r 0.1681 | n 608: testmon median 21.9% / mean 40.2%; ValueRTS 35.3% / 47.3%; median diff +3.3 pp (-0.6 to +12.2); VR lower/equal/higher 226/0/382; p 1.2e-11, Holm 5.5e-10; r 0.3176 |

### B1b

| Statistic | old | new |
|---|---|---|
| A1 safety, visible (main) | n 183: testmon 180 (98.4%), ValueRTS 183 (100.0%); only VR 3, only tm 0; diff +1.6 pp (+0.0 to +3.8); p 0.250, Holm 1.000 | n 183: testmon 180 (98.4%), ValueRTS 183 (100.0%); only VR 3, only tm 0; diff +1.6 pp (+0.0 to +3.8); p 0.250, Holm 1.000 |
| A1 safety, original | n 183: testmon 174 (95.1%), ValueRTS 183 (100.0%); only VR 9, only tm 0; diff +4.9 pp (+2.2 to +8.2); p 0.004, Holm 0.074 | n 183: testmon 174 (95.1%), ValueRTS 183 (100.0%); only VR 9, only tm 0; diff +4.9 pp (+2.2 to +8.2); p 0.004, Holm 0.074 |
| A2 share | n 183: testmon median 37.1% / mean 46.1%; ValueRTS 27.6% / 43.5%; median diff -0.1 pp (-0.5 to +0.0); VR lower/equal/higher 94/27/62; p 0.007, Holm 0.187; r -0.2492 | n 183: testmon median 24.7% / mean 39.7%; ValueRTS 27.6% / 43.5%; median diff +1.0 pp (+0.3 to +4.4); VR lower/equal/higher 46/27/110; p 3.1e-05, Holm 0.001; r 0.3845 |
| A2 e2e | n 183: testmon median 42.2% / mean 51.8%; ValueRTS 44.9% / 63.4%; median diff -1.7 pp (-3.5 to -0.9); VR lower/equal/higher 113/0/70; p 0.829, Holm 1.000; r -0.0184 | n 183: testmon median 33.0% / mean 44.5%; ValueRTS 44.9% / 63.4%; median diff +6.6 pp (+2.0 to +7.8); VR lower/equal/higher 76/0/107; p 7.2e-07, Holm 2.6e-05; r 0.4225 |

### B3

| Statistic | old | new |
|---|---|---|
| A1 safety, visible (main) | n 322: testmon 264 (82.0%), ValueRTS 298 (92.5%); only VR 43, only tm 9; diff +10.6 pp (+5.6 to +15.9); p 2e-06, Holm 8.2e-05 | n 322: testmon 260 (80.7%), ValueRTS 298 (92.5%); only VR 47, only tm 9; diff +11.8 pp (+7.0 to +16.9); p 2.6e-07, Holm 1e-05 |
| A1 safety, original | n 322: testmon 257 (79.8%), ValueRTS 298 (92.5%); only VR 50, only tm 9; diff +12.7 pp (+7.5 to +18.4); p 5.3e-08, Holm 1.4e-06 | n 322: testmon 254 (78.9%), ValueRTS 298 (92.5%); only VR 53, only tm 9; diff +13.7 pp (+8.6 to +19.1); p 1.1e-08, Holm 2.8e-07 |
| A2 share | n 289: testmon median 24.9% / mean 37.2%; ValueRTS 22.2% / 39.5%; median diff +0.0 pp (+0.0 to +0.3); VR lower/equal/higher 110/42/137; p 0.196, Holm 1.000; r 0.0948 | n 289: testmon median 12.3% / mean 33.8%; ValueRTS 22.2% / 39.5%; median diff +1.0 pp (+0.3 to +1.7); VR lower/equal/higher 58/42/189; p 1.9e-11, Holm 8.8e-10; r 0.4927 |
| A2 e2e | n 289: testmon median 32.1% / mean 42.6%; ValueRTS 27.6% / 49.9%; median diff -1.5 pp (-1.7 to -0.9); VR lower/equal/higher 175/0/114; p 0.900, Holm 1.000; r -0.0085 | n 289: testmon median 20.7% / mean 38.9%; ValueRTS 27.6% / 49.9%; median diff +2.8 pp (-1.1 to +6.6); VR lower/equal/higher 136/0/153; p 1.4e-05, Holm 0.00047; r 0.2948 |

held-out has no re-recorded case; its figures are unchanged (A2 share old/new: n 300: testmon median 3.8% / mean 27.0%; ValueRTS 1.4% / 11.4%; median diff +0.0 pp (-52.1 to +5.5); VR lower/equal/higher 116/89/95; p 6.1e-05, Holm 0.002; r -0.3182 / n 300: testmon median 3.8% / mean 27.0%; ValueRTS 1.4% / 11.4%; median diff +0.0 pp (-52.1 to +5.5); VR lower/equal/higher 116/89/95; p 6.1e-05, Holm 0.002; r -0.3182).

### Per project (the re-recorded projects)

| Project | Statistic | old | new |
|---|---|---|---|
| B1 datasette | share | n 52: testmon median 93.7%, ValueRTS 63.7%; VR lower/equal/higher 39/3/10 | n 52: testmon median 45.5%, ValueRTS 63.7%; VR lower/equal/higher 11/1/40 |
| B1 datasette | e2e | n 52: testmon median 100.6%, ValueRTS 64.2%; VR lower/equal/higher 48/0/4 | n 52: testmon median 50.0%, ValueRTS 64.2%; VR lower/equal/higher 13/0/39 |
| B1 datasette | classic | 104 pair-scenarios; violations 0 (1) of 6 breaking; selection 94.4% / 93.7%; time 93.8% / 94.7%; end-to-end 100.2% / 101.1% | 104 pair-scenarios; violations 1 (2) of 6 breaking; selection 38.3% / 26.4%; time 49.7% / 48.1%; end-to-end 52.9% / 52.3% |
| B1 dask | share | n 50: testmon median 20.5%, ValueRTS 24.4%; VR lower/equal/higher 12/0/38 | n 50: testmon median 20.5%, ValueRTS 24.4%; VR lower/equal/higher 12/0/38 |
| B1 dask | e2e | n 50: testmon median 21.6%, ValueRTS 26.7%; VR lower/equal/higher 11/0/39 | n 50: testmon median 21.6%, ValueRTS 26.7%; VR lower/equal/higher 11/0/39 |
| B1 dask | classic | 100 pair-scenarios; violations 0 (0) of 8 breaking; selection 38.7% / 25.8%; time 44.4% / 27.8%; end-to-end 45.4% / 28.8% | 100 pair-scenarios; violations 0 (0) of 8 breaking; selection 38.7% / 25.8%; time 44.4% / 27.8%; end-to-end 45.4% / 28.8% |
| B1b sphinx-doc__sphinx | share | n 85: testmon median 48.3%, ValueRTS 34.1%; VR lower/equal/higher 77/0/8 | n 85: testmon median 32.5%, ValueRTS 34.1%; VR lower/equal/higher 29/0/56 |
| B1b sphinx-doc__sphinx | e2e | n 85: testmon median 53.2%, ValueRTS 58.1%; VR lower/equal/higher 55/0/30 | n 85: testmon median 36.4%, ValueRTS 58.1%; VR lower/equal/higher 18/0/67 |
| B1b sphinx-doc__sphinx | classic | 85 pair-scenarios; violations 0 (0) of 80 breaking; selection 48.0% / 36.3%; time 57.7% / 48.3%; end-to-end 62.6% / 53.2% | 85 pair-scenarios; violations 0 (0) of 80 breaking; selection 34.2% / 19.3%; time 43.9% / 32.5%; end-to-end 46.9% / 36.4% |
| B1b pylint-dev__pylint | share | n 21: testmon median 63.4%, ValueRTS 100.0%; VR lower/equal/higher 1/0/20 | n 21: testmon median 63.4%, ValueRTS 100.0%; VR lower/equal/higher 1/0/20 |
| B1b pylint-dev__pylint | e2e | n 21: testmon median 67.4%, ValueRTS 223.2%; VR lower/equal/higher 1/0/20 | n 21: testmon median 67.4%, ValueRTS 223.2%; VR lower/equal/higher 1/0/20 |
| B1b pylint-dev__pylint | classic | 21 pair-scenarios; violations 1 (6) of 19 breaking; selection 33.6% / 37.5%; time 49.4% / 63.4%; end-to-end 52.7% / 67.4% | 21 pair-scenarios; violations 1 (6) of 19 breaking; selection 33.5% / 37.5%; time 49.3% / 63.4%; end-to-end 52.7% / 67.4% |
| B3 sphinx-doc__sphinx | share | n 82: testmon median 46.0%, ValueRTS 31.0%; VR lower/equal/higher 70/0/12 | n 82: testmon median 31.6%, ValueRTS 31.0%; VR lower/equal/higher 18/0/64 |
| B3 sphinx-doc__sphinx | e2e | n 82: testmon median 51.2%, ValueRTS 50.2%; VR lower/equal/higher 55/0/27 | n 82: testmon median 35.9%, ValueRTS 50.2%; VR lower/equal/higher 16/0/66 |
| B3 sphinx-doc__sphinx | A1 visible | n 84: testmon 74 (88.1%), ValueRTS 68 (81.0%); only VR 1, only tm 7; diff -7.1 pp (-14.0 to -1.1); p 0.070, Holm 1.000 | n 84: testmon 70 (83.3%), ValueRTS 68 (81.0%); only VR 5, only tm 7; diff -2.4 pp (-9.9 to +4.7); p 0.774, Holm 1.000 |
| B3 sphinx-doc__sphinx | A1 original | n 84: testmon 73 (86.9%), ValueRTS 68 (81.0%); only VR 2, only tm 7; diff -5.9 pp (-13.2 to +1.3); p 0.180, Holm 1.000 | n 84: testmon 70 (83.3%), ValueRTS 68 (81.0%); only VR 5, only tm 7; diff -2.4 pp (-9.9 to +4.7); p 0.774, Holm 1.000 |

### Descriptive (every counted case)

| Bench | testmon complete (visible) | share median / mean | end-to-end median / mean |
|---|---|---|---|
| B1 old | 596 of 608 | 20.1% / 39.5% (n 608) | 23.6% / 44.4% (n 608) |
| B1 new | 595 of 608 | 17.3% / 35.6% (n 608) | 21.9% / 40.2% (n 608) |
| B1b old | 180 of 183 | 37.1% / 46.1% (n 183) | 42.2% / 51.8% (n 183) |
| B1b new | 180 of 183 | 24.7% / 39.7% (n 183) | 33.0% / 44.5% (n 183) |
| B3 old | 264 of 322 | 24.9% / 37.2% (n 289) | 32.1% / 42.6% (n 289) |
| B3 new | 260 of 322 | 12.3% / 33.8% (n 289) | 20.7% / 38.9% (n 289) |
| held-out old | – | 3.8% / 27.0% (n 300) | 17.8% / 57.6% (n 300) |
| held-out new | – | 3.8% / 27.0% (n 300) | 17.8% / 57.6% (n 300) |

## 4. Traditional metrics (classic.md, stats_ab part B), testmon

| Set | old | new |
|---|---|---|
| B1 | 1216 pair-scenarios; violations 17 (28) of 134 breaking; selection 33.7% / 11.7%; time 40.8% / 23.2%; end-to-end 45.9% / 27.4% | 1216 pair-scenarios; violations 18 (29) of 134 breaking; selection 28.9% / 11.1%; time 37.1% / 18.7%; end-to-end 41.8% / 22.7% |
| held-out | 600 pair-scenarios; violations 0 (2) of 17 breaking; selection 15.0% / 7.7%; time 28.0% / 7.0%; end-to-end 58.7% / 19.0% | 600 pair-scenarios; violations 0 (2) of 17 breaking; selection 15.0% / 7.7%; time 28.0% / 7.0%; end-to-end 58.7% / 19.0% |
| B1b | 183 pair-scenarios; violations 3 (9) of 174 breaking; selection 34.7% / 24.3%; time 46.1% / 37.1%; end-to-end 51.8% / 42.2% | 183 pair-scenarios; violations 3 (9) of 174 breaking; selection 28.3% / 11.1%; time 39.7% / 24.7%; end-to-end 44.5% / 33.0% |

## 5. H1 and H2 with ValueRTS against testmon, all cases and without the short recordings (B1C_PREREG.md 24 Dec, item 6)

H1: A1 safety, visible rule (original beside). H2: A2 time share on the changes of the import-time subset (stats_import.py classes "import-time only" and "both"; B1: every pair, scenario S). Holm(2) over H1 and H2. Short after all reruns: B1 dask's 2 pairs (98.7%). pylint-4339 (3.9%) is short only by its ignored file tests/lint/unittest_lint.py, whose 51 tests count as always selected; it is shown kept and left out. The last variant leaves out every case of the 174 recordings that were short before the re-recordings.

### B1

| Set | Test | old | new |
|---|---|---|---|
| all cases | H1 | n 116: testmon 104 (89.7%), ValueRTS 113 (97.4%); only VR 9, only tm 0; diff +7.8 pp (+2.1 to +15.3); p 0.004, Holm(2) 0.004 | n 116: testmon 103 (88.8%), ValueRTS 113 (97.4%); only VR 10, only tm 0; diff +8.6 pp (+3.2 to +16.4); p 0.002, Holm(2) 0.004 |
| all cases | H1_original | n 116: testmon 93 (80.2%), ValueRTS 113 (97.4%); only VR 20, only tm 0; diff +17.2 pp (+8.6 to +25.8); p 1.9e-06 | n 116: testmon 92 (79.3%), ValueRTS 113 (97.4%); only VR 21, only tm 0; diff +18.1 pp (+9.5 to +26.9); p 9.5e-07 |
| all cases | H2 | n 372: testmon median 36.1% / mean 46.4%; ValueRTS 20.1% / 39.1%; median diff -0.5 pp (-2.6 to +0.7); VR lower/equal/higher 201/19/152; p 0.00013, Holm(2) 0.00027; r -0.2345 | n 372: testmon median 29.1% / mean 43.0%; ValueRTS 20.1% / 39.1%; median diff -0.0 pp (-2.1 to +1.2); VR lower/equal/higher 190/17/165; p 0.058, Holm(2) 0.058; r -0.116 |
| without dask's 2 | H1 | n 116: testmon 104 (89.7%), ValueRTS 113 (97.4%); only VR 9, only tm 0; diff +7.8 pp (+2.1 to +15.3); p 0.004, Holm(2) 0.004 | n 116: testmon 103 (88.8%), ValueRTS 113 (97.4%); only VR 10, only tm 0; diff +8.6 pp (+3.2 to +16.4); p 0.002, Holm(2) 0.004 |
| without dask's 2 | H1_original | n 116: testmon 93 (80.2%), ValueRTS 113 (97.4%); only VR 20, only tm 0; diff +17.2 pp (+8.6 to +25.8); p 1.9e-06 | n 116: testmon 92 (79.3%), ValueRTS 113 (97.4%); only VR 21, only tm 0; diff +18.1 pp (+9.5 to +26.9); p 9.5e-07 |
| without dask's 2 | H2 | n 371: testmon median 35.8% / mean 46.2%; ValueRTS 20.1% / 39.2%; median diff -0.4 pp (-2.6 to +0.7); VR lower/equal/higher 200/19/152; p 0.00018, Holm(2) 0.00036; r -0.2305 | n 371: testmon median 28.8% / mean 42.9%; ValueRTS 20.1% / 39.2%; median diff -0.0 pp (-2.1 to +1.3); VR lower/equal/higher 189/17/165; p 0.069, Holm(2) 0.069; r -0.1115 |
| without dask's 2 and pylint-4339 | H1 | n 116: testmon 104 (89.7%), ValueRTS 113 (97.4%); only VR 9, only tm 0; diff +7.8 pp (+2.1 to +15.3); p 0.004, Holm(2) 0.004 | n 116: testmon 103 (88.8%), ValueRTS 113 (97.4%); only VR 10, only tm 0; diff +8.6 pp (+3.2 to +16.4); p 0.002, Holm(2) 0.004 |
| without dask's 2 and pylint-4339 | H1_original | n 116: testmon 93 (80.2%), ValueRTS 113 (97.4%); only VR 20, only tm 0; diff +17.2 pp (+8.6 to +25.8); p 1.9e-06 | n 116: testmon 92 (79.3%), ValueRTS 113 (97.4%); only VR 21, only tm 0; diff +18.1 pp (+9.5 to +26.9); p 9.5e-07 |
| without dask's 2 and pylint-4339 | H2 | n 371: testmon median 35.8% / mean 46.2%; ValueRTS 20.1% / 39.2%; median diff -0.4 pp (-2.6 to +0.7); VR lower/equal/higher 200/19/152; p 0.00018, Holm(2) 0.00036; r -0.2305 | n 371: testmon median 28.8% / mean 42.9%; ValueRTS 20.1% / 39.2%; median diff -0.0 pp (-2.1 to +1.3); VR lower/equal/higher 189/17/165; p 0.069, Holm(2) 0.069; r -0.1115 |
| without the 224 formerly short cases | H1 | n 110: testmon 98 (89.1%), ValueRTS 107 (97.3%); only VR 9, only tm 0; diff +8.2 pp (+2.4 to +16.1); p 0.004, Holm(2) 0.008 | n 110: testmon 98 (89.1%), ValueRTS 107 (97.3%); only VR 9, only tm 0; diff +8.2 pp (+2.4 to +16.1); p 0.004, Holm(2) 0.008 |
| without the 224 formerly short cases | H1_original | n 110: testmon 88 (80.0%), ValueRTS 107 (97.3%); only VR 19, only tm 0; diff +17.3 pp (+8.4 to +26.5); p 3.8e-06 | n 110: testmon 88 (80.0%), ValueRTS 107 (97.3%); only VR 19, only tm 0; diff +17.3 pp (+8.4 to +26.5); p 3.8e-06 |
| without the 224 formerly short cases | H2 | n 337: testmon median 25.2% / mean 41.3%; ValueRTS 19.5% / 36.2%; median diff -0.2 pp (-2.2 to +1.0); VR lower/equal/higher 179/16/142; p 0.005, Holm(2) 0.008; r -0.1828 | n 337: testmon median 25.2% / mean 41.3%; ValueRTS 19.5% / 36.2%; median diff -0.2 pp (-2.2 to +1.0); VR lower/equal/higher 179/16/142; p 0.005, Holm(2) 0.008; r -0.1828 |

### B1b

| Set | Test | old | new |
|---|---|---|---|
| all cases | H1 | n 183: testmon 180 (98.4%), ValueRTS 183 (100.0%); only VR 3, only tm 0; diff +1.6 pp (+0.0 to +3.8); p 0.250, Holm(2) 0.250 | n 183: testmon 180 (98.4%), ValueRTS 183 (100.0%); only VR 3, only tm 0; diff +1.6 pp (+0.0 to +3.8); p 0.250, Holm(2) 0.500 |
| all cases | H1_original | n 183: testmon 174 (95.1%), ValueRTS 183 (100.0%); only VR 9, only tm 0; diff +4.9 pp (+2.2 to +8.2); p 0.004 | n 183: testmon 174 (95.1%), ValueRTS 183 (100.0%); only VR 9, only tm 0; diff +4.9 pp (+2.2 to +8.2); p 0.004 |
| all cases | H2 | n 88: testmon median 79.8% / mean 61.7%; ValueRTS 59.1% / 57.6%; median diff -2.0 pp (-10.7 to +0.1); VR lower/equal/higher 53/0/35; p 0.026, Holm(2) 0.051; r -0.2737 | n 88: testmon median 77.5% / mean 55.1%; ValueRTS 59.1% / 57.6%; median diff +1.1 pp (-0.1 to +4.2); VR lower/equal/higher 38/0/50; p 0.369, Holm(2) 0.500; r 0.1103 |
| without dask's 2 | H1 | n 183: testmon 180 (98.4%), ValueRTS 183 (100.0%); only VR 3, only tm 0; diff +1.6 pp (+0.0 to +3.8); p 0.250, Holm(2) 0.250 | n 183: testmon 180 (98.4%), ValueRTS 183 (100.0%); only VR 3, only tm 0; diff +1.6 pp (+0.0 to +3.8); p 0.250, Holm(2) 0.500 |
| without dask's 2 | H1_original | n 183: testmon 174 (95.1%), ValueRTS 183 (100.0%); only VR 9, only tm 0; diff +4.9 pp (+2.2 to +8.2); p 0.004 | n 183: testmon 174 (95.1%), ValueRTS 183 (100.0%); only VR 9, only tm 0; diff +4.9 pp (+2.2 to +8.2); p 0.004 |
| without dask's 2 | H2 | n 88: testmon median 79.8% / mean 61.7%; ValueRTS 59.1% / 57.6%; median diff -2.0 pp (-10.7 to +0.1); VR lower/equal/higher 53/0/35; p 0.026, Holm(2) 0.051; r -0.2737 | n 88: testmon median 77.5% / mean 55.1%; ValueRTS 59.1% / 57.6%; median diff +1.1 pp (-0.1 to +4.2); VR lower/equal/higher 38/0/50; p 0.369, Holm(2) 0.500; r 0.1103 |
| without dask's 2 and pylint-4339 | H1 | n 182: testmon 179 (98.4%), ValueRTS 182 (100.0%); only VR 3, only tm 0; diff +1.7 pp (+0.0 to +3.9); p 0.250, Holm(2) 0.250 | n 182: testmon 179 (98.4%), ValueRTS 182 (100.0%); only VR 3, only tm 0; diff +1.7 pp (+0.0 to +3.9); p 0.250, Holm(2) 0.500 |
| without dask's 2 and pylint-4339 | H1_original | n 182: testmon 173 (95.1%), ValueRTS 182 (100.0%); only VR 9, only tm 0; diff +5.0 pp (+2.2 to +8.2); p 0.004 | n 182: testmon 173 (95.1%), ValueRTS 182 (100.0%); only VR 9, only tm 0; diff +5.0 pp (+2.2 to +8.2); p 0.004 |
| without dask's 2 and pylint-4339 | H2 | n 87: testmon median 80.1% / mean 62.2%; ValueRTS 58.4% / 57.1%; median diff -3.0 pp (-10.8 to -0.0); VR lower/equal/higher 53/0/34; p 0.014, Holm(2) 0.029; r -0.302 | n 87: testmon median 79.5% / mean 55.6%; ValueRTS 58.4% / 57.1%; median diff +0.9 pp (-0.2 to +3.9); VR lower/equal/higher 38/0/49; p 0.461, Holm(2) 0.500; r 0.0909 |
| without the 224 formerly short cases | H1 | n 97: testmon 94 (96.9%), ValueRTS 97 (100.0%); only VR 3, only tm 0; diff +3.1 pp (+0.0 to +7.2); p 0.250, Holm(2) 0.250 | n 97: testmon 94 (96.9%), ValueRTS 97 (100.0%); only VR 3, only tm 0; diff +3.1 pp (+0.0 to +7.2); p 0.250, Holm(2) 0.250 |
| without the 224 formerly short cases | H1_original | n 97: testmon 88 (90.7%), ValueRTS 97 (100.0%); only VR 9, only tm 0; diff +9.3 pp (+4.1 to +15.5); p 0.004 | n 97: testmon 88 (90.7%), ValueRTS 97 (100.0%); only VR 9, only tm 0; diff +9.3 pp (+4.1 to +15.5); p 0.004 |
| without the 224 formerly short cases | H2 | n 43: testmon median 80.1% / mean 56.1%; ValueRTS 98.1% / 63.2%; median diff +1.7 pp (+0.3 to +6.6); VR lower/equal/higher 14/0/29; p 0.088, Holm(2) 0.175; r 0.3002 | n 43: testmon median 80.1% / mean 56.1%; ValueRTS 98.1% / 63.2%; median diff +1.7 pp (+0.3 to +6.6); VR lower/equal/higher 14/0/29; p 0.088, Holm(2) 0.175; r 0.3002 |

### B3

| Set | Test | old | new |
|---|---|---|---|
| all cases | H1 | n 322: testmon 264 (82.0%), ValueRTS 298 (92.5%); only VR 43, only tm 9; diff +10.6 pp (+5.6 to +15.9); p 2e-06, Holm(2) 4.1e-06 | n 322: testmon 260 (80.7%), ValueRTS 298 (92.5%); only VR 47, only tm 9; diff +11.8 pp (+7.0 to +16.9); p 2.6e-07, Holm(2) 5.1e-07 |
| all cases | H1_original | n 322: testmon 257 (79.8%), ValueRTS 298 (92.5%); only VR 50, only tm 9; diff +12.7 pp (+7.5 to +18.4); p 5.3e-08 | n 322: testmon 254 (78.9%), ValueRTS 298 (92.5%); only VR 53, only tm 9; diff +13.7 pp (+8.6 to +19.1); p 1.1e-08 |
| all cases | H2 | n 127: testmon median 46.0% / mean 47.8%; ValueRTS 43.6% / 51.7%; median diff -0.0 pp (-0.2 to +0.7); VR lower/equal/higher 65/2/60; p 0.611, Holm(2) 0.611; r 0.0524 | n 127: testmon median 31.7% / mean 44.6%; ValueRTS 43.6% / 51.7%; median diff +0.4 pp (+0.0 to +5.9); VR lower/equal/higher 49/2/76; p 0.014, Holm(2) 0.014; r 0.2523 |
| without dask's 2 | H1 | n 322: testmon 264 (82.0%), ValueRTS 298 (92.5%); only VR 43, only tm 9; diff +10.6 pp (+5.6 to +15.9); p 2e-06, Holm(2) 4.1e-06 | n 322: testmon 260 (80.7%), ValueRTS 298 (92.5%); only VR 47, only tm 9; diff +11.8 pp (+7.0 to +16.9); p 2.6e-07, Holm(2) 5.1e-07 |
| without dask's 2 | H1_original | n 322: testmon 257 (79.8%), ValueRTS 298 (92.5%); only VR 50, only tm 9; diff +12.7 pp (+7.5 to +18.4); p 5.3e-08 | n 322: testmon 254 (78.9%), ValueRTS 298 (92.5%); only VR 53, only tm 9; diff +13.7 pp (+8.6 to +19.1); p 1.1e-08 |
| without dask's 2 | H2 | n 127: testmon median 46.0% / mean 47.8%; ValueRTS 43.6% / 51.7%; median diff -0.0 pp (-0.2 to +0.7); VR lower/equal/higher 65/2/60; p 0.611, Holm(2) 0.611; r 0.0524 | n 127: testmon median 31.7% / mean 44.6%; ValueRTS 43.6% / 51.7%; median diff +0.4 pp (+0.0 to +5.9); VR lower/equal/higher 49/2/76; p 0.014, Holm(2) 0.014; r 0.2523 |
| without dask's 2 and pylint-4339 | H1 | n 322: testmon 264 (82.0%), ValueRTS 298 (92.5%); only VR 43, only tm 9; diff +10.6 pp (+5.6 to +15.9); p 2e-06, Holm(2) 4.1e-06 | n 322: testmon 260 (80.7%), ValueRTS 298 (92.5%); only VR 47, only tm 9; diff +11.8 pp (+7.0 to +16.9); p 2.6e-07, Holm(2) 5.1e-07 |
| without dask's 2 and pylint-4339 | H1_original | n 322: testmon 257 (79.8%), ValueRTS 298 (92.5%); only VR 50, only tm 9; diff +12.7 pp (+7.5 to +18.4); p 5.3e-08 | n 322: testmon 254 (78.9%), ValueRTS 298 (92.5%); only VR 53, only tm 9; diff +13.7 pp (+8.6 to +19.1); p 1.1e-08 |
| without dask's 2 and pylint-4339 | H2 | n 127: testmon median 46.0% / mean 47.8%; ValueRTS 43.6% / 51.7%; median diff -0.0 pp (-0.2 to +0.7); VR lower/equal/higher 65/2/60; p 0.611, Holm(2) 0.611; r 0.0524 | n 127: testmon median 31.7% / mean 44.6%; ValueRTS 43.6% / 51.7%; median diff +0.4 pp (+0.0 to +5.9); VR lower/equal/higher 49/2/76; p 0.014, Holm(2) 0.014; r 0.2523 |
| without the 224 formerly short cases | H1 | n 238: testmon 190 (79.8%), ValueRTS 230 (96.6%); only VR 42, only tm 2; diff +16.8 pp (+11.2 to +22.8); p 1.1e-10, Holm(2) 2.3e-10 | n 238: testmon 190 (79.8%), ValueRTS 230 (96.6%); only VR 42, only tm 2; diff +16.8 pp (+11.2 to +22.8); p 1.1e-10, Holm(2) 2.3e-10 |
| without the 224 formerly short cases | H1_original | n 238: testmon 184 (77.3%), ValueRTS 230 (96.6%); only VR 48, only tm 2; diff +19.3 pp (+13.4 to +25.7); p 2.3e-12 | n 238: testmon 184 (77.3%), ValueRTS 230 (96.6%); only VR 48, only tm 2; diff +19.3 pp (+13.4 to +25.7); p 2.3e-12 |
| without the 224 formerly short cases | H2 | n 87: testmon median 10.2% / mean 36.4%; ValueRTS 27.2% / 48.2%; median diff +0.4 pp (-0.0 to +6.2); VR lower/equal/higher 32/2/53; p 0.005, Holm(2) 0.005; r 0.3543 | n 87: testmon median 10.2% / mean 36.4%; ValueRTS 27.2% / 48.2%; median diff +0.4 pp (-0.0 to +6.2); VR lower/equal/higher 32/2/53; p 0.005, Holm(2) 0.005; r 0.3543 |

## 6. Sensitivity family (PLAN A4), testmon entries

| Test | old | new |
|---|---|---|
| B1 breaking pairs only, share, ValueRTS vs testmon | n 116: testmon median 32.2% / mean 43.3%; ValueRTS 47.4% / 51.1%; median diff +1.0 pp (-0.2 to +4.3); VR lower/equal/higher 40/7/69; p 0.020, Holm 0.410; r 0.2557 | n 116: testmon median 31.0% / mean 42.3%; ValueRTS 47.4% / 51.1%; median diff +1.1 pp (+0.0 to +6.0); VR lower/equal/higher 39/7/70; p 0.007, Holm 0.159; r 0.2981 |
| B1 per-project medians, share, ValueRTS vs testmon | 12 projects: VR lower/equal/higher 8/0/4; p 0.110, Holm 1.000; testmon medians: dask 21%, datasette 94%, loguru 81%, pvlib 2%, pygments 5%, pylint 39%, seaborn 27%, sphinx 19%, sqlalchemy 28%, sqlglot 45%, sympy 3%, xarray 18% | 12 projects: VR lower/equal/higher 7/0/5; p 0.380, Holm 1.000; testmon medians: dask 21%, datasette 46%, loguru 81%, pvlib 2%, pygments 5%, pylint 39%, seaborn 27%, sphinx 19%, sqlalchemy 28%, sqlglot 45%, sympy 3%, xarray 18% |
| held-out per-project medians, share, ValueRTS vs testmon | 6 projects: VR lower/equal/higher 4/0/2; p 0.562, Holm 1.000; testmon medians: boto3 93%, fsspec 0%, networkx 0%, packaging 9%, s3transfer 0%, urllib3 26% | 6 projects: VR lower/equal/higher 4/0/2; p 0.562, Holm 1.000; testmon medians: boto3 93%, fsspec 0%, networkx 0%, packaging 9%, s3transfer 0%, urllib3 26% |
| B1 breaking pairs only, e2e, ValueRTS vs testmon | n 116: testmon median 35.6% / mean 47.7%; ValueRTS 69.6% / 66.2%; median diff +7.2 pp (-1.8 to +24.9); VR lower/equal/higher 38/0/78; p 2.3e-06, Holm 9.1e-05; r 0.5057 | n 116: testmon median 35.0% / mean 46.6%; ValueRTS 69.6% / 66.2%; median diff +7.5 pp (-1.7 to +25.5); VR lower/equal/higher 36/0/80; p 3.6e-07, Holm 1.4e-05; r 0.5447 |
| B1 per-project medians, e2e, ValueRTS vs testmon | 12 projects: VR lower/equal/higher 6/0/6; p 0.910, Holm 1.000; testmon medians: dask 22%, datasette 101%, loguru 83%, pvlib 6%, pygments 21%, pylint 41%, seaborn 28%, sphinx 22%, sqlalchemy 40%, sqlglot 51%, sympy 6%, xarray 22% | 12 projects: VR lower/equal/higher 5/0/7; p 0.733, Holm 1.000; testmon medians: dask 22%, datasette 50%, loguru 83%, pvlib 6%, pygments 21%, pylint 41%, seaborn 28%, sphinx 22%, sqlalchemy 40%, sqlglot 51%, sympy 6%, xarray 22% |
| held-out per-project medians, e2e, ValueRTS vs testmon | 6 projects: VR lower/equal/higher 4/0/2; p 0.312, Holm 1.000; testmon medians: boto3 93%, fsspec 3%, networkx 3%, packaging 164%, s3transfer 2%, urllib3 32% | 6 projects: VR lower/equal/higher 4/0/2; p 0.312, Holm 1.000; testmon medians: boto3 93%, fsspec 3%, networkx 3%, packaging 164%, s3transfer 2%, urllib3 32% |
| B1 order-dependent tests excluded, safety, ValueRTS vs testmon | n 116: testmon 108 (93.1%), ValueRTS 116 (100.0%); only VR 8, only tm 0; diff +6.9 pp (+1.0 to +14.9); p 0.008, Holm 0.203 | n 116: testmon 107 (92.2%), ValueRTS 116 (100.0%); only VR 9, only tm 0; diff +7.8 pp (+2.0 to +15.8); p 0.004, Holm 0.094 |
| B3 order-dependent tests excluded, safety, ValueRTS vs testmon | n 322: testmon 264 (82.0%), ValueRTS 298 (92.5%); only VR 43, only tm 9; diff +10.6 pp (+5.6 to +15.9); p 2e-06, Holm 8.6e-05 | n 322: testmon 260 (80.7%), ValueRTS 298 (92.5%); only VR 47, only tm 9; diff +11.8 pp (+7.0 to +16.9); p 2.6e-07, Holm 1.1e-05 |
| B3 without session-level cases, safety, ValueRTS vs testmon | n 289: testmon 231 (79.9%), ValueRTS 265 (91.7%); only VR 43, only tm 9; diff +11.8 pp (+6.2 to +17.6); p 2e-06, Holm 8.6e-05 | n 289: testmon 227 (78.5%), ValueRTS 265 (91.7%); only VR 47, only tm 9; diff +13.2 pp (+7.7 to +18.8); p 2.6e-07, Holm 1.1e-05 |
| B3 without session-level cases, share, ValueRTS vs testmon | n 289: testmon median 24.9% / mean 37.2%; ValueRTS 22.2% / 39.5%; median diff +0.0 pp (+0.0 to +0.3); VR lower/equal/higher 110/42/137; p 0.196, Holm 1.000; r 0.0948 | n 289: testmon median 12.3% / mean 33.8%; ValueRTS 22.2% / 39.5%; median diff +1.0 pp (+0.3 to +1.7); VR lower/equal/higher 58/42/189; p 1.9e-11, Holm 9.1e-10; r 0.4927 |
| held-out without release merges, share, ValueRTS vs testmon | n 230: testmon median 0.7% / mean 15.0%; ValueRTS 5.5% / 13.6%; median diff +0.0 pp (+0.0 to +5.5); VR lower/equal/higher 66/89/75; p 0.765, Holm 1.000; r 0.029 | n 230: testmon median 0.7% / mean 15.0%; ValueRTS 5.5% / 13.6%; median diff +0.0 pp (+0.0 to +5.5); VR lower/equal/higher 66/89/75; p 0.765, Holm 1.000; r 0.029 |
| held-out without fsspec, share, ValueRTS vs testmon | n 250: testmon median 8.4% / mean 30.9%; ValueRTS 0.0% / 11.0%; median diff +0.0 pp (-93.0 to +0.0); VR lower/equal/higher 112/89/49; p 5.4e-11, Holm 2.6e-09; r -0.5961 | n 250: testmon median 8.4% / mean 30.9%; ValueRTS 0.0% / 11.0%; median diff +0.0 pp (-93.0 to +0.0); VR lower/equal/higher 112/89/49; p 5.4e-11, Holm 2.5e-09; r -0.5961 |
| held-out without release merges and fsspec, share, ValueRTS vs testmon | n 180: testmon median 2.7% / mean 17.1%; ValueRTS 0.1% / 13.8%; median diff +0.0 pp (+0.0 to +0.0); VR lower/equal/higher 62/89/29; p 9.7e-05, Holm 0.003; r -0.4704 | n 180: testmon median 2.7% / mean 17.1%; ValueRTS 0.1% / 13.8%; median diff +0.0 pp (+0.0 to +0.0); VR lower/equal/higher 62/89/29; p 9.7e-05, Holm 0.003; r -0.4704 |
| B3 without session-level cases, e2e, ValueRTS vs testmon | n 289: testmon median 32.1% / mean 42.6%; ValueRTS 27.6% / 49.9%; median diff -1.5 pp (-1.7 to -0.9); VR lower/equal/higher 175/0/114; p 0.900, Holm 1.000; r -0.0085 | n 289: testmon median 20.7% / mean 38.9%; ValueRTS 27.6% / 49.9%; median diff +2.8 pp (-1.1 to +6.6); VR lower/equal/higher 136/0/153; p 1.4e-05, Holm 0.0005; r 0.2948 |
| held-out without release merges, e2e, ValueRTS vs testmon | n 230: testmon median 9.4% / mean 54.7%; ValueRTS 6.7% / 29.4%; median diff -2.1 pp (-16.8 to +3.2); VR lower/equal/higher 157/0/73; p 1.2e-07, Holm 5.6e-06; r -0.4021 | n 230: testmon median 9.4% / mean 54.7%; ValueRTS 6.7% / 29.4%; median diff -2.1 pp (-16.8 to +3.2); VR lower/equal/higher 157/0/73; p 1.2e-07, Holm 5.5e-06; r -0.4021 |
| held-out without fsspec, e2e, ValueRTS vs testmon | n 250: testmon median 26.2% / mean 66.8%; ValueRTS 3.9% / 25.2%; median diff -6.2 pp (-93.1 to -1.5); VR lower/equal/higher 202/0/48; p 1.1e-19, Holm 6.3e-18; r -0.6623 | n 250: testmon median 26.2% / mean 66.8%; ValueRTS 3.9% / 25.2%; median diff -6.2 pp (-93.1 to -1.5); VR lower/equal/higher 202/0/48; p 1.1e-19, Holm 6.3e-18; r -0.6623 |
| held-out without release merges and fsspec, e2e, ValueRTS vs testmon | n 180: testmon median 17.8% / mean 66.8%; ValueRTS 6.8% / 32.6%; median diff -4.0 pp (-37.7 to -1.5); VR lower/equal/higher 152/0/28; p 1.2e-15, Holm 6.4e-14; r -0.6879 | n 180: testmon median 17.8% / mean 66.8%; ValueRTS 6.8% / 32.6%; median diff -4.0 pp (-37.7 to -1.5); VR lower/equal/higher 152/0/28; p 1.2e-15, Holm 6.4e-14; r -0.6879 |

## 7. Item 7: a test absent from testmon's database (TESTMON_ABSENT_TESTS.md), the short-recording table old beside new

Groups as in TESTMON_ABSENT_TESTS.md (short = the 174 recordings short before the re-recordings). Selected share = testmon selected / universe; complete = testmon `missed_visible` empty (original: `missed`).

| Group | n | selected share mean / median, old → new | time share mean / median, old → new | complete visible (original), old → new |
|---|---|---|---|---|
| All other | 1158 | 0.211 / 0.072 → 0.211 / 0.072 | 0.317 / 0.101 → 0.317 / 0.101 | 1095/1158 (1071/1158) → 1095/1158 (1071/1158) |
| All short | 222 | 0.586 / 0.794 → 0.354 / 0.231 | 0.658 / 0.803 → 0.454 / 0.323 | 212/222 (210/222) → 207/222 (206/222) |
| B1 dask, other | 48 | 0.343 / 0.093 → 0.343 / 0.093 | 0.401 / 0.105 → 0.401 / 0.105 | 48/48 (48/48) → 48/48 (48/48) |
| B1 dask, short | 2 | 0.998 / 0.998 → 0.998 / 0.998 | 1.000 / 1.000 → 1.000 / 1.000 | 2/2 (2/2) → 2/2 (2/2) |
| B1 datasette, short | 52 | 0.943 / 0.926 → 0.370 / 0.244 | 0.936 / 0.937 → 0.482 / 0.455 | 52/52 (51/52) → 51/52 (50/52) |
| B1 other projects | 456 | 0.256 / 0.065 → 0.256 / 0.065 | 0.334 / 0.122 → 0.334 / 0.122 | 448/456 (441/456) → 448/456 (441/456) |
| B1 sphinx | 50 | 0.237 / 0.112 → 0.237 / 0.112 | 0.358 / 0.191 → 0.358 / 0.191 | 46/50 (43/50) → 46/50 (43/50) |
| B1b other projects | 77 | 0.204 / 0.043 → 0.204 / 0.043 | 0.325 / 0.102 → 0.325 / 0.102 | 75/77 (74/77) → 75/77 (74/77) |
| B1b pylint, other | 20 | 0.347 / 0.420 → 0.347 / 0.420 | 0.509 / 0.714 → 0.509 / 0.714 | 19/20 (14/20) → 19/20 (14/20) |
| B1b pylint-4339, short | 1 | 0.122 / 0.122 → 0.092 / 0.092 | 0.176 / 0.176 → 0.173 / 0.173 | 1/1 (1/1) → 1/1 (1/1) |
| B1b sphinx, short | 85 | 0.480 / 0.363 → 0.342 / 0.193 | 0.577 / 0.483 → 0.439 / 0.325 | 85/85 (85/85) → 85/85 (85/85) |
| B3 other projects | 207 | 0.169 / 0.042 → 0.169 / 0.042 | 0.296 / 0.043 → 0.296 / 0.043 | 159/207 (153/207) → 159/207 (153/207) |
| B3 sphinx, short | 82 | 0.466 / 0.401 → 0.344 / 0.245 | 0.563 / 0.460 → 0.443 / 0.316 | 72/82 (71/82) → 68/82 (68/82) |
| held-out | 300 | 0.137 / 0.054 → 0.137 / 0.054 | 0.270 / 0.038 → 0.270 / 0.038 | 300/300 (298/300) → 300/300 (298/300) |

## 8. The new recordings against the plain run (cases.jsonl `database_check.short_pct`)

- B1 datasette: 52 recordings, largest short 0.0%; over 1%: none
- B1b sphinx-doc__sphinx: 85 recordings, largest short 0.609%; over 1%: none
- B1b pylint-dev__pylint: 1 recordings, largest short 3.938%; over 1%: pylint-dev__pylint-4339 3.938% (ignored file ['tests/lint/unittest_lint.py'])
- B3 sphinx-doc__sphinx: 86 recordings, largest short 0.597%; over 1%: none
