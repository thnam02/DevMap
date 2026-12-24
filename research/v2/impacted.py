"""impacted.py (user, 2026-12-20; PLAN.md section 11): the pytest-impacted baseline (static import graph), selection
only, scored from each pair's stored data exactly as the other tools (b1.score, visible rule). No stored row is
changed: rows go to results/impacted/rows.jsonl, one per pair, machine="cloud".

pytest-impacted runs from its own selection-only environment (IMPACTED_VENV, default ~/proviso-work/v2/impacted/venv:
pytest-impacted==0.47.3, the latest release on 2026-12-20, no Rust extension; it reads source files only and never
imports the project) through its standalone `impacted-tests` command, `--backend python`, every other option at its
default, `--module` and `--tests-dir` from results/impacted/settings.json (decided from each project's layout only).

How the change is given (commit pairs, B1 and held-out): in a tree of its own the scenario's state is made as the other
tools saw it (S: b1.apply_source, the commit's non-test changes on P; F: b1.apply_full, the whole commit on P), then
committed on top of P, and pytest-impacted runs in branch mode with P as the base. The changed files it reports
(its own find_impacted_files_in_repo) are compared with the stored diff on every pair; on the first 3 pairs of a
benchmark a difference stops the run. Its selected test files are expanded to the universe tests in those files.
A pytest-impacted error, or no result, counts as did_not_run (never the full suite).

How the change is given (B1b and B3, 2026-12-23; PLAN.md 11: "reversed fixes and agent patches are applied to the
working tree and use its unstaged mode"): each instance's or case's tree state is re-created from stored data as
namerts_isolation.py does for NameRTS, in trees of impacted's own (PL.WORK/trees/impacted-b1b, impacted-b3), and the
change is left in the working tree, not committed; pytest-impacted runs with `--git-mode unstaged` (its staged,
unstaged and untracked files against HEAD) and every other option as above (settings.json keys b1b/REPO, b3/REPO).
  B1b (scenario R, every counted ok instance of the repo): the map's fixed commit F (rescore_v232._fetch_commit, else
      _fixed_commit; no install), the reference fix's source part reversed (b1b.reverse); stored diff = the files of
      that source part; scored with the map's universe, plain times and R's failing tests, no reference set.
  B3 (scenario A, every stored ok case of the repo): the base commit + reference tests, committed as b3.base_tree does
      but not installed (checked against the stored base commit), the agent patch as b3.run_case_once strips it
      (reference test files dropped, SWE-bench install edits removed), applied by b3.apply_forward; stored diff = the
      patch's files (binary files left out, as applied); scored with the row's universe (checked), failing tests and
      edited test files, visible.annotate_new, b3.session_visible for a session failure, b3.summary.
No SWE environment is used or changed. The changed-files check and the 3-pair stop rule are per benchmark and
configuration, as for B1. A failure of our own harness (tree, patch) writes a row with `harness_error`, which is
retried on the next run (not a done key); the tree is left clean at its base after every case.

Two configurations (PLAN.md 11a): "default" (primary) and "no-dep-files" (dependency-file detection off: the
plugin's --no-impacted-dep-files, this command's --no-dep-files). Every row carries `config`.

  python impacted.py run BENCH PROJECT [--config default|no-dep-files] [--limit N] [--ids ID...]
                                     (BENCH b1b / b3: PROJECT is the SWE repo, e.g. sympy__sympy; ids are full
                                      instance ids / case ids)
  python impacted.py summary          results/impacted/SUMMARY.md"""
from __future__ import annotations

import hashlib
import json
import os
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
from dc_engine import impact as I  # noqa: E402

VENV = os.environ.get("IMPACTED_VENV") or os.path.join(os.environ.get("PROVISO_WORK") or
                                                       os.path.expanduser("~/proviso-work/v2"), "impacted", "venv")
OUT = os.path.join(HERE, "results", "impacted")
ROWS = os.path.join(OUT, "rows.jsonl")
SETTINGS = os.path.join(OUT, "settings.json")
VERSION, WHEEL_SHA256 = "0.47.3", "2e6a6ddac30d29d1ae1a9cde9e66d2c10cc1fbc05db1f62d7e60b27400bf1f1a"
GIT_ID = ["-c", "user.name=impacted-scenario", "-c", "user.email=impacted@localhost"]
CHECK_PAIRS = 3
CONFIGS = {"default": [], "no-dep-files": ["--no-dep-files"]}

