# RQ2 ablation on v2.6.2 (proviso-v2.6.2, the final tool)

Final write 2026-12-26 07:35Z, after every lane's finished mark and the B1b merge check (196 recorded + 92 not reproducible + 7 not run = 295 of 295; B3: 370 recorded + 4 not reproducible + 0 not run = 374 of 374 items (322 of 322 counted cases); B3 split: 6 part lanes, 32 part records, all in the merged file). Lanes covered: B1 pvlib, B1 pygments, B1 loguru, B1 datasette, B1 sqlglot, B1 pylint, B1 seaborn, B1 sympy, B1 sphinx, B1 xarray, B1 dask, B1 sqlalchemy, B3, B3 part lane 1, B3 part lane 2, B3 part lane 3, B3 part lane 4, B3 part lane 5, B3 part lane 6, B1b main, B1b part sympy__sympy, B3 rebuilt-5, B1b rebuilt-22.
selection_s and e2e_pct in the ablation records were taken with parallel lanes; not a timing. No table here uses them as a time (ABLATION_V262_PLAN.md section 6).

Rule: misses are reported under the visible rule first (`Missed, visible rule`: failing tests missed whose failure the selection would not show), the original count beside (`Missed`).

Written 2026-12-26 07:35Z by `research/v2/abl262.py`. Selection only, from the stored recordings (the maps, base outcomes and confirmed failures Track E used; no test run, no recording), on each row's universe, one part off at a time, every other part as released (v2.6.2's default fixes F1, F3, F5, F6 on). `all on` is v2.6.2 itself; its check is against Track E's v2.6.0 default row (v2.6.2's selection code equals v2.6.0's), and `every v2.6 fix off` is checked against the stored v2.5.1 entry. Per scenario: median % of tests and % of test time selected; Full suite: scenario-items that select every test (per scenario); Missed: scenario-items with a missed failing test / failing tests missed (all scenarios together). B1: in each cell `new (old)`, old = the stored v2.5.1 ablation (results/b1/ABLATION_V251.md, abl251.py); B1b and B3 have no stored ablation. Rows marked `(v2.6.2 table only)` are variants the stored ablation did not have.

## B1 pvlib

