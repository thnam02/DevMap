# v2.6 gate table (Track C, real code): PRELIMINARY, without dask, sqlalchemy and sympy; part only: B1 xarray 84 of 100

**PRELIMINARY. This table covers only what is measured so far; the ship rule below is applied to that part alone.** The final table follows when every counted row is in; the set is confirmed on the final table only, and nothing is tagged before that.

Not measured yet (measured of counted scenario rows):

- B1 dask: 0 of 100
- B1 sqlalchemy: 0 of 104
- B1 sympy: 0 of 100
- B1 xarray: 84 of 100
- B3 sympy__sympy: 0 of 37

Written 2026-12-17T11:32:42Z by `research/v2/v26_write.py` from Track C's records (`v26_eval.py`, selection only, on the stored maps). **Scoring rule: missed_visible (the visible rule) is the main scoring.** A case is complete when no confirmed failure is missed by the visible rule.

Measured (scenario rows with every configuration scored, of counted): B1 896 of 1216; B1B 159 of 159; B3 47 of 84.

## Identity check: every switch off gives the stored v2.5.1 selection

Every measured scenario row is checked (PROVISO_FIX="", the v26 code): its raw selection against the stored v2.5.1 one, and its visible misses against the stored entry's. Records made before the Track C interpreter fix (pvlib and pygments, kept apart in v26eval-wrongpy-20261216) are not read.

| Benchmark | Rows checked | Selection equal | Visible misses equal | All matched |
|---|---|---|---|---|
| B1 | 896 | 886 | 896 | **no** |
| B1b | 159 | 141 | 159 | **no** |
| B3 | 47 | 47 | 47 | yes |

- B1 differs: pylint 85c8f50f78 S, pylint 85c8f50f78 F, pylint 8d4c687fc4 S, pylint 8d4c687fc4 F, pylint 9e72867c1a S, pylint 9e72867c1a F, pylint ba26b715e1 S, pylint ba26b715e1 F, pylint d363fca110 S, pylint d363fca110 F
- B1b differs: pylint-dev__pylint pylint-dev R, pylint-dev__pylint pylint-dev R, pylint-dev__pylint pylint-dev R, pylint-dev__pylint pylint-dev R, pylint-dev__pylint pylint-dev R, pylint-dev__pylint pylint-dev R, pylint-dev__pylint pylint-dev R, pylint-dev__pylint pylint-dev R, pylint-dev__pylint pylint-dev R, pylint-dev__pylint pylint-dev R

### Which commit each number came from

The v26 src commit of the checkout each Track C record was made in (scenario rows):

| Benchmark | Project | Commit (rows) |
|---|---|---|
| B1 | datasette | 72496f9be0 (104) |
| B1 | loguru | 72496f9be0 (100) |
| B1 | pvlib | 72496f9be0 (100) |
| B1 | pygments | 72496f9be0 (104) |
| B1 | pylint | 72496f9be0 (100) |
| B1 | seaborn | 72496f9be0 (100) |
| B1 | sphinx | 72496f9be0 (100) |
| B1 | sqlglot | 72496f9be0 (104) |
| B1 | xarray | 72496f9be0 (84) |
| B1b | mwaskom__seaborn | 72496f9be0 (9) |
| B1b | pydata__xarray | 72496f9be0 (37) |
| B1b | pylint-dev__pylint | 72496f9be0 (21) |
| B1b | pytest-dev__pytest | 72496f9be0 (7) |
| B1b | sphinx-doc__sphinx | 72496f9be0 (85) |
| B3 | mwaskom__seaborn | 72496f9be0 (1) |
| B3 | pydata__xarray | 72496f9be0 (19) |
| B3 | pylint-dev__pylint | 72496f9be0 (3) |
| B3 | pytest-dev__pytest | 72496f9be0 (1) |
| B3 | sphinx-doc__sphinx | 72496f9be0 (23) |

## Gate table

Time share: mean (median) share of test time per scenario row, off → configuration. pp: change of the mean.
Ship rule: (a) no case made incomplete on any benchmark; (b) B1 mean change at most +3 pp alone (+5 pp for the default set). F6 is exempt from (b) and must leave every selection unchanged.

Peak memory: the selection step's peak (cgroup memory.peak, MB), largest over the scenario rows where it was recorded (B1 dask, user 2026-12-17), off → configuration; see the memory section below.

