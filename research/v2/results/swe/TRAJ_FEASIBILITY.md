# B3 extension: can the agents' trajectories say whether they ran the tests their patch broke?

Written 2026-11-29 20:33Z by `research/v2/traj_feasibility.py` (read-only: no test run, B3 not started). Store: the public `swe-bench-submissions` bucket over HTTPS (no credentials), `trajs/` beside `logs/`; mini-swe-agent submissions under `bash-only/`. The submitted patch is read from each trajectory (`info.submission`); B3's own patch files are not on this PC.

## 1. Trajectories per submission (our cases)

| Split / submission | Our cases | Trajectory found for | Format | Size of those trajectories | Notes |
|---|---|---|---|---|---|
| test/20240728_sweagent_gpt4o | 57 | 57 | SWE-agent trajectory JSON (.traj) (57) | 21.3 MB | `test/20240728_sweagent_gpt4o/trajs/` |
| test/20240620_sweagent_claude3.5sonnet | 43 | 43 | SWE-agent trajectory JSON (.traj) (43) | 17.1 MB | `test/20240620_sweagent_claude3.5sonnet/trajs/` |
| test/20250227_sweagent-claude-3-7-20250219 | 18 | 18 | SWE-agent trajectory JSON (.traj) (18) | 156.1 MB | `test/20250227_sweagent-claude-3-7-20250219/trajs/` |
| verified/20240728_sweagent_gpt4o | 5 | 5 | SWE-agent trajectory JSON (.traj) (5) | 1.3 MB | `verified/20240728_sweagent_gpt4o/trajs/` |
| verified/20240620_sweagent_claude3.5sonnet | 2 | 2 | SWE-agent trajectory JSON (.traj) (2) | 0.6 MB | `verified/20240620_sweagent_claude3.5sonnet/trajs/` |
| lite/20240728_sweagent_gpt4o | 1 | 1 | SWE-agent trajectory JSON (.traj) (1) | 0.1 MB | `lite/20240728_sweagent_gpt4o/trajs/` |
| verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20 | 5 | 5 | SWE-agent trajectory JSON (.traj) (5) | 32.6 MB | `bash-only/20250720_mini-v0.0.0-gpt-4o-2024-11-20/trajs/` |
| verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct | 4 | 4 | SWE-agent trajectory JSON (.traj) (4) | 3.7 MB | `bash-only/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct/trajs/` |
| verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct | 4 | 4 | SWE-agent trajectory JSON (.traj) (4) | 2.2 MB | `bash-only/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct/trajs/` |
| verified/20250726_mini-v1.0.0_gemini-2.0-flash | 4 | 0 | - | 0.0 MB | no trajs/ prefix; metadata.yaml trajs: s3://swe-bench-submissions/bash-only/20250726_mini-v1.0.0_gemini-2.0-flash/trajs |
| verified/20250726_mini-v1.0.0_gemini-2.5-pro | 4 | 4 | mini-swe-agent messages JSON (.traj.json) (4) | 0.6 MB | `bash-only/20250726_mini-v1.0.0_gemini-2.5-pro/trajs/` |
| verified/20250807_mini-v1.7.0_gpt-oss-120b | 4 | 4 | mini-swe-agent messages JSON (.traj.json) (4) | 0.6 MB | `bash-only/20250807_mini-v1.7.0_gpt-oss-120b/trajs/` |
| verified/20250807_mini-v1.7.0_gpt-5-nano | 3 | 3 | mini-swe-agent messages JSON (.traj.json) (3) | 0.3 MB | `bash-only/20250807_mini-v1.7.0_gpt-5-nano/trajs/` |
| verified/20250726_mini-v1.0.0_gemini-2.5-flash | 2 | 2 | mini-swe-agent messages JSON (.traj.json) (2) | 0.2 MB | `bash-only/20250726_mini-v1.0.0_gemini-2.5-flash/trajs/` |
| verified/20250726_mini-v1.0.0_o3-2025-04-16 | 2 | 2 | mini-swe-agent messages JSON (.traj.json) (2) | 0.1 MB | `bash-only/20250726_mini-v1.0.0_o3-2025-04-16/trajs/` |
| verified/20250822_mini-v1.9.1_glm-4.5 | 2 | 2 | mini-swe-agent messages JSON (.traj.json) (2) | 0.4 MB | `bash-only/20250822_mini-v1.9.1_glm-4.5/trajs/` |
| verified/20251201_mini-v1.17.1_glm-4.6 | 2 | 2 | mini-swe-agent messages JSON (.traj.json) (2) | 0.9 MB | `bash-only/20251201_mini-v1.17.1_glm-4.6/trajs/` |
| verified/20251124_mini-v1.16.0_claude-opus-4-5-20251101 | 1 | 1 | mini-swe-agent messages JSON (.traj.json) (1) | 0.4 MB | `bash-only/20251124_mini-v1.16.0_claude-opus-4-5-20251101/trajs/` |
| verified/20251209_mini-v1.17.2_devstral-small-2512 | 1 | 1 | mini-swe-agent messages JSON (.traj.json) (1) | 0.4 MB | `bash-only/20251209_mini-v1.17.2_devstral-small-2512/trajs/` |
| verified/20251210_mini-v1.17.2_kimi-k2-thinking | 1 | 1 | mini-swe-agent messages JSON (.traj.json) (1) | 0.4 MB | `bash-only/20251210_mini-v1.17.2_kimi-k2-thinking/trajs/` |
| test/20240820_honeycomb | 44 | 0 | - | 0.0 MB | `test/20240820_honeycomb/trajs/` |
| test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022 | 24 | 0 | - | 0.0 MB | `test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022/trajs/` |
| test/20250131_amazon-q-developer-agent-20241202-dev | 21 | 0 | - | 0.0 MB | `test/20250131_amazon-q-developer-agent-20241202-dev/trajs/` |
| test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 | 14 | 0 | - | 0.0 MB | `test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022/trajs/` |
| test/20251027_salesforce_SAGE | 8 | 8 | mini-swe-agent messages JSON (.traj.json) (8) | 2.0 MB | `test/20251027_salesforce_SAGE/trajs/` |
| verified/20241120_artemis_agent | 7 | 0 | - | 0.0 MB | `verified/20241120_artemis_agent/trajs/` |
| verified/20240918_lingma-agent_lingma-swe-gpt-72b | 5 | 0 | - | 0.0 MB | `verified/20240918_lingma-agent_lingma-swe-gpt-72b/trajs/` |
| verified/20240918_lingma-agent_lingma-swe-gpt-7b | 5 | 0 | - | 0.0 MB | `verified/20240918_lingma-agent_lingma-swe-gpt-7b/trajs/` |
| verified/20241001_nfactorial | 5 | 0 | - | 0.0 MB | `verified/20241001_nfactorial/trajs/` |
| verified/20241125_enginelabs | 5 | 0 | - | 0.0 MB | `verified/20241125_enginelabs/trajs/` |
| lite/20250515_codartai | 5 | 0 | - | 0.0 MB | `lite/20250515_codartai/trajs/` |
| test/20250605_atlassian-rovo-dev | 5 | 0 | - | 0.0 MB | `test/20250605_atlassian-rovo-dev/trajs/` |
| verified/20240820_epam-ai-run-gpt-4o | 4 | 0 | - | 0.0 MB | `verified/20240820_epam-ai-run-gpt-4o/trajs/` |
| verified/20241002_lingma-agent_lingma-swe-gpt-7b | 4 | 0 | - | 0.0 MB | `verified/20241002_lingma-agent_lingma-swe-gpt-7b/trajs/` |
| verified/20250110_blackboxai_agent_v1.1 | 4 | 0 | - | 0.0 MB | `verified/20250110_blackboxai_agent_v1.1/trajs/` |
| lite/20240725_opendevin_codeact_v1.8_claude35sonnet | 3 | 3 | SWE-agent trajectory JSON (.traj) (3) | 0.9 MB | `lite/20240725_opendevin_codeact_v1.8_claude35sonnet/trajs/` |
| verified/20240820_honeycomb | 3 | 0 | - | 0.0 MB | `verified/20240820_honeycomb/trajs/` |
| verified/20240920_solver | 3 | 0 | - | 0.0 MB | `verified/20240920_solver/trajs/` |
| verified/20241016_epam-ai-run-gpt-4o | 3 | 0 | - | 0.0 MB | `verified/20241016_epam-ai-run-gpt-4o/trajs/` |
| verified/20241023_emergent | 3 | 3 | SWE-agent trajectory JSON (.traj) (3) | 1.3 MB | `verified/20241023_emergent/trajs/` |
| lite/20241128_SWE-Fixer_Qwen2.5-7b-retriever_Qwen2.5-72b-editor_20241128 | 3 | 0 | - | 0.0 MB | `lite/20241128_SWE-Fixer_Qwen2.5-7b-retriever_Qwen2.5-72b-editor_20241128/trajs/` |
| verified/20241212_google_jules_gemini_2.0_flash_experimental | 3 | 0 | - | 0.0 MB | `verified/20241212_google_jules_gemini_2.0_flash_experimental/trajs/` |
| verified/20250520_openhands_devstral_small | 3 | 0 | - | 0.0 MB | `verified/20250520_openhands_devstral_small/trajs/` |
| verified/20250527_amazon.nova-premier-v1.0 | 3 | 0 | - | 0.0 MB | `verified/20250527_amazon.nova-premier-v1.0/trajs/` |
| test/20251219_sonar-foundation-agent_claude-opus-4-5 | 3 | 0 | - | 0.0 MB | `test/20251219_sonar-foundation-agent_claude-opus-4-5/trajs/` |
| verified/20240612_MASAI_gpt4o | 2 | 0 | - | 0.0 MB | `verified/20240612_MASAI_gpt4o/trajs/` |
| lite/20240811_gru | 2 | 0 | - | 0.0 MB | `lite/20240811_gru/trajs/` |
| lite/20240829_Isoform | 2 | 2 | SWE-agent trajectory JSON (.traj) (2) | 8.2 MB | `lite/20240829_Isoform/trajs/` |
| verified/20240924_solver | 2 | 0 | - | 0.0 MB | `verified/20240924_solver/trajs/` |
| lite/20240925_hyperagent_lite1 | 2 | 0 | - | 0.0 MB | `lite/20240925_hyperagent_lite1/trajs/` |
| lite/20241016_IBM-SWE-1.0 | 2 | 0 | - | 0.0 MB | `lite/20241016_IBM-SWE-1.0/trajs/` |
| verified/20241105_nfactorial | 2 | 0 | - | 0.0 MB | `verified/20241105_nfactorial/trajs/` |
| lite/20241117_moatless_claude-3.5-sonnet-20241022 | 2 | 0 | - | 0.0 MB | `lite/20241117_moatless_claude-3.5-sonnet-20241022/trajs/` |
| verified/20241125_marscode-agent-dev | 2 | 0 | - | 0.0 MB | `verified/20241125_marscode-agent-dev/trajs/` |
| verified/20241128_SWE-Fixer_Qwen2.5-7b-retriever_Qwen2.5-72b-editor_20241128 | 2 | 0 | - | 0.0 MB | `verified/20241128_SWE-Fixer_Qwen2.5-7b-retriever_Qwen2.5-72b-editor_20241128/trajs/` |
| lite/20241203_KortixAI-AgentPress-sonnet-20241022 | 2 | 0 | - | 0.0 MB | no trajs/ prefix; metadata.yaml trajs: s3://swe-bench-submissions/lite/20241203_KortixAI-AgentPress-sonnet-20241022/trajs |
| lite/20241208_gru | 2 | 0 | - | 0.0 MB | `lite/20241208_gru/trajs/` |
| verified/20241212_epam-ai-run-claude-3-5-sonnet | 2 | 2 | SWE-agent trajectory JSON (.traj) (2) | 0.2 MB | `verified/20241212_epam-ai-run-claude-3-5-sonnet/trajs/` |
| verified/20250112_ugaiforge | 2 | 0 | - | 0.0 MB | `verified/20250112_ugaiforge/trajs/` |
| verified/20250117_wandb_programmer_o1_crosscheck5 | 2 | 0 | - | 0.0 MB | `verified/20250117_wandb_programmer_o1_crosscheck5/trajs/` |
| verified/20250120_Bracket | 2 | 0 | - | 0.0 MB | `verified/20250120_Bracket/trajs/` |
| verified/20250122_autocoderover-v2.1-claude-3-5-sonnet-20241022 | 2 | 0 | - | 0.0 MB | `verified/20250122_autocoderover-v2.1-claude-3-5-sonnet-20241022/trajs/` |
| lite/20250207_aegis_o3mini | 2 | 0 | - | 0.0 MB | `lite/20250207_aegis_o3mini/trajs/` |
| lite/20250214_agentless_lite_o3_mini | 2 | 0 | - | 0.0 MB | `lite/20250214_agentless_lite_o3_mini/trajs/` |
| verified/20250214_agentless_lite_o3_mini | 2 | 0 | - | 0.0 MB | `verified/20250214_agentless_lite_o3_mini/trajs/` |
| verified/20250627_agentless_MCTS-Refine-7B | 2 | 0 | - | 0.0 MB | `verified/20250627_agentless_MCTS-Refine-7B/trajs/` |
| verified/20250725_sweagent_devstral_small_2507 | 2 | 0 | - | 0.0 MB | `verified/20250725_sweagent_devstral_small_2507/trajs/` |
| verified/20250806_SWE-Exp_DeepSeek-V3 | 2 | 0 | - | 0.0 MB | `verified/20250806_SWE-Exp_DeepSeek-V3/trajs/` |
| lite/20240612_MASAI_gpt4o | 1 | 0 | - | 0.0 MB | `lite/20240612_MASAI_gpt4o/trajs/` |
| lite/20240723_marscode-agent-dev | 1 | 0 | - | 0.0 MB | no trajs/ prefix; metadata.yaml trajs: null |
| lite/20240806_SuperCoder2.0 | 1 | 0 | - | 0.0 MB | `lite/20240806_SuperCoder2.0/trajs/` |
| lite/20240808_RepoGraph_gpt4o | 1 | 1 | SWE-agent trajectory JSON (.traj) (1) | 0.2 MB | `lite/20240808_RepoGraph_gpt4o/trajs/` |
| verified/20240824_gru | 1 | 0 | - | 0.0 MB | `verified/20240824_gru/trajs/` |
| lite/20240908_infant_gpt4o | 1 | 0 | - | 0.0 MB | `lite/20240908_infant_gpt4o/trajs/` |
| verified/20241002_lingma-agent_lingma-swe-gpt-72b | 1 | 0 | - | 0.0 MB | `verified/20241002_lingma-agent_lingma-swe-gpt-72b/trajs/` |
| verified/20241007_nfactorial | 1 | 0 | - | 0.0 MB | `verified/20241007_nfactorial/trajs/` |
| verified/20241016_composio_swekit | 1 | 0 | - | 0.0 MB | `verified/20241016_composio_swekit/trajs/` |
| verified/20241022_tools_claude-3-5-haiku | 1 | 0 | - | 0.0 MB | `verified/20241022_tools_claude-3-5-haiku/trajs/` |
| verified/20241025_composio_swekit | 1 | 0 | - | 0.0 MB | `verified/20241025_composio_swekit/trajs/` |
| verified/20241030_nfactorial | 1 | 0 | - | 0.0 MB | `verified/20241030_nfactorial/trajs/` |
| verified/20241106_navie-2-gpt4o-sonnet | 1 | 0 | - | 0.0 MB | `verified/20241106_navie-2-gpt4o-sonnet/trajs/` |
| lite/20241111_codeshelltester_gpt4o | 1 | 0 | - | 0.0 MB | `lite/20241111_codeshelltester_gpt4o/trajs/` |
| verified/20241113_nebius-search-open-weight-models-11-24 | 1 | 0 | - | 0.0 MB | `verified/20241113_nebius-search-open-weight-models-11-24/trajs/` |
| lite/20241117_reproducedRG_gpt4o | 1 | 0 | - | 0.0 MB | `lite/20241117_reproducedRG_gpt4o/trajs/` |
| lite/20241202_agentless-1.5_claude-3.5-sonnet-20241022 | 1 | 0 | - | 0.0 MB | `lite/20241202_agentless-1.5_claude-3.5-sonnet-20241022/trajs/` |
| verified/20241202_amazon-q-developer-agent-20241202-dev | 1 | 0 | - | 0.0 MB | `verified/20241202_amazon-q-developer-agent-20241202-dev/trajs/` |
| lite/20241207_kodu_sonnet_v1 | 1 | 0 | - | 0.0 MB | `lite/20241207_kodu_sonnet_v1/trajs/` |
| lite/20241220_PatchKitty-0.9_claude-3.5-sonnet-20241022 | 1 | 0 | - | 0.0 MB | `lite/20241220_PatchKitty-0.9_claude-3.5-sonnet-20241022/trajs/` |
| lite/20250104_patched_codes_claude-3.5-sonnet-20241022 | 1 | 0 | - | 0.0 MB | `lite/20250104_patched_codes_claude-3.5-sonnet-20241022/trajs/` |
| lite/20250111_moatless_deepseek_v3 | 1 | 0 | - | 0.0 MB | `lite/20250111_moatless_deepseek_v3/trajs/` |
| lite/20250114_moatless_claude-3.5-sonnet-20241022 | 1 | 0 | - | 0.0 MB | no trajs/ prefix; metadata.yaml trajs: s3://swe-bench-submissions/lite/20250114_moatless_claude-3.5-sonnet-20241022/trajs |
| verified/20250203_openhands_4x_scaled | 1 | 0 | - | 0.0 MB | `verified/20250203_openhands_4x_scaled/trajs/` |
| verified/20250206_agentscope | 1 | 0 | - | 0.0 MB | `verified/20250206_agentscope/trajs/` |
| verified/20250226_swerl_llama3_70b | 1 | 0 | - | 0.0 MB | `verified/20250226_swerl_llama3_70b/trajs/` |
| verified/20250228_epam-ai-run-claude-3-5-sonnet | 1 | 1 | SWE-agent trajectory JSON (.traj) (1) | 0.3 MB | `verified/20250228_epam-ai-run-claude-3-5-sonnet/trajs/` |
| verified/20250306_SWE-Fixer_Qwen2.5-7b-retriever_Qwen2.5-72b-editor | 1 | 0 | - | 0.0 MB | `verified/20250306_SWE-Fixer_Qwen2.5-7b-retriever_Qwen2.5-72b-editor/trajs/` |
| lite/20250310_codefuse-cgm | 1 | 0 | - | 0.0 MB | `lite/20250310_codefuse-cgm/trajs/` |
| verified/20250405_amazon-q-developer-agent-20250405-dev | 1 | 0 | - | 0.0 MB | `verified/20250405_amazon-q-developer-agent-20250405-dev/trajs/` |
| verified/20250410_cortexa | 1 | 0 | - | 0.0 MB | `verified/20250410_cortexa/trajs/` |
| verified/20250511_sweagent_lm_32b | 1 | 1 | SWE-agent trajectory JSON (.traj) (1) | 5.5 MB | `verified/20250511_sweagent_lm_32b/trajs/` |
| verified/20250519_devlo | 1 | 0 | - | 0.0 MB | `verified/20250519_devlo/trajs/` |
| verified/20250522_tools_claude-4-opus | 1 | 0 | - | 0.0 MB | `verified/20250522_tools_claude-4-opus/trajs/` |
| verified/20250528_patchpilot_Co-PatcheR | 1 | 0 | - | 0.0 MB | `verified/20250528_patchpilot_Co-PatcheR/trajs/` |
| verified/20250616_Skywork-SWE-32B | 1 | 0 | - | 0.0 MB | `verified/20250616_Skywork-SWE-32B/trajs/` |
| verified/20250616_Skywork-SWE-32B+TTS_Bo8 | 1 | 0 | - | 0.0 MB | `verified/20250616_Skywork-SWE-32B+TTS_Bo8/trajs/` |
| lite/20250619_KGCompass_claude-3.5-sonnet-20241022 | 1 | 1 | SWE-agent trajectory JSON (.traj) (1) | 0.0 MB | `lite/20250619_KGCompass_claude-3.5-sonnet-20241022/trajs/` |
| verified/20250629_deepswerl_r2eagent | 1 | 0 | - | 0.0 MB | `verified/20250629_deepswerl_r2eagent/trajs/` |
| verified/20250629_deepswerl_r2eagent_tts | 1 | 0 | - | 0.0 MB | `verified/20250629_deepswerl_r2eagent_tts/trajs/` |
| verified/20250715_qodo_command | 1 | 0 | - | 0.0 MB | `verified/20250715_qodo_command/trajs/` |
| verified/20250728_zai_glm4-5 | 1 | 0 | - | 0.0 MB | `verified/20250728_zai_glm4-5/trajs/` |
| lite/20250901_entroPO_R2E_QwenCoder30BA3B | 1 | 0 | - | 0.0 MB | `lite/20250901_entroPO_R2E_QwenCoder30BA3B/trajs/` |
| verified/20250901_entroPO_R2E_QwenCoder30BA3B | 1 | 0 | - | 0.0 MB | `verified/20250901_entroPO_R2E_QwenCoder30BA3B/trajs/` |
| lite/20250911_isea_claude-3.5-sonnet-20241022 | 1 | 0 | - | 0.0 MB | `lite/20250911_isea_claude-3.5-sonnet-20241022/trajs/` |
| verified/20250930_zai_glm4-6 | 1 | 0 | - | 0.0 MB | `verified/20250930_zai_glm4-6/trajs/` |
| verified/20251110_frogboss-32b | 1 | 0 | - | 0.0 MB | `verified/20251110_frogboss-32b/trajs/` |
| verified/20251110_frogmini-14b | 1 | 0 | - | 0.0 MB | `verified/20251110_frogmini-14b/trajs/` |

