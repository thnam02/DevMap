"""PROTOTYPE, redesign branch only (not part of v2.6.0, not used by any evaluation run).

Shared state between tests, recorded instead of assumed.

A test can depend on code it never runs: an earlier test of the same process ran it and left the result behind (a
module-level cache, an lru_cache entry, a registry, a file on disk), and the later test reuses that result. Function
recording does not show the dependency, so a change to that code selects the earlier test only. v2.6.0 has an optional
rule for it (F2, "order in file": after the first test that runs a changed function, select every later test of the
file). This prototype records the dependency itself:

  writes   what a test leaves behind: module-level values and class attributes of the package whose fingerprint
           differs after the test (set-up and tear-down included), lru_caches that gained entries, files it wrote
           that still exist. (The comparison of state before and after a test is PolDet's idea, Gyori et al. 2015.)
  reads    what a test can reuse: lru_caches it hit that held entries before it started, files it opened for reading,
           and the global and attribute names loaded by the package functions it ran (taken from their byte-code once
           per function: no run-time cost per read).

Selection (closure): walk the tests of one process in recorded order; a test is selected when it runs a changed
function, or when it reads something a selected earlier test wrote.

Enable: -p statedeps, with STATEDEPS_OUT=path and COVMAP_PKG=package directory (as covplugin).
STATEDEPS_SCOPE=all      fingerprint every package module after every test (reference; slow on large packages)
STATEDEPS_SCOPE=touched  only modules whose code the test ran, or that define what that code names (default)

Known limits of the prototype: fingerprints are shallow (depth and node budget below), so an in-place change deep
inside a large structure can be missed; reads of package state made directly by test code are not recorded; state
held only in C extensions, in another process or in the environment is not seen; attribute reads are matched by name.
"""

from __future__ import annotations

import collections
import dis
import functools
import json
import os
import sys
import time
import types

import pytest

ROOT = os.getcwd()
PKG = os.path.join(ROOT, os.environ.get("COVMAP_PKG", "")) + os.sep
OUT = os.environ.get("STATEDEPS_OUT")
SCOPE = os.environ.get("STATEDEPS_SCOPE", "touched")
DEPTH = int(os.environ.get("STATEDEPS_DEPTH", "3"))
BUDGET = int(os.environ.get("STATEDEPS_BUDGET", "2000"))   # values visited per cell before falling back to identity
BIG = 100_000                                                # containers above this size: length only

TOOL = 4   # covplugin uses 3; both can run together
mon = sys.monitoring
DISABLE = mon.DISABLE

_ATOMS = (int, float, complex, str, bytes, bool, type(None), type(Ellipsis))
_IDENT = (types.FunctionType, types.BuiltinFunctionType, types.ModuleType, types.MethodType, types.CodeType)
_LRU = type(functools.lru_cache()(lambda: None))
_IGNORED_ATTRS = {"_abc_impl"}

_budget = [0]


def _fp(v, d):
    """A cheap fingerprint of a value: equal fingerprints do not prove equal values (see the limits above), a
    different fingerprint means the value was rebound or changed in place."""
    t = type(v)
    if t in _ATOMS:
        return hash(v)
    if t in _IDENT or isinstance(v, type):
        return id(v)
    _budget[0] -= 1
    try:
        if isinstance(v, dict):
            n = len(v)
            if n > BIG:
                return n
            if d <= 0 or _budget[0] <= 0:
                return hash((n, sum(map(id, v.values())), sum(map(id, v))))
            return hash((n, sum(map(id, v)), tuple(_fp(x, d - 1) for x in list(v.values()))))
        if isinstance(v, (list, tuple, collections.deque)):
            n = len(v)
            if n > BIG:
                return n
            if d <= 0 or _budget[0] <= 0:
                return hash((n, sum(map(id, v))))
            return hash((n, tuple(_fp(x, d - 1) for x in list(v))))
        if isinstance(v, (set, frozenset)):
            n = len(v)
            return n if n > BIG else hash((n, sum(map(id, v))))
        dd = getattr(v, "__dict__", None)
        if type(dd) is dict and d > 0 and _budget[0] > 0:
            return hash((id(t), _fp(dd, d - 1)))
    except Exception:  # noqa: BLE001  (a container changed while it was read, an object with a hostile __dict__)
        pass
    return id(v)


def _put(out, key, cache_key, v):
    if isinstance(v, (staticmethod, classmethod)):
        v = v.__func__
    t = type(v)
    if t is _LRU or t is types.FunctionType:
        ci = v.cache_info if t is _LRU else v.__dict__.get("cache_info")
        if ci is not None:
            _caches[cache_key] = ci
        out[key] = id(v)
        return
    _budget[0] = BUDGET
    out[key] = _fp(v, DEPTH)


