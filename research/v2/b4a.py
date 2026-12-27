"""b4a.py (user, 2026-12-08): B4a, the agent session study. Read-only on B3's rows and work files; runs no tool and no
test, changes nothing in src/.

For every B3 case whose agent submission publishes its session (results/swe/sample.json x the public store's listing in
<PROVISO_WORK>/swe/trajs/inventory.json, the plan's 183): the session is downloaded once into <PROVISO_WORK>/swe/trajs/
files/ (outside the repository; shared with traj_feasibility.py), then parsed and classified by results/b4a/RULE.md,
which was committed before any session was parsed (97fa1cc). Committed: results/b4a/sessions.json (the list),
extract.jsonl (the derived data), SAMPLE_SHEET.csv (two readers), REPORT.md.

  python research/v2/b4a.py list      results/b4a/sessions.json from the store listing
  python research/v2/b4a.py fetch     download the sessions not yet here (a refused download is recorded, not retried
                                      another way)
  python research/v2/b4a.py extract   results/b4a/extract.jsonl
  python research/v2/b4a.py report    the join with B3's rows, SAMPLE_SHEET.csv and REPORT.md (rerun as sympy's B3 rows
                                      land)
  python research/v2/b4a.py all
Waits while overnight/main.window exists (a main-slice window or the quiet-machine window), between cases."""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import os
import random
import re
import shlex
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.parse

import swe_eval as SE
import traj_feasibility as TF

OUT = os.path.join(TF.RES, "b4a")
B3 = os.path.join(TF.RES, "b3")
PW = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
OV = os.path.join(PW, "overnight")
SEED = 20261208
N_SAMPLE = 30
# (user, 2026-12-08, RULE.md A5.5) the first sheet (seed 20261208) was read to fix the parser: a new blind sample of 30
# from the classified cases not in it, without READERS.md's three worked examples
SEED2 = 20261210
OLD_KEY = "SAMPLE_KEY_seed20261208.csv"
READERS_EXAMPLES = {"pydata__xarray-7400::test/20250227_sweagent-claude-3-7-20250219",
                    "pydata__xarray-6992::verified/20250807_mini-v1.7.0_gpt-oss-120b",
                    "pytest-dev__pytest-11178::test/20240728_sweagent_gpt4o"}
CLASSES = ["no test after the last edit", "tested, none of the broken tests", "ran a broken test and saw it fail",
           "ran a broken test, outcome not visible", "unclear"]
OLD_MAP = {"a": CLASSES[0], "b": CLASSES[1], "c": CLASSES[2], "d": "unclear or outcome not visible"}
TOOLS = ["run_all", "proviso", "traditional", "testmon", "namerts", "ekstap", "tdad"]


def wait_window():
    t = time.time()
    while os.path.exists(os.path.join(OV, "main.window")):
        time.sleep(60)
    if time.time() - t > 60:
        print(time.strftime("%H:%M:%S"), f"waited {round(time.time() - t)} s for overnight/main.window", flush=True)


# --------------------------------------------------------------------------------------------- 1 list and fetch

def local(key):
    return os.path.join(TF.CACHE, "files", key.replace("/", "__"))


def case_list():
    inv = TF.jload(os.path.join(TF.CACHE, "inventory.json"), {})
    smp = json.load(open(os.path.join(TF.SWE, "sample.json")))
    out = []
    for i in smp["instances"]:
        for k, c in enumerate(i.get("cases") or []):
            rec = inv.get(f"{c['split']}/{c['submission']}") or {}
            pc = (rec.get("per_case") or {}).get(i["instance"]) or {}
            if not pc.get("traj"):
                continue
            key, size = pc["traj"]
            out.append({"id": f"{i['instance']}::{c['split']}/{c['submission']}", "instance": i["instance"],
                        "repo": i["repo"], "version": i["version"], "case": k, "split": c["split"],
                        "agent": c["submission"], "store_key": key, "url": TF.BUCKET + urllib.parse.quote(key),
                        "bytes": size, "format": TF.traj_kind(key), "broken": c["broken"]})
    return out


def do_list():
    cs = case_list()
    old = {c["id"]: c for c in (TF.jload(os.path.join(OUT, "sessions.json"), {}) or {}).get("cases", [])}
    for c in cs:
        for k in ("sha256", "fetched", "fetch_error", "local_file"):
            if k in old.get(c["id"], {}):
                c[k] = old[c["id"]][k]
    doc = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "source": "results/swe/sample.json x the public swe-bench-submissions store's listing "
                     "(<PROVISO_WORK>/swe/trajs/inventory.json, read 2026-11-29 by traj_feasibility.py)",
           "kept_at": "<PROVISO_WORK>/swe/trajs/files/ (outside the repository; not committed)",
           "cases": cs}
    TF.jdump(doc, os.path.join(OUT, "sessions.json"))
    print(len(cs), "cases with a session;", collections.Counter(c["repo"] for c in cs))
    return doc


