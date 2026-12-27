"""miss_causes.py (user, 2026-12-01): why NameRTS, testmon or EkstaP missed a failing test. Read-only for the rows.

For every finished B1 pair (scenario S) and every B1b instance (scenario R) where one of the three missed a failing test:
each missed test's failure message (first 15 lines; the failure is not in the rows, whose runs use --tb=no, so the
missed tests' files are run again at the pair's changed state, in a tree of their own), whether its whole test file
failed to import or collect (pytest --collect-only on that file alone), and what ValueRTS reported for the pair: the
changed functions (by name) and the changed import-time values (by name), from the version that wrote the row
(selection on the row's stored map; run this from that version's checkout).

  miss_causes.py run b1 PROJECT      -> <PROVISO_WORK>/<project>/misscause/<id12>.json
  miss_causes.py run b1b             -> <PROVISO_WORK>/swe/misscause/<id>.json
  miss_causes.py write               -> results/b1/MISS_CAUSES.md"""
from __future__ import annotations

import ast
import glob
import json
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
from dc_engine import impact as I  # noqa: E402

TOOLS = ("namerts", "testmon", "ekstap")
LABEL = {"namerts": "NameRTS", "testmon": "testmon", "ekstap": "EkstaP"}
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUT = os.path.join(RES, "b1", "MISS_CAUSES.md")
TREE = "mc"
LINES = 15


def _version(fmt):
    return str(fmt or "").split("/", 1)[-1]


def _missed(row, sc):
    t = (row.get(sc) or {}).get("tools") or {}
    m = {}
    for k in TOOLS:
        g = t.get(k) or {}
        if g and "error" not in g and not g.get("did_not_run") and g.get("missed"):
            for n in g["missed"]:
                m.setdefault(n, []).append(k)
    return m


def finished_b1():
    """B1 projects whose run has finished: 50 ok pairs, or the runner's end line in b1.log."""
    log = open(os.path.expanduser("~/proviso-logs/b1.log"), errors="replace").read()
    out = []
    for p in sorted(b1.PROJECTS):
        rs = b1.rows(p, any_version=True)
        starts = [m.start() for m in re.finditer(rf"== B1 {p} N=", log)]
        ends = [m.start() for m in re.finditer(rf"== B1 {p} exit", log)]
        ended = bool(ends) and (not starts or ends[-1] > starts[-1])   # its last run has ended
        if rs and (sum(r.get("status") == "ok" for r in rs.values()) >= 50 or ended):
            out.append(p)
    return out


def _names_at(tree, f, ln):
    try:
        t = ast.parse(open(os.path.join(tree, f), encoding="utf-8").read())
    except (OSError, SyntaxError, ValueError):
        return []
    best = []
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.lineno == ln:
            best.append(n.name)
    if best:
        return best
    for n in ast.walk(t):   # a line inside a definition: the innermost definition around it
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.lineno <= ln <= (n.end_lineno or n.lineno):
            best = [n.name]
    return best


def _qualified(tree, f, ln):
    """module-relative qualified name of the definition at (f, ln)."""
    try:
        t = ast.parse(open(os.path.join(tree, f), encoding="utf-8").read())
    except (OSError, SyntaxError, ValueError):
        return None

    def visit(node, prefix):
        for c in ast.iter_child_nodes(node):
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = f"{prefix}.{c.name}" if prefix else c.name
                if c.lineno == ln:
                    return q
                if c.lineno <= ln <= (c.end_lineno or c.lineno):
                    return visit(c, q) or q
        return None
    return visit(t, "")


def valuerts(tree, cov):
    sel, why = I.selection(tree, cov, PL.PY)
    funcs = []
    for f, ln in why.get("changed_functions", []):
        funcs.append(f"{f}:{_qualified(tree, f, ln) or f'line {ln}'}")
    return {"version": getattr(I, "VERSION", None), "src": I.__file__, "full": sel is None, "reason": why.get("reason"),
            "selected": None if sel is None else sorted(sel),
            "changed_functions": funcs, "import_state_changed": sorted(why.get("import_state_changed", [])),
            "import_state_n": why.get("import_state_n"), "new_source_files": why.get("new_source_files", []),
            "shared_test_code": why.get("shared_test_code", [])}


