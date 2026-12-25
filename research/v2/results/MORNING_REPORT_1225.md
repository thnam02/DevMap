# Morning report, 25 December 2026

Scoring rule: missed_visible (visible rule) is the main figure; the original rule is beside it in brackets.
Status as of 04:50Z (earlier versions 01:00Z 7a65e7d3f, 01:20Z 59c98ae3f, 03:10Z 0fd837123). Every decision is in results/NIGHT_WATCH_1221.md with its time.

## Cloud

**The cloud machine can be stopped now.** It has run no job since 02:53Z. Everything is pulled, verified and pushed. The machine has not been stopped; that is yours to do.

| Round | Pairs done | State |
|---|---|---|
| sqlalchemy NameRTS + EkstaP (B1c, tier 3) | 56 of 56 ranks with an ok row | done 02:53Z |
| held-out NameRTS isolation, urllib3 | c0 13, c1 13, c2 12, c3 12 = 50 of 50 | done 23:21Z; merged by its launcher (heldout-urllib3.json 4f5943370, 50 pairs = sum of chunks) |
| held-out NameRTS isolation, the other five | all four chunks exit 0 | done before the night |

**Pulled, verified, pushed:**
- **all of results/b1c:** 33 new files and 1 grown (the PC copy its unchanged start), sha256 equal, one commit each. Left: progress-tools.json, a live progress file that changed during the copy.
- **all six held-out projects' isolation files:** 60 files, sha256 equal, one commit each.

**SCORE_OTHER_TOOLS_20261225:**
- Script 1cabe5320, run once on the cloud at 02:54Z, rc 0; json 89aaeb59f, md fd58beea5; sha256 equal; sent.
- Breaking pairs complete (visible rule, original in brackets):

| Tool | Complete | Breaking pairs |
|---|---|---|
| ValueRTS | 173 (173) | 177 |
| testmon | 161 (146) | 177 |
| traditional rule | 176 | 177 |
| order-in-file | 175 | 177 |
| pytest-impacted default | 135 | 167 |
| pytest-impacted no-dep-files | 134 | 167 |
| EkstaP | 152 | 167 |
| NameRTS | 114 | 147 |

- Not run: pytest-impacted pvlib 53 of 55; EkstaP dask 43 of 58; NameRTS dask 53 of 58 and loguru 57 of 57.

**Cloud result files the PC never had:**
- 2,298 files, 799 MB: trace10, design_audit, set-aside job records, old cloud_equiv runs. These are earlier work, not tonight's rounds.
- Copied, not committed, to ~/proviso-work/cloud-results-1225 in WSL (outside the repo); sha256 equal, 2,298 of 2,298. A stop loses nothing. Whether any belongs in the repo is your call.

**Disk:**
- Crossed 40 GB several times. Each time, finished logs were gzipped and temporary files older than a day removed (all listed in ~/cloud-logs/disk-1224.log).
- The rest is sqlalchemy's coverage maps (scored rows, kept) and /tmp files less than a day old.
- 33 GB free of 484 at the end.

## PC

| Item | State | Commits |
|---|---|---|
| 1. sympy order-in-file replay, one commit per project | done 21:20Z (sympy 50 rows) | pvlib ffa1c6bac, pygments 1343190c1, loguru c2e510ba6, datasette 01219d9d4, sqlglot e68641bb2, pylint 5d91d6ed5, seaborn a847fd168, sympy 67e00acfd |
| 2. ablation with proviso-v2.6.2 | running: B1 pvlib, pygments, loguru, datasette, sqlglot complete; pylint from 04:37Z; ~308 of ~1,290 items (B1 ~620, B1b 295, B3 374) | pvlib b8ef664ea, pygments ac6d4fe0f, loguru 65e30bfd3, datasette bb12b0b83, sqlglot 094cb1b91 (first one-record commits 8057ba2a6, 380909c94, dc7d72018, a32e98caf) |
| 3. rest of the replay | waits for the ablation table to be sent (runner v262_jobs3) | - |
| 4. FRONTIER_20261225.md | done ~03:00Z, sent; reproduces PAPER_NUMBERS_20261224 and SCORE_20261224 | md 46bff41b9, json d7026b9f6 (script 6e03b9c72 first; pytest-impacted rows pulled 138bd3a3f) |
| 4. causes and affected-tests, re-recorded testmon rows | done | CAUSES_ALL_TOOLS 2a65e63fd, AFFECTED_VS_FAILING 019d5f7c2 (script cfd705ef5; old copies 4cc5138e5, c2f055c41) |
| 4. ORDERING.md testmon rows | done | 8a8ee34eb, ordering.json e6093f1da (script cedaa36a8; old copies 45af5c414, 2a1107df3) |
| 4. always-run breakdown | done | ALWAYS_RUN_1225 a3dfd889d (PLAN.md 17 9120b1695, script 93d155216) |
| 4. break-even per project | done | BREAKEVEN_1225 4112140e1 (script e710f9b5a) |
| 4. subprocess toy | done | SUBPROCESS_TOY_20261225 0f2ca0bf7 (script 11ca23bae) |
| 4. TRACKF_RECORDINGS.md additions | done before the night | 4a58fe3bf (script 619ab1d8c; old copy 581a06560) |

