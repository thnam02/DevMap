# Precise readers of a changed import-time value

_Exploratory, decided after results were seen (PLAN.md section 10)._

Main variant: aliases and callers kept, readers recognised by compiled loads; strict: callers dropped (PLAN.md 10c). The line-level column is section 10b's estimate (borrows testmon's line data).

## 1. Safety (first)

| Bench | Scenario | Breaking cases traced | Complete: v2.6.0 default | main | strict | line-level estimate | (original rule: default / main / strict / line) |
|---|---|---|---|---|---|---|---|
| B1 | F | 18 | 18 | 18 | 18 | 18 | 18 / 18 / 18 / 18 |
| B1 | S | 116 | 113 | 113 | 113 | 113 | 113 / 113 / 113 / 113 |
| B1b | R | 175 | 175 | 175 | 175 | 175 | 175 / 175 / 175 / 175 |
| B3 | A | 321 | 297 | 297 | 296 | 295 | 294 / 294 / 293 / 292 |

Failing tests dropped: main 0, strict 6 (listed in PRECISE_READERS_SAFETY.md).

## 2. Test-time share against testmon (A2, PLAN.md 2 and 4)

| Bench | Scenario | Variant | n | ValueRTS mean / median | testmon mean / median | lower / equal / higher | p |
|---|---|---|---|---|---|---|---|
| B1 | F | default | 608 | 38.0% / 20.0% | 42.2% / 26.4% | 235 / 81 / 292 | 0.5745110640130187 |
| B1 | F | main | 608 | 38.0% / 20.0% | 42.2% / 26.4% | 235 / 81 / 292 | 0.5698431210846726 |
| B1 | F | strict | 608 | 37.5% / 19.8% | 42.2% / 26.4% | 237 / 82 / 289 | 0.41200367753838674 |
| B1 | F | line | 608 | 37.8% / 19.7% | 42.2% / 26.4% | 243 / 84 / 281 | 0.25628001522032606 |
| B1 | S | default | 608 | 34.5% / 15.1% | 39.5% / 20.1% | 239 / 86 / 283 | 0.32150748106997507 |
| B1 | S | main | 608 | 34.5% / 15.1% | 39.5% / 20.1% | 239 / 86 / 283 | 0.3172785337406251 |
| B1 | S | strict | 608 | 34.0% / 14.9% | 39.5% / 20.1% | 241 / 87 / 280 | 0.21133661122683778 |
| B1 | S | line | 608 | 34.3% / 14.7% | 39.5% / 20.1% | 248 / 90 / 270 | 0.10735255721819208 |
| B1b | R | default | 183 | 43.5% / 27.6% | 46.1% / 37.1% | 94 / 27 / 62 | 0.006822506266772664 |
| B1b | R | main | 183 | 43.4% / 27.6% | 46.1% / 37.1% | 95 / 27 / 61 | 0.005067646465995071 |
| B1b | R | strict | 183 | 41.5% / 26.7% | 46.1% / 37.1% | 99 / 27 / 57 | 0.00047176038656654814 |
| B1b | R | line | 183 | 43.3% / 27.6% | 46.1% / 37.1% | 96 / 27 / 60 | 0.0033121701841475272 |
| B3 | A | default | 288 | 40.0% / 23.5% | 37.2% / 23.9% | 117 / 24 / 147 | 0.1314693260205051 |
| B3 | A | main | 288 | 39.7% / 22.5% | 37.2% / 23.9% | 118 / 24 / 146 | 0.181286822328648 |
| B3 | A | strict | 288 | 39.3% / 22.0% | 37.2% / 23.9% | 120 / 24 / 144 | 0.2741295774964736 |
| B3 | A | line | 288 | 39.5% / 20.3% | 37.2% / 23.9% | 123 / 25 / 140 | 0.607055258690072 |

## 3. By kind of change

