"""pytest plugin: {node id: [passed, seconds]} for every test (call phase; a failing setup counts as a failure), and
{test file: [False, 0]} for a test module that fails to collect. Output path in OUTCOMES_OUT. No tracing.
(2026-12-06, user) Skips are also written, apart, to <OUTCOMES_OUT>.skips: {node id: "setup" | "call" | "teardown" |
"xfail"}, the phase in which the test skipped (a skip at set-up leaves the test out of the outcomes; a pytest.skip() in
the test's body is a passed call there). The outcomes themselves are unchanged."""
import json, os
_r = {}
_s = {}


def pytest_runtest_logreport(report):
    if report.skipped:
        _s[report.nodeid] = "xfail" if hasattr(report, "wasxfail") else report.when
    if report.when == "call":
        ok, t = _r.get(report.nodeid, [True, 0.0])
        _r[report.nodeid] = [ok and not report.failed, t + report.duration]
    elif report.failed:  # setup/teardown error
        _r[report.nodeid] = [False, _r.get(report.nodeid, [True, 0.0])[1] + report.duration]


def pytest_collectreport(report):
    if report.failed and report.nodeid.endswith(".py"):
        _r[report.nodeid] = [False, 0.0]


def pytest_sessionfinish(session, exitstatus):
    json.dump(_r, open(os.environ["OUTCOMES_OUT"], "w"))
    json.dump(_s, open(os.environ["OUTCOMES_OUT"] + ".skips", "w"))
