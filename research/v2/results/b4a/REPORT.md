# B4a: what the agents tested after their last edit

Written 2026-12-08 10:21Z by `research/v2/b4a.py` (user, 2026-12-08). Read-only: no tool and no test was run, nothing in src/ changed, B3's rows and work files were only read. Rule: [RULE.md](RULE.md), committed before any session was parsed (97fa1cc) and applied unchanged; its addendum (dated 2026-12-08, added after the first results at the user's request) defines sections 3.2 to 3.4 and how unclear cases are reported. Sessions: the public `swe-bench-submissions` store over HTTPS, downloaded once and kept outside the repository (`<PROVISO_WORK>/swe/trajs/files/`); the list is [sessions.json](sessions.json), the derived data [extract.jsonl](extract.jsonl).

## 1. Cases with a published session

183 of B3's 449 cases (the plan's figure: 183). Downloaded: 183; none refused, 258 MB. 25 distinct agents (submissions) from 9 agent frameworks, on 7 repositories.

## 2. Extraction

- Sessions parsed: 173; last edit to a non-test source file located in 171.
- Cases with a test command after the last edit: 15; test commands after the last edit in all: 78; of them on the agent's own test files only: 31.
- Cases where an output after the last edit shows any failing test: 7.
- Cases that ran own scripts (not tests of the repository) after the last edit: 86.
- Session end: submitted 83, submitted (exit_cost) 57, Submitted 30, None 3.

## 3. Classes

Percentages are over the 171 classified cases; the 12 unclear cases are left out (session has no command log: 10; no source edit located: 2).

| Class | Cases | % of classified | non-sympy | sympy |
|---|---|---|---|---|
| no test after the last edit | 156 | 91% | 113 | 43 |
| tested, none of the broken tests | 3 | 2% | 3 | 0 |
| ran a broken test and saw it fail | 6 | 4% | 6 | 0 |
| ran a broken test, outcome not visible | 6 | 4% | 5 | 1 |
| unclear (left out) | 12 | - | 7 | 5 |

Unclear, reported apart:

- **session has no command log**: 10 (20241023_emergent 3, 20240829_Isoform 2, 20241212_epam-ai-run-claude-3-5-sonnet 2, 20240808_RepoGraph_gpt4o 1, 20250228_epam-ai-run-claude-3-5-sonnet 1, 20250619_KGCompass_claude-3.5-sonnet-20241022 1).
- **no source edit located**: 2 (20240728_sweagent_gpt4o 1, 20250807_mini-v1.7.0_gpt-5-nano 1).

Of the 6 cases 'ran a broken test, outcome not visible', 1 case(s) have outputs whose only summary reports passing tests and no failure (for example a cut output ending 'N passed'); the rule keeps them in this class because no line names the broken test.

### 3.1 No test after the last edit, split (addendum A1)

| What the agent ran after its last edit | Cases | % of the class | % of classified |
|---|---|---|---|
| ran nothing after it | 48 | 31% | 28% |
| ran only code the agent wrote | 84 | 54% | 49% |
| ran other commands, no project test | 24 | 15% | 14% |

Of the cases that ran only code the agent wrote, 37 also ran other commands (the subclass takes own code first). Commands in 'ran other commands' (first word, cases): `rm` 8, `cd` 8, `sphinx-build` 6, `cat` 5, `grep` 4, `make` 3, `pylint` 2, `ls` 2, `python` 1, `mkdir` 1, `sed` 1.

### 3.2 The main figure counted other ways (addendum A2)

| Count | No test | Of | % |
|---|---|---|---|
| Main: no test command after the last edit | 156 | 171 | 91% |
| Main, counting runs on the agent's own test files as no test | 157 | 171 | 92% |
| (a) last edits of ≤3 lines that only remove or comment out code ignored | 156 | 171 | 91% |
| (b) no project test after the first source edit | 149 | 171 | 87% |
| (c) never ran a project test in the session | 149 | 171 | 87% |

