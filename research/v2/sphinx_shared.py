"""sphinx_shared.py (user, 2026-12-07): read-only diagnosis of sphinx's shared builds across B1, B1b and B3 (existing rows,
saved maps and git objects only: no test run, the tool is not changed).

  B. B1 sphinx (S and F) and B1b sphinx (R, ValueRTS v2.5.1): the failing tests that build through sphinx's app or make_app
     fixture or are marked shared_result; which of them were not the first builder of their build directory in the
     recording (their own record has no Builder.read_doc: the documents were read in another test); and the rule by which
     ValueRTS selected those (fallback to the full suite, always-select, own record, a fixture's record, or the remaining
     rules: import-time readers and name rules, for which the rows keep no per-test reason).
  C. B3 cortexa and lingma: the missed tests not marked shared_result, by cause (pickled-environment reuse or other).

  python research/v2/sphinx_shared.py   -> results/b3/sphinx_shared.json, and a summary on stdout"""
from __future__ import annotations

import ast
import collections
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
import b3 as B3  # noqa: E402
import b3_missdiag as MD  # noqa: E402

W = os.environ["PROVISO_WORK"]
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
REPO = "sphinx-doc__sphinx"
TREE = sorted(glob.glob(os.path.join(W, f"b3-{REPO}", "trees", "w*")))[0]


TREES = sorted(glob.glob(os.path.join(W, f"b3-{REPO}", "trees", "w*")))


def show(commit, path):
    """The file at the commit, from the first B3 sphinx tree that has the commit (worker 1's instances are in w1 only)."""
    for t in TREES:
        p = subprocess.run(["git", "-C", t, "show", f"{commit}:{path}"], capture_output=True)
        if p.returncode == 0:
            return p.stdout.decode("utf-8", errors="surrogateescape")
    return None


def spans(text):
    """[(def line, end line, qualified name)] of the functions in a module."""
    out = []
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return out

    def walk(node, prefix):
        for n in ast.iter_child_nodes(node):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = f"{prefix}{n.name}"
                if not isinstance(n, ast.ClassDef):   # the map keys a function by its first line: the first decorator's
                    out.append((min([d.lineno for d in n.decorator_list] + [n.lineno]), n.end_lineno, q))
                walk(n, q + ".")
    walk(tree, "")
    return out


def func_line(text, qual):
    return next((s for s, e, q in spans(text) if q == qual), None)


def touched(text, ranges):
    """Def lines of the innermost functions overlapping the line ranges."""
    sp = spans(text)
    out = set()
    for lo, hi in ranges:
        hit = [s for s in sp if s[0] <= hi and s[1] >= lo]
        inner = [s for s in hit if not any(o is not s and o[0] >= s[0] and o[1] <= s[1] for o in hit)]
        out |= {s[0] for s in inner}
    return out


def ranges_of(diff, side):
    """{path: [(lo, hi)]} of a unified diff's hunks, old side or new side."""
    out, cur = {}, None
    for line in diff.splitlines():
        m = re.match(r"^diff --git a/(\S+) b/(\S+)", line)
        if m:
            cur = m.group(2)
            continue
        m = re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
        if m and cur:
            s, n = (int(m.group(1)), int(m.group(2) or 1)) if side == "old" else (int(m.group(3)), int(m.group(4) or 1))
            out.setdefault(cur, []).append((s, s + max(n, 1) - 1))
    return out


def src_py(paths):
    return [p for p in paths if p.endswith(".py") and not p.startswith("tests/") and "/tests/" not in p]


class Dep:
    """As impact._DepView: a test reaches a set through its own record or a linked fixture record."""

    def __init__(self, cov):
        self.cov = cov
        self.fx = cov.get("__fixtures__") or {}

    def own(self, t):
        return {tuple(x) for x in (self.cov.get(t) or {}).get("funcs") or []}

    def via_fx(self, t):
        out = set()
        for k in (self.cov.get(t) or {}).get("fx") or []:
            out |= {tuple(x) for x in (self.fx.get(k) or {}).get("funcs") or []}
        return out

    def always(self, t):
        v = self.cov.get(t) or {}
        return bool(v.get("always")) or any((self.fx.get(k) or {}).get("always") for k in v.get("fx") or [])

    def app(self, t):
        return any(k.startswith(("::app@", "::make_app@")) for k in (self.cov.get(t) or {}).get("fx") or [])


def build_state(dep, t, shared, read_doc, build):
    """How the test's own run built: read the documents itself (a first builder), built from a reused directory without
    reading any (pickled environment), took the shared output without building (shared_result), or never built."""
    own = dep.own(t)
    if read_doc and read_doc in own:
        return "read the documents itself"
    if build and build in own:
        return "built, read no document (reused environment)"
    if shared:
        return "no build (shared output reused)"
    return "never built in the test"


NOT_FIRST = ("built, read no document (reused environment)", "no build (shared output reused)")