| Row | What | B1 time share | B1b time share | B3 time share | Completed (B1 / B1b / B3) | Made incomplete | Rule (a) | Rule (b) | Ship by the rule | Peak memory |
|---|---|---|---|---|---|---|---|---|---|---|
| F1 | pylint base copy (top-level files) | 37.3 → 37.3 (+0.0 pp); median 19.8 → 19.8; 896 rows | 48.3 → 48.3 (-0.0 pp); median 34.1 → 34.1; 159 rows | 46.6 → 46.6 (-0.0 pp); median 31.4 → 31.4; 47 rows | 0 of 3 / 0 of 0 / 0 of 16 | 0 | yes | +0.0 pp ≤ 3 | **ship** | not recorded |
| F3 | dunder names compared (untracked-file values skipped) | 37.3 → 38.0 (+0.6 pp); median 19.8 → 19.9; 896 rows | 48.3 → 48.3 (+0.0 pp); median 34.1 → 34.1; 159 rows | 46.6 → 46.6 (+0.0 pp); median 31.4 → 31.4; 47 rows | 0 of 3 / 0 of 0 / 0 of 16 | 0 | yes | +0.6 pp ≤ 3 | **ship** | not recorded |
| F5 | name collision in test-side imports | 37.3 → 37.3 (+0.0 pp); median 19.8 → 19.8; 896 rows | 48.3 → 48.3 (+0.0 pp); median 34.1 → 34.1; 159 rows | 46.6 → 46.6 (+0.0 pp); median 31.4 → 31.4; 47 rows | 0 of 3 / 0 of 0 / 0 of 16 | 0 | yes | +0.0 pp ≤ 3 | **ship** | not recorded |
| F6 | compact map loader | 37.3 → 37.3 (+0.0 pp); median 19.8 → 19.8; 896 rows | 48.3 → 48.3 (+0.0 pp); median 34.1 → 34.1; 159 rows | 46.6 → 46.6 (+0.0 pp); median 31.4 → 31.4; 47 rows | 0 of 3 / 0 of 0 / 0 of 16 | 0 | yes | exempt; every selection unchanged | **ship** | not recorded |
| default | the default set F1+F3+F5+F6 | 37.3 → 38.0 (+0.6 pp); median 19.8 → 19.9; 896 rows | 48.3 → 48.3 (-0.0 pp); median 34.1 → 34.1; 159 rows | 46.6 → 46.6 (-0.0 pp); median 31.4 → 31.4; 47 rows | 0 of 3 / 0 of 0 / 0 of 16 | 0 | yes | +0.6 pp ≤ 5 | **ship** | not recorded |
| F2 | order-in-file mode (optional) | 37.3 → 45.2 (+7.9 pp); median 19.8 → 42.5; 896 rows | 48.3 → 58.8 (+10.4 pp); median 34.1 → 59.9; 159 rows | 46.6 → 60.6 (+14.0 pp); median 31.4 → 60.9; 47 rows | 0 of 3 / 0 of 0 / 12 of 16 | 0 | yes | +7.9 pp > 3 | over the rule; optional mode, off by default (user) | not recorded |
| default+F2 | the default set + F2's mode | 37.3 → 45.8 (+8.5 pp); median 19.8 → 44.2; 896 rows | 48.3 → 58.7 (+10.4 pp); median 34.1 → 59.9; 159 rows | 46.6 → 60.5 (+13.9 pp); median 31.4 → 60.9; 47 rows | 0 of 3 / 0 of 0 / 12 of 16 | 0 | yes | +8.5 pp > 5 | over the rule; optional mode, off by default (user) | not recorded |

## Peak memory of the selection step

Recorded per configuration where Track C ran with V26_MEMPEAK=1 (B1 dask, on the main slice at 6 GB, after its side-slice run was killed at 2 GB): the unit's cgroup memory.peak reset at the start of each configuration's step (page cache included, as MemoryMax counts it), and the summed RSS of the process tree sampled every 0.2 s. The plain map is read once before the configurations and stays in memory through them (F6 reads its compact map inside its own step, after the plain one is dropped).

Not recorded yet.

For comparison, the peak the systemd journal recorded for each Track C selection unit (the whole `v26_eval.py select` process for that project, every configuration together, page cache included; side-slice units are capped at 2 GB, so 2,048 MB there means the cap was reached):

