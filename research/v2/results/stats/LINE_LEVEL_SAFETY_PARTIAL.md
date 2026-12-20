This is an estimate that borrows testmon's line data; it is not a ValueRTS result (PLAN.md 10b). Exploratory, decided after results were seen (PLAN.md section 10).

# Line-level estimate: safety

_Exploratory, decided after results were seen (PLAN.md section 10)._

**Partial, large projects pending** (the main-slice rows: B1 sympy, sqlalchemy, dask, xarray; B1b and B3 sympy).

Scenarios traced: 812; left out (not reproduced): 0 (0.00%).

## Complete cases

| Bench | Scenario | Breaking cases traced | Complete: v2.6.0 default | main | strict | line-level estimate | (original rule: default / main / strict / line) |
|---|---|---|---|---|---|---|---|
| B1 | F | 10 | 10 | 10 | 10 | 10 | 10 / 10 / 10 / 10 |
| B1 | S | 83 | 80 | 80 | 80 | 80 | 80 / 80 / 80 / 80 |

## Failing tests the estimate drops: 0


