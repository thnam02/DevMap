"""testmon_why.py (user, 2026-12-08): read-only. For the B3 sphinx cases where ValueRTS (v2.5.1, frozen) did not select
every broken test:

  A. the cases where testmon missed none: testmon's and ValueRTS's share of tests selected, and which of testmon's own
     stored block fingerprints (its database from the instance set-up, read with testmon 2.2.0's own fingerprint code)
     the patch invalidates for the tests ValueRTS missed; of those tests, how many reused a build made by an earlier test
     (marked shared_result, or unmarked: sphinx_shared.py's section C);
  B. every such case: the kinds of change in the patch (function body / signature / function or method added or removed /
     class attribute / module fails on later import / other), computed from the base and patched source, beside the
     case's causes (MISS_DIAGNOSIS_B3.notes.md);
  C. the by-cause line with the kind of change as a second axis.

No test run, no testmon run; the tool is not changed. Inputs: B3 rows, miss_diagnosis_b3.json (the agent patch as run),
sphinx_shared.json, each instance's testmondata and covmap.json, the base trees' git objects.

  python research/v2/testmon_why.py   -> results/b3/TESTMON_WHY.md, results/b3/testmon_why.json
"""
import ast
import builtins
import collections
import glob
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUT = os.path.join(RES, "b3")
REPO = "sphinx-doc__sphinx"
# testmon's own fingerprint code, from a sphinx SWE environment (imported only, never run as a plugin)
sys.path.append(sorted(glob.glob(os.path.join(W, "swe", "envs", f"{REPO}__*", "lib", "python3*", "site-packages")))[-1])
from testmon.process_code import Module, blob_to_checksums, methods_to_checksums  # noqa: E402

TREES = sorted(glob.glob(os.path.join(W, f"b3-{REPO}", "trees", "w*")))

# The causes of ValueRTS's missed tests per case, as MISS_DIAGNOSIS_B3.notes.md gives them (summary, sections C, F, G,
# H): shared build marked shared_result / shared build without the mark / state left by another test file / name lookup.
CAUSES = {
    "sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent_v1.1": (4, 0, 0, 0),
    "sphinx-doc__sphinx-10673::verified/20250410_cortexa": (192, 52, 0, 0),
    "sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6": (21, 0, 0, 0),
    "sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_lingma-swe-gpt-7b": (178, 16, 2, 0),
    "sphinx-doc__sphinx-10323::verified/20250112_ugaiforge": (1, 0, 0, 0),
    "sphinx-doc__sphinx-10323::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20": (13, 11, 0, 3),
    "sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano": (27, 0, 0, 0),
    "sphinx-doc__sphinx-10449::verified/20240918_lingma-agent_lingma-swe-gpt-72b": (0, 0, 3, 478),
    "sphinx-doc__sphinx-10449::verified/20241120_artemis_agent": (2, 0, 0, 0),
    "sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev": (2, 0, 0, 0),
    "sphinx-doc__sphinx-10807::test/20240620_sweagent_claude3.5sonnet": (177, 16, 0, 0),
    "sphinx-doc__sphinx-10807::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022": (1, 0, 0, 0),
    "sphinx-doc__sphinx-11510::verified/20250822_mini-v1.9.1_glm-4.5": (185, 12, 0, 1),
    "sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-PatcheR": (178, 16, 2, 0),
    "sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16": (1, 0, 0, 0),
    "sphinx-doc__sphinx-9902::test/20240820_honeycomb": (121, 0, 0, 0),
}
CAUSE_NAMES = ("shared build, marked", "shared build, unmarked", "cross-file state", "name lookup")
KINDS = ("function body", "signature", "function or method added or removed", "class attribute",
         "module fails on later import", "other")


def show(commit, path):
    for t in TREES:
        p = subprocess.run(["git", "-C", t, "show", f"{commit}:{path}"], capture_output=True)
        if p.returncode == 0:
            return p.stdout.decode("utf-8", errors="surrogateescape")
    return None


