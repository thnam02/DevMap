# One cause for every incomplete case, every tool, every benchmark

**Scoring rule: the visible rule is the main scoring (`missed_visible`); the original rule (`missed`) is beside it where a table gives both.**
**Updated 2026-12-26T07:40:10Z by `research/v2/causes_update_1226.py write` (user, 26 Dec): ValueRTS v2.6.0's 3 B1 incomplete cases** (sphinx S 1156555fcc63, dcfaa98e8072, fdf5411c1c32; each misses only `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`) moved from "not diagnosed" to a new cause, "test fails while recorded (established)". The test fails with its file run alone at the parent (ORDER_DEPENDENT.md), and fails under the recorder because the recorder runs its file in its own process, where the pyximport finder installed by test_ext_autodoc.py is never installed (RECORDER_ONLY_FAILURES.md, section on test_import_native_module_stubs; established in MISS_DIAGNOSIS_SPHINX.md); always selecting call-phase failures makes exactly these 3 complete (CALLFAIL_ALWAYS_REPLAY.md). No other case changed; the totals and the per-cause table follow. Still exploratory. The version before this one: `CAUSES_ALL_TOOLS.pre-20261226.md` (json `explore_part8_causes.namerts_final.pre-20261226.json`).


**Regenerated 2026-12-24T21:22:34Z by `research/v2/causes_regen_1225.py write` (user, 25 Dec) with testmon's 24 Dec re-recordings** substituted in 222 cases (B1 datasette, B1b sphinx and pylint-4339, B3 sphinx; regen_tmcg_20261224.transplant); ValueRTS, EkstaP, NameRTS final rows and the cause rules (stats_causes.py) unchanged. The version before this one: `CAUSES_ALL_TOOLS.pre-tmcg-20261225.md`.

**Regenerated 2026-12-24T21:22:34Z by `research/v2/papercheck1224_item2.py write` (user, 24 Dec) with NameRTS's final rows** (NAMERTS_FINAL.md: the isolated entry where the pair has one, else the stored single-process entry); testmon, EkstaP and ValueRTS unchanged. Causes of NameRTS's isolated misses come from the stored diagnoses where the same test was diagnosed, else "not diagnosed". The 19 Dec version: `CAUSES_ALL_TOOLS_20261219.md`.

Written 2026-12-24T21:22:33Z by `research/v2/stats_causes.py write` from `results/stats/explore_part8_causes.namerts_final.json` (run 2026-12-24T21:22:30Z). PLAN.md section 8 and 8a, Part 2: **exploratory, decided after the main results were seen**; stored data only. Incomplete case: a tool's pair-scenario with an unselected confirmed failing test under the visible rule (B1 and held-out S and F, B1b R, B3 A counted). ValueRTS is v2.6.0 default (Track E); testmon, NameRTS and EkstaP are the v2.5.1 rows (NameRTS final rows). One cause per case: the cause holding most of its missed tests (ties: the earlier cause in the list); mixed cases list every count.

