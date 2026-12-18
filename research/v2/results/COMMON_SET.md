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

All instances counted: 175. Common sets: 6 tools: **110**; 5 tools (without NameRTS): **149**; 4 tools (without NameRTS and TDAD): **172**.

| Tool | 6 tools (110) | 5 tools (without NameRTS) (149) | 4 tools (without NameRTS and TDAD) (172) | Every instance the tool ran on |
|---|---|---|---|---|
| ValueRTS | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 175 (0.0%) |
| traditional | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 175 (0.0%) |
| testmon | 0 (0.0%) | 2 (1.3%) | 3 (1.7%) | 3 of 173 (1.7%) |
| NameRTS | 7 (6.4%) | – | – | 11 of 134 (8.2%) |
| EkstaP | 0 (0.0%) | 4 (2.7%) | 4 (2.3%) | 4 of 174 (2.3%) |
| TDAD | 76 (69.1%) | 99 (66.4%) | – | 100 of 150 (66.7%) |

ValueRTS's result: the v2.5.1 redo: 150 (pylint 19, pytest 7, seaborn 9, sphinx 80, xarray 35); the row's own v2.5.1 entry: 25 (sympy 25).

### Instances a tool did not run on (by repository and reason)

**testmon**: did not run on 2 of 175 instances.

- pytest, 1: not installed  
  `pytest-11125`
