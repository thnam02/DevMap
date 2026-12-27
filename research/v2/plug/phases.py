"""(user, 2026-12-17) pytest plugin, observing only: pytest's own set-up, call and teardown durations for every test,
{node id: {"setup": s, "call": s, "teardown": s}}, written to PHASES_OUT at the session's end. Loaded beside `outcomes` in
the plain runs only when the harness is asked to (PROVISO_PHASES=1, pipeline.run_tests); it changes nothing in the run."""
import json
import os

_p = {}


def pytest_runtest_logreport(report):
    d = _p.setdefault(report.nodeid, {"setup": 0.0, "call": 0.0, "teardown": 0.0})
    d[report.when] = d.get(report.when, 0.0) + report.duration


def pytest_sessionfinish(session, exitstatus):
    out = os.environ.get("PHASES_OUT")
    if out:
        with open(out, "w") as fh:
            json.dump(_p, fh)
