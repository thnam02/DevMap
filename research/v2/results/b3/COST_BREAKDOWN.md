# B3: what ValueRTS's selection costs, and why (2026-12-07)

Read-only, from the B3 rows (results/b3/rows.w0.jsonl), the instances' saved maps and the patches; no test, tool or import-time snapshot was run, and the tool is unchanged (v2.5.1). Script: `research/v2/b3_cost.py` (`data`, then `write`). *Counted*: reproduced cases of included instances, as in report.md. *% of test time*: the selected tests' share of the universe's plain-run time (the rows' `b3.<tool>.pct_time`).

## 1. Per repository, counted cases: median % of test time

| Repository | Cases | ValueRTS | testmon | NameRTS | traditional |
|---|---|---|---|---|---|
| mwaskom__seaborn | 15 | 4.3 | 4.2 | 4.4 | 100.0 |
| pydata__xarray | 41 | 34.6 | 55.2 (n 36) | 66.7 | 100.0 |
| pylint-dev__pylint | 18 | 100.0 | 62.8 (n 15) | 90.3 | 100.0 |
| pytest-dev__pytest | 8 | 67.1 | 21.2 (n 5) | – | 100.0 |
| sphinx-doc__sphinx | 28 | 39.5 | 50.4 | 68.3 | 100.0 |
| **all cases (pooled)** | 110 | 41.4 (n 110) | 31.1 (n 99) | 61.1 (n 102) | 100.0 (n 110) |
| **repositories weighted equally** | 5 | 39.5 | 21.2 | 56.4 | 100.0 |

Fewer cases than the row's count (n): testmon's share is unknown where its own selection run crashed on a session-level collection failure (scored as showing the error); NameRTS has no pytest result (its selection did not run there). Equal weighting gives each repository's cases a total weight of 1.