50 of 50 items. All on reproduces Track E's v2.6.0 selection in 100 of 100 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 100 of 100. Old: 50 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 0.8 (0.8) | 0.3 (0.3) | 1.7 (1.7) | 1.0 (1.0) | 2 / 2 (2 / 2) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| import-time snapshot | 1.5 (1.5) | 1.5 (1.5) | 2.7 (2.7) | 2.8 (2.8) | 8 / 8 (8 / 8) | 2 / 2 | 2 / 2 (2 / 2) | 2 / 2 (2 / 2) |
| per-test file records | 0.8 (0.8) | 0.3 (0.3) | 3.0 (3.0) | 2.3 (2.3) | 2 / 6 (2 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 0.8 (0.8) | 0.7 (0.7) | 3.0 (3.0) | 2.3 (2.3) | 5 / 5 (5 / 5) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 1.1 (1.1) | 0.4 (0.4) | 2.4 (2.4) | 1.2 (1.2) | 6 / 6 (6 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fixture attribution (map emulated) | 0.8 (0.8) | 0.3 (0.3) | 1.7 (1.7) | 1.0 (1.0) | 2 / 2 (2 / 2) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 31 / 31 (31 / 31) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 0.8 (0.8) | 0.3 (0.3) | 1.4 (1.4) | 0.9 (0.9) | 2 / 2 (2 / 2) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 0.8 (0.8) | 0.3 (0.3) | 1.7 (1.7) | 1.0 (1.0) | 2 / 2 (2 / 2) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 0.8 (0.8) | 0.3 (0.3) | 1.7 (1.7) | 1.0 (1.0) | 2 / 2 (2 / 2) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 0.8 (0.8) | 0.3 (0.3) | 1.7 (1.7) | 1.0 (1.0) | 2 / 2 (2 / 2) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 0.7 (0.7) | 0.3 (0.3) | 1.6 (1.6) | 1.0 (1.0) | 2 / 2 (2 / 2) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 0.8 | 0.2 | 1.7 | 0.9 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 0.7 | 0.2 | 1.4 | 0.9 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 0.8 | 0.3 | 1.7 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 1.2 | 0.9 | 2.7 | 1.9 | 8 / 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 0.8 | 0.3 | 1.7 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 0.8 | 0.3 | 1.7 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 0.8 | 0.3 | 1.7 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 0.8 | 0.3 | 1.7 | 1.0 | 2 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1 pygments

52 of 52 items. All on reproduces Track E's v2.6.0 selection in 104 of 104 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 104 of 104. Old: 52 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 0.4 (0.3) | 1.9 (1.9) | 0.5 (0.5) | 2.3 (2.2) | 1 / 6 (1 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| import-time snapshot | 1.0 (1.0) | 3.8 (3.8) | 2.9 (2.9) | 4.2 (4.2) | 1 / 6 (1 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| per-test file records | 0.4 (0.3) | 1.9 (1.9) | 69.7 (69.7) | 82.7 (82.7) | 1 / 25 (1 / 25) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 0.4 (0.3) | 1.9 (1.9) | 0.5 (0.5) | 2.3 (2.2) | 1 / 6 (1 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 0.4 (0.3) | 1.9 (1.9) | 0.4 (0.4) | 1.9 (1.9) | 2 / 2 (2 / 2) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fixture attribution (map emulated) | 0.4 (0.3) | 1.9 (1.9) | 0.5 (0.5) | 2.3 (2.2) | 0 / 5 (0 / 5) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 46 / 46 (46 / 46) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 0.4 (0.3) | 1.9 (1.9) | 0.5 (0.5) | 2.3 (2.2) | 1 / 6 (1 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 0.4 (0.3) | 1.9 (1.9) | 0.5 (0.5) | 2.3 (2.2) | 1 / 6 (1 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 0.4 (0.3) | 1.9 (1.9) | 0.5 (0.5) | 2.3 (2.2) | 1 / 6 (1 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 0.4 (0.3) | 1.9 (1.9) | 0.5 (0.5) | 2.3 (2.2) | 1 / 6 (1 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 0.4 (0.3) | 1.9 (1.9) | 0.5 (0.5) | 2.3 (2.2) | 1 / 6 (1 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 0.4 | 1.9 | 0.5 | 2.3 | 1 / 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 0.4 | 1.9 | 0.4 | 1.9 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 0.4 | 1.9 | 0.5 | 2.3 | 1 / 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 0.4 | 1.9 | 0.5 | 2.3 | 2 / 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 0.4 | 1.9 | 0.5 | 2.3 | 1 / 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 0.3 | 1.9 | 0.5 | 2.2 | 1 / 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 0.4 | 1.9 | 0.5 | 2.3 | 1 / 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 0.3 | 1.9 | 0.5 | 2.2 | 1 / 6 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1 loguru

50 of 50 items. All on reproduces Track E's v2.6.0 selection in 100 of 100 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 100 of 100. Old: 50 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 10.3 (10.3) | 16.2 (16.2) | 14.0 (14.0) | 36.3 (36.3) | 10 / 12 (10 / 12) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| import-time snapshot | 59.5 (59.5) | 74.9 (74.9) | 67.8 (67.8) | 92.4 (92.4) | 10 / 12 (10 / 12) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| per-test file records | 10.3 (10.3) | 16.2 (16.2) | 14.7 (14.7) | 38.6 (38.6) | 10 / 15 (10 / 15) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 10.3 (10.3) | 16.2 (16.2) | 14.3 (14.3) | 37.4 (37.4) | 11 / 13 (11 / 13) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 8.7 (8.7) | 14.5 (14.5) | 13.5 (13.5) | 18.5 (18.5) | 7 / 10 (7 / 10) | 1 / 17 | 1 / 17 (1 / 17) | 1 / 17 (1 / 17) |
| fixture attribution (map emulated) | 10.3 (10.3) | 16.2 (16.2) | 14.0 (14.0) | 36.3 (36.3) | 10 / 12 (10 / 12) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 37 / 38 (37 / 38) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 10.3 (10.3) | 16.2 (16.2) | 14.0 (14.0) | 36.3 (36.3) | 10 / 12 (10 / 12) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 10.3 (10.3) | 16.2 (16.2) | 14.0 (14.0) | 36.3 (36.3) | 10 / 12 (10 / 12) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 10.3 (10.3) | 16.2 (16.2) | 14.0 (14.0) | 36.3 (36.3) | 10 / 12 (10 / 12) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 10.3 (10.3) | 16.2 (16.2) | 14.0 (14.0) | 36.3 (36.3) | 10 / 12 (10 / 12) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 10.3 (10.3) | 16.2 (16.2) | 14.0 (14.0) | 36.3 (36.3) | 10 / 12 (10 / 12) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 8.7 | 14.5 | 13.5 | 18.5 | 7 / 10 | 1 / 17 | 1 / 17 | 1 / 17 |
| fallback: data files (v2.6.2 table only) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 10.3 | 16.2 | 14.0 | 36.3 | 10 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1 datasette

52 of 52 items. All on reproduces Track E's v2.6.0 selection in 104 of 104 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 104 of 104. Old: 52 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 57.2 (28.8) | 86.6 (63.7) | 58.6 (46.5) | 90.6 (76.7) | 7 / 10 (7 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| import-time snapshot | 37.2 (37.2) | 70.0 (70.0) | 53.3 (53.3) | 83.6 (83.6) | 9 / 11 (9 / 11) | 1 / 2 | 1 / 2 (1 / 2) | 1 / 2 (1 / 2) |
| per-test file records | 57.4 (28.5) | 86.5 (63.1) | 58.7 (46.2) | 90.9 (76.5) | 9 / 12 (9 / 12) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 58.2 (45.5) | 90.4 (76.5) | 58.7 (58.5) | 91.2 (86.7) | 9 / 11 (9 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 58.1 (45.5) | 90.4 (76.5) | 58.7 (58.4) | 91.1 (86.7) | 9 / 11 (9 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fixture attribution (map emulated) | 53.6 (21.7) | 85.8 (55.0) | 58.3 (30.7) | 90.6 (64.8) | 5 / 9 (5 / 9) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 34 / 35 (34 / 35) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 57.2 (28.8) | 86.6 (63.7) | 58.6 (46.5) | 90.6 (76.7) | 6 / 9 (6 / 9) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 57.2 (28.8) | 86.6 (63.7) | 58.6 (46.5) | 90.6 (76.7) | 7 / 10 (7 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 57.2 (57.2) | 86.6 (86.6) | 58.6 (58.6) | 90.6 (90.6) | 10 / 13 (10 / 13) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 57.2 (28.8) | 86.6 (63.7) | 58.6 (46.5) | 90.6 (76.7) | 7 / 10 (7 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 57.2 (28.8) | 86.6 (63.7) | 58.6 (46.5) | 90.6 (76.7) | 7 / 10 (7 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 57.2 | 86.6 | 58.6 | 90.6 | 7 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 57.2 | 86.6 | 58.5 | 90.6 | 7 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 57.2 | 86.6 | 58.6 | 90.6 | 7 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 58.2 | 90.4 | 58.7 | 91.2 | 9 / 11 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 57.2 | 86.6 | 58.6 | 90.6 | 7 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 28.8 | 63.7 | 46.5 | 76.7 | 7 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 57.2 | 86.6 | 58.6 | 90.6 | 7 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 28.8 | 63.7 | 46.5 | 76.7 | 7 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1 sqlglot

52 of 52 items. All on reproduces Track E's v2.6.0 selection in 104 of 104 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 104 of 104. Old: 52 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 15.5 (15.5) | 70.9 (70.9) | 21.6 (21.6) | 71.7 (71.7) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| import-time snapshot | 28.8 (28.8) | 82.0 (82.0) | 29.7 (29.7) | 82.1 (82.1) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| per-test file records | 15.5 (15.5) | 70.9 (70.9) | 25.0 (25.0) | 80.3 (80.3) | 10 / 17 (10 / 17) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 15.5 (15.5) | 70.9 (70.9) | 21.6 (21.6) | 71.7 (71.7) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 15.5 (15.5) | 70.9 (70.9) | 21.6 (21.6) | 71.7 (71.7) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fixture attribution (map emulated) | 12.4 (12.4) | 63.2 (63.2) | 16.3 (16.3) | 64.0 (64.0) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 44 / 44 (44 / 44) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 15.5 (15.5) | 70.9 (70.9) | 21.5 (21.5) | 71.7 (71.7) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 15.5 (15.5) | 70.9 (70.9) | 21.6 (21.6) | 71.7 (71.7) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 15.5 (15.5) | 70.9 (70.9) | 21.6 (21.6) | 71.7 (71.7) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 15.5 (15.5) | 70.9 (70.9) | 21.6 (21.6) | 71.7 (71.7) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 15.5 (15.5) | 70.9 (70.9) | 21.6 (21.6) | 71.7 (71.7) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 15.5 | 70.9 | 21.6 | 71.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1 pylint

50 of 50 items. All on reproduces Track E's v2.6.0 selection in 100 of 100 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 78 of 100. Old: 50 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 7.9 (8.4) | 18.8 (19.4) | 38.4 (38.7) | 48.8 (49.3) | 5 / 5 (5 / 5) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| import-time snapshot | 23.6 (23.9) | 39.7 (40.0) | 43.0 (43.5) | 55.7 (56.0) | 5 / 5 (5 / 5) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| per-test file records | 7.9 (8.4) | 18.8 (19.4) | 100.0 (100.0) | 100.0 (100.0) | 5 / 31 (5 / 31) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 23.6 (23.9) | 39.7 (40.0) | 43.0 (43.5) | 57.7 (58.0) | 6 / 6 (7 / 7) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 7.9 (8.4) | 18.8 (19.4) | 31.5 (31.8) | 46.1 (46.4) | 4 / 4 (4 / 4) | 1 / 4 | 1 / 4 (1 / 4) | 1 / 4 (1 / 4) |
| fixture attribution (map emulated) | 7.9 (8.4) | 18.8 (19.4) | 38.4 (38.7) | 48.8 (49.3) | 5 / 5 (5 / 5) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 27 / 27 (27 / 27) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 7.9 (8.4) | 18.8 (19.4) | 38.4 (38.7) | 48.8 (49.3) | 5 / 5 (5 / 5) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 7.9 (8.4) | 18.8 (19.4) | 38.4 (38.7) | 48.8 (49.3) | 5 / 5 (5 / 5) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 7.9 (8.4) | 18.8 (19.4) | 38.4 (38.7) | 48.8 (49.3) | 5 / 5 (5 / 5) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 7.9 (8.4) | 18.8 (19.4) | 38.4 (38.7) | 48.8 (49.3) | 5 / 5 (5 / 5) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 7.9 (8.4) | 18.8 (19.4) | 38.4 (38.7) | 48.8 (49.3) | 5 / 5 (5 / 5) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 7.9 | 18.8 | 38.4 | 48.8 | 4 / 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 7.9 | 18.8 | 31.5 | 46.1 | 5 / 5 | 1 / 4 | 1 / 4 | 1 / 4 |
| fallback: unparsable change (v2.6.2 table only) | 7.9 | 18.8 | 38.4 | 48.8 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 7.9 | 18.8 | 38.4 | 48.8 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 7.9 | 18.8 | 38.4 | 48.8 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 7.9 | 18.8 | 38.4 | 48.8 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 7.9 | 18.8 | 38.4 | 48.8 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 7.9 | 18.8 | 38.4 | 48.8 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1 seaborn

50 of 50 items. All on reproduces Track E's v2.6.0 selection in 100 of 100 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 100 of 100. Old: 50 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 10.3 (10.2) | 12.3 (12.1) | 25.8 (25.8) | 25.1 (25.1) | 3 / 3 (3 / 3) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| import-time snapshot | 18.8 (18.8) | 25.4 (25.4) | 26.1 (26.1) | 29.5 (29.5) | 4 / 4 (4 / 4) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| per-test file records | 10.3 (10.2) | 12.3 (12.1) | 25.8 (25.8) | 25.1 (25.1) | 3 / 3 (3 / 3) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 10.3 (10.2) | 13.7 (12.3) | 25.9 (25.9) | 26.5 (26.5) | 4 / 4 (4 / 4) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 10.3 (10.2) | 12.3 (12.1) | 25.8 (25.8) | 25.1 (25.1) | 1 / 1 (1 / 1) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fixture attribution (map emulated) | 10.3 (10.2) | 12.3 (12.1) | 25.8 (25.8) | 25.1 (25.1) | 3 / 3 (3 / 3) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 28 / 28 (28 / 28) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 10.3 (10.2) | 12.3 (12.1) | 25.8 (25.8) | 25.1 (25.1) | 3 / 3 (3 / 3) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 10.3 (10.2) | 12.3 (12.1) | 25.8 (25.8) | 25.1 (25.1) | 3 / 3 (3 / 3) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 10.3 (10.2) | 12.3 (12.1) | 25.8 (25.8) | 25.1 (25.1) | 3 / 3 (3 / 3) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 10.3 (10.2) | 12.3 (12.1) | 25.8 (25.8) | 25.1 (25.1) | 3 / 3 (3 / 3) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 10.3 (10.2) | 12.3 (12.1) | 25.8 (25.8) | 25.1 (25.1) | 3 / 3 (3 / 3) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 10.3 | 12.3 | 25.8 | 25.1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 10.3 | 12.3 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 10.3 | 12.3 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 10.3 | 12.3 | 25.8 | 25.1 | 4 / 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 10.3 | 12.3 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 10.2 | 12.1 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 10.3 | 12.3 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 10.2 | 12.1 | 25.8 | 25.1 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1 sympy

50 of 50 items. All on reproduces Track E's v2.6.0 selection in 100 of 100 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 100 of 100.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 1.0 | 4.6 | 1.1 | 4.7 | 2 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| per-test file records | 1.6 | 3.4 | 1.6 | 3.4 | 5 / 5 | 4 / 4 | 4 / 4 | 4 / 4 |
| name index (callers, bindings) | 1.6 | 7.9 | 1.6 | 8.0 | 6 / 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 1.6 | 7.7 | 1.6 | 7.8 | 7 / 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 1.6 | 4.2 | 1.6 | 4.2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 100.0 | 100.0 | 37 / 37 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 1.6 | 7.7 | 1.6 | 7.8 | 7 / 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 1.6 | 4.2 | 1.6 | 4.2 | 5 / 5 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1 sphinx

50 of 50 items. All on reproduces Track E's v2.6.0 selection in 100 of 100 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 100 of 100. Old: 50 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 11.2 (11.2) | 20.3 (20.3) | 11.5 (11.4) | 20.6 (20.6) | 4 / 5 (4 / 5) | 3 / 3 | 3 / 3 (3 / 3) | 0 / 0 (0 / 0) |
| import-time snapshot | 11.7 (11.7) | 23.6 (23.6) | 12.2 (12.2) | 24.8 (24.8) | 11 / 12 (11 / 12) | 3 / 3 | 3 / 3 (3 / 3) | 0 / 0 (0 / 0) |
| per-test file records | 11.2 (11.2) | 20.6 (20.6) | 12.0 (12.0) | 21.5 (21.5) | 6 / 9 (6 / 9) | 3 / 3 | 3 / 3 (3 / 3) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 13.8 (14.1) | 22.9 (22.9) | 17.1 (18.0) | 25.8 (25.8) | 8 / 9 (9 / 10) | 3 / 3 | 3 / 3 (3 / 3) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 11.2 (11.1) | 20.9 (20.9) | 11.5 (11.4) | 21.3 (21.3) | 10 / 11 (10 / 11) | 3 / 3 | 3 / 3 (3 / 3) | 0 / 0 (0 / 0) |
| fixture attribution (map emulated) | 11.2 (11.2) | 20.3 (20.3) | 11.5 (11.4) | 20.6 (20.6) | 3 / 4 (3 / 4) | 3 / 3 | 3 / 3 (3 / 3) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 45 / 46 (45 / 46) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 11.2 (11.2) | 20.3 (20.3) | 11.5 (11.4) | 20.6 (20.6) | 4 / 5 (4 / 5) | 3 / 3 | 3 / 3 (3 / 3) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 11.2 (11.2) | 20.3 (20.3) | 11.5 (11.4) | 20.6 (20.6) | 4 / 5 (4 / 5) | 3 / 3 | 3 / 3 (3 / 3) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 11.2 (11.2) | 20.3 (20.3) | 11.5 (11.4) | 20.6 (20.6) | 4 / 5 (4 / 5) | 3 / 3 | 3 / 3 (3 / 3) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 100.0 (39.6) | 100.0 (92.3) | 100.0 (39.7) | 100.0 (92.4) | 45 / 46 (4 / 5) | 0 / 0 | 0 / 0 (3 / 3) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 11.2 (11.2) | 20.3 (20.3) | 11.5 (11.4) | 20.6 (20.6) | 4 / 5 (4 / 5) | 3 / 3 | 3 / 3 (3 / 3) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 11.2 | 20.3 | 11.5 | 20.6 | 4 / 5 | 3 / 3 | 3 / 3 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 11.1 | 20.1 | 11.3 | 20.2 | 3 / 4 | 3 / 3 | 3 / 3 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 11.2 | 20.3 | 11.5 | 20.6 | 4 / 5 | 3 / 3 | 3 / 3 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 11.2 | 21.5 | 12.4 | 22.0 | 11 / 12 | 3 / 3 | 3 / 3 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 11.2 | 20.3 | 11.5 | 20.6 | 4 / 5 | 3 / 3 | 3 / 3 | 0 / 0 |
| F3 module dunders compared (v2.6) | 11.2 | 20.3 | 11.4 | 20.6 | 4 / 5 | 3 / 3 | 3 / 3 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 11.2 | 20.3 | 11.5 | 20.6 | 4 / 5 | 3 / 3 | 3 / 3 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 11.2 | 20.3 | 11.4 | 20.6 | 4 / 5 | 3 / 3 | 3 / 3 | 0 / 0 |

## B1 xarray

50 of 50 items. All on reproduces Track E's v2.6.0 selection in 100 of 100 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 100 of 100. Old: 50 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 8.1 (8.1) | 15.8 (15.8) | 12.9 (12.9) | 26.3 (26.3) | 9 / 10 (9 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| import-time snapshot | 12.3 (12.3) | 33.7 (33.7) | 13.9 (13.9) | 33.8 (33.8) | 9 / 10 (9 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| per-test file records | 8.1 (8.1) | 15.8 (15.8) | 12.9 (12.9) | 26.3 (26.3) | 9 / 10 (9 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 10.7 (10.7) | 31.3 (31.3) | 13.4 (13.4) | 32.1 (32.1) | 13 / 14 (13 / 14) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 9.6 (9.6) | 23.5 (23.5) | 13.0 (13.0) | 31.1 (31.1) | 10 / 11 (10 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fixture attribution (map emulated) | 4.5 (4.5) | 13.3 (13.3) | 11.4 (11.4) | 21.0 (21.0) | 5 / 6 (5 / 6) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 31 / 31 (31 / 31) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 8.1 (8.1) | 15.8 (15.8) | 12.9 (12.9) | 26.3 (26.3) | 9 / 10 (9 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 8.1 (8.1) | 15.8 (15.8) | 12.9 (12.9) | 26.3 (26.3) | 9 / 10 (9 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 8.1 (8.1) | 15.8 (15.8) | 12.9 (12.9) | 26.3 (26.3) | 9 / 10 (9 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 11.1 (11.0) | 33.4 (33.4) | 13.2 (13.2) | 33.9 (33.9) | 9 / 10 (9 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 8.1 (8.1) | 15.8 (15.8) | 12.9 (12.9) | 26.3 (26.3) | 9 / 10 (9 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 9.6 | 23.5 | 13.0 | 31.1 | 10 / 11 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 8.1 | 15.8 | 12.9 | 26.3 | 9 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1 dask

50 of 50 items. All on reproduces Track E's v2.6.0 selection in 100 of 100 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 100 of 100. Old: 50 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 11.5 (11.5) | 24.4 (24.4) | 15.8 (15.8) | 27.6 (27.6) | 12 / 12 (11 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| import-time snapshot | 47.8 (47.8) | 72.3 (72.3) | 47.8 (47.8) | 72.3 (72.3) | 11 / 11 (11 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| per-test file records | 11.5 (11.5) | 24.3 (24.3) | 15.7 (15.7) | 27.6 (27.6) | 12 / 12 (11 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 11.5 (11.5) | 24.4 (24.4) | 15.8 (15.8) | 27.6 (27.6) | 12 / 12 (11 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 11.5 (11.5) | 24.4 (24.4) | 15.8 (15.8) | 27.6 (27.6) | 12 / 12 (11 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fixture attribution (map emulated) | 11.5 (11.5) | 24.4 (24.4) | 15.7 (15.7) | 27.6 (27.6) | 10 / 10 (10 / 10) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 29 / 29 (29 / 29) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 11.5 (11.5) | 24.4 (24.4) | 15.8 (15.8) | 27.6 (27.6) | 12 / 12 (11 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 11.5 (11.5) | 24.4 (24.4) | 15.8 (15.8) | 27.6 (27.6) | 12 / 12 (11 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 11.5 (11.5) | 24.4 (24.4) | 15.8 (15.8) | 27.6 (27.6) | 12 / 12 (11 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 100.0 (100.0) | 28 / 28 (27 / 27) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 11.5 (11.5) | 24.4 (24.4) | 14.8 (14.8) | 27.6 (27.6) | 12 / 12 (11 / 11) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 11.5 | 24.4 | 15.8 | 27.6 | 11 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 11.5 | 24.4 | 15.8 | 27.6 | 12 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 11.5 | 24.4 | 15.8 | 27.6 | 12 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 11.5 | 24.4 | 15.8 | 27.6 | 12 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 11.5 | 24.4 | 15.8 | 27.6 | 12 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 11.5 | 24.4 | 15.8 | 27.6 | 11 / 11 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 11.5 | 24.4 | 15.8 | 27.6 | 12 / 12 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 11.5 | 24.4 | 15.8 | 27.6 | 11 / 11 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1 sqlalchemy

52 of 52 items. All on reproduces Track E's v2.6.0 selection in 104 of 104 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 104 of 104. Old: 1 pairs.

| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|---|---|
| all on | 12.7 (0.2) | 2.6 (2.0) | 14.6 (0.7) | 2.7 (2.3) | 10 / 10 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| import-time snapshot | 15.5 (0.2) | 18.1 (2.0) | 16.7 (0.7) | 18.1 (2.3) | 11 / 11 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| per-test file records | 12.7 (0.2) | 2.6 (2.0) | 14.6 (0.7) | 2.7 (2.3) | 10 / 10 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| name index (callers, bindings) | 12.7 (0.2) | 2.6 (2.0) | 14.6 (0.7) | 2.7 (2.3) | 10 / 10 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallbacks (config, data, syntax, new files) | 12.7 (0.2) | 2.6 (2.0) | 14.6 (0.7) | 2.7 (2.3) | 10 / 10 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fixture attribution (map emulated) | 10.3 (0.2) | 2.6 (2.0) | 11.6 (0.7) | 2.7 (2.3) | 5 / 5 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| traditional rule (PROVISO_MODE=traditional) | 100.0 (0.2) | 100.0 (2.0) | 100.0 (0.7) | 100.0 (2.3) | 37 / 37 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test-side imports (v2.5) | 12.7 (0.2) | 2.6 (2.0) | 14.6 (0.7) | 2.7 (2.3) | 10 / 10 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| class names a test names (v2.5) | 8.6 (0.2) | 2.6 (2.0) | 14.6 (0.7) | 2.7 (2.3) | 10 / 10 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| test helper's own names (v2.5.1) | 12.7 (0.2) | 2.6 (2.0) | 14.6 (0.7) | 2.7 (2.3) | 10 / 10 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| run-varying values (v2.5) | 100.0 (0.2) | 100.0 (2.0) | 100.0 (0.7) | 100.0 (2.3) | 35 / 35 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| docstrings made at import (v2.5) | 12.7 (0.2) | 2.6 (2.0) | 14.6 (0.7) | 2.7 (2.3) | 9 / 9 (0 / 0) | 0 / 0 | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| fallback: pytest config change (v2.6.2 table only) | 12.7 | 2.6 | 14.6 | 2.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 12.7 | 2.6 | 14.6 | 2.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 12.7 | 2.6 | 14.6 | 2.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 12.7 | 2.6 | 14.6 | 2.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 12.7 | 2.6 | 14.6 | 2.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 6.1 | 2.5 | 6.3 | 2.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 12.7 | 2.6 | 14.6 | 2.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 6.1 | 2.5 | 6.3 | 2.7 | 10 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1B (all repositories)

196 of 295 items. All on reproduces Track E's v2.6.0 selection in 196 of 196 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 196 of 196.

| Variant (off) | R % tests | R % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 9.6 | 40.9 | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 10.0 | 36.7 | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| per-test file records | 9.5 | 40.9 | 16 | 1 / 1 | 1 / 1 | 1 / 1 |
| name index (callers, bindings) | 11.7 | 54.3 | 21 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 9.6 | 43.9 | 20 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 9.3 | 39.7 | 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 102 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 9.6 | 40.9 | 15 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 9.6 | 40.9 | 15 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 9.6 | 40.9 | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 30.9 | 75.7 | 60 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 9.6 | 40.9 | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 9.6 | 40.9 | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 9.6 | 40.9 | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 9.6 | 40.9 | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 9.6 | 43.9 | 20 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 9.6 | 40.9 | 35 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 9.6 | 40.9 | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 9.6 | 40.9 | 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 9.6 | 40.9 | 35 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1B mwaskom__seaborn

6 of 21 items. All on reproduces Track E's v2.6.0 selection in 6 of 6 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 6 of 6.

| Variant (off) | R % tests | R % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| per-test file records | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 2.1 | 3.2 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 2.1 | 2.3 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1B pallets__flask

10 of 10 items. All on reproduces Track E's v2.6.0 selection in 10 of 10 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 10 of 10.

| Variant (off) | R % tests | R % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 13.7 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| per-test file records | 4.9 | 74.2 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 54.9 | 87.8 | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 49.3 | 87.5 | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 4.9 | 74.4 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1B pydata__xarray

30 of 107 items. All on reproduces Track E's v2.6.0 selection in 30 of 30 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 30 of 30.

| Variant (off) | R % tests | R % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 13.2 | 28.6 | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| per-test file records | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 12.6 | 18.7 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 9.4 | 18.7 | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 7.0 | 12.2 | 5 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 11.7 | 19.6 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 9.4 | 18.7 | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 9.4 | 15.8 | 8 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1B pylint-dev__pylint

40 of 40 items. All on reproduces Track E's v2.6.0 selection in 40 of 40 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 40 of 40.

| Variant (off) | R % tests | R % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 79.6 | 99.5 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 48.6 | 93.5 | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| per-test file records | 79.6 | 99.5 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 83.2 | 99.7 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 80.9 | 99.5 | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 79.5 | 99.5 | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 28 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 79.6 | 99.5 | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 79.6 | 99.5 | 6 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 79.6 | 99.5 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 79.6 | 99.5 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 79.6 | 99.5 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 79.6 | 99.5 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 79.6 | 99.5 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 79.6 | 99.5 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 80.9 | 99.5 | 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 100.0 | 100.0 | 26 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 79.6 | 99.5 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 79.6 | 99.5 | 7 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 100.0 | 100.0 | 26 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1B pytest-dev__pytest

Not run (7 items).

## B1B sphinx-doc__sphinx

85 of 85 items. All on reproduces Track E's v2.6.0 selection in 85 of 85 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 85 of 85.

| Variant (off) | R % tests | R % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 10.0 | 33.8 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| per-test file records | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 9.8 | 38.4 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 8.3 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 76.1 | 95.9 | 41 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 76.1 | 95.9 | 41 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 8.5 | 34.1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |

## B1B sympy__sympy

25 of 25 items. All on reproduces Track E's v2.6.0 selection in 25 of 25 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 25 of 25.

| Variant (off) | R % tests | R % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 1.1 | 2.2 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| per-test file records | 1.0 | 0.7 | 0 | 1 / 1 | 1 / 1 | 1 / 1 |
| name index (callers, bindings) | 1.2 | 2.2 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 1.0 | 1.5 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 3.7 | 26.2 | 11 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 0.9 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 1.0 | 1.5 | 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 1.0 | 1.5 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |

## B3 (all repositories)

370 of 374 items. All on reproduces Track E's v2.6.0 selection in 361 of 370 scenario-items (8 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 343 of 370.

| Variant (off) | A % tests | A % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 8.6 | 28.9 | 76 | 25 / 2166 | 29 / 14318 | 29 / 14318 |
| import-time snapshot | 11.5 | 29.0 | 51 | 39 / 7149 | 56 / 90855 | 56 / 90855 |
| per-test file records | 9.6 | 29.0 | 80 | 45 / 1995 | 49 / 14150 | 49 / 14150 |
| name index (callers, bindings) | 8.6 | 28.9 | 77 | 25 / 2166 | 29 / 14318 | 29 / 14318 |
| fallbacks (config, data, syntax, new files) | 7.8 | 26.8 | 73 | 26 / 4150 | 37 / 61339 | 37 / 61339 |
| fixture attribution (map emulated) | 8.6 | 28.9 | 69 | 27 / 2184 | 32 / 14872 | 32 / 14872 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 228 | 21 / 1337 | 24 / 13329 | 24 / 13329 |
| test-side imports (v2.5) | 8.6 | 28.9 | 75 | 25 / 2166 | 29 / 14318 | 29 / 14318 |
| class names a test names (v2.5) | 8.6 | 28.9 | 75 | 25 / 2166 | 29 / 14320 | 29 / 14320 |
| test helper's own names (v2.5.1) | 8.6 | 28.9 | 76 | 25 / 2166 | 29 / 14318 | 29 / 14318 |
| run-varying values (v2.5) | 13.4 | 44.3 | 114 | 21 / 1770 | 25 / 13922 | 25 / 13922 |
| docstrings made at import (v2.5) | 8.2 | 28.9 | 76 | 25 / 2166 | 29 / 14318 | 29 / 14318 |
| fallback: pytest config change (v2.6.2 table only) | 8.6 | 28.9 | 76 | 25 / 2166 | 29 / 14318 | 29 / 14318 |
| fallback: data files (v2.6.2 table only) | 8.6 | 28.9 | 76 | 25 / 2166 | 29 / 14318 | 29 / 14318 |
| fallback: unparsable change (v2.6.2 table only) | 7.7 | 26.4 | 68 | 26 / 4150 | 37 / 61339 | 37 / 61339 |
| fallback: new/removed source files (v2.6.2 table only) | 8.9 | 29.1 | 81 | 25 / 2166 | 29 / 14318 | 29 / 14318 |
| F1 base copy with top-level files (v2.6) | 8.6 | 28.9 | 90 | 25 / 2166 | 28 / 14155 | 28 / 14155 |
| F3 module dunders compared (v2.6) | 8.3 | 28.2 | 75 | 25 / 2166 | 29 / 14318 | 29 / 14318 |
| F5 test-side import names resolved (v2.6) | 8.6 | 28.9 | 76 | 25 / 2166 | 29 / 14318 | 29 / 14318 |
| every v2.6 fix (= v2.5.1's rule) | 8.3 | 28.2 | 89 | 25 / 2166 | 28 / 14155 | 28 / 14155 |

## B3 mwaskom__seaborn

31 of 31 items. All on reproduces Track E's v2.6.0 selection in 31 of 31 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 31 of 31.

| Variant (off) | A % tests | A % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 11.1 | 4.2 | 1 | 1 / 20 | 1 / 20 | 1 / 20 |
| per-test file records | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 11.6 | 8.4 | 13 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 8.2 | 4.2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 |

## B3 pallets__flask

8 of 8 items. All on reproduces Track E's v2.6.0 selection in 0 of 8 scenario-items (8 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 8 of 8.

| Variant (off) | A % tests | A % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| import-time snapshot | 30.4 | 72.3 | 3 | 0 / 0 | 2 / 187 | 2 / 187 |
| per-test file records | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| name index (callers, bindings) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| fallbacks (config, data, syntax, new files) | 8.8 | 73.1 | 3 | 0 / 0 | 2 / 201 | 2 / 201 |
| fixture attribution (map emulated) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 6 | 0 / 0 | 1 / 107 | 1 / 107 |
| test-side imports (v2.5) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| class names a test names (v2.5) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| test helper's own names (v2.5.1) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| run-varying values (v2.5) | 100.0 | 100.0 | 5 | 0 / 0 | 1 / 107 | 1 / 107 |
| docstrings made at import (v2.5) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| fallback: pytest config change (v2.6.2 table only) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| fallback: data files (v2.6.2 table only) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| fallback: unparsable change (v2.6.2 table only) | 8.8 | 73.1 | 3 | 0 / 0 | 2 / 201 | 2 / 201 |
| fallback: new/removed source files (v2.6.2 table only) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| F1 base copy with top-level files (v2.6) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| F3 module dunders compared (v2.6) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| F5 test-side import names resolved (v2.6) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |
| every v2.6 fix (= v2.5.1's rule) | 54.9 | 84.2 | 4 | 0 / 0 | 1 / 107 | 1 / 107 |

## B3 pydata__xarray

93 of 93 items. All on reproduces Track E's v2.6.0 selection in 93 of 93 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 92 of 93.

| Variant (off) | A % tests | A % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 24.0 | 54.7 | 17 | 1 / 33 | 5 / 23375 | 5 / 23375 |
| per-test file records | 15.0 | 41.1 | 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 11.8 | 34.6 | 22 | 1 / 1984 | 2 / 13879 | 2 / 13879 |
| fixture attribution (map emulated) | 12.7 | 41.1 | 20 | 0 / 0 | 0 / 0 | 0 / 0 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 60 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 15.5 | 42.0 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 11.8 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 11.8 | 34.6 | 21 | 1 / 1984 | 2 / 13879 | 2 / 13879 |
| fallback: new/removed source files (v2.6.2 table only) | 12.7 | 41.1 | 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 12.7 | 41.1 | 23 | 0 / 0 | 0 / 0 | 0 / 0 |

## B3 pylint-dev__pylint

27 of 27 items. All on reproduces Track E's v2.6.0 selection in 27 of 27 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 27 of 27.

| Variant (off) | A % tests | A % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| import-time snapshot | 43.8 | 87.8 | 3 | 1 / 2 | 4 / 2621 | 4 / 2621 |
| per-test file records | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1492 | 3 / 1492 |
| name index (callers, bindings) | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| fallbacks (config, data, syntax, new files) | 83.0 | 99.4 | 3 | 1 / 2 | 4 / 2209 | 4 / 2209 |
| fixture attribution (map emulated) | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1492 | 3 / 1492 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 18 | 1 / 2 | 2 / 1329 | 2 / 1329 |
| test-side imports (v2.5) | 83.0 | 99.4 | 3 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| class names a test names (v2.5) | 83.0 | 99.4 | 3 | 1 / 2 | 3 / 1493 | 3 / 1493 |
| test helper's own names (v2.5.1) | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| run-varying values (v2.5) | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| docstrings made at import (v2.5) | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| fallback: pytest config change (v2.6.2 table only) | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| fallback: data files (v2.6.2 table only) | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| fallback: unparsable change (v2.6.2 table only) | 83.0 | 99.4 | 3 | 1 / 2 | 4 / 2209 | 4 / 2209 |
| fallback: new/removed source files (v2.6.2 table only) | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| F1 base copy with top-level files (v2.6) | 100.0 | 100.0 | 18 | 1 / 2 | 2 / 1328 | 2 / 1328 |
| F3 module dunders compared (v2.6) | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| F5 test-side import names resolved (v2.6) | 83.0 | 99.4 | 4 | 1 / 2 | 3 / 1491 | 3 / 1491 |
| every v2.6 fix (= v2.5.1's rule) | 100.0 | 100.0 | 18 | 1 / 2 | 2 / 1328 | 2 / 1328 |

## B3 pytest-dev__pytest

4 of 8 items. All on reproduces Track E's v2.6.0 selection in 4 of 4 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 4 of 4.

| Variant (off) | A % tests | A % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| import-time snapshot | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| per-test file records | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| name index (callers, bindings) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallbacks (config, data, syntax, new files) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fixture attribution (map emulated) | 70.0 | 96.9 | 1 | 0 / 0 | 1 / 535 | 1 / 535 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| test-side imports (v2.5) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| class names a test names (v2.5) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| test helper's own names (v2.5.1) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| run-varying values (v2.5) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| docstrings made at import (v2.5) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: pytest config change (v2.6.2 table only) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: data files (v2.6.2 table only) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: unparsable change (v2.6.2 table only) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| fallback: new/removed source files (v2.6.2 table only) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| F1 base copy with top-level files (v2.6) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| F3 module dunders compared (v2.6) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| F5 test-side import names resolved (v2.6) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| every v2.6 fix (= v2.5.1's rule) | 100.0 | 100.0 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |

## B3 sphinx-doc__sphinx

84 of 84 items. All on reproduces Track E's v2.6.0 selection in 83 of 84 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 79 of 84.

| Variant (off) | A % tests | A % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| import-time snapshot | 12.2 | 34.2 | 7 | 20 / 3725 | 20 / 3725 | 20 / 3725 |
| per-test file records | 10.7 | 32.0 | 11 | 15 / 1521 | 15 / 1521 | 15 / 1521 |
| name index (callers, bindings) | 8.2 | 31.2 | 9 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| fallbacks (config, data, syntax, new files) | 8.2 | 31.2 | 9 | 16 / 1715 | 17 / 3340 | 17 / 3340 |
| fixture attribution (map emulated) | 8.0 | 31.2 | 8 | 18 / 1733 | 18 / 1733 | 18 / 1733 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 47 | 12 / 1323 | 12 / 1323 | 12 / 1323 |
| test-side imports (v2.5) | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| class names a test names (v2.5) | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| test helper's own names (v2.5.1) | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| run-varying values (v2.5) | 100.0 | 100.0 | 45 | 12 / 1319 | 12 / 1319 | 12 / 1319 |
| docstrings made at import (v2.5) | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| fallback: pytest config change (v2.6.2 table only) | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| fallback: data files (v2.6.2 table only) | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| fallback: unparsable change (v2.6.2 table only) | 7.9 | 31.0 | 7 | 16 / 1715 | 17 / 3340 | 17 / 3340 |
| fallback: new/removed source files (v2.6.2 table only) | 9.4 | 32.0 | 10 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| F1 base copy with top-level files (v2.6) | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| F3 module dunders compared (v2.6) | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| F5 test-side import names resolved (v2.6) | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |
| every v2.6 fix (= v2.5.1's rule) | 8.2 | 31.2 | 8 | 16 / 1715 | 16 / 1715 | 16 / 1715 |

## B3 sympy__sympy

123 of 123 items. All on reproduces Track E's v2.6.0 selection in 123 of 123 scenario-items (0 without a Track E row); every v2.6 fix off reproduces the stored v2.5.1 entry in 102 of 123.

| Variant (off) | A % tests | A % time | Full suite | Missed, visible rule | Missed | Missed, order-dependent excluded |
|---|---|---|---|---|---|---|
| all on | 1.7 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| import-time snapshot | 1.8 | 3.4 | 17 | 16 / 3369 | 24 / 60927 | 24 / 60927 |
| per-test file records | 1.6 | 3.1 | 32 | 29 / 472 | 30 / 11030 | 30 / 11030 |
| name index (callers, bindings) | 1.7 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| fallbacks (config, data, syntax, new files) | 1.5 | 3.4 | 31 | 8 / 449 | 12 / 41710 | 12 / 41710 |
| fixture attribution (map emulated) | 1.7 | 3.4 | 30 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| traditional rule (PROVISO_MODE=traditional) | 100.0 | 100.0 | 80 | 8 / 12 | 9 / 10570 | 9 / 10570 |
| test-side imports (v2.5) | 1.7 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| class names a test names (v2.5) | 1.5 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| test helper's own names (v2.5.1) | 1.7 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| run-varying values (v2.5) | 1.7 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| docstrings made at import (v2.5) | 1.7 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| fallback: pytest config change (v2.6.2 table only) | 1.7 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| fallback: data files (v2.6.2 table only) | 1.7 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| fallback: unparsable change (v2.6.2 table only) | 1.5 | 3.4 | 29 | 8 / 449 | 12 / 41710 | 12 / 41710 |
| fallback: new/removed source files (v2.6.2 table only) | 1.7 | 4.4 | 34 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| F1 base copy with top-level files (v2.6) | 1.7 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| F3 module dunders compared (v2.6) | 1.7 | 3.4 | 31 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| F5 test-side import names resolved (v2.6) | 1.7 | 3.4 | 32 | 8 / 449 | 9 / 11005 | 9 / 11005 |
| every v2.6 fix (= v2.5.1's rule) | 1.7 | 3.4 | 31 | 8 / 449 | 9 / 11005 | 9 / 11005 |

## Coverage: instances the ablation covers out of those planned (ABLATION_V262_PLAN.md)

| Set | Planned | Covered | Timed out | Not reproducible | Not run |
|---|---|---|---|---|---|
| B1 pvlib | 50 | 50 | 0 | 0 | 0 |
| B1 pygments | 52 | 52 | 0 | 0 | 0 |
| B1 loguru | 50 | 50 | 0 | 0 | 0 |
| B1 datasette | 52 | 52 | 0 | 0 | 0 |
| B1 sqlglot | 52 | 52 | 0 | 0 | 0 |
| B1 pylint | 50 | 50 | 0 | 0 | 0 |
| B1 seaborn | 50 | 50 | 0 | 0 | 0 |
| B1 sympy | 50 | 50 | 0 | 0 | 0 |
| B1 sphinx | 50 | 50 | 0 | 0 | 0 |
| B1 xarray | 50 | 50 | 0 | 0 | 0 |
| B1 dask | 50 | 50 | 0 | 0 | 0 |
| B1 sqlalchemy | 52 | 52 | 0 | 0 | 0 |
| B1b mwaskom__seaborn | 21 | 6 | 0 | 15 | 0 |
| B1b pallets__flask | 10 | 10 | 0 | 0 | 0 |
| B1b pydata__xarray | 107 | 30 | 0 | 77 | 0 |
| B1b pylint-dev__pylint | 40 | 40 | 0 | 0 | 0 |
| B1b pytest-dev__pytest | 7 | 0 | 0 | 0 | 7 |
| B1b sphinx-doc__sphinx | 85 | 85 | 0 | 0 | 0 |
| B1b sympy__sympy | 25 | 25 | 0 | 0 | 0 |
| B1b all | 295 | 196 | 0 | 92 | 7 |
| B3 mwaskom__seaborn | 31 | 31 | 0 | 0 | 0 |
| B3 pallets__flask | 8 | 8 | 0 | 0 | 0 |
| B3 pydata__xarray | 93 | 93 | 0 | 0 | 0 |
| B3 pylint-dev__pylint | 27 | 27 | 0 | 0 | 0 |
| B3 pytest-dev__pytest | 8 | 4 | 0 | 4 | 0 |
| B3 sphinx-doc__sphinx | 84 | 84 | 0 | 0 | 0 |
| B3 sympy__sympy | 123 | 123 | 0 | 0 | 0 |
| B3 all | 374 | 370 | 0 | 4 | 0 |

Timed out (2 h item limit; not in any table):

- none

B1b not reproducible (ABLATION_V262_PLAN.md section 3; not run or not admitted, in no table):

- not reproducible: the map's fixed commit is in no worker tree and the rebuild gives a different commit id: 92: `mwaskom__seaborn-2389`, `mwaskom__seaborn-2457`, `mwaskom__seaborn-2576`, `mwaskom__seaborn-2846`, `mwaskom__seaborn-2946`, `mwaskom__seaborn-2979`, `mwaskom__seaborn-3069`, `mwaskom__seaborn-3187`, `mwaskom__seaborn-3190`, `mwaskom__seaborn-3202`, `mwaskom__seaborn-3216`, `mwaskom__seaborn-3217`, `mwaskom__seaborn-3276`, `mwaskom__seaborn-3394`, `mwaskom__seaborn-3407`, `pydata__xarray-2905`, `pydata__xarray-3114`, `pydata__xarray-3151`, `pydata__xarray-3156`, `pydata__xarray-3159`, `pydata__xarray-3239`, `pydata__xarray-3302`, `pydata__xarray-3305`, `pydata__xarray-3338`, `pydata__xarray-3364`, `pydata__xarray-3406`, `pydata__xarray-3520`, `pydata__xarray-3527`, `pydata__xarray-3631`, `pydata__xarray-3635`, `pydata__xarray-3637`, `pydata__xarray-3649`, `pydata__xarray-3677`, `pydata__xarray-3733`, `pydata__xarray-3905`, `pydata__xarray-3976`, `pydata__xarray-3979`, `pydata__xarray-4075`, `pydata__xarray-4098`, `pydata__xarray-4184`, `pydata__xarray-4339`, `pydata__xarray-4356`, `pydata__xarray-4419`, `pydata__xarray-4423`, `pydata__xarray-4442`, `pydata__xarray-4510`, `pydata__xarray-4683`, `pydata__xarray-4687`, `pydata__xarray-4750`, `pydata__xarray-4758`, `pydata__xarray-4759`, `pydata__xarray-4802`, `pydata__xarray-4819`, `pydata__xarray-4827`, `pydata__xarray-4879`, `pydata__xarray-4911`, `pydata__xarray-4939`, `pydata__xarray-4940`, `pydata__xarray-4966`, `pydata__xarray-4994`, `pydata__xarray-5033`, `pydata__xarray-5126`, `pydata__xarray-5131`, `pydata__xarray-5180`, `pydata__xarray-5187`, `pydata__xarray-5233`, `pydata__xarray-5362`, `pydata__xarray-5365`, `pydata__xarray-5455`, `pydata__xarray-6386`, `pydata__xarray-6394`, `pydata__xarray-6400`, `pydata__xarray-6461`, `pydata__xarray-6548`, `pydata__xarray-6598`, `pydata__xarray-6599`, `pydata__xarray-6601`, `pydata__xarray-6721`, `pydata__xarray-6744`, `pydata__xarray-6798`, `pydata__xarray-6804`, `pydata__xarray-6823`, `pydata__xarray-6857`, `pydata__xarray-6882`, `pydata__xarray-6889`, `pydata__xarray-6971`, `pydata__xarray-6992`, `pydata__xarray-6999`, `pydata__xarray-7019`, `pydata__xarray-7052`, `pydata__xarray-7101`, `pydata__xarray-7105`

The 5 rebuilt B3 pytest cases (ABLATION_V262_PLAN.md section 5), each one's outcome:

- `pytest-dev__pytest-11143::lite/20250515_codartai`: not reproducible: the rebuilt commit id differs from the case's base commit
- `pytest-dev__pytest-11160::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022`: not reproducible: the rebuilt commit id differs from the case's base commit
- `pytest-dev__pytest-11178::test/20240728_sweagent_gpt4o`: not reproducible: the rebuilt commit id differs from the case's base commit
- `pytest-dev__pytest-11217::test/20240820_honeycomb`: not reproducible: the rebuilt commit id differs from the case's base commit
- `pytest-dev__pytest-8428::test/20240820_honeycomb`: admitted (rebuilt commit id equals the base commit; default selection equals the stored default row)

B1b not run (ABLATION_V262_PLAN.md section 4; in no table):

- not run: the original pytest install for the instance's commit is no longer in uv's cache: 7: `pytest-dev__pytest-11125`, `pytest-dev__pytest-11143`, `pytest-dev__pytest-11148`, `pytest-dev__pytest-11160`, `pytest-dev__pytest-11178`, `pytest-dev__pytest-11217`, `pytest-dev__pytest-8428`


How the lanes ran (ABLATION_V262_PLAN.md sections 1-6):

- B1: one lane per project (12).
- B1b: one lane, split by repository (section 1): part lane(s) for sympy__sympy (25 records), after a test on pallets__flask whose records were identical to the single lane's; merged in the serial order, no instance in two sources. The 22 exact rebuilds (section 3) ran in their own lane and were merged after admission.
- B3: one lane until 2026-12-26 06:05Z; then its remaining sympy cases split by whole instance (section 6, user's go 2026-12-26), after a test on one finished case identical to the stored record with the clock fields at, selection_s and e2e_pct ignored: the single lane (restarted once, at a case boundary) and 6 part lanes (lane 1: 8, lane 2: 5, lane 3: 6, lane 4: 8, lane 5: 3, lane 6: 2 records), merged in the serial order, no case in two sources, every part record in the merged file. The 5 rebuilt pytest cases (section 5) ran in their own lane.
- Every lane: nice 19, idle I/O, one CPU, the 2 h item limit.
## What changed against the stored v2.5.1 ablation (B1, every cell that differs)

- B1 pygments, all on: S % tests 0.3 -> 0.4
- B1 pygments, all on: F % time 2.2 -> 2.3
- B1 pygments, per-test file records: S % tests 0.3 -> 0.4
- B1 pygments, name index (callers, bindings): S % tests 0.3 -> 0.4
- B1 pygments, name index (callers, bindings): F % time 2.2 -> 2.3
- B1 pygments, fallbacks (config, data, syntax, new files): S % tests 0.3 -> 0.4
- B1 pygments, fixture attribution (map emulated): S % tests 0.3 -> 0.4
- B1 pygments, fixture attribution (map emulated): F % time 2.2 -> 2.3
- B1 pygments, test-side imports (v2.5): S % tests 0.3 -> 0.4
- B1 pygments, test-side imports (v2.5): F % time 2.2 -> 2.3
- B1 pygments, class names a test names (v2.5): S % tests 0.3 -> 0.4
- B1 pygments, class names a test names (v2.5): F % time 2.2 -> 2.3
- B1 pygments, test helper's own names (v2.5.1): S % tests 0.3 -> 0.4
- B1 pygments, test helper's own names (v2.5.1): F % time 2.2 -> 2.3
- B1 pygments, run-varying values (v2.5): S % tests 0.3 -> 0.4
- B1 pygments, run-varying values (v2.5): F % time 2.2 -> 2.3
- B1 pygments, docstrings made at import (v2.5): S % tests 0.3 -> 0.4
- B1 pygments, docstrings made at import (v2.5): F % time 2.2 -> 2.3
- B1 datasette, all on: S % tests 28.8 -> 57.2
- B1 datasette, all on: S % time 63.7 -> 86.6
- B1 datasette, all on: F % tests 46.5 -> 58.6
- B1 datasette, all on: F % time 76.7 -> 90.6
- B1 datasette, per-test file records: S % tests 28.5 -> 57.4
- B1 datasette, per-test file records: S % time 63.1 -> 86.5
- B1 datasette, per-test file records: F % tests 46.2 -> 58.7
- B1 datasette, per-test file records: F % time 76.5 -> 90.9
- B1 datasette, name index (callers, bindings): S % tests 45.5 -> 58.2
- B1 datasette, name index (callers, bindings): S % time 76.5 -> 90.4
- B1 datasette, name index (callers, bindings): F % tests 58.5 -> 58.7
- B1 datasette, name index (callers, bindings): F % time 86.7 -> 91.2
- B1 datasette, fallbacks (config, data, syntax, new files): S % tests 45.5 -> 58.1
- B1 datasette, fallbacks (config, data, syntax, new files): S % time 76.5 -> 90.4
- B1 datasette, fallbacks (config, data, syntax, new files): F % tests 58.4 -> 58.7
- B1 datasette, fallbacks (config, data, syntax, new files): F % time 86.7 -> 91.1
- B1 datasette, fixture attribution (map emulated): S % tests 21.7 -> 53.6
- B1 datasette, fixture attribution (map emulated): S % time 55.0 -> 85.8
- B1 datasette, fixture attribution (map emulated): F % tests 30.7 -> 58.3
- B1 datasette, fixture attribution (map emulated): F % time 64.8 -> 90.6
- B1 datasette, test-side imports (v2.5): S % tests 28.8 -> 57.2
- B1 datasette, test-side imports (v2.5): S % time 63.7 -> 86.6
- B1 datasette, test-side imports (v2.5): F % tests 46.5 -> 58.6
- B1 datasette, test-side imports (v2.5): F % time 76.7 -> 90.6
- B1 datasette, class names a test names (v2.5): S % tests 28.8 -> 57.2
- B1 datasette, class names a test names (v2.5): S % time 63.7 -> 86.6
- B1 datasette, class names a test names (v2.5): F % tests 46.5 -> 58.6
- B1 datasette, class names a test names (v2.5): F % time 76.7 -> 90.6
- B1 datasette, run-varying values (v2.5): S % tests 28.8 -> 57.2
- B1 datasette, run-varying values (v2.5): S % time 63.7 -> 86.6
- B1 datasette, run-varying values (v2.5): F % tests 46.5 -> 58.6
- B1 datasette, run-varying values (v2.5): F % time 76.7 -> 90.6
- B1 datasette, docstrings made at import (v2.5): S % tests 28.8 -> 57.2
- B1 datasette, docstrings made at import (v2.5): S % time 63.7 -> 86.6
- B1 datasette, docstrings made at import (v2.5): F % tests 46.5 -> 58.6
- B1 datasette, docstrings made at import (v2.5): F % time 76.7 -> 90.6
- B1 pylint, all on: S % tests 8.4 -> 7.9
- B1 pylint, all on: S % time 19.4 -> 18.8
- B1 pylint, all on: F % tests 38.7 -> 38.4
- B1 pylint, all on: F % time 49.3 -> 48.8
- B1 pylint, import-time snapshot: S % tests 23.9 -> 23.6
- B1 pylint, import-time snapshot: S % time 40.0 -> 39.7
- B1 pylint, import-time snapshot: F % tests 43.5 -> 43.0
- B1 pylint, import-time snapshot: F % time 56.0 -> 55.7
- B1 pylint, per-test file records: S % tests 8.4 -> 7.9
- B1 pylint, per-test file records: S % time 19.4 -> 18.8
- B1 pylint, name index (callers, bindings): S % tests 23.9 -> 23.6
- B1 pylint, name index (callers, bindings): S % time 40.0 -> 39.7
- B1 pylint, name index (callers, bindings): F % tests 43.5 -> 43.0
- B1 pylint, name index (callers, bindings): F % time 58.0 -> 57.7
- B1 pylint, name index (callers, bindings): Full suite 7 / 7 -> 6 / 6
- B1 pylint, fallbacks (config, data, syntax, new files): S % tests 8.4 -> 7.9
- B1 pylint, fallbacks (config, data, syntax, new files): S % time 19.4 -> 18.8
- B1 pylint, fallbacks (config, data, syntax, new files): F % tests 31.8 -> 31.5
- B1 pylint, fallbacks (config, data, syntax, new files): F % time 46.4 -> 46.1
- B1 pylint, fixture attribution (map emulated): S % tests 8.4 -> 7.9
- B1 pylint, fixture attribution (map emulated): S % time 19.4 -> 18.8
- B1 pylint, fixture attribution (map emulated): F % tests 38.7 -> 38.4
- B1 pylint, fixture attribution (map emulated): F % time 49.3 -> 48.8
- B1 pylint, test-side imports (v2.5): S % tests 8.4 -> 7.9
- B1 pylint, test-side imports (v2.5): S % time 19.4 -> 18.8
- B1 pylint, test-side imports (v2.5): F % tests 38.7 -> 38.4
- B1 pylint, test-side imports (v2.5): F % time 49.3 -> 48.8
- B1 pylint, class names a test names (v2.5): S % tests 8.4 -> 7.9
- B1 pylint, class names a test names (v2.5): S % time 19.4 -> 18.8
- B1 pylint, class names a test names (v2.5): F % tests 38.7 -> 38.4
- B1 pylint, class names a test names (v2.5): F % time 49.3 -> 48.8
- B1 pylint, test helper's own names (v2.5.1): S % tests 8.4 -> 7.9
- B1 pylint, test helper's own names (v2.5.1): S % time 19.4 -> 18.8
- B1 pylint, test helper's own names (v2.5.1): F % tests 38.7 -> 38.4
- B1 pylint, test helper's own names (v2.5.1): F % time 49.3 -> 48.8
- B1 pylint, run-varying values (v2.5): S % tests 8.4 -> 7.9
- B1 pylint, run-varying values (v2.5): S % time 19.4 -> 18.8
- B1 pylint, run-varying values (v2.5): F % tests 38.7 -> 38.4
- B1 pylint, run-varying values (v2.5): F % time 49.3 -> 48.8
- B1 pylint, docstrings made at import (v2.5): S % tests 8.4 -> 7.9
- B1 pylint, docstrings made at import (v2.5): S % time 19.4 -> 18.8
- B1 pylint, docstrings made at import (v2.5): F % tests 38.7 -> 38.4
- B1 pylint, docstrings made at import (v2.5): F % time 49.3 -> 48.8
- B1 seaborn, all on: S % tests 10.2 -> 10.3
- B1 seaborn, all on: S % time 12.1 -> 12.3
- B1 seaborn, per-test file records: S % tests 10.2 -> 10.3
- B1 seaborn, per-test file records: S % time 12.1 -> 12.3
- B1 seaborn, name index (callers, bindings): S % tests 10.2 -> 10.3
- B1 seaborn, name index (callers, bindings): S % time 12.3 -> 13.7
- B1 seaborn, fallbacks (config, data, syntax, new files): S % tests 10.2 -> 10.3
- B1 seaborn, fallbacks (config, data, syntax, new files): S % time 12.1 -> 12.3
- B1 seaborn, fixture attribution (map emulated): S % tests 10.2 -> 10.3
- B1 seaborn, fixture attribution (map emulated): S % time 12.1 -> 12.3
- B1 seaborn, test-side imports (v2.5): S % tests 10.2 -> 10.3
- B1 seaborn, test-side imports (v2.5): S % time 12.1 -> 12.3
- B1 seaborn, class names a test names (v2.5): S % tests 10.2 -> 10.3
- B1 seaborn, class names a test names (v2.5): S % time 12.1 -> 12.3
- B1 seaborn, test helper's own names (v2.5.1): S % tests 10.2 -> 10.3
- B1 seaborn, test helper's own names (v2.5.1): S % time 12.1 -> 12.3
- B1 seaborn, run-varying values (v2.5): S % tests 10.2 -> 10.3
- B1 seaborn, run-varying values (v2.5): S % time 12.1 -> 12.3
- B1 seaborn, docstrings made at import (v2.5): S % tests 10.2 -> 10.3
- B1 seaborn, docstrings made at import (v2.5): S % time 12.1 -> 12.3
- B1 sphinx, all on: F % tests 11.4 -> 11.5
- B1 sphinx, name index (callers, bindings): S % tests 14.1 -> 13.8
- B1 sphinx, name index (callers, bindings): F % tests 18.0 -> 17.1
- B1 sphinx, name index (callers, bindings): Full suite 9 / 10 -> 8 / 9
- B1 sphinx, fallbacks (config, data, syntax, new files): S % tests 11.1 -> 11.2
- B1 sphinx, fallbacks (config, data, syntax, new files): F % tests 11.4 -> 11.5
- B1 sphinx, fixture attribution (map emulated): F % tests 11.4 -> 11.5
- B1 sphinx, test-side imports (v2.5): F % tests 11.4 -> 11.5
- B1 sphinx, class names a test names (v2.5): F % tests 11.4 -> 11.5
- B1 sphinx, test helper's own names (v2.5.1): F % tests 11.4 -> 11.5
- B1 sphinx, run-varying values (v2.5): S % tests 39.6 -> 100.0
- B1 sphinx, run-varying values (v2.5): S % time 92.3 -> 100.0
- B1 sphinx, run-varying values (v2.5): F % tests 39.7 -> 100.0
- B1 sphinx, run-varying values (v2.5): F % time 92.4 -> 100.0
- B1 sphinx, run-varying values (v2.5): Full suite 4 / 5 -> 45 / 46
- B1 sphinx, run-varying values (v2.5): Missed 3 / 3 -> 0 / 0
- B1 sphinx, docstrings made at import (v2.5): F % tests 11.4 -> 11.5
- B1 xarray, run-varying values (v2.5): S % tests 11.0 -> 11.1
- B1 dask, all on: Full suite 11 / 11 -> 12 / 12
- B1 dask, per-test file records: Full suite 11 / 11 -> 12 / 12
- B1 dask, name index (callers, bindings): Full suite 11 / 11 -> 12 / 12
- B1 dask, fallbacks (config, data, syntax, new files): Full suite 11 / 11 -> 12 / 12
- B1 dask, test-side imports (v2.5): Full suite 11 / 11 -> 12 / 12
- B1 dask, class names a test names (v2.5): Full suite 11 / 11 -> 12 / 12
- B1 dask, test helper's own names (v2.5.1): Full suite 11 / 11 -> 12 / 12
- B1 dask, run-varying values (v2.5): Full suite 27 / 27 -> 28 / 28
- B1 dask, docstrings made at import (v2.5): Full suite 11 / 11 -> 12 / 12
- B1 sqlalchemy, all on: S % tests 0.2 -> 12.7
- B1 sqlalchemy, all on: S % time 2.0 -> 2.6
- B1 sqlalchemy, all on: F % tests 0.7 -> 14.6
- B1 sqlalchemy, all on: F % time 2.3 -> 2.7
- B1 sqlalchemy, all on: Full suite 0 / 0 -> 10 / 10
- B1 sqlalchemy, import-time snapshot: S % tests 0.2 -> 15.5
- B1 sqlalchemy, import-time snapshot: S % time 2.0 -> 18.1
- B1 sqlalchemy, import-time snapshot: F % tests 0.7 -> 16.7
- B1 sqlalchemy, import-time snapshot: F % time 2.3 -> 18.1
- B1 sqlalchemy, import-time snapshot: Full suite 0 / 0 -> 11 / 11
- B1 sqlalchemy, per-test file records: S % tests 0.2 -> 12.7
- B1 sqlalchemy, per-test file records: S % time 2.0 -> 2.6
- B1 sqlalchemy, per-test file records: F % tests 0.7 -> 14.6
- B1 sqlalchemy, per-test file records: F % time 2.3 -> 2.7
- B1 sqlalchemy, per-test file records: Full suite 0 / 0 -> 10 / 10
- B1 sqlalchemy, name index (callers, bindings): S % tests 0.2 -> 12.7
- B1 sqlalchemy, name index (callers, bindings): S % time 2.0 -> 2.6
- B1 sqlalchemy, name index (callers, bindings): F % tests 0.7 -> 14.6
- B1 sqlalchemy, name index (callers, bindings): F % time 2.3 -> 2.7
- B1 sqlalchemy, name index (callers, bindings): Full suite 0 / 0 -> 10 / 10
- B1 sqlalchemy, fallbacks (config, data, syntax, new files): S % tests 0.2 -> 12.7
- B1 sqlalchemy, fallbacks (config, data, syntax, new files): S % time 2.0 -> 2.6
- B1 sqlalchemy, fallbacks (config, data, syntax, new files): F % tests 0.7 -> 14.6
- B1 sqlalchemy, fallbacks (config, data, syntax, new files): F % time 2.3 -> 2.7
- B1 sqlalchemy, fallbacks (config, data, syntax, new files): Full suite 0 / 0 -> 10 / 10
- B1 sqlalchemy, fixture attribution (map emulated): S % tests 0.2 -> 10.3
- B1 sqlalchemy, fixture attribution (map emulated): S % time 2.0 -> 2.6
- B1 sqlalchemy, fixture attribution (map emulated): F % tests 0.7 -> 11.6
- B1 sqlalchemy, fixture attribution (map emulated): F % time 2.3 -> 2.7
- B1 sqlalchemy, fixture attribution (map emulated): Full suite 0 / 0 -> 5 / 5
- B1 sqlalchemy, traditional rule (PROVISO_MODE=traditional): S % tests 0.2 -> 100.0
- B1 sqlalchemy, traditional rule (PROVISO_MODE=traditional): S % time 2.0 -> 100.0
- B1 sqlalchemy, traditional rule (PROVISO_MODE=traditional): F % tests 0.7 -> 100.0
- B1 sqlalchemy, traditional rule (PROVISO_MODE=traditional): F % time 2.3 -> 100.0
- B1 sqlalchemy, traditional rule (PROVISO_MODE=traditional): Full suite 0 / 0 -> 37 / 37
- B1 sqlalchemy, test-side imports (v2.5): S % tests 0.2 -> 12.7
- B1 sqlalchemy, test-side imports (v2.5): S % time 2.0 -> 2.6
- B1 sqlalchemy, test-side imports (v2.5): F % tests 0.7 -> 14.6
- B1 sqlalchemy, test-side imports (v2.5): F % time 2.3 -> 2.7
- B1 sqlalchemy, test-side imports (v2.5): Full suite 0 / 0 -> 10 / 10
- B1 sqlalchemy, class names a test names (v2.5): S % tests 0.2 -> 8.6
- B1 sqlalchemy, class names a test names (v2.5): S % time 2.0 -> 2.6
- B1 sqlalchemy, class names a test names (v2.5): F % tests 0.7 -> 14.6
- B1 sqlalchemy, class names a test names (v2.5): F % time 2.3 -> 2.7
- B1 sqlalchemy, class names a test names (v2.5): Full suite 0 / 0 -> 10 / 10
- B1 sqlalchemy, test helper's own names (v2.5.1): S % tests 0.2 -> 12.7
- B1 sqlalchemy, test helper's own names (v2.5.1): S % time 2.0 -> 2.6
- B1 sqlalchemy, test helper's own names (v2.5.1): F % tests 0.7 -> 14.6
- B1 sqlalchemy, test helper's own names (v2.5.1): F % time 2.3 -> 2.7
- B1 sqlalchemy, test helper's own names (v2.5.1): Full suite 0 / 0 -> 10 / 10
- B1 sqlalchemy, run-varying values (v2.5): S % tests 0.2 -> 100.0
- B1 sqlalchemy, run-varying values (v2.5): S % time 2.0 -> 100.0
- B1 sqlalchemy, run-varying values (v2.5): F % tests 0.7 -> 100.0
- B1 sqlalchemy, run-varying values (v2.5): F % time 2.3 -> 100.0
- B1 sqlalchemy, run-varying values (v2.5): Full suite 0 / 0 -> 35 / 35
- B1 sqlalchemy, docstrings made at import (v2.5): S % tests 0.2 -> 12.7
- B1 sqlalchemy, docstrings made at import (v2.5): S % time 2.0 -> 2.6
- B1 sqlalchemy, docstrings made at import (v2.5): F % tests 0.7 -> 14.6
- B1 sqlalchemy, docstrings made at import (v2.5): F % time 2.3 -> 2.7
- B1 sqlalchemy, docstrings made at import (v2.5): Full suite 0 / 0 -> 9 / 9