- sympy, 1: TimeoutExpired(['/home/thnam/proviso-work/v2/swe/envs/sympy__sympy__1.8/bin/python', '-m', 'pytest', '--testmon', '-p', 'no:randomly', '--tb=no', '-q', '--continue-on-...  
  `sympy-20428`

**NameRTS**: did not run on 41 of 175 instances.

- pylint, 6: its pytest run was interrupted at collection  
  `pylint-5136`, `pylint-5175`, `pylint-5201`, `pylint-5231`, `pylint-8898`, `pylint-8929`
- pylint, 3: its pytest run was interrupted at collection (tests/test_func.py: AssertionError: Please do not add new test cases h...)  
  `pylint-4339`, `pylint-4398`, `pylint-4421`
- pytest, 7: RuntimeError: NameRTS's own test run recorded nothing (dynamic_deps empty  
  `pytest-11125`, `pytest-11143`, `pytest-11148`, `pytest-11160`, `pytest-11178`, `pytest-11217`, `pytest-8428`
- sphinx, 21: its pytest run was interrupted at collection  
  `sphinx-8593`, `sphinx-8595`, `sphinx-8599`, `sphinx-8620`, `sphinx-8621`, `sphinx-8627`, `sphinx-8633`, `sphinx-8658`, `sphinx-8674`, `sphinx-8679`, `sphinx-8684`, `sphinx-8697`, `sphinx-8707`, `sphinx-8719`, `sphinx-8721`, `sphinx-8729`, `sphinx-8731`, `sphinx-8801`, `sphinx-9547`, `sphinx-9591`, `sphinx-9602`
- sympy, 1: TimeoutExpired(['/home/thnam/proviso-work/v2/swe/envs/sympy__sympy__1.11/bin/python', '/home/thnam/devmap-v251-b1b/research/v2/namerts_driver.py', 'init', '/home/thnam...  
  `sympy-23117`
- xarray, 3: its pytest run was interrupted at collection (xarray/tests/test_dask.py: TypeError: descriptor '__call__' for 'type'...)  
  `xarray-6721`, `xarray-6804`, `xarray-7089`

**EkstaP**: did not run on 1 of 175 instances.

- sympy, 1: TimeoutExpired(['/home/thnam/proviso-work/v2/swe/envs/sympy__sympy__1.12/bin/python', '/home/thnam/devmap-v251-b1b/research/v2/ekstap_driver.py', 'init', '/home/thnam/...  
  `sympy-24152`

**TDAD**: did not run on 25 of 175 instances.

- sympy, 25: did not complete: TDAD's test linking ran out of memory (over 23 GB)  
  `sympy-20264`, `sympy-20428`, `sympy-20639`, `sympy-20916`, `sympy-21055`, `sympy-21208`, `sympy-21432`, `sympy-21436`, `sympy-21586`, `sympy-21614`, `sympy-21769`, `sympy-21932`, `sympy-22098`, `sympy-22706`, `sympy-22934`, `sympy-22969`, `sympy-23117`, `sympy-23191`, `sympy-23262`, `sympy-23824`, `sympy-24102`, `sympy-24152`, `sympy-24353`, `sympy-24443`, `sympy-24661`

## B1, scenario S (behaviour change): breaking pairs

As results/b1/report.md counts them (every project's stored rows; pairs with at least one failing test in the scenario). Pairs per project: dask 8, datasette 6, loguru 5, pvlib 14, pygments 8, pylint 10, seaborn 9, sphinx 16, sqlalchemy 5, sqlglot 15, sympy 17, xarray 3.

116 pairs here against 107 in the reported tables (results/SCORING_VISIBLE.md (written 2026-12-05 16:23Z)): sqlalchemy and xarray were still running when those were written and had no breaking pair there; here sqlalchemy has 5 and xarray 3.

All pairs counted: 116. Common sets: 6 tools: **99**; 5 tools (without NameRTS): **99**; 4 tools (without NameRTS and TDAD): **116**.

| Tool | 6 tools (99) | 5 tools (without NameRTS) (99) | 4 tools (without NameRTS and TDAD) (116) | Every pair the tool ran on |
|---|---|---|---|---|
| ValueRTS | 3 (3.0%) | 3 (3.0%) | 3 (2.6%) | 3 of 116 (2.6%) |
| traditional | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 of 116 (0.0%) |
| testmon | 11 (11.1%) | 11 (11.1%) | 12 (10.3%) | 12 of 116 (10.3%) |
| NameRTS | 20 (20.2%) | – | – | 21 of 116 (18.1%) |
| EkstaP | 7 (7.1%) | 7 (7.1%) | 7 (6.0%) | 7 of 116 (6.0%) |
| TDAD | 82 (82.8%) | 82 (82.8%) | – | 82 of 99 (82.8%) |

ValueRTS's result: the v2.5.1 redo: 84 (datasette 6, loguru 5, pvlib 14, pygments 8, pylint 10, seaborn 9, sqlglot 15, sympy 17); the row's own v2.5.1 entry: 32 (dask 8, sphinx 16, sqlalchemy 5, xarray 3).

### Pairs a tool did not run on, scenario S

**TDAD**: did not run on 17 of 116 pairs.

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

ValueRTS's result: the v2.5.1 redo: 17 (loguru 4, pygments 2, pylint 2, seaborn 2, sympy 7); the row's own v2.5.1 entry: 1 (xarray 1).

### Pairs a tool did not run on, scenario F

**TDAD**: did not run on 7 of 18 pairs.

- sympy, 7: did not complete: TDAD's test linking ran out of memory (over 23 GB)  
  `155ebb1e5580`, `8fcd3ac17435`, `a1dd0d7dcdd8`, `a96ca753d206`, `d8c57107dfde`, `e61f3b326ac2`, `f340d66ac765`

## B3: counted cases

As results/b3/report.md counts them (reproduced cases of included instances; every one breaks a test). 33 are session-level collection failures, where a tool whose own run crashed on the collection error is scored as showing it (not a miss).

All cases counted: 322. Common sets: 6 tools: **191**; 5 tools (without NameRTS): **199**; 4 tools (without NameRTS and TDAD): **322**.

| Tool | 6 tools (191) | 5 tools (without NameRTS) (199) | 4 tools (without NameRTS and TDAD) (322) | Every case the tool ran on |
|---|---|---|---|---|
| ValueRTS | 16 (8.4%) | 16 (8.0%) | 24 (7.5%) | 24 of 322 (7.5%) |
| traditional | 12 (6.3%) | 12 (6.0%) | 20 (6.2%) | 20 of 322 (6.2%) |
| testmon | 15 (7.9%) | 17 (8.5%) | 58 (18.0%) | 58 of 322 (18.0%) |
| NameRTS | 35 (18.3%) | – | – | 61 of 314 (19.4%) |
| EkstaP | 1 (0.5%) | 3 (1.5%) | 5 (1.6%) | 5 of 322 (1.6%) |
| TDAD | 152 (79.6%) | 157 (78.9%) | – | 157 of 199 (78.9%) |

### Cases a tool did not run on (by repository and reason)

**NameRTS**: did not run on 8 of 322 cases.

- pytest, 8: RuntimeError: NameRTS's own test run recorded nothing (dynamic_deps empty  
  `pytest-11143 20250515_codartai`, `pytest-11148 20241016_IBM-SWE-1.0`, `pytest-11148 20241128_SWE-Fixer_Qwen2.5-7b-retriever_`, `pytest-11148 20250214_agentless_lite_o3_mini`, `pytest-11160 20241121_autocoderover-v2.0-claude-3-5-s`, `pytest-11178 20240728_sweagent_gpt4o`, `pytest-11217 20240820_honeycomb`, `pytest-8428 20240820_honeycomb`

**TDAD**: did not run on 123 of 322 cases.

- sympy, 123: did not complete: TDAD's test linking ran out of memory (over 23 GB)  
  `sympy-20741 20240620_sweagent_claude3.5sonnet`, `sympy-20741 20241103_OpenHands-CodeAct-2.1-sonnet-20`, `sympy-20801 20241120_artemis_agent`, `sympy-20801 20250520_openhands_devstral_small`, `sympy-20801 20250627_agentless_MCTS-Refine-7B`, `sympy-20801 20250901_entroPO_R2E_QwenCoder30BA3B`, `sympy-20916 20250725_sweagent_devstral_small_2507`, `sympy-21055 20240725_opendevin_codeact_v1.8_claude35`, `sympy-21101 20240728_sweagent_gpt4o`, `sympy-21101 20240820_honeycomb`, `sympy-21101 20241103_OpenHands-CodeAct-2.1-sonnet-20`, `sympy-21101 20250131_amazon-q-developer-agent-202412`, `sympy-21101 20250227_sweagent-claude-3-7-20250219`, `sympy-21171 20240829_Isoform`, `sympy-21171 20241111_codeshelltester_gpt4o`, `sympy-21271 20240820_honeycomb`, `sympy-21271 20250227_sweagent-claude-3-7-20250219`, `sympy-21286 20240620_sweagent_claude3.5sonnet`, `sympy-21286 20240820_honeycomb`, `sympy-21286 20241121_autocoderover-v2.0-claude-3-5-s`, `sympy-21286 20250131_amazon-q-developer-agent-202412`, `sympy-21313 20240820_honeycomb`, `sympy-21370 20240728_sweagent_gpt4o`, `sympy-21370 20241121_autocoderover-v2.0-claude-3-5-s`, `sympy-21379 20240806_SuperCoder2.0`, `sympy-21379 20240820_epam-ai-run-gpt-4o`, `sympy-21379 20241202_amazon-q-developer-agent-202412`, `sympy-21379 20250726_mini-v1.0.0_gemini-2.5-pro`, `sympy-21432 20240728_sweagent_gpt4o`, `sympy-21436 20241121_autocoderover-v2.0-claude-3-5-s`, `sympy-21567 20240728_sweagent_gpt4o`, `sympy-21567 20241121_autocoderover-v2.0-claude-3-5-s`, `sympy-21586 20240728_sweagent_gpt4o`, `sympy-21586 20240820_honeycomb`, `sympy-21586 20241103_OpenHands-CodeAct-2.1-sonnet-20`, `sympy-21596 20241023_emergent`, `sympy-21596 20241030_nfactorial`, `sympy-21596 20250117_wandb_programmer_o1_crosscheck5`, `sympy-21614 20241117_reproducedRG_gpt4o`, `sympy-21627 20250104_patched_codes_claude-3.5-sonnet`, `sympy-21847 20250807_mini-v1.7.0_gpt-oss-120b`, `sympy-21930 20241120_artemis_agent`, `sympy-21930 20241212_epam-ai-run-claude-3-5-sonnet`, `sympy-21930 20250520_openhands_devstral_small`, `sympy-21930 20250720_mini-v0.0.0-Llama-4-Maverick-17`, `sympy-21932 20240620_sweagent_claude3.5sonnet`, `sympy-21932 20240728_sweagent_gpt4o`, `sympy-21932 20240820_honeycomb`, `sympy-21932 20241103_OpenHands-CodeAct-2.1-sonnet-20`, `sympy-21932 20241121_autocoderover-v2.0-claude-3-5-s`, `sympy-21952 20241103_OpenHands-CodeAct-2.1-sonnet-20`, `sympy-22080 20240728_sweagent_gpt4o`, `sympy-22080 20250405_amazon-q-developer-agent-202504`, `sympy-22080 20250807_mini-v1.7.0_gpt-5-nano`, `sympy-22080 20250930_zai_glm4-6`, `sympy-22080 20251110_frogboss-32b`, `sympy-22098 20240820_honeycomb`, `sympy-22236 20240820_honeycomb`, `sympy-22236 20250605_atlassian-rovo-dev`, `sympy-22402 20241103_OpenHands-CodeAct-2.1-sonnet-20`, `sympy-22402 20241121_autocoderover-v2.0-claude-3-5-s`, `sympy-22456 20240620_sweagent_claude3.5sonnet`, `sympy-22456 20241016_epam-ai-run-gpt-4o`, `sympy-22456 20250214_agentless_lite_o3_mini`, `sympy-22456 20250522_tools_claude-4-opus`, `sympy-22706 20240820_honeycomb`, `sympy-22714 20241203_KortixAI-AgentPress-sonnet-2024`, `sympy-22714 20240620_sweagent_claude3.5sonnet`, `sympy-22714 20240918_lingma-agent_lingma-swe-gpt-72b`, `sympy-22714 20250527_amazon.nova-premier-v1.0`, `sympy-22714 20250720_mini-v0.0.0-gpt-4o-2024-11-20`, `sympy-22740 20240820_honeycomb`, `sympy-22773 20240728_sweagent_gpt4o`, `sympy-22840 20241128_SWE-Fixer_Qwen2.5-7b-retriever_`, `sympy-22840 20241202_agentless-1.5_claude-3.5-sonnet`, `sympy-22840 20241203_KortixAI-AgentPress-sonnet-2024`, `sympy-22840 20241220_PatchKitty-0.9_claude-3.5-sonne`, `sympy-22840 20241121_autocoderover-v2.0-claude-3-5-s`, `sympy-22914 20241001_nfactorial`, `sympy-22914 20250720_mini-v0.0.0-Llama-4-Scout-17B-I`, `sympy-22914 20250720_mini-v0.0.0-gpt-4o-2024-11-20`, `sympy-23117 20250207_aegis_o3mini`, `sympy-23117 20240620_sweagent_claude3.5sonnet`, `sympy-23191 20240908_infant_gpt4o`, `sympy-23191 20241207_kodu_sonnet_v1`, `sympy-23191 20240820_honeycomb`, `sympy-23262 20240728_sweagent_gpt4o`, `sympy-23262 20241002_lingma-agent_lingma-swe-gpt-72b`, `sympy-23262 20241105_nfactorial`, `sympy-23296 20240620_sweagent_claude3.5sonnet`, `sympy-23296 20241103_OpenHands-CodeAct-2.1-sonnet-20`, `sympy-23413 20240820_honeycomb`, `sympy-23413 20240728_sweagent_gpt4o`, `sympy-23534 20240918_lingma-agent_lingma-swe-gpt-72b`, `sympy-23534 20240920_solver`, `sympy-23808 20250131_amazon-q-developer-agent-202412`, `sympy-23808 20250227_sweagent-claude-3-7-20250219`, `sympy-23824 20241001_nfactorial`, `sympy-23950 20240820_epam-ai-run-gpt-4o`, `sympy-23950 20240918_lingma-agent_lingma-swe-gpt-7b`, `sympy-24066 20240811_gru`, `sympy-24066 20250619_KGCompass_claude-3.5-sonnet-202`, `sympy-24066 20250306_SWE-Fixer_Qwen2.5-7b-retriever_`, `sympy-24066 20250527_amazon.nova-premier-v1.0`, `sympy-24066 20250720_mini-v0.0.0-Llama-4-Maverick-17`, `sympy-24152 20250214_agentless_lite_o3_mini`, `sympy-24152 20250515_codartai`, `sympy-24152 20240620_sweagent_claude3.5sonnet`, `sympy-24213 20240728_sweagent_gpt4o`, `sympy-24213 20240820_epam-ai-run-gpt-4o`, `sympy-24213 20241016_epam-ai-run-gpt-4o`, `sympy-24213 20250527_amazon.nova-premier-v1.0`, `sympy-24370 20240728_sweagent_gpt4o`, `sympy-24443 20250726_mini-v1.0.0_gemini-2.5-pro`, `sympy-24539 20250720_mini-v0.0.0-Llama-4-Scout-17B-I`, `sympy-24562 20241113_nebius-search-open-weight-model`, `sympy-24562 20250110_blackboxai_agent_v1.1`, `sympy-24661 20241106_navie-2-gpt4o-sonnet`, `sympy-24661 20241212_google_jules_gemini_2.0_flash_e`, `sympy-24661 20250110_blackboxai_agent_v1.1`, `sympy-24661 20250726_mini-v1.0.0_gemini-2.0-flash`, `sympy-24723 20240728_sweagent_gpt4o`, `sympy-24909 20240728_sweagent_gpt4o`