def safe(c):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", c)


def rows():
    out = {}
    for f in sorted(glob.glob(os.path.join(OUT, "rows.w*.jsonl"))):
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                out[r["id"]] = r
    return out


def patched_files(base, patch):
    """{path: (base text or None, patched text or None)} for the patch's .py files (git apply on the base copies)."""
    files = sorted(set(re.findall(r"^\+\+\+ b/(\S+\.py)$", patch, re.M)) | set(re.findall(r"^--- a/(\S+\.py)$", patch, re.M)))
    tmp = tempfile.mkdtemp(prefix="tmwhy-")
    subprocess.run(["git", "init", "-q", tmp], check=True)
    before = {}
    for f in files:
        txt = show(base, f)
        before[f] = txt
        if txt is not None:
            os.makedirs(os.path.dirname(os.path.join(tmp, f)) or tmp, exist_ok=True)
            open(os.path.join(tmp, f), "w", errors="surrogateescape").write(txt)
    ap = subprocess.run(["git", "-C", tmp, "apply", "--include=*.py", "--include=**/*.py", "-"], input=patch.encode(),
                        capture_output=True)
    if ap.returncode:
        raise RuntimeError("git apply: " + ap.stderr.decode()[-300:])
    out = {}
    for f in files:
        p = os.path.join(tmp, f)
        out[f] = (before[f], open(p, errors="surrogateescape").read() if os.path.exists(p) else None)
    return out


# ------------------------------------------------------------------------------------------- kinds of change

def outline(src):
    """{qualified name: (kind, signature dump, body dump)} for functions; {class: (bases dump, class-body statements)};
    the module-level statements other than defs and classes; whether annotations are postponed."""
    tree = ast.parse(src)
    funcs, classes, stmts = {}, {}, []

    def is_doc(n):
        return isinstance(n, ast.Expr) and isinstance(getattr(n, "value", None), ast.Constant) and isinstance(n.value.value, str)

    def walk(body, pre, in_class):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                sig = ast.dump(ast.Module(body=[n.args] + list(n.decorator_list) + ([n.returns] if n.returns else []),
                                          type_ignores=[]))
                b = [s for s in n.body if not is_doc(s)]
                funcs[pre + n.name] = (sig, ast.dump(ast.Module(body=b, type_ignores=[])), n)
                walk(n.body, pre + n.name + ".", False)
            elif isinstance(n, ast.ClassDef):
                attrs = [ast.dump(s) for s in n.body if not isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                         and not is_doc(s)]
                classes[pre + n.name] = (ast.dump(ast.Module(body=list(n.bases) + list(n.keywords) + list(n.decorator_list),
                                                             type_ignores=[])), attrs)
                walk(n.body, pre + n.name + ".", True)
            elif not pre and not is_doc(n):
                stmts.append(ast.dump(n))
    walk(tree.body, "", False)
    future = any(isinstance(n, ast.ImportFrom) and n.module == "__future__" and any(a.name == "annotations" for a in n.names)
                 for n in tree.body)
    return funcs, classes, stmts, future, tree


def bound_at_import(tree):
    """Names the module binds when it is imported (top level, try/except and plain if bodies; not `if TYPE_CHECKING`)."""
    names = set(dir(builtins))

    def take(body):
        for n in body:
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                names.update((a.asname or a.name).split(".")[0] for a in n.names)
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                names.add(n.name)
            elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                    names.update(x.id for x in ast.walk(t) if isinstance(x, ast.Name))
            elif isinstance(n, ast.Try):
                take(n.body)
                for h in n.handlers:
                    take(h.body)
                take(n.orelse)
                take(n.finalbody)
            elif isinstance(n, ast.If) and "TYPE_CHECKING" not in ast.unparse(n.test):
                take(n.body)
                take(n.orelse)
    take(tree.body)
    return names


