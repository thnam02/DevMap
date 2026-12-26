# Morning report, 26 Dec 2026 (05:50Z)

Main scoring rule: missed_visible (visible rule); the original rule beside it where a figure is given.

## Deadline items (everything on eval-pc by 26 Dec 13:00Z)

| # | Item | State |
|---|---|---|
| 1 | Ablation lanes and ABLATION_V262.md | Running. B1 12/12 projects and B1b done; B3 321 of 374, the last lane, projected ~12:45Z. The report is written by the finisher only after every lane's finished mark and the merge checks; not written yet |
| 2 | STATS_FINAL.md | Done: d74cd8cea (script eba22653b, json 69281ae59) |
| 3 | AUDIT_1225.md | Done: 767104bcc (script ba96fb56a / a330e4bae) |
| 4a | ORDERING_FOLLOWUP | Done: ORDERING_FOLLOWUP.md a71a220d2, json 2901386ed (wrapper 643110344; old copies 0e202f338, 45e35e659) |
| 4b | Order-in-file replay | Not started: queued after the ablation (v262.resume once ABLATION_V262.md is written) |
| 4c | Cause-file update | Not started: what it should hold is not written down; asked |
| 4d | Older cloud file list | Not started: same; asked |

If B3 is still running at 13:00Z, what exists is pushed and item 1 is reported with how far it got.

## Ablation coverage so far

| Set | Recorded | Not reproducible | Not run | Planned |
|---|---|---|---|---|
| B1 (12 projects) | 608 | 0 | 0 | 608 |
| B1b | 196 (incl. 22 exact rebuilds) | 92 | 7 (pytest: original install not in uv's cache) | 295 |
| B3 | 321 so far (+1 admitted rebuilt pytest case, merged when the lane ends) | 4 (pytest rebuilt commit id differs) | 0 | 374 items / 322 counted cases |

- No item has hit the 2 h limit in any lane.
- B1b was split by repository (sympy part lane; test EQUAL on flask); merged with no instance in two sources
  (d017db35d, 91a670cf2).
- The 5 rebuilt B3 pytest cases (plan section 5): pytest-8428 admitted; 11143, 11160, 11178, 11217 not reproducible
  (the rebuilt commit id differs from the stored base commit).
- B3 split by sympy instance (plan section 6, user's go 26 Dec): the test on one finished case gave DIFFER, so the
  split was dropped and the single lane kept (c1fcb878e). The only differing field is e2e_pct, which contains the
  selection's wall time (b3.py line 938); selected sets, missed and missed_visible were identical. Open question:
  does e2e_pct count as a clock field?

## Results that contradict the draft (recorded, not acted on)

- STATS_FINAL: B1 end-to-end ValueRTS vs testmon no longer significant (Holm p 0.9275; medians 23.6% vs 20.0%).
- ORDERING_FOLLOWUP: B3 test-level McNemar p 0.039 -> 0.070 (labelled not the declared comparison; Holm p for
  reference 0.078 -> 0.125). B1b stays significant (2.98e-08 -> 1.45e-04).

## Machines

- PC: one lane running (one CPU), MemAvailable ~20 GiB, C: 48 GB free; no failure overnight.
- Cloud: unreachable since 25 Dec 05:15Z (ssh connect timeout at every check); nothing run there.

## Deadline report (13:00Z; written 13:45Z, late)

This replaces the state column above.

| # | Item | State |
|---|---|---|
| 1 | Ablation lanes and ABLATION_V262.md | Done: 53e9b468b (summary f5c0ef0e3, json 1b40ecb4a). B1 608/608; B1b 196 + 92 not reproducible + 7 not run = 295; B3 370 + 4 not reproducible = 374 items (322/322 counted cases) |
| 2 | STATS_FINAL.md | Done: d74cd8cea |
| 3 | AUDIT_1225.md | Done: 767104bcc |
| 4a | ORDERING_FOLLOWUP | Done: a71a220d2 |
| 4b | Order-in-file replay | Not done. B1 (12 projects) and the 6 held-out projects done; B1b at item 221 of 295 (100 rows, 121 without a row); B3 not started. Continues |
| 4c | Cause-file update | Done: CAUSES_ALL_TOOLS.md 9170a7f66 |
| 4d | Older cloud file list | Done: CLOUD_FILES_UNPULLED_1226.md 0c39f303d |
