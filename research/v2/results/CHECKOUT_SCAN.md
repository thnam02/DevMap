# Files that show as modified after a clean checkout

Each commit checked out twice in reused `--shared --no-checkout` clones, as the harness does (`checkout -f`, `clean -fdqx`, then `git status --porcelain --untracked-files=no`): as is, and with `pipeline.plain_checkout` (working-tree-encoding switched off, in the tree's own `.git/info/attributes`, only for files git cannot convert: a working-tree-encoding attribute on stored bytes that are not valid UTF-8). "Bytes differ": files whose checked-out bytes differ between the two trees (expected: none, as git writes an unconvertible file unchanged either way). `research/v2/checkout_scan.py`.

## sphinx: every parent

| Set | Commits | Modified as is | Modified with plain_checkout | Files modified as is | Files switched off | Bytes differ (as is vs plain) |
|---|---|---|---|---|---|---|
| B1 | 50 | 34 | 0 | `tests/roots/test-root/wrongenc.inc`, `tests/roots/test-warnings/wrongenc.inc` | `tests/roots/test-root/wrongenc.inc`, `tests/roots/test-warnings/wrongenc.inc` | - |
| B1b | 117 | 0 | 0 | - | - | - |

## Every project (B1: first, middle and last parent; B1b: one base commit per repository and version)

| Set | Project | Commit | Modified as is | Modified with plain_checkout | Files switched off | Bytes differ | .gitattributes lines that affect checkout |
|---|---|---|---|---|---|---|---|
| B1 | sqlglot | 1b7cd17877 | - | - | - | - | - |
| B1 | sqlglot | 87b1402737 | - | - | - | - | - |
| B1 | sqlglot | d7dd2cd18f | - | - | - | - | - |
| B1 | pygments | 78fee6a6de | - | - | - | - | - |
| B1 | pygments | 9fe215f476 | - | - | - | - | - |
| B1 | pygments | d8f14cb395 | - | - | - | - | - |
| B1 | datasette | 40e78e0927 | - | - | - | - | - |
| B1 | datasette | 4904249025 | - | - | - | - | - |
| B1 | datasette | c435a80030 | - | - | - | - | - |
| B1 | loguru | 849574267c | - | - | - | - | - |
| B1 | loguru | 8a4e85993a | - | - | - | - | - |
| B1 | loguru | ab33cc0101 | - | - | - | - | - |
| B1 | pvlib | 4b113ab852 | - | - | - | - | - |
| B1 | pvlib | 5be6b7f7a0 | - | - | - | - | - |
| B1 | pvlib | 90af1f286f | - | - | - | - | - |
| B1 | pylint | 505e4b4770 | - | - | - | - | `* text=auto`; `tests/**/functional/** -text`; `tests/input/** -text`; `tests/**/data/** -text`; `tests/regrtest_data/** -text`; `doc/data/messages/u/unexpected-line-ending-format/bad.py -text`; `doc/data/messages/m/mixed-line-endings/bad.py -text` |
| B1 | pylint | a0c180dbb0 | - | - | - | - | `* text=auto`; `tests/**/functional/** -text`; `tests/input/** -text`; `tests/**/data/** -text`; `tests/regrtest_data/** -text`; `doc/data/messages/u/unexpected-line-ending-format/bad.py -text`; `doc/data/messages/m/mixed-line-endings/bad.py -text` |
| B1 | pylint | d363fca110 | - | - | - | - | `* text=auto`; `tests/**/functional/** -text`; `tests/input/** -text`; `tests/**/data/** -text`; `tests/regrtest_data/** -text`; `doc/data/messages/u/unexpected-line-ending-format/bad.py -text`; `doc/data/messages/m/mixed-line-endings/bad.py -text` |
| B1 | seaborn | 5023f2ee88 | - | - | - | - | - |
| B1 | seaborn | 92c22bc699 | - | - | - | - | - |
| B1 | seaborn | aebf7d8dba | - | - | - | - | - |
| B1 | sphinx | a4a8accbd5 | `tests/roots/test-root/wrongenc.inc`, `tests/roots/test-warnings/wrongenc.inc` | - | `tests/roots/test-root/wrongenc.inc`, `tests/roots/test-warnings/wrongenc.inc` | - | `[attr]unix text eol=lf`; `[attr]dos text eol=crlf`; `tests/roots/test-pycode/cp_1251_coded.py working-tree-encoding=windows-1251`; `tests/roots/test-root/wrongenc.inc working-tree-encoding=latin-1`; `tests/roots/test-warnings/wrongenc.inc working-tree-encoding=latin-1` |
| B1 | sphinx | e3175f4477 | `tests/roots/test-root/wrongenc.inc`, `tests/roots/test-warnings/wrongenc.inc` | - | `tests/roots/test-root/wrongenc.inc`, `tests/roots/test-warnings/wrongenc.inc` | - | `[attr]unix text eol=lf`; `[attr]dos text eol=crlf`; `tests/roots/test-pycode/cp_1251_coded.py working-tree-encoding=windows-1251`; `tests/roots/test-root/wrongenc.inc working-tree-encoding=latin-1`; `tests/roots/test-warnings/wrongenc.inc working-tree-encoding=latin-1` |
| B1 | sphinx | eaebbec4d1 | `tests/roots/test-root/wrongenc.inc`, `tests/roots/test-warnings/wrongenc.inc` | - | `tests/roots/test-root/wrongenc.inc`, `tests/roots/test-warnings/wrongenc.inc` | - | `[attr]unix text eol=lf`; `[attr]dos text eol=crlf`; `tests/roots/test-pycode/cp_1251_coded.py working-tree-encoding=windows-1251`; `tests/roots/test-root/wrongenc.inc working-tree-encoding=latin-1`; `tests/roots/test-warnings/wrongenc.inc working-tree-encoding=latin-1` |
| B1 | xarray | 55dc766fbe | - | - | - | - | - |
| B1 | xarray | 60bc816cd1 | - | - | - | - | - |
| B1 | xarray | d6fae2e860 | - | - | - | - | - |
| B1 | dask | 08d1856d3e | - | - | - | - | - |
| B1 | dask | 5aaeb8cbed | - | - | - | - | - |
| B1 | dask | fe4abb9bac | - | - | - | - | - |
| B1 | sqlalchemy | 69e49c9c07 | - | - | - | - | - |
| B1 | sqlalchemy | a2e79928a9 | - | - | - | - | - |
| B1 | sqlalchemy | c24215469a | - | - | - | - | - |
| B1 | sympy | 742fd88e8c | - | - | - | - | `*.sh    eol=lf` |
| B1 | sympy | bfdb8d51c1 | - | - | - | - | `*.sh    eol=lf` |
| B1 | sympy | ec45be7510 | - | - | - | - | `*.sh    eol=lf` |
| B1b | mwaskom__seaborn 0.12 | d25872b0fc | - | - | - | - | - |
| B1b | mwaskom__seaborn 0.13 | 623b0b723c | - | - | - | - | - |
| B1b | pallets__flask 2.0 | a541c2ac8b | - | - | - | - | - |
| B1b | pallets__flask 2.2 | bd56d19b16 | - | - | - | - | - |
| B1b | pallets__flask 2.3 | fa1ee70668 | - | - | - | - | - |
| B1b | pydata__xarray 0.12 | a5f53e203c | - | - | - | - | - |
| B1b | pydata__xarray 0.18 | 4bb9d9c6df | - | - | - | - | - |
| B1b | pydata__xarray 0.19 | 5db4046595 | - | - | - | - | - |
| B1b | pydata__xarray 2022.03 | 6bb2b85549 | - | - | - | - | - |
| B1b | pydata__xarray 2022.06 | 50ea159bfd | - | - | - | - | - |
| B1b | pydata__xarray 2022.09 | 92e7cb5b21 | - | - | - | - | - |
| B1b | pylint-dev__pylint 2.10 | ae6cbd1062 | - | - | - | - | - |
| B1b | pylint-dev__pylint 2.11 | 1daee40d6f | - | - | - | - | - |
| B1b | pylint-dev__pylint 2.13 | 15040ee7c4 | - | - | - | - | - |
| B1b | pylint-dev__pylint 2.14 | 273a8b2562 | - | - | - | - | - |
| B1b | pylint-dev__pylint 2.8 | 24b5159e00 | - | - | - | - | - |
| B1b | pylint-dev__pylint 2.9 | 3a6f08e4a1 | - | - | - | - | - |
| B1b | pylint-dev__pylint 3.0 | 1f8c4d9eb1 | - | - | - | - | `* text=auto`; `tests/**/functional/** -text`; `tests/input/** -text`; `tests/**/data/** -text`; `tests/regrtest_data/** -text`; `doc/data/messages/u/unexpected-line-ending-format/bad.py -text` |
| B1b | pytest-dev__pytest 6.3 | 32ad70dea8 | - | - | - | - | `*.bat  text eol=crlf` |
| B1b | pytest-dev__pytest 7.0 | 20863c3a0c | - | - | - | - | `*.bat  text eol=crlf` |
| B1b | pytest-dev__pytest 7.1 | 71baf24b6d | - | - | - | - | `*.bat  text eol=crlf` |
| B1b | pytest-dev__pytest 7.2 | aa55975c7d | - | - | - | - | `*.bat  text eol=crlf` |
| B1b | pytest-dev__pytest 7.4 | 22524046cf | - | - | - | - | `*.bat  text eol=crlf` |
| B1b | pytest-dev__pytest 8.0 | 6995257cf4 | - | - | - | - | `*.bat  text eol=crlf` |
| B1b | sphinx-doc__sphinx 3.5 | 3a0a6556c5 | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 4.0 | f1af7dc84f | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 4.1 | 567ff22716 | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 4.2 | 9ed054279a | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 4.3 | 4c91c038b2 | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 4.4 | 5adc109b72 | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 5.0 | f1061c012e | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 5.1 | 873d9f6fda | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 5.2 | ded734d5f9 | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 5.3 | 3d25662550 | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 6.2 | c17300aa7a | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 7.1 | edd9ea0a39 | - | - | - | - | - |
| B1b | sphinx-doc__sphinx 7.2 | 6cb783c002 | - | - | - | - | - |
| B1b | sympy__sympy 1.10 | d5f5ed31ad | - | - | - | - | `*.sh    eol=lf` |
| B1b | sympy__sympy 1.11 | fdc707f73a | - | - | - | - | `*.sh    eol=lf` |
| B1b | sympy__sympy 1.12 | 39de9a2698 | - | - | - | - | `*.sh    eol=lf` |
| B1b | sympy__sympy 1.13 | d3b4158dea | - | - | - | - | `*.sh    eol=lf` |
| B1b | sympy__sympy 1.8 | eb926a1d0c | - | - | - | - | `*.sh    eol=lf` |
| B1b | sympy__sympy 1.9 | 45d4e5f7fe | - | - | - | - | `*.sh    eol=lf` |

Projects with files modified right after a clean checkout (as is): sphinx: `tests/roots/test-root/wrongenc.inc`; sphinx: `tests/roots/test-warnings/wrongenc.inc`.