def do_fetch():
    doc = TF.jload(os.path.join(OUT, "sessions.json")) or do_list()
    for c in doc["cases"]:
        f = local(c["store_key"])
        c["local_file"] = os.path.relpath(f, PW)
        if not os.path.exists(f):
            wait_window()
            try:
                data = TF.http(c["url"])
            except urllib.error.HTTPError as e:
                c["fetch_error"] = f"HTTP {e.code} {e.reason} (refused; not retried another way)"
                print("REFUSED", c["id"], c["fetch_error"], flush=True)
                continue
            except Exception as e:  # noqa: BLE001
                c["fetch_error"] = f"{type(e).__name__}: {str(e)[:160]} (not retried another way)"
                print("FAILED", c["id"], c["fetch_error"], flush=True)
                continue
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f + ".part", "wb").write(data)
            os.replace(f + ".part", f)
            c["fetched"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            print(time.strftime("%H:%M:%S"), "fetched", c["id"], len(data), flush=True)
            time.sleep(0.2)
        c.pop("fetch_error", None)
        c["sha256"] = hashlib.sha256(open(f, "rb").read()).hexdigest()
        c["bytes_local"] = os.path.getsize(f)
    TF.jdump(doc, os.path.join(OUT, "sessions.json"))
    bad = [c for c in doc["cases"] if c.get("fetch_error")]
    print(len(doc["cases"]) - len(bad), "sessions here;", len(bad), "not fetched")
    return doc


# --------------------------------------------------------------------------------------------- 2 parse

TEST_FILE = re.compile(r"(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$|_test\.py$|(^|/)conftest\.py$")
RUNNER = [r"\b(?:py\.test|pytest)\b", r"\bpython[0-9.]*\s+-m\s+(?:pytest|unittest)\b", r"\btox\b", r"\bruntests(?:\.py)?\b",
          r"\bbin/test\b", r"\bpython[0-9.]*\s+-m\s+[\w.]+\.tests?\b", r"\bsympy\.test\(", r"\bdoctest\(",
          r"\bpython[0-9.]*\s+-m\s+doctest\b"]   # (A5.3) python -m doctest <file>: the doctests of the files it names
PYRUN = re.compile(r"^(?:\S+=\S+\s+)*(?:timeout\s+\d+\s+)?python[0-9.]*\s+((?:-[^-\s]\S*\s+)*)(\S+\.py)\b")
OPT_VAL = {"-k", "-m", "-p", "-c", "-o", "-W", "-n", "--rootdir", "--tb", "--deselect", "--ignore", "--maxfail",
           "--durations", "-r", "--junitxml", "--cov", "--log-level", "--timeout", "--override-ini", "--confcutdir",
           "--basetemp", "--import-mode", "-e"}
# (user, 2026-12-08, RULE.md A5.2) documentation and changelog files are not source files
DOC_FILE = re.compile(r"^docs?/|\.(?:rst|md)$|(?:^|/)(?:changes|changelog|history|news|authors|readme)(?:\.(?:rst|md|txt))?$",
                      re.I)
EDITOR_KINDS = ("create", "str_replace", "insert", "undo_edit", "edit")
FAIL_ANY = re.compile(r"^(FAILED|ERROR)\b|\b[1-9]\d* failed\b|\b[1-9]\d* errors?\b|^FAILED \(|FAILED \((failures|errors)=|"
                      r"tests finished:.*\b[1-9]\d* (failed|exceptions?)|ERROR collecting|^E\s{3}", re.M)
SUMMARY = re.compile(r"=+ .*(?:passed|failed|error).* =+|tests finished:.*|^Ran \d+ tests?.*|^(?:OK|FAILED \(.*\))$", re.M)


def not_a_log(t):
    """Why this file holds no command log the rule can read, or None."""
    if not isinstance(t, (dict, list)):
        return "not a JSON object"
    if isinstance(t, dict) and ("localization" in t or "repair" in t):
        return "a localize-and-repair pipeline record (no commands run by an agent)"
    if isinstance(t, dict) and any(k.startswith("attempt_") for k in t):
        return "a nested attempts format (epam) this parser does not read"
    if isinstance(t, dict) and isinstance(t.get("trajectory"), list) and t["trajectory"] and \
            not any("observation" in s for s in t["trajectory"]):
        return "high-level actions only, without their outputs"
    return None


def opendevin_steps(t):
    """OpenDevin CodeAct sessions: traj = [[action, observation], ...]; run -> its command, write/edit -> an editor
    call on args.path."""
    out = []
    for pair in t.get("traj") or []:
        if not isinstance(pair, list) or not pair:
            continue
        a, o = pair[0] or {}, (pair[1] if len(pair) > 1 else {}) or {}
        act, args = a.get("action"), a.get("args") or {}
        obs = o.get("content") or o.get("message") or ""
        if act == "run":
            cmd = args.get("command") or ""
        elif act == "run_ipython":
            cmd = "python - <<'IPY'\n" + (args.get("code") or "") + "\nIPY"
        elif act in ("write", "edit"):
            cmd = f"str_replace_editor {'create' if act == 'write' else 'str_replace'} {args.get('path')}"
        else:
            continue
        out.append({"cmd": cmd, "obs": obs if isinstance(obs, str) else json.dumps(obs), "state": {}, "t": a.get("timestamp")})
    return out, (t.get("info") or {})


def steps_t(t):
    """[{cmd, obs, state, t}] with a time where the session has one: SWE-agent's summed execution_time (s since the
    first action) or mini-swe-agent's message timestamps."""
    if isinstance(t, dict) and isinstance(t.get("traj"), list):
        return opendevin_steps(t)
    st, info = TF.steps_of(t)
    times = [None] * len(st)
    if isinstance(t, dict) and isinstance(t.get("trajectory"), list) and t["trajectory"]:
        acc = 0.0
        for k, s in enumerate(t["trajectory"][:len(st)]):
            if isinstance(s.get("execution_time"), (int, float)):
                acc += s["execution_time"]
                times[k] = f"+{round(acc)} s (summed execution_time)"
    else:
        msgs = t.get("messages") if isinstance(t, dict) else t
        if isinstance(msgs, list):
            ts = [m.get("timestamp") for m in msgs if m.get("role") == "assistant"]
            for k, v in enumerate(ts[:len(st)]):
                if v:
                    times[k] = str(v)
    return [{"cmd": c, "obs": o, "state": s, "t": times[k]} for k, (c, o, s) in enumerate(st)], info


class Repo:
    def __init__(self, repo, base):
        self.d = os.path.join(TF.WORK, "repos", repo)
        self.repo, self.base = repo, base
        r = subprocess.run(["git", "-C", self.d, "ls-tree", "-r", "--name-only", base], capture_output=True, text=True)
        self.files = set(r.stdout.split()) if r.returncode == 0 else None
        self.dirs = {os.path.dirname(f) for f in self.files or ()}
        self._fn = {}

    def exists(self, p):
        if self.files is None:
            return None
        p = p.rstrip("/")
        return p in self.files or p in self.dirs or any(d.startswith(p + "/") for d in self.dirs)

    def file_of(self, name):
        if name not in self._fn:
            self._fn[name] = TF.test_file_of(self.repo, self.base, name)
        return self._fn[name]


WRITE_PY = re.compile(r"open\([^)]*['\"][wa]\+?b?['\"]|\.write_text\(|\.write\(|\bshutil\.(?:copy|move)|\bos\.(?:replace|rename)\(|"
                      r"\b(?:edit_file_by_replace|insert_content_at_line|append_file|create_file|edit_file)\(")
TEMP_PY = re.compile(r"\btempfile\b|mkdtemp|NamedTemporaryFile|TemporaryDirectory|tmp_path|['\"]/tmp/")


def split_parts(cmd):
    """The shell parts of a command, split on && || ; and newlines outside quotes."""
    out, cur, q, i = [], [], None, 0
    while i < len(cmd):
        ch = cmd[i]
        if q:
            if ch == "\\" and q == '"' and i + 1 < len(cmd):
                cur.append(cmd[i:i + 2]); i += 2; continue
            if ch == q:
                q = None
            cur.append(ch); i += 1; continue
        if ch in "'\"":
            q = ch
        elif cmd.startswith(("&&", "||"), i):
            out.append("".join(cur)); cur = []; i += 2; continue
        elif ch in ";\n":
            out.append("".join(cur)); cur = []; i += 1; continue
        cur.append(ch); i += 1
    out.append("".join(cur))
    return [p for p in out if p.strip()]
LIT_PATH = re.compile(r"['\"]([\w./-]+\.(?:py|pyx|pyi|cfg|toml|ini|txt|rst|html|js|css|json|ya?ml))['\"]")
PY_HEREDOC = re.compile(r"python[0-9.]*\s+-\s*<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)\n\s*\1\b", re.S)
CAT_HEREDOC = re.compile(r"cat\s*(?:>\s*(\S+)\s*<<-?\s*['\"]?(\w+)['\"]?|<<-?\s*['\"]?(\w+)['\"]?\s*>\s*(\S+))[^\n]*\n(.*?)\n\s*(?:\2|\3)\b", re.S)
NOT_FILE = re.compile(r"^(/dev/|&|\$)")


def resolve(p, cwd, repo):
    """A path as the repository-relative path it names, given the agent's working directory (relative to the
    repository root, '' at the root)."""
    if not p:
        return None
    p = p.strip().strip("'\"")
    q = TF.rel(p)
    if q.startswith("/") or q in (".", ""):
        return q   # outside the repository (e.g. /tmp)
    if repo.exists(q) or p.startswith("/"):
        return os.path.normpath(q)
    for c in (cwd if isinstance(cwd, (list, tuple)) else [cwd]):
        if c:
            j = os.path.normpath(os.path.join(c, q))
            if repo.exists(j):
                return j
    return os.path.normpath(q)


def py_writes(text, cwd, repo, pfiles):
    """The repository files a Python script names when it writes files ([] if it names none it could write)."""
    if not WRITE_PY.search(text):
        return None
    out = []
    for x in LIT_PATH.findall(text):
        f = resolve(x, cwd, repo)
        if f and (f in pfiles or repo.exists(f)):
            out.append(f)
    if not out and TEMP_PY.search(text):
        return ["(temporary files)"]   # writes into a temporary directory: a known target, not a source file
    return sorted(set(out))


WRITE_VAR = re.compile(r"open\(\s*[A-Za-z_]\w*\s*,\s*(?:mode\s*=\s*)?['\"][wa]|\b[A-Za-z_]\w*\.write_text\(")
OUT_PATH = re.compile(r"(?<![\w.-])((?:\.{1,2}/|/)?(?:[\w.-]+/)+[\w.-]+\.\w+)")


def named_writes(text, obs, cwd, repo, pfiles, pkg):
    """(RULE.md A5.4, user 2026-12-08) the files a Python script that writes under a variable name has written, read
    from its own output: the paths it names (not on traceback lines) that are non-test source files in the submitted
    patch; [] if it names none."""
    if not WRITE_VAR.search(text or ""):
        return []
    out = set()
    for line in (obs or "").splitlines():
        if re.match(r'\s*File "', line):
            continue
        for x in OUT_PATH.findall(line):
            f = resolve(x, cwd, repo)
            if f and f in pfiles and is_source(f, repo, pfiles, pkg):
                out.add(f)
    return sorted(out)


def edits_in(cmd, state, cwd, repo, pfiles, scripts, obs="", pkg=None):
    """[(file or None, kind)] for one action (RULE.md, Extraction 1): editor calls, apply_patch/git apply/patch,
    Python that writes files (its literal repository paths), heredocs and redirections into files, sed -i, tee, mv/cp
    onto a file. Also records the scripts the agent writes (scripts[file] = text), so a later python run of one that
    writes files counts as an edit of the files it names."""
    f, kind = TF.edit_target(cmd, state)
    if kind in EDITOR_KINDS:
        return [(resolve(f, cwd, repo) if f else None, kind)]
    out = []
    for m in re.finditer(r"\*\*\* (?:Update|Add|Delete) File: (\S+)", cmd):
        out.append((resolve(m.group(1), cwd, repo), "apply_patch"))
    if re.search(r"\bgit\s+apply\b|\bpatch\s+-p", cmd):
        fs = re.findall(r"^\+\+\+ (?:b/)?(\S+)", cmd, re.M)
        out += [(resolve(x, cwd, repo), "patch") for x in fs] or [(None, "patch")]
    for m in PY_HEREDOC.finditer(cmd):
        w = py_writes(m.group(2), cwd, repo, pfiles)
        if w is not None:
            out += [(x, "python") for x in w] or [(x, "python (named in its output)") for x in
                                                  named_writes(m.group(2), obs, cwd, repo, pfiles, pkg)] or [(None, "python")]
    for m in re.finditer(r"python[0-9.]*\s+-c\s+(['\"])(.*?)\1", cmd, re.S):
        w = py_writes(m.group(2), cwd, repo, pfiles)
        if w is not None:
            out += [(x, "python") for x in w] or [(x, "python (named in its output)") for x in
                                                  named_writes(m.group(2), obs, cwd, repo, pfiles, pkg)] or [(None, "python")]
    for m in CAT_HEREDOC.finditer(cmd):
        tgt = resolve(m.group(1) or m.group(4), cwd, repo)
        scripts[tgt] = m.group(5)
        out.append((tgt, "shell"))
    understood = bool(out)
    flat = TF.HEREDOC.sub("<<HEREDOC", cmd.replace("\\\n", " "))
    for part in split_parts(flat):
        p = part.strip()
        m = PYRUN.match(p)
        if m and resolve(m.group(2), cwd, repo) in scripts:
            sc = scripts[resolve(m.group(2), cwd, repo)]
            w = py_writes(sc, cwd, repo, pfiles)
            understood = True
            if w is not None:
                out += [(x, "python script") for x in w] or [(x, "python script (named in its output)") for x in
                                                             named_writes(sc, obs, cwd, repo, pfiles, pkg)] or \
                    [(None, "python script")]
        toks = tokens(p)
        if not toks:
            continue
        if toks[0] in ("sed", "tee", "mv", "cp") or re.search(r"(?<![0-9&<>])>{1,2}", p):
            understood = True
        if toks[0] == "sed" and any(t.startswith("-i") or t == "--in-place" for t in toks):
            args, script_seen, skip = [], any(t in ("-e", "-f") for t in toks), False
            for t in toks[1:]:
                if skip:
                    skip = False
                    continue
                if t in ("-e", "-f"):
                    skip = True
                    continue
                if t.startswith("-"):
                    continue
                if t in (">", ">>", "|"):
                    break
                args.append(t)
            files = args if script_seen else args[1:]
            out += [(resolve(x, cwd, repo), "sed") for x in files if x != "\\"] or [(None, "sed")]
            continue
        if toks[0] == "tee":
            out += [(resolve(x, cwd, repo), "tee") for x in toks[1:] if not x.startswith("-")][:3]
        if toks[0] in ("mv", "cp") and len(toks) >= 3 and not toks[-1].startswith("-"):
            dst = resolve(toks[-1], cwd, repo)
            if dst and repo.files is not None and dst not in repo.files and (repo.exists(dst) or toks[-1].endswith("/")):
                dst = os.path.join(dst, os.path.basename(toks[-2]))   # moved into a directory
            if dst and (dst.endswith(".py") or repo.exists(dst)):
                out.append((dst, toks[0]))
        if toks[0] not in ("cat",):
            for x in re.findall(r"(?<![0-9&<>])>{1,2}\s*([^\s;&|<>]+)", p):
                if not NOT_FILE.search(x):
                    out.append((resolve(x, cwd, repo), "redirect"))
    if not out and kind == "shell" and not understood:
        out.append((None, "shell"))
    return [(f, k) for f, k in out if f != "(temporary files)"]


def new_cwd(cmd, cwd, state):
    wd = (state or {}).get("working_dir")
    if wd and isinstance(wd, str):
        q = TF.rel(wd.rstrip("/") + "/")
        return "" if q.startswith("/") else q.rstrip("/")
    for m in re.finditer(r"(?:^|&&|;|\n)\s*cd\s+(\S+)", cmd):
        d = m.group(1).strip("'\"")
        if d.startswith("/"):
            q = TF.rel(d.rstrip("/") + "/")
            cwd = "" if q.startswith("/") else q.rstrip("/")
        elif d == "..":
            cwd = os.path.dirname(cwd)
        elif d not in ("-", "~"):
            cwd = os.path.normpath(os.path.join(cwd, d)) if cwd else d
    return "" if cwd in (".",) else cwd


def in_pkg(f, pkg):
    return bool(pkg) and bool(f) and f.startswith(pkg.rstrip("/") + "/")


def is_source(f, repo, pfiles, pkg=None):
    """(RULE.md Extraction 1, addendum A5.1-A5.2, user 2026-12-08) a file that is not a test file, not documentation or
    a changelog, and that exists at the base commit or is in the submitted patch under the package's source directory
    (swe_eval.LAYOUT): files the agent created elsewhere, in the patch or not, are not source files."""
    if not f or TEST_FILE.search(f) or DOC_FILE.search(f):
        return False
    return bool(repo.exists(f)) or (f in pfiles and in_pkg(f, pkg))


def tokens(part):
    try:
        return shlex.split(part)
    except ValueError:
        return part.split()


def parse_test(part, repo, own, cwd=""):
    """parse_test0 with the targets read from the agent's working directory."""
    r = parse_test0(part, repo, own)
    if r is None or not cwd:
        return r
    if isinstance(r, tuple):
        return ("own", resolve(r[1], cwd, repo))
    fix = lambda t: (resolve(t.split("::", 1)[0], cwd, repo) + ("::" + t.split("::", 1)[1] if "::" in t else "")) \
        if ("/" in t or t.endswith(".py") or "::" in t) else t
    r["targets"] = [fix(t) for t in r["targets"]]
    r["own_targets"] = [fix(t) for t in r["own_targets"]]
    if not r["runner"].startswith("python (") and r["whole_suite"] and cwd:
        r["targets"], r["whole_suite"] = [cwd], False   # a runner with no target, started in a subdirectory
    return r


def parse_test0(part, repo, own):
    """A test command in one shell part: {cmd, runner, targets, own_targets, k, whole_suite, own_tests_only}; or
    ('own', script) for a python run of a file the agent created; or None."""
    p = part.strip()
    head = re.sub(r"^(?:\S+=\S+\s+|timeout\s+\d+\s+|xvfb-run\s+(?:-a\s+)?)*", "", p).split(" ", 1)[0]
    runs_runner = re.match(r"^(?:\S*/)?(?:py\.test|pytest|tox|runtests\.py|test|python[0-9.]*)$", head) is not None
    if runs_runner and head.endswith("test") and "/" in head and not head.endswith("bin/test"):
        runs_runner = head.endswith(("pytest", "py.test"))
    if not runs_runner or not any(re.search(rx, p) for rx in RUNNER):
        m = PYRUN.match(p)
        if not m:
            return None
        f = TF.rel(m.group(2))
        if TEST_FILE.search(f) and repo.exists(f) and f not in own:
            return {"cmd": p[:300], "runner": "python (a test file of the repository)", "targets": [f],
                    "own_targets": [], "k": None, "whole_suite": False, "own_tests_only": False}
        return ("own", f)
    toks = tokens(p)
    k = None
    targets = []
    # sympy.test("a", "b") / doctest("x")
    for m in re.finditer(r"(?:sympy\.test|doctest)\(([^)]*)\)", p):
        targets += [TF.rel(x) for x in re.findall(r"['\"]([^'\"]+)['\"]", m.group(1))]
    start = None
    for j, x in enumerate(toks):
        if re.search(r"(pytest|py\.test|unittest|doctest|tox|runtests(\.py)?|bin/test)$", x) or re.match(r"[\w.]+\.tests?(\.|$)", x):
            start = j + 1
            if re.match(r"[\w.]+\.tests?(\.|$)", x) and x not in ("pytest", "unittest"):
                targets.append(x.replace(".", "/").rstrip("/") + ("" if x.endswith("tests") else ".py"))
            break
    skip = False
    for j in range(start, len(toks)) if start is not None else ():
        x = toks[j]
        if skip:
            skip = False
            continue
        if x in ("&&", "||", "|", ";") or x.startswith((">", "2>", "|")):
            break
        if x == "-k":
            k = toks[j + 1] if j + 1 < len(toks) else None
            skip = True
            continue
        if x.startswith("-k") and len(x) > 2 and not x.startswith("--"):
            k = x[2:]
            continue
        if x in OPT_VAL:
            skip = True
            continue
        if x.startswith("-"):
            continue
        if re.match(r"^\w+=", x):
            continue
        targets.append(TF.rel(x) if ("/" in x or x.endswith(".py") or "::" in x) else x)
    if re.search(r"-m\s+unittest\s+((?:\w+\.)+\w+)", p):
        mm = re.search(r"-m\s+unittest\s+((?:\w+\.)+\w+)", p).group(1)
        targets = [t for t in targets if t != mm] + [mm.replace(".", "/") + ".py"]
    own_t = [t for t in targets if ("/" in t or t.endswith(".py") or "::" in t)
             and (t.split("::")[0] in own or repo.exists(t.split("::")[0]) is False)]
    doct = re.search(r"-m\s+doctest\b", p) is not None   # (A5.3) runs the doctests of the files it names, or nothing
    return {"cmd": p[:300], "runner": re.search("|".join(RUNNER), p).group(0), "targets": targets[:20],
            "own_targets": own_t[:10], "k": k, "whole_suite": not targets and not doct,
            "own_tests_only": bool(targets) and len(own_t) == len(targets)}


def kmatch(expr, hay):
    """pytest -k read as a boolean of name substrings (case-insensitive); None if it cannot be read that way."""
    if not expr:
        return True
    toks = re.findall(r"\(|\)|[^\s()]+", expr)
    py = []
    for t in toks:
        if t in ("(", ")", "and", "or", "not"):
            py.append(t)
        elif re.match(r"^[\w.\[\]-]+$", t):
            py.append(repr(t.lower()) + " in h")
        else:
            return None
    try:
        return bool(eval(" ".join(py), {"__builtins__": {}}, {"h": hay.lower()}))  # noqa: S307 - built from the parsed tokens above
    except Exception:  # noqa: BLE001
        return None


def broken_where(b, repo):
    """(file or list of files or None, the part after the file) of a broken test id."""
    if "::" in b:
        f, rest = b.split("::", 1)
        return f, rest
    return repo.file_of(b), b


def runs(tc, bfile, rest):
    """'certain', 'maybe' or None: whether this test command ran this broken test."""
    if tc["own_tests_only"]:
        return None
    fn = rest.split("::")[-1]
    hay = (bfile if isinstance(bfile, str) else "") + "::" + rest

    def klim(level):
        if not tc["k"]:
            return level
        m = kmatch(tc["k"], hay if isinstance(bfile, str) else rest)
        return None if m is False else ("maybe" if m is None else level)
    if tc["whole_suite"]:
        return klim("certain")
    files = bfile if isinstance(bfile, list) else ([bfile] if bfile else [])
    hit = None
    for t in tc["targets"]:
        if t in tc["own_targets"]:
            continue
        tf, _, tn = t.partition("::")
        for f in files:
            pathlike = "/" in tf or tf.endswith(".py")
            if pathlike and not (f == tf or f.startswith(tf.rstrip("/") + "/") or (tf.endswith(".py") and f.endswith("/" + tf))):
                continue
            if not pathlike and tf not in f:   # bin/test or sympy.test keyword: a substring of the test file's path
                continue
            if tn and not (rest == tn or rest.startswith(tn + "[") or rest.startswith(tn + "::") or fn == tn):
                continue
            lvl = "certain" if len(files) == 1 else "maybe"
            hit = "certain" if "certain" in (hit, lvl) else lvl
    return klim(hit) if hit else None


def status(obs, bfile, rest):
    """'failed', 'passed' or 'not visible' for one broken test in one command's output."""
    fn = rest.split("::")[-1].split("[")[0]
    for f in (bfile if isinstance(bfile, list) else [bfile]):
        if f and re.search(rf"ERROR collecting \S*{re.escape(f)}|ImportError while importing test module '\S*{re.escape(f)}", obs):
            return "failed"
    s = TF.status_in(obs, rest)
    if s == "failed":
        return "failed"
    lines = [l for l in obs.splitlines() if fn in l]
    if any(re.search(rf"_{{3,}} \S*[:.]?{re.escape(fn)}\b.*_{{3,}}|{re.escape(fn)}\S*\s+[FE]\s*$", l) for l in lines):
        return "failed"
    if s == "passed" or any(re.search(rf"{re.escape(fn)}\S*\s+(ok|PASSED)\b", l) for l in lines):
        return "passed"
    return "not visible"


NOTEST_SUB = ["ran nothing after it", "ran only code the agent wrote", "ran other commands, no project test"]
NAV = re.compile(r"^\s*(open|goto|scroll_up|scroll_down|search_file|search_dir|find_file|filemap|submit|exit_\w+|skip|"
                 r"str_replace_editor\s+view|view)\b")
SUBMIT = re.compile(r"COMPLETE_TASK_AND_SUBMIT|[A-Z_]*SWE_AGENT_FINAL_OUTPUT|^\s*submit\b|^\s*exit_\w+")
INLINE_PY = re.compile(r"\bpython[0-9.]*\s+(-c\s|-\s*<<)")


def action_kind(cmd, kind):
    """editor (an edit), nav (viewing/navigation tools), submit, empty or shell (A1)."""
    if kind in EDITOR_KINDS:
        return "editor"
    if not cmd.strip():
        return "empty"
    if SUBMIT.search(cmd):
        return "submit"
    if NAV.match(cmd):
        return "nav"
    return "shell"


def is_comment_or_blank(l):
    return not l.strip() or l.strip().startswith("#")


def trivial_edit(cmd, kind):
    """Addendum A2 (a): True if the edit changes 3 lines or fewer and only removes or comments out code (every line it
    adds is blank or a comment); False otherwise or when its size cannot be read."""
    import difflib
    old = new = None
    if kind == "edit":
        m = re.match(r"\s*edit\s+(\d+)(?::(\d+))?\s*\n(.*?)\n?end_of_edit", cmd, re.S)
        if not m:
            return False
        n_old = int(m.group(2) or m.group(1)) - int(m.group(1)) + 1
        body = [l for l in m.group(3).split("\n")] if m.group(3).strip() else []
        return 0 < n_old <= 3 and all(is_comment_or_blank(l) for l in body)
    if kind == "str_replace":
        try:
            toks = shlex.split(cmd)
            old, new = toks[toks.index("--old_str") + 1], toks[toks.index("--new_str") + 1]
        except (ValueError, IndexError):
            return False
    elif kind == "python":
        m = re.search(r"to_replace\s*=\s*r?(?:\"{3}|'{3})(.*?)(?:\"{3}|'{3})\s*,\s*new_content\s*=\s*r?(?:\"{3}|'{3})(.*?)(?:\"{3}|'{3})", cmd, re.S)
        if not m:
            return False
        old, new = m.group(1), m.group(2)
    elif kind == "sed":
        m = re.search(r"sed\s+-i\S*\s+['\"]?(\d+)(?:,(\d+))?d['\"]?\s", cmd + " ")
        if not m or re.search(r"sed\s+-i.*sed\s+-i", cmd, re.S):
            return False
        n = int(m.group(2) or m.group(1)) - int(m.group(1)) + 1
        return 0 < n <= 3
    elif kind in ("apply_patch", "patch"):
        rm = [l[1:] for l in cmd.split("\n") if l.startswith("-") and not l.startswith("---")]
        ad = [l[1:] for l in cmd.split("\n") if l.startswith("+") and not l.startswith("+++")]
        return 0 < len(rm) <= 3 and all(is_comment_or_blank(l) for l in ad)
    else:
        return False
    d = list(difflib.ndiff(old.split("\n"), new.split("\n")))
    rm = [l[2:] for l in d if l.startswith("- ")]
    ad = [l[2:] for l in d if l.startswith("+ ")]
    return 0 < len(rm) <= 3 and all(is_comment_or_blank(l) for l in ad)


def classify(E, info_k, unknown):
    """RULE.md's classes for a last edit at step E (first match wins)."""
    after = info_k[E + 1:] if E is not None else info_k
    tests = [t for a in after for t in a["test_commands"]]
    cert = {b for r in tests for b, v in r["broken"].items() if v["ran"] == "certain"}
    maybe = {b for r in tests for b, v in r["broken"].items() if v["ran"] == "maybe"} - cert
    outs = collections.defaultdict(list)
    for r in tests:
        for b, v in r["broken"].items():
            if b in cert:
                outs[b].append(v["output"])
    late_unknown = [u for u in unknown if E is None or u > E]
    unk_untested = [u for u in late_unknown if not any(r["step"] > u for r in tests)]
    passing_only = sorted(b for b in cert if outs[b] and all(o == "passed" for o in outs[b]))
    cause = None
    if E is None:
        cause = "no edit to a non-test source file located"
        cls, why = "unclear", ("no edit to a non-test source file could be located"
                               + (f" ({len(unknown)} shell command(s) write files whose target cannot be read)" if unknown else ""))
    elif unk_untested:
        cause = "a later write with an unreadable target, no test after it"
        cls, why = "unclear", f"step {unk_untested[0]}: a shell command after the last located edit may write a file whose target cannot be read, and no test command follows it"
    elif maybe and not cert:
        cause = "broken tests only may have run"
        cls, why = "unclear", f"{len(maybe)} broken test(s) only may have run (ambiguous file, unreadable -k or several files)"
    elif passing_only:
        cause = "a broken test is shown passing"
        cls, why = "unclear", f"a broken test is shown passing: {', '.join(passing_only)[:160]}"
    elif not tests:
        scr = sorted({s_ for a in after for s_ in a["own_scripts"]})
        cls, why = CLASSES[0], "no test command after the last edit" + (f" (own scripts run: {', '.join(scr)[:120]})" if scr else "")
    elif any(o == "failed" for b in cert for o in outs[b]):
        fb = sorted(b for b in cert if "failed" in outs[b])
        st_ = next(r["step"] for r in tests if any(r["broken"].get(b, {}).get("output") == "failed" for b in fb))
        cls, why = CLASSES[2], f"step {st_}: {len(fb)} broken test(s) shown failing: {', '.join(fb)[:160]}"
    elif cert:
        cls, why = CLASSES[3], f"{len(cert)} broken test(s) ran; no output shows them failing ({sum(o == 'not visible' for b in cert for o in outs[b])} output(s) not visible)"
    else:
        own_only = all(r["own_tests_only"] for r in tests)
        cls, why = CLASSES[1], (f"{len(tests)} test command(s) after the last edit, none ran a broken test"
                                + (" (only the agent's own test files)" if own_only else ""))
    return cls, why, cause, {"broken_certain": sorted(cert), "broken_maybe": sorted(maybe),
                             "passing_and_failing_conflict": bool(passing_only) and any("failed" in outs[b] for b in cert),
                             "not_visible_summary_no_failure": bool(cert) and cls == CLASSES[3] and all(
                                 re.search(r"\d+ passed", t["summary"] or "") and not re.search(r"failed|error", t["summary"] or "")
                                 for t in tests if any(b in cert for b in t["broken"]))}


def extract_one(c, insts):
    rec = {k: c[k] for k in ("id", "instance", "repo", "version", "agent", "split", "store_key")}
    rec["broken"] = c["broken"]
    try:
        t = json.load(open(local(c["store_key"])))
    except (OSError, ValueError) as e:
        rec.update(cls="unclear", reason=f"the session cannot be read: not JSON ({str(e)[:80]})", cause="the session cannot be read", unclear_group="session has no command log")
        return rec, []
    why = not_a_log(t)
    if why:
        rec.update(cls="unclear", reason=f"the session cannot be read: {why}", cause="the session cannot be read", unclear_group="session has no command log", steps=None)
        return rec, []
    st, info = steps_t(t)
    rec["format"] = ("OpenDevin CodeAct" if isinstance(t, dict) and isinstance(t.get("traj"), list) else
                     "SWE-agent .traj" if isinstance(t, dict) and t.get("trajectory") else "messages")
    persistent = rec["format"] == "OpenDevin CodeAct" or any((s["state"] or {}).get("working_dir") for s in st)
    if not st:
        rec.update(cls="unclear", reason="the session cannot be read: no steps in it", cause="the session cannot be read", unclear_group="session has no command log")
        return rec, []
    rec["exit_status"] = info.get("exit_status")
    rec["steps"] = len(st)
    pfiles = set(TF.patch_files(info.get("submission") or ""))
    rec["patch_files"] = sorted(pfiles)
    base = (insts.get(c["instance"]) or {}).get("base_commit")
    repo = Repo(c["repo"], base)
    rec["base_files_read"] = repo.files is not None
    pkg = (SE.LAYOUT.get(c["repo"]) or (None,))[0]   # (A5.1) the package's source directory
    own, edits, unknown, kinds, scripts, cwds = set(), [], [], {}, {}, []
    cwd = ""
    for k, s in enumerate(st):
        after_cd = new_cwd(s["cmd"], cwd, s["state"])
        cwds.append((cwd, after_cd))
        k0 = TF.edit_target(s["cmd"], s["state"])[1]
        es = edits_in(s["cmd"], s["state"], [cwd, after_cd], repo, pfiles, scripts, s["obs"], pkg)
        kinds[k] = k0 if k0 in EDITOR_KINDS else ("shell" if es else None)
        for f, kind in es:
            if f and not f.startswith("/") and repo.exists(f) is False and f not in pfiles:
                bn = [x for x in pfiles if os.path.basename(x) == os.path.basename(f) and not TEST_FILE.search(x)]
                if len(bn) == 1 and "/" not in f:   # a bare file name after a cd: the one patch file of that name
                    f = bn[0]
            if f and repo.exists(f) is False and not (f in pfiles and in_pkg(f, pkg)):
                own.add(f)   # (A5.1) created by the agent: outside the patch, or in it outside the package's source
            if f is None:
                unknown.append(k)
            elif is_source(f, repo, pfiles, pkg):
                edits.append((k, kind, f))
        cwd = after_cd if persistent else ""   # mini-swe-agent runs each action in a new shell: a cd does not last
    E = edits[-1][0] if edits else None
    rec["last_edit"] = {"step": E, "kind": edits[-1][1], "file": edits[-1][2], "time": st[E]["t"]} if edits else None
    rec["source_edits"] = len(edits)
    rec["own_files"] = sorted(own)[:20]
    bw = {b: broken_where(b, repo) for b in c["broken"]}
    rec["broken_files"] = {b: v[0] for b, v in bw.items()}
    # every step of the session, parsed once: test commands (with the broken tests they ran), runs of the agent's own
    # code, other shell commands, navigation/editor actions and the submission (addendum A1)
    info_k = []
    for k, s in enumerate(st):
        item = {"step": k, "cmd": s["cmd"][:300], "time": s["t"], "editor": kinds.get(k) in EDITOR_KINDS,
                "may_edit_unknown": k in unknown, "test_commands": [], "own_scripts": [], "act": action_kind(s["cmd"], kinds.get(k))}
        if kinds.get(k) not in EDITOR_KINDS:
            for part in split_parts(TF.HEREDOC.sub("<<HEREDOC", s["cmd"].replace("\\\n", " "))):
                r = parse_test(part, repo, own, cwds[k][1] if re.match(r"\s*cd\s", s["cmd"]) else cwds[k][0])
                if r is None:
                    continue
                if isinstance(r, tuple):
                    item["own_scripts"].append(r[1])
                    continue
                r["broken"] = {}
                for b, (bf, rest) in bw.items():
                    lvl = runs(r, bf, rest)
                    if lvl:
                        r["broken"][b] = {"ran": lvl, "output": status(s["obs"], bf, rest)}
                r["shows_failure"] = bool(FAIL_ANY.search(s["obs"])) or (
                    "Traceback (most recent call last)" in s["obs"] and "Error" in "\n".join(s["obs"].splitlines()[-5:]))
                r["truncated"] = bool(TF.TRUNC.search(s["obs"]))
                r["summary"] = (SUMMARY.findall(s["obs"]) or [""])[-1][:160]
                r["step"] = k
                item["test_commands"].append(r)
            if item["act"] == "shell" and not item["test_commands"] and (item["own_scripts"] or INLINE_PY.search(s["cmd"])):
                item["act"] = "own code"
            elif item["test_commands"]:
                item["act"] = "test"
            elif item["act"] == "shell" and kinds.get(k) == "shell" and k not in unknown and all(
                    re.match(r"\s*(cat\b|echo\b|printf\b|sed\s+-i|tee\b|mv\b|cp\b)", p_) for p_ in split_parts(
                        TF.HEREDOC.sub("<<HEREDOC", s["cmd"].replace("\\\n", " "))) if p_.strip()):
                item["act"] = "write"   # only writes a file (a scratch file or a test file): nothing is run
        info_k.append(item)
    cls, why, cause, extra = classify(E, info_k, unknown)
    after = info_k[E + 1:] if E is not None else info_k
    rec["after"] = after
    tests = [t for a in after for t in a["test_commands"]]
    rec["test_commands_after"] = len(tests)
    rec["any_failure_shown"] = any(r["shows_failure"] for r in tests)
    rec.update(cls=cls, reason=why, cause=cause, **extra)
    if cause in ("the session cannot be read", "no edit to a non-test source file located"):
        rec["unclear_group"] = "session has no command log" if cause == "the session cannot be read" else "no source edit located"
    # A1: what a case without a test after its last edit ran instead
    if cls == CLASSES[0]:
        acts = [a["act"] for a in after]
        rec["no_test_sub"] = (NOTEST_SUB[1] if "own code" in acts else NOTEST_SUB[2] if "shell" in acts else NOTEST_SUB[0])
        rec["no_test_other_cmds"] = sorted({(a["cmd"].strip().split() or ["?"])[0] for a in after if a["act"] == "shell"})[:12]
        rec["no_test_own_code_and_other"] = "own code" in acts and "shell" in acts
    # A2 (a): trailing edits of 3 changed lines or fewer that only remove or comment out code are ignored
    triv = [(k, trivial_edit(st[k]["cmd"], kd)) for k, kd, f in edits]
    Ea, skipped = E, []
    for k, tv in reversed(triv):
        if k != Ea:
            continue
        if tv:
            skipped.append(k)
            prev = [x for x, _, _ in edits if x < k]
            Ea = prev[-1] if prev else None
        else:
            break
    rec["sens_a"] = {"last_edit": Ea, "skipped_trivial_edits": skipped,
                     "cls": classify(Ea, info_k, unknown)[0] if Ea is not None else "unclear"}
    # A2 (b), (c): project tests (a test command that is not on the agent's own test files only)
    proj = [a["step"] for a in info_k if any(not t["own_tests_only"] for t in a["test_commands"])]
    first = edits[0][0] if edits else None
    rec["sens_b_no_project_test_after_first_edit"] = None if first is None else not any(k > first for k in proj)
    rec["sens_c_never_ran_project_test"] = not proj
    rec["main_project_test"] = None if E is None else not any(k > E for k in proj)
    return rec, st


def excerpt(rec, st, limit=12000, per=1500):
    """The session after the last edit for the readers: each step with its command (to 800 characters) and up to `per`
    characters of its output. When the steps do not fit in `limit` characters, the first steps (up to half of it) and
    the last steps (up to the other half) are kept, with every step between them that runs a test command, and each run
    of left-out steps is replaced by a marker. (User 2026-12-09, after the second blind reading: a test run after a
    flat cut at `limit` characters was hidden from the readers. The sheet changes, the rule does not.)"""
    E = (rec.get("last_edit") or {}).get("step")
    ks = range(E + 1, len(st)) if E is not None else range(max(0, len(st) - 12), len(st))
    T = {a["step"] for a in rec.get("after") or [] if a.get("test_commands")}
    if E is None:
        out = ["[no last edit located: the session's last 12 steps]"]
    else:
        out = [f"[last edit: step {E}, {rec['last_edit']['kind']} {rec['last_edit']['file']}]"]
    blocks = []
    for k in ks:
        o = st[k]["obs"] or ""
        blocks.append((k, f"--- step {k}" + (f" ({st[k]['t']})" if st[k]["t"] else "") + f"\n$ {st[k]['cmd'][:800]}\n"
                       + (o[:per] + (f"\n[... {len(o) - per} more characters]" if len(o) > per else ""))))
    keep = {k for k, _ in blocks}
    if len("\n".join([out[0]] + [b for _, b in blocks])) > limit:
        keep, n = set(), 0
        for k, b in blocks:                       # the first steps
            if n + len(b) + 1 > limit // 2:
                break
            keep.add(k)
            n += len(b) + 1
        n = 0
        for k, b in reversed(blocks):             # the last steps
            if k in keep or n + len(b) + 1 > limit // 2:
                break
            keep.add(k)
            n += len(b) + 1
        keep |= T                                 # every test command, wherever it is
    gap = []

    def flush():
        if gap:
            out.append(f"[... {len(gap)} step(s) left out here (step {gap[0]}" + (f" to {gap[-1]}" if len(gap) > 1 else "")
                       + "): none of them runs a test command; every step that does is shown ...]")
            gap.clear()
    for k, b in blocks:
        if k in keep:
            flush()
            out.append(b)
        else:
            gap.append(k)
    flush()
    return "\n".join(out)


def do_extract():
    doc = TF.jload(os.path.join(OUT, "sessions.json"))
    insts = {}
    for l in open(os.path.join(TF.SWE, "instances.jsonl")):
        r = json.loads(l)
        insts[r["instance_id"]] = r
    recs, ex = [], {}
    for c in doc["cases"]:
        if c.get("fetch_error") or not os.path.exists(local(c["store_key"])):
            recs.append({"id": c["id"], "repo": c["repo"], "agent": c["agent"], "cls": "unclear",
                         "reason": "the session was not downloaded: " + str(c.get("fetch_error"))})
            continue
        wait_window()
        rec, st = extract_one(c, insts)
        recs.append(rec)
        if st:
            ex[c["id"]] = excerpt(rec, st)
        else:
            raw = open(local(c["store_key"]), errors="replace").read(12000)
            ex[c["id"]] = "[the session file is not a log of commands the parser reads; its first 12,000 characters]\n" + raw
        print(time.strftime("%H:%M:%S"), c["id"][:70], "|", rec["cls"], flush=True)
    p = os.path.join(OUT, "extract.jsonl")
    with open(p + ".tmp", "w") as fh:
        for r in recs:
            fh.write(json.dumps(r) + "\n")
    os.replace(p + ".tmp", p)
    TF.jdump(ex, os.path.join(TF.CACHE, "b4a_excerpts.json"))   # outside the repository; the sheet takes its rows from it
    print(collections.Counter(r["cls"] for r in recs))
    return recs


# --------------------------------------------------------------------------------------------- 4 join, 5 sheet, report

def b3_rows():
    out = {}
    for f in ("rows.w0.jsonl", "rows.w1.jsonl"):
        p = os.path.join(B3, f)
        for l in open(p) if os.path.exists(p) else []:
            if l.strip():
                r = json.loads(l)
                out[r["id"]] = r
    return out


def agent_ids(rec, outcomes):
    """The repository test ids (with a duration in A_outcomes.json) the agent's test commands after the last edit
    ran; None when no command resolves to an id."""
    ids = [i for i in outcomes if "::" in i]
    got = set()
    for a in rec.get("after") or []:
        for tc in a["test_commands"]:
            if tc["own_tests_only"]:
                continue
            for i in ids:
                f, rest = i.split("::", 1)
                lvl = runs(tc, f, rest)
                if lvl == "certain":
                    got.add(i)
    return got


def join(recs):
    rows = b3_rows()
    out = {}
    for rec in recs:
        r = rows.get(rec["id"])
        if not r:
            continue
        j = {"status": r.get("status"), "reproduced": r.get("reproduced"), "b3_failing": len(((r.get("A") or {}).get("failing")) or [])}
        if r.get("status") == "ok" and r.get("A"):
            A = r["A"]
            j["flags"] = {t: {k: v.get(k) for k in ("all_broken_selected", "any_broken_selected", "none_broken_selected")}
                          for t, v in (r.get("b3") or {}).items()}
            j["tool_test_s"] = {t: v.get("test_s") for t, v in (A.get("tools") or {}).items() if isinstance(v, dict)}
            j["pct_time"] = {t: v.get("pct_time") for t, v in (r.get("b3") or {}).items() if isinstance(v, dict)}
            j["included"] = bool((r.get("inclusion") or {}).get("included"))
            sel = (A.get("selections") or {}).get("file")
            op = os.path.join(PW, os.path.dirname(sel), "A_outcomes.json") if sel else None
            try:
                oc = json.load(open(op))
            except (OSError, ValueError, TypeError):
                oc = None
            if oc is not None:
                j["suite_s"] = round(sum((v[1] or 0) for i, v in oc.items() if "::" in i), 3)
            if oc is not None and rec.get("after") is not None:
                ids = agent_ids(rec, oc)
                j["agent_tests"] = len(ids)
                j["agent_test_s"] = round(sum((oc[i][1] or 0) for i in ids), 3) if ids else 0.0
            j["outcomes_file"] = os.path.relpath(op, PW) if op else None
        out[rec["id"]] = j
    return out


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 2) if xs else None


