# B4a population listing: summary of counts

Summary of `population.json`, written by `b4a_pop.py list` (commit c85a3081, rule results/b4a/RULE.md addendum A6 (09b1aa7; A6.1 amended b3e336b)) at 2026-12-11T14:54:08Z. Source: results/swe/regressions.jsonl (p2p_failed_genuine not empty) x the public swe-bench-submissions store's trajs/ listing, read 2026-12-11.

- File: `population.json`, 20,628,188 bytes, sha256 `6087dcc69cc87d36d638c209dc1ee2843bc664fd45fad1c6107a41ed2df2df62`.
- Kept outside git at `~/proviso-work/v2/swe/trajs/population/population.json` (beside the session store, outside the repository), for the artifact later. `results/b4a/population.json` is a symlink to it, excluded from git locally.

Raw rows on the 8 repositories: 7081; with a genuine broken test (A6.1): 6912; log artifacts left out: 642; cases: 6270. Columns count cases (one regressing patch of one instance by one submission). "Readable" = a session file in a format the rule reads (.traj / .traj.json). "Already downloaded" = readable and already in the B4a core download.

### By repository

| Repository | Cases | Publish a session | Readable (.traj / .traj.json) | Publish, not readable | Publish none | Already downloaded |
|---|---|---|---|---|---|---|
| sympy__sympy | 2639 | 2337 | 919 | 1418 | 302 | 49 |
| pytest-dev__pytest | 755 | 669 | 236 | 433 | 86 | 1 |
| pydata__xarray | 773 | 679 | 227 | 452 | 94 | 39 |
| psf__requests | 534 | 493 | 206 | 287 | 41 | 0 |
| sphinx-doc__sphinx | 1007 | 876 | 164 | 712 | 131 | 20 |
| pylint-dev__pylint | 419 | 377 | 156 | 221 | 42 | 14 |
| pallets__flask | 57 | 47 | 21 | 26 | 10 | 4 |
| mwaskom__seaborn | 86 | 78 | 19 | 59 | 8 | 10 |
| **all** | 6270 | 5556 | 1948 | 3608 | 714 | 137 |

### By framework

