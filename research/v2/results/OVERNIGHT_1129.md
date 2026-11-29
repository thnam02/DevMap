# Overnight run 2026-11-28/29: morning summary

Written 2026-11-29 02:05Z; section 1 and 4 updated 06:00Z. Frozen src untouched; no environment changed; commits are one
file with one reason each, as thnam02. One exception to "no running job interrupted mid-pair": the Task 3 stop at 05:12Z
(below) stopped two Task 3 selection units mid-item; they write per item, so nothing partial was stored.

## 1. Stop conditions

**One hit, at 05:12Z: Task 3 reproduction mismatch. Cause found: not the tool. Task 3 lane stopped, waiting for you.**
- **What.** B1b sphinx-doc__sphinx-8719, scenario R: stored v2.3.2 selection 1113 tests, recomputed (`v232k`) 1452 = all, reason "could not compare import-time state", 1783 s.
- **Cause.** The side-slice memory guard froze every side unit 03:57:29Z-04:27:05Z (slice 21.7 GB while B1 sympy's three workers grew). This item's import-time snapshot was running and its 300 s timeout expired while frozen, so the tool took its safe fallback (select all). The side log has no line at all in that window.
- **Re-check.** The same item alone, same frozen tool, separate tag `diag-8719-v232k` (stored record kept): 1113 in the universe (n_raw 1256, 9.0 s) = the stored row. v2.5 gave 359 for it at 02:47Z, normally.
- **Effect of the stop.** pvlib v2.5 stopped at 36 of 50 pairs, the B1b v2.5 top-up at 218 of 270; pylint not started. `results/v25/volatile_rescore.md` (13f4e09) still lists this one mismatch, unexplained there.
- **Also in flight during the freeze (results look normal, not proven unaffected).** Part 1 sqlglot pair 45 (2523 s); EkstaP rerun pydata__xarray-4419 (pytest 38 min).
- **Question.** Freezing a unit while a timed step runs turns into a timeout. Should the guard pause timed work differently? Written down, not acted on.

**Earlier, not stops:**
- **Task 3 alarm at 22:48Z (not a stop).** The flagged test was B1b pydata__xarray-4911 `test_docs`, which v2.3.2 misses too, so v2.5 lost nothing that v2.3.2 selected. The watcher now stops only on a failing test that v2.3.2 selected and v2.5 did not. The lane was resumed; the cut instance had written nothing.
- **The two ValueRTS misses in B1b (pydata__xarray-4758, -4911).** They are pre-existing, in instances excluded by the inclusion rule, and now diagnosed: `results/b1b/MISS_DIAGNOSIS.md`.
- **The one pre-existing B1 miss.** pylint b0c50ba7bc, scenario F, 4 failing tests. It predates the run.

## 2. Jobs

| Job | Done / total | State | Hours left (estimate) |
|---|---|---|---|
| A. B1 seaborn (v2.3.2, map universe) | 46 / 50 pairs | running | ~0.7; then sympy (plain universe) starts by itself |
| B. B1b (six repositories; sympy paused) | 348 / 352 instances | running, last sphinx instances | ~0.5 |
| C. Part 1 mpshare: sqlglot, then loguru | 35 / 52 sqlglot; loguru 0 / 50 | running | sqlglot ~5.5; loguru after |
| D. Task 3: v2.5 re-score | B1 4 projects done; B1b v2.5 161 / 252 | running | B1b ~4.5; then pvlib, pylint ~2-3 |
| E. Task 4: rules audit | B1 5 projects done; B1b 208 / 211 | running | ~0.3; then report, pylint, seaborn |
| F. NameRTS rerun on B1b | done (exit 0, 01:48Z) | finished | - |
| F. EkstaP rerun on B1b | started 01:48Z | running | not estimated |
| G. RQ2 ablation | pvlib | waits while B1 and B1b run (gate) | after B1b ends |
| Held | sphinx, xarray, dask, sqlalchemy | not started (as asked) | - |

## 3. Part 1: mpshare (v2.5-dev 28cdcbe), as far as it got

sqlglot, 34 of 52 pairs, 0 errors (`results/v25/mpshare_eval.md`, pushed):

| Variant | Always tests (median) | Their share of suite time | Groups per pair | S: % tests / % time | F: % tests / % time | Missed failing tests |
|---|---|---|---|---|---|---|
| v2.3.2 map as stored | 4.0 | 63.7% | 0 | 12.2 / 73.8 | 15.8 / 75.9 | 0 |
| v2.5, PROVISO_OFF=mpshare | 86.0 | 16.9% | 0 | 16.8 / 71.6 | 21.5 / 75.0 | 0 |
| v2.5 default (28cdcbe) | 1.0 | 0.6% | 1 | 15.5 / 70.9 | 18.6 / 73.1 | 0 |

Failing tests lost by v2.5: **0** (no blocker). loguru not started.

## 4. Task 3: v2.5 safety re-score (selection; v2.5 against the stored v2.3.2)

| Set | Project | Items | Identical | Different | Failing tests lost |
|---|---|---|---|---|---|
| B1 | sqlglot | 104 | 104 | 0 | 0 |
| B1 | pygments | 104 | 104 | 0 | 0 |
| B1 | loguru | 100 | 100 | 0 | 0 |
| B1 | datasette | 104 | 104 | 0 | 0 |
| B1b (partial) | seaborn | 21 | 21 | 0 | 0 |
| B1b (partial) | flask | 10 | 6 | 4 (only removals) | 0 |
| B1b (partial) | xarray | 106 | 68 | 38 (only removals: the run-varying lock values) | 0 (2 misses shared with v2.3.2) |

- pvlib and pylint follow after B1b.
- Reproduction of the stored v2.3.2 selections: 0 mismatches at 02:05Z; 1 at 05:12Z (sphinx-doc__sphinx-8719, the guard freeze, see section 1; re-check reproduces the stored 1113).

## 5. Task 4: rules audit, verdict per rule (sqlglot, pygments, loguru, datasette, pvlib, B1b partial)

**Fallbacks.**
- `config`: switching it off loses 17 failing tests (loguru 9311c763bb S). Keep.
- `data`: changes 12 items, loses 0.
- `newfiles`: changes 4 items, loses 0.
- `syntax`: changes no item.
- Full-suite runs with no reason recorded: 78 items.

**Always-selected tests: share of suite time.**

| sqlglot | pygments | loguru | datasette | pvlib |
|---|---|---|---|---|
| 15.8% | 0.1% | 22.9% | 7.8% | 0.0% |

**Precision rules.**
- `hints`: no measured effect; candidate to delete.
- `docs`: keep; off costs +4.02 points of median % time over 69 items.
- `callers`: keep; off changes the missed count by 1.
- `bindings`: keep; off changes the missed count by 1.

The single missed test behind the `callers` and `bindings` verdicts is in xarray-4758/4911. MISS_DIAGNOSIS.md shows that turning either rule off brings the test back only by coincidence: the whole universe for `callers`, a shared name `where` for `bindings`.

**pydantic case:** 0, 0, 0.

## 6. B1 and B1b: projects finished

- **No project finished during the night.**
- **B1 pylint** finished as the run began (17:01Z): 50 ok, 0 skip, 0 error.

  | Tool | S: missed | S: median % time | F: missed | F: median % time |
  |---|---|---|---|---|
  | ValueRTS | 0 / 84 | 28.8 | 4 / 5 (pair b0c50ba7bc, pre-existing) | 25.0 |
  | NameRTS | 0 / 84 | 90.2 | 0 / 5 | 90.2 |
  | testmon | 0 / 84 | 39.4 | 0 / 5 | 43.6 |

- **B1 seaborn:** 46 of 50.
- **B1b:** 348 of 352; it ends within the hour.

## B1b: why sympy is paused, the 13 errors, and what resuming needs

**Why paused.** sympy had 8 instances in a row hit the base-suite time limit. The B1b run is no longer paused: it restarted at 19:17Z on the other six repositories, with the same 352 instances. Only sympy waits (77 instances left).

**The 13 errors, by message:**

| Errors | Instances | Message |
|---|---|---|
| 8 | sympy__sympy-22706, -22098, -22402, -22914, -22840, -22740, -22383, -22456 (sympy 1.10) | `TimeoutExpired(... python -m pytest ... sympy, 1800)`: the full base suite did not finish in 1800 s |
| 4 | pylint-dev__pylint-8799, -8683, -8757, -8819 (pylint 3.0) | install of the tree: `AttributeError: module 'pkgutil' has no attribute 'ImpImporter'` (an old setuptools/pkg_resources in the isolated build, not compatible with Python 3.12) |
| 1 | pytest-dev__pytest-8250 (pytest 6.3) | install of the tree: setuptools' license check fails in `_finalize_license_expression` (a new setuptools in the isolated build rejects the project's license metadata) |