def sheet(recs):
    """SAMPLE_SHEET.csv for the two readers, blind (no class, reason or why in the sample), rows shuffled; the rule's
    own label, its reason and why the case is in the sample go to SAMPLE_KEY.csv. (RULE.md A5.5, user 2026-12-08) The
    first sheet (every unclear case and 30 random others, seed 20261208) was read to fix the parser and is kept as
    SAMPLE_SHEET_seed20261208.csv / SAMPLE_KEY_seed20261208.csv; this sheet holds 30 classified cases drawn at random
    (seed SEED2) from those not in it, without READERS.md's worked examples. Returns (unclear cases not in the old sheet,
    cases drawn, cases in the old sheet)."""
    ex = TF.jload(os.path.join(TF.CACHE, "b4a_excerpts.json"), {})
    old = {x["case_id"] for x in csv.DictReader(open(os.path.join(OUT, OLD_KEY)))}   # missing: stop, never redraw blind
    unc_new = sorted(r["id"] for r in recs if r["cls"] == "unclear" and r["id"] not in old)
    rest = sorted((r for r in recs if r["cls"] != "unclear" and r["id"] not in old and r["id"] not in READERS_EXAMPLES),
                  key=lambda r: r["id"])
    pick = random.Random(SEED2).sample(rest, min(N_SAMPLE, len(rest)))
    rows_ = sorted(pick, key=lambda r: r["id"])
    random.Random(SEED2 + 1).shuffle(rows_)
    p, pk = os.path.join(OUT, "SAMPLE_SHEET.csv"), os.path.join(OUT, "SAMPLE_KEY.csv")
    with open(p + ".tmp", "w", newline="") as fh, open(pk + ".tmp", "w", newline="") as fk:
        w, wk = csv.writer(fh), csv.writer(fk)
        w.writerow(["sheet_row", "case_id", "repository", "agent", "broken_tests", "session_excerpt",
                    "label_reader_1", "label_reader_2"])
        wk.writerow(["sheet_row", "case_id", "label_rule", "rule_reason", "unclear_group", "why_in_sample"])
        for n, r in enumerate(rows_, 1):
            w.writerow([n, r["id"], r["repo"], r["agent"], "; ".join(r.get("broken") or [])[:600],
                        ex.get(r["id"], "(no session)"), "", ""])
            wk.writerow([n, r["id"], r["cls"], r["reason"], r.get("unclear_group") or "",
                         f"random (seed {SEED2}), not in the first sheet"])
    os.replace(p + ".tmp", p)
    os.replace(pk + ".tmp", pk)
    return unc_new, len(pick), len(old)


