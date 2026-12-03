# B1b redo: the redo map's tests against the original map's

Written 2026-12-03 01:21Z by `research/v2/redo_parity.py` (read-only). The ValueRTS-only redo on v2.5.1 records a new map at each instance's fixed commit; here its set of tests is compared with the original B1b map's. The recorder changes from the original maps' Proviso to v2.5.1 (covplugin.py: multiprocessing workers recorded, shared workers) change what a test's record holds, not which tests are recorded (record.py, forkrec.py unchanged), so no difference in the set of tests is explained by the version: every instance with one is listed.

**187 of 270 instances compared** (the rest are still to do): 146 with the same test ids; 41 with the same tests whose ids differ only by the tree's absolute path (parametrized tests that put a path under the tree in their id: pylint's `test_regr.py::test_crash[...]`, `test_main.py::test_project_root_in_sys_path[...]`, flask's `test_cli.py::test_prepare_import[...]`; the original recorded in `trees/w<i>`, the redo in `trees/vo-<tag>`); 0 that differ otherwise.

The tree's path in a test id also matters to the scores: the universe is the plain run's test ids (recorded in the original worker tree), so in the redo these tests are universe tests its map lacks, which count as selected by ValueRTS (the rule for universe tests a map lacks).

| Repository | Version | Same ids | Same but the tree's path | Differ | To do |
|---|---|---|---|---|---|
| mwaskom__seaborn | 0.12 | 16 | 0 | 0 | 0 |
| mwaskom__seaborn | 0.13 | 5 | 0 | 0 | 0 |
| pallets__flask | 2.0 | 3 | 1 | 0 | 0 |
| pallets__flask | 2.2 | 2 | 0 | 0 | 0 |
| pallets__flask | 2.3 | 4 | 0 | 0 | 0 |
| pydata__xarray | 0.12 | 63 | 0 | 0 | 0 |
| pydata__xarray | 0.18 | 4 | 0 | 0 | 0 |
| pydata__xarray | 0.19 | 3 | 0 | 0 | 0 |
| pydata__xarray | 2022.03 | 8 | 0 | 0 | 0 |
| pydata__xarray | 2022.06 | 18 | 0 | 0 | 0 |
| pydata__xarray | 2022.09 | 11 | 0 | 0 | 0 |
| pylint-dev__pylint | 2.10 | 0 | 5 | 0 | 0 |
| pylint-dev__pylint | 2.11 | 0 | 4 | 0 | 0 |
| pylint-dev__pylint | 2.13 | 0 | 8 | 0 | 0 |
| pylint-dev__pylint | 2.14 | 0 | 11 | 0 | 0 |
| pylint-dev__pylint | 2.8 | 0 | 6 | 0 | 0 |
| pylint-dev__pylint | 2.9 | 0 | 4 | 0 | 0 |
| pylint-dev__pylint | 3.0 | 0 | 2 | 0 | 0 |
| pytest-dev__pytest | 7.4 | 0 | 0 | 0 | 1 |
| pytest-dev__pytest | 8.0 | 0 | 0 | 0 | 6 |
| sphinx-doc__sphinx | 3.5 | 0 | 0 | 0 | 18 |
| sphinx-doc__sphinx | 4.0 | 0 | 0 | 0 | 5 |
| sphinx-doc__sphinx | 4.2 | 0 | 0 | 0 | 3 |
| sphinx-doc__sphinx | 4.3 | 0 | 0 | 0 | 12 |
| sphinx-doc__sphinx | 4.4 | 2 | 0 | 0 | 5 |
| sphinx-doc__sphinx | 5.0 | 6 | 0 | 0 | 10 |
| sphinx-doc__sphinx | 5.1 | 0 | 0 | 0 | 5 |
| sphinx-doc__sphinx | 5.2 | 0 | 0 | 0 | 4 |
| sphinx-doc__sphinx | 5.3 | 1 | 0 | 0 | 0 |
| sphinx-doc__sphinx | 6.2 | 0 | 0 | 0 | 3 |
| sphinx-doc__sphinx | 7.1 | 0 | 0 | 0 | 5 |
| sphinx-doc__sphinx | 7.2 | 0 | 0 | 0 | 6 |

