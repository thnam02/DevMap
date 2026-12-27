"""plug/cwdguard.py (user, 2026-12-24; TOOL_ADJUSTMENTS.md): for testmon's runs only. pytest-testmon 2.2.0 writes its
records in batches of 250 tests and restarts coverage at each batch close (os.path.abspath of the working directory);
when a test has removed the working directory (B1 datasette's make_app_client chdirs into a TemporaryDirectory and
never changes back), the batch close raises, the run ends in INTERNALERROR, and the database keeps only the batches
written before it (results/PAPER_CHECKS_1224_RUNS.md). This plugin puts the process back in the run's starting
directory:
  - after any test phase (setup, call, teardown) in which the working directory has been removed (nothing can use a
    removed directory, so the test is not affected);
  - after a test's teardown, if the working directory has changed (never during a test, so a test that relies on its
    own chdir sees it until its teardown has run).
It deselects nothing, changes no outcome it can avoid changing and records what it did: CWDGUARD_OUT (optional) gets
{"restored_gone": [...], "restored_changed": [...], "tests": N} as JSON at the end of the session.
"""
import json
import os

import pytest

_start = [None]
_state = {"restored_gone": [], "restored_changed": [], "tests": 0}


def _cwd():
    try:
        return os.getcwd()
    except FileNotFoundError:
        return None


def pytest_configure(config):
    _start[0] = _cwd() or str(config.rootpath)


def _restore(item, when, after_teardown):
    c = _cwd()
    if c is None:
        os.chdir(_start[0])
        _state["restored_gone"].append([item.nodeid, when])
    elif after_teardown and c != _start[0]:
        os.chdir(_start[0])
        _state["restored_changed"].append([item.nodeid, when, c])


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_setup(item):
    _state["tests"] += 1
    yield
    _restore(item, "setup", False)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_call(item):
    yield
    _restore(item, "call", False)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_teardown(item, nextitem):
    yield
    _restore(item, "teardown", True)


def pytest_sessionfinish(session):
    out = os.environ.get("CWDGUARD_OUT")
    if out:
        with open(out, "w") as fh:
            json.dump({**_state, "start": _start[0], "n_restored_gone": len(_state["restored_gone"]),
                       "n_restored_changed": len(_state["restored_changed"])}, fh)