All four over the 171 classified cases (12 unclear left out). (a): 6 case(s) had a trivial last edit ignored; 0 case(s) became unclear under (a) and are left out of its row. (b) and (c) count project tests only: a runner on the agent's own test files is not a project test.

### 3.3 By agent and by repository

25 distinct agents (submissions), 9 frameworks. Classes: no test after the last edit, tested none of the broken tests, saw a broken test fail, ran one with the outcome not visible.

| Agent (submission) | Cases | no test | tested none | saw fail | not visible | unclear | no test, % of classified |
|---|---|---|---|---|---|---|---|
| 20240728_sweagent_gpt4o | 63 | 60 | 0 | 1 | 1 | 1 | 97% |
| 20240620_sweagent_claude3.5sonnet | 45 | 42 | 1 | 1 | 1 | 0 | 93% |
| 20250227_sweagent-claude-3-7-20250219 | 18 | 17 | 0 | 1 | 0 | 0 | 94% |
| 20251027_salesforce_SAGE | 8 | 2 | 0 | 3 | 3 | 0 | 25% |
| 20250720_mini-v0.0.0-gpt-4o-2024-11-20 | 5 | 5 | 0 | 0 | 0 | 0 | 100% |
| 20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct | 4 | 4 | 0 | 0 | 0 | 0 | 100% |
| 20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct | 4 | 4 | 0 | 0 | 0 | 0 | 100% |
| 20250726_mini-v1.0.0_gemini-2.5-pro | 4 | 4 | 0 | 0 | 0 | 0 | 100% |
| 20250807_mini-v1.7.0_gpt-oss-120b | 4 | 3 | 1 | 0 | 0 | 0 | 75% |
| 20240725_opendevin_codeact_v1.8_claude35sonnet | 3 | 2 | 0 | 0 | 1 | 0 | 67% |
| 20241023_emergent | 3 | 0 | 0 | 0 | 0 | 3 | - |
| 20250807_mini-v1.7.0_gpt-5-nano | 3 | 2 | 0 | 0 | 0 | 1 | 100% |
| 20240829_Isoform | 2 | 0 | 0 | 0 | 0 | 2 | - |
| 20241212_epam-ai-run-claude-3-5-sonnet | 2 | 0 | 0 | 0 | 0 | 2 | - |
| 20250726_mini-v1.0.0_gemini-2.5-flash | 2 | 2 | 0 | 0 | 0 | 0 | 100% |
| 20250726_mini-v1.0.0_o3-2025-04-16 | 2 | 2 | 0 | 0 | 0 | 0 | 100% |
| 20250822_mini-v1.9.1_glm-4.5 | 2 | 2 | 0 | 0 | 0 | 0 | 100% |
| 20251201_mini-v1.17.1_glm-4.6 | 2 | 1 | 1 | 0 | 0 | 0 | 50% |
| 20240808_RepoGraph_gpt4o | 1 | 0 | 0 | 0 | 0 | 1 | - |
| 20250228_epam-ai-run-claude-3-5-sonnet | 1 | 0 | 0 | 0 | 0 | 1 | - |
| 20250511_sweagent_lm_32b | 1 | 1 | 0 | 0 | 0 | 0 | 100% |
| 20250619_KGCompass_claude-3.5-sonnet-20241022 | 1 | 0 | 0 | 0 | 0 | 1 | - |
| 20251124_mini-v1.16.0_claude-opus-4-5-20251101 | 1 | 1 | 0 | 0 | 0 | 0 | 100% |
| 20251209_mini-v1.17.2_devstral-small-2512 | 1 | 1 | 0 | 0 | 0 | 0 | 100% |
| 20251210_mini-v1.17.2_kimi-k2-thinking | 1 | 1 | 0 | 0 | 0 | 0 | 100% |