def _module_cells(name, mod):
    out = {}
    for k, v in list(vars(mod).items()):
        if k.startswith("__") and k.endswith("__"):
            continue
        if type(v) is types.ModuleType:
            continue
        if isinstance(v, type):
            out[f"g:{name}:{k}"] = id(v)
            if getattr(v, "__module__", None) == name:
                for a, av in list(vars(v).items()):
                    if (a.startswith("__") and a.endswith("__")) or a in _IGNORED_ATTRS:
                        continue
                    _put(out, f"c:{name}:{k}.{a}", f"cache:{name}:{k}.{a}", av)
            continue
        _put(out, f"g:{name}:{k}", f"cache:{name}:{k}", v)
    return out


def _package_modules():
    got = {}
    for name, mod in list(sys.modules.items()):
        fn = getattr(mod, "__file__", None)
        if isinstance(fn, str) and fn.startswith(PKG):
            got[name] = mod
    return got


# ------------------------------------------------------------------------------------------------------- recording
_state: dict = {}          # module name -> {cell: fingerprint}
_caches: dict = {}         # cache cell -> its cache_info function
_cache_state: dict = {}    # cache cell -> (hits, misses, size) at the last scan
_codes: dict = {}          # id(code) -> (code, False) or (code, (function key, reads, modules to rescan))
_file_mod: dict = {}
_names: dict = {}          # cell or read key -> small integer (the output stores integers)
_tests: dict = {}
_order: list = []
_scan_s = [0.0]

_on = [False]
_funcs: set = set()
_reads: set = set()
_mods: set = set()
_wfiles: set = set()
_rfiles: set = set()


def _n(key):
    i = _names.get(key)
    if i is None:
        i = _names[key] = len(_names)
    return i


def _modname(fn):
    got = _file_mod.get(fn)
    if got is None:
        for name, mod in list(sys.modules.items()):
            f = getattr(mod, "__file__", None)
            if isinstance(f, str) and f.startswith(PKG):
                _file_mod.setdefault(f, name)
        got = _file_mod.setdefault(fn, os.path.relpath(fn, ROOT)[:-3].replace(os.sep, "."))
    return got


def _classify(code):
    fn = code.co_filename
    if not fn.startswith(PKG):
        _codes[id(code)] = (code, False)
        return False
    name = _modname(fn)
    mod = sys.modules.get(name)
    g = vars(mod) if mod is not None else {}
    reads, mods = set(), {name}
    for ins in dis.get_instructions(code):
        op = ins.opname
        if op in ("LOAD_GLOBAL", "LOAD_NAME"):
            reads.add(_n(f"g:{name}:{ins.argval}"))
            owner = getattr(g.get(ins.argval), "__module__", None)   # where the named function or class lives
            if isinstance(owner, str) and owner in sys.modules:
                mods.add(owner)
        elif op in ("LOAD_ATTR", "LOAD_METHOD"):
            reads.add(_n(f"a:{ins.argval}"))
    info = ((os.path.relpath(fn, ROOT), code.co_firstlineno), frozenset(reads), frozenset(mods))
    _codes[id(code)] = (code, info)
    return info


def _start(code, offset):
    if _on[0]:
        got = _codes.get(id(code))
        info = got[1] if got is not None else _classify(code)
        if info:
            _funcs.add(info[0])
            _reads.update(info[1])
            _mods.update(info[2])
    return DISABLE


_SKIP = (".pyc", ".pyo")


def _audit(event, args):
    if event != "open" or not _on[0]:
        return
    try:
        p, mode, flags = args[0], args[1], args[2]
        if isinstance(p, int) or p is None:
            return
        p = os.path.abspath(os.fsdecode(os.fspath(p)))
        if p.endswith(_SKIP) or "__pycache__" in p or ".pytest_cache" in p or p == OUT:
            return
        if isinstance(mode, str):
            write = any(c in mode for c in "wax+")
        else:
            write = isinstance(flags, int) and bool(flags & (os.O_WRONLY | os.O_RDWR))
        if write:
            _wfiles.add(p)
        elif p not in _wfiles:   # a file the test wrote first is its own
            _rfiles.add(p)
    except Exception:  # noqa: BLE001  (an audit hook must never raise into the code under test)
        return