**What resuming needs. Nothing was changed; each item is a decision for you.**
- **sympy:** a base-suite limit above 1800 s for sympy, a harness parameter in research/. Each instance's base run then takes over 30 minutes, which for 77 instances is about 40+ hours at the current share.
- **pylint 3.0 and pytest 6.3:** an environment change to how the tree is installed: a pinned build backend, or no build isolation with a compatible setuptools. Not made. These 5 stay errors, not misses.

## 7. Decisions taken by default, and questions waiting

**Defaults taken:**
- **Universe, B1:** seaborn had started on the map's universe before the boundary, so it stays there. The plain-run universe starts with sympy.
- **Universe, B1b:** all seven repositories had started, so all keep the map's universe until the redo.
- **B1b sympy:** paused under the three-errors default (base-suite timeout). B1b was restarted at an instance boundary on the other six repositories, with the same 352 instances (verified).
- **Task 3 order:**
  - The lane was already on B1b when pvlib and pylint were named, so it was not interrupted; they follow it.
  - pylint waits while the ablation runs pylint, because its per-pair sync installs into the pylint venv.
- **Task 3 false alarm at 22:48Z:** the watcher was narrowed to the actual stop condition and the lane resumed.
- **NameRTS write-rows into the B1b rows:** deferred, because it needs a B1b pause.
- **Task 4 seaborn:** runs only after B1 finishes seaborn.
- **Priority diagnosis (your 01:2xZ message):**
  - Its runs went in the side slice at a higher CPU weight than the other side units. Nothing was frozen.
  - Its offline selections ignored the harness's load wait (RESCORE_MAX_LOAD=100, those 2 instances only).