Of 449 cases, 183 have a trajectory in the store; 183 in a format this parser reads (SWE-agent `.traj` or mini-swe-agent messages), 0.26 GB.

## 2-3. 20 cases parsed and classified

Classes: (a) no test command after the last edit; (b) tested, no broken test among the tests run; (c) a broken test ran and failed and the agent still submitted; (d) cannot tell.

| Case | Submission | Steps | Last edit (step, how) | Test commands after it | Broken tests seen (status) | Class | Reason |
|---|---|---|---|---|---|---|---|
| sympy__sympy-24213 #1 | 20240728_sweagent_gpt4o | 14 | 6 (edit) | none | none | (a) | no test command after the last edit (ran its own scripts: reproduce.py) |
| mwaskom__seaborn-2846 #1 | 20240620_sweagent_claude3.5sonnet | 37 | 35 (edit) | none | none | (a) | no test command after the last edit |
| mwaskom__seaborn-2979 #2 | 20240728_sweagent_gpt4o | 32 | 29 (edit) | none | none | (a) | no test command after the last edit |
| mwaskom__seaborn-2979 #0 | 20250227_sweagent-claude-3-7-20250 | 27 | 16 (str_replace) | none | none | (a) | no test command after the last edit (ran its own scripts: comprehensive_test.py, edge_cases.py, pr_example.py, verify_fix.py) |
| sympy__sympy-22456 #2 | 20240620_sweagent_claude3.5sonnet | 35 | 32 (edit) | 33: `python sympy/codegen/tests/test_string_invariance.py` → sympy/codegen/tests/test_string_invariance.py | none | (b) | test commands after the last edit target other tests only |
| pydata__xarray-7393 #2 | 20240728_sweagent_gpt4o | 64 | 62 (edit) | none | none | (a) | no test command after the last edit |
| pydata__xarray-4966 #3 | 20250720_mini-v0.0.0-Llama-4-Maver | 21 | 14 (shell) | 15: `python test_unsigned_attribute.py` → test_unsigned_attribute.py | none | (b) | test commands after the last edit target other tests only |
| sphinx-doc__sphinx-9591 #1 | 20250720_mini-v0.0.0-Llama-4-Scout | 18 | 15 (shell) | none | none | (a) | no test command after the last edit |
| pydata__xarray-6721 #0 | 20250720_mini-v0.0.0-gpt-4o-2024-1 | 20 | 16 (shell) | none | none | (a) | no test command after the last edit (ran its own scripts: test_chunks.py) |
| pydata__xarray-7229 #4 | 20250726_mini-v1.0.0_gemini-2.5-fl | 45 | 40 (shell) | none | none | (a) | no test command after the last edit (ran its own scripts: reproduce_issue.py) |
| sympy__sympy-21379 #3 | 20250726_mini-v1.0.0_gemini-2.5-pr | 86 | 84 (shell) | none | none | (a) | no test command after the last edit |
| sphinx-doc__sphinx-9591 #4 | 20250726_mini-v1.0.0_o3-2025-04-16 | 43 | None (-) | none | none | (d) | no edit to a file of the submitted patch could be located (edits through shell commands: 1) |
| sphinx-doc__sphinx-10435 #4 | 20250807_mini-v1.7.0_gpt-5-nano | 13 | None (-) | none | none | (d) | no edit to a file of the submitted patch could be located (edits through shell commands: 1) |
| pydata__xarray-6992 #3 | 20250807_mini-v1.7.0_gpt-oss-120b | 11 | 6 (shell) | 8: `pytest -q xarray/tests/test_dataset.py::test_repr` → xarray/tests/test_dataset.py::test_repr<br>9: `pytest -q xarray/tests/test_dataset.py -k repr` → xarray/tests/test_dataset.py | none | (d) | step 9: broken test's file targeted, but the output shows no result for it |
| pylint-dev__pylint-8898 #1 | 20250822_mini-v1.9.1_glm-4.5 | 42 | 39 (shell) | 40: `python test_backward_compatibility.py` → test_backward_compatibility.py | none | (b) | test commands after the last edit target other tests only |
| sphinx-doc__sphinx-9602 #1 | 20251124_mini-v1.16.0_claude-opus- | 105 | None (-) | 99: `git diff setup.py tox.ini` → setup.py<br>100: `git checkout setup.py tox.ini` → setup.py | none | (d) | no edit to a file of the submitted patch found |
| pydata__xarray-6744 #3 | 20251201_mini-v1.17.1_glm-4.6 | 114 | 108 (shell) | 111: `python test_comprehensive.py` → test_comprehensive.py | none | (b) | test commands after the last edit target other tests only |
| sympy__sympy-21379 #1 | 20251209_mini-v1.17.2_devstral-sma | 108 | 104 (shell) | none | none | (a) | no test command after the last edit (ran its own scripts: demonstrate_fix.py, final_test.py) |
| mwaskom__seaborn-3187 #4 | 20251210_mini-v1.17.2_kimi-k2-thin | 78 | 75 (shell) | none | none | (a) | no test command after the last edit (ran its own scripts: final_comprehensive_test.py) |
| sphinx-doc__sphinx-9658 #2 | 20250511_sweagent_lm_32b | 76 | 49 (str_replace) | none | none | (a) | no test command after the last edit (ran its own scripts: reproduce.py) |

