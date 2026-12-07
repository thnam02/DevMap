"""b3_missdiag.py (user, 2026-12-07): every B3 case where ValueRTS did not select every broken test, diagnosed in the
MISS_DIAGNOSIS format (read-only; the tool is not changed): the case, the broken tests it missed, their failure messages,
what the patch changes, why the saved map has no link from the test to the change, whether traditional, testmon,
NameRTS and EkstaP miss the same tests, and whether each missed test fails with its file alone at the base
(order-dependent, orderdep.py run b3) or is flaky across the 3 reruns after the patch and the 3 at the base.

  b3_missdiag.py cases            the case ids (ValueRTS's "every broken test selected" false)
  b3_missdiag.py run CASE_ID      the missed tests run once on the patched tree (plain pytest, -rfE), under the SWE
                                  environment's lock in tree trees/wmd -> <PROVISO_WORK>/b3missdiag/<case>.json
  b3_missdiag.py write            results/b3/MISS_DIAGNOSIS_B3.md and results/b3/miss_diagnosis_b3.json
  b3_missdiag.py trace CASE PAT STACK TEST...   (section F) the tests traced at the base and after the patch"""
from __future__ import annotations

import ast
import collections
import glob
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
import b3 as B3  # noqa: E402

W = os.environ["PROVISO_WORK"]
OUTD = os.path.join(W, "b3missdiag")
TOOLS = ("proviso", "traditional", "testmon", "namerts", "ekstap", "tdad")
LABEL = {"proviso": "ValueRTS", "traditional": "traditional", "testmon": "testmon", "namerts": "NameRTS",
         "ekstap": "EkstaP", "tdad": "TDAD"}


def safe(cid):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", cid)


def miss_cases():
    out = []
    for r in B3.rows().values():
        b = (r.get("b3") or {}).get("proviso") or {}
        if r.get("status") == "ok" and r.get("reproduced") and b and not b.get("all_broken_selected"):
            out.append(r)
    return sorted(out, key=lambda r: r["id"])


def case_of(cid):
    for x, cl in B3.cases():
        for c in cl:
            if c["id"] == cid:
                return x, c
    raise KeyError(cid)


def case_dir(r):
    return os.path.join(W, f"b3-{r['repo']}", "b3", r["instance"], safe(f"{r['split']}-{r['submission']}"))


def agent_patch(r, x, c, base_text):
    meta = B3.P.load_instances()[r["instance"]]
    tp_files = set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", meta.get("test_patch") or ""))
    agent, _ = B3.E.without_files(B3.patch_text(c), tp_files)
    agent, _ = B3.IE.strip(agent, r["repo"], meta.get("version") or "", base_text)
    return meta, agent


def git_show(r, path):
    for t in sorted(glob.glob(os.path.join(W, f"b3-{r['repo']}", "trees", "w*"))):
        p = subprocess.run(["git", "-C", t, "show", f"{r['base_commit_tree']}:{path}"], capture_output=True)
        if p.returncode == 0:
            return p.stdout.decode("utf-8", errors="surrogateescape")
    return None


# ------------------------------------------------------------------------------------------------- run (environment)

