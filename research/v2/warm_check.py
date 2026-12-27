"""warm_check.py (user, 2026-12-21): the condition under which a base snapshot warmed at recording may be used by the
selection, checked on every pair of B1c's step 4 (b1c_tools.py) and written in its row.

The tool's cache key holds the code, the Python version and the fixes that are on; it does not hold the interpreter's
path, HOME, PATH or the value budget, which the snapshot processes also receive. (user, 2026-12-22, proviso-v2.6.2) The two
per-base analyses (computed-lookup patterns, name index) are cached under a key of base commit and files only, and run
in the tool's own process: their result depends on that process's Python (its ast), which the key does not hold. So the
tool process's Python (real path and version) is part of the context too. (user, 2026-12-22, dask F row) Import-time
values can depend on the CPUs visible to the process (dask's CPU_COUNT: the machine's CPUs, the process's affinity and
its cgroup's CPU quota), which the key does not hold either: the CPU set (affinity, its count, the cgroup's cpu.max)
is part of the context. So here:
  - when the recording warms the base (impact.warm_base), what those processes get is written beside the cache
    (.dc-engine/base_context.json): interpreter (real path of its environment's python, and its version), the tool
    process's Python (real path, version), HOME, PATH,
    DC_VALUE_BUDGET (with the tool's defaults), and PROVISO_OFF / PROVISO_FIX;
  - before every selection the same is read again and compared. Different, or a cached base without a recorded context
    (a map reused from an earlier run): the cached base and what derives from it are deleted, so that the selection
    takes a fresh base, and the row is marked;
  - for every selection it is noted whether it read the cached base, took a fresh one, or did not need the base.
Only outside wrappers around the tool's functions: nothing under src changes. One item for the row: result()."""
import json
import os
import subprocess
import sys
import time

CTX = "base_context.json"
CACHES = ("importstate_base.json", "import_funcs.json", "importstate_cur.json",
          "lookup_patterns.json", "names_index3.json", "names_index3-hints.json")   # (v2.6.2) all that warming writes
_VER = {}


def cpu_set():
    """The CPUs this process (and the snapshot processes it starts) may use: affinity, count, cgroup CPU quota."""
    # (2026-12-22) the quota as it acts: no cpu.max file (systemd turns the cpu controller on for the jobs' slice only
    # while some unit there has a CPU quota) and "max <period>" are the same, no quota: "max"; a quota "Q/P". Read as
    # raw text, the two forms made every B1c selection look different from its recording (first step-4 pairs, 22 Dec).
    # Any other failure to read is recorded as such and still counts as a difference.
    try:
        g = open("/proc/self/cgroup").read().strip().split(":")[-1]
        raw = open(f"/sys/fs/cgroup{g.rstrip('/')}/cpu.max").read().split()
        quota = "max" if raw[0] == "max" else f"{raw[0]}/{raw[1]}"
    except FileNotFoundError:
        quota = "max"
    except (OSError, IndexError) as e:
        quota = "unreadable: " + repr(e)[:150]
    aff = sorted(os.sched_getaffinity(0))
    return {"cpus": aff, "cpu_count": len(aff), "cpu_max": quota, "machine_cpus": os.cpu_count()}


def context(python):
    if python not in _VER:
        _VER[python] = subprocess.run([python, "-c", "import sys; print(sys.version)"], capture_output=True,
                                      text=True).stdout.strip()
    return {"interpreter": os.path.abspath(python), "interpreter_version": _VER[python],   # as importstate.snapshot
            "tool_python": os.path.realpath(sys.executable), "tool_python_version": sys.version,   # (v2.6.2) the analyses
            "HOME": os.environ.get("HOME", "/tmp"), "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "DC_VALUE_BUDGET": os.environ.get("DC_VALUE_BUDGET", "200000"),
            "PROVISO_OFF": os.environ.get("PROVISO_OFF", ""), "PROVISO_FIX": os.environ.get("PROVISO_FIX"),
            **cpu_set()}   # (user, 2026-12-22) the CPU set


