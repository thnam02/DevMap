"""pytest plugin (end_to_end.py measure, user 2026-12-06): where a test run's time goes besides the tests' call phase.
Writes E2E_PHASES_OUT: startup_collect_s (from E2E_T0, the harness's clock just before the process started, to the end
of collection), fixture_s (the sum of every test's set-up and teardown phases), call_s, and session_end (epoch s when
the session finished). No tracing."""
import json
import os
import time

_t = {"setup": 0.0, "call": 0.0, "teardown": 0.0}
_c = {}


def pytest_collection_finish(session):
    _c["collected"] = time.time()
    _c["collected_mono"] = time.monotonic()   # (2026-12-11, user) the monotonic clock beside the wall clock


def pytest_runtest_logreport(report):
    if report.when in _t:
        _t[report.when] += report.duration


def pytest_sessionfinish(session, exitstatus):
    t0 = float(os.environ.get("E2E_T0", "0") or 0)
    t0m = float(os.environ.get("E2E_T0_MONO", "0") or 0)
    out = {"startup_collect_s": round(_c["collected"] - t0, 2) if t0 and "collected" in _c else None,
           "fixture_s": round(_t["setup"] + _t["teardown"], 2), "setup_s": round(_t["setup"], 2),
           "teardown_s": round(_t["teardown"], 2), "call_s": round(_t["call"], 2), "session_end": time.time(),
           "startup_collect_mono_s": round(_c["collected_mono"] - t0m, 2) if t0m and "collected_mono" in _c else None,
           "session_end_mono": time.monotonic()}
    json.dump(out, open(os.environ["E2E_PHASES_OUT"], "w"))
