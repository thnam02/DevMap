"""gaps_eval.py: v2.5-dev 5967dab (two B1b gaps closed; switches PROVISO_OFF=testimports and PROVISO_OFF=dyndoc)
against 28cdcbe, selection only, from the saved maps (always with PROVISO_OFF=mprecord: the maps are v2.3.x).

Run each command from the checkout whose src is under test (pipeline.py puts that checkout's src first), with the
project's interpreter, as the other rescore lanes do. Every tag has its own tree (trees/rs-<tag>), so its base
snapshot cache is apart from the other tags' (5967dab's BASE_FORMAT .b5 takes the base snapshot again anyway).

Scoring expands a whole-file entry in the tool's selection (a test file it runs whole, e.g. one whose collection reads
a changed data file) to that file's universe tests before the cut to the universe.

  gaps_eval.py select TAG b1 PROJECT [ID ...]   B1 ok pairs (S, F)  -> <PROVISO_WORK>/<project>/rescore/TAG/<id12>.json
  gaps_eval.py select TAG b1b [ID ...]          B1b instances (R)   -> <PROVISO_WORK>/swe/rescore/TAG/<id>.json
  gaps_eval.py top3 [PROJECT ...]               ids of the three largest increases per project (GAPS_TAG over g28)
  gaps_eval.py nochange TAG PROJECT             part 4 on one pair of PROJECT -> <PROVISO_WORK>/<project>/gaps/nochange-TAG.json
  gaps_eval.py write [PART ...]                 results/v25/gaps_eval.md from what is there (parts 1-5)
  gaps_eval.py write6                           Part 6 (GAPS_TAG against GAPS_PREV, every item), replacing only Part 6

Tags: g28 (28cdcbe), g232 (v2.3.2, part 5), and the tool under test's tag, GAPS_TAG (default g5967; g<commit>), with
<tag>-offti / -offdd / -offcn for testimports / dyndoc / clsnames off. GAPS_LABEL names that commit in the report.
The 5967dab records (g5967...) stay and are shown beside a later commit's in parts 1 and 2.
Part 6 compares GAPS_TAG with an earlier commit's tag, GAPS_PREV (label GAPS_PREV_LABEL; GAPS_NOTE says what changed):
the no-change check, pvlib, the five xarray instances of parts 1-2, and every other item with the reason it differs.
"""
from __future__ import annotations

import ast
import glob
import json
import os
import re
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import rescore_v232 as RS  # noqa: E402
from dc_engine import impact as I  # noqa: E402

PART1 = {"pydata__xarray-4758": "xarray/tests/test_missing.py",
         "pydata__xarray-4911": "xarray/tests/test_duck_array_ops.py::test_docs"}
PART2 = ["pydata__xarray-2922", "pydata__xarray-4510", "pydata__xarray-7052"]
PART5 = ("pylint", "b0c50ba7bc")
TAG = os.environ.get("GAPS_TAG", "g5967")
LABEL = os.environ.get("GAPS_LABEL", {"g5967": "5967dab"}.get(TAG, TAG[1:]))
OFF = {"testimports": f"{TAG}-offti", "dyndoc": f"{TAG}-offdd", "clsnames": f"{TAG}-offcn"}
PREV = os.environ.get("GAPS_PREV", "g64bf9e0")
PREV_LABEL = os.environ.get("GAPS_PREV_LABEL", PREV[1:])
NOTE = os.environ.get("GAPS_NOTE", "")
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUT = os.path.join(RES, "v25", "gaps_eval.md")


# --------------------------------------------------------------------------------------------- selection

def _names_at(tree, f, ln):
    try:
        t = ast.parse(open(os.path.join(tree, f), encoding="utf-8").read())
    except (OSError, SyntaxError, ValueError):
        return set()
    return {n.name for n in ast.walk(t)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.lineno == ln}


def _sel(tree, cov, universe):
    """The tool's selection with whole-file entries expanded; for g5967-like runs also which test-side file links a
    selected test file to the change (names it shares with the changed values that the test file itself lacks)."""
    calls = {}
    orig = getattr(I, "_test_side_imports", None)
    if orig is not None:
        def traced(root, tfile):
            r = orig(root, tfile)
            calls[tfile] = list(r)
            return r
        I._test_side_imports = traced
    t = time.time()
    try:
        sel, why = I.selection(tree, cov, PL.PY)
    finally:
        if orig is not None:
            I._test_side_imports = orig
    keys = sorted(why.get("import_state_changed", []))
    res = {"src": I.__file__, "proviso_off": os.environ.get("PROVISO_OFF", ""), "n_raw": None if sel is None else len(sel),
           "reason": why.get("reason"), "import_state_n": why.get("import_state_n"), "keys": keys[:600],
           "changed_functions": len(why.get("changed_functions", [])), "secs": round(time.time() - t, 1)}
    u = set(universe)
    if sel is None:
        res.update(sel=None, files=[], expanded=0)
    else:
        whole = sorted({s for s in sel if "::" not in s})
        exp = {n for n in u if n.split("::", 1)[0] in set(whole)}
        cut = set(sel) & u
        res.update(sel=sorted(cut | exp), files=whole, expanded=len(exp - cut))
    if calls and sel is not None:
        changed = set()
        for k in keys:
            changed |= set(re.findall(r"[A-Za-z_]\w*", k.split(":", 1)[-1]))
        for f, ln in why.get("changed_functions", []):
            changed |= _names_at(tree, f, ln)
        links = {}
        selected_files = {n.split("::", 1)[0] for n in sel}
        for tfile, imps in calls.items():
            if tfile not in selected_files:
                continue
            own = I._file_names(os.path.join(tree, tfile)) & changed
            hits = [(g, sorted(I._file_names(os.path.join(tree, g)) & changed)[:8]) for g in imps]
            hits = [h for h in hits if h[1]]
            if hits and not own:
                links[tfile] = hits[:6]
        res["links"] = dict(sorted(links.items())[:200])
    return res