def classify(cov, failing, selected, funcs, full, reason, isc, marks, read_doc, build=None):
    dep = Dep(cov)
    out = []
    for t in failing:
        if t not in cov:
            out.append({"test": t, "in_map": False})
            continue
        m = marks.get(t.split("[", 1)[0])
        shared = bool(m and m[0])
        app = dep.app(t)
        bs = build_state(dep, t, shared, read_doc, build) if (shared or app) else None
        if full:
            rule = "fallback (full suite: " + (reason or "?") + ")"
        elif dep.always(t):
            rule = "always-select"
        elif dep.own(t) & funcs:
            rule = "own record"
        elif dep.via_fx(t) & funcs:
            rule = "a fixture's record"
        elif t in selected:
            rule = ("import-time readers or name rules" if isc else "name rules or test-code rules") + " (no per-test reason kept)"
        else:
            rule = "not selected"
        out.append({"test": t, "in_map": True, "shared": shared, "app": app, "group": MD.group_of(marks, t) if (shared or app) else None,
                    "build_state": bs, "selected": t in selected, "rule": rule})
    return out


def b1():
    res = []
    rows = {}
    for f in sorted(glob.glob(os.path.join(RES, "b1", "sphinx", "rows.w*.jsonl"))):
        for l in open(f):
            r = json.loads(l)
            rows[r["id"]] = r
    for cid, r in sorted(rows.items()):
        if r.get("status") != "ok":
            continue
        par = r["parent"]
        cmap = os.path.join(W, (r.get("rerecorded") or {}).get("map") or f"sphinx/b1/{cid[:12]}/covmap.json")
        if not os.path.exists(cmap):
            continue
        cov = None
        bt = show(par, "sphinx/builders/__init__.py")
        read_doc = ("sphinx/builders/__init__.py", func_line(bt, "Builder.read_doc")) if bt else None
        build = ("sphinx/builders/__init__.py", func_line(bt, "Builder.build")) if bt else None
        for sc in ("S", "F"):
            s = r.get(sc) or {}
            if not s.get("failing"):
                continue
            cov = cov or json.load(open(cmap))
            pv = (s.get("tools") or {}).get("proviso") or {}
            selp = os.path.join(W, (s.get("selections") or {}).get("file") or f"sphinx/b1/{cid[:12]}/{sc}_selections.json")
            sel = (json.load(open(selp)).get("proviso") if os.path.exists(selp) else None)
            # the commit's source files (the rows keep only a count); S's change is part of the commit's
            files = src_py(subprocess.run(["git", "-C", TREE, "diff", "--name-only", par, cid], capture_output=True,
                                          text=True).stdout.split())
            funcs = set()
            if files:
                d = subprocess.run(["git", "-C", TREE, "diff", "-U0", par, cid, "--", *files], capture_output=True, text=True).stdout
                for p_, rg in ranges_of(d, "old").items():
                    txt = show(par, p_)
                    if txt:
                        funcs |= {(p_, ln) for ln in touched(txt, rg)}
            marks = MD.marks_for(REPO, par, s["failing"])
            res.append({"kind": "B1", "pair": cid, "scenario": sc, "failing": len(s["failing"]),
                        "full": bool(pv.get("full")) or sel is None, "reason": pv.get("reason"),
                        "import_state_changed": pv.get("import_state_changed"),
                        "tests": classify(cov, s["failing"], set(sel or []), funcs, bool(pv.get("full")) or sel is None,
                                          pv.get("reason"), pv.get("import_state_changed"), marks, read_doc, build)})
    return res


