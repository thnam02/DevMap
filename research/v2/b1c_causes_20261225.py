"""b1c_causes_20261225.py (user, 2026-12-24 ~19:50Z): exploratory, post hoc diagnosis of B1c's incomplete breaking
cases, as defined in results/stats/PLAN.md section 16. Not part of the declared tests: H1 and H2 are not recomputed and
no scored row, map or database changes (testmon databases are read from copies in /dev/shm; maps and outcomes are only
read).

  b1c_causes_20261225.py run   -> results/b1c/causes_b1c_20261225.json, results/b1c/CAUSES_B1C_20261225.md

Runs on the machine that holds the B1c work folders (the cloud): stats python (stats_ab), testmon 2.2.0's
process_code from B1's interpreter (TESTMON_SITE) for testmon's block checksums.
"""
from __future__ import annotations

import ast
import collections
import gzip
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WORK = os.environ.get("PROVISO_WORK", "/home/cloud_valuerts/proviso-work/v2")
TESTMON_SITE = os.environ.get("TESTMON_SITE", "/home/cloud_valuerts/proviso-work/venv/lib/python3.12/site-packages")
sys.path.append(TESTMON_SITE)
from testmon.process_code import Module, blob_to_checksums, methods_to_checksums  # noqa: E402
import testmon  # noqa: E402
import b1c_score_20261224 as S  # noqa: E402

RES = os.path.join(HERE, "results", "b1c")
MD = os.path.join(RES, "CAUSES_B1C_20261225.md")
JS = os.path.join(RES, "causes_b1c_20261225.json")
SHM = "/dev/shm/b1c_causes"
PROC = ("ProcessPoolExecutor", "multiprocessing", "subprocess", "sys.executable")
READS = ("open(", "read_text", "read_bytes")
WALKS = ("os.walk", "glob(", ".glob(", "rglob(")

C_REM, C_COLL, C_CALL, C_SUB, C_DATA, C_FIX, C_IMP, C_ND = (
    "removed name", "file that fails to import", "failed in the call phase during recording", "subprocess",
    "data file", "fixture credited to another test", "import-time value", "not diagnosed")


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout


