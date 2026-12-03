# B1b redo: the redo map's tests against the original map's

Written 2026-12-03 05:21Z by `research/v2/redo_parity.py` (read-only). The ValueRTS-only redo on v2.5.1 records a new map at each instance's fixed commit; here its set of tests is compared with the original B1b map's. The recorder changes from the original maps' Proviso to v2.5.1 (covplugin.py: multiprocessing workers recorded, shared workers) change what a test's record holds, not which tests are recorded (record.py, forkrec.py unchanged), so no difference in the set of tests is explained by the version: every instance with one is listed.

**207 of 270 instances compared** (the rest are still to do): 166 with the same test ids; 41 with the same tests whose ids differ only by the tree's absolute path (parametrized tests that put a path under the tree in their id: pylint's `test_regr.py::test_crash[...]`, `test_main.py::test_project_root_in_sys_path[...]`, flask's `test_cli.py::test_prepare_import[...]`; the original recorded in `trees/w<i>`, the redo in `trees/vo-<tag>`); 0 that differ otherwise.

The tree's path in a test id also matters to the scores: the universe is the plain run's test ids (recorded in the original worker tree), so in the redo these tests are universe tests its map lacks, which count as selected by ValueRTS (the rule for universe tests a map lacks).

| Repository | Version | Same ids | Same but the tree's path | Differ | To do |
|---|---|---|---|---|---|
| mwaskom__seaborn | 0.12 | 16 | 0 | 0 | 0 |
| mwaskom__seaborn | 0.13 | 5 | 0 | 0 | 0 |
| pallets__flask | 2.0 | 3 | 1 | 0 | 0 |
| pallets__flask | 2.2 | 2 | 0 | 0 | 0 |
| pallets__flask | 2.3 | 4 | 0 | 0 | 0 |
| pydata__xarray | 0.12 | 63 | 0 | 0 | 0 |
| pydata__xarray | 0.18 | 4 | 0 | 0 | 0 |
| pydata__xarray | 0.19 | 3 | 0 | 0 | 0 |
| pydata__xarray | 2022.03 | 8 | 0 | 0 | 0 |
| pydata__xarray | 2022.06 | 18 | 0 | 0 | 0 |
| pydata__xarray | 2022.09 | 11 | 0 | 0 | 0 |
| pylint-dev__pylint | 2.10 | 0 | 5 | 0 | 0 |
| pylint-dev__pylint | 2.11 | 0 | 4 | 0 | 0 |
| pylint-dev__pylint | 2.13 | 0 | 8 | 0 | 0 |
| pylint-dev__pylint | 2.14 | 0 | 11 | 0 | 0 |
| pylint-dev__pylint | 2.8 | 0 | 6 | 0 | 0 |
| pylint-dev__pylint | 2.9 | 0 | 4 | 0 | 0 |
| pylint-dev__pylint | 3.0 | 0 | 2 | 0 | 0 |
| pytest-dev__pytest | 7.4 | 1 | 0 | 0 | 0 |
| pytest-dev__pytest | 8.0 | 0 | 0 | 0 | 6 |
| sphinx-doc__sphinx | 3.5 | 0 | 0 | 0 | 18 |
| sphinx-doc__sphinx | 4.0 | 0 | 0 | 0 | 5 |
| sphinx-doc__sphinx | 4.2 | 0 | 0 | 0 | 3 |
| sphinx-doc__sphinx | 4.3 | 0 | 0 | 0 | 12 |
| sphinx-doc__sphinx | 4.4 | 2 | 0 | 0 | 5 |
| sphinx-doc__sphinx | 5.0 | 15 | 0 | 0 | 1 |
| sphinx-doc__sphinx | 5.1 | 5 | 0 | 0 | 0 |
| sphinx-doc__sphinx | 5.2 | 4 | 0 | 0 | 0 |
| sphinx-doc__sphinx | 5.3 | 1 | 0 | 0 | 0 |
| sphinx-doc__sphinx | 6.2 | 0 | 0 | 0 | 3 |
| sphinx-doc__sphinx | 7.1 | 0 | 0 | 0 | 5 |
| sphinx-doc__sphinx | 7.2 | 1 | 0 | 0 | 5 |

