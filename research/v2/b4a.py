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

import traj_feasibility as TF

OUT = os.path.join(TF.RES, "b4a")
B3 = os.path.join(TF.RES, "b3")
PW = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
OV = os.path.join(PW, "overnight")
SEED = 20261208
N_SAMPLE = 30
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
          r"\bbin/test\b", r"\bpython[0-9.]*\s+-m\s+[\w.]+\.tests?\b", r"\bsympy\.test\(", r"\bdoctest\("]
PYRUN = re.compile(r"^(?:\S+=\S+\s+)*(?:timeout\s+\d+\s+)?python[0-9.]*\s+((?:-[^-\s]\S*\s+)*)(\S+\.py)\b")
OPT_VAL = {"-k", "-m", "-p", "-c", "-o", "-W", "-n", "--rootdir", "--tb", "--deselect", "--ignore", "--maxfail",
           "--durations", "-r", "--junitxml", "--cov", "--log-level", "--timeout", "--override-ini", "--confcutdir",
           "--basetemp", "--import-mode", "-e"}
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


def edits_in(cmd, state, cwd, repo, pfiles, scripts):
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
            out += [(x, "python") for x in w] or [(None, "python")]
    for m in re.finditer(r"python[0-9.]*\s+-c\s+(['\"])(.*?)\1", cmd, re.S):
        w = py_writes(m.group(2), cwd, repo, pfiles)
        if w is not None:
            out += [(x, "python") for x in w] or [(None, "python")]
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
            w = py_writes(scripts[resolve(m.group(2), cwd, repo)], cwd, repo, pfiles)
            understood = True
            if w is not None:
                out += [(x, "python script") for x in w] or [(None, "python script")]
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


