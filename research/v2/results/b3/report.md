# B3: agent regressions (Proviso v2.5.1)

Rows: 134 of 449 cases. ok 128; reproduced 113, of which counted (inclusion rule) 74; not reproduced 15; not runnable 5; skip 0; error 1; harness (not results) 0; killed for memory (not results) 0. Reproduced through a collection failure: session 15, files 4.

Inclusion rule (B1b's, per instance): an instance with more than 10% of its tests failing at the base, or a universe under 5 s, is excluded from the counted results and kept in the data, marked (`inclusion`). *Session*: the whole session fails to collect after the patch, so every universe test counts as failing; any tool that runs one test shows those, so the counted cases are also given without them. Every tool table is given three ways: counted cases; counted cases without session-level collection failures; every reproduced case that ran.

## Counted cases (inclusion rule)

Reproduced cases of included instances. Cases: 74. Order-dependence (each broken test's file alone at the base, `orderdep.py run b3`) checked for 66 of the 66 cases it applies to (session-level collection failures are left out).

*No failure seen by the agent*: the tool selected none of the broken tests, so the selected run passes (session-level cases: the tool's own run does not show the collection error).

| Tool | Cases | Every broken test selected | No failure seen by the agent (none selected) | Every broken test selected, order-dependent tests excluded | At least one selected | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|---|
| run_all | 74 | 74 (100%) | 0 (0%) | 74 (100%) | 74 (100%) | 100.0 | 100.0 | 100.0 |
| proviso | 74 | 70 (95%) | 0 (0%) | 70 (95%) | 74 (100%) | 21.7 | 57.1 | 58.7 |
| traditional | 74 | 71 (96%) | 0 (0%) | 71 (96%) | 74 (100%) | 100.0 | 100.0 | 100.0 |
| testmon | 74 | 63 (85%) | 2 (3%) | 63 (85%) | 72 (97%) | 20.6 | 20.4 | 32.1 |
| namerts | 66 | 55 (83%) | 3 (5%) | 56 (85%) | 63 (95%) | 43.9 | 55.6 | 61.6 |
| ekstap | 74 | 71 (96%) | 1 (1%) | 71 (96%) | 73 (99%) | 100.0 | 100.0 | 102.8 |
| tdad | 74 | 12 (16%) | 36 (49%) | 12 (16%) | 38 (51%) | 2.8 | 0.5 | 1.9 |

## Counted cases, without session-level collection failures

As above, without the cases whose whole session fails to collect. Cases: 66. Order-dependence (each broken test's file alone at the base, `orderdep.py run b3`) checked for 66 of the 66 cases it applies to (session-level collection failures are left out).

*No failure seen by the agent*: the tool selected none of the broken tests, so the selected run passes (session-level cases: the tool's own run does not show the collection error).

| Tool | Cases | Every broken test selected | No failure seen by the agent (none selected) | Every broken test selected, order-dependent tests excluded | At least one selected | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|---|
| run_all | 66 | 66 (100%) | 0 (0%) | 66 (100%) | 66 (100%) | 100.0 | 100.0 | 100.0 |
| proviso | 66 | 62 (94%) | 0 (0%) | 62 (94%) | 66 (100%) | 14.8 | 50.0 | 50.6 |
| traditional | 66 | 63 (95%) | 0 (0%) | 63 (95%) | 66 (100%) | 100.0 | 100.0 | 100.0 |
| testmon | 66 | 55 (83%) | 2 (3%) | 55 (83%) | 64 (97%) | 20.6 | 20.4 | 32.1 |
| namerts | 61 | 51 (84%) | 2 (3%) | 52 (85%) | 59 (97%) | 46.4 | 56.4 | 63.3 |
| ekstap | 66 | 63 (95%) | 1 (2%) | 63 (95%) | 65 (98%) | 100.0 | 100.0 | 102.6 |
| tdad | 66 | 4 (6%) | 36 (55%) | 4 (6%) | 30 (45%) | 2.8 | 0.3 | 2.0 |

## Every reproduced case that ran

Every reproduced case, included or not. Cases: 113. Order-dependence (each broken test's file alone at the base, `orderdep.py run b3`) checked for 98 of the 98 cases it applies to (session-level collection failures are left out).

*No failure seen by the agent*: the tool selected none of the broken tests, so the selected run passes (session-level cases: the tool's own run does not show the collection error).

| Tool | Cases | Every broken test selected | No failure seen by the agent (none selected) | Every broken test selected, order-dependent tests excluded | At least one selected | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|---|
| run_all | 113 | 113 (100%) | 0 (0%) | 113 (100%) | 113 (100%) | 100.0 | 100.0 | 100.0 |
| proviso | 113 | 108 (96%) | 0 (0%) | 108 (96%) | 113 (100%) | 11.8 | 41.1 | 44.2 |
| traditional | 113 | 109 (96%) | 0 (0%) | 109 (96%) | 113 (100%) | 100.0 | 100.0 | 100.0 |
| testmon | 113 | 96 (85%) | 4 (4%) | 96 (85%) | 109 (96%) | 12.5 | 13.0 | 23.4 |
| namerts | 104 | 80 (77%) | 10 (10%) | 81 (78%) | 94 (90%) | 22.0 | 25.7 | 59.1 |
| ekstap | 112 | 108 (96%) | 1 (1%) | 108 (96%) | 111 (99%) | 100.0 | 100.0 | 102.8 |
| tdad | 113 | 21 (19%) | 56 (50%) | 21 (19%) | 57 (50%) | 3.4 | 1.5 | 2.4 |

## Broken tests selected, per tool, three ways

Each cell: every broken test selected / at least one selected / none selected (no failure seen by the agent), of the cases where the tool ran. *Counted*: 74 cases; *Counted, without session failures*: 66 cases; *All that ran*: 113 cases.

| Tool | Counted | Counted, without session failures | All that ran |
|---|---|---|---|
| run_all | 74 / 74 / 0 of 74 | 66 / 66 / 0 of 66 | 113 / 113 / 0 of 113 |
| proviso | 70 / 74 / 0 of 74 | 62 / 66 / 0 of 66 | 108 / 113 / 0 of 113 |
| traditional | 71 / 74 / 0 of 74 | 63 / 66 / 0 of 66 | 109 / 113 / 0 of 113 |
| testmon | 63 / 72 / 2 of 74 | 55 / 64 / 2 of 66 | 96 / 109 / 4 of 113 |
| namerts | 55 / 63 / 3 of 66 | 51 / 59 / 2 of 61 | 80 / 94 / 10 of 104 |
| ekstap | 71 / 73 / 1 of 74 | 63 / 65 / 1 of 66 | 108 / 111 / 1 of 112 |
| tdad | 12 / 38 / 36 of 74 | 4 / 30 / 36 of 66 | 21 / 57 / 56 of 113 |

## Notes

- **Collection failures, when counted.** A test file that fails to import or collect after the patch counts as failing (file level); when the whole session fails to collect, every universe test counts as failing. Either counts as caused by the patch only when (a) the same collection succeeds at the base in the same environment (the instance's base run) and (b) the patched tree's collection fails again on a second attempt (for the session, the full run's own retry; for files, `pytest --collect-only` of those files). If it passes on the second attempt the case is run again. A patched run with no outcomes that is not a collection failure is status harness, with its last 50 lines, and not a result.
- **Session-level stage.** Of 15 session-level cases: conftest 14, start-up 1. *start-up*: pytest stopped on an exception raised by the patched code before collecting any test (the project under test is pytest itself, or a plugin it loads); counted as a session-level collection failure.
- **Scoring in session-level cases.** Every universe test counts as failing. A tool shows the error when its own run does: it selected at least one test (that run fails to collect), or its own selection run crashed on the same error. testmon's selection run collects the patched tree, so it crashes there ('no collection output'): scored as its run showing the error (15 case(s)); its share of tests and time is not known there and is left out of the medians. A tool that selects nothing misses every test (NameRTS in these cases).
- **pylint-dev__pylint-4398::test/20240728_sweagent_gpt4o: a hang.** A pytest run did not end within the 1800 s limit in step 'reruns (confirm, 3 after the patch and 3 at the base)' (1853.3 s; the full run took 52.0 s). Recorded as status error and not retried (user, 2026-12-06); its instance is excluded by the inclusion rule anyway.

## Collection failures by repository and by agent submission

Over every reproduced case (113); *counted* = of an instance included by the inclusion rule. Collection failures: 19 (session 15, files 4).

| Repository | Reproduced | Session | Files | Collection failures, counted |
|---|---|---|---|---|
| mwaskom__seaborn | 28 | 0 | 2 | 2 |
| pallets__flask | 8 | 5 | 0 | 0 |
| pydata__xarray | 29 | 2 | 2 | 2 |
| pylint-dev__pylint | 25 | 5 | 0 | 3 |
| pytest-dev__pytest | 8 | 3 | 0 | 3 |
| sphinx-doc__sphinx | 15 | 0 | 0 | 0 |

| Agent submission | Reproduced | Session | Files | Cases (stage; counted) |
|---|---|---|---|---|
| test/20240728_sweagent_gpt4o | 16 | 4 | 1 | pallets__flask-4642 (conftest); mwaskom__seaborn-3276 (files, counted); pydata__xarray-6386 (conftest, counted); pydata__xarray-6394 (conftest, counted); pylint-dev__pylint-6412 (conftest) |
| lite/20250515_codartai | 4 | 2 | 0 | pallets__flask-5063 (conftest); pytest-dev__pytest-11143 (start-up, counted) |
| test/20240820_honeycomb | 16 | 2 | 0 | pytest-dev__pytest-8428 (conftest, counted); pylint-dev__pylint-4339 (conftest, counted) |
| test/20250227_sweagent-claude-3-7-20250219 | 5 | 1 | 1 | pallets__flask-4575 (conftest); pydata__xarray-4939 (files) |
| lite/20240808_RepoGraph_gpt4o | 1 | 1 | 0 | pallets__flask-4992 (conftest) |
| lite/20241016_IBM-SWE-1.0 | 1 | 1 | 0 | pytest-dev__pytest-11148 (conftest, counted) |
| lite/20250207_aegis_o3mini | 1 | 1 | 0 | pallets__flask-4045 (conftest) |
| test/20240620_sweagent_claude3.5sonnet | 10 | 1 | 0 | pylint-dev__pylint-4492 (conftest, counted) |
| test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 | 4 | 1 | 0 | pylint-dev__pylint-6059 (conftest) |
| verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct | 1 | 0 | 1 | mwaskom__seaborn-3187 (files, counted) |
| verified/20250726_mini-v1.0.0_gemini-2.5-flash | 1 | 1 | 0 | pylint-dev__pylint-4970 (conftest, counted) |
| verified/20250807_mini-v1.7.0_gpt-oss-120b | 2 | 0 | 1 | pydata__xarray-4966 (files) |

12 of 45 submissions with a reproduced case have a collection failure; the other 33 have none. The most from one submission is 5 (test/20240728_sweagent_gpt4o).

## Not reproduced

- the patch breaks no test here: 10
- the patch has no change of its own once SWE-bench's install-step edits are remov: 4
- the patch does not apply here: agent patch does not apply: error: patch failed: : 1

Of those that break no test here: SWE-bench log artifact 10, other 4.

## Per repository

No replacement cases are drawn: the 449 stay as sampled. *Artifact*: breaks no test here, and the sample's broken tests are explained by SWE-bench reversing its own install-step hunk (results/swe/INSTALL_EDITS.md).

| repository | sampled | artifacts | not reproduced, other | not runnable | reproduced (included) | skip/error/harness/killed | not yet run | reproduced / sampled | share of sample | share of reproduced |
|---|---|---|---|---|---|---|---|---|---|---|
| sympy__sympy | 140 | 0 | 0 | 0 | 0 (0) | 0 | 140 | 0.0% | 31.2% | 0.0% |
| sphinx-doc__sphinx | 130 | 10 | 1 | 0 | 15 (15) | 0 | 104 | 11.5% | 29.0% | 13.3% |
| pydata__xarray | 95 | 0 | 1 | 0 | 29 (19) | 0 | 65 | 30.5% | 21.2% | 25.7% |
| pylint-dev__pylint | 34 | 0 | 0 | 5 | 25 (17) | 1 | 3 | 73.5% | 7.6% | 22.1% |
| mwaskom__seaborn | 31 | 0 | 0 | 0 | 28 (15) | 0 | 3 | 90.3% | 6.9% | 24.8% |
| pytest-dev__pytest | 10 | 0 | 2 | 0 | 8 (8) | 0 | 0 | 80.0% | 2.2% | 7.1% |
| pallets__flask | 9 | 0 | 1 | 0 | 8 (0) | 0 | 0 | 88.9% | 2.0% | 7.1% |
| **all** | 449 | 10 | 5 | 5 | 113 (74) | 1 | 315 | 25.2% | 100% | 100% |

## Inclusion per repository

Cases that ran (rows, any status), reproduced, reproduced but excluded by the inclusion rule (more than 10% of tests failing at base; universe under 5 s; a case failing both is in both columns), and counted.

| repository | sampled | ran | reproduced | excluded: >10% failing at base | excluded: universe < 5 s | counted | not yet run, instance predicted included | forecast counted (95% interval) |
|---|---|---|---|---|---|---|---|---|
| sympy__sympy | 140 | 0 | 0 | 0 | 0 | 0 | 0 | not forecast (140 cases with no base data yet) |
| sphinx-doc__sphinx | 130 | 26 | 15 | 0 | 0 | 15 | 104 | 103 (95-108) |
| pydata__xarray | 95 | 30 | 29 | 10 | 0 | 19 | 56 | 66 (62-69) |
| pylint-dev__pylint | 34 | 31 | 25 | 8 | 0 | 17 | 1 | 18 (18-18) |
| mwaskom__seaborn | 31 | 28 | 28 | 13 | 0 | 15 | 0 | 15 (15-15) |
| pytest-dev__pytest | 10 | 10 | 8 | 0 | 0 | 8 | 0 | 8 (8-8) |
| pallets__flask | 9 | 9 | 8 | 8 | 8 | 0 | 0 | 0 (0-0) |
| **all** | 449 | 134 | 113 | 39 | 8 | 74 | 161 | 210 (198-218) without the 140 unforecast |

Reproduction rate so far: 113 of 134 cases that ran (84%, 95% interval 77-90%). **Caveat:** 134 cases from 60 instances of 6 repositories; cases of one instance share its environment and inclusion, so the effective sample is nearer the number of instances, and the interval above is too narrow. sympy (140 cases) has no base data yet: if every sympy case were included it would add about 118 (108-125); if none, 0. A plain check, counted per case so far times the whole sample: 0.55 x 449 = 248.

## sympy (fixed-order subset)

sympy cases run: 0 of 140 (0 of 53 instances), in the fixed order of SYMPY_ORDER.json (the sample's stored, seeded order). No time cut-off so far.
