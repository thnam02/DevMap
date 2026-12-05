"""pytest plugin for cfg_excluded.py: records every file pytest's collection reaches (after the project's own ignore
rules) and collects nothing from it, so no test module is imported. Writes the list to $CFGEXCL_OUT/<pid>.json (one
file per process, so xdist workers from a project's addopts are covered too)."""
import json
import os

import pytest

_seen = set()

if int(pytest.__version__.split(".")[0]) >= 7:
    @pytest.hookimpl(hookwrapper=True)
    def pytest_collect_file(file_path, parent):
        _seen.add(str(file_path))
        outcome = yield
        outcome.force_result([])
else:
    @pytest.hookimpl(hookwrapper=True)
    def pytest_collect_file(path, parent):
        _seen.add(str(path))
        outcome = yield
        outcome.force_result([])


def pytest_sessionfinish(session):
    out = os.environ.get("CFGEXCL_OUT")
    if out:
        with open(os.path.join(out, f"{os.getpid()}.json"), "w") as f:
            json.dump(sorted(_seen), f)