| Framework | Cases | no test | tested none | saw fail | not visible | unclear | no test, % of classified |
|---|---|---|---|---|---|---|---|
| SWE-agent | 127 | 120 | 1 | 3 | 2 | 1 | 95% |
| mini-swe-agent | 35 | 32 | 2 | 0 | 0 | 1 | 94% |
| Salesforce SAGE | 8 | 2 | 0 | 3 | 3 | 0 | 25% |
| OpenDevin | 3 | 2 | 0 | 0 | 1 | 0 | 67% |
| emergent | 3 | 0 | 0 | 0 | 0 | 3 | - |
| epam-ai-run | 3 | 0 | 0 | 0 | 0 | 3 | - |
| Isoform | 2 | 0 | 0 | 0 | 0 | 2 | - |
| KGCompass | 1 | 0 | 0 | 0 | 0 | 1 | - |
| RepoGraph | 1 | 0 | 0 | 0 | 0 | 1 | - |

| Repository | Cases | no test | tested none | saw fail | not visible | unclear | no test, % of classified |
|---|---|---|---|---|---|---|---|
| sphinx-doc__sphinx | 66 | 51 | 2 | 4 | 5 | 4 | 82% |
| sympy__sympy | 49 | 43 | 0 | 0 | 1 | 5 | 98% |
| pydata__xarray | 39 | 35 | 1 | 2 | 0 | 1 | 92% |
| pylint-dev__pylint | 14 | 14 | 0 | 0 | 0 | 0 | 100% |
| mwaskom__seaborn | 10 | 9 | 0 | 0 | 0 | 1 | 100% |
| pallets__flask | 4 | 3 | 0 | 0 | 0 | 1 | 100% |
| pytest-dev__pytest | 1 | 1 | 0 | 0 | 0 | 0 | 100% |

### 3.4 The 20 cases of the earlier check (TRAJ_FEASIBILITY.md, 2026-11-29)

