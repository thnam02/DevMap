# Call-phase failures always run: exploratory replay (callfail-always against v2.6.2 default)

Rule: complete cases are given under the visible rule first (no `missed_visible`), the original rule beside (no `missed`).

Written 2026-12-24T02:37:45Z by `research/v2/callfail_replay.py`, definition in results/stats/PLAN.md section 14 (committed before any number). Exploratory: not a tool change, not chosen on held-out; held-out and B1c were not read. Variant: branch `explore/callfail-always` at 2bb9d7ec1184 (from proviso-v2.6.2, one change in impact._selection: a map entry with `ok: false` is selected whenever package code changed, as an `always` entry is). Default: the same src with PROVISO_CALLFAIL_ALWAYS=0, i.e. v2.6.2 as released. Stored maps, base outcomes and confirmed failures only (Track E's items, trees, universes, b1.score, visible rule); no test was run. B1b and B3: `counted` = rows the inclusion rule admits (the reported rows), all items beside.

Time share = b1.score's `time_share` (plain-run durations of selected tests over the universe's), in %.

## Summary per benchmark

| Benchmark | items | complete, visible (default -> variant) | complete, original | time share mean % | time share median % | items changed | added tests | of which plain-run skip or xfail | added, other plain outcome |
|---|---|---|---|---|---|---|---|---|---|
| B1 S | 608 | 605 -> 608 | 605 -> 608 | 34.5 -> 35.92 | 15.08 -> 18.01 | 421 | 127368 | 0; 608 of 608 items have no skips file | passed_or_skipped 127368 |
| B1 F | 608 | 608 -> 608 | 608 -> 608 | 38.0 -> 39.39 | 20.01 -> 20.82 | 411 | 123508 | 0; 608 of 608 items have no skips file | passed_or_skipped 123508 |
| B1B counted | 146 | 146 -> 146 | 146 -> 146 | 45.59 -> 46.85 | 33.36 -> 33.83 | 113 | 15272 | 12167 (skip:call 4762, xfail 7405); 121 of 146 items have no skips file | passed 7, passed_or_skipped 3098 |
| B1B all items | 196 | 196 -> 196 | 196 -> 196 | 49.35 -> 50.38 | 40.92 -> 41.1 | 150 | 19224 | 12167 (skip:call 4762, xfail 7405); 171 of 196 items have no skips file | passed 7, passed_or_skipped 7050 |
| B1B counted, with substituted commits | 177 | 177 -> 177 | 177 -> 177 | 42.4 -> 43.46 | 26.89 -> 27.47 | 141 | 20887 | 12167 (skip:call 4762, xfail 7405); 152 of 177 items have no skips file | passed 7, passed_or_skipped 8713 |
| B1B all items, with substituted commits | 288 | 288 -> 288 | 288 -> 288 | 42.62 -> 43.4 | 26.81 -> 27.45 | 226 | 35705 | 12167 (skip:call 4762, xfail 7405); 263 of 288 items have no skips file | passed 7, passed_or_skipped 23531 |
| B3 counted | 317 | 293 -> 293 | 291 -> 291 | 45.31 -> 47.03 | 27.55 -> 29.4 | 228 | 62232 | 62185 (skip:call 33150, xfail 29035) | passed 47 |
| B3 all items | 361 | 336 -> 336 | 333 -> 333 | 44.41 -> 45.96 | 26.83 -> 29.27 | 265 | 66477 | 66418 (skip:call 36289, xfail 30129) | passed 59 |
| B3 rows added after Track E (not in the rows above) | 8 | 8 -> 8 | 7 -> 7 | 81.32 -> 81.32 | 84.21 -> 84.21 | 0 | 0 | 0 | - |

B1b items whose map's fixed commit no worker tree holds any more and whose rebuild gives another commit id: the rebuilt commit stands in for the map's (in memory). They are left out of the plain rows and given in the `with substituted commits` rows only where the default's raw selection and scored entry equal Track E's stored v2.6.0 ones: {"b1b": {"substituted": 92, "default_equals_track_e": 92, "not_verified": [], "substituted_counted": 31, "verified_counted": 31}}.

Plain-run time of the added tests (s, summed over items), by plain outcome: B1 S: {"passed_or_skipped": 8066.96}; B1 F: {"passed_or_skipped": 8044.09}; B1B counted, with substituted commits: {"passed_or_skipped": 37.08, "xfail": 2006.85, "skip:call": 2.56, "passed": 26.16}; B3 counted: {"xfail": 6062.95, "skip:call": 29.77, "passed": 81.17}. An xfail test runs its body, so its plain time is counted; a call-phase skip takes about none.

## B1 per project