## Which instances are compared, and why not all (2026-12-03)

The B1b sample has 437 instances (`sample_list.txt`). The comparison takes the 270 with a stored row of status ok and tool results in scenario R (`_rows`); the others have no map of R to redo:

| Left out of the comparison | Repository | Instances |
|---|---|---|
| no stored row | sympy | 85 |
| ok, but scenario R has no tool results (timeout) | pydata | 1 |
| stored row error | pylint-dev | 4 |
| stored row error | pytest-dev | 1 |
| stored row skip | pydata | 1 |
| stored row skip | pytest-dev | 43 |
| stored row skip | sphinx-doc | 32 |

Of the 270, an instance counts as compared once its redo map (`valuerts-v2.5.1/covmap.json`) exists: 207. The 63 without one:

| Instance | Repository | Version | State |
|---|---|---|---|
| pytest-dev__pytest-11143 | pytest-dev__pytest | 8.0 | deferred: one of the 7 pytest instances rerun on 2026-12-03; their redo needed more than the side lane's 2 GB beside B1 sqlalchemy (oom-kill) and runs after it |
| pytest-dev__pytest-11148 | pytest-dev__pytest | 8.0 | deferred: one of the 7 pytest instances rerun on 2026-12-03; their redo needed more than the side lane's 2 GB beside B1 sqlalchemy (oom-kill) and runs after it |
| pytest-dev__pytest-11160 | pytest-dev__pytest | 8.0 | deferred: one of the 7 pytest instances rerun on 2026-12-03; their redo needed more than the side lane's 2 GB beside B1 sqlalchemy (oom-kill) and runs after it |
| pytest-dev__pytest-11178 | pytest-dev__pytest | 8.0 | deferred: one of the 7 pytest instances rerun on 2026-12-03; their redo needed more than the side lane's 2 GB beside B1 sqlalchemy (oom-kill) and runs after it |
| pytest-dev__pytest-11217 | pytest-dev__pytest | 8.0 | deferred: one of the 7 pytest instances rerun on 2026-12-03; their redo needed more than the side lane's 2 GB beside B1 sqlalchemy (oom-kill) and runs after it |
| pytest-dev__pytest-8428 | pytest-dev__pytest | 8.0 | deferred: one of the 7 pytest instances rerun on 2026-12-03; their redo needed more than the side lane's 2 GB beside B1 sqlalchemy (oom-kill) and runs after it |
| sphinx-doc__sphinx-11109 | sphinx-doc__sphinx | 6.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11192 | sphinx-doc__sphinx | 6.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11266 | sphinx-doc__sphinx | 6.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11311 | sphinx-doc__sphinx | 7.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11312 | sphinx-doc__sphinx | 7.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11316 | sphinx-doc__sphinx | 7.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11445 | sphinx-doc__sphinx | 7.1 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11489 | sphinx-doc__sphinx | 7.1 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11502 | sphinx-doc__sphinx | 7.1 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11503 | sphinx-doc__sphinx | 7.1 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11510 | sphinx-doc__sphinx | 7.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11544 | sphinx-doc__sphinx | 7.1 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-11550 | sphinx-doc__sphinx | 7.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-7961 | sphinx-doc__sphinx | 4.0 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8284 | sphinx-doc__sphinx | 4.0 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8509 | sphinx-doc__sphinx | 4.0 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8593 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8595 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8599 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8620 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8621 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8627 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8633 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8638 | sphinx-doc__sphinx | 4.0 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8658 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8674 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8679 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8684 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8697 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8707 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8713 | sphinx-doc__sphinx | 4.0 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8719 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8721 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8729 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8731 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-8801 | sphinx-doc__sphinx | 3.5 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9459 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9547 | sphinx-doc__sphinx | 4.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9591 | sphinx-doc__sphinx | 4.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9602 | sphinx-doc__sphinx | 4.2 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9654 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9658 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9665 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9673 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9698 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9711 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9797 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9798 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9799 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9828 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9829 | sphinx-doc__sphinx | 4.3 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9902 | sphinx-doc__sphinx | 4.4 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9931 | sphinx-doc__sphinx | 4.4 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9982 | sphinx-doc__sphinx | 4.4 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9987 | sphinx-doc__sphinx | 4.4 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9997 | sphinx-doc__sphinx | 4.4 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |
| sphinx-doc__sphinx-9999 | sphinx-doc__sphinx | 5.0 | not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy |

Ids renamed by the tree's path, per instance: pallets__flask-4045 10, pylint-dev__pylint-4175 9, pylint-dev__pylint-4330 9, pylint-dev__pylint-4339 9, pylint-dev__pylint-4398 9, pylint-dev__pylint-4421 9, pylint-dev__pylint-4492 9, pylint-dev__pylint-4516 9, pylint-dev__pylint-4551 9, pylint-dev__pylint-4604 9, pylint-dev__pylint-4661 9, pylint-dev__pylint-4669 9, pylint-dev__pylint-4703 9, pylint-dev__pylint-4812 9, pylint-dev__pylint-4858 9, pylint-dev__pylint-4970 8, pylint-dev__pylint-5136 4, pylint-dev__pylint-5175 6, pylint-dev__pylint-5201 6, pylint-dev__pylint-5231 2, pylint-dev__pylint-5446 2, pylint-dev__pylint-5595 2, pylint-dev__pylint-5613 2, pylint-dev__pylint-5730 2, pylint-dev__pylint-5743 2, pylint-dev__pylint-5839 2, pylint-dev__pylint-5859 2, pylint-dev__pylint-5951 2, pylint-dev__pylint-6059 2, pylint-dev__pylint-6196 2, pylint-dev__pylint-6357 2, pylint-dev__pylint-6358 2, pylint-dev__pylint-6386 2, pylint-dev__pylint-6412 2, pylint-dev__pylint-6506 2, pylint-dev__pylint-6517 2, pylint-dev__pylint-6526 2, pylint-dev__pylint-6528 2, pylint-dev__pylint-6556 2, pylint-dev__pylint-8898 11, pylint-dev__pylint-8929 11

## Re-scored with the tree path renamed (2026-12-03)

The instances whose map ids differ only by the tree's path, re-scored from their recorded redo map with every test id (the map's, the reference sets', testmon's) renamed to the plain run's tree before the cut to the universe (`valuerts_only._retree`); the old rows are in `results/b1b/superseded.jsonl`.

