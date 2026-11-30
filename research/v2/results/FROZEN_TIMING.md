# Items frozen during their run (2026-11-29): timing unusable

Written 2026-11-30T02:52Z by `research/v2/frozen_timing.py mark`. User decision 2026-11-30: timing is unusable on every item frozen during its run by the old side guard (it counted page cache, not memory pressure). The frozen run's record gets a `timing_unusable` field (the current record for a short freeze; the copy kept in `superseded/` for an item already rerun after a freeze of 300 s or more, whose rerun is not a frozen run). A short freeze is rerun only if its record shows a timeout, a fallback reason or an error.

51 lines: 19 rerun after a freeze of 300 s or more, 28 short freezes, 4 without a freeze length (frozen-run copies found only in superseded.jsonl, or units frozen with no item recorded).

| Lane | Item | Longest freeze (s) | Frozen run's record | What the record shows | Action |
|---|---|---|---|---|---|
| b1b v25 | pylint-dev__pylint-4858 | 40 | swe/rescore/v25/pylint-dev__pylint-4858.json | clean | not rerun (record clean) |
| b1b v25 | pylint-dev__pylint-5136 | 156 | swe/rescore/v25/pylint-dev__pylint-5136.json | clean | not rerun (record clean) |
| b1b v25 | pylint-dev__pylint-5613 | 392 | swe/rescore/v25/superseded/pylint-dev__pylint-5613.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| b1b v232k | sphinx-doc__sphinx-8719 | 1776 |  | clean | rerun after the freeze; no superseded copy of the frozen run's record |
| pvlib v25 | 47b8df2ad5 | 1775 | pvlib/rescore/v25/superseded/47b8df2ad5fc.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| pvlib v25 | 3b352617b6 | 993 | pvlib/rescore/v25/superseded/3b352617b673.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| pvlib v25 | 5be6b7f7a0 | 916 | pvlib/rescore/v25/superseded/5be6b7f7a02f.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| b1b v25 | sphinx-doc__sphinx-10207 | 916 | swe/rescore/v25/superseded/sphinx-doc__sphinx-10207.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| audit b1b | pylint-dev__pylint-5951 | 139 | swe/audit/pylint-dev__pylint-5951.json | clean | not rerun (record clean) |
| audit b1b | pylint-dev__pylint-6059 | 39 | swe/audit/pylint-dev__pylint-6059.json | fallback reason: your edited functions run in 92% of the test time | rerun (record shows fallback) |
| audit b1b | pylint-dev__pylint-6358 | 79 | swe/audit/pylint-dev__pylint-6358.json | fallback reason: your edited functions run in 91% of the test time | rerun (record shows fallback) |
| audit b1b | pytest-dev__pytest-11148 | 59 | swe/audit/pytest-dev__pytest-11148.json | fallback reason: your edited functions run in 100% of the test time | rerun (record shows fallback) |
| audit b1b | sphinx-doc__sphinx-10021 | 118 | swe/audit/sphinx-doc__sphinx-10021.json | clean | not rerun (record clean) |
| audit b1b | sphinx-doc__sphinx-11109 | 196 | swe/audit/sphinx-doc__sphinx-11109.json | clean | not rerun (record clean) |
| audit b1b | sphinx-doc__sphinx-8713 | 215 | swe/audit/sphinx-doc__sphinx-8713.json | clean | not rerun (record clean) |
| audit b1b | sphinx-doc__sphinx-9665 | 40 | swe/audit/sphinx-doc__sphinx-9665.json | clean | not rerun (record clean) |
| audit b1b | sphinx-doc__sphinx-9711 | 156 | swe/audit/sphinx-doc__sphinx-9711.json | clean | not rerun (record clean) |
| audit b1b | sphinx-doc__sphinx-9797 | 236 | swe/audit/sphinx-doc__sphinx-9797.json | clean | not rerun (record clean) |
| audit b1b | sphinx-doc__sphinx-9828 | 392 | swe/audit/superseded/sphinx-doc__sphinx-9828.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| audit b1b | sphinx-doc__sphinx-9829 | 117 | swe/audit/sphinx-doc__sphinx-9829.json | clean | not rerun (record clean) |
| audit b1b | sphinx-doc__sphinx-9982 | 118 | swe/audit/sphinx-doc__sphinx-9982.json | clean | not rerun (record clean) |
| audit seaborn | 4888797c7a | 1776 | seaborn/audit/superseded/4888797c7aa9.frozen-1129.json | fallback reason: could not compare import-time state | rerun after the freeze; frozen run's record kept in superseded/ |
| audit seaborn | d00a27df75 | 993 | seaborn/audit/superseded/d00a27df7501.frozen-1129.json | fallback reason: could not compare import-time state | rerun after the freeze; frozen run's record kept in superseded/ |
| audit seaborn | 877ca7c0d5 | 916 | seaborn/audit/superseded/877ca7c0d516.frozen-1129.json | fallback reason: pytest's configuration changed (pyproject.toml) | rerun after the freeze; frozen run's record kept in superseded/ |
| audit seaborn | 03d703b80f | 1597 | seaborn/audit/superseded/03d703b80f0f.frozen-1129.json | fallback reason: could not compare import-time state | rerun after the freeze; frozen run's record kept in superseded/ |
| mps sqlglot | f337c70ee4 | 139 | sqlglot/v25/mpshare/f337c70ee426.json | clean | not rerun (record clean) |
| mps sqlglot | a7fcf9e07f | 79 | sqlglot/v25/mpshare/a7fcf9e07f53.json | clean | not rerun (record clean) |
| mps sqlglot | fc4964bbe8 | 118 | sqlglot/v25/mpshare/fc4964bbe8a8.json | clean | not rerun (record clean) |
| mps sqlglot | 8a713b6e49 | 215 | sqlglot/v25/mpshare/8a713b6e4969.json | clean | not rerun (record clean) |
| mps sqlglot | a6698b765b | 236 | sqlglot/v25/mpshare/a6698b765b00.json | clean | not rerun (record clean) |
| mps sqlglot | 0ceaf1319e | 392 | sqlglot/v25/mpshare/superseded/0ceaf1319e65.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| mps sqlglot | 5cc5ef046e | 1776 | sqlglot/v25/mpshare/superseded/5cc5ef046e82.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| mps sqlglot | db3931c8ba | 993 | sqlglot/v25/mpshare/superseded/db3931c8bac7.frozen-1129.json | fallback reason: your edited functions run in 100% of the test time | rerun after the freeze; frozen run's record kept in superseded/ |
| mps sqlglot | fdc0339b21 | 1597 | sqlglot/v25/mpshare/superseded/fdc0339b219d.frozen-1129.json | fallback reason: your edited functions run in 100% of the test time | rerun after the freeze; frozen run's record kept in superseded/ |
| mps sqlglot | 15a77f1d89 | 1165 | sqlglot/v25/mpshare/superseded/15a77f1d89c3.frozen-1129.json | fallback reason: your edited functions run in 100% of the test time | rerun after the freeze; frozen run's record kept in superseded/ |
| rerun-ekstap | pydata__xarray-4419 | 1776 | b1b-pydata__xarray/ekfix/superseded/pydata__xarray-4419.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| rerun-ekstap | pydata__xarray-4423 | 916 | b1b-pydata__xarray/ekfix/superseded/pydata__xarray-4423.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| rerun-ekstap | pydata__xarray-4442 | 1165 | b1b-pydata__xarray/ekfix/superseded/pydata__xarray-4442.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| rerun-namerts | pydata__xarray-7393 | 139 | b1b-pydata__xarray/nrfix/pydata__xarray-7393.json | clean | not rerun (record clean) |
| rerun-namerts | pydata__xarray-7400 | 79 | b1b-pydata__xarray/nrfix/pydata__xarray-7400.json | clean | not rerun (record clean) |
| rerun-namerts | pylint-dev__pylint-5839 | 59 | b1b-pylint-dev__pylint/nrfix/pylint-dev__pylint-5839.json | clean | not rerun (record clean) |
| rerun-namerts | pylint-dev__pylint-6528 | 118 | b1b-pylint-dev__pylint/nrfix/pylint-dev__pylint-6528.json | clean | not rerun (record clean) |
| rerun-namerts | sphinx-doc__sphinx-8713 | 196 | b1b-sphinx-doc__sphinx/nrfix/sphinx-doc__sphinx-8713.json | clean | not rerun (record clean) |
| rerun-namerts | sphinx-doc__sphinx-9459 | 215 | b1b-sphinx-doc__sphinx/nrfix/sphinx-doc__sphinx-9459.json | clean | not rerun (record clean) |
| rerun-namerts | sphinx-doc__sphinx-9797 | 15 | b1b-sphinx-doc__sphinx/nrfix/sphinx-doc__sphinx-9797.json | clean | not rerun (record clean) |
| rerun-namerts | sphinx-doc__sphinx-9798 | 236 | b1b-sphinx-doc__sphinx/nrfix/sphinx-doc__sphinx-9798.json | clean | not rerun (record clean) |
| rerun-namerts | sphinx-doc__sphinx-9829 | 95 | b1b-sphinx-doc__sphinx/nrfix/sphinx-doc__sphinx-9829.json | clean | not rerun (record clean) |
| (from superseded.jsonl) | pydata__xarray-4493 |  | b1b-pydata__xarray/ekfix/superseded/pydata__xarray-4493.frozen-1129.json | clean | rerun after the freeze; frozen run's record kept in superseded/ |
| side-mps-sqlglot | (no item recorded) |  |  | clean | unit frozen at 2026-11-29T06:12:33Z with no item in its gate state: no gate state for this unit (lane without the gate, or between runs): see its log |
| side-ovnrep | (no item recorded) |  |  | clean | unit frozen at 2026-11-29T06:12:33Z with no item in its gate state: no gate state for this unit (lane without the gate, or between runs): see its log |
| side-rerun-ekstap | (no item recorded) |  |  | clean | unit frozen at 2026-11-29T06:12:33Z with no item in its gate state: no gate state for this unit (lane without the gate, or between runs): see its log |

Short freezes to rerun: 3: audit b1b pylint-dev__pylint-6059, audit b1b pylint-dev__pylint-6358, audit b1b pytest-dev__pytest-11148

