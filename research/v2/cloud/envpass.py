"""cloud/envpass.py SCRIPT [ARGS] (cloud, night watch 2026-12-20): runs SCRIPT as __main__ with pipeline.env() passing on
MALLOC_ARENA_MAX from the job's environment (pipeline.env builds the test runs' environment from scratch). Set per
project by ~/cloud-queue/unit_props (sqlglot, dask: the PC's malloc arena count; TOOL_ADJUSTMENTS.md). Nothing changes
when the variable is unset. pipeline.py itself is unchanged (the PC's runs)."""
import os
import runpy
import sys

sys.path.insert(0, os.getcwd())
import pipeline as PL  # noqa: E402

_ENV = PL.env


def _env(*a, **k):
    e = _ENV(*a, **k)
    for v in ("MALLOC_ARENA_MAX",):
        if os.environ.get(v):
            e.setdefault(v, os.environ[v])
    return e


PL.env = _env
script = sys.argv[1]
sys.argv = sys.argv[1:]
runpy.run_path(script, run_name="__main__")
