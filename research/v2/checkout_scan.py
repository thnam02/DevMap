"""Files that show as modified right after a clean checkout (`git status`), with and without pipeline.plain_checkout
(the harness's trees: working-tree-encoding off for the files git cannot convert), and whether any checked-out byte
differs between the two.
  python research/v2/checkout_scan.py every sphinx   # every B1 parent and B1b base commit of one project, one reused
                                                      # tree per variant as the harness does (checkout -f, clean, status)
  python research/v2/checkout_scan.py scan           # B1's 12 projects (3 parents each) and B1b's repository/versions
Writes $PROVISO_WORK/checkout_scan[-every-<p>].json and prints a markdown table."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402

B1_PROJECTS = ("sqlglot", "pygments", "datasette", "loguru", "pvlib", "pylint", "seaborn", "sphinx", "xarray", "dask",
               "sqlalchemy", "sympy")
B1B_REPO = {"sphinx": "sphinx-doc__sphinx", "xarray": "pydata__xarray", "pylint": "pylint-dev__pylint",
            "seaborn": "mwaskom__seaborn", "sympy": "sympy__sympy", "pvlib": "pvlib__pvlib-python"}
ATTR_KEYS = ("working-tree-encoding", "eol", "filter=", "text", "ident")


def g(d, *a):
    return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True)


class Tree:
    """A --shared --no-checkout clone of `src`, reused across commits like the harness's trees."""

    def __init__(self, src, fix, tmp, tag):
        self.d, self.fix, self.off = os.path.join(tmp, tag), fix, []
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, self.d], check=True)

    def status_at(self, commit):
        if self.fix:
            self.off = PL.plain_checkout(self.d, commit)
        r = g(self.d, "checkout", "-q", "-f", commit)
        if r.returncode:
            return None, r.stderr.strip()[-200:]
        g(self.d, "clean", "-fdqx")
        st = [s[3:] for s in g(self.d, "status", "--porcelain", "--untracked-files=no").stdout.split("\n") if s.strip()]
        return st, ""


def bytes_differ(a, b):
    """Files whose bytes differ between two checked-out trees (the .git folders aside)."""
    import filecmp
    out = []
    for root, dirs, files in os.walk(a):
        dirs[:] = [x for x in dirs if x != ".git"]
        for fn in files:
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, a)
            q = os.path.join(b, rel)
            if not os.path.exists(q) or not filecmp.cmp(p, q, shallow=False):
                out.append(rel)
    return sorted(out)


def attrs_at(d, commit):
    txt = g(d, "show", f"{commit}:.gitattributes").stdout
    return [l.strip() for l in txt.splitlines() if l.strip() and not l.strip().startswith("#")
            and any(k in l for k in ATTR_KEYS)]


def b1_parents(name, limit=None):
    b1.use(name)
    cands = b1.candidates(limit or (150 if PL.CFG.get("source") == "history" else 999))
    return PL.src_repo(), [p for p, c, _ in cands]


def b1b_bases(repo):
    import b1b as B
    import swe_probe as P
    xs = [x for x in B.sample(437) if x["instance_id"].rsplit("-", 1)[0] == repo]
    return P.repo_clone(repo), [(x["instance_id"], x["version"], x["base_commit"]) for x in xs]


def every(name):
    out = {"project": name, "b1": [], "b1b": []}
    src, parents = b1_parents(name)
    sets = [("b1", src, [(p[:10], "", p) for p in parents])]
    if name in B1B_REPO:
        s2, bases = b1b_bases(B1B_REPO[name])
        sets.append(("b1b", s2, bases))
    with tempfile.TemporaryDirectory() as tmp:
        for key, s, items in sets:
            plain, fixed = Tree(s, False, tmp, key + "-asis"), Tree(s, True, tmp, key + "-plain")
            for label, ver, c in items:
                a, err = plain.status_at(c)
                b, _ = fixed.status_at(c)
                out[key].append({"id": label, "version": ver, "commit": c, "as_is": a, "plain": b, "error": err,
                                 "off": fixed.off, "bytes_differ": bytes_differ(plain.d, fixed.d)})
            print(key, len(items), "commits;", "modified as is at", sum(1 for r in out[key] if r["as_is"]),
                  "; with plain_checkout at", sum(1 for r in out[key] if r["plain"]), flush=True)
    PL.jdump(out, os.path.join(PL.BASE_WORK, f"checkout_scan-every-{name}.json"))
    for key in ("b1", "b1b"):
        rs = out[key]
        if not rs:
            continue
        files = sorted({f for r in rs for f in (r["as_is"] or [])})
        print(f"| {name} {key} | {len(rs)} | {sum(1 for r in rs if r['as_is'])} | {sum(1 for r in rs if r['plain'])} | "
              f"{sum(1 for r in rs if r['error'])} | {', '.join(files) or '-'} |")


