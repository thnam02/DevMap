# Shared-state prototype: summary (PLAN.md 12, 12a)

**Verdict: not adopted.** Exploratory, development and agent cases only. After the smoke test no variant met the 12a rule
(complete on each smoke case AND less test time than order in file). By that rule the 40 cases were not run.

Prototype b97bbacf (branch redesign/state-deps, never merged). Rows: rows.jsonl (smoke). Diagnostic and variants:
variants.json (statedeps_variants.py 856fb718, statedeps_static.py 245a0e9f). Overhead profile: profile.json
(statedeps_profile.py 976cdb88, sdprof.py b0cb535a). All runs on the PC side slice. None of these times is for any timing table.

## Smoke cases

| # | case | recorded |
|---|---|---|
| 1 | B3 sphinx-doc__sphinx-10435 (mini gpt-5-nano), 81 failing tests | yes |
| 2 | B3 sphinx-doc__sphinx-9591 (mini o3), 24 failing tests | yes |
| 3 | B3 sympy__sympy-23950 (lingma 7b) | **no**: OOM kill at the side slice's 2G limit at 02:39Z, during the *first* run (the normal recorder alone, before the plugin ran). No row, not scored |

Selection = v2.6.0 default + the variant's added tests. "Complete" uses missed_visible; the original scoring gave the
same result in every cell below. Share is the share of test time. The touched scope is shown; the all scope gives the
same completeness and shares within 0.03.

| variant | case 1: selected / share / complete | case 2: selected / share / complete | qualifies |
|---|---|---|---|
| v2.6.0 default | 350 / 81.7% / no (27 missed) | 89 / 32.6% / no (1 missed) | - |
| order in file (v2.6.0 "default,F2") | 1,017 / 84.2% / yes | 802 / 62.6% / yes | (reference) |
| closure (section 12) | 1,445 / 95.5% / yes | 1,374 / 95.5% / yes | no: more time than order |
| V1 one hop | 1,435 / 95.5% / yes | 1,334 / 95.4% / yes | no: more time than order |
| V2 static seed cells | 1,394 / 92.6% / yes | 89 / 32.6% / **no** | no |
| V3 = V2, one hop | 1,073 / 85.5% / yes | 89 / 32.6% / **no** | no |
| V4 = V2 without temp/build files | 350 / 81.7% / **no** | 89 / 32.6% / **no** | no |

(V2 in the all scope, case 1: 1,413 / 95.4% / yes.)

## Diagnostic (touched; all scope the same unless noted)

**Seeds and the cells they write.**

| | case 1 | case 2 |
|---|---|---|
| seed tests | 337 | 83 |
| cells written by seeds | 5,498 | 1,771 |
| `file:` | 5,471 | 1,751 |
| `g:` | 13 (all scope: 7) | 10 (all scope: 7) |
| `c:` | 11 | 7 |
| `cache:` | 3 | 3 |