## Ablation headline figures (partial)

This is not the table. The ablation is ~16% through B1, so ABLATION_V262.md is not written yet. The figures below are read from the records written so far, on the items the stored v2.5.1 ablation also has.

| Variant switched off | pvlib + pygments (both complete), 204 commit-scenarios: missed (original) | share of test time, new | share, stored v2.5.1 |
|---|---|---|---|
| none (v2.6.2 as released) | 0 (0) | 12.4% | 12.3% |
| import-time snapshot | 2 (2) | 22.6% | 22.6% |
| per-test file records | 0 (0) | 23.4% | 23.2% |
| name index | 0 (0) | 15.6% | 15.4% |
| fallbacks | 0 (0) | 14.7% | 14.5% |
| traditional rule | 0 (0) | 76.8% | 76.8% |

Every other variant: 0 missed, 12.3-12.5%. The fallback parts singly: 9.4-18.6%. The stored ablation records no missed_visible, so old figures are under the original rule only. So far no difference from the stored figures exceeds 0.2 points.

**Pace and estimated finish:**
- ~1.4 min an item on pvlib, ~3 min on pygments, one CPU.
- The whole ablation (~1,185 items left) needs roughly 40 h or more at this pace, so it ends ~27 Dec at the earliest.
- The rest of the replay starts only after it.

## Restarted, left, waiting

**Restarted:**

| What | Cause | Done |
|---|---|---|
| ablation | harness fault: every abl262.py b1 run stopped after its first item (v26_rerun._summary, the progress line, raised KeyError 'check' after the record was written) | fix abl262.py e734965ad (research/, load-tested); runner restarted once as lanes/v262_jobs3.sh 87c327d58; the 4 records written are good and kept |
| urllib3 isolation chunks c1, c2 | memguard's B1C rule stopped them at 19:17-19:18Z to give slots to sqlalchemy's round; their requeue loop lived in the launcher stopped earlier under the cost cut | requeued once from where they stopped |

- **urllib3 c1's job record:** it reads exit -2 "stopped by memguard ... 19:18:06Z", from a stop marker never consumed. Its 13 pairs are complete. The record is kept, and the merged record shows exit 0. c2's stale marker was moved aside first.

**Left:**
- ORDERING_FOLLOWUP.md is not regenerated: it would mix the new testmon rows with old ones (least-change choice).

**Waiting for you:** nothing new.

## Results that contradict the draft

paper/main.tex has placeholders only, so these are checked against the reported numbers.

1. **Already reported before the night:**
   - B1c H2 is significant in the opposite direction (p 0.0214);
   - A2: ValueRTS's share is higher on B1b and B3 after testmon's re-recordings.
2. **New:** ORDERING B3, testmon against ValueRTS within 5% of suite time.
   - Before: 39 / 11, Holm 2.7e-4.
   - Now: 27 / 11, p 0.0139, Holm 0.042.
   - The direction holds and stays under 0.05 after Holm, but the margin is smaller.
   - Recorded; nothing acted on.

## Machine hours overnight (21:20Z to 03:10Z, 5.8 h wall)

Cloud figures are for this report only, not for any timing table.

- **Cloud (one machine, up throughout; idle from 02:53Z):** about 5.8 machine hours. Inside it:
  - sqlalchemy NameRTS/EkstaP: 8 units continuously to ~01:45Z, then tapering to 02:53Z, ~43 unit-hours;
  - urllib3 isolation: c3 ~0.5 h of its run fell in the window, c1 0.83 h, c2 1.39 h.
- **PC (up throughout):** about 5.8 machine hours, all of it on the ablation's one-CPU item lane and the stored-data helpers (nice 19).
