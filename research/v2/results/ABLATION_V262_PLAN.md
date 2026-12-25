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
