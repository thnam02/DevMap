# ValueRTS misses in B1 sphinx: diagnosis

Written 2026-12-01 09:22Z by `research/v2/diag_miss.py` (read-only; the tool is not changed). One section per missed failing test: the failure, what the change touches, the test's record in the saved map and why it does not link to the change, the test under the recorder, a fresh recording, each switch off on the saved map, and v2.3.2's selection on the same map.

## Summary (2026-12-01)

All three misses (fdf5411c1c32, dcfaa98e8072, 1156555fcc63, scenario S) are the same test,
`tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`, and it is **order-dependent**:

- **It fails alone, at the parent and at the commit**, with plain pytest (no recorder, no xdist), in all three pairs:
  `ModuleNotFoundError: No module named 'fish_licence.halibut'`. The test root `tests/roots/test-ext-apidoc-duplicates`
  ships the native module only as `halibut.cpython-38-x86_64-linux-gnu.so` (plus `halibut.pyx`, `halibut.pyd` and the stub
  `halibut.pyi`); no Python after 3.8 loads that file, so `find_spec('fish_licence.halibut')` is None and sphinx's
  `import_module` raises before it looks for the stub.
- **It passes in the full plain run only because of an earlier test file.** Bisected at 6083b5a550 over the 1,546 tests
  (64 files) that run before it in the one-process plain run: the first earlier file after which it passes is
  `tests/test_ext_autodoc/test_ext_autodoc.py` (first test `test_parse_name`; that test followed by the missed test:
  passes). The state is not made by the test itself but by importing its module: lines 41-44 do `import pyximport;
  pyximport.install()`, which adds `pyximport`'s `PyxImportMetaFinder` to `sys.meta_path`. That finder finds
  `fish_licence/halibut.pyx`, so `find_spec` returns a spec and `import_module` then loads `halibut.pyi` through
  `_find_type_stub_spec`. Measured: after `test_parse_name` in the same process, `sys.meta_path` has `PyxImportMetaFinder`
  added and nothing else changes for this import (no `sys.path` entry, no `fish_licence` module).