**Questions waiting for you:**
- **B1b universe:** switch B1b to the plain-run universe at version-group boundaries, given that every repository had already started?
- **sympy in B1b:** raise the base-suite limit for it, or leave it paused? The same limit may hit B1 sympy, which starts after seaborn. If three of its pairs time out in a row, the default pauses that project and B1 moves on.
- **pylint 3.0 and pytest 6.3 installs:** allow the environment change, or keep them as errors?
- **Test-name rule:** should it follow a test file's imports of other test modules? (MISS_DIAGNOSIS, 4758.)
- **Docstrings:** should docstrings built at import from a changed value be compared? (MISS_DIAGNOSIS, 4911.)
- **RULES_AUDIT verdicts:** should the "keep" verdicts for `callers` and `bindings` say that their one missed test comes back only by coincidence?

## 8. After your 06:00Z instructions

- **Guard changed.** Above 21 GB the side lanes now pause between items (`overnight/side.pause`; each lane waits at
  `research/v2/sidegate.py` before its next item and the current item finishes); they resume below 19 GB. A freeze
  happens only above 23 GB, as a last resort; every item in flight is then written to `overnight/frozen_items.jsonl` as
  "frozen during run" and rerun. Tested at 06:13-06:19Z: lanes paused, no freeze. The two lanes started before the
  change (Part 1 sqlglot, EkstaP rerun) have no gate until they finish.