Ids renamed by the tree's path, per instance: pallets__flask-4045 10, pylint-dev__pylint-4175 9, pylint-dev__pylint-4330 9, pylint-dev__pylint-4339 9, pylint-dev__pylint-4398 9, pylint-dev__pylint-4421 9, pylint-dev__pylint-4492 9, pylint-dev__pylint-4516 9, pylint-dev__pylint-4551 9, pylint-dev__pylint-4604 9, pylint-dev__pylint-4661 9, pylint-dev__pylint-4669 9, pylint-dev__pylint-4703 9, pylint-dev__pylint-4812 9, pylint-dev__pylint-4858 9, pylint-dev__pylint-4970 8, pylint-dev__pylint-5136 4, pylint-dev__pylint-5175 6, pylint-dev__pylint-5201 6, pylint-dev__pylint-5231 2, pylint-dev__pylint-5446 2, pylint-dev__pylint-5595 2, pylint-dev__pylint-5613 2, pylint-dev__pylint-5730 2, pylint-dev__pylint-5743 2, pylint-dev__pylint-5839 2, pylint-dev__pylint-5859 2, pylint-dev__pylint-5951 2, pylint-dev__pylint-6059 2, pylint-dev__pylint-6196 2, pylint-dev__pylint-6357 2, pylint-dev__pylint-6358 2, pylint-dev__pylint-6386 2, pylint-dev__pylint-6412 2, pylint-dev__pylint-6506 2, pylint-dev__pylint-6517 2, pylint-dev__pylint-6526 2, pylint-dev__pylint-6528 2, pylint-dev__pylint-6556 2, pylint-dev__pylint-8898 11, pylint-dev__pylint-8929 11

## Tree preparation: what b1b.py does that the redo does not (2026-12-03)

The redo builds each instance's fixed commit F in a tree of its own (`trees/vo-<tag>`) without installing
(`rescore_v232._fetch_commit`, else `_fixed_commit`), checks that F is the commit the original map was recorded at,
and records a new map. Step by step against `b1b.fixed_tree` and `b1b.run_instance`:

| # | b1b.py step | The redo | Matters? |
|---|---|---|---|
| 1 | Worker tree (`trees/w<i>`), base commit, `git clean -fdx -e .dc-engine`, test patch and reference fix applied, committed with the base commit's dates: F | F fetched from the worker trees' objects (or rebuilt the same way), `git clean -fdx -e .dc-engine` | No: the redo stops unless its F is the original map's F (same hash, so the same tracked files); ignored and untracked files are cleaned in both |
| 2 | `uv pip install --no-deps -e <tree>` into the shared environment | Not installed; the tree is first on PYTHONPATH (`pipeline.env`), as b1b.py itself does for xarray 0.12 (63 instances, old build script, never installed) | See 3-5 |
| 3 | The install writes files into the tree: pytest's `src/_pytest/_version.py` (setuptools_scm `write_to`); `_pytest/terminal.py` imports it | Missing: pytest did not import and the map recorded no tests (pytest-dev__pytest-11125, 2026-12-02) | **Yes. Fixed** (`valuerts_only._b1b_install_files`): the file as the install wrote it, with the original install's version string (from the editable wheel uv built for it, in uv's cache; one per instance, e.g. 7.4.0.dev149+g8e6bd9b02 for 11125) |
| 4 | The install writes `Sphinx.egg-info/` into the tree for sphinx versions built with setup.py (seen in a 4.2 tree); no other repository's tree held install files (seaborn, flask, xarray, pylint, sphinx 5.2 on: checked in the worker trees) | Missing | No for the map's tests: it holds package metadata (version with a date tag, console scripts, the `distutils.commands` entry `build_sphinx`), which the redo takes from the environment's installed metadata of the same version group; sphinx's own version is a constant in `sphinx/__init__.py`. Shown by the comparison below (sphinx rows) |
| 5 | The environment's installed metadata is this instance's own (version string, entry points) | The environment's metadata is the last instance installed into it (same environment, same version group) | No for the map's tests (collection does not read it). A package that reads its own version from metadata (xarray from 0.18) sees a version of the same release series; shown by the comparison below |
| 6 | Test folder: `<package>/tests` when no configured target exists (seaborn) | Same (`valuerts_only._b1b_targets`, since 2026-12-02) | No |
| 7 | Not installed (old build script): the package must import from the tree and the FAIL_TO_PASS tests collect, else skipped | Not checked again | No: only instances that passed are stored rows; a failure would show as a map without tests |
| 8 | `.dc-engine` kept between instances in a worker tree (`-e .dc-engine`) | Removed before recording | No for the map's tests (it holds Proviso's own state, not the recording) |
| 9 | Recorded in `trees/w<i>` (the plain run's test ids too) | Recorded in `trees/vo-<tag>` | **Yes, for parametrized tests that put a path under the tree in their id** (pylint, one flask instance; see the counts above): their ids in the redo map differ from the plain run's, so they count as universe tests the map lacks (selected). Not yet fixed: the fix is to rename those ids to the original tree's path before scoring and re-score the instances concerned from their recorded redo maps (no re-recording); it supersedes rows already written, so it waits for a decision |

One more finding, from step 3, about the **original** B1b rows (reported, not changed): `b1.to_parent`'s
`git clean -fdx` (run before scenario R, which reverses the reference fix) also removes `_version.py`, so in the
original run pytest no longer imported in scenario R: all 7 stored pytest rows (11125 on 7.4; 8428, 11143, 11148, 11160,
11178, 11217 on 8.0) have R with 0 outcomes in 0.1-0.3 s, so every tool trivially misses nothing there. The redo keeps
that behaviour on purpose (the file lives until the same clean), so its rows match the original's; the 7 pytest
instances are held out of the redo until it is decided whether both B1b and the redo should keep the file through R.

