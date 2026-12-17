## Part 2 run plan (fixed 2026-12-17, before any part 2 run)

(user, 2026-12-17) Audit part 2, the run plan, fixed before any part 2 run.

Rules (user, 2026-12-17):
  - one pass: the baseline tools (traditional, testmon, NameRTS, EkstaP, TDAD, run-all) run once per case; ValueRTS runs
    as v2.5.1 and as v2.6.0 in the same pass (each its own recording and selection, on the same checkout and runs);
  - sympy: for each benchmark that has sympy cases, the first 3 sympy cases in sample order (results/audit/sample.json)
    are kept and the rest dropped (reason: sympy cases take most of the run time); every non-sympy case stays;
  - an entry from a later re-run whose selection is not stored (the 133 of part 3) is checked only if a kept case covers
    it; the plan lists which;
  - every rerun stores its selections (the harness's selection side file, one per scenario and tool version);
  - it runs only after Track E and Track F, and nothing here goes ahead of the fix-round queues.

Kept cases: B1 20, B1-H 20, B1b 21, B3 15.

### Dropped cases

| Benchmark | Case | Reason |
|---|---|---|
| B3 | sympy__sympy-22080::verified/20251110_frogboss-32b | dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for each benchmark; sympy cases take most of the run time |
| B3 | sympy__sympy-23191::lite/20240908_infant_gpt4o | dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for each benchmark; sympy cases take most of the run time |
| B3 | sympy__sympy-21930::verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct | dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for each benchmark; sympy cases take most of the run time |
| B3 | sympy__sympy-21432::test/20240728_sweagent_gpt4o | dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for each benchmark; sympy cases take most of the run time |
| B3 | sympy__sympy-24661::verified/20250726_mini-v1.0.0_gemini-2.0-flash | dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for each benchmark; sympy cases take most of the run time |

### Re-run entries with no stored selection that a kept case covers (7 of 133)

This fresh run is the only check these entries get; the others of the 133 are not checked.

| Benchmark | Case | Sc. | Tool | Why |
|---|---|---|---|---|
| B1 | sphinx/8923f086769e24e0ed13cf0c23a0c5083a1824ea | S | tdad | entry from a later re-run whose selection is not stored (rescore_status: rerun static 2026-12-08 (tdad_disk_rerun.py)) |
| B1 | sphinx/8923f086769e24e0ed13cf0c23a0c5083a1824ea | F | tdad | entry from a later re-run whose selection is not stored (rescore_status: rerun static 2026-12-08 (tdad_disk_rerun.py)) |
| B1b | pylint-dev__pylint-4492 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) |
| B1b | sphinx-doc__sphinx-8599 | R | ekstap | entry from a later re-run whose selection is not stored (ekstap re-run: a: failing-to-collect test files left ou) |
| B1b | sphinx-doc__sphinx-8707 | R | ekstap | entry from a later re-run whose selection is not stored (ekstap re-run: a: failing-to-collect test files left ou) |
| B1b | sphinx-doc__sphinx-8658 | R | ekstap | entry from a later re-run whose selection is not stored (ekstap re-run: a: failing-to-collect test files left ou) |
| B1b v2.5.1 redo | pylint-dev__pylint-4492 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) |

### Time estimate

| Benchmark | Cases | Baseline h | ValueRTS v2.6.0 extra h | Serial h | of which sympy h |
|---|---|---|---|---|---|
| B1 | 20 | 17.4 | 2.0 | 19.4 | 9.6 |
| B1-H | 20 | 7.3 | 0.7 | 8.0 | 0.0 |
| B1b | 21 | 16.6 | 2.1 | 18.7 | 14.0 |
| B3 | 15 | 12.9 | 2.8 | 15.6 | 12.4 |
| Total | 76 |  |  | 61.8 |  |

Wall clock, longest case first onto 3 workers: about 20.6 h; longest case 5.1 h.

## Follow-up 1: every number that changed in the four regenerated reports

Before: the kept copy (`<report>.<date>.md`). After: the regenerated report. Cause: **stale**, the rows changed after the report was written (the old generator on today's rows gives the after value); **fix**, the generator fix (audit A1 to A4; the old generator on today's rows gives the before value); **both**. Cells whose numbers are equal and differ only in format ("0" and "0.0") are left out and counted.

### results/b1/report.md (old copy report.2026-12-15.md)

26 numbers changed; 2 format-only cells left out.

| Section | Row | Column | Before | After | Cause |
|---|---|---|---|---|---|
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | Pairs | 37 (+15 tool did not run) | 52 | stale |
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | Breaking pairs with a missed failure | 0/4 | 0/5 | stale |
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | Failing tests missed | 0/16 | 0/19 | stale |
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | SafeR (func, files) | 36/37 | 50/52 | stale |
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | Mean TestR | 8.0 | 7.4 | stale |
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | End-to-end % (median / mean, pairs > 100%) | 100.3 / 92.3*, 34 > 100% | 100.3 / 94.2*, 48 > 100% | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Pairs | 37 (+15 tool did not run) | 51 (+1 tool did not run) | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Breaking pairs with a missed failure | 1/4 | 1/5 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Failing tests missed | 13/16 | 13/19 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | SafeR (func, files) | 16/37 | 22/51 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Skipped exec tests (median) | 10204 | 9896 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Median % tests | 6.5 | 6.4 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Median % time | 0.4 | 0.7 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Mean TestR | 78.9 | 78.4 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | End-to-end % (median / mean, pairs > 100%) | 2.7 / 35.3*, 5 > 100% | 3.3 / 37.4*, 5 > 100% | stale |
| sqlalchemy / Scenario F (full commit) | ekstap (provisional) | Pairs | 37 (+15 tool did not run) | 52 | stale |
| sqlalchemy / Scenario F (full commit) | ekstap (provisional) | SafeR (func, files) | 36/37 | 50/52 | stale |
| sqlalchemy / Scenario F (full commit) | ekstap (provisional) | Mean TestR | 8.0 | 7.4 | stale |
| sqlalchemy / Scenario F (full commit) | ekstap (provisional) | End-to-end % (median / mean, pairs > 100%) | 100.3 / 92.3*, 34 > 100% | 100.4 / 94.2*, 48 > 100% | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | Pairs | 37 (+15 tool did not run) | 51 (+1 tool did not run) | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | SafeR (func, files) | 16/37 | 23/51 | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | Skipped exec tests (median) | 10204 | 9896 | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | Median % tests | 6.5 | 6.4 | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | Mean TestR | 77.9 | 77.6 | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | End-to-end % (median / mean, pairs > 100%) | 3.2 / 35.8*, 5 > 100% | 4.0 / 37.7*, 5 > 100% | stale |
| sqlalchemy / Overhead (seconds, median over ok pairs) | 1256.1 | NameRTS init | 1439.5 | 1308.8 | stale |

### results/b1/VALUERTS_V25.md (old copy VALUERTS_V25.2026-12-16.md)

63 numbers changed; 0 format-only cells left out.

