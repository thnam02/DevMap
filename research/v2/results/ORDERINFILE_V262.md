# Order-in-file mode: proviso-v2.6.2 against the stored v2.6.0+order rows

Written 2026-12-26 22:51Z by `research/v2/orderinfile_cmp.py`. New rows: `research/v2/v262_rerun.py` (Track E's v26_rerun.py with proviso-v2.6.2, PROVISO_FIX=default,F2, stored recordings only). Old rows: Track E's rerun-v2.6.0-orderinfile (proviso-v2.6.0). Compared: ValueRTS's entry per scenario, the raw order-in-file selection, the every-switch-off entry, the reason fields, the visible rule, status, the v2.5.1 check and B3's summary; the clock fields (selection_s, selection_cold_s, e2e_pct, e2e_cold_pct) and run metadata are left out.

| Benchmark | Old rows | Compared | Identical | Differ | Not yet replayed |
|---|---|---|---|---|---|
| B1 | 608 | 608 | 608 | 0 | 0 |
| held-out | 300 | 300 | 300 | 0 | 0 |
| B1B | 295 | 174 | 174 | 0 | 121 |
| B3 | 366 | 361 | 361 | 0 | 5 |

## Coverage and result per set

| Set | Planned | Recorded | Not reproducible | Not run | In no group | Equal to the stored row | Differ |
|---|---|---|---|---|---|---|---|
| B1 dask | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| B1 datasette | 52 | 52 | 0 | 0 | 0 | 52 of 52 | 0 |
| B1 loguru | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| B1 pvlib | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| B1 pygments | 52 | 52 | 0 | 0 | 0 | 52 of 52 | 0 |
| B1 pylint | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| B1 seaborn | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| B1 sphinx | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| B1 sqlalchemy | 52 | 52 | 0 | 0 | 0 | 52 of 52 | 0 |
| B1 sqlglot | 52 | 52 | 0 | 0 | 0 | 52 of 52 | 0 |
| B1 sympy | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| B1 xarray | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| held-out boto3 | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| held-out fsspec | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| held-out networkx | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| held-out packaging | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| held-out s3transfer | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| held-out urllib3 | 50 | 50 | 0 | 0 | 0 | 50 of 50 | 0 |
| B1B | 295 | 174 | 92 | 29 | 0 | 174 of 174 | 0 |
| B3 | 374 | 369 | 4 | 1 | 0 | 361 of 361 | 0 |

Cases without a replay row, by reason:

- B1B, not reproducible: the map's fixed commit is in no worker tree and the rebuild gives a different commit id: 92: `mwaskom__seaborn-2389`, `mwaskom__seaborn-2457`, `mwaskom__seaborn-2576`, `mwaskom__seaborn-2846`, `mwaskom__seaborn-2946`, `mwaskom__seaborn-2979`, `mwaskom__seaborn-3069`, `mwaskom__seaborn-3187`, `mwaskom__seaborn-3190`, `mwaskom__seaborn-3202`, `mwaskom__seaborn-3216`, `mwaskom__seaborn-3217`, `mwaskom__seaborn-3276`, `mwaskom__seaborn-3394`, `mwaskom__seaborn-3407`, `pydata__xarray-2905`, `pydata__xarray-3114`, `pydata__xarray-3151`, `pydata__xarray-3156`, `pydata__xarray-3159`, `pydata__xarray-3239`, `pydata__xarray-3302`, `pydata__xarray-3305`, `pydata__xarray-3338`, `pydata__xarray-3364`, `pydata__xarray-3406`, `pydata__xarray-3520`, `pydata__xarray-3527`, `pydata__xarray-3631`, `pydata__xarray-3635`, `pydata__xarray-3637`, `pydata__xarray-3649`, `pydata__xarray-3677`, `pydata__xarray-3733`, `pydata__xarray-3905`, `pydata__xarray-3976`, `pydata__xarray-3979`, `pydata__xarray-4075`, `pydata__xarray-4098`, `pydata__xarray-4184`, `pydata__xarray-4339`, `pydata__xarray-4356`, `pydata__xarray-4419`, `pydata__xarray-4423`, `pydata__xarray-4442`, `pydata__xarray-4510`, `pydata__xarray-4683`, `pydata__xarray-4687`, `pydata__xarray-4750`, `pydata__xarray-4758`, `pydata__xarray-4759`, `pydata__xarray-4802`, `pydata__xarray-4819`, `pydata__xarray-4827`, `pydata__xarray-4879`, `pydata__xarray-4911`, `pydata__xarray-4939`, `pydata__xarray-4940`, `pydata__xarray-4966`, `pydata__xarray-4994`, `pydata__xarray-5033`, `pydata__xarray-5126`, `pydata__xarray-5131`, `pydata__xarray-5180`, `pydata__xarray-5187`, `pydata__xarray-5233`, `pydata__xarray-5362`, `pydata__xarray-5365`, `pydata__xarray-5455`, `pydata__xarray-6386`, `pydata__xarray-6394`, `pydata__xarray-6400`, `pydata__xarray-6461`, `pydata__xarray-6548`, `pydata__xarray-6598`, `pydata__xarray-6599`, `pydata__xarray-6601`, `pydata__xarray-6721`, `pydata__xarray-6744`, `pydata__xarray-6798`, `pydata__xarray-6804`, `pydata__xarray-6823`, `pydata__xarray-6857`, `pydata__xarray-6882`, `pydata__xarray-6889`, `pydata__xarray-6971`, `pydata__xarray-6992`, `pydata__xarray-6999`, `pydata__xarray-7019`, `pydata__xarray-7052`, `pydata__xarray-7101`, `pydata__xarray-7105`
- B1B, not run: the admitted rebuilt tree is gone (deleted after its ablation run); no second rebuild: 22: `mwaskom__seaborn-2813`, `mwaskom__seaborn-2848`, `mwaskom__seaborn-2853`, `mwaskom__seaborn-2996`, `mwaskom__seaborn-3010`, `mwaskom__seaborn-3180`, `pydata__xarray-2922`, `pydata__xarray-3095`, `pydata__xarray-3812`, `pydata__xarray-3993`, `pydata__xarray-4094`, `pydata__xarray-4182`, `pydata__xarray-4248`, `pydata__xarray-4493`, `pydata__xarray-4629`, `pydata__xarray-4684`, `pydata__xarray-4695`, `pydata__xarray-4767`, `pydata__xarray-5580`, `pydata__xarray-6938`, `pydata__xarray-7003`, `pydata__xarray-7089`
- B1B, not run: the original pytest install for the instance's commit is no longer in uv's cache: 7: `pytest-dev__pytest-11125`, `pytest-dev__pytest-11143`, `pytest-dev__pytest-11148`, `pytest-dev__pytest-11160`, `pytest-dev__pytest-11178`, `pytest-dev__pytest-11217`, `pytest-dev__pytest-8428`
- B3, not reproducible: the rebuilt commit id differs from the case's base commit: 4: `pytest-dev__pytest-11143::lite/20250515_codartai`, `pytest-dev__pytest-11160::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022`, `pytest-dev__pytest-11178::test/20240728_sweagent_gpt4o`, `pytest-dev__pytest-11217::test/20240820_honeycomb`
- B3, not run: the admitted rebuilt tree is gone (deleted after its ablation run); no second rebuild: 1: `pytest-dev__pytest-8428::test/20240820_honeycomb`

Rows that differ from the stored order-in-file row: 0

- none

## B1 dask

Old 50 rows, new 50; compared 50, identical 50.

## B1 datasette

Old 52 rows, new 52; compared 52, identical 52.

## B1 loguru

Old 50 rows, new 50; compared 50, identical 50.

## B1 pvlib

Old 50 rows, new 50; compared 50, identical 50.

## B1 pygments

Old 52 rows, new 52; compared 52, identical 52.

## B1 pylint

Old 50 rows, new 50; compared 50, identical 50.

## B1 seaborn

Old 50 rows, new 50; compared 50, identical 50.

## B1 sphinx

Old 50 rows, new 50; compared 50, identical 50.

## B1 sqlalchemy

Old 52 rows, new 52; compared 52, identical 52.

## B1 sqlglot

Old 52 rows, new 52; compared 52, identical 52.

## B1 sympy

Old 50 rows, new 50; compared 50, identical 50.

## B1 xarray

Old 50 rows, new 50; compared 50, identical 50.

## held-out boto3

Old 50 rows, new 50; compared 50, identical 50.

## held-out fsspec

Old 50 rows, new 50; compared 50, identical 50.

## held-out networkx

Old 50 rows, new 50; compared 50, identical 50.

## held-out packaging

Old 50 rows, new 50; compared 50, identical 50.

## held-out s3transfer

Old 50 rows, new 50; compared 50, identical 50.

## held-out urllib3

Old 50 rows, new 50; compared 50, identical 50.

## B1B

Old 295 rows, new 174; compared 174, identical 174. Not replayed: 121.

## B3

Old 366 rows, new 369; compared 361, identical 361. Not replayed: 5. New only: pallets__fla, pallets__fla, pallets__fla, pallets__fla, pallets__fla, pallets__fla, pallets__fla, pallets__fla.