def run(cid):
    import b1
    import b1b
    import pipeline as PL
    import swe_envlock
    r = B3.rows()[cid]
    x, c = case_of(cid)
    missed = r["A"]["tools"]["proviso"]["missed"]
    envs = b1b.envs_ok()
    py = envs[(r["repo"], r.get("version") or x.get("version"))]
    B3.STEPS = B3.STEPS or B3.Steps()
    os.makedirs(OUTD, exist_ok=True)
    try:
        import sidegate
        sidegate.gate(f"b3_missdiag {cid}")
    except ImportError:
        pass
    swe_envlock.hold(py, wait_busy=True, log=lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True))
    try:
        B3.configure(r["repo"], r.get("version") or x.get("version"), py)
        meta_all = B3.P.load_instances()
        tree, fc, _ = B3.base_tree(meta_all[r["instance"]], "md")

        def base_text(p_):
            p_ = os.path.join(tree, p_)
            return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
        _, agent = agent_patch(r, x, c, base_text)
        B3.apply_forward(tree, agent)
        e = PL.env(tree, [])
        t0 = time.time()
        jx = os.path.join(OUTD, safe(cid) + ".junit.xml")
        p = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:randomly", "-q", "--tb=short",
                            "-rfE", f"--junitxml={jx}", "-o", "junit_family=xunit2", *missed], cwd=tree,
                           env={**e, "COLUMNS": "400"}, capture_output=True, text=True, timeout=3600)
        text = p.stdout + p.stderr
        msgs = junit_messages(jx, missed)
        passed_alone = [t for t in missed if t not in msgs]
        with_file = {}
        if passed_alone:   # they pass when only the missed tests run: run their whole files, as the case's reruns did
            files = sorted({t.split("::", 1)[0] for t in passed_alone})
            q = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:randomly", "-q", "--tb=short",
                                "-rfE", f"--junitxml={jx}.files", "-o", "junit_family=xunit2", *files], cwd=tree,
                               env={**e, "COLUMNS": "400"}, capture_output=True, text=True, timeout=3600)
            with_file = junit_messages(jx + ".files", passed_alone)
            text += "\n==== the missed tests' whole files ====\n" + (q.stdout + q.stderr)[-15000:]
        rec = {"case": cid, "base_tree": fc, "missed": missed, "rc": p.returncode, "secs": round(time.time() - t0, 1),
               "messages": {**msgs, **with_file}, "passed_when_run_alone": passed_alone,
               "failed_with_their_files": sorted(with_file), "tail": text[-20000:], "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        json.dump(rec, open(os.path.join(OUTD, safe(cid) + ".json"), "w"), indent=1)
        print(time.strftime("%H:%M:%S"), cid, f"{len(msgs)} of {len(missed)} failed with a message, rc {p.returncode}",
              flush=True)
        b1.to_parent(tree, fc)
    finally:
        swe_envlock.release()


TRACER = '''"""md_trace (b3_missdiag.py trace): a pytest plugin that records, per test and phase, every call into the
functions of one file (MD_TRACE_PAT), with the process id and, for the functions named in MD_TRACE_STACK, the call
stack. Read-only: it only writes MD_TRACE_OUT.<pid>.jsonl."""
import json
import os
import sys
import threading

import pytest

_OUT = os.environ["MD_TRACE_OUT"]
_PAT = os.environ.get("MD_TRACE_PAT", "")
_STACK = set(filter(None, os.environ.get("MD_TRACE_STACK", "").split(",")))
_cur = {"node": None, "phase": "collect/import"}
_seen = set()


def _prof(frame, event, arg):
    if event != "call":
        return
    co = frame.f_code
    if _PAT not in co.co_filename:
        return
    key = (_cur["node"], _cur["phase"], os.getpid(), co.co_name, co.co_firstlineno)
    if key in _seen:
        return
    _seen.add(key)
    rec = {"node": key[0], "phase": key[1], "pid": key[2], "func": key[3], "line": key[4], "main_pid": _MAIN}
    if co.co_name in _STACK:
        st, f = [], frame
        while f is not None and len(st) < 40:
            st.append(f"{f.f_code.co_filename.split('site-packages/')[-1]}:{f.f_lineno} {f.f_code.co_name}")
            f = f.f_back
        rec["stack"] = st
    with open(f"{_OUT}.{os.getpid()}.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\\n")


_MAIN = os.getpid()
sys.setprofile(_prof)
threading.setprofile(_prof)


def _phase(item, name):
    _cur["node"], _cur["phase"] = item.nodeid, name


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_setup(item):
    _phase(item, "setup")
    yield


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_call(item):
    _phase(item, "call")
    yield


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_teardown(item):
    _phase(item, "teardown")
    yield
'''


def trace(cid, tests, pat, stack_funcs):
    """(user, 2026-12-07, section F) The tests run with md_trace at the base (alone, then with their whole files, as
    the recording ran them in one session) and after the patch (alone, --tb=long), under the SWE environment's lock in
    trees/wmd -> <PROVISO_WORK>/b3missdiag/<case>.trace.json. Run by b3_fdiag.sh while the B3 lane is stopped between
    two cases, on its cores and under its memory cap."""
    import b1
    import b1b
    import pipeline as PL
    import swe_envlock
    r = B3.rows()[cid]
    x, c = case_of(cid)
    py = b1b.envs_ok()[(r["repo"], r.get("version") or x.get("version"))]
    B3.STEPS = B3.STEPS or B3.Steps()
    tdir = os.path.join(OUTD, "tracer")
    os.makedirs(tdir, exist_ok=True)
    open(os.path.join(tdir, "md_trace.py"), "w").write(TRACER)
    out = {"case": cid, "tests": tests, "pattern": pat, "stack_for": stack_funcs, "runs": {},
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    swe_envlock.hold(py, wait_busy=True, log=lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True))
    try:
        B3.configure(r["repo"], r.get("version") or x.get("version"), py)
        tree, fc, _ = B3.base_tree(B3.P.load_instances()[r["instance"]], "md")
        out["base_tree"] = fc
        e = PL.env(tree, [])

        def go(label, args):
            base = os.path.join(OUTD, safe(cid) + f".trace-{label}")
            for f in glob.glob(base + ".*.jsonl"):
                os.remove(f)
            env = {**e, "COLUMNS": "300", "MD_TRACE_OUT": base, "MD_TRACE_PAT": pat, "MD_TRACE_STACK": ",".join(stack_funcs),
                   "PYTHONPATH": tdir + os.pathsep + e.get("PYTHONPATH", "")}
            t0 = time.time()
            p = subprocess.run([PL.PY, "-m", "pytest", "-p", "md_trace", "-p", "no:cacheprovider", "-p", "no:randomly",
                                "-q", "-rfE", "--tb=long", *args], cwd=tree, env=env, capture_output=True, text=True,
                               timeout=3600)
            hits = [json.loads(l) for f in sorted(glob.glob(base + ".*.jsonl")) for l in open(f)]
            out["runs"][label] = {"args": args, "rc": p.returncode, "secs": round(time.time() - t0, 1),
                                  "hits": [h for h in hits if h["node"] in tests or h.get("stack")],
                                  "pids": sorted({h["pid"] for h in hits}), "tail": (p.stdout + p.stderr)[-30000:]}
            print(time.strftime("%H:%M:%S"), cid, label, "rc", p.returncode, len(hits), "calls", flush=True)
        b1.to_parent(tree, fc)
        go("base_alone", tests)
        go("base_files", sorted({t.split("::", 1)[0] for t in tests}))

        def base_text(p_):
            p_ = os.path.join(tree, p_)
            return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
        _, agent = agent_patch(r, x, c, base_text)
        B3.apply_forward(tree, agent)
        go("patched_alone", tests)
        b1.to_parent(tree, fc)
    finally:
        swe_envlock.release()
    json.dump(out, open(os.path.join(OUTD, safe(cid) + ".trace.json"), "w"), indent=1)


def junit_messages(path, ids):
    """{test id: first line of its failure or error message} from pytest's junit XML, for the node ids `ids`."""
    import xml.etree.ElementTree as ET
    key = {}
    for t in ids:
        f, rest = t.split("::", 1)
        parts = rest.split("::")
        key[(f[:-3].replace("/", ".") + "".join("." + k for k in parts[:-1]), parts[-1])] = t
    out = {}
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError):
        return out
    for tc in root.iter("testcase"):
        bad = tc.find("failure")
        if bad is None:
            bad = tc.find("error")
        if bad is None:
            continue
        node = key.get((tc.get("classname", ""), tc.get("name", "")))
        if not node:
            continue
        msg = bad.get("message") or ""
        if not msg.strip():
            lines = [l for l in (bad.text or "").splitlines() if l.startswith("E ")]
            msg = lines[-1][1:] if lines else "?"
        out[node] = msg.strip().splitlines()[0][:400]
    return out


