# Benchmark profile: B1 against held-out (exploratory)

> Exploratory, decided after the held-out results were seen (results/stats/PLAN.md section 7, 2026-12-19). Descriptive only, reporting only: nothing about the tool is chosen because of it. Stored data only.
> Generated 2026-12-19T05:52:32Z by research/v2/stats_profile.py. Pairs: stats_ab.load (v2.5.1 rows), scenario S. Shares are of the pairs in the row.

## Summary: how held-out differs from B1

<!-- SUMMARY -->
1. **Smaller, faster suites.** Median full-suite time per pair 29 s on held-out against 97 s on B1. Only boto3 (542 s) is
   over five minutes, against dask, sqlalchemy and sympy (810-1,132 s) in B1; median test counts are alike (2,903
   against 2,380).
2. **Far fewer breaking pairs.** 17 of 300 held-out pairs break a test (5.7%) against 116 of 608 in B1 (19.1%); boto3
   has none, s3transfer 8 of the 17.
3. **Less import-time change, unevenly spread.** Breaking pairs: 70.6% import-time on held-out (none import-time only)
   against 80.2%. All pairs: 50.3% against 61.2%, with boto3 at 98% (version bumps) and s3transfer 72%; the other four
   held-out projects 20-56%.
4. **Release merges exist only in held-out.** 70 held-out pairs (23.3%: boto3 48, s3transfer 22) are release merges,
   each changing a tracked `__version__`; B1 has none, and 13 `__version__` changes (2.1%).
5. **Tool disagreement swings on boto3.** Against v2.5.1, testmon (31% against 33%) and the traditional rule (51%
   against 52%) disagree with ValueRTS about as often as on B1, NameRTS and TDAD less (21-22% against 44-57%). Against
   v2.6.0 boto3 flips (testmon 98% to 2%, NameRTS and TDAD 0% to 96%), so held-out reads testmon 15%, NameRTS 38%.
<!-- /SUMMARY -->

## 1. Full-suite time and number of tests

Per pair the plain run's `universe_s` and `universe` (a redo row: the stored row's); median over the pairs.

| Bench | Project | Pairs | Median full-suite time (s) | Median tests |
|---|---|---|---|---|
| B1 | dask | 50 | 809.5 | 17,382 |
| B1 | datasette | 52 | 87.9 | 2,670 |
| B1 | loguru | 50 | 73.0 | 1,519 |
| B1 | pvlib | 50 | 49.9 | 1,381 |
| B1 | pygments | 52 | 13.8 | 5,307 |
| B1 | pylint | 50 | 99.1 | 2,027 |
| B1 | seaborn | 50 | 262.2 | 2,350 |
| B1 | sphinx | 50 | 63.3 | 2,330 |
| B1 | sqlalchemy | 52 | 1,132.1 | 27,656 |
| B1 | sqlglot | 52 | 53.8 | 1,308 |
| B1 | sympy | 50 | 1,076.0 | 13,360 |
| B1 | xarray | 50 | 385.5 | 20,936 |
| B1 | **B1 (all)** | 608 | 96.8 | 2,380 |
| held-out | boto3 | 50 | 542.1 | 1,534 |
| held-out | fsspec | 50 | 29.2 | 3,447 |
| held-out | networkx | 50 | 51.0 | 9,341 |
| held-out | packaging | 50 | 5.6 | 63,808 |
| held-out | s3transfer | 50 | 29.4 | 688 |
| held-out | urllib3 | 50 | 20.5 | 2,135 |
| held-out | **held-out (all)** | 300 | 29.3 | 2,903 |

## 2. Pairs that change a package source file; pairs that break at least one test

Source: a path under the package, `.py`, not a test path, whose text differs (import_split.in_pkg). Breaking: scenario S has a confirmed failing test.

