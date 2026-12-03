# testmon and file-level failures: the scoring's rule and what each tool's own run shows

Written 2026-12-03 11:22Z by `research/v2/testmon_file_level.py` (read-only; no stored row is changed). File-level failures: a test file that fails to import or collect in the changed state (FILE_LEVEL_SCORING.md: 93 in B1, the B1 redo, B1b and the B1b redo).

## a. How testmon's selection is taken for scoring

From pytest-testmon's deselection of collected items, in the changed state: `pipeline.testmon_select` copies the
pair's stored testmondata into the tree and runs collection only, with testmon on and a small plugin that writes the
items left after collection and deselection:

```python
r = subprocess.run([PY, "-m", "pytest", "--co", "--testmon", "-q", "-p", "no:randomly", "-p", "collected",
                    "--continue-on-collection-errors", *_testmon_args(tree), *CFG["pytest_args"],
                    *CFG["targets"]], cwd=tree,
                   env=env(tree, [PLUG], COLLECTED_OUT=out), capture_output=True, text=True, timeout=3600)
```

```python
# research/v2/plug/collected.py
@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    json.dump([it.nodeid for it in session.items], open(os.environ["COLLECTED_OUT"], "w"))
```

Not from testmon's database directly and not from a run's outcomes; the console output (where a collection error is
printed) is discarded. pytest-testmon 2.2.0 (`testmon/pytest_testmon.py`, `TestmonSelect`) deselects in two places:
files it judges stable are not collected at all (`pytest_ignore_collect` returns True: the file is never imported), and
stable tests in collected files are deselected (`pytest_collection_modifyitems`):

```python
self.deselected_files = [file for file in testmon_data.stable_files if file not in failing_files]
...
def pytest_ignore_collect(self, collection_path: Path, config):
    strpath = cached_relpath(str(collection_path), config.rootdir.strpath)
    if strpath in self.deselected_files and self.config.testmon_config.select:
        return True
```