| Section | Row | Column | Before | After | Cause |
|---|---|---|---|---|---|
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Pairs with a miss / tests missed | 2 / 16 | 1 / 13 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Same, order-dependent tests excluded | 2 / 16 | 1 / 13 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Visible rule | 2 / 16 | 1 / 13 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Visible, order-dependent excluded | 2 / 16 | 1 / 13 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Median % tests | 2.7 | 6.4 | both |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Median % time | 0.2 | 0.7 | both |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Full suite | 3 of 52 | 3 of 51 | fix |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | End-to-end % | 2.7 / 35.3*, 5 > 100% | 3.3 / 37.4*, 5 > 100% | stale |
| B1 sqlalchemy (run in full on v2.5.1) | S / EkstaP | End-to-end % | 100.3 / 92.3*, 34 > 100% | 100.3 / 94.2*, 48 > 100% | stale |
| B1 sqlalchemy (run in full on v2.5.1) | F / NameRTS | Median % tests | 3.9 | 6.4 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | F / NameRTS | Median % time | 0.5 | 1.7 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | F / NameRTS | Full suite | 3 of 52 | 3 of 51 | fix |
| B1 sqlalchemy (run in full on v2.5.1) | F / NameRTS | End-to-end % | 3.2 / 35.8*, 5 > 100% | 4.0 / 37.7*, 5 > 100% | stale |
| B1 sqlalchemy (run in full on v2.5.1) | F / EkstaP | End-to-end % | 100.3 / 92.3*, 34 > 100% | 100.4 / 94.2*, 48 > 100% | stale |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Pairs with a miss / tests missed | 2 / 2 | 0 / 0 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Same, order-dependent tests excluded | 2 / 2 | 0 / 0 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Visible rule | 2 / 2 | 0 / 0 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Visible, order-dependent excluded | 2 / 2 | 0 / 0 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Median % tests | 16.0 | 34.1 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Median % time | 56.1 | 80.7 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Full suite | 42 of 270 | 18 of 159 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | End-to-end % | 57.2 / 55.5*, 64 > 100% | 81.1 / 61.8*, 45 > 100% | fix |
| B1b (all repositories) | R / v2.5.1 (plain-run universe) | Median % tests | 9.6 | 9.8 | fix |
| B1b (all repositories) | R / v2.5.1 (plain-run universe) | Median % time | 33.5 | 34.1 | fix |
| B1b (all repositories) | R / v2.5.1 (plain-run universe) | Full suite | 52 of 270 | 27 of 159 | fix |
| B1b (all repositories) | R / v2.5.1 (plain-run universe) | End-to-end % | 36.0 / 52.7*, 61 > 100% | 37.1 / 50.2*, 30 > 100% | fix |
| B1b (all repositories) | R / ValueRTS traditional mode (from the new map) | Median % tests | 100.0 | 76.1 | fix |
| B1b (all repositories) | R / ValueRTS traditional mode (from the new map) | Median % time | 100.0 | 95.9 | fix |
| B1b (all repositories) | R / ValueRTS traditional mode (from the new map) | Full suite | 140 of 270 | 78 of 159 | fix |
| B1b (all repositories) | R / ValueRTS traditional mode (from the new map) | Re-scored | 270 of 270 | 159 of 159 | fix |
| B1b (all repositories) | R / ValueRTS traditional mode (from the new map) | End-to-end % | 100.0 / 64.0*†, 0 > 100% | 95.9 / 63.2*†, 0 > 100% | fix |
| B1b (all repositories) | R / testmon | Pairs with a miss / tests missed | 18 / 27 | 8 / 11 | fix |
| B1b (all repositories) | R / testmon | Same, order-dependent tests excluded | 18 / 27 | 8 / 11 | fix |
| B1b (all repositories) | R / testmon | Visible rule | 4 / 5 | 2 / 2 | fix |
| B1b (all repositories) | R / testmon | Visible, order-dependent excluded | 4 / 5 | 2 / 2 | fix |
| B1b (all repositories) | R / testmon | Median % tests | 25.1 | 27.7 | fix |
| B1b (all repositories) | R / testmon | Median % time | 41.3 | 43.7 | fix |
| B1b (all repositories) | R / testmon | Full suite | 0 of 268 | 0 of 158 | fix |
| B1b (all repositories) | R / testmon | Re-scored | 138 of 270 | 99 of 159 | fix |
| B1b (all repositories) | R / testmon | End-to-end % | 61.2 / 70.6*, 75 > 100% | 50.1 / 56.7*, 37 > 100% | fix |
| B1b (all repositories) | R / NameRTS | Pairs with a miss / tests missed | 45 / 1130 | 7 / 13 | fix |
| B1b (all repositories) | R / NameRTS | Same, order-dependent tests excluded | 45 / 1130 | 7 / 13 | fix |
| B1b (all repositories) | R / NameRTS | Visible rule | 45 / 1130 | 7 / 13 | fix |
| B1b (all repositories) | R / NameRTS | Visible, order-dependent excluded | 45 / 1130 | 7 / 13 | fix |
| B1b (all repositories) | R / NameRTS | Median % tests | 30.6 | 47.9 | fix |
| B1b (all repositories) | R / NameRTS | Median % time | 38.1 | 48.7 | fix |
| B1b (all repositories) | R / NameRTS | Full suite | 6 of 263 | 0 of 118 | fix |
| B1b (all repositories) | R / NameRTS | Re-scored | 0 of 270 | 0 of 159 | fix |
| B1b (all repositories) | R / NameRTS | End-to-end % | 70.3 / 86.2, 15 > 100% | 70.3 / 58.7, 5 > 100% | fix |
| B1b (all repositories) | R / EkstaP | Median % tests | 100.0 | 99.9 | fix |
| B1b (all repositories) | R / EkstaP | Full suite | 136 of 270 | 55 of 159 | fix |
| B1b (all repositories) | R / EkstaP | Re-scored | 0 of 270 | 0 of 159 | fix |
| B1b (all repositories) | R / EkstaP | End-to-end % | 102.0 / 122.6*, 72 > 100% | 102.0 / 98.9*, 61 > 100% | fix |
| B1b (all repositories) | R / TDAD | Pairs with a miss / tests missed | 181 / 1847 | 100 / 274 | fix |
| B1b (all repositories) | R / TDAD | Same, order-dependent tests excluded | 181 / 1847 | 100 / 274 | fix |
| B1b (all repositories) | R / TDAD | Visible rule | 181 / 1847 | 100 / 274 | fix |
| B1b (all repositories) | R / TDAD | Visible, order-dependent excluded | 181 / 1847 | 100 / 274 | fix |
| B1b (all repositories) | R / TDAD | Median % time | 2.0 | 2.2 | fix |
| B1b (all repositories) | R / TDAD | Full suite | 0 of 270 | 0 of 159 | fix |
| B1b (all repositories) | R / TDAD | Re-scored | 210 of 270 | 118 of 159 | fix |
| B1b (all repositories) | R / TDAD | End-to-end % | 4.8 / 6.7*, 0 > 100% | 3.3 / 5.7*, 0 > 100% | fix |
| B1b (all repositories) | R / run all | Full suite | 270 of 270 | 159 of 159 | fix |
| B1b (all repositories) | R / run all | Re-scored | 270 of 270 | 159 of 159 | fix |

Rows only in the new report (7), by section:

- B1b (run in full on v2.5.1) (stale): R | v2.5.1 (its own run) [0 / 0, 0 / 0, 0 / 0, 0 / 0, 0.8, 1.0, 0 of 12, 1.4 / 11.2, 0 > 100%]; R | ValueRTS traditional mode (from the new map) [0 / 0, 0 / 0, 0 / 0, 0 / 0, 0.9, 1.3, 2 of 12, 12 of 12, 1.3 / 32.5†, 0 > 100%]; R | testmon [0 / 0, 0 / 0, 0 / 0, 0 / 0, 0.8, 0.1, 0 of 11, 12 of 12, 2.4 / 13.8, 0 > 100%]; R | NameRTS [0 / 0, 0 / 0, 0 / 0, 0 / 0, 9.0, 3.0, 1 of 11, 12 of 12, 8.3 / 31.9, 1 > 100%]; R | EkstaP [0 / 0, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0, 8 of 11, 12 of 12, 100.5 / 67.4, 6 > 100%]; R | TDAD [-, -, -, -, -, -, -, 12 of 12, -]; R | run all [0 / 0, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0, 12 of 12, 12 of 12, 100.0 / 100.0, 0 > 100%]

Text lines changed (the "Written" line left out):