CHANGED = r'''
import json, sys
from pytest_impacted.git import find_impacted_files_in_repo
print(json.dumps(find_impacted_files_in_repo(sys.argv[1], "branch", sys.argv[2]) or []))
'''


def tool_info():
    py = os.path.join(VENV, "bin", "python")
    v = subprocess.run([py, "-c", "import importlib.metadata as m, importlib.util as u; "
                        "print(m.version('pytest-impacted'), u.find_spec('pytest_impacted_rs') is not None)"],
                       capture_output=True, text=True).stdout.split()
    if not v or v[0] != VERSION or v[1] != "False":
        raise SystemExit(f"pytest-impacted environment is not {VERSION} without the Rust extension: {v}")
    return {"name": "pytest-impacted", "version": VERSION, "wheel_sha256": WHEEL_SHA256, "rust_extension": False,
            "backend": "python", "env": VENV}


def rows_of(bench, project):
    """The project's counted rows, in Track F's order (trackf.items: the rows every tool's table uses), one per pair;
    b1 / the held-out run configured for the project as there (trackf.setup)."""
    import trackf as T
    T.setup(bench, project)
    out, seen = [], set()
    for b, p_, i, sc, r, st in T.items():
        if b == bench and p_ == project and i not in seen:
            seen.add(i)
            out.append(r)
    return out


def done_keys():
    if not os.path.exists(ROWS):
        return set()
    return {(r["bench"], r["project"], r["id"], r.get("config", "default")) for r in map(json.loads, open(ROWS))
            if r.get("machine") == "cloud" and "harness_error" not in r}


def select(tree, base, st, config="default"):
    """(test files relative to the tree, changed files it reports, seconds, error)"""
    py, cli = os.path.join(VENV, "bin", "python"), os.path.join(VENV, "bin", "impacted-tests")
    args = [cli, "--root-dir", tree, "--module", st["module"], "--git-mode", "branch", "--base-branch", base,
            "--backend", "python"] + CONFIGS[config] + (["--tests-dir", st["tests_dir"]] if st.get("tests_dir") else [])
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "VIRTUAL_ENV"))}
    t = time.time()
    r = subprocess.run(args, capture_output=True, text=True, cwd=tree, env=env, timeout=3600)
    secs = round(time.time() - t, 2)
    ch = subprocess.run([py, "-c", CHANGED, tree, base], capture_output=True, text=True, cwd=tree, env=env)
    try:
        changed = sorted(json.loads(ch.stdout.strip().splitlines()[-1]))
    except Exception:  # noqa: BLE001
        changed = None
    if r.returncode != 0:
        return None, changed, secs, f"exit {r.returncode}: {(r.stderr or '')[-600:]}"
    files = []
    for ln in r.stdout.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        # real paths on both sides: the tool prints resolved paths (on the cloud /home/thnam is a symlink)
        p = os.path.relpath(os.path.realpath(ln), os.path.realpath(tree)) if os.path.isabs(ln) else ln
        files.append(p)
    return sorted(set(files)), changed, secs, None


def commit_state(tree):
    # the scenario's own files only: not the harness's (.dc-engine: b1.affected's state; .tdad), which PL.reset keeps
    # (user, 2026-12-24) the exclusion is done by unstaging, not by an exclude pathspec: git refuses a pathspec that
    # names a path the project's .gitignore ignores (held-out urllib3 ignores .dc-engine: exit 1 in both its jobs);
    # the commit's content is the same as before for every other project
    PL.git(tree, "add", "-A", "--", ".", check=True)
    PL.git(tree, "rm", "--cached", "-r", "-q", "--ignore-unmatch", "--", ".dc-engine", ".tdad", check=True)
    subprocess.run(["git", *GIT_ID, "-C", tree, "commit", "-q", "--no-verify", "--allow-empty", "-m", "scenario"],
                   check=True, capture_output=True)


