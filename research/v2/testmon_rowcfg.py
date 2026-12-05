"""(2026-12-05, user) testmon audit, part 2. Per stored row: the pytest addopts at the row's own commit (B1/held-out: the pair's parent; B1b: the base commit) and
whether they hold an option that deactivates testmon's selection. Read-only (git show only).

  python testmon_rowcfg.py OUT.json   (results/TESTMON_ROWS_CONFIG.json)"""
import json, glob, subprocess, configparser, collections, re, sys, os, io
sys.path.insert(0, os.path.expanduser("~/proviso-dev/research/v2"))
import testmon_audit as TA
W = "/home/thnam/proviso-work/v2"
RES = os.path.expanduser("~/proviso-dev/research/v2/results")
def show(repo, c, fn):
    return subprocess.run(["git", "-C", repo, "show", f"{c}:{fn}"], capture_output=True, text=True, errors="replace").stdout
def addopts(repo, c):
    found = []
    s = show(repo, c, "pyproject.toml")
    if s:
        try:
            import tomllib
            a = tomllib.loads(s).get("tool", {}).get("pytest", {}).get("ini_options", {}).get("addopts")
            if a is not None:
                found.append(("pyproject.toml", a if isinstance(a, str) else " ".join(a)))
        except Exception:
            pass
    for name, sec in (("pytest.ini", "pytest"), ("tox.ini", "pytest"), ("setup.cfg", "tool:pytest")):
        s = show(repo, c, name)
        if s:
            cp = configparser.ConfigParser(interpolation=None, strict=False)
            try:
                cp.read_string(s)
            except Exception:
                continue
            if cp.has_option(sec, "addopts"):
                found.append((name, " ".join(cp.get(sec, "addopts").split())))
    return found
inst = {}
for l in open(W + "/swe/instances.jsonl"):
    x = json.loads(l); inst[x["instance_id"]] = x
srcrepo = {}
import b1, pipeline as PL
for p in TA.B1:
    b1.use(p); srcrepo[p] = PL.src_repo()
out = collections.defaultdict(lambda: collections.Counter())
detail = collections.defaultdict(list)
def tally(key, r, repo, c, scs):
    ao = addopts(repo, c)
    fl = sorted(set(TA.flags_in(" ".join(a for _, a in ao))) - {"--cov", "-p pytest_cov"})
    for sc in scs:
        s = r.get(sc)
        if not (isinstance(s, dict) and "tools" in s and "selected" in (s["tools"].get("testmon") or {})):
            continue
        al = s["tools"]["testmon"]["selected"] == (s["tools"].get("run_all") or {}).get("selected")
        out[key][(" ".join(fl) or "none", sc, al)] += 1
    detail[key].append({"id": r["id"][:12] if "__" not in r["id"] else r["id"], "addopts": ao, "flags": fl})
for p in TA.B1:
    for f in glob.glob(f"{RES}/b1/{p}/rows.w*.jsonl"):
        for l in open(f):
            r = json.loads(l)
            if r.get("status") == "ok" and r.get("parent"):
                tally(f"b1:{p}", r, srcrepo[p], r["parent"], "SF")
for f in glob.glob(f"{RES}/b1b/rows.w*.jsonl"):
    for l in open(f):
        r = json.loads(l)
        if r.get("status") == "ok":
            tally(f"b1b:{r['repo']}", r, f"{W}/swe/repos/{r['repo']}", inst[r["id"]]["base_commit"], "R")
for sub in (("heldout", "b1"), ("heldout", "check", "b1")):
    for f in glob.glob(f"{RES}/{'/'.join(sub)}/*/rows.w*.jsonl"):
        p = f.split("/")[-2]
        for l in open(f):
            r = json.loads(l)
            if r.get("status") == "ok" and r.get("parent"):
                tally(f"heldout{'-check' if 'check' in sub else ''}:{p}", r, f"{W}/heldout/{p}/repo", r["parent"], "SF")
res = {}
for k in sorted(out):
    res[k] = {f"{fl} | {sc} | {'all selected' if al else 'not all'}": n for (fl, sc, al), n in sorted(out[k].items())}
    print(k, res[k])
json.dump({"by_project": res, "rows": detail}, open(sys.argv[1], "w"), indent=1)