def scan():
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for name in B1_PROJECTS:
            src, parents = b1_parents(name)
            pick = sorted({parents[0], parents[len(parents) // 2], parents[-1]})
            plain, fixed = Tree(src, False, tmp, name + "-asis"), Tree(src, True, tmp, name + "-plain")
            for c in pick:
                a, err = plain.status_at(c)
                b, _ = fixed.status_at(c)
                rows.append({"set": "B1", "project": name, "commit": c, "as_is": a, "plain": b,
                             "attrs": attrs_at(plain.d, c), "error": err, "off": fixed.off,
                             "bytes_differ": bytes_differ(plain.d, fixed.d)})
                print(name, c[:10], a, b, flush=True)
        import b1b as B
        import swe_probe as P
        seen = {}
        for x in B.sample(437):
            repo = x["instance_id"].rsplit("-", 1)[0]
            seen.setdefault((repo, x["version"]), x)
        trees = {}
        for (repo, ver), x in sorted(seen.items()):
            if repo not in trees:
                src = P.repo_clone(repo)
                trees[repo] = (Tree(src, False, tmp, repo + "-asis"), Tree(src, True, tmp, repo + "-plain"))
            plain, fixed = trees[repo]
            a, err = plain.status_at(x["base_commit"])
            b, _ = fixed.status_at(x["base_commit"])
            rows.append({"set": "B1b", "project": f"{repo} {ver}", "commit": x["base_commit"], "as_is": a, "plain": b,
                         "attrs": attrs_at(plain.d, x["base_commit"]), "error": err, "off": fixed.off,
                         "bytes_differ": bytes_differ(plain.d, fixed.d)})
            print(repo, ver, a, b, flush=True)
    PL.jdump(rows, os.path.join(PL.BASE_WORK, "checkout_scan.json"))
    L = ["| Set | Project | Commit | Modified after checkout (as is) | With plain_checkout | .gitattributes lines that "
         "affect checkout |", "|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['set']} | {r['project']} | {r['commit'][:10]} | "
                 f"{', '.join(r['as_is'] or []) or ('error: ' + r['error'] if r['error'] else '-')} | "
                 f"{', '.join(r['plain'] or []) or '-'} | {'; '.join('`' + a + '`' for a in r['attrs'][:4]) or '-'} |")
    print("\n".join(L))


def write():
    """results/CHECKOUT_SCAN.md from checkout_scan.json and checkout_scan-every-sphinx.json."""
    rows = PL.jload(os.path.join(PL.BASE_WORK, "checkout_scan.json")) or []
    ev = PL.jload(os.path.join(PL.BASE_WORK, "checkout_scan-every-sphinx.json")) or {}
    j = lambda xs: ", ".join(f"`{x}`" for x in xs) if xs else "-"
    L = ["# Files that show as modified after a clean checkout", "",
         "Each commit checked out twice in reused `--shared --no-checkout` clones, as the harness does "
         "(`checkout -f`, `clean -fdqx`, then `git status --porcelain --untracked-files=no`): as is, and with "
         "`pipeline.plain_checkout` (working-tree-encoding switched off, in the tree's own `.git/info/attributes`, only "
         "for files git cannot convert: a working-tree-encoding attribute on stored bytes that are not valid UTF-8). "
         "\"Bytes differ\": files whose checked-out bytes differ between the two trees (expected: none, as git writes "
         "an unconvertible file unchanged either way). `research/v2/checkout_scan.py`.", "",
         "## sphinx: every parent", "",
         "| Set | Commits | Modified as is | Modified with plain_checkout | Files modified as is | Files switched off | "
         "Bytes differ (as is vs plain) |", "|---|---|---|---|---|---|---|"]
    for key in ("b1", "b1b"):
        rs = ev.get(key) or []
        if rs:
            L.append(f"| {key.upper().replace('B1B', 'B1b')} | {len(rs)} | {sum(1 for r in rs if r['as_is'])} | "
                     f"{sum(1 for r in rs if r['plain'])} | {j(sorted({f for r in rs for f in (r['as_is'] or [])}))} | "
                     f"{j(sorted({f for r in rs for f in (r.get('off') or [])}))} | "
                     f"{j(sorted({f for r in rs for f in (r.get('bytes_differ') or [])}))} |")
    L += ["", "## Every project (B1: first, middle and last parent; B1b: one base commit per repository and version)", "",
          "| Set | Project | Commit | Modified as is | Modified with plain_checkout | Files switched off | Bytes differ | "
          ".gitattributes lines that affect checkout |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['set']} | {r['project']} | {r['commit'][:10]} | "
                 f"{j(r['as_is']) if r['as_is'] is not None else 'error: ' + r['error']} | {j(r['plain'])} | "
                 f"{j(r.get('off'))} | {j(r.get('bytes_differ'))} | {'; '.join('`' + a + '`' for a in r['attrs']) or '-'} |")
    bad = sorted({(r["project"], f) for r in rows for f in (r["as_is"] or [])})
    L += ["", "Projects with files modified right after a clean checkout (as is): "
          + ("; ".join(f"{p}: `{f}`" for p, f in bad) if bad else "none") + "."]
    open(os.path.join(HERE, "results", "CHECKOUT_SCAN.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "every":
        every(sys.argv[2])
    elif sys.argv[1] == "write":
        write()
    else:
        scan()
