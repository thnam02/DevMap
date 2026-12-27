# B3: the collect-only check bug (sympy), the missed start-up tracebacks (sphinx), and their fixes

Written 2026-12-14 by hand, from the stored B3 rows and the harness code. Updated 2026-12-15 with the outcome.

**What happened.** B3 counts a test file that fails to import or collect after the agent's patch as a regression only under the causal rule (user, 2026-12-06): the file collects at the base, and it fails again on a second attempt, a `pytest --collect-only` run of those files on the patched tree (`b3.collect_text`). If the second attempt collects the files, the failure is called transient and the case runs again; transient twice, the case gets status "harness" and is not counted.

From 2026-12-08, sympy runs without its slow-marked tests through a pytest plugin, `-p noslow` (research/v2/plug/noslow.py). Every test run puts that plugin folder on its path. `collect_text` did not, so for sympy its second attempt always stopped at start-up:

    ImportError: Error importing plugin "noslow": No module named 'noslow'

The output had no "ERROR collecting <file>" line, so every file was read as collected on the second attempt. Every sympy case with a file-level collection failure in its full run therefore ended as "collection failure transient twice". Since 2026-12-08 no sympy case could be counted through a file-level collection failure. The bug affects only sympy, the one repository run with `-p noslow`.

**Cases hit.** Found 2026-12-14 by `research/v2/b3_collectfix.py select`: status "harness", "collection failure transient twice", with the noslow import error in the second attempt of both runs.
- 16 rows on 2026-12-14 10:00Z: the 14 reported first, plus sympy-22098 honeycomb and sympy-21379 SuperCoder2.0, written by B3 while this was being prepared.
- User's decision (2026-12-14): every row that ended on the noslow plugin error is rerun. The selection runs again when B3 has ended, so any later case with the same signature is included.

| Instance | Case | Test files failing in the full run |
|---|---|---|
| sympy-20801 | verified/20250627_agentless_MCTS-Refine-7B | 50 or more (only 50 kept) |
| sympy-24213 | verified/20241016_epam-ai-run-gpt-4o | 96 |
| sympy-23534 | verified/20240920_solver | 8 |
| sympy-21847 | verified/20250807_mini-v1.7.0_gpt-oss-120b | 1 |
| sympy-24909 | test/20240728_sweagent_gpt4o | 50 or more (only 50 kept) |
| sympy-22714 | verified/20250527_amazon.nova-premier-v1.0 | 50 or more (only 50 kept) |
| sympy-24661 | verified/20250110_blackboxai_agent_v1.1 | 1 |
| sympy-24661 | verified/20241212_google_jules_gemini_2.0_flash_experimental | 50 or more (only 50 kept) |
| sympy-24661 | verified/20241106_navie-2-gpt4o-sonnet | 1 |
| sympy-23413 | test/20240820_honeycomb | 7 |
| sympy-23413 | verified/20240728_sweagent_gpt4o | 6 |
| sympy-22456 | verified/20241016_epam-ai-run-gpt-4o | 32 |
| sympy-22456 | verified/20240620_sweagent_claude3.5sonnet | 13 |
| sympy-22402 | test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 | 1 |
| sympy-22098 | test/20240820_honeycomb | see its row |
| sympy-21379 | lite/20240806_SuperCoder2.0 | see its row |

**Not related to the suite timeouts.** A case whose full run exceeds the 3,600 s limit gets "the suite timed out after the patch" and never reaches the file check. None of these cases hit the limit. Two instances have one of each on different cases: sympy-20801 (o3 timed out) and sympy-23534 (emergent timed out).