def run(bench, project, limit=None, ids=None, config="default"):
    info = tool_info()
    st = (json.load(open(SETTINGS)).get(f"{bench}/{project}") if os.path.exists(SETTINGS) else None)
    if not st:
        raise SystemExit(f"no settings for {bench}/{project} in {SETTINGS} (decided from the layout first)")
    rows = rows_of(bench, project)
    if ids:
        rows = [r for r in rows if r["id"][:12] in {i[:12] for i in ids}]
    if limit:
        rows = rows[:limit]
    done, os_ = done_keys(), os.makedirs(OUT, exist_ok=True)
    checked = sum(1 for r in (map(json.loads, open(ROWS)) if os.path.exists(ROWS) else [])
                  if r.get("bench") == bench and r.get("config", "default") == config
                  and r.get("changed_files_check") is not None)
    for r in rows:
        p, c = r["parent"], r["id"]
        if (bench, project, c, config) in done:
            continue
        d = os.path.join(PL.WORK, "b1", c[:12])
        cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        rec = {"bench": bench, "project": project, "id": c, "parent": p, "machine": "cloud", "config": config,
               "host": socket.gethostname(), "tool": info, "settings": st, "rows_from": "stored row (status ok)",
               "note": "selection seconds indicative only, not for any timing table (PLAN.md 11)"}
        if not cov or not base or (cov.get("__base__") or {}).get("commit") != p:
            rec["error"] = "no usable saved map / base outcomes at P"
            _write(rec)
            continue
        plain = {k: tt for k, (ok_, tt) in base.items()}
        universe = PL.universe_of(cov, PL.failing(base))
        tree = PL.make_tree("impacted", p)
        mism = []
        for sc in ("S", "F"):
            if sc not in r or r[sc].get("timeout") or "failing" not in r[sc]:
                continue
            b1.to_parent(tree, p)
            if sc == "S":
                stored = sorted(b1.apply_source(tree, p, c))
                edited = []
            else:
                b1.apply_full(tree, p, c)
                stored = sorted(f for _, f in b1._changed(tree, p, c))
                edited = [f for f in stored if I._is_test_path(f) and f.endswith(".py")]
            ref, _ = b1.affected(tree, cov, universe)
            commit_state(tree)
            files, changed, secs, err = select(tree, p, st, config)
            same = changed is not None and set(changed) == set(stored)
            if not same:
                mism.append(sc)
            e = {"changed_files_tool": changed, "changed_files_stored": stored, "changed_files_equal": same}
            truth = set(r[sc]["failing"])
            if err or files is None:
                e["impacted"] = {"error": err or "no result", "did_not_run": True, "selection_s": secs}
            else:
                sel = {n for n in universe if n.split("::", 1)[0] in set(files)}
                sc_out = {"tools": b1.score({"impacted": sel}, {"impacted": {"selection_s": secs, "files": len(files),
                                                                             "selected_files": files}},
                                            universe, plain, truth, ref, edited)}
                import visible
                visible.annotate_sc(sc_out, lambda t: {"impacted": files})
                e["impacted"] = sc_out["tools"]["impacted"]
                e["visible_rule"] = sc_out.get("visible_rule")
            tools = r[sc].get("tools") or {}
            e["beside"] = {t: {k: (tools.get(t) or {}).get(k) for k in ("selected", "files", "time_share")}
                           for t in ("testmon", "ekstap", "namerts", "proviso") if isinstance(tools.get(t), dict)}
            e["failing"] = sorted(truth)
            e["universe"] = len(universe)
            rec[sc] = e
        b1.to_parent(tree, p)
        rec["changed_files_check"] = not mism
        rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        _write(rec)
        checked += 1
        print(time.strftime("%H:%M:%S"), bench, project, c[:12],
              {sc: ((rec[sc]["impacted"].get("selected"), len(rec[sc]["impacted"].get("missed_visible") or []))
                    if "selected" in rec[sc]["impacted"] else "did not run") for sc in ("S", "F") if sc in rec},
              "changed files equal" if not mism else f"CHANGED FILES DIFFER {mism}", flush=True)
        if mism and checked <= CHECK_PAIRS:
            raise SystemExit(f"STOP: on check pair {checked} of {bench} the changed files pytest-impacted reports "
                             f"differ from the stored diff ({mism}); see {ROWS}")