All `file:` cells are under /tmp/pytest-of-* (the tests' temporary build directories).

**Hub cells.** The ten most-read cells are the same in both cases:

| cell | reader tests (case 1 / case 2) |
|---|---|
| g:sphinx.locale:translators | 1,394 / 1,346 |
| c:sphinx.pycode:ModuleAnalyzer.cache | 1,375 / 1,327 |
| c:sphinx.testing.fixtures:SharedResult.cache | 1,375 / 1,327 |
| c:sphinx.config:Config.config_values | 1,357 / 1,310 |
| g:sphinx.config:logger | 1,356 / 1,309 |
| g:sphinx.util.console:codes | 1,338 / 1,291 |
| c:sphinx.domains.{c,cpp,javascript,math}:*Domain.roles | 1,333 / 1,286 each |

Each of these alone brings in 980 to 1,240 of the closure's added tests. Any seed that writes one of them selects about
three quarters of the suite. This is why the closure and V1 come out at 95%.

**Chains.**
- Every failing test that is not a seed is reached in **one hop**: case 1 54 seeds + 27 at 1 hop, case 2 23 + 1. All of
  these are exactly the tests the default missed.
- No failing test needs two hops or is unreached. V1 therefore loses nothing against the closure, and it saves little
  for the same reason: one hop already reaches the hubs.
- Each missed test reads 9-15 of the seeds' written cells. In case 1, seven cells are read by all 27:
  - SharedResult.cache (sphinx's shared build results between tests);
  - the five domains' `roles` tables;
  - `sphinx.roles.specific_docroles`.
  Case 2 has the same cells plus the intl build files.
- So the links that matter go through hub cells. A rule that keeps those links cannot also drop the hubs.

**Why V2/V4 fail.**
- The changed functions are writer/domain code. They write none of the hub cells. Statically:
  - case 1: 80 functions, 1 global and 31 attribute names, file writes;
  - case 2: 74 functions, 6 globals and 5 attribute names, no file writes.
- The hubs are written by sphinx's set-up code (app creation, `add_role`, SharedResult) run inside the seed tests.
- Case 1's V2 kept only `file:` cells (because of file writes), and V4 removes those as temporary. Case 2's V2 kept
  nothing.
- The dependency the missed tests have is therefore not on state the changed code writes. It is on a shared build
  result (SharedResult / environment.pickle) produced while the changed code ran.

## Overhead (D)

Plugin in touched mode against the recorder alone, smoke runs: +31% (case 1, 22.5 s on 73.3 s), +33% (case 2, 22.2 s
on 68.2 s). The limit is 25%. Profile of case 2, touched (profile.json; times measured inside the plugin; the timing
wrappers and the counting audit hook make that run's own total slower, so its total is not used):

| part | time | calls |
|---|---|---|
| scan, of which: | 15.0 s | 1,696 |
| - module fingerprints (`_module_cells`) | 12.8 s | 112,186 (66 modules per test, ~114 µs each) |
| - walk of sys.modules (`_package_modules`) | 2.1 s | 3,391 |
| - lru_cache checks | 0.2 s | |
| PY_START callback (in Python, incl. byte-code analysis) | 5.7 s | 3.0 M (1,770 per test) |
| - byte-code analysis (`_classify`) | 3.0 s | 29,840 code objects |
| audit hook (estimate) | ≥ 1.9 s | 45 M events while tests ran: builtins.id 24 M, sys._getframe 17 M, open 40 k |
| final JSON | 0.2 s | |

**Is 25% within reach?**
- On sphinx, yes, without changing what is recorded. 25% of 68.2 s is 17 s, so about 5-6 s of the 22.2 s must go:
  1. Cache the package-module list (recompute only when sys.modules grows): about 2 s.
  2. Replace the audit hook with wrappers of `open`/`io.open`/`os.open`: about 2-4 s. Only `open` events are used,
     but every `id()` and `sys._getframe()` call in the process pays a Python-level hook call (45 M of them).
  3. Take each test's functions from the normal recorder (covplugin already records them), instead of a second
     PY_START tool re-armed per test: about 3 s of the 5.7 s plus the C-side dispatch.
  - Together that is about 7-9 s: about +18-20% on case 2. This is an estimate; it is not measured.
- Going further means fingerprinting less: only cells the test's own byte-code can store to, the V2 idea at record
  time. That would cut most of the 12.8 s but miss in-place changes made through aliases.
- On sympy the question is open: the smoke case never got past the recorder alone at 2G.
- Moot for now: no selection variant qualified.

## Faults and observations
- Case 3: OOM at 2G in the normal recorder's run (not the plugin's). Running it needs a higher memory limit (user's go).
- The first profiling run (profile.run1-noprofile.json) wrote no profile: the harness builds its own test
  environment, so SDPROF_OUT did not reach the test process. Fixed (sdprof writes beside the record) and rerun.
- In that first run, 4 linkcheck tests (`test_too_many_requests_*`, network retry and timeout tests) failed alone but
  passed with the plugin. In the rerun both runs had 27 failed. These tests are timing-dependent. In the smoke runs the
  base outcomes equalled the stored ones in every run.