| Project, scenario | items | complete, visible | complete, original | time share mean % | time share median % | items changed | added tests | added, plain outcome |
|---|---|---|---|---|---|---|---|---|
| pvlib S | 50 | 50 -> 50 | 50 -> 50 | 9.29 -> 9.29 | 0.29 -> 0.29 | 33 | 66 | passed_or_skipped 66 |
| pygments S | 52 | 52 -> 52 | 52 -> 52 | 10.83 -> 10.92 | 1.95 -> 2.05 | 48 | 423 | passed_or_skipped 423 |
| loguru S | 50 | 50 -> 50 | 50 -> 50 | 39.12 -> 40.92 | 16.18 -> 21.21 | 13 | 13 | passed_or_skipped 13 |
| datasette S | 52 | 52 -> 52 | 52 -> 52 | 60.76 -> 60.81 | 86.56 -> 86.56 | 39 | 221 | passed_or_skipped 221 |
| sqlglot S | 52 | 52 -> 52 | 52 -> 52 | 55.06 -> 55.06 | 70.86 -> 70.86 | 0 | 0 | - |
| pylint S | 50 | 50 -> 50 | 50 -> 50 | 36.82 -> 38.29 | 18.84 -> 21.1 | 40 | 1133 | passed_or_skipped 1133 |
| seaborn S | 50 | 50 -> 50 | 50 -> 50 | 32.52 -> 32.54 | 12.26 -> 12.28 | 41 | 215 | passed_or_skipped 215 |
| sympy S | 50 | 50 -> 50 | 50 -> 50 | 24.27 -> 26.96 | 4.23 -> 7.99 | 44 | 30178 | passed_or_skipped 30178 |
| sphinx S | 50 | 47 -> 50 | 47 -> 50 | 38.67 -> 38.84 | 20.34 -> 20.53 | 43 | 372 | passed_or_skipped 372 |
| xarray S | 50 | 50 -> 50 | 50 -> 50 | 35.76 -> 36.14 | 15.81 -> 16.25 | 40 | 24389 | passed_or_skipped 24389 |
| dask S | 50 | 50 -> 50 | 50 -> 50 | 42.34 -> 42.68 | 24.36 -> 24.82 | 38 | 38027 | passed_or_skipped 38027 |
| sqlalchemy S | 52 | 52 -> 52 | 52 -> 52 | 27.95 -> 37.8 | 2.56 -> 17.88 | 42 | 32331 | passed_or_skipped 32331 |
| pvlib F | 50 | 50 -> 50 | 50 -> 50 | 10.74 -> 10.74 | 1.02 -> 1.02 | 33 | 66 | passed_or_skipped 66 |
| pygments F | 52 | 52 -> 52 | 52 -> 52 | 18.58 -> 18.66 | 2.33 -> 2.41 | 44 | 387 | passed_or_skipped 387 |
| loguru F | 50 | 50 -> 50 | 50 -> 50 | 46.17 -> 47.81 | 36.3 -> 37.5 | 12 | 12 | passed_or_skipped 12 |
| datasette F | 52 | 52 -> 52 | 52 -> 52 | 63.2 -> 63.25 | 90.64 -> 90.64 | 37 | 209 | passed_or_skipped 209 |
| sqlglot F | 52 | 52 -> 52 | 52 -> 52 | 56.99 -> 56.99 | 71.72 -> 71.72 | 0 | 0 | - |
| pylint F | 50 | 50 -> 50 | 50 -> 50 | 45.88 -> 47.26 | 48.76 -> 48.76 | 40 | 977 | passed_or_skipped 977 |
| seaborn F | 50 | 50 -> 50 | 50 -> 50 | 36.44 -> 36.46 | 25.11 -> 25.12 | 39 | 195 | passed_or_skipped 195 |
| sympy F | 50 | 50 -> 50 | 50 -> 50 | 24.55 -> 27.23 | 4.23 -> 8.21 | 44 | 30120 | passed_or_skipped 30120 |
| sphinx F | 50 | 50 -> 50 | 50 -> 50 | 41.18 -> 41.34 | 20.59 -> 20.78 | 43 | 370 | passed_or_skipped 370 |
| xarray F | 50 | 50 -> 50 | 50 -> 50 | 39.77 -> 40.13 | 26.3 -> 26.6 | 39 | 22037 | passed_or_skipped 22037 |
| dask F | 50 | 50 -> 50 | 50 -> 50 | 43.87 -> 44.2 | 27.58 -> 27.93 | 38 | 36841 | passed_or_skipped 36841 |
| sqlalchemy F | 52 | 52 -> 52 | 52 -> 52 | 28.0 -> 37.85 | 2.75 -> 17.88 | 42 | 32294 | passed_or_skipped 32294 |

## B1b and B3 per repository (counted rows)

