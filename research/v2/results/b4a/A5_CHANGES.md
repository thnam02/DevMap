# B4a: what RULE.md addendum A5 changed

Written by comparing `extract.jsonl` before addendum A5 (543cb80) with the rerun after it (RULE.md f5f11ef, b4a.py 6fa0b0a). The report before is [REPORT_before_lastedit_fix.md](REPORT_before_lastedit_fix.md), the report after is [REPORT.md](REPORT.md).

## Main table

| Class | Before | After |
|---|---|---|
| no test after the last edit | 156 (91%) | 146 (88%) |
| tested, none of the broken tests | 3 (2%) | 7 (4%) |
| ran a broken test and saw it fail | 6 (4%) | 6 (4%) |
| ran a broken test, outcome not visible | 6 (4%) | 6 (4%) |
| unclear | 12 (7%) | 18 (11%) |
| unclear (left out) | 12 | 18 |
| classified | 171 | 165 |

## The main figure and the three sensitivity counts

| Count | Before | After |
|---|---|---|
| Main: no test command after the last edit | 156 of 171 (91%) | 146 of 165 (88%) |
| Main, runs on own test files counted as no test | 157 of 171 (92%) | 148 of 165 (90%) |
| (a) trivial last edits ignored | 156 of 171 (91%) | 146 of 165 (88%) |
| (b) no project test after the first source edit | 149 of 171 (87%) | 143 of 165 (87%) |
| (c) never ran a project test in the session | 149 of 171 (87%) | 143 of 165 (87%) |

## Cases whose class changed: 12

| Case | Before | After | Last edit before | Last edit after | Why | The rule's reason after |
|---|---|---|---|---|---|---|
| `pydata__xarray-4759::test/20251027_salesforce_SAGE` | no test after the last edit | tested, none of the broken tests | step 74, `CHANGES_SUMMARY.md` | step 68, `xarray/core/alignment.py` | A5.1: the earlier E was a file the agent created (not at the base commit, not in the patch under the package) | 3 test command(s) after the last edit, none ran a broken test |
| `sphinx-doc__sphinx-10191::test/20240620_sweagent_claude3.5sonnet` | no test after the last edit | unclear | step 44, `doc/conf.py` | none located | A5.2: the earlier E was documentation or a changelog of the repository | no edit to a non-test source file could be located |
| `sphinx-doc__sphinx-10320::test/20240728_sweagent_gpt4o` | no test after the last edit | unclear | step 49, `doc/conf.py` | none located | A5.2: the earlier E was documentation or a changelog of the repository | no edit to a non-test source file could be located |
| `sphinx-doc__sphinx-10353::test/20240620_sweagent_claude3.5sonnet` | no test after the last edit | unclear | step 3, `doc/conf.py` | none located | A5.2: the earlier E was documentation or a changelog of the repository | no edit to a non-test source file could be located |
| `sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano` | unclear | no test after the last edit | none located | step 8, `sphinx/writers/text.py` | A5.4: E is a Python write named in its own output | no test command after the last edit |
| `sphinx-doc__sphinx-10466::test/20240620_sweagent_claude3.5sonnet` | no test after the last edit | tested, none of the broken tests | step 10, `CHANGES` | step 3, `sphinx/builders/gettext.py` | A5.2: the earlier E was documentation or a changelog of the repository | 1 test command(s) after the last edit, none ran a broken test (only the agent's own test files) |
| `sphinx-doc__sphinx-10551::test/20251027_salesforce_SAGE` | no test after the last edit | unclear | step 33, `FIX_SUMMARY.md` | step 4, `sphinx/pycode/ast.py` | A5.1: the earlier E was a file the agent created (not at the base commit, not in the patch under the package) | a broken test is shown passing: tests/test_domain_py.py::test_function_signatures, tests/test_domain_py.py::test_optional_pyfunction_signature, tests/test_domain_py.py::test_pydata_signature,  |
| `sphinx-doc__sphinx-9591::verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct` | no test after the last edit | unclear | step 15, `doc/conf.py` | none located | A5.2: the earlier E was documentation or a changelog of the repository | no edit to a non-test source file could be located |
| `sphinx-doc__sphinx-9987::test/20240620_sweagent_claude3.5sonnet` | no test after the last edit | unclear | step 21, `docs/source/index.rst` | none located | A5.1: the earlier E was a file the agent created (not at the base commit, not in the patch under the package) | no edit to a non-test source file could be located |
| `sphinx-doc__sphinx-9997::test/20240620_sweagent_claude3.5sonnet` | no test after the last edit | unclear | step 43, `project.py` | none located | A5.1: the earlier E was a file the agent created (not at the base commit, not in the patch under the package) | no edit to a non-test source file could be located |
| `sympy__sympy-21271::test/20250227_sweagent-claude-3-7-20250219` | no test after the last edit | tested, none of the broken tests | step 20, `sympy/physics/vector/frame.py` | step 20, `sympy/physics/vector/frame.py` | A5.3: python -m doctest after E | 3 test command(s) after the last edit, none ran a broken test |
| `sympy__sympy-21379::verified/20251209_mini-v1.17.2_devstral-small-2512` | no test after the last edit | tested, none of the broken tests | step 104, `demonstrate_fix.py` | step 90, `sympy/polys/polyutils.py` | A5.1: the earlier E was a file the agent created (not at the base commit, not in the patch under the package) | 4 test command(s) after the last edit, none ran a broken test |

Cases whose last edit moved but whose class did not change: 18.
The five cases that became unclear with no source edit located (sphinx-9591 Llama-4-Scout, 9987, 9997, 10191, 10320,
10353 claude3.5/gpt4o) submitted patches that change no file under `sphinx/`: their only edits were to `doc/conf.py`,
`.rst` files and scratch files, besides the `setup.py`/`tox.ini` lines of the SWE environment's own set-up. Under A5.1
and A5.2 no edit of theirs is a source edit, so E cannot be located (RULE.md, class 1).