def kinds_of_change(before, after):
    """(set of kinds, details) for one file."""
    if before is None:
        return {"other"}, ["new file"]
    if after is None:
        return {"other"}, ["file removed"]
    fb, cb, sb, _, _ = outline(before)
    fa, ca, sa, future, tree = outline(after)
    kinds, det = set(), []
    for q in sorted(set(fb) | set(fa)):
        if q not in fa or q not in fb:
            kinds.add("function or method added or removed")
            det.append(("added " if q in fa else "removed ") + q)
        else:
            if fb[q][0] != fa[q][0]:
                kinds.add("signature")
                det.append("signature " + q)
            if fb[q][1] != fa[q][1]:
                kinds.add("function body")
    for c in sorted(set(cb) | set(ca)):
        if c not in cb or c not in ca:
            kinds.add("other")
            det.append(("class added " if c in ca else "class removed ") + c)
            continue
        if cb[c][0] != ca[c][0]:
            kinds.add("other")
            det.append("base classes or decorators " + c)
        if cb[c][1] != ca[c][1]:
            kinds.add("class attribute")
            det.append("class attributes " + c)
    if sorted(sb) != sorted(sa):
        kinds.add("other")
        det.append("module-level statements")
    if not future:   # annotations and defaults are evaluated when the def runs at import: a name they use must be bound
        bound = bound_at_import(tree)
        changed = {q for q in fa if q not in fb or fb[q][0] != fa[q][0]}
        for q in sorted(changed):
            n = fa[q][2]
            args = n.args.posonlyargs + n.args.args + n.args.kwonlyargs + [a for a in (n.args.vararg, n.args.kwarg) if a]
            exprs = [a.annotation for a in args if a.annotation] + ([n.returns] if n.returns else [])
            exprs +=list(n.args.defaults) + [d for d in n.args.kw_defaults if d is not None] + list(n.decorator_list)
            free = sorted({x.id for e in exprs for x in ast.walk(e) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)}
                          - bound)
            if free:
                kinds.add("module fails on later import")
                det.append(f"{q}: {', '.join(free)} not bound when the module is imported")
    return kinds, det


# ------------------------------------------------------------------------------------------- shared-build reuse

def reuse(case, md_case, c_case):
    """(marked, unmarked) among ValueRTS's missed tests, by the structure of the build (not by the failure): marked
    shared_result (b3_missdiag's per-tool count); unmarked: sphinx_shared.py section C's pickled-environment reuse, the
    `test_build_all[...]` partial reuse (its nonascii_srcdir copy, read first by [dirhtml]), and a test-root directory
    first read by a test marked with the same shared_result key (section C, cortexa's latex-table case)."""
    marked = (md_case["per_tool"].get("ValueRTS") or {}).get("shared_build", 0)
    un = 0
    detail = collections.Counter()
    for t in (c_case or {}).get("tests", []):
        c = t["cause"]
        if c.startswith("pickled-environment reuse"):
            un += 1
            detail["test-root reuse"] += 1
        elif t["test"].startswith("tests/test_build.py::test_build_all[") and "[dirhtml]" not in t["test"] \
                and (t.get("first_reader_of_root") or "").endswith("test_build_all[dirhtml]"):
            un += 1
            detail["test_build_all partial reuse"] += 1
        elif c.startswith("no document read") and t.get("key_reader"):
            un += 1
            detail["directory first read under a shared_result key"] += 1
    return marked, un, dict(detail)


def key_readers(r, c_case):
    """For the 'no document read, no reader of its test root' tests: the test marked shared_result=<the same name> that
    read the documents in that directory, from the instance's saved map (Builder.read_doc in its own record)."""
    import b3_missdiag as MD
    import sphinx_shared as SS
    need = [t for t in (c_case or {}).get("tests", []) if t["cause"].startswith("no document read")]
    if not need:
        return
    cov = json.load(open(os.path.join(W, f"b3-{REPO}", "b3", r["instance"], "covmap.json")))
    bt = show(r["base_commit_tree"], "sphinx/builders/__init__.py")
    rd = ("sphinx/builders/__init__.py", SS.func_line(bt, "Builder.read_doc"))
    marks = MD.marks_for(REPO, r["base_commit_tree"], [t for t in cov if not t.startswith("__")])
    readers = collections.defaultdict(list)
    for t, v in cov.items():
        if not t.startswith("__") and rd in {tuple(x) for x in (v.get("funcs") or [])}:
            g = MD.group_of(marks, t)
            if g and g.startswith("shared_result="):
                readers[g.split("=", 1)[1]].append(t)
    for t in need:
        g = t.get("group") or ""
        if g.startswith("testroot=") and readers.get(g.split("=", 1)[1]):
            t["key_reader"] = readers[g.split("=", 1)[1]][0]