# ------------------------------------------------------------------------------------------------- static analysis

def hunks(patch):
    """{path: [(old_start, old_len, header context)]} of the .py files a unified diff changes."""
    out, cur = {}, None
    for line in patch.splitlines():
        m = re.match(r"^diff --git a/(\S+) b/(\S+)", line)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@ ?(.*)$", line)
        if m and cur:
            out.setdefault(cur, []).append((int(m.group(1)), int(m.group(2) or 1), m.group(3)))
    return out


def changed_funcs(r, patch):
    """[(path, def line, qualified name)] of base functions whose body overlaps a changed hunk, plus module-level hunks."""
    out, module_level = [], []
    for path, hs in hunks(patch).items():
        if not path.endswith(".py"):
            continue
        text = git_show(r, path)
        if text is None:
            module_level.append((path, "new file"))
            continue
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        spans = []

        def walk(node, prefix):
            for n in ast.iter_child_nodes(node):
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    q = f"{prefix}{n.name}"
                    if not isinstance(n, ast.ClassDef):
                        spans.append((n.lineno, n.end_lineno, q))
                    walk(n, q + ".")
        walk(tree, "")
        for start, ln, ctx in hs:
            lo, hi = start, start + max(ln, 1) - 1
            hit = [s for s in spans if s[0] <= hi and s[1] >= lo]
            inner = [s for s in hit if not any(o is not s and o[0] >= s[0] and o[1] <= s[1] and o in hit for o in hit)]
            if inner:
                out += [(path, s[0], s[2]) for s in inner]
            else:
                module_level.append((path, f"lines {lo}-{hi}"))
    return sorted(set(out)), module_level


