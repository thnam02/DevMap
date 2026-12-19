# Rows where v2.6.0 default selects fewer tests than every switch off (Track E)

Written 2026-12-19T04:46:22Z by `research/v2/v26_fewer.py` (user, 2026-12-19). Every Track E row and scenario, counted or not. Removed: tests the check (every switch off, tagged src) selects and v2.6.0 does not. Failing: the row's confirmed failing tests (the same set under both rules). Switch: each switch alone that selects fewer than off in Track C's per-switch records, where Track C ran the row; else not known.

Scenario rows compared: b1 1216, heldout 600, b1b 270, b3 278. Rows with fewer: 35; with a removed failing test: 1, of them not a whole-session failure: 0.

## By project

| Bench | Project | Rows with fewer | Tests removed (sum) | Median removed | Rows with a removed failing test (whole-session) | Switch (Track C rows) |
|---|---|---|---|---|---|---|
| b1b | pydata__xarray | 1 | 14 | 14 | 0 (0) | –; not known 1 |
| b1b | pylint-dev__pylint | 19 | 4072 | 206 | 0 (0) | F1 11, none alone 1; not known 7 |
| b3 | pylint-dev__pylint | 14 | 2684 | 212 | 1 (1) | F1 2; not known 12 |
| heldout | s3transfer | 1 | 2 | 2 | 0 (0) | –; not known 1 |

## Every row

| Bench | Project | Row | Sc | Counted | Removed | Removed failing | v2.6.0 misses more (visible / original) | Whole-session | Switch |
|---|---|---|---|---|---|---|---|---|---|
| heldout | s3transfer | e4c1f404a22e | F | yes | 2 | 0 | 0 / 0 |  | not known |
| b1b | pydata__xarray | pydata__xarray-5731 | R | no | 14 | 0 | 0 / 0 |  | not known |
| b1b | pylint-dev__pylint | pylint-dev__pylint-4330 | R | yes | 156 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-4339 | R | yes | 166 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-4421 | R | yes | 166 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-4492 | R | yes | 165 | 0 | 0 / 0 |  | none alone |
| b1b | pylint-dev__pylint | pylint-dev__pylint-4516 | R | yes | 161 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-4551 | R | yes | 161 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-4604 | R | yes | 194 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-4661 | R | yes | 164 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-4858 | R | yes | 214 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-5175 | R | yes | 219 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-5201 | R | yes | 200 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-5231 | R | yes | 212 | 0 | 0 / 0 |  | F1 |
| b1b | pylint-dev__pylint | pylint-dev__pylint-5595 | R | no | 206 | 0 | 0 / 0 |  | not known |
| b1b | pylint-dev__pylint | pylint-dev__pylint-5613 | R | no | 206 | 0 | 0 / 0 |  | not known |
| b1b | pylint-dev__pylint | pylint-dev__pylint-5730 | R | no | 297 | 0 | 0 / 0 |  | not known |
| b1b | pylint-dev__pylint | pylint-dev__pylint-5839 | R | no | 285 | 0 | 0 / 0 |  | not known |
| b1b | pylint-dev__pylint | pylint-dev__pylint-5951 | R | no | 279 | 0 | 0 / 0 |  | not known |
| b1b | pylint-dev__pylint | pylint-dev__pylint-6059 | R | no | 309 | 0 | 0 / 0 |  | not known |
| b1b | pylint-dev__pylint | pylint-dev__pylint-6196 | R | no | 312 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-4339::test/20250131_amazon-q-developer-agent-20241202-dev | A | yes | 152 | 0 | 0 / 0 |  | F1 |
| b3 | pylint-dev__pylint | pylint-dev__pylint-4339::test/20250227_sweagent-claude-3-7-20250219 | A | yes | 152 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-4339::test/20251219_sonar-foundation-agent_claude-opus-4-5 | A | yes | 154 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-4492::test/20240620_sweagent_claude3.5sonnet | A | yes | 163 | 163 | 0 / 163 | yes | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-4492::test/20240728_sweagent_gpt4o | A | yes | 165 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-4669::test/20240820_honeycomb | A | yes | 193 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-4970::verified/20240820_honeycomb | A | yes | 205 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-4970::verified/20250627_agentless_MCTS-Refine-7B | A | yes | 214 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-5175::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022 | A | no | 219 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-5175::test/20250227_sweagent-claude-3-7-20250219 | A | no | 219 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-5231::test/20240620_sweagent_claude3.5sonnet | A | yes | 212 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-5231::test/20240820_honeycomb | A | yes | 212 | 0 | 0 / 0 |  | F1 |
| b3 | pylint-dev__pylint | pylint-dev__pylint-5231::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022 | A | yes | 212 | 0 | 0 / 0 |  | not known |
| b3 | pylint-dev__pylint | pylint-dev__pylint-5231::test/20250131_amazon-q-developer-agent-20241202-dev | A | yes | 212 | 0 | 0 / 0 |  | not known |
