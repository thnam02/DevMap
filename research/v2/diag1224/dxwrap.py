"""dxwrap (diagnosis 2026-12-24, scratch only): logs, without changing anything testmon does, every file name that
reaches testmon's SourceTree.get_file without a "." in it, with the test context(s) whose coverage carried it, plus
each batch write (test count) and session end. Output: DXWRAP_OUT (JSON lines)."""
import json
import os
import sys
import time

OUT = os.environ.get("DXWRAP_OUT")
_n = [0]


def _w(**kw):
    if OUT:
        with open(OUT, "a") as fh:
            fh.write(json.dumps({"t": round(time.time(), 2), "pid": os.getpid(), **kw}, default=str) + "\n")


def pytest_configure(config):
    try:
        from testmon import testmon_core as tc
    except Exception as e:  # noqa: BLE001
        _w(ev="no_testmon", err=repr(e))
        return
    orig_fp = tc.TestmonData.get_tests_fingerprints

    def get_tests_fingerprints(self, nodes_files_lines, reports):
        bad = {}
        for ctx, files in nodes_files_lines.items():
            for fn in files:
                if "." not in fn and os.path.exists(os.path.join(self.rootdir, fn)):
                    p = os.path.join(self.rootdir, fn)
                    bad.setdefault(fn, {"isdir": os.path.isdir(p), "islink": os.path.islink(p),
                                        "size": None if os.path.isdir(p) else os.path.getsize(p),
                                        "head": None if os.path.isdir(p) else open(p, "rb").read(120).decode("latin1"),
                                        "contexts": []})["contexts"].append(ctx)
        _w(ev="fingerprints", n_contexts=len(nodes_files_lines), cwd=_cwd(), bad=bad)
        try:
            return orig_fp(self, nodes_files_lines, reports)
        except Exception as e:  # noqa: BLE001
            _w(ev="fingerprints_raised", err=repr(e))
            raise
    tc.TestmonData.get_tests_fingerprints = get_tests_fingerprints
    _w(ev="configured", rootdir=str(config.rootpath), argv=sys.argv)


def _cwd():
    try:
        return os.getcwd()
    except FileNotFoundError:
        return None


def pytest_runtest_logfinish(nodeid, location):
    _n[0] += 1
    if _n[0] % 250 == 0 or 1240 <= _n[0] <= 1260:
        import resource
        _w(ev="test", n=_n[0], nodeid=nodeid, cwd=_cwd(), maxrss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)


def pytest_sessionfinish(session, exitstatus):
    _w(ev="sessionfinish", n=_n[0], exitstatus=int(exitstatus), cwd=_cwd())


def pytest_unconfigure(config):
    _w(ev="unconfigure", n=_n[0])


_sess = [None]


def pytest_sessionstart(session):
    _sess[0] = session


def pytest_runtest_logreport(report):
    stop = int(os.environ.get("DXWRAP_STOP_AFTER") or 0)
    if stop and report.when == "teardown" and _n[0] + 1 >= stop and _sess[0] is not None:
        _sess[0].shouldstop = f"dxwrap: stop after {stop} tests (diagnosis)"



import signal as _signal  # noqa: E402


@__import__("pytest").hookimpl(trylast=True)
def pytest_runtest_teardown(item, nextitem):
    k = int(os.environ.get("DXWRAP_KILL_AFTER") or 0)
    if k and _n[0] + 1 >= k:
        _w(ev="kill", n=_n[0] + 1, nodeid=item.nodeid)
        os.kill(os.getpid(), _signal.SIGKILL)
