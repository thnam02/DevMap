# B3 sphinx: why testmon selects tests ValueRTS leaves out, and the kind of change behind every miss

Written 2026-12-08 02:16Z by `research/v2/testmon_why.py` (read-only: no test or testmon run; the tool is not changed). Data: `results/b3/testmon_why.json`.

## A. The cases where ValueRTS misses broken tests and testmon misses none

7 cases (every B3 sphinx row where ValueRTS's missed list is not empty and testmon's is). testmon (2.2.0) keeps, per test and per file it ran, the checksums of the blocks it executed: one block per function body, and one block for everything else in the file (the `def` lines with their signatures, class bodies, class attributes, imports and module-level statements). Every test that ran any line of a file holds that file's module block, so any change outside a function body selects every test that touched the file. The block checksums below are testmon's own (`testmon.process_code`), read from each instance's stored `testmondata` and compared with the patched source.

*Reused a build*: of the tests ValueRTS left out, those that at the base did not read the documents themselves but used a build an earlier test made: marked `shared_result`, or unmarked (a test root's pickled environment, `test_build_all`'s shared copy, or a directory first read under a shared_result key), from `sphinx_shared.py` section C and the saved map. This is the build's structure, not the failure's cause: in lingma-72b every missed test fails on an import-time error first.

| Case | Share of tests selected: ValueRTS / testmon | ValueRTS missed | Reused a build: marked + unmarked | Kinds of change (package files) | testmon block that selects ValueRTS's missed tests | ValueRTS import-time values changed |
|---|---|---|---|---|---|---|
| sphinx-10323 20250720_mini-v0.0.0-gpt-4o-2024-1 | 2.82% / 87.69% | 27 | 13 + 11 = 24 | function body, function or method added or removed | 27 x <module>@sphinx/directives/code.py | 0 |
| sphinx-10449 20240918_lingma-agent_lingma-swe-g | 7.22% / 48.28% | 481 | 177 + 292 = 469 | function body, signature, module fails on later import | 430 x <module>@sphinx/ext/autodoc/typehints.py; 49 x testmon's reason not recorded (its stored record holds only its own test file); 2 x <module>@sphinx/ext/autodoc/typehints.py + add_content@sphinx/ext/autodoc/__init__.py | 0 |
| sphinx-10673 20250110_blackboxai_agent_v1.1 | 45.15% / 86.19% | 4 | 4 + 0 = 4 | function body, function or method added or removed, other | 4 x <module>@sphinx/environment/__init__.py + <module>@sphinx/environment/collectors/toctree.py | 3 |
| sphinx-10807 20240620_sweagent_claude3.5sonnet | 8.32% / 49.25% | 193 | 177 + 16 = 193 | function body, function or method added or removed, class attribute | 193 x <module>@sphinx/ext/autodoc/__init__.py | 3 |
| sphinx-10807 20241121_autocoderover-v2.0-claude | 11.48% / 86.3% | 1 | 1 + 0 = 1 | function body, class attribute | 1 x <module>@sphinx/domains/python.py | 1 |
| sphinx-11510 20250822_mini-v1.9.1_glm-4.5 | 7.67% / 83.76% | 198 | 185 + 12 = 197 | function body, function or method added or removed, class attribute, other | 198 x <module>@sphinx/directives/other.py + setup@sphinx/directives/other.py | 10 |
| sphinx-9902 20240820_honeycomb | 5.92% / 84.53% | 121 | 121 + 0 = 121 | function body, signature | 121 x <module>@sphinx/domains/python.py | 0 |

`<module>@file` is testmon's block for everything outside function bodies. Every case's patch changes that block in a file the missed tests ran.

- **sphinx-10323 20250720_mini-v0.0.0-gpt-4o-2024-1**: `conf.py`: outside the package (not imported by the tests); `sphinx/directives/code.py`: function body, function or method added or removed, added LiteralIncludeReader.end_filter.prepend_filter, removed LiteralIncludeReader.prepend_filter; `test_literalinclude.py`: outside the package (not imported by the tests).
- **sphinx-10449 20240918_lingma-agent_lingma-swe-g**: `sphinx/ext/autodoc/__init__.py`: function body; `sphinx/ext/autodoc/typehints.py`: function body, module fails on later import, signature, signature augment_descriptions_with_types, augment_descriptions_with_types: Config not bound when the module is imported.
- **sphinx-10673 20250110_blackboxai_agent_v1.1**: `sphinx/environment/__init__.py`: function body, function or method added or removed, added BuildEnvironment._get_special_page_doctree; `sphinx/environment/adapters/toctree.py`: function body, function or method added or removed, other, added create_special_page_toc, added get_special_page_title, added is_special_page, module-level statements; `sphinx/environment/collectors/toctree.py`: other, module-level statements.
- **sphinx-10807 20240620_sweagent_claude3.5sonnet**: `sphinx/ext/autodoc/__init__.py`: class attribute, function body, function or method added or removed, added ModuleDocumenter.add_content, removed ModuleDocumenter.resolve_name, class attributes ModuleDocumenter.
- **sphinx-10807 20241121_autocoderover-v2.0-claude**: `sphinx/domains/python.py`: class attribute, class attributes PyModule; `sphinx/ext/autodoc/__init__.py`: function body.
- **sphinx-11510 20250822_mini-v1.9.1_glm-4.5**: `conf.py`: outside the package (not imported by the tests); `my-extension.py`: outside the package (not imported by the tests); `sphinx/directives/other.py`: class attribute, function body, function or method added or removed, other, added SeeAlso.run, class attributes HList, base classes or decorators SeeAlso, class attributes SeeAlso, class attributes TabularColumns.
- **sphinx-9902 20240820_honeycomb**: `sphinx/domains/python.py`: function body, signature, signature PythonDomain.find_obj, signature PythonDomain.resolve_xref.