CHANGED_UNSTAGED = r'''
import json, sys
from pytest_impacted.git import find_impacted_files_in_repo
print(json.dumps(find_impacted_files_in_repo(sys.argv[1], "unstaged", None) or []))
'''


def select_unstaged(tree, st, config="default"):
    """As select, in unstaged mode (B1b, B3): the change is the working tree's against HEAD (staged, unstaged and
    untracked files, as pytest-impacted's unstaged mode reads them). (test files, changed files it reports, s, error)"""
    py, cli = os.path.join(VENV, "bin", "python"), os.path.join(VENV, "bin", "impacted-tests")
    args = [cli, "--root-dir", tree, "--module", st["module"], "--git-mode", "unstaged",
            "--backend", "python"] + CONFIGS[config] + (["--tests-dir", st["tests_dir"]] if st.get("tests_dir") else [])
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "VIRTUAL_ENV"))}
    t = time.time()
    r = subprocess.run(args, capture_output=True, text=True, cwd=tree, env=env, timeout=3600)
    secs = round(time.time() - t, 2)
    ch = subprocess.run([py, "-c", CHANGED_UNSTAGED, tree], capture_output=True, text=True, cwd=tree, env=env)
    try:
        changed = sorted(json.loads(ch.stdout.strip().splitlines()[-1]))
    except Exception:  # noqa: BLE001
        changed = None
    if r.returncode != 0:
        return None, changed, secs, f"exit {r.returncode}: {(r.stderr or '')[-600:]}"
    files = []
    for ln in r.stdout.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        p = os.path.relpath(os.path.realpath(ln), os.path.realpath(tree)) if os.path.isabs(ln) else ln
        files.append(p)
    return sorted(set(files)), changed, secs, None


def _use(bench, repo):
    """pipeline's project settings for a SWE repository under B1b's / B3's own work folder (b1b-<repo>, b3-<repo>), as
    b1b.configure / b3.configure set them, without their interpreter, environment lock or noslow setting: pytest-impacted
    runs no project code and uses no SWE environment (only the stored data under PL.WORK and the repository clone)."""
    import b1b as B
    import swe_eval as E
    import swe_probe as P
    pkg, targets = E.LAYOUT[repo]
    name = f"{bench}-{repo}"
    PL.REPOS[name] = {"url": P.repo_clone(repo), "commit": None, "pkg": pkg, "targets": targets, "mutate": None,
                      "test_dirs": targets[0], "pythonpath": B.SRC_LAYOUT.get(repo, []), "pytest_args": [],
                      "before_test": "", "nr_repo": repo.split("__", 1)[1], "pip": []}
    PL.use(name)


def _settings(bench, project):
    st = (json.load(open(SETTINGS)).get(f"{bench}/{project}") if os.path.exists(SETTINGS) else None)
    if not st:
        raise SystemExit(f"no settings for {bench}/{project} in {SETTINGS} (decided from the layout first)")
    return st


def _checked(bench, config):
    return sum(1 for r in (map(json.loads, open(ROWS)) if os.path.exists(ROWS) else [])
               if r.get("bench") == bench and r.get("config", "default") == config
               and r.get("changed_files_check") is not None)


def _scenario(tree, st, config, stored, universe, truth, tools_stored, score_as):
    """One scenario's entry: the change already in the working tree. score_as(sel, extra, files) -> (tool entry,
    visible_rule, extra fields)."""
    files, changed, secs, err = select_unstaged(tree, st, config)
    same = changed is not None and set(changed) == set(stored)
    e = {"changed_files_tool": changed, "changed_files_stored": stored, "changed_files_equal": same}
    if err or files is None:
        e["impacted"] = {"error": err or "no result", "did_not_run": True, "selection_s": secs}
    else:
        sel = {n for n in universe if n.split("::", 1)[0] in set(files)}
        entry, vr, more = score_as(sel, {"selection_s": secs, "files": len(files), "selected_files": files}, files)
        e["impacted"] = entry
        e["visible_rule"] = vr
        e.update(more)
    e["beside"] = {t: {k: (tools_stored.get(t) or {}).get(k) for k in ("selected", "files", "time_share")}
                   for t in ("testmon", "ekstap", "namerts", "proviso") if isinstance(tools_stored.get(t), dict)}
    e["failing"] = sorted(truth)
    e["universe"] = len(universe)
    return e, same


