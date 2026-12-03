# Test ids that name another tree

Written 2026-12-03 05:18Z by `research/v2/tree_path_ids.py` (read-only). Parametrized tests that take a path under the tree put that absolute path in their id (pylint's `test_crash[...]` and `test_project_root_in_sys_path[...]`, flask's `test_prepare_import[...]`). A map or a tool's selection made in another tree than the plain run's names that tree, so those ids never match the universe: a map lacking them counts them as selected by ValueRTS, a selection lacking them counts them as not selected. Per project, every map (`covmap.json`, the original's and each redo's) and every saved selection (`<scenario>_selections.json`; the original B1b run kept none), against the trees the plain run's ids name.

| Run | Project | Original run: maps / selections with other-tree ids | Redo runs: maps / selections with other-tree ids (per tag) |
|---|---|---|---|
| B1 | dask | **0** (ekstap 0/98, map 0/49, namerts 0/96, proviso 0/80, tdad 0/98, testmon 0/98, testmon_always_added 0/98, traditional 0/42) | **0** (no redo) |
| B1 | datasette | **0** (map 0/52) | **0** (valuerts-v2.5: ekstap 0/104, map 0/52, namerts 0/104, proviso 0/96, tdad 0/104, testmon 0/104, testmon_always_added 0/104, traditional 0/36; valuerts-v2.5.1: ekstap 0/104, map 0/27, namerts 0/104, proviso 0/94, tdad 0/104, testmon 0/104, testmon_always_added 0/104, traditional 0/36) |
| B1 | loguru | **0** (map 0/50) | **0** (valuerts-v2.5: ekstap 0/100, map 0/50, namerts 0/100, proviso 0/82, tdad 0/100, testmon 0/100, testmon_always_added 0/100, traditional 0/26; valuerts-v2.5.1: ekstap 0/100, namerts 0/100, proviso 0/82, tdad 0/100, testmon 0/100, testmon_always_added 0/100, traditional 0/26) |
| B1 | pvlib | **50** (map 50/50) | **50** (valuerts-v2.5: ekstap 0/100, map 50/50 (50 ids), namerts 0/100, proviso 0/96, tdad 0/100, testmon 0/100, testmon_always_added 0/100, traditional 0/38; valuerts-v2.5.1: ekstap 0/100, namerts 0/100, proviso 0/96, tdad 0/100, testmon 0/100, testmon_always_added 0/100, traditional 0/38) |
| B1 | pygments | **0** (map 0/52) | **0** (valuerts-check-plainu-stored: ekstap 0/2, namerts 0/2, proviso 0/2, tdad 0/2, testmon 0/2, testmon_always_added 0/2; valuerts-v2.5: ekstap 0/104, map 0/52, namerts 0/104, proviso 0/99, tdad 0/104, testmon 0/104, testmon_always_added 0/104, traditional 0/12; valuerts-v2.5.1: ekstap 0/104, namerts 0/104, proviso 0/99, tdad 0/104, testmon 0/104, testmon_always_added 0/104, traditional 0/12) |
| B1 | pylint | **0** (map 0/50) | **292** (valuerts-v2.5: ekstap 0/86, map 43/43 (1634 ids), namerts 0/86, proviso 22/78 (82 ids), tdad 0/86, testmon 86/86 (374 ids), testmon_always_added 0/86, traditional 6/44 (34 ids); valuerts-v2.5.1: ekstap 0/100, map 7/7 (266 ids), namerts 0/100, proviso 22/90 (82 ids), tdad 0/100, testmon 100/100 (500 ids), testmon_always_added 0/100, traditional 6/46 (34 ids)) |
| B1 | seaborn | **49** (ekstap 0/100, map 49/50, namerts 0/100, proviso 0/94, tdad 0/100, testmon 0/100, testmon_always_added 0/100, traditional 0/44) | **49** (valuerts-v2.5.1: ekstap 0/100, map 49/50 (49 ids), namerts 0/100, proviso 0/94, tdad 0/100, testmon 0/100, testmon_always_added 0/100, traditional 0/44) |
| B1 | sphinx | **0** (ekstap 0/100, map 0/50, namerts 0/100, proviso 0/94, tdad 0/46, testmon 0/100, testmon_always_added 0/100, traditional 0/10) | **0** (valuerts-v2.5.1-rerec: ekstap 0/56, map 0/28, namerts 0/56, proviso 0/50, tdad 0/56, testmon 0/56, testmon_always_added 0/56, traditional 0/6) |
| B1 | sqlalchemy | **0** (ekstap 0/2, map 0/2, namerts 0/2, proviso 0/2, tdad 0/2, testmon 0/2, testmon_always_added 0/2, traditional 0/2) | **0** (no redo) |
| B1 | sqlglot | **0** (map 0/52) | **0** (valuerts-v2.3.2: ekstap 0/4, map 0/2, namerts 0/4, proviso 0/4, tdad 0/4, testmon 0/4, testmon_always_added 0/4, traditional 0/2; valuerts-v2.3.2-plainu: ekstap 0/4, namerts 0/4, proviso 0/4, tdad 0/4, testmon 0/4, testmon_always_added 0/4, traditional 0/2; valuerts-v2.5: ekstap 0/104, map 0/52, namerts 0/104, proviso 0/84, tdad 0/104, testmon 0/104, testmon_always_added 0/104, traditional 0/16; valuerts-v2.5.1: ekstap 0/104, namerts 0/104, proviso 0/84, tdad 0/104, testmon 0/104, testmon_always_added 0/104, traditional 0/16) |
| B1 | sympy | **0** (ekstap 0/100, map 0/50, namerts 0/100, proviso 0/100, testmon 0/100, testmon_always_added 0/100, traditional 0/26) | **0** (valuerts-v2.3.2-rerec: ekstap 0/4, map 0/2, namerts 0/4, proviso 0/4, testmon 0/4, testmon_always_added 0/4, traditional 0/2) |
| B1 | xarray | **0** (none kept) | **0** (no redo) |
| B1b | mwaskom__seaborn | **9** (map 9/21) | **9** (valuerts-v2.5.1: map 9/21 (38 ids), proviso 0/21, tdad 0/21, testmon 0/20, testmon_always_added 0/20, traditional 0/18) |
| B1b | pallets__flask | **0** (map 0/10) | **2** (valuerts-v2.5.1: map 1/10 (98 ids), proviso 0/10, tdad 0/10, testmon 1/10 (10 ids), testmon_always_added 0/10, traditional 0/5) |
| B1b | pydata__xarray | **72** (map 72/108) | **72** (valuerts-v2.5.1: map 72/107 (349 ids), proviso 0/94, tdad 0/107, testmon 0/107, testmon_always_added 0/107, traditional 0/48) |
| B1b | pylint-dev__pylint | **0** (ekstap 0/9, map 0/40, namerts 0/9, proviso 0/5, tdad 0/9, testmon 0/9, testmon_always_added 0/9) | **65** (valuerts-v2.5.1: map 40/40 (1075 ids), proviso 0/37, tdad 0/40, testmon 25/40 (179 ids), testmon_always_added 0/40, traditional 0/12) |
| B1b | pytest-dev__pytest | **0** (ekstap 0/7, map 0/7, proviso 0/3, tdad 0/7, testmon 0/6, testmon_always_added 0/6, traditional 0/3) | **0** (valuerts-v2.5.1: map 0/2, tdad 0/1) |
| B1b | sphinx-doc__sphinx | **74** (ekstap 0/54, map 74/85, namerts 0/54, proviso 0/54, tdad 0/54, testmon 0/54, testmon_always_added 0/54, traditional 0/23) | **27** (valuerts-v2.5.1: map 27/28 (43 ids), proviso 0/28, tdad 0/28, testmon 0/28, testmon_always_added 0/28, traditional 0/17) |
| B1b | sympy__sympy | **0** (none kept) | **0** (no redo) |

