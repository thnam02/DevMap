"""order_signals.py (user, 2026-12-21, ITEM 2: selective order-in-file, feasibility only, no simulation): what the STORED
recordings contain, per test, that could tell whether a test file shares state between its tests, and, for the 24 B3
cases v2.6.0's default misses (visible rule; included cases), which of these signals is present in the files of the
missed tests. No trigger is defined and nothing is scored.

Sources: the stored maps (Track E's rows name them: rerun.map, under PROVISO_WORK), the recorder that wrote them
(src/dc_engine/covplugin.py at tag proviso-v2.6.0) and the repository at each instance's SWE-bench base commit (conftest.py files and the
package's own plugin modules, for where a fixture is defined). Output: results/stats/ORDER_SIGNALS.md and order_signals.json. Read-only.

Signals, per file of a missed test (all tests of that file in the map, in the map's order, which is the order they ran):
  F  fixtures: every fixture instance key a test used ("BASEID::NAME@SCOPENODE[PARAM]"); scope from the scope node
     (the test itself: function; a class: class; the module: module; a directory: package; empty: session);
     defined in the project's test tree when BASEID is a path of the repository or NAME is defined in a conftest.py of
     the repository at the base commit (BASEID "" is a root conftest.py or a plugin: told apart by the conftest source);
     shared = the same instance key used by an earlier test of the file (an instance pytest set up once for both)
  S  class or module set-up/teardown outside fixtures with recorded code (<setup/teardown>@node, shared by the class)
  R  files read (only paths under the repository root are recorded; paths outside it, such as the system temporary
     directory, are dropped by the recorder; paths under build or temporary folders inside the root are kept)
  D  directories listed
  W  files written: not recorded (an open() for writing only is ignored; read-and-write opens count as reads)
  A  always-selected tests (a subprocess or worker the recorder could not follow) and unrecorded tests in the file
"""
from __future__ import annotations

import collections
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
REPOS = os.path.join(W, "swe", "repos")
TMPLIKE = re.compile(r"(^|/)(build|_build|dist|tmp|temp|\.tox|\.nox|\.pytest_cache|out|output)(/|$)", re.I)


def parse_fx(key):
    """(kind, baseid, name, scope node, param) of a fixture-record key."""
    if key == "<session>":
        return "session-record", "", "<session>", "", ""
    if key.startswith("<setup/teardown>@"):
        return "setup", "", "<setup/teardown>", key.split("@", 1)[1], ""
    if key.startswith("<import>@"):
        return "import", "", "<import>", key.split("@", 1)[1], ""
    # BASEID may hold "::" (a class) and the scope node may hold brackets and newlines (parameter ids): the name is the
    # first "::IDENTIFIER@" and the parameter index the last "[N]"
    m = re.match(r"^(.*?)::([A-Za-z_]\w*)@(.*)\[(\d+)\]$", key, re.S)
    if not m:
        return "unknown", "", key, "", ""
    return "fixture", m.group(1), m.group(2), m.group(3), m.group(4)


def scope_of(node, test):
    if node == test:
        return "function"
    if node == "":
        return "session"
    f = test.split("::", 1)[0]
    if node == f:
        return "module"
    if test.startswith(node + "::"):
        return "class"
    if f.startswith(node.rstrip("/") + "/") or node in (".",):
        return "package"
    return "other"


_CONF: dict = {}


def conftest_fixtures(repo, commit):
    """{conftest directory: set of fixture names defined there} at the commit (static: `def NAME` after a fixture
    decorator, also `NAME = pytest.fixture(...)`)."""
    k = (repo, commit)
    if k in _CONF:
        return _CONF[k]
    out = {}
    root = os.path.join(REPOS, repo)
    ls = subprocess.run(["git", "-C", root, "ls-tree", "-r", "--name-only", commit], capture_output=True, text=True).stdout
    for p in ls.splitlines():
        if os.path.basename(p) != "conftest.py":
            continue
        src = subprocess.run(["git", "-C", root, "show", f"{commit}:{p}"], capture_output=True, text=True).stdout
        names = set(re.findall(r"@(?:pytest\.)?fixture[^\n]*\n(?:\s*@[^\n]*\n)*\s*(?:async\s+)?def\s+(\w+)", src))
        names |= set(re.findall(r"^(\w+)\s*=\s*pytest\.fixture", src, re.M))
        out[os.path.dirname(p)] = names
    _CONF[k] = out
    return out


