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

Two configurations (PLAN.md 11a): "default" (primary) and "no-dep-files" (dependency-file detection off: the
plugin's --no-impacted-dep-files, this command's --no-dep-files). Every row carries `config`.

  python impacted.py run BENCH PROJECT [--config default|no-dep-files] [--limit N] [--ids ID...]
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
            if r.get("machine") == "cloud"}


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
    PL.git(tree, "add", "-A", "--", ".", ":(exclude).dc-engine", ":(exclude).tdad", check=True)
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
        run(a[1], a[2], lim, ids, cfg)
    else:
        sys.exit(__doc__)