def _finish(rec, sc, same, checked, bench):
    rec["changed_files_check"] = same
    rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    _write(rec)
    e = rec[sc]["impacted"]
    print(time.strftime("%H:%M:%S"), bench, rec["project"], rec["id"],
          {sc: (e.get("selected"), len(e.get("missed_visible") or [])) if "selected" in e else "did not run"},
          "changed files equal" if same else f"CHANGED FILES DIFFER {[sc]}", flush=True)
    if not same and checked <= CHECK_PAIRS:
        raise SystemExit(f"STOP: on check pair {checked} of {bench} the changed files pytest-impacted reports "
                         f"differ from the stored diff ([{sc!r}]); see {ROWS}")


def run_b1b(repo, limit=None, ids=None, config="default"):
    """B1b, scenario R: every counted ok instance of `repo` (status ok, inclusion rule; as namerts_isolation.b1b_ids,
    without its NameRTS filter). The tree at the map's fixed commit F (rescore_v232._fetch_commit, else _fixed_commit:
    no install), the reference fix's source part reversed in the working tree (b1b.reverse, not committed), pytest-
    impacted in unstaged mode; scored as namerts_isolation.b1b_one (universe, plain times, R's failing tests, no
    reference set)."""
    import rescore_v232 as RS
    import visible
    import swe_probe as P
    info, st = tool_info(), _settings("b1b", repo)
    B = RS._b1b()
    meta, rows = P.load_instances(), B.rows()
    todo = sorted(i for i, r in rows.items() if r.get("status") == "ok" and (r.get("inclusion") or {}).get("included")
                  and r.get("repo") == repo)
    if ids:
        todo = [i for i in todo if i in set(ids)]
    if limit:
        todo = todo[:limit]
    _use("b1b", repo)
    done, os_ = done_keys(), os.makedirs(OUT, exist_ok=True)
    checked = _checked("b1b", config)
    for i in todo:
        if ("b1b", repo, i, config) in done:
            continue
        r, x = rows[i], meta[i]
        rec = {"bench": "b1b", "project": repo, "id": i, "version": r.get("version"), "machine": "cloud",
               "config": config, "host": socket.gethostname(), "tool": info, "settings": st,
               "rows_from": "stored row (status ok, counted)",
               "note": "selection seconds indicative only, not for any timing table (PLAN.md 11)"}
        R = r.get("R") or {}
        if R.get("timeout") or "failing" not in R:
            rec["error"] = "stored scenario R has no failing-test record (timeout or missing)"
            _write(rec)
            continue
        d = os.path.join(PL.WORK, "b1b", i)
        cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        if not cov or not base:
            rec["error"] = "no usable saved map / base outcomes at F"
            _write(rec)
            continue
        universe = set(PL.universe_of(cov, PL.failing(base)))
        plain = {k: tt for k, (ok_, tt) in base.items()}
        truth = set(R.get("failing") or [])
        tree = os.path.join(PL.WORK, "trees", "impacted-b1b")
        want = (cov.get("__base__") or {}).get("commit", "")
        try:
            fc = (RS._fetch_commit(tree, P.repo_clone(repo), want) or
                  RS._fixed_commit(tree, P.repo_clone(repo), x))
            if fc != want:
                raise RuntimeError(f"fixed commit {fc[:10]} is not the map's {want[:10]}")
            stored = B.reverse(tree, fc, B.source_part(x["patch"]))
        except Exception as ex:  # noqa: BLE001  (our harness, not the tool: retried on the next run)
            rec["harness_error"] = repr(ex)[-1500:]
            _write(rec)
            if os.path.isdir(os.path.join(tree, ".git")):
                PL.reset(tree)
            print(time.strftime("%H:%M:%S"), "b1b", repo, i, "harness error:", rec["harness_error"][-300:], flush=True)
            continue

        def score_as(sel, extra, files):
            out = {"tools": b1.score({"impacted": sel}, {"impacted": extra}, universe, plain, truth, {})}
            visible.annotate_sc(out, lambda t_: {"impacted": files})
            return out["tools"]["impacted"], out.get("visible_rule"), {}
        try:
            e, same = _scenario(tree, st, config, stored, universe, truth, R.get("tools") or {}, score_as)
        finally:
            b1.to_parent(tree, fc)
        rec["R"] = e
        checked += 1
        _finish(rec, "R", same, checked, "b1b")


