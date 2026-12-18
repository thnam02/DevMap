"""(user, 2026-12-17) F3 and __version__: for each B1 development project, how many of its pairs have a changed
`__version__` that F3 compares (Track C's F3 record: `dunder_keys` with a `:__version__` key, either scenario), and how
many pairs' own diff changes a `__version__` assignment in a tracked file (git, parent to commit). For each pair in the
F3 largest-increase list (results/v26/explain/picks.json), where `__version__` comes from at the commit: the tracked
file and line that assign it, or, when no tracked file assigns it, the import it comes from (a generated file such as
setuptools_scm's `_version.py`, which git does not track). Read only; git is read in the project's Track C tree.

  python v26_f3version.py [OUT_JSON]   (default results/v26/f3_version.json)
"""
from __future__ import annotations

import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v26_eval as V  # noqa: E402


# (user, 2026-12-18) other module values that carry a version, counted beside __version__
OTHER_VERSION = ("__git_revision__", "__version_info__", "__version_tuple__", "__display_version__")


def git(tree, *a):
    return subprocess.run(["git", "-C", tree, *a], capture_output=True, text=True, errors="replace").stdout


def version_source(tree, commit, pkg):
    """Tracked assignments of __version__ under the package at commit, and the package __init__'s import of it."""
    assigns = [ln for ln in git(tree, "grep", "-n", "-E", r"^\s*__version__\s*(:[^=]*)?=", commit, "--", f"{pkg}/*.py",
                                f"{pkg}.py").splitlines()][:5]
    imports = [ln for ln in git(tree, "grep", "-n", "-E", r"import.*__version__|__version__\s*=\s*\w+\(", commit,
                                "--", f"{pkg}/__init__.py").splitlines()][:3]
    # (2026-12-18) tracked: a string literal; anything else (a call, versioneer's versions["version"]) is computed
    src = "tracked" if any(re.search(r"=\s*[rbuRBU]?['\"]", a.split(":", 3)[-1]) for a in assigns) else (
        "generated or computed" if imports or assigns else "not found")
    return {"source": src, "tracked_assignments": [a.split(":", 1)[-1] for a in assigns],
            "imports_in_init": [a.split(":", 1)[-1] for a in imports]}


def diff_changes_version(tree, p, c):
    d = git(tree, "diff", "--unified=0", p, c, "--", "*.py")
    return [ln for ln in d.splitlines() if re.match(r"^[-+]\s*__version__\s*(:[^=]*)?=", ln)][:4]


def main():
    import abl251 as A
    import b1
    import pipeline as PL
    out_p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(V.OUTR, "f3_version.json")
    picks = (V.jl(os.path.join(V.work_out(), "explain", "picks.json")) or {}).get("picks", {})
    want = {(p["project"], p["id"][:12]) for c in ("F3", "default") for p in picks.get(c, [])}
    out = {"per_project": {}, "largest_increase_pairs": {}}
    for name in V.B1_DEV:
        recs = sorted(glob.glob(os.path.join(V.work_out(), "b1", name, "*.json")))
        if not recs:
            continue
        b1.use(name)
        rows = A.v251_rows(name)
        tree = os.path.join(PL.WORK, "trees", "v26")
        if not os.path.isdir(os.path.join(tree, ".git")):
            tree = next((t for t in glob.glob(os.path.join(PL.WORK, "trees", "*")) if os.path.isdir(os.path.join(t, ".git"))), None)
        pkg = PL.CFG.get("pkg") or name
        f3_pairs, git_pairs, n = [], [], 0
        other = {}   # (2026-12-18) other version values F3 compares as changed: name -> pairs
        for f in recs:
            x = V.jl(f) or {}
            c = x.get("id")
            if not c:
                continue
            n += 1
            keys = {k for sc in ("S", "F") for k in (((x.get(sc) or {}).get("F3") or {}).get("dunder_keys") or [])}
            if any(k.endswith(":__version__") for k in keys):
                f3_pairs.append(c[:12])
            for k in keys:
                d = k.rsplit(":", 1)[-1].split(".")[-1]
                if d in OTHER_VERSION:
                    other.setdefault(d, set()).add(c[:12])
            r = rows.get(c) or {}
            if tree and r.get("parent") and diff_changes_version(tree, r["parent"], c):
                git_pairs.append(c[:12])
            if (name, c[:12]) in want and tree:
                out["largest_increase_pairs"][f"{name} {c[:12]}"] = {
                    **version_source(tree, c, pkg), "diff_changes_version": diff_changes_version(tree, r["parent"], c),
                    "f3_version_keys": sorted(k for k in keys if k.endswith(":__version__"))}
        out["per_project"][name] = {"pairs": n, "f3_compares_changed_version": len(f3_pairs),
                                    "diff_changes_version_assignment": len(git_pairs),
                                    "f3_pairs": f3_pairs, "git_pairs": git_pairs, "tree": tree, "package": pkg,
                                    "f3_other_version_values": {d: sorted(v) for d, v in sorted(other.items())}}
        print(name, out["per_project"][name]["pairs"], len(f3_pairs), len(git_pairs), flush=True)
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    json.dump(out, open(out_p, "w"), indent=1)
    for k, v in out["largest_increase_pairs"].items():
        print(k, v["source"], v["tracked_assignments"][:2], v["imports_in_init"][:1], "diff:", v["diff_changes_version"][:2])


if __name__ == "__main__":
    main()
