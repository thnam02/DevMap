# Warm base round 2: one pair per project (warm_pairs2.py)

2 of 18 projects. All four cache files byte-identical to v2.6.1's: 2. First selection after recording does none of the three steps: 2. Selection equal to v2.6.1's: 2.

| project | pair | importstate_base.json | import_funcs.json | lookup_patterns.json | names_index3.json | base samples | import-only passes | analyses | selection equal |
|---|---|---|---|---|---|---|---|---|---|
| loguru | 06e0d3adfe | identical | identical | identical | identical | 0 | 0 | 0 | yes |
| s3transfer | 077dddd830 | identical | identical | identical | identical | 0 | 0 | 0 | yes |

## Seconds added to recording, per step (PC, loaded with B1c runs; the paper's figures come from the quiet block)

| project | recording with warming | base snapshot | import-only pass | per-base analyses | all three | first selection |
|---|---|---|---|---|---|---|
| loguru | 48.3 | 1.36 | 0.27 | 0.27 | 1.91 | 0.44 |
| s3transfer | 24.3 | 2.00 | 0.26 | 0.17 | 2.44 | 0.94 |

Median of all three: 2.2 s.
