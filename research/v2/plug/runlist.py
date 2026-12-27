"""pytest plugin (user, 2026-12-08; sympy's noslow tool check): what this pytest process collected and ran, written to
RUNLIST_DIR/<pid>.json: the working directory, the arguments, the node ids left after collection and deselection,
the node ids deselected (by plug/noslow.py or any other plugin) and the collection errors. Passed only to the tools'
own runs of the first sympy instance of B3 and of B1b (NRTS_PYTEST_ARGS); it changes nothing in the run."""
import json
import os
import sys

import pytest

_DESELECTED = []
_ERRORS = []


def pytest_deselected(items):
    _DESELECTED.extend(it.nodeid for it in items)


def pytest_collectreport(report):
    if report.failed:
        _ERRORS.append(report.nodeid)


@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    d = os.environ.get("RUNLIST_DIR")
    if not d:
        return
    os.makedirs(d, exist_ok=True)
    json.dump({"pid": os.getpid(), "cwd": os.getcwd(), "argv": sys.argv[1:],
               "collect_only": bool(session.config.getoption("collectonly", False)),
               "items": [it.nodeid for it in session.items], "deselected": _DESELECTED,
               "collect_errors": sorted(set(_ERRORS))},
              open(os.path.join(d, f"{os.getpid()}.json"), "w"))
