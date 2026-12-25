# Morning report, 25 December 2026

Scoring rule: missed_visible (visible rule) is the main figure; the original rule is beside it in brackets.
Status as of 01:00Z. Every decision is in results/NIGHT_WATCH_1221.md with its time.

## Cloud

**The cloud machine cannot be stopped yet.** sqlalchemy's NameRTS/EkstaP round is still running.

| Round | Pairs done | State |
|---|---|---|
| sqlalchemy NameRTS + EkstaP (B1c, tier 3) | 39 of 56 ranks with an ok row (00:44Z) | running, 8 at a time, ~65 min a wave; last wave starts ~01:45Z, ends ~02:50Z |
| held-out NameRTS isolation, urllib3 | c0 13, c1 13, c2 12, c3 12 = 50 of 50 | done 23:21Z; merged by its launcher (heldout-urllib3.json 4f5943370, 50 pairs = sum of chunks) |
| held-out NameRTS isolation, the other five | all four chunks exit 0 | done before the night |

- **Pulled, verified, pushed:**
  - all six held-out projects' isolation files, 60 in all, had never been on the PC; sha256 equal to the cloud, one commit each;
  - sqlalchemy tools-nrek.jsonl is pulled as it grows (sha256 equal; latest 24ab7109b).
- **After sqlalchemy's round:**
  - pull every B1c project's later-round files, which FRONTIER needs (dask more.jsonl is not yet on the PC);
  - SCORE_OTHER_TOOLS_20261225.md, once, all 12 projects (script 1cabe5320, tested);
  - FRONTIER's real run (script 6e03b9c72, tested);
  - then "the cloud machine can be stopped now" is written here and sent.
- **Disk:**
  - crossed 40 GB three times; each time finished logs were gzipped and temporary files older than a day removed (all listed in ~/cloud-logs/disk-1224.log);
  - the space is sqlalchemy's round itself: about 718 MB of coverage map per pair (maps of scored rows, kept) and day-young /tmp files;
  - 40 GB free at 00:44Z, may reach ~30 GB of 484 by the round's end.

## PC

| Item | State | Commits |
|---|---|---|
| 1. sympy order-in-file replay, one commit per project | done 21:20Z (sympy 50 rows) | pvlib ffa1c6bac, pygments 1343190c1, loguru c2e510ba6, datasette 01219d9d4, sqlglot e68641bb2, pylint 5d91d6ed5, seaborn a847fd168, sympy 67e00acfd |
| 2. ablation with proviso-v2.6.2 | running: B1 pvlib 50/50, pygments 43/52, loguru, datasette and sqlglot 1 each; 96 of ~1,290 items (B1 ~620, B1b 295, B3 374) | pvlib 8057ba2a6 then b8ef664ea; pygments 380909c94; loguru dc7d72018; datasette a32e98caf |
| 3. rest of the replay | waits for the ablation table to be sent (runner v262_jobs3) | - |
| 4. FRONTIER_20261225.md | script committed and tested; real run after sqlalchemy's round is pulled | 6e03b9c72; pytest-impacted rows pulled 138bd3a3f |
| 4. causes and affected-tests, re-recorded testmon rows | done | CAUSES_ALL_TOOLS 2a65e63fd, AFFECTED_VS_FAILING 019d5f7c2 (script cfd705ef5; old copies 4cc5138e5, c2f055c41) |
| 4. ORDERING.md testmon rows | done | 8a8ee34eb, ordering.json e6093f1da (script cedaa36a8; old copies 45af5c414, 2a1107df3) |
| 4. always-run breakdown | done | ALWAYS_RUN_1225 a3dfd889d (PLAN.md 17 9120b1695, script 93d155216) |
| 4. break-even per project | done | BREAKEVEN_1225 4112140e1 (script e710f9b5a) |
| 4. subprocess toy | done | SUBPROCESS_TOY_20261225 0f2ca0bf7 (script 11ca23bae) |
| 4. TRACKF_RECORDINGS.md additions | done before the night | 4a58fe3bf (script 619ab1d8c; old copy 581a06560) |

## Ablation headline figures (partial)

This is not the table. The ablation is ~7% through B1, so ABLATION_V262.md is not written yet. The figures below are read from the records written so far, on the items the stored v2.5.1 ablation also has.

| Variant switched off | pvlib + pygments, 186 commit-scenarios: missed (original) | share of test time, new | share, stored v2.5.1 |
|---|---|---|---|
| none (v2.6.2 as released) | 0 (0) | 12.4% | 12.2% |
| import-time snapshot | 2 (2) | 22.5% | 22.5% |
| per-test file records | 0 (0) | 21.4% | 21.2% |
| name index | 0 (0) | 15.6% | 15.5% |
| fallbacks | 0 (0) | 14.5% | 14.3% |
| traditional rule | 0 (0) | 74.6% | 74.6% |

Every other variant: 0 missed, 12.2-12.4%. The fallback parts singly: 9.7-18.3%. So far no difference from the stored figures exceeds 0.2 points.

**Pace and estimated finish:**
- ~1.4 min an item on pvlib, ~3 min on pygments, one CPU.
- The whole ablation (~1,190 items left) needs roughly 40 h or more at this pace, so it ends ~27 Dec at the earliest.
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

## Machine hours overnight (21:20Z to 01:00Z, 3.7 h wall)

Cloud figures are for this report only, not for any timing table.

- **Cloud (one machine, up throughout):** about 3.7 machine hours. Inside it:
  - sqlalchemy NameRTS/EkstaP: 8 units continuously, ~29 unit-hours;
  - urllib3 isolation: c3 ~0.5 h of its run fell in the window, c1 0.83 h, c2 1.39 h.
- **PC (up throughout):** about 3.7 machine hours, all of it on the ablation's one-CPU item lane and the stored-data helpers (nice 19).
