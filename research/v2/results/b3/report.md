# B3: agent regressions (Proviso v2.5.1)

**Scoring:** the visible rule is the main scoring (`missed_visible`: a test file that fails to import or collect counts as caught when the tool's own run of its selection shows the error; in a session-level failure, when the tool selected at least one test or its own run crashed on the error; results/SCORING_VISIBLE.md); the original rule (`missed`: caught only when a test of that file in the universe is selected) is shown beside it as "Every broken test selected, original rule". An entry without `missed_visible` is scored by `missed`.

Rows: 449 of 449 cases. ok 425; reproduced 356, of which counted (inclusion rule) 304; not reproduced 69 (of which the suite timed out after the patch: 10, user 2026-12-09); not runnable 5; skip 0; error 1; harness (not results) 18; killed for memory (not results) 1. Reproduced through a collection failure: session 38, files 10.

Inclusion rule (B1b's, per instance): an instance with more than 10% of its tests failing at the base, or a universe under 5 s, is excluded from the counted results and kept in the data, marked (`inclusion`). *Session*: the whole session fails to collect after the patch, so every universe test counts as failing; any tool that runs one test shows those, so the counted cases are also given without them. Every tool table is given three ways: counted cases; counted cases without session-level collection failures; every reproduced case that ran.

**sympy's suite excludes its slow-marked tests** (user, 2026-12-08; environment setting made before any tool ran on a sympy instance of B3 or B1b; noslow.py, ENV_NOTES.md, TOOL_ADJUSTMENTS.md): every run of every tool leaves out the tests marked slow, as B1 runs sympy and as SWE-bench's own `bin/test` does by default. Tests left out, of those collected, at the first instance of each version (results/b3/measure_sympy/noslow_check.json): 1.8 158 of 10,132; 1.9 182 of 10,540; 1.10 180 of 10,651; 1.11 181 of 10,820; 1.12 188 of 11,061; 1.13 193 of 11,165.

**Every tool on the same cases** (user, 2026-12-08): the three tables below keep only the cases where every tool has a result. Left out, by the tool with no result there: counted namerts 8; tdad 107 (115 cases); counted without session failures namerts 5; tdad 91; all that ran namerts 9; ekstap 1; tdad 107 (116 cases). The per-tool table after them gives each tool on every case where it ran.

## Counted cases (inclusion rule)

Reproduced cases of included instances, every tool with a result. Cases: 189. Order-dependence (each broken test's file alone at the base, `orderdep.py run b3`) checked for 61 of the 177 cases it applies to (session-level collection failures are left out).

*No failure seen by the agent*: the tool selected none of the broken tests, so the selected run passes (session-level cases: the tool's own run does not show the collection error).

| Tool | Cases | Every broken test selected | No failure seen by the agent (none selected) | Every broken test selected, order-dependent tests excluded | At least one selected | Every broken test selected, original rule | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|---|---|
| run_all | 189 | 189 (100%) | 0 (0%) | 189 (100%) | 189 (100%) | 189 (100%) | 100.0 | 100.0 | 100.0 |
| proviso | 189 | 173 (92%) | 0 (0%) | 173 (92%) | 189 (100%) | 173 (92%) | 11.5 | 31.4 | 35.4 |
| traditional | 189 | 177 (94%) | 0 (0%) | 177 (94%) | 189 (100%) | 177 (94%) | 100.0 | 100.0 | 100.0 |
| testmon | 189 | 174 (92%) | 0 (0%) | 174 (92%) | 189 (100%) | 168 (89%) | 26.4 | 45.1 | 50.4 |
| namerts | 189 | 155 (82%) | 10 (5%) | 156 (83%) | 179 (95%) | 155 (82%) | 55.7 | 66.7 | 70.1 |
| ekstap | 189 | 188 (99%) | 0 (0%) | 188 (99%) | 189 (100%) | 188 (99%) | 100.0 | 100.0 | 103.1 |
| tdad | 189 | 37 (20%) | 76 (40%) | 37 (20%) | 113 (60%) | 37 (20%) | 2.8 | 3.0 | 4.7 |

## Counted cases, without session-level collection failures

As above, without the cases whose whole session fails to collect. Cases: 177. Order-dependence (each broken test's file alone at the base, `orderdep.py run b3`) checked for 61 of the 177 cases it applies to (session-level collection failures are left out).

*No failure seen by the agent*: the tool selected none of the broken tests, so the selected run passes (session-level cases: the tool's own run does not show the collection error).

| Tool | Cases | Every broken test selected | No failure seen by the agent (none selected) | Every broken test selected, order-dependent tests excluded | At least one selected | Every broken test selected, original rule | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|---|---|
| run_all | 177 | 177 (100%) | 0 (0%) | 177 (100%) | 177 (100%) | 177 (100%) | 100.0 | 100.0 | 100.0 |
| proviso | 177 | 161 (91%) | 0 (0%) | 161 (91%) | 177 (100%) | 161 (91%) | 11.1 | 29.0 | 30.5 |
| traditional | 177 | 165 (93%) | 0 (0%) | 165 (93%) | 177 (100%) | 165 (93%) | 100.0 | 100.0 | 100.0 |
| testmon | 177 | 162 (92%) | 0 (0%) | 162 (92%) | 177 (100%) | 156 (88%) | 26.4 | 45.1 | 50.4 |
| namerts | 177 | 148 (84%) | 5 (3%) | 149 (84%) | 172 (97%) | 148 (84%) | 58.5 | 68.3 | 75.8 |
| ekstap | 177 | 176 (99%) | 0 (0%) | 176 (99%) | 177 (100%) | 176 (99%) | 100.0 | 100.0 | 103.1 |
| tdad | 177 | 25 (14%) | 76 (43%) | 25 (14%) | 101 (57%) | 25 (14%) | 2.8 | 3.4 | 4.8 |

## Every reproduced case that ran

Every reproduced case, included or not, every tool with a result. Cases: 240. Order-dependence (each broken test's file alone at the base, `orderdep.py run b3`) checked for 92 of the 221 cases it applies to (session-level collection failures are left out).

*No failure seen by the agent*: the tool selected none of the broken tests, so the selected run passes (session-level cases: the tool's own run does not show the collection error).

| Tool | Cases | Every broken test selected | No failure seen by the agent (none selected) | Every broken test selected, order-dependent tests excluded | At least one selected | Every broken test selected, original rule | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|---|---|
| run_all | 240 | 240 (100%) | 0 (0%) | 240 (100%) | 240 (100%) | 240 (100%) | 100.0 | 100.0 | 100.0 |
| proviso | 240 | 223 (93%) | 0 (0%) | 223 (93%) | 240 (100%) | 223 (93%) | 11.5 | 31.0 | 34.3 |
| traditional | 240 | 227 (95%) | 0 (0%) | 227 (95%) | 240 (100%) | 227 (95%) | 100.0 | 100.0 | 100.0 |
| testmon | 240 | 218 (91%) | 0 (0%) | 218 (91%) | 240 (100%) | 212 (88%) | 22.7 | 33.0 | 43.9 |
| namerts | 240 | 191 (80%) | 17 (7%) | 192 (80%) | 223 (93%) | 191 (80%) | 51.8 | 54.9 | 69.6 |
| ekstap | 240 | 238 (99%) | 0 (0%) | 238 (99%) | 240 (100%) | 238 (99%) | 100.0 | 100.0 | 103.1 |
| tdad | 240 | 47 (20%) | 103 (43%) | 47 (20%) | 137 (57%) | 47 (20%) | 2.9 | 2.9 | 4.8 |

## Broken tests selected, per tool, three ways

Each cell: every broken test selected / at least one selected / none selected (no failure seen by the agent), of the cases where the tool ran. *Counted*: 304 cases; *Counted, without session failures*: 273 cases; *All that ran*: 356 cases.

| Tool | Counted | Counted, without session failures | All that ran |
|---|---|---|---|
| run_all | 304 / 304 / 0 of 304 | 273 / 273 / 0 of 273 | 356 / 356 / 0 of 356 |
| proviso | 284 / 304 / 0 of 304 | 253 / 273 / 0 of 273 | 335 / 356 / 0 of 356 |
| traditional | 284 / 304 / 0 of 304 | 253 / 273 / 0 of 273 | 335 / 356 / 0 of 356 |
| testmon | 261 / 304 / 0 of 304 | 230 / 273 / 0 of 273 | 305 / 356 / 0 of 356 |
| namerts | 239 / 280 / 16 of 296 | 221 / 262 / 6 of 268 | 275 / 324 / 23 of 347 |
| ekstap | 299 / 303 / 1 of 304 | 268 / 272 / 1 of 273 | 349 / 354 / 1 of 355 |
| tdad | 40 / 118 / 79 of 197 | 25 / 103 / 79 of 182 | 50 / 143 / 106 of 249 |

## Notes

- **Collection failures, when counted.** A test file that fails to import or collect after the patch counts as failing (file level); when the whole session fails to collect, every universe test counts as failing. Either counts as caused by the patch only when (a) the same collection succeeds at the base in the same environment (the instance's base run) and (b) the patched tree's collection fails again on a second attempt (for the session, the full run's own retry; for files, `pytest --collect-only` of those files). If it passes on the second attempt the case is run again. A patched run with no outcomes that is not a collection failure is status harness, with its last 50 lines, and not a result.
- **Session-level stage.** Of 38 session-level cases: conftest 37, start-up 1. *start-up*: pytest stopped on an exception raised by the patched code before collecting any test (the project under test is pytest itself, or a plugin it loads); counted as a session-level collection failure.
- **Scoring in session-level cases.** Every universe test counts as failing. A tool shows the error when its own run does: it selected at least one test (that run fails to collect), or its own selection run crashed on the same error. testmon's selection run collects the patched tree, so it crashes there ('no collection output'): scored as its run showing the error (38 case(s)); its share of tests and time is not known there and is left out of the medians. A tool that selects nothing misses every test (NameRTS in these cases).
- **pylint-dev__pylint-4398::test/20240728_sweagent_gpt4o: a hang.** A pytest run did not end within the 1800 s limit in step 'reruns (confirm, 3 after the patch and 3 at the base)' (1853.3 s; the full run took 52.0 s). Recorded as status error and not retried (user, 2026-12-06); its instance is excluded by the inclusion rule anyway.
- **sphinx-doc__sphinx-9602::verified/20250726_mini-v1.0.0_gemini-2.5-pro: harness** (patched run produced no outcomes): the patched run gave no outcomes and is not a collection failure: not counted as a result (user, 2026-12-06)
- **sympy__sympy-20801::verified/20250627_agentless_MCTS-Refine-7B: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-24213::verified/20241016_epam-ai-run-gpt-4o: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-23534::verified/20240920_solver: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-21847::verified/20250807_mini-v1.7.0_gpt-oss-120b: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-21379::lite/20240806_SuperCoder2.0: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sphinx-doc__sphinx-10757::test/20240620_sweagent_claude3.5sonnet: harness** (patched run produced no outcomes): the patched run gave no outcomes and is not a collection failure: not counted as a result (user, 2026-12-06)
- **sympy__sympy-24909::test/20240728_sweagent_gpt4o: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-22714::verified/20250527_amazon.nova-premier-v1.0: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-24661::verified/20250110_blackboxai_agent_v1.1: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-24661::verified/20241212_google_jules_gemini_2.0_flash_experimental: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-24661::verified/20241106_navie-2-gpt4o-sonnet: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-23413::test/20240820_honeycomb: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-23413::verified/20240728_sweagent_gpt4o: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-22456::verified/20241016_epam-ai-run-gpt-4o: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-22456::verified/20240620_sweagent_claude3.5sonnet: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-22402::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)
- **sympy__sympy-22098::test/20240820_honeycomb: harness** (collection failure transient twice): on both runs of the case a collection failure did not hold on its second attempt: not counted as a result (user, 2026-12-06)

## Collection failures by repository and by agent submission

Over every reproduced case (356); *counted* = of an instance included by the inclusion rule. Collection failures: 48 (session 38, files 10).

| Repository | Reproduced | Session | Files | Collection failures, counted |
|---|---|---|---|---|
| mwaskom__seaborn | 31 | 0 | 2 | 2 |
| pallets__flask | 8 | 5 | 0 | 0 |
| pydata__xarray | 93 | 9 | 6 | 12 |
| pylint-dev__pylint | 27 | 5 | 0 | 3 |
| pytest-dev__pytest | 8 | 3 | 0 | 3 |
| sphinx-doc__sphinx | 82 | 0 | 2 | 2 |
| sympy__sympy | 107 | 16 | 0 | 16 |

| Agent submission | Reproduced | Session | Files | Cases (stage; counted) |
|---|---|---|---|---|
| test/20240728_sweagent_gpt4o | 41 | 8 | 3 | pallets__flask-4642 (conftest); mwaskom__seaborn-3276 (files, counted); pydata__xarray-6386 (conftest, counted); pydata__xarray-6394 (conftest, counted); pylint-dev__pylint-6412 (conftest); pydata__xarray-7150 (conftest, counted); pydata__xarray-6798 (conftest, counted); sympy__sympy-21567 (conftest, counted); pydata__xarray-7112 (files, counted); sphinx-doc__sphinx-11544 (files, counted); sympy__sympy-24370 (conftest, counted) |
| test/20240820_honeycomb | 42 | 3 | 0 | pytest-dev__pytest-8428 (conftest, counted); pylint-dev__pylint-4339 (conftest, counted); pydata__xarray-7391 (conftest, counted) |
| verified/20240820_epam-ai-run-gpt-4o | 4 | 3 | 0 | pydata__xarray-6938 (conftest, counted); sympy__sympy-21379 (conftest, counted); sympy__sympy-23950 (conftest, counted) |
| verified/20250726_mini-v1.0.0_gemini-2.0-flash | 4 | 2 | 1 | pydata__xarray-6721 (conftest, counted); pydata__xarray-7233 (files, counted); pydata__xarray-7229 (conftest, counted) |
| lite/20250207_aegis_o3mini | 2 | 2 | 0 | pallets__flask-4045 (conftest); sympy__sympy-23117 (conftest, counted) |
| lite/20250515_codartai | 5 | 2 | 0 | pallets__flask-5063 (conftest); pytest-dev__pytest-11143 (start-up, counted) |
| test/20250227_sweagent-claude-3-7-20250219 | 16 | 1 | 1 | pallets__flask-4575 (conftest); pydata__xarray-4939 (files) |
| verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct | 4 | 1 | 1 | mwaskom__seaborn-3187 (files, counted); sympy__sympy-24539 (conftest, counted) |
| lite/20240725_opendevin_codeact_v1.8_claude35sonnet | 3 | 0 | 1 | sphinx-doc__sphinx-10451 (files, counted) |
| lite/20240808_RepoGraph_gpt4o | 1 | 1 | 0 | pallets__flask-4992 (conftest) |
| lite/20241016_IBM-SWE-1.0 | 1 | 1 | 0 | pytest-dev__pytest-11148 (conftest, counted) |
| lite/20241117_reproducedRG_gpt4o | 1 | 1 | 0 | sympy__sympy-21614 (conftest, counted) |
| lite/20241203_KortixAI-AgentPress-sonnet-20241022 | 2 | 1 | 0 | sympy__sympy-22840 (conftest, counted) |
| lite/20250104_patched_codes_claude-3.5-sonnet-20241022 | 1 | 1 | 0 | sympy__sympy-21627 (conftest, counted) |
| test/20240620_sweagent_claude3.5sonnet | 25 | 1 | 0 | pylint-dev__pylint-4492 (conftest, counted) |
| test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 | 13 | 1 | 0 | pylint-dev__pylint-6059 (conftest) |
| test/20250131_amazon-q-developer-agent-20241202-dev | 19 | 0 | 1 | pydata__xarray-4819 (files) |
| verified/20240918_lingma-agent_lingma-swe-gpt-72b | 5 | 1 | 0 | sympy__sympy-23534 (conftest, counted) |
| verified/20241001_nfactorial | 4 | 1 | 0 | sympy__sympy-22914 (conftest, counted) |
| verified/20241023_emergent | 2 | 1 | 0 | sympy__sympy-21596 (conftest, counted) |
| verified/20241105_nfactorial | 2 | 1 | 0 | sympy__sympy-23262 (conftest, counted) |
| verified/20241120_artemis_agent | 7 | 1 | 0 | sympy__sympy-20801 (conftest, counted) |
| verified/20241125_enginelabs | 3 | 0 | 1 | pydata__xarray-6938 (files, counted) |
| verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct | 4 | 1 | 0 | sympy__sympy-21930 (conftest, counted) |
| verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20 | 5 | 1 | 0 | pydata__xarray-7393 (conftest, counted) |
| verified/20250725_sweagent_devstral_small_2507 | 2 | 1 | 0 | sympy__sympy-20916 (conftest, counted) |
| verified/20250726_mini-v1.0.0_gemini-2.5-flash | 2 | 1 | 0 | pylint-dev__pylint-4970 (conftest, counted) |
| verified/20250807_mini-v1.7.0_gpt-oss-120b | 3 | 0 | 1 | pydata__xarray-4966 (files) |

28 of 102 submissions with a reproduced case have a collection failure; the other 74 have none. The most from one submission is 11 (test/20240728_sweagent_gpt4o).

## Not reproduced

- the patch breaks no test here: 43
- the patch has no change of its own once SWE-bench's install-step edits are remov: 11
- the suite timed out after the patch: 10
- the patch does not apply here: agent patch does not apply: error: patch failed: : 2
- the patch breaks no test here (1 failing test(s) are new, outside the universe): 1
- the patch breaks no test here (1 failing test(s) were flaky): 1
- the patch does not apply here: agent patch does not apply: error: git diff heade: 1

Of those that break no test here: SWE-bench log artifact 36, other 20.

## Per repository

No replacement cases are drawn: the 449 stay as sampled. *Artifact*: breaks no test here, and the sample's broken tests are explained by SWE-bench reversing its own install-step hunk (results/swe/INSTALL_EDITS.md).

| repository | sampled | artifacts | not reproduced, other | not runnable | reproduced (included) | skip/error/harness/killed | not yet run | reproduced / sampled | share of sample | share of reproduced |
|---|---|---|---|---|---|---|---|---|---|---|
| sympy__sympy | 140 | 0 | 17 | 0 | 107 (107) | 16 | 0 | 76.4% | 31.2% | 30.1% |
| sphinx-doc__sphinx | 130 | 36 | 10 | 0 | 82 (82) | 2 | 0 | 63.1% | 29.0% | 23.0% |
| pydata__xarray | 95 | 0 | 2 | 0 | 93 (74) | 0 | 0 | 97.9% | 21.2% | 26.1% |
| pylint-dev__pylint | 34 | 0 | 1 | 5 | 27 (18) | 1 | 0 | 79.4% | 7.6% | 7.6% |
| mwaskom__seaborn | 31 | 0 | 0 | 0 | 31 (15) | 0 | 0 | 100.0% | 6.9% | 8.7% |
| pytest-dev__pytest | 10 | 0 | 2 | 0 | 8 (8) | 0 | 0 | 80.0% | 2.2% | 2.2% |
| pallets__flask | 9 | 0 | 1 | 0 | 8 (0) | 0 | 0 | 88.9% | 2.0% | 2.2% |
| **all** | 449 | 36 | 33 | 5 | 356 (304) | 19 | 0 | 79.3% | 100% | 100% |

## Inclusion per repository

Cases that ran (rows, any status), reproduced, reproduced but excluded by the inclusion rule (more than 10% of tests failing at base; universe under 5 s; a case failing both is in both columns), and counted.

| repository | sampled | ran | reproduced | excluded: >10% failing at base | excluded: universe < 5 s | counted | not yet run, instance predicted included | forecast counted (95% interval) |
|---|---|---|---|---|---|---|---|---|
| sympy__sympy | 140 | 140 | 107 | 0 | 0 | 107 | 0 | 107 (107-107) |
| sphinx-doc__sphinx | 130 | 130 | 82 | 0 | 0 | 82 | 0 | 82 (82-82) |
| pydata__xarray | 95 | 95 | 93 | 19 | 0 | 74 | 0 | 74 (74-74) |
| pylint-dev__pylint | 34 | 34 | 27 | 9 | 0 | 18 | 0 | 18 (18-18) |
| mwaskom__seaborn | 31 | 31 | 31 | 16 | 0 | 15 | 0 | 15 (15-15) |
| pytest-dev__pytest | 10 | 10 | 8 | 0 | 0 | 8 | 0 | 8 (8-8) |
| pallets__flask | 9 | 9 | 8 | 8 | 8 | 0 | 0 | 0 (0-0) |
| **all** | 449 | 449 | 356 | 52 | 8 | 304 | 0 | 304 (304-304) without the 0 unforecast |

Reproduction rate so far: 356 of 449 cases that ran (79%, 95% interval 75-83%). **Caveat:** 449 cases from 180 instances of 7 repositories; cases of one instance share its environment and inclusion, so the effective sample is nearer the number of instances, and the interval above is too narrow. sympy (140 cases) has no base data yet: if every sympy case were included it would add about 111 (105-116); if none, 0. A plain check, counted per case so far times the whole sample: 0.68 x 449 = 304.

## sympy (fixed-order subset)

sympy cases run: 140 of 140 (53 of 53 instances), in the fixed order of SYMPY_ORDER.json (the sample's stored, seeded order). No time cut-off so far.