| Case | Earlier class | This rule | Agrees | Why they differ |
|---|---|---|---|---|
| mwaskom__seaborn-2846 (20240620_sweagent_claude3.5son) | (a) no test after the last edit | no test after the last edit | yes |  |
| mwaskom__seaborn-2979 (20240728_sweagent_gpt4o) | (a) no test after the last edit | no test after the last edit | yes |  |
| mwaskom__seaborn-2979 (20250227_sweagent-claude-3-7-2) | (a) no test after the last edit | no test after the last edit | yes |  |
| mwaskom__seaborn-3187 (20251210_mini-v1.17.2_kimi-k2-) | (a) no test after the last edit | no test after the last edit | yes |  |
| pydata__xarray-4966 (20250720_mini-v0.0.0-Llama-4-M) | (b) tested, none of the broken tests | no test after the last edit | **no** | test commands after it then: `python test_unsigned_attribute.py`; now: none (a python run of the agent's own file, or a command that only names a runner, is not a test command under RULE.md) |
| pydata__xarray-6721 (20250720_mini-v0.0.0-gpt-4o-20) | (a) no test after the last edit | no test after the last edit | yes |  |
| pydata__xarray-6744 (20251201_mini-v1.17.1_glm-4.6) | (b) tested, none of the broken tests | no test after the last edit | **no** | last edit at step 108 then, 109 now (now any non-test source file, not only the patch's files); test commands after it then: `python test_comprehensive.py`; now: none (a python run of the agent's own file, or a command that only names a runner, is not a test command under RULE.md) |
| pydata__xarray-6992 (20250807_mini-v1.7.0_gpt-oss-1) | (d) unclear or outcome not visible | tested, none of the broken tests | **no** | the broken tests' file was targeted, but `-k repr` does not match their names, so they did not run |
| pydata__xarray-7229 (20250726_mini-v1.0.0_gemini-2.) | (a) no test after the last edit | no test after the last edit | yes |  |
| pydata__xarray-7393 (20240728_sweagent_gpt4o) | (a) no test after the last edit | no test after the last edit | yes |  |
| pylint-dev__pylint-8898 (20250822_mini-v1.9.1_glm-4.5) | (b) tested, none of the broken tests | no test after the last edit | **no** | last edit at step 39 then, 34 now (now any non-test source file, not only the patch's files); test commands after it then: `python test_backward_compatibility.py`; now: none (a python run of the agent's own file, or a command that only names a runner, is not a test command under RULE.md) |
| sphinx-doc__sphinx-10435 (20250807_mini-v1.7.0_gpt-5-nan) | (d) unclear or outcome not visible | unclear | yes |  |
| sphinx-doc__sphinx-9591 (20250720_mini-v0.0.0-Llama-4-S) | (a) no test after the last edit | no test after the last edit | yes |  |
| sphinx-doc__sphinx-9591 (20250726_mini-v1.0.0_o3-2025-0) | (d) unclear or outcome not visible | no test after the last edit | **no** | last edit at step None then, 39 now (now any non-test source file, not only the patch's files) |
| sphinx-doc__sphinx-9602 (20251124_mini-v1.16.0_claude-o) | (d) unclear or outcome not visible | no test after the last edit | **no** | last edit at step None then, 88 now (now any non-test source file, not only the patch's files); test commands after it then: `git diff setup.py tox.ini`, `git checkout setup.py tox.ini`; now: none (a python run of the agent's own file, or a command that only names a runner, is not a test command under RULE.md) |
| sphinx-doc__sphinx-9658 (20250511_sweagent_lm_32b) | (a) no test after the last edit | no test after the last edit | yes |  |
| sympy__sympy-21379 (20250726_mini-v1.0.0_gemini-2.) | (a) no test after the last edit | no test after the last edit | yes |  |
| sympy__sympy-21379 (20251209_mini-v1.17.2_devstral) | (a) no test after the last edit | no test after the last edit | yes |  |
| sympy__sympy-22456 (20240620_sweagent_claude3.5son) | (b) tested, none of the broken tests | no test after the last edit | **no** | test commands after it then: `python sympy/codegen/tests/test_string_invariance.py`; now: none (a python run of the agent's own file, or a command that only names a runner, is not a test command under RULE.md) |
| sympy__sympy-24213 (20240728_sweagent_gpt4o) | (a) no test after the last edit | no test after the last edit | yes |  |

Agreement: 13 of 20.

## 4. Join with B3's rows

B3 rows with status ok for 129 of the 183 cases; 49 sympy case(s) still to come (they join as B3's sympy lane finishes them; rerun `b4a.py report`).
- **Broken tests selected**: B3's own flags, on B3's reproduced broken tests, over the cases where B3 reproduced them; given on all of these and on the counted cases only (B3's inclusion rule, `inclusion.included`).
- **Share of test time**: B3's `pct_time`, the tool's test time as a share of the whole suite's time on the patched run; median over the class's cases with a B3 row (all / counted only).
- **× the agent's tests**: the tool's test time divided by the time of the repository tests the agent ran after its last edit, both from the patched run's per-test durations (A_outcomes.json); median over the cases where the agent's tests resolve to at least one test id.

### no test after the last edit: 156 cases, 108 with a B3 row

B3 reproduced the broken tests in 83 of these 108 cases, 59 of them counted. The agent's own tests after the last edit resolve to test ids in 0 case(s).

| Tool | every / at least one / none broken test selected, reproduced | same, counted only | median share of test time, all / counted | × the agent's tests |
|---|---|---|---|---|
| run all | 83 / 83 / 0 of 83 | 59 / 59 / 0 of 59 | 100% (108) / 100% (84) | - (0) |
| ValueRTS | 78 / 83 / 0 of 83 | 55 / 59 / 0 of 59 | 41% (108) / 32% (84) | - (0) |
| traditional rule | 80 / 83 / 0 of 83 | 57 / 59 / 0 of 59 | 100% (108) / 100% (84) | - (0) |
| testmon | 69 / 79 / 4 of 83 | 50 / 57 / 2 of 59 | 29% (98) / 34% (77) | - (0) |
| NameRTS | 62 / 73 / 8 of 81 | 45 / 53 / 5 of 58 | 84% (106) / 87% (83) | - (0) |
| EkstaP | 81 / 81 / 1 of 82 | 58 / 58 / 1 of 59 | 100% (107) / 100% (84) | - (0) |
| TDAD | 19 / 57 / 26 of 83 | 15 / 44 / 15 of 59 | 4% (108) / 4% (84) | - (0) |

### tested, none of the broken tests: 3 cases, 3 with a B3 row

B3 reproduced the broken tests in 2 of these 3 cases, 2 of them counted. The agent's own tests after the last edit resolve to test ids in 2 case(s) (median 5.5 tests, 0.02 s).

| Tool | every / at least one / none broken test selected, reproduced | same, counted only | median share of test time, all / counted | × the agent's tests |
|---|---|---|---|---|
| run all | 2 / 2 / 0 of 2 | 2 / 2 / 0 of 2 | 100% (3) / 100% (3) | 3921× (2) |
| ValueRTS | 1 / 2 / 0 of 2 | 1 / 2 / 0 of 2 | 55% (3) / 55% (3) | 1239× (2) |
| traditional rule | 1 / 2 / 0 of 2 | 1 / 2 / 0 of 2 | 58% (3) / 58% (3) | 3438× (2) |
| testmon | 1 / 2 / 0 of 2 | 1 / 2 / 0 of 2 | 55% (3) / 55% (3) | 1243× (2) |
| NameRTS | 2 / 2 / 0 of 2 | 2 / 2 / 0 of 2 | 61% (3) / 61% (3) | 2556× (2) |
| EkstaP | 2 / 2 / 0 of 2 | 2 / 2 / 0 of 2 | 100% (3) / 100% (3) | 3921× (2) |
| TDAD | 0 / 2 / 0 of 2 | 0 / 2 / 0 of 2 | 8% (3) / 8% (3) | 95× (2) |

### ran a broken test and saw it fail: 6 cases, 6 with a B3 row

B3 reproduced the broken tests in 2 of these 6 cases, 2 of them counted. The agent's own tests after the last edit resolve to test ids in 6 case(s) (median 95.0 tests, 1.82 s).

| Tool | every / at least one / none broken test selected, reproduced | same, counted only | median share of test time, all / counted | × the agent's tests |
|---|---|---|---|---|
| run all | 2 / 2 / 0 of 2 | 2 / 2 / 0 of 2 | 100% (6) / 100% (6) | 57× (6) |
| ValueRTS | 2 / 2 / 0 of 2 | 2 / 2 / 0 of 2 | 34% (6) / 34% (6) | 9× (6) |
| traditional rule | 2 / 2 / 0 of 2 | 2 / 2 / 0 of 2 | 100% (6) / 100% (6) | 57× (6) |
| testmon | 2 / 2 / 0 of 2 | 2 / 2 / 0 of 2 | 60% (6) / 60% (6) | 12× (6) |
| NameRTS | 2 / 2 / 0 of 2 | 2 / 2 / 0 of 2 | 48% (6) / 48% (6) | 7× (6) |
| EkstaP | 2 / 2 / 0 of 2 | 2 / 2 / 0 of 2 | 100% (6) / 100% (6) | 57× (6) |
| TDAD | 0 / 0 / 2 of 2 | 0 / 0 / 2 of 2 | 6% (6) / 6% (6) | 2× (6) |

### ran a broken test, outcome not visible: 6 cases, 5 with a B3 row

B3 reproduced the broken tests in 1 of these 5 cases, 1 of them counted. The agent's own tests after the last edit resolve to test ids in 5 case(s) (median 58 tests, 1.47 s).

| Tool | every / at least one / none broken test selected, reproduced | same, counted only | median share of test time, all / counted | × the agent's tests |
|---|---|---|---|---|
| run all | 1 / 1 / 0 of 1 | 1 / 1 / 0 of 1 | 100% (5) / 100% (5) | 29× (5) |
| ValueRTS | 1 / 1 / 0 of 1 | 1 / 1 / 0 of 1 | 30% (5) / 30% (5) | 9× (5) |
| traditional rule | 1 / 1 / 0 of 1 | 1 / 1 / 0 of 1 | 30% (5) / 30% (5) | 9× (5) |
| testmon | 1 / 1 / 0 of 1 | 1 / 1 / 0 of 1 | 42% (5) / 42% (5) | 13× (5) |
| NameRTS | 1 / 1 / 0 of 1 | 1 / 1 / 0 of 1 | 47% (5) / 47% (5) | 21× (5) |
| EkstaP | 1 / 1 / 0 of 1 | 1 / 1 / 0 of 1 | 100% (5) / 100% (5) | 29× (5) |
| TDAD | 0 / 0 / 1 of 1 | 0 / 0 / 1 of 1 | 4% (5) / 4% (5) | 1× (5) |

### unclear: 12 cases, 7 with a B3 row

B3 reproduced the broken tests in 6 of these 7 cases, 5 of them counted. The agent's own tests after the last edit resolve to test ids in 0 case(s).

| Tool | every / at least one / none broken test selected, reproduced | same, counted only | median share of test time, all / counted | × the agent's tests |
|---|---|---|---|---|
| run all | 6 / 6 / 0 of 6 | 5 / 5 / 0 of 5 | 100% (6) / 100% (5) | - (0) |
| ValueRTS | 5 / 6 / 0 of 6 | 4 / 5 / 0 of 5 | 45% (6) / 22% (5) | - (0) |
| traditional rule | 5 / 6 / 0 of 6 | 4 / 5 / 0 of 5 | 75% (6) / 82% (5) | - (0) |
| testmon | 5 / 6 / 0 of 6 | 4 / 5 / 0 of 5 | 28% (5) / 28% (5) | - (0) |
| NameRTS | 4 / 5 / 1 of 6 | 4 / 5 / 0 of 5 | 26% (6) / 38% (5) | - (0) |
| EkstaP | 6 / 6 / 0 of 6 | 5 / 5 / 0 of 5 | 100% (6) / 100% (5) | - (0) |
| TDAD | 2 / 4 / 2 of 6 | 1 / 3 / 2 of 5 | 10% (6) / 9% (5) | - (0) |

## 5. Sample sheet for two readers

[SAMPLE_SHEET.csv](SAMPLE_SHEET.csv): every unclear case (12) and 30 others drawn at random (seed 20261208), in a shuffled order (seed 20261209), each with its session excerpt after the last edit and two empty label columns. The sheet shows no class, reason or why a case is in it; the rule's own label (the third label), its reason and why the case was drawn are in [SAMPLE_KEY.csv](SAMPLE_KEY.csv), to be opened only after both readers have labelled. For sessions with no command log the excerpt is the start of the stored file. Instructions for the readers: [READERS.md](READERS.md).

## Notes

- Test commands and their targets are read from free text by pattern; a test run inside a script the agent wrote, or inside a Python one-liner without a runner call, is not seen as a test command.
- A broken test counts as seen failing only when its name (or its file's collection error) appears on a failing line of that command's output; quiet runs and summaries give 'not visible'.
- The broken tests used for the class are sample.json's (SWE-bench's evaluation); the join's flags are on B3's reproduced broken tests, which can differ.
- The extraction code was corrected once before the first report, after a first pass: 21 sessions had given no located edit, because some formats were read as 0 steps and some write commands were not read. The fixes were: OpenDevin's session format is now read; localize-and-repair pipelines, high-level action logs, the nested epam format and a text log are reported as 'cannot be read'; `sed -i` with line continuations, `apply_patch` blocks, Python heredocs or scripts that write a named repository file, and paths relative to the agent's working directory are now read. The rule (RULE.md) was not changed.
- With the addendum the extraction also reads `mv`/`cp` into a directory as a write of the file it moves.
- TRAJ_FEASIBILITY.md counted all 183 sessions as readable formats; 10 of them hold no command log this rule can read.