def shared_build_tests(r, test_files):
    """Test functions in these files whose sphinx marker passes shared_result (as diag_miss._shared_build)."""
    tests = set()
    for f in test_files:
        text = git_show(r, f)
        if not text:
            continue
        try:
            mod = ast.parse(text)
        except SyntaxError:
            continue

        def shared(decos):
            return any(isinstance(d, ast.Call) and any(k.arg == "shared_result" for k in d.keywords) for d in decos)
        mod_shared = any(isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "pytestmark" for t in n.targets) and
                         "shared_result" in ast.unparse(n.value) for n in mod.body)
        for n in mod.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
                if mod_shared or shared(n.decorator_list):
                    tests.add(f"{f}::{n.name}")
            elif isinstance(n, ast.ClassDef):
                for m in n.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name.startswith("test"):
                        if mod_shared or shared(n.decorator_list) or shared(m.decorator_list):
                            tests.add(f"{f}::{n.name}::{m.name}")
    return tests


def git_show_at(repo, commit, path):
    """A file at any commit, from any of the repository's B3 or B1b trees."""
    for t in sorted(glob.glob(os.path.join(W, f"b3-{repo}", "trees", "w*")) +
                    glob.glob(os.path.join(W, f"b1b-{repo}", "trees", "*"))):
        p = subprocess.run(["git", "-C", t, "show", f"{commit}:{path}"], capture_output=True)
        if p.returncode == 0:
            return p.stdout.decode("utf-8", errors="surrogateescape")
    return None


def sphinx_marks(text, f):
    """{test function id (file::[Class::]name): (shared_result key or None, testroot, builder)} from the
    @pytest.mark.sphinx(...) and @pytest.mark.test_params(shared_result=...) markers (function, class or module
    pytestmark). sphinx/testing/fixtures.py app_params: srcdir = sphinx_test_tempdir / (shared_result or testroot)."""
    try:
        mod = ast.parse(text)
    except SyntaxError:
        return {}

    def read(decos, cur):
        shared, root, builder = cur
        for d in decos:
            if not isinstance(d, ast.Call):
                continue
            name = ast.unparse(d.func)
            kw = {k.arg: k.value for k in d.keywords if k.arg}
            if name.endswith("mark.test_params") and "shared_result" in kw:
                v = kw["shared_result"]
                shared = v.value if isinstance(v, ast.Constant) else ast.unparse(v)
            elif name.endswith("mark.sphinx"):
                if d.args and isinstance(d.args[0], ast.Constant):
                    builder = d.args[0].value
                if isinstance(kw.get("buildername"), ast.Constant):
                    builder = kw["buildername"].value
                if isinstance(kw.get("testroot"), ast.Constant):
                    root = kw["testroot"].value
        return shared, root, builder
    mod_decos = []
    for n in mod.body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "pytestmark" for t in n.targets):
            mod_decos = n.value.elts if isinstance(n.value, (ast.List, ast.Tuple)) else [n.value]
    base = read(mod_decos, (None, "root", "html"))
    out = {}
    for n in mod.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
            out[f"{f}::{n.name}"] = read(n.decorator_list, base)
        elif isinstance(n, ast.ClassDef):
            cb = read(n.decorator_list, base)
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name.startswith("test"):
                    out[f"{f}::{n.name}::{m.name}"] = read(m.decorator_list, cb)
    return out


def marks_for(repo, commit, tests):
    out = {}
    for f in sorted({t.split("::", 1)[0] for t in tests}):
        text = git_show_at(repo, commit, f)
        if text:
            out.update(sphinx_marks(text, f))
    return out


