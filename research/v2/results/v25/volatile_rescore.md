# Safety re-score with v2.5's snapshot comparison (PROVISO_OFF=mprecord) against v2.3.2

Selections of `v25` against the stored `v232k` ones, from each item's saved map (selection only). `research/v2/rescore_v232.py vreport`.

| Set | Project | Items (pair x scenario) | Identical | Differ | Tests added (sum) | Tests removed (sum) | Missed failing tests, v232k | Missed, v25 | Errors |
|---|---|---|---|---|---|---|---|---|---|
| b1 | datasette | 104 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | loguru | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | pygments | 104 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | sqlglot | 104 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |

Reproduction (v232k recomputed = the row's stored v2.3.2 size): 0 mismatches

## Blockers: a confirmed failing test not selected by v25 (0)

None: every confirmed failing test is still selected.

## Items whose selection differs (0)

| Set | Project | Pair | Scenario | Tests added | Tests removed | Values only in the old comparison | Values only in the new | Changed values old / new | Reason old / new |
|---|---|---|---|---|---|---|---|---|---|