DISP = {"run_all": "run all", "proviso": "ValueRTS", "traditional": "traditional rule", "testmon": "testmon",
        "namerts": "NameRTS", "ekstap": "EkstaP", "tdad": "TDAD"}
J_ORDER = ["run_all", "proviso", "traditional", "testmon", "namerts", "ekstap", "tdad"]


def framework(a):
    for k, v in (("sweagent", "SWE-agent"), ("mini-v", "mini-swe-agent"), ("opendevin", "OpenDevin"),
                 ("RepoGraph", "RepoGraph"), ("Isoform", "Isoform"), ("emergent", "emergent"),
                 ("epam-ai-run", "epam-ai-run"), ("KGCompass", "KGCompass"), ("SAGE", "Salesforce SAGE")):
        if k in a:
            return v
    return a


def pc(n, d):
    return f"{n} ({100 * n / d:.0f}%)" if d else f"{n}"


def class_table(L, groups, recs, key_name):
    """Rows: groups of cases; columns: the four main classes, unclear, % no test of the classified."""
    short = ["no test", "tested none", "saw fail", "not visible"]
    L += [f"| {key_name} | Cases | " + " | ".join(short) + " | unclear | no test, % of classified |",
          "|---|---|" + "---|" * (len(short) + 2)]
    for g, rs in groups:
        c = collections.Counter(r["cls"] for r in rs)
        k = len(rs) - c["unclear"]
        L.append(f"| {g} | {len(rs)} | " + " | ".join(str(c[x]) for x in CLASSES[:4]) + f" | {c['unclear']} | "
                 + (f"{100 * c[CLASSES[0]] / k:.0f}%" if k else "-") + " |")
    L.append("")


