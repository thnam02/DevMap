# Breaking cases whose failing tests are all non-Python items: a fairness table (exploratory)

Written 2026-12-23T19:22:14Z by `research/v2/nonpy_fairness.py` from the stored rows. **Exploratory**, defined in results/stats/PLAN.md section 15 before any number (3201f6d2a); decided after the main results were seen; outside every Holm family, raw p only; no verdict follows from it. **missed_visible is the main rule**; the original rule in brackets. Case set as namerts_paired.py: B1 and held-out scenario S, B1b R, B3 A (counted cases); ValueRTS v2.6.0 (Track E rows), testmon and EkstaP from the same rows, NameRTS's final rows (NAMERTS_FINAL.md). Nothing was run; B1c was not read.

**Non-Python item**: a failing test id whose file part (before the first `::`) does not end in `.py` (pygments' lexer golden files `tests/snippets/**/*.txt` and `tests/examplefiles/**`, loguru's mypy cases `tests/typesafety/*.yml`, ...). NameRTS and EkstaP never select one: their test files are `*.py` files named `test_*`/`unittest_*` under `tests`/`testing` (NameRTS f1acdae src/utils.py 124-160; src/framework.py 40, and EkstaziP's selection is cut to that set at 383), and the harness keeps the universe tests whose file the tool selected (b1.py 448-449, 474). **NP case**: a breaking case whose every failing test is such an item (the same set for every tool). *Complete*: no failing test missed. *None selected*: every failing test missed. A tool with no counted entry on a case is left out of its counts (n).

## NP cases per benchmark

| Benchmark | Breaking cases | NP cases | By project |
|---|---|---|---|
| B1 | 116 | 6 | pygments 6 |
| held-out | 17 | 0 | — |
| B1b | 175 | 0 | — |
| B3 | 322 | 0 | — |

Beside (not in the class, not a claim about the harness): breaking cases whose failing tests are all either non-Python items or `.py` files outside NameRTS's test-file heuristic *as written* (utils.py 124-152): B1 5, held-out 3, B1b 2, B3 1 more cases (B1 sqlalchemy 5, B1b pytest-dev__pytest 2, B3 pytest-dev__pytest 1, held-out urllib3 3). The harness widens the heuristic per project (namerts_driver.py 121-137, NAMERTS_TEST_DIRS, e.g. sqlalchemy's `test/`), which this count does not apply, so it is an upper bound only.

## Complete and no-failing-test-selected, all breaking cases and without the NP cases

| Benchmark | Tool | n (all) | Complete (all) | None selected (all) | n (without NP) | Complete (without NP) | None selected (without NP) | On the NP cases: complete / none selected |
|---|---|---|---|---|---|---|---|---|
| B1 | ValueRTS v2.6.0 | 116 | 113 (113) | 0 (0) | 110 | 107 (107) | 0 (0) | 6 / 0 of 6 |
| B1 | testmon | 116 | 104 (93) | 7 (15) | 110 | 101 (90) | 4 (12) | 3 / 3 of 6 |
| B1 | NameRTS (final rows) | 116 | 96 (96) | 14 (14) | 110 | 96 (96) | 8 (8) | 0 / 6 of 6 |
| B1 | EkstaP | 116 | 109 (109) | 7 (7) | 110 | 109 (109) | 1 (1) | 0 / 6 of 6 |
| held-out | ValueRTS v2.6.0 | 17 | 17 (17) | 0 (0) | 17 | 17 (17) | 0 (0) | 0 / 0 of 0 |
| held-out | testmon | 17 | 17 (15) | 0 (2) | 17 | 17 (15) | 0 (2) | 0 / 0 of 0 |
| held-out | NameRTS (final rows) | 17 | 17 (17) | 0 (0) | 17 | 17 (17) | 0 (0) | 0 / 0 of 0 |
| held-out | EkstaP | 17 | 17 (17) | 0 (0) | 17 | 17 (17) | 0 (0) | 0 / 0 of 0 |
| B1b | ValueRTS v2.6.0 | 175 | 175 (175) | 0 (0) | 175 | 175 (175) | 0 (0) | 0 / 0 of 0 |
| B1b | testmon | 174 | 171 (165) | 2 (6) | 174 | 171 (165) | 2 (6) | 0 / 0 of 0 |
| B1b | NameRTS (final rows) | 159 | 147 (147) | 11 (11) | 159 | 147 (147) | 11 (11) | 0 / 0 of 0 |
| B1b | EkstaP | 175 | 171 (171) | 2 (2) | 175 | 171 (171) | 2 (2) | 0 / 0 of 0 |
| B3 | ValueRTS v2.6.0 | 322 | 298 (298) | 0 (0) | 322 | 298 (298) | 0 (0) | 0 / 0 of 0 |
| B3 | testmon | 322 | 264 (257) | 0 (4) | 322 | 264 (257) | 0 (4) | 0 / 0 of 0 |
| B3 | NameRTS (final rows) | 314 | 255 (243) | 17 (17) | 314 | 255 (243) | 17 (17) | 0 / 0 of 0 |
| B3 | EkstaP | 322 | 317 (317) | 1 (1) | 322 | 317 (317) | 1 (1) | 0 / 0 of 0 |