| Unit | Ended (UTC) | Peak MB | Killed |
|---|---|---|---|
| v26eval-select-b1-loguru | 2026-12-16 08:28:52 | 165 | no |
| v26eval-select-b1-loguru | 2026-12-16 08:36:23 | 310 | no |
| v26eval-select-b1-pvlib | 2026-12-16 08:56:08 | 479 | no |
| v26eval-select-b1-pygments | 2026-12-16 11:27:00 | 848 | no |
| v26eval-select-b1-pvlib | 2026-12-16 12:18:58 | 734 | no |
| v26x-test | 2026-12-16 12:43:20 | 725 | no |
| v26eval-select-b1-pygments | 2026-12-16 14:50:13 | 832 | no |
| v26eval-select-b1-loguru | 2026-12-16 14:59:26 | 336 | no |
| v26eval-select-b1-datasette | 2026-12-16 15:49:16 | 1,741 | no |
| v26eval-select-b1-sqlglot | 2026-12-16 17:23:08 | 1,024 | no |
| v26eval-select-b1-pylint | 2026-12-16 17:56:41 | 2,048 | no |
| v26eval-select-b1-seaborn | 2026-12-16 19:08:24 | 1,024 | no |
| v26eval-select-b1-sphinx | 2026-12-17 03:05:13 | 2,048 | no |
| v26eval-select-b1-xarray | 2026-12-17 05:45:05 | 2,048 | **yes (oom-kill)** |
| v26eval-select-b1b | 2026-12-17 08:53:37 | 2,048 | no |
| v26eval-select-b3-mwaskom__seaborn | 2026-12-17 08:55:02 | 672 | no |
| v26eval-select-b3-pydata__xarray | 2026-12-17 09:18:01 | 2,048 | no |
| v26eval-select-b3-pylint-dev__pylint | 2026-12-17 09:26:04 | 441 | no |
| v26eval-select-b3-pytest-dev__pytest | 2026-12-17 09:26:09 | 334 | no |
| v26eval-select-b3-sphinx-doc__sphinx | 2026-12-17 09:40:36 | 1,126 | no |
| v26eval-select-b1-dask | 2026-12-17 09:41:38 | 2,048 | **yes (oom-kill)** |
| v26x-v26_explainpy-pick | 2026-12-17 09:44:50 | 423 | no |
| v26x-v26_explainpy-run-pygments | 2026-12-17 09:46:38 | 534 | no |
| v26x-v26_explainpy-run-datasette | 2026-12-17 09:48:11 | 716 | no |
| v26x-v26_explainpy-run-seaborn | 2026-12-17 09:50:53 | 772 | no |
| v26x-v26_explainpy-run-xarray | 2026-12-17 09:52:41 | 2,048 | **yes (oom-kill)** |
| v26x-v26_writepy---preliminary | 2026-12-17 09:52:45 | 1 | no |

## B1 per development project (mean time share change, pp; cases completed)

| Project | Rows | Off mean | F1 | F3 | F5 | F6 | default | F2 | default+F2 |
|---|---|---|---|---|---|---|---|---|---|
| datasette | 104 | 59.4 | +0.0 | +2.6 | +0.0 | +0.0 | +2.6 | +10.1 | +12.7 |
| loguru | 100 | 42.6 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +4.7 | +4.7 |
| pvlib | 100 | 10.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.4 | +0.4 |
| pygments | 104 | 14.4 | +0.0 | +0.3 | +0.0 | +0.0 | +0.3 | +0.5 | +0.7 |
| pylint | 100 | 41.8 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +12.3 | +12.3 |
| seaborn | 100 | 31.8 | +0.0 | +2.7 | +0.0 | +0.0 | +2.7 | +7.2 | +9.3 |
| sphinx | 100 | 39.9 | +0.0 (0/3) | +0.0 (0/3) | +0.0 (0/3) | +0.0 (0/3) | +0.0 (0/3) | +26.6 (0/3) | +26.6 (0/3) |
| sqlglot | 104 | 56.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +4.0 | +4.0 |
| xarray | 84 | 39.7 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +5.3 | +5.3 |

## Benefit side: cases completed and made incomplete, per configuration

A case is incomplete when the visible rule finds a confirmed failure missed. Completed: incomplete with off, complete with the configuration. Made incomplete: complete with off, incomplete with the configuration. Over the parts measured so far.

| Configuration | B1 completed / made incomplete (incomplete with off) | B1b | B3 |
|---|---|---|---|
| F1 | 0 / 0 (3 of 896) | 0 / 0 (0 of 159) | 0 / 0 (16 of 47) |
| F3 | 0 / 0 (3 of 896) | 0 / 0 (0 of 159) | 0 / 0 (16 of 47) |
| F5 | 0 / 0 (3 of 896) | 0 / 0 (0 of 159) | 0 / 0 (16 of 47) |
| F6 | 0 / 0 (3 of 896) | 0 / 0 (0 of 159) | 0 / 0 (16 of 47) |
| default | 0 / 0 (3 of 896) | 0 / 0 (0 of 159) | 0 / 0 (16 of 47) |
| F2 | 0 / 0 (3 of 896) | 0 / 0 (0 of 159) | 12 / 0 (16 of 47) |
| default+F2 | 0 / 0 (3 of 896) | 0 / 0 (0 of 159) | 12 / 0 (16 of 47) |

Case ids:

