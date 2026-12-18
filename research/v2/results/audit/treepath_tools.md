# Tree-path test ids cut to the universe, per tool (symmetry check)

Written by `research/v2/treepath_tools.py` (read-only). Per stored scenario row and tool: tree-path ids in the tool's raw selection that name a universe test only under another tree's path (dropped by the cut).

| Rows | Project | Tool | Scenario rows | With tree-path ids selected | Mismatched rows | Mismatched ids |
|---|---|---|---|---|---|---|
| B1 v2.3.2 | pylint | ekstap | 100 | 0 | 0 | 0 |
| B1 v2.3.2 | pylint | namerts | 100 | 0 | 0 | 0 |
| B1 v2.3.2 | pylint | proviso | 100 | 0 | 0 | 0 |
| B1 v2.3.2 | pylint | tdad | 100 | 0 | 0 | 0 |
| B1 v2.3.2 | pylint | testmon | 100 | 0 | 0 | 0 |
| B1 v2.3.2 | pylint | traditional | 100 | 0 | 0 | 0 |
| B1 v2.5.1 redo | pylint | ekstap | 100 | 0 | 0 | 0 |
| B1 v2.5.1 redo | pylint | namerts | 100 | 0 | 0 | 0 |
| B1 v2.5.1 redo | pylint | proviso | 100 | 32 | 22 | 82 |
| B1 v2.5.1 redo | pylint | tdad | 100 | 0 | 0 | 0 |
| B1 v2.5.1 redo | pylint | testmon | 100 | 100 | 100 | 500 |
| B1 v2.5.1 redo | pylint | traditional | 100 | 8 | 6 | 34 |
| B1b | flask | ekstap | 10 | 0 | 0 | 0 |
| B1b | flask | namerts | 10 | 0 | 0 | 0 |
| B1b | flask | proviso | 10 | 0 | 0 | 0 |
| B1b | flask | tdad | 10 | 0 | 0 | 0 |
| B1b | flask | testmon | 10 | 0 | 0 | 0 |
| B1b | flask | traditional | 10 | 0 | 0 | 0 |
| B1b | pylint | ekstap | 40 | 0 | 0 | 0 |
| B1b | pylint | namerts | 40 | 0 | 0 | 0 |
| B1b | pylint | proviso | 40 | 4 | 0 | 0 |
| B1b | pylint | tdad | 40 | 0 | 0 | 0 |
| B1b | pylint | testmon | 40 | 9 | 0 | 0 |
| B1b | pylint | traditional | 40 | 0 | 0 | 0 |
| B1b v2.5.1 redo | flask | ekstap | 10 | 0 | 0 | 0 |
| B1b v2.5.1 redo | flask | namerts | 10 | 0 | 0 | 0 |
| B1b v2.5.1 redo | flask | proviso | 10 | 0 | 0 | 0 |
| B1b v2.5.1 redo | flask | tdad | 10 | 0 | 0 | 0 |
| B1b v2.5.1 redo | flask | testmon | 10 | 1 | 1 | 10 |
| B1b v2.5.1 redo | flask | traditional | 10 | 0 | 0 | 0 |
| B1b v2.5.1 redo | pylint | ekstap | 40 | 0 | 0 | 0 |
| B1b v2.5.1 redo | pylint | namerts | 40 | 0 | 0 | 0 |
| B1b v2.5.1 redo | pylint | proviso | 40 | 28 | 0 | 0 |
| B1b v2.5.1 redo | pylint | tdad | 40 | 0 | 0 | 0 |
| B1b v2.5.1 redo | pylint | testmon | 40 | 25 | 25 | 179 |
| B1b v2.5.1 redo | pylint | traditional | 40 | 3 | 0 | 0 |
| B3 | flask | ekstap | 8 | 0 | 0 | 0 |
| B3 | flask | namerts | 8 | 0 | 0 | 0 |
| B3 | flask | proviso | 8 | 0 | 0 | 0 |
| B3 | flask | tdad | 8 | 0 | 0 | 0 |
| B3 | flask | testmon | 8 | 0 | 0 | 0 |
| B3 | flask | traditional | 8 | 0 | 0 | 0 |
| B3 | pylint | ekstap | 28 | 0 | 0 | 0 |
| B3 | pylint | namerts | 28 | 0 | 0 | 0 |
| B3 | pylint | proviso | 28 | 19 | 0 | 0 |
| B3 | pylint | tdad | 28 | 0 | 0 | 0 |
| B3 | pylint | testmon | 28 | 10 | 0 | 0 |
| B3 | pylint | traditional | 28 | 3 | 0 | 0 |

Entries with nothing to check:

- B1 v2.3.2 pylint ekstap: no selections file (100)
- B1 v2.3.2 pylint namerts: no selections file (100)
- B1 v2.3.2 pylint proviso: no selections file (100)
- B1 v2.3.2 pylint tdad: no selections file (100)
- B1 v2.3.2 pylint testmon: no selections file (100)
- B1 v2.3.2 pylint traditional: no selections file (100)
- B1 v2.5.1 redo pylint proviso: full suite (10)
- B1 v2.5.1 redo pylint traditional: full suite (54)
- B1b flask ekstap: no selections file (10)
- B1b flask namerts: no selections file (10)
- B1b flask proviso: no selections file (10)
- B1b flask tdad: no selections file (10)
- B1b flask testmon: no selections file (10)
- B1b flask traditional: no selections file (10)
- B1b pylint ekstap: no selections file (31)
- B1b pylint namerts: no selections file (31)
- B1b pylint proviso: full suite (4)
- B1b pylint proviso: no selections file (31)
- B1b pylint tdad: no selections file (31)
- B1b pylint testmon: no selections file (31)
- B1b pylint traditional: full suite (9)
- B1b pylint traditional: no selections file (31)
- B1b v2.5.1 redo flask ekstap: no raw selection saved (10)
- B1b v2.5.1 redo flask namerts: no raw selection saved (10)
- B1b v2.5.1 redo flask traditional: full suite (5)
- B1b v2.5.1 redo pylint ekstap: no raw selection saved (40)
- B1b v2.5.1 redo pylint namerts: no raw selection saved (40)
- B1b v2.5.1 redo pylint proviso: full suite (3)
- B1b v2.5.1 redo pylint traditional: full suite (28)
- B3 flask proviso: full suite (4)
- B3 flask testmon: no raw selection saved (5)
- B3 flask traditional: full suite (6)
- B3 pylint proviso: full suite (3)
- B3 pylint testmon: no raw selection saved (5)
- B3 pylint traditional: full suite (19)
