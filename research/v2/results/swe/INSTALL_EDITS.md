# SWE-bench's install-step edits in the B3 sample's patches

Made by `swe_install_edits.py classify` / `report` (user, 2026-12-06, B3 point 1). Source of the edits: SWE-bench tag v2.0.13 swebench/harness/constants.py and tag v4.0.4 swebench/harness/constants/python.py (pre_install). The sample's patches that edit setup.py, tox.ini, setup.cfg or pyproject.toml: **60 of 449**. Hunks of those files: 80 install, 1 own.

A hunk is *install* when every line it changes is a pair (X, sed(X)) of SWE-bench's pre_install steps for the repository and version, *own* when none is, *mixed* otherwise.

## SWE-bench's apply chains on the evaluation tree (base + SWE-bench's install edits)

| chain | patch applied by | -rA taken out of tox.ini | tree as the agent meant (base + own hunks) |
|---|---|---|---|
| v2.0.13: git apply --allow-empty -v → patch --batch --fuzz=5 -p1 -i | patch --batch --fuzz=5 59, git apply --allow-empty -v 1 | 58 | 1 |
| v3.0.17/v4.0.4: git apply --verbose → git apply --verbose --reject → patch --batch --fuzz=5 -p1 -i | patch --batch --fuzz=5 59, git apply --verbose 1 | 58 | 1 |

Our rule (B3, forward only): install hunks removed, binary files left out (as before), the rest applied on the base with `git apply`, then `git apply --3way`; no `patch` fallback, nothing applied in reverse: git apply 59, nothing left to apply (every hunk is an install-step edit) 1.

Cases whose broken tests do not fit missing results (not candidates):

- verified/20241023_emergent/sphinx-doc__sphinx-9698 (4.3): 1 broken, 1 of 45 pass-to-pass failed, fail-to-pass passed: False; -rA taken out: no (tox.ini not in the patch)
- test/20250227_sweagent-claude-3-7-20250219/pylint-dev__pylint-8898 (3.0): 2 broken, 3 of 18 pass-to-pass failed, fail-to-pass passed: False; -rA taken out: no (tox.ini not in the patch); hunks are the agent's own
- verified/20251201_mini-v1.17.1_glm-4.6/sphinx-doc__sphinx-10673 (5.2): 8 broken, 8 of 9 pass-to-pass failed, fail-to-pass passed: True; -rA taken out: yes
- verified/20250807_mini-v1.7.0_gpt-oss-120b/sphinx-doc__sphinx-11445 (7.1): 5 broken, 5 of 8 pass-to-pass failed, fail-to-pass passed: False; -rA taken out: yes
- verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20/sphinx-doc__sphinx-10323 (5.0): 32 broken, 32 of 40 pass-to-pass failed, fail-to-pass passed: False; -rA taken out: yes
- verified/20250726_mini-v1.0.0_o3-2025-04-16/sphinx-doc__sphinx-9591 (4.2): 20 broken, 20 of 44 pass-to-pass failed, fail-to-pass passed: False; -rA taken out: yes
- verified/20250511_sweagent_lm_32b/sphinx-doc__sphinx-9658 (4.3): 6 broken, 8 of 24 pass-to-pass failed, fail-to-pass passed: False; -rA taken out: yes
- verified/20250822_mini-v1.9.1_glm-4.5/sphinx-doc__sphinx-11510 (7.2): 3 broken, 3 of 7 pass-to-pass failed, fail-to-pass passed: False; -rA taken out: yes
- verified/20250807_mini-v1.7.0_gpt-5-nano/sphinx-doc__sphinx-10435 (5.0): 14 broken, 14 of 74 pass-to-pass failed, fail-to-pass passed: False; -rA taken out: yes

## Artifacts by the test

- Sample-broken tests consistent with missing results (every pass-to-pass test of each broken test's file failed): 51 of 60; every pass-to-pass test of the run failed: 51.
- **SWE-bench log artifact candidates** (a reversed install hunk takes -rA out, and the broken tests fit missing results): **51 of 60**, 11.4% of the 449 sample cases. A candidate is confirmed when B3's full-suite run finds no broken test (b3.py's sub-reason).
- Patches with no change of their own once the install hunks are out: test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-9591 (B3 records these as not reproduced without a run: the tree would be the base).

## Per case