| Benchmark, repository | items | complete, visible | complete, original | time share mean % | time share median % | items changed | added tests | added, plain outcome |
|---|---|---|---|---|---|---|---|---|
| B1B mwaskom__seaborn | 1 | 1 -> 1 | 1 -> 1 | 10.28 -> 10.31 | 10.28 -> 10.31 | 1 | 6 | passed_or_skipped 6 |
| B1B pydata__xarray | 14 | 14 -> 14 | 14 -> 14 | 44.36 -> 44.45 | 18.66 -> 18.76 | 9 | 2799 | passed_or_skipped 2799 |
| B1B pylint-dev__pylint | 21 | 21 -> 21 | 21 -> 21 | 85.09 -> 85.41 | 99.4 -> 99.4 | 19 | 165 | passed_or_skipped 165 |
| B1B sphinx-doc__sphinx | 85 | 85 -> 85 | 85 -> 85 | 45.42 -> 45.96 | 34.09 -> 34.41 | 60 | 128 | passed_or_skipped 128 |
| B1B sympy__sympy | 25 | 25 -> 25 | 25 -> 25 | 15.12 -> 20.26 | 1.54 -> 7.51 | 24 | 12174 | passed 7, skip:call 4762, xfail 7405 |
| B3 mwaskom__seaborn | 15 | 15 -> 15 | 15 -> 15 | 17.38 -> 17.39 | 4.28 -> 4.28 | 12 | 48 | xfail 48 |
| B3 pydata__xarray | 74 | 74 -> 74 | 74 -> 74 | 44.59 -> 44.74 | 28.72 -> 28.98 | 57 | 16804 | skip:call 15071, xfail 1733 |
| B3 pylint-dev__pylint | 18 | 18 -> 18 | 17 -> 17 | 88.58 -> 88.83 | 99.5 -> 99.51 | 15 | 115 | passed 6, skip:call 109 |
| B3 pytest-dev__pytest | 3 | 3 -> 3 | 3 -> 3 | 78.08 -> 78.16 | 100.0 -> 100.0 | 1 | 91 | skip:call 81, xfail 10 |
| B3 sphinx-doc__sphinx | 84 | 68 -> 68 | 68 -> 68 | 49.72 -> 50.15 | 31.18 -> 31.82 | 52 | 107 | passed 11, skip:call 96 |
| B3 sympy__sympy | 123 | 115 -> 115 | 114 -> 114 | 39.01 -> 43.02 | 3.41 -> 10.42 | 91 | 45067 | passed 30, skip:call 17793, xfail 27244 |

## Cases the variant changes

- B1 S: made complete (visible) 3: dcfaa98e80727418b3f5ad631ecdf82507180584, 1156555fcc63a065424ee5718ea037884745943a, fdf5411c1c329c8242eef939dfc639e03f1ba42c; made complete (original) 3: dcfaa98e80727418b3f5ad631ecdf82507180584, 1156555fcc63a065424ee5718ea037884745943a, fdf5411c1c329c8242eef939dfc639e03f1ba42c; made incomplete 0; tests removed from a selection 0; added time mean 1.4186 pp, max 16.59 pp
- B1 F: made complete (visible) 0: none; made complete (original) 0: none; made incomplete 0; tests removed from a selection 0; added time mean 1.3936 pp, max 16.59 pp
- B1B counted: made complete (visible) 0: none; made complete (original) 0: none; made incomplete 0; tests removed from a selection 0; added time mean 1.2525 pp, max 8.75 pp
- B1B all items: made complete (visible) 0: none; made complete (original) 0: none; made incomplete 0; tests removed from a selection 0; added time mean 1.033 pp, max 8.75 pp
- B3 counted: made complete (visible) 0: none; made complete (original) 0: none; made incomplete 0; tests removed from a selection 0; added time mean 1.7179 pp, max 8.22 pp
- B3 all items: made complete (visible) 0: none; made complete (original) 0: none; made incomplete 0; tests removed from a selection 0; added time mean 1.5483 pp, max 8.22 pp

## Check: the default replay against Track E's stored v2.6.0 default

- B1 S: raw selection equal 608, differs 0, no stored side file 0; scored entry differs 0
- B1 F: raw selection equal 608, differs 0, no stored side file 0; scored entry differs 0
- B1B all items: raw selection equal 196, differs 0, no stored side file 0; scored entry differs 0
- B1B all items, with substituted commits: raw selection equal 288, differs 0, no stored side file 0; scored entry differs 0
- B3 all items: raw selection equal 360, differs 1, no stored side file 0; scored entry differs 1; mismatches: [["sphinx-doc__sphinx-11503::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022", false, {"selected": [35, 134], "time_share": [0.1363, 0.286], "test_s": [6.49, 13.61]}]]

## Items done

- {"b1": {"pvlib": 50, "pygments": 52, "loguru": 50, "datasette": 52, "sqlglot": 52, "pylint": 50, "seaborn": 50, "sympy": 50, "sphinx": 50, "xarray": 50, "dask": 50, "sqlalchemy": 52}, "b1b": 288, "b3": 369} of {"b1": {"pvlib": 50, "pygments": 52, "loguru": 50, "datasette": 52, "sqlglot": 52, "pylint": 50, "seaborn": 50, "sympy": 50, "sphinx": 50, "xarray": 50, "dask": 50, "sqlalchemy": 52}, "b1b": 295, "b3": 374}

