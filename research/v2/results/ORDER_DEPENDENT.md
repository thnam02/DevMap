# Order-dependent failing tests

Written 2026-12-01 13:56Z by `research/v2/orderdep.py` (read-only; the tool and the scoring are not changed). A failing test of a breaking pair (B1: scenarios S and F; B1b: R) is **order-dependent** when it also fails with its test file run alone (plain pytest as in the plain run: no recorder, no xdist) at the parent (B1b: the fixed commit), where the full plain run passed it. The reports keep their counts and add a second column with these tests excluded.

| Set | Project | Breaking pairs checked | Files run alone | Failing entries | Order-dependent |
|---|---|---|---|---|---|
| b1 | datasette | 6 | 9 | 33 | 0 |
| b1 | loguru | 9 | 10 | 62 | 0 |
| b1 | pvlib | 14 | 15 | 54 | 0 |
| b1 | pygments | 8 | 9 | 9 | 0 |
| b1 | pylint | 11 | 16 | 88 | 0 |
| b1 | seaborn | 10 | 18 | 68 | 0 |
| b1 | sphinx | 16 | 97 | 813 | 5 |
| b1 | sqlglot | 15 | 19 | 21 | 0 |
| b1 | sympy | 19 | 25 | 27 | 0 |
| b1b | mwaskom__seaborn | 21 | 25 | 34 | 0 |
| b1b | pallets__flask | 4 | 4 | 5 | 0 |
| b1b | pydata__xarray | 104 | 140 | 1704 | 0 |
| b1b | pylint-dev__pylint | 36 | 45 | 106 | 0 |
| b1b | sphinx-doc__sphinx | 80 | 92 | 165 | 0 |

## Every order-dependent test

| Set | Project | Pair | Test | Missed by |
|---|---|---|---|---|
| b1 | sphinx | 1156555fcc63 | `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` | namerts (v2.5.1 row), proviso (v2.5.1 row), testmon (v2.5.1 row) |
| b1 | sphinx | 465b758a35f6 | `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` | tdad (v2.5.1 row), testmon (v2.5.1 row) |
| b1 | sphinx | dcfaa98e8072 | `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` | namerts (v2.5.1 row), proviso (v2.5.1 row), testmon (v2.5.1 row) |
| b1 | sphinx | f7b98a03c631 | `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` | none |
| b1 | sphinx | fdf5411c1c32 | `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` | namerts (v2.5.1 row), proviso (v2.5.1 row), tdad (v2.5.1 row), testmon (v2.5.1 row) |
