"""heldout_b1.py (2026-12-05): B1 on the six held-out projects (results/heldout/selection.json, frozen 2026-12-02), with
b1.py unchanged: this file registers the projects in b1.PROJECTS and gives them their fixed pairs, then runs b1.py's own
code (same rows, same tools, same protocol: 50 pairs, scenarios S and F, plain-run universe).

Per project (rules, not choices per project):
  pairs     selection.json's 50 (parent, commit) pairs, newest first, as fixed on 2026-12-02 (source "fixed"; b1.py's
            history walk is not used, so the pairs cannot differ from the frozen list)
  package   src/<package> when the repository has a src layout (then pythonpath ["src"]), else <package>
  targets   the project's own pytest testpaths (pyproject.toml, pytest.ini, setup.cfg, tox.ini, in pytest's order of
            precedence), else a top-level "tests" or "test" directory, else the package directory: the tests the project's own pytest
            run collects, as in the Step 4 pre-check (USABLE_PAIRS.md), which ran pytest from the repository root
  env       <PROVISO_WORK>/heldout/<p>/b1-venv: Python 3.12, built as the pre-check's environment (the project's test
            dependencies at the newest pair's commit, uv --exclude-newer 2026-12-01T00:00:00Z) plus the evaluation's
            pinned test tools (pytest-testmon 2.2.0, coverage 7.10.7, execnet 2.1.1, as every B1 venv) and TDAD's
            imports (neo4j, pydantic-settings, networkx: TDAD_DEPS); the project
            itself installed editable from b1-env-src (a checkout at the newest commit that never moves; the pair trees
            come first on PYTHONPATH). What the tools changed against the frozen pins is recorded in b1-env.json.

Network (2026-12-06, user): every held-out project but networkx runs its suite and every tool offline, in a network
namespace with loopback only, exactly as the selection probe's offline runs (heldout_select.py _run_suite:
`unshare -rn sh -c 'ip link set lo up && exec "$@"'`). Each was accepted on its offline suite (criterion C4;
its online and offline runs differ test by test only for urllib3 and fsspec: results/heldout/C4_RECHECK.md); boto3's
online suite takes 2,708 s against 556 s offline, with identical outcomes. Decided before any tool's result on boto3
existed.
(2026-12-06, user) From packaging on, the namespace also gives the loopback what the host gives it (NETNS2): the name
`localhost.` resolves as on the host (there through systemd-resolved, here through a hosts file bind-mounted in a mount
namespace: the host's /etc/hosts plus `localhost.` for 127.0.0.1 and ::1), and a route for 240.0.0.0/4 (reserved,
unroutable) to a dummy device drops packets there, so a connection to it times out as on the host instead of failing at
once (urllib3's tarpit tests connect to 240.0.0.0). Every other outside address has no route, as in NETNS, and fails at
once: a default route to the dummy device (first version, not used for any row) made every outside connection time out
as online, so botocore's credential lookup waited about 2 s per client (s3transfer's suite 29 s to 58 s of test time; boto3's
reached 17% in 1,877 s against 566 s for the whole suite in NETNS: NETNS2_VERIFY.md). The dummy device carries 192.0.2.1/32 (TEST-NET-1, documentation only), so that, as
on the host (whose eth0 has an IPv4 address), getaddrinfo with AI_ADDRCONFIG still returns IPv4 addresses such as
localhost's (aiohttp's resolver uses it; without the address fsspec's local-server tests could not resolve localhost:
NETNS2_VERIFY.md). Outside names still do not resolve and nothing leaves the machine. boto3 (its check
pair and its result run) keeps the first namespace (NETNS). The run and nochange modes first clone the project and fetch the pairs' commits online, then
start again inside the namespace (HELDOUT_NETNS=1); env and checks-write stay online. networkx's rows ran online
(before the rule) and stay. Every row run under the rule carries "network".

Harness (2026-12-06, user): from packaging on, the run and nochange modes run from the held-out lane's own worktree
HARNESS2 (~/devmap-v251-heldout: proviso-v2.5.1's src, identical; research/v2 as in ~/devmap-v251-6de5486 with the newer
b1.py and pipeline.py, which detect a tool run killed for memory). networkx and boto3 keep ~/devmap-v251-6de5486, whose
files B1 sqlalchemy and B1 xarray use and which are not changed while they run. This file copies itself there and
starts again from there; every row run that way carries "harness". Its outcomes plugin also writes the plain run's
skips apart (<outcomes>.skips; the outcomes are unchanged), and each row then carries "parent_skips": the tests the
plain run at the parent skipped, by phase. A skip at set-up leaves the test outside the universe; a pytest.skip() in the
test's body and an expected failure (xfail) are passed calls in the outcomes, so those tests are inside it.

Check mode (HELDOUT_CHECK=1): the networkx checks before the held-out runs (SELECTION.md: the no-change check and the
"every tool ran" check). Work under <PROVISO_WORK>/heldout/check, rows under results/heldout/check/b1, so the timed
run on the main slice later reuses nothing (no map, no tree) from the checks.

  python research/v2/heldout_b1.py env PROJECT                 build (or check) the project's b1-venv
  <b1-venv>/bin/python research/v2/heldout_b1.py PROJECT [N] [--workers W]    b1.py's run, rows in results/heldout/b1
  <b1-venv>/bin/python research/v2/heldout_b1.py nochange PROJECT             gaps_eval's no-change check (check mode)
  python research/v2/heldout_b1.py checks-write PROJECT        results/heldout/CHECKS_<PROJECT>.md
  python research/v2/heldout_b1.py gen PROJECT                 the files its build generates, per pair parent (GENERATED)
Run from the v2.5.1 worktree (~/devmap-v251-6de5486), as every B1 run on v2.5.1."""
from __future__ import annotations