- **The old guard froze side units 19 times on 2026-11-29 (8390 s in all), not once.** Items whose own timed run
  contained a freeze of 300 s or more (the snapshot timeout) are rerun, each old record kept as superseded
  (`overnight/superseded.jsonl`): Task 3 sphinx-8719 (done: 1113 = stored), pvlib v2.5 47b8df2ad5, 3b352617b6,
  5be6b7f7a0, B1b v2.5 pylint-5613, sphinx-10207; Task 4 seaborn 4888797c7a, d00a27df75, 877ca7c0d5, 03d703b80f and
  B1b sphinx-9828; Part 1 sqlglot pairs 35, 45, 46, 47, 49; EkstaP pydata__xarray-4419, 4423, 4442, 4493.
  26 more items had only shorter freezes (under 300 s) inside their run; they are listed in
  `overnight/frozen_items_past.jsonl` and not rerun.
  The freezes were caused by a guard that counted page cache, not by memory pressure (section 9).
- **Task 3 resumed:** pvlib v2.5, then pylint, then the B1b v2.5 top-up, then the frozen Task 4 items.
  `volatile_rescore.md` now lists superseded records with the reason.
- **Two diagnoses:** `results/b1/MISS_DIAGNOSIS_B1.md` (pylint b0c50ba7bc F is a harness scoring defect: a whole-file
  selection cut away by `set(sel) & universe`; the only ValueRTS misses in B1/B1b are that row and xarray-4758/-4911)
  and `results/v25/MPSHARE_COMPLETENESS.md` (15 of the 16 functions are import-time code; `optimizer/__init__.py:50`
  `__getattr__` is not, and is covered for test_optimize by the session fixture record).

## 9. 07:15Z: restart cancelled; the guard now measures MemAvailable

- **The old guard measured the wrong thing.** It compared app.slice `memory.current` with 21 GB; that counts reclaimable
  page cache. At 07:14Z it read 21958 MB while MemAvailable was 11090 MB (slice minus file cache: 13188 MB).
- **None of the 19 freezes today happened under real pressure.** From the per-minute load log (`free` "used" =
  MemTotal - MemAvailable on procps-ng 4.0.4), MemAvailable during the freeze windows never fell below 7433 MB; the
  lowest of the day was 7433 MB at 04:26:17Z, inside the 03:57Z freeze. Most freezes had 13-16 GB available.
- **New guard (MemAvailable):** side lanes pause below 4 GB available and resume above 6 GB; freeze only below 2 GB,
  items in flight marked "frozen during run" as before. Under these thresholds none of today's pauses or freezes would
  have happened.
- **The WSL restart is cancelled.** B1 sympy goes on with its next pairs; the side queue (gaps_eval 1-2 first), the
  EkstaP rerun and the RQ2 ablation are running again. `.wslconfig` keeps memory=28GB for the next restart; the helper
  `C:\Users\Admin\proviso-restart\restart_wsl.ps1` is kept, not run.
- **RQ2 ablation gate (07:31Z).** Its gate only waited for B1 to end (about 30 h with sympy). It existed to leave B1 the
  CPU: `b1_ablate_rows.py` runs "only while another job has yielded the CPU", and `post_runner.sh` ablates only projects
  B1 has moved past, so B1 never writes those rows, and each project has its own venv (sympy is ablated last). Nothing
  else is shared, so the gate is now the side lanes' rule: the ablation runs in the side slice (2 CPUs in all, nice 19,
  6 GiB), while the guard has not paused side lanes (MemAvailable above 6 GB) and load1 is under 10
  (`post_runner2.sh`). Its unit keeps the name `ablation`, so the pylint steps of Task 3 and gaps_eval still wait for it
  (its pylint sync writes the pylint venv).
