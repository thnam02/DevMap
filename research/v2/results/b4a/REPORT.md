# B4a: what the agents tested after their last edit

Written 2026-12-08 10:07Z by `research/v2/b4a.py` (user, 2026-12-08). Read-only: no tool and no test was run, nothing in src/ changed, B3's rows and work files were only read. Rule: [RULE.md](RULE.md), committed before any session was parsed (97fa1cc) and applied unchanged. Sessions: the public `swe-bench-submissions` store over HTTPS, downloaded once and kept outside the repository (`<PROVISO_WORK>/swe/trajs/files/`); the list is [sessions.json](sessions.json), the derived data [extract.jsonl](extract.jsonl).

## 1. Cases with a published session

183 of B3's 449 cases (the plan's figure: 183). Downloaded: 183; none refused, 258 MB.

| Repository | Cases | Agents (submissions) |
|---|---|---|
| sphinx-doc__sphinx | 66 | 17 |
| sympy__sympy | 49 | 16 |
| pydata__xarray | 39 | 10 |
| pylint-dev__pylint | 14 | 5 |
| mwaskom__seaborn | 10 | 6 |
| pallets__flask | 4 | 4 |
| pytest-dev__pytest | 1 | 1 |

Agents: 20240728_sweagent_gpt4o 63, 20240620_sweagent_claude3.5sonnet 45, 20250227_sweagent-claude-3-7-20250219 18, 20251027_salesforce_SAGE 8, 20250720_mini-v0.0.0-gpt-4o-2024-11-20 5, 20250807_mini-v1.7.0_gpt-oss-120b 4, 20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct 4, 20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct 4, 20250726_mini-v1.0.0_gemini-2.5-pro 4, 20241023_emergent 3, 20240725_opendevin_codeact_v1.8_claude35sonnet 3, 20250807_mini-v1.7.0_gpt-5-nano 3, 20250726_mini-v1.0.0_gemini-2.5-flash 2, 20250822_mini-v1.9.1_glm-4.5 2, 20240829_Isoform 2, 20250726_mini-v1.0.0_o3-2025-04-16 2, 20251201_mini-v1.17.1_glm-4.6 2, 20241212_epam-ai-run-claude-3-5-sonnet 2, 20240808_RepoGraph_gpt4o 1, 20251210_mini-v1.17.2_kimi-k2-thinking 1, 20250228_epam-ai-run-claude-3-5-sonnet 1, 20250619_KGCompass_claude-3.5-sonnet-20241022 1, 20251124_mini-v1.16.0_claude-opus-4-5-20251101 1, 20250511_sweagent_lm_32b 1, 20251209_mini-v1.17.2_devstral-small-2512 1.

## 2. Extraction

- Sessions parsed: 173; last edit to a non-test source file located in 171.
- Cases with a test command after the last edit: 15; test commands after the last edit in all: 78; of them on the agent's own test files only: 31.
- Cases where an output after the last edit shows any failing test: 7.
- Cases that ran own scripts (not tests of the repository) after the last edit: 86.
- Session end: submitted 83, submitted (exit_cost) 57, Submitted 30, None 3.

## 3. Classes

| Class | Cases | non-sympy | sympy |
|---|---|---|---|
| no test after the last edit | 156 | 113 | 43 |
| tested, none of the broken tests | 3 | 3 | 0 |
| ran a broken test and saw it fail | 6 | 6 | 0 |
| ran a broken test, outcome not visible | 6 | 5 | 1 |
| unclear | 12 | 7 | 5 |

Unclear, by cause: the session cannot be read (10); no edit to a non-test source file located (2).

### The 20 cases of the earlier check (TRAJ_FEASIBILITY.md, 2026-11-29)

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

