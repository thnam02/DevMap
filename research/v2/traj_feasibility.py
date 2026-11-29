"""traj_feasibility.py: can the public agent trajectories tell whether the agent ran the tests its patch broke?
Read-only feasibility check for a B3 extension (no test is run; nothing of B3 itself is started).

For the submissions in results/swe/sample.json: are trajectories in the public store (trajs/ beside logs/, in the
swe-bench-submissions bucket, plain HTTPS, no credentials), in what format, for how many of our cases. Then 20 of our
cases from the SWE-agent and mini-swe-agent submissions are parsed: steps, the step of the last edit to a file of the
submitted patch, every test command after it with its targets, whether its output shows the case's broken tests
running and passing or failing; each case classified (a) no test command after the last edit, (b) tested, no broken test
among the tests run, (c) a broken test ran and failed and the agent still submitted, (d) cannot tell (reason). For (b),
whether Proviso v2.3 and NameRTS select the broken tests on that patch (existing B3 rows).

  python research/v2/traj_feasibility.py all       inventory, fetch, analyse, write results/swe/TRAJ_FEASIBILITY.md
Cache: <PROVISO_WORK>/swe/trajs/ (inventory.json, the downloaded trajectories, analysis.json).
"""
from __future__ import annotations

import collections
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
SWE = os.path.join(RES, "swe")
WORK = os.path.join(os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2")), "swe")
CACHE = os.path.join(WORK, "trajs")
BUCKET = "https://swe-bench-submissions.s3.amazonaws.com/"
RAW = "https://raw.githubusercontent.com/swe-bench/experiments/main/evaluation"
FIRST = ["20240728_sweagent_gpt4o", "20240620_sweagent_claude3.5sonnet", "20250227_sweagent-claude-3-7-20250219"]
N_PARSE = 20
MAX_BYTES = 40_000_000


def gate(item):
    try:
        import sidegate
        sidegate.gate(item)
    except Exception:  # noqa: BLE001
        pass


def http(url, tries=3):
    for k in range(tries):
        try:
            return urllib.request.urlopen(url, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                raise
            time.sleep(5 * (k + 1))
        except OSError:
            time.sleep(5 * (k + 1))
    return urllib.request.urlopen(url, timeout=60).read()


def ls(prefix, n=1000, delim=None):
    q = {"list-type": "2", "prefix": prefix, "max-keys": str(n)}
    if delim:
        q["delimiter"] = delim
    t = http(BUCKET + "?" + urllib.parse.urlencode(q)).decode()
    keys = [(re.search(r"<Key>(.*?)</Key>", b).group(1), int(re.search(r"<Size>(\d+)</Size>", b).group(1)))
            for b in re.findall(r"<Contents>(.*?)</Contents>", t, re.S)]
    return keys, re.findall(r"<CommonPrefixes><Prefix>(.*?)</Prefix>", t)


def jload(p, d=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return d


def jdump(o, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    json.dump(o, open(tmp, "w"), indent=1)
    os.replace(tmp, p)


def cases():
    s = json.load(open(os.path.join(SWE, "sample.json")))
    out = []
    for i in s["instances"]:
        for k, c in enumerate(i.get("cases") or []):
            out.append({"instance": i["instance"], "repo": i["repo"], "case": k, **{x: c[x] for x in ("split", "submission", "broken")}})
    return out


def is_mini(sub):
    return "_mini-" in sub or sub.split("_", 1)[-1].startswith("mini")


# --------------------------------------------------------------------------------------------- 1 inventory

def traj_kind(name):
    for ext, kind in ((".traj.json", "mini-swe-agent messages JSON (.traj.json)"), (".traj", "SWE-agent trajectory JSON (.traj)"),
                      (".json", "JSON"), (".md", "Markdown"), (".log", "log text"), (".jsonl", "JSONL"), (".txt", "text")):
        if name.endswith(ext):
            return kind
    return "other (" + os.path.splitext(name)[1] + ")"


def inventory():
    inv = jload(os.path.join(CACHE, "inventory.json"), {})
    by_sub = collections.defaultdict(list)
    for c in cases():
        by_sub[(c["split"], c["submission"])].append(c)
    order = sorted(by_sub, key=lambda k: (k[1] not in FIRST, not is_mini(k[1]), -len(by_sub[k]), k))
    for split, sub in order:
        key = f"{split}/{sub}"
        if key in inv and inv[key].get("done"):
            continue
        gate(f"inventory:{key}")
        rec = {"split": split, "submission": sub, "cases": len(by_sub[(split, sub)]), "prefix": None, "per_case": {}}
        for top in (f"{split}/{sub}/trajs/", f"bash-only/{sub}/trajs/"):
            try:
                k, pre = ls(top, 3, "/")
            except Exception as e:  # noqa: BLE001
                rec.setdefault("errors", []).append(f"{top}: {e}")
                continue
            if k or pre:
                rec["prefix"] = top
                break
        if rec["prefix"] is None:
            try:
                y = http(f"{RAW}/{split}/{sub}/metadata.yaml").decode()
                m = re.search(r"trajs:\s*(\S+)", y)
                rec["metadata_trajs"] = m.group(1) if m else None
            except Exception as e:  # noqa: BLE001
                rec["metadata_trajs"] = f"metadata.yaml not read: {e}"
        else:
            for c in by_sub[(split, sub)]:
                if c["instance"] in rec["per_case"]:
                    continue
                try:
                    keys, _ = ls(rec["prefix"] + c["instance"], 40)
                except Exception as e:  # noqa: BLE001
                    rec["per_case"][c["instance"]] = {"error": str(e)[:120]}
                    continue
                keys = [(k, s) for k, s in keys
                        if re.match(re.escape(rec["prefix"] + c["instance"]) + r"(\.|/)", k)]
                tr = [(k, s) for k, s in keys if k.endswith((".traj", ".traj.json"))]
                rec["per_case"][c["instance"]] = {"files": [(k.rsplit("/", 1)[-1], s) for k, s in keys][:12],
                                                  "traj": tr[0] if tr else None}
                time.sleep(0.2)
        rec["with_traj"] = sum(1 for c in by_sub[(split, sub)] if (rec["per_case"].get(c["instance"]) or {}).get("traj"))
        kinds = collections.Counter(traj_kind(v["traj"][0]) for v in rec["per_case"].values() if v.get("traj"))
        other = collections.Counter(traj_kind(f) for v in rec["per_case"].values() for f, _ in v.get("files", []))
        rec["formats"], rec["all_file_kinds"] = dict(kinds), dict(other)
        rec["traj_bytes"] = sum(v["traj"][1] for v in rec["per_case"].values() if v.get("traj"))
        rec["done"] = True
        inv[key] = rec
        jdump(inv, os.path.join(CACHE, "inventory.json"))
        print(time.strftime("%H:%M:%S"), "inventory", key, rec["prefix"], rec["with_traj"], "/", rec["cases"], flush=True)
    return inv


# --------------------------------------------------------------------------------------------- 2 choose and fetch

def choose(inv):
    """20 cases from the SWE-agent and mini-swe-agent submissions that have trajectories: round robin over the
    submissions (SWE-agent first), cases whose broken tests B3 reproduced first, spread over repositories."""
    repro = {(r["instance"], r["submission"], str(r["case"])): r for r in rows("eval-v2.3.jsonl")}
    pools = []
    for key, rec in inv.items():
        sub = rec["submission"]
        if not ("sweagent" in sub or is_mini(sub)) or not rec.get("prefix"):
            continue
        cs = [c for c in cases() if c["split"] == rec["split"] and c["submission"] == sub
              and (rec["per_case"].get(c["instance"]) or {}).get("traj")
              and rec["per_case"][c["instance"]]["traj"][1] <= MAX_BYTES]
        cs.sort(key=lambda c: (not (repro.get((c["instance"], sub, str(c["case"]))) or {}).get("reproduced"), c["repo"], c["instance"]))
        seen, ordered = set(), []
        for c in cs:   # one per repository first
            if c["repo"] not in seen:
                ordered.append(c); seen.add(c["repo"])
        ordered += [c for c in cs if c not in ordered]
        if ordered:
            pools.append((sub not in FIRST, not is_mini(sub), key, ordered))
    pools.sort()
    out, k = [], 0
    while len(out) < N_PARSE and any(p[3] for p in pools):
        for p in pools:
            if p[3] and len(out) < N_PARSE:
                c = p[3].pop(0)
                if (c["instance"], c["submission"]) not in {(x["instance"], x["submission"]) for x in out}:
                    out.append({**c, "key": inv[p[2]]["per_case"][c["instance"]]["traj"][0]})
        k += 1
    return out


def fetch(chosen):
    for c in chosen:
        f = os.path.join(CACHE, "files", c["key"].replace("/", "__"))
        c["file"] = f
        if os.path.exists(f):
            continue
        gate(f"fetch:{c['instance']}")
        os.makedirs(os.path.dirname(f), exist_ok=True)
        data = http(BUCKET + urllib.parse.quote(c["key"]))
        open(f + ".part", "wb").write(data)
        os.replace(f + ".part", f)
        print(time.strftime("%H:%M:%S"), "fetched", c["key"], len(data), flush=True)
    return chosen


# --------------------------------------------------------------------------------------------- 3 parse

TEST_RX = [r"\b(?:py\.test|pytest)\b", r"\bpython[0-9.]*\s+-m\s+(?:pytest|unittest)\b", r"\btox\b", r"\bruntests(?:\.py)?\b",
           r"\bbin/test\b", r"\bpython[0-9.]*\s+(?:-\S+\s+)*\S*tests?/\S*test\S*\.py\b", r"\bpython[0-9.]*\s+(?:-\S+\s+)*\S*test_\S+\.py\b",
           r"\bpython[0-9.]*\s+-m\s+\S+\.tests?\.\S+", r"\bsympy\.test\(", r"\bdoctest\b"]
SCRATCH = re.compile(r"(^|/)(reproduce\S*|repro\S*|test_(fix|new|edge|issue|my|bug|reproduc|verify|simple|custom|final)\S*|verify\S*|check\S*|debug\S*)\.py$")
TRUNC = re.compile(r"response clipped|Observation too long|output (was )?truncated|lines omitted|\.\.\. \(truncated|<output_tail>|"
                   r"elided|too long to display", re.I)
EDIT_SHELL = re.compile(r"\bsed\s+-i\b|>\s*\S+\.py\b|>>\s*\S+\.py\b|\btee\s+\S+\.py\b|\bgit\s+apply\b|\bpatch\s+-p|cat\s*<<.*>\s*\S+|"
                        r"open\([^)]*['\"]w['\"]|\.write_text\(|\bmv\s+\S+\s+\S+\.py\b|\bcp\s+\S+\s+\S+\.py\b")


def rel(path):
    p = path.strip().strip("'\"")
    p = re.sub(r"^(/testbed/|/[^/]+__[^/]+/|/repo/|/workspace/[^/]+/|\./)", "", p)
    return p


def patch_files(diff):
    return sorted({m.group(1) for m in re.finditer(r"^diff --git a/(\S+) b/", diff or "", re.M)})


def steps_of(t):
    """[(command, observation, extra)] for SWE-agent .traj (trajectory list) or mini-swe-agent messages."""
    if isinstance(t, dict) and isinstance(t.get("trajectory"), list) and t["trajectory"]:
        out = []
        for s in t["trajectory"]:
            st = s.get("state")
            if isinstance(st, str):
                try:
                    st = json.loads(st)
                except ValueError:
                    st = {}
            out.append((s.get("action") or "", s.get("observation") or "", st or {}))
        return out, (t.get("info") or {})
    msgs = t.get("messages") if isinstance(t, dict) else t
    out = []
    if isinstance(msgs, list):
        for k, m in enumerate(msgs):
            if m.get("role") != "assistant":
                continue
            content = m.get("content") if isinstance(m.get("content"), str) else json.dumps(m.get("content"))
            cmds = re.findall(r"```(?:bash|sh)?\s*\n(.*?)```", content, re.S)
            obs = ""
            if k + 1 < len(msgs) and msgs[k + 1].get("role") in ("user", "tool"):
                obs = msgs[k + 1].get("content") if isinstance(msgs[k + 1].get("content"), str) else json.dumps(msgs[k + 1].get("content"))
            out.append(("\n".join(cmds), obs, {}))
    return out, (t.get("info") or {}) if isinstance(t, dict) else {}


def edit_target(cmd, state):
    """(file or None, kind) if the command edits a file; (None, None) if not an edit."""
    c = cmd.strip()
    m = re.match(r"^(?:str_replace_editor|edit_file)\s+(create|str_replace|insert|undo_edit)\s+(\S+)", c)
    if m:
        return rel(m.group(2)), m.group(1)
    m = re.match(r"^create\s+(\S+)", c)
    if m:
        return rel(m.group(1)), "create"
    if re.match(r"^edit\s+\d+(:\d+)?", c):
        of = state.get("open_file") or ""
        return (rel(of) if of and of != "n/a" else None), "edit"
    if EDIT_SHELL.search(c):
        m = re.search(r"sed\s+-i\S*\s+(?:-e\s+)?(?:'[^']*'|\"[^\"]*\"|\S+)\s+(\S+)", c) or \
            re.search(r">{1,2}\s*(\S+\.\w+)", c) or re.search(r"\btee\s+(?:-a\s+)?(\S+)", c)
        return (rel(m.group(1)) if m else None), "shell"
    return None, None


HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n.*?\n\s*\1\b", re.S)


def test_cmds(cmd, own):
    """Test commands in one shell action, and runs of the agent's own scripts (not tests of the repository)."""
    out, scripts = [], []
    for part in re.split(r"&&|;|\|\||\n", HEREDOC.sub("<<HEREDOC", cmd)):
        p = part.strip()
        if not any(re.search(rx, p) for rx in TEST_RX):
            m = re.match(r"^(?:cd \S+ && )?python[0-9.]*\s+(?:-\S+\s+)*(\S+\.py)\b", p)
            if m:
                scripts.append(rel(m.group(1)))
            continue
        toks = p.split()
        targets = [rel(x) for x in toks if ("/" in x or x.endswith(".py") or "::" in x) and not x.startswith("-")]
        m = re.search(r"-m\s+(?!pytest\b|unittest\b)([\w.]+)", p)
        if m and "." in m.group(1):
            targets.append(m.group(1).replace(".", "/") + ".py")
        mods = re.search(r"-m\s+unittest\s+((?:[\w]+\.)+[\w]+)", p)
        if mods and "/" not in mods.group(1):
            targets.append(mods.group(1).replace(".", "/") + ".py")
        if targets and all(SCRATCH.search(t) or t in own for t in targets):
            scripts += targets
            continue
        kexpr = re.search(r"-k\s+(['\"]?)(.+?)\1(\s|$)", p)
        out.append({"cmd": p[:300], "targets": targets[:12], "k": kexpr.group(2) if kexpr else None})
    return out, scripts


def test_file_of(repo, base, name):
    """sympy-style bare test names: the test file that defines them at the base commit (repository clone, read-only)."""
    d = os.path.join(WORK, "repos", repo)
    if not os.path.isdir(d) or not base:
        return None
    fn = name.split("::")[-1].split("[")[0]
    r = subprocess.run(["git", "-C", d, "grep", "-l", "-E", rf"def {re.escape(fn)}\b", base, "--", "*test*.py"],
                       capture_output=True, text=True)
    fs = [x.split(":", 1)[1] for x in r.stdout.split() if ":" in x]
    return fs[0] if len(fs) == 1 else (fs[:3] or None)


def status_in(obs, name):
    """'failed', 'passed', 'mentioned' or None for a broken test in one command's output."""
    fn = name.split("::")[-1]
    base = fn.split("[")[0]
    lines = [l for l in obs.splitlines() if base in l]
    if not lines:
        return None
    txt = "\n".join(lines)
    if re.search(rf"(FAILED|ERROR|FAIL:|ERROR:|\bF\b|failed|Error)\W.*{re.escape(base)}|{re.escape(base)}\S*\s*(FAILED|ERROR|F\b|failed|_+ ?$)", txt):
        return "failed"
    if re.search(rf"{re.escape(base)}\S*\s*(PASSED|ok\b|passed|\.\s*$)", txt):
        return "passed"
    return "mentioned"


def analyse(chosen):
    inst = {}
    for l in open(os.path.join(SWE, "instances.jsonl")):
        r = json.loads(l)
        inst[r["instance_id"]] = r
    res = []
    for c in chosen:
        gate(f"analyse:{c['instance']}")
        rec = {k: c[k] for k in ("instance", "repo", "submission", "split", "case", "broken", "key")}
        try:
            t = json.load(open(c["file"]))
        except (OSError, ValueError) as e:
            rec.update(cls="d", reason=f"trajectory not readable as JSON: {e}"[:200]); res.append(rec); continue
        st, info = steps_of(t)
        rec["format"] = "SWE-agent .traj" if isinstance(t, dict) and t.get("trajectory") else "messages"
        rec["swe_agent_version"] = info.get("swe_agent_version") or info.get("mini_version")
        rec["exit_status"] = info.get("exit_status")
        rec["steps"] = len(st)
        pf = patch_files(info.get("submission") or "")
        rec["patch_files"] = pf
        repo_pf = [f for f in pf if not SCRATCH.search(f)]
        edits, unknown, own, kinds = [], [], set(), {}
        for k, (cmd, obs, state) in enumerate(st):
            f, kind = edit_target(cmd, state)
            kinds[k] = kind
            if kind is None:
                continue
            if kind in ("create", "shell") and f and f not in repo_pf:
                own.add(f)
            if f is None:
                unknown.append((k, kind, cmd[:120]))
            elif f in repo_pf or any(f.endswith("/" + x) or x.endswith("/" + f) for x in repo_pf):
                edits.append((k, kind, f))
        rec["edits"] = len(edits)
        rec["last_edit"] = edits[-1][0] if edits else None
        rec["last_edit_kind"] = edits[-1][1] if edits else None
        later_unknown = [u for u in unknown if rec["last_edit"] is None or u[0] > rec["last_edit"]]
        rec["unresolved_edits_after"] = later_unknown[:5]
        base = (inst.get(c["instance"]) or {}).get("base_commit")
        broken = c["broken"]
        files = {}
        for b in broken:
            files[b] = b.split("::", 1)[0] if "::" in b else test_file_of(c["repo"], base, b)
        rec["broken_files"] = files
        start = (rec["last_edit"] + 1) if rec["last_edit"] is not None else 0
        tests, scripts_after = [], []
        for k in range(start, len(st)):
            cmd, obs, _ = st[k]
            if kinds.get(k) in ("create", "str_replace", "insert", "undo_edit", "edit"):
                continue   # an editor action: its text is file content, not a command
            tcs, scr = test_cmds(cmd, own)
            scripts_after += [(k, s) for s in scr]
            for tc in tcs:
                bf = set()
                for b, f in files.items():
                    fl = f if isinstance(f, list) else [f]
                    if any(f2 and any(t == f2 or t.startswith(f2 + "::") or f2.endswith(t) or t.endswith(f2) for t in tc["targets"]) for f2 in fl):
                        bf.add(b)
                whole = not tc["targets"]
                stat = {b: status_in(obs, b) for b in broken}
                tests.append({"step": k, **tc, "targets_broken_file": sorted(bf), "whole_suite": whole,
                              "status": {b: s for b, s in stat.items() if s}, "truncated": bool(TRUNC.search(obs)),
                              "obs_chars": len(obs), "summary": (re.findall(r"=+ .*(?:passed|failed|error).* =+|tests finished:.*|Ran \d+ tests?.*|^(?:OK|FAILED \(.*\))$", obs, re.M) or [""])[-1][:160]})
        rec["tests_after"] = tests
        rec["own_scripts_after"] = scripts_after[:10]
        # classification
        failed = [t for t in tests if any(s == "failed" for s in t["status"].values())]
        covered = [t for t in tests if t["targets_broken_file"] or t["whole_suite"] or t["status"]]
        if rec["last_edit"] is None:
            rec.update(cls="d", reason="no edit to a file of the submitted patch could be located (edits through shell "
                                        f"commands: {len(unknown)})" if unknown else "no edit to a file of the submitted patch found")
        elif later_unknown and not tests:
            rec.update(cls="d", reason=f"{len(later_unknown)} shell command(s) after the last located edit may edit files")
        elif not tests:
            rec.update(cls="a", reason="no test command after the last edit"
                       + (f" (ran its own scripts: {', '.join(sorted({s for _, s in scripts_after}))[:100]})" if scripts_after else ""))
        elif failed:
            rec.update(cls="c", reason=f"step {failed[-1]['step']}: broken test(s) failed in the output: "
                       + ", ".join(b for b, s in failed[-1]["status"].items() if s == "failed")[:200]
                       + f"; exit status: {rec['exit_status']}")
        elif covered:
            t = covered[-1]
            why = ("output truncated" if t["truncated"] else
                   "whole-suite run without a per-test result for the broken tests" if t["whole_suite"] and not t["status"] else
                   "broken test's file targeted, but the output shows no result for it" if not t["status"] else
                   "broken test named in the output without a clear pass or fail")
            rec.update(cls="d", reason=f"step {t['step']}: {why}")
        else:
            rec.update(cls="b", reason="test commands after the last edit target other tests only")
        res.append(rec)
        print(time.strftime("%H:%M:%S"), "analysed", c["instance"], c["submission"][:30], rec["cls"], flush=True)
    return res


# --------------------------------------------------------------------------------------------- 4 tools on (b)

def rows(name):
    p = os.path.join(SWE, name)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def tools_for(rec):
    key = (rec["instance"], rec["submission"], str(rec["case"]))
    out = {}
    for name, f in (("Proviso v2.3", "eval-v2.3.jsonl"), ("NameRTS", "eval_namerts.jsonl")):
        R = rows(f)
        r = next((x for x in R if (x.get("instance"), x.get("submission"), str(x.get("case"))) == key), None)
        if not r:   # an error row has no submission: match it by instance and case
            e = next((x for x in R if "error" in x and (x.get("instance"), str(x.get("case"))) == (key[0], key[2])), None)
            out[name] = f"B3 error: {str(e['error'])[:80]}" if e else "no B3 row"
            continue
        if "error" in r:
            out[name] = f"B3 error: {str(r['error'])[:80]}"
            continue
        rep = r.get("reproduced") or []
        if not rep:
            out[name] = "broken tests not reproduced in B3"
            continue
        miss = set(r.get("missed") or [])
        out[name] = f"selects {len([b for b in rep if b not in miss])} of {len(rep)} reproduced broken tests" + \
                    (f" (misses {', '.join(sorted(miss))[:120]})" if miss else "")
    return out


# --------------------------------------------------------------------------------------------- 5 write

def write(inv, res):
    L = ["# B3 extension: can the agents' trajectories say whether they ran the tests their patch broke?", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/traj_feasibility.py` (read-only: no test "
         "run, B3 not started). Store: the public `swe-bench-submissions` bucket over HTTPS (no credentials), `trajs/` beside "
         "`logs/`; mini-swe-agent submissions under `bash-only/`. The submitted patch is read from each trajectory "
         "(`info.submission`); B3's own patch files are not on this PC.", "",
         "## 1. Trajectories per submission (our cases)", "",
         "| Split / submission | Our cases | Trajectory found for | Format | Size of those trajectories | Notes |",
         "|---|---|---|---|---|---|"]
    order = sorted(inv.values(), key=lambda r: (r["submission"] not in FIRST, not is_mini(r["submission"]), -r["cases"], r["submission"]))
    usable_cases, usable_bytes = 0, 0
    for r in order:
        fmt = "; ".join(f"{k} ({v})" for k, v in r.get("formats", {}).items()) or "-"
        note = ("no trajs/ prefix" + (f"; metadata.yaml trajs: {r.get('metadata_trajs')}" if r.get("metadata_trajs") else "")
                if not r.get("prefix") else f"`{r['prefix']}`")
        L.append(f"| {r['split']}/{r['submission']} | {r['cases']} | {r.get('with_traj', 0)} | {fmt} | "
                 f"{r.get('traj_bytes', 0) / 1e6:.1f} MB | {note} |")
        if r.get("with_traj") and any("SWE-agent" in k or "mini" in k for k in r.get("formats", {})):
            usable_cases += r["with_traj"]; usable_bytes += r.get("traj_bytes", 0)
    tot = sum(r["cases"] for r in inv.values())
    have = sum(r.get("with_traj", 0) for r in inv.values())
    L += ["", f"Of {tot} cases, {have} have a trajectory in the store; {usable_cases} in a format this parser reads "
          f"(SWE-agent `.traj` or mini-swe-agent messages), {usable_bytes / 1e9:.2f} GB.", "",
          f"## 2-3. {len(res)} cases parsed and classified", "",
          "Classes: (a) no test command after the last edit; (b) tested, no broken test among the tests run; (c) a broken "
          "test ran and failed and the agent still submitted; (d) cannot tell.", "",
          "| Case | Submission | Steps | Last edit (step, how) | Test commands after it | Broken tests seen (status) | Class | Reason |",
          "|---|---|---|---|---|---|---|---|"]
    for r in res:
        tc = r.get("tests_after") or []
        cmds = "<br>".join(f"{t['step']}: `{t['cmd'][:70]}`" + (f" → {', '.join(t['targets'][:2])}" if t["targets"] else " (no targets)")
                           for t in tc[:4]) + (f"<br>(+{len(tc) - 4} more)" if len(tc) > 4 else "")
        seen = "; ".join(f"{b.split('::')[-1][:40]}: {s}" for t in tc for b, s in t["status"].items())[:200] or "none"
        L.append(f"| {r['instance']} #{r['case']} | {r['submission'][:34]} | {r.get('steps', '')} | "
                 f"{r.get('last_edit', '')} ({r.get('last_edit_kind') or '-'}) | {cmds or 'none'} | {seen} | ({r['cls']}) | {r['reason'][:160]} |")
    cnt = collections.Counter(r["cls"] for r in res)
    L += ["", "Counts: " + ", ".join(f"({k}) {cnt.get(k, 0)}" for k in "abcd") + ".", "",
          "## 4. Group (b): do the tools select the broken tests on that patch? (existing B3 rows)", ""]
    bs = [r for r in res if r["cls"] == "b"]
    if bs:
        L += ["| Case | Submission | Broken tests | Proviso v2.3 | NameRTS |", "|---|---|---|---|---|"]
        for r in bs:
            t = tools_for(r)
            L.append(f"| {r['instance']} #{r['case']} | {r['submission'][:34]} | {len(r['broken'])} | {t['Proviso v2.3']} | {t['NameRTS']} |")
    else:
        L.append("No case in group (b).")
    unres = sum(1 for r in res if r.get("unresolved_edits_after"))
    trunc = sum(1 for r in res if any(t["truncated"] for t in r.get("tests_after") or []))
    nolast = sum(1 for r in res if r.get("last_edit") is None)
    L += ["", "## 5. Reliability and effort", "",
          f"- Edits located in {len(res) - nolast} of {len(res)} cases. Editor commands (`edit N:M` on the open file, "
          "`str_replace_editor`) are exact; edits through shell commands (`sed -i`, redirections, heredocs, Python writing "
          f"files) are matched by pattern and their target is not always readable: {unres} cases have such commands after "
          "the last located edit.",
          "- Test commands are recognised by pattern in free text (pytest, `python -m pytest/unittest`, tox, runtests, "
          "bin/test, a direct `python` run of a test file); a test run inside a Python one-liner or a script the agent wrote "
          "is not recognised, and scratch scripts named test_*.py are counted as test-file runs.",
          f"- Outputs: {trunc} cases have a truncated output in a test command after the last edit. A broken test counts as "
          "seen only if its name appears in that output; quiet runs (dots only) and summaries give no per-test result, "
          "which puts such cases in (d).",
          "- sympy's broken tests are bare function names; their file is looked up in the repository clone at the base "
          "commit (git grep), and a name defined in several files stays ambiguous.",
          "- (c) needs care: `submitted (exit_cost)` is an automatic submission when the agent ran out of budget, not a "
          "decision to submit a failing patch; the exit status is given in each reason.", ""]
    per = [r for r in res if r.get("steps")]
    L += [f"- Effort for all usable cases ({usable_cases}): download {usable_bytes / 1e9:.2f} GB from the public store; parsing "
          f"takes seconds per case; the share in (d) here ({cnt.get('d', 0)} of {len(res)}) needs reading by hand, a few "
          "minutes each. No test runs are needed for classes (a) to (c); (b) uses the existing B3 rows.", ""]
    open(os.path.join(SWE, "TRAJ_FEASIBILITY.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:30]))


def main():
    a = sys.argv[1:] or ["all"]
    os.makedirs(CACHE, exist_ok=True)
    inv = inventory()
    if a[0] in ("all", "analyse", "write"):
        chosen = fetch(choose(inv))
        res = analyse(chosen)
        jdump(res, os.path.join(CACHE, "analysis.json"))
        write(inv, res)


if __name__ == "__main__":
    main()