# ------------------------------------------------------------------------------------------- testmon's link

def testmon_link(r, missed, files):
    db = sqlite3.connect(f"file:{os.path.join(W, f'b3-{REPO}', 'b3', r['instance'], 'testmondata')}?mode=ro", uri=True)
    rec = collections.defaultdict(dict)
    for name, fn, blob in db.execute(
            "select te.test_name, fp.filename, fp.method_checksums from test_execution te join test_execution_file_fp x "
            "on x.test_execution_id = te.id join file_fp fp on fp.id = x.fingerprint_id"):
        rec[name][fn] = set(blob_to_checksums(blob))
    gone, blocks = {}, {}
    for f, (b, a) in files.items():
        if b is None or a is None:
            continue
        mb, ma = Module(source_code=b), Module(source_code=a)
        after = set(ma.checksums)
        names = [("<module>" if blk.name == "unknown" else blk.name) for blk in mb.blocks]
        cs = methods_to_checksums([blk.checksum for blk in mb.blocks])
        gone[f] = {c: n for c, n in zip(cs, names) if c not in after}
        blocks[f] = {"blocks": len(mb.blocks), "blocks_after": len(ma.blocks), "invalidated": len(gone[f]),
                     "module_block_changed": "<module>" in gone[f].values()}
    by = collections.Counter()
    ex = {}
    for m in missed:
        fps = rec.get(m)
        if fps is None:
            k = "not in testmon's database"
        else:
            hit = sorted({f"{g[c]}@{f}" for f, g in gone.items() if f in fps for c in fps[f] & set(g)})
            if hit:
                k = " + ".join(hit)
            elif len(fps) == 1:
                k = "testmon's reason not recorded (its stored record holds only its own test file)"
            else:
                k = "testmon's reason not recorded"
        by[k] += 1
        ex.setdefault(k, m)
    return dict(by), ex, blocks


# ------------------------------------------------------------------------------------------- main

def main():
    rs = rows()
    md = {x["case"]: x for x in json.load(open(os.path.join(OUT, "miss_diagnosis_b3.json")))}
    C = {x["case"]: x for x in json.load(open(os.path.join(OUT, "sphinx_shared.json")))["C"]}
    res = {}
    for cid in sorted(md):
        if not cid.startswith(REPO):
            continue
        r = rs[cid]
        T = r["A"]["tools"]
        v, tm = T.get("proviso") or {}, T.get("testmon") or {}
        missed = v.get("missed") or []
        files = patched_files(r["base_commit_tree"], md[cid]["patch"])
        kinds, det = set(), {}
        for f, (b, a) in files.items():
            if not f.startswith("sphinx/"):   # agents' own scripts and conf files outside the package: not imported
                det[f] = ["outside the package (not imported by the tests)"]
                continue
            k, d = kinds_of_change(b, a)
            kinds |= k
            det[f] = sorted(k) + d
        key_readers(r, C.get(cid))
        marked, unmarked, udet = reuse(cid, md[cid], C.get(cid))
        b3 = r.get("b3") or {}
        e = {"broken": len(r["A"].get("failing") or []), "universe": r.get("universe"),
             "valuerts": {"selected": v.get("selected"), "pct_tests": (b3.get("proviso") or {}).get("pct_tests"),
                          "missed": len(missed), "changed_functions": v.get("changed_functions"),
                          "import_state_changed": v.get("import_state_changed"), "full": v.get("full")},
             "testmon": {"selected": tm.get("selected"), "pct_tests": (b3.get("testmon") or {}).get("pct_tests"),
                         "missed": None if "missed" not in tm else len(tm["missed"])},
             "reused_a_build": {"marked": marked, "unmarked": unmarked, "unmarked_detail": udet},
             "causes": dict(zip(CAUSE_NAMES, CAUSES[cid])), "kinds": [k for k in KINDS if k in kinds], "changes": det}
        if sum(CAUSES[cid]) != len(missed):
            e["cause_count_mismatch"] = [sum(CAUSES[cid]), len(missed)]
        if e["testmon"]["missed"] == 0 and missed:
            e["testmon_link"], e["testmon_link_examples"], e["testmon_blocks"] = testmon_link(r, missed, files)
        res[cid] = e
        print(cid, e["kinds"], "reuse", marked, unmarked, "causes", CAUSES[cid], flush=True)
    json.dump({"written": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "cases": res},
              open(os.path.join(OUT, "testmon_why.json"), "w"), indent=1)
    write(res)