The 57.1% in report.md (2026-12-07 03:16Z) was the pooled median of the 74 counted cases then (this file's first 134 rows give 57.1%); with 110 counted cases it is 41.4%.

## 2. Counted cases where ValueRTS selects more than 50% of test time (52 of 110)

*Rule*: for a full-suite answer, the row's reason; otherwise the rule behind most of the selected time. *Split*: the selected tests' plain-run time by the first rule that selects each (changed functions / always selected / import-time values and the name rules after them); for a full-suite answer it shows what the changed functions alone would have reached. *Import-time code*: the patch edits module- or class-level statements (file named) or a function the map records as running at import. *Functions*: the changed functions reaching the most selected time, each alone.

| Case | ValueRTS % | Rule | Split (func / always / values+names) | Functions (each alone) | Import-time code | testmon % |
|---|---|---|---|---|---|---|
| seaborn-3187 20250720_mini-v0.0.0-Llama-4 | 100.0 | fallback: a changed file no longer parses | 3.3 / 0.0 / 96.7 | `PseudoAxis.update_units` 3.3; `PseudoAxis.set_major_locator` 3.3 | yes: `scales.py` (statements) | 0.0 |
| seaborn-3276 20240728_sweagent_gpt4o | 100.0 | fallback: the package no longer imports | 4.2 / 0.0 / 95.8 | `_HeatMapper.plot` 4.2 | yes: `matrix.py` (statements) | 0.0 |
| xarray-6386 20240728_sweagent_gpt4o | 100.0 | fallback: the package no longer imports | 51.8 / 0.0 / 48.2 | `DataArray.copy` 50.7; `DatasetGroupByBase._combine` 3.3 | yes: `groupby.py` (statements) | – (its run crashed on the session's collection error) |
| xarray-6386 20240820_honeycomb | 100.0 | changed import-time values | 3.3 / 0.0 / 96.7 | `DatasetGroupByBase._combine` 3.3; `DatasetResample.__init__` 1.8 | yes: `dataset.py` (statements), `groupby.py` (statements) | 78.0 |
| xarray-6394 20240728_sweagent_gpt4o | 100.0 | fallback: the package no longer imports | 2.7 / 0.0 / 97.3 | `DataArrayGroupByBase._combine` 2.7 | yes: `groupby.py` (statements) | – (its run crashed on the session's collection error) |
| xarray-6857 20240620_sweagent_claude3.5s | 76.3 | changed functions | 100.0 / 0.0 / 0.0 | `DataArray._replace` 100.0 | yes: `DataArray._replace` (runs at import) | 88.2 |
| xarray-6857 20240728_sweagent_gpt4o | 100.0 | the 90% shortcut | 92.0 / 0.0 / 8.0 | `DataArray.__init__` 92.0; `DataArray._replace` 76.5 | yes: `dataarray.py` (statements), `DataArray.__init__` (runs at import), `DataArray._replace` (runs at import) | 55.5 |
| xarray-6857 20240820_honeycomb | 59.0 | changed functions | 100.0 / 0.0 / 0.0 | `DataArray._binary_op` 99.8; `DataArrayOpsMixin.__ge__` 63.5 | yes: `_typed_ops.py` (statements), `dataarray.py` (statements) | 92.1 |
| xarray-6857 20241103_OpenHands-CodeAct-2 | 100.0 | the 90% shortcut | 97.4 / 0.0 / 2.6 | `Variable.__init__` 97.3; `Variable._replace` 97.1 | yes: `coordinates.py` (statements), `DataArray._replace` (runs at import), `merge_collected` (runs at import) | 93.6 |
| xarray-6889 20240620_sweagent_claude3.5s | 88.4 | changed functions | 100.0 / 0.0 / 0.0 | `Aligner.find_matching_unindexed_dims` 100.0; `Aligner.find_matching_indexes` 100.0 | yes: `alignment.py` (statements), `concat.py` (statements), `Aligner._normalize_indexes` (runs at import), `Aligner.find_matching_indexes` (runs at import) | 88.4 |
| xarray-6889 20240820_honeycomb | 88.4 | changed functions | 100.0 / 0.0 / 0.0 | `Aligner.find_matching_indexes` 100.0; `Aligner.align_indexes` 100.0 | yes: `Aligner._normalize_indexes` (runs at import), `Aligner.align_indexes` (runs at import) | 88.4 |
| xarray-6889 20241103_OpenHands-CodeAct-2 | 89.5 | changed functions | 100.0 / 0.0 / 0.0 | `Aligner.assert_no_index_conflict` 98.8; `PandasIndex.equals` 73.2 | yes: `concat.py` (statements), `Aligner.assert_no_index_conflict` (runs at import) | 89.5 |
| xarray-6938 20240820_epam-ai-run-gpt-4o | 100.0 | fallback: a changed file no longer parses | 100.0 / 0.0 / 0.0 | `_get_virtual_variable` 100.0; `Dataset.dims` 100.0 | yes: `dataset.py` (statements), `Dataset.__init__` (runs at import), `Dataset._construct_direct` (runs at import) | – (its run crashed on the session's collection error) |
| xarray-6938 20241125_enginelabs | 74.1 | changed functions | 100.0 / 0.0 / 0.0 | `Variable.to_index_variable` 100.0; `Dataset.swap_dims` 0.0 | yes: `Variable.to_index_variable` (runs at import) | 45.8 |
| xarray-6992 20240820_honeycomb | 55.3 | changed functions | 100.0 / 0.0 / 0.0 | `DataVariables.__iter__` 99.9; `DataVariables.__len__` 41.1 | no | 55.3 |
| xarray-6992 20240918_lingma-agent_lingma | 100.0 | the 90% shortcut | 100.0 / 0.0 / 0.0 | `Dataset.data_vars` 100.0; `Dataset.coords` 100.0 | yes: `Dataset.coords` (runs at import) | 68.6 |
| xarray-7101 20240728_sweagent_gpt4o | 64.9 | changed functions | 100.0 / 0.0 / 0.0 | `Dataset.__init__` 99.5; `DataArrayCoordinates._maybe_drop_multiindex_coords` 3.7 | yes: `common.py` (statements), `coordinates.py` (statements), `Dataset.__init__` (runs at import) | 64.9 |
| xarray-7150 20240728_sweagent_gpt4o | 100.0 | fallback: the package no longer imports | 0.0 / 0.0 / 100.0 | – | yes: `common.py` (statements) | – (its run crashed on the session's collection error) |
| xarray-7150 20241103_OpenHands-CodeAct-2 | 88.1 | changed functions | 100.0 / 0.0 / 0.0 | `IndexVariable.__init__` 95.6; `_protect_dataset_variables_inplace` 22.7 | yes: `api.py` (statements), `__init__.py` (statements), `IndexVariable.__init__` (runs at import) | 88.2 |
| xarray-7347 20250605_atlassian-rovo-dev | 89.8 | changed functions | 100.0 / 0.0 / 0.0 | `Indexes.copy_indexes` 100.0; `PandasIndex._copy` 76.6 | no | 89.8 |
| xarray-7391 20240820_honeycomb | 100.0 | fallback: the package no longer imports | 55.0 / 0.0 / 45.0 | `apply_ufunc` 54.7; `Dataset._binary_op` 7.1 | yes: `arithmetic.py` (statements), `computation.py` (statements) | – (its run crashed on the session's collection error) |
| pylint-4339 20240820_honeycomb | 100.0 | fallback: the package no longer imports | 83.1 / 13.0 / 3.9 | `PyLinter.make_options` 83.1; `initialize` 12.8 | yes: `pylinter.py` (statements), `__init__.py` (statements), `PyLinter.make_options` (runs at import) | – (its run crashed on the session's collection error) |
| pylint-4339 20250131_amazon-q-developer- | 100.0 | changed functions | 83.1 / 13.0 / 3.9 | `PyLinter.make_options` 83.1; `BaseReporter.set_output` 80.4 | yes: `pylinter.py` (statements), `run.py` (statements), `PyLinter.make_options` (runs at import) | 85.4 |
| pylint-4339 20250227_sweagent-claude-3-7 | 100.0 | changed functions | 83.1 / 13.0 / 3.9 | `PyLinter.set_option` 83.1; `BaseReporter.__init__` 80.4 | yes: `base_reporter.py` (statements), `PyLinter.set_option` (runs at import) | 85.4 |
| pylint-4339 20251219_sonar-foundation-ag | 100.0 | changed functions | 83.1 / 13.0 / 3.9 | `PyLinter.make_options` 83.1; `Run.__init__` 13.9 | yes: `PyLinter.make_options` (runs at import) | 85.4 |
| pylint-4492 20240620_sweagent_claude3.5s | 100.0 | changed functions | 85.7 / 12.6 / 1.8 | `PyLinter.__init__` 85.7; `Run.__init__` 17.7 | yes: `pylinter.py` (statements), `PyLinter.__init__` (runs at import) | – (its run crashed on the session's collection error) |
| pylint-4492 20240728_sweagent_gpt4o | 100.0 | changed functions | 85.9 / 12.6 / 1.5 | `PyLinter.set_option` 85.7; `PyLinter.set_reporter` 84.8 | yes: `pylinter.py` (statements), `PyLinter.set_option` (runs at import), `PyLinter.set_reporter` (runs at import) | 84.7 |
| pylint-4669 20240820_honeycomb | 100.0 | changed functions | 70.3 / 12.7 / 17.0 | `stripped_lines` 68.4; `SimilarChecker.process_module` 68.4 | yes: `similar.py` (statements) | 77.9 |
| pylint-4669 20241121_autocoderover-v2.0- | 76.3 | changed functions | 84.4 / 15.6 / 0.0 | `stripped_lines` 84.4 | no | 62.8 |
| pylint-4970 20240820_honeycomb | 100.0 | changed functions | 92.2 / 3.0 / 4.8 | `Similar.__init__` 91.4; `SimilarChecker.close` 86.4 | yes: `similar.py` (statements), `Similar.__init__` (runs at import) | 88.7 |
| pylint-4970 20250627_agentless_MCTS-Refi | 100.0 | changed import-time values | 0.1 / 3.0 / 96.9 | `Similar.run` 0.1 | yes: `similar.py` (statements) | 0.1 |
| pylint-4970 20250726_mini-v1.0.0_gemini- | 100.0 | fallback: a changed file no longer parses | 86.5 / 3.0 / 10.5 | `Similar._iter_sims` 86.4; `Similar._compute_sims` 86.4 | no | – (its run crashed on the session's collection error) |
| pylint-5136 20250131_amazon-q-developer- | 100.0 | changed functions | 90.8 / 3.8 / 5.4 | `MessagesHandlerMixIn._set_msg_status` 90.6; `MessagesHandlerMixIn.disable` 90.5 | yes: `misc.py` (statements), `pylinter.py` (statements), `register` (runs at import) | 90.7 |
| pylint-5231 20240620_sweagent_claude3.5s | 100.0 | changed import-time values | 0.2 / 8.5 / 91.3 | `GoogleDocstring.match_param_docs` 0.2 | yes: `_check_docs_utils.py` (statements) | 0.8 |
| pylint-5231 20240820_honeycomb | 100.0 | changed import-time values | 0.4 / 8.5 / 91.1 | `GoogleDocstring._parse_section` 0.3; `GoogleDocstring.match_param_docs` 0.2 | yes: `_check_docs_utils.py` (statements) | 0.8 |
| pylint-5231 20241103_OpenHands-CodeAct-2 | 100.0 | changed import-time values | 0.2 / 8.5 / 91.3 | `GoogleDocstring.match_param_docs` 0.2 | yes: `_check_docs_utils.py` (statements) | 0.8 |
| pylint-5231 20250131_amazon-q-developer- | 100.0 | changed import-time values | 0.0 / 8.5 / 91.5 | – | yes: `_check_docs_utils.py` (statements) | 0.8 |
| pytest-11148 20241016_IBM-SWE-1.0 | 100.0 | changed import-time values | 0.0 / 32.5 / 67.5 | – | yes: `__init__.py` (statements) | – (its run crashed on the session's collection error) |
| pytest-11148 20250214_agentless_lite_o3_m | 100.0 | the 90% shortcut | 100.0 / 0.0 / 0.0 | `import_path` 100.0 | no | 62.1 |
| pytest-11217 20240820_honeycomb | 100.0 | the 90% shortcut | 100.0 / 0.0 / 0.0 | `pytest_runtest_makereport` 100.0; `call_and_report` 100.0 | yes: `outcomes.py` (statements), `python.py` (statements) | 98.3 |
| pytest-8428 20240820_honeycomb | 100.0 | the 90% shortcut | 100.0 / 0.0 / 0.0 | `fixture` 100.0; `test_yield_fixture_with_no_value` 0.0 | no | – (its run crashed on the session's collection error) |
| sphinx-10673 20241120_artemis_agent | 100.0 | fallback: a changed file no longer parses | 34.9 / 9.0 / 56.1 | `TocTree.run` 34.9; `TocTree.parse_content` 34.9 | yes: `other.py` (statements) | 95.4 |
| sphinx-10673 20250110_blackboxai_agent_v1 | 93.7 | changed functions | 90.4 / 9.6 / 0.0 | `BuildEnvironment.get_doctree` 84.3; `BuildEnvironment.get_and_resolve_doctree` 68.2 | yes: `__init__.py` (statements), `toctree.py` (statements) | 95.4 |
| sphinx-10673 20250226_swerl_llama3_70b | 54.9 | changed functions | 83.0 / 17.0 / 0.0 | `TocTree.resolve` 72.0; `TocTree.parse_content` 66.0 | no | 55.2 |
| sphinx-10673 20251201_mini-v1.17.1_glm-4. | 54.9 | changed functions | 83.0 / 17.0 / 0.0 | `TocTree.resolve` 72.0; `TocTree.parse_content` 66.0 | no | 55.2 |
| sphinx-11311 20241103_OpenHands-CodeAct-2 | 87.4 | changed functions | 100.0 / 0.0 / 0.0 | `SigElementFallbackTransform.run` 100.0; `SigElementFallbackTransform.fallback` 0.0 | yes: `addnodes.py` (statements), `__init__.py` (statements) | 99.6 |
| sphinx-11445 20241208_gru | 67.8 | changed functions | 100.0 / 0.0 / 0.0 | `prepend_prolog` 100.0; `append_epilog` 100.0 | yes: `rst.py` (statements) | 62.1 |
| sphinx-11445 20241125_enginelabs | 67.8 | changed import-time values | 0.0 / 0.0 / 100.0 | – | yes: `rst.py` (statements) | 62.6 |
| sphinx-11445 20250520_openhands_devstral_ | 67.8 | changed functions | 100.0 / 0.0 / 0.0 | `prepend_prolog` 100.0 | yes: `rst.py` (statements) | 62.1 |
| sphinx-11445 20250807_mini-v1.7.0_gpt-oss | 94.7 | changed functions | 99.9 / 0.0 / 0.1 | `setup` 99.9; `SphinxComponentRegistry.preload_builder` 99.9 | yes: `__init__.py` (statements), `events.py` (statements), `__getattr__` (runs at import) | 95.0 |
| sphinx-9547 20250227_sweagent-claude-3-7 | 96.5 | changed import-time values | 12.4 / 9.3 / 78.3 | `DefinitionParser._parse_trailing_type_spec` 12.4 | yes: `c.py` (statements) | 96.6 |
| sphinx-9829 20240820_honeycomb | 96.1 | changed functions | 89.7 / 10.3 / 0.0 | `setup` 89.7; `install_mathjax` 52.2 | yes: `__init__.py` (statements) | 96.3 |

By rule: changed functions 27; changed import-time values 9; fallback: the package no longer imports 6; the 90% shortcut 6; fallback: a changed file no longer parses 4.
Patch touches import-time code: yes 44, no 8.

## 3. Why B3's median is far above B1's

<!-- paragraph -->
B3's pooled median (41.4% over the 110 counted cases now; 57.1% over the first 74) is well above B1's (16.5% in
scenario S and 20.8% in F, v2.5.1), for three reasons. **(1) The project mix.** Three of B1's 11 projects with v2.5.1
rows have a median under 3% (pvlib, pygments, sqlalchemy: large suites, local changes). B3 has none of those, and it has
pylint (100%) and pytest (67.1%). Weighting projects equally gives B1 15.2% (S) and 20.2% (F) against B3's 39.5%.
**(2) Within the same project, B3's patches reach more.** xarray is 34.6% against 14.8 / 21.9 (F was 30.7 over its first 47 pairs), sphinx 39.5% against
20.3 / 20.6, and pylint 100% against 19.4 / 49.3; seaborn is the exception (4.3% against 12.1 / 25.1). An agent's fix
for a reported bug edits the code the bug runs through, and that is often a hot path. In 27 of the 52 cases over 50%,
the changed functions alone account for most of the selected time: `Aligner.find_matching_indexes`,
`DataArray.__init__` and `Variable.__init__`, `PyLinter.make_options` and `set_option`, sphinx's `setup`, `get_doctree`
and `prepend_prolog`. testmon, which selects by changed code blocks, is within 10 points of ValueRTS in 15 of those 27
(45.8 to 99.6%). B1's commits are a project's ordinary history, and many of them touch peripheral code. **(3) Patches
that break the package.** 10 of the 52 are full-suite fallbacks because the patched code no longer parses or imports (a
session-level collection failure). B1's commits are all importable and never produce this. Another 6 cases hit the 90%
shortcut. **The pylint value.** The difference between the base copy and the working tree is `pylint.config:PYLINTRC`:
it is `None` in the base export and the repository's `pylintrc` in the tree. `pylint.lint.pylinter:MANAGER` goes with
it, because it is unknown and so always counts as changed (V251_EVAL.md section 6a). It can matter only where the
import-time comparison runs and the changed values decide the selection. That is 5 of the 18 pylint cases:
pylint-5231 (sweagent, honeycomb, OpenHands, amazon-q) and pylint-4970 (agentless MCTS). All five are at 100%, and their
changed functions and always-selected tests reach only 3 to 9% of the time. The rows store the number of changed values (2 to 5) but not their names; section 6 shows the names: both keys are among them in all five cases. Every pylint snapshot
shows them, and the B1b probe found pylint-5231's reference patch full only because of them (54 of 1,248 tests without
them). In the other 11 pylint cases over 50%, changed functions that nearly every test runs (`PyLinter.make_options`,
`set_option`, `PyLinter.__init__`, `Similar.__init__`, `_set_msg_status`) already reach 70 to 92% of the time, with 3
to 16% always selected, so the keys change little there. If those 5 cases fell to their functions' and always-selected
share, pylint's median would stay at 100%, but the pooled B3 median would fall from 41.4% to 28.2%. So the pylint value
accounts for part of the pooled gap, not for pylint's own 100%.
<!-- end -->

B1 at v2.5.1 (the ValueRTS-only redo where there is one, else the project's own v2.5.1 run; sympy has no v2.5.1 rows yet), median % of test time per scenario-pair; B3 counted cases.

| Project | B1 pairs | B1 S | B1 F | B1 rows | B3 counted | B3 |
|---|---|---|---|---|---|---|
| dask | 49 | 23.2 | 28.2 | 2.5.1 run | – | – |
| datasette | 52 | 63.7 | 76.7 | 2.5.1 redo | – | – |
| loguru | 50 | 16.2 | 36.3 | 2.5.1 redo | – | – |
| pvlib | 50 | 0.3 | 1.0 | 2.5.1 redo | – | – |
| pygments | 52 | 1.9 | 2.2 | 2.5.1 redo | – | – |
| pylint | 50 | 19.4 | 49.3 | 2.5.1 redo | 18 | 100.0 |
| pytest | 0 | – | – | – | 8 | 67.1 |
| seaborn | 50 | 12.1 | 25.1 | 2.5.1 redo | 15 | 4.3 |
| sphinx | 50 | 20.3 | 20.6 | 2.5.1 run | 28 | 39.5 |
| sqlalchemy | 28 | 2.3 | 2.4 | 2.5.1 run | – | – |
| sqlglot | 52 | 70.9 | 71.7 | 2.5.1 redo | – | – |
| xarray | 49 | 14.8 | 21.9 | 2.5.1 run | 41 | 34.6 |
| **all** | 532 | 16.5 | 20.8 | | 110 | 41.4 |
| **projects weighted equally** | | 15.2 | 20.2 | | | 39.5 |

## 4. sphinx-10323: the 3 tests under "removed method looked up by name"

<!-- section 4 -->
Case: mini-v0.0.0-gpt-4o (counted; 27 of 49 broken tests missed). The 3 tests are
`test_build_html.py::test_html_warnings`, `test_build_latex.py::test_latex_warnings` and
`test_build_texinfo.py::test_texinfo_warnings` (test root `warnings`).

- **The method.** `LiteralIncludeReader.prepend_filter` in `sphinx/directives/code.py`. The patch re-indents it one
  level, so it becomes a function defined inside `end_filter`, after `end_filter`'s `return`. The class no longer has
  the attribute.
- **Where the lookup happens.** `LiteralIncludeReader.read` (lines 219-234 at the base) builds its list of bound filter
  methods, with `self.prepend_filter` at line 227, before it calls `read_file` (line 230).
  - The test root's `index.rst` includes `wrongenc.inc`. At the base, line 227 runs and then `read_file` raises on the
    encoding, so no filter runs. The 3 tests' records hold `read` and `read_file` and none of the filters.
  - After the patch, line 227 raises `AttributeError`. `LiteralInclude.run` turns any exception into a warning (lines
    447-448), and that warning replaces the expected "... seems to be wrong, try giving an :encoding: option" warning.
- **Why the name index did not link it.** ValueRTS had two ways to reach these tests, and neither applied.
  - **The function-edit rule** selects tests whose records hold a changed function. The patch changes 2 functions,
    `prepend_filter` (its lines moved; the by-name match skips it because the name is gone from the class) and
    `end_filter`. These tests never ran either one. The tests that do run a filter make up 65.4% of the selected time.
  - **The name index** (`_name_index` with `readers_of`, which links code that names a value, here `read` naming
    `prepend_filter`) is consulted only for the names that the import-time comparison reports as changed. That
    comparison runs only when a patch edits module- or class-level statements or a function that runs at import.
  - This patch does neither: no statement-level edits, and neither function runs at import according to the map. So
    the comparison did not run (the row's `import_state_changed` is 0), and the name `prepend_filter` was never looked
    up.
  - Even when the comparison runs, it compares values, not methods (MISS_DIAGNOSIS_B3.notes.md section G).
- **The other tools.** Traditional misses the same 3. testmon, NameRTS and EkstaP select them.
- **ugaiforge.** It changes `prepend_filter` and `append_filter` in place and keeps the methods. Its single miss is
  shared-build reuse (marked), not this mechanism.
<!-- end -->

- `sphinx-doc__sphinx-10323::verified/20250112_ugaiforge`: changed functions 2 (LiteralIncludeReader.prepend_filter, LiteralIncludeReader.append_filter); statement-level edits: none; changed functions the map records as running at import: none; the row's import_state_changed 0.
- `sphinx-doc__sphinx-10323::verified/20250616_Skywork-SWE-32B+TTS_Bo8`: changed functions 10 (LiteralIncludeReader.read_file, LiteralIncludeReader.read, LiteralIncludeReader.start_filter, LiteralIncludeReader.pyobject_filter, LiteralIncludeReader.prepend_filter, LiteralIncludeReader.lines_filter); statement-level edits: none; changed functions the map records as running at import: none; the row's import_state_changed 0.
- `sphinx-doc__sphinx-10323::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20`: changed functions 2 (LiteralIncludeReader.prepend_filter, LiteralIncludeReader.end_filter); statement-level edits: none; changed functions the map records as running at import: none; the row's import_state_changed 0.

## 5. pylint and pytest: patches that change a function more than half the tests run

Every counted case of the two repositories. *Hot*: the patch changes a function whose saved records show it run by more than half of the instance's tests (the map's tests, counted, not timed). Changed functions as in section 2 (line-based on a -U0 diff, plus by-name matching), less those whose code is unchanged apart from docstrings, comments and formatting, as the tool drops them. *Hot by time*: the same, with more than half of the plain-run time instead of the tests. In brackets below: the function's share of the plain-run time.

| Repository | Counted cases | Hot (tests) | Share | Hot by time | Share | ValueRTS median, hot | ValueRTS median, not hot |
|---|---|---|---|---|---|---|---|
| pylint | 18 | 0 | 0.0% | 11 | 61.1% | – | 100.0 |
| pytest | 8 | 3 | 37.5% | 3 | 37.5% | 100.0 | 29.0 |

<!-- section 5 -->
**Pylint: no case by the count of tests, 11 of 18 by time.** The most-run changed functions (`PyLinter.make_options`,
`set_option`, `PyLinter.__init__`, `MessagesHandlerMixIn._set_msg_status`, `Similar.__init__`, `Similar.append_stream`)
are run by 40 to 49% of pylint's 1,295 to 1,415 tests, just under half. Those tests take 68 to 91% of the plain-run
time, because the tests that build a linter and run it on files are the slow ones. These 11 cases are the ones section 3
names: 10 are at 100% and one at 76.3%. Of the 7 cases without a hot function, 5 are still at 100%: pylint-5231 (4
cases) and pylint-4970 (agentless MCTS). Their changed functions reach 0.1 to 0.3% of the time, so their 100% comes
from the import-time values (section 3). The other two are at 8.9% and 14.6%. So pylint's 100% median has two causes:
hot functions in 11 cases, and the import-time values in 5.

**Pytest: 3 of 8 by either measure,** each through a function that every test runs:
- `import_path` (11148, agentless);
- the test-running path (11217: `Class._inject_setup_method_fixture`, `TestReport.from_item_and_call`, `call_and_report`);
- the `fixture` decorator, which runs at import (8428).

All three end at 100% through the 90% shortcut. The other 5 have a median of 29.0%. Four are between 27.2% and 34.2%,
with changed functions that reach under 2% of the tests. The fifth, 11148 (IBM), is at 100% with no changed function:
a statement-level edit in `src/_pytest/config/__init__.py` changed an import-time value, and the value rule selects the
rest. In 11148 (SWE-Fixer), the -U0 diff also marks `resolve_collection_argument`, which every test runs, because of
one blank line added above its `def`. The tool drops such format-only edits, and so does this count (its row says 1
changed function), so the case is not hot. That leaves 34.2% (changed function `search_pypath`, 0.3% of the tests).
In every case that is not a full-suite answer, this count of changed functions equals the row's own count; full-suite
answers store 0. One codartai patch (pytest-11143) applies only with patch(1)'s offset handling, not with `git apply`;
it is counted the same way.
<!-- end -->

| Case | ValueRTS % | Changed functions (tool's count) | Most-run changed function: % of tests (% of time) | Hot (tests / time) |
|---|---|---|---|---|
| pylint-4339 20240820_honeycomb | 100.0 (fallback: the package no longer imports) | 3 (3) | `PyLinter.make_options` 48.6 (83.1) | no / yes |
| pylint-4339 20250131_amazon-q-developer- | 100.0 | 10 (10) | `PyLinter.make_options` 48.6 (83.1) | no / yes |
| pylint-4339 20250227_sweagent-claude-3-7 | 100.0 | 5 (5) | `PyLinter.set_option` 48.6 (83.1) | no / yes |
| pylint-4339 20251219_sonar-foundation-ag | 100.0 | 2 (2) | `PyLinter.make_options` 48.6 (83.1) | no / yes |
| pylint-4492 20240620_sweagent_claude3.5s | 100.0 | 5 (5) | `PyLinter.__init__` 49.1 (85.7) | no / yes |
| pylint-4492 20240728_sweagent_gpt4o | 100.0 | 7 (7) | `PyLinter.set_option` 49.1 (85.7) | no / yes |
| pylint-4669 20240820_honeycomb | 100.0 | 8 (8) | `Similar.append_stream` 39.9 (68.4) | no / yes |
| pylint-4669 20241121_autocoderover-v2.0- | 76.3 | 1 (1) | `stripped_lines` 39.9 (68.4) | no / yes |
| pylint-4970 20240820_honeycomb | 100.0 | 9 (9) | `Similar.__init__` 47.7 (91.4) | no / yes |
| pylint-4970 20241120_artemis_agent | 8.9 | 1 (1) | `Similar._find_common` 1.7 (3.1) | no / no |
| pylint-4970 20250627_agentless_MCTS-Refi | 100.0 | 1 (1) | `Similar.run` 1.1 (0.1) | no / no |
| pylint-4970 20250726_mini-v1.0.0_gemini- | 100.0 (fallback: a changed file no longer parses) | 27 (0) | `Similar._compute_sims` 43.9 (86.4) | no / yes |
| pylint-5136 20250131_amazon-q-developer- | 100.0 | 11 (11) | `MessagesHandlerMixIn._set_msg_status` 47.8 (90.6) | no / yes |
| pylint-5231 20240620_sweagent_claude3.5s | 100.0 | 1 (1) | `GoogleDocstring.match_param_docs` 6.0 (0.2) | no / no |
| pylint-5231 20240728_sweagent_gpt4o | 14.6 | 1 (1) | `DocstringParameterChecker.check_arguments_in_docstring` 9.2 (0.3) | no / no |
| pylint-5231 20240820_honeycomb | 100.0 | 3 (3) | `GoogleDocstring._parse_section` 10.1 (0.3) | no / no |
| pylint-5231 20241103_OpenHands-CodeAct-2 | 100.0 | 1 (1) | `GoogleDocstring.match_param_docs` 6.0 (0.2) | no / no |
| pylint-5231 20250131_amazon-q-developer- | 100.0 | 0 (0) | – (statement-level edits only) | no / no |
| pytest-11143 20250515_codartai | 29.0 | 1 (1) | `AssertionRewriter.is_rewrite_disabled` 1.8 (0.9) | no / no |
| pytest-11148 20241016_IBM-SWE-1.0 | 100.0 | 0 (0) | – (statement-level edits only) | no / no |
| pytest-11148 20241128_SWE-Fixer_Qwen2.5-7 | 34.2 | 1 (1) | `search_pypath` 0.3 (0.3) | no / no |
| pytest-11148 20250214_agentless_lite_o3_m | 100.0 (the 90% shortcut) | 1 (0) | `import_path` 100.0 (100.0) | yes / yes |
| pytest-11160 20241121_autocoderover-v2.0- | 27.4 | 1 (1) | `WarningsRecorder.pop` 0.2 (0.0) | no / no |
| pytest-11178 20240728_sweagent_gpt4o | 27.2 | 2 (2) | `ApproxMapping.__eq__` 0.4 (0.0) | no / no |
| pytest-11217 20240820_honeycomb | 100.0 (the 90% shortcut) | 7 (0) | `Class._inject_setup_method_fixture` 100.0 (100.0) | yes / yes |
| pytest-8428 20240820_honeycomb | 100.0 (the 90% shortcut) | 1 (0) | `fixture` 100.0 (100.0) | yes / yes |

## 6. The five pylint cases at 100% through import-time values: which values changed

From `research/v2/pylint_rc_b3.py` (results/b3/pylint_rc_b3.json): each case's B3 base and agent patch rebuilt in a scratch tree, ValueRTS v2.5.1 run on the instance's stored map, as B1b's probe (pylint_rc_probe.py) did: once as is, once with the two values that differ between the base copy and the working tree (`pylint.config:PYLINTRC`, `pylint.lint.pylinter:MANAGER`) filtered out of the import-time comparison. The tool is unchanged; nothing is installed.

| Case | Changed values (row / probe) | The two keys among them | Values the patch changes | ValueRTS % | Without the two: tests, % of time |
|---|---|---|---|---|---|
| pylint-4970 20250627_agentless_MCTS-Refi | 2 / 2 | both | none | 100.0 | 28, 3.1 |
| pylint-5231 20240620_sweagent_claude3.5s | 4 / 4 | both | `NumpyDocstring.re_param_line`, `NumpyDocstring._parse_section` | 100.0 | 141, 8.8 |
| pylint-5231 20240820_honeycomb | 5 / 5 | both | `GoogleDocstring._parse_numpy_params`, `NumpyDocstring._parse_numpy_params`, `NumpyDocstring.match_param_docs` | 100.0 | 200, 8.9 |
| pylint-5231 20241103_OpenHands-CodeAct-2 | 3 / 3 | both | `NumpyDocstring.re_param_line` | 100.0 | 109, 8.8 |
| pylint-5231 20250131_amazon-q-developer- | 3 / 3 | both | `NumpyDocstring.re_param_line` | 100.0 | 65, 8.6 |

<!-- section 6 -->
**In all five cases, the 100% comes from the two values that differ between the base copy and the working tree, not
from the patch.** `PYLINTRC` and `MANAGER` are among the changed values in every case, and the probe's counts equal the
rows' (2 to 5). pylint-4970 (agentless MCTS) changes no import-time value of its own: its 2 changed values are exactly
those two. Its patch moves code inside `similar.py`, and its one changed function, `Similar.run`, reaches 0.1% of the
time. The four pylint-5231 cases also change 1 to 3 values of their own, as the fix for this issue must. They change the
`NumpyDocstring.re_param_line` regex, or they add or replace docstring-parsing methods of `NumpyDocstring` /
`GoogleDocstring`, which the comparison sees as class attributes. Those values are read only by the docstring-parameter
checker's code, and with the two keys left out the selection falls to 8.6 to 8.9% of the time (65 to 200 tests; the
reference patch in B1b: 54 of 1,248). So these five cases are the same tool limit already reported for B1b
(V251_EVAL.md section 6a), not costs of the patches. Without them, as section 3 says, pylint's median stays 100%
(its 11 hot-function cases, section 5) and the pooled B3 median falls from 41.4% to 28.2%.
<!-- end -->