| Bench | Project | Pairs | Change a package source file | Break at least one test (S) | Source not readable |
|---|---|---|---|---|---|
| B1 | dask | 50 | 50 (100.0%) | 8 (16.0%) | 0 |
| B1 | datasette | 52 | 52 (100.0%) | 6 (11.5%) | 0 |
| B1 | loguru | 50 | 39 (78.0%) | 5 (10.0%) | 0 |
| B1 | pvlib | 50 | 45 (90.0%) | 14 (28.0%) | 0 |
| B1 | pygments | 52 | 52 (100.0%) | 8 (15.4%) | 0 |
| B1 | pylint | 50 | 46 (92.0%) | 10 (20.0%) | 0 |
| B1 | seaborn | 50 | 47 (94.0%) | 9 (18.0%) | 0 |
| B1 | sphinx | 50 | 47 (94.0%) | 16 (32.0%) | 0 |
| B1 | sqlalchemy | 52 | 52 (100.0%) | 5 (9.6%) | 0 |
| B1 | sqlglot | 52 | 52 (100.0%) | 15 (28.8%) | 0 |
| B1 | sympy | 50 | 49 (98.0%) | 17 (34.0%) | 0 |
| B1 | xarray | 50 | 49 (98.0%) | 3 (6.0%) | 0 |
| B1 | **B1 (all)** | 608 | 580 (95.4%) | 116 (19.1%) | 0 |
| held-out | boto3 | 50 | 49 (98.0%) | 0 (0.0%) | 0 |
| held-out | fsspec | 50 | 50 (100.0%) | 1 (2.0%) | 0 |
| held-out | networkx | 50 | 49 (98.0%) | 1 (2.0%) | 0 |
| held-out | packaging | 50 | 42 (84.0%) | 4 (8.0%) | 0 |
| held-out | s3transfer | 50 | 45 (90.0%) | 8 (16.0%) | 0 |
| held-out | urllib3 | 50 | 41 (82.0%) | 3 (6.0%) | 0 |
| held-out | **held-out (all)** | 300 | 276 (92.0%) | 17 (5.7%) | 0 |

## 3. Breaking pairs by the import-time rule

results/b1/IMPORT_TIME_RULE.md (f2fa346), import_split.classify unchanged; the classes after the first three are counted beside.

