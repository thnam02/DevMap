# Misses per tool on the common set (B1b, B1, B3)

**Scoring used** (the same as the reported tables, SCORING_VISIBLE.md and the reports):

- B1b and B1: the **visible rule**. A tool misses an entry when at least one failing test is missed; a file-level failure (a test file that fails to import or collect) is caught when the tool's own run of its selection shows the error (ValueRTS, traditional, TDAD: a selected test of that file before the cut to the universe; NameRTS, EkstaP: the file is selected; testmon: the file was collected in its selection run). Field `missed_visible` of each tool's entry; an entry without it yet (row not annotated) is scored by the original rule and listed under its table.
- testmon: the stored rows as corrected on 2026-12-05 (the dropped `-m` option on pylint, the 5 re-recorded pytest instances; the old rows are in superseded.jsonl).
- ValueRTS: **v2.5.1** wherever there is a v2.5.1 result: the ValueRTS-only redo on v2.5.1 (`valuerts-v2.5.1/rows.jsonl`, same failing tests as the stored row) where it exists, else the row's own entry when v2.5.1 wrote the row. Where neither exists the stored row's version is used and named under each table (B1 sympy: v2.3; B1b: 6 pytest instances without a redo row). The other tools: the stored rows.
- B3: the **visible rule**, as results/b3/report.md: a file-level failure from the tool's `missed_visible` (the row's stored `b3` summary was made by the original rule), a session-level one from the row's `b3` summary (a tool whose own run crashed on a session-level collection failure shows the error: not a miss). Every counted B3 row was written by v2.5.1.
- B1 sphinx TDAD: 7 breaking pairs (S) whose TDAD entry was `OSError(28, 'No space left on device')` (the disk was full when they ran) were rerun static on 2026-12-07 18:46Z (tdad_disk_rerun.py; index at P, cap 50, no test run) and their rows updated (S and F); sympy's TDAD stays "did not complete". TDAD's index is built by 4 parallel workers in completion order, so its top 50 can differ between builds: on 2 of the 7 pairs the three runs differed (5e0b3ef9e17b: 1 or 3 tests missed; 4c89a82c1db1: 0 or 4), with 4 of 7 pairs missing in both complete runs (results/b1/sphinx/tdad_disk_rerun.json).

The version scored by the stored/original rule, as first written on 2026-12-07, is kept as COMMON_SET_stored_scoring.md.

Read-only, from the existing rows; no tool or test was run for this file. Script: `research/v2/common_set.py`. *Common set*: the entries where every tool of the set ran (no error, no `did_not_run`), so all of them are scored on the same entries. Each cell: entries with at least one failing test missed, with its share of the set. The last column gives each tool on every entry it ran on, as the reports do.

## B1b: counted instances with a failing test

As results/b1b/report.md counts them (the stored rows, inclusion rule, scenario R).

All instances counted: 150. Common sets: 6 tools: **110**; 5 tools (without NameRTS): **149**; 4 tools (without NameRTS and TDAD): **149**.

| Tool | 6 tools (110) | 5 tools (without NameRTS) (149) | 4 tools (without NameRTS and TDAD) (149) | Every instance the tool ran on |
|---|---|---|---|---|
| ValueRTS | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 150 (0.0%) |
| traditional | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 150 (0.0%) |
| testmon | 0 (0.0%) | 2 (1.3%) | 2 (1.3%) | 2 of 149 (1.3%) |
| NameRTS | 7 (6.4%) | – | – | 7 of 110 (6.4%) |
| EkstaP | 0 (0.0%) | 4 (2.7%) | 4 (2.7%) | 4 of 150 (2.7%) |
| TDAD | 76 (69.1%) | 99 (66.4%) | – | 100 of 150 (66.7%) |

ValueRTS's result: the v2.5.1 redo: 144 (pylint 19, pytest 1, seaborn 9, sphinx 80, xarray 35); no v2.5.1 result, the stored row's v2.3: 6 (pytest 6).
Without a v2.5.1 result: `pytest-11178`, `pytest-8428`, `pytest-11160`, `pytest-11143`, `pytest-11148`, `pytest-11217`.

### Instances a tool did not run on (by repository and reason)

**testmon**: did not run on 1 of 150 instances.

- pytest, 1: not installed  
  `pytest-11125`

**NameRTS**: did not run on 40 of 150 instances.

- pylint, 6: its pytest run was interrupted at collection  
  `pylint-5136`, `pylint-5175`, `pylint-5201`, `pylint-5231`, `pylint-8898`, `pylint-8929`
