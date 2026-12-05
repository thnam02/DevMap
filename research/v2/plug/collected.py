"""pytest plugin: the node ids that remain after collection and deselection (e.g. by pytest-testmon), written to
COLLECTED_OUT; independent of output verbosity, which a project's addopts can change. (2026-12-03) With
COLLECTED_ERRORS_OUT set, also the node ids whose collection failed (a test file that fails to import), for the visible
scoring rule; without it nothing else changes. (2026-12-05) With COLLECTED_TESTMON_OUT set, also pytest-testmon's own
status for this run (its header message, whether its selection and collection are active), which -q hides."""
import json, os

import pytest

_ERRORS = []


def pytest_collectreport(report):
    if report.failed:
        _ERRORS.append(report.nodeid)


@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    json.dump([it.nodeid for it in session.items], open(os.environ["COLLECTED_OUT"], "w"))
    if os.environ.get("COLLECTED_ERRORS_OUT"):
        json.dump(sorted(set(_ERRORS)), open(os.environ["COLLECTED_ERRORS_OUT"], "w"))
    if os.environ.get("COLLECTED_TESTMON_OUT"):
        tm = getattr(session.config, "testmon_config", None)
        json.dump(None if tm is None else {"message": tm.message, "select": tm.select, "collect": tm.collect},
                  open(os.environ["COLLECTED_TESTMON_OUT"], "w"))