testmon's block checksums include the block's position in the file, so adding or removing a function also changes the checksum of every later block (blackboxai: 10 of `environment/__init__.py`'s 32 blocks). In these cases every missed test was linked through the module block anyway.

## B. Every sphinx case where ValueRTS missed broken tests: cause and kind of change

Causes as in MISS_DIAGNOSIS_B3.notes.md (by failure, per missed test). Kinds of change: every kind the patch makes in the package's files (function body, signature, function or method added or removed, class attribute, module fails on later import: an annotation, default or decorator of a changed `def` names something the module does not bind at import, other: base classes, classes added or removed, module-level statements, new files).

| Case | Broken | ValueRTS missed | testmon missed | Marked | Unmarked | Cross-file | Name | Reused a build (structure) | Kinds of change |
|---|---|---|---|---|---|---|---|---|---|
| sphinx-10323 20250112_ugaiforge | 2 | 1 | 1 | 1 | 0 | 0 | 0 | 1 | function body |
| sphinx-10323 20250720_mini-v0.0.0-gpt-4o-2024-1 | 49 | 27 | 0 | 13 | 11 | 0 | 3 | 24 | function body, function or method added or removed |
| sphinx-10435 20250807_mini-v1.7.0_gpt-5-nano | 81 | 27 | 27 | 27 | 0 | 0 | 0 | 27 | function body |
| sphinx-10449 20240918_lingma-agent_lingma-swe-g | 600 | 481 | 0 | 0 | 0 | 3 | 478 | 469 | function body, signature, module fails on later import |
| sphinx-10449 20241120_artemis_agent | 119 | 2 | 2 | 2 | 0 | 0 | 0 | 2 | function body |
| sphinx-10451 20240723_marscode-agent-dev | 147 | 2 | 2 | 2 | 0 | 0 | 0 | 2 | function body |
| sphinx-10673 20250110_blackboxai_agent_v1.1 | 17 | 4 | 0 | 4 | 0 | 0 | 0 | 4 | function body, function or method added or removed, other |
| sphinx-10673 20250410_cortexa | 279 | 244 | 248 | 192 | 52 | 0 | 0 | 244 | function body |
| sphinx-10673 20251201_mini-v1.17.1_glm-4.6 | 35 | 21 | 21 | 21 | 0 | 0 | 0 | 21 | function body |
| sphinx-10807 20240620_sweagent_claude3.5sonnet | 286 | 193 | 0 | 177 | 16 | 0 | 0 | 193 | function body, function or method added or removed, class attribute |
| sphinx-10807 20241121_autocoderover-v2.0-claude | 150 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | function body, class attribute |
| sphinx-11510 20250822_mini-v1.9.1_glm-4.5 | 225 | 198 | 0 | 185 | 12 | 0 | 1 | 197 | function body, function or method added or removed, class attribute, other |
| sphinx-9591 20250528_patchpilot_Co-PatcheR | 208 | 196 | 198 | 178 | 16 | 2 | 0 | 194 | function body |
| sphinx-9591 20250726_mini-v1.0.0_o3-2025-04-16 | 24 | 1 | 1 | 1 | 0 | 0 | 0 | 1 | function body |
| sphinx-9698 20240918_lingma-agent_lingma-swe-g | 209 | 196 | 198 | 178 | 16 | 2 | 0 | 194 | function body |
| sphinx-9902 20240820_honeycomb | 163 | 121 | 0 | 121 | 0 | 0 | 0 | 121 | function body, signature |

## C. By cause and kind of change (missed tests)

Rows: the cause. Columns: the cases whose patch changes only function bodies, and those that also change something outside them (any other kind). A case's missed tests all go to its column.

| Cause | function body only | with a change outside function bodies | All |
|---|---|---|---|
| shared build, marked | 602 | 501 | 1103 |
| shared build, unmarked | 84 | 39 | 123 |
| cross-file state | 4 | 3 | 7 |
| name lookup | 0 | 482 | 482 |
| **all** | 690 | 1025 | 1715 |

Cases: function body only 9 (testmon misses none in 0); with a change outside function bodies 7 (testmon misses none in 7).

Per kind (a case counts under every kind its patch makes):

| Kind of change | Cases | ValueRTS missed in them | Of which reused a build (structure) | testmon misses none |
|---|---|---|---|---|
| function body | 16 | 1715 | 1695 | 7 |
| signature | 2 | 602 | 590 | 2 |
| function or method added or removed | 4 | 422 | 418 | 4 |
| class attribute | 3 | 392 | 391 | 3 |
| module fails on later import | 1 | 481 | 469 | 1 |
| other | 2 | 202 | 201 | 2 |