- before, B1b (all repositories): 270 rows on v2.5.1 (of 270 stored): 270 on a map recorded with v2.5.1.
- after, (top): **Not-run entries** (from 2026-12-17, audit A1): a tool whose own run did not run (`did_not_run` on its entry: NameRTS's run interrupted at collection) is left out of that tool's numbers, never counted as a miss, as in every other report; this file counted those entries before.
- after, B1b: ## B1b: which instances are counted
- after, B1b: **Counted: the instances the inclusion rule keeps** (b1b.py `inclusion`: at most 10% of tests failing at base and a universe of at least 5 s; the same rule and the same set as results/b1b/report.md). Of 364 B1b rows (status ok or not), 171 are included. The ValueRTS-only redo: 159 counted of 270 redo rows; run in full on v2.5.1: 12 counted of 12. Not counted though they ran: excluded by the rule, 
- after, B1b: **Disk freeze 2026-12-16** (results/disk_freeze_20261216.json): sympy__sympy-20428, sympy__sympy-23117, sympy__sympy-24152 ran through the freeze; a tool of each hit its time limit inside it, so each is run again after B1b ends, both rows kept. Their selections are counted as stored; their timings are in no time figure (median % time, end-to-end).
- after, B1b (all repositories): 159 rows on v2.5.1 (of 159 stored): 159 on a map recorded with v2.5.1.
- after, B1b (run in full on v2.5.1): ## B1b (run in full on v2.5.1)
- after, B1b (run in full on v2.5.1): 12 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.
- after, B1b (run in full on v2.5.1): **Failing tests missed by ValueRTS v2.5.1: 0**
- after, B1b (run in full on v2.5.1): Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

### results/b1b/report.md (old copy report.2026-12-09.md)

2 numbers changed; 0 format-only cells left out.

| Section | Row | Column | Before | After | Cause |
|---|---|---|---|---|---|
| Inclusion rule per environment | **all** /  | Ran | **271** | **283** | stale |
| Inclusion rule per environment | **all** /  | Included | **160** | **172** | stale |

Rows only in the new report (18), by section:

- sympy__sympy (stale): ekstap (provisional) [11 / 12, 0/11, 0/16, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0]; namerts (provisional) [11 / 12, 0/11, 0/15, 0 / 0, 0 / 0, 0 / 0, 9.0, 3.0]; proviso [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 0.8, 1.0]; run_all [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0]; tdad [0 / 12, 0/0, 0/0, 0 / 0, 0 / 0, 0 / 0, n/a, n/a]; testmon [11 / 12, 0/11, 0/16, 0 / 0, 0 / 0, 0 / 0, 0.8, 0.1]; traditional [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 0.9, 1.3]; ekstap (provisional) [11 / 12, 0/11, 0/16, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0]; namerts (provisional) [11 / 12, 0/11, 0/15, 0 / 0, 0 / 0, 0 / 0, 9.0, 3.0]; proviso [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 0.8, 1.0]; run_all [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0]; tdad [0 / 12, 0/0, 0/0, 0 / 0, 0 / 0, 0 / 0, n/a, n/a]; testmon [11 / 12, 0/11, 0/16, 0 / 0, 0 / 0, 0 / 0, 0.8, 0.1]; traditional [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 0.9, 1.3]
- Inclusion rule per environment (stale): sympy__sympy [1.10, 2, 2, 0, 0, 0, 0, 0, 0, 0.1% / 0.1% / 0.1%, 0]; sympy__sympy [1.11, 4, 4, 0, 0, 0, 0, 0, 0, 0.1% / 0.1% / 0.1%, 0]; sympy__sympy [1.12, 4, 4, 0, 0, 0, 0, 0, 0, 0.0% / 0.0% / 0.0%, 0]; sympy__sympy [1.8, 2, 2, 0, 0, 0, 0, 0, 0, 0.5% / 0.5% / 0.5%, 0]

Text lines changed (the "Written" line left out):

- before, (top): Universe (until every instance is redone): every repository's rows use "map" (tests in ValueRTS's map minus tests failing, or in files failing to collect, at the fixed version); rows per definition: map 264, plain 7. The ValueRTS-only redo re-scores them on P's plain-run universe (results/UNIVERSE_AUDIT.md).
- before, (top): **sympy__sympy: a fixed-order subset**, the first 25 of its 85 sampled instances in the sample's own seeded order (results/b1b/sample_list.txt), not picked by version or result; the other 60 stay queued and are not run. 0 of the 25 have a row so far. Its earlier rows that timed out at the 1800 s limit are superseded by the limit (superseded.jsonl), not counted as errors.
- before, pydata__xarray: ## pydata__xarray: 37 bugs counted (70 excluded by the inclusion rule, 1 skipped, 0 errors); FAIL_TO_PASS reproduced in 35
- before, Environment check: 37 of 37 environments with rows have a single dependencies-only hash.
- after, (top): Universe (until every instance is redone): every repository's rows use "map" (tests in ValueRTS's map minus tests failing, or in files failing to collect, at the fixed version); rows per definition: map 264, plain 19. The ValueRTS-only redo re-scores them on P's plain-run universe (results/UNIVERSE_AUDIT.md).
- after, (top): **sympy__sympy: a fixed-order subset**, the first 25 of its 85 sampled instances in the sample's own seeded order (results/b1b/sample_list.txt), not picked by version or result; the other 60 stay queued and are not run. 12 of the 25 have a row so far. Its earlier rows that timed out at the 1800 s limit are superseded by the limit (superseded.jsonl), not counted as errors.
- after, (top): **Disk freeze 2026-12-16** (results/disk_freeze_20261216.json): sympy__sympy-20428, sympy__sympy-23117, sympy__sympy-24152 ran through the freeze; a tool of each hit its time limit inside it (that tool's entry is an error, left out of its numbers), so each is run again after B1b ends, both rows kept. Their other tools' selections are counted as stored; their timings are in no time figure (Median %
- after, pydata__xarray: ## pydata__xarray: 37 bugs counted (70 excluded by the inclusion rule, 1 excluded with no tool results, 1 skipped, 0 errors); FAIL_TO_PASS reproduced in 35
- after, pydata__xarray: Excluded with no tool results: `pydata__xarray-7179` (the fixed version's suite run hit the time limit; suite limit 1800 s). Its row stays in the data; no tool was scored on it.
- after, sympy__sympy: ## sympy__sympy: 12 bugs counted (0 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 12
- after, sympy__sympy: Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).
- after, sympy__sympy: Suite limit 3600 s; a fixed-order subset of 25 of 85 sampled instances (above).
- after, sympy__sympy: Main table: the 12 included instances.
- after, sympy__sympy: *(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.
- after, sympy__sympy: ValueRTS misses in the instances the inclusion rule excludes (0 excluded): none.
- after, sympy__sympy: Beside it: every instance that ran (12, included or not; the inclusion rule not applied).
- after, sympy__sympy: *(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.
- after, Environment check: 41 of 41 environments with rows have a single dependencies-only hash.

### results/SCORING_VISIBLE.md (old copy SCORING_VISIBLE.2026-12-10.md)

124 numbers changed; 0 format-only cells left out.

| Section | Row | Column | Before | After | Cause |
|---|---|---|---|---|---|
| B1 / Scenario S | dask / ValueRTS (the row's version) | Breaking pairs | 7 | 8 | stale |
| B1 / Scenario S | dask / traditional | Breaking pairs | 7 | 8 | stale |
| B1 / Scenario S | dask / testmon | Breaking pairs | 7 | 8 | stale |
| B1 / Scenario S | dask / NameRTS | Breaking pairs | 6 | 7 | stale |
| B1 / Scenario S | dask / EkstaP | Breaking pairs | 7 | 8 | stale |
| B1 / Scenario S | dask / TDAD | Breaking pairs | 7 | 8 | stale |
| B1 / Scenario S | dask / TDAD | (a) original | 5 / 25 | 6 / 27 | stale |
| B1 / Scenario S | dask / TDAD | (b) visible | 5 / 25 | 6 / 27 | stale |
| B1 / Scenario S | dask / TDAD | (c) visible, order-dependent excluded | 5 / 25 | 6 / 27 | stale |
| B1 / Scenario S | sqlalchemy / NameRTS | Breaking pairs | 4 | 5 | stale |
| B1 / Scenario S | sqlalchemy / EkstaP | Breaking pairs | 4 | 5 | stale |
| B1 / Scenario S | ValueRTS (the row's version) | Breaking pairs | 115 | 116 | stale |
| B1 / Scenario S | traditional | Breaking pairs | 115 | 116 | stale |
| B1 / Scenario S | testmon | Breaking pairs | 115 | 116 | stale |
| B1 / Scenario S | NameRTS | Breaking pairs | 113 | 115 | stale |
| B1 / Scenario S | EkstaP | Breaking pairs | 114 | 116 | stale |
| B1 / Scenario S | TDAD | Breaking pairs | 98 | 99 | stale |
| B1 / Scenario S | TDAD | (a) original | 81 / 1093 | 82 / 1095 | stale |
| B1 / Scenario S | TDAD | (b) visible | 81 / 1093 | 82 / 1095 | stale |
| B1 / Scenario S | TDAD | (c) visible, order-dependent excluded | 80 / 1089 | 81 / 1091 | stale |
| B1 redo / Scenario S | ValueRTS (the row's version) | Breaking pairs | 67 | 84 | stale |
| B1 redo / Scenario S | traditional | Breaking pairs | 67 | 84 | stale |
| B1 redo / Scenario S | testmon | Breaking pairs | 67 | 84 | stale |
| B1 redo / Scenario S | testmon | (a) original | 13 / 13 | 16 / 16 | stale |
| B1 redo / Scenario S | testmon | (b) visible | 7 / 7 | 8 / 8 | stale |
| B1 redo / Scenario S | testmon | (c) visible, order-dependent excluded | 7 / 7 | 8 / 8 | stale |
| B1 redo / Scenario S | NameRTS | Breaking pairs | 67 | 84 | stale |
| B1 redo / Scenario S | NameRTS | (a) original | 16 / 33 | 17 / 34 | stale |
| B1 redo / Scenario S | NameRTS | (b) visible | 16 / 33 | 17 / 34 | stale |
| B1 redo / Scenario S | NameRTS | (c) visible, order-dependent excluded | 16 / 33 | 17 / 34 | stale |
| B1 redo / Scenario S | EkstaP | Breaking pairs | 67 | 84 | stale |
| B1 redo / Scenario F | ValueRTS (the row's version) | Breaking pairs | 10 | 17 | stale |
| B1 redo / Scenario F | traditional | Breaking pairs | 10 | 17 | stale |
| B1 redo / Scenario F | testmon | Breaking pairs | 10 | 17 | stale |
| B1 redo / Scenario F | testmon | (a) original | 2 / 2 | 5 / 5 | stale |
| B1 redo / Scenario F | testmon | (b) visible | 2 / 2 | 5 / 5 | stale |
| B1 redo / Scenario F | testmon | (c) visible, order-dependent excluded | 2 / 2 | 5 / 5 | stale |
| B1 redo / Scenario F | NameRTS | Breaking pairs | 10 | 17 | stale |
| B1 redo / Scenario F | NameRTS | (a) original | 3 / 32 | 6 / 35 | stale |
| B1 redo / Scenario F | NameRTS | (b) visible | 3 / 32 | 6 / 35 | stale |
| B1 redo / Scenario F | NameRTS | (c) visible, order-dependent excluded | 3 / 32 | 6 / 35 | stale |
| B1 redo / Scenario F | EkstaP | Breaking pairs | 10 | 17 | stale |
| B1b / Scenario R | ValueRTS (the row's version) | Breaking pairs | 150 | 162 | stale |
| B1b / Scenario R | traditional | Breaking pairs | 150 | 162 | stale |
| B1b / Scenario R | testmon | Breaking pairs | 149 | 160 | stale |
| B1b / Scenario R | NameRTS | Breaking pairs | 110 | 121 | stale |
| B1b / Scenario R | EkstaP | Breaking pairs | 150 | 161 | stale |
| B1b redo / Scenario R | mwaskom__seaborn / ValueRTS (the row's version) | Breaking pairs | 21 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / traditional | Breaking pairs | 21 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / testmon | Breaking pairs | 20 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / NameRTS | Breaking pairs | 21 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / EkstaP | Breaking pairs | 21 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / TDAD | Breaking pairs | 21 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / TDAD | (a) original | 19 / 31 | 8 / 11 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / TDAD | (b) visible | 19 / 31 | 8 / 11 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / TDAD | (c) visible, order-dependent excluded | 19 / 31 | 8 / 11 | fix |
| B1b redo / Scenario R | pydata__xarray / ValueRTS (the row's version) | Breaking pairs | 104 | 35 | fix |
| B1b redo / Scenario R | pydata__xarray / traditional | Breaking pairs | 104 | 35 | fix |
| B1b redo / Scenario R | pydata__xarray / testmon | Breaking pairs | 104 | 35 | fix |
| B1b redo / Scenario R | pydata__xarray / testmon | (a) original | 9 / 15 | 1 / 1 | fix |
| B1b redo / Scenario R | pydata__xarray / testmon | (b) visible | 2 / 3 | 0 / 0 | fix |
| B1b redo / Scenario R | pydata__xarray / testmon | (c) visible, order-dependent excluded | 2 / 3 | 0 / 0 | fix |
| B1b redo / Scenario R | pydata__xarray / NameRTS | Breaking pairs | 101 | 32 | fix |
| B1b redo / Scenario R | pydata__xarray / NameRTS | (a) original | 8 / 1058 | 0 / 0 | fix |
| B1b redo / Scenario R | pydata__xarray / NameRTS | (b) visible | 8 / 1058 | 0 / 0 | fix |
| B1b redo / Scenario R | pydata__xarray / NameRTS | (c) visible, order-dependent excluded | 8 / 1058 | 0 / 0 | fix |
| B1b redo / Scenario R | pydata__xarray / EkstaP | Breaking pairs | 104 | 35 | fix |
| B1b redo / Scenario R | pydata__xarray / TDAD | Breaking pairs | 104 | 35 | fix |
| B1b redo / Scenario R | pydata__xarray / TDAD | (a) original | 83 / 1625 | 28 / 100 | fix |
| B1b redo / Scenario R | pydata__xarray / TDAD | (b) visible | 83 / 1625 | 28 / 100 | fix |
| B1b redo / Scenario R | pydata__xarray / TDAD | (c) visible, order-dependent excluded | 83 / 1625 | 28 / 100 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / ValueRTS (the row's version) | Breaking pairs | 36 | 19 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / traditional | Breaking pairs | 36 | 19 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / testmon | Breaking pairs | 36 | 19 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / testmon | (a) original | 8 / 11 | 6 / 9 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / NameRTS | Breaking pairs | 22 | 10 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / NameRTS | (a) original | 2 / 2 | 0 / 0 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / NameRTS | (b) visible | 2 / 2 | 0 / 0 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / NameRTS | (c) visible, order-dependent excluded | 2 / 2 | 0 / 0 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / EkstaP | Breaking pairs | 36 | 19 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / TDAD | Breaking pairs | 36 | 19 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / TDAD | (a) original | 25 / 66 | 12 / 40 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / TDAD | (b) visible | 25 / 66 | 12 / 40 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / TDAD | (c) visible, order-dependent excluded | 25 / 66 | 12 / 40 | fix |
| B1b redo / Scenario R | pytest-dev__pytest / ValueRTS (the row's version) | Breaking pairs | 1 | 7 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / traditional | Breaking pairs | 1 | 7 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / EkstaP | Breaking pairs | 1 | 7 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / EkstaP | (a) original | 0 / 0 | 3 / 5 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / EkstaP | (b) visible | 0 / 0 | 3 / 5 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / EkstaP | (c) visible, order-dependent excluded | 0 / 0 | 3 / 5 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / TDAD | Breaking pairs | 1 | 7 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / TDAD | (a) original | 1 / 16 | 5 / 22 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / TDAD | (b) visible | 1 / 16 | 5 / 22 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / TDAD | (c) visible, order-dependent excluded | 1 / 16 | 5 / 22 | stale |
| B1b redo / Scenario R | ValueRTS (the row's version) | Breaking pairs | 246 | 150 | both |
| B1b redo / Scenario R | traditional | Breaking pairs | 246 | 150 | both |
| B1b redo / Scenario R | testmon | Breaking pairs | 244 | 149 | both |
| B1b redo / Scenario R | testmon | (a) original | 17 / 26 | 8 / 11 | both |
| B1b redo / Scenario R | testmon | (b) visible | 3 / 4 | 2 / 2 | both |
| B1b redo / Scenario R | testmon | (c) visible, order-dependent excluded | 3 / 4 | 2 / 2 | both |
| B1b redo / Scenario R | NameRTS | Breaking pairs | 207 | 110 | fix |
| B1b redo / Scenario R | NameRTS | (a) original | 17 / 1073 | 7 / 13 | fix |
| B1b redo / Scenario R | NameRTS | (b) visible | 17 / 1073 | 7 / 13 | fix |
| B1b redo / Scenario R | NameRTS | (c) visible, order-dependent excluded | 17 / 1073 | 7 / 13 | fix |
| B1b redo / Scenario R | EkstaP | Breaking pairs | 246 | 150 | both |
| B1b redo / Scenario R | EkstaP | (a) original | 1 / 1 | 4 / 6 | stale |
| B1b redo / Scenario R | EkstaP | (b) visible | 1 / 1 | 4 / 6 | stale |
| B1b redo / Scenario R | EkstaP | (c) visible, order-dependent excluded | 1 / 1 | 4 / 6 | stale |
| B1b redo / Scenario R | TDAD | Breaking pairs | 246 | 150 | both |
| B1b redo / Scenario R | TDAD | (a) original | 177 / 1841 | 100 / 274 | both |
| B1b redo / Scenario R | TDAD | (b) visible | 177 / 1841 | 100 / 274 | both |
| B1b redo / Scenario R | TDAD | (c) visible, order-dependent excluded | 177 / 1841 | 100 / 274 | both |
| How each file-level miss was decided | B1 redo / testmon | File-level missed (a) | 6 | 8 | stale |
| How each file-level miss was decided | B1 redo / testmon | Shown by the run | 6 | 8 | stale |
| How each file-level miss was decided | B1b redo / testmon | File-level missed (a) | 23 | 9 | fix |
| How each file-level miss was decided | B1b redo / testmon | Shown by the run | 22 | 9 | fix |
| How each file-level miss was decided | B1b redo / testmon | Not shown | 1 | 0 | fix |
| How each file-level miss was decided | B1b redo / NameRTS | File-level missed (a) | 6 | 1 | fix |
| How each file-level miss was decided | B1b redo / NameRTS | As scored (no data) | 5 | 0 | fix |
| How each file-level miss was decided | B1b redo / NameRTS | Entries as scored | pydata__xarray-3733 xarray/tests/test_duck_array_ops.py, pydata__xarray-5187 xarray/tests/test_duck_array_ops.py, pydata__xarray-5233 xarray/tests/test_calendar_ops.py, pydata__xarray-5233 xarray/tests/test_utils.py, pylint-dev__pylint-6196 tests/utils/unittest_ast_walker.py |  | fix |
| How each file-level miss was decided | B1b redo / TDAD | File-level missed (a) | 10 | 1 | fix |
| How each file-level miss was decided | B1b redo / TDAD | Not shown | 9 | 1 | fix |
| How each file-level miss was decided | B1b redo / TDAD | As scored (no data) | 1 | 0 | fix |
| How each file-level miss was decided | B1b redo / TDAD | Entries as scored | pylint-dev__pylint-5839 tests/message/test_no_removed_msgid_or_symbol_used.py |  | fix |

Rows only in the old report (6), by section:

- B1b redo / Scenario R (fix): pallets__flask | ValueRTS (the row's version) [4, 0 / 0, 0 / 0, 0 / 0]; pallets__flask | traditional [4, 0 / 0, 0 / 0, 0 / 0]; pallets__flask | testmon [4, 0 / 0, 0 / 0, 0 / 0]; pallets__flask | NameRTS [4, 0 / 0, 0 / 0, 0 / 0]; pallets__flask | EkstaP [4, 0 / 0, 0 / 0, 0 / 0]; pallets__flask | TDAD [4, 2 / 2, 2 / 2, 2 / 2]

Rows only in the new report (149), by section:

- B1 redo / Scenario S (stale): sympy | ValueRTS (the row's version) [17, 0 / 0, 0 / 0, 0 / 0]; sympy | traditional [17, 0 / 0, 0 / 0, 0 / 0]; sympy | testmon [17, 3 / 3, 1 / 1, 1 / 1]; sympy | NameRTS [17, 1 / 1, 1 / 1, 1 / 1]; sympy | EkstaP [17, 0 / 0, 0 / 0, 0 / 0]
- B1 redo / Scenario F (stale): sympy | ValueRTS (the row's version) [7, 0 / 0, 0 / 0, 0 / 0]; sympy | traditional [7, 0 / 0, 0 / 0, 0 / 0]; sympy | testmon [7, 3 / 3, 3 / 3, 3 / 3]; sympy | NameRTS [7, 3 / 3, 3 / 3, 3 / 3]; sympy | EkstaP [7, 0 / 0, 0 / 0, 0 / 0]
- B1b / Scenario R (stale): sympy__sympy | ValueRTS (the row's version) [12, 0 / 0, 0 / 0, 0 / 0]; sympy__sympy | traditional [12, 0 / 0, 0 / 0, 0 / 0]; sympy__sympy | testmon [11, 0 / 0, 0 / 0, 0 / 0]; sympy__sympy | NameRTS [11, 0 / 0, 0 / 0, 0 / 0]; sympy__sympy | EkstaP [11, 0 / 0, 0 / 0, 0 / 0]
- B1b redo / Scenario R (stale): pytest-dev__pytest | testmon [6, 1 / 1, 1 / 1, 1 / 1]
- held-out / Scenario S (fix): boto3 | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | traditional [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | testmon [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | ValueRTS (the row's version) [1, 0 / 0, 0 / 0, 0 / 0]; fsspec | traditional [1, 0 / 0, 0 / 0, 0 / 0]; fsspec | testmon [1, 0 / 0, 0 / 0, 0 / 0]; fsspec | NameRTS [1, 0 / 0, 0 / 0, 0 / 0]; fsspec | EkstaP [1, 0 / 0, 0 / 0, 0 / 0]; fsspec | TDAD [1, 1 / 5, 1 / 5, 1 / 5]; networkx | ValueRTS (the row's version) [1, 0 / 0, 0 / 0, 0 / 0]; networkx | traditional [1, 0 / 0, 0 / 0, 0 / 0]; networkx | testmon [1, 0 / 0, 0 / 0, 0 / 0]; networkx | NameRTS [1, 0 / 0, 0 / 0, 0 / 0]; networkx | EkstaP [1, 0 / 0, 0 / 0, 0 / 0]; networkx | TDAD [1, 1 / 1, 1 / 1, 1 / 1]; packaging | ValueRTS (the row's version) [4, 0 / 0, 0 / 0, 0 / 0]; packaging | traditional [4, 0 / 0, 0 / 0, 0 / 0]; packaging | testmon [4, 1 / 2, 0 / 0, 0 / 0]; packaging | NameRTS [4, 0 / 0, 0 / 0, 0 / 0]; packaging | EkstaP [4, 0 / 0, 0 / 0, 0 / 0]; packaging | TDAD [4, 4 / 29, 4 / 29, 4 / 29]; s3transfer | ValueRTS (the row's version) [8, 0 / 0, 0 / 0, 0 / 0]; s3transfer | traditional [8, 0 / 0, 0 / 0, 0 / 0]; s3transfer | testmon [8, 1 / 1, 0 / 0, 0 / 0]; s3transfer | NameRTS [8, 0 / 0, 0 / 0, 0 / 0]; s3transfer | EkstaP [8, 0 / 0, 0 / 0, 0 / 0]; s3transfer | TDAD [8, 6 / 10, 6 / 10, 6 / 10]; urllib3 | ValueRTS (the row's version) [3, 0 / 0, 0 / 0, 0 / 0]; urllib3 | traditional [3, 0 / 0, 0 / 0, 0 / 0]; urllib3 | testmon [3, 0 / 0, 0 / 0, 0 / 0]; urllib3 | NameRTS [3, 0 / 0, 0 / 0, 0 / 0]; urllib3 | EkstaP [3, 0 / 0, 0 / 0, 0 / 0]; urllib3 | TDAD [3, 3 / 25, 3 / 25, 3 / 25]; ValueRTS (the row's version) [17, 0 / 0, 0 / 0, 0 / 0]; traditional [17, 0 / 0, 0 / 0, 0 / 0]; testmon [17, 2 / 3, 0 / 0, 0 / 0]; NameRTS [17, 0 / 0, 0 / 0, 0 / 0]; EkstaP [17, 0 / 0, 0 / 0, 0 / 0]; TDAD [17, 15 / 70, 15 / 70, 15 / 70]
- held-out / Scenario F (fix): boto3 | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | traditional [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | testmon [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | traditional [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | testmon [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; networkx | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; networkx | traditional [0, 0 / 0, 0 / 0, 0 / 0]; networkx | testmon [0, 0 / 0, 0 / 0, 0 / 0]; networkx | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; networkx | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; networkx | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; packaging | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; packaging | traditional [0, 0 / 0, 0 / 0, 0 / 0]; packaging | testmon [0, 0 / 0, 0 / 0, 0 / 0]; packaging | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; packaging | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; packaging | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | traditional [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | testmon [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | traditional [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | testmon [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; traditional [0, 0 / 0, 0 / 0, 0 / 0]; testmon [0, 0 / 0, 0 / 0, 0 / 0]; NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; TDAD [0, 0 / 0, 0 / 0, 0 / 0]
- B3 (fix): mwaskom__seaborn | run_all [15, 0 / 15, 0 / 15, 0 / 15]; mwaskom__seaborn | proviso [15, 0 / 15, 0 / 15, 0 / 15]; mwaskom__seaborn | traditional [15, 0 / 15, 0 / 15, 0 / 15]; mwaskom__seaborn | testmon [15, 2 / 15, 2 / 15, 2 / 15]; mwaskom__seaborn | namerts [15, 1 / 15, 1 / 15, 1 / 15]; mwaskom__seaborn | ekstap [15, 0 / 15, 0 / 15, 0 / 15]; mwaskom__seaborn | tdad [15, 15 / 15, 15 / 15, 15 / 15]; pydata__xarray | run_all [74, 0 / 74, 0 / 74, 0 / 74]; pydata__xarray | proviso [74, 0 / 74, 0 / 74, 0 / 74]; pydata__xarray | traditional [74, 0 / 74, 0 / 74, 0 / 74]; pydata__xarray | testmon [74, 6 / 74, 1 / 74, 1 / 74]; pydata__xarray | namerts [74, 5 / 74, 5 / 74, 5 / 74]; pydata__xarray | ekstap [74, 0 / 74, 0 / 74, 0 / 74]; pydata__xarray | tdad [74, 58 / 74, 58 / 74, 58 / 74]; pylint-dev__pylint | run_all [18, 0 / 18, 0 / 18, 0 / 18]; pylint-dev__pylint | proviso [18, 0 / 18, 0 / 18, 0 / 18]; pylint-dev__pylint | traditional [18, 0 / 18, 0 / 18, 0 / 18]; pylint-dev__pylint | testmon [18, 2 / 18, 2 / 18, 2 / 18]; pylint-dev__pylint | namerts [18, 7 / 18, 7 / 18, 7 / 18]; pylint-dev__pylint | ekstap [18, 1 / 18, 1 / 18, 1 / 18]; pylint-dev__pylint | tdad [18, 14 / 18, 14 / 18, 14 / 18]; pytest-dev__pytest | run_all [8, 0 / 8, 0 / 8, 0 / 8]; pytest-dev__pytest | proviso [8, 0 / 8, 0 / 8, 0 / 8]; pytest-dev__pytest | traditional [8, 0 / 8, 0 / 8, 0 / 8]; pytest-dev__pytest | testmon [8, 2 / 8, 2 / 8, 2 / 8]; pytest-dev__pytest | ekstap [8, 2 / 8, 2 / 8, 2 / 8]; pytest-dev__pytest | tdad [8, 5 / 8, 5 / 8, 5 / 8]; sphinx-doc__sphinx | run_all [84, 0 / 84, 0 / 84, 0 / 84]; sphinx-doc__sphinx | proviso [84, 16 / 84, 16 / 84, 16 / 84]; sphinx-doc__sphinx | traditional [84, 12 / 84, 12 / 84, 12 / 84]; sphinx-doc__sphinx | testmon [84, 11 / 84, 10 / 84, 10 / 84]; sphinx-doc__sphinx | namerts [84, 22 / 84, 22 / 84, 21 / 84]; sphinx-doc__sphinx | ekstap [84, 0 / 84, 0 / 84, 0 / 84]; sphinx-doc__sphinx | tdad [84, 65 / 84, 65 / 84, 65 / 84]; sympy__sympy | run_all [123, 0 / 123, 0 / 123, 0 / 123]; sympy__sympy | proviso [123, 8 / 123, 8 / 123, 8 / 123]; sympy__sympy | traditional [123, 8 / 123, 8 / 123, 8 / 123]; sympy__sympy | testmon [123, 42 / 123, 41 / 123, 41 / 123]; sympy__sympy | namerts [123, 26 / 123, 26 / 123, 26 / 123]; sympy__sympy | ekstap [123, 2 / 123, 2 / 123, 2 / 123]; run_all [322, 0 / 322, 0 / 322, 0 / 322]; proviso [322, 24 / 322, 24 / 322, 24 / 322]; traditional [322, 20 / 322, 20 / 322, 20 / 322]; testmon [322, 65 / 322, 58 / 322, 58 / 322]; namerts [314, 61 / 314, 61 / 314, 60 / 314]; ekstap [322, 5 / 322, 5 / 322, 5 / 322]; tdad [199, 157 / 199, 157 / 199, 157 / 199]
- How each file-level miss was decided (fix): held-out | testmon [3, 3, 0, 0, ]; held-out | TDAD [2, 0, 2, 0, ]

Text lines changed (the "Written" line left out):

- before, (top): Each cell: breaking pairs with a missed failure / failing tests missed. Rows are counted as each benchmark's own report counts them: B1 every ok pair (report.md); the B1 redo and B1b redo the ValueRTS-only redo's v2.5.1 rows (VALUERTS_V25.md); B1b the instances the inclusion rule keeps (b1b/report.md). Held-out and B3 rows are added when they run (their rows carry the fields from the start). "not 
- after, (top): Each cell: breaking pairs with a missed failure / failing tests missed. Rows are counted as each benchmark's own report counts them: B1 every ok pair (report.md); the B1 redo and B1b redo the ValueRTS-only redo's v2.5.1 rows (VALUERTS_V25.md; B1b: the instances the inclusion rule keeps, from 2026-12-17); B1b the instances the inclusion rule keeps (b1b/report.md); held-out every ok pair of results/
- after, B3: ## B3
- after, B3: Counted cases as results/b3/report.md counts them: status ok, reproduced, included by the inclusion rule. Each tool over the counted cases where it has a result (as the report's per-tool table; its three main tables keep only the cases where every tool has one). Each cell: cases with a missed failure / cases. (a) the original rule: the row's stored summary (`b3`, from `missed`). (b) the visible ru
- after, B3: Total, B3:

## Follow-up 2: each B1 and B1b NameRTS figure, its report, and the not-run entries in its set

Not-run entries: NameRTS entries marked `did_not_run` (its own run did not run) on a row the figure's set covers. "Counted them": whether the figure's generator counted them as cases (audit A1: only vo_report.py, VALUERTS_V25.md, before 2026-12-17). "Of them breaking": on a case with a failing test, the set a "with a miss" figure is over. Before and after: the kept copy and the regenerated report. Visible rule where the report has it. Rows with no not-run entry in their set are listed too ("—").

| Report | Section | Row | Sc. | Counted | With a miss | Tests missed | Not-run in set | of them breaking | Counted them |
|---|---|---|---|---|---|---|---|---|---|
| b1/report.md | dask / Scenario S (behaviour change) | namerts (provisional) | S | 49 | 0/7 | 0/19 | 0 | 0 | — |
| b1/report.md | dask / Scenario F (full commit) | namerts (provisional) | F | 49 | 0/0 | 0/0 | 0 | 0 | — |
| b1/report.md | datasette / Scenario S (behaviour change) | namerts (provisional) | S | 52 | 0/6 | 0/33 | 0 | 0 | — |
| b1/report.md | datasette / Scenario F (full commit) | namerts (provisional) | F | 52 | 0/0 | 0/0 | 0 | 0 | — |
| b1/report.md | loguru / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 1/5 | 17/29 | 0 | 0 | — |
| b1/report.md | loguru / Scenario F (full commit) | namerts (provisional) | F | 50 | 2/4 | 31/33 | 0 | 0 | — |
| b1/report.md | pvlib / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 3/14 | 3/54 | 0 | 0 | — |
| b1/report.md | pvlib / Scenario F (full commit) | namerts (provisional) | F | 50 | 0/0 | 0/0 | 0 | 0 | — |
| b1/report.md | pygments / Scenario S (behaviour change) | namerts (provisional) | S | 52 | 7/8 | 8/9 | 0 | 0 | — |
| b1/report.md | pygments / Scenario F (full commit) | namerts (provisional) | F | 52 | 1/2 | 1/2 | 0 | 0 | — |
| b1/report.md | pylint / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 0/10 | 0/84 | 0 | 0 | — |
| b1/report.md | pylint / Scenario F (full commit) | namerts (provisional) | F | 50 | 0/2 | 0/5 | 0 | 0 | — |
| b1/report.md | seaborn / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 3/9 | 3/64 | 0 | 0 | — |
| b1/report.md | seaborn / Scenario F (full commit) | namerts (provisional) | F | 50 | 0/2 | 0/4 | 0 | 0 | — |
| b1/report.md | sphinx / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 3/16 | 3/813 | 0 | 0 | — |
| b1/report.md | sphinx / Scenario F (full commit) | namerts (provisional) | F | 50 | 0/0 | 0/0 | 0 | 0 | — |
| b1/report.md | sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | S | 37 (+15 tool did not run) → 51 (+1 tool did not run) | 1/4 → 1/5 | 13/16 → 13/19 | 1 | 0 | no |
| b1/report.md | sqlalchemy / Scenario F (full commit) | namerts (provisional) | F | 37 (+15 tool did not run) → 51 (+1 tool did not run) | 0/0 | 0/0 | 1 | 0 | no |
| b1/report.md | sqlglot / Scenario S (behaviour change) | namerts (provisional) | S | 52 | 2/15 | 2/21 | 0 | 0 | — |
| b1/report.md | sqlglot / Scenario F (full commit) | namerts (provisional) | F | 52 | 0/0 | 0/0 | 0 | 0 | — |
| b1/report.md | sympy / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 1/17 | 1/25 | 0 | 0 | — |
| b1/report.md | sympy / Scenario F (full commit) | namerts (provisional) | F | 50 | 3/7 | 3/14 | 0 | 0 | — |
| b1/report.md | xarray / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 0/3 | 0/86 | 0 | 0 | — |
| b1/report.md | xarray / Scenario F (full commit) | namerts (provisional) | F | 50 | 0/1 | 0/4 | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pvlib | S / NameRTS | S | 50 | 3 / 3 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pvlib | F / NameRTS | F | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pygments | S / NameRTS | S | 52 | 7 / 8 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pygments | F / NameRTS | F | 52 | 1 / 1 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 loguru | S / NameRTS | S | 50 | 1 / 17 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 loguru | F / NameRTS | F | 50 | 2 / 31 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 datasette | S / NameRTS | S | 52 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 datasette | F / NameRTS | F | 52 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sqlglot | S / NameRTS | S | 52 | 2 / 2 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sqlglot | F / NameRTS | F | 52 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pylint | S / NameRTS | S | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pylint | F / NameRTS | F | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 seaborn | S / NameRTS | S | 50 | 3 / 3 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 seaborn | F / NameRTS | F | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sympy | S / NameRTS | S | 50 | 1 / 1 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sympy | F / NameRTS | F | 50 | 3 / 3 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sphinx (run in full on v2.5.1) | S / NameRTS | S | 50 | 3 / 3 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sphinx (run in full on v2.5.1) | F / NameRTS | F | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 xarray (run in full on v2.5.1) | S / NameRTS | S | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 xarray (run in full on v2.5.1) | F / NameRTS | F | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 dask (run in full on v2.5.1) | S / NameRTS | S | 49 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 dask (run in full on v2.5.1) | F / NameRTS | F | 49 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | S | 52 → 51 | 2 / 16 → 1 / 13 |  | 1 | 0 | yes → no |
| b1/VALUERTS_V25.md | B1 sqlalchemy (run in full on v2.5.1) | F / NameRTS | F | 52 → 51 | 0 / 0 |  | 1 | 0 | yes → no |
| b1/VALUERTS_V25.md | B1b (all repositories) | R / NameRTS | R | 263 → 118 | 45 / 1130 → 7 / 13 |  | 39 → 34 | 38 → 33 | yes → no |
| b1/VALUERTS_V25.md | B1b (run in full on v2.5.1) | R / NameRTS | R | — → 11 | — → 0 / 0 |  | 0 | 0 | — |
| b1b/report.md | mwaskom__seaborn | namerts (provisional) | R | 9 / 9 | 0/9 | 0/12 | 0 | 0 | — |
| b1b/report.md | mwaskom__seaborn | namerts (provisional)#2 | R | 21 / 21 | 0/21 | 0/34 | 0 | 0 | — |
| b1b/report.md | pallets__flask | namerts (provisional) | R | 10 / 10 | 0/4 | 0/5 | 0 | 0 | — |
| b1b/report.md | pydata__xarray | namerts (provisional) | R | 34 / 37 | 0/32 | 0/107 | 3 | 3 | no |
| b1b/report.md | pydata__xarray | namerts (provisional)#2 | R | 104 / 107 | 8/101 | 1058/1698 | 3 | 3 | no |
| b1b/report.md | pylint-dev__pylint | namerts (provisional) | R | 11 / 21 | 0/10 | 0/29 | 10 | 9 | no |
| b1b/report.md | pylint-dev__pylint | namerts (provisional)#2 | R | 25 / 40 | 2/22 | 2/51 | 15 | 14 | no |
| b1b/report.md | pytest-dev__pytest | namerts (provisional) | R | 0 / 7 | 0/0 | 0/0 | 0 | 0 | — |
| b1b/report.md | pytest-dev__pytest | namerts (provisional)#2 | R | 0 / 7 | 0/0 | 0/0 | 0 | 0 | — |
| b1b/report.md | sphinx-doc__sphinx | namerts (provisional) | R | 64 / 85 | 7/59 | 13/136 | 21 | 21 | no |
| b1b/report.md | sphinx-doc__sphinx | namerts (provisional)#2 | R | 64 / 85 | 7/59 | 13/136 | 21 | 21 | no |
| b1b/report.md | sympy__sympy | namerts (provisional) | R | — → 11 / 12 | — → 0/11 | — → 0/15 | 0 | 0 | — |
| b1b/report.md | sympy__sympy | namerts (provisional)#2 | R | — → 11 / 12 | — → 0/11 | — → 0/15 | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | pvlib / NameRTS | S | 14 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | pygments / NameRTS | S | 8 | 7 / 8 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | loguru / NameRTS | S | 5 | 1 / 17 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | datasette / NameRTS | S | 6 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | sqlglot / NameRTS | S | 15 | 2 / 2 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | pylint / NameRTS | S | 10 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | seaborn / NameRTS | S | 9 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | sympy / NameRTS | S | 17 | 1 / 1 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | sphinx / NameRTS | S | 16 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | xarray / NameRTS | S | 3 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | dask / NameRTS | S | 6 → 7 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | sqlalchemy / NameRTS | S | 4 → 5 | 1 / 13 |  | 1 | 0 | no |
| SCORING_VISIBLE.md | B1 / Scenario S | NameRTS | S | 113 → 115 | 21 / 50 |  | 1 | 0 | no |
| SCORING_VISIBLE.md | B1 / Scenario F | pvlib / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | pygments / NameRTS | F | 2 | 1 / 1 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | loguru / NameRTS | F | 4 | 2 / 31 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | datasette / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | sqlglot / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | pylint / NameRTS | F | 2 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | seaborn / NameRTS | F | 2 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | sympy / NameRTS | F | 7 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | sphinx / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | xarray / NameRTS | F | 1 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | dask / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | sqlalchemy / NameRTS | F | 0 | 0 / 0 |  | 1 | 0 | no |
| SCORING_VISIBLE.md | B1 / Scenario F | NameRTS | F | 18 | 6 / 35 |  | 1 | 0 | no |
| SCORING_VISIBLE.md | B1 redo / Scenario S | pvlib / NameRTS | S | 14 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | pygments / NameRTS | S | 8 | 7 / 8 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | loguru / NameRTS | S | 5 | 1 / 17 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | datasette / NameRTS | S | 6 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | sqlglot / NameRTS | S | 15 | 2 / 2 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | pylint / NameRTS | S | 10 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | seaborn / NameRTS | S | 9 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | sympy / NameRTS | S | — → 17 | — → 1 / 1 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | NameRTS | S | 67 → 84 | 16 / 33 → 17 / 34 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | pvlib / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | pygments / NameRTS | F | 2 | 1 / 1 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | loguru / NameRTS | F | 4 | 2 / 31 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | datasette / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | sqlglot / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | pylint / NameRTS | F | 2 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | seaborn / NameRTS | F | 2 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | sympy / NameRTS | F | — → 7 | — → 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | NameRTS | F | 10 → 17 | 3 / 32 → 6 / 35 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1b / Scenario R | mwaskom__seaborn / NameRTS | R | 9 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1b / Scenario R | pydata__xarray / NameRTS | R | 32 | 0 / 0 |  | 3 | 3 | no |
| SCORING_VISIBLE.md | B1b / Scenario R | pylint-dev__pylint / NameRTS | R | 10 | 0 / 0 |  | 10 | 9 | no |
| SCORING_VISIBLE.md | B1b / Scenario R | sphinx-doc__sphinx / NameRTS | R | 59 | 7 / 13 |  | 21 | 21 | no |
| SCORING_VISIBLE.md | B1b / Scenario R | sympy__sympy / NameRTS | R | — → 11 | — → 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1b / Scenario R | NameRTS | R | 110 → 121 | 7 / 13 |  | 34 | 33 | no |
| SCORING_VISIBLE.md | B1b redo / Scenario R | mwaskom__seaborn / NameRTS | R | 21 → 9 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1b redo / Scenario R | pydata__xarray / NameRTS | R | 101 → 32 | 8 / 1058 → 0 / 0 |  | 3 | 3 | no |
| SCORING_VISIBLE.md | B1b redo / Scenario R | sphinx-doc__sphinx / NameRTS | R | 59 | 7 / 13 |  | 21 | 21 | no |
| SCORING_VISIBLE.md | B1b redo / Scenario R | pylint-dev__pylint / NameRTS | R | 22 → 10 | 2 / 2 → 0 / 0 |  | 15 → 10 | 14 → 9 | no |
| SCORING_VISIBLE.md | B1b redo / Scenario R | NameRTS | R | 207 → 110 | 17 / 1073 → 7 / 13 |  | 39 → 34 | 38 → 33 | no |

## Follow-up 3: the 10,107 entries that could not be re-scored

Check against part 3: 10107 in part 3, 10107 here, 0 differences.

### By benchmark and reason

| Benchmark | Reason | Entries |
|---|---|---|
| B1 | entry from a later re-run whose selection is not stored (ekstap re-run in another mode (b1_tool_rerun.py)) | 30 |
| B1 | entry from a later re-run whose selection is not stored (namerts re-run in another mode (b1_tool_rerun.py)) | 28 |
| B1 | entry from a later re-run whose selection is not stored (rescore_status: rerun static 2026-12-08 (tdad_disk_rerun.py)) | 14 |
| B1 | no stored selection side file (older row) | 7652 |
| B1 | tool not in the side file | 500 |
| B1 v2.5.1 redo | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 505 |
| B1b | entry from a later re-run whose selection is not stored (ekstap re-run: a: failing-to-collect test files left ou) | 28 |
| B1b | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 14 |
| B1b | no stored selection side file (older row) | 633 |
| B1b v2.5.1 redo | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 19 |
| B1b v2.5.1 redo | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 684 |

### By benchmark, project and tool

| Benchmark | Project | ekstap | namerts | proviso | proviso-fallbacks | proviso-files | proviso-nameindex | proviso-nofixattr | proviso-snapshot | proviso-v2.3.2 | run_all | tdad | testmon | traditional | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | datasette | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 |  | 104 | 104 | 104 | 104 | 1248 |
| B1 | loguru | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 1300 |
| B1 | pvlib | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |  | 100 | 100 | 100 | 100 | 1200 |
| B1 | pygments | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 1352 |
| B1 | pylint | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |  | 100 | 100 | 100 | 100 | 1200 |
| B1 | seaborn |  |  |  | 100 | 100 | 100 | 100 | 100 |  |  |  |  |  | 500 |
| B1 | sphinx |  |  |  |  |  |  |  |  |  |  | 14 |  |  | 14 |
| B1 | sqlalchemy | 30 | 28 |  |  |  |  |  |  |  |  |  |  |  | 58 |
| B1 | sqlglot | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 1352 |
| B1 v2.5.1 redo | datasette |  |  |  |  |  |  |  |  |  |  | 30 |  |  | 30 |
| B1 v2.5.1 redo | loguru |  |  |  |  |  |  |  |  |  |  | 7 |  |  | 7 |
| B1 v2.5.1 redo | pvlib |  |  |  |  |  |  |  |  |  |  | 10 |  |  | 10 |
| B1 v2.5.1 redo | pygments |  |  |  |  |  |  |  |  |  |  |  | 104 |  | 104 |
| B1 v2.5.1 redo | pylint |  |  |  |  |  |  |  |  |  |  | 26 | 81 |  | 107 |
| B1 v2.5.1 redo | seaborn |  |  |  |  |  |  |  |  |  |  | 26 |  |  | 26 |
| B1 v2.5.1 redo | sqlglot |  |  |  |  |  |  |  |  |  |  | 4 | 104 |  | 108 |
| B1 v2.5.1 redo | sympy | 99 | 14 |  |  |  |  |  |  |  |  |  |  |  | 113 |
| B1b | mwaskom__seaborn | 9 | 9 | 9 |  |  |  |  |  | 9 | 9 | 9 | 9 | 9 | 72 |
| B1b | pydata__xarray | 37 | 34 | 37 |  |  |  |  |  | 7 | 37 | 37 | 37 | 37 | 263 |
| B1b | pylint-dev__pylint | 19 | 9 | 12 |  |  |  |  |  |  | 12 | 12 | 21 | 12 | 97 |
| B1b | pytest-dev__pytest |  |  |  |  |  |  |  |  |  |  |  | 5 |  | 5 |
| B1b | sphinx-doc__sphinx | 52 | 31 | 31 |  |  |  |  |  |  | 31 | 31 | 31 | 31 | 238 |
| B1b v2.5.1 redo | mwaskom__seaborn | 21 | 21 |  |  |  |  |  |  |  |  | 3 |  |  | 45 |
| B1b v2.5.1 redo | pallets__flask | 10 | 10 |  |  |  |  |  |  |  |  |  | 1 |  | 21 |
| B1b v2.5.1 redo | pydata__xarray | 107 | 104 |  |  |  |  |  |  |  |  | 14 | 101 |  | 326 |
| B1b v2.5.1 redo | pylint-dev__pylint | 40 | 25 |  |  |  |  |  |  |  |  | 11 | 23 |  | 99 |
| B1b v2.5.1 redo | pytest-dev__pytest | 7 |  |  |  |  |  |  |  |  |  |  | 6 |  | 13 |
| B1b v2.5.1 redo | sphinx-doc__sphinx | 85 | 64 |  |  |  |  |  |  |  |  | 32 | 18 |  | 199 |

### Counted breaking cases of ValueRTS, testmon and NameRTS (B1, B1b; B1b redo: included instances)

A case here is a scenario-pair (B1: a commit's S or F; B1b: an instance's R). Units: commits (B1) or instances (B1b).

| Benchmark | Tool | Entry | Breaking cases | Re-scorable | Not re-scorable | Units | Units with any not re-scorable |
|---|---|---|---|---|---|---|---|
| B1 | NameRTS | namerts | 133 | 66 | 67 | 123 | 64 |
| B1 | ValueRTS | proviso | 134 | 68 | 66 | 124 | 63 |
| B1 | ValueRTS | proviso-v2.3.2 | 34 | 0 | 34 | 32 | 32 |
| B1 | testmon | testmon | 134 | 68 | 66 | 124 | 63 |
| B1 v2.5.1 redo | NameRTS | namerts | 101 | 99 | 2 | 92 | 2 |
| B1 v2.5.1 redo | ValueRTS | proviso | 101 | 101 | 0 | 92 | 0 |
| B1 v2.5.1 redo | testmon | testmon | 101 | 66 | 35 | 92 | 32 |
| B1b | NameRTS | namerts | 121 | 43 | 78 | 121 | 78 |
| B1b | ValueRTS | proviso | 162 | 78 | 84 | 162 | 84 |
| B1b | ValueRTS | proviso-v2.3.2 | 16 | 0 | 16 | 16 | 16 |
| B1b | testmon | testmon | 160 | 63 | 97 | 160 | 97 |
| B1b v2.5.1 redo | NameRTS | namerts | 110 | 0 | 110 | 110 | 110 |
| B1b v2.5.1 redo | ValueRTS | proviso | 150 | 150 | 0 | 150 | 0 |
| B1b v2.5.1 redo | testmon | testmon | 149 | 76 | 73 | 149 | 73 |

### Counted entries with a miss that could not be re-scored (59)

| Benchmark | Project | Case | Sc. | Tool | Why | Missed (visible / original) | Selection s | Row format | Stored inputs |
|---|---|---|---|---|---|---|---|---|---|
| B1 | pvlib | ae7de9738e97 | S | testmon | no stored selection side file (older row) | 1 / 1 | 1.96 | 23/2.3 | testmondata |
| B1 | pvlib | ae7de9738e97 | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.04 | 23/2.3 | nr-cache |
| B1 | pvlib | c18c79670528 | S | testmon | no stored selection side file (older row) | 1 / 1 | 2.03 | 23/2.3 | testmondata |
| B1 | pvlib | c18c79670528 | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.2 | 23/2.3 | nr-cache |
| B1 | pvlib | 258f78f61c3c | S | testmon | no stored selection side file (older row) | 0 / 1 | 1.75 | 23/2.3 | testmondata |
| B1 | pvlib | 258f78f61c3c | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.08 | 23/2.3 | nr-cache |
| B1 | pygments | 7a45519e886f | S | testmon | no stored selection side file (older row) | 1 / 1 | 1.33 | 23/2.3 | testmondata |
| B1 | pygments | 7a45519e886f | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.71 | 23/2.3 | nr-cache |
| B1 | pygments | 7c1961504980 | S | testmon | no stored selection side file (older row) | 1 / 1 | -0.09 | 23/2.3 | testmondata |
| B1 | pygments | 7c1961504980 | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.73 | 23/2.3 | nr-cache |
| B1 | pygments | 7c1961504980 | F | testmon | no stored selection side file (older row) | 1 / 1 | 2.73 | 23/2.3 | testmondata |
| B1 | pygments | 7c1961504980 | F | namerts | no stored selection side file (older row) | 1 / 1 | -0.35 | 23/2.3 | nr-cache |
| B1 | pygments | dab45b6e440a | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.81 | 23/2.3 | nr-cache |
| B1 | pygments | ba6c1d6d6c15 | S | namerts | no stored selection side file (older row) | 2 / 2 | 2.07 | 23/2.3 | nr-cache |
| B1 | pygments | 4a8a7b2c28b4 | S | testmon | no stored selection side file (older row) | 1 / 1 | 1.07 | 23/2.3 | testmondata |
| B1 | pygments | 4a8a7b2c28b4 | F | testmon | no stored selection side file (older row) | 1 / 1 | 1.51 | 23/2.3 | testmondata |
| B1 | pygments | 6a62df1d1fc7 | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.5 | 23/2.3 | nr-cache |
| B1 | pygments | 9c436b34ccaf | S | testmon | no stored selection side file (older row) | 1 / 1 | -0.95 | 23/2.3 | testmondata |
| B1 | pygments | 9c436b34ccaf | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.54 | 23/2.3 | nr-cache |
| B1 | pygments | c97c0b54f58d | S | namerts | no stored selection side file (older row) | 1 / 1 | 2.13 | 23/2.3 | nr-cache |
| B1 v2.5.1 redo | pygments | 7a45519e886f | S | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 1.33 | 23/2.5.1 | testmondata |
| B1 v2.5.1 redo | pygments | 9c436b34ccaf | S | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | -0.95 | 23/2.5.1 | testmondata |
| B1 v2.5.1 redo | pygments | 7c1961504980 | S | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | -0.09 | 23/2.5.1 | testmondata |
| B1 v2.5.1 redo | pygments | 7c1961504980 | F | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 2.73 | 23/2.5.1 | testmondata |
| B1 v2.5.1 redo | pygments | 4a8a7b2c28b4 | S | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 1.07 | 23/2.5.1 | testmondata |
| B1 v2.5.1 redo | pygments | 4a8a7b2c28b4 | F | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 1.51 | 23/2.5.1 | testmondata |
| B1 | loguru | dcf42d962567 | F | namerts | no stored selection side file (older row) | 1 / 1 | 0.86 | 23/2.3 | nr-cache |
| B1 | loguru | 9311c763bb35 | S | namerts | no stored selection side file (older row) | 17 / 17 | 0.86 | 23/2.3 | nr-cache |
| B1 | loguru | a068c14ba6a5 | F | namerts | no stored selection side file (older row) | 30 / 30 | 0.85 | 23/2.3 | nr-cache |
| B1 | datasette | 25886343588b | S | testmon | no stored selection side file (older row) | 0 / 1 | 4.65 | 23/2.3 | testmondata |
| B1 | sqlglot | cb5d8da1bac8 | S | namerts | no stored selection side file (older row) | 1 / 1 | 5.66 | 23/2.3 | nr-cache |
| B1 | sqlglot | f5dd70bff7eb | S | namerts | no stored selection side file (older row) | 1 / 1 | 6.92 | 23/2.3 | nr-cache |
| B1 | sqlglot | 5cc5ef046e82 | S | testmon | no stored selection side file (older row) | 1 / 1 | 1.04 | 23/2.3 | testmondata |
| B1 v2.5.1 redo | sqlglot | 5cc5ef046e82 | S | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 1.04 | 23/2.5.1 | testmondata |
| B1b | pydata__xarray | pydata__xarray-7105 | R | testmon | no stored selection side file (older row) | 0 / 1 | 7.62 | 23/2.3 | testmondata |
| B1b | pylint-dev__pylint | pylint-dev__pylint-5136 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 1 / 1 | 1.2 | 23/2.3 | testmondata |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4421 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 1 | 1.1 | 23/2.3 | testmondata |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4516 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 1 | 1.1 | 23/2.3 | testmondata |
| B1b | pytest-dev__pytest | pytest-dev__pytest-11148 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 1 / 1 | 2.9 | 23/2.3 | testmondata |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4551 | R | testmon | no stored selection side file (older row) | 0 / 3 | 1.1 | 23/2.3 | testmondata |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4604 | R | testmon | no stored selection side file (older row) | 0 / 1 | 1.1 | 23/2.3 | testmondata |
| B1b | sphinx-doc__sphinx | sphinx-doc__sphinx-9658 | R | namerts | no stored selection side file (older row) | 1 / 1 | None | 23/2.3 | nr-cache |
| B1b | sphinx-doc__sphinx | sphinx-doc__sphinx-10551 | R | namerts | no stored selection side file (older row) | 7 / 7 | 3.95 | 23/2.3 | nr-cache |
| B1b | pylint-dev__pylint | pylint-dev__pylint-8929 | R | testmon | no stored selection side file (older row) | 0 / 2 | 2.39 | 23/2.3 | testmondata |
| B1b | sphinx-doc__sphinx | sphinx-doc__sphinx-9987 | R | namerts | no stored selection side file (older row) | 1 / 1 | 5.98 | 23/2.3 | nr-cache |
| B1b v2.5.1 redo | pydata__xarray | pydata__xarray-7105 | R | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 0 / 1 | 7.62 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-10353 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 3.65 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-10551 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 7 / 7 | 3.95 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | pylint-dev__pylint | pylint-dev__pylint-4421 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 1 | 1.1 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | pylint-dev__pylint | pylint-dev__pylint-4516 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 1 | 1.1 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | pylint-dev__pylint | pylint-dev__pylint-4551 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 3 | 1.1 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | pylint-dev__pylint | pylint-dev__pylint-4604 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 1 | 1.1 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | pylint-dev__pylint | pylint-dev__pylint-5136 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 1 / 1 | 1.2 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-11502 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 4.45 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-11503 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 3.81 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-11544 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 3.82 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-9658 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | None | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-9987 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 5.98 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | pytest-dev__pytest | pytest-dev__pytest-11148 | R | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 2.9 | 23/2.5.1 | testmondata |

Regeneration from stored inputs, without running tests (selection time stored plus 15 s per pair for the checkout):

| Tool | Entries | Inputs kept | Pairs | Selection s (stored, sum) | Estimate s |
|---|---|---|---|---|---|
| testmon | 33 | 33 | 29 | 58 | 493 |
| NameRTS | 26 | 26 | 25 | 66 | 441 |