def _pytest(tree, args, xml=None, timeout=1800):
    cmd = [PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:randomly", "-q", "--continue-on-collection-errors",
           *PL.CFG.get("pytest_args", [])] + ([f"--junitxml={xml}", "-o", "junit_family=xunit2"] if xml else []) + args
    try:   # (user, 2026-12-14) the plugin folder on the path, as every test run has it (sympy's -p noslow)
        r = subprocess.run(cmd, cwd=tree, env=PL.env(tree, [PL.PLUG]), capture_output=True, text=True, timeout=timeout,
                           preexec_fn=PL._limit_memory if PL.mem_limit_gb() > 0 else None)
    except subprocess.TimeoutExpired:
        return None, f"timed out after {timeout} s"
    text = (r.stdout or "") + (r.stderr or "")
    # (user, 2026-12-14) pytest that ends before collecting (a start-up, plugin, usage or internal error) raises: it is
    # never read as a file that fails to collect or a test not in the report. pytest's last line says "... in N.NNs".
    if r.returncode in (3, 4) or not re.search(
            r"(no tests ran|collected|passed|failed|errors?|skipped|deselected|xfailed|xpassed|warnings?)[^\n]* in [\d.]+s", text):
        last = next((l_.strip() for l_ in reversed(text.splitlines()) if l_.strip()), "(no output)")
        raise RuntimeError(f"pytest ended before collecting (exit {r.returncode}): {last[:300]}")
    return r.returncode, text


def _junit(path):
    out = {}
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError):
        return out
    for tc in root.iter("testcase"):
        el = next((c for c in tc if c.tag in ("failure", "error")), None)
        sk = next((c for c in tc if c.tag == "skipped"), None)
        key = (tc.get("classname") or "", tc.get("name") or "")
        if el is not None:
            out[key] = {"outcome": el.tag, "message": ((el.get("message") or "") + "\n" + (el.text or "")).strip()}
        else:
            out[key] = {"outcome": "skipped" if sk is not None else "passed", "message": (sk.get("message") if sk is not None else "")}
    return out


def _match(junit, nodeid):
    """the junit entry of a pytest node id (classname: dotted path + classes; name: function[params])."""
    path, _, rest = nodeid.partition("::")
    parts = rest.split("::") if rest else []
    name = parts[-1] if parts else ""
    mod = path[:-3].replace("/", ".") if path.endswith(".py") else path
    cls = ".".join([mod] + parts[:-1])
    for (c, n), v in junit.items():
        if n == name and (c == cls or c.endswith(cls) or cls.endswith(c)):
            return v
    same = [v for (c, n), v in junit.items() if n == name]   # data-file items (no module path in classname)
    return same[0] if len(same) == 1 else None


def _first(msg, n=LINES):
    lines = [l for l in (msg or "").splitlines()]
    return "\n".join(lines[:n])


def reruns(tree, missed, d, which):
    """Run the missed tests' files at the tree's state; collect each file alone."""
    files = sorted({n.split("::", 1)[0] for n in missed})
    xml = os.path.join(d, f"{which}-rerun.xml")
    if os.path.exists(xml):
        os.remove(xml)
    rc, log = _pytest(tree, files, xml)
    ju = _junit(xml)
    coll = {}
    for f in files:
        crc, clog = _pytest(tree, ["--collect-only", f], timeout=900)
        err = crc not in (0, 5) or re.search(r"(?m)^(ERROR|E   )|errors? during collection|ImportError|ModuleNotFoundError", clog or "")
        coll[f] = {"exit": crc, "failed_to_collect": bool(err),
                   "error": _first("\n".join(l for l in (clog or "").splitlines() if l.strip() and not l.startswith("<")), 25)
                   if err else ""}
    tests = {}
    for n in missed:
        v = _match(ju, n)
        tests[n] = {"rerun": (v or {}).get("outcome", "not in the rerun's report"), "message": _first((v or {}).get("message"))}
    return {"rc": rc, "tail": log.strip().splitlines()[-3:] if log and log.strip() else [], "files": coll, "tests": tests}