class WarmCheck:
    """install(b1, I, IS) before a pair; label(sc) before each scenario; result() for the row; remove() after."""

    def __init__(self, b1, I, IS):
        self.b1, self.I, self.IS = b1, I, IS
        self.o = (I.warm_base, I.selection, IS.base_snapshot, IS.snapshot, b1.scenario)
        self.rec, self.sel, self.sc, self.where, self.now = None, [], None, None, None
        I.warm_base, I.selection, IS.base_snapshot, IS.snapshot, b1.scenario = \
            self._warm, self._selection, self._base, self._snap, self._scenario

    def remove(self):
        self.I.warm_base, self.I.selection, self.IS.base_snapshot, self.IS.snapshot, self.b1.scenario = self.o

    def _file(self, tree, name):
        return os.path.join(tree, self.I.STATE_DIR, name)

    def _write(self, tree, ctx):
        with open(self._file(tree, CTX), "w") as fh:
            json.dump(ctx, fh)

    def _warm(self, root, covmap, python=None):
        t, got, ctx = time.time(), None, context(python)
        try:
            got = self.o[0](root, covmap, python)
            return got
        finally:
            ok = os.path.exists(self._file(root, CACHES[0]))
            if ok:
                self._write(root, ctx)
            self.rec = {"context": ctx, "warmed": got is not None, "cache_written": ok, "warm_s": round(time.time() - t, 3)}

    def _scenario(self, *a, **k):
        self.sc = k.get("which") or a[8]      # b1.scenario(tree, cov, universe, plain, base_fail, assets, p, c, which, ...)
        try:
            return self.o[4](*a, **k)
        finally:
            self.sc = None

    def _base(self, *a, **k):
        old, self.where = self.where, "base"
        if self.now is not None:
            self.now["asked"] = True
        try:
            return self.o[2](*a, **k)
        finally:
            self.where = old

    def _snap(self, *a, **k):
        if self.where == "base" and self.now is not None:
            self.now["samples"] += 1
        return self.o[3](*a, **k)

    def _selection(self, root, covmap, python=None):
        ctx, f = context(python), self._file(root, CACHES[0])
        try:
            old = json.load(open(self._file(root, CTX)))
        except (OSError, ValueError):
            old = None
        had = os.path.exists(f)
        differs = [] if old == ctx else ["no context recorded"] if old is None else \
            sorted(k for k in ctx if ctx[k] != old.get(k))
        deleted = []
        if differs and had:
            for n in CACHES:
                if os.path.exists(self._file(root, n)):
                    os.remove(self._file(root, n))
                    deleted.append(n)
        self.now = {"scenario": self.sc, "mode": os.environ.get("PROVISO_MODE") or None, "cache_present": had,
                    "same_context": not differs if (had or old) else None, "differs": differs if (had or old) else [],
                    "deleted": deleted, "asked": False, "samples": 0}
        if differs and old is not None:
            self.now["selection_context"] = {k: ctx[k] for k in differs}
            self.now["base_context"] = {k: old.get(k) for k in differs}
        try:
            return self.o[1](root, covmap, python)
        finally:
            n, self.now = self.now, None
            n["base"] = "not needed" if not n.pop("asked") else "taken fresh" if n["samples"] else "read from cache"
            if n["base"] == "taken fresh" and os.path.exists(f):
                self._write(root, ctx)      # the base now in the cache was taken under this context
            self.sel.append(n)

    def result(self):
        """For the row. first: the pair's first ValueRTS selection; first_by_scenario: the first one of S and of F."""
        by = {}
        for n in self.sel:
            if not n["mode"]:
                by.setdefault(n["scenario"], n)
        bad = [n for n in self.sel if n["differs"]]
        first = next((n for n in self.sel if not n["mode"]), None)
        return {"recording": self.rec, "selections": len(self.sel), "checked_every_selection": True,
                "first": first, "first_selection_read_cache": bool(first) and first["base"] == "read from cache",
                "first_by_scenario": by, "context_differs": bool(bad), "differs": sorted({d for n in bad for d in n["differs"]}),
                "base_deleted": any(n["deleted"] for n in bad), "mismatches": bad[:4]}