# --------------------------------------------------------------------------------------------- A7 how sessions ended

ENDINGS = ["submitted by the agent", "ended on a cost or step limit", "other"]
LIMIT_RE = re.compile(r"exit_cost|exit_context|exit_step|cost_limit|step_limit|limitsexceeded", re.I)
GENV = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"}


def ending(r):
    """(A7.1) (kind, records no status)."""
    s = r.get("exit_status")
    if not s:
        return ENDINGS[2], True
    if LIMIT_RE.search(str(s)):
        return ENDINGS[1], False
    if str(s).strip().lower() == "submitted":
        return ENDINGS[0], False
    return ENDINGS[2], False


def limit_after_edit(r):
    """(A7.2) (strict, loose) for a session that ended on a limit."""
    if ending(r)[0] != ENDINGS[1] or not r.get("last_edit"):
        return False, False
    acts = [a["act"] for a in (r.get("after") or []) if a["act"] not in ("submit", "empty")]
    strict = not acts
    return strict, strict or acts[-1] in ("editor", "write")


def _base_text(repo_dir, base, path):
    ls_ = subprocess.run(["git", "-C", repo_dir, "ls-tree", base, "--", path], capture_output=True, env=GENV)
    if ls_.returncode:
        raise OSError(f"{(base or '')[:12]} not in the clone")
    if not ls_.stdout.strip():
        return None
    r = subprocess.run(["git", "-C", repo_dir, "cat-file", "-p", ls_.stdout.split()[2].decode()], capture_output=True,
                       env=GENV)
    if r.returncode:
        raise OSError(f"{path}: object not in the clone")
    return r.stdout.decode("utf-8", errors="surrogateescape")