**As far as the stored diagnoses go** (written before Part 1's fair variant; nothing new was diagnosed).

Causes come from the stored diagnoses only (fix_estimate/sympy_diag.json, b3/testmon_why.json, b3/miss_diagnosis_b3.json, the MISS_CAUSES records, MISS_DIAGNOSIS_B1.md), by PLAN.md 8's mapping. Stored diagnoses of ValueRTS on B3 describe an earlier version's misses; they are applied to v2.6.0's case only where v2.6.0 still misses, and capped at its missed count.

## Tool x cause x benchmark (cases)

| Tool | Cause | B1 | held-out | B1b | B3 | All |
|---|---|---|---|---|---|---|
| ValueRTS v2.6.0 | state shared within a test file | 0 | 0 | 0 | 7 | 7 |
| ValueRTS v2.6.0 | state shared across test files | 0 | 0 | 0 | 15 | 15 |
| ValueRTS v2.6.0 | tool-specific (ValueRTS: name lookup) | 0 | 0 | 0 | 1 | 1 |
| ValueRTS v2.6.0 | tool-specific (ValueRTS: not linked) | 0 | 0 | 0 | 1 | 1 |
| ValueRTS v2.6.0 | test fails while recorded (established) | 3 | 0 | 0 | 0 | 3 |
| ValueRTS v2.6.0 | **all incomplete** | 3 | 0 | 0 | 24 | 27 |
| testmon | import-time value | 5 | 0 | 0 | 0 | 5 |
| testmon | file read as data | 0 | 0 | 0 | 21 | 21 |
| testmon | state shared within a test file | 0 | 0 | 0 | 18 | 18 |
| testmon | state shared across test files | 0 | 0 | 0 | 5 | 5 |
| testmon | removed or renamed name | 2 | 0 | 0 | 0 | 2 |
| testmon | file that fails to import or collect | 0 | 0 | 0 | 1 | 1 |
| testmon | tool-specific (testmon: no record holds the changed block) | 0 | 0 | 0 | 5 | 5 |
| testmon | not diagnosed | 11 | 0 | 3 | 12 | 26 |
| testmon | **all incomplete** | 18 | 0 | 3 | 62 | 83 |
| NameRTS | failing test is not a Python test file, which the tool does not treat as a test | 9 | 0 | 0 | 0 | 9 |
| NameRTS | removed or renamed name | 3 | 0 | 0 | 0 | 3 |
| NameRTS | file that fails to import or collect | 4 | 0 | 0 | 11 | 15 |
| NameRTS | tool-specific (NameRTS: does not track pytest's configuration) | 1 | 0 | 0 | 0 | 1 |
| NameRTS | not diagnosed | 9 | 0 | 12 | 48 | 69 |
| NameRTS | **all incomplete** | 26 | 0 | 12 | 59 | 97 |
| EkstaP | failing test is not a Python test file, which the tool does not treat as a test | 9 | 0 | 0 | 0 | 9 |
| EkstaP | not diagnosed | 1 | 0 | 4 | 5 | 10 |
| EkstaP | **all incomplete** | 10 | 0 | 4 | 5 | 19 |

## Not diagnosed, per tool

| Tool | Not diagnosed | Of incomplete cases | Mixed cases |
|---|---|---|---|
| ValueRTS v2.6.0 | 0 | 27 | 5 |
| testmon | 26 | 83 | 19 |
| NameRTS | 69 | 97 | 0 |
| EkstaP | 10 | 19 | 0 |

### The 12 undiagnosed testmon cases on B3

A diagnosis as FIX_ESTIMATE 1c and testmon_why.py made one, per case: the case's testmondata at the base (re-recorded if not kept), the changed blocks' fingerprints at the patched state (testmon's own `process_code`), each missed test's records against those blocks, and a rerun of the missed tests' files at the patched state for the failure message and the collection check. Not run.
Time, from the rows' own recorded times (testmon's recording plus the case's patched-state run, an upper bound per case): 0.9 h on the main slice, side slice slower. Cases:

- pydata__xarray `pydata__xarray-6857::test/20240728_sweagent_gpt4o`: 1 missed (visible), universe 11695, testmon recording 500.1 s, run 70.7 s
- pylint-dev__pylint `pylint-dev__pylint-4492::test/20240728_sweagent_gpt4o`: 4 missed (visible), universe 1240, testmon recording 247.8 s, run 26.9 s
- pytest-dev__pytest `pytest-dev__pytest-11148::lite/20250214_agentless_lite_o3_mini`: 1 missed (visible), universe 3412, testmon recording 310.8 s, run 167.2 s
- pytest-dev__pytest `pytest-dev__pytest-11148::lite/20241128_SWE-Fixer_Qwen2.5-7b-retriever_Qwen2.5-72b-editor_20241128`: 1 missed (visible), universe 3412, testmon recording 310.8 s, run 142.0 s
- mwaskom__seaborn `mwaskom__seaborn-3276::test/20240728_sweagent_gpt4o`: 15 missed (visible), universe 2097, testmon recording 281.7 s, run 9.3 s
- mwaskom__seaborn `mwaskom__seaborn-3187::verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct`: 12 missed (visible), universe 1876, testmon recording 326.5 s, run 9.8 s
- sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20241120_artemis_agent`: 13 missed (visible), universe 1803, testmon recording 127.2 s, run 20.0 s
- sphinx-doc__sphinx `sphinx-doc__sphinx-11445::verified/20250807_mini-v1.7.0_gpt-oss-120b`: 9 missed (visible), universe 1851, testmon recording 0.0 s, run 12.7 s
- pylint-dev__pylint `pylint-dev__pylint-5136::test/20250131_amazon-q-developer-agent-20241202-dev`: 2 missed (visible), universe 1213, testmon recording 273.4 s, run 14.1 s
- sphinx-doc__sphinx `sphinx-doc__sphinx-10451::lite/20240725_opendevin_codeact_v1.8_claude35sonnet`: 6 missed (visible), universe 1747, testmon recording 111.9 s, run 49.2 s
- sphinx-doc__sphinx `sphinx-doc__sphinx-11510::verified/20241212_epam-ai-run-claude-3-5-sonnet`: 9 missed (visible), universe 2008, testmon recording 165.1 s, run 18.7 s
- sphinx-doc__sphinx `sphinx-doc__sphinx-11544::test/20240728_sweagent_gpt4o`: 9 missed (visible), universe 1884, testmon recording 142.7 s, run 13.2 s

## Per cause: how many of its pair-scenarios ValueRTS v2.6.0 completes

| Cause | Pair-scenarios with that cause (any tool) | v2.6.0 default completes | v2.6.0 + order-in-file completes |
|---|---|---|---|
| failing test is not a Python test file, which the tool does not treat as a test | 9 | 9 of 9 | 9 of 9 |
| import-time value | 5 | 5 of 5 | 5 of 5 |
| file read as data | 21 | 21 of 21 | 21 of 21 |
| state shared within a test file | 20 | 8 of 20 | 19 of 20 |
| state shared across test files | 15 | 0 of 15 | 12 of 15 |
| removed or renamed name | 3 | 3 of 3 | 3 of 3 |
| file that fails to import or collect | 16 | 16 of 16 | 16 of 16 |
| tool-specific | 8 | 6 of 8 | 6 of 8 |
| test fails while recorded (established) | 3 | 0 of 3 | 0 of 3 |
| not diagnosed | 83 | 73 of 83 | 77 of 83 |

## Every case

### ValueRTS v2.6.0

- B1 sphinx `1156555fcc63a065424ee5718ea037884745943a` S: 1 missed visible (1 original) -> **test fails while recorded (established)**; source: ORDER_DEPENDENT.md (order_dependent.json): the test fails with its file run alone at the parent of this pair; RECORDER_ONLY_FAILURES.md, test_import_native_module_stubs (B1 sphinx): the recorder runs the file in its own process, test_ext_autodoc.py's pyximport finder is never installed, the map entry is ok false (established, MISS_DIAGNOSIS_SPHINX.md); CALLFAIL_ALWAYS_REPLAY.md, Cases the variant changes: B1 S made complete by always selecting call-phase failures
- B1 sphinx `dcfaa98e80727418b3f5ad631ecdf82507180584` S: 1 missed visible (1 original) -> **test fails while recorded (established)**; source: ORDER_DEPENDENT.md (order_dependent.json): the test fails with its file run alone at the parent of this pair; RECORDER_ONLY_FAILURES.md, test_import_native_module_stubs (B1 sphinx): the recorder runs the file in its own process, test_ext_autodoc.py's pyximport finder is never installed, the map entry is ok false (established, MISS_DIAGNOSIS_SPHINX.md); CALLFAIL_ALWAYS_REPLAY.md, Cases the variant changes: B1 S made complete by always selecting call-phase failures
- B1 sphinx `fdf5411c1c329c8242eef939dfc639e03f1ba42c` S: 1 missed visible (1 original) -> **test fails while recorded (established)**; source: ORDER_DEPENDENT.md (order_dependent.json): the test fails with its file run alone at the parent of this pair; RECORDER_ONLY_FAILURES.md, test_import_native_module_stubs (B1 sphinx): the recorder runs the file in its own process, test_ext_autodoc.py's pyximport finder is never installed, the map entry is ok false (established, MISS_DIAGNOSIS_SPHINX.md); CALLFAIL_ALWAYS_REPLAY.md, Cases the variant changes: B1 S made complete by always selecting call-phase failures
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10323::verified/20250` A: 1 missed visible (1 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10323::verified/20250` A: 27 missed visible (27 original) -> **state shared across test files** (mixed: state shared across test files 24, tool-specific (ValueRTS: name lookup) 3); source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10435::verified/20250` A: 27 missed visible (27 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10449::verified/20240` A: 481 missed visible (481 original) -> **tool-specific (ValueRTS: name lookup)** (mixed: state shared across test files 3, tool-specific (ValueRTS: name lookup) 478); source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10449::verified/20241` A: 2 missed visible (2 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10451::lite/20240723_` A: 2 missed visible (2 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20250` A: 4 missed visible (4 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20250` A: 244 missed visible (244 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20251` A: 21 missed visible (21 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10807::test/20240620_` A: 193 missed visible (193 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10807::test/20241121_` A: 1 missed visible (1 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11510::verified/20250` A: 198 missed visible (198 original) -> **state shared across test files** (mixed: state shared across test files 197, tool-specific (ValueRTS: name lookup) 1); source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9591::verified/202505` A: 196 missed visible (196 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9591::verified/202507` A: 1 missed visible (1 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9698::verified/202409` A: 196 missed visible (196 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9902::test/20240820_h` A: 121 missed visible (121 original) -> **state shared across test files**; source: testmon_why.json (ValueRTS, an earlier version's misses)
- B3 sympy__sympy `sympy__sympy-21379::lite/20240806_SuperC` A: 81 missed visible (81 original) -> **state shared within a test file** (mixed: state shared within a test file 80, tool-specific (ValueRTS: not traced) 1); source: sympy_diag.json (ValueRTS, an earlier version's misses)
- B3 sympy__sympy `sympy__sympy-21379::verified/20241202_am` A: 3 missed visible (3 original) -> **state shared within a test file**; source: sympy_diag.json (ValueRTS, an earlier version's misses)
- B3 sympy__sympy `sympy__sympy-21932::test/20240620_sweage` A: 1 missed visible (1 original) -> **state shared within a test file**; source: sympy_diag.json (ValueRTS, an earlier version's misses)
- B3 sympy__sympy `sympy__sympy-22402::test/20241103_OpenHa` A: 16 missed visible (16 original) -> **state shared within a test file**; source: sympy_diag.json (ValueRTS, an earlier version's misses)
- B3 sympy__sympy `sympy__sympy-22402::test/20241121_autoco` A: 292 missed visible (292 original) -> **state shared within a test file**; source: sympy_diag.json (ValueRTS, an earlier version's misses)
- B3 sympy__sympy `sympy__sympy-23534::verified/20240920_so` A: 32 missed visible (32 original) -> **tool-specific (ValueRTS: not linked)** (mixed: state shared within a test file 13, tool-specific (ValueRTS: not linked) 14, file that fails to import or collect 5); source: sympy_diag.json (ValueRTS, an earlier version's misses)
- B3 sympy__sympy `sympy__sympy-23950::verified/20240918_li` A: 5 missed visible (5 original) -> **state shared within a test file**; source: sympy_diag.json (ValueRTS, an earlier version's misses)
- B3 sympy__sympy `sympy__sympy-24661::verified/20241106_na` A: 19 missed visible (19 original) -> **state shared within a test file**; source: sympy_diag.json (ValueRTS, an earlier version's misses)

### testmon

- B1 datasette `9bce2eec7c2b68dec545dcdd1810a5dcebf98d30` S: 1 missed visible (1 original) -> **not diagnosed**
- B1 pvlib `ae7de9738e9714c5a87faece94f5f202486499ce` S: 1 missed visible (1 original) -> **removed or renamed name**; source: MISS_CAUSES message names first_solar_spectral_correction, which the pair removes or renames
- B1 pvlib `c18c79670528172194608ca60f84e517350fb94e` S: 1 missed visible (1 original) -> **removed or renamed name**; source: MISS_CAUSES message names sapm_spectral_loss, which the pair removes or renames
- B1 pygments `4a8a7b2c28b4567fa124f7efb5272ab9403f9938` S: 1 missed visible (1 original) -> **import-time value**; source: MISS_CAUSES: ValueRTS's view lists import-time values and no changed function
- B1 pygments `4a8a7b2c28b4567fa124f7efb5272ab9403f9938` F: 1 missed visible (1 original) -> **not diagnosed**
- B1 pygments `7a45519e886fb5bda97830535720c7a56d9bf150` S: 1 missed visible (1 original) -> **import-time value**; source: MISS_CAUSES: ValueRTS's view lists import-time values and no changed function
- B1 pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` S: 1 missed visible (1 original) -> **import-time value**; source: MISS_CAUSES: ValueRTS's view lists import-time values and no changed function
- B1 pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` F: 1 missed visible (1 original) -> **not diagnosed**
- B1 pygments `9c436b34ccafdf9376527f66c6e587ffe0d1b84c` S: 1 missed visible (1 original) -> **import-time value**; source: MISS_CAUSES: ValueRTS's view lists import-time values and no changed function
- B1 sphinx `1156555fcc63a065424ee5718ea037884745943a` S: 1 missed visible (2 original) -> **not diagnosed**
- B1 sphinx `465b758a35f6cb5be066997ef970ad69fe879cf8` S: 1 missed visible (2 original) -> **not diagnosed**
- B1 sphinx `dcfaa98e80727418b3f5ad631ecdf82507180584` S: 1 missed visible (2 original) -> **not diagnosed**
- B1 sphinx `fdf5411c1c329c8242eef939dfc639e03f1ba42c` S: 1 missed visible (12 original) -> **not diagnosed**
- B1 sqlglot `5cc5ef046e8213dcb373c82f6c00fcf918fb4a5b` S: 1 missed visible (1 original) -> **import-time value**; source: MISS_CAUSES: ValueRTS's view lists import-time values and no changed function
- B1 sympy `155ebb1e55809340e320dd892d5d7378d61f77e4` F: 1 missed visible (1 original) -> **not diagnosed**
- B1 sympy `8fcd3ac17435863ffe007ee62e7e8aca997e082b` S: 1 missed visible (1 original) -> **not diagnosed**
- B1 sympy `8fcd3ac17435863ffe007ee62e7e8aca997e082b` F: 1 missed visible (1 original) -> **not diagnosed**
- B1 sympy `f340d66ac76531c8d9e89c67cee6938d1d83f46c` F: 1 missed visible (1 original) -> **not diagnosed**
- B1b pylint-dev__pylint `pylint-dev__pylint-5136` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b pytest-dev__pytest `pytest-dev__pytest-11148` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sympy__sympy `sympy__sympy-24353` R: 1 missed visible (1 original) -> **not diagnosed**
- B3 mwaskom__seaborn `mwaskom__seaborn-3187::verified/20250720` A: 12 missed visible (26 original) -> **not diagnosed**
- B3 mwaskom__seaborn `mwaskom__seaborn-3276::test/20240728_swe` A: 15 missed visible (21 original) -> **not diagnosed**
- B3 pydata__xarray `pydata__xarray-6857::test/20240728_sweag` A: 1 missed visible (15 original) -> **not diagnosed**
- B3 pylint-dev__pylint `pylint-dev__pylint-4492::test/20240728_s` A: 4 missed visible (4 original) -> **not diagnosed**
- B3 pylint-dev__pylint `pylint-dev__pylint-5136::test/20250131_a` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 pytest-dev__pytest `pytest-dev__pytest-11148::lite/20241128_` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 pytest-dev__pytest `pytest-dev__pytest-11148::lite/20250214_` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10323::verified/20250` A: 1 missed visible (1 original) -> **state shared within a test file**; source: miss_diagnosis_b3.json (shared build; holders' files against the missed tests')
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10435::verified/20250` A: 27 missed visible (27 original) -> **state shared across test files**; source: miss_diagnosis_b3.json (shared build; holders' files against the missed tests')
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10449::verified/20241` A: 2 missed visible (2 original) -> **state shared within a test file**; source: miss_diagnosis_b3.json (shared build; holders' files against the missed tests')
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10451::lite/20240723_` A: 2 missed visible (2 original) -> **state shared within a test file**; source: miss_diagnosis_b3.json (shared build; holders' files against the missed tests')
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10451::lite/20240725_` A: 6 missed visible (19 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20241` A: 13 missed visible (13 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20250` A: 249 missed visible (249 original) -> **state shared across test files** (mixed: state shared across test files 192, not diagnosed 57); source: miss_diagnosis_b3.json (shared build; holders' files against the missed tests')
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20251` A: 21 missed visible (21 original) -> **state shared across test files**; source: miss_diagnosis_b3.json (shared build; holders' files against the missed tests')
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11445::verified/20250` A: 9 missed visible (9 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11510::verified/20241` A: 9 missed visible (9 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11544::test/20240728_` A: 9 missed visible (10 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9591::verified/202505` A: 198 missed visible (198 original) -> **state shared across test files** (mixed: state shared across test files 178, not diagnosed 20); source: miss_diagnosis_b3.json (shared build; holders' files against the missed tests')
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9591::verified/202507` A: 1 missed visible (1 original) -> **state shared within a test file**; source: miss_diagnosis_b3.json (shared build; holders' files against the missed tests')
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9698::verified/202409` A: 198 missed visible (198 original) -> **state shared across test files** (mixed: state shared across test files 178, not diagnosed 20); source: miss_diagnosis_b3.json (shared build; holders' files against the missed tests')
- B3 sympy__sympy `sympy__sympy-20801::verified/20250627_ag` A: 182 missed visible (250 original) -> **state shared within a test file** (mixed: file that fails to import or collect 35, state shared within a test file 136, tool-specific (testmon: no record holds the changed block) 11); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21101::test/20241103_OpenHa` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21101::test/20250131_amazon` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21286::test/20250131_amazon` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21370::test/20241121_autoco` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21379::lite/20240806_SuperC` A: 103 missed visible (104 original) -> **state shared within a test file** (mixed: state shared within a test file 88, tool-specific (testmon: no record holds the changed block) 14, file read as data 1); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21379::verified/20241202_am` A: 4 missed visible (4 original) -> **state shared within a test file** (mixed: state shared within a test file 3, file read as data 1); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21379::verified/20250726_mi` A: 4 missed visible (4 original) -> **state shared within a test file** (mixed: state shared within a test file 3, tool-specific (testmon: no record holds the changed block) 1); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21432::test/20240728_sweage` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21436::test/20241121_autoco` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21596::verified/20250117_wa` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-21952::test/20241103_OpenHa` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22080::verified/20240728_sw` A: 1 missed visible (1 original) -> **state shared within a test file**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22080::verified/20250405_am` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22080::verified/20250930_za` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22080::verified/20251110_fr` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22098::test/20240820_honeyc` A: 876 missed visible (902 original) -> **tool-specific (testmon: no record holds the changed block)** (mixed: file that fails to import or collect 66, state shared within a test file 382, tool-specific (testmon: no record holds the changed block) 428); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22236::test/20240820_honeyc` A: 1 missed visible (1 original) -> **state shared within a test file**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22402::test/20241121_autoco` A: 294 missed visible (295 original) -> **state shared within a test file** (mixed: state shared within a test file 264, tool-specific (testmon: no record holds the changed block) 30); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22456::verified/20240620_sw` A: 4 missed visible (15 original) -> **file that fails to import or collect** (mixed: file that fails to import or collect 2, tool-specific (testmon: no record holds the changed block) 1, file read as data 1); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22456::verified/20241016_ep` A: 194 missed visible (214 original) -> **state shared within a test file** (mixed: file that fails to import or collect 12, state shared within a test file 126, tool-specific (testmon: no record holds the changed block) 56); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22714::lite/20241203_Kortix` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22714::verified/20250527_am` A: 842 missed visible (865 original) -> **state shared within a test file** (mixed: file that fails to import or collect 70, state shared within a test file 407, tool-specific (testmon: no record holds the changed block) 365); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22840::lite/20241220_PatchK` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22840::test/20241121_autoco` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-22914::verified/20250720_mi` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-23262::verified/20241002_li` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-23413::test/20240820_honeyc` A: 5 missed visible (11 original) -> **tool-specific (testmon: no record holds the changed block)** (mixed: file that fails to import or collect 1, tool-specific (testmon: no record holds the changed block) 3, file read as data 1); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-23413::verified/20240728_sw` A: 4 missed visible (9 original) -> **tool-specific (testmon: no record holds the changed block)** (mixed: file that fails to import or collect 1, tool-specific (testmon: no record holds the changed block) 3); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-23534::verified/20240920_so` A: 2 missed visible (10 original) -> **state shared within a test file**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-23808::test/20250131_amazon` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-23808::test/20250227_sweage` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-23950::verified/20240918_li` A: 5 missed visible (5 original) -> **state shared within a test file**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-24066::verified/20250720_mi` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-24152::lite/20250515_codart` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-24213::verified/20241016_ep` A: 893 missed visible (909 original) -> **tool-specific (testmon: no record holds the changed block)** (mixed: file that fails to import or collect 78, state shared within a test file 97, tool-specific (testmon: no record holds the changed block) 718); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-24562::verified/20250110_bl` A: 1 missed visible (1 original) -> **file read as data**; source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-24661::verified/20241106_na` A: 20 missed visible (21 original) -> **state shared within a test file** (mixed: state shared within a test file 18, tool-specific (testmon: no record holds the changed block) 2); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-24661::verified/20241212_go` A: 18 missed visible (240 original) -> **state shared within a test file** (mixed: file that fails to import or collect 2, state shared within a test file 12, tool-specific (testmon: no record holds the changed block) 4); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-24661::verified/20250110_bl` A: 14 missed visible (15 original) -> **state shared within a test file** (mixed: state shared within a test file 12, tool-specific (testmon: no record holds the changed block) 1, file read as data 1); source: sympy_diag.json (testmon)
- B3 sympy__sympy `sympy__sympy-24909::test/20240728_sweage` A: 889 missed visible (911 original) -> **tool-specific (testmon: no record holds the changed block)** (mixed: file that fails to import or collect 72, state shared within a test file 148, tool-specific (testmon: no record holds the changed block) 669); source: sympy_diag.json (testmon)

### NameRTS

- B1 loguru `9311c763bb3528f87c3c5a13a25ec7387f2cc545` S: 17 missed visible (17 original) -> **tool-specific (NameRTS: does not track pytest's configuration)**; source: MISS_CAUSES: ValueRTS ran the full suite (pytest's configuration changed (pyproject.toml)); namerts_verify why: test file changed in the commit 17
- B1 loguru `a068c14ba6a5cdfb239b60e89e72262494ff653f` F: 30 missed visible (30 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item; namerts_verify why: None 30
- B1 loguru `dcf42d962567723c0195bb8b2bb6fd764ecf41ae` F: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item; namerts_verify why: None 1
- B1 pvlib `258f78f61c3c47dbf2ed8b12d997f0c08d3fedb6` S: 1 missed visible (1 original) -> **file that fails to import or collect**; source: MISS_CAUSES: whole file failed to import or collect; namerts_verify why: test file deleted in the commit 1
- B1 pvlib `ae7de9738e9714c5a87faece94f5f202486499ce` S: 1 missed visible (1 original) -> **removed or renamed name**; source: MISS_CAUSES message names first_solar_spectral_correction, which the pair removes or renames; namerts_verify why: test file changed in the commit 1
- B1 pvlib `c18c79670528172194608ca60f84e517350fb94e` S: 1 missed visible (1 original) -> **removed or renamed name**; source: MISS_CAUSES message names sapm_spectral_loss, which the pair removes or renames; namerts_verify why: test file changed in the commit 1
- B1 pygments `6a62df1d1fc77af7e9fc61325ef376297cadffbb` S: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item; namerts_verify why: None 1
- B1 pygments `7a45519e886fb5bda97830535720c7a56d9bf150` S: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item; namerts_verify why: None 1
- B1 pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` S: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item; namerts_verify why: None 1
- B1 pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` F: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item; namerts_verify why: None 1
- B1 pygments `9c436b34ccafdf9376527f66c6e587ffe0d1b84c` S: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item; namerts_verify why: None 1
- B1 pygments `ba6c1d6d6c1545b383e74c0d8eed9cc5ca780c6c` S: 2 missed visible (2 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item; namerts_verify why: None 2
- B1 pygments `c97c0b54f58d496e34f4b37eb9d0c482e79e21b3` S: 1 missed visible (1 original) -> **not diagnosed**; namerts_verify why: None 1
- B1 pygments `dab45b6e440a4b3bd05439b425858d94ddb4a5d8` S: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item; namerts_verify why: None 1
- B1 seaborn `03d703b80f0fcc20a037d476af0d1fb25b5f3870` S: 1 missed visible (1 original) -> **file that fails to import or collect**; source: MISS_CAUSES: whole file failed to import or collect; namerts_verify why: test file changed in the commit 1
- B1 seaborn `3d3d715989d1a9cecc2b08fb23c695b6bb686754` S: 1 missed visible (1 original) -> **file that fails to import or collect**; source: MISS_CAUSES: whole file failed to import or collect; namerts_verify why: test file deleted in the commit 1
- B1 seaborn `785708f4a4b5a4497958fa611df78da96b311879` S: 1 missed visible (1 original) -> **file that fails to import or collect**; source: MISS_CAUSES: whole file failed to import or collect; namerts_verify why: test file changed in the commit 1
- B1 sphinx `1156555fcc63a065424ee5718ea037884745943a` S: 1 missed visible (1 original) -> **not diagnosed**; namerts_verify why: order-dependent failure (test file unchanged) 1
- B1 sphinx `dcfaa98e80727418b3f5ad631ecdf82507180584` S: 1 missed visible (1 original) -> **not diagnosed**; namerts_verify why: order-dependent failure (test file unchanged) 1
- B1 sphinx `fdf5411c1c329c8242eef939dfc639e03f1ba42c` S: 1 missed visible (1 original) -> **not diagnosed**; namerts_verify why: order-dependent failure (test file unchanged) 1
- B1 sqlalchemy `f1693787ade67c1dbb62b2295122814c3abe3ae9` S: 13 missed visible (13 original) -> **removed or renamed name**; source: MISS_CAUSES message names secondary_covers_parent_primary_key, which the pair removes or renames; namerts_verify why: None 13
- B1 sqlglot `cb5d8da1bac8eafb2b64618ff205dddbe53664f7` S: 1 missed visible (1 original) -> **not diagnosed**; namerts_verify why: None 1
- B1 sympy `155ebb1e55809340e320dd892d5d7378d61f77e4` F: 1 missed visible (1 original) -> **not diagnosed**; namerts_verify why: None 1
- B1 sympy `8fcd3ac17435863ffe007ee62e7e8aca997e082b` S: 1 missed visible (1 original) -> **not diagnosed**; namerts_verify why: not S-only: S equals F (no test file changed) 1
- B1 sympy `8fcd3ac17435863ffe007ee62e7e8aca997e082b` F: 1 missed visible (1 original) -> **not diagnosed**; namerts_verify why: None 1
- B1 sympy `f340d66ac76531c8d9e89c67cee6938d1d83f46c` F: 1 missed visible (1 original) -> **not diagnosed**; namerts_verify why: None 1
- B1b sphinx-doc__sphinx `sphinx-doc__sphinx-10353` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sphinx-doc__sphinx `sphinx-doc__sphinx-10551` R: 7 missed visible (7 original) -> **not diagnosed**
- B1b sphinx-doc__sphinx `sphinx-doc__sphinx-11502` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sphinx-doc__sphinx `sphinx-doc__sphinx-11503` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sphinx-doc__sphinx `sphinx-doc__sphinx-11544` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sphinx-doc__sphinx `sphinx-doc__sphinx-8599` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sphinx-doc__sphinx `sphinx-doc__sphinx-9658` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sphinx-doc__sphinx `sphinx-doc__sphinx-9987` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sympy__sympy `sympy__sympy-21614` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sympy__sympy `sympy__sympy-21769` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sympy__sympy `sympy__sympy-24353` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b sympy__sympy `sympy__sympy-24661` R: 1 missed visible (1 original) -> **not diagnosed**
- B3 mwaskom__seaborn `mwaskom__seaborn-3187::verified/20250720` A: 26 missed visible (26 original) -> **not diagnosed**
- B3 pydata__xarray `pydata__xarray-6721::verified/20250726_m` A: 11643 missed visible (11643 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)
- B3 pydata__xarray `pydata__xarray-6938::verified/20240820_e` A: 11693 missed visible (11693 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)
- B3 pydata__xarray `pydata__xarray-7229::verified/20250726_m` A: 11825 missed visible (11825 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)
- B3 pydata__xarray `pydata__xarray-7233::verified/20250726_m` A: 1986 missed visible (1986 original) -> **not diagnosed**
- B3 pydata__xarray `pydata__xarray-7393::verified/20250720_m` A: 11950 missed visible (11950 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)
- B3 pylint-dev__pylint `pylint-dev__pylint-4492::test/20240728_s` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 pylint-dev__pylint `pylint-dev__pylint-4970::verified/202507` A: 1205 missed visible (1205 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)
- B3 pylint-dev__pylint `pylint-dev__pylint-5136::test/20250131_a` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 pylint-dev__pylint `pylint-dev__pylint-5231::test/20240620_s` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 pylint-dev__pylint `pylint-dev__pylint-5231::test/20240728_s` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 pylint-dev__pylint `pylint-dev__pylint-5231::test/20240820_h` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 pylint-dev__pylint `pylint-dev__pylint-5231::test/20241103_O` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10021::test/20240620_` A: 5 missed visible (5 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10021::test/20240820_` A: 5 missed visible (5 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10449::verified/20240` A: 5 missed visible (5 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10451::lite/20240723_` A: 17 missed visible (17 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10451::lite/20240725_` A: 428 missed visible (428 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20241` A: 1343 missed visible (1343 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11445::verified/20250` A: 232 missed visible (232 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11503::test/20250131_` A: 24 missed visible (24 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11510::verified/20241` A: 34 missed visible (34 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11510::verified/20250` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11544::test/20240728_` A: 1410 missed visible (1410 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9591::verified/202505` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9591::verified/202507` A: 5 missed visible (5 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9602::verified/202409` A: 5 missed visible (5 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9602::verified/202507` A: 1650 missed visible (1650 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9658::verified/202410` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9658::verified/202506` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9698::verified/202409` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9829::test/20240820_h` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9931::test/20240620_s` A: 5 missed visible (5 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-21101::test/20250131_amazon` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-21286::test/20250131_amazon` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-21370::test/20241121_autoco` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-21379::lite/20240806_SuperC` A: 8 missed visible (8 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-21379::verified/20241202_am` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-21436::test/20241121_autoco` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-21596::verified/20250117_wa` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-21614::lite/20241117_reprod` A: 9915 missed visible (9915 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)
- B3 sympy__sympy `sympy__sympy-21930::verified/20250720_mi` A: 10088 missed visible (10088 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)
- B3 sympy__sympy `sympy__sympy-21952::test/20241103_OpenHa` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-22080::verified/20250405_am` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-22080::verified/20250807_mi` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-22236::test/20240820_honeyc` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-22402::test/20241121_autoco` A: 10 missed visible (10 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-22714::lite/20241203_Kortix` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-22840::lite/20241128_SWE-Fi` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-22840::lite/20241220_PatchK` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-22840::test/20241121_autoco` A: 3 missed visible (3 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-22914::verified/20241001_nf` A: 10353 missed visible (10353 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)
- B3 sympy__sympy `sympy__sympy-23117::lite/20250207_aegis_` A: 10395 missed visible (10395 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)
- B3 sympy__sympy `sympy__sympy-23262::verified/20241002_li` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-23413::test/20240820_honeyc` A: 9 missed visible (9 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-23808::test/20250131_amazon` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-23808::test/20250227_sweage` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-24152::lite/20250515_codart` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-24539::verified/20250720_mi` A: 10654 missed visible (10654 original) -> **file that fails to import or collect**; source: B3 row: session-level collection failure caused by the patch (b3.py causal rule)

### EkstaP

- B1 loguru `a068c14ba6a5cdfb239b60e89e72262494ff653f` F: 30 missed visible (30 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item
- B1 loguru `dcf42d962567723c0195bb8b2bb6fd764ecf41ae` F: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item
- B1 pygments `6a62df1d1fc77af7e9fc61325ef376297cadffbb` S: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item
- B1 pygments `7a45519e886fb5bda97830535720c7a56d9bf150` S: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item
- B1 pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` S: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item
- B1 pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` F: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item
- B1 pygments `9c436b34ccafdf9376527f66c6e587ffe0d1b84c` S: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item
- B1 pygments `ba6c1d6d6c1545b383e74c0d8eed9cc5ca780c6c` S: 2 missed visible (2 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item
- B1 pygments `c97c0b54f58d496e34f4b37eb9d0c482e79e21b3` S: 1 missed visible (1 original) -> **not diagnosed**
- B1 pygments `dab45b6e440a4b3bd05439b425858d94ddb4a5d8` S: 1 missed visible (1 original) -> **failing test is not a Python test file, which the tool does not treat as a test**; source: PLAN.md 15: every missed failing test is a non-Python item
- B1b pylint-dev__pylint `pylint-dev__pylint-5175` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b pytest-dev__pytest `pytest-dev__pytest-11148` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b pytest-dev__pytest `pytest-dev__pytest-11178` R: 1 missed visible (1 original) -> **not diagnosed**
- B1b pytest-dev__pytest `pytest-dev__pytest-8428` R: 3 missed visible (3 original) -> **not diagnosed**
- B3 pylint-dev__pylint `pylint-dev__pylint-5231::test/20240820_h` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 pytest-dev__pytest `pytest-dev__pytest-11148::lite/20241128_` A: 2 missed visible (2 original) -> **not diagnosed**
- B3 pytest-dev__pytest `pytest-dev__pytest-11178::test/20240728_` A: 9 missed visible (9 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-21436::test/20241121_autoco` A: 1 missed visible (1 original) -> **not diagnosed**
- B3 sympy__sympy `sympy__sympy-24152::lite/20250515_codart` A: 1 missed visible (1 original) -> **not diagnosed**



## testmon's new incomplete cases: the 24 Dec read-only diagnosis beside

stats_causes classes cases it cannot match to a stored diagnosis "not diagnosed". For testmon's cases that are incomplete only with the re-recorded rows, the read-only check of the new databases (NIGHT_WATCH_1221.md 2026-12-24T08:01Z) found:

- B1 9bce2eec: import-time value: tests/test_telemetry_registry.py::test_registry_matches_the_expected_names reads module-level values built at import (testmon's import-time blind spot)
- B3 sphinx-doc__sphinx-10673: test_versioning.py: the module fixture's coverage is credited to the file's first test (test_get_ratio, selected); test_setup_command.py runs setup.py in a subprocess
- B3 sphinx-doc__sphinx-11445: shared fixture credited to the first test (test_versioning.py module fixture)
- B3 sphinx-doc__sphinx-11510: shared fixture credited to the first test (test_versioning.py module fixture)
- B3 sphinx-doc__sphinx-11544: shared fixture credited to the first test (test_versioning.py module fixture)