| Framework | Cases | Publish a session | Readable (.traj / .traj.json) | Publish, not readable | Publish none | Already downloaded |
|---|---|---|---|---|---|---|
| SWE-agent | 873 | 851 | 813 | 38 | 22 | 86 |
| mini-swe-agent | 820 | 743 | 743 | 0 | 77 | 34 |
| Salesforce SAGE | 75 | 75 | 67 | 8 | 0 | 4 |
| emergent | 58 | 58 | 58 | 0 | 0 | 3 |
| epam-ai-run | 211 | 211 | 54 | 157 | 0 | 3 |
| OpenHands (OpenDevin) | 419 | 419 | 41 | 378 | 0 | 3 |
| RepoGraph | 27 | 27 | 27 | 0 | 0 | 1 |
| autose_mixed | 27 | 27 | 27 | 0 | 0 | 0 |
| KGCompass | 26 | 26 | 26 | 0 | 0 | 1 |
| Isoform | 44 | 44 | 25 | 19 | 0 | 2 |
| dars_agent_claude_3.5_sonnet_deepseek_r1 | 22 | 22 | 22 | 0 | 0 | 0 |
| Lingxi | 19 | 19 | 19 | 0 | 0 | 0 |
| OrcaLoca | 17 | 17 | 17 | 0 | 0 | 0 |
| Live-SWE-agent | 9 | 9 | 9 | 0 | 0 | 0 |
| honeycomb | 339 | 339 | 0 | 339 | 0 | 0 |
| Lingma Agent | 210 | 210 | 0 | 210 | 0 | 0 |
| nFactorial | 172 | 172 | 0 | 172 | 0 | 0 |
| Amazon Q Developer | 170 | 170 | 0 | 170 | 0 | 0 |
| Agentless | 157 | 101 | 0 | 101 | 56 | 0 |
| AutoCodeRover | 142 | 142 | 0 | 142 | 0 | 0 |
| Gru | 128 | 128 | 0 | 128 | 0 | 0 |
| Composio SWE-Kit | 111 | 0 | 0 | 0 | 111 | 0 |
| SWE-Fixer | 99 | 0 | 0 | 0 | 99 | 0 |
| Rovo Dev | 96 | 96 | 0 | 96 | 0 | 0 |
| Solver | 96 | 96 | 0 | 96 | 0 | 0 |
| Anthropic tools scaffold | 88 | 88 | 0 | 88 | 0 | 0 |
| Skywork-SWE | 85 | 85 | 0 | 85 | 0 | 0 |
| MASAI_gpt4o | 82 | 82 | 0 | 82 | 0 | 0 |
| Artemis | 75 | 75 | 0 | 75 | 0 | 0 |
| CodeShell | 74 | 74 | 0 | 74 | 0 | 0 |
| devlo | 67 | 67 | 0 | 67 | 0 | 0 |
| Moatless Tools | 66 | 51 | 0 | 51 | 15 | 0 |
| Sonar Foundation Agent | 57 | 57 | 0 | 57 | 0 | 0 |
| hyperagent_lite1 | 57 | 57 | 0 | 57 | 0 | 0 |
| Blackbox AI | 52 | 0 | 0 | 0 | 52 | 0 |
| IBM-SWE-1.0 | 49 | 49 | 0 | 49 | 0 | 0 |
| AppMap Navie | 46 | 46 | 0 | 46 | 0 | 0 |
| entroPO | 46 | 46 | 0 | 46 | 0 | 0 |
| frog (frogboss/frogmini) | 46 | 46 | 0 | 46 | 0 | 0 |
| infant_gpt4o | 42 | 0 | 0 | 0 | 42 | 0 |
| MarsCode Agent | 41 | 38 | 0 | 38 | 3 | 0 |
| ExpeRepair | 40 | 0 | 0 | 0 | 40 | 0 |
| DeepSWE (R2E-Gym agent) | 39 | 39 | 0 | 39 | 0 | 0 |
| codartai | 38 | 38 | 0 | 38 | 0 | 0 |
| Augment Agent | 35 | 15 | 0 | 15 | 20 | 0 |
| Bracket | 35 | 35 | 0 | 35 | 0 | 0 |
| Nebius search | 35 | 35 | 0 | 35 | 0 | 0 |
| PatchPilot | 35 | 0 | 0 | 0 | 35 | 0 |
| amazon.nova-premier-v1.0 | 35 | 35 | 0 | 35 | 0 | 0 |
| Refact Agent | 31 | 31 | 0 | 31 | 0 | 0 |
| reproducedRG_gpt4o | 31 | 0 | 0 | 0 | 31 | 0 |
| SuperCoder2.0 | 30 | 30 | 0 | 30 | 0 | 0 |
| aegis_o3mini | 29 | 29 | 0 | 29 | 0 | 0 |
| PatchKitty-0.9_claude-3.5-sonnet-20241022 | 26 | 0 | 0 | 0 | 26 | 0 |
| SWE-Exp_DeepSeek-V3 | 26 | 26 | 0 | 26 | 0 | 0 |
| TRAE | 26 | 26 | 0 | 26 | 0 | 0 |
| Z.ai GLM | 25 | 25 | 0 | 25 | 0 | 0 |
| CodeFuse | 23 | 11 | 0 | 11 | 12 | 0 |
| google_jules_gemini_2.0_flash_experimental | 23 | 23 | 0 | 23 | 0 | 0 |
| Prometheus | 22 | 20 | 0 | 20 | 2 | 0 |
| enginelabs | 22 | 22 | 0 | 22 | 0 | 0 |
| swe-rizzo_claude37 | 22 | 0 | 0 | 0 | 22 | 0 |
| globant_codefixer_agent | 21 | 21 | 0 | 21 | 0 | 0 |
| isea_claude-3.5-sonnet-20241022 | 21 | 21 | 0 | 21 | 0 | 0 |
| Cortexa | 20 | 20 | 0 | 20 | 0 | 0 |
| KortixAI-AgentPress-sonnet-20241022 | 19 | 0 | 0 | 0 | 19 | 0 |
| agentscope | 19 | 0 | 0 | 0 | 19 | 0 |
| Codev | 18 | 18 | 0 | 18 | 0 | 0 |
| aime_coder | 18 | 18 | 0 | 18 | 0 | 0 |
| codestory_midwit_claude-3-5-sonnet_swe-search | 18 | 18 | 0 | 18 | 0 | 0 |
| patched_codes_claude-3.5-sonnet-20241022 | 18 | 18 | 0 | 18 | 0 | 0 |
| JoyCode | 17 | 17 | 0 | 17 | 0 | 0 |
| kodu_sonnet_v1 | 16 | 16 | 0 | 16 | 0 | 0 |
| zencoder_ai | 16 | 16 | 0 | 16 | 0 | 0 |
| wandb_programmer_o1_crosscheck5 | 13 | 13 | 0 | 13 | 0 | 0 |
| qodo_command | 12 | 12 | 0 | 12 | 0 | 0 |
| ugaiforge | 11 | 0 | 0 | 0 | 11 | 0 |
| ACoder | 10 | 10 | 0 | 10 | 0 | 0 |
| Warp | 9 | 9 | 0 | 9 | 0 | 0 |
| harness_ai | 7 | 7 | 0 | 7 | 0 | 0 |
| swerl_llama3_70b | 7 | 7 | 0 | 7 | 0 | 0 |
| bloop | 6 | 6 | 0 | 6 | 0 | 0 |
| learn_by_interact_claude3.5 | 6 | 6 | 0 | 6 | 0 | 0 |
| **all** | 6270 | 5556 | 1948 | 3608 | 714 | 137 |