def select(tag, kind, args):
    RS._sel = _sel
    if kind == "b1":
        name, only = args[0], [a[:10] for a in args[1:]]
        if only:
            orig = b1.rows
            b1.rows = lambda n, _o=orig: {k: v for k, v in _o(n).items() if v["id"][:10] in only}
        RS.select_b1(tag, name)
    else:
        RS.select_b1b(tag, set(args) or None)


# --------------------------------------------------------------------------------------------- reading

def _b1b_rows():
    B = RS._b1b()
    return B.rows()


def _b1b_rec(tag, i):
    import swe_probe as P
    return PL.jload(os.path.join(P.WORK, "rescore", tag, f"{i}.json")) or {}


def _b1b_dir(r):
    return os.path.join(PL.BASE_WORK, f"b1b-{r['repo']}", "b1b", r["id"])


def _b1_projects():
    return sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(RES, "b1", "*", "rows.w0.jsonl")))


def _score(rec, universe, plain, truth, edited):
    sc, s = RS._scored(rec, universe, plain, truth, edited)
    return sc, s


def _pct(x, n):
    return round(100.0 * x / max(1, n), 2)


# --------------------------------------------------------------------------------------------- part 3 items

def _items():
    """(kind, project, row, scenario, rec28, recTAG, universe, plain, truth, edited) for every item both tags scored."""
    for kind, proj, r, sc, fa, fb, d in RS.items("g28", TAG, _b1_projects()):
        A, Bv = fa[sc], fb[sc]
        if "error" in A or "error" in Bv:
            yield kind, proj, r, sc, A, Bv, None, None, None, None
            continue
        universe, plain = RS._universe(d)
        yield kind, proj, r, sc, A, Bv, universe, plain, r[sc].get("failing", []), A.get("edited_test_files", [])


def _rec(kind, proj, i, sc, tag):
    if kind == "b1b":
        return _b1b_rec(tag, i).get("R")
    b1.use(proj)
    return (PL.jload(os.path.join(PL.WORK, "rescore", tag, f"{i[:12]}.json")) or {}).get(sc)


def _deltas():
    out = []
    for kind, proj, r, sc, A, Bv, U, plain, truth, ed in _items():
        i = r["id"]
        if U is None:
            out.append({"kind": kind, "proj": proj, "id": i, "sc": sc, "error": (A.get("error") or Bv.get("error"))})
            continue
        sa, seta = _score(A, U, plain, truth, ed)
        sb, setb = _score(Bv, U, plain, truth, ed)
        lost = sorted(set(truth) & set(U) & seta - setb)
        # against v2.3.2: the row's own v2.3.2 column (its missed list; the row's selection is not stored)
        t = (r[sc].get("tools") or {})
        g232 = t.get("proviso-v2.3.2") or t.get("proviso") or {}
        lost232 = None
        if g232 and "error" not in g232 and not g232.get("did_not_run"):
            lost232 = sorted((set(truth) & set(U)) - set(g232.get("missed", [])) - setb)
        cn = _rec(kind, proj, i, sc, OFF["clsnames"])
        cn_added = None
        if cn and "error" not in cn:
            _, setc = _score(cn, U, plain, truth, ed)
            cn_added = len(setb - setc)
        missed = {"g28": sorted(set(truth) & set(U) - seta), TAG: sorted(set(truth) & set(U) - setb)}
        out.append({"kind": kind, "proj": proj, "id": i, "sc": sc, "n": len(U), "same": seta == setb,
                    "lost232": lost232, "cn_added": cn_added,
                    "sel28": sa["selected"], "selT": sb["selected"],
                    "selT_raw": len(U) if Bv.get("sel") is None else len(Bv["sel"]),
                    "dtests": _pct(sb["selected"] - sa["selected"], len(U)),
                    "dtime": round(100 * (sb["time_share"] - sa["time_share"]), 2),
                    "lost": lost, "missed": missed,
                    "new_keys": sorted(set(Bv.get("keys") or []) - set(A.get("keys") or []))[:12],
                    "gained_files": sorted({n.split("::", 1)[0] for n in setb - seta})[:12],
                    "links": {f: v for f, v in (Bv.get("links") or {}).items()
                              if f in {n.split("::", 1)[0] for n in setb - seta}}})
    return out


def top3(projects=None):
    ds = [d for d in _deltas() if "error" not in d and not d["same"]]
    by = {}
    for d in ds:
        by.setdefault((d["kind"], d["proj"]), []).append(d)
    for (kind, proj), L in sorted(by.items()):
        if projects and proj not in projects:
            continue
        for d in sorted(L, key=lambda x: -x["dtests"])[:3]:
            print(kind, proj, d["id"], d["sc"])