def final_parse(rec, insts):
    """(A7.3) (True: every patched .py file parses / False: one does not / None: not known, why)."""
    import ast
    import tempfile
    import warnings
    p = os.path.join(TF.WORK, "patches", rec.get("split") or "", rec.get("agent") or "", rec.get("instance", "") + ".diff")
    if not os.path.exists(p):
        return None, "the submitted patch is not here"
    patch = open(p, encoding="utf-8", errors="surrogateescape").read()
    files = TF.patch_files(patch)
    base = (insts.get(rec.get("instance")) or {}).get("base_commit")
    repo_dir = os.path.join(TF.WORK, "repos", rec.get("repo") or "")
    try:
        texts = {f: _base_text(repo_dir, base, f) for f in files}
    except OSError as e:
        return None, f"base files not read: {str(e)[:80]}"
    with tempfile.TemporaryDirectory(prefix="b4a-final-") as d:
        for f, t in texts.items():
            if t is not None:
                os.makedirs(os.path.dirname(os.path.join(d, f)) or d, exist_ok=True)
                open(os.path.join(d, f), "w", encoding="utf-8", errors="surrogateescape").write(t)
        r = subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], cwd=d, capture_output=True,
                           input=(patch if patch.endswith("\n") else patch + "\n").encode("utf-8", errors="surrogateescape"),
                           env={**GENV, "GIT_CEILING_DIRECTORIES": os.path.dirname(d)})
        if r.returncode:
            return None, "the patch does not apply outside the repository"
        bad = []
        for f in files:
            q = os.path.join(d, f)
            if f.endswith(".py") and os.path.isfile(q):
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        ast.parse(open(q, encoding="utf-8", errors="surrogateescape").read(), filename=f)
                except (SyntaxError, ValueError) as e:
                    bad.append(f"{f}: {type(e).__name__} line {getattr(e, 'lineno', '?')}")
    return (not bad), "; ".join(bad)


def endings_section(recs, num, b3=None):
    """(A7) Endings per class and per framework; the no-test class's limit right after an edit; final states that fail
    to parse or import, by ending. Read-only (git objects of the read-only clones, B3's rows)."""
    insts = {}
    for l in open(os.path.join(TF.SWE, "instances.jsonl")):
        x = json.loads(l)
        insts[x["instance_id"]] = x
    b3 = b3_rows() if b3 is None else b3
    E_ = {r["id"]: ending(r) for r in recs}

    def head(key):
        return [f"| {key} | Cases | " + " | ".join(ENDINGS) + " | of which no status recorded |", "|---|---|---|---|---|---|"]

    def row(g, rs):
        c = collections.Counter(E_[r["id"]][0] for r in rs)
        ns = sum(1 for r in rs if E_[r["id"]][1])
        return f"| {g} | {len(rs)} | " + " | ".join(pc(c[e], len(rs)) for e in ENDINGS) + f" | {ns} |"
    L = [f"## {num}. How the sessions ended (addendum A7)", "",
         "From the session's own `exit_status`: a status that names a limit (`exit_cost`, `exit_context`, `exit_step`, "
         "`LimitsExceeded`, ...; `submitted (exit_cost)` included) is a limit; `submitted` alone is the agent's own "
         "submission; anything else, or no status, is other (RULE.md A7.1).", "",
         f"### {num}.1 Per class", ""] + head("Class")
    for k in CLASSES:
        rs = [r for r in recs if r.get("cls") == k]
        if rs:
            L.append(row(k, rs))
    L.append(row("**all**", recs))
    L += ["", f"### {num}.2 Per framework", ""] + head("Framework")
    byf = collections.defaultdict(list)
    for r in recs:
        byf[framework(r.get("agent") or "")].append(r)
    for f in sorted(byf, key=lambda f: (-len(byf[f]), f)):
        L.append(row(f, byf[f]))
    L.append(row("**all**", recs))
    nt = [r for r in recs if r.get("cls") == CLASSES[0]]
    lim = [r for r in nt if E_[r["id"]][0] == ENDINGS[1]]
    st = sum(limit_after_edit(r)[0] for r in nt)
    lo = sum(limit_after_edit(r)[1] for r in nt)
    L += ["", f"### {num}.3 \"No test after the last edit\": ended on a limit right after an edit", "",
          f"Of the {len(nt)} cases of the class, {pc(len(lim), len(nt))} ended on a limit. Right after an edit "
          f"(RULE.md A7.2): strict (nothing but the submission after the last source edit) {pc(st, len(nt))}; loose "
          f"(the last action before the submission is an edit of any file) {pc(lo, len(nt))}.", ""]
    rows_ = []
    for r in recs:
        ok, why = final_parse(r, insts) if r.get("instance") else (None, "no case record")
        b = b3.get(r["id"])
        imp = None if not b or b.get("status") != "ok" else (b.get("collect_failure") or "collects")
        rows_.append((r, ok, why, imp))
    L += [f"### {num}.4 Final state that fails to parse or to import, by how the session ended", "",
          "Parse: every `.py` file of the submitted patch, applied to the base commit's files in a temporary folder, "
          "read by Python 3.12's `ast` (nothing is run). Import: B3's patched run, where B3 has run the case "
          "(`collect_failure`: `session` = the whole suite fails to collect, the package does not import; `files` = "
          "some test files fail to collect) (RULE.md A7.3). Percentages over the cases in the row; the import columns "
          "over the cases B3 has run.", "",
          "| How the session ended | Cases | Fails to parse | Parse not known | B3 has run | Fails to import (session) | "
          "Test files fail to collect | Fails to parse or to import (session) |",
          "|---|---|---|---|---|---|---|---|"]
    for g in ENDINGS + ["**all**"]:
        rs = [x for x in rows_ if g == "**all**" or E_[x[0]["id"]][0] == g]
        ran = [x for x in rs if x[3] is not None]
        L.append(f"| {g} | {len(rs)} | {pc(sum(1 for x in rs if x[1] is False), len(rs))} | "
                 f"{sum(1 for x in rs if x[1] is None)} | {len(ran)} | "
                 f"{pc(sum(1 for x in ran if x[3] == 'session'), len(ran))} | "
                 f"{pc(sum(1 for x in ran if x[3] == 'files'), len(ran))} | "
                 f"{pc(sum(1 for x in rs if x[1] is False or x[3] == 'session'), len(rs))} |")
    bad = [x for x in rows_ if x[1] is False]
    unk = collections.Counter(x[2] for x in rows_ if x[1] is None)

    def outside(x):   # every unparsable file lies outside the package's source (A5.1's directory)
        pkg = (SE.LAYOUT.get(x[0].get("repo")) or (None,))[0]
        fs = [p_.split(":", 1)[0].strip() for p_ in x[2].split("; ") if p_]
        return bool(fs) and not any(in_pkg(f, pkg) for f in fs)
    L += ["", f"Of the {len(bad)} cases that fail to parse, {sum(1 for x in bad if outside(x))} fail only in files "
          "outside the package's source (files the agent created and left in its patch); A7.3 counts them as written.",
          "", "Cases whose final state does not parse: " + ("; ".join(
        f"`{x[0]['id']}` ({E_[x[0]['id']][0]}; {x[2][:120]})" for x in bad) or "none") + ".",
          "Parse not known: " + ("; ".join(f"{k} {n}" for k, n in unk.most_common()) or "none") + ".", ""]
    return L


