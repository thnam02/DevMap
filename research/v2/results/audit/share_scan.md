# The 90% shortcut's figure near the threshold (ValueRTS v2.5.1)

Written by `research/v2/share_scan.py` (read-only). |figure - 90| <= 2 points (the figure: % of the map's test time in tests that reach the edited functions, as impact._selection computes it; v2.5.1 code, every switch off).

Rows 1599, figure computed 1533, within 2 points 45.

| Bench | Project | Rows | Figure computed | Within 2 points |
|---|---|---|---|---|
| B1 | dask | 100 | 98 | 0 |
| B1 | datasette | 104 | 104 | 10 |
| B1 | loguru | 100 | 92 | 0 |
| B1 | pvlib | 100 | 96 | 0 |
| B1 | pygments | 104 | 99 | 0 |
| B1 | pylint | 100 | 98 | 8 |
| B1 | seaborn | 100 | 94 | 2 |
| B1 | sphinx | 100 | 98 | 0 |
| B1 | sqlglot | 104 | 104 | 0 |
| B1 | sympy | 100 | 100 | 0 |
| B1 | xarray | 100 | 100 | 4 |
| B1b | mwaskom__seaborn | 9 | 9 | 1 |
| B1b | pydata__xarray | 37 | 37 | 1 |
| B1b | pylint-dev__pylint | 21 | 21 | 5 |
| B1b | pytest-dev__pytest | 7 | 7 | 0 |
| B1b | sphinx-doc__sphinx | 85 | 85 | 3 |
| B1b | sympy__sympy | 6 | 6 | 0 |
| B3 | mwaskom__seaborn | 15 | 14 | 0 |
| B3 | pydata__xarray | 74 | 69 | 3 |
| B3 | pylint-dev__pylint | 18 | 17 | 1 |
| B3 | pytest-dev__pytest | 8 | 8 | 0 |
| B3 | sphinx-doc__sphinx | 84 | 77 | 5 |
| B3 | sympy__sympy | 123 | 100 | 2 |

| Bench | Project | Row | Figure | Side | Edited functions |
|---|---|---|---|---|---|
| B1 | datasette | 266eaddb7370 S | 89.540% | selection | 7 |
| B1 | datasette | 266eaddb7370 F | 89.540% | selection | 7 |
| B1 | datasette | daf1989ebe95 S | 90.147% | full suite (shortcut fires) | 17 |
| B1 | datasette | daf1989ebe95 F | 90.147% | full suite (shortcut fires) | 17 |
| B1 | datasette | 0c317785806d S | 90.991% | full suite (shortcut fires) | 3 |
| B1 | datasette | 0c317785806d F | 90.991% | full suite (shortcut fires) | 3 |
| B1 | datasette | cca08d288640 S | 91.141% | full suite (shortcut fires) | 2 |
| B1 | datasette | cca08d288640 F | 91.141% | full suite (shortcut fires) | 2 |
| B1 | datasette | 8614bb777992 S | 91.936% | full suite (shortcut fires) | 10 |
| B1 | datasette | 8614bb777992 F | 91.936% | full suite (shortcut fires) | 10 |
| B1 | pylint | d9927e4c1471 S | 90.405% | full suite (shortcut fires) | 2 |
| B1 | pylint | d9927e4c1471 F | 90.405% | full suite (shortcut fires) | 2 |
| B1 | pylint | 5f26f32c8eac S | 90.581% | full suite (shortcut fires) | 1 |
| B1 | pylint | 5f26f32c8eac F | 90.581% | full suite (shortcut fires) | 1 |
| B1 | pylint | 7422cf32b1cf S | 90.610% | full suite (shortcut fires) | 6 |
| B1 | pylint | 7422cf32b1cf F | 90.610% | full suite (shortcut fires) | 6 |
| B1 | pylint | 447124279d69 S | 91.614% | full suite (shortcut fires) | 3 |
| B1 | pylint | 447124279d69 F | 91.614% | full suite (shortcut fires) | 3 |
| B1 | seaborn | d00a27df7501 S | 88.062% | selection | 38 |
| B1 | seaborn | d00a27df7501 F | 88.062% | selection | 38 |
| B1 | xarray | 5d5bc5b25739 S | 91.686% | full suite (shortcut fires) | 18 |
| B1 | xarray | 5d5bc5b25739 F | 91.686% | full suite (shortcut fires) | 18 |
| B1 | xarray | 55dc766fbee1 S | 91.941% | full suite (shortcut fires) | 18 |
| B1 | xarray | 55dc766fbee1 F | 91.941% | full suite (shortcut fires) | 18 |
| B1b | mwaskom__seaborn | mwaskom__seaborn-3394 | 89.177% | selection | 4 |
| B1b | pydata__xarray | pydata__xarray-7003 | 90.975% | full suite (shortcut fires) | 2 |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4516 | 88.581% | selection | 4 |
| B1b | pylint-dev__pylint | pylint-dev__pylint-5201 | 89.110% | selection | 12 |
| B1b | pylint-dev__pylint | pylint-dev__pylint-8929 | 89.390% | selection | 8 |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4492 | 90.356% | full suite (shortcut fires) | 18 |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4398 | 91.234% | full suite (shortcut fires) | 5 |
| B1b | sphinx-doc__sphinx | sphinx-doc__sphinx-11109 | 89.209% | selection | 2 |
| B1b | sphinx-doc__sphinx | sphinx-doc__sphinx-11489 | 89.313% | selection | 3 |
| B1b | sphinx-doc__sphinx | sphinx-doc__sphinx-8509 | 91.840% | full suite (shortcut fires) | 1 |
| B3 | pydata__xarray | pydata__xarray-7347::test/20250605_atlassian-rovo-dev | 89.985% | selection | 3 |
| B3 | pydata__xarray | pydata__xarray-6999::test/20240728_sweagent_gpt4o | 90.983% | full suite (shortcut fires) | 5 |
| B3 | pydata__xarray | pydata__xarray-6857::test/20240728_sweagent_gpt4o | 91.094% | full suite (shortcut fires) | 5 |
| B3 | pylint-dev__pylint | pylint-dev__pylint-4492::test/20240728_sweagent_gpt4o | 88.313% | selection | 7 |
| B3 | sphinx-doc__sphinx | sphinx-doc__sphinx-11109::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022 | 88.441% | selection | 2 |
| B3 | sphinx-doc__sphinx | sphinx-doc__sphinx-11109::test/20250605_atlassian-rovo-dev | 88.441% | selection | 2 |
| B3 | sphinx-doc__sphinx | sphinx-doc__sphinx-11109::test/20240820_honeycomb | 88.448% | selection | 8 |
| B3 | sphinx-doc__sphinx | sphinx-doc__sphinx-11109::test/20250227_sweagent-claude-3-7-20250219 | 88.477% | selection | 3 |
| B3 | sphinx-doc__sphinx | sphinx-doc__sphinx-11510::verified/20241212_epam-ai-run-claude-3-5-sonnet | 88.924% | selection | 1 |
| B3 | sympy__sympy | sympy__sympy-20801::verified/20250520_openhands_devstral_small | 91.808% | full suite (shortcut fires) | 1 |
| B3 | sympy__sympy | sympy__sympy-20801::verified/20250627_agentless_MCTS-Refine-7B | 91.808% | full suite (shortcut fires) | 1 |

Rows without a figure (the selection returned before the shortcut's step), by reason:

- 20: pytest's configuration changed (pyproject.toml)
- 5: a file read while pytest collects or sets up the tests changed (tests/examplefil
- 4: the dependency map was recorded at commit 1d9ce4db30, which is not in the curren
- 4: the dependency map was recorded at commit 27ec2a833a, which is not in the curren
- 3: the dependency map was recorded at commit 0bdb8ab94d, which is not in the curren
- 3: the dependency map was recorded at commit 5041dd977e, which is not in the curren
- 2: a file in the package changed that no recorded test read (pvlib/spa_c_files/READ
- 2: a file in the package changed that no recorded test read (sphinx/search/_stopwor
- 2: xarray/core/dataset.py no longer parses: every test that imports it fails
- 2: the dependency map was recorded at commit d43a5ed613, which is not in the curren
- 2: the dependency map was recorded at commit 9cd0a085ce, which is not in the curren
- 1: seaborn/_core/scales.py no longer parses: every test that imports it fails
- 1: the dependency map was recorded at commit 416eccfb5f, which is not in the curren
- 1: xarray/core/computation.py no longer parses: every test that imports it fails
- 1: xarray/core/rolling.py no longer parses: every test that imports it fails
- 1: pylint/checkers/similar.py no longer parses: every test that imports it fails
- 1: sphinx/ext/autodoc/__init__.py no longer parses: every test that imports it fail
- 1: sphinx/directives/other.py no longer parses: every test that imports it fails
- 1: sphinx/util/typing.py no longer parses: every test that imports it fails
- 1: the dependency map was recorded at commit d1fd526da8, which is not in the curren
