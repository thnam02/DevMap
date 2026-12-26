# RQ2 ablation summary with the final tool (proviso-v2.6.2)

**Scoring rule: the visible rule is the main scoring (`missed_visible`); the original rule (`missed`) is beside it in brackets.** The old v2.5.1 records have no visible-rule field: their figures are under the original rule only.

Written 2026-12-26T07:35:30Z by `research/v2/abl262_summary_1225.py write` from the ablation records as written (abl262.py; old: abl251.py). Selection only, from the stored recordings; each part switched off in turn, every other part as released. Per cell: commit-scenarios (B1, S and F together) or cases (B1b, B3) with a missed failing test, `visible (original) of n`; mean share of test time over the same entries. Full per-project tables: ABLATION_V262.md.

Items: B1 608 over 12 projects (pvlib 50, pygments 52, loguru 50, datasette 52, sqlglot 52, pylint 50, seaborn 50, sympy 50, sphinx 50, xarray 50, dask 50, sqlalchemy 52); B1b 196; B3 370. Old (v2.5.1): B1 507 over 11 projects (pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn, sphinx, xarray, dask, sqlalchemy); no B1b or B3 ablation was stored.

| Part switched off | B1, 12 projects: missed | B1 mean share | B1, the stored ablation's items: missed | old v2.5.1: missed (original) | B1 stored items: mean share (new / old) | B1b: missed | B1b mean share | B3: missed | B3 mean share |
|---|---|---|---|---|---|---|---|---|---|
| all on (v2.6.2 as released) | 3 (3) of 1216 | 36.2% | 3 (3) of 1014 | 3 of 1014 | 38.2% / 37.6% | 0 (0) of 196 | 49.4% | 25 (29) of 370 | 45.4% |
| import-time snapshot | 6 (6) of 1216 | 44.1% | 6 (6) of 1014 | 6 of 1014 | 46.4% / 46.4% | 0 (0) of 196 | 49.0% | 39 (56) of 370 | 44.0% |
| per-test file records | 7 (7) of 1216 | 39.9% | 3 (3) of 1014 | 3 of 1014 | 42.6% / 42.1% | 1 (1) of 196 | 49.2% | 45 (49) of 370 | 45.9% |
| name index (callers, bindings) | 3 (3) of 1216 | 39.5% | 3 (3) of 1014 | 3 of 1014 | 41.7% / 41.1% | 0 (0) of 196 | 53.2% | 25 (29) of 370 | 45.4% |
| fallbacks (config, data, syntax, new files) | 5 (5) of 1216 | 37.2% | 5 (5) of 1014 | 5 of 1014 | 38.9% / 38.3% | 0 (0) of 196 | 50.3% | 26 (37) of 370 | 44.4% |
| fixture attribution (map emulated) | 3 (3) of 1216 | 35.2% | 3 (3) of 1014 | 3 of 1014 | 37.4% / 36.7% | 0 (0) of 196 | 48.6% | 27 (32) of 370 | 45.0% |
| traditional rule | 0 (0) of 1216 | 74.7% | 0 (0) of 1014 | 0 of 1014 | 74.8% / 74.8% | 0 (0) of 196 | 66.6% | 21 (24) of 370 | 69.0% |
| test-side imports (v2.5) | 3 (3) of 1216 | 36.2% | 3 (3) of 1014 | 3 of 1014 | 38.2% / 37.6% | 0 (0) of 196 | 49.3% | 25 (29) of 370 | 45.4% |
| class names a test names (v2.5) | 3 (3) of 1216 | 36.2% | 3 (3) of 1014 | 3 of 1014 | 38.2% / 37.6% | 0 (0) of 196 | 49.3% | 25 (29) of 370 | 45.4% |
| test helper's own names (v2.5.1) | 3 (3) of 1216 | 36.3% | 3 (3) of 1014 | 3 of 1014 | 38.2% / 37.9% | 0 (0) of 196 | 49.4% | 25 (29) of 370 | 45.4% |
| run-varying values (v2.5) | 0 (0) of 1216 | 46.1% | 0 (0) of 1014 | 3 of 1014 | 45.9% / 44.8% | 0 (0) of 196 | 59.5% | 21 (25) of 370 | 51.4% |
| docstrings made at import (v2.5) | 3 (3) of 1216 | 36.2% | 3 (3) of 1014 | 3 of 1014 | 38.2% / 37.6% | 0 (0) of 196 | 49.4% | 25 (29) of 370 | 45.3% |
| fallback: pytest config change | 4 (4) of 1216 | 35.5% | 4 (4) of 1014 | - (not in the stored ablation) | 37.3% / - | 0 (0) of 196 | 49.4% | 25 (29) of 370 | 45.4% |
| fallback: data files | 4 (4) of 1216 | 35.5% | 4 (4) of 1014 | - (not in the stored ablation) | 37.3% / - | 0 (0) of 196 | 49.4% | 25 (29) of 370 | 45.4% |
| fallback: unparsable change | 3 (3) of 1216 | 36.2% | 3 (3) of 1014 | - (not in the stored ablation) | 38.2% / - | 0 (0) of 196 | 49.4% | 26 (37) of 370 | 43.7% |
| fallback: new/removed source files | 3 (3) of 1216 | 38.7% | 3 (3) of 1014 | - (not in the stored ablation) | 40.7% / - | 0 (0) of 196 | 50.3% | 25 (29) of 370 | 46.1% |
| F1 base copy with top-level files (v2.6) | 3 (3) of 1216 | 36.2% | 3 (3) of 1014 | - (not in the stored ablation) | 38.2% / - | 0 (0) of 196 | 49.4% | 25 (28) of 370 | 45.4% |
| F3 module dunders compared (v2.6) | 3 (3) of 1216 | 35.7% | 3 (3) of 1014 | - (not in the stored ablation) | 37.6% / - | 0 (0) of 196 | 49.4% | 25 (29) of 370 | 45.1% |
| F5 test-side import names resolved (v2.6) | 3 (3) of 1216 | 36.2% | 3 (3) of 1014 | - (not in the stored ablation) | 38.2% / - | 0 (0) of 196 | 49.4% | 25 (29) of 370 | 45.4% |
| every v2.6 fix (= v2.5.1's rule) | 3 (3) of 1216 | 35.7% | 3 (3) of 1014 | - (not in the stored ablation) | 37.6% / - | 0 (0) of 196 | 49.4% | 25 (28) of 370 | 45.1% |

## Every difference from the stored v2.5.1 ablation (B1, the items both have, original rule)

- all on (v2.6.2 as released): B1 (stored items) mean share 37.6% -> 38.2% (+0.6 pp)
- per-test file records: B1 (stored items) mean share 42.1% -> 42.6% (+0.6 pp)
- name index (callers, bindings): B1 (stored items) mean share 41.1% -> 41.7% (+0.6 pp)
- fallbacks (config, data, syntax, new files): B1 (stored items) mean share 38.3% -> 38.9% (+0.6 pp)
- fixture attribution (map emulated): B1 (stored items) mean share 36.7% -> 37.4% (+0.7 pp)
- test-side imports (v2.5): B1 (stored items) mean share 37.6% -> 38.2% (+0.6 pp)
- class names a test names (v2.5): B1 (stored items) mean share 37.6% -> 38.2% (+0.6 pp)
- test helper's own names (v2.5.1): B1 (stored items) mean share 37.9% -> 38.2% (+0.3 pp)
- run-varying values (v2.5): B1 (stored items) missed, original rule: 3 of 1014 -> 0 of 1014
- run-varying values (v2.5): B1 (stored items) mean share 44.8% -> 45.9% (+1.1 pp)
- docstrings made at import (v2.5): B1 (stored items) mean share 37.6% -> 38.2% (+0.6 pp)

