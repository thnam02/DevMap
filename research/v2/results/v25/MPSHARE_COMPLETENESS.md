# Part 1 (v2.5-dev 28cdcbe, shared worker groups): completeness check, import-time code

Read-only diagnosis, 2026-11-29. Source: `~/proviso-work/v2/sqlglot/v25/mpshare-complete/complete.json` and `file.default.json` (`mpshare_eval.py complete`). Companion to `results/v25/mpshare_eval.md`.

## Completeness: are the functions missing from own + group code that runs at import?

Map: v2.5-dev 28cdcbe recorder, `tests/test_optimizer.py` recorded whole at sqlglot aa64321744 (`mpshare_eval.py complete`, `file.default.json`). "Missing from own + group" = functions a test ran when run in process but absent from its own record and from the shared-group records it lists.

import_funcs computed read-only with `importstate.import_funcs_of` (the import-only pass: functions whose code starts while each of the map's 131 snapshot files is imported) on a scratch checkout of the same commit, once with the v2.5-dev 28cdcbe src and once with the frozen v2.3.2 src: both give the same 1673 functions. The map's own `__global__` funcs (1199, what the recorder saw run at import) are all inside that set.

Distinct functions: 16; in import_funcs: 15; not in import_funcs: 1.

| Function (file:line) | Qualified name | Missing for test(s) | In import_funcs? | In the map's `__global__`? |
|---|---|---|---|---|
| `sqlglot/dialects/dialect.py:169` | `_with_strict_time_inverse` | test_optimize, test_qualify_tables, test_normalize | yes | yes |
| `sqlglot/dialects/dialect.py:273` | `_Dialect.__new__` | test_optimize, test_qualify_tables, test_normalize | yes | yes |
| `sqlglot/dialects/dialect.py:329` | `_Dialect.__new__.get_start_end` | test_optimize, test_qualify_tables, test_normalize | yes | yes |
| `sqlglot/dialects/dialect.py:331` | `(comprehension or lambda on: `(`)` | test_optimize, test_qualify_tables, test_normalize | yes | yes |
| `sqlglot/generator.py:34` | `unsupported_args` | test_optimize, test_qualify_tables, test_normalize, test_qualify_columns | yes | yes |
| `sqlglot/generator.py:48` | `unsupported_args.decorator` | test_optimize, test_qualify_tables, test_normalize, test_qualify_columns | yes | yes |
| `sqlglot/optimizer/__init__.py:50` | `__getattr__` | test_optimize | **no** | no |
| `sqlglot/parser.py:68` | `binary_range_parser` | test_optimize, test_qualify_tables, test_qualify_columns | yes | yes |
| `sqlglot/parser.py:110` | `build_extract_json_with_path` | test_optimize, test_qualify_tables, test_qualify_columns | yes | yes |
| `sqlglot/tokens.py:32` | `_convert_quotes` | test_optimize, test_qualify_tables, test_normalize | yes | yes |
| `sqlglot/tokens.py:33` | `(comprehension or lambda on: `return dict((item, item) if isinstance(item, str) else (item[0], item[`)` | test_optimize, test_qualify_tables, test_normalize | yes | yes |
| `sqlglot/tokens.py:36` | `_quotes_to_format` | test_optimize, test_qualify_tables, test_normalize | yes | yes |
| `sqlglot/tokens.py:82` | `_TokenizerBase.__init_subclass__` | test_optimize, test_qualify_tables, test_normalize | yes | yes |
| `sqlglot/tokens.py:100` | `(comprehension or lambda on: `if not any(`)` | test_optimize, test_qualify_tables, test_normalize | yes | yes |
| `sqlglot/tokens.py:114` | `(comprehension or lambda on: `cls._KEYWORD_TRIE = new_trie(`)` | test_optimize, test_qualify_tables, test_normalize | yes | yes |
| `sqlglot/tokens.py:122` | `(comprehension or lambda on: `if " " in key or any(single in key for single in cls.SINGLE_TOKENS)`)` | test_optimize, test_qualify_tables, test_normalize | yes | yes |

**Not all are in import_funcs. One is not:** `sqlglot/optimizer/__init__.py:50`, the package's module-level `__getattr__` (PEP 562 lazy attributes: it imports `sqlglot.optimizer.<name>` the first time an attribute is looked up). It runs when code looks up a lazy attribute, not while the package is imported. Missing for one test: `tests/test_optimizer.py::TestOptimizer::test_optimize`.
- It is still in a record that test lists: the map's `<session>` fixture record holds it (as does the own record of test_canonicalize). That is why test_optimize's "missing from all its records" is 15, not 16: the one function not covered by import_funcs is covered by the session fixture record.
- The other 15 are in import_funcs (and in `__global__`), so an edit to them is seen as a change to import-time code, not through per-test records.
- test_qualify_columns' in-process run exited 1 (`complete.json` inproc_exit), so its 4 missing functions come from a run that had a failure; all 4 are among the 15 in import_funcs.

