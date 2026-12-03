# File-level failures: how they are scored, per tool

Written 2026-12-03 07:02Z by `research/v2/file_level_scoring.py` (read-only; no row is changed).

## The scoring rule

Every tool in B1 (`b1.score`), B1b (`b1b.py`: `b1.score`) and the ValueRTS-only redo (`valuerts_only.py`:
`b1.score`, for the reproduction check and the new score) is scored by the same function, `rts.missed`
(`research/v2/rts.py`), on the tool's scored set:

```python
def missed(truth, selected):
    """Failing tests not selected; a test module that fails to load counts as selected if any of its tests is."""
    files = {n.split("::", 1)[0] for n in selected}
    return sorted(t for t in truth if t not in selected and not ("::" not in t and t in files))
```

A failing entry without "::" is a test file that failed to import or collect in the changed state (the plain run
reports the file, not its tests). **It counts as caught when the tool's scored set holds at least one test of that
file; it is missed when the set holds none.** The rule is the same function for every tool; what differs between tools
is how the scored set is built (`b1.selections`, `b1.score`, `b1.add_missing`):

| Tool | Scored set (all cut to the universe: the plain run's tests at the parent, those passing there) |
|---|---|
| ValueRTS, its traditional variant and ablations | the selected test ids within the universe (`PL.within`), plus the universe tests the map lacks (`add_missing`); the full universe when the tool selects the full suite |
| testmon | the tests pytest-testmon leaves after its deselection, within the universe, plus `testmon_always_added` (universe tests in test files without an extension, which testmon is run without) |
| NameRTS, EkstaP | every universe test in the test files the tool selects (they select files) |
| TDAD | every universe test whose base id (parameters dropped, `tdad_select.base_of`) TDAD selects |
| every tool, scenario F only | plus the universe tests of the test files the commit edits |

So a tool's selected tests outside the universe (tests already failing at the parent) never count: a tool that
selects only such tests of a failing file misses it (pydata__xarray-4758 below).

## The file-level failures and the counts under a strict rule

Every failing entry without "::" in every ok row: 93 (B1 37, B1 redo 10, B1b 23, B1b redo 23). For each, the number of the file's universe tests each tool's scored set holds, recounted from the stored selections (`<pair>/<scenario>_selections.json`, the redo's `valuerts-<tag>/` ones). The B1 rows of v2.3 (pvlib, datasette) and the original B1b rows stored no selections: there NameRTS and EkstaP follow from the row (all of the file or none), a tool the row counts as missing it selected none, and testmon's count for B1b comes from the redo's testmon selection on the same stored testmondata; the rest is unknown.

**Strict rule** (not used for any reported number): a file-level failure counts as caught only if the tool selected every universe test the file had at the parent.

| Group | Tool | File-level failures | Missed, scoring rule | Missed, strict rule | Unknown under the strict rule |
|---|---|---|---|---|---|
| B1 | ValueRTS | 37 | 0 | 0 | 2 |
| B1 | traditional | 37 | 0 | 0 | 2 |
| B1 | testmon | 37 | 37 | 37 | 0 |
| B1 | NameRTS | 37 | 4 | 4 | 0 |
| B1 | EkstaP | 37 | 0 | 0 | 0 |
| B1 | TDAD | 33 | 26 | 30 | 2 |
| B1 redo | ValueRTS | 10 | 0 | 0 | 0 |
| B1 redo | traditional | 10 | 0 | 0 | 0 |
| B1 redo | testmon | 10 | 10 | 10 | 0 |
| B1 redo | NameRTS | 10 | 5 | 5 | 0 |
| B1 redo | EkstaP | 10 | 0 | 0 | 0 |
| B1 redo | TDAD | 8 | 3 | 6 | 0 |
| B1b | ValueRTS | 23 | 1 | 1 | 20 |
| B1b | traditional | 23 | 0 | 0 | 21 |
| B1b | testmon | 23 | 23 | 23 | 0 |
| B1b | NameRTS | 23 | 6 | 6 | 0 |
| B1b | EkstaP | 23 | 0 | 0 | 0 |
| B1b | TDAD | 23 | 10 | 10 | 11 |
| B1b redo | ValueRTS | 23 | 0 | 0 | 0 |
| B1b redo | traditional | 23 | 0 | 0 | 0 |
| B1b redo | testmon | 23 | 23 | 23 | 0 |
| B1b redo | NameRTS | 23 | 6 | 6 | 0 |
| B1b redo | EkstaP | 23 | 0 | 0 | 0 |
| B1b redo | TDAD | 23 | 10 | 15 | 0 |

Only TDAD's counts change under the strict rule where selections are stored (it selects some, not all, of a failing file's tests). testmon selected none of the file's tests in every one of these failures.

### Two v2.3 pylint files: caught under the scoring rule, not under the strict rule

The original B1b rows (ValueRTS v2.3) stored no selections; the only record of ValueRTS's selection there is MISS_CAUSES's re-selection with the same version on the same stored map:

| Instance | File | Universe tests of the file | ValueRTS v2.3 selected of them |
|---|---|---|---|
| pylint-dev__pylint-4551 | `tests/unittest_pyreverse_diadefs.py` | 9 | 7 |
| pylint-dev__pylint-4551 | `tests/unittest_pyreverse_inspector.py` | 8 | 6 |

### TDAD: recount differs from the stored score (unresolved)

In these entries the recount from the stored TDAD selection (node-id bases expanded with `tdad_select.base_of`) does not agree with the row's TDAD score; the stored score stands:

- b1/seaborn/valuerts-v2.5.1/rows.jsonl d00a27df7501 S: `tests/_core/test_properties.py`: recount 0 of 159 selected; row: caught
- b1/seaborn/valuerts-v2.5.1/rows.jsonl 785708f4a4b5 S: `tests/_core/test_properties.py`: recount 53 of 159 selected; row: missed

## MISS_CAUSES.md entries that read "it selected 0 of the N missed tests"

25 entries (pairs or instances). The line came from `miss_causes.py`'s own check, not from the scoring: a missed entry counted as selected only if ValueRTS's fresh selection held that exact id, or a file name equal to its file. ValueRTS selects test ids, never file names, so a file-level entry always read 0. The line now uses the row's own score (`rts.missed`). In 21 of the entries the rows count no ValueRTS miss; 4 hold ValueRTS misses the rows count and that were reported before: sphinx 1156555fcc63, dcfaa98e8072 and fdf5411c1c32 (v2.5.1, `test_ext_autodoc_importer.py::test_import_native_module_stubs`, a test id, V25 MISS 2026-12-01) and pydata__xarray-4758 (v2.3, `xarray/tests/test_missing.py`, MISS_DIAGNOSIS.md; ValueRTS selected 17 of the file's tests, all failing at the fixed version and so outside the universe, and none of its 14 universe tests; the v2.5.1 redo catches it).

