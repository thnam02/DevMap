# B3: agent regressions (Proviso v2.5.1)

Rows: 133 of 449 cases. ok 127; reproduced 112, of which counted (inclusion rule) 73; not reproduced 15; not runnable 5; skip 0; error 1; harness (not results) 0; killed for memory (not results) 0. Reproduced through a collection failure: session 15, files 4.

Inclusion rule (B1b's, per instance): an instance with more than 10% of its tests failing at the base, or a universe under 5 s, is excluded from the counted results and kept in the data, marked (`inclusion`). *Session*: the whole session fails to collect after the patch, so every universe test counts as failing; any tool that runs one test shows those, so the counted cases are also given without them. Every tool table is given three ways: counted cases; counted cases without session-level collection failures; every reproduced case that ran.

## Counted cases (inclusion rule)

Reproduced cases of included instances. Cases: 73. Order-dependence (each broken test's file alone at the base, `orderdep.py run b3`) checked for 65 of the 65 cases it applies to (session-level collection failures are left out).

| Tool | Cases | Every broken test selected | Every broken test selected, order-dependent tests excluded | At least one selected | None selected | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|---|
| run_all | 73 | 73 (100%) | 73 (100%) | 73 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| proviso | 73 | 69 (95%) | 69 (95%) | 73 (100%) | 0 (0%) | 22.0 | 59.0 | 61.0 |
| traditional | 73 | 70 (96%) | 70 (96%) | 73 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| testmon | 73 | 62 (85%) | 62 (85%) | 71 (97%) | 2 (3%) | 20.6 | 21.2 | 32.3 |
| namerts | 65 | 54 (83%) | 55 (85%) | 62 (95%) | 3 (5%) | 46.4 | 56.4 | 63.3 |
| ekstap | 73 | 70 (96%) | 70 (96%) | 72 (99%) | 1 (1%) | 100.0 | 100.0 | 103.0 |
| tdad | 73 | 12 (16%) | 12 (16%) | 37 (51%) | 36 (49%) | 2.8 | 0.6 | 1.9 |

## Counted cases, without session-level collection failures

As above, without the cases whose whole session fails to collect. Cases: 65. Order-dependence (each broken test's file alone at the base, `orderdep.py run b3`) checked for 65 of the 65 cases it applies to (session-level collection failures are left out).

| Tool | Cases | Every broken test selected | Every broken test selected, order-dependent tests excluded | At least one selected | None selected | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|---|
| run_all | 65 | 65 (100%) | 65 (100%) | 65 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| proviso | 65 | 61 (94%) | 61 (94%) | 65 (100%) | 0 (0%) | 15.8 | 54.9 | 55.5 |
| traditional | 65 | 62 (95%) | 62 (95%) | 65 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| testmon | 65 | 54 (83%) | 54 (83%) | 63 (97%) | 2 (3%) | 20.6 | 21.2 | 32.3 |
| namerts | 60 | 50 (83%) | 51 (85%) | 58 (97%) | 2 (3%) | 48.0 | 58.7 | 65.6 |
| ekstap | 65 | 62 (95%) | 62 (95%) | 64 (98%) | 1 (2%) | 100.0 | 100.0 | 102.6 |
| tdad | 65 | 4 (6%) | 4 (6%) | 29 (45%) | 36 (55%) | 2.8 | 0.3 | 2.0 |

## Every reproduced case that ran

Every reproduced case, included or not. Cases: 112. Order-dependence (each broken test's file alone at the base, `orderdep.py run b3`) checked for 97 of the 97 cases it applies to (session-level collection failures are left out).

| Tool | Cases | Every broken test selected | Every broken test selected, order-dependent tests excluded | At least one selected | None selected | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|---|
| run_all | 112 | 112 (100%) | 112 (100%) | 112 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| proviso | 112 | 107 (96%) | 107 (96%) | 112 (100%) | 0 (0%) | 11.8 | 43.2 | 44.9 |
| traditional | 112 | 108 (96%) | 108 (96%) | 112 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| testmon | 112 | 95 (85%) | 95 (85%) | 108 (96%) | 4 (4%) | 12.2 | 13.6 | 23.6 |
| namerts | 103 | 79 (77%) | 80 (78%) | 93 (90%) | 10 (10%) | 22.4 | 25.7 | 59.6 |
| ekstap | 111 | 107 (96%) | 107 (96%) | 110 (99%) | 1 (1%) | 100.0 | 100.0 | 103.0 |
| tdad | 112 | 21 (19%) | 21 (19%) | 56 (50%) | 56 (50%) | 3.4 | 1.5 | 2.5 |

## Broken tests selected, per tool, three ways

Each cell: every broken test selected / at least one selected / none selected, of the cases where the tool ran. *Counted*: 73 cases; *Counted, without session failures*: 65 cases; *All that ran*: 112 cases.

| Tool | Counted | Counted, without session failures | All that ran |
|---|---|---|---|
| run_all | 73 / 73 / 0 of 73 | 65 / 65 / 0 of 65 | 112 / 112 / 0 of 112 |
| proviso | 69 / 73 / 0 of 73 | 61 / 65 / 0 of 65 | 107 / 112 / 0 of 112 |
| traditional | 70 / 73 / 0 of 73 | 62 / 65 / 0 of 65 | 108 / 112 / 0 of 112 |
| testmon | 62 / 71 / 2 of 73 | 54 / 63 / 2 of 65 | 95 / 108 / 4 of 112 |
| namerts | 54 / 62 / 3 of 65 | 50 / 58 / 2 of 60 | 79 / 93 / 10 of 103 |
| ekstap | 70 / 72 / 1 of 73 | 62 / 64 / 1 of 65 | 107 / 110 / 1 of 111 |
| tdad | 12 / 37 / 36 of 73 | 4 / 29 / 36 of 65 | 21 / 56 / 56 of 112 |

## Notes

- **Collection failures, when counted.** A test file that fails to import or collect after the patch counts as failing (file level); when the whole session fails to collect, every universe test counts as failing. Either counts as caused by the patch only when (a) the same collection succeeds at the base in the same environment (the instance's base run) and (b) the patched tree's collection fails again on a second attempt (for the session, the full run's own retry; for files, `pytest --collect-only` of those files). If it passes on the second attempt the case is run again. A patched run with no outcomes that is not a collection failure is status harness, with its last 50 lines, and not a result.
- **Session-level stage.** Of 15 session-level cases: conftest 14, start-up 1. *start-up*: pytest stopped on an exception raised by the patched code before collecting any test (the project under test is pytest itself, or a plugin it loads); counted as a session-level collection failure.
- **Scoring in session-level cases.** Every universe test counts as failing. A tool shows the error when its own run does: it selected at least one test (that run fails to collect), or its own selection run crashed on the same error. testmon's selection run collects the patched tree, so it crashes there ('no collection output'): scored as its run showing the error (15 case(s)); its share of tests and time is not known there and is left out of the medians. A tool that selects nothing misses every test (NameRTS in these cases).
- **pylint-dev__pylint-4398::test/20240728_sweagent_gpt4o: a hang.** A pytest run did not end within the 1800 s limit in step 'reruns (confirm, 3 after the patch and 3 at the base)' (1853.3 s; the full run took 52.0 s). Recorded as status error and not retried (user, 2026-12-06); its instance is excluded by the inclusion rule anyway.

## Collection failures by repository and by agent submission

Over every reproduced case (112); *counted* = of an instance included by the inclusion rule. Collection failures: 19 (session 15, files 4).

| Repository | Reproduced | Session | Files | Collection failures, counted |
|---|---|---|---|---|
| mwaskom__seaborn | 27 | 0 | 2 | 2 |
| pallets__flask | 8 | 5 | 0 | 0 |
| pydata__xarray | 29 | 2 | 2 | 2 |
| pylint-dev__pylint | 25 | 5 | 0 | 3 |
| pytest-dev__pytest | 8 | 3 | 0 | 3 |
| sphinx-doc__sphinx | 15 | 0 | 0 | 0 |

| Agent submission | Reproduced | Session | Files | Cases (stage; counted) |
|---|---|---|---|---|
| test/20240728_sweagent_gpt4o | 15 | 4 | 1 | pallets__flask-4642 (conftest); mwaskom__seaborn-3276 (files, counted); pydata__xarray-6386 (conftest, counted); pydata__xarray-6394 (conftest, counted); pylint-dev__pylint-6412 (conftest) |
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
| sphinx-doc__sphinx | 130 | 10 | 1 | 0 | 15 (15) | 0 | 104 | 11.5% | 29.0% | 13.4% |
| pydata__xarray | 95 | 0 | 1 | 0 | 29 (19) | 0 | 65 | 30.5% | 21.2% | 25.9% |
| pylint-dev__pylint | 34 | 0 | 0 | 5 | 25 (17) | 1 | 3 | 73.5% | 7.6% | 22.3% |
| mwaskom__seaborn | 31 | 0 | 0 | 0 | 27 (14) | 0 | 4 | 87.1% | 6.9% | 24.1% |
| pytest-dev__pytest | 10 | 0 | 2 | 0 | 8 (8) | 0 | 0 | 80.0% | 2.2% | 7.1% |
| pallets__flask | 9 | 0 | 1 | 0 | 8 (0) | 0 | 0 | 88.9% | 2.0% | 7.1% |
| **all** | 449 | 10 | 5 | 5 | 112 (73) | 1 | 316 | 24.9% | 100% | 100% |

## Inclusion per repository

Cases that ran (rows, any status), reproduced, reproduced but excluded by the inclusion rule (more than 10% of tests failing at base; universe under 5 s; a case failing both is in both columns), and counted.

| repository | sampled | ran | reproduced | excluded: >10% failing at base | excluded: universe < 5 s | counted | not yet run, instance predicted included | forecast counted (95% interval) |
|---|---|---|---|---|---|---|---|---|
| sympy__sympy | 140 | 0 | 0 | 0 | 0 | 0 | 0 | not forecast (140 cases with no base data yet) |
| sphinx-doc__sphinx | 130 | 26 | 15 | 0 | 0 | 15 | 104 | 103 (95-108) |
| pydata__xarray | 95 | 30 | 29 | 10 | 0 | 19 | 56 | 66 (62-69) |
| pylint-dev__pylint | 34 | 31 | 25 | 8 | 0 | 17 | 1 | 18 (18-18) |
| mwaskom__seaborn | 31 | 27 | 27 | 13 | 0 | 14 | 1 | 15 (15-15) |
| pytest-dev__pytest | 10 | 10 | 8 | 0 | 0 | 8 | 0 | 8 (8-8) |
| pallets__flask | 9 | 9 | 8 | 8 | 8 | 0 | 0 | 0 (0-0) |
| **all** | 449 | 133 | 112 | 39 | 8 | 73 | 162 | 209 (198-218) without the 140 unforecast |

Reproduction rate so far: 112 of 133 cases that ran (84%, 95% interval 77-89%). **Caveat:** 133 cases from 59 instances of 6 repositories; cases of one instance share its environment and inclusion, so the effective sample is nearer the number of instances, and the interval above is too narrow. sympy (140 cases) has no base data yet: if every sympy case were included it would add about 118 (108-125); if none, 0. A plain check, counted per case so far times the whole sample: 0.55 x 449 = 246.

## sympy (fixed-order subset)

sympy cases run: 0 of 140 (0 of 53 instances), in the fixed order of SYMPY_ORDER.json (the sample's stored, seeded order). No time cut-off so far.