_PKGFX: dict = {}


def package_fixture_file(repo, commit, name):
    """The repository file outside any conftest.py that defines fixture NAME at the commit (a pytest plugin module of
    the project's own package, such as sphinx/testing/fixtures.py), or None."""
    k = (repo, commit, name)
    if k not in _PKGFX:
        root = os.path.join(REPOS, repo)
        g = subprocess.run(["git", "-C", root, "grep", "-l", "-E", rf"def {re.escape(name)}\(", commit, "--", "*.py"],
                           capture_output=True, text=True).stdout
        hit = None
        for line in g.splitlines():
            path = line.split(":", 1)[1] if ":" in line else line
            if os.path.basename(path) == "conftest.py":
                continue
            src = subprocess.run(["git", "-C", root, "show", f"{commit}:{path}"], capture_output=True, text=True).stdout
            if re.search(rf"@(?:pytest\.)?fixture[^\n]*\n(?:\s*@[^\n]*\n)*\s*(?:async\s+)?def\s+{re.escape(name)}\(", src):
                hit = path
                break
        _PKGFX[k] = hit
    return _PKGFX[k]


def defined_where(base, name, test_file, conf, repo=None, commit=None):
    if base:
        return "project (" + ("test module" if base.endswith(".py") or "::" in base else f"conftest in {base}/") + ")"
    # BASEID "": a root conftest.py, or a plugin / pytest itself
    d = os.path.dirname(test_file)
    while True:
        if name in conf.get(d, set()) and d == "":
            return "project (root conftest.py)"
        if d == "":
            break
        d = os.path.dirname(d)
    f = package_fixture_file(repo, commit, name) if repo else None
    if f:
        return f"project package, not the test tree ({f})"
    return "outside the project (pytest, a third-party plugin, or a parametrize argument)"


def file_signals(m, f, missed, conf, repo=None, commit=None):
    tests = [t for t in m if not t.startswith("__") and t.split("::", 1)[0] == f]
    fx = m.get("__fixtures__") or {}
    first_use = {}
    fixtures = {}
    shared_into_missed = collections.Counter()
    setup = {}
    reads, dirs, always, unrecorded = set(), set(), 0, 0
    for i, t in enumerate(tests):
        v = m[t]
        always += bool(v.get("always"))
        unrecorded += bool(v.get("unrecorded"))
        reads |= set(v.get("files") or [])
        dirs |= set(v.get("dirs") or [])
        for k in v.get("fx") or []:
            kind, base, name, node, _ = parse_fx(k)
            rec = fx.get(k) or {}
            reads |= set(rec.get("files") or [])
            dirs |= set(rec.get("dirs") or [])
            if kind == "fixture":
                sc = scope_of(node, t)
                d = fixtures.setdefault(name, {"scopes": collections.Counter(), "defined": defined_where(base, name, f, conf, repo, commit),
                                               "instances": set(), "with_code": False})
                d["scopes"][sc] += 1
                d["instances"].add(k)
                d["with_code"] = d["with_code"] or bool(rec.get("funcs") or rec.get("classes"))
            elif kind == "setup" and (rec.get("funcs") or rec.get("classes")):
                setup[node] = len(rec.get("funcs") or [])
            if k in first_use and t in missed:
                if kind == "fixture":
                    dw = fixtures[name]["defined"]
                    where = "project" if dw.startswith("project (") else "package" if dw.startswith("project package") else "outside"
                    shared_into_missed[(where, name)] += 1
                elif kind == "setup" and (rec.get("funcs") or rec.get("classes")):
                    shared_into_missed[("setup", node)] += 1
            first_use.setdefault(k, i)
    proj = {n: d for n, d in fixtures.items() if d["defined"].startswith("project (")}
    pkg = {n: d for n, d in fixtures.items() if d["defined"].startswith("project package")}
    nonfun = {n: d for n, d in fixtures.items() if set(d["scopes"]) - {"function"}}
    return {
        "file": f, "tests": len(tests), "missed": len([t for t in tests if t in missed]),
        "first_missed_position": min((i for i, t in enumerate(tests) if t in missed), default=None),
        "fixtures": len(fixtures), "fixtures_project": sorted(proj), "fixtures_package": sorted(pkg),
        "fixtures_outside": sorted(set(fixtures) - set(proj) - set(pkg)),
        "defined": {n: d["defined"] for n, d in fixtures.items()},
        "fixtures_nonfunction_scope": {n: dict(d["scopes"]) for n, d in nonfun.items()},
        "fixtures_project_nonfunction": sorted(n for n in nonfun if n in proj),
        "shared_into_missed_project": sorted(k[1] for k in shared_into_missed if k[0] == "project"),
        "shared_into_missed_package": sorted(k[1] for k in shared_into_missed if k[0] == "package"),
        "shared_into_missed_outside": sorted(k[1] for k in shared_into_missed if k[0] == "outside"),
        "shared_setup_into_missed": sorted(k[1] for k in shared_into_missed if k[0] == "setup"),
        "setup_with_code": setup,
        "reads": len(reads), "reads_tmp_or_build": sorted(p for p in reads if TMPLIKE.search(p))[:10],
        "dirs": len(dirs), "always": always, "unrecorded": unrecorded,
    }


