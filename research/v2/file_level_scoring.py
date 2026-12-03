"""file_level_scoring.py (user, 2026-12-03): read-only. How a failing test FILE (a file that fails to import or collect
in the changed state, a failing entry without "::") is scored, per tool, in B1, B1b and the ValueRTS-only redo:
per entry, how many of the file's tests each tool's scored set holds (from the stored selections), the scoring rule
(rts.missed: caught if any of them is selected) and a strict rule (caught only if every universe test of the file is
selected); and the MISS_CAUSES.md entries whose ValueRTS line read "it selected 0 of the N missed tests".

  file_level_scoring.py   -> results/b1/FILE_LEVEL_SCORING.md, <PROVISO_WORK>/flcheck/fl.json and fl_mc25.json"""
from __future__ import annotations

import collections
import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
TOOLS = ["proviso", "traditional", "testmon", "namerts", "ekstap", "tdad"]
LABEL = {"proviso": "ValueRTS", "traditional": "traditional", "testmon": "testmon", "namerts": "NameRTS",
         "ekstap": "EkstaP", "tdad": "TDAD"}
GROUPS = ("B1", "B1 redo", "B1b", "B1b redo")


def jl(p, d=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return d


def rows(pattern):
    out = []
    for f in sorted(glob.glob(pattern)):
        for line in open(f):
            if line.strip():
                out.append((f, json.loads(line)))
    return out


def pair_dir(group, proj, rid):
    if group in ("B1", "B1 redo"):
        return os.path.join(W, proj, "b1", rid[:12])
    return os.path.join(W, f"b1b-{proj}", "b1b", rid)


def sel_file(group, d, src, sc, row):
    ref = ((row.get(sc) or {}).get("selections") or {}).get("file")
    if ref and os.path.exists(os.path.join(W, ref)):
        return os.path.join(W, ref)
    if "redo" in group:
        tag = src.split("/valuerts-")[1].split("/")[0]
        p = os.path.join(d, f"valuerts-{tag}", f"{sc}_selections.json")
        return p if os.path.exists(p) else None
    p = os.path.join(d, f"{sc}_selections.json")
    return p if os.path.exists(p) else None


def count(tool, raw, U_f, f, missing_f):
    """How many of the file's universe tests the tool's scored set holds (b1.selections' rules)."""
    if tool not in raw:
        return None
    v = raw[tool]
    if v is None:
        return len(U_f)
    if tool in ("namerts", "ekstap"):
        return len(U_f) if f in set(v) else 0
    if tool == "tdad":   # tdad_select.expand: a node id counts when its base (base_of) was selected
        import tdad_select as T
        bases = set(v)
        return sum(1 for t in U_f if T.base_of(t) in bases)
    s = set(v)
    n = {t for t in U_f if t in s}
    if tool == "testmon" and f in {a.split("::", 1)[0] for a in raw.get("testmon_always_added") or []}:
        n = set(U_f)
    if tool in ("proviso", "traditional"):
        n |= missing_f
    return len(n)


def entries():
    srcs = [("B1", p) for p in glob.glob(f"{RES}/b1/*/rows.w*.jsonl")] + \
           [("B1 redo", p) for p in glob.glob(f"{RES}/b1/*/valuerts-*/rows.jsonl")] + \
           [("B1b", p) for p in glob.glob(f"{RES}/b1b/rows.w*.jsonl")] + \
           [("B1b redo", p) for p in glob.glob(f"{RES}/b1b/valuerts-*/rows.jsonl")]
    redo_sel = {p.split("/")[-3]: p for p in glob.glob(f"{W}/b1b-*/b1b/*/valuerts-v2.5.1/R_selections.json")}
    out = []
    for g, path in sorted(srcs):
        proj_b1 = path.split("/results/b1/")[1].split("/")[0] if "/results/b1/" in path else None
        for _, r in rows(path):
            if r.get("status") not in (None, "ok"):
                continue
            for sc in ("S", "F", "R"):
                s = r.get(sc) or {}
                fl = [t for t in (s.get("failing") or []) if "::" not in t]
                if not fl:
                    continue
                proj = proj_b1 or r.get("repo")
                d = pair_dir(g, proj, r["id"])
                base = jl(os.path.join(d, "base_outcomes.json"), {}) or {}
                sf = sel_file(g, d, path, sc, r)
                raw = jl(sf, {}) if sf else {}
                note = "stored selections" if sf else "no stored selections"
                if not sf and g == "B1b" and r["id"] in redo_sel:
                    tm = jl(redo_sel[r["id"]], {}) or {}
                    if "testmon" in tm:
                        raw = {"testmon": tm["testmon"], "testmon_always_added": tm.get("testmon_always_added")}
                        note = "testmon from the redo's selection on the same stored testmondata"
                miss_ids = set(r.get("universe_map_missing_ids") or [])
                for f in fl:
                    P_f = sorted(t for t in base if t.startswith(f + "::"))
                    U_f = sorted(t for t in P_f if (base.get(t) or [False])[0])
                    tools = s.get("tools") or {}
                    rec = {"group": g, "src": os.path.relpath(path, RES), "project": proj, "id": r["id"], "sc": sc,
                           "format": r.get("format"), "entry": f, "parent_tests": len(P_f), "universe_tests": len(U_f),
                           "sel_source": note, "tools": {}}
                    for t in TOOLS:
                        tr = tools.get(t)
                        if not isinstance(tr, dict) or "missed" not in tr:
                            continue
                        missed_now = f in (tr.get("missed") or [])
                        n = count(t, raw, U_f, f, {x for x in U_f if x in miss_ids}) if raw else None
                        if n is None and t in ("namerts", "ekstap"):
                            n = 0 if missed_now else len(U_f)   # file tools: all of the file's universe tests or none
                        if n is None and missed_now:
                            n = 0   # missed under rts.missed: no selected universe test in the file
                        rec["tools"][t] = {"missed_scored": missed_now, "selected_in_file": n,
                                           "caught_strict": None if n is None else (n >= len(U_f) and len(U_f) > 0)}
                    out.append(rec)
    return out


def mc25(E):
    """MISS_CAUSES records whose ValueRTS line read 'it selected 0 of the N missed tests' (the check before
    2026-12-03: a missed entry counted only if ValueRTS's fresh selection held that exact id or file name)."""
    out = []
    for p in sorted(glob.glob(os.path.join(W, "*", "misscause", "*.json"))):
        r = jl(p)
        if not r or "missed" not in r or r.get("error"):
            continue
        vr = r.get("valuerts") or {}
        if "error" in vr or vr.get("full"):
            continue
        sel = set(vr.get("selected") or [])
        files = {s for s in sel if "::" not in s}
        if [n for n in r["missed"] if n in sel or n.split("::", 1)[0] in files]:
            continue
        if r["kind"] == "b1":
            rr = [x for _, x in rows(f"{RES}/b1/{r['project']}/rows.w*.jsonl") if x["id"] == r["id"]]
            sc = "S"
        else:
            rr = [x for _, x in rows(f"{RES}/b1b/rows.w*.jsonl") if x["id"] == r["id"]]
            sc = "R"
        d = pair_dir("B1" if r["kind"] == "b1" else "B1b", r["project"], r["id"])
        row = rr[-1] if rr else {}
        tools = (row.get(sc) or {}).get("tools") or {}
        base = jl(os.path.join(d, "base_outcomes.json"), {}) or {}
        ent = []
        for n in sorted(r["missed"]):
            f = n.split("::", 1)[0]
            P_f = [t for t in base if t.startswith(f + "::")]
            U_f = [t for t in P_f if (base.get(t) or [False])[0]]
            fe = next((e for e in E if e["id"] == r["id"] and e["entry"] == n and e["group"] in ("B1", "B1b")), None)
            fresh = [t for t in sel if t.split("::", 1)[0] == f]
            ent.append({"entry": n, "file_level": "::" not in n, "parent_tests": len(P_f), "universe_tests": len(U_f),
                        "valuerts_fresh_in_file": len(fresh), "valuerts_fresh_in_file_universe": len(set(fresh) & set(U_f)),
                        "valuerts_missed_in_row": n in ((tools.get("proviso") or {}).get("missed") or []),
                        "missed_by": r["missed"][n], "tools": (fe or {}).get("tools")})
        out.append({"kind": r["kind"], "project": r["project"], "id": r["id"], "row_format": r.get("row_format"),
                    "valuerts_version": vr.get("version"), "valuerts_selected_fresh": len(sel),
                    "row_valuerts_selected": (tools.get("proviso") or {}).get("selected"),
                    "row_valuerts_missed": (tools.get("proviso") or {}).get("missed"), "entries": ent})
    return out


RULE = '''## The scoring rule

Every tool in B1 (`b1.score`), B1b (`b1b.py`: `b1.score`) and the ValueRTS-only redo (`valuerts_only.py`:
`b1.score`, for the reproduction check and the new score) is scored by the same function, `rts.missed`
(`research/v2/rts.py`), on the tool's scored set:

```python
def missed(truth, selected):
    """Failing tests not selected; a test module that fails to load counts as selected if any of its tests is."""
    files = {n.split("::", 1)[0] for n in selected}
    return sorted(t for t in truth if t not in selected and not ("::" not in t and t in files))
```

A failing entry without "::" is a test file that failed to import or collect in the changed state (the plain run
reports the file, not its tests). **It counts as caught when the tool's scored set holds at least one test of that
file; it is missed when the set holds none.** The rule is the same function for every tool; what differs between tools
is how the scored set is built (`b1.selections`, `b1.score`, `b1.add_missing`):

| Tool | Scored set (all cut to the universe: the plain run's tests at the parent, those passing there) |
|---|---|
| ValueRTS, its traditional variant and ablations | the selected test ids within the universe (`PL.within`), plus the universe tests the map lacks (`add_missing`); the full universe when the tool selects the full suite |
| testmon | the tests pytest-testmon leaves after its deselection, within the universe, plus `testmon_always_added` (universe tests in test files without an extension, which testmon is run without) |
| NameRTS, EkstaP | every universe test in the test files the tool selects (they select files) |
| TDAD | every universe test whose base id (parameters dropped, `tdad_select.base_of`) TDAD selects |
| every tool, scenario F only | plus the universe tests of the test files the commit edits |

So a tool's selected tests outside the universe (tests already failing at the parent) never count: a tool that
selects only such tests of a failing file misses it (pydata__xarray-4758 below).
'''


def write():
    E = entries()
    M = mc25(E)
    os.makedirs(os.path.join(W, "flcheck"), exist_ok=True)
    json.dump(E, open(os.path.join(W, "flcheck", "fl.json"), "w"), indent=1)
    json.dump(M, open(os.path.join(W, "flcheck", "fl_mc25.json"), "w"), indent=1)
    L = ["# File-level failures: how they are scored, per tool", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/file_level_scoring.py` "
         "(read-only; no row is changed).", "", RULE]
    # counts
    c = collections.Counter()
    for e in E:
        for t, v in e["tools"].items():
            k = (e["group"], t)
            c[k + ("n",)] += 1
            c[k + ("now",)] += v["missed_scored"]
            c[k + ("strict",)] += v["missed_scored"] or v["caught_strict"] is False
            c[k + ("unknown",)] += (not v["missed_scored"]) and v["caught_strict"] is None
    L += ["## The file-level failures and the counts under a strict rule", "",
          f"Every failing entry without \"::\" in every ok row: {len(E)} ("
          + ", ".join(f"{g} {sum(1 for e in E if e['group'] == g)}" for g in GROUPS) + "). For each, the number of the "
          "file's universe tests each tool's scored set holds, recounted from the stored selections (`<pair>/<scenario>_"
          "selections.json`, the redo's `valuerts-<tag>/` ones). The B1 rows of v2.3 (pvlib, datasette) and the original "
          "B1b rows stored no selections: there NameRTS and EkstaP follow from the row (all of the file or none), a tool "
          "the row counts as missing it selected none, and testmon's count for B1b comes from the redo's testmon "
          "selection on the same stored testmondata; the rest is unknown.", "",
          "**Strict rule** (not used for any reported number): a file-level failure counts as caught only if the tool "
          "selected every universe test the file had at the parent.", "",
          "| Group | Tool | File-level failures | Missed, scoring rule | Missed, strict rule | Unknown under the strict rule |",
          "|---|---|---|---|---|---|"]
    for g in GROUPS:
        for t in TOOLS:
            if c[(g, t, "n")]:
                L.append(f"| {g} | {LABEL[t]} | {c[(g, t, 'n')]} | {c[(g, t, 'now')]} | {c[(g, t, 'strict')]} | "
                         f"{c[(g, t, 'unknown')]} |")
    L += ["", "Only TDAD's counts change under the strict rule where selections are stored (it selects some, not all, "
          "of a failing file's tests). testmon selected none of the file's tests in every one of these failures.", ""]
    # pylint v2.3
    py = [(m, x) for m in M if m["project"] == "pylint-dev__pylint" for x in m["entries"]
          if x["file_level"] and 0 < x["valuerts_fresh_in_file_universe"] < x["universe_tests"]]
    if py:
        L += ["### Two v2.3 pylint files: caught under the scoring rule, not under the strict rule", "",
              "The original B1b rows (ValueRTS v2.3) stored no selections; the only record of ValueRTS's selection there "
              "is MISS_CAUSES's re-selection with the same version on the same stored map:", "",
              "| Instance | File | Universe tests of the file | ValueRTS v2.3 selected of them |", "|---|---|---|---|"]
        L += [f"| {m['id']} | `{x['entry']}` | {x['universe_tests']} | {x['valuerts_fresh_in_file_universe']} |" for m, x in py]
        L.append("")
    # TDAD disagreements
    dis = [e for e in E for t, v in e["tools"].items() if t == "tdad" and v["selected_in_file"] is not None
           and (v["selected_in_file"] > 0) == v["missed_scored"]]
    if dis:
        L += ["### TDAD: recount differs from the stored score (unresolved)", "",
              "In these entries the recount from the stored TDAD selection (node-id bases expanded with "
              "`tdad_select.base_of`) does not agree with the row's TDAD score; the stored score stands:", ""]
        L += [f"- {e['src']} {e['id'][:12]} {e['sc']}: `{e['entry']}`: recount {e['tools']['tdad']['selected_in_file']} "
              f"of {e['universe_tests']} selected; row: {'missed' if e['tools']['tdad']['missed_scored'] else 'caught'}"
              for e in dis]
        L.append("")
    # the 25
    L += ["## MISS_CAUSES.md entries that read \"it selected 0 of the N missed tests\"", "",
          f"{len(M)} entries (pairs or instances). The line came from `miss_causes.py`'s own check, not from the "
          "scoring: a missed entry counted as selected only if ValueRTS's fresh selection held that exact id, or a file "
          "name equal to its file. ValueRTS selects test ids, never file names, so a file-level entry always read 0. "
          "The line now uses the row's own score (`rts.missed`). In 21 of the entries the rows count no ValueRTS miss; "
          "4 hold ValueRTS misses the rows count and that were reported before: sphinx 1156555fcc63, dcfaa98e8072 and "
          "fdf5411c1c32 (v2.5.1, `test_ext_autodoc_importer.py::test_import_native_module_stubs`, a test id, V25 MISS "
          "2026-12-01) and pydata__xarray-4758 (v2.3, `xarray/tests/test_missing.py`, MISS_DIAGNOSIS.md; ValueRTS "
          "selected 17 of the file's tests, all failing at the fixed version and so outside the universe, and none of "
          "its 14 universe tests; the v2.5.1 redo catches it).", "",
          "| Entry | Row | Missed entry | Tests at the parent | In the universe | ValueRTS (fresh selection: in the file / in the universe) | ValueRTS missed in the row | NameRTS | testmon | EkstaP | TDAD | Missed by |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in M:
        for x in m["entries"]:
            tl = x["tools"] or {}
            g = lambda t: "-" if t not in tl or tl[t]["selected_in_file"] is None else tl[t]["selected_in_file"]
            L.append(f"| {m['project']} {m['id'][:12] if m['kind'] == 'b1' else m['id']} | {m['row_format']} | "
                     f"`{x['entry']}` | {x['parent_tests']} | {x['universe_tests']} | "
                     f"{x['valuerts_fresh_in_file']} / {x['valuerts_fresh_in_file_universe']} | "
                     f"{'**yes**' if x['valuerts_missed_in_row'] else 'no'} | {g('namerts')} | {g('testmon')} | "
                     f"{g('ekstap')} | {g('tdad')} | {', '.join(LABEL[t] for t in x['missed_by'])} |")
    L += ["", "Test-id entries (no file-level failure) show no per-tool counts. \"-\": not stored.", ""]
    p = os.path.join(RES, "b1", "FILE_LEVEL_SCORING.md")
    open(p, "w").write("\n".join(L) + "\n")
    print(p, len(E), "file-level entries,", len(M), "MISS_CAUSES entries,", len(dis), "TDAD disagreements")


if __name__ == "__main__":
    write()
