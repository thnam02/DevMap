# Night watch, 2026-12-19/20

The user's rules (2026-12-19, about 19:10Z, until about 03:00Z): Track F and the queue behind it go on without the user;
a problem takes the agreed default, written here, one line per decision with the time (UTC), and the work continues.
Stops only for: a change under src; changing an environment a job uses (or one for a single tool other than by a copy);
anything on Windows, a WSL shutdown or disk compaction; money or credentials; deleting result files or rewriting history.
Queue: 1 Track F to the end; 2 the testmon make-up block (pygments, sqlglot; option a, an environment copy without
httpcore and httpx); 3 paper_checks.py and PAPER_CHECKS.md; 4 the 6 B3 testmon reruns and the remaining NameRTS
isolation runs; 5 the shared trace (side rows first), then both simulations; 6 section 8 and the rest, as agreed.

- 2026-12-19T18:57Z gate3 armed to take over from gate2 at the seaborn->sphinx boundary (hold set; no block interrupted)
- 2026-12-19T18:57Z night_queue.sh started (tmux nightqueue): waits for Track F's end, then make-up block, paper checks, main.window off, trace, after_tag.done
- 2026-12-19T18:57Z testmon make-up: option a (user); the TOOL_ADJUSTMENTS row says so; the import check runs first
- 2026-12-19T18:58Z hb_job.sh started (tmux hbjob): current job and project in HEARTBEAT.txt every 30 min, beside heartbeat.sh (which pushes)
- 2026-12-19T19:08Z trace and simulation scripts committed (trace10.py f0a59334, sim10.py 54efcf77, lane 60e98fa0); not run: they wait in the night queue behind Track F, the make-up block and the paper checks; a smoke test on one row comes first
- 2026-12-19T19:15Z resume (uptime 320558s; last trackf.log line 2026-12-19T18:51:05Z; a block open then is discarded and redone by the gate); gate3 handover hold removed
- 2026-12-19T19:15Z correction: the 19:15Z 'resume' line was not a restart (uptime 3.7 days); nw_resume.sh had removed gate3's handover hold while seaborn's block ran; hold set again at 19:17Z before the boundary, script fixed
- 2026-12-19T19:54Z hb_job.sh fixed: heartbeat.sh rewrites HEARTBEAT.txt every 30 min and erased the job line; the job line is now added right after each rewrite and pushed
- 2026-12-19T23:44Z Track F sqlglot: testmon pre-check failed (testmon not valid: package list differs from its database: {"result": "differs", "packages": 87, "in_env_not_db": ["httpcore 1.0", "httpx 0.29"], "in_db_not_env": [], "python": ["3.12.16", "3.12.16"]}); default: three ValueRTS settings timed, testmon not timed, sqlglot added to the make-up list
- 2026-12-19T23:44Z note on the 23:44Z sqlglot line: sqlglot was already not timed for testmon by the user decision of 2026-12-19 (option 1, audit 364e8a2d); the gate s already-not-timed check ran outside research/v2 and missed it; same outcome (ValueRTS timed, testmon in the make-up block), no new failure
- 2026-12-20T04:54Z resume (uptime 356306s; last trackf.log line 2026-12-20T04:33:51Z; a block open then is discarded and redone by the gate); a Track F hold is set (user 2026-12-20: commit and push Track F rows at the boundary): left as it is
- 2026-12-20T04:54Z correction: the 04:54Z 'resume' line was not a restart; it only saw trackf_push.sh's boundary hold (user request); nw_resume.sh no longer reports holds it leaves alone
- 2026-12-20T04:59Z Track F result files committed at the boundary (user request) and pushed (exit 0); hold removed, Track F goes on
- 2026-12-20T05:01Z Track F boto3 try 1 (04:33-04:58Z): every v2.6.0 and v2.6.0+order selection failed (FileNotFoundError: results/heldout/selection.json missing in the v2.6.0 worktree ~/devmap-v26d; B1 never read it); 0/100 rows complete. Harness fix 0e0c5293 (research/ only, no src, no env): the child reads this checkout results; in place before try 2 timed its first row
- 2026-12-20T07:12Z Track F ended: every project done or recorded (not timed: none); main.window, after_tag.done and the paused loops left to night_queue.sh
- 2026-12-20T07:13Z make-up: environment copy /home/thnam/proviso-work/v2/regen-envs/venv-nohttpx ready (httpx and httpcore not importable; the live venv only read)
- 2026-12-20T07:22Z make-up block done for pygments sqlglot (testmon timed in the environment copy venv-nohttpx)
- 2026-12-20T07:22Z Track F and its make-up block over: the paused side loops continued (standing rule of 2026-12-19)
- 2026-12-20T07:22Z paper checks run (exit 0) and written; the prose of items 1 and 2 is added by hand
- 2026-12-20T07:22Z main.window removed: the B3 testmon reruns and NameRTS's isolation queue start on their own gates
- 2026-12-20T07:25Z paper checks: item 1 first cut B1b ids to 12 characters (41 distinct targets); fixed 03160894 and rerun (186 distinct, 183 agree, 2 differ, 1 not regenerable; 111 of 295 plan entries not regenerated yet); prose of items 1 and 2 written; committed and pushed
- 2026-12-20T07:25Z paper checks: item 1 first cut B1b ids to 12 characters (41 distinct targets); fixed 03160894 and rerun (186 distinct, 183 agree, 2 differ, 1 not regenerable; 111 of 295 plan entries not regenerated yet); prose of items 1 and 2 written; committed and pushed
- 2026-12-20T07:31Z Track F recordings: pvlib v2.5.1 and testmon failed on a harness fault (the recording child named pvlib/tests, moved to tests: fixed 2a7b740b); xarray testmon pytest crashed with signal 11 (stacks cut from the log: whole stderr kept from 1110516e); datasette's v2.5.1 recording 1,431 s to be timed again with per-file times. One quiet block (trackf_rerec.sh), other lanes held at their next boundary
- 2026-12-20T07:56Z disk: C: 14.3 GB free at 07:56Z (19 GB at 07:12Z); the writer is NameRTS isolation (pygments nr-logs/NameBDP_trees +1.5 GB in 45 min), now held by main.window for the re-recording block; its own gate stops at 10 GB, the watch rule is 12 GB projected: checked again before the block releases it
- 2026-12-20T08:19Z user chose: idle miss-causes unit mc-b1b-251 (waiting for the v2.5.1 ablation since 07:22Z, 0.16 s CPU) stopped before its case; its loop paused, continued after the re-recording block
- 2026-12-20T09:08Z Track F recordings timed again (pvlib v2.5.1+testmon, xarray testmon, datasette v2.5.1): exit 0, discarded False None; recordings.jsonl committed, push exit 0; loops continued, other lanes released
- 2026-12-20T09:09Z disk: C: 13.0 GB at 09:10Z; NameRTS isolation (seaborn case started 09:09Z, not stopped mid-case) would take C: under 12 GB; main.window set as a disk hold: its next case waits; for the user (nr-logs hold 33 GB in the four largest folders)
- 2026-12-20T09:24Z datasette re-recording (suite, ValueRTS v2.5.1, testmon) with B1 tmpfs TMPDIR started as one quiet block (user, 2026-12-20); NameRTS isolation stays held (disk hold) until after it
- 2026-12-20T09:35Z user changed the NameRTS release rule (20 GB withdrawn): compression pass after the datasette block, the trace main part before NameRTS, then one case at a time with per-case disk checks (nriso_ctl.sh)
- 2026-12-20T10:23Z trace unit b1b mwaskom__seaborn exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b1b pallets__flask exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b1b pydata__xarray exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b1b pylint-dev__pylint exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b1b pytest-dev__pytest exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b1b sphinx-doc__sphinx exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b3 mwaskom__seaborn exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b3 pallets__flask exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b3 pydata__xarray exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b3 pylint-dev__pylint exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b3 pytest-dev__pytest exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace unit b3 sphinx-doc__sphinx exit 1 (a kill at the side cap or an error): rows written so far kept, the rest recorded as not traced
- 2026-12-20T10:23Z trace side rows done: partial safety tables written (PRECISE_READERS_SAFETY_PARTIAL.md, LINE_LEVEL_SAFETY_PARTIAL.md), to send to the user
- 2026-12-20T10:23Z trace step side exit 0
- 2026-12-20T10:25Z trace: a harness fault of mine (trace10.py could not import cloud_moved.py; 10:23Z) made the 12 remaining B1b/B3 side units (seaborn, flask, xarray, pylint, pytest, sphinx) exit at once with no rows; they were marked done and the side part closed, so the partial safety tables (35352132, 960c22b8) hold the B1 side rows only. Fixed (7d25667b). The 12 markers are kept aside (overnight/trace10.false-done-20261220); those units are traced later (cloud once their check passes). nriso_ctl.sh restarted without the PC trace main part and simulations (cloud work, 953a407c)
- 2026-12-20T11:15Z disk: C: 12.63 GB free at 11:11Z (vhdx log; 11.6 GiB by df), falling about 0.25 GB an hour while the NameRTS seaborn case runs. Not stopped mid-case; the next NameRTS case is already held by nriso_ctl.sh below 12.5 GB (user rule). The cloud copy only reads on the PC. No other writer to pause
- 2026-12-20T12:04Z Track F recordings timed again (b1/datasette:suite,v2.5.1,testmon): exit 0, discarded False None; recordings.jsonl committed, push exit 0; loops continued, other lanes released
- 2026-12-20T12:06Z compression pass done (b1 group and nrisof-seaborn.service case logs): C: 9.66 -> 13.88 GB free; free inside the virtual disk 627.8 -> 631.7 GB; the 9 unattributed sympy logs left
- 2026-12-20T12:06Z night_queue.sh stopped while waiting (not mid-step): the trace main part and the cost simulations are cloud work (user, 2026-12-20)
- 2026-12-20T12:09Z NameRTS case nrisof3-pallets.service done: C: 13.88 GB before, 13.88 GB at its end, 13.88 GB after its logs were compressed; free inside the virtual disk 631.7 / 631.7 / 631.7 GB
- 2026-12-20T12:11Z check 12:11Z: datasette block done cleanly; PC NameRTS isolation complete (nriso_full.done); C: 13.88 GB; night_queue stopped in its wait (cloud work); cloud: trace jobs running and reproducing, 5 large checks rerunning with the 3,600 s limit. No action needed.
- 2026-12-20T12:16Z check 12:15Z: no problem found. Cloud: identity check identical (pvlib, 6 scenarios, side files equal); trace jobs reproducing; 5 large checks and boto3 running. PC idle apart from the watchers. cloud/trace_merge.py written (check mode only, not run in merge).
- 2026-12-20T16:14Z resume (uptime 183s; last trackf.log line 2026-12-20T12:04:37Z; a block open then is discarded and redone by the gate); hb_job: hbjob started
- 2026-12-20T16:42Z trace_pc_rest side unit b1b pylint-dev__pylint exit 0
- 2026-12-20T16:42Z trace_pc_rest side unit b3 pallets__flask exit 0
- 2026-12-20T16:48Z trace_pc_rest side unit b3 pylint-dev__pylint exit 0
- 2026-12-20T17:25Z trace_pc_identity sqlalchemy: early trace marked on the cloud (cond=ids)
- 2026-12-21T01:48Z Track F recordings timed again (b1/datasette:suite): exit 0, discarded False None; recordings.jsonl committed, push exit 0; loops continued, other lanes released
- 2026-12-21T01:48Z datasette suite re-recorded (quiet block); see recordings.jsonl
- 2026-12-21T02:39Z statedeps smoke: case sympy__sympy-23950::verified/20240918_lingma-agent_lingma-swe-gpt-7b exit 1
- 2026-12-21T02:39Z statedeps smoke finished (results/statedeps/rows.jsonl)
- 2026-12-21T02:43Z statedeps variants exit 0
- 2026-12-21T02:48Z statedeps profile exit 0
- 2026-12-21T02:51Z statedeps profile exit 0
- 2026-12-21T03:19Z Track F recordings timed again (b1/datasette:testmon,v2.5.1): exit 0, discarded False None; recordings.jsonl committed, push exit 0; loops continued, other lanes released
- 2026-12-21T05:06Z design_audit PC units finished
- 2026-12-21T06:03Z design_audit PC units finished
- 2026-12-21T06:23Z design_audit PC units finished