(`stable_files`: the files of the database's tests minus the files of the tests whose recorded dependencies changed.)
The scored set is `(collected items & universe) | testmon_always_added` (`b1.selections`).

**testmon_always_added**: the universe tests in test files without an extension under the test targets
(`PL._noext_test_files`), for projects configured with `testmon_ignore_noext`: pytest-testmon 2.2.0 crashes
(INTERNALERROR, IndexError in source_tree.get_file) on such a collected file, so testmon is run with them `--ignore`d
and their tests count as always selected by testmon. Empty for every project without that setting.

**Consequence for a file that fails to import in the changed state:** when testmon collects it (the file is not
stable), the import fails, pytest reports a collection error, and the file yields no items; the scoring sees no test of
that file in testmon's selection and counts the file as missed, although testmon's run shows the error.

## b. Reproduction on 3 cases

Each in a tree of its own at the pair's changed state (scenario S) with the pair's stored testmondata: testmon's selection run exactly as scored, a control (`pytest --co` on the file alone, no testmon), testmon's own test run (`pytest --testmon`), and ValueRTS's selected tests of the file run by node id. Full output: `results/b1/testmon_file_level/<project>-<pair>.txt`.

| Pair | File | Fails to collect (control) | testmon's selection run reports the error | Items testmon collected from the file | testmon's own run reports the error | ValueRTS's ids run by node id report the error |
|---|---|---|---|---|---|---|
| pvlib 258f78f61c3c | `tests/iotools/test_psm3.py` | yes | yes | 0 | yes | yes |
| | testmon's own run: 4 failed, 3 passed, 140 deselected, 1 error in 0.42s | | | | | |
| seaborn 3d3d715989d1 | `tests/test_decorators.py` | yes | yes | 0 | yes | yes |
| | testmon's own run: 10 failed, 1320 passed, 503 deselected, 2933 warnings, 1 error in 247.79s (0:04:07) | | | | | |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc.py` | yes | yes | 0 | yes | yes |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_autoattribute.py` | yes | yes | 0 | yes | yes |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_autoclass.py` | yes | yes | 0 | yes | yes |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_autodata.py` | yes | yes | 0 | yes | yes |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_autofunction.py` | yes | yes | 0 | yes | yes |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_automodule.py` | yes | yes | 0 | yes | yes |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_autoproperty.py` | yes | yes | 0 | yes | yes |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_configs.py` | yes | yes | 0 | yes | yes |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_events.py` | yes | yes | 0 | yes | yes |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_preserve_defaults.py` | yes | yes | 0 | yes | yes |
| sphinx fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_private_members.py` | yes | yes | 0 | yes | yes |
| | testmon's own run: 9 failed, 64 passed, 507 deselected, 11 errors in 20.35s | | | | | |

**testmon does not skip these files.** In all 3 it collects the file (its tests depend on changed code in testmon's records, so the file is not stable), the import fails, and both its selection run and its own test run report the collection error. The scoring counts it as missed because the failed file yields no items.

## c. testmon over all file-level failures

Per pair or instance, testmon's selection run as scored, with its output kept (`<work>/tmfl/`); the B1 and B1b redo rows are the same pairs and instances with the same stored testmondata, so they take the same result.

**B1b: testmon's environment as when the row was scored.** Each B1b instance was scored with its own tree installed (editable) in a shared environment; that environment now holds another instance's install, so testmon finds the project's own version changed (e.g. stored `xarray 0.17.dev69+gd6b21186d`, now `xarray 0.17.dev6+g9dfb38fa6`, the only difference), declares the environment new and deselects nothing. A first pass run that way did not reproduce the rows (it collected every test). The runs here give testmon the system packages stored in the copied database (`plug/tm_sysp.py`; testmon's `drop_patch_version` is not idempotent on dev versions, so the stored string is passed unchanged); the environment is not changed. Check per pair: testmon's collected tests within the universe against the row's testmon count (`testmon_always_added` is empty for these projects). The 5 pylint instances that do not match are 8-9 tests short of the original row and equal to the redo's own testmon selection on the same database (e.g. pylint-4421: 1,341 collected, 1,187 in the universe, as the redo's): pylint's parametrized test ids carry the tree's absolute path (TREE_PATH_IDS.md), so those ids match the universe only in the original worker tree. The difference is not in the failing files:

| Pair / instance | testmon collected | of them in the universe | Row's testmon selected | Match |
|---|---|---|---|---|
| b1b pydata__xarray-3302 | 3042 | 2201 | 2201 | yes |
| b1b pydata__xarray-3631 | 2649 | 1896 | 1896 | yes |
| b1b pydata__xarray-3733 | 3906 | 3135 | 3135 | yes |
| b1b pydata__xarray-4758 | 2888 | 1754 | 1754 | yes |
| b1b pydata__xarray-5187 | 1995 | 1167 | 1167 | yes |
| b1b pydata__xarray-5233 | 2643 | 2012 | 2012 | yes |
| b1b pydata__xarray-7019 | 9321 | 6970 | 6970 | yes |
| b1b pydata__xarray-7105 | 8740 | 8055 | 8055 | yes |
| b1b pylint-dev__pylint-4421 | 1341 | 1187 | 1196 | **no** |
| b1b pylint-dev__pylint-4516 | 1397 | 1230 | 1239 | **no** |
| b1b pylint-dev__pylint-4551 | 1406 | 1237 | 1246 | **no** |
| b1b pylint-dev__pylint-4604 | 1424 | 1255 | 1264 | **no** |
| b1b pylint-dev__pylint-5839 | 822 | 672 | 672 | yes |
| b1b pylint-dev__pylint-6196 | 908 | 740 | 740 | yes |
| b1b pylint-dev__pylint-8929 | 1314 | 1297 | 1305 | **no** |
| datasette 25886343588b | 2609 | 2554 | 2554 | yes |
| pvlib 258f78f61c3c | 7 | 3 | 3 | yes |
| seaborn 03d703b80f0f | 906 | 905 | 905 | yes |
| seaborn 3d3d715989d1 | 1330 | 1329 | 1329 | yes |
| seaborn 785708f4a4b5 | 1751 | 1748 | 1748 | yes |
| seaborn d00a27df7501 | 1996 | 1995 | 1995 | yes |
| sphinx 1156555fcc63 | 633 | 625 | 625 | yes |
| sphinx 465b758a35f6 | 186 | 178 | 178 | yes |
| sphinx dcfaa98e8072 | 630 | 622 | 622 | yes |
| sphinx de745a9eaa2c | 1655 | 1637 | 1637 | yes |
| sphinx e3175f44778c | 281 | 273 | 273 | yes |
| sphinx f7b98a03c631 | 73 | 66 | 66 | yes |
| sphinx fdf5411c1c32 | 73 | 66 | 66 | yes |
| sympy 4a092029634b | 440 | 438 | 438 | yes |
| sympy d5d4d8e4ddf2 | 443 | 441 | 441 | yes |

**The pylint instances that do not match: the difference, test by test.** The tests testmon selects are the same; 8 or 9 of them are parametrized by a path, so pytest puts the tree's absolute path into their ids (`tests/test_regr.py::test_crash[<tree>/tests/regrtest_data/import_assign.py]`). The row was scored in its worker tree (`trees/w0`, `w1`, `w2`), whose ids the universe holds; the re-run selects in another tree, so those ids fall outside the universe. Renamed back to the worker tree's path, every one of them is in the universe and the counts match the row exactly. No file-level failure is involved.

| Instance | Row's testmon selected | Re-run, in the universe | Short | Redo's selection (same counts) / in the universe | Selected ids outside the universe with the re-run tree's path | Of them in the universe once renamed | Re-run + renamed = row | Tests (parametrized by a path) | Row's worker tree |
|---|---|---|---|---|---|---|---|---|---|
| pylint-dev__pylint-4421 | 1196 | 1187 | 9 | 1341 / 1187 | 9 | 9 | yes | `tests/test_regr.py::test_crash` 3, `tests/test_regr.py::test_package` 5, `tests/test_self.py::TestRunTC::test_stdin` 1 | w0 |
| pylint-dev__pylint-4516 | 1239 | 1230 | 9 | 1397 / 1230 | 9 | 9 | yes | `tests/test_regr.py::test_crash` 3, `tests/test_regr.py::test_package` 5, `tests/test_self.py::TestRunTC::test_stdin` 1 | w0 |
| pylint-dev__pylint-4551 | 1246 | 1237 | 9 | 1406 / 1237 | 9 | 9 | yes | `tests/test_regr.py::test_crash` 3, `tests/test_regr.py::test_package` 5, `tests/test_self.py::TestRunTC::test_stdin` 1 | w1 |
| pylint-dev__pylint-4604 | 1264 | 1255 | 9 | 1424 / 1255 | 9 | 9 | yes | `tests/test_regr.py::test_crash` 3, `tests/test_regr.py::test_package` 5, `tests/test_self.py::TestRunTC::test_stdin` 1 | w1 |
| pylint-dev__pylint-8929 | 1305 | 1297 | 8 | 1314 / 1297 | 8 | 8 | yes | `tests/testutils/test_lint_module_output_update.py::test_update_of_functional_output` 8 | w2 |


| Group | File-level failures | testmon's run reports the error | testmon skips the file silently | Not run |
|---|---|---|---|---|
| B1 | 37 | 37 | 0 | 0 |
| B1 redo | 10 | 10 | 0 | 0 |
| B1b | 23 | 22 | 1 | 0 |
| B1b redo | 23 | 22 | 1 | 0 |

## d-e. Every tool: the scoring rule and the user-visible rule

**User-visible rule** (not used for any reported number): a file-level failure counts as caught when the tool's own run of its selection would show the error. ValueRTS, its traditional variant and TDAD select test ids (TDAD: base ids); running any test id of the file makes pytest import the file, which fails: shown in the 3 cases above (ValueRTS's ids: "1 error", exit 4). NameRTS and EkstaP select the file itself. testmon: its run's report (c). Under this rule a tool's selected tests of the file count even when they are outside the universe (failing at the parent), which the scoring leaves out.

| Group | Tool | File-level failures | Missed, scoring rule | Missed, user-visible rule | Unknown |
|---|---|---|---|---|---|
| B1 | ValueRTS | 37 | 0 | 0 | 0 |
| B1 | traditional | 37 | 0 | 0 | 0 |
| B1 | testmon | 37 | 37 | 0 | 0 |
| B1 | NameRTS | 37 | 4 | 4 | 0 |
| B1 | EkstaP | 37 | 0 | 0 | 0 |
| B1 | TDAD | 33 | 26 | 26 | 0 |
| B1 redo | ValueRTS | 10 | 0 | 0 | 0 |
| B1 redo | traditional | 10 | 0 | 0 | 0 |
| B1 redo | testmon | 10 | 10 | 0 | 0 |
| B1 redo | NameRTS | 10 | 5 | 5 | 0 |
| B1 redo | EkstaP | 10 | 0 | 0 | 0 |
| B1 redo | TDAD | 8 | 3 | 2 | 0 |
| B1b | ValueRTS | 23 | 1 | 0 | 0 |
| B1b | traditional | 23 | 0 | 0 | 0 |
| B1b | testmon | 23 | 23 | 1 | 0 |
| B1b | NameRTS | 23 | 6 | 6 | 0 |
| B1b | EkstaP | 23 | 0 | 0 | 0 |
| B1b | TDAD | 23 | 10 | 0 | 10 |
| B1b redo | ValueRTS | 23 | 0 | 0 | 0 |
| B1b redo | traditional | 23 | 0 | 0 | 0 |
| B1b redo | testmon | 23 | 23 | 1 | 0 |
| B1b redo | NameRTS | 23 | 6 | 6 | 0 |
| B1b redo | EkstaP | 23 | 0 | 0 | 0 |
| B1b redo | TDAD | 23 | 10 | 10 | 0 |

Unknown: a tool the scoring counts as missing the file, with no stored selection before the cut to the universe (the original B1b rows kept none; TDAD's B1b redo selections are a later run, so not used for the original rows).

- B1b TDAD: pydata__xarray-7105 xarray/tests/test_indexes.py, pydata__xarray-7019 xarray/tests/test_parallelcompat.py, pylint-dev__pylint-5839 tests/message/test_no_removed_msgid_or_symbol_used.py, pydata__xarray-5187 xarray/tests/test_duck_array_ops.py, pydata__xarray-5233 xarray/tests/test_cftimeindex.py, pydata__xarray-5233 xarray/tests/test_coding_times.py, pydata__xarray-5233 xarray/tests/test_utils.py, pydata__xarray-3631 xarray/tests/test_duck_array_ops.py, pydata__xarray-4758 xarray/tests/test_missing.py, pydata__xarray-3733 xarray/tests/test_duck_array_ops.py