| Bench | Project | Pairs | import-time only | both | function body only | docstring/formatting only | no package source file | undecided | Import-time (only + both) |
|---|---|---|---|---|---|---|---|---|---|
| B1 | dask | 8 | 0 (0.0%) | 4 (50.0%) | 4 (50.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 4 (50.0%) |
| B1 | datasette | 6 | 1 (16.7%) | 4 (66.7%) | 1 (16.7%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 5 (83.3%) |
| B1 | loguru | 5 | 0 (0.0%) | 3 (60.0%) | 2 (40.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 3 (60.0%) |
| B1 | pvlib | 14 | 4 (28.6%) | 7 (50.0%) | 3 (21.4%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 11 (78.6%) |
| B1 | pygments | 8 | 6 (75.0%) | 2 (25.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 8 (100.0%) |
| B1 | pylint | 10 | 0 (0.0%) | 5 (50.0%) | 5 (50.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 5 (50.0%) |
| B1 | seaborn | 9 | 0 (0.0%) | 8 (88.9%) | 1 (11.1%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 8 (88.9%) |
| B1 | sphinx | 16 | 0 (0.0%) | 16 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 16 (100.0%) |
| B1 | sqlalchemy | 5 | 0 (0.0%) | 5 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 5 (100.0%) |
| B1 | sqlglot | 15 | 3 (20.0%) | 11 (73.3%) | 1 (6.7%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 14 (93.3%) |
| B1 | sympy | 17 | 2 (11.8%) | 10 (58.8%) | 5 (29.4%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 12 (70.6%) |
| B1 | xarray | 3 | 0 (0.0%) | 2 (66.7%) | 1 (33.3%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 2 (66.7%) |
| B1 | **B1 (all)** | 116 | 16 (13.8%) | 77 (66.4%) | 23 (19.8%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 93 (80.2%) |
| held-out | boto3 | 0 | 0 (–) | 0 (–) | 0 (–) | 0 (–) | 0 (–) | 0 (–) | 0 (–) |
| held-out | fsspec | 1 | 0 (0.0%) | 0 (0.0%) | 1 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| held-out | networkx | 1 | 0 (0.0%) | 0 (0.0%) | 1 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| held-out | packaging | 4 | 0 (0.0%) | 4 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 4 (100.0%) |
| held-out | s3transfer | 8 | 0 (0.0%) | 7 (87.5%) | 1 (12.5%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 7 (87.5%) |
| held-out | urllib3 | 3 | 0 (0.0%) | 1 (33.3%) | 2 (66.7%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 1 (33.3%) |
| held-out | **held-out (all)** | 17 | 0 (0.0%) | 12 (70.6%) | 5 (29.4%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 12 (70.6%) |

## 4. All pairs by the import-time rule (the base rate)

| Bench | Project | Pairs | import-time only | both | function body only | docstring/formatting only | no package source file | undecided | Import-time (only + both) |
|---|---|---|---|---|---|---|---|---|---|
| B1 | dask | 50 | 2 (4.0%) | 17 (34.0%) | 31 (62.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 19 (38.0%) |
| B1 | datasette | 52 | 10 (19.2%) | 24 (46.2%) | 17 (32.7%) | 1 (1.9%) | 0 (0.0%) | 0 (0.0%) | 34 (65.4%) |
| B1 | loguru | 50 | 3 (6.0%) | 15 (30.0%) | 17 (34.0%) | 4 (8.0%) | 11 (22.0%) | 0 (0.0%) | 18 (36.0%) |
| B1 | pvlib | 50 | 14 (28.0%) | 22 (44.0%) | 9 (18.0%) | 0 (0.0%) | 5 (10.0%) | 0 (0.0%) | 36 (72.0%) |
| B1 | pygments | 52 | 42 (80.8%) | 3 (5.8%) | 6 (11.5%) | 1 (1.9%) | 0 (0.0%) | 0 (0.0%) | 45 (86.5%) |
| B1 | pylint | 50 | 6 (12.0%) | 20 (40.0%) | 19 (38.0%) | 1 (2.0%) | 4 (8.0%) | 0 (0.0%) | 26 (52.0%) |
| B1 | seaborn | 50 | 3 (6.0%) | 25 (50.0%) | 19 (38.0%) | 0 (0.0%) | 3 (6.0%) | 0 (0.0%) | 28 (56.0%) |
| B1 | sphinx | 50 | 7 (14.0%) | 38 (76.0%) | 2 (4.0%) | 0 (0.0%) | 3 (6.0%) | 0 (0.0%) | 45 (90.0%) |
| B1 | sqlalchemy | 52 | 9 (17.3%) | 24 (46.2%) | 17 (32.7%) | 2 (3.8%) | 0 (0.0%) | 0 (0.0%) | 33 (63.5%) |
| B1 | sqlglot | 52 | 11 (21.2%) | 30 (57.7%) | 9 (17.3%) | 2 (3.8%) | 0 (0.0%) | 0 (0.0%) | 41 (78.8%) |
| B1 | sympy | 50 | 4 (8.0%) | 23 (46.0%) | 22 (44.0%) | 0 (0.0%) | 1 (2.0%) | 0 (0.0%) | 27 (54.0%) |
| B1 | xarray | 50 | 4 (8.0%) | 16 (32.0%) | 29 (58.0%) | 0 (0.0%) | 1 (2.0%) | 0 (0.0%) | 20 (40.0%) |
| B1 | **B1 (all)** | 608 | 115 (18.9%) | 257 (42.3%) | 197 (32.4%) | 11 (1.8%) | 28 (4.6%) | 0 (0.0%) | 372 (61.2%) |
| held-out | boto3 | 50 | 48 (96.0%) | 1 (2.0%) | 0 (0.0%) | 0 (0.0%) | 1 (2.0%) | 0 (0.0%) | 49 (98.0%) |
| held-out | fsspec | 50 | 3 (6.0%) | 13 (26.0%) | 34 (68.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 16 (32.0%) |
| held-out | networkx | 50 | 7 (14.0%) | 3 (6.0%) | 24 (48.0%) | 15 (30.0%) | 1 (2.0%) | 0 (0.0%) | 10 (20.0%) |
| held-out | packaging | 50 | 8 (16.0%) | 20 (40.0%) | 13 (26.0%) | 1 (2.0%) | 8 (16.0%) | 0 (0.0%) | 28 (56.0%) |
| held-out | s3transfer | 50 | 21 (42.0%) | 15 (30.0%) | 5 (10.0%) | 4 (8.0%) | 5 (10.0%) | 0 (0.0%) | 36 (72.0%) |
| held-out | urllib3 | 50 | 2 (4.0%) | 10 (20.0%) | 23 (46.0%) | 6 (12.0%) | 9 (18.0%) | 0 (0.0%) | 12 (24.0%) |
| held-out | **held-out (all)** | 300 | 89 (29.7%) | 62 (20.7%) | 99 (33.0%) | 26 (8.7%) | 24 (8.0%) | 0 (0.0%) | 151 (50.3%) |

## 5. Release merges and `__version__` changes

Release merge: stats_ab.release_merge (merge and a subject naming a release). `__version__`: `git diff -U0` adds or removes a line assigning `__version__` (tracked files).

| Bench | Project | Pairs | Release-merge pairs | Change a tracked `__version__` | Both | Not readable (release / version) |
|---|---|---|---|---|---|---|
| B1 | dask | 50 | 0 (0.0%) | 0 (0.0%) | 0 | 0 / 0 |
| B1 | datasette | 52 | 0 (0.0%) | 3 (5.8%) | 0 | 0 / 0 |
| B1 | loguru | 50 | 0 (0.0%) | 1 (2.0%) | 0 | 0 / 0 |
| B1 | pvlib | 50 | 0 (0.0%) | 0 (0.0%) | 0 | 0 / 0 |
| B1 | pygments | 52 | 0 (0.0%) | 1 (1.9%) | 0 | 0 / 0 |
| B1 | pylint | 50 | 0 (0.0%) | 0 (0.0%) | 0 | 0 / 0 |
| B1 | seaborn | 50 | 0 (0.0%) | 3 (6.0%) | 0 | 0 / 0 |
| B1 | sphinx | 50 | 0 (0.0%) | 0 (0.0%) | 0 | 0 / 0 |
| B1 | sqlalchemy | 52 | 0 (0.0%) | 5 (9.6%) | 0 | 0 / 0 |
| B1 | sqlglot | 52 | 0 (0.0%) | 0 (0.0%) | 0 | 0 / 0 |
| B1 | sympy | 50 | 0 (0.0%) | 0 (0.0%) | 0 | 0 / 0 |
| B1 | xarray | 50 | 0 (0.0%) | 0 (0.0%) | 0 | 0 / 0 |
| B1 | **B1 (all)** | 608 | 0 (0.0%) | 13 (2.1%) | 0 | 0 / 0 |
| held-out | boto3 | 50 | 48 (96.0%) | 48 (96.0%) | 48 | 0 / 0 |
| held-out | fsspec | 50 | 0 (0.0%) | 0 (0.0%) | 0 | 0 / 0 |
| held-out | networkx | 50 | 0 (0.0%) | 4 (8.0%) | 0 | 0 / 0 |
| held-out | packaging | 50 | 0 (0.0%) | 2 (4.0%) | 0 | 0 / 0 |
| held-out | s3transfer | 50 | 22 (44.0%) | 22 (44.0%) | 22 | 0 / 0 |
| held-out | urllib3 | 50 | 0 (0.0%) | 0 (0.0%) | 0 | 0 / 0 |
| held-out | **held-out (all)** | 300 | 70 (23.3%) | 76 (25.3%) | 70 | 0 / 0 |

## 6. How much each tool disagrees with ValueRTS

Pairs where both have a share of test time and the two differ by more than 10 points, of the pairs where both have one. Against ValueRTS v2.5.1 (the stored rows):

| Bench | Project | testmon | NameRTS | EkstaP | traditional rule | TDAD |
|---|---|---|---|---|---|---|
| B1 | dask | 9/50 (18%) | 25/50 (50%) | 37/50 (74%) | 16/50 (32%) | 34/50 (68%) |
| B1 | datasette | 32/52 (62%) | 23/52 (44%) | 27/52 (52%) | 12/52 (23%) | 42/52 (81%) |
| B1 | loguru | 28/50 (56%) | 23/50 (46%) | 29/50 (58%) | 24/50 (48%) | 38/50 (76%) |
| B1 | pvlib | 16/50 (32%) | 5/50 (10%) | 44/50 (88%) | 30/50 (60%) | 7/50 (14%) |
| B1 | pygments | 5/52 (10%) | 8/52 (15%) | 10/52 (19%) | 43/52 (83%) | 12/52 (23%) |
| B1 | pylint | 14/50 (28%) | 33/50 (66%) | 40/50 (80%) | 22/50 (44%) | 29/50 (58%) |
| B1 | seaborn | 15/50 (30%) | 26/50 (52%) | 42/50 (84%) | 26/50 (52%) | 23/50 (46%) |
| B1 | sphinx | 19/50 (38%) | 36/50 (72%) | 38/50 (76%) | 35/50 (70%) | 26/30 (87%) |
| B1 | sqlalchemy | 23/52 (44%) | 17/51 (33%) | 39/52 (75%) | 27/52 (52%) | 24/52 (46%) |
| B1 | sqlglot | 22/52 (42%) | 27/52 (52%) | 35/52 (67%) | 29/52 (56%) | 43/52 (83%) |
| B1 | sympy | 7/50 (14%) | 27/50 (54%) | 44/50 (88%) | 32/50 (64%) | – |
| B1 | xarray | 9/50 (18%) | 16/50 (32%) | 35/50 (70%) | 19/50 (38%) | 28/50 (56%) |
| B1 | **B1 (all)** | 199/608 (33%) | 266/607 (44%) | 420/608 (69%) | 315/608 (52%) | 306/538 (57%) |
| held-out | boto3 | 49/50 (98%) | 0/50 (0%) | 48/50 (96%) | 48/50 (96%) | 0/50 (0%) |
| held-out | fsspec | 10/50 (20%) | 18/50 (36%) | 42/50 (84%) | 13/50 (26%) | 11/50 (22%) |
| held-out | networkx | 2/50 (4%) | 2/50 (4%) | 12/50 (24%) | 11/50 (22%) | 1/50 (2%) |
| held-out | packaging | 9/50 (18%) | 14/50 (28%) | 39/50 (78%) | 23/50 (46%) | 18/50 (36%) |
| held-out | s3transfer | 11/50 (22%) | 11/50 (22%) | 39/50 (78%) | 39/50 (78%) | 15/50 (30%) |
| held-out | urllib3 | 13/50 (26%) | 19/50 (38%) | 42/49 (86%) | 20/50 (40%) | 20/50 (40%) |
| held-out | **held-out (all)** | 94/300 (31%) | 64/300 (21%) | 222/299 (74%) | 154/300 (51%) | 65/300 (22%) |

Beside: against ValueRTS v2.6.0 default (Track E's rerun-v2.6.0 rows, pairs that have one):

| Bench | Project | testmon | NameRTS | EkstaP | traditional rule | TDAD |
|---|---|---|---|---|---|---|
| B1 | dask | 10/50 (20%) | 25/50 (50%) | 36/50 (72%) | 15/50 (30%) | 34/50 (68%) |
| B1 | datasette | 30/52 (58%) | 23/52 (44%) | 25/52 (48%) | 10/52 (19%) | 42/52 (81%) |
| B1 | loguru | 28/50 (56%) | 23/50 (46%) | 29/50 (58%) | 24/50 (48%) | 38/50 (76%) |
| B1 | pvlib | 16/50 (32%) | 5/50 (10%) | 44/50 (88%) | 30/50 (60%) | 7/50 (14%) |
| B1 | pygments | 6/52 (12%) | 9/52 (17%) | 10/52 (19%) | 43/52 (83%) | 11/52 (21%) |
| B1 | pylint | 14/50 (28%) | 33/50 (66%) | 40/50 (80%) | 22/50 (44%) | 29/50 (58%) |
| B1 | seaborn | 15/50 (30%) | 26/50 (52%) | 39/50 (78%) | 23/50 (46%) | 24/50 (48%) |
| B1 | sphinx | 19/50 (38%) | 36/50 (72%) | 38/50 (76%) | 35/50 (70%) | 26/30 (87%) |
| B1 | sqlalchemy | 23/52 (44%) | 17/51 (33%) | 39/52 (75%) | 27/52 (52%) | 24/52 (46%) |
| B1 | sqlglot | 22/52 (42%) | 27/52 (52%) | 35/52 (67%) | 29/52 (56%) | 43/52 (83%) |
| B1 | sympy | 7/50 (14%) | 27/50 (54%) | 44/50 (88%) | 32/50 (64%) | – |
| B1 | xarray | 9/50 (18%) | 16/50 (32%) | 35/50 (70%) | 19/50 (38%) | 28/50 (56%) |
| B1 | **B1 (all)** | 199/608 (33%) | 267/607 (44%) | 414/608 (68%) | 309/608 (51%) | 306/538 (57%) |
| held-out | boto3 | 1/50 (2%) | 48/50 (96%) | 0/50 (0%) | 0/50 (0%) | 48/50 (96%) |
| held-out | fsspec | 10/50 (20%) | 18/50 (36%) | 42/50 (84%) | 13/50 (26%) | 11/50 (22%) |
| held-out | networkx | 2/50 (4%) | 4/50 (8%) | 12/50 (24%) | 9/50 (18%) | 3/50 (6%) |
| held-out | packaging | 9/50 (18%) | 14/50 (28%) | 39/50 (78%) | 23/50 (46%) | 18/50 (36%) |
| held-out | s3transfer | 11/50 (22%) | 11/50 (22%) | 39/50 (78%) | 39/50 (78%) | 15/50 (30%) |
| held-out | urllib3 | 13/50 (26%) | 19/50 (38%) | 42/49 (86%) | 20/50 (40%) | 20/50 (40%) |
| held-out | **held-out (all)** | 46/300 (15%) | 114/300 (38%) | 174/299 (58%) | 104/300 (35%) | 115/300 (38%) |