- pylint, 3: its pytest run was interrupted at collection (tests/test_func.py: AssertionError: Please do not add new test cases h...)  
  `pylint-4339`, `pylint-4398`, `pylint-4421`
- pytest, 7: RuntimeError: NameRTS's own test run recorded nothing (dynamic_deps empty  
  `pytest-11125`, `pytest-11143`, `pytest-11148`, `pytest-11160`, `pytest-11178`, `pytest-11217`, `pytest-8428`
- sphinx, 21: its pytest run was interrupted at collection  
  `sphinx-8593`, `sphinx-8595`, `sphinx-8599`, `sphinx-8620`, `sphinx-8621`, `sphinx-8627`, `sphinx-8633`, `sphinx-8658`, `sphinx-8674`, `sphinx-8679`, `sphinx-8684`, `sphinx-8697`, `sphinx-8707`, `sphinx-8719`, `sphinx-8721`, `sphinx-8729`, `sphinx-8731`, `sphinx-8801`, `sphinx-9547`, `sphinx-9591`, `sphinx-9602`
- xarray, 3: its pytest run was interrupted at collection (xarray/tests/test_dask.py: TypeError: descriptor '__call__' for 'type'...)  
  `xarray-6721`, `xarray-6804`, `xarray-7089`

## B1, scenario S (behaviour change): breaking pairs