def b1b():
    res = []
    meta = B3.P.load_instances()
    rows = {}
    for l in open(os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")):
        r = json.loads(l)
        if r.get("repo") == REPO:
            rows[r["id"]] = r
    for inst, r in sorted(rows.items()):
        R = r.get("R") or {}
        if r.get("status") != "ok" or not R.get("failing") or inst not in meta:
            continue
        d = os.path.join(W, f"b1b-{REPO}", "b1b", inst, "valuerts-v2.5.1")
        if not os.path.exists(os.path.join(d, "covmap.json")):
            continue
        cov = json.load(open(os.path.join(d, "covmap.json")))
        sel = json.load(open(os.path.join(d, "R_selections.json"))).get("proviso")
        pv = (R.get("tools") or {}).get("proviso") or {}
        base, patch = meta[inst]["base_commit"], meta[inst]["patch"]
        # F = base + the fix; the reversal changes the fix's lines, which are the new side of the fix's hunks at F
        funcs = set()
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            files = src_py(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", patch))
            for p_ in files:
                txt = show(base, p_)
                if txt is not None:
                    os.makedirs(os.path.dirname(os.path.join(tmp, p_)) or tmp, exist_ok=True)
                    open(os.path.join(tmp, p_), "w", errors="surrogateescape").write(txt)
            pf = os.path.join(tmp, ".fix.patch")
            open(pf, "w").write(patch)
            subprocess.run(["git", "-C", tmp, "apply", "--include=*.py", "--exclude=tests/*", ".fix.patch"], capture_output=True)
            for p_, rg in ranges_of(patch, "new").items():
                if p_ in files and os.path.exists(os.path.join(tmp, p_)):
                    funcs |= {(p_, ln) for ln in touched(open(os.path.join(tmp, p_), errors="surrogateescape").read(), rg)}
            bpath = os.path.join(tmp, "sphinx/builders/__init__.py")
            bt = open(bpath).read() if os.path.exists(bpath) else show(base, "sphinx/builders/__init__.py")
        read_doc = ("sphinx/builders/__init__.py", func_line(bt, "Builder.read_doc")) if bt else None
        build = ("sphinx/builders/__init__.py", func_line(bt, "Builder.build")) if bt else None
        marks = MD.marks_for(REPO, base, R["failing"])
        res.append({"kind": "B1b", "pair": inst, "scenario": "R", "failing": len(R["failing"]),
                    "full": bool(pv.get("full")) or sel is None, "reason": pv.get("reason"),
                    "import_state_changed": pv.get("import_state_changed"),
                    "tests": classify(cov, R["failing"], set(sel or []), funcs, bool(pv.get("full")) or sel is None,
                                      pv.get("reason"), pv.get("import_state_changed"), marks, read_doc, build)})
    return res


def b3_nonshared():
    """C: the missed tests of the B3 sphinx cases that are not marked shared_result, by cause."""
    out = []
    for x in json.load(open(os.path.join(RES, "b3", "miss_diagnosis_b3.json"))):
        if x["repo"] != REPO:
            continue
        r = B3.rows()[x["case"]]
        inst = r["instance"]
        cov = json.load(open(os.path.join(W, f"b3-{REPO}", "b3", inst, "covmap.json")))
        dep = Dep(cov)
        bt = show(r["base_commit_tree"], "sphinx/builders/__init__.py")
        rd = ("sphinx/builders/__init__.py", func_line(bt, "Builder.read_doc"))
        missed = [t["test"] for t in x["tests"]]
        marks = MD.marks_for(REPO, r["base_commit_tree"], missed + [t for t in cov if not t.startswith("__")])
        readers = collections.defaultdict(list)   # testroot -> tests that read documents themselves
        for t in cov:
            if not t.startswith("__") and dep.app(t) and rd in dep.own(t):
                g = MD.group_of(marks, t)
                if g:
                    readers[g].append(t)
        causes = collections.Counter()
        detail = []
        for t in missed:
            m = marks.get(t.split("[", 1)[0])
            if m and m[0]:
                continue
            g = MD.group_of(marks, t)
            own_reads = rd in dep.own(t)
            if not dep.app(t):
                c = "does not build through app/make_app"
            elif not own_reads and readers.get(g):
                c = "pickled-environment reuse (its build read no document; another test of the same test root did)"
            elif not own_reads:
                c = "no document read in its build, and no test of its test root read one either"
            else:
                c = "read the documents itself, without running the changed code"
            causes[c] += 1
            detail.append({"test": t, "group": g, "read_docs_itself": own_reads, "cause": c,
                           "first_reader_of_root": (readers.get(g) or [None])[0]})
        out.append({"case": x["case"], "not_shared": sum(causes.values()), "causes": dict(causes), "tests": detail})
    return out


def main():
    allb = b1() + b1b()
    c = b3_nonshared()
    json.dump({"B": allb, "C": c}, open(os.path.join(RES, "b3", "sphinx_shared.json"), "w"), indent=1)
    for kind in ("B1", "B1b"):
        rs = [x for x in allb if x["kind"] == kind]
        ts = [t for x in rs for t in x["tests"] if t.get("in_map")]
        grp = [t for t in ts if t["shared"] or t["app"]]
        later = [t for t in grp if t["build_state"] in NOT_FIRST]
        print(f"{kind}: {len(rs)} breaking scenarios, {len(ts)} failing tests in the map "
              f"({sum(1 for x in rs for t in x['tests'] if not t.get('in_map'))} not in it); shared_result {sum(1 for t in ts if t['shared'])}, "
              f"app/make_app {sum(1 for t in ts if t['app'])}, either {len(grp)}; build states {dict(collections.Counter(t['build_state'] for t in grp))}")
        print("  rules (all failing tests in a group):", dict(collections.Counter(t["rule"] for t in grp)))
        print("  rules (those that did not read documents themselves):", dict(collections.Counter(t["rule"] for t in later)))
        print("  scenarios with such tests:", sorted({(x["pair"][:12], x["scenario"]) for x in rs for t in x["tests"] if t in later})[:20])
    for x in c:
        print("C", x["case"], x["not_shared"], x["causes"])


if __name__ == "__main__":
    main()
