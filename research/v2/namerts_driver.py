"""Run NameRTS (Wang, Pradel, Liu 2026; github.com/ZJU-CTAG/NameRTS @ f1acdae) on our changes, calling its own
classes in the order of its evaluation script (src/evaluate.py, evaluate_instance):

  init  (base tree)  : NameBDP(...).get_tests_to_run(init=True) + run_and_update(all tests)
                       = one instrumented, per-test-file isolated run of the suite; its caches are then saved
  select (changed)   : the base caches are restored and NameBDP(...).get_tests_to_run() returns the test FILES to run

Environment differences from the paper's setup: no conda (a stand-in `conda run` executes the command directly),
dependencies built from source at the versions pinned in environment_313.yml (tree-sitter 0.24.0,
tree-sitter-python 0.23.6, xxhash 3.5.0; execnet 2.1.1), `pytest` = system python3 -m pytest,, detect_indent replaced by a small equivalent,
pytest 9.1 instead of 8.4, 2 isolated workers instead of 30-50. NameRTS's files are unmodified; one edge-case fix is
applied at runtime (see setup()).
(2026-12-06) Correction: every run script sets NAMERTS_WORKERS=1, and NameRTS isolates only when its pool is not 1
(framework.py: `if self.use_isolation and self.pool_size != 1`), so every stored run was ONE plain pytest process
(`xargs -a tests_to_run.txt pytest`, confirmed in every project's nr-logs). NAMERTS_WORKERS=N >= 2 runs NameRTS's own
isolation mode (`... pytest -n N --dist=isolation`: each test file in a process of its own, N workers pre-started).

Usage: python namerts_driver.py init TREE CACHE_DIR [sympy]
       python namerts_driver.py select TREE CACHE_DIR [sympy]     (prints JSON list of selected test files)"""
import json
import os
import shutil
import sys

# Paths: defaults are this study's machine (dependencies built from source); NAMERTS_HOME / NAMERTS_BIN /
# NAMERTS_DEPS override them, e.g. on a machine where the pinned dependencies are pip-installed (NAMERTS_DEPS empty)
NR = os.environ.get("NAMERTS_HOME", "/home/claude/tools/NameRTS")
TOOLS = "/home/claude/tools"
BIN = os.environ.get("NAMERTS_BIN", f"{TOOLS}/nrts-bin")
DEPS = [p for p in os.environ.get("NAMERTS_DEPS", f"{BIN}:{TOOLS}/py-tree-sitter:{TOOLS}/tree-sitter-python/bindings/python:"
                                                  f"{TOOLS}/python-xxhash").split(":") if p] + [BIN]
# what the test processes need: the tree, NameRTS's instrumentor, its isolating pytest-xdist and execnet
TEST_PATH = [f"{NR}/src/instrumentor", f"{NR}/src/pytest-xdist-isolation/src"] + \
    ([f"{TOOLS}/execnet/src"] if "NAMERTS_DEPS" not in os.environ else [])
LOGS = os.environ.get("NAMERTS_LOGS", "/home/claude/cmp/nr-logs")
CACHED = ["dependencies.json", "py_checksums_cache.json", "nbdp_cache.json", "critical_names.json"]


