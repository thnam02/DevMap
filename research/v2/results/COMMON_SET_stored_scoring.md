# Misses per tool on the common set (B1b, B1, B3): stored/original scoring, as first written 2026-12-07

Kept for the record (user, 2026-12-08): this version scored a file-level failure by the original rule (`missed`), not the visible rule of the reported tables, and ValueRTS by the stored rows' own versions with the v2.5.1 redo beside them. The corrected file is COMMON_SET.md.

Read-only, from the existing rows; no tool or test was run. Script: `research/v2/common_set.py`. *Common set*: the entries where every tool of the set ran (no error, no `did_not_run`), so all of them are scored on the same entries. Each cell: entries with at least one failing test not selected (a missed failure), with its share of the set. The last column gives each tool on every entry it ran on, as the reports do. ValueRTS v2.5.1 (redo): the frozen tool's ValueRTS-only redo on P's plain-run universe, on the same entries where it has a result; the ValueRTS row above it is the stored rows' own version (B1b: v2.3.2 rows and v2.5 rows; B1: per project).

## B1b: counted instances with a failing test

As results/b1b/report.md counts them (the stored rows, inclusion rule, scenario R).

All instances counted: 150. Common sets: 6 tools: **110**; 5 tools (without NameRTS): **149**; 4 tools (without NameRTS and TDAD): **149**.

| Tool | 6 tools (110) | 5 tools (without NameRTS) (149) | 4 tools (without NameRTS and TDAD) (149) | Every instance the tool ran on |
|---|---|---|---|---|
| ValueRTS | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 150 (0.0%) |
| traditional | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 150 (0.0%) |
| testmon | 4 (3.6%) | 8 (5.4%) | 8 (5.4%) | 8 of 149 (5.4%) |
| NameRTS | 7 (6.4%) | – | – | 7 of 110 (6.4%) |
| EkstaP | 0 (0.0%) | 4 (2.7%) | 4 (2.7%) | 4 of 150 (2.7%) |
| TDAD | 76 (69.1%) | 99 (66.4%) | – | 100 of 150 (66.7%) |
| ValueRTS v2.5.1 (redo) | 0 of 110 | 0 of 143 (6 without a v2.5.1 result) | 0 of 143 (6 without a v2.5.1 result) | 0 of 144 |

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