# --------------------------------------------------------------------------------------------- part 4

def nochange(tag, name):
    """One ok pair of NAME, at its parent: (a) a change that leaves import-time state alone (a comment appended to
    one package module the snapshot imports): the import-time values the tool reports must be 0; (b) two snapshots
    of the same code: computed docstrings whose value differs between the two imports."""
    from dc_engine import importstate as S
    b1.use(name)
    rows = sorted((r for r in b1.rows(name).values() if r.get("status") == "ok"), key=lambda r: r.get("rank", 0))
    res = {"project": name, "tag": tag, "src": I.__file__, "proviso_off": os.environ.get("PROVISO_OFF", "")}
    for r in rows:
        p = r["parent"]
        d = os.path.join(PL.WORK, "b1", r["id"][:12])
        cov = PL.jload(os.path.join(d, "covmap.json"))
        if cov and (cov.get("__base__") or {}).get("commit") == p:
            break
    else:
        res["error"] = "no pair with a usable saved map"
        return _nc_save(res)
    RS.wait_load(f"nochange:{name}")
    res["pair"] = r["id"]
    tree = PL.make_tree(f"rs-{tag}-nc", p)
    b1.use_targets(tree)
    b1.to_parent(tree, p)
    files = I._snapshot_files(cov)
    pkg = [f for f in files if f.endswith(".py") and not I._is_test_path(f) and os.path.isfile(os.path.join(tree, f))]
    if not pkg:
        res["error"] = "no package module among the snapshot files"
        return _nc_save(res)
    target = sorted(pkg, key=lambda f: (f.count("/"), f))[0]
    with open(os.path.join(tree, target), "a", encoding="utf-8") as fh:
        fh.write("\n# gaps_eval no-change check\n")
    t = time.time()
    sel, why = I.selection(tree, cov, PL.PY)
    res["a"] = {"edited": target, "values": len(why.get("import_state_changed", [])),
                "keys": sorted(why.get("import_state_changed", []))[:50], "reason": why.get("reason"),
                "selected": None if sel is None else len(sel), "secs": round(time.time() - t, 1)}
    b1.to_parent(tree, p)
    s1 = S.snapshot(tree, files, PL.PY)
    s2 = S.snapshot(tree, files, PL.PY, heap_pad=1)
    if s1 is None or s2 is None:
        res["b"] = {"error": "snapshot failed"}
    else:
        diff = sorted(k for k in set(s1) | set(s2) if s1.get(k) != s2.get(k))
        docs = [k for k in diff if k.endswith(".__doc__") or "doc:" in str(s1.get(k)) or "doc:" in str(s2.get(k))]
        res["b"] = {"values": len(s1), "differ": len(diff), "differ_keys": diff[:50], "docstrings_differ": docs[:50]}
    PL.reset(tree)
    return _nc_save(res)


def _nc_save(res):
    b1.use(res["project"])
    f = os.path.join(PL.WORK, "gaps", f"nochange-{res['tag']}.json")
    os.makedirs(os.path.dirname(f), exist_ok=True)
    PL.jdump(res, f)
    print(time.strftime("%H:%M:%S"), "nochange", res["project"], res.get("a", {}).get("values"),
          res.get("b", {}).get("docstrings_differ"), res.get("error", ""), flush=True)
    return res


# --------------------------------------------------------------------------------------------- write

def _cell(rec, U, truth, plain, ed):
    if not rec:
        return None
    if "error" in rec:
        return {"error": rec["error"]}
    sc, s = _score(rec, U, plain, truth, ed)
    return {"selected": sc["selected"], "n_raw": rec.get("n_raw"), "files": rec.get("files", []),
            "expanded": rec.get("expanded", 0), "time": sc["time_share"], "missed": sorted(set(truth) & set(U) - s),
            "set": s, "keys": rec.get("keys") or [], "links": rec.get("links") or {}, "reason": rec.get("reason")}


def _part1_tags():
    if TAG == "g5967":
        return [("g28", "28cdcbe"), ("g5967", "5967dab, both switches on"), ("g5967-offti", "5967dab, testimports off"),
                ("g5967-offdd", "5967dab, dyndoc off")]
    return [("g28", "28cdcbe"), ("g5967", "5967dab (testimports, dyndoc)"), (TAG, f"{LABEL}, all switches on"),
            (OFF["dyndoc"], f"{LABEL}, dyndoc off"), (OFF["clsnames"], f"{LABEL}, clsnames off"),
            (OFF["testimports"], f"{LABEL}, testimports off")]


