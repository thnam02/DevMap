"""Read-only check (2026-11-29): can each finished pair's saved testmon data be reused for the ValueRTS-only redo?
testmon stores the environment it recorded in (package list with patch versions dropped, Python version) and selects
every test when the current environment differs. Per pair (B1) and instance (B1b): the stored environment against the
current one of the interpreter that pair ran with, as testmon computes it (testmon.common.get_system_packages,
drop_patch_version). Nothing is run but a package listing; no environment is changed.

Differences are split into: the project under test itself (reinstalled or put on the path per pair), the packages the
harness syncs per pair (pylint: astroid, from the commit's own pins), and every other package. A pair counts as
reproducible when the Python version matches and "other" is empty.

  python research/v2/testmon_env_check.py          # writes results/TESTMON_ENV_CHECK.md"""
from __future__ import annotations

import glob
import json
import os
import re
import sqlite3
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline as PL  # noqa: E402

WORK = PL.BASE_WORK
B1_PROJECTS = ("sqlglot", "pygments", "datasette", "loguru", "pvlib", "pylint", "seaborn", "sympy")
SHARED = ("sqlglot", "pygments", "datasette", "sqlalchemy")   # b1run.sh: these run in the shared venv
SYNCED = {"pylint": {"astroid"}}
CODE = ("from testmon.common import get_system_packages, drop_patch_version; import sys; "
        "print(sys.version.split()[0]); print(drop_patch_version(get_system_packages()))")


def norm(n):
    return re.sub(r"[-_.]+", "-", n).lower()


def parse(pk):
    out = {}
    for item in (pk or "").split(", "):
        if item.strip():
            name, _, ver = item.rpartition(" ")
            out[norm(name)] = ver
    return out


_CUR = {}


def current(py):
    if py not in _CUR:
        r = subprocess.run([py, "-c", CODE], capture_output=True, text=True, timeout=300)
        lines = r.stdout.splitlines()
        _CUR[py] = (lines[0], parse(lines[1])) if r.returncode == 0 and len(lines) > 1 else (None, None)
    return _CUR[py]


def stored(db):
    try:
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        rows = c.execute("select system_packages, python_version from environment").fetchall()
        c.close()
    except sqlite3.Error as e:
        return None, repr(e)
    return rows, None


def compare(db, py, project, synced=()):
    rows, err = stored(db)
    if err or not rows:
        return {"status": "unreadable", "why": err or "no environment row"}
    pyv, cur = current(py)
    if cur is None:
        return {"status": "unreadable", "why": f"cannot list packages with {py}"}
    pk, spy = rows[-1]
    old = parse(pk)
    diff = {n: (old.get(n), cur.get(n)) for n in set(old) | set(cur) if old.get(n) != cur.get(n)}
    proj = {n: v for n, v in diff.items() if n == norm(project)}
    syn = {n: v for n, v in diff.items() if n in synced}
    other = {n: v for n, v in diff.items() if n not in proj and n not in syn}
    same_py = (spy or "").split()[0] == pyv
    return {"status": "reproducible" if same_py and not other else "not reproducible", "python": [spy, pyv],
            "project": proj, "synced": syn, "other": other}


def b1_items():
    for p in B1_PROJECTS:
        py = (os.path.join(os.path.expanduser("~"), "proviso-work", "venv", "bin", "python") if p in SHARED
              else os.path.join(WORK, "nrbench-venvs", p, "bin", "python"))
        ids = set()
        for f in glob.glob(os.path.join(HERE, "results", "b1", p, "rows.w*.jsonl")):
            for line in open(f):
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("status") == "ok":
                    ids.add(r["id"][:12])
        for i in sorted(ids):
            yield "B1", p, i, os.path.join(WORK, p, "b1", i, "testmondata"), py, p, SYNCED.get(p, set())


def b1b_items():
    import b1b
    import swe_probe as P
    envs, meta = b1b.envs_ok(), P.load_instances()
    for f in sorted(glob.glob(os.path.join(HERE, "results", "b1b", "rows.w*.jsonl"))):
        for line in open(f):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("status") != "ok":
                continue
            iid, repo = r["id"], r["repo"]
            py = envs.get((repo, (meta.get(iid) or {}).get("version")))
            yield ("B1b", repo, iid, os.path.join(WORK, f"b1b-{repo}", "b1b", iid, "testmondata"), py,
                   repo.split("__", 1)[1], set())


def main():
    res = {}
    for kind, proj, pid, db, py, pname, syn in [*b1_items(), *b1b_items()]:
        key = (kind, proj)
        if not os.path.exists(db):
            c = {"status": "no saved data"}
        elif not py or not os.path.exists(py):
            c = {"status": "unreadable", "why": "interpreter not found"}
        else:
            c = compare(db, py, pname, syn)
        res.setdefault(key, []).append((pid, c))
    L = ["# testmon: is each pair's saved data reusable in the current environment?", "",
         __doc__.split("\n\n  python")[0].replace("Read-only check (2026-11-29): ", "Read-only check (2026-11-29). "),
         "", "| Benchmark | Project | Pairs | Reproducible | Not reproducible | No saved data | Unreadable | "
         "Other packages that differ (stored -> now) | Project itself / synced differ |", "|---|---|---|---|---|---|---|---|---|"]
    for (kind, proj), items in sorted(res.items()):
        cnt = {s: sum(c["status"] == s for _, c in items)
               for s in ("reproducible", "not reproducible", "no saved data", "unreadable")}
        other = {}
        for _, c in items:
            for n, v in (c.get("other") or {}).items():
                other.setdefault(f"{n} {v[0] or '-'} -> {v[1] or '-'}", 0)
                other[f"{n} {v[0] or '-'} -> {v[1] or '-'}"] += 1
        pys = sorted({f"python {c['python'][0]} -> {c['python'][1]}" for _, c in items
                      if c.get("python") and (c["python"][0] or "").split()[0] != c["python"][1]})
        o = "; ".join([*pys, *(f"{k} ({n})" for k, n in sorted(other.items(), key=lambda kv: -kv[1])[:6])])
        if len(other) > 6:
            o += f"; +{len(other) - 6} more"
        ps = sum(bool(c.get("project") or c.get("synced")) for _, c in items)
        L.append(f"| {kind} | {proj} | {len(items)} | {cnt['reproducible']} | {cnt['not reproducible']} | "
                 f"{cnt['no saved data']} | {cnt['unreadable']} | {o or '-'} | {ps} |")
    L += ["", "\"Project itself / synced differ\": pairs where only the project under test or a per-pair synced "
          "package differs from the current state of the interpreter; the redo puts that pair's own version back "
          "(checkout at P, the sync step) before selecting, so these alone do not make a pair irreproducible."]
    out = os.path.join(HERE, "results", "TESTMON_ENV_CHECK.md")
    open(out, "w").write("\n".join(L) + "\n")
    json.dump({f"{k[0]}:{k[1]}": items for k, items in res.items()},
              open(os.path.join(WORK, "testmon_env_check.json"), "w"), indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