def instance_commits():
    """{instance id: SWE-bench base commit}: the maps' own base commit is the work tree's commit (the instance's set-up
    made on top of it) and is not in the repository clone; the conftest and package sources are read at this one."""
    out = {}
    for line in open(os.path.join(W, "swe", "instances.jsonl")):
        d = json.loads(line)
        out[d["instance_id"]] = d["base_commit"]
    return out


def main():
    IC = instance_commits()
    A = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(RES, "b3", "rerun-v2.6.0", "rows.jsonl"))}
    B = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(RES, "b3", "rerun-v2.6.0-orderinfile", "rows.jsonl"))}
    cases = []
    for i, r in sorted(A.items()):
        e = r["A"]["tools"]["proviso"]
        inc = r.get("included") if isinstance(r.get("included"), dict) else r.get("inclusion") or {}
        if not e.get("missed_visible") or not (inc.get("included", True) if isinstance(inc, dict) else True):
            continue
        o = B[i]["A"]["tools"]["proviso"]
        mp = os.path.join(W, r["rerun"]["map"])
        m = json.load(open(mp))
        commit = IC[r["instance"]]
        conf = conftest_fixtures(r["repo"], commit)
        missed = set(e["missed_visible"])
        files = sorted({t.split("::", 1)[0] for t in missed})
        cases.append({"id": i, "repo": r["repo"], "missed_visible": len(missed),
                      "order_in_file_missed_visible": len(o.get("missed_visible") or []),
                      "order_in_file_completes": not o.get("missed_visible"),
                      "missed_not_in_map": len([t for t in missed if t not in m]),
                      "files": [file_signals(m, f, missed, conf, r["repo"], commit) for f in files]})
        del m
    general = {
        "fixtures": "per test, every fixture instance it used (fx keys BASEID::NAME@SCOPENODE[PARAM]), also instances "
                    "whose own record is empty; per instance, the code run while pytest set it up (funcs, classes) and "
                    "the files it read; scope is not stored by name but follows from the scope node; where it is "
                    "defined follows from BASEID (a path of the repository) or, for BASEID \"\", from the repository's "
                    "root conftest.py",
        "reads": "files opened for reading and directories listed, per test and per fixture instance, only under the "
                 "repository root (paths outside it, the system temporary directory included, are dropped; .git, "
                 ".dc-engine and __pycache__ are dropped; build or temporary folders inside the root are kept)",
        "writes": "not recorded (an open for writing only is ignored; read-and-write opens are recorded as reads)",
        "other": "the order the tests ran (the map keeps them in that order), shared class/module set-up and teardown "
                 "records (<setup/teardown>@node), the import record per test file, always-selected tests (an "
                 "untraced subprocess) and unrecorded tests (set-up failed); code run once per process (a lazily "
                 "built table) is credited only to the first test that ran it and leaves no mark on the later ones",
    }
    out = {"general": general, "cases": cases}
    os.makedirs(os.path.join(RES, "stats"), exist_ok=True)
    json.dump(out, open(os.path.join(RES, "stats", "order_signals.json"), "w"), indent=1)
    L = ["# Selective order-in-file: what the stored recordings can tell (feasibility only)", "",
         "Generated by `research/v2/order_signals.py` from the stored maps (Track E's B3 rows name them) and the recorder "
         "that wrote them (`src/dc_engine/covplugin.py`, tag proviso-v2.6.0). No trigger is defined and nothing is "
         "scored.", "", "## What a stored recording holds per test", ""]
    for k, v in general.items():
        L.append(f"- **{k}**: {v}.")
    L += ["", "## The 24 B3 cases v2.6.0's default misses (visible rule, included cases)", "",
          "Per case, over the files of its missed tests. Fixtures: fixtures defined in the project's test tree (a test module or "
          "a conftest.py) used in the file; package-plugin fixtures: defined in the project's own package outside the test "
          "tree (sphinx/testing/fixtures.py); "
          "non-function scope: project-defined fixtures used there with a class, module, package or session scope; "
          "shared into a missed test: a fixture instance or class/module set-up record a missed test used after an "
          "earlier test of the same file (pytest set it up once for both). Reads: files read under the root (any under "
          "build or temporary folders). Writes: never recorded.", "",
          "| Case | Repo | Missed (visible) | Order-in-file completes | Files | Project fixtures | Non-function-scope "
          "project fixtures | Test-tree instances shared into a missed test | Package-plugin instances shared into a "
          "missed test | Outside-project instances shared into a missed test | Set-up with code shared into a missed test | Reads (under build/tmp-named folders) | "
          "Always / unrecorded |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in cases:
        fs = c["files"]
        pf = sorted({n for f in fs for n in f["fixtures_project"]})
        nf = sorted({n for f in fs for n in f["fixtures_project_nonfunction"]})
        sh = sorted({n for f in fs for n in f["shared_into_missed_project"]})
        so = sorted({n for f in fs for n in f["shared_into_missed_outside"]})
        sp = sorted({n for f in fs for n in f["shared_into_missed_package"]})
        su = sorted({n for f in fs for n in f["shared_setup_into_missed"]})
        rd = sum(f["reads"] for f in fs)
        rt = sorted({p for f in fs for p in f["reads_tmp_or_build"]})
        al = sum(f["always"] for f in fs)
        un = sum(f["unrecorded"] for f in fs)
        L.append(f"| {c['id']} | {c['repo'].split('__')[1]} | {c['missed_visible']} | "
                 f"{'yes' if c['order_in_file_completes'] else 'no (' + str(c['order_in_file_missed_visible']) + ')'} | "
                 f"{len(fs)} | {', '.join(pf[:6]) + (' …' if len(pf) > 6 else '') or '—'} | {', '.join(nf[:6]) or '—'} | "
                 f"{', '.join(sh[:5]) + (' …' if len(sh) > 5 else '') or '—'} | "
                 f"{', '.join(sp[:4]) + (' …' if len(sp) > 4 else '') or '—'} | "
                 f"{', '.join(so[:4]) + (' …' if len(so) > 4 else '') or '—'} | {len(su)} of {len(fs)} files | "
                 f"{rd} ({', '.join(rt) or 'none'}) | {al} / {un} |")
    open(os.path.join(RES, "stats", "ORDER_SIGNALS.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
