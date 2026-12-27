# Morning report 2026-12-24 (night 23 Dec 19:16Z to 24 Dec ~01:45Z)

Scoring rule: missed_visible is the main rule, with the original beside it. No B1c row was scored and no comparison was
computed tonight (night rule). The full record of the night is in NIGHT_WATCH_1221.md, from the entry at 19:16Z.

## 1. Tier 1 status per project (cloud, about 01:15Z)

| Project | Done / pairs | Left | Measured per pair | Projected finish |
|---|---|---|---|---|
| dask (ValueRTS + testmon) | 49 / 58 | 9 | 0.73 h | ~03:00Z |
| sympy (ValueRTS + testmon) | 32 / 52 | 20 | 1.9 h | ~07:30Z (dask's places go to sympy, 15 GiB kept free) |
| sqlalchemy ValueRTS rerun (54 pairs, 11 workers) | ~36 / 56 ranks | ~20 | 0.19 h, one at a time | ~05:00Z |
| xarray's 12 reruns | 12 / 12 | 0 | - | done 21:30Z, all clean |
| 40-pair 11-against-31 comparison | waiting to start (runner ready) | 40 | - | start ~05:00-06:00Z, finish ~10:00Z or later |

- **Every tier-1 unit that ended tonight ended with exit 0 and rows; no unit failed.**
- **The 40-pair comparison runner is written and tested; it waits for its start condition** (01:51Z, tmux cmp40wait):
  b1c_tools.py 94378a04b, cloud/cmp40_compare.py 25bc52094 (self-test passed), cmp40lane.sh b990330cd, cmp40wait.sh
  3c325c76e.
  - It starts when dask and sympy have fewer than 8 pairs left (25 at 01:51Z).
  - It runs loguru r0 alone first, as the one-pair test, then the other 39 on two reserved CPUs.
  - It compares each pair's map and ValueRTS selection with the kept 31-worker run. A difference on any pair is a stop
    and report, per B1C_PREREG.
- **The scoring point (tier 1 a-d complete, every row past the overload check) has not been reached.** It comes after
  the comparison, so not before about 10:00Z.

## 2. Flagged and kept rows per project (rerun record)

Rule (B1C_PREREG 639fe8b22): a row is rerun at most once; a rerun row flagged again is kept as recorded, with its
flag; there is no third run. Counts below are for the newest row per rerun rank.

| Project | Reruns | Clean after the rerun | Kept with a second flag | Tests without a record (B) / failed in recording (C) |
|---|---|---|---|---|
| dask | 6 (r1, r9, r13, r17, r23, r30) | 5 | 1 (r23) | B 0 / C 1 |
| datasette | 4 (53, 55, 64, 66) | 0 | 4 | B 5 / C 3 |
| loguru | 2 (39, 42) | 2 | 0 | - |
| pylint | 7 (45-50, 52) | 0 | 7 | C 14 (wildcard import, no more reruns by decision) |
| sphinx | 6 | 5 | 1 (r47) | C 3 |
| xarray | 12 | 12 | 0 | - |
| sqlalchemy (so far) | 34 checked | 3 | 31 | B 15,527 / C 20 |

- **sqlalchemy:** the whole-file test_suite.py failure is in 21 of tonight's 32 reruns. On the PC it was in 10 of
  52 maps.
- **dask r1, r23, r30 were found late.** The overload check on new dask and sympy rows stopped running after about
  18:30Z: its watch expired and I did not re-arm it. When I ran it again at 00:20Z, it flagged these three rows, kind
  C, all on test_string_ordering_dependents. They were rerun under the per-tool rule.
  - At first I set them to rerun testmon instead of ValueRTS. I corrected that within about 2 minutes, before any
    launch.
  - The check now runs at every night check. At 01:14Z: dask 49 rows, only r23 flagged (its kept rerun); sympy 32
    rows, none flagged.

## 3. Paper checks finished, with headline figures (PC only, no B1c row read)

- **PAPER_CHECKS_1224.md (44885d85c), items 1-8;** follow-up in PAPER_CHECKS_1224_FOLLOWUP.md (cc528c3d1).
- **Item 4, tests with no usable record:** sqlalchemy has 2,473. Tests always run because their setup failed add at
  most 0.189% of test time. On the 10 PC maps with the whole-file failure, the always-run tests add a mean of 0.107%
  and a max of 0.189% (fe060eb8c4d4 S), so item 4 covers them.
- **Partial records (report sent):**
  - A test whose setup failed is always run when the change touches package code.
  - A test whose call failed is selected from its partial record.
  - Call-failed counts: B1 172,693, B1b 160,637, B3 73,383.
  - 8 of the 27 incomplete cases involve a call-failed record, including the 3 B1 sphinx cases.
- **Causes fix and regeneration** (CAUSES_ALL_TOOLS.md 59917c727, AFFECTED_VS_FAILING.md 1ba1846db, stats_causes.py
  b9b8d09bf / 86b0fb254 / 547d15b66):
  - NameRTS B3 goes from 48 to 59, because of 11 session-level collection failures. All tools go from 210 to 221.
  - No other tool's count changed.
  - Moves of more than 0.5 points: 4.7% -> 5.8% and 30.9% -> 30.2%.
- **Non-Python files class** (NONPYTHON_FAIRNESS.md ddd19620f): 9 cases each for NameRTS and EkstaP.
- **RECORDER_ONLY_FAILURES.md (40b96f329):** 75 entries.
  - sympy pinjoint 28 and pylint wildcard 26.
  - sphinx linkcheck 19 (port 7777 leak).
  - seaborn theme 1 and sphinx-11510 1 (cause not established).
- **TESTMON_MAPPING_TRACE.md (0977ec4c7):** pygments' _mapping.py is imported at pytest's own start-up, before testmon
  starts coverage. So testmon's DB holds no line of it.
- **PAPER_CHECKS_1224_RUNS.md (b27a38fa1):**
  - datasette has no complete testmon recording with the harness command.
  - With a change-back plugin it records all 2,853 tests in 121.6 s.
  - 174 of 1,222 stored recordings are short by more than 1%.
  - Part 1, the end-to-end timing with v2.6.2, has not run: C: has 12.08 GiB free, under its 12.5 GiB line. It waits
    in tmux pc1224e2ewait.
- **sqlalchemy attached-schema set** (SQLA_ATTACHED_SCHEMA.md 790e63ad2, 168 patterns):
  - The overload check uses it from 19:02Z.
  - Tested on ranks 3 and 31: kind C went from 21 to 2 and from 23 to 2. The DDL tests stay under the usual rules.
- **Call-failed-always replay (exploratory), done:** CALLFAIL_ALWAYS_REPLAY.md 79d45ccc3 (json c6a1b2214). The
  definition is in stats/PLAN.md section 14 (7904e1053), committed first. The variant is on the side branch
  explore/callfail-always.
  - **Check:** with the variant off, the replay equals Track E's stored selections on all B1 S/F and B1b items, and on
    B3 360 of 361. sphinx-11503 OpenHands selects 35 tests against 134; not explained.
  - **Complete cases:** only B1 S goes from 605 to 608 (the 3 sphinx stub cases), under both rules. Nothing else
    changes.
  - **Time share means:** B1 S 34.50 -> 35.92, B1 F 38.00 -> 39.39, B1b 42.40 -> 43.46, B3 45.31 -> 47.03.
    sqlalchemy B1 S goes from 27.95 to 37.80.
  - **Added tests:** in B1b and B3 they are almost all plain-run call-skips or xfails, and the xfails carry the time.
    B1's cannot be split.
  - **Left out:** 12 pytest items could not be replayed offline.

## 4. Results that contradict the draft

1. **testmon recordings cut short (stop item, waiting for you).**
   - 174 stored recordings stop at a 250-test batch. They are B1 datasette all 52, B1 dask 2, B1b sphinx all 85, B3
     sphinx 34 instances (84 cases) and B1b pylint-4339.
   - testmon's selections and times there come from partial records. That includes datasette's 98.8% end-to-end share.
   - On the cloud (B1c), the short ones are datasette 53/53 and loguru 10/56. sqlalchemy 46/46 and sympy 17/17 are also
     short, but likely only by skipped tests with no duration (not established).
   - The overload check counts distinct tests, so it does not see this.
2. **Causes undercount:** NameRTS B3 goes from 48 to 59 (fixed and regenerated; moves of more than 0.5 points as in
   section 3).
3. **Track F time:** the per-change time and the cold time differ (TRACKF_E2E.md 25b5f3528).
4. **Earlier corrections:** 89.7% -> 95.7% and 158 -> 159 (PAPER_CHECKS_1224).
5. **datasette testmon times** in the draft come from cut-short recordings (item 1).
6. **The Section 2 example case** (pygments 7a45519e) is not an import-time miss: the failing tests are on
   non-Python lexer files.
7. **Without the 6 B1 pygments non-Python cases (exploratory):** ValueRTS vs NameRTS is 11/0 (p 9.8e-4), and ValueRTS
   vs EkstaP is 1/3 (p 0.625). EkstaP is ahead by 2.

## 5. Waiting for you

1. **Cut-short testmon recordings:** whether the overload check should count recorded tests (with durations) instead
   of distinct names, and whether short recordings are rerun or re-recorded. Changing the check would flag rows and
   start reruns, so nothing was changed tonight.
2. **imp_heldout_urllib3_default (tier 2), kept aside, exit 1:**
   - Cause: impacted.py's commit_state runs `git add -A -- . :(exclude).dc-engine ...`, which fails because urllib3's
     .gitignore ignores .dc-engine.
   - It needs a harness fix under research/ (not src). Its no-dep-files twin will fail the same way.
3. **test_string_ordering_dependents (dask):** should it count as kind A? It was flagged on 6 dask rows. 5 reruns were
   clean and r23 was flagged again.
4. **dask overload check not reproduced on r49 (02:14Z):** the check started at 01:44Z flagged r49 kind C. The
   check run at 02:14-02:18Z gives the same row as clean, and flags r60 instead (same test,
   test_string_ordering_dependents).
   - r49's ValueRTS rerun had started, and goes on; both rows are kept. r60's rerun is queued.
   - Whether the check is reliable on this test is your question, together with item 3.
   - My mistake: I first recorded r49's rerun with an empty start and test list. A correcting line follows it, and
     the artefacts were kept before the rerun.
5. **stats PLAN.md 15a (0d1bad7ba):** added by a helper and not asked for. Keep it or drop it.
6. **Tier 2 waits behind tier 1 for slots by the load gate.** No job was lost; it is slower.

## 6. Machine hours overnight

- **Cloud machine:** one machine, up the whole night. 19:16Z to 02:00Z is about 6.7 h of machine time.
- **B1c job hours** (progress-tools.json "hours", the sum of unit run times): 132.92 at 18:54Z and 197.65 at 01:08Z.
  That is 64.7 job-hours in 6.2 h, about 10.4 jobs at a time.
- **Load:** between 23 and 74 (1-minute average). The load controller stopped and requeued 5 tier-4 chunks (load
  stops, not memory stops) and held tier 3 at times.
- **Resources:** memory never under 83 GiB available, disk 119-128 GiB free.
- **PC:** C: at 12.08 GiB free all night. My checks wrote "13 GiB", which was df -h rounding up. That is above the
  8 GiB pull line and under the 12.5 GiB line for the timed runs. The rise from turning hibernation off was not seen. Pulls were verified,
  committed and pushed every round; unpushed 0.
