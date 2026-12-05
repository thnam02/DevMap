"""(2026-12-06, user) The general rule: a test file that the project's own configuration excludes from collection on
this Python is not passed to any tool by name.

Why: NameRTS and EkstaP run `xargs -a tests_to_run.txt pytest`, naming each test file on the command line, and pytest
collects a file named there even when the project's configuration ignores it. Our own runs collect the test
directories, where the configuration holds. Example: sqlalchemy's test/conftest.py adds `*_py314.py` to
collect_ignore_glob below Python 3.14; named on the command line on 3.12, those files fail with a SyntaxError and stop
the tools' whole run at collection.

How: pytest itself is asked, with the tools' own pytest command (nrts-bin/pytest: the project's interpreter and
NRTS_PYTEST_ARGS) and the project's configuration (conftest.py collect_ignore / collect_ignore_glob, norecursedirs,
--ignore in addopts, pytest_ignore_collect hooks), which files a collection of the candidates' top-level directories
reaches. A small plugin (cfgexcl_plugin.py) records every file pytest considers and stops there, so no test module is
imported. A candidate that pytest never reaches is excluded by the configuration. If the probe fails, nothing is left
out and the error is recorded.

Used by namerts_driver.setup() (NameRTS and EkstaP, both take their test files from collect_all_heuristic).
  applies(cache)  : the rule is on, unless HARNESS_CFG_EXCLUDE=0, or the gate file keeps this cache directory on the
                    old list: keep_old (exact paths: tool runs in progress when the rule was switched on) or off_globs
                    (fnmatch patterns: runs that reproduce or compare with stored rows, e.g. the isolation pilot)
  The probe changes nothing in the tree: at selection time the tool's tree still holds NameRTS's injected conftest.py,
  which writes files under coverage/ whenever pytest runs. Every file the probe adds is removed again (PYTHONDONTWRITEBYTECODE
  set; a file it changed would be reported in the record as "changed").
  excluded(tree, files, cache) : the subset of files (relative to tree) to leave out; recorded beside the cache in
                    <pair folder>/config_excluded.json
  python cfg_excluded.py TREE [FILE ...]   (no FILE: every test_*.py / *_test.py under TREE; prints the excluded ones)
"""
import fnmatch
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.environ.get("HARNESS_CFG_GATE") or os.path.expanduser("~/proviso-work/v2/overnight/cfg_exclude_gate.json")


def applies(cache):
    if os.environ.get("HARNESS_CFG_EXCLUDE") == "0":
        return False
    try:
        g = json.load(open(GATE))
    except (OSError, ValueError):
        g = {}
    if not cache:
        return True
    c = os.path.abspath(cache)
    return c not in set(g.get("keep_old") or []) and not any(fnmatch.fnmatch(c, x) for x in g.get("off_globs") or [])


def _files(tree):
    """{file: mtime} and the set of directories under tree (.git left out)."""
    out, ds = {}, set()
    for root, dirs, fs in os.walk(tree):
        if root == tree:
            dirs[:] = [x for x in dirs if x != ".git"]
        ds.add(root)
        for f in fs:
            p = os.path.join(root, f)
            try:
                out[p] = os.lstat(p).st_mtime_ns
            except OSError:
                pass
    return out, ds


def probe(tree, files, timeout=900):
    """Files (relative to tree) that pytest's directory collection never reaches; (set, info)."""
    tree = os.path.realpath(tree)
    tops = sorted({f.split("/", 1)[0] for f in files if "/" in f and os.path.isdir(os.path.join(tree, f.split("/", 1)[0]))})
    info = {"dirs": tops}
    if not tops:
        return set(), info
    pytest = shutil.which("pytest") or "pytest"
    out = tempfile.mkdtemp(prefix="cfgexcl-")
    env = {**os.environ, "CFGEXCL_OUT": out, "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONPATH": os.pathsep.join([HERE] + [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p])}
    cmd = [pytest, "--collect-only", "-q", "-p", "cfgexcl_plugin", "-p", "no:cacheprovider", *tops]
    before, dirs0 = _files(tree)
    t = time.time()
    try:
        r = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, text=True, timeout=timeout)
        info["rc"] = r.returncode
        if r.returncode not in (0, 5):
            info["tail"] = (r.stdout + r.stderr)[-600:]
    except subprocess.TimeoutExpired:
        info["rc"] = "timeout"
    info["probe_s"] = round(time.time() - t, 1)
    after, dirs1 = _files(tree)
    new = sorted(set(after) - set(before))
    for p in new:
        try:
            os.remove(p)
        except OSError:
            pass
    for p in sorted(dirs1 - dirs0, key=len, reverse=True):   # directories the probe created, deepest first
        try:
            os.rmdir(p)
        except OSError:
            pass
    if new:
        info["removed_new_files"] = [os.path.relpath(x, tree) for x in new][:20]
    changed = sorted(x for x in before if x in after and after[x] != before[x])
    if changed:
        info["changed"] = [os.path.relpath(x, tree) for x in changed][:20]
    seen = set()
    for f in os.listdir(out):
        seen |= set(json.load(open(os.path.join(out, f))))
    shutil.rmtree(out, ignore_errors=True)
    info["reached"] = len(seen)
    if not seen:
        info["error"] = "the probe reached no file: nothing left out"
        return set(), info
    seen = {os.path.realpath(p) for p in seen}
    under = [f for f in files if f.split("/", 1)[0] in tops]
    return {f for f in under if os.path.realpath(os.path.join(tree, f)) not in seen}, info


def excluded(tree, files, cache=None):
    ex, info = probe(tree, sorted(files))
    if ex or info.get("error") or info.get("tail"):
        print(f"CFG_EXCLUDED {json.dumps(sorted(ex))} {json.dumps(info)}", file=sys.stderr, flush=True)
    if cache:
        d = os.path.dirname(os.path.abspath(cache))
        p = os.path.join(d, "config_excluded.json")
        try:
            rec = json.load(open(p)) if os.path.exists(p) else {}
        except ValueError:
            rec = {}
        rec.setdefault(os.path.basename(os.path.abspath(cache)), []).append(
            {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tree": tree, "python": os.environ.get("PROVISO_PY"),
             "candidates": len(files), "excluded": sorted(ex), **info})
        os.makedirs(d, exist_ok=True)
        json.dump(rec, open(p + ".tmp", "w"), indent=1)
        os.replace(p + ".tmp", p)
    return ex


if __name__ == "__main__":
    tree = os.path.abspath(sys.argv[1])
    files = sys.argv[2:]
    if not files:
        for root, dirs, fs in os.walk(tree):
            dirs[:] = [x for x in dirs if not x.startswith(".")]
            for f in fs:
                if f.endswith(".py") and (f.startswith("test_") or f.endswith("_test.py")):
                    files.append(os.path.relpath(os.path.join(root, f), tree))
    ex, info = probe(tree, files)
    print(json.dumps({"candidates": len(files), "excluded": sorted(ex), **info}))