import configparser
import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
HW = os.path.join(W, "heldout")
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
SELECTION = os.path.join(RES, "heldout", "selection.json")
CHECK = os.environ.get("HELDOUT_CHECK") == "1"
FIXED = "2026-12-01T00:00:00Z"
TOOLS = ["pytest-testmon==2.2.0", "coverage==7.10.7", "execnet==2.1.1"]
# TDAD's imports, as tdad_deps.sh and run_overnight.sh put them in every B1 venv (the shared 3.12 venv's versions);
# networkx itself keeps its own editable install (TDAD then imports the networkx under test's newest commit)
TDAD_DEPS = ["neo4j==6.4.1", "pydantic-settings==2.16.3", "networkx==3.5"]
SIX = ["run_all", "proviso", "traditional", "testmon", "namerts", "tdad"]
# (2026-12-06, user) projects whose suite and tools run online; every other held-out project runs offline
ONLINE = {"networkx"}
# (user, 2026-12-09) files a project's own build writes into its tree, which its import needs: untracked and ignored by
# git, so a plain checkout lacks them. urllib3: src/urllib3/_version.py (hatch-vcs's version-file; urllib3/__init__.py
# imports it), which the selection probe's editable install wrote and the B1 trees lacked (every check pair: exit 4,
# "No module named 'urllib3._version'"). An environment setting to make the project collect, for every tool: `gen`
# makes the file once per pair at its parent with the project's own build hook (`hatchling build -t wheel --hooks-only`
# in a scratch clone at the parent; build packages from pyproject's build-system, from uv's cache offline, at FIXED) and
# keeps it in <HW>/<p>/generated/<parent>/; every tree the pair makes at the parent (PL.make_tree: the plain run, the map,
# testmon, NameRTS, EkstaP, TDAD) gets that file byte for byte; b1.KEEP_ON_CLEAN keeps it through to_parent, and it is
# put back after scenario F's put_current (whose clean has no keep list), so both sides of the pair and every tool's
# runs have the identical file. No tracked file is edited. Each row carries
# generated_files (its hash, and the trees at the parent that hold it at the pair's end).
GENERATED = {"urllib3": {"files": ["src/urllib3/_version.py"],
                         "build": ["hatchling>=1.27.0,<2", "hatch-vcs>=0.4.0,<0.6.0", "setuptools-scm>=8,<11"],
                         "hook": ["hatchling", "build", "-t", "wheel", "--hooks-only"]}}


def _sha(f):
    import hashlib
    return hashlib.sha256(open(f, "rb").read()).hexdigest()


def gen(name):
    """(user, 2026-12-09) GENERATED's files for every pair parent of `name` (selection.json's pairs), from the
    project's own build hook at the parent; <HW>/<name>/generated/<parent>/<file> and generated/index.json. Stops if
    a pair changes a generated path (the file would then not be the same on both sides)."""
    import shutil
    g = GENERATED.get(name)
    if not g:
        sys.exit(f"heldout_b1 gen: {name} has no generated files")
    H = os.path.join(HW, name)
    V, T, repo = os.path.join(H, "vgen-venv"), os.path.join(H, "vgen-tree"), os.path.join(H, "repo")
    uv = os.environ.get("HELDOUT_UV") or shutil.which("uv") or os.path.expanduser("~/.local/bin/uv")
    vpy = os.path.join(V, "bin", "python")
    if not os.path.exists(vpy):
        subprocess.run([uv, "venv", "-q", "-p", "3.12", V], check=True)
    subprocess.run([uv, "pip", "install", "-q", "--offline", "--python", vpy, "--exclude-newer", FIXED, *g["build"]],
                   check=True)
    frz = subprocess.run([uv, "pip", "freeze", "--python", vpy], capture_output=True, text=True).stdout.split()
    if not os.path.isdir(os.path.join(T, ".git")):
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", repo, T], check=True)

    def git(*a):
        return subprocess.run(["git", "-C", T, *a], capture_output=True, text=True, check=True).stdout

    idx = {"made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "project": name, "files": g["files"],
           "hook": " ".join(g["hook"]), "build_packages": frz, "exclude_newer": FIXED, "parents": {}}
    for pr in _sel()[name]["pairs"]:
        par, c = pr["parent"], pr["commit"]
        touched = sorted(set(git("diff", "--name-only", "--no-renames", par, c).split()) & set(g["files"]))
        if touched:
            sys.exit(f"heldout_b1 gen: pair {c[:12]} changes {touched}: the file would differ between its two sides")
        git("checkout", "-q", "-f", par)
        git("clean", "-fdqx")
        r = subprocess.run([os.path.join(V, "bin", g["hook"][0]), *g["hook"][1:]], cwd=T, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"heldout_b1 gen: the build hook failed at {par[:12]}: {(r.stdout + r.stderr)[-500:]}")
        out = {}
        for f in g["files"]:
            src, dst = os.path.join(T, f), os.path.join(H, "generated", par, f)
            if not os.path.isfile(src):
                sys.exit(f"heldout_b1 gen: the build hook wrote no {f} at {par[:12]}")
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst + ".new", "wb").write(open(src, "rb").read())
            os.replace(dst + ".new", dst)
            out[f] = {"sha256": _sha(dst), "first_line_with_version": next(
                (l.strip() for l in open(dst) if l.startswith("__version__ =")), None)}
        idx["parents"][par] = {"commit": c, "rank": len(idx["parents"]), "files": out}
        print(par[:12], c[:12], {f: v["first_line_with_version"] for f, v in out.items()}, flush=True)
    p = os.path.join(H, "generated", "index.json")
    open(p + ".new", "w").write(json.dumps(idx, indent=1))
    os.replace(p + ".new", p)
    print(f"heldout_b1 gen: {name}: {len(idx['parents'])} parents, files {g['files']}, index {p}")