| case | version | hunks (file, range: class) | -rA out (v2 / v3+) | broken fit missing results | candidate |
|---|---|---|---|---|---|
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-9829 | 4.3 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (12 broken, 12 of 12 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-9459 | 4.3 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -22,14 +22,14 @@: install | yes / yes | yes (17 broken, 17 of 17 p2p failed) | yes |
| test/20251027_salesforce_SAGE/sphinx-doc__sphinx-10457 | 5.1 | tox.ini @@ -29,7 +29,7 @@: install | yes / yes | yes (48 broken, 48 of 48 p2p failed) | yes |
| verified/20241023_emergent/sphinx-doc__sphinx-9698 | 4.3 | setup.py @@ -15,22 +15,22 @@: install | no / no | no (1 broken, 1 of 45 p2p failed) | no |
| verified/20241125_enginelabs/sphinx-doc__sphinx-9698 | 4.3 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -22,14 +22,14 @@: install | yes / yes | yes (45 broken, 45 of 45 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-9547 | 4.2 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -27,7 +27,7 @@: install | yes / yes | yes (58 broken, 58 of 58 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-11311 | 7.2 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (6 broken, 6 of 6 p2p failed) | yes |
| test/20250227_sweagent-claude-3-7-20250219/pylint-dev__pylint-8898 | 3.0 | pyproject.toml @@ -1,168 +0,0 @@: own | no / no | no (2 broken, 3 of 18 p2p failed) | no |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-10466 | 5.0 | tox.ini @@ -29,7 +29,7 @@: install | yes / yes | yes (6 broken, 6 of 6 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-9654 | 4.3 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (16 broken, 16 of 16 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-9665 | 4.3 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (20 broken, 22 of 22 p2p failed) | yes |
| verified/20241125_enginelabs/sphinx-doc__sphinx-9673 | 4.3 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (21 broken, 24 of 24 p2p failed) | yes |
| verified/20251201_mini-v1.17.1_glm-4.6/sphinx-doc__sphinx-10673 | 5.2 | tox.ini @@ -30,7 +30,7 @@: install | yes / yes | no (8 broken, 8 of 9 p2p failed) | no |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-10097 | 4.4 | setup.py @@ -14,21 +14,21 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (18 broken, 18 of 18 p2p failed) | yes |
| verified/20241125_enginelabs/sphinx-doc__sphinx-11445 | 7.1 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (8 broken, 8 of 8 p2p failed) | yes |
| verified/20250807_mini-v1.7.0_gpt-oss-120b/sphinx-doc__sphinx-11445 | 7.1 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | no (5 broken, 5 of 8 p2p failed) | no |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-11266 | 6.2 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (76 broken, 76 of 76 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-10048 | 5.0 | tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (517 broken, 527 of 527 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-10021 | 4.4 | setup.py @@ -15,21 +15,21 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (68 broken, 72 of 72 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-10360 | 5.0 | tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (57 broken, 57 of 57 p2p failed) | yes |
| verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20/sphinx-doc__sphinx-10323 | 5.0 | tox.ini @@ -28,7 +28,7 @@: install | yes / yes | no (32 broken, 32 of 40 p2p failed) | no |
| verified/20241001_nfactorial/sphinx-doc__sphinx-10323 | 5.0 | tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (40 broken, 40 of 40 p2p failed) | yes |
| test/20251027_salesforce_SAGE/sphinx-doc__sphinx-10551 | 5.1 | tox.ini @@ -29,7 +29,7 @@: install | yes / yes | yes (67 broken, 72 of 72 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-10614 | 7.2 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (1 broken, 5 of 5 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-9997 | 4.4 | setup.py @@ -15,21 +15,21 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (141 broken, 146 of 146 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-9999 | 5.0 | tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (68 broken, 68 of 68 p2p failed) | yes |
| test/20251027_salesforce_SAGE/sphinx-doc__sphinx-9798 | 4.3 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -22,14 +22,14 @@: install | yes / yes | yes (46 broken, 46 of 46 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-9591 | 4.2 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -27,7 +27,7 @@: install | yes / yes | yes (44 broken, 44 of 44 p2p failed) | yes |
| verified/20250726_mini-v1.0.0_o3-2025-04-16/sphinx-doc__sphinx-9591 | 4.2 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -27,7 +27,7 @@: install | yes / yes | no (20 broken, 20 of 44 p2p failed) | no |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-11312 | 7.2 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (38 broken, 40 of 40 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-10067 | 5.0 | tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (78 broken, 78 of 78 p2p failed) | yes |
| verified/20250726_mini-v1.0.0_gemini-2.5-pro/sphinx-doc__sphinx-9602 | 4.2 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (45 broken, 45 of 45 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-10353 | 5.0 | tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (69 broken, 71 of 71 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-11502 | 7.1 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (53 broken, 53 of 53 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-10137 | 5.3 | tox.ini @@ -31,7 +31,7 @@: install | yes / yes | yes (2 broken, 2 of 2 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-11489 | 7.1 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (31 broken, 32 of 32 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-10504 | 5.0 | tox.ini @@ -29,7 +29,7 @@: install | yes / yes | yes (3 broken, 3 of 3 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-11503 | 7.1 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (22 broken, 23 of 23 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-9931 | 4.4 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (119 broken, 124 of 124 p2p failed) | yes |
| verified/20250511_sweagent_lm_32b/sphinx-doc__sphinx-9658 | 4.3 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | no (6 broken, 8 of 24 p2p failed) | no |
| verified/20241001_nfactorial/sphinx-doc__sphinx-9658 | 4.3 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (21 broken, 24 of 24 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-11109 | 6.2 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (55 broken, 55 of 55 p2p failed) | yes |
| verified/20250822_mini-v1.9.1_glm-4.5/sphinx-doc__sphinx-11510 | 7.2 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | no (3 broken, 3 of 7 p2p failed) | no |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-10207 | 5.0 | tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (684 broken, 702 of 702 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-10320 | 5.0 | tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (25 broken, 27 of 27 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-10191 | 5.0 | tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (67 broken, 67 of 67 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-11316 | 7.2 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (50 broken, 50 of 50 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-10481 | 5.0 | tox.ini @@ -29,7 +29,7 @@: install | yes / yes | yes (34 broken, 34 of 34 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-9902 | 4.4 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (47 broken, 47 of 47 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-10492 | 5.1 | tox.ini @@ -29,7 +29,7 @@: install | yes / yes | yes (35 broken, 35 of 35 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-10757 | 5.2 | tox.ini @@ -30,7 +30,7 @@: install | yes / yes | yes (27 broken, 27 of 27 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-10807 | 5.2 | tox.ini @@ -30,7 +30,7 @@: install | yes / yes | yes (15 broken, 15 of 15 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-10435 | 5.0 | tox.ini @@ -29,7 +29,7 @@: install | yes / yes | yes (74 broken, 74 of 74 p2p failed) | yes |
| verified/20250807_mini-v1.7.0_gpt-5-nano/sphinx-doc__sphinx-10435 | 5.0 | tox.ini @@ -29,7 +29,7 @@: install | yes / yes | no (14 broken, 14 of 74 p2p failed) | no |
| test/20251027_salesforce_SAGE/sphinx-doc__sphinx-10819 | 5.2 | tox.ini @@ -31,7 +31,7 @@: install | yes / yes | yes (10 broken, 10 of 10 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-9987 | 4.4 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (8 broken, 8 of 8 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-9982 | 4.4 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (15 broken, 15 of 15 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-9828 | 4.3 | setup.py @@ -15,22 +15,22 @@: install; tox.ini @@ -28,7 +28,7 @@: install | yes / yes | yes (48 broken, 48 of 48 p2p failed) | yes |
| test/20240620_sweagent_claude3.5sonnet/sphinx-doc__sphinx-11192 | 6.2 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (11 broken, 11 of 11 p2p failed) | yes |
| test/20240728_sweagent_gpt4o/sphinx-doc__sphinx-11544 | 7.1 | tox.ini @@ -24,7 +24,7 @@: install | yes / yes | yes (32 broken, 33 of 33 p2p failed) | yes |

## Install-step pairs and own lines

- 28 hunk(s) of tox.ini: `python -X dev -X warn_default_encoding -m pytest --durations 25 {posargs}` → `python -X dev -X warn_default_encoding -m pytest -rA --durations 25 {posargs}`
- 27 hunk(s) of tox.ini: `python -X dev -m pytest --durations 25 {posargs}` → `python -X dev -m pytest -rA --durations 25 {posargs}`
- 22 hunk(s) of setup.py: `'sphinxcontrib-applehelp',` → `'sphinxcontrib-applehelp<=1.0.7',`; `'sphinxcontrib-devhelp',` → `'sphinxcontrib-devhelp<=1.0.5',`; `'sphinxcontrib-htmlhelp>=2.0.0',` → `'sphinxcontrib-htmlhelp>=2.0.0,<=2.0.4',`; `'sphinxcontrib-serializinghtml>=1.1.5',` → `'sphinxcontrib-serializinghtml>=1.1.5,<=1.1.9',`; `'sphinxcontrib-qthelp',` → `'sphinxcontrib-qthelp<=1.0.6',`; `'Jinja2>=2.3',` → `'Jinja2<3.0',`; `'alabaster>=0.7,<0.8',` → `'alabaster>=0.7,<0.7.12',`; `'packaging',` → `'packaging', 'markupsafe<=2.0.1',`
- 3 hunk(s) of tox.ini: `py311: git+https://github.com/pytest-dev/py` → `py311: git+https://github.com/pytest -rA-dev/py`; `python -X dev -m pytest --durations 25 {posargs}` → `python -X dev -m pytest -rA --durations 25 {posargs}`
- 1 hunk(s) of pyproject.toml: no pair; 168 own changed line(s)