def group_of(marks, test):
    """The session tmp directory the test's app builds in: one per shared_result key, else one per testroot."""
    m = marks.get(test.split("[", 1)[0])
    if m is None:
        return None
    return f"shared_result={m[0]}" if m[0] else f"testroot={m[1]}"


def app_tests(cov):
    """Tests whose record links sphinx's app or make_app fixture (they build in a reused session tmp directory)."""
    return {t for t, v in cov.items() if not t.startswith("__") and
            any(k.startswith(("::app@", "::make_app@")) for k in (v.get("fx") or []))}


def exposure():
    """(user, 2026-12-07) Per sphinx version, B3 and B1b: tests in the instance's saved map, tests that build through
    the app/make_app fixtures, and tests marked shared_result (by function, from the markers at the base commit)."""
    meta = B3.P.load_instances()
    rows = []
    for kind, pat in (("B3", f"b3-sphinx-doc__sphinx/b3/*/covmap.json"), ("B1b", f"b1b-sphinx-doc__sphinx/b1b/*/covmap.json")):
        for p in sorted(glob.glob(os.path.join(W, pat))):
            inst = os.path.basename(os.path.dirname(p))
            if inst not in meta:
                continue
            cov = json.load(open(p))
            tests = [t for t in cov if not t.startswith("__")]
            marks = marks_for("sphinx-doc__sphinx", meta[inst]["base_commit"], tests)
            shared = [t for t in tests if (marks.get(t.split("[", 1)[0]) or (None,))[0]]
            rows.append({"kind": kind, "instance": inst, "version": meta[inst].get("version"), "tests": len(tests),
                         "app": len(app_tests(cov)), "shared": len(shared)})
    return rows


def link(cov, test, funcs, fixtures):
    """How the test's saved record relates to the changed functions."""
    e = cov.get(test)
    if e is None:
        return "no record in the saved map"
    have = {(f, l) for f, l in e.get("funcs") or []}
    fx = [k for k in (e.get("fx") or [])]
    via_fx = set()
    for k in fx:
        for f, l in ((fixtures.get(k) or {}).get("funcs") or []):
            via_fx.add((f, l))
    direct = [q for p, l, q in funcs if (p, l) in have]
    indirect = [q for p, l, q in funcs if (p, l) in via_fx and (p, l) not in have]
    if direct:
        return "its record has the changed function(s) " + ", ".join(sorted(set(direct)))
    if indirect:
        return "the changed function(s) are in its fixtures' records only: " + ", ".join(sorted(set(indirect)))
    return f"its record ({len(have)} functions, ok {e.get('ok')}) and its fixtures' records have none of the changed functions"


def reruns(d, test):
    """(after the patch: failed k of 3, at the base: failed k of 3) from the confirm reruns' outcome files."""
    def count(prefix):
        n = k = 0
        for f in sorted(glob.glob(os.path.join(d, f"rerun_{prefix}[0-9].json"))):
            try:
                o = json.load(open(f))
            except (OSError, ValueError):
                continue
            n += 1
            v = o.get(test)
            if v is None:
                v = o.get(test.split("::", 1)[0])
            if v is not None and not v[0]:
                k += 1
        return k, n
    return count("A"), count("PA")


def orderdep(repo):
    p = os.path.join(W, "orderdep", f"b3-{repo}.jsonl")
    out = {}
    for l in (open(p) if os.path.exists(p) else []):
        x = json.loads(l)
        for t, v in x["alone"].items():
            out[(x["pair"], t)] = v
    return out


