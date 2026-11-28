> PARTIAL, status check 20261128T1425Z: pairs scored by both versions so far (sqlglot 52 of 52, pygments 21 of 52); loguru, datasette and B1b not yet scored. The final report will be results/v25/volatile_rescore.md.

# PARTIAL status 14:25Z: v2.5 (PROVISO_OFF=mprecord) vs v2.3.2, pairs scored by both so far

Selections of `v25` against the stored `v232k` ones, from each item's saved map (selection only). `research/v2/rescore_v232.py vreport`.

| Set | Project | Items (pair x scenario) | Identical | Differ | Tests added (sum) | Tests removed (sum) | Missed failing tests, v232k | Missed, v25 | Errors |
|---|---|---|---|---|---|---|---|---|---|
| b1 | pygments | 42 | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | sqlglot | 104 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |

Reproduction (v232k recomputed = the row's stored v2.3.2 size): 0 mismatches

## Blockers: a confirmed failing test not selected by v25 (0)

None: every confirmed failing test is still selected.

## Items whose selection differs (0)

| Set | Project | Pair | Scenario | Tests added | Tests removed | Values only in the old comparison | Values only in the new | Changed values old / new | Reason old / new |
|---|---|---|---|---|---|---|---|---|---|