def report(recs):
    J = join(recs)
    TF.jdump(J, os.path.join(TF.CACHE, "b4a_join.json"))
    unc_new, n_pick, n_old = sheet(recs)
    doc = TF.jload(os.path.join(OUT, "sessions.json"))
    old = {(a["instance"], a["submission"]): a for a in TF.jload(os.path.join(TF.CACHE, "analysis.json"), []) or []}
    cnt = collections.Counter(r["cls"] for r in recs)
    unc = [r for r in recs if r["cls"] == "unclear"]
    cl = [r for r in recs if r["cls"] != "unclear"]
    N = len(cl)
    ugrp = collections.Counter(r.get("unclear_group") or f"other: {r.get('cause') or r['reason'][:60]}" for r in unc)
    excl = (f"Percentages are over the {N} classified cases; the {len(unc)} unclear cases are left out ("
            + "; ".join(f"{k}: {v}" for k, v in ugrp.most_common()) + ").")
    L = ["# B4a: what the agents tested after their last edit", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/b4a.py` (user, 2026-12-08). Read-only: "
         "no tool and no test was run, nothing in src/ changed, B3's rows and work files were only read. Rule: "
         "[RULE.md](RULE.md), committed before any session was parsed (97fa1cc) and applied unchanged; its addendum "
         "(dated 2026-12-08, added after the first results at the user's request) defines sections 3.2 to 3.4 and how "
         "unclear cases are reported. Addendum A5 (f5f11ef, written after a blind reading of the first sample sheet and "
         "before this run) makes precise which files count as the last edit (base files, or patch files under the "
         "package's source; not documentation or changelogs), counts `python -m doctest` as a test command and reads "
         "Python writes named in their own output; the report before it is "
         "[REPORT_before_lastedit_fix.md](REPORT_before_lastedit_fix.md). Sessions: the public `swe-bench-submissions` store over HTTPS, downloaded once and "
         "kept outside the repository (`<PROVISO_WORK>/swe/trajs/files/`); the list is [sessions.json](sessions.json), "
         "the derived data [extract.jsonl](extract.jsonl).", ""]
    bad = [c for c in doc["cases"] if c.get("fetch_error")]
    L += ["## 1. Cases with a published session", "",
          f"{len(doc['cases'])} of B3's 449 cases (the plan's figure: 183). Downloaded: {len(doc['cases']) - len(bad)}"
          + (f"; not downloaded: {len(bad)} (" + "; ".join(f"{c['id']}: {c['fetch_error']}" for c in bad[:5]) + ")" if bad else "; none refused")
          + f", {sum(c.get('bytes_local') or 0 for c in doc['cases']) / 1e6:.0f} MB. "
          f"{len({c['agent'] for c in doc['cases']})} distinct agents (submissions) from "
          f"{len({framework(c['agent']) for c in doc['cases']})} agent frameworks, on "
          f"{len({c['repo'] for c in doc['cases']})} repositories.", ""]
    ok = [r for r in recs if r.get("steps") is not None]
    L += ["## 2. Extraction", "",
          f"- Sessions parsed: {len(ok)}; last edit to a non-test source file located in "
          f"{sum(1 for r in ok if r.get('last_edit'))}.",
          f"- Cases with a test command after the last edit: {sum(1 for r in ok if r.get('test_commands_after'))}; "
          f"test commands after the last edit in all: {sum(r.get('test_commands_after') or 0 for r in ok)}; of them on the "
          f"agent's own test files only: {sum(1 for r in ok for a in r['after'] for t in a['test_commands'] if t['own_tests_only'])}.",
          f"- Cases where an output after the last edit shows any failing test: {sum(1 for r in ok if r.get('any_failure_shown'))}.",
          f"- Cases that ran own scripts (not tests of the repository) after the last edit: "
          f"{sum(1 for r in ok if any(a['own_scripts'] for a in r['after']))}.",
          f"- Session end: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(str(r.get('exit_status')) for r in ok).most_common(6)) + ".", ""]
    L += ["## 3. Classes", "", excl, "",
          "| Class | Cases | % of classified | non-sympy | sympy |", "|---|---|---|---|---|"]
    for k in CLASSES[:4]:
        rs = [r for r in recs if r["cls"] == k]
        L.append(f"| {k} | {len(rs)} | {100 * len(rs) / N:.0f}% | {sum(r['repo'] != 'sympy__sympy' for r in rs)} | "
                 f"{sum(r['repo'] == 'sympy__sympy' for r in rs)} |")
    L += [f"| unclear (left out) | {len(unc)} | - | {sum(r['repo'] != 'sympy__sympy' for r in unc)} | "
          f"{sum(r['repo'] == 'sympy__sympy' for r in unc)} |", "",
          "Unclear, reported apart:", ""]
    for g in ("session has no command log", "no source edit located"):
        rs = [r for r in unc if r.get("unclear_group") == g]
        L.append(f"- **{g}**: {len(rs)}" + (" (" + ", ".join(f"{a} {n}" for a, n in collections.Counter(
            r["agent"] for r in rs).most_common()) + ")" if rs else "") + ".")
    oth = [r for r in unc if not r.get("unclear_group")]
    for c_, n in collections.Counter(r.get("cause") or r["reason"][:60] for r in oth).most_common():
        L.append(f"- other: {c_}: {n}.")
    L.append("")
    conf = [r for r in recs if r.get("passing_and_failing_conflict")]
    if conf:
        L += [f"Rule consequence: {len(conf)} case(s) where one broken test was shown failing and another only passing "
              "are unclear by the first-match order (" + ", ".join(r["id"] for r in conf) + ").", ""]
    nv = [r for r in recs if r["cls"] == CLASSES[3]]
    if nv:
        L += [f"Of the {len(nv)} cases 'ran a broken test, outcome not visible', {sum(1 for r in nv if r.get('not_visible_summary_no_failure'))} case(s) "
              "have outputs whose only summary reports passing tests and no failure (for example a cut output ending "
              "'N passed'); the rule keeps them in this class because no line names the broken test.", ""]
    # 3.1 subclasses
    nt = [r for r in recs if r["cls"] == CLASSES[0]]
    L += ["### 3.1 No test after the last edit, split (addendum A1)", "",
          "| What the agent ran after its last edit | Cases | % of the class | % of classified |", "|---|---|---|---|"]
    for s_ in (NOTEST_SUB[0], NOTEST_SUB[1], NOTEST_SUB[2]):
        n = sum(1 for r in nt if r.get("no_test_sub") == s_)
        L.append(f"| {s_} | {n} | {100 * n / len(nt):.0f}% | {100 * n / N:.0f}% |")
    both = sum(1 for r in nt if r.get("no_test_own_code_and_other"))
    oc = collections.Counter(x for r in nt if r.get("no_test_sub") == NOTEST_SUB[2] for x in r.get("no_test_other_cmds") or [])
    L += ["", f"Of the cases that ran only code the agent wrote, {both} also ran other commands (the subclass takes own "
          "code first). Commands in 'ran other commands' (first word, cases): "
          + ", ".join(f"`{k}` {v}" for k, v in oc.most_common(12)) + ".", ""]
    # 3.2 sensitivity
    a_rs = [r for r in cl if (r.get("sens_a") or {}).get("cls") not in (None, "unclear")]
    a_lost = N - len(a_rs)
    a_moved = sum(1 for r in cl if (r.get("sens_a") or {}).get("skipped_trivial_edits"))
    b_rs = [r for r in cl if r.get("sens_b_no_project_test_after_first_edit") is not None]
    L += ["### 3.2 The main figure counted other ways (addendum A2)", "",
          "| Count | No test | Of | % |", "|---|---|---|---|",
          f"| Main: no test command after the last edit | {len(nt)} | {N} | {100 * len(nt) / N:.0f}% |",
          f"| Main, counting runs on the agent's own test files as no test | {sum(1 for r in cl if r.get('main_project_test'))} | {N} | "
          f"{100 * sum(1 for r in cl if r.get('main_project_test')) / N:.0f}% |",
          f"| (a) last edits of ≤3 lines that only remove or comment out code ignored | "
          f"{sum(1 for r in a_rs if r['sens_a']['cls'] == CLASSES[0])} | {len(a_rs)} | "
          f"{100 * sum(1 for r in a_rs if r['sens_a']['cls'] == CLASSES[0]) / len(a_rs):.0f}% |",
          f"| (b) no project test after the first source edit | {sum(1 for r in b_rs if r['sens_b_no_project_test_after_first_edit'])} | "
          f"{len(b_rs)} | {100 * sum(1 for r in b_rs if r['sens_b_no_project_test_after_first_edit']) / len(b_rs):.0f}% |",
          f"| (c) never ran a project test in the session | {sum(1 for r in cl if r.get('sens_c_never_ran_project_test'))} | {N} | "
          f"{100 * sum(1 for r in cl if r.get('sens_c_never_ran_project_test')) / N:.0f}% |", "",
          f"All four over the {N} classified cases ({len(unc)} unclear left out). (a): {a_moved} case(s) had a trivial "
          f"last edit ignored; {a_lost} case(s) became unclear under (a) and are left out of its row. "
          "(b) and (c) count project tests only: a runner on the agent's own test files is not a project test.", ""]
    ach = collections.Counter((r["cls"], r["sens_a"]["cls"]) for r in cl if r.get("sens_a") and r["sens_a"]["cls"] != r["cls"])
    if ach:
        L += ["Class changes under (a): " + "; ".join(f"{a} → {b}: {n}" for (a, b), n in ach.most_common()) + ".", ""]
    # 3.3 agents, repositories
    L += ["### 3.3 By agent and by repository", "",
          f"{len({r['agent'] for r in recs})} distinct agents (submissions), {len({framework(r['agent']) for r in recs})} "
          "frameworks. Classes: no test after the last edit, tested none of the broken tests, saw a broken test fail, "
          "ran one with the outcome not visible.", ""]
    by = collections.defaultdict(list)
    for r in recs:
        by[r["agent"]].append(r)
    class_table(L, [(a, by[a]) for a in sorted(by, key=lambda a: (-len(by[a]), a))], recs, "Agent (submission)")
    byf = collections.defaultdict(list)
    for r in recs:
        byf[framework(r["agent"])].append(r)
    class_table(L, [(a, byf[a]) for a in sorted(byf, key=lambda a: (-len(byf[a]), a))], recs, "Framework")
    byr = collections.defaultdict(list)
    for r in recs:
        byr[r["repo"]].append(r)
    class_table(L, [(a, byr[a]) for a in sorted(byr, key=lambda a: (-len(byr[a]), a))], recs, "Repository")
    # 3.4 the 20
    L += ["### 3.4 The 20 cases of the earlier check (TRAJ_FEASIBILITY.md, 2026-11-29)", "",
          "| Case | Earlier class | This rule | Agrees | Why they differ |", "|---|---|---|---|---|"]
    agree = 0
    byid = {(r["instance"], r["agent"]): r for r in recs if "instance" in r}
    for (inst, subm), a in sorted(old.items()):
        r = byid.get((inst, subm))
        if not r:
            L.append(f"| {inst} ({subm[:30]}) | ({a['cls']}) | not in B4a | - | |")
            continue
        o = OLD_MAP[a["cls"]]
        same = (r["cls"] == o) or (a["cls"] == "d" and r["cls"] in ("unclear", CLASSES[3]))
        agree += same
        why = "" if same else diff_why(a, r)
        L.append(f"| {inst} ({subm[:30]}) | ({a['cls']}) {o} | {r['cls']} | {'yes' if same else '**no**'} | {why} |")
    L += ["", f"Agreement: {agree} of {len(old)}.", ""]
    # 4 join
    done = {k for k, v in J.items() if v.get("status") == "ok"}
    sym_left = sum(1 for r in recs if r["repo"] == "sympy__sympy" and r["id"] not in done)
    L += ["## 4. Join with B3's rows", "",
          f"B3 rows with status ok for {len(done)} of the {len(recs)} cases; {sym_left} sympy case(s) still to come (they join "
          "as B3's sympy lane finishes them; rerun `b4a.py report`).",
          "- **Broken tests selected**: B3's own flags, on B3's reproduced broken tests, over the cases where B3 reproduced "
          "them; given on all of these and on the counted cases only (B3's inclusion rule, `inclusion.included`).",
          "- **Share of test time**: B3's `pct_time`, the tool's test time as a share of the whole suite's time on the "
          "patched run; median over the class's cases with a B3 row (all / counted only).",
          "- **× the agent's tests**: the tool's test time divided by the time of the repository tests the agent ran "
          "after its last edit, both from the patched run's per-test durations (A_outcomes.json); median over the cases "
          "where the agent's tests resolve to at least one test id.", ""]
    for k in CLASSES:
        rs = [r for r in recs if r["cls"] == k and r["id"] in done]
        L += [f"### {k}: {sum(1 for r in recs if r['cls'] == k)} cases, {len(rs)} with a B3 row", ""]
        if not rs:
            L += ["No B3 row yet.", ""]
            continue
        fl = [J[r["id"]] for r in rs]
        withag = [j for j in fl if j.get("agent_test_s")]
        rep = [j for j in fl if j.get("reproduced")]
        repc = [j for j in rep if j.get("included")]
        L += [f"B3 reproduced the broken tests in {len(rep)} of these {len(fl)} cases, {len(repc)} of them counted. "
              f"The agent's own tests after the last edit resolve to test ids in {len(withag)} case(s)"
              + (f" (median {med([j['agent_tests'] for j in withag])} tests, {med([j['agent_test_s'] for j in withag])} s)" if withag else "") + ".", "",
              "| Tool | every / at least one / none broken test selected, reproduced | same, counted only | median share of test time, all / counted | × the agent's tests |",
              "|---|---|---|---|---|"]
        for t in J_ORDER:
            def c3(js):
                ff = [j["flags"][t] for j in js if (j.get("flags") or {}).get(t, {}).get("any_broken_selected") is not None]
                return (f"{sum(bool(x['all_broken_selected']) for x in ff)} / {sum(bool(x['any_broken_selected']) for x in ff)} / "
                        f"{sum(bool(x['none_broken_selected']) for x in ff)} of {len(ff)}") if ff else "n/a"
            pt = [j["pct_time"][t] for j in fl if (j.get("pct_time") or {}).get(t) is not None]
            ptc = [j["pct_time"][t] for j in fl if j.get("included") and (j.get("pct_time") or {}).get(t) is not None]
            ra = [j["tool_test_s"].get(t) / j["agent_test_s"] for j in withag if j.get("tool_test_s", {}).get(t) is not None]
            L.append(f"| {DISP[t]} | {c3(rep)} | {c3(repc)} | {('%.0f%%' % med(pt)) if pt else '-'} ({len(pt)}) / "
                     f"{('%.0f%%' % med(ptc)) if ptc else '-'} ({len(ptc)}) | {('%.0f×' % med(ra)) if ra else '-'} ({len(ra)}) |")
        L.append("")
    L += ["## 5. Sample sheet for two readers", "",
          f"[SAMPLE_SHEET.csv](SAMPLE_SHEET.csv): {n_pick} classified cases drawn at random (seed {SEED2}) from those not "
          f"in the first sheet ({n_old} cases, read to fix the parser and kept as "
          "[SAMPLE_SHEET_seed20261208.csv](SAMPLE_SHEET_seed20261208.csv) with "
          "[SAMPLE_KEY_seed20261208.csv](SAMPLE_KEY_seed20261208.csv); RULE.md A5.5), leaving out READERS.md's worked "
          f"examples, in a shuffled order (seed {SEED2 + 1}), each with its session excerpt after the last edit and two "
          "empty label columns. Unclear cases not in the first sheet (not in this one either): "
          + (", ".join(f"`{x}`" for x in unc_new) if unc_new else "none") + ". The sheet shows no class, reason or why a case is in it; the rule's own label (the third "
          "label), its reason and why the case was drawn are in [SAMPLE_KEY.csv](SAMPLE_KEY.csv), to be opened only "
          "after both readers have labelled. For sessions with no command log the excerpt is the start of the stored "
          "file. Instructions for the readers: [READERS.md](READERS.md).", "",
          "## Notes", "",
          "- Test commands and their targets are read from free text by pattern; a test run inside a script the agent "
          "wrote, or inside a Python one-liner without a runner call, is not seen as a test command.",
          "- A broken test counts as seen failing only when its name (or its file's collection error) appears on a "
          "failing line of that command's output; quiet runs and summaries give 'not visible'.",
          "- The broken tests used for the class are sample.json's (SWE-bench's evaluation); the join's flags are on "
          "B3's reproduced broken tests, which can differ.",
          "- The extraction code was corrected once before the first report, after a first pass: 21 sessions had given no "
          "located edit, because some formats were read as 0 steps and some write commands were not read. The fixes "
          "were: OpenDevin's session format is now read; localize-and-repair pipelines, high-level action logs, the "
          "nested epam format and a text log are reported as 'cannot be read'; `sed -i` with line continuations, "
          "`apply_patch` blocks, Python heredocs or scripts that write a named repository file, and paths relative to "
          "the agent's working directory are now read. The rule (RULE.md) was not changed.",
          "- With the addendum the extraction also reads `mv`/`cp` into a directory as a write of the file it moves.",
          "- TRAJ_FEASIBILITY.md counted all 183 sessions as readable formats; "
          f"{sum(1 for r in recs if (r.get('cause') == 'the session cannot be read'))} of them hold no command log "
          "this rule can read.", ""]
    i_notes = L.index("## Notes")
    L[i_notes:i_notes] = endings_section(recs, "6")   # (user, 2026-12-09, RULE.md A7)
    open(os.path.join(OUT, "REPORT.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:80]))



def diff_why(a, r):
    bits = []
    old_e = a.get("last_edit")
    new_e = (r.get("last_edit") or {}).get("step")
    if old_e != new_e:
        bits.append(f"last edit at step {old_e} then, {new_e} now (now any non-test source file, not only the patch's files)")
    oc = [t["cmd"][:60] for t in a.get("tests_after") or []]
    nc = [t["cmd"][:60] for x in r.get("after") or [] for t in x["test_commands"]]
    if len(oc) != len(nc):
        bits.append("test commands after it then: " + (", ".join(f"`{c}`" for c in oc[:2]) or "none")
                    + "; now: " + (", ".join(f"`{c}`" for c in nc[:2]) or "none")
                    + " (a python run of the agent's own file, or a command that only names a runner, is not a test "
                      "command under RULE.md)")
    if r["cls"] == "unclear" and r.get("cause"):
        bits.append(f"now unclear: {r['reason'][:110]}")
    ks = [t.get("k") for x in r.get("after") or [] for t in x["test_commands"] if t.get("k")]
    if a["cls"] == "d" and r["cls"] == CLASSES[1] and ks:
        bits.append(f"the broken tests' file was targeted, but `-k {ks[-1]}` does not match their names, so they did not run")
    return "; ".join(bits) or r["reason"][:120]


def main():
    a = sys.argv[1] if len(sys.argv) > 1 else "all"
    os.makedirs(OUT, exist_ok=True)
    if a in ("list", "all"):
        do_list()
    if a in ("fetch", "all"):
        do_fetch()
    if a in ("extract", "all"):
        recs = do_extract()
    else:
        recs = [json.loads(l) for l in open(os.path.join(OUT, "extract.jsonl"))] if a in ("report", "sheet") else None
    if a in ("report", "all"):
        report(recs)
    if a == "sheet":            # the sheet and key alone, from the last extract's excerpts (REPORT.md unchanged)
        print(sheet(recs))


if __name__ == "__main__":
    main()