def is_source(f, repo, pfiles):
    if not f or TEST_FILE.search(f):
        return False
    return f in pfiles or bool(repo.exists(f))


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
        if re.search(r"(pytest|py\.test|unittest|tox|runtests(\.py)?|bin/test)$", x) or re.match(r"[\w.]+\.tests?(\.|$)", x):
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
    return {"cmd": p[:300], "runner": re.search("|".join(RUNNER), p).group(0), "targets": targets[:20],
            "own_targets": own_t[:10], "k": k, "whole_suite": not targets,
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


def extract_one(c, insts):
    rec = {k: c[k] for k in ("id", "instance", "repo", "version", "agent", "split", "store_key")}
    rec["broken"] = c["broken"]
    try:
        t = json.load(open(local(c["store_key"])))
    except (OSError, ValueError) as e:
        rec.update(cls="unclear", reason=f"the session cannot be read: not JSON ({str(e)[:80]})", cause="the session cannot be read")
        return rec, []
    why = not_a_log(t)
    if why:
        rec.update(cls="unclear", reason=f"the session cannot be read: {why}", cause="the session cannot be read", steps=None)
        return rec, []
    st, info = steps_t(t)
    rec["format"] = ("OpenDevin CodeAct" if isinstance(t, dict) and isinstance(t.get("traj"), list) else
                     "SWE-agent .traj" if isinstance(t, dict) and t.get("trajectory") else "messages")
    persistent = rec["format"] == "OpenDevin CodeAct" or any((s["state"] or {}).get("working_dir") for s in st)
    if not st:
        rec.update(cls="unclear", reason="the session cannot be read: no steps in it", cause="the session cannot be read")
        return rec, []
    rec["exit_status"] = info.get("exit_status")
    rec["steps"] = len(st)
    pfiles = set(TF.patch_files(info.get("submission") or ""))
    rec["patch_files"] = sorted(pfiles)
    base = (insts.get(c["instance"]) or {}).get("base_commit")
    repo = Repo(c["repo"], base)
    rec["base_files_read"] = repo.files is not None
    own, edits, unknown, kinds, scripts, cwds = set(), [], [], {}, {}, []
    cwd = ""
    for k, s in enumerate(st):
        after_cd = new_cwd(s["cmd"], cwd, s["state"])
        cwds.append((cwd, after_cd))
        k0 = TF.edit_target(s["cmd"], s["state"])[1]
        es = edits_in(s["cmd"], s["state"], [cwd, after_cd], repo, pfiles, scripts)
        kinds[k] = k0 if k0 in EDITOR_KINDS else ("shell" if es else None)
        for f, kind in es:
            if f and not f.startswith("/") and repo.exists(f) is False and f not in pfiles:
                bn = [x for x in pfiles if os.path.basename(x) == os.path.basename(f) and not TEST_FILE.search(x)]
                if len(bn) == 1 and "/" not in f:   # a bare file name after a cd: the one patch file of that name
                    f = bn[0]
            if f and repo.exists(f) is False and f not in pfiles:
                own.add(f)
            if f is None:
                unknown.append(k)
            elif is_source(f, repo, pfiles):
                edits.append((k, kind, f))
        cwd = after_cd if persistent else ""   # mini-swe-agent runs each action in a new shell: a cd does not last
    E = edits[-1][0] if edits else None
    rec["last_edit"] = {"step": E, "kind": edits[-1][1], "file": edits[-1][2], "time": st[E]["t"]} if edits else None
    rec["source_edits"] = len(edits)
    rec["own_files"] = sorted(own)[:20]
    bw = {b: broken_where(b, repo) for b in c["broken"]}
    rec["broken_files"] = {b: v[0] for b, v in bw.items()}
    after, tests = [], []
    for k in range(E + 1 if E is not None else 0, len(st)):
        s = st[k]
        item = {"step": k, "cmd": s["cmd"][:300], "time": s["t"], "editor": kinds.get(k) in EDITOR_KINDS,
                "may_edit_unknown": k in unknown, "test_commands": [], "own_scripts": []}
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
                tests.append(r)
        after.append(item)
    rec["after"] = after
    rec["test_commands_after"] = len(tests)
    rec["any_failure_shown"] = any(r["shows_failure"] for r in tests)
    # ------------------------------------------------------------------ the rule (RULE.md, first match wins)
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
    rec.update(cls=cls, reason=why, cause=cause, broken_certain=sorted(cert), broken_maybe=sorted(maybe),
               passing_and_failing_conflict=bool(passing_only) and any("failed" in outs[b] for b in cert))
    return rec, st


def excerpt(rec, st, limit=12000, per=1500):
    E = (rec.get("last_edit") or {}).get("step")
    ks = range(E + 1, len(st)) if E is not None else range(max(0, len(st) - 12), len(st))
    out = []
    if E is None:
        out.append("[no last edit located: the session's last 12 steps]")
    else:
        out.append(f"[last edit: step {E}, {rec['last_edit']['kind']} {rec['last_edit']['file']}]")
    for k in ks:
        o = st[k]["obs"] or ""
        out.append(f"--- step {k}" + (f" ({st[k]['t']})" if st[k]["t"] else "") + f"\n$ {st[k]['cmd'][:800]}\n"
                   + (o[:per] + (f"\n[... {len(o) - per} more characters]" if len(o) > per else "")))
    s = "\n".join(out)
    return s if len(s) <= limit else s[:limit] + f"\n[... cut at {limit} characters]"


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
        ex[c["id"]] = excerpt(rec, st)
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
    ex = TF.jload(os.path.join(TF.CACHE, "b4a_excerpts.json"), {})
    unc = [r for r in recs if r["cls"] == "unclear"]
    rest = sorted((r for r in recs if r["cls"] != "unclear"), key=lambda r: r["id"])
    pick = random.Random(SEED).sample(rest, min(N_SAMPLE, len(rest)))
    rows_ = sorted(unc, key=lambda r: r["id"]) + sorted(pick, key=lambda r: r["id"])
    p = os.path.join(OUT, "SAMPLE_SHEET.csv")
    with open(p + ".tmp", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["case_id", "repository", "agent", "why_in_sample", "rule_class", "rule_reason", "last_edit_step",
                    "broken_tests", "session_excerpt_after_last_edit", "label_reader_1", "label_reader_2"])
        for r in rows_:
            w.writerow([r["id"], r["repo"], r["agent"], "every unclear case" if r["cls"] == "unclear" else f"random (seed {SEED})",
                        r["cls"], r["reason"], (r.get("last_edit") or {}).get("step"), "; ".join(r.get("broken") or [])[:600],
                        ex.get(r["id"], "(no session)"), "", ""])
    os.replace(p + ".tmp", p)
    return len(unc), len(pick)


def report(recs):
    J = join(recs)
    TF.jdump(J, os.path.join(TF.CACHE, "b4a_join.json"))
    n_unc, n_pick = sheet(recs)
    doc = TF.jload(os.path.join(OUT, "sessions.json"))
    old = {(a["instance"], a["submission"]): a for a in TF.jload(os.path.join(TF.CACHE, "analysis.json"), []) or []}
    cnt = collections.Counter(r["cls"] for r in recs)
    L = ["# B4a: what the agents tested after their last edit", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/b4a.py` (user, 2026-12-08). Read-only: "
         "no tool and no test was run, nothing in src/ changed, B3's rows and work files were only read. Rule: "
         "[RULE.md](RULE.md), committed before any session was parsed (97fa1cc) and applied unchanged. Sessions: the "
         "public `swe-bench-submissions` store over HTTPS, downloaded once and kept outside the repository "
         "(`<PROVISO_WORK>/swe/trajs/files/`); the list is [sessions.json](sessions.json), the derived data "
         "[extract.jsonl](extract.jsonl).", ""]
    bad = [c for c in doc["cases"] if c.get("fetch_error")]
    L += ["## 1. Cases with a published session", "",
          f"{len(doc['cases'])} of B3's 449 cases (the plan's figure: 183). Downloaded: {len(doc['cases']) - len(bad)}"
          + (f"; not downloaded: {len(bad)} (" + "; ".join(f"{c['id']}: {c['fetch_error']}" for c in bad[:5]) + ")" if bad else "; none refused")
          + f", {sum(c.get('bytes_local') or 0 for c in doc['cases']) / 1e6:.0f} MB.", "",
          "| Repository | Cases | Agents (submissions) |", "|---|---|---|"]
    by = collections.defaultdict(list)
    for c in doc["cases"]:
        by[c["repo"]].append(c)
    for k in sorted(by, key=lambda k: -len(by[k])):
        L.append(f"| {k} | {len(by[k])} | {len({c['agent'] for c in by[k]})} |")
    ag = collections.Counter(c["agent"] for c in doc["cases"])
    L += ["", "Agents: " + ", ".join(f"{a} {n}" for a, n in ag.most_common()) + ".", ""]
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
    L += ["## 3. Classes", "", "| Class | Cases | non-sympy | sympy |", "|---|---|---|---|"]
    for k in CLASSES:
        rs = [r for r in recs if r["cls"] == k]
        L.append(f"| {k} | {len(rs)} | {sum(r['repo'] != 'sympy__sympy' for r in rs)} | {sum(r['repo'] == 'sympy__sympy' for r in rs)} |")
    sub = collections.Counter(r.get("cause") or r["reason"][:60] for r in recs if r["cls"] == "unclear")
    L += ["", "Unclear, by cause: " + "; ".join(f"{k} ({v})" for k, v in sub.most_common()) + ".", ""]
    conf = [r for r in recs if r.get("passing_and_failing_conflict")]
    if conf:
        L += [f"Rule consequence: {len(conf)} case(s) where one broken test was shown failing and another only passing "
              "are unclear by the first-match order (" + ", ".join(r["id"] for r in conf) + ").", ""]
    # comparison with the 20
    L += ["### The 20 cases of the earlier check (TRAJ_FEASIBILITY.md, 2026-11-29)", "",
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
    # join
    done = {k for k, v in J.items() if v.get("status") == "ok"}
    sym_left = sum(1 for r in recs if r["repo"] == "sympy__sympy" and r["id"] not in done)
    L += ["## 4. Join with B3's rows", "",
          f"B3 rows with status ok for {len(done)} of the {len(recs)} cases; {sym_left} sympy case(s) still to come (they join "
          "as B3's sympy lane finishes them; rerun `b4a.py report`). Broken tests selected: B3's own flags, on B3's "
          "reproduced broken tests (only where B3 sets them). Share of time: the tool's test time divided by the time of "
          "the repository tests the agent ran after its last edit, both from the patched run's per-test durations "
          "(A_outcomes.json); median over the class's cases where the agent's tests resolve to at least one test id.", ""]
    for k in CLASSES:
        rs = [r for r in recs if r["cls"] == k and r["id"] in done]
        L += [f"### {k}: {sum(1 for r in recs if r['cls'] == k)} cases, {len(rs)} with a B3 row", ""]
        if not rs:
            L += ["No B3 row yet.", ""]
            continue
        fl = [J[r["id"]] for r in rs]
        withag = [j for j in fl if j.get("agent_test_s")]
        L += [f"Agent's own tests after the last edit resolve to test ids in {len(withag)} case(s)"
              + (f" (median {med([j['agent_tests'] for j in withag])} tests, {med([j['agent_test_s'] for j in withag])} s)" if withag else "") + ".", "",
              "| Tool | every / at least one / none broken test selected | median share of test time vs the agent's tests | median share of the whole suite's time |",
              "|---|---|---|---|"]
        rep = [j for j in fl if j.get("reproduced")]
        L.insert(len(L) - 2 - 0, f"B3 reproduced the broken tests in {len(rep)} of these {len(fl)} cases; the selection "
                                 "counts are over those.")
        L.insert(len(L) - 2, "")
        for t in TOOLS:
            ff = [j["flags"][t] for j in rep if t in (j.get("flags") or {})]
            c3 = (f"{sum(bool(x['all_broken_selected']) for x in ff)} / {sum(bool(x['any_broken_selected']) for x in ff)} / "
                  f"{sum(bool(x['none_broken_selected']) for x in ff)} of {len(ff)}") if ff else "n/a"
            ra = [j["tool_test_s"].get(t) / j["agent_test_s"] for j in withag if j.get("tool_test_s", {}).get(t) is not None]
            rs_ = [j["tool_test_s"].get(t) / j["suite_s"] for j in fl if j.get("suite_s") and j.get("tool_test_s", {}).get(t) is not None]
            L.append(f"| {t} | {c3} | {('%.2f×' % med(ra)) if ra else '-'} ({len(ra)}) | {('%.0f%%' % (100 * med(rs_))) if rs_ else '-'} ({len(rs_)}) |")
        L.append("")
    L += ["## 5. Sample sheet for two readers", "",
          f"[SAMPLE_SHEET.csv](SAMPLE_SHEET.csv): every unclear case ({n_unc}) and {n_pick} others drawn at random (seed "
          f"{SEED}), each with its session excerpt after the last edit and two empty label columns (one of the five "
          "class names per reader).", "",
          "## Notes", "",
          "- Test commands and their targets are read from free text by pattern; a test run inside a script the agent "
          "wrote, or inside a Python one-liner without a runner call, is not seen as a test command.",
          "- A broken test counts as seen failing only when its name (or its file's collection error) appears on a "
          "failing line of that command's output; quiet runs and summaries give 'not visible'.",
          "- The broken tests used for the class are sample.json's (SWE-bench's evaluation); the join's flags are on "
          "B3's reproduced broken tests, which can differ.",
          "- The extraction code was corrected once before this report, after a first pass: 21 sessions had given no "
          "located edit, because some formats were read as 0 steps and some write commands were not read. The fixes "
          "were: OpenDevin's session format is now read; localize-and-repair pipelines, high-level action logs, the "
          "nested epam format and a text log are reported as 'cannot be read'; `sed -i` with line continuations, "
          "`apply_patch` blocks, Python heredocs or scripts that write a named repository file, and paths relative to "
          "the agent's working directory are now read. The rule (RULE.md) was not changed.",
          "- TRAJ_FEASIBILITY.md counted all 183 sessions as readable formats; "
          f"{sum(1 for r in recs if (r.get('cause') == 'the session cannot be read'))} of them hold no command log "
          "this rule can read.", ""]
    open(os.path.join(OUT, "REPORT.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:60]))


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
        recs = [json.loads(l) for l in open(os.path.join(OUT, "extract.jsonl"))] if a == "report" else None
    if a in ("report", "all"):
        report(recs)


if __name__ == "__main__":
    main()
