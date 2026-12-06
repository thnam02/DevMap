# B3: agent regressions (Proviso v2.5.1)

Rows: 61 of 449 cases. ok 55; reproduced 49, of which counted (inclusion rule) 31; not reproduced 6; not runnable 5; skip 0; error 1; harness (not results) 0; killed for memory (not results) 0. Reproduced through a collection failure: session 9, files 0.

Inclusion rule (B1b's, per instance): an instance with more than 10% of its tests failing at the base, or a universe under 5 s, is excluded from the counted results and kept in the data, marked (`inclusion`). *Session*: the whole session fails to collect after the patch, so every universe test counts as failing; any tool that runs one test shows those, so the counted cases are also given without them. Every tool table is given three ways: counted cases; counted cases without session-level collection failures; every reproduced case that ran.

## Counted cases (inclusion rule)

Reproduced cases of included instances. Cases: 31.

| Tool | Cases | Every broken test selected | At least one selected | None selected | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|
| run_all | 31 | 31 (100%) | 31 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| proviso | 31 | 30 (97%) | 31 (100%) | 0 (0%) | 22.0 | 76.3 | 78.3 |
| traditional | 31 | 30 (97%) | 31 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| testmon | 31 | 26 (84%) | 31 (100%) | 0 (0%) | 35.1 | 34.6 | 65.6 |
| namerts | 26 | 22 (85%) | 25 (96%) | 1 (4%) | 65.9 | 87.5 | 93.0 |
| ekstap | 31 | 30 (97%) | 30 (97%) | 1 (3%) | 100.0 | 100.0 | 103.1 |
| tdad | 31 | 6 (19%) | 16 (52%) | 15 (48%) | 3.1 | 1.1 | 2.1 |

## Counted cases, without session-level collection failures

As above, without the cases whose whole session fails to collect. Cases: 27.

| Tool | Cases | Every broken test selected | At least one selected | None selected | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|
| run_all | 27 | 27 (100%) | 27 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| proviso | 27 | 26 (96%) | 27 (100%) | 0 (0%) | 21.3 | 59.0 | 61.0 |
| traditional | 27 | 26 (96%) | 27 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| testmon | 27 | 22 (81%) | 27 (100%) | 0 (0%) | 35.1 | 34.6 | 65.6 |
| namerts | 24 | 21 (88%) | 24 (100%) | 0 (0%) | 65.9 | 87.5 | 93.0 |
| ekstap | 27 | 26 (96%) | 26 (96%) | 1 (4%) | 100.0 | 100.0 | 103.1 |
| tdad | 27 | 2 (7%) | 12 (44%) | 15 (56%) | 3.1 | 1.4 | 2.1 |

## Every reproduced case that ran

Every reproduced case, included or not. Cases: 49.

| Tool | Cases | Every broken test selected | At least one selected | None selected | % tests (median) | % test time (median) | End-to-end % (median) |
|---|---|---|---|---|---|---|---|
| run_all | 49 | 49 (100%) | 49 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| proviso | 49 | 48 (98%) | 49 (100%) | 0 (0%) | 5.9 | 29.8 | 30.6 |
| traditional | 49 | 48 (98%) | 49 (100%) | 0 (0%) | 100.0 | 100.0 | 100.0 |
| testmon | 49 | 41 (84%) | 49 (100%) | 0 (0%) | 10.2 | 18.4 | 33.0 |
| namerts | 44 | 31 (70%) | 38 (86%) | 6 (14%) | 14.9 | 24.4 | 73.9 |
| ekstap | 49 | 48 (98%) | 48 (98%) | 1 (2%) | 100.0 | 100.0 | 103.5 |
| tdad | 49 | 12 (24%) | 26 (53%) | 23 (47%) | 3.7 | 2.1 | 3.1 |

## Notes

- **Collection failures, when counted.** A test file that fails to import or collect after the patch counts as failing (file level); when the whole session fails to collect, every universe test counts as failing. Either counts as caused by the patch only when (a) the same collection succeeds at the base in the same environment (the instance's base run) and (b) the patched tree's collection fails again on a second attempt (for the session, the full run's own retry; for files, `pytest --collect-only` of those files). If it passes on the second attempt the case is run again. A patched run with no outcomes that is not a collection failure is status harness, with its last 50 lines, and not a result.
- **Session-level stage.** Of 9 session-level cases: conftest 8, start-up 1. *start-up*: pytest stopped on an exception raised by the patched code before collecting any test (the project under test is pytest itself, or a plugin it loads); counted as a session-level collection failure.
- **Scoring in session-level cases.** Every universe test counts as failing. A tool shows the error when its own run does: it selected at least one test (that run fails to collect), or its own selection run crashed on the same error. testmon's selection run collects the patched tree, so it crashes there ('no collection output'): scored as its run showing the error (9 case(s)); its share of tests and time is not known there and is left out of the medians. A tool that selects nothing misses every test (NameRTS in these cases).
- **pylint-dev__pylint-4398::test/20240728_sweagent_gpt4o: a hang.** A pytest run did not end within the 1800 s limit in step 'reruns (confirm, 3 after the patch and 3 at the base)' (1853.3 s; the full run took 52.0 s). Recorded as status error and not retried (user, 2026-12-06); its instance is excluded by the inclusion rule anyway.

## Collection failures by repository and by agent submission

Over every reproduced case (49); *counted* = of an instance included by the inclusion rule. Collection failures: 9 (session 9, files 0).

| Repository | Reproduced | Session | Files | Collection failures, counted |
|---|---|---|---|---|
| mwaskom__seaborn | 8 | 0 | 0 | 0 |
| pallets__flask | 6 | 4 | 0 | 0 |
| pydata__xarray | 13 | 0 | 0 | 0 |
| pylint-dev__pylint | 10 | 3 | 0 | 2 |
| pytest-dev__pytest | 5 | 2 | 0 | 2 |
| sphinx-doc__sphinx | 7 | 0 | 0 | 0 |

| Agent submission | Reproduced | Session | Files | Cases (stage; counted) |
|---|---|---|---|---|
| lite/20250515_codartai | 4 | 2 | 0 | pallets__flask-5063 (conftest); pytest-dev__pytest-11143 (start-up, counted) |
| lite/20240808_RepoGraph_gpt4o | 1 | 1 | 0 | pallets__flask-4992 (conftest) |
| lite/20250207_aegis_o3mini | 1 | 1 | 0 | pallets__flask-4045 (conftest) |
| test/20240620_sweagent_claude3.5sonnet | 5 | 1 | 0 | pylint-dev__pylint-4492 (conftest, counted) |
| test/20240820_honeycomb | 9 | 1 | 0 | pytest-dev__pytest-8428 (conftest, counted) |
| test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 | 3 | 1 | 0 | pylint-dev__pylint-6059 (conftest) |
| test/20250227_sweagent-claude-3-7-20250219 | 2 | 1 | 0 | pallets__flask-4575 (conftest) |
| verified/20250726_mini-v1.0.0_gemini-2.5-flash | 1 | 1 | 0 | pylint-dev__pylint-4970 (conftest, counted) |

8 of 20 submissions with a reproduced case have a collection failure; the other 12 have none. The most from one submission is 2 (lite/20250515_codartai).

## Not reproduced

- the patch breaks no test here: 5
- the patch has no change of its own once SWE-bench's install-step edits are remov: 1

Of those that break no test here: SWE-bench log artifact 5, other 1.

## Per repository

No replacement cases are drawn: the 449 stay as sampled. *Artifact*: breaks no test here, and the sample's broken tests are explained by SWE-bench reversing its own install-step hunk (results/swe/INSTALL_EDITS.md).

| repository | sampled | artifacts | not reproduced, other | not runnable | reproduced (included) | skip/error/harness/killed | not yet run | reproduced / sampled | share of sample | share of reproduced |
|---|---|---|---|---|---|---|---|---|---|---|
| sympy__sympy | 140 | 0 | 0 | 0 | 0 (0) | 0 | 140 | 0.0% | 31.2% | 0.0% |
| sphinx-doc__sphinx | 130 | 5 | 0 | 0 | 7 (7) | 0 | 118 | 5.4% | 29.0% | 14.3% |
| pydata__xarray | 95 | 0 | 0 | 0 | 13 (11) | 0 | 82 | 13.7% | 21.2% | 26.5% |
| pylint-dev__pylint | 34 | 0 | 0 | 5 | 10 (6) | 1 | 18 | 29.4% | 7.6% | 20.4% |
| mwaskom__seaborn | 31 | 0 | 0 | 0 | 8 (2) | 0 | 23 | 25.8% | 6.9% | 16.3% |
| pytest-dev__pytest | 10 | 0 | 0 | 0 | 5 (5) | 0 | 5 | 50.0% | 2.2% | 10.2% |
| pallets__flask | 9 | 0 | 1 | 0 | 6 (0) | 0 | 2 | 66.7% | 2.0% | 12.2% |
| **all** | 449 | 5 | 1 | 5 | 49 (31) | 1 | 388 | 10.9% | 100% | 100% |

## Inclusion per repository

Cases that ran (rows, any status), reproduced, reproduced but excluded by the inclusion rule (more than 10% of tests failing at base; universe under 5 s; a case failing both is in both columns), and counted.

| repository | sampled | ran | reproduced | excluded: >10% failing at base | excluded: universe < 5 s | counted | not yet run, instance predicted included | forecast counted (95% interval) |
|---|---|---|---|---|---|---|---|---|
| sympy__sympy | 140 | 0 | 0 | 0 | 0 | 0 | 0 | not forecast (140 cases with no base data yet) |
| sphinx-doc__sphinx | 130 | 12 | 7 | 0 | 0 | 7 | 118 | 102 (88-111) |
| pydata__xarray | 95 | 13 | 13 | 2 | 0 | 11 | 65 | 63 (56-68) |
| pylint-dev__pylint | 34 | 16 | 10 | 4 | 0 | 6 | 14 | 17 (16-18) |
| mwaskom__seaborn | 31 | 8 | 8 | 6 | 0 | 2 | 13 | 12 (11-13) |
| pytest-dev__pytest | 10 | 5 | 5 | 0 | 0 | 5 | 5 | 9 (8-9) |
| pallets__flask | 9 | 7 | 6 | 6 | 6 | 0 | 0 | 0 (0-0) |
| **all** | 449 | 61 | 49 | 18 | 6 | 31 | 215 | 204 (179-221) without the 140 unforecast |

Reproduction rate so far: 49 of 61 cases that ran (80%, 95% interval 69-88%). **Caveat:** 61 cases from 32 instances of 6 repositories; cases of one instance share its environment and inclusion, so the effective sample is nearer the number of instances, and the interval above is too narrow. sympy (140 cases) has no base data yet: if every sympy case were included it would add about 112 (96-124); if none, 0. A plain check, counted per case so far times the whole sample: 0.51 x 449 = 228.

## sympy (fixed-order subset)

sympy cases run: 0 of 140 (0 of 53 instances), in the fixed order of SYMPY_ORDER.json (the sample's stored, seeded order). No time cut-off so far.