def _part1_2(L):
    rows = _b1b_rows()
    tags = _part1_tags()
    L += ["## Part 1: the two misses", ""]
    for i, want in PART1.items():
        r = rows.get(i)
        if not r:
            L += [f"### {i}", "", "Not in the B1b rows.", ""]
            continue
        U, plain = RS._universe(_b1b_dir(r))
        truth = (r.get("R") or {}).get("failing", [])
        cells = {}
        for t, _ in tags:
            rec = _b1b_rec(t, i)
            cells[t] = _cell(rec["R"] if "R" in rec else rec, U, truth, plain, [])
        L += [f"### {i}", "", f"Universe {len(U)} tests; {len(truth)} failing: " + ", ".join(f"`{t}`" for t in truth[:4])
              + (f" and {len(truth) - 4} more" if len(truth) > 4 else ""), ""]
        target = sorted(n for n in U if n == want or n.split("::", 1)[0] == want) if "::" not in want else [want]
        L += [f"Target: {'universe tests of ' if '::' not in want else ''}`{want}` ({len(target)} in the universe).", "",
              "| Tool | Selected (in the universe, whole files expanded) | Raw entries | Target tests selected | Failing tests missed |",
              "|---|---|---|---|---|"]
        for t, label in tags:
            c = cells[t]
            if c is None:
                L.append(f"| {label} | not run yet | | | |")
            elif "error" in c:
                L.append(f"| {label} | error: {c['error'][:120]} | | | |")
            else:
                hit = len(set(target) & c["set"])
                miss = c["missed"]
                L.append(f"| {label} | {c['selected']} ({_pct(c['selected'], len(U))}%) | {c['n_raw']} | {hit} of {len(target)} | "
                         + (", ".join("`" + m + "`" for m in miss[:3]) + (f" and {len(miss) - 3} more" if len(miss) > 3 else "")
                            if miss else "none") + " |")
        cT, c28, cdd = cells[TAG], cells["g28"], cells[OFF["dyndoc"]]
        if cT and "error" not in cT:
            if i.endswith("4758"):
                links = cT["links"].get(want)
                L += ["", f"Link ({LABEL}): the test-side files `{want}` imports that name a changed value the file itself "
                      "does not name:", ""]
                L += [f"- `{g}`: {', '.join('`' + n + '`' for n in names)}" for g, names in (links or [])] or \
                     ["- none recorded (the file is not selected, or its own names already link it)"]
            else:
                keys = cT["keys"]
                docs = [k for k in keys if k.endswith(".__doc__")]
                bare = [k for k in keys if k == "xarray.core.dataarray:DataArray.sum"]
                new = sorted(set(keys) - set((cdd or {}).get("keys") or []))
                L += ["", f"Changed import-time values at {LABEL} ({len(keys)}; {len(docs)} end in `.__doc__`; bare "
                      f"`DataArray.sum` {'present' if bare else 'absent'}):", "",
                      ", ".join(f"`{k}`" for k in keys[:60]) or "none", "",
                      f"Of these, present only with dyndoc on: {len(new)}."]
        L.append("")
    later = TAG != "g5967"
    L += ["## Part 2: the other pattern B instances", "",
          f"| Instance | 28cdcbe selected | 5967dab selected |{f' {LABEL} selected |' if later else ''} Change vs 28cdcbe (% tests) | "
          f"Failing tests missed 28cdcbe / 5967dab{f' / {LABEL}' if later else ''} |",
          "|---|---|---|---|---|" + ("---|" if later else "")]
    for i in PART2:
        r = rows.get(i)
        if not r:
            L.append(f"| {i} | not in the B1b rows | | | |" + (" |" if later else ""))
            continue
        U, plain = RS._universe(_b1b_dir(r))
        truth = (r.get("R") or {}).get("failing", [])
        cs = [_cell(_b1b_rec(t, i).get("R"), U, truth, plain, []) for t in (["g28", "g5967"] + ([TAG] if later else []))]
        sel = ["not run" if c is None else ("error" if "error" in c else c["selected"]) for c in cs]
        last = cs[-1]
        ch = (f"{_pct(last['selected'] - cs[0]['selected'], len(U)):+}" if all(c and "error" not in c for c in (cs[0], last))
              else "")
        mi = " / ".join("" if not c or "error" in c else str(len(c["missed"])) for c in cs)
        L.append(f"| {i} | " + " | ".join(str(s) for s in sel) + f" | {ch} | {mi} |")
    L.append("")


