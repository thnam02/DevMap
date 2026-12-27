# Recording step and selection step: interpreter and environment (user, 21 December 2026)

Measured with env_compare.py on loguru's first counted B1 pair (loguru.json), tag `proviso-v2.6.1`, B1's harness order;
the rest read in the tag's code. The tool gives every import-time snapshot an environment it builds itself, in one
function (importstate.snapshot), used by warming at recording and by the selection alike.

**Same in both steps:** the interpreter (the project's own); PATH, HOME, PYTHONDONTWRITEBYTECODE, PYTHONHASHSEED (0 for the two
snapshots that are compared), DC_VALUE_BUDGET, DC_DUNDERS, DC_HEAP_PAD (0). The harness runs both steps in one process,
and its environment did not change between them.

**Different, by the tool's design, and the same in v2.6.0 without warming:**

| Variable | Recording (base snapshot) | Selection |
|---|---|---|
| PYTHONPATH | an exported copy of the base commit | the working tree (and one base copy for the import-only pass) |
| DC_CLOCK_SHIFT, other DC_HEAP_PAD / PYTHONHASHSEED values | only on the extra base samples that find values varying by themselves | not set (0) |
| DC_IMPORT_ONLY | 0 | 0, and 1 for the import-only pass |
| DC_TREE_KEYS, DC_TREE_BUDGET, DC_UNTRACKED | when the base has varying values | when the base has varying values, or the tree has untracked .py files |

These are read by the tool's own snapshot program; DC_CLOCK_SHIFT also moves the clock the code sees in those samples.

**Set for the test runs of the recording but for no import-time snapshot, in either step:** TMPDIR (datasette), PROVISO_PY,
PYTHONPYCACHEPREFIX, PROVISO_OFF/MODE (ablation only), MALLOC_ARENA_MAX (sqlglot, cloud); and the test runs leave
PYTHONHASHSEED unset. The compared import-time values come from the snapshots, not from the test runs.

**What would matter:** a selection started with another HOME, PATH, interpreter or DC_VALUE_BUDGET than the recording. The
cached base would then hold values from the other setting (the cache key holds the code, the Python version and the
fixes that are on, not these variables). In B1c step 4 both steps must therefore run in one process, as B1 does; the
step-4 runner is not written yet and this is a condition on it.
