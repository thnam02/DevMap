# ValueRTS-only redo: self-test with v2.3.2 (sqlglot, 2 pairs)

`research/v2/valuerts_only.py`, run from the frozen v2.3.2 checkout on two finished sqlglot pairs (7f1cf60c88, with one
confirmed failure in S; b7e515399a, none), scenarios S and F (4 pair-scenarios). Per pair: a new map recorded at the
parent (2 cores, side slice: 545 s against the row's 75 s), a fresh import-time snapshot, ValueRTS's selection; the
reference sets (ref exec / func), SafeR columns and the traditional variant recomputed from the new map; every other
tool's selection step rerun from the pair's saved data (testmon database, NameRTS and EkstaP caches, copied first;
TDAD re-indexed at the parent), no test run. A tool's SafeR columns are replaced only if its rerun selection reproduces
the stored selected count, files and missed tests; its stored numbers are never overwritten. New rows:
`results/b1/sqlglot/valuerts-v2.3.2/rows.jsonl` (the first design, with references copied from the row, in
`valuerts-v2.3.2-design1/`).

## Result

| Part | Pair-scenarios | Result |
|---|---|---|
| ValueRTS (recording, snapshot, selection) | 4 | identical to the stored row |
| traditional (from the new map) | 4 | identical |
| reference sets ref / ref_files (from the new map) | 4 | identical; no universe test missing from the new map |
| rest of the row (outcomes, failures, universe, ...) | 4 | identical |

| Tool | Re-scored | Not re-scored | Note |
|---|---|---|---|
| run_all | 4 | 0 | identical |
| NameRTS | 4 | 0 | identical (SafeR included) |
| EkstaP | 4 | 0 | identical (SafeR included) |
| TDAD | 4 | 0 | count, files and missed tests reproduced; membership not verifiable (see below) |
| testmon | 0 | 4 | reproduction mismatch: selected 1240 -> 1321, 0 -> 1320, 99 -> 1320 (files 47 -> 55, 0 -> 55, 1 -> 55) |

**testmon**: its database records the environment it was recorded in (the package list). The shared venv sqlglot runs in
now also has httpx 0.29 and httpcore 1.0 (installed later for datasette's re-run), so testmon sees a new environment and
selects almost the whole suite. sqlglot's saved testmon data (and probably pygments', recorded in the same venv before
that change) cannot be reproduced in the current environment; testmon stays "not re-scored" there. The venv is not
changed (running jobs use it).

**TDAD**: re-scored where the re-indexed selection matches the stored selected count, files and missed tests; the row
then says that membership could not be verified test by test (the old row kept counts only); where any of the three
differs, TDAD stays "not re-scored" for that pair. In this self-test the three matched in all 4 pair-scenarios, but with
identical reference sets the re-scored SafeR column differs on 7f1cf60c88 (skipped_func 50 -> 52 in S, 42 -> 44 in F):
the re-indexed selection holds other tests.

## Is TDAD's re-indexing deterministic? No.

`research/v2/tdad_determinism.py sqlglot 5`: the same parent indexed twice from scratch (same tree, .tdad removed in
between), TDAD's full selection (node-id bases, cap 50, as the benchmark calls it) compared for the changed source files
of S and F.

| Pair | S: identical | F: identical |
|---|---|---|
| 7f1cf60c88 | no (10+ tests differ) | yes |
| f2b81bfb2d | yes | yes |
| 022bb41fc5 | yes | yes |
| aa64321744 | no (2 differ) | no (10+ differ) |
| b7e515399a | no (10+ differ) | no (10+ differ) |

5 of 10 pair-scenarios give identical selections. Every selection has exactly 50 tests (the cap): where more
candidates than fit tie at the cut, the two indexings keep different ones (e.g. b7e515399a S: TestClickhouse tests in
one, TestBigQuery tests in the other). So a matching count (always 50 at the cap), files and missed tests does not mean
the same tests; TDAD's re-scored SafeR columns carry that uncertainty, and the stored TDAD numbers themselves came from
one such indexing. ("10+": the comparison kept the first 10 differing tests of each side.)

## Full selections from now on

Every new B1 and B1b row stores each tool's full selection (as the tool returned it, before the cut to the universe:
test ids for ValueRTS, traditional and testmon; test files for NameRTS and EkstaP; TDAD's node-id bases) in a side file
per pair and scenario, `<pair work dir>/<S|F|R>_selections.json`, referenced from the row (`selections`: file, sha256,
tools). B1 from seaborn on (pylint finishes on the code it started with); B1b since its restart at an instance boundary
(2026-11-28 16:32Z); the EkstaP re-run and the ValueRTS-only redo as well.

## Fix (2026-12-02): B1b's test folder at older commits

The B1b redo stopped on its first instance, `mwaskom__seaborn-2389` ("coverage map recorded no tests ... (missing test
dependency?)"). Cause: seaborn's tests moved over its history (`seaborn/tests`, later `tests`); the original B1b run
(`b1b.run_instance`) switches to `<package>/tests` when no configured target exists at the commit, and the redo did not.
Not the environment, the per-lane temp folder or the instance: in the redo's tree, environment and temp folder, `tests`
collects nothing ("file or directory not found") and `seaborn/tests` collects 1,004 tests. 4 of the 21 seaborn instances
need the switch; every instance of the other repositories was recorded inside its configured folders.

The redo (`valuerts_only._b1b_targets`) now makes the same switch as `b1b.run_instance`. Self-test
(`valuerts_only.py selftest-b1b-layout`, side slice, the redo's own rows untouched):

| Instance | Fixed commit = the map's | Targets configured -> used | Tests recorded | Under `seaborn/tests/` | Same test ids as the original B1b map |
|---|---|---|---|---|---|
| mwaskom__seaborn-2389 | yes | `tests` -> `seaborn/tests` | 994 | 994 | 994 of 994 |