NETNS = ["unshare", "-rn", "sh", "-c", 'ip link set lo up && exec "$@"', "sh"]   # = heldout_select.py _run_suite
# (2026-12-06, user) from packaging on: the loopback as on the host (`localhost.` resolves; unroutable addresses time out)
NETNS_HOSTS = os.path.join(HW, "netns-hosts")
NETNS2 = ["unshare", "-rnm", "sh", "-c", 'ip link set lo up && ip link add nsdrop type dummy && ip addr add 192.0.2.1/32 dev nsdrop && '
          'ip link set nsdrop up && ip route add 240.0.0.0/4 dev nsdrop && mount --bind "$1" /etc/hosts && shift && '
          'exec "$@"', "sh", NETNS_HOSTS]
NETNS1_PROJECTS = {"boto3"}   # checked and run with NETNS before NETNS2 existed
# (2026-12-06, user) the held-out lane's own worktree from packaging on (the newer b1.py and pipeline.py)
HARNESS2 = os.environ.get("HELDOUT_HARNESS2") or os.path.expanduser("~/devmap-v251-heldout")
HARNESS1_PROJECTS = {"networkx", "boto3"}


def _harness(name):
    """Run from HARNESS2 for every project but networkx and boto3: copy this file there (when it differs) and start
    this same command again from there, with HARNESS2 as the working directory."""
    here2 = os.path.join(HARNESS2, "research", "v2")
    if name in HARNESS1_PROJECTS or os.path.realpath(HERE) == os.path.realpath(here2):
        return
    if not os.path.isfile(os.path.join(here2, "b1.py")):
        sys.exit(f"heldout_b1: the held-out harness {here2} is missing")
    me, tgt = os.path.abspath(__file__), os.path.join(here2, "heldout_b1.py")
    text = open(me).read()
    if not os.path.exists(tgt) or open(tgt).read() != text:
        open(tgt + ".new", "w").write(text)
        os.replace(tgt + ".new", tgt)
    print(f"heldout_b1: {name} runs from the held-out harness {HARNESS2}", flush=True)
    sys.stderr.flush()
    os.chdir(HARNESS2)
    os.execv(sys.executable, [sys.executable, tgt] + sys.argv[1:])


def netns(name):
    return NETNS if name in NETNS1_PROJECTS else NETNS2


def netns_hosts():
    """The hosts file NETNS2 mounts: the host's /etc/hosts plus `localhost.` (written when it differs)."""
    text = (open("/etc/hosts").read().rstrip("\n") + "\n\n# (2026-12-06) heldout_b1.py NETNS2: names the host resolves "
            "through systemd-resolved\n127.0.0.1\tlocalhost.\n::1\tlocalhost.\n")
    if not os.path.exists(NETNS_HOSTS) or open(NETNS_HOSTS).read() != text:
        open(NETNS_HOSTS + ".new", "w").write(text)
        os.replace(NETNS_HOSTS + ".new", NETNS_HOSTS)


def _sel():
    return {p["package"]: p for p in json.load(open(SELECTION))["projects"]}


