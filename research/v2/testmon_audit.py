"""(2026-12-05, user) Read-only audit: does a project's pytest configuration or the harness's arguments make pytest-testmon
deactivate its selection (-k, -m, --lf, a test named by node id, --testmon-noselect) or its recording (coverage.py,
a debugger)? For every B1 project, every B1b repository and the 6 held-out projects: the options as found (addopts in
the tree's pytest configuration, PYTEST_ADDOPTS, the harness's testmon arguments), testmon's own message from a
selection run on one stored pair (pipeline.testmon_select's command without -q, with a copy of the pair's testmon
database, on a scratch tree), and how many stored rows show testmon "all selected". Nothing stored is changed.

  python testmon_audit.py one KIND PROJECT      # one project (KIND b1, b1b, heldout); prints one JSON object
  python testmon_audit.py all                   # every project, each in its own process -> results/TESTMON_DEACTIVATED.json
"""
import configparser
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
RES = os.environ.get("RESCORE_RESULTS", os.path.join(HERE, "results"))
MAIN_PY = os.path.expanduser("~/proviso-work/venv/bin/python")
B1 = ["dask", "datasette", "loguru", "pvlib", "pygments", "pylint", "seaborn", "sphinx", "sqlalchemy", "sqlglot",
      "sympy", "xarray"]
B1B = ["mwaskom__seaborn", "pallets__flask", "pydata__xarray", "pylint-dev__pylint", "pytest-dev__pytest",
       "sphinx-doc__sphinx"]
HELDOUT = ["networkx", "boto3", "packaging", "urllib3", "s3transfer", "fsspec"]
FLAGS = {"-k": r"(^|\s)-k(\s|$|\S)", "-m": r"(^|\s)-m(\s|$)", "--lf": r"(^|\s)(--lf|--last-failed)(\s|$)",
         "node id": r"\.py::", "--testmon-noselect": r"--testmon-noselect", "--cov": r"(^|\s)--cov(\s|=|$)",
         "-p pytest_cov": r"pytest_cov"}


def rows_of(kind, p):
    if kind == "b1":
        fs = glob.glob(os.path.join(RES, "b1", p, "rows.w*.jsonl"))
    elif kind == "heldout":   # result rows; check rows (check mode) for a project without result rows yet
        sub = ["heldout", "check", "b1"] if os.environ.get("HELDOUT_CHECK") == "1" else ["heldout", "b1"]
        fs = glob.glob(os.path.join(RES, *sub, p, "rows.w*.jsonl"))
    else:
        fs = glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))
    rows = [json.loads(l) for f in fs for l in open(f) if l.strip()]
    if kind == "b1b":
        rows = [r for r in rows if r.get("repo") == p]
    return [r for r in rows if r.get("status") == "ok"]


def all_selected(rows):
    out = {}
    for sc in ("S", "F", "R"):
        rr = [r for r in rows if isinstance(r.get(sc), dict) and "tools" in r[sc]]
        if not rr:
            continue
        ran = [r for r in rr if "selected" in (r[sc]["tools"].get("testmon") or {})]
        al = [r["id"][:12] if "__" not in r["id"] else r["id"] for r in ran
              if r[sc]["tools"]["testmon"]["selected"] == (r[sc]["tools"].get("run_all") or {}).get("selected")]
        out[sc] = {"rows": len(rr), "testmon_ran": len(ran), "all_selected": len(al), "all_selected_ids": al[:20]}
    return out


def ini_addopts(tree):
    found = []
    f = os.path.join(tree, "pyproject.toml")
    if os.path.exists(f):
        try:
            import tomllib
            a = tomllib.load(open(f, "rb")).get("tool", {}).get("pytest", {}).get("ini_options", {}).get("addopts")
            if a is not None:
                found.append(["pyproject.toml", a if isinstance(a, str) else " ".join(a)])
        except Exception as e:  # noqa: BLE001
            found.append(["pyproject.toml", f"<unreadable: {type(e).__name__}>"])
    for name, sec in (("pytest.ini", "pytest"), ("tox.ini", "pytest"), ("setup.cfg", "tool:pytest")):
        f = os.path.join(tree, name)
        if os.path.exists(f):
            c = configparser.ConfigParser(interpolation=None, strict=False)
            try:
                c.read(f)
            except Exception as e:  # noqa: BLE001
                found.append([name, f"<unreadable: {type(e).__name__}>"])
                continue
            if c.has_option(sec, "addopts"):
                found.append([name, " ".join(c.get(sec, "addopts").split())])
    return found