As results/b1/report.md counts them (every project's stored rows; pairs with at least one failing test in the scenario). Pairs per project: dask 7, datasette 6, loguru 5, pvlib 14, pygments 8, pylint 10, seaborn 9, sphinx 16, sqlalchemy 4, sqlglot 15, sympy 17, xarray 3.

114 pairs here against 107 in the reported tables (results/SCORING_VISIBLE.md (written 2026-12-05 16:23Z)): sqlalchemy and xarray were still running when those were written and had no breaking pair there; here sqlalchemy has 4 and xarray 3.

All pairs counted: 114. Common sets: 6 tools: **95**; 5 tools (without NameRTS): **96**; 4 tools (without NameRTS and TDAD): **113**.

| Tool | 6 tools (95) | 5 tools (without NameRTS) (96) | 4 tools (without NameRTS and TDAD) (113) | Every pair the tool ran on |
|---|---|---|---|---|
| ValueRTS | 3 (3.2%) | 3 (3.1%) | 3 (2.7%) | 3 of 114 (2.6%) |
| traditional | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 114 (0.0%) |
| testmon | 11 (11.6%) | 11 (11.5%) | 12 (10.6%) | 12 of 114 (10.5%) |
| NameRTS | 20 (21.1%) | – | – | 21 of 112 (18.8%) |
| EkstaP | 7 (7.4%) | 7 (7.3%) | 7 (6.2%) | 7 of 113 (6.2%) |
| TDAD | 78 (82.1%) | 79 (82.3%) | – | 80 of 97 (82.5%) |

ValueRTS's result: the v2.5.1 redo: 67 (datasette 6, loguru 5, pvlib 14, pygments 8, pylint 10, seaborn 9, sqlglot 15); the row's own v2.5.1 entry: 30 (dask 7, sphinx 16, sqlalchemy 4, xarray 3); no v2.5.1 result, the stored row's v2.3: 17 (sympy 17).

### Pairs a tool did not run on, scenario S

**NameRTS**: did not run on 2 of 114 pairs.

- dask, 1: RuntimeError: NameRTS's own test run recorded nothing (dynamic_deps empty  
  `8f730a3a395e`
- sqlalchemy, 1: its pytest run was interrupted at collection  
  `a38c6af9ca88`

**EkstaP**: did not run on 1 of 114 pairs.

- sqlalchemy, 1: its pytest run was interrupted at collection  
  `a38c6af9ca88`

**TDAD**: did not run on 17 of 114 pairs.

- sympy, 17: did not complete: TDAD's test linking ran out of memory (over 23 GB)  
  `13bb6ab638b2`, `16872fde0eca`, `2149e26627df`, `4a092029634b`, `6ad5ad51ba07`, `77dde9dddd5c`, `8e48eb8dfb4d`, `8fcd3ac17435`, `91ecd9e70435`, `a1dd0d7dcdd8`, `a9129a848fa7`, `a96ca753d206`, `d10bf4a174b2`, `d5d4d8e4ddf2`, `d8c57107dfde`, `e61f3b326ac2`, `f08d10cd2d88`

## B1, scenario F (full commit): breaking pairs

As results/b1/report.md counts them (every project's stored rows; pairs with at least one failing test in the scenario). Pairs per project: loguru 4, pygments 2, pylint 2, seaborn 2, sympy 7, xarray 1.

18 pairs here against 17 in the reported tables (results/SCORING_VISIBLE.md (written 2026-12-05 16:23Z)): sqlalchemy and xarray were still running when those were written and had no breaking pair there; here sqlalchemy has 0 and xarray 1.

All pairs counted: 18. Common sets: 6 tools: **11**; 5 tools (without NameRTS): **11**; 4 tools (without NameRTS and TDAD): **18**.

| Tool | 6 tools (11) | 5 tools (without NameRTS) (11) | 4 tools (without NameRTS and TDAD) (18) | Every pair the tool ran on |
|---|---|---|---|---|
| ValueRTS | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 18 (0.0%) |
| traditional | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 18 (0.0%) |
| testmon | 2 (18.2%) | 2 (18.2%) | 5 (27.8%) | 5 of 18 (27.8%) |
| NameRTS | 3 (27.3%) | – | – | 6 of 18 (33.3%) |
| EkstaP | 3 (27.3%) | 3 (27.3%) | 3 (16.7%) | 3 of 18 (16.7%) |
| TDAD | 8 (72.7%) | 8 (72.7%) | – | 8 of 11 (72.7%) |

ValueRTS's result: the v2.5.1 redo: 10 (loguru 4, pygments 2, pylint 2, seaborn 2); the row's own v2.5.1 entry: 1 (xarray 1); no v2.5.1 result, the stored row's v2.3: 7 (sympy 7).
Without a v2.5.1 result: `a1dd0d7dcdd8`, `8fcd3ac17435`, `d8c57107dfde`, `f340d66ac765`, `155ebb1e5580`, `a96ca753d206`, `e61f3b326ac2`.

### Pairs a tool did not run on, scenario F

**TDAD**: did not run on 7 of 18 pairs.

- sympy, 7: did not complete: TDAD's test linking ran out of memory (over 23 GB)  
  `155ebb1e5580`, `8fcd3ac17435`, `a1dd0d7dcdd8`, `a96ca753d206`, `d8c57107dfde`, `e61f3b326ac2`, `f340d66ac765`

## B3: counted cases

As results/b3/report.md counts them (reproduced cases of included instances; every one breaks a test). 16 are session-level collection failures, where a tool whose own run crashed on the collection error is scored as showing it (not a miss).

All cases counted: 203. Common sets: 6 tools: **189**; 5 tools (without NameRTS): **197**; 4 tools (without NameRTS and TDAD): **203**.

| Tool | 6 tools (189) | 5 tools (without NameRTS) (197) | 4 tools (without NameRTS and TDAD) (203) | Every case the tool ran on |
|---|---|---|---|---|
| ValueRTS | 16 (8.5%) | 16 (8.1%) | 16 (7.9%) | 16 of 203 (7.9%) |
| traditional | 12 (6.3%) | 12 (6.1%) | 12 (5.9%) | 12 of 203 (5.9%) |
| testmon | 15 (7.9%) | 17 (8.6%) | 18 (8.9%) | 18 of 203 (8.9%) |
| NameRTS | 34 (18.0%) | – | – | 35 of 195 (17.9%) |
| EkstaP | 1 (0.5%) | 3 (1.5%) | 4 (2.0%) | 4 of 203 (2.0%) |
| TDAD | 152 (80.4%) | 157 (79.7%) | – | 157 of 197 (79.7%) |

### Cases a tool did not run on (by repository and reason)

**NameRTS**: did not run on 8 of 203 cases.

- pytest, 8: RuntimeError: NameRTS's own test run recorded nothing (dynamic_deps empty  
  `pytest-11143 20250515_codartai`, `pytest-11148 20241016_IBM-SWE-1.0`, `pytest-11148 20241128_SWE-Fixer_Qwen2.5-7b-retriever_`, `pytest-11148 20250214_agentless_lite_o3_mini`, `pytest-11160 20241121_autocoderover-v2.0-claude-3-5-s`, `pytest-11178 20240728_sweagent_gpt4o`, `pytest-11217 20240820_honeycomb`, `pytest-8428 20240820_honeycomb`

**TDAD**: did not run on 6 of 203 cases.

- sympy, 6: did not complete: TDAD's test linking ran out of memory (over 23 GB)  
  `sympy-20916 20250725_sweagent_devstral_small_2507`, `sympy-21055 20240725_opendevin_codeact_v1.8_claude35`, `sympy-21313 20240820_honeycomb`, `sympy-24152 20250214_agentless_lite_o3_mini`, `sympy-24152 20250515_codartai`, `sympy-24152 20240620_sweagent_claude3.5sonnet`

