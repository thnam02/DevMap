"""gaps_eval.py: v2.5-dev 5967dab (two B1b gaps closed; switches PROVISO_OFF=testimports and PROVISO_OFF=dyndoc)
against 28cdcbe, selection only, from the saved maps (always with PROVISO_OFF=mprecord: the maps are v2.3.x).

Run each command from the checkout whose src is under test (pipeline.py puts that checkout's src first), with the
project's interpreter, as the other rescore lanes do. Every tag has its own tree (trees/rs-<tag>), so its base
snapshot cache is apart from the other tags' (5967dab's BASE_FORMAT .b5 takes the base snapshot again anyway).

Scoring expands a whole-file entry in the tool's selection (a test file it runs whole, e.g. one whose collection reads
a changed data file) to that file's universe tests before the cut to the universe.

  gaps_eval.py select TAG b1 PROJECT [ID ...]   B1 ok pairs (S, F)  -> <PROVISO_WORK>/<project>/rescore/TAG/<id12>.json
  gaps_eval.py select TAG b1b [ID ...]          B1b instances (R)   -> <PROVISO_WORK>/swe/rescore/TAG/<id>.json
  gaps_eval.py top3 [PROJECT ...]               ids of the three largest increases per project (g5967 over g28)
  gaps_eval.py nochange TAG PROJECT             part 4 on one pair of PROJECT -> <PROVISO_WORK>/<project>/gaps/nochange-TAG.json
  gaps_eval.py write [PART ...]                 results/v25/gaps_eval.md from what is there (parts 1-5)

Tags: g28 (28cdcbe), g5967 (5967dab), g5967-offti (testimports off), g5967-offdd (dyndoc off), g232 (v2.3.2, part 5).
"""
from __future__ import annotations

import ast
import glob
import json
import os
import re
import statistics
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
    """(kind, project, id, scenario, rec28, rec5967, universe, plain, truth, edited) for every item both tags scored."""
    for kind, proj, r, sc, fa, fb, d in RS.items("g28", "g5967", _b1_projects()):
        A, Bv = fa[sc], fb[sc]
        if "error" in A or "error" in Bv:
            yield kind, proj, r["id"], sc, A, Bv, None, None, None, None
            continue
        universe, plain = RS._universe(d)
        yield kind, proj, r["id"], sc, A, Bv, universe, plain, r[sc].get("failing", []), A.get("edited_test_files", [])