## Paired tests: ValueRTS against NameRTS and against EkstaP, full set and without the NP cases

stats_ab.a1 unchanged (complete cases, exact McNemar on the discordant pairs), visible rule; B1 on its breaking pairs, B1b and B3 on every counted case; a case enters when both tools have a value. The full-set rows reproduce the stored figures (NAMERTS_PAIRED.md final rows; PAPER_CHECKS.md for EkstaP).

| Test | Set | Cases | ValueRTS / other complete | ValueRTS only / other only | p (exact McNemar) |
|---|---|---|---|---|---|
| B1 namerts | full | 116 | 113 / 96 | 17 / 0 | 1.53e-05 |
| B1 namerts | without NP cases | 110 | 107 / 96 | 11 / 0 | 0.000977 |
| B1 ekstap | full | 116 | 113 / 109 | 7 / 3 | 0.344 |
| B1 ekstap | without NP cases | 110 | 107 / 109 | 1 / 3 | 0.625 |
| B1b namerts | full | 167 | 167 / 155 | 12 / 0 | 0.000488 |
| B1b namerts | without NP cases | 167 | 167 / 155 | 12 / 0 | 0.000488 |
| B1b ekstap | full | 184 | 184 / 180 | 4 / 0 | 0.125 |
| B1b ekstap | without NP cases | 184 | 184 / 180 | 4 / 0 | 0.125 |
| B3 namerts | full | 314 | 290 / 255 | 52 / 17 | 2.93e-05 |
| B3 namerts | without NP cases | 314 | 290 / 255 | 52 / 17 | 2.93e-05 |
| B3 ekstap | full | 322 | 298 / 317 | 5 / 24 | 0.000546 |
| B3 ekstap | without NP cases | 322 | 298 / 317 | 5 / 24 | 0.000546 |
| held-out namerts (descriptive, no stored A1) | full | 17 | 17 / 17 | 0 / 0 | — |
| held-out namerts (descriptive, no stored A1) | without NP cases | 17 | 17 / 17 | 0 / 0 | — |
| held-out ekstap (descriptive, no stored A1) | full | 17 | 17 / 17 | 0 / 0 | — |
| held-out ekstap (descriptive, no stored A1) | without NP cases | 17 | 17 / 17 | 0 / 0 | — |

## Every NP case