B3 rows with status ok for 129 of the 183 cases; 49 sympy case(s) still to come (they join as B3's sympy lane finishes them; rerun `b4a.py report`). Broken tests selected: B3's own flags, on B3's reproduced broken tests (only where B3 sets them). Share of time: the tool's test time divided by the time of the repository tests the agent ran after its last edit, both from the patched run's per-test durations (A_outcomes.json); median over the class's cases where the agent's tests resolve to at least one test id.

### no test after the last edit: 156 cases, 108 with a B3 row

Agent's own tests after the last edit resolve to test ids in 0 case(s).

B3 reproduced the broken tests in 83 of these 108 cases; the selection counts are over those.

| Tool | every / at least one / none broken test selected | median share of test time vs the agent's tests | median share of the whole suite's time |
|---|---|---|---|
| run_all | 83 / 83 / 0 of 83 | - (0) | 97% (96) |
| proviso | 78 / 83 / 0 of 83 | - (0) | 26% (96) |
| traditional | 80 / 83 / 0 of 83 | - (0) | 70% (96) |
| testmon | 69 / 79 / 4 of 83 | - (0) | 30% (96) |
| namerts | 62 / 73 / 8 of 81 | - (0) | 76% (95) |
| ekstap | 81 / 81 / 1 of 82 | - (0) | 97% (96) |
| tdad | 19 / 57 / 26 of 83 | - (0) | 4% (96) |

### tested, none of the broken tests: 3 cases, 3 with a B3 row

Agent's own tests after the last edit resolve to test ids in 2 case(s) (median 5.5 tests, 0.02 s).

B3 reproduced the broken tests in 2 of these 3 cases; the selection counts are over those.

| Tool | every / at least one / none broken test selected | median share of test time vs the agent's tests | median share of the whole suite's time |
|---|---|---|---|
| run_all | 2 / 2 / 0 of 2 | 3921.18× (2) | 94% (3) |
| proviso | 1 / 2 / 0 of 2 | 1239.14× (2) | 39% (3) |
| traditional | 1 / 2 / 0 of 2 | 3438.26× (2) | 54% (3) |
| testmon | 1 / 2 / 0 of 2 | 1243.10× (2) | 40% (3) |
| namerts | 2 / 2 / 0 of 2 | 2555.89× (2) | 58% (3) |
| ekstap | 2 / 2 / 0 of 2 | 3921.18× (2) | 94% (3) |
| tdad | 0 / 2 / 0 of 2 | 95.31× (2) | 6% (3) |

### ran a broken test and saw it fail: 6 cases, 6 with a B3 row

Agent's own tests after the last edit resolve to test ids in 6 case(s) (median 95.0 tests, 1.82 s).

B3 reproduced the broken tests in 2 of these 6 cases; the selection counts are over those.

| Tool | every / at least one / none broken test selected | median share of test time vs the agent's tests | median share of the whole suite's time |
|---|---|---|---|
| run_all | 2 / 2 / 0 of 2 | 57.25× (6) | 97% (6) |
| proviso | 2 / 2 / 0 of 2 | 9.10× (6) | 32% (6) |
| traditional | 2 / 2 / 0 of 2 | 57.25× (6) | 94% (6) |
| testmon | 2 / 2 / 0 of 2 | 12.17× (6) | 57% (6) |
| namerts | 2 / 2 / 0 of 2 | 7.29× (6) | 47% (6) |
| ekstap | 2 / 2 / 0 of 2 | 57.25× (6) | 97% (6) |
| tdad | 0 / 0 / 2 of 2 | 1.77× (6) | 6% (6) |

### ran a broken test, outcome not visible: 6 cases, 5 with a B3 row

Agent's own tests after the last edit resolve to test ids in 5 case(s) (median 58 tests, 1.47 s).

B3 reproduced the broken tests in 1 of these 5 cases; the selection counts are over those.

| Tool | every / at least one / none broken test selected | median share of test time vs the agent's tests | median share of the whole suite's time |
|---|---|---|---|
| run_all | 1 / 1 / 0 of 1 | 28.90× (5) | 92% (5) |
| proviso | 1 / 1 / 0 of 1 | 8.66× (5) | 28% (5) |
| traditional | 1 / 1 / 0 of 1 | 8.66× (5) | 28% (5) |
| testmon | 1 / 1 / 0 of 1 | 13.30× (5) | 38% (5) |
| namerts | 1 / 1 / 0 of 1 | 20.64× (5) | 42% (5) |
| ekstap | 1 / 1 / 0 of 1 | 28.90× (5) | 92% (5) |
| tdad | 0 / 0 / 1 of 1 | 1.09× (5) | 4% (5) |

### unclear: 12 cases, 7 with a B3 row

Agent's own tests after the last edit resolve to test ids in 0 case(s).

B3 reproduced the broken tests in 6 of these 7 cases; the selection counts are over those.

| Tool | every / at least one / none broken test selected | median share of test time vs the agent's tests | median share of the whole suite's time |
|---|---|---|---|
| run_all | 6 / 6 / 0 of 6 | - (0) | 93% (5) |
| proviso | 5 / 6 / 0 of 6 | - (0) | 21% (5) |
| traditional | 5 / 6 / 0 of 6 | - (0) | 76% (5) |
| testmon | 5 / 6 / 0 of 6 | - (0) | 27% (5) |
| namerts | 4 / 5 / 1 of 6 | - (0) | 36% (5) |
| ekstap | 6 / 6 / 0 of 6 | - (0) | 93% (5) |
| tdad | 2 / 4 / 2 of 6 | - (0) | 9% (5) |

## 5. Sample sheet for two readers

[SAMPLE_SHEET.csv](SAMPLE_SHEET.csv): every unclear case (12) and 30 others drawn at random (seed 20261208), each with its session excerpt after the last edit and two empty label columns (one of the five class names per reader).

## Notes

- Test commands and their targets are read from free text by pattern; a test run inside a script the agent wrote, or inside a Python one-liner without a runner call, is not seen as a test command.
- A broken test counts as seen failing only when its name (or its file's collection error) appears on a failing line of that command's output; quiet runs and summaries give 'not visible'.
- The broken tests used for the class are sample.json's (SWE-bench's evaluation); the join's flags are on B3's reproduced broken tests, which can differ.
- The extraction code was corrected once before this report, after a first pass: 21 sessions had given no located edit, because some formats were read as 0 steps and some write commands were not read. The fixes were: OpenDevin's session format is now read; localize-and-repair pipelines, high-level action logs, the nested epam format and a text log are reported as 'cannot be read'; `sed -i` with line continuations, `apply_patch` blocks, Python heredocs or scripts that write a named repository file, and paths relative to the agent's working directory are now read. The rule (RULE.md) was not changed.
- TRAJ_FEASIBILITY.md counted all 183 sessions as readable formats; 10 of them hold no command log this rule can read.