def short(cid):
    inst, rest = cid.split("::")
    return inst.replace("sphinx-doc__sphinx-", "sphinx-") + " " + rest.split("/", 1)[1][:34]


def write(res):
    A = {c: e for c, e in res.items() if "testmon_link" in e}
    L = ["# B3 sphinx: why testmon selects tests ValueRTS leaves out, and the kind of change behind every miss", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/testmon_why.py` (read-only: no test "
         "or testmon run; the tool is not changed). Data: `results/b3/testmon_why.json`.", "",
         "## A. The cases where ValueRTS misses broken tests and testmon misses none", "",
         f"{len(A)} cases (every B3 sphinx row where ValueRTS's missed list is not empty and testmon's is). testmon "
         "(2.2.0) keeps, per test and per file it ran, the checksums of the blocks it executed: one block per function "
         "body, and one block for everything else in the file (the `def` lines with their signatures, class bodies, "
         "class attributes, imports and module-level statements). Every test that ran any line of a file holds that "
         "file's module block, so any change outside a function body selects every test that touched the file. The "
         "block checksums below are testmon's own (`testmon.process_code`), read from each instance's stored "
         "`testmondata` and compared with the patched source.", "",
         "*Reused a build*: of the tests ValueRTS left out, those that at the base did not read the documents themselves "
         "but used a build an earlier test made: marked `shared_result`, or unmarked (a test root's pickled environment, "
         "`test_build_all`'s shared copy, or a directory first read under a shared_result key), from "
         "`sphinx_shared.py` section C and the saved map. This is the build's structure, not the failure's cause: in "
         "lingma-72b every missed test fails on an import-time error first.", "",
         "| Case | Share of tests selected: ValueRTS / testmon | ValueRTS missed | Reused a build: marked + unmarked | "
         "Kinds of change (package files) | testmon block that selects ValueRTS's missed tests | ValueRTS import-time "
         "values changed |", "|---|---|---|---|---|---|---|"]
    for c, e in A.items():
        ru = e["reused_a_build"]
        link = "; ".join(f"{n} x {k}" for k, n in sorted(e["testmon_link"].items(), key=lambda kv: -kv[1]))
        L.append(f"| {short(c)} | {e['valuerts']['pct_tests']}% / {e['testmon']['pct_tests']}% | {e['valuerts']['missed']} | "
                 f"{ru['marked']} + {ru['unmarked']} = {ru['marked'] + ru['unmarked']} | {', '.join(e['kinds'])} | {link} | "
                 f"{e['valuerts']['import_state_changed']} |")
    L += ["", "`<module>@file` is testmon's block for everything outside function bodies. Every case's patch changes "
          "that block in a file the missed tests ran.", ""]
    for c, e in A.items():
        L.append(f"- **{short(c)}**: " + "; ".join(f"`{f}`: " + ", ".join(d) for f, d in e["changes"].items()) + ".")
    L += ["", "testmon's block checksums include the block's position in the file, so adding or removing a function "
          "also changes the checksum of every later block (blackboxai: 10 of `environment/__init__.py`'s 32 blocks). In "
          "these cases every missed test was linked through the module block anyway.", "",
          "## B. Every sphinx case where ValueRTS missed broken tests: cause and kind of change", "",
          "Causes as in MISS_DIAGNOSIS_B3.notes.md (by failure, per missed test). Kinds of change: every kind the patch "
          "makes in the package's files (function body, signature, function or method added or removed, class "
          "attribute, module fails on later import: an annotation, default or decorator of a changed `def` names "
          "something the module does not bind at import, other: base classes, classes added or removed, module-level "
          "statements, new files).", "",
          "| Case | Broken | ValueRTS missed | testmon missed | Marked | Unmarked | Cross-file | Name | Reused a build "
          "(structure) | Kinds of change |", "|---|---|---|---|---|---|---|---|---|---|"]
    for c, e in res.items():
        cs = e["causes"]
        ru = e["reused_a_build"]
        L.append(f"| {short(c)} | {e['broken']} | {e['valuerts']['missed']} | {e['testmon']['missed']} | "
                 f"{cs['shared build, marked']} | {cs['shared build, unmarked']} | {cs['cross-file state']} | "
                 f"{cs['name lookup']} | {ru['marked'] + ru['unmarked']} | {', '.join(e['kinds'])} |")
    # C: the by-cause line with the kind of change as the second axis
    body_only = lambda e: e["kinds"] == ["function body"]
    groups = collections.OrderedDict([("function body only", body_only),
                                      ("with a change outside function bodies", lambda e: not body_only(e))])
    L += ["", "## C. By cause and kind of change (missed tests)", "",
          "Rows: the cause. Columns: the cases whose patch changes only function bodies, and those that also change "
          "something outside them (any other kind). A case's missed tests all go to its column.", "",
          "| Cause | " + " | ".join(groups) + " | All |", "|---|" + "---|" * (len(groups) + 1)]
    for cn in CAUSE_NAMES:
        cells = [sum(e["causes"][cn] for e in res.values() if f(e)) for f in groups.values()]
        L.append(f"| {cn} | " + " | ".join(str(x) for x in cells) + f" | {sum(cells)} |")
    tot = [sum(e["valuerts"]["missed"] for e in res.values() if f(e)) for f in groups.values()]
    L.append("| **all** | " + " | ".join(str(x) for x in tot) + f" | {sum(tot)} |")
    nc = [sum(1 for e in res.values() if f(e)) for f in groups.values()]
    tz = [sum(1 for e in res.values() if f(e) and e["testmon"]["missed"] == 0) for f in groups.values()]
    L += ["", "Cases: " + "; ".join(f"{g} {n} (testmon misses none in {z})" for g, n, z in zip(groups, nc, tz)) + ".", "",
          "Per kind (a case counts under every kind its patch makes):", "",
          "| Kind of change | Cases | ValueRTS missed in them | Of which reused a build (structure) | testmon misses none |",
          "|---|---|---|---|---|"]
    for k in KINDS:
        es = [e for e in res.values() if k in e["kinds"]]
        L.append(f"| {k} | {len(es)} | {sum(e['valuerts']['missed'] for e in es)} | "
                 f"{sum(e['reused_a_build']['marked'] + e['reused_a_build']['unmarked'] for e in es)} | "
                 f"{sum(1 for e in es if e['testmon']['missed'] == 0)} |")
    bad = {c: e["cause_count_mismatch"] for c, e in res.items() if "cause_count_mismatch" in e}
    if bad:
        L += ["", "Cause counts that do not add up to the case's missed tests: " + json.dumps(bad)]
    open(os.path.join(OUT, "TESTMON_WHY.md"), "w").write("\n".join(L) + "\n")
    print(os.path.join(OUT, "TESTMON_WHY.md"))


if __name__ == "__main__":
    main()