- B1 pygments `6a62df1d1fc77af7e9fc61325ef376297cadffbb` S: 1 failing, e.g. `tests/examplefiles/vim/phpcomplete.vim::`
- B1 pygments `7a45519e886fb5bda97830535720c7a56d9bf150` S: 1 failing, e.g. `tests/snippets/kusto/test_kusto.txt::`
- B1 pygments `9c436b34ccafdf9376527f66c6e587ffe0d1b84c` S: 1 failing, e.g. `tests/examplefiles/go/generics.go::`
- B1 pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` S: 1 failing, e.g. `tests/examplefiles/fstar/example.fst::`
- B1 pygments `dab45b6e440a4b3bd05439b425858d94ddb4a5d8` S: 1 failing, e.g. `tests/examplefiles/swift/test.swift::`
- B1 pygments `ba6c1d6d6c1545b383e74c0d8eed9cc5ca780c6c` S: 2 failing, e.g. `tests/examplefiles/vim/phpcomplete.vim::`, `tests/examplefiles/vim/vimrc::`

## NameRTS's 11 B3 cases with a session-level collection failure (PAPER_CHECKS_1224 follow-up item 3)

From the stored B3 rows (`collect_failure`, `A.collect_check`, `A.collect_tail`; b3.py's causal rule: the same collection succeeds at the base in the same environment, and the patched tree's collection fails again on a second attempt). *Base plain run*: the instance's run at the base commit (tests collected). *Patched*: the two collection attempts of the patched tree (exit code, stage). Every universe test fails in the patched state (failing = universe). Tools: complete under the visible rule, selected tests in brackets.

| Case | Changed (agent's patch) | Error | Changed file compiles? | Base plain run | Patched collection | Failing / universe | ValueRTS v2.6.0 | testmon | EkstaP | NameRTS |
|---|---|---|---|---|---|---|---|---|---|---|
| pydata__xarray-6721::verified/20250726_mini-v1.0.0_gemini-2.0-flash | `test_chunks.py`, `xarray/core/variable.py` | SyntaxError: from __future__ imports must occur at the beginning of the file | no: xarray/core/variable.py: SyntaxError: from __future__ imports must occur at the beginning of the file (variable.py, line 2) | 12330 collected | exit 4 (conftest), exit 4 (conftest) | 11643 / 11643 | complete (11643) | complete (run crashed on the error) | complete (11643) | **incomplete** (0), isolated |
| pydata__xarray-6938::verified/20240820_epam-ai-run-gpt-4o | `xarray/core/dataset.py` | SyntaxError: invalid syntax | no: xarray/core/dataset.py: SyntaxError: invalid syntax (dataset.py, line 1) | 12380 collected | exit 4 (conftest), exit 4 (conftest) | 11693 / 11693 | complete (11693) | complete (run crashed on the error) | complete (11693) | **incomplete** (0), isolated |
| pydata__xarray-7229::verified/20250726_mini-v1.0.0_gemini-2.0-flash | `xarray/core/computation.py` | IndentationError: unexpected indent | no: xarray/core/computation.py: IndentationError: unexpected indent (computation.py, line 3506) | 12734 collected | exit 4 (conftest), exit 4 (conftest) | 11825 / 11825 | complete (11825) | complete (run crashed on the error) | complete (11825) | **incomplete** (0), isolated |
| pydata__xarray-7393::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20 | `test_stack_dtype.py`, `xarray/core/dataset.py` | IndentationError: unexpected indent | no: xarray/core/dataset.py: IndentationError: unexpected indent (dataset.py, line 4536) | 12774 collected | exit 4 (conftest), exit 4 (conftest) | 11950 / 11950 | complete (11950) | complete (run crashed on the error) | complete (11950) | **incomplete** (0), isolated |
| pylint-dev__pylint-4970::verified/20250726_mini-v1.0.0_gemini-2.5-flash | `pylint/checkers/similar.py` | IndentationError: expected an indented block after 'if' statement on line 143 | no: pylint/checkers/similar.py: IndentationError: expected an indented block after 'if' statement on line 143 (similar.py, line 145) | 1325 collected | exit 4 (conftest), exit 4 (conftest) | 1205 / 1205 | complete (1205) | complete (run crashed on the error) | complete (1203) | **incomplete** (0), single-process |
| sphinx-doc__sphinx-9602::verified/20250726_mini-v1.0.0_gemini-2.5-pro | `sphinx/util/typing.py` | SyntaxError: invalid syntax | no: sphinx/util/typing.py: SyntaxError: invalid syntax (typing.py, line 164) | 1677 collected | exit 1 (start-up), exit 1 (start-up) | 1650 / 1650 | complete (1650) | complete (run crashed on the error) | complete (1650) | **incomplete** (0), isolated |
| sympy__sympy-21614::lite/20241117_reproducedRG_gpt4o | `sympy/core/kind.py` | ImportError: cannot import name 'Basic' from partially initialized module 'sympy.core.basic' (most likely due  | yes | 9963 collected | exit 4 (conftest), exit 4 (conftest) | 9915 / 9915 | complete (9915) | complete (run crashed on the error) | complete (9915) | **incomplete** (0), single-process |
| sympy__sympy-21930::verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct | `sympy/printing/latex.py`, `test_latex_printing.py` | IndentationError: unexpected indent | no: sympy/printing/latex.py: IndentationError: unexpected indent (latex.py, line 241) | 10101 collected | exit 4 (conftest), exit 4 (conftest) | 10088 / 10088 | complete (10088) | complete (run crashed on the error) | complete (10088) | **incomplete** (0), single-process |
| sympy__sympy-22914::verified/20241001_nfactorial | `sympy/printing/pycode.py` | IndentationError: unindent does not match any outer indentation level | no: sympy/printing/pycode.py: IndentationError: unindent does not match any outer indentation level (pycode.py, line 430) | 10362 collected | exit 4 (conftest), exit 4 (conftest) | 10353 / 10353 | complete (10353) | complete (run crashed on the error) | complete (10353) | **incomplete** (0), single-process |
| sympy__sympy-23117::lite/20250207_aegis_o3mini | `sympy/tensor/array/ndim_array.py` | IndentationError: expected an indented block after 'if' statement on line 194 | no: sympy/tensor/array/ndim_array.py: IndentationError: expected an indented block after 'if' statement on line 194 (ndim_array.py, line 195) | 10404 collected | exit 4 (conftest), exit 4 (conftest) | 10395 / 10395 | complete (10395) | complete (run crashed on the error) | complete (10395) | **incomplete** (0), single-process |
| sympy__sympy-24539::verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct | `sympy/polys/rings.py`, `test_as_expr.py` | SyntaxError: invalid syntax | no: sympy/polys/rings.py: SyntaxError: invalid syntax (rings.py, line 1) | 10659 collected | exit 4 (conftest), exit 4 (conftest) | 10654 / 10654 | complete (10654) | complete (run crashed on the error) | complete (10654) | **incomplete** (0), single-process |

All 33 counted B3 cases with a session-level collection failure, per tool: ValueRTS v2.6.0 33 complete of 33, 0 selected nothing; testmon 33 complete of 33, 0 selected nothing; NameRTS (final rows) 19 complete of 30, 11 selected nothing; EkstaP 33 complete of 33, 0 selected nothing.