def _part3(L):
    ds = _deltas()
    L += [f"## Part 3: precision cost, {LABEL} against 28cdcbe", ""]
    if not ds:
        L += ["Not run yet.", ""]
        return
    lost = [d for d in ds if d.get("lost")]
    lost232 = [d for d in ds if d.get("lost232")]
    n232 = sum(1 for d in ds if "error" not in d and d.get("lost232") is not None)
    L += [f"**Failing tests lost against 28cdcbe: {sum(len(d['lost']) for d in lost)}**" + (" (blocker)" if lost else "") + ".",
          f"**Failing tests lost against v2.3.2 (the rows' own v2.3.2 column, {n232} items): "
          f"{sum(len(d['lost232']) for d in lost232)}**" + (" (blocker)" if lost232 else "") + ".", ""]
    for d in lost:
        L.append(f"- BLOCKER vs 28cdcbe {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: " + ", ".join(f"`{t}`" for t in d["lost"]))
    for d in lost232:
        L.append(f"- BLOCKER vs v2.3.2 {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: " + ", ".join(f"`{t}`" for t in d["lost232"][:5]))
    L += ["", "| Set | Project | Items | Identical | Differ | Errors | Median change, % tests | Max | Median change, % time | Max |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    by = {}
    for d in ds:
        by.setdefault((d["kind"], d["proj"]), []).append(d)
    for (kind, proj), Ls in sorted(by.items()):
        ok = [d for d in Ls if "error" not in d]
        diff = [d for d in ok if not d["same"]]
        dt = [d["dtests"] for d in ok] or [0]
        dm = [d["dtime"] for d in ok] or [0]
        L.append(f"| {kind} | {proj} | {len(Ls)} | {len(ok) - len(diff)} | {len(diff)} | {len(Ls) - len(ok)} | "
                 f"{statistics.median(dt):+} | {max(dt):+} | {statistics.median(dm):+} | {max(dm):+} |")
    cn = [d["cn_added"] for d in ds if "error" not in d and d.get("cn_added") is not None]
    cnz = [x for x in cn if x]
    L += ["", f"### clsnames alone ({OFF['clsnames']} against {TAG}, every item)", "",
          (f"{len(cn)} items compared; clsnames changes {len(cnz)}; added tests where it changes something: median "
           f"{statistics.median(cnz)}, maximum {max(cnz)}." if cnz else
           (f"{len(cn)} items compared; clsnames changes none." if cn else "Not run yet.")), ""]
    L += ["### The three largest increases per project", "",
          "Each with the selection when one switch is off (the switch whose removal undoes the increase causes it).", ""]
    for (kind, proj), Ls in sorted(by.items()):
        diff = sorted((d for d in Ls if "error" not in d and not d["same"]), key=lambda x: -x["dtests"])[:3]
        if not diff:
            continue
        L.append(f"**{kind} {proj}**")
        for d in diff:
            rule = _rule(kind, proj, d)
            why = []
            if d["links"]:
                why.append("test-side imports: " + "; ".join(
                    f"`{f}` via " + ", ".join(f"`{g}` ({', '.join(n[:3])})" for g, n in v[:2]) for f, v in list(d["links"].items())[:3]))
            if d["new_keys"]:
                why.append(f"values only at {LABEL}: " + ", ".join(f"`{k}`" for k in d["new_keys"][:5]))
            L.append(f"- {d['id'][:12]} {d['sc']}: {d['sel28']} -> {d['selT']} ({d['dtests']:+}% tests, {d['dtime']:+}% time)"
                     f"{'; ' + rule if rule else ''}; " + ("; ".join(why) or "gained files: " + ", ".join(f"`{f}`" for f in d["gained_files"][:4])))
        L.append("")


def _rule(kind, proj, d):
    """The selection with each switch off alone (attribution runs), and which switch(es) undo the increase."""
    out, cause = [], []
    for name, tag in OFF.items():
        rec = _rec(kind, proj, d["id"], d["sc"], tag)
        if rec and "error" not in rec and rec.get("sel") is not None:
            n = len(rec["sel"])
            out.append(f"{name} off: {n}")
            if n < d["selT_raw"]:
                cause.append(name)
    if not out:
        return ""
    return ", ".join(out) + (f" (caused by {', '.join(cause)})" if cause else "")


def _part4(L, title=None, full=False):
    L += [title or f"## Part 4: no-change check at {LABEL}", "",
          "One pair per B1 project, at its parent. (a) A comment appended to one package module the snapshot imports: "
          "import-time values reported (must be 0). (b) Two imports of the same code: computed docstrings that differ.", "",
          "| Project | Pair | Edited module | (a) values reported | (b) values compared | (b) differ | Computed docstrings that differ |",
          "|---|---|---|---|---|---|---|"]
    reported = {}
    for name in _b1_projects():
        b1.use(name)
        res = PL.jload(os.path.join(PL.WORK, "gaps", f"nochange-{TAG}.json"))
        if not res:
            L.append(f"| {name} | not run yet | | | | | |")
            continue
        if res.get("error"):
            L.append(f"| {name} | | | error: {res['error']} | | | |")
            continue
        a, b = res.get("a", {}), res.get("b", {})
        if a.get("values"):
            reported[name] = a.get("keys", [])
        L.append(f"| {name} | {res['pair'][:10]} | `{a.get('edited')}` | {a.get('values')}"
                 f"{' (' + ', '.join('`' + k + '`' for k in a.get('keys', [])[:4]) + ')' if a.get('values') else ''} | "
                 f"{b.get('values', b.get('error', ''))} | {b.get('differ', '')} | "
                 f"{', '.join('`' + k + '`' for k in b.get('docstrings_differ', [])[:6]) or 'none'} |")
    L.append("")
    if full and not any(x.endswith("| not run yet | | | | | |") for x in L[-len(_b1_projects()) - 1:]):
        L += [f"Values reported in (a): {sum(len(v) for v in reported.values())}" + (" (must be 0)." if reported else "."), ""]
        for name, keys in reported.items():
            L.append(f"- {name}: " + ", ".join(f"`{k}`" for k in keys))
        if reported:
            L.append("")


def _part5(L):
    name, pid = PART5
    L += ["## Part 5: pylint b0c50ba7bc, scenario F, with the whole-file expansion", ""]
    b1.use(name)
    row = next((r for r in b1.rows(name).values() if r["id"].startswith(pid)), None)
    if not row:
        L += ["Row not found.", ""]
        return
    d = os.path.join(PL.WORK, "b1", row["id"][:12])
    U, plain = RS._universe(d)
    truth = row["F"].get("failing", [])
    L += ["| Tool | Whole-file entries | Added by the expansion | Selected | Failing tests selected |", "|---|---|---|---|---|"]
    for tag, label in (("g232", "v2.3.2"), (TAG, LABEL)):
        rec = (PL.jload(os.path.join(PL.WORK, "rescore", tag, f"{row['id'][:12]}.json")) or {}).get("F")
        c = _cell(rec, U, truth, plain, (rec or {}).get("edited_test_files", []))
        if not c or "error" in c:
            L.append(f"| {label} | {'error' if c else 'not run yet'} | | | |")
            continue
        L.append(f"| {label} | {', '.join('`' + f + '`' for f in c['files']) or 'none'} | {c['expanded']} | {c['selected']} | "
                 f"{len(truth) - len(c['missed'])} of {len(truth)} |")
    L.append("")


# --------------------------------------------------------------------------------------------- part 6

_SRC = {}


def _module_src(tree, commit, mod):
    """(path, source) of module MOD in TREE at COMMIT (else HEAD), by git show; (None, None) when not found."""
    base = mod.replace(".", "/")
    for p in (f"{base}.py", f"{base}/__init__.py", f"src/{base}.py", f"src/{base}/__init__.py"):
        for c in ([commit] if commit else []) + ["HEAD"]:
            k = (tree, c, p)
            if k not in _SRC:
                r = subprocess.run(["git", "-C", tree, "show", f"{c}:{p}"], capture_output=True, text=True)
                _SRC[k] = r.stdout if r.returncode == 0 else None
            if _SRC[k] is not None:
                return p, _SRC[k]
    return None, None


def _doc_kind(tree, commit, key):
    """What a changed value is: 'value' (not a docstring), 'dataclass' (the docstring of a class the module defines
    with a dataclass decorator: its signature text), 'docstring' (another computed docstring), or 'docstring, not
    located' (the module source or the class could not be read)."""
    if not key.endswith(".__doc__"):
        return "value"
    mod, _, q = key.partition(":")
    path = q[: -len(".__doc__")].split(".")
    if not (tree and os.path.isdir(tree)):
        return "docstring, not located"
    # the first name is defined in MOD or imported into it (a package re-export): follow up to 3 imports
    for _ in range(4):
        mpath, src = _module_src(tree, commit, mod)
        try:
            t = ast.parse(src) if src else None
        except (SyntaxError, ValueError):
            t = None
        if t is None:
            return "docstring, not located"
        top, nxt, stars = {}, None, []
        for n in t.body:
            if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                top[n.name] = n
            elif isinstance(n, ast.Assign):
                for tg in n.targets:
                    if isinstance(tg, ast.Name):
                        top.setdefault(tg.id, n)
            elif isinstance(n, ast.ImportFrom):
                if n.level:   # relative: from the package (MOD itself when it is a package's __init__)
                    pkg = mod.split(".")
                    pkg = pkg[: len(pkg) - n.level + (1 if mpath.endswith("/__init__.py") else 0)]
                    base = ".".join(pkg + ([n.module] if n.module else []))
                else:
                    base = n.module or ""
                for a in n.names:
                    if a.name == "*":
                        stars.append(base)
                    elif (a.asname or a.name) == path[0]:
                        nxt = (base, a.name)
        node = top.get(path[0])
        if node is None and nxt:
            mod, path = nxt[0], [nxt[1]] + path[1:]
            continue
        if node is None:
            for s in stars[:12]:   # a star import (seaborn/__init__.py: from .relational import *)
                k = _doc_kind(tree, commit, f"{s}:{'.'.join(path)}.__doc__")
                if k != "docstring, not located":
                    return k
            return "docstring, not located"
        if isinstance(node, ast.ClassDef) and len(path) == 1:
            for d in node.decorator_list:
                f = d.func if isinstance(d, ast.Call) else d
                if (f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")) == "dataclass":
                    return "dataclass"
        return "docstring"
    return "docstring, not located"


def _tree6(kind, proj, r):
    if kind == "b1b":
        return os.path.join(PL.BASE_WORK, f"b1b-{proj}", "trees", f"rs-{TAG}"), r.get("base_commit")
    b1.use(proj)
    return os.path.join(PL.WORK, "trees", f"rs-{TAG}"), r.get("parent")


def _deltas6():
    out = []
    for kind, proj, r, sc, fa, fb, d in RS.items(PREV, TAG, _b1_projects()):
        A, Bv = fa[sc], fb[sc]
        x = {"kind": kind, "proj": proj, "id": r["id"], "sc": sc}
        if "error" in A or "error" in Bv:
            out.append({**x, "error": (A.get("error") or Bv.get("error"))[:160]})
            continue
        U, plain = RS._universe(d)
        truth = r[sc].get("failing", [])
        ed = A.get("edited_test_files", [])
        sa, seta = _score(A, U, plain, truth, ed)
        sb, setb = _score(Bv, U, plain, truth, ed)
        t = (r[sc].get("tools") or {})
        g232 = t.get("proviso-v2.3.2") or t.get("proviso") or {}
        lost232 = None
        if g232 and "error" not in g232 and not g232.get("did_not_run"):
            lost232 = sorted((set(truth) & set(U)) - set(g232.get("missed", [])) - setb)
        ka, kb = set(A.get("keys") or []), set(Bv.get("keys") or [])
        x.update(n=len(U), same=seta == setb, selP=sa["selected"], selT=sb["selected"],
                 dtests=_pct(sb["selected"] - sa["selected"], len(U)),
                 lost=sorted(set(truth) & set(U) & seta - setb), lost232=lost232,
                 gone=sorted(ka - kb), new=sorted(kb - ka),
                 cf=(A.get("changed_functions"), Bv.get("changed_functions")))
        if not x["same"]:
            tree, commit = _tree6(kind, proj, r)
            x["kinds"] = {k: _doc_kind(tree, commit, k) for k in x["gone"] + x["new"]}
        out.append(x)
    return out


def _why6(d):
    """The reason an item differs, and whether the fingerprint change explains it: every value that went is a computed
    docstring (a dataclass signature docstring, now excluded, or another computed docstring: only its address was
    stripped, so only an address can have made it differ) and no value came."""
    k = d.get("kinds", {})
    parts = []
    if d["gone"]:
        parts.append(f"values only at {PREV_LABEL}: " + ", ".join(f"`{v}` ({k.get(v)})" for v in d["gone"][:8])
                     + (f" and {len(d['gone']) - 8} more" if len(d["gone"]) > 8 else ""))
    if d["new"]:
        parts.append(f"values only at {LABEL}: " + ", ".join(f"`{v}` ({k.get(v)})" for v in d["new"][:8])
                     + (f" and {len(d['new']) - 8} more" if len(d["new"]) > 8 else ""))
    cf = d.get("cf") or (None, None)
    if cf[0] != cf[1]:
        parts.append(f"changed functions {cf[0]} -> {cf[1]}")
    if not parts:
        return False, "same import-time values; the selection differs for another reason (not explained by the change)"
    ok = (bool(d["gone"]) and not d["new"] and cf[0] == cf[1]
          and all(k.get(v) in ("dataclass", "docstring") for v in d["gone"]))
    return ok, "; ".join(parts)


def _item_lines6(L, ds):
    for d in sorted(ds, key=lambda x: (x["kind"], x["proj"], -abs(x["dtests"]))):
        ok, why = _why6(d)
        L.append(f"- {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: {d['selP']} -> {d['selT']} ({d['dtests']:+}% tests); "
                 f"{'explained' if ok else 'NOT explained'}: {why}")


def _part6(L):
    L += [f"## Part 6: {LABEL} against {PREV_LABEL}", "",
          f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/gaps_eval.py write6` (tag `{TAG}` "
          f"against `{PREV}`). {NOTE + ' ' if NOTE else ''}Same scoring as above (selection only, saved maps, "
          "`PROVISO_OFF=mprecord`, whole-file entries expanded); its own tree and base snapshot cache.", ""]
    ds = _deltas6()
    ok = [d for d in ds if "error" not in d]
    lost = [d for d in ok if d["lost"]]
    lost232 = [d for d in ok if d.get("lost232")]
    n232 = sum(1 for d in ok if d.get("lost232") is not None)
    L += [f"**Failing tests lost against {PREV_LABEL}: {sum(len(d['lost']) for d in lost)}**" + (" (blocker)" if lost else "") + ".",
          f"**Failing tests lost against v2.3.2 (the rows' own v2.3.2 column, {n232} items): "
          f"{sum(len(d['lost232']) for d in lost232)}**" + (" (blocker)" if lost232 else "") + ".", ""]
    for d in lost:
        L.append(f"- BLOCKER vs {PREV_LABEL} {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: " + ", ".join(f"`{t}`" for t in d["lost"]))
    for d in lost232:
        L.append(f"- BLOCKER vs v2.3.2 {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: " + ", ".join(f"`{t}`" for t in d["lost232"][:5]))
    if lost or lost232:
        L.append("")
    _part4(L, f"### 6.1 No-change check at {LABEL}", full=True)

    pv = [d for d in ds if d["kind"] == "b1" and d["proj"] == "pvlib"]
    pvok = [d for d in pv if "error" not in d]
    diff = [d for d in pvok if not d["same"]]
    L += [f"### 6.2 pvlib, every item, against {PREV_LABEL}", ""]
    if not pv:
        L += ["Not run yet.", ""]
    else:
        L += [f"{len(pv)} items: {len(pvok) - len(diff)} identical, {sum(1 for d in diff if d['selT'] < d['selP'])} smaller, "
              f"{sum(1 for d in diff if d['selT'] > d['selP'])} larger, "
              f"{sum(1 for d in diff if d['selT'] == d['selP'])} the same size with other tests, {len(pv) - len(pvok)} errors.", ""]
        _item_lines6(L, diff)
        for d in pv:
            if "error" in d:
                L.append(f"- {d['id'][:12]} {d['sc']}: error: {d['error']}")
        L.append("")

    L += [f"### 6.3 The five xarray instances of parts 1 and 2", "",
          f"| Instance | {PREV_LABEL} selected | {LABEL} selected | Check | Failing tests missed {PREV_LABEL} / {LABEL} |",
          "|---|---|---|---|---|"]
    rows = _b1b_rows()
    for i in list(PART1) + PART2:
        r = rows.get(i)
        if not r:
            L.append(f"| {i} | not in the B1b rows | | | |")
            continue
        U, plain = RS._universe(_b1b_dir(r))
        truth = (r.get("R") or {}).get("failing", [])
        cs = [_cell(_b1b_rec(t, i).get("R"), U, truth, plain, []) for t in (PREV, TAG)]
        sel = ["not run" if c is None else ("error" if "error" in c else f"{c['selected']} ({_pct(c['selected'], len(U))}%)")
               for c in cs]
        c = cs[1]
        chk = ""
        if c and "error" not in c and i in PART1:
            want = PART1[i]
            target = [want] if "::" in want else sorted(n for n in U if n.split("::", 1)[0] == want)
            hit = len(set(target) & c["set"])
            need = "test_docs selected" if "::" in want else f"{len(target)} of {len(target)}"
            chk = (f"`{want.split('::')[-1]}` {'selected' if hit else 'NOT selected'}" if "::" in want
                   else f"{hit} of {len(target)} target tests") + (" (ok)" if hit == len(target) else f" (FAILED: want {need})")
        mi = " / ".join("" if not x or "error" in x else str(len(x["missed"])) for x in cs)
        L.append(f"| {i} | {sel[0]} | {sel[1]} | {chk} | {mi} |")
    L.append("")

    rest = [d for d in ds if not (d["kind"] == "b1" and d["proj"] == "pvlib")]
    L += [f"### 6.4 Every other project, against {PREV_LABEL}", "",
          "An item may differ only where a computed docstring with an address or a dataclass signature docstring was "
          "involved: every value only at the earlier commit is a computed docstring and no value is new. A dataclass "
          "is read from the module source (a class with a `dataclass` decorator); for another computed docstring the "
          "address is inferred, since stripping addresses is the only change to its fingerprint.", "",
          "| Set | Project | Items | Identical | Smaller | Larger | Same size, other tests | Errors | Explained | Not explained |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    by = {}
    for d in rest:
        by.setdefault((d["kind"], d["proj"]), []).append(d)
    bad = []
    for (kind, proj), Ls in sorted(by.items()):
        o = [d for d in Ls if "error" not in d]
        df = [d for d in o if not d["same"]]
        ex = [d for d in df if _why6(d)[0]]
        bad += [d for d in df if not _why6(d)[0]]
        L.append(f"| {kind} | {proj} | {len(Ls)} | {len(o) - len(df)} | {sum(1 for d in df if d['selT'] < d['selP'])} | "
                 f"{sum(1 for d in df if d['selT'] > d['selP'])} | {sum(1 for d in df if d['selT'] == d['selP'])} | "
                 f"{len(Ls) - len(o)} | {len(ex)} | {len(df) - len(ex)} |")
    L.append("")
    dif = [d for d in rest if "error" not in d and not d["same"]]
    if dif:
        L += ["Items that differ:", ""]
        _item_lines6(L, dif)
        L.append("")
    errs = [d for d in rest if "error" in d]
    for d in errs:
        L.append(f"- error: {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: {d['error']}")
    if errs:
        L.append("")
    print(f"part6: lost vs {PREV}: {sum(len(d['lost']) for d in lost)}; vs v2.3.2: {sum(len(d['lost232']) for d in lost232)}; "
          f"pvlib differ {len(diff)}; others differ {len(dif)}, not explained {len(bad)}", flush=True)


def _tail6():
    try:
        old = open(OUT).read()
    except OSError:
        return ""
    i = old.find("\n## Part 6")
    return "" if i < 0 else old[i + 1:]


def write6():
    L = []
    _part6(L)
    try:
        old = open(OUT).read()
    except OSError:
        old = ""
    i = old.find("\n## Part 6")
    head = old if i < 0 else old[:i]
    open(OUT, "w").write((head.rstrip("\n") + "\n\n" if head.strip() else "") + "\n".join(L).rstrip("\n") + "\n")
    print("\n".join(L[:60]))


def write(parts=None):
    tail = _tail6()
    parts = set(parts or ["1", "2", "3", "4", "5"])
    L = [f"# gaps_eval: v2.5-dev {LABEL} (the B1b gaps) against 28cdcbe", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/gaps_eval.py write` (tag `{TAG}`). "
         "Selection only, from the saved maps, `PROVISO_OFF=mprecord` throughout (the maps are v2.3.x). Each tag has its "
         "own tree and base snapshot cache. A whole-file entry in a selection is expanded to that file's universe tests "
         "before scoring.", ""]
    if parts & {"1", "2"}:
        _part1_2(L)
    if "3" in parts:
        _part3(L)
    if "4" in parts:
        _part4(L)
    if "5" in parts:
        _part5(L)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(L) + "\n" + ("\n" + tail if tail else ""))   # a Part 6 already there is kept
    print("\n".join(L[:40]))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "select":
        select(a[1], a[2], a[3:])
    elif a[0] == "top3":
        top3(a[1:] or None)
    elif a[0] == "nochange":
        nochange(a[1], a[2])
    elif a[0] == "write":
        write(a[1:] or None)
    elif a[0] == "write6":
        write6()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