- **What happens to that file in scenario S:** in all three pairs `tests/test_ext_autodoc/test_ext_autodoc.py` fails as a
  whole (it does not collect: the commit's source change breaks the old tests' imports, S keeps P's tests), so
  `pyximport.install()` never runs and the missed test fails. ValueRTS **selects** that file (its tests and the
  file entry) in all three pairs; it misses only the test whose failure is a side effect of that file's collection error.
- **Why ValueRTS does not select the test itself:** the recorder runs every test file in its own process, so the test
  runs as it does alone, fails, and its record is `ok: false` with one function (`sphinx/ext/autodoc/importer.py:128`).
  The commits change autodoc's documenters, directive, member finder and autosummary, none of which is in that record or
  its fixtures. A fresh recording (whole suite, file alone, test alone) gives the same record; the order inside the
  recording does not matter. No single switch selects it except the traditional rule (full suite), and v2.3.2 on the same
  map does not select it either. NameRTS misses the same test in all three pairs.
- **Shared builds** are not involved: the test uses only `rootdir`; its shared-result fixture is sphinx's autouse cache
  (one function, no build). 74 sphinx test functions mark a shared build (`@pytest.mark.test_params(shared_result=...)`),
  325 of 2,330 test ids (14.0% of the tests, 4.5-5.1% of the suite's time).
- This test is listed in results/ORDER_DEPENDENT.md; the reports' second column leaves it out.

## 1156555fcc63 S: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`

Pair 1156555fcc63 (parent ff3e1d23e3), scenario S; Proviso proviso-v2.5.1.

### 1. Failing tests and who misses them

Failing (confirmed) in the scenario: 105 entries: `tests/test_ext_autodoc/test_ext_autodoc.py`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_GenericAlias`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_hide_value`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_instance_variable`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_instance_variable_in_alias`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_instance_variable_without_comment`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_novalue`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_slots_variable_dict`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_slots_variable_list`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_slots_variable_str`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_typed_variable`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py::test_autoattribute_typed_variable_in_alias`, `tests/test_ext_autodoc/test_ext_autodoc_autoclass.py::test_autoattribute_NewType_class_level`, `tests/test_ext_autodoc/test_ext_autodoc_autoclass.py::test_autoattribute_TypeVar_module_level` ...

- proviso: selected 1694, missed 1: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- namerts: selected 1866, missed 1: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- testmon: selected 625, missed 2: `tests/test_ext_autodoc/test_ext_autodoc.py`, `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- ekstap: selected 2330, missed 0
- tdad: selected None, missed -
- traditional: selected 2330, missed 0

The test run again in the scenario (exit 1):

```
    raise ModuleNotFoundError(msg, name=modname)  # NoQA: TRY301
E   ModuleNotFoundError: No module named 'fish_licence.halibut'
FAILED tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs
```

### 2. What the commit changes

```
sphinx/ext/autodoc/__init__.py             |  2 --
 sphinx/ext/autodoc/_documenters.py         | 46 +++++++++++++++++++----------
 sphinx/ext/autodoc/directive.py            |  7 ++++-
 sphinx/ext/autosummary/__init__.py         |  9 +++++-
 tests/test_ext_autodoc/autodoc_util.py     |  5 +++-
 tests/test_ext_autodoc/test_ext_autodoc.py | 47 +++++++++++++++++-------------
 6 files changed, 75 insertions(+), 41 deletions(-)
```

Changed functions: `sphinx/ext/autodoc/_documenters.py:89`, `sphinx/ext/autodoc/_documenters.py:93`, `sphinx/ext/autodoc/_documenters.py:621`, `sphinx/ext/autodoc/directive.py:46`, `sphinx/ext/autodoc/directive.py:104`, `sphinx/ext/autosummary/__init__.py:221`.
Changed import-time values: `sphinx.ext.autodoc._documenters:Documenter.get_attr`, `sphinx.ext.autodoc._documenters:_AutodocAttrGetter.__call__`, `sphinx.ext.autodoc._documenters:_AutodocAttrGetter.__delattr__`, `sphinx.ext.autodoc._documenters:_AutodocAttrGetter.__init__`, `sphinx.ext.autodoc._documenters:_AutodocAttrGetter.__mro__`, `sphinx.ext.autodoc._documenters:_AutodocAttrGetter.__repr__`, `sphinx.ext.autodoc._documenters:_AutodocAttrGetter.__setattr__`, `sphinx.ext.autodoc._documenters:_AutodocAttrGetter.__slots__`, `sphinx.ext.autodoc._documenters:_AutodocAttrGetter._attr_getters`, `sphinx.ext.autodoc._documenters:autodoc_attrgetter`, `sphinx.ext.autodoc:autodoc_attrgetter`.
Selection reason: None. Selected now on the saved map: False.

### 3. The test's record in the saved map

In the plain run at P: [True, 0.0006657440098933876]. Record: ok False, always False, 1 functions (`sphinx/ext/autodoc/importer.py:128`), classes 0, fixtures 6.
Changed functions in its own record: none; in its fixtures' records: none. Files in its record and fixtures: `sphinx/config.py`, `sphinx/ext/autodoc/importer.py`, `sphinx/testing/fixtures.py`, `sphinx/testing/util.py`.

Fixtures:

- `::_shared_result_cache@tests/test_ext_autodoc/test_ext_autodoc_importer.py[0]`: 1 functions, always False
- `<import>@tests/test_ext_autodoc/test_ext_autodoc_importer.py`: 0 functions, always None
- `<session>`: 3 functions, always False
- `<setup/teardown>@tests/test_ext_autodoc/test_ext_autodoc_importer.py`: 1 functions, always False
- `tests::_cleanup_docutils@tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs[0]`: 0 functions, always None
- `tests::rootdir@[0]`: 0 functions, always None

At P, the test alone: plain exit 1; under the recorder (`-p dc_engine.covplugin`) exit 1:

```
    raise ModuleNotFoundError(msg, name=modname)  # NoQA: TRY301
E   ModuleNotFoundError: No module named 'fish_licence.halibut'
FAILED tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs
```

### 4. Shared build

The test's fixtures that come from sphinx's shared-result machinery: `::_shared_result_cache@tests/test_ext_autodoc/test_ext_autodoc_importer.py[0]`.

### 5. A fresh recording

- whole suite (112 s): ok False, always False, 1 functions; selected on it: False
- file alone (2 s): ok False, always False, 1 functions
- test alone (2 s): ok False, always False, 1 functions

### 6. Each switch off on the saved map; v2.3.2

| Off | Test selected | Selected (cut to the universe) |
|---|---|---|
| snapshot | False | 276 |
| files | False | 1694 |
| nameindex | False | 1854 |
| fallbacks | False | 1694 |
| traditional | True | None |
| testimports | False | 1694 |
| clsnames | False | 1694 |
| helpernames | False | 1694 |
| volatile | False | 1701 |
| dyndoc | False | 1745 |
| conftest | False | 1694 |
| hints | False | 1694 |
| docs | False | 1694 |
| byname | False | 1694 |

v2.3.2 on the same map: selects the test: False (reason None)

### 7. Tests using a shared build in this project (at P)

74 test functions mark a shared build (`shared_result`), 325 test ids of 2330 (14.0% of the tests, 5.0% of the suite's time).

## dcfaa98e8072 S: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`

Pair dcfaa98e8072 (parent 2e8cedb8b6), scenario S; Proviso proviso-v2.5.1.

### 1. Failing tests and who misses them

Failing (confirmed) in the scenario: 2 entries: `tests/test_ext_autodoc/test_ext_autodoc.py`, `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`

- proviso: selected 1694, missed 1: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- namerts: selected 697, missed 1: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- testmon: selected 622, missed 2: `tests/test_ext_autodoc/test_ext_autodoc.py`, `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- ekstap: selected 2330, missed 0
- tdad: selected None, missed -
- traditional: selected 2330, missed 0

The test run again in the scenario (exit 1):

```
    raise ModuleNotFoundError(msg, name=modname)  # NoQA: TRY301
E   ModuleNotFoundError: No module named 'fish_licence.halibut'
FAILED tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs
```

### 2. What the commit changes

```
sphinx/ext/autodoc/__init__.py             |   6 --
 sphinx/ext/autodoc/_documenters.py         | 158 ++---------------------------
 sphinx/ext/autosummary/__init__.py         |  23 ++---
 tests/test_ext_autodoc/test_ext_autodoc.py |   4 +-
 4 files changed, 17 insertions(+), 174 deletions(-)
```

Changed functions: `sphinx/ext/autodoc/_documenters.py:98`, `sphinx/ext/autodoc/_documenters.py:135`, `sphinx/ext/autodoc/_documenters.py:147`, `sphinx/ext/autodoc/_documenters.py:178`, `sphinx/ext/autodoc/_documenters.py:205`, `sphinx/ext/autodoc/_documenters.py:213`, `sphinx/ext/autodoc/_documenters.py:221`, `sphinx/ext/autodoc/_documenters.py:229`, `sphinx/ext/autodoc/_documenters.py:240`, `sphinx/ext/autodoc/_documenters.py:247`, `sphinx/ext/autodoc/_documenters.py:258`, `sphinx/ext/autodoc/_documenters.py:804`, `sphinx/ext/autodoc/_documenters.py:861`, `sphinx/ext/autosummary/__init__.py:349`.
Changed import-time values: `sphinx.ext.autodoc._documenters:AttributeDocumenter.is_function_or_method`, `sphinx.ext.autodoc._documenters:ClassDocumenter.get_canonical_fullname`, `sphinx.ext.autodoc._documenters:ClassLevelDocumenter`, `sphinx.ext.autodoc._documenters:ClassLevelDocumenter.__mro__`, `sphinx.ext.autodoc._documenters:DataDocumenter.__uninitialized_global_variable__`, `sphinx.ext.autodoc._documenters:DocstringSignatureMixin`, `sphinx.ext.autodoc._documenters:DocstringSignatureMixin.__mro__`, `sphinx.ext.autodoc._documenters:Documenter.__uninitialized_global_variable__`, `sphinx.ext.autodoc._documenters:Documenter._call_format_args`, `sphinx.ext.autodoc._documenters:Documenter.check_module`, `sphinx.ext.autodoc._documenters:Documenter.documenters`, `sphinx.ext.autodoc._documenters:Documenter.format_args`, `sphinx.ext.autodoc._documenters:Documenter.format_name`, `sphinx.ext.autodoc._documenters:Documenter.get_real_modname`, `sphinx.ext.autodoc._documenters:Documenter.import_object`, `sphinx.ext.autodoc._documenters:Documenter.parse_name`, `sphinx.ext.autodoc._documenters:Documenter.resolve_name`, `sphinx.ext.autodoc._documenters:ModuleLevelDocumenter`, `sphinx.ext.autodoc._documenters:ModuleLevelDocumenter.__mro__`, `sphinx.ext.autodoc._documenters:_resolve_name`.
Selection reason: None. Selected now on the saved map: False.

### 3. The test's record in the saved map

In the plain run at P: [True, 0.0006559540051966906]. Record: ok False, always False, 1 functions (`sphinx/ext/autodoc/importer.py:128`), classes 0, fixtures 6.
Changed functions in its own record: none; in its fixtures' records: none. Files in its record and fixtures: `sphinx/config.py`, `sphinx/ext/autodoc/importer.py`, `sphinx/testing/fixtures.py`, `sphinx/testing/util.py`.

Fixtures:

- `::_shared_result_cache@tests/test_ext_autodoc/test_ext_autodoc_importer.py[0]`: 1 functions, always False
- `<import>@tests/test_ext_autodoc/test_ext_autodoc_importer.py`: 0 functions, always None
- `<session>`: 3 functions, always False
- `<setup/teardown>@tests/test_ext_autodoc/test_ext_autodoc_importer.py`: 1 functions, always False
- `tests::_cleanup_docutils@tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs[0]`: 0 functions, always None
- `tests::rootdir@[0]`: 0 functions, always None

At P, the test alone: plain exit 1; under the recorder (`-p dc_engine.covplugin`) exit 1:

```
    raise ModuleNotFoundError(msg, name=modname)  # NoQA: TRY301
E   ModuleNotFoundError: No module named 'fish_licence.halibut'
FAILED tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs
```

### 4. Shared build

The test's fixtures that come from sphinx's shared-result machinery: `::_shared_result_cache@tests/test_ext_autodoc/test_ext_autodoc_importer.py[0]`.

### 5. A fresh recording

- whole suite (104 s): ok False, always False, 1 functions; selected on it: False
- file alone (2 s): ok False, always False, 1 functions
- test alone (2 s): ok False, always False, 1 functions

### 6. Each switch off on the saved map; v2.3.2

| Off | Test selected | Selected (cut to the universe) |
|---|---|---|
| snapshot | False | 274 |
| files | False | 1694 |
| nameindex | False | 1854 |
| fallbacks | False | 1694 |
| traditional | True | None |
| testimports | False | 1694 |
| clsnames | False | 1694 |
| helpernames | False | 1694 |
| volatile | False | 1701 |
| dyndoc | False | 1745 |
| conftest | False | 1694 |
| hints | False | 1694 |
| docs | False | 1694 |
| byname | False | 1694 |

v2.3.2 on the same map: selects the test: False (reason None)

### 7. Tests using a shared build in this project (at P)

74 test functions mark a shared build (`shared_result`), 325 test ids of 2330 (14.0% of the tests, 5.1% of the suite's time).

## fdf5411c1c32 S: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`

Pair fdf5411c1c32 (parent 6083b5a550), scenario S; Proviso proviso-v2.5.1.

### 1. Failing tests and who misses them

Failing (confirmed) in the scenario: 12 entries: `tests/test_ext_autodoc/test_ext_autodoc.py`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py`, `tests/test_ext_autodoc/test_ext_autodoc_autoclass.py`, `tests/test_ext_autodoc/test_ext_autodoc_autodata.py`, `tests/test_ext_autodoc/test_ext_autodoc_autofunction.py`, `tests/test_ext_autodoc/test_ext_autodoc_automodule.py`, `tests/test_ext_autodoc/test_ext_autodoc_autoproperty.py`, `tests/test_ext_autodoc/test_ext_autodoc_configs.py`, `tests/test_ext_autodoc/test_ext_autodoc_events.py`, `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`, `tests/test_ext_autodoc/test_ext_autodoc_preserve_defaults.py`, `tests/test_ext_autodoc/test_ext_autodoc_private_members.py`

- proviso: selected 940, missed 1: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- namerts: selected 697, missed 1: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`
- testmon: selected 66, missed 12: `tests/test_ext_autodoc/test_ext_autodoc.py`, `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py`, `tests/test_ext_autodoc/test_ext_autodoc_autoclass.py`, `tests/test_ext_autodoc/test_ext_autodoc_autodata.py`, `tests/test_ext_autodoc/test_ext_autodoc_autofunction.py`, `tests/test_ext_autodoc/test_ext_autodoc_automodule.py` ...
- ekstap: selected 2330, missed 0
- tdad: selected 50, missed 11: `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py`, `tests/test_ext_autodoc/test_ext_autodoc_autoclass.py`, `tests/test_ext_autodoc/test_ext_autodoc_autodata.py`, `tests/test_ext_autodoc/test_ext_autodoc_autofunction.py`, `tests/test_ext_autodoc/test_ext_autodoc_automodule.py`, `tests/test_ext_autodoc/test_ext_autodoc_autoproperty.py` ...
- traditional: selected 2330, missed 0

The test run again in the scenario (exit 1):

```
    raise ModuleNotFoundError(msg, name=modname)  # NoQA: TRY301
E   ModuleNotFoundError: No module named 'fish_licence.halibut'
FAILED tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs
```

### 2. What the commit changes

```
.../tutorials/examples/autodoc_intenum.py          |  4 +-
 sphinx/ext/autodoc/_documenters.py                 | 57 ++++++++++-------
 sphinx/ext/autodoc/_member_finder.py               | 63 ++++++++++---------
 sphinx/ext/autodoc/directive.py                    | 47 ++++----------
 sphinx/ext/autosummary/__init__.py                 | 47 ++++----------
 tests/test_ext_autodoc/autodoc_util.py             | 15 ++---
 tests/test_ext_autodoc/test_ext_autodoc.py         | 73 +++++-----------------
 7 files changed, 113 insertions(+), 193 deletions(-)
```

Changed functions: `sphinx/ext/autodoc/_documenters.py:88`, `sphinx/ext/autodoc/_documenters.py:103`, `sphinx/ext/autodoc/_documenters.py:110`, `sphinx/ext/autodoc/_documenters.py:139`, `sphinx/ext/autodoc/_documenters.py:245`, `sphinx/ext/autodoc/_member_finder.py:94`, `sphinx/ext/autodoc/_member_finder.py:158`, `sphinx/ext/autodoc/_member_finder.py:655`, `sphinx/ext/autodoc/directive.py:49`, `sphinx/ext/autodoc/directive.py:109`, `sphinx/ext/autosummary/__init__.py:222`, `sphinx/ext/autosummary/__init__.py:305`, `sphinx/ext/autosummary/__init__.py:322`.
Changed import-time values: `sphinx.ext.autodoc.directive:DocumenterBridge`, `sphinx.ext.autodoc.directive:DocumenterBridge.__init__`, `sphinx.ext.autodoc.directive:DocumenterBridge.__mro__`, `sphinx.ext.autosummary:Autosummary.create_documenter`, `sphinx.ext.autosummary:DocumenterBridge`.
Selection reason: None. Selected now on the saved map: False.

### 3. The test's record in the saved map

In the plain run at P: [True, 0.0006547169759869576]. Record: ok False, always False, 1 functions (`sphinx/ext/autodoc/importer.py:128`), classes 0, fixtures 6.
Changed functions in its own record: none; in its fixtures' records: none. Files in its record and fixtures: `sphinx/config.py`, `sphinx/ext/autodoc/importer.py`, `sphinx/testing/fixtures.py`, `sphinx/testing/util.py`.

Fixtures:

- `::_shared_result_cache@tests/test_ext_autodoc/test_ext_autodoc_importer.py[0]`: 1 functions, always False
- `<import>@tests/test_ext_autodoc/test_ext_autodoc_importer.py`: 0 functions, always None
- `<session>`: 3 functions, always False
- `<setup/teardown>@tests/test_ext_autodoc/test_ext_autodoc_importer.py`: 1 functions, always False
- `tests::_cleanup_docutils@tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs[0]`: 0 functions, always None
- `tests::rootdir@[0]`: 0 functions, always None

At P, the test alone: plain exit 1; under the recorder (`-p dc_engine.covplugin`) exit 1:

```
    raise ModuleNotFoundError(msg, name=modname)  # NoQA: TRY301
E   ModuleNotFoundError: No module named 'fish_licence.halibut'
FAILED tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs
```

### 4. Shared build

The test's fixtures that come from sphinx's shared-result machinery: `::_shared_result_cache@tests/test_ext_autodoc/test_ext_autodoc_importer.py[0]`.

### 5. A fresh recording

- whole suite (108 s): ok False, always False, 1 functions; selected on it: False
- file alone (2 s): ok False, always False, 1 functions
- test alone (2 s): ok False, always False, 1 functions

### 6. Each switch off on the saved map; v2.3.2

| Off | Test selected | Selected (cut to the universe) |
|---|---|---|
| snapshot | False | 269 |
| files | False | 940 |
| nameindex | False | 940 |
| fallbacks | False | 940 |
| traditional | True | None |
| testimports | False | 939 |
| clsnames | False | 940 |
| helpernames | False | 940 |
| volatile | False | 1154 |
| dyndoc | False | 1002 |
| conftest | False | 940 |
| hints | False | 940 |
| docs | False | 940 |
| byname | False | 940 |

v2.3.2 on the same map: selects the test: False (reason None)

### 7. Tests using a shared build in this project (at P)

74 test functions mark a shared build (`shared_result`), 325 test ids of 2330 (14.0% of the tests, 4.5% of the suite's time).

## Test independence

Each missed test run alone with plain pytest (no recorder, no xdist), in a tree of its own, at the pair's parent and at its commit:

| Commit | Exit | Result | Message |
|---|---|---|---|
| 6083b5a550 | 1 | 1 failed in 0.07s | E   ModuleNotFoundError: No module named 'fish_licence.halibut' |
| fdf5411c1c32 | 1 | 1 failed in 0.06s | E   ModuleNotFoundError: No module named 'fish_licence.halibut' |
| 2e8cedb8b6 | 1 | 1 failed in 0.08s | E   ModuleNotFoundError: No module named 'fish_licence.halibut' |
| dcfaa98e8072 | 1 | 1 failed in 0.06s | E   ModuleNotFoundError: No module named 'fish_licence.halibut' |
| ff3e1d23e3 | 1 | 1 failed in 0.06s | E   ModuleNotFoundError: No module named 'fish_licence.halibut' |
| 1156555fcc63 | 1 | 1 failed in 0.06s | E   ModuleNotFoundError: No module named 'fish_licence.halibut' |

Which earlier test makes `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` pass in the full plain run at 6083b5a550 (one process, collection order; 1546 tests in 64 files run before it): alone it fails; after every earlier file it passes.
Bisected: the first earlier file after which it passes is `tests/test_ext_autodoc/test_ext_autodoc.py` (that file followed by the test: passes); within it, `tests/test_ext_autodoc/test_ext_autodoc.py::test_parse_name` (that test followed by the missed test: passes).

`tests/test_ext_autodoc/test_ext_autodoc.py::test_parse_name` in each pair's scenario (its outcome in the scenario's full run; selected by ValueRTS or not):

- 1156555fcc63 S: not run: its file `tests/test_ext_autodoc/test_ext_autodoc.py` failed as a whole (did not collect); ValueRTS selects it: True
- dcfaa98e8072 S: not run: its file `tests/test_ext_autodoc/test_ext_autodoc.py` failed as a whole (did not collect); ValueRTS selects it: True
- fdf5411c1c32 S: not run: its file `tests/test_ext_autodoc/test_ext_autodoc.py` failed as a whole (did not collect); ValueRTS selects it: True