**The fix** (user, 2026-12-14; applied by lanes/b3_collectfix.sh once B3's last case has finished, so no B3 case ran on two versions):
1. `collect_text` puts the plugin folder on its path (`PL.env(tree, [PL.PLUG])`), as every test run does.
2. `collect_text` raises when pytest ends before collecting: no collection summary, or exit 3 or 4. A start-up, plugin, usage or internal error is therefore never read as "collected"; the case's row gets status "error" with the reason.

Nothing else in b3.py changes for this bug; each change is one commit.

**Selftest before any rerun** (b3_collect_check.py): the check alone, on the fastest hit case (sympy-20801 MCTS-Refine-7B) and on one counted non-sympy file-level case (sphinx-10451 opendevin), before and after the fix, with a fail-loud test (a plugin that does not exist must raise).

**Reruns.** The hit rows go to results/b3/superseded.jsonl, each verbatim with a "superseded" key giving the time and reason. Their cases then run again as ordinary B3 cases, under every existing rule:
- fixed order and environment locks;
- noslow;
- 3,600 s limit and the sympy memory cap;
- guards;
- deadline 2026-12-18T00:00Z.

The instance's testmon, NameRTS and EkstaP set-ups are reused, as b3.py reuses them; its plain run and ValueRTS map run again. The second window waits until the reruns end.

## The sphinx start-up rows (user, 2026-12-14)

**What happened.** Two sphinx cases were given status "harness" on 2026-12-06: "patched run produced no outcomes ... not a collection failure".
- sphinx-9602 verified/20250726_mini-v1.0.0_gemini-2.5-pro: the patch's `SyntaxError: invalid syntax` in sphinx/util/typing.py.
- sphinx-10757 test/20240620_sweagent_claude3.5sonnet: a circular import of `SphinxTransform` that the patch caused, raised as `Error importing plugin "sphinx.testing.fixtures"`.

In both, the patch stops pytest at start-up, which the existing rule counts as a session-level collection failure caused by the patch. `collect_stage` recognised a start-up failure only by the "Traceback (most recent call last)" header. The harness keeps the last 50 lines of a run with no outcomes, and these tracebacks are longer, so the header was cut off and the runs were read as "not a collection failure".

**The 2026-12-06 decision is reversed for these two rows only**, because the reason for it was wrong: the patch did stop pytest at start-up.

**The change** (one commit of b3.py, applied by the same job after B3's last case): `collect_stage` also recognises a traceback by its frame lines (`File "...", line N`). Nothing else changes, and the exception on the last line is still required.

**Selftest** (collect_stage_check.py, results/b3/collect_stage_check.json, b9408cd5): the old and new `collect_stage` and `session_cause` were applied to all 40 stored B3 outputs of patched runs with no outcomes.
- Only the two sphinx rows change: from no stage to "start-up" on both attempts, so caused under the causal rule.
- The one counted start-up case, pytest-11143 codartai, gives the same answer.

**Rerun.** Both rows go to superseded.jsonl with the reason, then run again as the non-sympy phase ran them: 1,800 s limit, MemoryMax 4G, every other rule unchanged.

**For the paper.** B3's sympy cases with a file-level collection failure were first lost to a harness bug in the causal re-check, and were then run again with the check fixed. Two sphinx cases whose patch stopped pytest at start-up were excluded because the kept output had lost the traceback header; they were run again with the start-up test fixed. The counts before and after the reruns are below.

## Outcome

Scoring: the visible rule (missed_visible) is the main scoring, with the original rule (missed) beside it.

Figures are from research/v2/collectfix_outcome.py (2c3e464d) on the rows after the reruns, which ended 2026-12-15 05:02Z.

**Selftest** (2026-12-14 16:43Z):
- **sympy-20801 MCTS-Refine-7B:** after the fix, all 105 files still fail to collect. Before the fix, the call ended on the noslow import error and read all 105 as collected.
- **sphinx-10451 opendevin (counted control):** 15 files fail to collect before and after the fix, the same answer.
- **Fail-loud test:** both raised.

**Reruns:** 18 of 18 have a new row.
- All 18 are status ok and reproduced.
- The 16 sympy cases are file-level collection failures; the 2 sphinx cases are session-level collection failures (start-up).
- Every worker exited 0.

| | before the reruns | after |
|---|---|---|
| sympy: ok / harness / reproduced | 124 / 16 / 107 | 140 / 0 / 123 |
| sympy: reproduced through a file-level collection failure | 0 | 16 |
| sphinx: ok / harness / reproduced | 128 / 2 / 82 | 130 / 0 / 84 |
| B3 (449 cases): ok / harness / reproduced | 425 / 18 / 356 | 443 / 0 / 374 |

**Tools on the 18 rerun cases** (cases with at least one missed failing test):

| Tool | visible rule (main) | original rule |
|---|---|---|
| ValueRTS (proviso) | 4 of 18 | 4 of 18 |
| testmon | 15 of 18 | 16 of 18 |
| NameRTS | 4 of 18 | 5 of 18 |
| EkstaP | 0 of 18 | 0 of 18 |
| traditional | 0 of 18 | 0 of 18 |
| run-all | 0 of 18 | 0 of 18 |
| TDAD | 0 of 2 | 2 of 2 |

TDAD ran on only 2 of the 18 cases.

**MISS_CAUSES (user, 2026-12-14):**
- The same missing plugin path in miss_causes.py is fixed (320d8374) and copied into the v2.5 and v2.5.1 checkouts.
- The 3 B1 sympy records it had read as "file fails to collect" were moved to sympy/misscause/superseded.jsonl. Their regeneration (unit mc-sympy, 2026-12-15 05:02Z) wrote only one of them:
  - **4a092029634b:** now a real collection failure. At that pair's changed state, test_qs.py imports `_initialize_first_polynomial`, which the change removed from sympy.ntheory.qs.
  - **8fcd3ac17435, d5d4d8e4ddf2:** not regenerated. The unit was killed at its 2 GB limit (05:08:38Z, peak 2.0 GB) as the second record started.
- The job then committed MISS_CAUSES.md (40db2e02) from the records that exist: 28 B1 pairs instead of 30, with the two pairs left out rather than shown with their wrong cause.
- Because the run does not fit the 2 GB side limit, it waits for the v2.5.1 ablation, as before (mc_side.sh cfc3bab3, overnight/mc_side.over2g), until the user decides.
