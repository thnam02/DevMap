# Import-time split: each tool on changes that do and do not touch import-time code

Read-only, by the rule in `IMPORT_TIME_RULE.md` (committed before anything was classified). Script: `research/v2/import_split.py`. Data: `import_time_split.json`. A reader's sheet: `IMPORT_TIME_SAMPLE.csv`. No tool or test was run.

Scoring: the visible rule; ValueRTS at v2.5.1 wherever there is a v2.5.1 result (else the stored row's version, counted below); the other tools from their stored rows (as COMMON_SET.md). Rows are counted as each report counts them. B1 sqlalchemy is still running: its pairs so far are included.

## 1. Classes

| Benchmark | Changes | import-time only | both | function body only | docstring/formatting only | no package source file | undecided |
|---|---|---|---|---|---|---|---|
| B1 pairs | 608 | 115 (18.9%) | 257 (42.3%) | 197 (32.4%) | 11 (1.8%) | 28 (4.6%) | 0 (0.0%) |
| B1b instances | 184 | 15 (8.2%) | 74 (40.2%) | 95 (51.6%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| B3 cases | 322 | 16 (5.0%) | 132 (41.0%) | 160 (49.7%) | 0 (0.0%) | 0 (0.0%) | 14 (4.3%) |

Undecided: B3 14: a package file does not parse after the change (new side). `pylint-4970 20250726_mini-v1.0.0_gemini-2.5-flash` (pylint/checkers/similar.py); `seaborn-3187 20250720_mini-v0.0.0-Llama-4-Scout-17B-I` (seaborn/_core/scales.py); `sphinx-10673 20241120_artemis_agent` (sphinx/directives/other.py); `xarray-6938 20240820_epam-ai-run-gpt-4o` (xarray/core/dataset.py); `xarray-7393 20250720_mini-v0.0.0-gpt-4o-2024-11-20` (xarray/core/dataset.py); `xarray-7233 20250726_mini-v1.0.0_gemini-2.0-flash` (xarray/core/rolling.py); `sphinx-9602 20250726_mini-v1.0.0_gemini-2.5-pro` (sphinx/util/typing.py); `xarray-7229 20250726_mini-v1.0.0_gemini-2.0-flash` (xarray/core/computation.py); `sphinx-10451 20240725_opendevin_codeact_v1.8_claude35` (sphinx/ext/autodoc/__init__.py); `sympy-23117 20250207_aegis_o3mini` (sympy/tensor/array/ndim_array.py); `sympy-24539 20250720_mini-v0.0.0-Llama-4-Scout-17B-I` (sympy/polys/rings.py); `sympy-22914 20241001_nfactorial` (sympy/printing/pycode.py); `sympy-21930 20250720_mini-v0.0.0-Llama-4-Maverick-17` (sympy/printing/latex.py); `sympy-23262 20241105_nfactorial` (sympy/utilities/lambdify.py).

B1 pairs with no package source file: loguru 11, pvlib 5, pylint 4, seaborn 3, sphinx 3, sympy 1, xarray 1. These projects' pairs are NameRTS's own published commit pairs, which are not filtered on the package (b1.py); these commits change only tests, conftest.py, docs, CI or build configuration (or a `.pyi` stub).

S and F of a B1 pair compare the same package source files, so a pair has one class for both (IMPORT_TIME_RULE.md, section 1).

## 2. Share of changes that touch import-time code

Over the changes with a class (undecided ones left out, counted). Breaking: at least one confirmed failing test in the scenario.

### B1

| Project | Changes | Touch import-time code | Undecided | Breaking (S) | Breaking (F) | Breaking that touch import-time code (S) | Breaking that touch import-time code (F) |
|---|---|---|---|---|---|---|---|
| dask | 50 | 19 (38.0%) | 0 | 8 | 0 | 4 (50.0%) | 0 |
| datasette | 52 | 34 (65.4%) | 0 | 6 | 0 | 5 (83.3%) | 0 |
| loguru | 50 | 18 (36.0%) | 0 | 5 | 4 | 3 (60.0%) | 2 (50.0%) |
| pvlib | 50 | 36 (72.0%) | 0 | 14 | 0 | 11 (78.6%) | 0 |
| pygments | 52 | 45 (86.5%) | 0 | 8 | 2 | 8 (100.0%) | 2 (100.0%) |
| pylint | 50 | 26 (52.0%) | 0 | 10 | 2 | 5 (50.0%) | 1 (50.0%) |
| seaborn | 50 | 28 (56.0%) | 0 | 9 | 2 | 8 (88.9%) | 1 (50.0%) |
| sphinx | 50 | 45 (90.0%) | 0 | 16 | 0 | 16 (100.0%) | 0 |
| sqlalchemy | 52 | 33 (63.5%) | 0 | 5 | 0 | 5 (100.0%) | 0 |
| sqlglot | 52 | 41 (78.8%) | 0 | 15 | 0 | 14 (93.3%) | 0 |
| sympy | 50 | 27 (54.0%) | 0 | 17 | 7 | 12 (70.6%) | 3 (42.9%) |
| xarray | 50 | 20 (40.0%) | 0 | 3 | 1 | 2 (66.7%) | 1 (100.0%) |
| **pooled** | 608 | 372 (61.2%) | 0 | 116 | 18 | 93 (80.2%) | 10 (55.6%) |

### B1b (counted instances; scenario R, the reversed fix)

| Project | Changes | Touch import-time code | Undecided | Breaking (R) | Breaking that touch import-time code (R) |
|---|---|---|---|---|---|
| pylint | 21 | 17 (81.0%) | 0 | 19 | 15 (78.9%) |
| pytest | 7 | 2 (28.6%) | 0 | 7 | 2 (28.6%) |
| seaborn | 9 | 0 (0.0%) | 0 | 9 | 0 (0.0%) |
| sphinx | 85 | 44 (51.8%) | 0 | 80 | 44 (55.0%) |
| sympy | 25 | 11 (44.0%) | 0 | 25 | 11 (44.0%) |
| xarray | 37 | 15 (40.5%) | 0 | 35 | 14 (40.0%) |
| **pooled** | 184 | 89 (48.4%) | 0 | 175 | 86 (49.1%) |

## 3. Each tool on the two groups (common set: every tool ran)

Per group: changes, breaking changes, and per tool the breaking changes where it missed at least one failing test (visible rule), then each tool's median share of the full suite's test time over the group's changes (row `time_share`).

### B1, scenario S (behaviour change)

Common set: **537** of the 608 classified changes with the scenario (99 of 116 breaking ones).

| Project | Touches import-time code | Changes | Breaking | ValueRTS: changes with a miss | traditional rule: changes with a miss | testmon: changes with a miss | NameRTS: changes with a miss | EkstaP: changes with a miss | TDAD: changes with a miss | ValueRTS: median % time | traditional rule: median % time | testmon: median % time | NameRTS: median % time | EkstaP: median % time | TDAD: median % time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **pooled** | yes | 328 | 81 | 3 | 0 | 12 | 19 | 7 | 69 | 20.4 | 100.0 | 32.8 | 53.6 | 100.0 | 0.7 |
| **pooled** | no | 209 | 18 | 0 | 0 | 0 | 1 | 0 | 13 | 9.7 | 27.3 | 5.4 | 16.8 | 100.0 | 0.2 |
| dask | yes | 19 | 4 | 0 | 0 | 0 | 0 | 0 | 4 | 70.3 | 100.0 | 76.1 | 87.7 | 100.0 | 0.6 |
| dask | no | 31 | 4 | 0 | 0 | 0 | 0 | 0 | 2 | 11.6 | 11.6 | 3.7 | 50.2 | 100.0 | 0.3 |
| datasette | yes | 34 | 5 | 0 | 0 | 1 | 0 | 0 | 3 | 92.0 | 100.0 | 86.6 | 89.4 | 100.0 | 1.4 |
| datasette | no | 18 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 27.3 | 27.3 | 18.9 | 63.5 | 100.0 | 1.1 |
| loguru | yes | 18 | 3 | 0 | 0 | 0 | 1 | 0 | 2 | 55.7 | 100.0 | 87.0 | 77.8 | 97.8 | 0.1 |
| loguru | no | 32 | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 12.2 | 100.0 | 23.2 | 0.1 | 94.5 | 0.0 |
| pvlib | yes | 36 | 11 | 0 | 0 | 2 | 3 | 0 | 9 | 0.7 | 100.0 | 6.0 | 0.8 | 100.0 | 1.8 |
| pvlib | no | 14 | 3 | 0 | 0 | 0 | 0 | 0 | 2 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 0.1 |
| pygments | yes | 45 | 8 | 0 | 0 | 4 | 7 | 7 | 8 | 1.9 | 100.0 | 4.7 | 0.0 | 0.0 | 0.2 |
| pygments | no | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.4 | 3.3 | 5.0 | 0.0 | 0.0 | 0.8 |
| pylint | yes | 26 | 5 | 0 | 0 | 0 | 0 | 0 | 5 | 18.2 | 100.0 | 70.0 | 93.4 | 100.0 | 17.6 |
| pylint | no | 24 | 5 | 0 | 0 | 0 | 0 | 0 | 4 | 20.0 | 36.7 | 10.5 | 83.0 | 100.0 | 9.3 |
| seaborn | yes | 28 | 8 | 0 | 0 | 0 | 3 | 0 | 8 | 21.9 | 100.0 | 37.5 | 38.7 | 100.0 | 0.4 |
| seaborn | no | 22 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 7.4 | 7.4 | 7.4 | 24.9 | 100.0 | 0.6 |
| sphinx | yes | 28 | 16 | 3 | 0 | 4 | 3 | 0 | 11 | 20.4 | 100.0 | 18.4 | 62.3 | 100.0 | 1.7 |
| sphinx | no | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| sqlalchemy | yes | 33 | 5 | 0 | 0 | 0 | 1 | 0 | 5 | 2.6 | 100.0 | 43.7 | 1.7 | 100.0 | 0.0 |
| sqlalchemy | no | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.3 | 17.7 | 2.0 | 0.6 | 100.0 | 0.0 |
| sqlglot | yes | 41 | 14 | 0 | 0 | 1 | 1 | 0 | 12 | 79.7 | 100.0 | 96.1 | 99.2 | 100.0 | 1.4 |
| sqlglot | no | 11 | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 1.8 | 68.1 | 0.7 | 0.0 | 100.0 | 1.4 |
| xarray | yes | 20 | 2 | 0 | 0 | 0 | 0 | 0 | 2 | 33.3 | 100.0 | 82.9 | 39.3 | 100.0 | 0.2 |
| xarray | no | 30 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 5.3 | 15.8 | 4.9 | 31.6 | 100.0 | 0.2 |

### B1, scenario F (full commit)

Common set: **537** of the 608 classified changes with the scenario (11 of 18 breaking ones).

| Project | Touches import-time code | Changes | Breaking | ValueRTS: changes with a miss | traditional rule: changes with a miss | testmon: changes with a miss | NameRTS: changes with a miss | EkstaP: changes with a miss | TDAD: changes with a miss | ValueRTS: median % time | traditional rule: median % time | testmon: median % time | NameRTS: median % time | EkstaP: median % time | TDAD: median % time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **pooled** | yes | 328 | 7 | 0 | 0 | 2 | 1 | 1 | 5 | 26.7 | 100.0 | 38.7 | 54.0 | 100.0 | 1.9 |
| **pooled** | no | 209 | 4 | 0 | 0 | 0 | 2 | 2 | 3 | 14.4 | 30.5 | 7.4 | 25.0 | 100.0 | 1.7 |
| dask | yes | 19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70.8 | 100.0 | 77.7 | 87.7 | 100.0 | 1.1 |
| dask | no | 31 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13.9 | 14.4 | 5.1 | 50.2 | 100.0 | 1.1 |
| datasette | yes | 34 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 92.1 | 100.0 | 89.5 | 90.5 | 100.0 | 2.8 |
| datasette | no | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 28.3 | 28.6 | 19.3 | 63.8 | 100.0 | 3.5 |
| loguru | yes | 18 | 2 | 0 | 0 | 0 | 0 | 0 | 2 | 55.7 | 100.0 | 87.1 | 77.8 | 97.8 | 0.5 |
| loguru | no | 32 | 2 | 0 | 0 | 0 | 2 | 2 | 2 | 16.0 | 100.0 | 83.4 | 13.2 | 95.4 | 0.3 |
| pvlib | yes | 36 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.4 | 100.0 | 13.9 | 2.1 | 100.0 | 1.9 |
| pvlib | no | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.6 | 0.4 | 0.4 | 0.6 | 100.0 | 0.5 |
| pygments | yes | 45 | 2 | 0 | 0 | 2 | 1 | 1 | 2 | 2.2 | 100.0 | 4.7 | 0.0 | 0.0 | 0.2 |
| pygments | no | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.4 | 3.3 | 5.0 | 0.0 | 0.0 | 3.2 |
| pylint | yes | 26 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 58.8 | 100.0 | 70.0 | 93.4 | 100.0 | 17.6 |
| pylint | no | 24 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 48.1 | 36.7 | 17.9 | 83.0 | 100.0 | 16.2 |
| seaborn | yes | 28 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 30.2 | 100.0 | 40.9 | 38.7 | 100.0 | 21.2 |
| seaborn | no | 22 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 13.1 | 13.1 | 13.1 | 24.9 | 100.0 | 7.2 |
| sphinx | yes | 28 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 20.5 | 100.0 | 18.4 | 62.3 | 100.0 | 3.0 |
| sphinx | no | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 53.8 | 52.6 | 52.6 | 52.6 | 100.0 | 8.4 |
| sqlalchemy | yes | 33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3.7 | 100.0 | 45.5 | 2.6 | 100.0 | 0.1 |
| sqlalchemy | no | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.6 | 17.8 | 2.0 | 0.6 | 100.0 | 0.0 |
| sqlglot | yes | 41 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 80.3 | 100.0 | 97.6 | 99.2 | 100.0 | 2.6 |
| sqlglot | no | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3.2 | 69.1 | 2.4 | 2.3 | 100.0 | 2.4 |
| xarray | yes | 20 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 34.0 | 100.0 | 85.0 | 50.0 | 100.0 | 2.1 |
| xarray | no | 30 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19.1 | 21.4 | 17.8 | 32.8 | 100.0 | 2.8 |

### B1b, scenario R (reversed fix)

Common set: **118** of the 184 classified changes with the scenario (110 of 175 breaking ones).

| Project | Touches import-time code | Changes | Breaking | ValueRTS: changes with a miss | traditional rule: changes with a miss | testmon: changes with a miss | NameRTS: changes with a miss | EkstaP: changes with a miss | TDAD: changes with a miss | ValueRTS: median % time | traditional rule: median % time | testmon: median % time | NameRTS: median % time | EkstaP: median % time | TDAD: median % time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **pooled** | yes | 50 | 48 | 0 | 0 | 0 | 3 | 0 | 34 | 55.7 | 100.0 | 79.6 | 72.3 | 100.0 | 2.6 |
| **pooled** | no | 68 | 62 | 0 | 0 | 0 | 4 | 0 | 42 | 13.8 | 16.3 | 10.5 | 41.0 | 100.0 | 2.4 |
| pylint | yes | 7 | 6 | 0 | 0 | 0 | 0 | 0 | 3 | 100.0 | 100.0 | 79.5 | 93.5 | 100.0 | 0.1 |
| pylint | no | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 3 | 32.5 | 34.1 | 21.6 | 61.1 | 100.0 | 0.4 |
| seaborn | yes | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | – | – | – | – | – | – |
| seaborn | no | 9 | 9 | 0 | 0 | 0 | 0 | 0 | 8 | 6.2 | 6.2 | 6.2 | 8.1 | 99.4 | 0.1 |
| sphinx | yes | 30 | 30 | 0 | 0 | 0 | 3 | 0 | 21 | 39.4 | 100.0 | 63.1 | 69.1 | 100.0 | 4.9 |
| sphinx | no | 34 | 29 | 0 | 0 | 0 | 4 | 0 | 16 | 25.4 | 26.6 | 15.2 | 54.1 | 100.0 | 6.0 |
| xarray | yes | 13 | 12 | 0 | 0 | 0 | 0 | 0 | 10 | 94.0 | 100.0 | 94.7 | 70.4 | 100.0 | 0.5 |
| xarray | no | 21 | 20 | 0 | 0 | 0 | 0 | 0 | 15 | 3.9 | 10.4 | 3.9 | 24.5 | 100.0 | 1.3 |

ValueRTS's result: B1 F own v2.5.1 202; B1 F redo 406; B1 S own v2.5.1 202; B1 S redo 406; B1b R own v2.5.1 25; B1b R redo 159.

## 4. Missed failing tests of testmon, NameRTS and EkstaP: which change breaks them

Every missed failing test (visible rule) on every change the tool ran, by the order of IMPORT_TIME_RULE.md section 6. Counts are tests; the changes they fall in are in brackets.

| Benchmark | Scenario | Tool | Missed tests | import-time change | function-body change | removed or renamed name | undecided | not explained by the compared source files |
|---|---|---|---|---|---|---|---|---|
| B1 | S | testmon | 13 (13) | 10 (10) | 1 (1) | 2 (2) | 0 | 0 |
| B1 | S | NameRTS | 50 (21) | 27 (11) | 2 (2) | 17 (5) | 4 (3) | 0 |
| B1 | S | EkstaP | 8 (7) | 5 (5) | 0 | 0 | 3 (2) | 0 |
| B1 | F | testmon | 5 (5) | 3 (3) | 2 (2) | 0 | 0 | 0 |
| B1 | F | NameRTS | 35 (6) | 2 (2) | 3 (3) | 0 | 0 | 30 (1) |
| B1 | F | EkstaP | 32 (3) | 1 (1) | 1 (1) | 0 | 0 | 30 (1) |
| B1b | R | testmon | 3 (3) | 2 (2) | 1 (1) | 0 | 0 | 0 |
| B1b | R | NameRTS | 17 (11) | 2 (2) | 10 (4) | 3 (3) | 2 (2) | 0 |
| B1b | R | EkstaP | 6 (4) | 0 | 2 (2) | 0 | 4 (2) | 0 |

How each was decided: function-body change, class function body only: 22; import-time change, class import-time only: 23; import-time change, message: the test file fails to import or collect: 8; import-time change, record: the test ran no changed function at P: 21; not explained by the compared source files, no package source file: 60; removed or renamed name, class import-time only: 3; removed or renamed name, message names removed 'MarkerStyle': 1; removed or renamed name, message names removed 'WeightedEstimateAggregator': 1; removed or renamed name, message names removed 'first_solar_spectral_correction': 2; removed or renamed name, message names removed 'sapm_spectral_loss': 2; removed or renamed name, message names removed 'secondary_covers_parent_primary_key': 13; undecided, ran a changed function; no message kept: 4; undecided, ran a changed function; the message does not decide: 9.

Undecided (marked):

- B1 pygments `ba6c1d6d6c15` S NameRTS: `tests/examplefiles/vim/phpcomplete.vim::` (ran a changed function; no message kept)
- B1 pygments `ba6c1d6d6c15` S NameRTS: `tests/examplefiles/vim/vimrc::` (ran a changed function; no message kept)
- B1 pygments `ba6c1d6d6c15` S EkstaP: `tests/examplefiles/vim/phpcomplete.vim::` (ran a changed function; no message kept)
- B1 pygments `ba6c1d6d6c15` S EkstaP: `tests/examplefiles/vim/vimrc::` (ran a changed function; no message kept)
- B1 pygments `c97c0b54f58d` S NameRTS: `tests/test_html_formatter.py::test_correct_output` (ran a changed function; the message does not decide)
- B1 pygments `c97c0b54f58d` S EkstaP: `tests/test_html_formatter.py::test_correct_output` (ran a changed function; the message does not decide)
- B1 sqlglot `f5dd70bff7eb` S NameRTS: `tests/test_build.py::TestBuild::test_build` (ran a changed function; the message does not decide)
- B1b pylint-dev__pylint `pylint-5175` R EkstaP: `tests/test_functional.py::test_functional[missing_param_doc]` (ran a changed function; the message does not decide)
- B1b pytest-dev__pytest `pytest-8428` R EkstaP: `testing/deprecated_test.py::test_fixture_disallow_marks_on_fixtures` (ran a changed function; the message does not decide)
- B1b pytest-dev__pytest `pytest-8428` R EkstaP: `testing/deprecated_test.py::test_fixture_disallow_on_marked_functions` (ran a changed function; the message does not decide)
- B1b pytest-dev__pytest `pytest-8428` R EkstaP: `testing/deprecated_test.py::test_fixture_disallowed_between_marks` (ran a changed function; the message does not decide)
- B1b sphinx-doc__sphinx `sphinx-9658` R NameRTS: `tests/test_util_typing.py::test_restify_mock` (ran a changed function; the message does not decide)
- B1b sphinx-doc__sphinx `sphinx-11503` R NameRTS: `tests/test_build_linkcheck.py::test_defaults` (ran a changed function; the message does not decide)

## 5. Kinds of import-time change (common set)

A change is counted once in every kind it has. Per kind: changes, breaking changes, and each tool's breaking changes with a missed failing test.

### B1, scenario S

| Kind | Changes | Breaking | ValueRTS | traditional rule | testmon | NameRTS | EkstaP | TDAD |
|---|---|---|---|---|---|---|---|---|
| module-level table or constant | 69 | 19 | 2 | 0 | 5 | 7 | 1 | 17 |
| class attribute | 88 | 23 | 1 | 0 | 6 | 9 | 6 | 22 |
| decorator or default | 67 | 30 | 1 | 0 | 3 | 3 | 0 | 25 |
| signature | 87 | 37 | 2 | 0 | 4 | 4 | 0 | 31 |
| import | 145 | 43 | 3 | 0 | 6 | 9 | 1 | 36 |
| removed or added name | 188 | 66 | 3 | 0 | 9 | 12 | 0 | 56 |
| other | 7 | 2 | 0 | 0 | 1 | 0 | 0 | 2 |

328 changes in the group; 151 have a single kind (module-level table or constant 21, class attribute 48, decorator or default 6, signature 8, import 20, removed or added name 46, other 2), the others several.

### B1, scenario F

| Kind | Changes | Breaking | ValueRTS | traditional rule | testmon | NameRTS | EkstaP | TDAD |
|---|---|---|---|---|---|---|---|---|
| module-level table or constant | 69 | 2 | 0 | 0 | 1 | 0 | 0 | 1 |
| class attribute | 88 | 2 | 0 | 0 | 1 | 1 | 1 | 2 |
| decorator or default | 67 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| signature | 87 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| import | 145 | 3 | 0 | 0 | 0 | 0 | 0 | 2 |
| removed or added name | 188 | 4 | 0 | 0 | 1 | 0 | 0 | 2 |
| other | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

328 changes in the group; 151 have a single kind (module-level table or constant 21, class attribute 48, decorator or default 6, signature 8, import 20, removed or added name 46, other 2), the others several.

### B1b, scenario R

| Kind | Changes | Breaking | ValueRTS | traditional rule | testmon | NameRTS | EkstaP | TDAD |
|---|---|---|---|---|---|---|---|---|
| module-level table or constant | 10 | 9 | 0 | 0 | 0 | 0 | 0 | 6 |
| class attribute | 8 | 7 | 0 | 0 | 0 | 0 | 0 | 5 |
| decorator or default | 12 | 11 | 0 | 0 | 0 | 1 | 0 | 9 |
| signature | 23 | 21 | 0 | 0 | 0 | 1 | 0 | 15 |
| import | 29 | 28 | 0 | 0 | 0 | 1 | 0 | 19 |
| removed or added name | 28 | 27 | 0 | 0 | 0 | 3 | 0 | 20 |
| other | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |

50 changes in the group; 18 have a single kind (module-level table or constant 1, class attribute 1, decorator or default 1, signature 4, import 6, removed or added name 5), the others several.

## 6. Checks

**A reader's sheet**: `IMPORT_TIME_SAMPLE.csv`, 20 changes drawn with seed 20261212 from the 792 classified B1 pairs and B1b instances, each with its class, its kinds and a diff excerpt of the compared files (B1b: the reversal, old = fixed). Classes in the sheet: both 10, function body only 6, import-time only 3, no package source file 1.

**ValueRTS's snapshot against the rule.** A change counts as "snapshot found a changed value" when its ValueRTS entry (as scored above: B1 scenario S, B1b R) has `import_state_changed` > 0.

| Benchmark | Rule: touches import-time code | Changes | Snapshot found a changed value | Snapshot found none | No snapshot field in the entry |
|---|---|---|---|---|---|
| B1 | yes | 372 | 225 | 147 | 0 |
| B1 | no | 236 | 3 | 233 | 0 |
| B1b | yes | 89 | 69 | 20 | 0 |
| B1b | no | 95 | 0 | 95 | 0 |

Of the 167 changes the rule calls import-time where the snapshot found no changed value, 122 have only kinds that need not change a module-level value (removed or added name, import, signature, decorator or default); their kinds, a change counted once per kind: import 76, removed or added name 75, signature 62, decorator or default 35, module-level table or constant 26, class attribute 19, other 2. For comparison, of the 294 where it found one, 145 have only those kinds.

Changes the rule calls not import-time where the snapshot found a changed value (reported, not changed): B1 dask `500bdadfba82` (function body only, 2 values; dask/_expr.py, dask/_task_spec.py, dask/array/_array_expr/_rechunk.py ...); B1 sqlglot `a6698b765b00` (function body only, 17 values; sqlglot/dialects/dialect.py); B1 sympy `363f2937d49f` (function body only, 1 values; sympy/core/evalf.py). In each, only function bodies change by the syntax trees, so the snapshot's changed values come from values built from those functions (ValueRTS's own comparison; not examined further here).

## 7. B3 (counted cases), the same split

Every counted case breaks a test (scenario A, reproduced). Misses from each row's `b3` summary (a tool misses when not every broken test is selected); share of time from its `pct_time`.

Classes: import-time only 16, both 132, function body only 160, undecided 14.

| Project | Changes | Touch import-time code | Undecided | Breaking (A) | Breaking that touch import-time code (A) |
|---|---|---|---|---|---|
| pylint | 18 | 12 (70.6%) | 1 | 17 | 12 (70.6%) |
| pytest | 8 | 4 (50.0%) | 0 | 8 | 4 (50.0%) |
| seaborn | 15 | 7 (50.0%) | 1 | 14 | 7 (50.0%) |
| sphinx | 84 | 41 (50.6%) | 3 | 81 | 41 (50.6%) |
| sympy | 123 | 56 (47.5%) | 5 | 118 | 56 (47.5%) |
| xarray | 74 | 28 (40.0%) | 4 | 70 | 28 (40.0%) |
| **pooled** | 322 | 148 (48.1%) | 14 | 308 | 148 (48.1%) |

Common set: **182** of 308 classified cases.

| Project | Touches import-time code | Changes | Breaking | ValueRTS: changes with a miss | traditional rule: changes with a miss | testmon: changes with a miss | NameRTS: changes with a miss | EkstaP: changes with a miss | TDAD: changes with a miss | ValueRTS: median % time | traditional rule: median % time | testmon: median % time | NameRTS: median % time | EkstaP: median % time | TDAD: median % time |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **pooled** | yes | 88 | 88 | 7 | 3 | 7 | 18 | 1 | 70 | 87.9 | 100.0 | 84.7 | 86.4 | 100.0 | 3.0 |
| **pooled** | no | 94 | 94 | 9 | 9 | 9 | 8 | 0 | 78 | 18.2 | 28.9 | 12.4 | 52.9 | 100.0 | 2.9 |
| pylint | yes | 12 | 12 | 0 | 0 | 2 | 5 | 1 | 9 | 100.0 | 100.0 | 81.3 | 93.4 | 100.0 | 0.1 |
| pylint | no | 5 | 5 | 0 | 0 | 0 | 1 | 0 | 5 | 76.3 | 76.3 | 4.1 | 4.3 | 100.0 | 0.1 |
| seaborn | yes | 7 | 7 | 0 | 0 | 1 | 0 | 0 | 7 | 4.3 | 100.0 | 4.3 | 4.4 | 99.2 | 0.0 |
| seaborn | no | 7 | 7 | 0 | 0 | 0 | 0 | 0 | 7 | 4.2 | 4.2 | 4.2 | 4.3 | 99.2 | 0.2 |
| sphinx | yes | 41 | 41 | 7 | 3 | 3 | 12 | 0 | 33 | 49.8 | 100.0 | 84.9 | 86.5 | 100.0 | 6.5 |
| sphinx | no | 40 | 40 | 9 | 9 | 9 | 7 | 0 | 30 | 25.7 | 29.1 | 14.2 | 48.9 | 100.0 | 5.1 |
| xarray | yes | 28 | 28 | 0 | 0 | 1 | 1 | 0 | 21 | 82.1 | 100.0 | 88.2 | 56.4 | 100.0 | 1.2 |
| xarray | no | 42 | 42 | 0 | 0 | 0 | 0 | 0 | 36 | 9.6 | 23.6 | 17.8 | 93.9 | 100.0 | 2.3 |

Kinds:

| Kind | Changes | Breaking | ValueRTS | traditional rule | testmon | NameRTS | EkstaP | TDAD |
|---|---|---|---|---|---|---|---|---|
| module-level table or constant | 15 | 15 | 0 | 0 | 5 | 5 | 0 | 9 |
| class attribute | 14 | 14 | 3 | 0 | 0 | 4 | 0 | 13 |
| decorator or default | 20 | 20 | 1 | 1 | 1 | 1 | 0 | 19 |
| signature | 33 | 33 | 2 | 2 | 3 | 7 | 0 | 29 |
| import | 41 | 41 | 1 | 0 | 4 | 10 | 0 | 30 |
| removed or added name | 43 | 43 | 4 | 1 | 3 | 10 | 1 | 34 |
| other | 3 | 3 | 1 | 0 | 1 | 1 | 0 | 3 |

88 changes in the group; 39 have a single kind (module-level table or constant 3, class attribute 4, signature 4, import 14, removed or added name 14), the others several.