- F2, B3 completed: sphinx-doc__sphinx sphinx-doc__sphinx-10323::verified/20250112_ugaiforge A, sphinx-doc__sphinx sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano A, sphinx-doc__sphinx sphinx-doc__sphinx-10449::verified/20241120_artemis_agent A, sphinx-doc__sphinx sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent_v1.1 A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20250410_cortexa A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6 A, sphinx-doc__sphinx sphinx-doc__sphinx-10807::test/20240620_sweagent_claude3.5sonnet A, sphinx-doc__sphinx sphinx-doc__sphinx-10807::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 A, sphinx-doc__sphinx sphinx-doc__sphinx-11510::verified/20250822_mini-v1.9.1_glm-4.5 A, sphinx-doc__sphinx sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16 A, sphinx-doc__sphinx sphinx-doc__sphinx-9902::test/20240820_honeycomb A
- default+F2, B3 completed: sphinx-doc__sphinx sphinx-doc__sphinx-10323::verified/20250112_ugaiforge A, sphinx-doc__sphinx sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano A, sphinx-doc__sphinx sphinx-doc__sphinx-10449::verified/20241120_artemis_agent A, sphinx-doc__sphinx sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent_v1.1 A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20250410_cortexa A, sphinx-doc__sphinx sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6 A, sphinx-doc__sphinx sphinx-doc__sphinx-10807::test/20240620_sweagent_claude3.5sonnet A, sphinx-doc__sphinx sphinx-doc__sphinx-10807::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 A, sphinx-doc__sphinx sphinx-doc__sphinx-11510::verified/20250822_mini-v1.9.1_glm-4.5 A, sphinx-doc__sphinx sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16 A, sphinx-doc__sphinx sphinx-doc__sphinx-9902::test/20240820_honeycomb A

By project (completed / made incomplete; incomplete with off in brackets):

| Bench | Project | F1 | F3 | F5 | F6 | default | F2 | default+F2 |
|---|---|---|---|---|---|---|---|---|
| B1 | datasette | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | loguru | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | pvlib | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | pygments | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | pylint | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | seaborn | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | sphinx | 0 / 0 (3) | 0 / 0 (3) | 0 / 0 (3) | 0 / 0 (3) | 0 / 0 (3) | 0 / 0 (3) | 0 / 0 (3) |
| B1 | sqlglot | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1 | xarray | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | mwaskom__seaborn | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | pydata__xarray | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | pylint-dev__pylint | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | pytest-dev__pytest | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B1B | sphinx-doc__sphinx | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B3 | mwaskom__seaborn | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B3 | pydata__xarray | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B3 | pylint-dev__pylint | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B3 | pytest-dev__pytest | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) | 0 / 0 (0) |
| B3 | sphinx-doc__sphinx | 0 / 0 (16) | 0 / 0 (16) | 0 / 0 (16) | 0 / 0 (16) | 0 / 0 (16) | 12 / 0 (16) | 12 / 0 (16) |

## F3: dunders not compared because their value comes from a file git does not track

How it is detected: before each snapshot the tool lists the tree's untracked .py files (`git ls-files --others -- '*.py'`, ignored files included; an export has none). In the snapshot process, a module-level dunder is skipped when its value is the very object that one of those modules holds (`from ._version import version as __version__`). None, booleans and numbers are never matched. The skip applies to both sides of the comparison.