def run_b1(name):
    b1.use(name)
    ver = _version(PL.ROW_FORMAT)
    out = os.path.join(PL.WORK, "misscause")
    os.makedirs(out, exist_ok=True)
    rows = sorted((r for r in b1.rows(name, any_version=True).values() if r.get("status") == "ok"), key=lambda r: r.get("rank", 0))
    for r in rows:
        missed = _missed(r, "S")
        if not missed:
            continue
        f = os.path.join(out, f"{r['id'][:12]}.json")
        if os.path.exists(f):
            continue
        if _version(r.get("format")) != ver:
            print("skip (another version's row)", name, r["id"][:10], r.get("format"), flush=True)
            continue
        import heldout_select as HS
        with HS._turn(f"miss_causes {name} {r['id'][:10]}"):
            p, c = r["parent"], r["id"]
            d = os.path.join(PL.WORK, "b1", c[:12])
            cov = PL.jload(os.path.join(d, "covmap.json"))
            s_out = PL.jload(os.path.join(d, "S_outcomes.json"), {})
            base = PL.jload(os.path.join(d, "base_outcomes.json"), {})
            tree = PL.make_tree(TREE, p)
            b1.use_targets(tree)
            b1.to_parent(tree, p)
            b1.apply_source(tree, p, c)
            res = {"kind": "b1", "project": name, "id": c, "parent": p, "row_format": r.get("format"),
                   "missed": missed, "recorded": {n: {"S": s_out.get(n), "P": base.get(n)} for n in missed}}
            try:
                res["valuerts"] = valuerts(tree, cov)
            except Exception as e:  # noqa: BLE001
                res["valuerts"] = {"error": repr(e)[:300]}
            res["rerun"] = reruns(tree, missed, out, c[:12])
            b1.to_parent(tree, p)
            PL.jdump(res, f)
            print(time.strftime("%H:%M:%S"), "b1", name, c[:10], len(missed), "missed;", flush=True)


# (user, 2026-12-15) pytest's install writes src/_pytest/_version.py (b1.KEEP_ON_CLEAN); B1b's trees keep it
# (b1b.keep_generated), miss_causes' own tree had none, so pytest stopped at start-up there. The file is written as the
# B1b run of the instance had it: B1b kept no copy, so its one varying part, the version, is the one testmon recorded
# in that run (the instance's testmondata, table environment), checked against `git describe` of its commit (tag
# X.Y.Z.dev0, distance N -> X.Y.Z.devN+g<sha>); the rest is the template of every _version.py generated in B1b's pytest
# trees (vcs-versioning; the same in all 11 written 2026-11-28 to 2026-12-11, which span these runs).
_PYTEST_VERSION_TEMPLATE = """# file generated by vcs-versioning
# don't change, don't track in version control
from __future__ import annotations

__all__ = [
    "__version__",
    "__version_tuple__",
    "version",
    "version_tuple",
    "__commit_id__",
    "commit_id",
]

version: str
__version__: str
__version_tuple__: tuple[int | str, ...]
version_tuple: tuple[int | str, ...]
commit_id: str | None
__commit_id__: str | None

__version__ = version = '{version}'
__version_tuple__ = version_tuple = ({tuple})

__commit_id__ = commit_id = 'g{sha}'
"""