| Entry | Row | Missed entry | Tests at the parent | In the universe | ValueRTS (fresh selection: in the file / in the universe) | ValueRTS missed in the row | NameRTS | testmon | EkstaP | TDAD | Missed by |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pvlib 258f78f61c3c | 23/2.3 | `tests/iotools/test_psm3.py` | 4 | 4 | 4 / 4 | no | 0 | 0 | 4 | - | NameRTS, testmon |
| seaborn 03d703b80f0f | 23/2.3 | `tests/test_statistics.py` | 72 | 72 | 72 / 72 | no | 0 | 0 | 72 | 0 | NameRTS, testmon |
| seaborn 3d3d715989d1 | 23/2.3 | `tests/test_decorators.py` | 1 | 1 | 1 / 1 | no | 0 | 0 | 1 | 0 | NameRTS, testmon |
| seaborn 785708f4a4b5 | 23/2.3 | `tests/_core/test_properties.py` | 159 | 159 | 159 / 159 | no | 0 | 0 | 159 | 0 | NameRTS, testmon |
| seaborn d00a27df7501 | 23/2.3 | `tests/_core/test_properties.py` | 159 | 159 | 159 / 159 | no | 159 | 0 | 159 | 22 | testmon |
| sphinx 1156555fcc63 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc.py` | 86 | 86 | 86 / 86 | no | 86 | 0 | 86 | - | testmon |
| sphinx 1156555fcc63 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` | 1 | 1 | 0 / 0 | **yes** | - | - | - | - | NameRTS, testmon |
| sphinx dcfaa98e8072 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc.py` | 86 | 86 | 86 / 86 | no | 86 | 0 | 86 | - | testmon |
| sphinx dcfaa98e8072 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` | 1 | 1 | 0 / 0 | **yes** | - | - | - | - | NameRTS, testmon |
| sphinx de745a9eaa2c | 23/2.5.1 | `tests/test_theming/test_templating.py` | 3 | 3 | 3 / 3 | no | 3 | 0 | 3 | 0 | testmon |
| sphinx e3175f44778c | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_importer.py` | 1 | 1 | 1 / 1 | no | 1 | 0 | 1 | 1 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc.py` | 82 | 82 | 82 / 82 | no | 82 | 0 | 82 | 49 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py` | 12 | 12 | 12 / 12 | no | 12 | 0 | 12 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_autoclass.py` | 24 | 24 | 24 / 24 | no | 24 | 0 | 24 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_autodata.py` | 6 | 6 | 6 / 6 | no | 6 | 0 | 6 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_autofunction.py` | 14 | 13 | 14 / 13 | no | 13 | 0 | 13 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_automodule.py` | 6 | 6 | 6 / 6 | no | 6 | 0 | 6 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_autoproperty.py` | 6 | 6 | 6 / 6 | no | 6 | 0 | 6 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_configs.py` | 16 | 16 | 16 / 16 | no | 16 | 0 | 16 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_events.py` | 7 | 7 | 7 / 7 | no | 7 | 0 | 7 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_preserve_defaults.py` | 2 | 2 | 2 / 2 | no | 2 | 0 | 2 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_private_members.py` | 5 | 5 | 5 / 5 | no | 5 | 0 | 5 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_signatures.py` | 15 | 15 | 15 / 15 | no | 15 | 0 | 15 | 0 | testmon |
| sphinx f7b98a03c631 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_typehints.py` | 16 | 16 | 16 / 16 | no | 16 | 0 | 16 | 0 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc.py` | 86 | 86 | 86 / 86 | no | 86 | 0 | 86 | 50 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py` | 12 | 12 | 12 / 12 | no | 12 | 0 | 12 | 0 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_autoclass.py` | 24 | 24 | 24 / 24 | no | 24 | 0 | 24 | 0 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_autodata.py` | 6 | 6 | 6 / 6 | no | 6 | 0 | 6 | 0 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_autofunction.py` | 14 | 13 | 14 / 13 | no | 13 | 0 | 13 | 0 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_automodule.py` | 6 | 6 | 6 / 6 | no | 6 | 0 | 6 | 0 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_autoproperty.py` | 6 | 6 | 6 / 6 | no | 6 | 0 | 6 | 0 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_configs.py` | 32 | 32 | 32 / 32 | no | 32 | 0 | 32 | 0 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_events.py` | 7 | 7 | 7 / 7 | no | 7 | 0 | 7 | 0 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` | 1 | 1 | 0 / 0 | **yes** | - | - | - | - | NameRTS, testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_preserve_defaults.py` | 2 | 2 | 2 / 2 | no | 2 | 0 | 2 | 0 | testmon |
| sphinx fdf5411c1c32 | 23/2.5.1 | `tests/test_ext_autodoc/test_ext_autodoc_private_members.py` | 5 | 5 | 5 / 5 | no | 5 | 0 | 5 | 0 | testmon |
| pydata__xarray pydata__xarray-3302 | 23/2.3 | `xarray/tests/test_missing.py` | 52 | 20 | 52 / 20 | no | 20 | 0 | 20 | - | testmon |
| pydata__xarray pydata__xarray-3631 | 23/2.3 | `xarray/tests/test_duck_array_ops.py` | 783 | 781 | 783 / 781 | no | 781 | 0 | 781 | 0 | testmon |
| pydata__xarray pydata__xarray-3733 | 23/2.3 | `xarray/tests/test_duck_array_ops.py` | 787 | 787 | 787 / 787 | no | 0 | 0 | 787 | 0 | NameRTS, testmon |
| pydata__xarray pydata__xarray-4758 | 23/2.3 | `xarray/tests/test_cftime_offsets.py` | 2266 | 2266 | 2266 / 2266 | no | 2266 | 0 | 2266 | - | testmon |
| pydata__xarray pydata__xarray-4758 | 23/2.3 | `xarray/tests/test_missing.py` | 68 | 14 | 17 / 0 | **yes** | 14 | 0 | 14 | 0 | testmon |
| pydata__xarray pydata__xarray-5187 | 23/2.3 | `xarray/tests/test_duck_array_ops.py` | 1141 | 1011 | 1141 / 1011 | no | 0 | 0 | 1011 | 0 | NameRTS, testmon |
| pydata__xarray pydata__xarray-5233 | 23/2.3 | `xarray/tests/test_calendar_ops.py` | 24 | 6 | 24 / 6 | no | 0 | 0 | 6 | - | NameRTS, testmon |
| pydata__xarray pydata__xarray-5233 | 23/2.3 | `xarray/tests/test_cftime_offsets.py` | 2280 | 2268 | 2280 / 2268 | no | 2268 | 0 | 2268 | - | testmon |
| pydata__xarray pydata__xarray-5233 | 23/2.3 | `xarray/tests/test_cftimeindex.py` | 829 | 652 | 829 / 652 | no | 652 | 0 | 652 | 0 | testmon |
| pydata__xarray pydata__xarray-5233 | 23/2.3 | `xarray/tests/test_coding_times.py` | 473 | 447 | 473 / 447 | no | 447 | 0 | 447 | 0 | testmon |
| pydata__xarray pydata__xarray-5233 | 23/2.3 | `xarray/tests/test_utils.py` | 44 | 44 | 44 / 44 | no | 0 | 0 | 44 | 0 | NameRTS, testmon |
| pydata__xarray pydata__xarray-7105 | 23/2.3 | `xarray/tests/test_indexes.py` | 71 | 71 | 71 / 71 | no | 71 | 0 | 71 | 0 | testmon |
| pylint-dev__pylint pylint-dev__pylint-4421 | 23/2.3 | `tests/test_numversion.py` | 11 | 11 | 11 / 11 | no | 0 | 0 | 11 | 11 | testmon |
| pylint-dev__pylint pylint-dev__pylint-4551 | 23/2.3 | `tests/unittest_pyreverse_diadefs.py` | 9 | 9 | 7 / 7 | no | 9 | 0 | 9 | - | testmon |
| pylint-dev__pylint pylint-dev__pylint-4551 | 23/2.3 | `tests/unittest_pyreverse_inspector.py` | 8 | 8 | 6 / 6 | no | 8 | 0 | 8 | - | testmon |
| pylint-dev__pylint pylint-dev__pylint-4551 | 23/2.3 | `tests/unittest_pyreverse_writer.py` | 18 | 18 | 18 / 18 | no | 18 | 0 | 18 | - | testmon |
| pylint-dev__pylint pylint-dev__pylint-4604 | 23/2.3 | `tests/checkers/unittest_variables.py` | 21 | 21 | 21 / 21 | no | 21 | 0 | 21 | - | testmon |
| pylint-dev__pylint pylint-dev__pylint-5839 | 23/2.3 | `tests/message/test_no_removed_msgid_or_symbol_used.py` | 1 | 1 | 1 / 1 | no | 1 | 0 | 1 | 0 | testmon |
| pylint-dev__pylint pylint-dev__pylint-6196 | 23/2.3 | `tests/utils/unittest_ast_walker.py` | 2 | 2 | 2 / 2 | no | 0 | 0 | 2 | - | NameRTS, testmon |
| sympy 4a092029634b | 23/2.3 | `sympy/ntheory/tests/test_qs.py` | 5 | 5 | 5 / 5 | no | 5 | 0 | 5 | - | testmon |
| sympy d5d4d8e4ddf2 | 23/2.3 | `sympy/ntheory/tests/test_qs.py` | 5 | 5 | 5 / 5 | no | 5 | 0 | 5 | - | testmon |

Test-id entries (no file-level failure) show no per-tool counts. "-": not stored.