| Bench | Kind of change | n | default mean / median | main | strict | line-level |
|---|---|---|---|---|---|---|
| B1 F | both | 257 | 50.2% / 44.7% | 50.2% / 44.7% | 49.1% / 36.5% | 50.0% / 44.7% |
| B1 F | docstring/formatting only | 11 | 21.1% / 2.1% | 21.1% / 2.1% | 21.1% / 2.1% | 21.1% / 2.1% |
| B1 F | function body only | 197 | 31.6% / 15.6% | 31.6% / 15.6% | 31.6% / 15.6% | 31.2% / 14.8% |
| B1 F | import-time only | 115 | 26.0% / 5.6% | 26.0% / 5.6% | 25.9% / 5.6% | 26.0% / 5.6% |
| B1 F | no package source file | 28 | 26.5% / 5.7% | 26.5% / 5.7% | 26.5% / 5.7% | 26.5% / 5.7% |
| B1 S | both | 257 | 48.1% / 33.7% | 48.0% / 33.7% | 46.9% / 31.3% | 47.8% / 33.4% |
| B1 S | docstring/formatting only | 11 | 2.4% / 0.0% | 2.4% / 0.0% | 2.4% / 0.0% | 2.4% / 0.0% |
| B1 S | function body only | 197 | 29.6% / 13.3% | 29.6% / 13.3% | 29.6% / 13.3% | 29.2% / 12.5% |
| B1 S | import-time only | 115 | 22.1% / 2.7% | 22.1% / 2.7% | 22.0% / 2.7% | 22.1% / 2.7% |
| B1 S | no package source file | 28 | 7.6% / 0.0% | 7.6% / 0.0% | 7.6% / 0.0% | 7.6% / 0.0% |
| B1b R | both | 74 | 61.4% / 72.0% | 61.2% / 72.0% | 57.0% / 55.7% | 61.4% / 72.0% |
| B1b R | function body only | 95 | 30.4% / 15.0% | 30.4% / 15.0% | 30.4% / 15.0% | 30.1% / 15.0% |
| B1b R | import-time only | 15 | 41.6% / 30.4% | 41.6% / 30.4% | 39.7% / 30.4% | 41.6% / 30.4% |
| B3 A | not classified | 321 | 45.6% / 28.9% | 45.4% / 27.6% | 45.0% / 27.4% | 45.2% / 28.9% |

## 4. Per project

| Bench | Project | n | default median | main median | strict median | line-level median |
|---|---|---|---|---|---|---|
| B1 F | dask | 50 | 27.6% | 27.6% | 27.6% | 27.5% |
| B1 F | datasette | 52 | 90.6% | 90.6% | 90.6% | 90.6% |
| B1 F | loguru | 50 | 36.3% | 36.3% | 36.3% | 36.3% |
| B1 F | pvlib | 50 | 1.0% | 1.0% | 0.9% | 1.0% |
| B1 F | pygments | 52 | 2.3% | 2.3% | 2.3% | 2.3% |
| B1 F | pylint | 50 | 48.8% | 48.8% | 48.8% | 48.8% |
| B1 F | seaborn | 50 | 25.1% | 25.1% | 25.1% | 25.1% |
| B1 F | sphinx | 50 | 20.6% | 20.6% | 20.3% | 20.4% |
| B1 F | sqlalchemy | 52 | 2.7% | 2.7% | 2.7% | 2.5% |
| B1 F | sqlglot | 52 | 71.7% | 71.7% | 71.7% | 71.7% |
| B1 F | sympy | 50 | 4.2% | 4.2% | 4.2% | 4.2% |
| B1 F | xarray | 50 | 26.3% | 26.3% | 21.4% | 26.3% |
| B1 S | dask | 50 | 24.4% | 24.4% | 24.4% | 24.2% |
| B1 S | datasette | 52 | 86.6% | 86.6% | 86.6% | 86.5% |
| B1 S | loguru | 50 | 16.2% | 16.2% | 16.2% | 16.2% |
| B1 S | pvlib | 50 | 0.3% | 0.3% | 0.3% | 0.3% |
| B1 S | pygments | 52 | 1.9% | 1.9% | 1.9% | 1.9% |
| B1 S | pylint | 50 | 18.8% | 18.8% | 18.8% | 18.3% |
| B1 S | seaborn | 50 | 12.3% | 12.3% | 12.3% | 12.3% |
| B1 S | sphinx | 50 | 20.3% | 20.3% | 20.2% | 20.1% |
| B1 S | sqlalchemy | 52 | 2.6% | 2.6% | 2.6% | 2.4% |
| B1 S | sqlglot | 52 | 70.9% | 70.9% | 70.9% | 70.9% |
| B1 S | sympy | 50 | 4.2% | 4.2% | 4.2% | 4.2% |
| B1 S | xarray | 50 | 15.8% | 15.8% | 13.3% | 15.8% |
| B1b R | mwaskom__seaborn | 21 | 3.8% | 3.8% | 3.8% | 3.8% |
| B1b R | pallets__flask | 10 | 74.4% | 74.4% | 74.4% | 74.4% |
| B1b R | pydata__xarray | 107 | 11.8% | 11.8% | 10.4% | 11.8% |
| B1b R | pylint-dev__pylint | 40 | 99.5% | 99.5% | 99.5% | 99.5% |
| B1b R | pytest-dev__pytest | 7 | 100.0% | 100.0% | 100.0% | 100.0% |
| B1b R | sphinx-doc__sphinx | 85 | 34.1% | 34.1% | 30.9% | 34.1% |
| B1b R | sympy__sympy | 25 | 1.5% | 1.5% | 1.5% | 1.5% |
| B3 A | mwaskom__seaborn | 31 | 4.2% | 4.2% | 4.2% | 4.2% |
| B3 A | pydata__xarray | 93 | 41.1% | 41.1% | 41.1% | 41.1% |
| B3 A | pylint-dev__pylint | 27 | 99.4% | 99.4% | 99.4% | 99.4% |
| B3 A | pytest-dev__pytest | 8 | 67.1% | 67.1% | 67.1% | 67.1% |
| B3 A | sphinx-doc__sphinx | 83 | 31.4% | 31.4% | 31.4% | 31.0% |
| B3 A | sympy__sympy | 123 | 3.4% | 3.4% | 3.4% | 3.4% |