def pytest_version_file(tree, inst_dir):
    """Write src/_pytest/_version.py in the tree as the B1b run of the instance had it; returns its record. Raises when
    it cannot be known (no testmon record of pytest's version, or git does not give the same version)."""
    import sqlite3
    rel = "src/_pytest/_version.py"
    db = os.path.join(inst_dir, "testmondata")
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        pk = " ".join(r[0] or "" for r in con.execute("select system_packages from environment"))
    finally:
        con.close()
    m = re.search(r"(?:^|, )pytest (\d+)\.(\d+)\.dev(\d+)\+g([0-9a-f]{7,40})(?:,|$)", pk)
    if not m:
        raise RuntimeError(f"no pytest dev version in the instance's testmon record ({db})")
    sha = m.group(4)
    r = subprocess.run(["git", "describe", "--tags", "--long", sha], cwd=tree, capture_output=True, text=True)
    d = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)\.dev0-(\d+)-g([0-9a-f]+)", r.stdout.strip())
    if r.returncode != 0 or not d:
        raise RuntimeError(f"git describe {sha}: {(r.stdout + r.stderr).strip()[:200]}")
    if (d.group(1), d.group(2), d.group(4)) != (m.group(1), m.group(2), m.group(3)) or not d.group(5).startswith(sha[:7]):
        raise RuntimeError(f"testmon's pytest {m.group(0)} does not match git describe {r.stdout.strip()}")
    ver = f"{d.group(1)}.{d.group(2)}.{d.group(3)}.dev{d.group(4)}+g{sha}"
    tup = f"{int(d.group(1))}, {int(d.group(2))}, {int(d.group(3))}, 'dev{d.group(4)}', 'g{sha}'"
    text = _PYTEST_VERSION_TEMPLATE.format(version=ver, tuple=tup, sha=sha)
    with open(os.path.join(tree, rel), "w") as fh:
        fh.write(text)
    return {"path": rel, "version": ver, "testmon": m.group(0).strip(", "), "git_describe": r.stdout.strip()}


def run_b1b():
    import rescore_v232 as RS
    import swe_probe as P
    import heldout_select as HS
    B = RS._b1b()
    meta, envs = P.load_instances(), B.envs_ok()
    ver = _version(PL.ROW_FORMAT)
    out = os.path.join(P.WORK, "misscause")
    os.makedirs(out, exist_ok=True)
    for i, r in sorted(B.rows().items()):
        if r.get("status") != "ok":
            continue
        missed = _missed(r, "R")
        f = os.path.join(out, f"{i}.json")
        if not missed or os.path.exists(f):
            continue
        if _version(r.get("format")) != ver:
            print("skip (another version's row)", i, r.get("format"), flush=True)
            continue
        with HS._turn(f"miss_causes {i}"):
            x = meta[i]
            repo = r["repo"]
            B.configure(repo, envs[(repo, r["version"])])
            d = os.path.join(PL.WORK, "b1b", i)
            cov = PL.jload(os.path.join(d, "covmap.json"))
            r_out = PL.jload(os.path.join(d, "R_outcomes.json"), {})
            base = PL.jload(os.path.join(d, "base_outcomes.json"), {})
            res = {"kind": "b1b", "project": repo, "id": i, "row_format": r.get("format"), "missed": missed,
                   "recorded": {n: {"R": r_out.get(n), "fixed": base.get(n)} for n in missed},
                   "included": (r.get("inclusion") or B.inclusion(r)).get("included")}
            try:
                tree = os.path.join(PL.WORK, "trees", TREE)
                want = ((cov or {}).get("__base__") or {}).get("commit", "")
                fc = RS._fetch_commit(tree, P.repo_clone(repo), want) or RS._fixed_commit(tree, P.repo_clone(repo), x)
                B.reverse(tree, fc, B.source_part(x["patch"]))
                if repo == "pytest-dev__pytest":   # (user, 2026-12-15) as B1b's tree had it
                    res["generated"] = pytest_version_file(tree, d)
                try:
                    res["valuerts"] = valuerts(tree, cov)
                except Exception as e:  # noqa: BLE001
                    res["valuerts"] = {"error": repr(e)[:300]}
                res["rerun"] = reruns(tree, missed, out, i)
                b1.to_parent(tree, fc)
            except Exception as e:  # noqa: BLE001
                res["error"] = repr(e)[:300]
            PL.jdump(res, f)
            print(time.strftime("%H:%M:%S"), "b1b", i, len(missed), "missed", res.get("error", ""), flush=True)