Counts: (a) 12, (b) 4, (c) 0, (d) 4.

## 4. Group (b): do the tools select the broken tests on that patch? (existing B3 rows)

| Case | Submission | Broken tests | Proviso v2.3 | NameRTS |
|---|---|---|---|---|
| sympy__sympy-22456 #2 | 20240620_sweagent_claude3.5sonnet | 3 | selects 3 of 3 reproduced broken tests | no B3 row |
| pydata__xarray-4966 #3 | 20250720_mini-v0.0.0-Llama-4-Maver | 8 | selects 8 of 8 reproduced broken tests | selects 8 of 8 reproduced broken tests |
| pylint-dev__pylint-8898 #1 | 20250822_mini-v1.9.1_glm-4.5 | 1 | selects 1 of 1 reproduced broken tests | selects 1 of 1 reproduced broken tests |
| pydata__xarray-6744 #3 | 20251201_mini-v1.17.1_glm-4.6 | 2 | selects 2 of 2 reproduced broken tests | selects 2 of 2 reproduced broken tests |

## 5. Reliability and effort

- Edits located in 17 of 20 cases. Editor commands (`edit N:M` on the open file, `str_replace_editor`) are exact; edits through shell commands (`sed -i`, redirections, heredocs, Python writing files) are matched by pattern and their target is not always readable: 3 cases have such commands after the last located edit.
- Test commands are recognised by pattern in free text (pytest, `python -m pytest/unittest`, tox, runtests, bin/test, a direct `python` run of a test file); a test run inside a Python one-liner or a script the agent wrote is not recognised, and scratch scripts named test_*.py are counted as test-file runs.
- Outputs: 0 cases have a truncated output in a test command after the last edit. A broken test counts as seen only if its name appears in that output; quiet runs (dots only) and summaries give no per-test result, which puts such cases in (d).
- sympy's broken tests are bare function names; their file is looked up in the repository clone at the base commit (git grep), and a name defined in several files stays ambiguous.
- (c) needs care: `submitted (exit_cost)` is an automatic submission when the agent ran out of budget, not a decision to submit a failing patch; the exit status is given in each reason.

- Effort for all usable cases (183): download 0.26 GB from the public store; parsing takes seconds per case; the share in (d) here (4 of 20) needs reading by hand, a few minutes each. No test runs are needed for classes (a) to (c); (b) uses the existing B3 rows.