def _testpaths(d):
    """pytest's own testpaths for the repository at d (first config file pytest would use), or None."""
    pp = os.path.join(d, "pyproject.toml")
    for name in ("pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg"):
        f = os.path.join(d, name)
        if not os.path.isfile(f):
            continue
        if name == "pyproject.toml":
            try:
                import tomllib
                opts = ((tomllib.load(open(pp, "rb")).get("tool") or {}).get("pytest") or {}).get("ini_options")
            except Exception:  # noqa: BLE001
                opts = None
            if opts is None:
                continue
            tp = opts.get("testpaths")
            return [tp] if isinstance(tp, str) else (list(tp) if tp else None)
        cp = configparser.ConfigParser(interpolation=None)
        try:
            cp.read(f)
        except configparser.Error:
            continue
        sec = "pytest" if name == "pytest.ini" else "tool:pytest" if name == "setup.cfg" else "pytest"
        if not cp.has_section(sec):
            continue
        tp = cp.get(sec, "testpaths", fallback="").split()
        return tp or None
    return None


def config(name, proj):
    """The project's b1.py entry (see the module docstring for the rules)."""
    d = os.path.join(HW, name, "b1-env-src")
    if not os.path.isdir(d):
        d = os.path.join(HW, name, "repo")
    src = os.path.isdir(os.path.join(d, "src", name))
    pkg = f"src/{name}" if src else name
    tp = _testpaths(d)
    top = [t for t in ("tests", "test") if os.path.isdir(os.path.join(d, t))]
    targets = tp or top[:1] or [pkg]
    return {"url": proj["repository"].rstrip("/") + ".git", "commit": None, "pkg": pkg, "targets": targets,
            "mutate": None, "test_dirs": "test" if targets == ["test"] else "tests", "pythonpath": ["src"] if src else [], "pytest_args": [],
            "before_test": "", "nr_repo": name, "pip": [], "source": "fixed", "pairs": proj["pairs"],
            "targets_rule": "testpaths" if tp else ("top-level test directory" if top else "package"),
            "testmon_extra": TESTMON_EXTRA.get(name, []) if _disables_legacypath(d) else []}


# (2026-12-05, user) testmon's own runs on packaging only (recording and selection): re-enable legacypath, and ignore
# the PytestAssertRewriteWarning that re-enabling it raises ("Module already imported so cannot be rewritten:
# _pytest.legacypath"), which packaging's filterwarnings = ["error"] would turn into a start-up error. (2026-12-05,
# user) Also -m "": packaging's addopts has -m "not property", and testmon deactivates its selection whenever -m is
# used; the later empty -m overrides it for testmon's runs, and testmon's selection is cut to the plain run's tests
# (b1.py), which leave the property tests out.
TESTMON_EXTRA = {"packaging": ["-p", "legacypath", "-W", "ignore::pytest.PytestAssertRewriteWarning", "-m", ""]}


def _disables_legacypath(d):
    """(2026-12-05, user) The project's own pytest options disable pytest's legacypath plugin (packaging:
    `-p no:legacypath` in pyproject.toml's addopts). testmon 2.2.0 reads config.rootdir, which that plugin provides, and
    stops at start-up without it; testmon's own runs (recording and selection) then get TESTMON_EXTRA.
    No other tool's run changes (per-tool adjustment, ENV_NOTES.md)."""
    for name in ("pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg"):
        f = os.path.join(d, name)
        if os.path.isfile(f) and "no:legacypath" in open(f, errors="replace").read():
            return True
    return False


