"""heldout_select.py (user, 2026-12-01): choose the held-out projects by a fixed rule, from plain test suites only.

No tool is run on a candidate (no ValueRTS, testmon, NameRTS, EkstaP or TDAD), no map is recorded, and a candidate's
source is read only for the criteria below (language, build configuration, pytest configuration, test file names).
Fixed date: 2026-12-01T00:00:00Z; every commit, release and dependency is taken before it.

Criteria (all must hold)
  C1 Python is the main language (the most bytes among tracked source-code files); the tests run with pytest (pytest
     configured in pyproject/pytest.ini/setup.cfg/tox.ini, a conftest.py, or pytest in the noxfile or CI workflows).
  C2 Pure Python: every wheel of the latest release before the fixed date is `none-any`; else the build backend
     always compiles (meson-python, maturin, scikit-build-core, setuptools-rust, py-build-cmake) -> fail; else a wheel is
     built from the default branch at the fixed date with no build options: `none-any` passes, anything else fails.
  C3 At least 20 test files (pytest's default names, test_*.py and *_test.py, among tracked files); the plain suite at
     the newest qualifying commit (offline run) takes over 30 s here.
  C4 The tests need no network: at the newest qualifying commit the suite is run online and offline (a network
     namespace with loopback only); a test that passes online and fails offline with a network error fails C4.
  C5 Not excluded (exclusions(): every repository named in research/ by URL or instance id, B1, B1b, NameRTS's
     benchmark; pytest, pytest-dev projects and pytest plugins).
  C6 Python 3.12; the 50 most recent qualifying commits (first-parent history of the default branch before the fixed
     date; a commit with its first parent; changing at least one non-test .py file); at the newest and at the oldest
     of them the project installs, pytest collects, and at most 10% of the tests that ran fail (failed + errors over
     passed + failed + errors), offline. One environment per project (built at the newest commit, used at both ends).

Judgement calls stop the walk at that package (written to the report): no source repository in the package's PyPI
metadata; the package not at the root of its repository; a suite that does not finish within SUITE_LIMIT.

  heldout_select.py exclusions | toppypi | check NAME [--plan] | walk | write"""
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import tomllib
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
HW = os.path.join(W, "heldout")
OUTD = os.path.join(HERE, "results", "heldout")
FIXED = "2026-12-01T00:00:00Z"
TOP_BEFORE = "2026-11-01T00:00:00Z"
PLAN = ["networkx", "mypy", "astropy", "hypothesis", "black", "pandas"]
WANT = 6
N_COMMITS = 50
MIN_FILES, MIN_SECS, MAX_FAIL = 20, 30.0, 0.10
SUITE_LIMIT = int(os.environ.get("HELDOUT_SUITE_LIMIT", "3600"))
# HELDOUT_UV: another uv binary for one probe only (2026-12-02: aiobotocore requires uv >=0.8.4,<0.10)
UV = os.environ.get("HELDOUT_UV") or shutil.which("uv") or os.path.expanduser("~/.local/bin/uv")
UA = {"User-Agent": "heldout-select/1.0"}
COMPILE_BACKENDS = ("mesonpy", "maturin", "scikit_build_core", "setuptools_rust", "py_build_cmake")
NET_RE = re.compile(r"ConnectionError|ConnectError|NewConnectionError|MaxRetryError|URLError|gaierror|Name or service "
                    r"not known|Temporary failure in name resolution|Network is unreachable|getaddrinfo|"
                    r"No address associated with hostname|ConnectTimeout|nodename nor servname")


class Judgement(Exception):
    """A case the fixed rule does not settle: the walk stops at this package for the user's answer."""


def sh(cmd, cwd=None, timeout=None, env=None, check=False):
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         start_new_session=True)
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        raise
    if check and p.returncode:
        raise RuntimeError(f"{' '.join(cmd[:4])}... exit {p.returncode}: {out[-800:]}")
    return p.returncode, out


def http_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