### By session format (cases that publish a session)

| Format | Cases | Readable |
|---|---|---|
| JSON | 1827 | 0 |
| SWE-agent trajectory JSON (.traj) | 1122 | 1122 |
| log text | 840 | 0 |
| mini-swe-agent messages JSON (.traj.json) | 584 | 584 |
| text | 398 | 0 |
| SWE-agent trajectory JSON (.traj); log text; other (.patch); other (.pred); other (.yaml) | 159 | 159 |
| other () | 96 | 0 |
| Markdown | 83 | 0 |
| SWE-agent trajectory JSON (.traj); log text; other (.pred); other (.yaml) | 76 | 76 |
| other (.diff); other (.logs) | 75 | 0 |
| JSON; other (.diff) | 69 | 0 |
| JSON; other (.diff); other (.py) | 55 | 0 |
| JSON; JSONL; log text; other (.yaml) | 49 | 0 |
| JSONL | 46 | 0 |
| other (.yaml) | 35 | 0 |
| JSON; JSONL; other (.diff) | 18 | 0 |
| JSON; text | 17 | 0 |
| SWE-agent trajectory JSON (.traj); other (.pred); other (.yaml) | 5 | 5 |
| SWE-agent trajectory JSON (.traj); other (.patch); other (.pred); other (.yaml) | 2 | 2 |

Comparison pool (A6.4, before the report check): 2795 (instance, framework) cells, 9511 readable sessions of non-regressing patches of the same instances; by framework: mini-swe-agent 4381, SWE-agent 2066, Salesforce SAGE 778, epam-ai-run 450, KGCompass 343, Live-SWE-agent 335, Lingxi 325, emergent 283, OrcaLoca 106, Isoform 98, RepoGraph 96, dars_agent_claude_3.5_sonnet_deepseek_r1 86, OpenHands (OpenDevin) 82, autose_mixed 82.