## B1 pylint redo (v2.5.1): before and after the re-score with renamed ids

50 rows superseded (results/b1/pylint/superseded.jsonl), 7 re-scored from their recorded maps (`map_reused` on the row). Median % of the universe's tests / median % of its time; misses over the pairs that break a test.

| Scenario | Tool | Before | After |
|---|---|---|---|
| S | proviso | 8.4% / 19.4% ; missed 0/10 pairs, 0 tests (50 pairs) | 53.5% / 77.8% ; missed 0/1 pairs, 0 tests (7 pairs) |
| S | testmon | 28.7% / 39.4% ; missed 0/10 pairs, 0 tests (50 pairs) | 52.9% / 71.7% ; missed 0/1 pairs, 0 tests (7 pairs) |
| S | traditional | 100.0% / 100.0% ; missed 0/10 pairs, 0 tests (50 pairs) | 100.0% / 100.0% ; missed 0/1 pairs, 0 tests (7 pairs) |
| F | proviso | 38.7% / 49.3% ; missed 0/2 pairs, 0 tests (50 pairs) | 53.5% / 77.8% ; missed 0/0 pairs, 0 tests (7 pairs) |
| F | testmon | 32.6% / 43.6% ; missed 0/2 pairs, 0 tests (50 pairs) | 52.9% / 71.7% ; missed 0/0 pairs, 0 tests (7 pairs) |
| F | traditional | 100.0% / 100.0% ; missed 0/2 pairs, 0 tests (50 pairs) | 100.0% / 100.0% ; missed 0/0 pairs, 0 tests (7 pairs) |