# ----------------------------------------------------------------------------------------------------------- write

def _records():
    recs = []
    for f in sorted(glob.glob(os.path.join(PL.BASE_WORK, "*", "misscause", "*.json"))):
        r = PL.jload(f)
        if r and "missed" in r:
            recs.append(r)
    return recs


def _fence(s):
    s = (s or "").replace("```", "'''")
    return ["```", s if s.strip() else "(no message)", "```"]


def write():
    recs = _records()
    b1r = [r for r in recs if r["kind"] == "b1"]
    bbr = [r for r in recs if r["kind"] == "b1b"]
    L = ["# Why NameRTS, testmon and EkstaP missed failing tests", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/miss_causes.py write`. B1: every "
         "finished project's pairs where one of the three missed a failing test in scenario S (the behaviour change); "
         "B1b: every instance where one of them ran and missed (scenario R, the reversed fix). Read-only for the rows.", "",
         "- **Failure message**: the rows' runs keep no message (`--tb=no`), so the missed tests' files were run again "
         "at the pair's changed state, in a tree of their own, with the project's interpreter and pytest options; the "
         f"first {LINES} lines of pytest's failure or error text. The rerun's outcome is shown beside the recorded one; "
         "where they differ, the message is from the rerun.",
         "- **File failed to import or collect**: `pytest --collect-only` on that test file alone, at the same state.",
         "- **ValueRTS**: the version that wrote the row (v2.3.2 for these rows), selection on the row's stored map at the "
         "same state: the changed functions (file: qualified name) and the changed import-time values (module: name), "
         "and whether it caught the missed test by the row's own score (`rts.missed`, the rule every report uses: a test "
         "file that fails to import or collect counts as caught when any of its universe tests is selected; "
         "results/b1/FILE_LEVEL_SCORING.md).",
         "- Several missed tests with the same message are shown once, with their names.", ""]
    L += [f"B1 pairs: {len(b1r)} ({sum(len(r['missed']) for r in b1r)} missed tests); B1b instances: {len(bbr)} "
          f"({sum(len(r['missed']) for r in bbr)} missed tests).", ""]
    for kind, title, rr in (("b1", "B1, scenario S", b1r), ("b1b", "B1b, scenario R", bbr)):
        L += [f"## {title}", ""]
        for proj in sorted({r["project"] for r in rr}):
            L += [f"### {proj}", ""]
            for r in sorted((x for x in rr if x["project"] == proj), key=lambda x: x["id"]):
                L += _pair(r)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(L) + "\n")
    print(f"written {OUT}: {len(b1r)} B1 pairs, {len(bbr)} B1b instances")


_ROWS = {}


def _scored_missed(r):
    """(2026-12-03, user) ValueRTS's missed entries as the row scored them: rts.missed on its universe-cut set, so a
    test file that fails to import or collect counts as caught when any of its universe tests is selected. None when
    the row is not found."""
    pat = os.path.join(RES, "b1", r["project"], "rows.w*.jsonl") if r["kind"] == "b1" else \
        os.path.join(RES, "b1b", "rows.w*.jsonl")
    if pat not in _ROWS:
        _ROWS[pat] = {}
        for f in sorted(glob.glob(pat)):
            for line in open(f):
                if line.strip():
                    x = json.loads(line)
                    _ROWS[pat].setdefault(x["id"], []).append(x)
    cand = _ROWS[pat].get(r["id"]) or []
    row = next((x for x in cand if x.get("format") == r.get("row_format")), cand[-1] if cand else None)
    if row is None:
        return None
    sc = "S" if r["kind"] == "b1" else "R"
    return set((((row.get(sc) or {}).get("tools") or {}).get("proviso") or {}).get("missed") or [])


def _pair(r):
    vr = r.get("valuerts") or {}
    head = f"#### {r['id'][:12]}" + (f" (parent {r['parent'][:10]})" if r.get("parent") else "") + \
           (f", {'included' if r.get('included') else 'excluded by the inclusion rule'}" if r["kind"] == "b1b" else "")
    L = [head, ""]
    if r.get("error"):
        return L + [f"Not examined: {r['error']}", ""]
    by = {}
    for t in TOOLS:
        ms = sorted(n for n, ts in r["missed"].items() if t in ts)
        if ms:
            by[LABEL[t]] = len(ms)
    L.append("Missed: " + ", ".join(f"{k} {v}" for k, v in by.items()) + ".")
    if "error" in vr:
        L.append(f"ValueRTS (row's version): error: {vr['error']}")
    else:
        sel = set(vr.get("selected") or [])
        vm = _scored_missed(r)   # (2026-12-03, user) the row's own score, the rule the reports use
        head = f"ValueRTS v{vr.get('version')}: " + ("the full suite (" + (vr.get("reason") or "") + ")" if vr.get("full")
                                                      else f"{len(sel)} selected")
        if vm is None:
            L.append(head + "; the row's score was not found.")
        else:
            vmiss = sorted(n for n in r["missed"] if n in vm)
            L.append(head + f"; by the row's score (`rts.missed`: a test file that fails to import or collect counts as "
                     f"caught when any of its universe tests is selected) it caught {len(r['missed']) - len(vmiss)} of the "
                     f"{len(r['missed'])} missed tests" + (f"; **ValueRTS missed** {', '.join(f'`{n}`' for n in vmiss)}"
                                                         if vmiss else "") + ".")
        cf = vr.get("changed_functions") or []
        L.append("Changed functions: " + (", ".join(f"`{x}`" for x in cf[:30]) + (f" and {len(cf) - 30} more" if len(cf) > 30 else "")
                                          if cf else "none") + ".")
        iv = vr.get("import_state_changed") or []
        L.append("Changed import-time values: " + (", ".join(f"`{x}`" for x in iv[:30]) + (f" and {len(iv) - 30} more" if len(iv) > 30 else "")
                                                   if iv else "none") + ".")
        if vr.get("new_source_files"):
            L.append("New source files: " + ", ".join(f"`{x}`" for x in vr["new_source_files"]) + ".")
    L.append("")
    rr = r.get("rerun") or {}
    coll = rr.get("files") or {}
    groups = {}
    for n in sorted(r["missed"]):
        t = (rr.get("tests") or {}).get(n, {})
        rec = r["recorded"].get(n) or {}
        f = n.split("::", 1)[0]
        key = (t.get("message", ""), t.get("rerun"), (coll.get(f) or {}).get("failed_to_collect"))
        groups.setdefault(key, []).append((n, r["missed"][n], rec))
    for (msg, outcome, nocoll), tests in groups.items():
        names = ", ".join(f"`{n}` ({'/'.join(LABEL[t] for t in ts)})" for n, ts, _ in tests[:8]) + \
            (f" and {len(tests) - 8} more" if len(tests) > 8 else "")
        f = tests[0][0].split("::", 1)[0]
        rec = tests[0][2]
        recorded = ", ".join(f"{k}: {'pass' if (v or [None])[0] else ('fail' if v else 'no outcome')}" for k, v in rec.items())
        L.append(f"- {names}")
        L.append(f"  - recorded {recorded}; rerun: {outcome}; whole file failed to import or collect: "
                 f"{'**yes**' if nocoll else 'no'} (`{f}`)")
        L += ["  " + x for x in _fence(msg)]
        if nocoll and (coll.get(f) or {}).get("error"):
            L += ["  - collection error (`--collect-only`):"] + ["  " + x for x in _fence(_first(coll[f]["error"]))]
    return L + [""]


def main():
    a = sys.argv[1:]
    if a[:2] == ["run", "b1"]:
        run_b1(a[2])
    elif a[:2] == ["run", "b1b"]:
        run_b1b()
    elif a[:1] == ["write"]:
        write()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