def setup(tree, repo, cache=None):
    os.environ["PATH"] = f"{BIN}:" + os.environ.get("PATH", "/usr/bin:/bin")
    extra = [p for p in os.environ.get("NAMERTS_EXTRA_PATH", "").split(":") if p]  # a project's own test deps
    os.environ["PYTHONPATH"] = ":".join([tree] + TEST_PATH + extra)
    os.environ.pop("PYTEST_PLUGINS", None)  # pytest-xdist's entry point resolves to NameRTS's copy via PYTHONPATH
    os.environ.setdefault("HOME", "/tmp")
    for p in [NR] + DEPS:
        sys.path.insert(0, p)
    import src.config as config
    config.REGISTRY_DECORATOR_KEYWORDS.clear()
    config.REGISTRY_DECORATOR_KEYWORDS.update({"register"} if repo == "sympy" else set())
    # (2026-12-05, user) NAMERTS_REGISTRY_KEYWORDS (comma-separated; when set, even empty, it replaces the above): a
    # rerun with NameRTS's own per-repository value (src/config.py REGISTRY_DECORATOR_KEYWORDS_REPO; dask {"register"})
    if "NAMERTS_REGISTRY_KEYWORDS" in os.environ:
        config.REGISTRY_DECORATOR_KEYWORDS.clear()
        config.REGISTRY_DECORATOR_KEYWORDS.update(k for k in os.environ["NAMERTS_REGISTRY_KEYWORDS"].split(",") if k)
    # (2026-12-06, user) NAMERTS_INSTR_BLACKLIST (comma-separated file names; when set it applies to this tree): NameRTS's
    # own INSTRUMENTATION_BLACKLIST is keyed by the basename of its repository path ("pvlib-python": {"spa.py"}), which
    # our trees (b1-nr-w0, ...) never match. Used by instrumentation (namebdp.py:434) and by selection (namebdp.py:128).
    if "NAMERTS_INSTR_BLACKLIST" in os.environ:
        config.INSTRUMENTATION_BLACKLIST[os.path.basename(os.path.normpath(tree))] = {
            x for x in os.environ["NAMERTS_INSTR_BLACKLIST"].split(",") if x}
    config.LOGGING = LOGS
    os.makedirs(config.LOGGING, exist_ok=True)
    from src.instance_logger import InstanceLogger
    InstanceLogger(logger_id=f"NameBDP_{os.path.basename(os.path.dirname(tree))}",
                   logger_dir=f"NameBDP_{os.path.basename(os.path.dirname(tree))}")
    # Fix for one edge case (our only change to NameRTS's behaviour, applied at runtime): compute_coverage skips a test
    # file that imports nothing from the project (it is not a node of the graph), and NameBDP then fails on the
    # missing entry. As its own comment intends ("includes itself"), such a file depends on itself only.
    import networkx as nx
    import src.utils as U
    import src.framework as F

    def compute_coverage(graph, entries):
        g = nx.DiGraph()
        for node, neighbors in graph.items():
            for neighbor, _, _ in neighbors:
                g.add_edge(node, neighbor)
        return {e: (nx.descendants(g, e) | {e}) if e in g else {e} for e in entries}
    U.compute_coverage = F.compute_coverage = compute_coverage
    # Scope (sympy): the comparison scores the tests of the changed subpackages only, so NameRTS's test files are
    # limited to those directories (NAMERTS_SCOPE, comma-separated); its dependency analysis covers the whole tree.
    scope = [d for d in os.environ.get("NAMERTS_SCOPE", "").split(",") if d]
    if scope:
        orig = U.collect_all_heuristic

        def collect_scoped(project_path, *a, **k):
            return {t for t in orig(project_path, *a, **k) if any(t.startswith(d.rstrip("/") + "/") for d in scope)}
        U.collect_all_heuristic = F.collect_all_heuristic = collect_scoped
    # (2026-11-28) Test files that fail to collect at the base version (NAMERTS_EXCLUDE, comma-separated, relative to
    # the tree) are left out of NameRTS's test list: its run is `xargs -a <tests> pytest ...`, and pytest stops the
    # whole run at a collection error. The same list holds for its initial run and its later selections (both take
    # their test files from collect_all_heuristic). NameRTS's own logic is unchanged.
    exclude = {x for x in os.environ.get("NAMERTS_EXCLUDE", "").split(",") if x}
    if exclude:
        orig_collect = U.collect_all_heuristic

        def collect_without(project_path, *a, **k):
            return {t for t in orig_collect(project_path, *a, **k) if t not in exclude}
        U.collect_all_heuristic = F.collect_all_heuristic = collect_without
    # (2026-12-06, user) The general rule: a test file that the project's own configuration excludes from collection
    # on this Python (conftest.py collect_ignore / collect_ignore_glob, norecursedirs, --ignore in addopts,
    # pytest_ignore_collect hooks) is not passed to any tool by name. pytest collects a file named on its command line
    # even when the configuration ignores it, while our own runs collect the test directories, where it stays ignored
    # (sqlalchemy's test/conftest.py: `*_py314.py` below Python 3.14, a SyntaxError on 3.12 that stopped NameRTS's
    # and EkstaP's whole run). cfg_excluded.py asks pytest itself, with the tools' pytest command, which candidates a
    # directory collection never reaches; those are left out, for NameRTS and EkstaP alike (both take their test files
    # from collect_all_heuristic). Off with HARNESS_CFG_EXCLUDE=0 or for the cache directories the gate file names
    # (cfg_excluded.applies). What was left out is recorded in <pair folder>/config_excluded.json.
    import cfg_excluded as CX
    if CX.applies(cache):
        orig_cfg = U.collect_all_heuristic
        memo = {}

        def collect_cfg(project_path, *a, **k):
            files = orig_cfg(project_path, *a, **k)
            key = (project_path, frozenset(files))
            if key not in memo:
                memo[key] = CX.excluded(project_path, files, cache)
            return {t for t in files if t not in memo[key]}
        U.collect_all_heuristic = F.collect_all_heuristic = collect_cfg
    # Test directories: NameRTS recognises test files only under a directory named "tests" or "testing" (with
    # per-project exceptions in its code, e.g. prefect, pandas). NAMERTS_TEST_DIRS adds a project's own name for its
    # test directory (SQLAlchemy: "test"), in the same way.
    test_dirs = [d for d in os.environ.get("NAMERTS_TEST_DIRS", "").split(",") if d]
    if test_dirs:
        from pathlib import Path
        orig_is_test = U.is_test_file_pytest

        def is_test(p, project_path):
            if orig_is_test(p, project_path):
                return True
            p = Path(p)
            return (p.name.startswith(("test_", "unittest_")) and any(a.name in test_dirs for a in p.parents))
        import src.bytecode as BC
        import src.namebdp as NB
        for mod in (U, F, BC, NB):  # each imported the function by name
            mod.is_test_file_pytest = is_test
    from src.namebdp import NameBDP
    return NameBDP


def main():
    action, tree, cache = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3]
    repo = sys.argv[4] if len(sys.argv) > 4 else "sqlglot"
    NameBDP = setup(tree, repo, cache)
    if action == "init":
        obj = NameBDP(project_path=tree, conda_env_name="local", n=int(os.environ.get("NAMERTS_WORKERS", "2")),
                      use_isolation=True)
        tests = obj.get_tests_to_run(init=True)
        obj.run_and_update(tests)
        os.makedirs(cache, exist_ok=True)
        for f in CACHED:
            shutil.copy(os.path.join(tree, f), os.path.join(cache, f))
        print(json.dumps({"init_tests": len(tests), "test_time": obj.get_test_time()}))
    else:
        for f in CACHED:
            shutil.copy(os.path.join(cache, f), os.path.join(tree, f))
        obj = NameBDP(project_path=tree, conda_env_name="local", n=int(os.environ.get("NAMERTS_WORKERS", "2")),
                      use_isolation=True)
        tests = obj.get_tests_to_run()
        print("NAMERTS_SELECTED " + json.dumps(sorted(tests)))


if __name__ == "__main__":
    main()
