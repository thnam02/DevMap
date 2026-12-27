"""sdprof.py (PLAN.md 12a D): a pytest plugin loaded after `-p statedeps` that times where the prototype's time goes,
without changing what it records. Output: JSON at SDPROF_OUT, else beside the record (STATEDEPS_OUT.sdprof.json), at the end of the session.

  scan            statedeps._scan in total, split into
    fingerprint     _module_cells (module globals and class attributes fingerprinted)
    modules_list    _package_modules (walk of sys.modules)
    caches          the rest of _scan (lru_cache checks, set differences)
  classify        _classify (byte-code analysis, once per code object)
  start           the PY_START callback (re-registered through a timing wrapper), count and time inside it
  audit           events seen by an audit hook while a test runs, by event name; with the measured cost per call of
                  statedeps._audit for a non-open event and for an open event, the estimated time
Not for any timing table.
"""
import json
import os
import sys
import time

import statedeps as S

T = {"scan": 0.0, "fingerprint": 0.0, "modules_list": 0.0, "classify": 0.0, "start": 0.0}
N = {"scan": 0, "fingerprint": 0, "modules_list": 0, "classify": 0, "start": 0}
EV: dict = {}
pc = time.perf_counter


def _timed(name, f):
    def w(*a, **k):
        t0 = pc()
        try:
            return f(*a, **k)
        finally:
            T[name] += pc() - t0
            N[name] += 1
    return w


S._scan = _timed("scan", S._scan)
S._module_cells = _timed("fingerprint", S._module_cells)
S._package_modules = _timed("modules_list", S._package_modules)
S._classify = _timed("classify", S._classify)
_orig_start = S._start


def _start(code, offset):
    t0 = pc()
    r = _orig_start(code, offset)
    T["start"] += pc() - t0
    N["start"] += 1
    return r


if S.OUT:
    S.mon.register_callback(S.TOOL, S.mon.events.PY_START, _start)


def _count(event, args):
    if S._on[0]:
        EV[event] = EV.get(event, 0) + 1


sys.addaudithook(_count)


def _per_call(f, args, n=20000):
    t0 = pc()
    for _ in range(n):
        f(*args)
    return (pc() - t0) / n


def pytest_sessionfinish(session, exitstatus):
    out = os.environ.get("SDPROF_OUT") or (S.OUT + ".sdprof.json" if S.OUT else None)   # the harness builds the test env
    if not out:
        return
    on = S._on[0]
    S._on[0] = True
    try:
        p = os.path.join(os.getcwd(), "setup.py")
        c_other = _per_call(S._audit, ("exec", (None,)))
        c_open = _per_call(S._audit, ("open", (p, "r", 0)))
    finally:
        S._on[0] = on
        S._wfiles.clear()
        S._rfiles.clear()
    opens = EV.get("open", 0)
    others = sum(EV.values()) - opens
    t0 = pc()
    json.dumps({"order": S._order, "tests": S._tests})
    dump_s = pc() - t0
    res = {"seconds": {k: round(v, 3) for k, v in T.items()}, "calls": N,
           "caches_s": round(T["scan"] - T["fingerprint"] - T["modules_list"], 3),
           "audit": {"events": EV, "per_call_other_us": round(c_other * 1e6, 3), "per_call_open_us": round(c_open * 1e6, 3),
                     "estimated_s": round(opens * c_open + others * c_other, 3)},
           "json_dump_s": round(dump_s, 3), "tests": len(S._order), "names": len(S._names),
           "scope": S.SCOPE}
    json.dump(res, open(out, "w"), indent=1)