As results/b1/report.md counts them (every project's stored rows; pairs with at least one failing test in the scenario).

All pairs counted: 112. Common sets: 6 tools: **86**; 5 tools (without NameRTS): **87**; 4 tools (without NameRTS and TDAD): **111**.

| Tool | 6 tools (86) | 5 tools (without NameRTS) (87) | 4 tools (without NameRTS and TDAD) (111) | Every pair the tool ran on |
|---|---|---|---|---|
| ValueRTS | 1 (1.2%) | 1 (1.1%) | 3 (2.7%) | 3 of 112 (2.7%) |
| traditional | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 112 (0.0%) |
| testmon | 18 (20.9%) | 18 (20.7%) | 23 (20.7%) | 23 of 112 (20.5%) |
| NameRTS | 17 (19.8%) | – | – | 20 of 110 (18.2%) |
| EkstaP | 7 (8.1%) | 7 (8.0%) | 7 (6.3%) | 7 of 111 (6.3%) |
| TDAD | 72 (83.7%) | 73 (83.9%) | – | 74 of 88 (84.1%) |
| ValueRTS v2.5.1 (redo) | 1 of 86 | 1 of 87 | 3 of 94 (17 without a v2.5.1 result) | 3 of 95 |

### Pairs a tool did not run on, scenario S

**NameRTS**: did not run on 2 of 112 pairs.

- dask, 1: RuntimeError: NameRTS's own test run recorded nothing (dynamic_deps empty  
  `8f730a3a395e`
- sqlalchemy, 1: its pytest run was interrupted at collection  
  `a38c6af9ca88`

**EkstaP**: did not run on 1 of 112 pairs.

- sqlalchemy, 1: its pytest run was interrupted at collection  
  `a38c6af9ca88`

**TDAD**: did not run on 24 of 112 pairs.

- sphinx, 7: OSError(28, 'No space left on device')  
  `1156555fcc63`, `4c89a82c1db1`, `5e0b3ef9e17b`, `8923f086769e`, `dcfaa98e8072`, `f1941789674e`, `ff3e1d23e308`
- sympy, 17: did not complete: TDAD's test linking ran out of memory (over 23 GB)  
  `13bb6ab638b2`, `16872fde0eca`, `2149e26627df`, `4a092029634b`, `6ad5ad51ba07`, `77dde9dddd5c`, `8e48eb8dfb4d`, `8fcd3ac17435`, `91ecd9e70435`, `a1dd0d7dcdd8`, `a9129a848fa7`, `a96ca753d206`, `d10bf4a174b2`, `d5d4d8e4ddf2`, `d8c57107dfde`, `e61f3b326ac2`, `f08d10cd2d88`

## B1, scenario F (full commit): breaking pairs

As results/b1/report.md counts them (every project's stored rows; pairs with at least one failing test in the scenario).

All pairs counted: 18. Common sets: 6 tools: **11**; 5 tools (without NameRTS): **11**; 4 tools (without NameRTS and TDAD): **18**.

| Tool | 6 tools (11) | 5 tools (without NameRTS) (11) | 4 tools (without NameRTS and TDAD) (18) | Every pair the tool ran on |
|---|---|---|---|---|
| ValueRTS | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 18 (0.0%) |
| traditional | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 18 (0.0%) |
| testmon | 2 (18.2%) | 2 (18.2%) | 5 (27.8%) | 5 of 18 (27.8%) |
| NameRTS | 3 (27.3%) | – | – | 6 of 18 (33.3%) |
| EkstaP | 3 (27.3%) | 3 (27.3%) | 3 (16.7%) | 3 of 18 (16.7%) |
| TDAD | 8 (72.7%) | 8 (72.7%) | – | 8 of 11 (72.7%) |
| ValueRTS v2.5.1 (redo) | 0 of 11 | 0 of 11 | 0 of 11 (7 without a v2.5.1 result) | 0 of 11 |

### Pairs a tool did not run on, scenario F

**TDAD**: did not run on 7 of 18 pairs.

- sympy, 7: did not complete: TDAD's test linking ran out of memory (over 23 GB)  
  `155ebb1e5580`, `8fcd3ac17435`, `a1dd0d7dcdd8`, `a96ca753d206`, `d8c57107dfde`, `e61f3b326ac2`, `f340d66ac765`

## B3: counted cases

As results/b3/report.md counts them (reproduced cases of included instances; every one breaks a test). 12 are session-level collection failures, where a tool whose own run crashed on the collection error is scored as showing it (not a miss).

All cases counted: 115. Common sets: 6 tools: **107**; 5 tools (without NameRTS): **115**; 4 tools (without NameRTS and TDAD): **115**.

| Tool | 6 tools (107) | 5 tools (without NameRTS) (115) | 4 tools (without NameRTS and TDAD) (115) | Every case the tool ran on |
|---|---|---|---|---|
| ValueRTS | 6 (5.6%) | 6 (5.2%) | 6 (5.2%) | 6 of 115 (5.2%) |
| traditional | 5 (4.7%) | 5 (4.3%) | 5 (4.3%) | 5 of 115 (4.3%) |
| testmon | 12 (11.2%) | 14 (12.2%) | 14 (12.2%) | 14 of 115 (12.2%) |
| NameRTS | 17 (15.9%) | – | – | 17 of 107 (15.9%) |
| EkstaP | 1 (0.9%) | 3 (2.6%) | 3 (2.6%) | 3 of 115 (2.6%) |
| TDAD | 82 (76.6%) | 87 (75.7%) | – | 87 of 115 (75.7%) |

### Cases a tool did not run on (by repository and reason)

**NameRTS**: did not run on 8 of 115 cases.

- pytest, 8: RuntimeError: NameRTS's own test run recorded nothing (dynamic_deps empty  
  `pytest-11143 20250515_codartai`, `pytest-11148 20241016_IBM-SWE-1.0`, `pytest-11148 20241128_SWE-Fixer_Qwen2.5-7b-retriever_`, `pytest-11148 20250214_agentless_lite_o3_mini`, `pytest-11160 20241121_autocoderover-v2.0-claude-3-5-s`, `pytest-11178 20240728_sweagent_gpt4o`, `pytest-11217 20240820_honeycomb`, `pytest-8428 20240820_honeycomb`

