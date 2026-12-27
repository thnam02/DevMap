# testmon: is each pair's saved data reusable in the current environment?

Read-only check (2026-11-29). can each finished pair's saved testmon data be reused for the ValueRTS-only redo?
testmon stores the environment it recorded in (package list with patch versions dropped, Python version) and selects
every test when the current environment differs. Per pair (B1) and instance (B1b): the stored environment against the
current one of the interpreter that pair ran with, as testmon computes it (testmon.common.get_system_packages,
drop_patch_version). Nothing is run but a package listing; no environment is changed.

Differences are split into: the project under test itself (reinstalled or put on the path per pair), the packages the
harness syncs per pair (pylint: astroid, from the commit's own pins), and every other package. A pair counts as
reproducible when the Python version matches and "other" is empty.

| Benchmark | Project | Pairs | Reproducible | Not reproducible | No saved data | Unreadable | Other packages that differ (stored -> now) | Project itself / synced differ |
|---|---|---|---|---|---|---|---|---|
| B1 | datasette | 52 | 52 | 0 | 0 | 0 | - | 0 |
| B1 | loguru | 50 | 50 | 0 | 0 | 0 | - | 0 |
| B1 | pvlib | 50 | 50 | 0 | 0 | 0 | - | 0 |
| B1 | pygments | 52 | 0 | 52 | 0 | 0 | httpcore - -> 1.0 (52); httpx - -> 0.29 (52) | 0 |
| B1 | pylint | 50 | 50 | 0 | 0 | 0 | - | 0 |
| B1 | seaborn | 5 | 5 | 0 | 0 | 0 | - | 0 |
| B1 | sqlglot | 52 | 0 | 52 | 0 | 0 | httpcore - -> 1.0 (52); httpx - -> 0.29 (52) | 0 |
| B1b | mwaskom__seaborn | 21 | 20 | 0 | 1 | 0 | - | 0 |
| B1b | pallets__flask | 10 | 10 | 0 | 0 | 0 | - | 0 |
| B1b | pydata__xarray | 108 | 108 | 0 | 0 | 0 | - | 102 |
| B1b | pylint-dev__pylint | 36 | 36 | 0 | 0 | 0 | - | 3 |
| B1b | pytest-dev__pytest | 7 | 6 | 0 | 1 | 0 | - | 5 |
| B1b | sphinx-doc__sphinx | 34 | 34 | 0 | 0 | 0 | - | 0 |

"Project itself / synced differ": pairs where only the project under test or a per-pair synced package differs from the current state of the interpreter; the redo puts that pair's own version back (checkout at P, the sync step) before selecting, so these alone do not make a pair irreproducible.
