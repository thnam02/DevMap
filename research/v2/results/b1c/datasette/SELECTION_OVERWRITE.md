# datasette: step-4 selection files overwritten (22 December 2026), cause, fix, rerun

**What happened.** The NameRTS/EkstaP round ("nrek", `B1C_ROUND=nrek`) ran on datasette ranks 0-20 on the cloud
between 22 December 20:25Z and 20:33Z. Each run wrote its files (`S_selections.json`, `F_selections.json`,
`config_excluded.json`, the NameRTS and EkstaP caches) into `PL.WORK/b1/ID12`, the folder of the pair's step-4
(ValueRTS + testmon) run. 46 step-4 selection files of ranks 0-20 no longer match the sha256 their step-4 rows hold;
every other project's files match (checked against every row, 22 December). There is no other copy. The step-4 rows
themselves were not touched.

**Cause.** `b1c_tools.py` gave a later round its own output folder (`PL.WORK/b1c-ROUND/ID12`), but only the copied map
and the round's new test runs went there: B1's `b1.run_pair` (unchanged B1 code) writes every file of a pair to
`PL.WORK/b1/ID12`, whatever folder the caller has in mind. In the step-4 round the two folders are the same, so this
did not show until a later round ran. The round's rows also reported "ok" while NameRTS and EkstaP had failed to
start inside them (separate fault, not fixed yet).

**Fix (harness, `research/v2/b1c_tools.py`, committed 23 December 2026).** A later round runs with `PL.WORK` set to its
own root (`PL.WORK/b1c-ROUND`), so `run_pair`'s folder is `PL.WORK/b1c-ROUND/b1/ID12`; the step-4 folder's listing
(size and modification time of every file) is taken before and after the run, and any change makes the row an error.
The later rounds stay off (`~/cloud-queue/b1ct.rounds` empty since 22 December 20:30:10Z) until this fix and the
NameRTS/EkstaP start-up fault are smoke-tested on a B1 pair.

**Rerun (user, 23 December 2026).** The 21 pairs (ranks 0-20) run again for every tool that ran on them: their
ValueRTS + testmon rows are kept and marked superseded (`results/b1c/datasette/tools_superseded.jsonl`, 21 lines of
23 December ~02:38Z, with the reason), and the cloud scheduler reruns those pairs; the later rounds' rows on them
(`more.jsonl` before 22 December 20:35Z, `tools-nrek.jsonl`) were never counted and will be superseded by the later
rounds' runs after the new step-4 rows. Nothing is deleted.