| Instance | ValueRTS selected, old | new | testmon selected, old | new | testmon status, old | new |
|---|---|---|---|---|---|---|
| pallets__flask-4045 | 12 | 2 | 1 | 1 | re-scored | not re-scored: reproduction mismatch {'selected': [1, 11], ' |
| pylint-dev__pylint-4175 | 63 | 54 | 1328 | 1328 | not re-scored: reproduction mismatch {'selected': [1328, 131 | re-scored |
| pylint-dev__pylint-4330 | 1167 | 1167 | 1167 | 1167 | not re-scored: reproduction mismatch {'selected': [1167, 115 | re-scored |
| pylint-dev__pylint-4339 | 1191 | 1191 | 1191 | 1191 | not re-scored: reproduction mismatch {'selected': [1191, 118 | re-scored |
| pylint-dev__pylint-4398 | 1219 | 1219 | 1219 | 1219 | not re-scored: reproduction mismatch {'selected': [1219, 121 | re-scored |
| pylint-dev__pylint-4421 | 1207 | 1207 | 1196 | 1196 | not re-scored: reproduction mismatch {'selected': [1196, 118 | re-scored |
| pylint-dev__pylint-4492 | 1241 | 1241 | 1241 | 1241 | not re-scored: reproduction mismatch {'selected': [1241, 123 | re-scored |
| pylint-dev__pylint-4516 | 1243 | 1243 | 1239 | 1239 | not re-scored: reproduction mismatch {'selected': [1239, 123 | re-scored |
| pylint-dev__pylint-4551 | 1281 | 1281 | 1246 | 1246 | not re-scored: reproduction mismatch {'selected': [1246, 123 | re-scored |
| pylint-dev__pylint-4604 | 1285 | 1285 | 1264 | 1264 | not re-scored: reproduction mismatch {'selected': [1264, 125 | re-scored |
| pylint-dev__pylint-4661 | 1308 | 1308 | 1308 | 1308 | not re-scored: reproduction mismatch {'selected': [1308, 129 | re-scored |
| pylint-dev__pylint-4669 | 479 | 477 | 1290 | 1290 | not re-scored: reproduction mismatch {'selected': [1290, 128 | re-scored |
| pylint-dev__pylint-4703 | 187 | 181 | 1311 | 1311 | not re-scored: reproduction mismatch {'selected': [1311, 130 | re-scored |
| pylint-dev__pylint-4812 | 239 | 231 | 1349 | 1349 | not re-scored: reproduction mismatch {'selected': [1349, 134 | re-scored |
| pylint-dev__pylint-4858 | 1376 | 1376 | 1376 | 1376 | not re-scored: reproduction mismatch {'selected': [1376, 136 | re-scored |
| pylint-dev__pylint-4970 | 25 | 17 | 1206 | 1206 | not re-scored: reproduction mismatch {'selected': [1206, 119 | re-scored |
| pylint-dev__pylint-5136 | 1214 | 1214 | 1214 | 1214 | not re-scored: reproduction mismatch {'selected': [1214, 121 | re-scored |
| pylint-dev__pylint-5175 | 1226 | 1226 | 1226 | 1226 | not re-scored: reproduction mismatch {'selected': [1226, 122 | re-scored |
| pylint-dev__pylint-5201 | 1229 | 1229 | 1229 | 1229 | not re-scored: reproduction mismatch {'selected': [1229, 122 | re-scored |
| pylint-dev__pylint-5231 | 1248 | 1248 | 1248 | 1248 | not re-scored: reproduction mismatch {'selected': [1248, 124 | re-scored |
| pylint-dev__pylint-5446 | 631 | 629 | 626 | 626 | re-scored | re-scored |
| pylint-dev__pylint-5595 | 1011 | 1011 | 672 | 672 | re-scored | re-scored |
| pylint-dev__pylint-5613 | 1012 | 1012 | 0 | 0 | re-scored | re-scored |
| pylint-dev__pylint-5730 | 1295 | 1295 | 1 | 1 | re-scored | re-scored |
| pylint-dev__pylint-5743 | 665 | 663 | 731 | 731 | re-scored | re-scored |
| pylint-dev__pylint-5839 | 1289 | 1289 | 672 | 672 | re-scored | re-scored |
| pylint-dev__pylint-5859 | 629 | 627 | 622 | 622 | re-scored | re-scored |
| pylint-dev__pylint-5951 | 1302 | 1302 | 58 | 58 | re-scored | not re-scored: reproduction mismatch {'selected': [58, 60]} |
| pylint-dev__pylint-6059 | 1333 | 1333 | 994 | 994 | re-scored | re-scored |
| pylint-dev__pylint-6196 | 1379 | 1379 | 740 | 740 | re-scored | not re-scored: reproduction mismatch {'selected': [740, 742] |
| pylint-dev__pylint-6357 | 1383 | 1383 | 733 | 733 | re-scored | re-scored |
| pylint-dev__pylint-6358 | 1383 | 1383 | 733 | 733 | re-scored | re-scored |
| pylint-dev__pylint-6386 | 1386 | 1386 | 1028 | 1028 | re-scored | not re-scored: reproduction mismatch {'selected': [1028, 103 |
| pylint-dev__pylint-6412 | 1391 | 1391 | 1024 | 1024 | re-scored | re-scored |
| pylint-dev__pylint-6506 | 668 | 666 | 661 | 661 | re-scored | re-scored |
| pylint-dev__pylint-6517 | 11 | 9 | 4 | 4 | re-scored | re-scored |
| pylint-dev__pylint-6526 | 69 | 67 | 63 | 63 | re-scored | re-scored |
| pylint-dev__pylint-6528 | 1418 | 1418 | 1074 | 1074 | not re-scored: reproduction mismatch {'selected': [1074, 107 | re-scored |
| pylint-dev__pylint-6556 | 709 | 707 | 1024 | 1024 | re-scored | re-scored |
| pylint-dev__pylint-8898 | 1165 | 1163 | 1473 | 1473 | not re-scored: reproduction mismatch {'selected': [1473, 146 | not re-scored: reproduction mismatch {'selected': [1473, 147 |
| pylint-dev__pylint-8929 | 1463 | 1461 | 1305 | 1305 | not re-scored: reproduction mismatch {'selected': [1305, 129 | re-scored |

## Other tools' saved selections: test ids naming another tree (2026-12-03)

Every saved selection file (`<pair>/<scenario>_selections.json`, B1 and the redo's; the original B1b run kept none) against the tree its plain run named in its test ids. A test id from another tree never matches the universe, so the tool counts as not selecting it. NameRTS and EkstaP select test files (no tree path); TDAD selects node-id bases (no parameters).

| Group | Tool | Selection files checked | With ids from another tree |
|---|---|---|---|
| B1 | ekstap | 402 | 0 |
| B1 | namerts | 400 | 0 |
| B1 | proviso | 372 | 0 |
| B1 | tdad | 248 | 0 |
| B1 | testmon | 402 | 0 |
| B1 | testmon_always_added | 402 | 0 |
| B1 | traditional | 125 | 0 |
| B1 redo | ekstap | 1380 | 0 |
| B1 redo | namerts | 1380 | 0 |
| B1 redo | proviso | 1238 | 44 |
| B1 redo | tdad | 1376 | 0 |
| B1 redo | testmon | 1380 | 186 |
| B1 redo | testmon_always_added | 1380 | 0 |
| B1 redo | traditional | 402 | 12 |
| B1b | ekstap | 70 | 0 |
| B1b | namerts | 63 | 0 |
| B1b | proviso | 62 | 0 |
| B1b | tdad | 70 | 0 |
| B1b | testmon | 69 | 0 |
| B1b | testmon_always_added | 69 | 0 |
| B1b | traditional | 26 | 0 |
| B1b redo | proviso | 190 | 0 |
| B1b redo | tdad | 207 | 0 |
| B1b redo | testmon | 205 | 26 |
| B1b redo | testmon_always_added | 205 | 0 |
| B1b redo | traditional | 100 | 0 |

Files with ids from another tree:

- B1b redo testmon: `b1b-pallets__flask/b1b/pallets__flask-4045/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 5, 'vo-v2.5.1-test': 4, 'vo-v2.5.1-test.a.b': 1} (plain run's tree: ['w2', 'w2-test', 'w2-test.a.b'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4175/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w2'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4330/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w0'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4339/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w0'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4398/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w0'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4421/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w0'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4492/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w0'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4516/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w0'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4551/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w1'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4604/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w1'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4661/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w2'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4669/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w1'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4703/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w1'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4812/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w2'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4858/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['w2'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4970/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 8} (plain run's tree: ['w2'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-5136/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 4} (plain run's tree: ['w0'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-5175/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 6} (plain run's tree: ['w0'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-5201/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 6} (plain run's tree: ['w0'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-5231/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 2} (plain run's tree: ['w0'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-5951/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 2} (plain run's tree: ['w1'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-6196/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 2} (plain run's tree: ['w2'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-6386/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 2} (plain run's tree: ['w2'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-6528/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 2} (plain run's tree: ['w2'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-8898/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 11} (plain run's tree: ['w2'])
- B1b redo testmon: `b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-8929/valuerts-v2.5.1/R_selections.json`: {'vo-v2.5.1': 8} (plain run's tree: ['w2'])
- B1 redo testmon: `pylint/b1/0a1044b1d06c/valuerts-v2.5.1/F_selections.json`: {'vo-v2.5.1': 1} (plain run's tree: ['b1-w0'])
- B1 redo testmon: `pylint/b1/0a1044b1d06c/valuerts-v2.5.1/S_selections.json`: {'vo-v2.5.1': 1} (plain run's tree: ['b1-w0'])
- B1 redo testmon: `pylint/b1/0a1044b1d06c/valuerts-v2.5/F_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w0'])
- B1 redo testmon: `pylint/b1/0a1044b1d06c/valuerts-v2.5/S_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w0'])
- B1 redo testmon: `pylint/b1/0e406c1fa7a9/valuerts-v2.5.1/F_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['b1-w1'])
- B1 redo testmon: `pylint/b1/0e406c1fa7a9/valuerts-v2.5.1/S_selections.json`: {'vo-v2.5.1': 9} (plain run's tree: ['b1-w1'])
- B1 redo testmon: `pylint/b1/0e406c1fa7a9/valuerts-v2.5/F_selections.json`: {'vo-v2.5': 9} (plain run's tree: ['b1-w1'])
- B1 redo testmon: `pylint/b1/0e406c1fa7a9/valuerts-v2.5/S_selections.json`: {'vo-v2.5': 9} (plain run's tree: ['b1-w1'])
- B1 redo proviso: `pylint/b1/1812899d04b5/valuerts-v2.5.1/F_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w1'])
- B1 redo testmon: `pylint/b1/1812899d04b5/valuerts-v2.5.1/F_selections.json`: {'vo-v2.5.1': 1} (plain run's tree: ['b1-w1'])
- B1 redo testmon: `pylint/b1/1812899d04b5/valuerts-v2.5.1/S_selections.json`: {'vo-v2.5.1': 1} (plain run's tree: ['b1-w1'])
- B1 redo proviso: `pylint/b1/1812899d04b5/valuerts-v2.5/F_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w1'])
- B1 redo testmon: `pylint/b1/1812899d04b5/valuerts-v2.5/F_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w1'])
- B1 redo testmon: `pylint/b1/1812899d04b5/valuerts-v2.5/S_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w1'])
- B1 redo proviso: `pylint/b1/1e0844804b87/valuerts-v2.5.1/F_selections.json`: {'vo-v2.5': 9} (plain run's tree: ['b1-w0'])
- B1 redo testmon: `pylint/b1/1e0844804b87/valuerts-v2.5.1/F_selections.json`: {'vo-v2.5.1': 3} (plain run's tree: ['b1-w0'])
- B1 redo proviso: `pylint/b1/1e0844804b87/valuerts-v2.5.1/S_selections.json`: {'vo-v2.5': 9} (plain run's tree: ['b1-w0'])
- B1 redo testmon: `pylint/b1/1e0844804b87/valuerts-v2.5.1/S_selections.json`: {'vo-v2.5.1': 3} (plain run's tree: ['b1-w0'])
- B1 redo proviso: `pylint/b1/1e0844804b87/valuerts-v2.5/F_selections.json`: {'vo-v2.5': 9} (plain run's tree: ['b1-w0'])
- B1 redo testmon: `pylint/b1/1e0844804b87/valuerts-v2.5/F_selections.json`: {'vo-v2.5': 3} (plain run's tree: ['b1-w0'])
- B1 redo proviso: `pylint/b1/1e0844804b87/valuerts-v2.5/S_selections.json`: {'vo-v2.5': 9} (plain run's tree: ['b1-w0'])
- B1 redo testmon: `pylint/b1/1e0844804b87/valuerts-v2.5/S_selections.json`: {'vo-v2.5': 3} (plain run's tree: ['b1-w0'])
- B1 redo traditional: `pylint/b1/21cf77eb4e4c/valuerts-v2.5.1/F_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w2'])
- B1 redo testmon: `pylint/b1/21cf77eb4e4c/valuerts-v2.5.1/F_selections.json`: {'vo-v2.5.1': 1} (plain run's tree: ['b1-w2'])
- B1 redo traditional: `pylint/b1/21cf77eb4e4c/valuerts-v2.5.1/S_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w2'])
- B1 redo testmon: `pylint/b1/21cf77eb4e4c/valuerts-v2.5.1/S_selections.json`: {'vo-v2.5.1': 1} (plain run's tree: ['b1-w2'])
- B1 redo traditional: `pylint/b1/21cf77eb4e4c/valuerts-v2.5/F_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w2'])
- B1 redo testmon: `pylint/b1/21cf77eb4e4c/valuerts-v2.5/F_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w2'])
- B1 redo traditional: `pylint/b1/21cf77eb4e4c/valuerts-v2.5/S_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w2'])
- B1 redo testmon: `pylint/b1/21cf77eb4e4c/valuerts-v2.5/S_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w2'])
- B1 redo testmon: `pylint/b1/25a0f9e03dac/valuerts-v2.5.1/F_selections.json`: {'vo-v2.5.1': 1} (plain run's tree: ['b1-w1'])
- B1 redo testmon: `pylint/b1/25a0f9e03dac/valuerts-v2.5.1/S_selections.json`: {'vo-v2.5.1': 1} (plain run's tree: ['b1-w1'])
- B1 redo testmon: `pylint/b1/25a0f9e03dac/valuerts-v2.5/F_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w1'])
- B1 redo testmon: `pylint/b1/25a0f9e03dac/valuerts-v2.5/S_selections.json`: {'vo-v2.5': 1} (plain run's tree: ['b1-w1'])

## pallets__flask-4045: testmon 11 in the re-score, 1 in the stored row (2026-12-03)

testmon's saved data for this instance (`testmondata`) was recorded in the original worker tree, `trees/w2`: of its
467 test records, 10 carry that tree's path in their id (`tests/test_cli.py::test_prepare_import[...]`). The redo runs
testmon's selection in its own tree, `trees/vo-v2.5.1`, where those 10 tests are collected under ids that name
`vo-v2.5.1`. testmon has no record of those ids, so it treats them as new tests and selects them; its raw selection
has exactly 10 ids that are not in its database, and they are those 10. With the ids renamed to the plain run's tree,
they enter the universe: 1 + 10 = 11 within the stored row's universe.

In the original run testmon ran in `trees/w2`, where the 10 ids matched its records, and selected 1 test: **the stored
row's 1 is what testmon selected in the original run**. The 11 is an artefact of running testmon's selection in a tree
at another path (unknown ids look new to it), not a selection testmon made. The redo's reproduction check (the redo's
selection, cut to the stored universe, must give the stored numbers) fails on it (selected 1 against 11, files 1
against 2), so the stored numbers are kept, as for every tool whose saved data cannot be reproduced. The reason is
clear, so the row is not marked "testmon not reproducible".

## Tree preparation: what b1b.py does that the redo does not (2026-12-03)

The redo builds each instance's fixed commit F in a tree of its own (`trees/vo-<tag>`) without installing
(`rescore_v232._fetch_commit`, else `_fixed_commit`), checks that F is the commit the original map was recorded at,
and records a new map. Step by step against `b1b.fixed_tree` and `b1b.run_instance`:

| # | b1b.py step | The redo | Matters? |
|---|---|---|---|
| 1 | Worker tree (`trees/w<i>`), base commit, `git clean -fdx -e .dc-engine`, test patch and reference fix applied, committed with the base commit's dates: F | F fetched from the worker trees' objects (or rebuilt the same way), `git clean -fdx -e .dc-engine` | No: the redo stops unless its F is the original map's F (same hash, so the same tracked files); ignored and untracked files are cleaned in both |
| 2 | `uv pip install --no-deps -e <tree>` into the shared environment | Not installed; the tree is first on PYTHONPATH (`pipeline.env`), as b1b.py itself does for xarray 0.12 (63 instances, old build script, never installed) | See 3-5 |
| 3 | The install writes files into the tree: pytest's `src/_pytest/_version.py` (setuptools_scm `write_to`); `_pytest/terminal.py` imports it | Missing: pytest did not import and the map recorded no tests (pytest-dev__pytest-11125, 2026-12-02) | **Yes. Fixed** (`valuerts_only._b1b_install_files`): the file as the install wrote it, with the original install's version string (from the editable wheel uv built for it, in uv's cache; one per instance, e.g. 7.4.0.dev149+g8e6bd9b02 for 11125) |
| 4 | The install writes `Sphinx.egg-info/` into the tree for sphinx versions built with setup.py (seen in a 4.2 tree); no other repository's tree held install files (seaborn, flask, xarray, pylint, sphinx 5.2 on: checked in the worker trees) | Missing | No for the map's tests: it holds package metadata (version with a date tag, console scripts, the `distutils.commands` entry `build_sphinx`), which the redo takes from the environment's installed metadata of the same version group; sphinx's own version is a constant in `sphinx/__init__.py`. Shown by the comparison below (sphinx rows) |
| 5 | The environment's installed metadata is this instance's own (version string, entry points) | The environment's metadata is the last instance installed into it (same environment, same version group) | No for the map's tests (collection does not read it). A package that reads its own version from metadata (xarray from 0.18) sees a version of the same release series; shown by the comparison below |
| 6 | Test folder: `<package>/tests` when no configured target exists (seaborn) | Same (`valuerts_only._b1b_targets`, since 2026-12-02) | No |
| 7 | Not installed (old build script): the package must import from the tree and the FAIL_TO_PASS tests collect, else skipped | Not checked again | No: only instances that passed are stored rows; a failure would show as a map without tests |
| 8 | `.dc-engine` kept between instances in a worker tree (`-e .dc-engine`) | Removed before recording | No for the map's tests (it holds Proviso's own state, not the recording) |
| 9 | Recorded in `trees/w<i>` (the plain run's test ids too) | Recorded in `trees/vo-<tag>` | **Yes, for parametrized tests that put a path under the tree in their id** (pylint, one flask instance; see the counts above): their ids in the redo map differ from the plain run's, so they count as universe tests the map lacks (selected). Not yet fixed: the fix is to rename those ids to the original tree's path before scoring and re-score the instances concerned from their recorded redo maps (no re-recording); it supersedes rows already written, so it waits for a decision |

One more finding, from step 3, about the **original** B1b rows (reported, not changed): `b1.to_parent`'s
`git clean -fdx` (run before scenario R, which reverses the reference fix) also removes `_version.py`, so in the
original run pytest no longer imported in scenario R: all 7 stored pytest rows (11125 on 7.4; 8428, 11143, 11148, 11160,
11178, 11217 on 8.0) have R with 0 outcomes in 0.1-0.3 s, so every tool trivially misses nothing there. The redo keeps
that behaviour on purpose (the file lives until the same clean), so its rows match the original's; the 7 pytest
instances are held out of the redo until it is decided whether both B1b and the redo should keep the file through R.

