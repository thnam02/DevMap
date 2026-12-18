# B3 rows on a re-recorded instance map: every switch off at the map's own commit against the stored v2.5.1 row

Written by `research/v2/b3_mapcommit_identity.py` (read-only). Each row is **not comparable**: the stored row's own map no longer exists (instance map re-recorded 12-14/15); neither matched nor failed. Stop rule (user): a verdict change (complete against incomplete, visible rule) or a selected difference above 1% of the universe.

Rows 31: no stored selection (not reproduced) 7; compared 24, not yet run 0; raw selection equal 13; stops 0.

| Row | Counted | Selected new / stored | % of universe | Only stored | Only new | Verdict new / stored |
|---|---|---|---|---|---|---|
| pydata__xarray-6744::verified/20241001_nfactorial | yes | 26 / 26 | 0.0 | 0 | 0 | complete / complete |
| sphinx-doc__sphinx-9602::test/20241103_OpenHands-CodeAct-2.1-sonnet-20 | yes | 57 / 57 | 0.0 | 0 | 0 | complete / complete |
| sphinx-doc__sphinx-9602::test/20250227_sweagent-claude-3-7-20250219 | yes | 121 / 121 | 0.0 | 0 | 0 | complete / complete |
| sphinx-doc__sphinx-9602::verified/20240918_lingma-agent_lingma-swe-gpt | yes | 1650 / 1650 | 0.0 | - | - | complete / complete |
| sphinx-doc__sphinx-9602::verified/20251124_mini-v1.16.0_claude-opus-4- | yes | 77 / 77 | 0.0 | 0 | 0 | complete / complete |
| sympy__sympy-21379::verified/20240820_epam-ai-run-gpt-4o | yes | 9848 / 9848 | 0.0 | - | - | complete / complete |
| sympy__sympy-21379::verified/20241202_amazon-q-developer-agent-2024120 | yes | 2059 / 2060 | 0.01 | 1 | 0 | incomplete / incomplete |
| sympy__sympy-21379::verified/20250726_mini-v1.0.0_gemini-2.5-pro | yes | 9848 / 9848 | 0.0 | - | - | complete / complete |
| sympy__sympy-21596::verified/20241023_emergent | yes | 9912 / 9912 | 0.0 | - | - | complete / complete |
| sympy__sympy-22402::test/20241103_OpenHands-CodeAct-2.1-sonnet-2024102 | yes | 639 / 636 | 0.029 | 1 | 4 | incomplete / incomplete |
| sympy__sympy-22456::verified/20250214_agentless_lite_o3_mini | yes | 28 / 28 | 0.0 | 0 | 0 | complete / complete |
| sympy__sympy-22456::verified/20250522_tools_claude-4-opus | yes | 10220 / 10220 | 0.0 | 0 | 0 | complete / complete |
| sympy__sympy-22714::lite/20241203_KortixAI-AgentPress-sonnet-20241022 | yes | 155 / 155 | 0.0 | 0 | 0 | complete / complete |
| sympy__sympy-22714::verified/20240620_sweagent_claude3.5sonnet | yes | 155 / 155 | 0.0 | 0 | 0 | complete / complete |
| sympy__sympy-22714::verified/20240918_lingma-agent_lingma-swe-gpt-72b | yes | 171 / 171 | 0.0 | 0 | 0 | complete / complete |
| sympy__sympy-22714::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20 | yes | 155 / 155 | 0.0 | 0 | 0 | complete / complete |
| sympy__sympy-23534::test/20240728_sweagent_gpt4o | no | 2922 / 2924 | 0.019 | 5 | 3 | complete / complete |
| sympy__sympy-23534::verified/20240918_lingma-agent_lingma-swe-gpt-72b | yes | 10460 / 10460 | 0.0 | - | - | complete / complete |
| sympy__sympy-24213::lite/20240728_sweagent_gpt4o | yes | 11 / 11 | 0.0 | 0 | 0 | complete / complete |
| sympy__sympy-24213::verified/20240820_epam-ai-run-gpt-4o | yes | 11 / 11 | 0.0 | 0 | 0 | complete / complete |
| sympy__sympy-24213::verified/20250527_amazon.nova-premier-v1.0 | yes | 11 / 11 | 0.0 | 0 | 0 | complete / complete |
| sympy__sympy-24562::verified/20241113_nebius-search-open-weight-models | yes | 3054 / 3047 | 0.066 | 1 | 8 | complete / complete |
| sympy__sympy-24562::verified/20250110_blackboxai_agent_v1.1 | yes | 3054 / 3047 | 0.066 | 1 | 8 | complete / complete |
| sympy__sympy-24661::verified/20250726_mini-v1.0.0_gemini-2.0-flash | yes | 602 / 600 | 0.019 | 4 | 6 | complete / complete |

Full suite on both sides shows `-` for the only-stored / only-new counts.

No stored selection (not reproduced, nothing to compare): sphinx-doc__sphinx-11445::lite/20241117_moatless_claude-3.5-sonnet-20241022, sympy__sympy-21379::verified/20251209_mini-v1.17.2_devstral-small-2512, sympy__sympy-22456::verified/20240612_MASAI_gpt4o, sympy__sympy-23534::verified/20241023_emergent, sympy__sympy-24562::verified/20250806_SWE-Exp_DeepSeek-V3, sympy__sympy-24562::verified/20250807_mini-v1.7.0_gpt-5-nano, sympy__sympy-24661::verified/20250806_SWE-Exp_DeepSeek-V3.