def _scan(names=None):
    """Fingerprint the package's modules (all of them, or the named ones) and return what changed since the last
    scan: (cells written, caches read). A module seen for the first time adds nothing: what its import creates is
    import-time state, which the snapshot compares."""
    t0 = time.perf_counter()
    written, read = set(), set()
    mods = _package_modules()
    for name in (mods if names is None else [n for n in names if n in mods]):
        new = _module_cells(name, mods[name])
        old = _state.get(name)
        _state[name] = new
        if old is None:
            continue
        written.update(k for k, v in new.items() if old.get(k) != v)
        written.update(k for k in old if k not in new)
    # every known lru_cache, whatever the scope: a cache hit runs no package code, so no module would be "touched"
    for k, ci in list(_caches.items()):
        try:
            info = ci()
        except Exception:  # noqa: BLE001
            continue
        v = (info.hits, info.misses, info.currsize)
        o = _cache_state.get(k)
        _cache_state[k] = v
        if o is None:
            continue
        if v[1] != o[1] or v[2] != o[2]:
            written.add(k)
        if v[0] > o[0] and o[2] > 0:
            read.add(k)
    _scan_s[0] += time.perf_counter() - t0
    return written, read


if OUT:
    mon.use_tool_id(TOOL, "proviso-statedeps")
    mon.register_callback(TOOL, mon.events.PY_START, _start)
    mon.set_events(TOOL, mon.events.PY_START)
    sys.addaudithook(_audit)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_protocol(item, nextitem):
    if not OUT:
        yield
        return
    if not _order:
        _scan()   # the state the first test starts from
    for s in (_funcs, _reads, _mods, _wfiles, _rfiles):
        s.clear()
    _on[0] = True
    mon.restart_events()
    try:
        yield
    finally:
        _on[0] = False
        # modules imported during the test are fingerprinted now, so that the next test's writes to them show
        fresh = [n for n in _package_modules() if n not in _state]
        written, read = _scan(None if SCOPE == "all" else set(_mods) | set(fresh))
        w = {_n(k) for k in written} | {_n("file:" + p) for p in _wfiles if os.path.exists(p)}
        r = set(_reads) | {_n(k) for k in read} | {_n("file:" + p) for p in _rfiles}
        _order.append(item.nodeid)
        _tests[item.nodeid] = {"f": sorted(_funcs), "w": sorted(w), "r": sorted(r)}


def pytest_sessionfinish(session, exitstatus):
    if not OUT:
        return
    mon.set_events(TOOL, 0)
    mon.free_tool_id(TOOL)
    names = [None] * len(_names)
    for k, i in _names.items():
        names[i] = k
    json.dump({"format": 1, "scope": SCOPE, "order": _order, "tests": _tests, "names": names,
               "scan_seconds": round(_scan_s[0], 3), "cells": sum(len(v) for v in _state.values())},
              open(OUT, "w"))


# ------------------------------------------------------------------------------------------------------- selection
def read_keys(cell: str) -> set[str]:
    """The read keys a written cell is matched against: a module global by its own name or as an attribute of the
    module (`mod.NAME`), a class attribute by its attribute name, caches and files by themselves."""
    if cell.startswith("g:"):
        return {cell, "a:" + cell.rsplit(":", 1)[1]}
    if cell.startswith("c:"):
        return {"a:" + cell.rsplit(".", 1)[1]}
    return {cell}


def closure(data: dict, changed: set) -> dict:
    """Tests to select for a set of changed functions [(file, first line)]: those that run one (seeds), and those
    that read what a selected earlier test of the same recording wrote. Also returns what v2.6.0's order-in-file rule
    would add, for comparison."""
    names = data["names"]
    index = {k: i for i, k in enumerate(names)}
    changed = {tuple(c) for c in changed}
    dirty: set[int] = set()
    seeds, added, why = [], [], {}
    for node in data["order"]:
        rec = data["tests"][node]
        seed = any(tuple(f) in changed for f in rec["f"])
        hit = dirty.intersection(rec["r"]) if not seed else ()
        if seed:
            seeds.append(node)
        elif hit:
            added.append(node)
            why[node] = sorted(names[i] for i in hit)[:5]
        if seed or hit:
            for i in rec["w"]:
                dirty.update(index[k] for k in read_keys(names[i]) if k in index)
    first: dict[str, int] = {}
    for i, node in enumerate(data["order"]):
        f = node.split("::", 1)[0]
        if f not in first and node in seeds:
            first[f] = i
    order_rule = [n for i, n in enumerate(data["order"])
                  if i > first.get(n.split("::", 1)[0], len(data["order"])) and n not in seeds]
    return {"seeds": seeds, "added": added, "why": why, "order_in_file_would_add": order_rule}


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="state-dependency closure for changed functions (prototype)")
    ap.add_argument("record")
    ap.add_argument("changed", nargs="+", help="FILE:FIRST_LINE of a changed function")
    a = ap.parse_args(argv)
    changed = {(c.rsplit(":", 1)[0], int(c.rsplit(":", 1)[1])) for c in a.changed}
    print(json.dumps(closure(json.load(open(a.record)), changed), indent=1))


if __name__ == "__main__":
    main()