def register():
    import b1
    import pipeline as PL
    if CHECK:
        PL.BASE_WORK = os.path.join(HW, "check")
        b1.OUT = os.environ.get("B1_OUT") or os.path.join(RES, "heldout", "check", "b1")
    else:
        b1.OUT = os.environ.get("B1_OUT") or os.path.join(RES, "heldout", "b1")
    for name, proj in _sel().items():
        b1.PROJECTS[name] = config(name, proj)
    orig = b1.candidates

    def candidates(limit):
        C = PL.CFG
        if C.get("source") != "fixed":
            return orig(limit)
        src = PL.src_repo()
        out = []
        # check mode: up to 5 pairs past the limit, so a check (N = ok check rows + 1) can run the next pair when earlier
        # check pairs already have rows
        for p in C["pairs"][:limit + (5 if CHECK else 0)]:
            parents = PL.git(src, "log", "-1", "--format=%P", p["commit"]).split()
            if not parents:   # not in the clone yet: fetch it by hash
                PL.git(src, "fetch", "-q", "origin", p["commit"])
                parents = PL.git(src, "log", "-1", "--format=%P", p["commit"]).split()
            names = PL.git(src, "diff", "--name-only", "--no-renames", p["parent"], p["commit"]).split()
            out.append((p["parent"], p["commit"], {"merge": len(parents) > 1, "files": len(names)}))
        return out

    b1.candidates = candidates
    note = os.environ.get("HELDOUT_TIMING_NOTE")
    if note:
        # (2026-12-05, user) held-out pairs run beside B1 sqlalchemy and xarray: every row carries a timing note
        # (timing_note_beside, as overlap_note.py writes for main-slice projects run at once), with the main-slice units
        # active at the pair's start and end
        orig_run = b1.run_pair

        def _active():
            return [u for u in ("b1", "b1x") if subprocess.run(["systemctl", "--user", "is-active", "-q", u]).returncode == 0]

        def run_pair(p, c, info, i):
            at_start = _active()
            r = orig_run(p, c, info, i)
            r["timing_note_beside"] = (f"{note}; main-slice units active at the pair's start: {', '.join(at_start) or 'none'}, "
                                       f"at its end: {', '.join(_active()) or 'none'} (b1 sqlalchemy, b1x xarray)")
            return r

        b1.run_pair = run_pair
    # (2026-12-05, user) every held-out row states how NameRTS's set-up ran: one process (NAMERTS_WORKERS=1, networkx
    # until its full rerun) or NameRTS's own isolation mode (boto3 on: `pytest -n <n> --dist=isolation`; n chosen by
    # the lane, results/heldout/NAMERTS_ISOLATION_SELFTEST.md). EkstaP is never isolated (NameRTS's evaluate_ekstazip:
    # use_isolation=False), whatever n is.
    nr_n = int(os.environ.get("NAMERTS_WORKERS", "2"))
    nr_mode = {"mode": "one process" if nr_n == 1 else "isolation", "pool": nr_n,
               "command": "xargs -a tests_to_run.txt pytest" + ("" if nr_n == 1 else f" -n {nr_n} --dist=isolation"),
               "why": os.environ.get("HELDOUT_NAMERTS_WHY") or
               ("as every stored NameRTS run (NAMERTS_WORKERS=1); to be redone in isolation with the full rerun"
                if nr_n == 1 else "NameRTS's own isolation mode (pool: min(n, test files))")}
    orig_run_nr = b1.run_pair

    ns = {"1": NETNS, "2": NETNS2}.get(os.environ.get("HELDOUT_NETNS", ""))
    net = ({"mode": "offline", "namespace": "NETNS2" if ns is NETNS2 else "NETNS",
            "command": " ".join(ns[:4]) + " '" + ns[4] + "'" + (f" sh {NETNS_HOSTS}" if ns is NETNS2 else ""),
            "why": "the project was accepted on its offline suite (criterion C4); user, 2026-12-06"
                   + ("; from packaging on the loopback as on the host (localhost. resolves, unroutable addresses time "
                      "out)" if ns is NETNS2 else "")} if ns else None)

    harness = {"worktree": os.path.dirname(os.path.dirname(HERE)),
               "memory_kill_detection": hasattr(PL, "oom_kills")}

    # (user, 2026-12-06) the lane's worker count per project, chosen from the project's first (check) pair's memory:
    # pair peak under 1.5 GB -> 3 workers, 1.5 to 2.5 GB -> 2, else 1; 4 recording processes per map (PROVISO_WORKERS =
    # 4 x workers, B1_PAIR_WORKERS = workers, as B1's normal set-up); MemoryMax 5 GB for the lane above 1 worker. Every
    # row states it, since pairs run at once share the lane's CPUs and memory (their times are not one pair's alone).
    pw = max(1, int(os.environ.get("B1_PAIR_WORKERS", "1")))
    lane_workers = {"workers": pw, "recording_processes_per_map": max(1, PL.WORKERS // pw),
                    "memory_max_mb": int(os.environ["HELDOUT_CAP_MB"]) if os.environ.get("HELDOUT_CAP_MB") else None,
                    "why": os.environ.get("HELDOUT_WORKERS_WHY") or None}

    def run_pair_nr(p, c, info, i):
        r = orig_run_nr(p, c, info, i)
        if isinstance(r, dict):
            r["namerts_mode"] = nr_mode
            r["lane_workers"] = lane_workers
            r["harness"] = harness
            sk = os.path.join(PL.WORK, "b1", c[:12], "base_outcomes.json.skips")
            if os.path.exists(sk):
                try:
                    got = json.load(open(sk))
                    r["parent_skips"] = {k: sum(v == k for v in got.values()) for k in ("setup", "call", "teardown", "xfail")}
                except ValueError:
                    pass
            if net:
                r["network"] = net
        return r

    b1.run_pair = run_pair_nr
    orig_args = PL._testmon_args

    def _testmon_args(tree):   # testmon's recording and selection runs only (pipeline.testmon, testmon_select)
        return orig_args(tree) + list(PL.CFG.get("testmon_extra") or [])

    PL._testmon_args = _testmon_args
    if CHECK and os.environ.get("HELDOUT_TESTMON_OUTCOMES") == "1":
        # (2026-12-05, user) verification of the testmon adjustment: testmon's recording run also writes every test's
        # outcome with b1's own outcomes plugin (as the plain run does) to <pair>/testmon_record_outcomes.json
        orig_tm, orig_env, rec = PL.testmon, PL.env, [None]

        def testmon(tree=None, db=None):
            rec[0] = os.path.join(os.path.dirname(db), "testmon_record_outcomes.json") if db else None
            try:
                return orig_tm(tree, db)
            finally:
                rec[0] = None

        def env(tree, extra=(), **kw):
            e = orig_env(tree, extra, **kw)
            if rec[0]:
                e["OUTCOMES_OUT"] = rec[0]
            return e

        def _testmon_args_rec(tree):
            return _testmon_args(tree) + (["-p", "outcomes"] if rec[0] else [])

        PL.testmon, PL.env, PL._testmon_args = testmon, env, _testmon_args_rec
    # (user, 2026-12-09) GENERATED: every tree made at a pair's parent gets the project's generated files of that parent
    # (made beforehand by `gen`; none is made here), kept through to_parent by b1.KEEP_ON_CLEAN (a path that does not
    # exist is a no-op for the other projects)
    for g in GENERATED.values():
        for f in g["files"]:
            if f not in b1.KEEP_ON_CLEAN:
                b1.KEEP_ON_CLEAN.append(f)
    def put_generated(d, commit):
        g = GENERATED.get(PL.REPO)
        if not g:
            return
        for f in g["files"]:
            src = os.path.join(HW, PL.REPO, "generated", commit, f)
            if not os.path.isfile(src):   # only a pair's parent has one: never a file of another commit
                raise RuntimeError(f"heldout_b1: no generated {f} for {commit[:12]} (heldout_b1.py gen {PL.REPO})")
            dst, data = os.path.join(d, f), open(src, "rb").read()
            if not (os.path.isfile(dst) and open(dst, "rb").read() == data):
                open(dst + ".new", "wb").write(data)
                os.replace(dst + ".new", dst)

    orig_make_tree = PL.make_tree

    def make_tree(tname, commit):
        d = orig_make_tree(tname, commit)
        if GENERATED.get(PL.REPO):
            put_generated(d, PL.git(d, "rev-parse", "HEAD").strip())
        return d

    PL.make_tree = make_tree
    # scenario F's put_current (nrbench) cleans with -x and no keep list: the parent's file is put back after it, so the
    # changed side keeps the parent's file
    orig_put_current = b1.NB.put_current

    def put_current(tree, parent, current):
        out = orig_put_current(tree, parent, current)
        put_generated(tree, parent)
        return out

    b1.NB.put_current = put_current
    orig_run_g = b1.run_pair

    def run_pair_g(p, c, info, i):
        r = orig_run_g(p, c, info, i)
        g = GENERATED.get(PL.REPO)
        if g and isinstance(r, dict):
            files = {}
            for f in g["files"]:
                src = os.path.join(HW, PL.REPO, "generated", p, f)
                sha = _sha(src) if os.path.isfile(src) else None
                same, differ = [], []
                for t in sorted(glob.glob(os.path.join(PL.WORK, "trees", "*"))):
                    try:
                        if PL.git(t, "rev-parse", "HEAD").strip() != p:
                            continue
                    except Exception:  # noqa: BLE001
                        continue
                    tf = os.path.join(t, f)
                    (same if sha and os.path.isfile(tf) and _sha(tf) == sha else differ).append(os.path.basename(t))
                files[f] = {"sha256": sha, "trees_at_parent_identical": same, "trees_at_parent_differing": differ}
            r["generated_files"] = {"files": files, "made": "once per pair at the parent by the project's own build "
                                    "hook (heldout_b1.py gen); the identical file on both sides and for every tool; "
                                    "untracked, no tracked file edited (user, 2026-12-09)"}
        return r

    b1.run_pair = run_pair_g
    b1.__file__ = os.path.abspath(__file__)   # b1.main_project starts its extra workers through this file
    return b1


# --------------------------------------------------------------------------------------------- env

def env(name):
    import heldout_select as H
    proj = _sel()[name]
    base = os.path.join(HW, name)
    venv, src = os.path.join(base, "b1-venv"), os.path.join(base, "b1-env-src")
    py = os.path.join(venv, "bin", "python")
    rec_path = os.path.join(base, "b1-env.json")
    rec = H.jload(rec_path) or {}
    tools = TOOLS + [d for d in TDAD_DEPS if not d.startswith(f"{name}==")]
    if rec.get("ok") and os.path.exists(py) and rec.get("tools") == tools:
        print(json.dumps({k: rec[k] for k in ("ok", "python", "pins_match", "changed_by_tools")}))
        return rec
    newest = proj["pairs"][0]["commit"]
    if not os.path.isdir(os.path.join(src, ".git")):
        H.sh(["git", "clone", "-q", "--shared", os.path.join(base, "repo"), src], check=True)
    H.sh(["git", "-C", src, "checkout", "-q", "-f", newest], check=True)
    import shutil
    shutil.rmtree(venv, ignore_errors=True)
    H.sh([H.UV, "venv", "-q", "-p", proj.get("python", "3.12"), venv], check=True)
    args, rule = H._test_deps(src)
    t = time.monotonic()
    rc, log = H.sh([H.UV, "pip", "install", "-q", "--python", py, "--exclude-newer", FIXED] + args, cwd=src, timeout=3600)
    _, before = H.sh([H.UV, "pip", "freeze", "--python", py])
    rc2, log2 = H.sh([H.UV, "pip", "install", "-q", "--python", py, "--exclude-newer", FIXED] + tools, cwd=src, timeout=1800)
    _, after = H.sh([H.UV, "pip", "freeze", "--python", py])
    pins = lambda s: sorted(l for l in s.splitlines() if "==" in l and not l.startswith("-e"))   # noqa: E731
    b, a, want = pins(before), pins(after), pins("\n".join(proj.get("pins", [])))
    _, ver = H.sh([py, "-c", "import sys; print(sys.version.split()[0])"])
    rec = {"project": name, "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "python": ver.strip(), "tools": tools,
           "newest": newest, "test_deps": rule, "install_rc": rc, "tools_rc": rc2, "secs": round(time.monotonic() - t, 1),
           "pins_match": b == want, "only_here": sorted(set(b) - set(want)), "only_in_selection": sorted(set(want) - set(b)),
           "changed_by_tools": sorted(set(b) - set(a)), "added_by_tools": sorted(set(a) - set(b)),
           "tail": (log + log2).strip().splitlines()[-3:], "ok": rc == 0 and rc2 == 0}
    H.jdump(rec, rec_path)
    print(json.dumps(rec, indent=1))
    if not rec["ok"]:
        sys.exit(f"{name}: b1-venv did not build")
    return rec


# --------------------------------------------------------------------------------------------- checks

def testmon_verify(name):
    """Each check pair with testmon_record_outcomes.json: does testmon's recording run give every test the plain run's
    outcome (base_outcomes.json)? -> <PROVISO_WORK>/heldout/check/<name>/testmon_verify.json"""
    out = []
    for d in sorted(__import__("glob").glob(os.path.join(HW, "check", name, "b1", "*", "testmon_record_outcomes.json"))):
        d = os.path.dirname(d)
        tm = json.load(open(os.path.join(d, "testmon_record_outcomes.json")))
        base = json.load(open(os.path.join(d, "base_outcomes.json")))
        ok = lambda v: bool(v[0] if isinstance(v, list) else v)   # noqa: E731
        diff = sorted(t for t in set(tm) & set(base) if ok(tm[t]) != ok(base[t]))
        out.append({"pair": os.path.basename(d), "plain_tests": len(base), "testmon_tests": len(tm),
                    "only_plain": sorted(set(base) - set(tm))[:20], "n_only_plain": len(set(base) - set(tm)),
                    "only_testmon": sorted(set(tm) - set(base))[:20], "n_only_testmon": len(set(tm) - set(base)),
                    "outcome_differs": diff[:50], "n_outcome_differs": len(diff),
                    "plain_failed": sum(not ok(v) for v in base.values()), "testmon_failed": sum(not ok(v) for v in tm.values()),
                    "same": not diff and set(tm) == set(base)})
    f = os.path.join(HW, "check", name, "testmon_verify.json")
    json.dump(out, open(f, "w"), indent=1)
    print(json.dumps(out, indent=1))
    return out


def checks_write(name):
    """results/heldout/CHECKS_<NAME>.md from the check-mode row(s) and the no-change record."""
    rows = []
    for f in sorted(__import__("glob").glob(os.path.join(RES, "heldout", "check", "b1", name, "rows.w*.jsonl"))):
        rows += [json.loads(l) for l in open(f) if l.strip()]
    nc_path = os.path.join(HW, "check", name, "gaps", "nochange-g6de5486.json")
    nc = json.load(open(nc_path)) if os.path.exists(nc_path) else None
    envrec = json.load(open(os.path.join(HW, name, "b1-env.json")))
    L = [f"# Held-out checks before the runs: {name}", "",
         f"Written {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} by `research/v2/heldout_b1.py checks-write {name}`. "
         "SELECTION.md (2026-12-02): before the first held-out project runs, the no-change check and the \"every tool "
         "ran\" check are run on it and reported. Both ran on the side lane (1 CPU, 2 GB, lowest priority, untimed), "
         "beside B1 sqlalchemy and xarray, with Proviso v2.5.1 (6de5486) from its worktree; work under "
         "`heldout/check`, so the timed run later reuses nothing from them. The tool is reported on, not changed.", "",
         "## Environment", "",
         f"- b1-venv: Python {envrec['python']}, test dependencies by the pre-check's rule ({envrec['test_deps']['rule']}) "
         f"at the newest pair's commit {envrec['newest'][:12]}, uv --exclude-newer {FIXED}; pins equal selection.json's: "
         f"{'yes' if envrec['pins_match'] else 'no'}"
         + ("" if envrec["pins_match"] else f" (only here: {', '.join(envrec['only_here'][:8]) or 'none'}; only in "
            f"selection.json: {', '.join(envrec['only_in_selection'][:8]) or 'none'})"),
         f"- pinned test tools and TDAD's imports added: {', '.join(envrec['added_by_tools']) or 'none new'}; frozen pins they changed: "
         f"{', '.join(envrec['changed_by_tools']) or 'none'}", ""]
    ok = [r for r in rows if r.get("status") == "ok"]
    L += ["## \"Every tool ran\" check (one B1 pair)", ""]
    if not rows:
        L += ["No row yet.", ""]
    for r in rows:
        L += [f"Pair rank {r.get('rank')}, {r['id'][:12]} (parent {r['parent'][:12]}): status **{r['status']}**"
              + (f": {r.get('why') or r.get('error')}" if r["status"] != "ok" else "")
              + f", {r.get('secs')} s on 1 CPU; universe {r.get('universe')} tests.", ""]
        if r["status"] != "ok":
            continue
        L += ["| Scenario | " + " | ".join(SIX) + " | other tools |", "|---|" + "---|" * (len(SIX) + 1)]
        for sc in ("S", "F"):
            tools = (r.get(sc) or {}).get("tools") or {}
            cell = lambda t: ("missing" if t not in tools else f"error: {str(tools[t]['error'])[:60]}"   # noqa: E731
                              if "error" in tools[t] else f"ran: {tools[t].get('selected')} selected, "
                              f"{len(tools[t].get('missed') or [])} missed")
            other = ", ".join(f"{t}: {'error' if 'error' in v else 'ran'}" for t, v in tools.items() if t not in SIX)
            L.append(f"| {sc} ({len((r.get(sc) or {}).get('failing') or [])} failing) | "
                     + " | ".join(cell(t) for t in SIX) + f" | {other or 'none'} |")
        ran = all(t in (r.get(sc) or {}).get("tools", {}) and "error" not in r[sc]["tools"][t]
                  for sc in ("S", "F") for t in SIX)
        L += ["", f"Every tool ran on both scenarios: **{'yes' if ran else 'no'}**.", ""]
    L += ["## No-change check (gaps_eval, at the pair's parent)", ""]
    if nc is None:
        L += ["Not run yet." if ok else "Not run: it needs an ok pair with a saved map.", ""]
    elif nc.get("error"):
        L += [f"Error: {nc['error']}", ""]
    else:
        a, b = nc.get("a") or {}, nc.get("b") or {}
        L += [f"(a) a comment appended to `{a.get('edited')}` (outside any function): ValueRTS v2.5.1 reports "
              f"**{a.get('values')}** import-time value(s) changed (expected 0), reason {a.get('reason')!r}, "
              f"{a.get('selected')} test(s) selected, {a.get('secs')} s"
              + (f"; values: {', '.join(a.get('keys') or [])[:400]}" if a.get("values") else "") + ".",
              f"(b) two import-time snapshots of the same code: {b.get('values')} values, **{b.get('differ')}** differ"
              + (f" ({', '.join(b.get('differ_keys') or [])[:300]})" if b.get("differ") else "")
              + f"; computed docstrings that differ: {len(b.get('docstrings_differ') or [])}." if "error" not in b
              else f"(b) {b['error']}", ""]
    out = os.path.join(RES, "heldout", f"CHECKS_{name.upper()}.md")
    open(out, "w").write("\n".join(L) + "\n")
    print("written", out)


def _offline(name, limit, b1=None):
    """(2026-12-06, user) for every project but networkx: clone the project and fetch the pairs' commits online
    (b1.candidates), then start this same command again inside a network namespace with loopback only."""
    if name in ONLINE or os.environ.get("HELDOUT_NETNS") in ("1", "2"):
        return
    b1 = b1 or register()
    b1.use(name)
    b1.candidates(limit)
    print(f"heldout_b1: {name} runs offline (network namespace, loopback only)", flush=True)
    sys.stderr.flush()
    ns = netns(name)
    if ns is NETNS2:
        netns_hosts()
    os.environ["HELDOUT_NETNS"] = "2" if ns is NETNS2 else "1"
    os.execvp(ns[0], ns + [sys.executable, os.path.abspath(__file__)] + sys.argv[1:])


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "env":
        return env(a[1])
    if a[0] == "checks-write":
        return checks_write(a[1])
    if a[0] == "gen":
        return gen(a[1])
    if a[0] == "testmon-verify":
        return testmon_verify(a[1])
    if a[0] == "config":
        for name, proj in _sel().items():
            c = config(name, proj)
            print(name, json.dumps({k: c[k] for k in ("pkg", "targets", "targets_rule", "pythonpath")}))
        return
    if a[0] == "nochange":
        if not CHECK:
            sys.exit("nochange runs in check mode (HELDOUT_CHECK=1)")
        _harness(a[1])
        _offline(a[1], 50)
        import v251_eval as V   # first: its import of rescore_v232 sets b1.OUT to results/b1, which register() resets
        register()
        return V.nochange(V.NEW, a[1])
    _harness(a[0])
    b1 = register()
    if "--worker" in a:
        k = a.index("--worker")
        b1.use(a[0])
        return b1.worker(int(a[k + 1]), int(a[k + 2]), int(a[k + 3]), int(a[k + 4]))
    if "--list" in a:
        b1.use(a[0])
        for p, c, info in b1.candidates(int(a[a.index("--list") + 1]) if len(a) > a.index("--list") + 1 else 50):
            print(p[:10], c[:10], json.dumps(info))
        return
    w, rest, it = 1, [], iter(a)
    for x in it:
        if x == "--workers":
            w = int(next(it))
        else:
            rest.append(x)
    _offline(rest[0], int(rest[1]) if len(rest) > 1 else 50, b1)
    b1.main_project(rest[0], int(rest[1]) if len(rest) > 1 else 50, w)


if __name__ == "__main__":
    main()