| Benchmark | Project | Dunder | Untracked file | Scenario rows |
|---|---|---|---|---|
| b1 | pvlib | `pvlib.ivtools.sdm:__doc__` | pvlib/ivtools/sdm/__init__.py | 2 |
| b1 | pvlib | `pvlib.ivtools.sdm:__name__` | pvlib/ivtools/sdm/__init__.py | 2 |
| b1 | pvlib | `pvlib.ivtools.sdm:__package__` | pvlib/ivtools/sdm/__init__.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx._cli:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.application:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders._epub_base:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.changes:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.dummy:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.epub3:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.gettext:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.html._build_info:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.html:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.theming:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.latex.transforms:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.latex:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.linkcheck:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.manpage:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.singlehtml:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.texinfo:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.text:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders.xml:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.builders:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.cmd.build:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.cmd.quickstart:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.config:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.directives.code:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.directives.other:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.directives.patches:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.c._symbol:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.c:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.citation:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp._symbol:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.cpp:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.javascript:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.math:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.python:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.rst:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.domains.std:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.indexentries:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.environment.adapters.toctree:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.asset:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.environment.collectors.toctree:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.environment:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.events:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._cli:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._extension:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._generate:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.apidoc._shared:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._directive_options:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._docstrings:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._docstrings:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._docstrings:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._docstrings:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._docstrings:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._documenters:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._generate:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._generate:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._generate:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._generate:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._member_finder:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._names:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._names:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._signatures:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._signatures:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._signatures:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc._type_comments:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.importer:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.importer:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.importer:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.importer:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.importer:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.preserve_defaults:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.type_comment:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.type_comment:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.type_comment:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autodoc.type_comment:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autosectionlabel:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary.generate:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.autosummary:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.coverage:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.doctest:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.duration:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.extlinks:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.graphviz:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.imgmath:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._load:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.intersphinx._resolve:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.napoleon.docstring:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.todo:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.ext.viewcode:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.extension:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.highlighting:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.locale:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.project:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.registry:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.roles:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.theming:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.transforms.i18n:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms.images:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.transforms.post_transforms:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.transforms:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.display:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.docfields:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.docutils:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.fileutil:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.i18n:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.inventory:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.nodes:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.osutil:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.util.rst:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.writers.html5:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.writers.latex:__` | sphinx/ext/autodoc/_type_comments.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_docstrings.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_generate.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_loader.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_names.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_signatures.py | 2 |
| b1 | sphinx | `sphinx.writers.texinfo:__` | sphinx/ext/autodoc/_type_comments.py | 2 |

Dunders that F3 compared and found changed (scenario rows):

- b1 datasette: `datasette.app:__version__` in 6 rows
- b1 datasette: `datasette.cli:__version__` in 6 rows
- b1 datasette: `datasette.telemetry:__doc__` in 2 rows
- b1 datasette: `datasette.telemetry:__version__` in 2 rows
- b1 datasette: `datasette.telemetry_registry:__doc__` in 2 rows
- b1 datasette: `datasette.telemetry_testing:__doc__` in 2 rows
- b1 datasette: `datasette.version:__version__` in 6 rows
- b1 datasette: `datasette.version:__version_info__` in 6 rows
- b1 datasette: `datasette.views.index:__version__` in 6 rows
- b1 datasette: `datasette:__version__` in 6 rows
- b1 datasette: `datasette:__version_info__` in 6 rows
- b1 loguru: `loguru._logger:__doc__` in 6 rows
- b1 loguru: `loguru:__version__` in 2 rows
- b1 pvlib: `pvlib.bifacial.pvfactors:__doc__` in 2 rows
- b1 pygments: `pygments.cmdline:__version__` in 2 rows
- b1 pygments: `pygments.lexers.configs:__all__` in 2 rows
- b1 pygments: `pygments.lexers:__all__` in 2 rows
- b1 pygments: `pygments:__version__` in 2 rows
- b1 pylint: `pylint.checkers.classes.class_checker:__annotations__` in 2 rows
- b1 pylint: `pylint.checkers.refactoring.refactoring_checker:__annotations__` in 2 rows
- b1 pylint: `pylint.checkers.symilar:__annotations__` in 2 rows
- b1 pylint: `pylint.checkers.typecheck:__annotations__` in 2 rows
- b1 pylint: `pylint.extensions.mccabe:__annotations__` in 2 rows
- b1 seaborn: `seaborn:__version__` in 6 rows
- b1 sphinx: `sphinx.ext.autodoc._directive_options:__annotations__` in 2 rows
- b1 sphinx: `sphinx.ext.autodoc.importer:__annotations__` in 4 rows
- b1 sphinx: `sphinx.ext.autodoc:__all__` in 6 rows
- b1 sphinx: `sphinx.util.typing:__annotations__` in 2 rows
- b1 sqlglot: `sqlglot.typing:__annotations__` in 2 rows
- b1 xarray: `xarray.indexes:__all__` in 4 rows
- b1 xarray: `xarray:__all__` in 2 rows
- b1b pydata__xarray: `xarray.backends.file_manager:__annotations__` in 1 rows
- b1b pydata__xarray: `xarray.plot:__doc__` in 1 rows
- b1b pylint-dev__pylint: `pylint.message:__all__` in 1 rows
- b1b pylint-dev__pylint: `pylint.reporters:__all__` in 1 rows
- b1b pylint-dev__pylint: `pylint.utils:__all__` in 1 rows
- b1b sphinx-doc__sphinx: `sphinx.addnodes:__annotations__` in 1 rows
- b3 pydata__xarray: `xarray.backends.file_manager:__annotations__` in 1 rows
- b3 pydata__xarray: `xarray.coding:__all__` in 1 rows
- b3 pydata__xarray: `xarray.coding:__doc__` in 1 rows
- b3 sphinx-doc__sphinx: `sphinx.util:__all__` in 1 rows

F6's map load: median 0.17 s, max 6.49 s (1102 loads; the memory is measured separately on sqlalchemy).

## F6: in the default set, on two conditions

User, 2026-12-16: the memory condition is met (VALUERTS_MEMORY.md, 6f291835: ValueRTS's own peak on sqlalchemy 3,836 to 4,540 MB PSS over 10 cold v2.5.1 selections, 6 of 10 above 4,096 MB). F6 goes into the default set provided (1) its selection equals off's on every Track C row (the F6 row of the gate table: every selection unchanged) and (2) its memory and time are reported before and after (below). It stays exempt from the +3 pp rule, since it selects nothing.

Before and after on sqlalchemy (`v26_f6mem.py`): not measured yet; it runs on the main slice with Track C's sqlalchemy item.

## Per fix: the 5 development pairs with the largest increase in tests selected

From `v26_explain.py` (its pick rule is fixed in the script: B1 development projects only, the increase over off in selected tests, the larger of the pair's scenarios). The reason is the tool's own: its full-suite reason when it runs everything, otherwise its impact report (edited functions, import-time values that changed, the tests that depend on it) and the order-in-file count. Each pair is selected again for this; "same as Track C" says whether that gave Track C's selection.

Picked 2026-12-17T09:44:50Z from the records then measured; pairs with any increase: F1 0, F3 15, F5 0, F6 0, F2 258, default 15, default+F2 263.

**F1** (pylint base copy (top-level files)): no development pair selects more tests than off.

**F3** (dunder names compared (untracked-file values skipped))
- pygments a43b45dcf081 S: 3 → 2489 (+2486). module values __version__ changed at import (pygments); module values __version__ changed at import (pygments.cmdline); tests that depend on it: 2489 in 5 files, e.g. tests/test_basic_api.py (2457), tests/test_cmdline.py (29), tests/examplefiles/python/linecontinuation.py (1), tests/examplefiles/python/switch_case.py (1), tests/examplefiles/python/unicodedoc.py (1); import-time values changed only with the fix: `pygments.cmdline:__version__`, `pygments:__version__`; added over off: 2486 tests in 2 files (tests/test_basic_api.py 2457, tests/test_cmdline.py 29) [explained at src 72496f9be0]
  - `__version__`: tracked file (pygments/__init__.py:29:__version__ = '2.21.0'); the pair's own diff changes it (-__version__ = '2.20.0' → +__version__ = '2.21.0')
- datasette 2eb2571fee3d S: 531 → 2484 (+1953). module values __version__, __version_info__ changed at import (datasette); module values __version__ changed at import (datasette.app); module values __version__, cli changed at import (datasette.cli); module values __version__, __version_info__ changed at import (datasette.version); module values __version__ changed at import (datasette.views.index); tests that depend on it: 2486 in 72 files, e.g. tests/test_api_write.py (230), tests/test_permissions.py (209), tests/test_plugins.py (161), tests/test_html.py (138), tests/test_table_api.py (135), tests/test_utils.py (105); import-time values changed only with the fix: `datasette.app:__version__`, `datasette.cli:__version__`, `datasette.version:__version__`, `datasette.version:__version_info__`, `datasette.views.index:__version__`, `datasette:__version__` (+1); added over off: 1954 tests in 61 files (tests/test_api_write.py 226, tests/test_html.py 138, tests/test_table_api.py 135) [explained at src 72496f9be0]
  - `__version__`: tracked file (datasette/version.py:1:__version__ = "1.0a40"); the pair's own diff changes it (-__version__ = "1.0a39" → +__version__ = "1.0a40")
- datasette 5e7cdaabbdda S: 516 → 2338 (+1822). module values __version__, __version_info__ changed at import (datasette); module values __version__ changed at import (datasette.app); module values __version__, cli changed at import (datasette.cli); module values __version__, __version_info__ changed at import (datasette.version); module values __version__ changed at import (datasette.views.index); tests that depend on it: 2340 in 67 files, e.g. tests/test_api_write.py (227), tests/test_permissions.py (208), tests/test_plugins.py (150), tests/test_html.py (138), tests/test_table_api.py (135), tests/test_utils.py (105); import-time values changed only with the fix: `datasette.app:__version__`, `datasette.cli:__version__`, `datasette.version:__version__`, `datasette.version:__version_info__`, `datasette.views.index:__version__`, `datasette:__version__` (+1); added over off: 1823 tests in 56 files (tests/test_api_write.py 223, tests/test_html.py 138, tests/test_table_api.py 135) [explained at src 72496f9be0]
  - `__version__`: tracked file (datasette/version.py:1:__version__ = "1.0a39"); the pair's own diff changes it (-__version__ = "1.0a38" → +__version__ = "1.0a39")
- seaborn acbb9cf8d447 S: 146 → 1832 (+1686). edited functions: catplot (seaborn/categorical.py); module values __version__ changed at import (seaborn); tests that depend on it: 1832 in 19 files, e.g. tests/test_categorical.py (614), tests/test_distributions.py (224), tests/_core/test_plot.py (199), tests/test_base.py (153), tests/test_axisgrid.py (123), tests/test_relational.py (105); import-time values changed only with the fix: `seaborn:__version__`; added over off: 1686 tests in 19 files (tests/test_categorical.py 468, tests/test_distributions.py 224, tests/_core/test_plot.py 199) [explained at src 72496f9be0]
  - `__version__`: tracked file (seaborn/__init__.py:21:__version__ = "0.14.0.dev0"); the pair's own diff changes it (-__version__ = "0.13.0.dev0" → +__version__ = "0.14.0.dev0")
- seaborn d657c54add9e S: 532 → 1916 (+1384). edited functions: GroupBy.agg (seaborn/_core/groupby.py), GroupBy.apply (seaborn/_core/groupby.py), PairGrid._map_diag_iter_hue (seaborn/axisgrid.py), PairGrid._plot_bivariate_iter_hue (seaborn/axisgrid.py), _CategoricalPlotter.plot_strips (seaborn/categorical.py), _CategoricalPlotter.plot_swarms (seaborn/categorical.py) and 3 more; module values __version__ changed at import (seaborn); tests that depend on it: 1916 in 25 files, e.g. tests/test_categorical.py (612), tests/test_distributions.py (229), tests/_core/test_plot.py (199), tests/test_base.py (153), tests/test_axisgrid.py (123), tests/test_relational.py (105); import-time values changed only with the fix: `seaborn:__version__`; added over off: 1384 tests in 18 files (tests/test_categorical.py 305, tests/_core/test_plot.py 194, tests/test_base.py 153) [explained at src 72496f9be0]
  - `__version__`: tracked file (seaborn/__init__.py:21:__version__ = "0.13.0rc0"); the pair's own diff changes it (-__version__ = "0.13.0.dev0" → +__version__ = "0.13.0rc0")

**F5** (name collision in test-side imports): no development pair selects more tests than off.

**F6** (compact map loader): no development pair selects more tests than off.

**default** (the default set F1+F3+F5+F6)
- pygments a43b45dcf081 S: 3 → 2489 (+2486). module values __version__ changed at import (pygments); module values __version__ changed at import (pygments.cmdline); tests that depend on it: 2489 in 5 files, e.g. tests/test_basic_api.py (2457), tests/test_cmdline.py (29), tests/examplefiles/python/linecontinuation.py (1), tests/examplefiles/python/switch_case.py (1), tests/examplefiles/python/unicodedoc.py (1); import-time values changed only with the fix: `pygments.cmdline:__version__`, `pygments:__version__`; added over off: 2486 tests in 2 files (tests/test_basic_api.py 2457, tests/test_cmdline.py 29) [explained at src 72496f9be0]
  - `__version__`: tracked file (pygments/__init__.py:29:__version__ = '2.21.0'); the pair's own diff changes it (-__version__ = '2.20.0' → +__version__ = '2.21.0')
- datasette 2eb2571fee3d S: 531 → 2484 (+1953). module values __version__, __version_info__ changed at import (datasette); module values __version__ changed at import (datasette.app); module values __version__, cli changed at import (datasette.cli); module values __version__, __version_info__ changed at import (datasette.version); module values __version__ changed at import (datasette.views.index); tests that depend on it: 2486 in 72 files, e.g. tests/test_api_write.py (230), tests/test_permissions.py (209), tests/test_plugins.py (161), tests/test_html.py (138), tests/test_table_api.py (135), tests/test_utils.py (105); import-time values changed only with the fix: `datasette.app:__version__`, `datasette.cli:__version__`, `datasette.version:__version__`, `datasette.version:__version_info__`, `datasette.views.index:__version__`, `datasette:__version__` (+1); added over off: 1954 tests in 61 files (tests/test_api_write.py 226, tests/test_html.py 138, tests/test_table_api.py 135) [explained at src 72496f9be0]
  - `__version__`: tracked file (datasette/version.py:1:__version__ = "1.0a40"); the pair's own diff changes it (-__version__ = "1.0a39" → +__version__ = "1.0a40")
- datasette 5e7cdaabbdda S: 516 → 2338 (+1822). module values __version__, __version_info__ changed at import (datasette); module values __version__ changed at import (datasette.app); module values __version__, cli changed at import (datasette.cli); module values __version__, __version_info__ changed at import (datasette.version); module values __version__ changed at import (datasette.views.index); tests that depend on it: 2340 in 67 files, e.g. tests/test_api_write.py (227), tests/test_permissions.py (208), tests/test_plugins.py (150), tests/test_html.py (138), tests/test_table_api.py (135), tests/test_utils.py (105); import-time values changed only with the fix: `datasette.app:__version__`, `datasette.cli:__version__`, `datasette.version:__version__`, `datasette.version:__version_info__`, `datasette.views.index:__version__`, `datasette:__version__` (+1); added over off: 1823 tests in 56 files (tests/test_api_write.py 223, tests/test_html.py 138, tests/test_table_api.py 135) [explained at src 72496f9be0]
  - `__version__`: tracked file (datasette/version.py:1:__version__ = "1.0a39"); the pair's own diff changes it (-__version__ = "1.0a38" → +__version__ = "1.0a39")
- seaborn acbb9cf8d447 S: 146 → 1832 (+1686). edited functions: catplot (seaborn/categorical.py); module values __version__ changed at import (seaborn); tests that depend on it: 1832 in 19 files, e.g. tests/test_categorical.py (614), tests/test_distributions.py (224), tests/_core/test_plot.py (199), tests/test_base.py (153), tests/test_axisgrid.py (123), tests/test_relational.py (105); import-time values changed only with the fix: `seaborn:__version__`; added over off: 1686 tests in 19 files (tests/test_categorical.py 468, tests/test_distributions.py 224, tests/_core/test_plot.py 199) [explained at src 72496f9be0]
  - `__version__`: tracked file (seaborn/__init__.py:21:__version__ = "0.14.0.dev0"); the pair's own diff changes it (-__version__ = "0.13.0.dev0" → +__version__ = "0.14.0.dev0")
- seaborn d657c54add9e S: 532 → 1916 (+1384). edited functions: GroupBy.agg (seaborn/_core/groupby.py), GroupBy.apply (seaborn/_core/groupby.py), PairGrid._map_diag_iter_hue (seaborn/axisgrid.py), PairGrid._plot_bivariate_iter_hue (seaborn/axisgrid.py), _CategoricalPlotter.plot_strips (seaborn/categorical.py), _CategoricalPlotter.plot_swarms (seaborn/categorical.py) and 3 more; module values __version__ changed at import (seaborn); tests that depend on it: 1916 in 25 files, e.g. tests/test_categorical.py (612), tests/test_distributions.py (229), tests/_core/test_plot.py (199), tests/test_base.py (153), tests/test_axisgrid.py (123), tests/test_relational.py (105); import-time values changed only with the fix: `seaborn:__version__`; added over off: 1384 tests in 18 files (tests/test_categorical.py 305, tests/_core/test_plot.py 194, tests/test_base.py 153) [explained at src 72496f9be0]
  - `__version__`: tracked file (seaborn/__init__.py:21:__version__ = "0.13.0rc0"); the pair's own diff changes it (-__version__ = "0.13.0.dev0" → +__version__ = "0.13.0rc0")

**F2** (order-in-file mode (optional))
- xarray 7a654ad54af9 S: 7064 → 15685 (+8621). not explained yet
- xarray 28a6b63a0c8b S: 7956 → 16252 (+8296). not explained yet
- xarray 0d81d7a2b450 S: 3675 → 11012 (+7337). edited functions: date_range (xarray/coding/cftime_offsets.py), CFTimeIndex.calendar (xarray/coding/cftimeindex.py), apply_groupby_func (xarray/computation/apply_ufunc.py), dot (xarray/computation/computation.py), curvefit (xarray/computation/fit.py), _nanmean_ddof_object (xarray/computation/nanops.py) and 12 more; tests that depend on it: 11043 in 36 files, e.g. xarray/tests/test_backends.py (2227), xarray/tests/test_units.py (1649), xarray/tests/test_duck_array_ops.py (1211), xarray/tests/test_plot.py (524), xarray/tests/test_cftimeindex_resample.py (517), xarray/tests/test_dataarray.py (491); order in file: 7354 tests added in 35 files; added over off: 7354 tests in 33 files (xarray/tests/test_backends.py 2029, xarray/tests/test_units.py 1439, xarray/tests/test_duck_array_ops.py 869) [explained at src 72496f9be0]
- xarray e2842aa6c56d S: 492 → 6576 (+6084). not explained yet
- xarray f1738a0d276b S: 10517 → 16424 (+5907). not explained yet

**default+F2** (the default set + F2's mode)
- xarray 7a654ad54af9 S: 7064 → 15685 (+8621). not explained yet
- xarray 28a6b63a0c8b S: 7956 → 16252 (+8296). not explained yet
- xarray 0d81d7a2b450 S: 3675 → 11012 (+7337). edited functions: date_range (xarray/coding/cftime_offsets.py), CFTimeIndex.calendar (xarray/coding/cftimeindex.py), apply_groupby_func (xarray/computation/apply_ufunc.py), dot (xarray/computation/computation.py), curvefit (xarray/computation/fit.py), _nanmean_ddof_object (xarray/computation/nanops.py) and 12 more; tests that depend on it: 11043 in 36 files, e.g. xarray/tests/test_backends.py (2227), xarray/tests/test_units.py (1649), xarray/tests/test_duck_array_ops.py (1211), xarray/tests/test_plot.py (524), xarray/tests/test_cftimeindex_resample.py (517), xarray/tests/test_dataarray.py (491); order in file: 7354 tests added in 35 files; added over off: 7354 tests in 33 files (xarray/tests/test_backends.py 2029, xarray/tests/test_units.py 1439, xarray/tests/test_duck_array_ops.py 869) [explained at src 72496f9be0]
- xarray e2842aa6c56d S: 492 → 6576 (+6084). not explained yet
- xarray f1738a0d276b S: 10517 → 16424 (+5907). not explained yet

**F3: pairs per B1 project whose `__version__` changes** (`v26_f3version.py`, results/v26/f3_version.json): F3 compares a changed `__version__` / the pair's diff changes a tracked `__version__` assignment, of the project's measured pairs.

| Project | Pairs | F3 compares a changed `__version__` | Diff changes a tracked assignment |
|---|---|---|---|
| pvlib | 50 | 0 | 0 |
| pygments | 52 | 1 | 1 |
| loguru | 50 | 1 | 1 |
| datasette | 52 | 3 | 3 |
| sqlglot | 52 | 0 | 0 |
| pylint | 50 | 0 | 0 |
| seaborn | 50 | 3 | 3 |
| sympy | 10 | 0 | 0 |
| sphinx | 50 | 0 | 0 |
| xarray | 42 | 0 | 0 |
