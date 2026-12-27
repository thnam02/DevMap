# RQ2 ablation on proviso-v2.6.2 (abl262.py): plan

Written 2026-12-25 (user's decisions of that day), before any ablation number of the instances in section 3 is read.
Earlier rules of this ablation stay as they are in abl262.py's docstring (stored recordings, stored durations, the
variants of abl251 plus each fallback and v2.6 fix, Track E's v2.6.0 default row as the check).

## 1. Lanes (2026-12-25)

- The remaining work runs in parallel lanes (lanes/abl262_lanes.sh), one B1 project per lane, B3 one lane, up to 8
  lanes, 3 CPUs kept free, no new lane under 4 GiB available memory. Before the lanes were trusted, pvlib was rerun in
  a lane beside them (abl262_check.py): its 50 records equal the committed serial ones apart from the clock fields
  `at` and `selection_s` (12:22Z).
- B1b is split by repository (abl262_part.py, lanes/abl262_b1bsplit.sh): part lanes take whole repositories from the
  end of the B1b order, each writes its own part file; the single lane skips a claimed repository; the part files are
  merged into results/b1b/ablation-v2.6.2.jsonl in the serial order (repository, then id), refusing an instance with
  records in two sources. Test before use: flask rerun by the part runner, 10 of 10 records identical to the single
  lane's apart from the clock fields (14:37Z). Claimed: sympy only (the single lane had reached sphinx).

## 2. Item time limit (2026-12-25)

- 2 hours per item, every lane, from the item's start at its gate. An item still running at 2 h is stopped and gets a
  record `{"error": "timed out ...", "timed_out": true}` with the variant and scenario it was on, as far as the lane's
  cache folders show it; the lane goes on with its next item. No second try in the lane: a timed-out item counts as
  done for the lane's resume.
- A timed-out item is not in the ablation tables. After the ablation a helper may rerun it alone to find which
  variant is slow: diagnosis only; its numbers enter no table unless this plan is amended first, with a date.
- The report lists every timed-out item by name.

## 3. B1b instances whose worker trees are gone (2026-12-25)

114 of the 295 B1b instances end at once with "the map's fixed commit is in no B1b worker tree" (seaborn 21, xarray
93): the worker trees that held the maps' fixed commits are gone since Track E (2026-12-19).

- **Run (22 instances):** those whose rebuilt fixed commit (rescore_v232._fixed_commit: base + test patch + reference
  fix, same identity and dates) has the map's own commit id, as the stored callfail replay found (seaborn 6, xarray 16).
  An instance's ablation record is admitted only if, in addition, the default selection on the rebuilt tree (the
  all-on `proviso` entry, proviso-v2.6.2 default) equals the stored default row (Track E, rerun-v2.6.0): the same
  selected set (against Track E's stored R selection) and the same verdict (missed and missed_visible). An instance
  that fails this is "not reproducible: default selection on the rebuilt tree differs from the stored default row";
  its record is kept apart, not merged, and enters no table.
- **Not run (92 instances):** "not reproducible: the map's fixed commit is in no worker tree and the rebuild gives a
  different commit id" (seaborn 15, xarray 77), listed per instance in the report. No further rebuild attempts.
- The report gives, per set (B1 per project, B1b per repository and in all, B3), the instances the ablation covers out
  of those planned.

## 4. B1b pytest instances without their original install (2026-12-25)

The 7 B1b pytest instances end at once in the single lane (14:31Z, and again on its restart at 14:39Z) with
"pytest: the original install's version for <commit> is not unique in uv's cache: []": the editable build that
pytest's original B1b install produced for the instance's fixed commit, from which the version file is written
(valuerts_only._original_version), is no longer in uv's cache.

- **Not run (7 instances):** "not run: the original pytest install for the instance's commit is no longer in uv's
  cache": pytest-dev__pytest-11125, pytest-dev__pytest-11143, pytest-dev__pytest-11148, pytest-dev__pytest-11160,
  pytest-dev__pytest-11178, pytest-dev__pytest-11217, pytest-dev__pytest-8428. No rebuild, no change to uv's cache or
  any environment.
- The B1b merge check accepts three states per instance, and their total must be 295: recorded (a timed-out record
  counts), not reproducible (section 3: the 92, and any of the 22 that fail admission), not run (these 7). The
  coverage section gives the three groups apart, per repository.
- B3's pytest cases do not read uv's cache (B3's code path writes no install files): 3 of its 8 were recorded at
  16:40Z; any B3 case that fails the same way is listed as not run under this rule.

## 5. B3 pytest cases whose base tree is gone (2026-12-26)

The B3 lane ended 5 pytest cases at once (2026-12-25 16:39-16:40Z) with "base commit <X> is in no B3 worker tree":
pytest-dev__pytest-11143 (lite/20250515_codartai), pytest-dev__pytest-11160
(test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022), pytest-dev__pytest-11178 (test/20240728_sweagent_gpt4o),
pytest-dev__pytest-11217 (test/20240820_honeycomb), pytest-dev__pytest-8428 (test/20240820_honeycomb). Their stored base
commit is not an upstream commit: B3 made it (b3.base_tree) from the SWE base commit and the reference test patch, in a
worker tree that is gone; the SWE base commits are in the pytest clone.

- **Rebuild:** in a new worker tree (trees/abl262b3r of the B3 pytest work folder; no existing tree, environment or
  cache changed): the SWE base commit fetched by id from the pytest clone, checked out, cleaned; the reference test
  patch applied; everything added and committed with the base commit's date as author and committer date and
  b3.base_tree's message, as b3.base_tree does (no install).
- **Admission, both conditions:** the rebuilt commit id equals the case's base commit (the map's commit), and the
  default selection on that tree (the all-on `proviso` entry) equals the stored default row (Track E, rerun-v2.6.0):
  the same selected set as Track E's stored A selection, the same missed and missed_visible lists. Otherwise "not
  reproducible" with the reason (commit id differs, or default selection differs); no second try.
- **Time bound:** a case not recorded and admitted when the last other lane has ended is listed as "not run: base
  commit in no B3 worker tree", and the report is written without waiting.
- Lowest priority beside the lanes; the 2 h item limit applies. Test first on one of the 5.
- B3 coverage: recorded, not reproducible and not run, per repository; the total must be 374 items (322 counted
  cases).

## 6. B3 split by sympy instance (user, 2026-12-26)

Recorded before any new lane starts. B3 was the last lane, on sympy (its last repository), projected past the 06:00Z
line (20:14Z check: ~09:15Z to ~12:50Z). The user's go: split B3's remaining sympy cases into extra lanes by whole
instance.

- Runner: research/v2/abl262_b3split.py, run by lanes/abl262_b3split.sh. A queue lists the remaining sympy instances
  (those with a case not done) in the serial order (repository, instance, id). Claims are made one whole instance at
  a time under a lock. The single lane claims from the front, so it keeps its order; a part lane claims from the back.
  An instance is claimed by one lane only, and a case with a record (done, or timed out) in any lane's file is
  skipped, so no case is run twice.
- The single lane is restarted once to take this up: held at its gate between two cases (side.hold), the queue
  written, the lane stopped there and restarted by abl262_lanes.sh (its one restart), as for the B1b split. The
  cases it had recorded stay; the instance it was on stays its own (front of the queue).
- Test, before any new lane: one finished sympy case run again by the part runner in its own tree (abl262s0), its
  record compared with the single lane's stored record, clock fields (at, selection_s) ignored. Not identical: the
  split is dropped and the single lane goes on untouched. The test's result and time are appended below and committed
  before the first new lane starts.
- Lanes: as many as the memory guard allows, at most 6. One at a time, 10 min apart, each only with no memory-guard
  pause, no timing block and MemAvailable >= 11.5 GiB (the user's 6 GiB floor plus one lane's peak, 5.4 GiB measured
  on the single lane, so that a new lane does not itself take free memory under 6 GiB). Once MemAvailable is seen
  under 6 GiB, no further lane is started. Each lane: one CPU, nice 19, idle I/O, MemoryMax 14G, no swap, its own tree
  (trees/abl262s<K>) deleted at its end, restarted once if it fails. The 2-hour item limit applies to every lane
  (abl262_itemlimit.py covers the part lanes).
- One part file per lane (abl262parts/b3-lane<K>.jsonl). The single lane, after its own claims, waits for every part
  lane to end and merges the part files into results/b3/ablation-v2.6.2.jsonl in the serial order, refusing a case
  found in two sources.
- Merge check (as B1b's, in abl262_finish.py): no case with two records; every part record in the merged file; total
  322 counted cases (374 items) across recorded, not reproducible and not run. ABLATION_V262.md is written only after
  it passes.

- Test (2026-12-25T21:02:52Z to 2026-12-25T21:16:19Z): `sympy__sympy-20741::test/20240620_sweagent_claude3.5sonnet` run again by the part runner (abl262_b3split.py check, tree abl262s0): DIFFER (run exit 0, compare exit 1): split dropped, the single lane kept.

- Clock fields (user, 2026-12-26): `at` (when the record was written), `selection_s` (the selection's wall time) and
  `e2e_pct` (100 x (selection_s + test_s) / universe_s, b3.py summary: it carries selection_s). These are ignored when
  a test record is compared with a stored one; every other field must be identical. `selection_cold_s` and
  `e2e_cold_pct` would count the same way; they do not occur in the ablation records.
- The test under this rule (2026-12-26 05:49Z, the test run of 21:02Z-21:16Z, not run again): e2e_pct recomputed from
  that run's selection_s and the stored durations (test_s, identical in both records; universe_s 1467.57 from the
  stored row) gives the record's value in 20 of 20 variants, and the same for the stored record; with the three clock
  fields ignored there are 0 differences. Result: EQUAL. The split goes ahead.
- The report does not present selection_s or e2e_pct from ablation records as timings; where printed they are
  labelled "taken with parallel lanes; not a timing".

## 7. Order-in-file replay: the 23 rebuilt cases (user, 2026-12-26)

Recorded before any of the 23 was to be run. The user's go: after B3, replay the 22 rebuilt B1b instances (section 3)
and pytest-8428 of B3 (section 5) in order-in-file mode, reusing the admitted trees as they are, admitted only if the
default selection on the tree equals the stored default row; a tree that is gone: the case is listed as not run, with no
second rebuild.

- Checked 2026-12-26 before any run: the trees are gone. lanes/abl262_rebuilt.sh and lanes/abl262_b3rebuilt.sh worked
  in one tree each (trees/abl262r, trees/abl262b3r) and deleted it after the run; none of the trees left under
  b1b-mwaskom__seaborn, b1b-pydata__xarray and b3-pytest-dev__pytest is at one of the 23 commits. So all 23 are not run,
  reason "not run: the admitted rebuilt tree is gone (deleted after its ablation run); no second rebuild".
- Coverage in orderinfile_cmp.py, the ablation's three groups: B1b 174 recorded at most, 92 not reproducible, 29 not run
  (22 + the 7 of section 4) = 295; B3 369 recorded at most, 4 not reproducible, 1 not run (pytest-8428) = 374 items. The
  92, the 7 and the 4 keep their reasons. A case in none of the groups is printed as such.