def _deltas():
    out = []
    for kind, proj, i, sc, A, Bv, U, plain, truth, ed in _items():
        if U is None:
            out.append({"kind": kind, "proj": proj, "id": i, "sc": sc, "error": (A.get("error") or Bv.get("error"))})
            continue
        sa, seta = _score(A, U, plain, truth, ed)
        sb, setb = _score(Bv, U, plain, truth, ed)
        lost = sorted(set(truth) & set(U) & seta - setb)
        missed = {"g28": sorted(set(truth) & set(U) - seta), "g5967": sorted(set(truth) & set(U) - setb)}
        out.append({"kind": kind, "proj": proj, "id": i, "sc": sc, "n": len(U), "same": seta == setb,
                    "sel28": sa["selected"], "sel5967": sb["selected"],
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
            print(kind, proj, d["id"])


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


def _part1_2(L):
    rows = _b1b_rows()
    tags = [("g28", "28cdcbe"), ("g5967", "5967dab, both switches on"), ("g5967-offti", "5967dab, testimports off"),
            ("g5967-offdd", "5967dab, dyndoc off")]
    L += ["## Part 1: the two misses", ""]
    for i, want in PART1.items():
        r = rows.get(i)
        if not r:
            L += [f"### {i}", "", "Not in the B1b rows.", ""]
            continue
        U, plain = RS._universe(_b1b_dir(r))
        truth = (r.get("R") or {}).get("failing", [])
        cells = {t: _cell(_b1b_rec(t, i)["R"] if "R" in _b1b_rec(t, i) else _b1b_rec(t, i), U, truth, plain, [])
                 for t, _ in tags}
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
                L.append(f"| {label} | {c['selected']} ({_pct(c['selected'], len(U))}%) | {c['n_raw']} | {hit} of {len(target)} | "
                         f"{', '.join('`' + m + '`' for m in c['missed']) or 'none'} |")
        c5, c28, cdd = cells["g5967"], cells["g28"], cells["g5967-offdd"]
        if c5 and "error" not in c5:
            if i.endswith("4758"):
                tf = want
                links = c5["links"].get(tf)
                L += ["", "Link (5967dab): the test-side files `" + tf + "` imports that name a changed value the file itself "
                      "does not name:", ""]
                L += [f"- `{g}`: {', '.join('`' + n + '`' for n in names)}" for g, names in (links or [])] or \
                     ["- none recorded (the file is not selected, or its own names already link it)"]
            else:
                new = sorted(set(c5["keys"]) - set((cdd or {}).get("keys") or []) - set((c28 or {}).get("keys") or []))
                L += ["", f"Changed import-time values with dyndoc on and not without it ({len(new)}):", ""]
                L += [", ".join(f"`{k}`" for k in new[:40]) or "none", ""]
                L += [f"All changed values at 5967dab: {len(c5['keys'])}."]
        L.append("")
    L += ["## Part 2: the other pattern B instances", "",
          "| Instance | 28cdcbe selected | 5967dab selected | Change (% tests) | Failing tests missed 28cdcbe / 5967dab |",
          "|---|---|---|---|---|"]
    for i in PART2:
        r = rows.get(i)
        if not r:
            L.append(f"| {i} | not in the B1b rows | | | |")
            continue
        U, plain = RS._universe(_b1b_dir(r))
        truth = (r.get("R") or {}).get("failing", [])
        a = _cell(_b1b_rec("g28", i).get("R"), U, truth, plain, [])
        b = _cell(_b1b_rec("g5967", i).get("R"), U, truth, plain, [])
        if not a or not b or "error" in a or "error" in b:
            L.append(f"| {i} | {'error' if a and 'error' in a else (a or {}).get('selected', 'not run')} | "
                     f"{'error' if b and 'error' in b else (b or {}).get('selected', 'not run')} | | |")
            continue
        L.append(f"| {i} | {a['selected']} | {b['selected']} | {_pct(b['selected'] - a['selected'], len(U)):+} | "
                 f"{len(a['missed'])} / {len(b['missed'])} |")
    L.append("")


def _part3(L):
    ds = _deltas()
    L += ["## Part 3: precision cost, 5967dab against 28cdcbe", ""]
    if not ds:
        L += ["Not run yet.", ""]
        return
    lost = [d for d in ds if d.get("lost")]
    L += [f"**Failing tests lost: {sum(len(d['lost']) for d in lost)}**" + (" (blocker)" if lost else "") + ".", ""]
    for d in lost:
        L.append(f"- BLOCKER {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: " + ", ".join(f"`{t}`" for t in d["lost"]))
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
    L += ["", "### The three largest increases per project", ""]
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
                why.append("values only at 5967dab (computed docstrings): " + ", ".join(f"`{k}`" for k in d["new_keys"][:5]))
            L.append(f"- {d['id'][:12]} {d['sc']}: {d['sel28']} -> {d['sel5967']} ({d['dtests']:+}% tests, {d['dtime']:+}% time)"
                     f"{'; ' + rule if rule else ''}; " + ("; ".join(why) or "gained files: " + ", ".join(f"`{f}`" for f in d["gained_files"][:4])))
        L.append("")


def _rule(kind, proj, d):
    """Which switch removes the increase, from the attribution runs (g5967-offti, g5967-offdd) if they exist."""
    out = []
    for tag, name in (("g5967-offti", "testimports"), ("g5967-offdd", "dyndoc")):
        if kind == "b1b":
            rec = _b1b_rec(tag, d["id"]).get("R")
        else:
            b1.use(proj)
            rec = (PL.jload(os.path.join(PL.WORK, "rescore", tag, f"{d['id'][:12]}.json")) or {}).get(d["sc"])
        if rec and "error" not in rec and rec.get("sel") is not None:
            out.append(f"without {name}: {len(rec['sel'])}")
    return ", ".join(out)


def _part4(L):
    L += ["## Part 4: no-change check at 5967dab", "",
          "One pair per B1 project, at its parent. (a) A comment appended to one package module the snapshot imports: "
          "import-time values reported (must be 0). (b) Two imports of the same code: computed docstrings that differ.", "",
          "| Project | Pair | Edited module | (a) values reported | (b) values compared | (b) differ | Computed docstrings that differ |",
          "|---|---|---|---|---|---|---|"]
    n = 0
    for name in _b1_projects():
        b1.use(name)
        res = PL.jload(os.path.join(PL.WORK, "gaps", "nochange-g5967.json"))
        if not res:
            L.append(f"| {name} | not run yet | | | | | |")
            continue
        n += 1
        if res.get("error"):
            L.append(f"| {name} | | | error: {res['error']} | | | |")
            continue
        a, b = res.get("a", {}), res.get("b", {})
        L.append(f"| {name} | {res['pair'][:10]} | `{a.get('edited')}` | {a.get('values')}"
                 f"{' (' + ', '.join('`' + k + '`' for k in a.get('keys', [])[:4]) + ')' if a.get('values') else ''} | "
                 f"{b.get('values', b.get('error', ''))} | {b.get('differ', '')} | "
                 f"{', '.join('`' + k + '`' for k in b.get('docstrings_differ', [])[:6]) or 'none'} |")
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
    for tag, label in (("g232", "v2.3.2"), ("g5967", "5967dab")):
        rec = (PL.jload(os.path.join(PL.WORK, "rescore", tag, f"{row['id'][:12]}.json")) or {}).get("F")
        c = _cell(rec, U, truth, plain, (rec or {}).get("edited_test_files", []))
        if not c or "error" in c:
            L.append(f"| {label} | {'error' if c else 'not run yet'} | | | |")
            continue
        L.append(f"| {label} | {', '.join('`' + f + '`' for f in c['files']) or 'none'} | {c['expanded']} | {c['selected']} | "
                 f"{len(truth) - len(c['missed'])} of {len(truth)} |")
    L.append("")


def write(parts=None):
    parts = set(parts or ["1", "2", "3", "4", "5"])
    L = ["# gaps_eval: v2.5-dev 5967dab (the two B1b gaps closed) against 28cdcbe", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/gaps_eval.py write`. Selection only, from "
         "the saved maps, `PROVISO_OFF=mprecord` throughout (the maps are v2.3.x). Each tag has its own tree and base "
         "snapshot cache. A whole-file entry in a selection is expanded to that file's universe tests before scoring.", ""]
    if parts & {"1", "2"}:
        _part1_2(L)
    if "3" in parts:
        _part3(L)
    if "4" in parts:
        _part4(L)
    if "5" in parts:
        _part5(L)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(L) + "\n")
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
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