## 5. Ten largest savings (main) and ten rows with import-time keys and none

- B3 A sympy__sympy sympy__sympy: 95.6% -> 20.7%
- B1 S sphinx 465b758a35f6: 100.0% -> 94.3%
- B1 F sphinx 465b758a35f6: 100.0% -> 94.3%
- B1b R pydata__xarray pydata__xarr: 94.0% -> 88.4%
- B1b R pydata__xarray pydata__xarr: 100.0% -> 94.5%
- B1 S pvlib b8c56c5e725e: 27.9% -> 27.2%
- B1 F pvlib b8c56c5e725e: 27.9% -> 27.2%
- B1 S sphinx f1941789674e: 22.1% -> 21.5%
- B1 F sphinx f1941789674e: 22.3% -> 21.7%
- B1b R sympy__sympy sympy__sympy: 0.5% -> 0.3%

- B1 S datasette 8e17729ff3cd: 100.0% (no saving)
- B1 F datasette 8e17729ff3cd: 100.0% (no saving)
- B1 F datasette 05ca128c0286: 100.0% (no saving)
- B1 F datasette 9bce2eec7c2b: 100.0% (no saving)
- B1 S datasette d334539a1e2d: 100.0% (no saving)
- B1 F datasette d334539a1e2d: 100.0% (no saving)
- B1 S loguru f3830e1cc6e2: 100.0% (no saving)
- B1 F loguru f3830e1cc6e2: 100.0% (no saving)
- B1 S pygments d3441d00a334: 100.0% (no saving)
- B1 F pygments d3441d00a334: 100.0% (no saving)

Fallbacks to v2.6.0's rule, per changed key: {'dynamic access (getattr)': 1548, 'dynamic access (__dict__,getattr)': 270, 'dunder (F3)': 1808, 'dynamic access (__dict__)': 724, 'dynamic access (vars)': 44, 'dynamic access (globals)': 10, 'dynamic access (__dict__,getattr,vars)': 16, 'dynamic access (getattr,globals)': 46, 'dynamic access (getattr,vars)': 12}; rows with keys whose base import failed (static bindings only): 0.

Left out (not reproduced): 8 of 1884.

- B3 pallets__flask pallets__fla A: Track E selection missing
- B3 pallets__flask pallets__fla A: Track E selection missing
- B3 pallets__flask pallets__fla A: Track E selection missing
- B3 pallets__flask pallets__fla A: Track E selection missing
- B3 pallets__flask pallets__fla A: Track E selection missing
- B3 pallets__flask pallets__fla A: Track E selection missing
- B3 pallets__flask pallets__fla A: Track E selection missing
- B3 pallets__flask pallets__fla A: Track E selection missing

