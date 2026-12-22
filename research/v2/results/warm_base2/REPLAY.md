# Warm base round 2: full replay against the stored v2.6.0 selections (warm_replay.py, WB_ROUND=2)

Branch src: 47a4243395ab, fb7ac59b99a2. No figure here is a timing-table figure.

| Benchmark | rows | of | identical | differ | no stored selection | errors | first selection did none of the three steps |
|---|---|---|---|---|---|---|---|
| b1 | 1216 | 1216 | 1215 | 1 | 0 | 0 | 1216 |
| b1b | 295 | 295 | 295 | 0 | 0 | 0 | 295 |
| b3 | 374 | 374 | 365 | 1 | 8 | 0 | 374 |
| heldout | 600 | 600 | 600 | 0 | 0 | 0 | 600 |

Rows that differ or failed:

- b1 dask 279448836b98421d1487ff8ad6e704164ebf3b5c F: selected 17156, stored 1737
- b3 sphinx-doc__sphinx sphinx-doc__sphinx-11503::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022 A: selected 36, stored 135

| Benchmark | project | machine | items | base snapshot, median s | import-only pass | per-base analyses | all three |
|---|---|---|---|---|---|---|---|
| b1 | dask | cloud | 50 | 36.0 | 3.8 | 8.8 | 47.5 |
| b1 | datasette | cloud | 52 | 9.4 | 1.7 | 1.8 | 13.5 |
| b1 | loguru | cloud | 50 | 1.0 | 0.2 | 0.3 | 1.4 |
| b1 | pvlib | cloud | 50 | 7.4 | 1.6 | 1.3 | 10.2 |
| b1 | pygments | cloud | 52 | 17.5 | 1.0 | 5.6 | 24.1 |
| b1 | pylint | pc | 50 | 7.8 | 0.5 | 1.8 | 10.1 |
| b1 | seaborn | cloud | 50 | 27.8 | 5.2 | 1.3 | 34.6 |
| b1 | sphinx | cloud | 50 | 22.0 | 2.4 | 5.3 | 30.0 |
| b1 | sqlalchemy | cloud | 52 | 21.3 | 1.7 | 8.9 | 32.5 |
| b1 | sqlglot | cloud | 52 | 17.6 | 1.2 | 5.4 | 24.5 |
| b1 | sympy | cloud | 50 | 102.7 | 3.8 | 45.8 | 157.2 |
| b1 | xarray | cloud | 50 | 15.8 | 1.6 | 8.3 | 26.3 |
| b1b | mwaskom__seaborn | cloud | 21 | 8.0 | 1.8 | 1.2 | 11.4 |
| b1b | pallets__flask | cloud | 10 | 4.4 | 0.5 | 0.4 | 5.2 |
| b1b | pydata__xarray | cloud | 107 | 12.5 | 1.3 | 4.3 | 18.7 |
| b1b | pylint-dev__pylint | cloud | 40 | 41.6 | 1.3 | 2.4 | 45.4 |
| b1b | pytest-dev__pytest | cloud | 7 | 3.4 | 0.7 | 1.8 | 5.5 |
| b1b | sphinx-doc__sphinx | cloud | 85 | 15.2 | 1.5 | 5.5 | 21.2 |
| b1b | sympy__sympy | cloud | 25 | 113.1 | 3.6 | 40.6 | 158.6 |
| b3 | mwaskom__seaborn | cloud | 31 | 10.3 | 2.0 | 1.6 | 14.2 |
| b3 | pallets__flask | cloud | 8 | 4.4 | 0.6 | 0.4 | 5.5 |
| b3 | pydata__xarray | cloud | 93 | 12.9 | 1.3 | 5.1 | 19.7 |
| b3 | pylint-dev__pylint | cloud | 27 | 42.9 | 1.3 | 2.1 | 46.0 |
| b3 | pytest-dev__pytest | cloud | 8 | 4.2 | 0.7 | 2.1 | 7.0 |
| b3 | sphinx-doc__sphinx | cloud | 84 | 13.1 | 1.5 | 4.7 | 19.2 |
| b3 | sympy__sympy | cloud | 123 | 109.5 | 4.0 | 45.1 | 159.5 |
| heldout | boto3 | cloud | 50 | 4.0 | 0.8 | 0.4 | 5.1 |
| heldout | fsspec | cloud | 50 | 7.5 | 0.8 | 2.1 | 10.2 |
| heldout | networkx | cloud | 50 | 3.7 | 0.6 | 6.3 | 10.8 |
| heldout | packaging | cloud | 50 | 1.4 | 0.2 | 0.5 | 2.2 |
| heldout | s3transfer | cloud | 50 | 2.7 | 0.5 | 0.2 | 3.6 |
| heldout | urllib3 | cloud | 50 | 0.8 | 0.1 | 0.4 | 1.3 |