def flags_in(text):
    return [k for k, rx in FLAGS.items() if re.search(rx, text)]


def run_selection(PL, tree, db, py):
    """pipeline.testmon_select's command, without -q; testmon's header line and its own status."""
    tmp = tempfile.mkdtemp(prefix="tm-audit-")
    out, stf = os.path.join(tmp, "c.json"), os.path.join(tmp, "s.json")
    made = os.path.join(tree, ".testmondata")
    if db:
        shutil.copy(db, made)
    args = [*PL._testmon_args(tree), *PL.CFG["pytest_args"], *PL.CFG["targets"]]
    cmd = [py, "-m", "pytest", "--co", "--testmon", "-p", "no:randomly", "-p", "collected",
           "--continue-on-collection-errors", *args]
    e = PL.env(tree, [PL.PLUG], COLLECTED_OUT=out, COLLECTED_TESTMON_OUT=stf)
    try:
        r = subprocess.run(cmd, cwd=tree, env=e, capture_output=True, text=True, timeout=3600)
        lines = (r.stdout + r.stderr).splitlines()
        sel = PL.jload(out)
        res = {"rc": r.returncode, "testmon_line": next((l for l in lines if l.startswith("testmon:")), None),
               "status": PL.jload(stf), "selected": None if sel is None else len(sel),
               "stored_db": bool(db), "harness_args": args, "pytest_addopts_env": e.get("PYTEST_ADDOPTS"),
               "tail": [l[:200] for l in lines[-2:]] if sel is None else None}
    except subprocess.TimeoutExpired:
        res = {"error": "timeout"}
    for f in (made, made + "-shm", made + "-wal"):
        if os.path.exists(f):
            os.remove(f)
    shutil.rmtree(os.path.join(tree, ".pytest_cache"), ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return res


def one(kind, p):
    sys.path.insert(0, HERE)
    rows = rows_of(kind, p)
    out = {"kind": kind, "project": p, "ok_rows": len(rows), "rows_all_selected": all_selected(rows),
           "rows_from": "check rows" if os.environ.get("HELDOUT_CHECK") == "1" else "result rows"}
    if kind == "heldout":
        import heldout_b1 as H
        b1 = H.register()
        import pipeline as PL
        b1.use(p)
        py = PL.PY
    elif kind == "b1":
        import b1
        import pipeline as PL
        b1.use(p)
        vp = os.path.join(W, "nrbench-venvs", p, "bin", "python")
        py = vp if os.path.exists(vp) else MAIN_PY
    else:
        import b1
        import b1b
        import pipeline as PL
    # the pair: the newest ok row whose pair folder still has its testmon database
    pair = None
    for r in sorted(rows, key=lambda r: -(r.get("rank") or 0)):
        if kind == "b1b":
            d = os.path.join(W, f"b1b-{p}", "b1b", r["id"])
        else:
            d = os.path.join(PL.WORK, "b1", r["id"][:12])
        if os.path.exists(os.path.join(d, "testmondata")):
            pair = (r, d)
            break
    if kind == "b1b":
        r = pair[0] if pair else (rows[-1] if rows else None)
        if r is None:
            out["error"] = "no ok row"
            return out
        py = os.path.join(W, "swe", "envs", f"{p}__{r['version']}", "bin", "python")
        b1b.configure(p, py)
        x = next(json.loads(l) for l in open(os.path.join(W, "swe", "instances.jsonl")) if json.loads(l)["instance_id"] == r["id"])
        src = PL.src_repo() if hasattr(PL, "src_repo") else None
        tree = os.path.join(W, "swe", "audit-tm", p)
        if not os.path.isdir(os.path.join(tree, ".git")):
            os.makedirs(os.path.dirname(tree), exist_ok=True)
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", PL.CFG["url"], tree], check=True)
        g = lambda *a, **k: subprocess.run(["git", "-C", tree, *a], capture_output=True, text=True, **k)  # noqa: E731
        g("checkout", "-q", "-f", x["base_commit"])
        g("clean", "-fdqx")
        g("apply", "-", input=x.get("test_patch") or "")
        g("apply", "-", input=x["patch"])
        g("apply", "-R", "-", input=b1b.source_part(x["patch"]))
        # files the install generates (b1.KEEP_ON_CLEAN, e.g. pytest's src/_pytest/_version.py), from B1b's own tree
        for k in getattr(b1, "KEEP_ON_CLEAN", []):
            have = os.path.join(W, "swe", "trees", p, k)
            if os.path.exists(have) and not os.path.exists(os.path.join(tree, k)):
                shutil.copy(have, os.path.join(tree, k))
        out["pair"] = {"id": r["id"], "scenario": "R (fix reversed on F)", "python": py}
    else:
        if pair is None:
            out["pair"] = None
            tree = None
        else:
            r, d = pair
            src = PL.src_repo()
            c = PL.git(src, "rev-parse", r["id"]).strip()
            par = PL.git(src, "rev-parse", c + "^").strip()
            tree = PL.make_tree("audit-tm", par)
            b1.use_targets(tree)
            b1.to_parent(tree, par)
            b1.apply_source(tree, par, c)
            out["pair"] = {"id": r["id"][:12], "rank": r.get("rank"), "scenario": "S", "python": py}
    if tree:
        PL.PY = py
        out["addopts"] = ini_addopts(tree)
        out["selection_run"] = run_selection(PL, tree, os.path.join(pair[1], "testmondata") if pair else None, py)
        text = " ".join(a for _, a in out["addopts"]) + " " + " ".join(out["selection_run"].get("harness_args") or []) \
            + " " + (out["selection_run"].get("pytest_addopts_env") or "")
        out["flags_found"] = flags_in(text)
        if kind != "b1b":
            PL.reset(tree)
    else:   # no stored pair yet: the project's own configuration at its source checkout
        repo = PL.src_repo()
        out["addopts"] = ini_addopts(repo)
        out["flags_found"] = flags_in(" ".join(a for _, a in out["addopts"]) + " " + " ".join(PL.CFG.get("pytest_args") or [])
                                      + " " + " ".join(PL.CFG.get("testmon_extra") or []))
        out["note"] = "no stored pair yet: configuration at the source checkout and the harness's arguments only"
    st = (out.get("selection_run") or {}).get("status") or {}
    msg = (out.get("selection_run") or {}).get("testmon_line") or st.get("message") or ""
    out["deactivated"] = ("deactivated" in msg) or (st.get("select") is False)
    return out


def main():
    if sys.argv[1] == "one":
        print(json.dumps(one(sys.argv[2], sys.argv[3]), default=str))
        return
    results = []
    for kind, names in (("b1", B1), ("b1b", B1B), ("heldout", HELDOUT)):
        for p in names:
            if kind == "heldout":
                hp = os.path.join(W, "heldout", p, "b1-venv", "bin", "python")
                py = hp if os.path.exists(hp) else MAIN_PY
            else:
                py = MAIN_PY
            env = {**os.environ, "PROVISO_WORK": W}
            env.pop("HELDOUT_CHECK", None)
            if kind == "heldout" and not glob.glob(os.path.join(RES, "heldout", "b1", p, "rows.w*.jsonl"))                     and glob.glob(os.path.join(RES, "heldout", "check", "b1", p, "rows.w*.jsonl")):
                env["HELDOUT_CHECK"] = "1"
            r = subprocess.run([py, os.path.abspath(__file__), "one", kind, p], capture_output=True, text=True,
                               timeout=7200, env=env)
            try:
                got = json.loads(r.stdout.strip().splitlines()[-1])
            except Exception:  # noqa: BLE001
                got = {"kind": kind, "project": p, "error": f"rc {r.returncode}: " + (r.stdout + r.stderr)[-600:]}
            results.append(got)
            print(kind, p, "deactivated" if got.get("deactivated") else "", got.get("error", "")[:200], flush=True)
            json.dump(results, open(os.path.join(RES, "TESTMON_DEACTIVATED.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