def diagnose(r):
    cid = r["id"]
    x, c = case_of(cid)
    A = r["A"]
    missed = A["tools"]["proviso"]["missed"]
    d = case_dir(r)
    _, agent = agent_patch(r, x, c, lambda p_: git_show(r, p_))
    funcs, module_level = changed_funcs(r, agent)
    cov = json.load(open(os.path.join(os.path.dirname(d), "covmap.json")))
    fixtures = cov.get("__fixtures__") or {}
    files = sorted({t.split("::", 1)[0] for t in missed})
    shared = shared_build_tests(r, files)
    od = orderdep(r["repo"])
    dyn = {}
    pth = os.path.join(OUTD, safe(cid) + ".json")
    if os.path.exists(pth):
        dyn = json.load(open(pth))
    others = {t: set(A["tools"].get(t, {}).get("missed") or []) for t in TOOLS if t != "proviso"}
    sel = json.load(open(os.path.join(d, "A_selections.json"))).get("proviso") or []
    # (user, 2026-12-07) every tool's misses, and how many of them are shared-build tests
    tm = {t: A["tools"].get(t, {}).get("missed") for t in TOOLS}
    sb_all = shared_build_tests(r, sorted({m.split("::", 1)[0] for v in tm.values() for m in (v or [])}))
    per_tool = {LABEL[t]: (None if v is None else {"missed": len(v), "shared_build": sum(1 for m in v if m.split("[", 1)[0] in sb_all)})
                for t, v in tm.items()}
    # which tests' own records hold a changed function, and for sphinx the build directory they share with the misses
    fl = {(p, l) for p, l, q in funcs}
    hold = sorted(t for t, v in cov.items() if not t.startswith("__") and fl & {tuple(x) for x in (v.get("funcs") or [])})
    sel_set = set(sel)
    groups = []
    if r["repo"] == "sphinx-doc__sphinx":
        marks = marks_for(r["repo"], r["base_commit_tree"], list(missed) + hold)
        for g, n in collections.Counter(group_of(marks, t) for t in missed).most_common():
            hs = [t for t in hold if group_of(marks, t) == g]
            groups.append({"group": g, "missed": n, "holders_n": len(hs), "holders_selected": sum(1 for h in hs if h in sel_set),
                           "holders": hs[:8]})
    per = []
    for t in missed:
        (af, an), (bf, bn) = reruns(d, t)
        per.append({"test": t, "message": (dyn.get("messages") or {}).get(t),
                    "after_patch_alone": ("passes alone; fails with the rest of its file" if t in (dyn.get("failed_with_their_files") or [])
                                          else "passes alone and with its file" if t in (dyn.get("passed_when_run_alone") or [])
                                          else "fails alone" if dyn else "not run"),
                    "link": link(cov, t, funcs, fixtures),
                    "shared_build": t.split("[", 1)[0] in shared,
                    "selected_same_function": sorted(s for s in sel if s.split("[", 1)[0] == t.split("[", 1)[0]),
                    "also_missed_by": [LABEL[k] for k, v in others.items() if t in v],
                    "alone_at_base": od.get((cid, t), "not checked yet"),
                    "reruns_after_patch_failed": f"{af} of {an}", "reruns_at_base_failed": f"{bf} of {bn}"})
    return {"case": cid, "repo": r["repo"], "instance": r["instance"], "submission": r["submission"],
            "counted": bool((r.get("inclusion") or {}).get("included")), "broken": len(A.get("failing") or []),
            "missed": len(missed), "selected": A["tools"]["proviso"].get("selected"), "universe": r.get("universe"),
            "patch": agent, "changed_functions": [f"{p}:{l} {q}" for p, l, q in funcs], "module_level": module_level,
            "flaky_after_patch": A.get("flaky") or [], "flaky_at_base": A.get("flaky_at_base") or [],
            "other_tools": {LABEL[k]: {"missed_same": len(v & set(missed)), "missed_total": len(v)} for k, v in others.items()},
            "run": {k: dyn.get(k) for k in ("rc", "secs", "at", "base_tree")} if dyn else None,
            "per_tool": per_tool, "holders": {"n": len(hold), "selected": sum(1 for h in hold if h in sel_set),
                                              "examples": hold[:8]}, "groups": groups, "tests": per}