def jdump(o, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(o, open(path + ".tmp", "w"), indent=1)
    os.replace(path + ".tmp", path)


def jload(path, default=None):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return default


def norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()


# ------------------------------------------------------------------------------------------------- C5: exclusions

GH = re.compile(r"(?<![\w.])github\.com[/:]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")   # not api.github.com
SWE = re.compile(r"\b([A-Za-z0-9][A-Za-z0-9_.-]*)__([A-Za-z0-9][A-Za-z0-9_.-]*?)-\d+\b")
# NameRTS's benchmark as the paper lists it (paper/main.tex, table of project sets); nrbench.py has the eight it runs
NAMERTS_PAPER = ["sympy/sympy", "scikit-learn/scikit-learn", "matplotlib/matplotlib", "dask/dask", "pydata/xarray",
                 "sphinx-doc/sphinx", "pylint-dev/pylint", "mwaskom/seaborn", "pvlib/pvlib-python", "delgan/loguru"]


def _repo_key(owner, repo):
    repo = re.sub(r"\.git$", "", repo).rstrip(".")
    return f"{owner}/{repo}".lower()


def exclusions():
    """{owner/repo: {"roles": [...], "where": [...]}} from research/ (every file), plus the fixed sets."""
    ex = {}

    def add(key, role, where):
        e = ex.setdefault(key, {"roles": [], "where": []})
        if role not in e["roles"]:
            e["roles"].append(role)
        if where not in e["where"] and len(e["where"]) < 4:
            e["where"].append(where)
    for path in sorted(glob.glob(os.path.join(ROOT, "research", "**", "*"), recursive=True)):
        if not os.path.isfile(path) or "__pycache__" in path or path.endswith((".pyc", ".png", ".pdf", ".gz", ".zip")):
            continue
        rel = os.path.relpath(path, ROOT)
        if rel.startswith(os.path.join("research", "v2", "results", "heldout")):
            continue   # this step's own output
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for o, r in set(GH.findall(text)):
            add(_repo_key(o, r), "repository URL in research/", rel)
        for o, r in set(SWE.findall(text)):
            if re.fullmatch(r"[a-z0-9_.-]+", o, re.I) and not o.isdigit():
                add(_repo_key(o, r), "instance id in research/", rel)
    for k in NAMERTS_PAPER:
        add(k, "NameRTS's benchmark (paper/main.tex)", "paper/main.tex")
    sys.path.insert(0, HERE)
    try:
        import nrbench
        for name, c in nrbench.PROJECTS.items():
            m = GH.search(c.get("url", ""))
            if m:
                add(_repo_key(*m.groups()), "NameRTS's benchmark (nrbench.py)", "research/v2/nrbench.py")
    except Exception as e:  # noqa: BLE001
        add("?", f"nrbench.py not read: {e!r}"[:80], "research/v2/nrbench.py")
    import b1
    for name in sorted(b1.PROJECTS):
        url = _b1_url(name)
        if url:
            add(url, "B1", f"research/v2/results/b1/{name}")
        else:
            add(f"?{name}", "B1 (repository not resolved)", f"research/v2/results/b1/{name}")
    for d in sorted(glob.glob(os.path.join(HERE, "results", "b1b-*"))):
        o, r = os.path.basename(d)[4:].split("__", 1)
        add(_repo_key(o, r), "B1b", os.path.relpath(d, ROOT))
    return ex


def _b1_url(name):
    """The repository of a B1 project, from b1.PROJECTS (its url)."""
    try:
        import b1
        m = GH.search((b1.PROJECTS.get(name) or {}).get("url") or "")
        return _repo_key(*m.groups()) if m else None
    except Exception:  # noqa: BLE001
        return None


def _pytest_rule(name, repo, classifiers):
    n = norm(name)
    if n == "pytest" or n.startswith("pytest-"):
        return f"pytest or a pytest plugin ({name})"
    if any(c.startswith("Framework :: Pytest") for c in classifiers):
        return "a pytest plugin (classifier Framework :: Pytest)"
    if repo and repo.split("/")[0] == "pytest-dev":
        return "a pytest-dev project"
    return None


# ------------------------------------------------------------------------------------------------- top PyPI

def toppypi():
    rels = http_json("https://api.github.com/repos/hugovk/top-pypi-packages/releases?per_page=100")
    before = [r for r in rels if r["published_at"] < TOP_BEFORE and not r.get("draft")]
    r = max(before, key=lambda r: r["published_at"])
    url = f"https://raw.githubusercontent.com/hugovk/top-pypi-packages/{r['tag_name']}/top-pypi-packages.min.json"
    data = http_json(url)
    out = {"tag": r["tag_name"], "published_at": r["published_at"], "release": r["html_url"], "url": url,
           "last_update": data.get("last_update"), "rows": [x["project"] for x in data["rows"]]}
    jdump(out, os.path.join(OUTD, "top-pypi-packages.json"))
    print(out["tag"], out["published_at"], url, len(out["rows"]))
    return out


# ------------------------------------------------------------------------------------------------- C1-C5

def _pypi(name):
    d = http_json(f"https://pypi.org/pypi/{name}/json")
    rels = []
    for v, files in d["releases"].items():
        ok = [f for f in files if not f.get("yanked") and f["upload_time_iso_8601"] < FIXED]
        if ok:
            rels.append((min(f["upload_time_iso_8601"] for f in ok), v, ok))
    rels.sort()
    return d["info"], rels[-1] if rels else None


def _repo_url(info):
    urls = info.get("project_urls") or {}
    pri = ["source", "source code", "sourcecode", "repository", "code", "github", "git", "homepage", "home", "issues",
           "tracker", "bug tracker", "documentation", "changelog"]
    cands = sorted(urls.items(), key=lambda kv: pri.index(kv[0].lower()) if kv[0].lower() in pri else 99)
    cands += [("home_page", info.get("home_page") or "")]
    for _, u in cands:
        m = GH.search(u or "")
        if m:
            return _repo_key(*m.groups())
    m = GH.search(info.get("description") or "")
    return _repo_key(*m.groups()) if m else None


def _clone(name, repo):
    d = os.path.join(HW, name, "repo")
    if not os.path.isdir(os.path.join(d, ".git")):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        sh(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", f"https://github.com/{repo}.git", d],
           timeout=3600, check=True)
    rc, head = sh(["git", "-C", d, "symbolic-ref", "--short", "refs/remotes/origin/HEAD"])
    branch = head.strip() if rc == 0 else "origin/main"
    rc, c = sh(["git", "-C", d, "rev-list", "-1", f"--before={FIXED}", "--first-parent", branch], check=True)
    return d, branch, c.strip()


def _checkout(d, commit):
    sh(["git", "-C", d, "checkout", "-q", "-f", commit], timeout=1800, check=True)
    sh(["git", "-C", d, "clean", "-qfdx"], timeout=600)


def _files(d):
    _, out = sh(["git", "-C", d, "ls-files"], check=True)
    return [f for f in out.splitlines() if f]


LANG = {".py": "Python", ".pyi": "Python", ".pyx": "Cython", ".pxd": "Cython", ".c": "C", ".h": "C", ".cc": "C++",
        ".cpp": "C++", ".cxx": "C++", ".hpp": "C++", ".rs": "Rust", ".js": "JavaScript", ".mjs": "JavaScript",
        ".ts": "TypeScript", ".tsx": "TypeScript", ".jsx": "JavaScript", ".go": "Go", ".java": "Java", ".f": "Fortran",
        ".f90": "Fortran", ".sh": "Shell", ".rb": "Ruby", ".m": "Objective-C", ".swift": "Swift", ".kt": "Kotlin",
        ".cs": "C#", ".php": "PHP", ".lua": "Lua", ".r": "R", ".jl": "Julia"}


def _is_test_path(p):
    parts = p.split("/")
    b = parts[-1]
    return any(x in ("test", "tests", "testing") for x in parts[:-1]) or b.startswith("test_") or b.endswith("_test.py") \
        or b == "conftest.py"


def _project_name(d):
    for f in ("pyproject.toml", "setup.cfg", "setup.py"):
        p = os.path.join(d, f)
        if not os.path.isfile(p):
            continue
        txt = open(p, encoding="utf-8", errors="replace").read()
        if f == "pyproject.toml":
            try:
                n = (tomllib.loads(txt).get("project") or {}).get("name")
            except tomllib.TOMLDecodeError:
                n = None
            if n:
                return n
            continue
        m = re.search(r"^\s*name\s*=\s*['\"]?([A-Za-z0-9_.-]+)", txt, re.M) if f == "setup.cfg" else \
            re.search(r"\bname\s*=\s*['\"]([A-Za-z0-9_.-]+)['\"]", txt)
        if m:
            return m.group(1)
    return None


def _pyproject(d):
    try:
        return tomllib.loads(open(os.path.join(d, "pyproject.toml")).read())
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def _uses_pytest(d, files):
    pp = _pyproject(d)
    if "pytest" in ((pp.get("tool") or {})):
        return "pyproject [tool.pytest]"
    for f, pat in (("pytest.ini", r"\[pytest\]"), ("setup.cfg", r"\[tool:pytest\]"), ("tox.ini", r"\[pytest\]|\bpytest\b"),
                   ("noxfile.py", r"\bpytest\b")):
        p = os.path.join(d, f)
        if os.path.isfile(p) and re.search(pat, open(p, errors="replace").read()):
            return f
    if any(f.endswith("conftest.py") for f in files):
        return "conftest.py"
    for f in files:
        if f.startswith(".github/workflows/") and re.search(r"\bpytest\b", open(os.path.join(d, f), errors="replace").read()):
            return f
    return None


def _wheel_check(d):
    """C2 by building: a wheel from the tree, no build options; (pure, detail)."""
    out = os.path.join(os.path.dirname(d), "wheel")
    shutil.rmtree(out, ignore_errors=True)
    try:
        rc, log = sh([UV, "build", "--wheel", "--out-dir", out, "--python", "3.12", "--exclude-newer", FIXED, d],
                     timeout=1800)
    except subprocess.TimeoutExpired:
        return False, "the wheel build did not finish in 1800 s (compiling)"
    whl = glob.glob(os.path.join(out, "*.whl"))
    if rc or not whl:
        return False, f"the wheel build failed: {log.strip().splitlines()[-1][:160] if log.strip() else rc}"
    w = os.path.basename(whl[0])
    return w.endswith("-none-any.whl"), f"built {w}"


def check_meta(name, repo_hint=None):
    """The cheap checks in the criteria's order (user, 2026-12-02: C1..C8 before any judgement call; the only judgement
    call left is no GitHub repository, without which nothing can be read): C1, C2, C3 (file count), C5, C8. The first
    that fails is recorded. Returns a record."""
    rec = {"package": name, "checked": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    info, rel = _pypi(name)
    rec["release"] = rel[1] if rel else None
    classifiers = info.get("classifiers") or []
    repo = repo_hint or _repo_url(info)
    rec["repository"] = repo and f"https://github.com/{repo}"
    if not repo:   # C0 (user, 2026-12-02): without a source repository no criterion can be checked
        return {**rec, "pass": False, "failed": "C0", "reason": "no GitHub source repository in the package's PyPI metadata"}
    # C2 from the release's wheels (no clone needed)
    wheels = [f["filename"] for f in (rel[2] if rel else []) if f["filename"].endswith(".whl")]
    rec["wheels"] = len(wheels)
    pure_wheels = bool(wheels) and all(w.endswith("-none-any.whl") for w in wheels)
    d, branch, head = _clone(name, repo)
    rec.update(branch=branch, head_at_fixed_date=head)
    _checkout(d, head)
    files = _files(d)
    rec["root_project"] = _project_name(d)
    # C1
    by = {}
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        if ext in LANG and os.path.isfile(os.path.join(d, f)):
            by[LANG[ext]] = by.get(LANG[ext], 0) + os.path.getsize(os.path.join(d, f))
    main = max(by, key=by.get) if by else None
    rec["languages"] = dict(sorted(by.items(), key=lambda kv: -kv[1])[:4])
    if main != "Python":
        return {**rec, "pass": False, "failed": "C1", "reason": f"main language {main} ({by.get(main)} bytes; Python {by.get('Python', 0)})"}
    pt = _uses_pytest(d, files)
    rec["pytest"] = pt
    if not pt:
        return {**rec, "pass": False, "failed": "C1", "reason": "no pytest configuration, conftest.py or pytest in nox/CI"}
    # C3 (count)
    tf = [f for f in files if re.search(r"(^|/)(test_[^/]*|[^/]*_test)\.py$", f)]
    rec["test_files"] = len(tf)
    if len(tf) < MIN_FILES:
        return {**rec, "pass": False, "failed": "C3", "reason": f"{len(tf)} test files (< {MIN_FILES})"}
    # C2
    if pure_wheels:
        rec["c2"] = f"every wheel of {rel[1]} is none-any ({len(wheels)})"
    else:
        bs = _pyproject(d).get("build-system") or {}
        backend = bs.get("build-backend") or ""
        reqs = " ".join(bs.get("requires") or [])
        if any(b in backend.replace("-", "_") for b in COMPILE_BACKENDS) or "setuptools-rust" in reqs or "setuptools_rust" in reqs:
            return {**rec, "pass": False, "failed": "C2", "reason": f"build backend {backend or reqs} compiles extensions"}
        pure, detail = _wheel_check(d)
        rec["c2"] = detail + (f" (release {rel[1]} has platform wheels)" if wheels else " (no wheel on PyPI)")
        if not pure:
            return {**rec, "pass": False, "failed": "C2", "reason": detail}
    # C5
    pr = _pytest_rule(name, repo, classifiers)
    if pr:
        return {**rec, "pass": False, "failed": "C5", "reason": pr}
    ex = jload(os.path.join(OUTD, "exclusions.json"), {})
    if repo in ex:
        return {**rec, "pass": False, "failed": "C5", "reason": f"excluded: {', '.join(ex[repo]['roles'])} ({ex[repo]['where'][0]})"}
    # C8 (user, 2026-12-02): the build configuration is at the repository's root (the source may be in a subfolder)
    root_cfg = [f for f in ("pyproject.toml", "setup.py", "setup.cfg") if os.path.isfile(os.path.join(d, f))]
    rec["root_build_config"] = root_cfg
    if not root_cfg:
        return {**rec, "pass": False, "failed": "C8", "reason": "no pyproject.toml, setup.py or setup.cfg at the repository's "
                                                               "root: the project is one directory of a larger repository"}
    return {**rec, "pass": True}


# ------------------------------------------------------------------------------------------------- C6, C3 time, C4

def commits(d, branch):
    _, out = sh(["git", "-C", d, "rev-list", "--first-parent", f"--before={FIXED}", branch], check=True)
    got = []
    for c in out.split():
        rc, p = sh(["git", "-C", d, "rev-parse", f"{c}^1"])
        if rc:
            break
        p = p.strip()
        _, names = sh(["git", "-C", d, "diff", "--name-only", p, c], check=True)
        src = [f for f in names.splitlines() if f.endswith(".py") and not _is_test_path(f)]
        if src:
            got.append({"commit": c, "parent": p, "src_py_changed": len(src)})
            if len(got) == N_COMMITS:
                break
    return got


def _test_deps(d):
    """uv pip install arguments for the project's test dependencies (fixed rule; see the report)."""
    pp = _pyproject(d)
    extras = set(((pp.get("project") or {}).get("optional-dependencies") or {}).keys())
    cfg = os.path.join(d, "setup.cfg")
    if os.path.isfile(cfg):
        import configparser
        cp = configparser.ConfigParser(interpolation=None)
        try:
            cp.read(cfg)
            if cp.has_section("options.extras_require"):
                extras |= set(cp.options("options.extras_require"))
        except configparser.Error:
            pass
    if os.path.isfile(os.path.join(d, "setup.py")):
        extras |= set(re.findall(r"['\"](tests?|testing)['\"]\s*:", open(os.path.join(d, "setup.py"), errors="replace").read()))
    groups = set((pp.get("dependency-groups") or {}).keys())
    reqs = sorted(f for f in glob.glob(os.path.join(d, "*.txt")) + glob.glob(os.path.join(d, "requirements", "*.txt"))
                  + glob.glob(os.path.join(d, "requirements", "*.in")) + glob.glob(os.path.join(d, "tests", "requirements*.txt"))
                  + glob.glob(os.path.join(d, "test-requirements*.txt"))
                  if "test" in os.path.basename(f).lower() and ("requirements" in f.lower() or "req" in os.path.basename(f).lower()))
    tx = sorted(e for e in extras if e.lower() in ("test", "tests", "testing"))
    tg = sorted(g for g in groups if g.lower() in ("test", "tests", "testing"))
    rule = "test extras/groups/requirements"
    if not (tx or tg or reqs):
        tx = sorted(e for e in extras if e.lower() == "dev")
        tg = sorted(g for g in groups if g.lower() == "dev")
        reqs = sorted(glob.glob(os.path.join(d, "requirements-dev*.txt")) + glob.glob(os.path.join(d, "requirements", "dev*.txt")))
        rule = "no test extra/group/requirements: dev extras/groups/requirements"
    # (2026-12-02, user) neither test nor dev files: the root requirements.txt, the one file the project keeps for its
    # development environment (httpx: its scripts/install, run by its CI, installs it; it pins trio, which its own
    # filterwarnings setting names). Of the candidates checked so far only httpx reaches this step.
    if not (tx or tg or reqs) and os.path.isfile(os.path.join(d, "requirements.txt")):
        reqs = [os.path.join(d, "requirements.txt")]
        rule = "no test or dev extra/group/requirements: the root requirements.txt"
    # (2026-12-02) a lock file next to its source file (requirements-dev-lock.txt beside requirements-dev.txt) is not
    # combined with it: the two can pin different versions (botocore: packaging 25.0 / 24.1); the source file is used
    reqs = [r for r in reqs if not (r.endswith("-lock.txt") and r[:-len("-lock.txt")] + ".txt" in reqs)]
    target = "." + (f"[{','.join(tx)}]" if tx else "")
    args = ["-e", target] + sum((["--group", g] for g in tg), []) + sum((["-r", os.path.relpath(r, d)] for r in reqs), []) + ["pytest"]
    return args, {"rule": rule, "extras": tx, "groups": tg, "requirements": [os.path.relpath(r, d) for r in reqs]}


def _run_suite(d, py, out_xml, offline):
    cmd = [py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:randomly", "--continue-on-collection-errors",
           f"--junitxml={out_xml}", "-o", "junit_family=xunit2"]
    if offline:
        cmd = ["unshare", "-rn", "sh", "-c", 'ip link set lo up && exec "$@"', "sh"] + cmd
    env = {**{k: v for k, v in os.environ.items() if not k.startswith(("PROVISO", "COVMAP", "PYTEST_ADDOPTS"))},
           "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": os.path.join(os.path.dirname(d), "tmp")}
    os.makedirs(env["TMPDIR"], exist_ok=True)
    if os.path.exists(out_xml):
        os.remove(out_xml)
    t = time.monotonic()   # (the WSL wall clock can step)
    try:
        rc, log = sh(cmd, cwd=d, timeout=SUITE_LIMIT, env=env)
    except subprocess.TimeoutExpired:
        return {"timeout": True, "secs": round(time.monotonic() - t, 1)}
    res = {"rc": rc, "secs": round(time.monotonic() - t, 1), "tail": log.strip().splitlines()[-3:] if log.strip() else []}
    res.update(_junit(out_xml))
    return res


def _junit(path):
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError):
        return {"junit": False}
    out = {"junit": True, "passed": 0, "failed": 0, "errors": 0, "skipped": 0, "fail_ids": {}, "pass_ids": []}
    for tc in root.iter("testcase"):
        nid = f"{tc.get('classname')}::{tc.get('name')}"
        kinds = {c.tag for c in tc}
        if "failure" in kinds or "error" in kinds:
            k = "failed" if "failure" in kinds else "errors"
            out[k] += 1
            el = tc.find("failure") if "failure" in kinds else tc.find("error")
            out["fail_ids"][nid] = ((el.get("message") or "") + "\n" + (el.text or ""))[-2000:]
        elif "skipped" in kinds:
            out["skipped"] += 1
        else:
            out["passed"] += 1
            out["pass_ids"].append(nid)
    ran = out["passed"] + out["failed"] + out["errors"]
    out["tests"] = ran + out["skipped"]
    out["fail_share"] = round((out["failed"] + out["errors"]) / ran, 4) if ran else None
    return out


def check_run(name, rec):
    """C6, C3 (time), C4 for a package whose cheap checks pass. Updates rec."""
    d = os.path.join(HW, name, "repo")
    branch = rec["branch"]
    cs = commits(d, branch)
    rec["commits"] = cs
    if len(cs) < N_COMMITS:
        return {**rec, "pass": False, "failed": "C6", "reason": f"{len(cs)} qualifying commits (< {N_COMMITS})"}
    newest, oldest = cs[0]["commit"], cs[-1]["commit"]
    venv = os.path.join(HW, name, "venv")
    shutil.rmtree(venv, ignore_errors=True)
    sh([UV, "venv", "-q", "-p", "3.12", venv], check=True)
    py = os.path.join(venv, "bin", "python")
    _checkout(d, newest)
    args, rule = _test_deps(d)
    rec["test_deps"] = rule
    rc, log = sh([UV, "pip", "install", "-q", "--python", py, "--exclude-newer", FIXED] + args, cwd=d, timeout=3600)
    if rc:
        return {**rec, "pass": False, "failed": "C6", "reason": f"does not install at the newest commit {newest[:10]}: "
                                                               f"{(log.strip().splitlines() or [''])[-1][:200]}"}
    _, freeze = sh([UV, "pip", "freeze", "--python", py])
    rec["pins"] = [l for l in freeze.splitlines() if l and not l.startswith("-e")]
    runs = {}
    for label, commit, offline in (("newest_online", newest, False), ("newest_offline", newest, True),
                                   ("oldest_offline", oldest, True)):
        if label == "oldest_offline":   # the same environment; the project itself reinstalled at the oldest commit
            _checkout(d, commit)
            rc, log = sh([UV, "pip", "install", "-q", "--python", py, "--no-deps", "--exclude-newer", FIXED, "-e", "."],
                         cwd=d, timeout=1800)
            if rc:
                rec["runs"] = _slim(runs)
                return {**rec, "pass": False, "failed": "C6", "reason": f"does not install at the oldest commit {oldest[:10]}: "
                                                                       f"{(log.strip().splitlines() or [''])[-1][:200]}"}
        r = _run_suite(d, py, os.path.join(HW, name, f"{label}.xml"), offline)
        runs[label] = r
        print(time.strftime("%H:%M:%S"), name, label, {k: r.get(k) for k in ("secs", "tests", "passed", "failed", "errors",
                                                                             "skipped", "fail_share", "timeout")}, flush=True)
        if r.get("timeout"):
            rec["runs"] = _slim(runs)
            if offline:   # (2026-12-02, user) C7: the plain suite finishes offline within the limit at both commits
                return {**rec, "pass": False, "failed": "C7",
                        "reason": f"the plain suite did not finish within {SUITE_LIMIT} s offline ({label}, {commit[:10]})"}
            raise Judgement(f"the plain suite did not finish within {SUITE_LIMIT} s ({label}, {commit[:10]})")
    rec["runs"] = _slim(runs)
    on, off, old = runs["newest_online"], runs["newest_offline"], runs["oldest_offline"]
    for lab, r in (("newest", off), ("oldest", old)):
        if not r.get("junit") or not r.get("tests"):
            return {**rec, "pass": False, "failed": "C6", "reason": f"pytest collected no tests at the {lab} commit "
                                                                   f"(exit {r.get('rc')}: {' | '.join(r.get('tail', []))[:200]})"}
    net = sorted(t for t, msg in off.get("fail_ids", {}).items() if t in set(on.get("pass_ids", [])) and NET_RE.search(msg))
    rec["c4_network_tests"] = net[:20]
    rec["c4_offline_only_failures"] = len(set(off.get("fail_ids", {})) & set(on.get("pass_ids", [])))
    rec["suite_secs"] = off["secs"]
    rec["tests"] = off["tests"]
    if off["secs"] <= MIN_SECS:
        return {**rec, "pass": False, "failed": "C3", "reason": f"the plain suite takes {off['secs']} s (<= {MIN_SECS:g} s)"}
    if net:
        return {**rec, "pass": False, "failed": "C4", "reason": f"{len(net)} test(s) pass online and fail offline with a network "
                                                               f"error, e.g. {net[0]}"}
    for lab, r in (("newest", off), ("oldest", old)):
        if r["fail_share"] is None or r["fail_share"] > MAX_FAIL:
            return {**rec, "pass": False, "failed": "C6", "reason": f"{100 * (r['fail_share'] or 1):.1f}% of tests fail at the "
                                                                   f"{lab} commit ({r['failed']} failed, {r['errors']} errors of "
                                                                   f"{r['passed'] + r['failed'] + r['errors']})"}
    return {**rec, "pass": True}


def _slim(runs):
    return {k: {kk: vv for kk, vv in v.items() if kk not in ("fail_ids", "pass_ids")} | {"failing_sample": sorted(v.get("fail_ids", {}))[:10]}
            for k, v in runs.items()}


# ------------------------------------------------------------------------------------------------- walk

LOCK = os.path.join(W, "overnight", "side.lock")


def _busy():
    """Another side job that goes first: the v2.5.1 validation lane (until it logs 'selections done'), the
    ValueRTS-only redo (tmux vo, or one of its units) or the B1b redo (tmux redorest)."""
    log = os.path.expanduser("~/proviso-logs/v251.log")
    if os.path.exists(log) and "selections done" not in open(log).read():
        return "the v2.5.1 validation"
    if subprocess.run(["tmux", "has-session", "-t", "vo"], capture_output=True).returncode == 0:
        return "the ValueRTS-only redo (tmux vo)"
    # (user, 2026-12-07) MISS_CAUSES runs at the lowest priority, behind the B1b redo: its whole tmux session, so it
    # cannot slip in between the redo's two runs
    if subprocess.run(["tmux", "has-session", "-t", "=redorest"], capture_output=True).returncode == 0:
        return "the B1b redo (tmux redorest)"
    if os.path.exists(os.path.join(W, "overnight", "abl251.pending")):   # (2026-12-01) lane251.sh: ablation goes first
        return "the v2.5.1 ablation"
    units = subprocess.run(["systemctl", "--user", "list-units", "--state=active", "--no-legend", "side-vo-*",
                            "side-v232w-*", "v251-*"], capture_output=True, text=True).stdout.strip()
    return units.split()[0] if units else None


class _turn:
    """The side lane's turn for one package: wait while a higher-priority side job runs, then hold the side lock."""

    def __init__(self, name):
        self.name = name

    def __enter__(self):
        import fcntl
        said = False
        while True:
            b = _busy()
            if not b:
                break
            if not said:
                print(time.strftime("%H:%M:%S"), f"waiting for {b} before {self.name}", flush=True)
                said = True
            time.sleep(300)
        try:
            sys.path.insert(0, HERE)
            import sidegate   # the memory guard's pause, as the other side lanes
            sidegate.gate(f"heldout {self.name}")
        except ImportError:
            pass
        os.makedirs(os.path.dirname(LOCK), exist_ok=True)
        self.fh = open(LOCK, "w")
        fcntl.flock(self.fh, fcntl.LOCK_EX)

    def __exit__(self, *a):
        self.fh.close()


def check(name, plan=False):
    path = os.path.join(HW, name, "result.json")
    got = jload(path)
    if got and "pass" in got:
        return got
    with _turn(name):
        return _check(name, path, plan)


def _check(name, path, plan):
    rec = {"package": name}
    try:
        rec = check_meta(name)
        if rec.get("pass"):
            rec = check_run(name, rec)
    except Judgement as e:
        rec = {**rec, "judgement": str(e)}
        rec.pop("pass", None)
    except Exception as e:  # noqa: BLE001
        rec = {**rec, "judgement": f"the check itself failed: {e!r}"[:400]}
        rec.pop("pass", None)
    rec["plan"] = plan
    jdump(rec, path)
    print(time.strftime("%H:%M:%S"), "RESULT", name, rec.get("pass"), rec.get("failed"), rec.get("reason") or rec.get("judgement"),
          flush=True)
    return rec


def walk():
    jdump(exclusions(), os.path.join(OUTD, "exclusions.json"))
    top = jload(os.path.join(OUTD, "top-pypi-packages.json")) or toppypi()
    state = {"plan": [], "walk": [], "stopped": None}
    for n in PLAN:
        state["plan"].append(check(n, plan=True))
    taken = [r["package"] for r in state["plan"] if r.get("pass")]
    pending = [r["package"] for r in state["plan"] if "judgement" in r]
    need = WANT - len(taken) - len(pending)   # the fewest replacements needed whatever the pending answers
    seen = {norm(n) for n in PLAN}
    for rank, n in enumerate(top["rows"], 1):
        if need <= 0:
            break
        if norm(n) in seen:
            state["walk"].append({"rank": rank, "package": n, "pass": None, "note": "a plan candidate (step 1)"})
            continue
        seen.add(norm(n))
        rec = check(n)
        rec["rank"] = rank
        state["walk"].append(rec)
        if "judgement" in rec:
            state["stopped"] = {"rank": rank, "package": n, "why": rec["judgement"]}
            break
        if rec.get("pass"):
            need -= 1
    if pending and not state["stopped"]:
        state["stopped"] = {"package": ", ".join(pending), "why": "step 1 candidates with a judgement call; the replacements "
                                                                 "taken are the fewest needed whatever the answer"}
    jdump(state, os.path.join(OUTD, "walk.json"))
    return state


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "exclusions":
        ex = exclusions()
        jdump(ex, os.path.join(OUTD, "exclusions.json"))
        print(len(ex), "repositories excluded")
    elif a[0] == "toppypi":
        toppypi()
    elif a[0] == "check":
        print(json.dumps(check(a[1], "--plan" in a), indent=1)[:3000])
    elif a[0] == "walk":
        walk()
    elif a[0] == "write":
        import heldout_write
        heldout_write.write()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