def _b3_base(m, name):
    """b3.base_tree's tree without its install (pytest-impacted reads source only): the base commit + the reference
    tests, committed with b1b.git's identity and the base commit's date (so the same commit as the stored base), in
    a tree of its own (PL.WORK/trees/NAME). Returns (tree, commit)."""
    import b1b
    import swe_probe as P
    src = P.repo_clone(m["instance_id"].rsplit("-", 1)[0])
    P.ensure_commit(src, m["base_commit"])
    tree = os.path.join(PL.WORK, "trees", name)
    if not os.path.isdir(os.path.join(tree, ".git")):
        os.makedirs(os.path.dirname(tree), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, tree], check=True)
    b1b.git(tree, "fetch", "-q", src, m["base_commit"], check=False)
    PL.plain_checkout(tree, m["base_commit"])
    b1b.git(tree, "checkout", "-q", "-f", m["base_commit"])
    b1b.git(tree, "clean", "-q", "-fdx", "-e", ".dc-engine")
    if m.get("test_patch"):
        tp = m["test_patch"]
        b1b.git(tree, "apply", "-", inp=tp if tp.endswith("\n") else tp + "\n")
    b1b.git(tree, "add", "-A")
    when = b1b.git(tree, "log", "-1", "--format=%cI", m["base_commit"]).strip()
    keep = {k: os.environ.get(k) for k in ("GIT_AUTHOR_DATE", "GIT_COMMITTER_DATE")}
    os.environ.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    try:
        b1b.git(tree, "commit", "-q", "--allow-empty", "-m", f"{m['instance_id']}: base with the reference tests")
    finally:
        for k, v in keep.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    return tree, b1b.git(tree, "rev-parse", "HEAD").strip()