def write():
    import b1  # noqa: F401  (b3's imports, as in a run)
    res = [diagnose(r) for r in miss_cases()]
    out = os.path.join(B3.OUT, "miss_diagnosis_b3.json")
    json.dump(res, open(out, "w"), indent=1)
    L = ["# B3: cases where ValueRTS did not select every broken test", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/b3_missdiag.py` (read-only; the tool "
         "is not changed). Per case: the broken tests ValueRTS missed, their failure messages (the missed tests run once on "
         "the patched tree, plain pytest), what the patch changes, the missed tests' records in the instance's saved map, "
         "the other tools, and for each missed test its file alone at the base (orderdep.py run b3) and the 3 reruns after "
         "the patch and 3 at the base that confirmed it. Every test: `results/b3/miss_diagnosis_b3.json`.", "",
         ""]
    notes = os.path.join(B3.OUT, "MISS_DIAGNOSIS_B3.notes.md")   # the hand-written verdict, kept beside the report
    if os.path.exists(notes):
        L += open(notes).read().rstrip().splitlines() + ["", "## Cases", ""]
    L += ["| Case | Counted | Broken | ValueRTS missed | Same tests missed by: traditional / testmon / NameRTS / EkstaP / TDAD |",
         "|---|---|---|---|---|"]
    for x in res:
        o = x["other_tools"]
        L.append(f"| {x['case']} | {'yes' if x['counted'] else 'no'} | {x['broken']} | {x['missed']} | " +
                 " / ".join(f"{o[k]['missed_same']}" for k in ("traditional", "testmon", "NameRTS", "EkstaP", "TDAD")) + " |")
    TL = ("ValueRTS", "traditional", "testmon", "NameRTS", "EkstaP")
    L += ["", "### Broken tests each tool missed, and how many of them are shared-build tests", "",
          "Each cell: missed / of which shared-build (sphinx `@pytest.mark.test_params(shared_result=...)`), of the case's "
          "broken tests. \"-\": the tool did not run (its error is in the row).", "",
          "| Case | Broken | " + " | ".join(TL) + " |", "|---|---|" + "---|" * len(TL)]
    for x in res:
        pt = x["per_tool"]
        L.append(f"| {x['case']} | {x['broken']} | " + " | ".join(
            "-" if pt.get(k) is None else f"{pt[k]['missed']} / {pt[k]['shared_build']}" for k in TL) + " |")
    ex = exposure()
    if ex:
        L += ["", "### How exposed sphinx is: tests that build in a reused directory, per version", "",
              "Per sphinx version of B3 and B1b (one line per version; the instances' saved maps): *tests*, tests in the "
              "map; *app*, tests whose record links sphinx's `app` or `make_app` fixture (they build in "
              "`sphinx_test_tempdir/<testroot>`, which later tests of the session reuse with its `_build`); *shared*, "
              "tests marked `shared_result` (they also skip the build when the output directory has files). Ranges "
              "over the version's instances.", "",
              "| Kind | Version | Instances | Tests | App (share) | Shared build (share) |", "|---|---|---|---|---|---|"]
        for kind in ("B3", "B1b"):
            byv = collections.defaultdict(list)
            for e in ex:
                if e["kind"] == kind:
                    byv[e["version"]].append(e)
            for v in sorted(byv, key=lambda s: tuple(int(p) for p in s.split("."))):
                es = byv[v]

                def rng(vals, fmt="{}"):
                    lo, hi = min(vals), max(vals)
                    return fmt.format(lo) if lo == hi else fmt.format(lo) + "-" + fmt.format(hi)
                L.append(f"| {kind} | {v} | {len(es)} | {rng([e['tests'] for e in es])} | "
                         f"{rng([e['app'] for e in es])} ({rng([round(100 * e['app'] / e['tests']) for e in es], '{}%')}) | "
                         f"{rng([e['shared'] for e in es])} ({rng([round(100 * e['shared'] / e['tests']) for e in es], '{}%')}) |")
            al = [e for e in ex if e["kind"] == kind]
            if al:
                T = sum(e["tests"] for e in al)
                L.append(f"| {kind} | all | {len(al)} | {T} | {sum(e['app'] for e in al)} "
                         f"({round(100 * sum(e['app'] for e in al) / T)}%) | {sum(e['shared'] for e in al)} "
                         f"({round(100 * sum(e['shared'] for e in al) / T)}%) |")
        json.dump(ex, open(os.path.join(B3.OUT, "sphinx_exposure.json"), "w"), indent=1)
    for x in res:
        L += ["", f"## {x['case']}", "",
              f"- **Case.** {x['instance']}, submission `{x['submission']}`; {'counted' if x['counted'] else 'not counted (inclusion rule)'}. "
              f"{x['broken']} broken tests; ValueRTS selected {x['selected']} of {x['universe']} and missed {x['missed']}.",
              "- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): "
              + (", ".join(f"`{f}`" for f in x["changed_functions"]) or "no function")
              + ("; module level: " + ", ".join(f"`{p}` {w}" for p, w in x["module_level"]) if x["module_level"] else "") + ".",
              "", "```diff", x["patch"][:3000].rstrip(), "```", ""]
        tests = x["tests"]
        by_file = collections.Counter(t["test"].split("::", 1)[0] for t in tests)
        L.append("- **Missed tests by file:** " + ", ".join(f"`{f}` {n}" for f, n in by_file.most_common()) + ".")
        msgs = collections.Counter((t["message"] or "no message captured")[:160] for t in tests)
        L.append("- **Failure messages** (missed tests run once on the patched tree" +
                 (f", {x['run']['at']}" if x.get("run") else ": not run yet") + "):")
        L += [f"  - {n} x `{m}`" for m, n in msgs.most_common(8)]
        links = collections.Counter(t["link"][:200] for t in tests)
        L.append("- **The missed tests' records in the saved map:**")
        L += [f"  - {n} x {m}" for m, n in links.most_common(6)]
        sb = sum(1 for t in tests if t["shared_build"])
        sib = sum(1 for t in tests if t["selected_same_function"])
        L.append(f"- **Shared builds:** {sb} of {x['missed']} missed tests are sphinx shared-result tests "
                 f"(`shared_result`: the build runs once, in the first test that uses it). For {sib} of {x['missed']}, ValueRTS "
                 "selected another parametrisation of the same test function.")
        h = x["holders"]
        L.append(f"- **Tests whose own record holds a changed function:** {h['n']}, of which ValueRTS selected {h['selected']}"
                 + (" (e.g. " + ", ".join(f"`{t}`" for t in h["examples"][:4]) + ")" if h["examples"] else "") + ".")
        for g in x["groups"]:
            L.append(f"  - {g['missed']} missed tests build in `{g['group']}`; tests of that directory whose record holds the "
                     f"change: {g['holders_n']} (selected {g['holders_selected']})"
                     + (": " + ", ".join(f"`{t}`" for t in g["holders"][:3]) if g["holders"] else "") + ".")
        L.append("- **Other tools** (same missed tests / their own misses): " + "; ".join(
            f"{k} {v['missed_same']} / {v['missed_total']}" for k, v in x["other_tools"].items()) + ".")
        pa = collections.Counter(t["after_patch_alone"] for t in tests)
        L.append("- **The missed tests alone after the patch** (only the missed tests run): " +
                 ", ".join(f"{k} {v}" for k, v in pa.most_common()) + ".")
        alone = collections.Counter(t["alone_at_base"] for t in tests)
        L.append("- **File alone at the base:** " + ", ".join(f"{k} {v}" for k, v in alone.most_common()) +
                 " (\"fails alone\" = order-dependent).")
        ra = collections.Counter(t["reruns_after_patch_failed"] for t in tests)
        rb = collections.Counter(t["reruns_at_base_failed"] for t in tests)
        L.append("- **Reruns:** after the patch, failed " + ", ".join(f"{k}: {v} tests" for k, v in ra.most_common()) +
                 "; at the base, failed " + ", ".join(f"{k}: {v} tests" for k, v in rb.most_common()) +
                 f". Flaky after the patch (case-wide): {len(x['flaky_after_patch'])}; at the base: {len(x['flaky_at_base'])}.")
        if len(tests) <= 25:
            L += ["", "| Missed test | Failure | Record vs change | Also missed by | Alone at base | Reruns failed (patch / base) |",
                  "|---|---|---|---|---|---|"]
            for t in tests:
                L.append(f"| `{t['test']}` | {(t['message'] or '-')[:120]} | {t['link'][:120]} | "
                         f"{', '.join(t['also_missed_by']) or 'none'} | {t['alone_at_base']} | "
                         f"{t['reruns_after_patch_failed']} / {t['reruns_at_base_failed']} |")
    p = os.path.join(B3.OUT, "MISS_DIAGNOSIS_B3.md")
    open(p, "w").write("\n".join(L) + "\n")
    print(p, len(res), "cases")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "cases":
        print("\n".join(r["id"] for r in miss_cases()))
    elif a[0] == "run":
        run(a[1])
    elif a[0] == "trace":   # trace CASE PATTERN STACK_FUNCS(comma) TEST...
        trace(a[1], a[4:], a[2], [s for s in a[3].split(",") if s])
    elif a[0] == "write":
        write()
    else:
        sys.exit(__doc__)