def show(repo, rev, f):
    r = subprocess.run(["git", "-C", repo, "show", f"{rev}:{f}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def is_test_path(f):
    b = os.path.basename(f)
    return f.startswith(("tests/", "test/")) or "/tests/" in f or "/test/" in f or b.startswith("test_") or b == "conftest.py"


# --------------------------------------------------------------------------------------------- the change
def line_kinds(src, lines):
    """{line: kind} of the given lines of src (one side of the diff)."""
    out = {}
    if src is None or not lines:
        return out
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return {ln: "file does not parse" for ln in lines}
    text = src.splitlines()
    spans = []

    def doc(b):
        return b and isinstance(b[0], ast.Expr) and isinstance(getattr(b[0], "value", None), ast.Constant) \
            and isinstance(b[0].value.value, str)

    def visit(node, depth, scope):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for d in ch.decorator_list:
                    spans.append((d.lineno, d.end_lineno, "decorator", depth))
                spans.append((ch.lineno, max(ch.lineno, ch.body[0].lineno - 1), "def line", depth))
                if doc(ch.body):
                    spans.append((ch.body[0].lineno, ch.body[0].end_lineno, "docstring", depth + 1))
                spans.append((ch.body[0].lineno, ch.end_lineno, "function body", depth))
                visit(ch, depth + 1, "function")
            elif isinstance(ch, ast.ClassDef):
                for d in ch.decorator_list:
                    spans.append((d.lineno, d.end_lineno, "decorator", depth))
                if doc(ch.body):
                    spans.append((ch.body[0].lineno, ch.body[0].end_lineno, "docstring", depth + 1))
                spans.append((ch.lineno, ch.end_lineno, "class-level statement", depth))
                visit(ch, depth + 1, "class")
            elif scope == "module" and isinstance(ch, ast.stmt):
                if isinstance(ch, (ast.Import, ast.ImportFrom)):
                    k = "module-level import"
                elif isinstance(ch, ast.Expr) and isinstance(getattr(ch, "value", None), ast.Constant) \
                        and isinstance(ch.value.value, str):
                    k = "docstring"
                elif isinstance(ch, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                    k = "module-level assignment"
                else:
                    k = "module-level statement"
                spans.append((ch.lineno, ch.end_lineno, k, depth))
    visit(tree, 0, "module")
    for ln in lines:
        s = text[ln - 1].strip() if 0 < ln <= len(text) else ""
        if not s:
            out[ln] = "blank"
            continue
        if s.startswith("#"):
            out[ln] = "comment"
            continue
        best = None
        for a, b, k, d in spans:
            if a <= ln <= b and (best is None or d > best[1] or (d == best[1] and b - a < best[2])):
                best = (k, d, b - a)
        out[ln] = best[0] if best else "module-level statement"
    return out


def diff_lines(repo, p, c, f):
    lp, lc = [], []
    for l in git(repo, "diff", "-U0", "--no-renames", p, c, "--", f).splitlines():
        if l.startswith("@@"):
            a, b = l.split()[1], l.split()[2]
            s, n = (a[1:].split(",") + ["1"])[:2]
            lp += list(range(int(s), int(s) + int(n)))
            s, n = (b[1:].split(",") + ["1"])[:2]
            lc += list(range(int(s), int(s) + int(n)))
    return lp, lc


def tm_blocks(src):
    if src is None:
        return {}
    return {methods_to_checksums([b.checksum])[0]: ("<module>" if b.name == "unknown" else b.name)
            for b in Module(source_code=src, ext="py").blocks}


def defs(src):
    out = {}
    if src:
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                out.setdefault(n.name, []).append((n.lineno, n.end_lineno))
    return out


def removed_names(src_p, src_c):
    """Top-level and class-level def / class / assigned names at P that are gone at C."""
    def names(src):
        s = set()
        if not src:
            return s
        t = ast.parse(src)
        for n in t.body:
            for x in ([n] + (n.body if isinstance(n, ast.ClassDef) else [])):
                if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    s.add(x.name)
                elif isinstance(x, ast.Assign):
                    s |= {tt.id for tt in x.targets if isinstance(tt, ast.Name)}
        return s
    return sorted(names(src_p) - names(src_c))


def module_names(src):
    """Names bound at module level (def, class, assignment, import)."""
    s = set()
    if not src:
        return s
    for n in ast.parse(src).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            s.add(n.name)
        elif isinstance(n, ast.Assign):
            s |= {t.id for t in n.targets if isinstance(t, ast.Name)}
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            s |= {(a.asname or a.name).split(".")[0] for a in n.names}
    return s


def change(repo, par, cid):
    files = []
    for l in git(repo, "diff", "--name-status", "--no-renames", par, cid).splitlines():
        st, f = l.split("\t", 1)
        d = {"file": f, "status": st, "test_file": is_test_path(f), "python": f.endswith(".py")}
        if d["python"] and not d["test_file"]:
            sp, sc = show(repo, par, f), show(repo, cid, f)
            lp, lc = diff_lines(repo, par, cid, f)
            k = list(line_kinds(sp, lp).values()) + list(line_kinds(sc, lc).values())
            d["kinds"] = dict(collections.Counter(k))
            bp, bc = tm_blocks(sp), tm_blocks(sc)
            d["tm_changed"] = [x for x in bp if x not in bc]
            d["tm_changed_names"] = sorted({bp[x] for x in d["tm_changed"]})
            dp = defs(sp)
            d["changed_def_lines"] = sorted({ln for nm in d["tm_changed_names"] if nm != "<module>"
                                             for ln, _ in dp.get(nm, [])})
            d["removed_names"] = removed_names(sp, sc)
            d["added_module_names"] = sorted(module_names(sc) - module_names(sp))
        files.append(d)
    return files


# --------------------------------------------------------------------------------------------- the test's source
def test_source(repo, par, tid):
    """(function source, the sources of same-file helpers it calls by name or self.NAME, fixture names) at P."""
    f = tid.split("::")[0]
    if not f.endswith(".py"):
        return "", "", []
    src = show(repo, par, f)
    if not src:
        return "", "", []
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return "", "", []
    fn = tid.split("::")[-1].split("[")[0]
    allf = {n.name: n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    node = allf.get(fn)
    if not node:
        return "", "", []
    body = ast.get_source_segment(src, node) or ""
    called = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            if isinstance(n.func, ast.Name):
                called.add(n.func.id)
            elif isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id == "self":
                called.add(n.func.attr)
    fixtures = [a.arg for a in node.args.args if a.arg not in ("self",)]
    helpers = "\n".join(ast.get_source_segment(src, allf[c]) or "" for c in sorted((called | set(fixtures)) & set(allf))
                        if c != fn)
    return body, helpers, fixtures


# --------------------------------------------------------------------------------------------- testmon record
def tm_record(db, tests, files):
    os.makedirs(SHM, exist_ok=True)
    cp = os.path.join(SHM, hashlib.sha1(db.encode()).hexdigest()[:10] + ".db")
    shutil.copyfile(db, cp)
    con = sqlite3.connect(f"file:{cp}?mode=ro", uri=True)
    out = {}
    try:
        others = {}
        for d in files:
            if not d.get("tm_changed"):
                continue
            ch = set(d["tm_changed"])
            hold = []
            for tn, blob in con.execute(
                    "select t.test_name, f.method_checksums from test_execution t join test_execution_file_fp l on "
                    "l.test_execution_id = t.id join file_fp f on f.id = l.fingerprint_id where f.filename = ?",
                    (d["file"],)):
                if blob and ch & set(blob_to_checksums(blob)):
                    hold.append(tn)
            others[d["file"]] = hold
        for t in tests:
            rows = con.execute("select id from test_execution where test_name = ? or test_name like ?",
                               (t, t + "[%")).fetchall()
            per = {}
            for d in files:
                if not d.get("python") or d.get("test_file"):
                    continue
                held, hit = False, False
                for (rid,) in rows:
                    for (blob,) in con.execute(
                            "select f.method_checksums from test_execution_file_fp l join file_fp f on "
                            "f.id = l.fingerprint_id where l.test_execution_id = ? and f.filename = ?", (rid, d["file"])):
                        held = True
                        if blob and set(d.get("tm_changed") or []) & set(blob_to_checksums(blob)):
                            hit = True
                ho = [x for x in others.get(d["file"], []) if x.split("[")[0] != t]
                per[d["file"]] = {"holds_block_of_file": held, "holds_changed_block": hit,
                                  "other_tests_holding_changed_block": len(ho),
                                  "same_file_tests_holding_changed_block": sum(
                                      1 for x in ho if x.split("::")[0] == t.split("::")[0])}
            out[t] = {"records": len(rows), "files": per}
    finally:
        con.close()
        os.remove(cp)
    return out


# --------------------------------------------------------------------------------------------- ValueRTS record
def vr_record(mapf, tests, files):
    m = json.load(open(mapf))
    out = {}
    chdef = {(d["file"], ln) for d in files if d.get("python") and not d.get("test_file") for ln in d.get("changed_def_lines", [])}
    nonpy_changed = {d["file"] for d in files if not d["python"] and not d["test_file"]}
    for t in tests:
        ks = [k for k in m if k == t or k.startswith(t + "::") or k.startswith(t + "[")]
        funcs = set()
        fx = set()
        oks = []
        for k in ks:
            e = m[k]
            funcs |= {(a, b) for a, b in e.get("funcs", [])}
            fx |= set(e.get("fx", []))
            oks.append(e.get("ok"))
        others = sum(1 for k, e in m.items() if not k.startswith("__") and isinstance(e, dict) and k not in ks
                     and chdef & {(a, b) for a, b in e.get("funcs", [])})
        same = sum(1 for k, e in m.items() if not k.startswith("__") and isinstance(e, dict) and k not in ks
                   and k.split("::")[0] == t.split("::")[0] and chdef & {(a, b) for a, b in e.get("funcs", [])})
        fxr = m.get("__fixtures__", {})
        # module-scoped shared instances: "<name>@<test file>[0]" (session "@[0]" left out)
        shared = sorted(x for x in fx if "@" in x and x.endswith("]") and not x.startswith("<")
                        and "::" not in x.split("@", 1)[1] and not x.split("@", 1)[1].startswith("["))
        own_fx_hold = any(chdef & {(a, b) for a, b in fxr.get(x, {}).get("funcs", [])}
                          for x in fx if x not in shared)
        holders = []
        tf = t.split("::")[0]
        for k, e in m.items():
            if k.startswith("__") or not isinstance(e, dict) or k in ks or k.split("::")[0] != tf:
                continue
            efx = set(e.get("fx", []))
            if not (efx & set(shared)):
                continue
            held = {(a, b) for a, b in e.get("funcs", [])}
            for x in efx:
                held |= {(a, b) for a, b in fxr.get(x, {}).get("funcs", [])}
            if chdef & held:
                holders.append(k)
        out_extra = {"shared_module_fixture_instances": shared, "own_fixtures_hold_changed_function": own_fx_hold,
                     "same_file_tests_sharing_it_that_hold_changed_function": len(holders),
                     "examples": holders[:3]}
        out[t] = {**out_extra, "entries": len(ks), "recording_ok_false": sum(1 for o in oks if o is False),
                  "holds_changed_function": bool(chdef & funcs),
                  "holds_function_of_changed_file": sorted({a for a, b in funcs if any(a == d["file"] for d in files
                                                                                      if d["python"])}),
                  "holds_changed_nonpython_file": sorted({a for a, b in funcs if a in nonpy_changed}),
                  "other_tests_holding_changed_function": others, "same_file_tests_holding_changed_function": same,
                  "shared_fixtures": sorted(x for x in fx if "@" in x and not x.startswith(("<", "::event_loop",
                                            "::tmp_path_factory", "::_session_faker", "::anyio"))
                                            and (x.split("@", 1)[1].startswith("[") or "::" not in x.split("@", 1)[1])
                                            and "::" in x)}
    return out


# --------------------------------------------------------------------------------------------- the rules
def whole_file_failure(so, t):
    return "::" not in t and isinstance(so, dict) and t in so and so[t][0] is False


def cause(tool, t, ch, rec, so, body, helpers, repo, par):
    """(cause, established|likely, evidence) by PLAN.md 16's rules, first that applies."""
    src_all = body + "\n" + helpers
    py = [d for d in ch if d.get("python") and not d.get("test_file")]
    # 1, 2
    if whole_file_failure(so, t):
        for d in py:
            for nm in d.get("removed_names", []):
                hits = [l for l in git(repo, "grep", "-n", "-w", nm, par).splitlines()
                        if is_test_path(l.split(":", 2)[1])]
                if hits:
                    return C_REM, "established", (f"{d['file']} removes `{nm}`; kept-at-parent files name it: "
                                                  + "; ".join(h.split(':', 1)[1][:120] for h in hits[:3])
                                                  + f"; {t} fails as a whole file in the S outcomes")
        return C_COLL, "established", f"{t} fails as a whole file in the S outcomes"
    # 3
    if tool == "proviso" and rec.get("recording_ok_false"):
        return C_CALL, "established", f"{rec['recording_ok_false']} of its map entries failed in the recording"
    holds_changed = rec.get("holds_changed_function") if tool == "proviso" else any(
        x["holds_changed_block"] for x in rec["files"].values())
    holds_any = (bool(rec.get("holds_function_of_changed_file")) if tool == "proviso"
                 else any(x["holds_block_of_file"] for x in rec["files"].values()))
    # 4
    sub = [k for k in PROC if k in src_all]
    if sub and not holds_changed:
        return C_SUB, ("established" if not holds_any else "likely"), (
            f"the test or a helper of its file uses {', '.join(sub)}; the record holds "
            + ("no block of the changed files" if not holds_any else "other blocks of the changed file, not the changed one"))
    # 5
    deleted = [d["file"] for d in ch if not d["python"] and not d["test_file"] and d["status"] == "D"]
    named = [f for f in deleted if os.path.basename(f) in src_all]
    if named:
        return C_DATA, "established", f"the test names {', '.join(os.path.basename(x) for x in named)}, which the change deletes"
    if any(w in src_all for w in WALKS) and any(r in src_all for r in READS) and not holds_changed:
        return C_DATA, "established", "the test walks the package and reads its files as text; the record holds no changed block"
    if tool == "proviso" and rec.get("holds_changed_nonpython_file") and not holds_changed:
        return C_DATA, "likely", (f"the record holds the changed {', '.join(rec['holds_changed_nonpython_file'])} "
                                  "and no changed Python function")
    # 7a (PLAN.md 16a: checked before 6)
    if "dir(" in body and not holds_any:
        added = [(d["file"], d["added_module_names"]) for d in py if d.get("added_module_names")]
        if added:
            return C_IMP, "established", (
                "the test enumerates a module's names (dir()); the change adds module-level names "
                + "; ".join(f"{os.path.basename(f)}: {', '.join(n[:4])}" for f, n in added)
                + "; the record holds no block of the changed files")
    # 6 (PLAN.md 16a)
    vrr = rec if tool == "proviso" else rec.get("map", {})
    fh = vrr.get("same_file_tests_sharing_it_that_hold_changed_function", 0)
    sh = vrr.get("shared_module_fixture_instances", [])
    if fh and sh and not holds_changed and not vrr.get("own_fixtures_hold_changed_function"):
        named = any(w in x.split("@")[0].lower() for x in sh for w in ("cache", "shared"))
        return C_FIX, ("established" if named else "likely"), (
            f"uses the module-scoped instance(s) {', '.join(x.split('@')[0] for x in sh[:3])}; {fh} test(s) of its "
            f"file sharing it hold a changed function (e.g. "
            f"{', '.join('`' + x.split('::')[-1] + '`' for x in vrr.get('examples', [])[:2])}); its own record and "
            "fixtures hold none")
    # 7
    if not holds_any:
        ks = collections.Counter()
        for d in py:
            ks.update(d.get("kinds", {}))
        imp = {"class-level statement", "module-level import", "module-level assignment", "module-level statement"}
        code = {k for k in ks if k not in ("blank", "comment")}
        if code & imp:
            est = code <= imp
            return C_IMP, ("established" if est else "likely"), (
                "the record holds no block of the changed files; changed lines: " + ", ".join(sorted(code)))
    # 8
    ev = []
    if tool == "proviso":
        ev.append(f"record holds a changed function: {rec.get('holds_changed_function')}; "
                  f"{rec.get('other_tests_holding_changed_function')} other tests hold one")
    else:
        ev.append("; ".join(f"{f}: holds file {x['holds_block_of_file']}, changed block {x['holds_changed_block']}, "
                            f"{x['other_tests_holding_changed_block']} other tests hold one" for f, x in rec["files"].items()))
    return C_ND, "-", " ".join(ev)


# --------------------------------------------------------------------------------------------- main
def run():
    if os.path.exists(MD) or os.path.exists(JS):
        raise SystemExit(f"refused: {MD} or {JS} exists")
    fz, cases, _lines, _g = S.load(os.path.join(RES, "freeze_20261224.json"), HERE)
    SA = S.stats_ab()
    out = []
    for c in cases:
        if not c["breaking"]:
            continue
        st = {t: {r: (SA.value(c, t, r) or {}).get("ok") for r in ("visible", "original")} for t in ("proviso", "testmon")}
        if st["proviso"]["visible"] and st["testmon"]["visible"]:
            continue
        p, rank, cid = c["project"], c["rank"], c["id"]
        pair = next(x for x in fz["projects"][p]["pairs"] if x["rank"] == rank)
        par = pair["parent"]
        repo = os.path.join(WORK, p, "src")
        ch = change(repo, par, cid)
        so = json.load(gzip.open(os.path.join(WORK, p, "b1c", cid[:12], "S_outcomes.json.gz")))
        mapf = os.path.join(WORK, p, "b1", cid[:12], "covmap.json")
        S_ = c["row"]["S"]
        case = {"project": p, "rank": rank, "id": cid, "parent": par, "part": c["part"],
                "change_class": c["import_time_class"], "status": st, "failing": S_.get("failing"),
                "changed_files": ch, "tools": {}}
        vr_all = None
        for tool in ("proviso", "testmon"):
            if st[tool]["visible"]:
                continue
            missed = S_["tools"][tool].get("missed_visible") or []
            if tool == "testmon":
                db = pair["tools"]["testmon"]["testmon_short"]["db"].replace("WORK", WORK)
                recs = tm_record(db, missed, ch)
                vr_all = vr_all or vr_record(mapf, missed, ch)
                for t in missed:
                    recs[t]["map"] = vr_all.get(t, {})
                srcinfo = {"testmon_db": pair["tools"]["testmon"]["testmon_short"]["db"],
                           "testmon_db_mtime": pair["tools"]["testmon"]["testmon_short"].get("db_mtime"),
                           "testmon_db_now_mtime": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.stat(db).st_mtime))}
            else:
                recs = vr_record(mapf, missed, ch)
                srcinfo = {"map": f"WORK/{p}/b1/{cid[:12]}/covmap.json"}
            per = {}
            for t in missed:
                body, helpers, fixtures = test_source(repo, par, t)
                cz, how, ev = cause(tool, t, ch, recs[t], so, body, helpers, repo, par)
                per[t] = {"cause": cz, "basis": how, "evidence": ev, "record": recs[t],
                          "original_rule_missed": t in (S_["tools"][tool].get("missed") or [])}
            case["tools"][tool] = {"missed_visible": missed, "missed_original": S_["tools"][tool].get("missed"),
                                   "source": srcinfo, "tests": per}
        out.append(case)
    n = collections.Counter((bool(c["status"]["proviso"]["visible"]), bool(c["status"]["testmon"]["visible"])) for c in out)
    if (n[(True, False)], n[(False, True)], n[(False, False)]) != (15, 3, 1):
        raise SystemExit(f"refused: case counts {dict(n)} are not 15 / 3 / 1")
    res = {"written": S.now(), "script_sha256": hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest(),
           "testmon_version": getattr(testmon, "__version__", None), "plan": "results/stats/PLAN.md sections 16 and 16a",
           "cases": out}
    json.dump(res, open(JS + ".new", "w"), indent=1, default=str)
    os.replace(JS + ".new", JS)
    write(res)


def case_cause(case, tool):
    """One cause per case and tool: the cause of its missed tests (all the same, or listed)."""
    ts = case["tools"][tool]["tests"]
    cs = collections.Counter((v["cause"], v["basis"]) for v in ts.values())
    return cs


def write(res):
    L = ["# B1c: causes of the incomplete breaking cases (exploratory, post hoc)", "",
         "**Exploratory, post hoc diagnosis (not part of the declared tests; H1/H2 unchanged).**", "",
         "**Rule: the visible rule is the main scoring (`missed_visible`); the original rule is shown beside it.**", "",
         f"Written {res['written']} by `research/v2/b1c_causes_20261225.py run` (numbers: `causes_b1c_20261225.json`), "
         "as defined in results/stats/PLAN.md section 16 and 16a (written after the helper had read these cases' stored "
         "evidence: the rules are post hoc). Stored rows, maps, outcomes and testmon databases only (databases read "
         "from copies); no tool or test was run; no scored row changed. Cases: H1's breaking pairs where ValueRTS or "
         "testmon is incomplete under the visible rule (FREEZE_20261224.md's scored rows). Scenario S keeps test files as "
         "at the parent, so only changed non-test files count. testmon blocks: testmon "
         f"{res.get('testmon_version')}'s own block checksums of each changed file at the parent and the commit.", "",
         "Basis: **established** = shown by the stored record, outcome or source as the rule states; **likely** = the "
         "rule's weaker condition only (the evidence column says what is and is not shown).", ""]
    # summary
    L += ["## Summary by cause", ""]
    for tool, name in (("testmon", "testmon"), ("proviso", "ValueRTS")):
        cases_n = collections.Counter()
        tests_n = collections.Counter()
        for c in res["cases"]:
            if tool not in c["tools"]:
                continue
            cc = case_cause(c, tool)
            key = " + ".join(f"{a} ({b})" for (a, b), _ in sorted(cc.items()))
            cases_n[key] += 1
            for (a, b), k in cc.items():
                tests_n[(a, b)] += k
        L += [f"**{name}** ({sum(cases_n.values())} incomplete cases)", "",
              "| cause (basis) | cases | missed failing tests |", "|---|---|---|"]
        by = collections.defaultdict(lambda: [0, 0])
        for key, k in cases_n.items():
            by[key][0] += k
        for key in by:
            parts = [tuple(x.rsplit(" (", 1)) for x in key.split(" + ")]
            by[key][1] = sum(tests_n[(a, b.rstrip(")"))] for a, b in parts)
        for key, (nc, nt) in sorted(by.items(), key=lambda x: -x[1][0]):
            L.append(f"| {key} | {nc} | {nt} |")
        L.append("")
    # rows
    L += ["## One row per case", "",
          "| project | commit | part | change class | changed lines' kind (non-test .py files) | ValueRTS (visible / original) | testmon (visible / original) | tool | failing tests missed | record holds a block of the changed file / a changed block | cause (basis): evidence |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]

    def ok(x):
        return "complete" if x else "incomplete"
    for c in res["cases"]:
        kinds = collections.Counter()
        for d in c["changed_files"]:
            kinds.update(d.get("kinds") or {})
        kd = ", ".join(f"{k} {v}" for k, v in sorted(kinds.items()) if k not in ("blank",)) or "no Python line"
        np_ = [d["file"] for d in c["changed_files"] if not d["python"] and not d["test_file"]]
        if np_:
            kd += f"; non-Python files changed: {len(np_)}"
        for tool in ("proviso", "testmon"):
            if tool not in c["tools"]:
                continue
            for t, v in c["tools"][tool]["tests"].items():
                r = v["record"]
                if tool == "testmon":
                    hb = "; ".join(f"{os.path.basename(f)}: {'yes' if x['holds_block_of_file'] else 'no'} / "
                                   f"{'yes' if x['holds_changed_block'] else 'no'}" for f, x in r["files"].items())
                else:
                    hb = (f"functions of changed files: {'yes' if r['holds_function_of_changed_file'] else 'no'} / "
                          f"changed function: {'yes' if r['holds_changed_function'] else 'no'}"
                          + (f"; changed non-Python file held: {', '.join(os.path.basename(x) for x in r['holds_changed_nonpython_file'])}"
                             if r.get("holds_changed_nonpython_file") else ""))
                L.append(f"| {c['project']} | {c['id'][:12]} (rank {c['rank']}) | {c['part']} | {c['change_class']} | {kd} | "
                         f"{ok(c['status']['proviso']['visible'])} / {ok(c['status']['proviso']['original'])} | "
                         f"{ok(c['status']['testmon']['visible'])} / {ok(c['status']['testmon']['original'])} | "
                         f"{'ValueRTS' if tool == 'proviso' else 'testmon'} | `{t}`"
                         f"{'' if v['original_rule_missed'] else ' (not missed under the original rule)'} | {hb} | "
                         f"{v['cause']} ({v['basis']}): {v['evidence']} |")
    L += ["", "## Sources", "", "testmon: the scored testmon row's database (path; mtime when frozen; mtime now). ValueRTS: "
          "the scored row's map.", ""]
    for c in res["cases"]:
        for tool, v in c["tools"].items():
            s = v["source"]
            L.append(f"- {c['project']} rank {c['rank']} {('ValueRTS' if tool == 'proviso' else 'testmon')}: "
                     + ", ".join(f"{k} {x}" for k, x in s.items()))
    open(MD + ".new", "w").write("\n".join(L) + "\n")
    os.replace(MD + ".new", MD)
    print(MD)
    print(JS)


if __name__ == "__main__":
    if sys.argv[1:] != ["run"]:
        sys.exit(__doc__)
    run()