def run_b3(repo, limit=None, ids=None, config="default"):
    """B3, scenario A: every stored ok case of `repo` (b3_testmon_rerun.stored_rows, status ok; as
    namerts_isolation.run_b3, without its NameRTS filter). Per instance the base tree (_b3_base, checked against the
    stored base commit as namerts_isolation.run_b3 does), the stored base outcomes, map and universe (checked against
    the row); per case the agent patch as b3.run_case_once strips it (reference test files dropped, swe_install_edits
    removed), applied forward in the working tree (b3.apply_forward, not committed), pytest-impacted in unstaged mode;
    scored as namerts_isolation.run_b3 (row's failing tests and edited test files, visible.annotate_new,
    b3.session_visible for a session failure, b3.summary)."""
    import re
    import b3
    import b3_testmon_rerun as TM
    import namerts_isolation as NI
    import swe_eval as E
    import swe_install_edits as IE
    import swe_probe as P
    import visible
    info, st = tool_info(), _settings("b3", repo)
    stored_rows = TM.stored_rows()
    meta = P.load_instances()
    _use("b3", repo)
    done, os_ = done_keys(), os.makedirs(OUT, exist_ok=True)
    checked = _checked("b3", config)
    n = 0
    for x, cs in b3.cases():
        if x["repo"] != repo:
            continue
        cs = [c for c in cs if c["id"] in stored_rows and stored_rows[c["id"]][1].get("status") == "ok"]
        if ids:
            cs = [c for c in cs if c["id"] in set(ids)]
        cs = [c for c in cs if ("b3", repo, c["id"], config) not in done]
        if limit:
            cs = cs[:max(0, limit - n)]
        if not cs:
            continue
        n += len(cs)
        inst, m = x["instance"], meta[x["instance"]]
        head = {"bench": "b3", "project": repo, "instance": inst, "version": x.get("version"), "machine": "cloud",
                "config": config, "host": socket.gethostname(), "tool": info, "settings": st,
                "rows_from": "stored row (status ok)",
                "note": "selection seconds indicative only, not for any timing table (PLAN.md 11)"}
        old0 = stored_rows[cs[0]["id"]][1]
        try:
            tree, f = _b3_base(m, "impacted-b3")
            if f != old0.get("base_commit_tree"):
                if NI._listing(tree, f) != NI._BASE_TREES().get(old0.get("base_commit_tree")):
                    raise RuntimeError(f"base tree commit {f} differs from the stored {old0.get('base_commit_tree')}")
                head["base_tree_equal_but"] = ".dc-engine/ (recorder files in the stored commit)"
            d_old = os.path.join(PL.WORK, "b3", inst)
            base = {k: tuple(v) for k, v in PL.jload(os.path.join(d_old, "base_outcomes.json")).items()}
            cov = PL.jload(os.path.join(d_old, "covmap.json"))
            universe, _missing = b1.universe_at(cov, base, PL.failing(base), "plain")
            universe = set(universe)
            if len(universe) != old0.get("universe"):
                raise RuntimeError(f"universe {len(universe)} differs from the stored {old0.get('universe')}")
            plain = {k: tt for k, (ok_, tt) in base.items()}
        except Exception as ex:  # noqa: BLE001  (our harness, not the tool: retried on the next run)
            for c in cs:
                _write({**head, "id": c["id"], "harness_error": repr(ex)[-1500:],
                        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
            print(time.strftime("%H:%M:%S"), "b3", repo, inst, "harness error:", repr(ex)[-300:], flush=True)
            continue
        tp_files = set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", m.get("test_patch") or ""))
        for c in cs:
            fn, old = stored_rows[c["id"]]
            oldA = old.get("A") or {}
            rec = {**head, "id": c["id"], "rows_file": fn}
            if oldA.get("timeout") or "failing" not in oldA:
                rec["error"] = "stored scenario A has no failing-test record (timeout or missing)"
                _write(rec)
                continue
            try:
                agent, _ = E.without_files(b3.patch_text(c), tp_files)

                def base_text(p_):
                    p_ = os.path.join(tree, p_)
                    return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
                agent, _ = IE.strip(agent, inst.rsplit("-", 1)[0], m.get("version") or "", base_text)
                stored = b3._paths(IE.drop_binary(agent)[0])   # the files apply_forward writes (binary files left out)
                b3.apply_forward(tree, agent)
            except Exception as ex:  # noqa: BLE001
                b1.to_parent(tree, f)
                rec["harness_error"] = repr(ex)[-1500:]
                rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                _write(rec)
                print(time.strftime("%H:%M:%S"), "b3", repo, c["id"], "harness error:", repr(ex)[-300:], flush=True)
                continue
            truth = set(oldA.get("failing") or [])

            def score_as(sel, extra, files):
                e_ = b1.score({"impacted": sel}, {"impacted": extra}, universe, plain, oldA.get("failing") or [], {},
                              oldA.get("edited_test_files") or [])["impacted"]
                A = {k: v for k, v in oldA.items() if k not in ("tools", "visible_rule", "selections")}
                A["tools"] = {"impacted": e_}
                visible.annotate_new(A, {"impacted": files})
                if old.get("collect_failure") == "session":
                    b3.session_visible(A)
                return (A["tools"]["impacted"], A.get("visible_rule"),
                        {"b3": b3.summary(A, old["universe_s"], old["universe"]).get("impacted")})
            try:
                e, same = _scenario(tree, st, config, stored, universe, truth, oldA.get("tools") or {}, score_as)
            finally:
                b1.to_parent(tree, f)
            rec["A"] = e
            checked += 1
            _finish(rec, "A", same, checked, "b3")


def _write(rec):
    with open(ROWS, "a") as fh:
        fh.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"] and len(a) >= 3:
        lim = int(a[a.index("--limit") + 1]) if "--limit" in a else None
        ids = [x for x in a[a.index("--ids") + 1:] if not x.startswith("--")] if "--ids" in a else None
        cfg = a[a.index("--config") + 1] if "--config" in a else "default"
        if cfg not in CONFIGS:
            sys.exit(f"config: one of {sorted(CONFIGS)}")
        if a[1] == "b1b":
            run_b1b(a[2], lim, ids, cfg)
        elif a[1] == "b3":
            run_b3(a[2], lim, ids, cfg)
        else:
            run(a[1], a[2], lim, ids, cfg)
    else:
        sys.exit(__doc__)
