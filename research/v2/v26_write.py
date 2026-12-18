"""v26_write.py (user, 2026-12-16): the v2.6 gate table (results/V26_GATE.md, results/v26/gate.json) from Track C's
records (<PROVISO_WORK>/v26eval, written by v26_eval.py). Reads only; nothing is rerun.

Per benchmark and configuration, against "off" measured in the same run (which the identity check ties to the stored
v2.5.1 entry):
  completed        cases incomplete with off (a visible failure missed) and complete with the configuration
  made incomplete  cases complete with off and incomplete with the configuration
  time share       mean and median over the scenario rows, off and the configuration
B1's mean over its scenario rows (every development project measured so far, pooled) is ship rule (b)'s measure:
alone a fix may add at most 3 percentage points, the version (default) at most 5. Rule (a): no case made incomplete
on any benchmark. F6 is exempt from (b) and must leave every selection as it is. F2 is an optional mode, off by
default (user 2026-12-16): its row is reported against the same rule and does not ship in the default set.
Counted rows: B1 every v2.5.1 scenario row; B1b the counted instances (inclusion.included); B3 the sample
(results/v26/b3_sample.json).

Preliminary table (user, 2026-12-16): `v26_write.py --preliminary` writes results/V26_GATE_PRELIMINARY.md and
results/v26/gate_preliminary.json from whatever is measured, marked preliminary, with the ship rule applied to the
measured part and the parts not yet measured listed. The final table (`v26_write.py`, results/V26_GATE.md) is written
only when every counted row of every benchmark is measured; the user confirms the set on the final table only.

  v26_write.py [--preliminary [--without=P,Q,...]]   (--without: projects left out whole, named in the title)"""
from __future__ import annotations

import collections
import glob
import json
import os
import statistics
import sys
import time

import v26_eval as V

RES = V.RES
OUT_MD = os.path.join(RES, "V26_GATE.md")
OUT_JSON = os.path.join(V.OUTR, "gate.json")
FIX_ROWS = ["F1", "F3", "F5", "F6", "default", "F2", "default+F2"]
LIMIT = {"F1": 3.0, "F3": 3.0, "F5": 3.0, "F6": None, "F2": 3.0, "default": 5.0, "default+F2": 5.0}
WHAT = {"F1": "pylint base copy (top-level files)", "F3": "dunder names compared (untracked-file values skipped)",
        "F5": "name collision in test-side imports", "F6": "compact map loader", "F2": "order-in-file mode (optional)",
        "default": "the default set F1+F3+F5+F6", "default+F2": "the default set + F2's mode"}


def items():
    """(bench, project, item id, scenario, {config: rec}) for every measured scenario."""
    w = V.work_out()
    counted_b1b = {r["id"]: bool((r.get("inclusion") or {}).get("included")) for r in V.b1b_rows()}
    for f in sorted(glob.glob(os.path.join(w, "b1", "*", "*.json"))):
        x = V.jl(f) or {}
        for sc in ("S", "F"):
            if isinstance(x.get(sc), dict) and "off" in x[sc]:
                yield "b1", f.split(os.sep)[-2], x.get("id"), sc, x[sc], x
    for f in sorted(glob.glob(os.path.join(w, "b1b", "*.json"))):
        x = V.jl(f) or {}
        if isinstance(x.get("R"), dict) and counted_b1b.get(x.get("id")):
            yield "b1b", x.get("repo"), x.get("id"), "R", x["R"], x
    smp = V.jl(os.path.join(V.OUTR, "b3_sample.json")) or {}
    want = set(smp.get("incomplete", [])) | set(smp.get("complete_sample", []))
    for f in sorted(glob.glob(os.path.join(w, "b3", "*.json"))):
        x = V.jl(f) or {}
        if isinstance(x.get("A"), dict) and x.get("id") in want:
            yield "b3", x.get("repo"), x.get("id"), "A", x["A"], x


_STORED = {}


def _stored_rel(b, p, i, sc):
    """The stored v2.5.1 selection file of a Track C row, as v26_eval passes it to Score (relative to BASE_WORK)."""
    if b == "b1":
        if ("b1", p) not in _STORED:
            import abl251 as A
            _STORED[("b1", p)] = A.v251_rows(p)
        r = _STORED[("b1", p)].get(i) or {}
        return ((r.get(sc) or {}).get("selections") or {}).get("file")
    if b == "b1b":
        if "b1b" not in _STORED:
            _STORED["b1b"] = {r["id"]: r for r in V.b1b_rows()}
        r = _STORED["b1b"].get(i) or {}
        return ((r.get("R") or {}).get("selections") or {}).get("file")
    import b3_missdiag as MD
    import pipeline as PL
    if "b3" not in _STORED:
        _STORED["b3"] = {r["id"]: r for r in V.b3_rows()}
    r = _STORED["b3"].get(i)
    return None if r is None else os.path.relpath(os.path.join(MD.case_dir(r), "A_selections.json"), PL.BASE_WORK)


def _detree(ids):
    """Every tree path (<work>/<project>/trees/<tree>) in a test id replaced by one placeholder (the redo's
    valuerts_only._retree renames the same paths, to one tree)."""
    import re
    import pipeline as PL
    rx = re.compile(re.escape(os.path.abspath(PL.BASE_WORK)) + r"/[^/\s\[\]]+/trees/[^/\s\[\]]+")
    return sorted(rx.sub("<tree>", n) for n in ids)


def _rid(b, p, i, s):
    return f"{p} {i[:10]} {s}" if b == "b1" else f"{i}"


# (user, 2026-12-18) identity rows that differ for a cause found and recorded (closed by the user): listed as
# explained, counted as matched; the scored result is the same in each
IDENTITY_EXPLAINED = {
    ("b1b", "pylint-dev__pylint-4492"):
        "explained (closed 2026-12-18): the stored v2.5.1 redo renamed the map's tree-path fixture keys but not the "
        "references inside 8 test_crash/test_package entries, which moved the 90% early full-suite shortcut's figure "
        "from 90.356% to 89.740%, so the stored row went past the shortcut (all 1,364 tests listed) where Track C's off "
        "run falls back to the full suite; v2.5.1 and v2.6 code agree with each other (2 cold + 1 warm runs each, "
        "results/v26/identity_pylint_b1b-4492_*.json, identity_pylint_b1b-4492_share.txt); the scored result is the same",
}


def _explained(b, i):
    return IDENTITY_EXPLAINED.get((b, i))


def renamed_equal(b, r):
    """True when the row's off selection equals the stored v2.5.1 one after the path rename; else a short reason."""
    p, i, sc, recs, x = r
    raw = (recs.get("off") or {}).get("raw")
    try:
        st = V.stored_raw(_stored_rel(b, p, i, sc))
    except Exception as e:  # noqa: BLE001
        return f"stored selection not read: {type(e).__name__}"
    if st == "missing" or raw is None or st is None:
        return "no stored selection" if st == "missing" else ("full suite on one side" if (raw is None) != (st is None)
                                                              else True)
    a, s = _detree(raw), _detree(st)
    if a == s:
        return True
    return f"{len(set(a) - set(s))} more, {len(set(s) - set(a))} fewer after the rename"


# (user, 2026-12-18) the cause of each B3 case that F2 leaves incomplete, from the stored diagnosis
# (results/b3/MISS_DIAGNOSIS_B3.notes.md, sections C, F, G, H; testmon_why.py's per-case cause counts)
_SPHINX_ORDER = (
    "order-dependent (results/ORDER_DEPENDENT.md; diagnosed in results/b1/MISS_DIAGNOSIS_SPHINX.md): "
    "`test_import_native_module_stubs` fails alone at the parent and at the commit (the stub of the native test module "
    "is found only through pyximport's finder, which `tests/test_ext_autodoc/test_ext_autodoc.py` installs when it is "
    "imported); in scenario S that file does not collect, so the finder is never installed. ValueRTS selects that file; "
    "the test's own record never holds the changed code. No shared build: F2 does not reach it")
F2_LEFT_CAUSE = {
    "1156555fcc63a065424ee5718ea037884745943a": _SPHINX_ORDER,
    "dcfaa98e80727418b3f5ad631ecdf82507180584": _SPHINX_ORDER,
    "fdf5411c1c329c8242eef939dfc639e03f1ba42c": _SPHINX_ORDER,
    "sphinx-doc__sphinx-10323::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20":
        "name lookup in code the tests ran (notes, section G): the patch renames a method of LiteralIncludeReader; the "
        "`warnings` test root's tests look it up (`self.prepend_filter`) in `read` before the encoding error, so after "
        "the patch they fail with AttributeError. Their base records hold `read` and `read_file`, never the removed "
        "filter: no rule links them. Not a shared build, so F2's order does not reach them",
    "sphinx-doc__sphinx-10449::verified/20240918_lingma-agent_lingma-swe-gpt-72b":
        "name lookup at import time (notes, section H): the patch annotates a parameter of "
        "`augment_descriptions_with_types` with `Config`, which `sphinx/ext/autodoc/typehints.py` never imports, so "
        "the module raises NameError when imported (mostly in setup). The tests' records hold the changed function "
        "only in their fixtures' setup, or not at all; F2 completes those reached through a shared build only",
    "sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-PatcheR":
        "cross-file state (notes, section H's table: 2 cross-file; the same two apidoc tests as sphinx-9698 lingma, "
        "traced in section F, not traced for this case): a module cached "
        "by an earlier test file in the same session lets `autodoc_target` import; alone, the tests never run the "
        "changed function, so their records hold none of it. No shared build: F2 does not reach them",
    "sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_lingma-swe-gpt-7b":
        "cross-file state (notes, section F, traced 2026-12-07): `test_ext_apidoc.py::test_simple` and "
        "`::test_multibyte_parameters` reach `PyProperty.get_index_text` only through a module cached by an earlier "
        "test file in the session; alone and with their file they pass and never call it. No shared build: F2 does "
        "not reach them",
}


def f2_left(data):
    """B3 (and B1, B1b) cases incomplete with off and still incomplete with F2: per case the tests left and the cause."""
    out = []
    for b in ("b1", "b1b", "b3"):
        for p, i, sc, recs, x in data.get(b, []):
            o, f = ((recs.get("off") or {}).get("score") or {}), ((recs.get("F2") or {}).get("score") or {})
            if o.get("missed_visible") and f.get("missed_visible"):
                out.append({"bench": b, "project": p, "id": i, "scenario": sc, "missed_off": len(o["missed_visible"]),
                            "missed_F2": len(f["missed_visible"]), "examples": sorted(f["missed_visible"])[:3],
                            "cause": F2_LEFT_CAUSE.get(i, "not diagnosed")})
    return out


def pct(v):
    return f"{100 * v:.1f}"


def coverage(data):
    """{bench: {project: [measured scenario rows, counted scenario rows]}}: measured = every configuration scored."""
    import abl251 as A
    names = ["off"] + FIX_ROWS
    meas = collections.Counter()
    for b, rows in data.items():
        for p, i, sc, recs, x in rows:
            if all("score" in (recs.get(c) or {}) for c in names):
                meas[(b, p)] += 1
    want = collections.Counter()
    for p in V.B1_DEV:
        for r in A.v251_rows(p).values():
            want[("b1", p)] += len(A._scs(r))
    for r in V.b1b_rows():
        if (r.get("inclusion") or {}).get("included"):
            want[("b1b", r["repo"])] += 1
    smp = V.jl(os.path.join(V.OUTR, "b3_sample.json")) or {}
    ids = set(smp.get("incomplete", [])) | set(smp.get("complete_sample", []))
    for r in V.b3_rows():
        if r["id"] in ids:
            want[("b3", r["repo"])] += 1
    out = collections.defaultdict(dict)
    for (b, p), n in want.items():
        out[b][p] = [meas.get((b, p), 0), n]
    return out


def mem_stats(data):
    """{config: {rows, max_mb, median_mb, rss_max_mb, over_2g}} over the scenario rows with a recorded step peak
    (v26_eval.py's V26_MEMPEAK), plus "map_load" (off's record of the plain map's load)."""
    got = collections.defaultdict(list)
    for b in data:
        for p, i, sc, recs, x in data[b]:
            for c, rec in recs.items():
                m = (rec or {}).get("mem") if isinstance(rec, dict) else None
                if m and m.get("cgroup_peak_mb") is not None:
                    got[c].append((m["cgroup_peak_mb"], m.get("rss_tree_mb") or 0))
                    if c == "off" and (m.get("map_load") or {}).get("cgroup_peak_mb") is not None:
                        got["map_load"].append((m["map_load"]["cgroup_peak_mb"], m["map_load"].get("rss_tree_mb") or 0))
    return {c: {"rows": len(v), "max_mb": max(a for a, _ in v), "median_mb": statistics.median(a for a, _ in v),
                "rss_max_mb": max(r for _, r in v), "over_2g": sum(1 for a, _ in v if a > 2048)}
            for c, v in got.items() if v}


def unit_peaks():
    """The journal's 'memory peak' line of every Track C selection unit (side: v26eval-select-*, main: v26c-*)."""
    import re
    import subprocess
    try:
        j = subprocess.run(["journalctl", "--user", "--since", "2026-12-16", "--no-pager", "-o", "short-iso"],
                           capture_output=True, text=True, timeout=300).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    oom, out = set(), []
    for line in j.splitlines():
        m = re.search(r"((?:v26eval-select|v26c|v26x)-[\w.-]+)\.service: (.*)", line)
        if not m:
            continue
        u, msg = m.groups()
        if "oom-kill" in msg:
            oom.add(u)
        pk = re.search(r"([\d.]+)([KMG]) memory peak", msg)
        if pk:
            mb = float(pk.group(1)) * {"K": 1 / 1024, "M": 1, "G": 1024}[pk.group(2)]
            out.append({"unit": u, "at": line.split()[0][:19].replace("T", " "), "peak_mb": round(mb, 1),
                        "oom": u in oom})
            oom.discard(u)
    # (2026-12-18) the journal forgets old units: the entries of the gate files written before are kept
    seen = {(e["unit"], e["at"]) for e in out}
    for g in sorted(glob.glob(os.path.join(V.OUTR, "gate*.json"))):
        for e in (V.jl(g) or {}).get("unit_peaks") or []:
            if isinstance(e, dict) and (e.get("unit"), e.get("at")) not in seen:
                seen.add((e["unit"], e["at"]))
                out.append(e)
    return sorted(out, key=lambda e: e["at"])


def write(preliminary=False, without=()):
    """without: projects left out of a preliminary table whole (user, 2026-12-17: dask, sympy and sqlalchemy, whose
    Track C items run on the main slice), even where some of their rows are measured already."""
    data = collections.defaultdict(list)   # bench -> [(project, id, sc, recs, item)]
    for b, p, i, sc, recs, x in items():
        if preliminary and (p or "").split("__")[-1] in without:
            continue
        data[b].append((p, i, sc, recs, x))
    cov = coverage(data)
    missing = {b: {p: v for p, v in ps.items() if v[0] < v[1]} for b, ps in cov.items()}
    missing = {b: ps for b, ps in missing.items() if ps}
    # (user, 2026-12-18) near-final: when the only rows not measured are B1b instances whose Track C record is
    # pending their disk-freeze rerun, the table is written as V26_GATE.md with "near-final" in its title; it is
    # rewritten as final once their rerun rows are selected
    pend = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(V.work_out(), "b1b", "*.json"))):
        x = V.jl(f) or {}
        if x.get("pending"):
            pend[x.get("repo")].append(x.get("id"))
    near = {}
    if missing and not preliminary and set(missing) == {"b1b"} and all(
            n - m == len(pend.get(p, [])) for p, (m, n) in missing["b1b"].items()):
        near = {p: (m, n, sorted(pend[p])) for p, (m, n) in missing["b1b"].items()}
    if missing and not preliminary and not near:
        sys.exit("v26_write: not every counted row is measured; the final table waits (use --preliminary): "
                 + json.dumps(missing))
    out_md = OUT_MD.replace(".md", "_PRELIMINARY.md") if preliminary else OUT_MD
    out_json = OUT_JSON.replace(".json", "_preliminary.json") if preliminary else OUT_JSON
    gate = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "preliminary": preliminary,
            "coverage": cov, "benches": {}}
    # (user, 2026-12-17) a preliminary table is marked in its title with what it is without
    none_ = sorted({p.split("__")[-1] for b, ps in missing.items() for p, (m, n) in ps.items() if m == 0})
    part = sorted({f"{b.upper()} {p.split('__')[-1]} {m} of {n}" for b, ps in missing.items()
                   for p, (m, n) in ps.items() if 0 < m < n})
    mark = ""
    if preliminary and (none_ or part):
        mark = (" without " + (", ".join(none_[:-1]) + " and " + none_[-1] if len(none_) > 1 else "".join(none_))
                if none_ else "") + ((";" if none_ else "") + " part only: " + ", ".join(part) if part else "")
    words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
    nmark = "; ".join(f"B1b {p.split('__')[-1]} {m} of {n}, {words.get(len(ids), len(ids))} instance"
                      f"{'s' if len(ids) > 1 else ''} pending {'their' if len(ids) > 1 else 'its'} rerun"
                      for p, (m, n, ids) in sorted(near.items()))
    gate["marked"] = mark.strip() or (("near-final: " + nmark) if near else "")
    gate["near_final"] = {p: {"measured": m, "counted": n, "pending": ids} for p, (m, n, ids) in near.items()}
    L = ["# v2.6 gate table (Track C, real code)" + (": PRELIMINARY," + mark if mark else
                                                     (": PRELIMINARY" if preliminary else
                                                      (": near-final: " + nmark if near else ""))), ""]
    if near:
        L += [f"**Near-final** (user, 2026-12-18): every counted row is measured except "
              + "; ".join(f"{len(ids)} B1b {p} instances ({', '.join(ids)})" for p, (m, n, ids) in sorted(near.items()))
              + ", which ran through the disk freeze of 2026-12-16 and are pending their rerun "
              "(results/disk_freeze_20261216.json). They are left out of every figure below. When the reruns land, "
              "their rows are selected and this table is rewritten as final, with the cells that changed listed. "
              "The tag waits for the user's confirmation, which is conditional: the three reruns must make no complete "
              "case incomplete and move no fix across the ship-rule line.", ""]
    if preliminary:
        L += ["**PRELIMINARY. This table covers only what is measured so far; the ship rule below is applied to that "
              "part alone.** The final table follows when every counted row is in; the set is confirmed on the final "
              "table only, and nothing is tagged before that.", "",
              "Not measured yet (measured of counted scenario rows):", ""]
        for b in ("b1", "b1b", "b3"):
            for p, (m, n) in sorted((missing.get(b) or {}).items()):
                L.append(f"- {b.upper()} {p}: {m} of {n}")
        L.append("")
    L += [f"Written {gate['written']} by `research/v2/v26_write.py` from Track C's records (`v26_eval.py`, selection only, "
          "on the stored maps). **Scoring rule: missed_visible (the visible rule) is the main scoring.** A case is "
          "complete when no confirmed failure is missed by the visible rule.", "",
          "Measured (scenario rows with every configuration scored, of counted): " + "; ".join(
              f"{b.upper()} {sum(v[0] for v in cov[b].values())} of {sum(v[1] for v in cov[b].values())}"
              for b in ("b1", "b1b", "b3") if b in cov) + ".", ""]
    # ---------------------------------------------------------------- identity check
    L += ["## Identity check: every switch off gives the stored v2.5.1 selection", "",
          "Every measured scenario row is checked (PROVISO_FIX=\"\", the v26 code): its raw selection against the "
          "stored v2.5.1 one, and its visible misses against the stored entry's. Records made before the Track C "
          "interpreter fix (pvlib and pygments, kept apart in v26eval-wrongpy-20261216) are not read.", "",
          "**After the path rename** (user, 2026-12-17/18; pylint identity cause (b)): a test id that holds the "
          "absolute path of the tree it ran in (pylint's `test_crash[...]`, `test_package[...]`) names the stored "
          "run's worker tree on one side and Track C's tree on the other. Each row whose raw selection differs is "
          "compared again with every such path (`<work>/<project>/trees/<tree>`) replaced by one placeholder, as "
          "the redo's `valuerts_only._retree` renames them; a row still different after that is an identity "
          "mismatch the rename does not explain.", "",
          "**Not comparable** (user, 2026-12-18): a B3 row whose instance map was recorded again on 12-14/15 "
          "(results/audit/b3_mapcommit.md) was selected with the stored row's own map, which no longer exists; Track C "
          "selects it at the re-recorded map's own commit. Such a row is neither matched nor failed: the identity "
          "counts are over the comparable rows, the non-comparable ones are counted beside and listed with their "
          "selection difference (results/audit/b3_mapcommit_identity.md). They stay in the cost and benefit figures, "
          "where each configuration is compared with off on the same map.", "",
          "| Benchmark | Rows checked (comparable) | Not comparable | Selection equal | Equal after the path rename | "
          "Visible misses equal | All matched (after the rename) |", "|---|---|---|---|---|---|---|"]
    id_rows = []
    heads = collections.Counter()
    ncid = {}
    try:
        for e in (V.jl(os.path.join(V.RES, "audit", "b3_mapcommit_identity.json")) or {}).get("rows", []):
            ncid[e["id"]] = e
    except Exception:  # noqa: BLE001
        pass
    ncmap = set(V.b3_map_commits())
    for b in ("b1", "b1b", "b3"):
        rows = data.get(b, [])
        noncomp = [r for r in rows if b == "b3" and r[1] in ncmap]
        rows = [r for r in rows if not (b == "b3" and r[1] in ncmap)]
        chk = [r[3]["off"].get("check") or {} for r in rows if "check" in r[3].get("off", {})]
        bad = [(r[0], r[1], r[2]) for r in rows if not ((r[3].get("off") or {}).get("check") or {}).get("raw_equal")]
        mvbad = [(r[0], r[1], r[2]) for r in rows if not ((r[3].get("off") or {}).get("check") or {})
                 .get("missed_visible_equal")]
        ren = {}
        for r in rows:
            if not ((r[3].get("off") or {}).get("check") or {}).get("raw_equal"):
                ren[(r[0], r[1], r[2])] = renamed_equal(b, r)
        expl = {k: _explained(b, k[1]) for k, v in ren.items() if v is not True and _explained(b, k[1])}
        unexpl = [k for k, v in ren.items() if v is not True and k not in expl]
        for r in rows:
            heads[(r[4].get("src_head"), r[4].get("src_dirty"))] += 1
        gate["benches"].setdefault(b, {})["identity"] = {"rows": len(rows), "raw_equal": sum(1 for c in chk if c.get(
            "raw_equal")), "missed_visible_equal": sum(1 for c in chk if c.get("missed_visible_equal")),
            "raw_differs": bad[:50], "missed_visible_differs": mvbad[:50],
            "equal_after_rename": sum(1 for c in chk if c.get("raw_equal")) + sum(1 for v in ren.values() if v is True),
            "renamed_equal": [k for k, v in ren.items() if v is True][:50],
            "differs_after_rename": [list(k) + [ren[k]] for k in unexpl][:50],
            "explained": [list(k) + [ren[k], c] for k, c in expl.items()],
            "not_comparable": [{"id": r[1], **{k: (ncid.get(r[1]) or {}).get(k) for k in (
                "selected_new", "selected_stored", "verdict_new", "verdict_stored")},
                "stored_only": len((ncid.get(r[1]) or {}).get("stored_only") or []),
                "new_only": len((ncid.get(r[1]) or {}).get("new_only") or [])} for r in noncomp]}
        g = gate["benches"][b]["identity"]
        allm = g["rows"] > 0 and g["equal_after_rename"] + len(expl) == g["rows"] and g["missed_visible_equal"] == g["rows"]
        g["all_matched"] = allm
        g["all_matched_before_rename"] = g["rows"] > 0 and g["raw_equal"] == g["rows"] and \
            g["missed_visible_equal"] == g["rows"]
        L.append(f"| {dict(b1='B1', b1b='B1b', b3='B3')[b]} | {g['rows']} | {len(noncomp)} | {g['raw_equal']} | "
                 f"{g['equal_after_rename']} | {g['missed_visible_equal']} | "
                 + ("yes" if allm else ("no rows yet" if not g["rows"] else "**no**")) + " |")
        if g["renamed_equal"]:
            id_rows.append(f"- {dict(b1='B1', b1b='B1b', b3='B3')[b]} equal only after the path rename "
                           f"({len(ren) - len(unexpl) - len(expl)}): " + ", ".join(_rid(b, p, i, s) for p, i, s in g["renamed_equal"][:12])
                           + (" ..." if len(ren) - len(unexpl) - len(expl) > 12 else ""))
        for (p, i, s), c in expl.items():
            id_rows.append(f"- {dict(b1='B1', b1b='B1b', b3='B3')[b]} {_rid(b, p, i, s)} ({ren[(p, i, s)]}): {c}")
        if unexpl:
            id_rows.append(f"- **{dict(b1='B1', b1b='B1b', b3='B3')[b]} differs after the path rename ({len(unexpl)}; "
                           "stop rule):** " + ", ".join(f"{_rid(b, p, i, s)} ({ren[(p, i, s)]})" for p, i, s in unexpl[:10]))
        if noncomp:
            id_rows.append(f"- {dict(b1='B1', b1b='B1b', b3='B3')[b]} not comparable ({len(noncomp)}): the stored row's own "
                           "map no longer exists (instance map re-recorded 12-14/15); selected new / stored, tests only "
                           "in the stored / only in the new selection, verdict new / stored: " + "; ".join(
                               f"{i} {e['selected_new']} / {e['selected_stored']}, {e['stored_only']} / {e['new_only']}, "
                               f"{e['verdict_new']} / {e['verdict_stored']}" for e in g["not_comparable"]
                               for i in [e["id"]]))
        if mvbad:
            id_rows.append(f"- **{dict(b1='B1', b1b='B1b', b3='B3')[b]} visible misses differ ({len(mvbad)}):** "
                           + ", ".join(_rid(b, p, i, s) for p, i, s in mvbad[:10]))
    L += [""] + id_rows
    # (user, 2026-12-16) which commit each Track C number came from: per benchmark and project, the src commit of
    # the checkout each record was made in (v26_eval.py records it with every item)
    per_src = collections.defaultdict(collections.Counter)
    for b in ("b1", "b1b", "b3"):
        for p, i, sc, recs, x in data.get(b, []):
            per_src[(b, p)][(x.get("src_head") or "unrecorded") + (" (uncommitted src)" if x.get("src_dirty") else "")] += 1
    gate["src_commits"] = {f"{b} {p}": dict(c) for (b, p), c in per_src.items()}
    L += ["", "### Which commit each number came from", "",
          "The v26 src commit of the checkout each Track C record was made in (scenario rows):", "",
          "| Benchmark | Project | Commit (rows) |", "|---|---|---|"]
    for (b, p), c in sorted(per_src.items()):
        L.append(f"| {dict(b1='B1', b1b='B1b', b3='B3')[b]} | {p} | "
                 + ", ".join(f"{h} ({n})" for h, n in sorted(c.items())) + " |")
    L.append("")
    # ---------------------------------------------------------------- per configuration
    table = {}
    for c in FIX_ROWS:
        row = {}
        for b in ("b1", "b1b", "b3"):
            rs = [r for r in data.get(b, []) if "score" in (r[3].get(c) or {}) and "score" in (r[3].get("off") or {})]
            if not rs:
                continue
            off = [r[3]["off"]["score"] for r in rs]
            on = [r[3][c]["score"] for r in rs]
            comp = sum(1 for o, n in zip(off, on) if o["missed_visible"] and not n["missed_visible"])
            brk = [(r[0], r[1][:12], r[2]) for r, o, n in zip(rs, off, on) if not o["missed_visible"] and n["missed_visible"]]
            # (user, 2026-12-17) the benefit side: which cases each configuration completes
            done_ = [(r[0], r[1][:12] if b == "b1" else r[1], r[2]) for r, o, n in zip(rs, off, on)
                     if o["missed_visible"] and not n["missed_visible"]]
            same = sum(1 for r in rs if r[3][c].get("raw") == r[3]["off"].get("raw"))
            tb, ta = [o["time_share"] for o in off], [n["time_share"] for n in on]
            per = {}
            for p in sorted({r[0] for r in rs}):
                ix = [k for k, r in enumerate(rs) if r[0] == p]
                per[p] = {"rows": len(ix), "before": statistics.mean(tb[k] for k in ix),
                          "after": statistics.mean(ta[k] for k in ix),
                          "completed": sum(1 for k in ix if off[k]["missed_visible"] and not on[k]["missed_visible"]),
                          "made_incomplete": sum(1 for k in ix if not off[k]["missed_visible"] and on[k]["missed_visible"]),
                          "incomplete_before": sum(1 for k in ix if off[k]["missed_visible"])}
            row[b] = {"rows": len(rs), "incomplete_before": sum(1 for o in off if o["missed_visible"]),
                      "completed": comp, "made_incomplete": len(brk), "made_incomplete_cases": brk[:30],
                      "completed_cases": done_,
                      "same_selection": same, "mean_before": statistics.mean(tb), "mean_after": statistics.mean(ta),
                      "median_before": statistics.median(tb), "median_after": statistics.median(ta), "per_project": per}
        table[c] = row
    gate["table"] = table
    _ncb3 = [r for r in data.get("b3", []) if r[1] in set(V.b3_map_commits())]
    _flag = ([f"‡ B3 includes {len(_ncb3)} rows on an instance map recorded again on 12-14/15 (the stored v2.5.1 row's own "
              "map no longer exists): each configuration is compared with off on the same re-recorded map, so they stay "
              "in the B3 cost and benefit figures; they are not comparable in the identity check (user, 2026-12-18).", ""]
             if _ncb3 else [])
    L += ["## Gate table", ""] + _flag + [
          "Time share: mean (median) share of test time per scenario row, off → configuration. pp: change of the mean.",
          "Ship rule: (a) no case made incomplete on any benchmark; (b) B1 mean change at most +3 pp alone (+5 pp for "
          "the default set). F6 is exempt from (b) and must leave every selection unchanged.", "",
          "Peak memory: the selection step's peak (cgroup memory.peak, MB), largest over the scenario rows where it was "
          "recorded (B1 dask, user 2026-12-17), off → configuration; see the memory section below.", "",
          "| Row | What | B1 time share | B1b time share | B3 time share" + (" ‡" if _ncb3 else "") + " | Completed (B1 / B1b / B3) | Made incomplete "
          "| Rule (a) | Rule (b) | Ship by the rule | Peak memory |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    mem = mem_stats(data)
    gate["memory"] = mem

    def mcell(c):
        o, n = mem.get("off"), mem.get(c)
        if not o or not n:
            return "not recorded"
        flag = " **over 2 GB where off is not**" if n["max_mb"] > 2048 >= o["max_mb"] else ""
        return f"{o['max_mb']:,.0f} → {n['max_mb']:,.0f}{flag}"

    def cell(x):
        if not x:
            return "not measured"
        d = 100 * (x["mean_after"] - x["mean_before"])
        return (f"{pct(x['mean_before'])} → {pct(x['mean_after'])} ({d:+.1f} pp); median {pct(x['median_before'])} → "
                f"{pct(x['median_after'])}; {x['rows']} rows")
    for c in FIX_ROWS:
        row = table[c]
        b1 = row.get("b1")
        made = sum(v["made_incomplete"] for v in row.values())
        ra = made == 0
        d = 100 * (b1["mean_after"] - b1["mean_before"]) if b1 else None
        if c == "F6":
            same = all(v["same_selection"] == v["rows"] for v in row.values())
            rb = "exempt; " + ("every selection unchanged" if same else "**a selection changed**")
            ship = ra and same
        else:
            rb = "not measured" if d is None else f"{d:+.1f} pp {'≤' if d <= LIMIT[c] else '>'} {LIMIT[c]:g}"
            ship = ra and d is not None and d <= LIMIT[c]
        if c in ("F2", "default+F2"):
            ship_txt = ("within the rule" if ship else "over the rule") + "; optional mode, off by default (user)"
        else:
            ship_txt = "**ship**" if ship else "**not by the rule**"
        L.append(f"| {c} | {WHAT[c]} | {cell(b1)} | {cell(row.get('b1b'))} | {cell(row.get('b3'))} | "
                 f"{' / '.join(str(row[b]['completed']) + ' of ' + str(row[b]['incomplete_before']) if b in row else '–' for b in ('b1', 'b1b', 'b3'))} | "
                 f"{made} | {'yes' if ra else '**no**'} | {rb} | {ship_txt} | {mcell(c)} |")
        table[c]["_ship"] = {"rule_a": ra, "b1_pp": d, "ship_by_rule": ship}
    # ---------------------------------------------------------------- memory (user, 2026-12-17)
    L += ["", "## Peak memory of the selection step", "",
          "Recorded per configuration where Track C ran with V26_MEMPEAK=1 (B1 dask, on the main slice at 6 GB, after "
          "its side-slice run was killed at 2 GB): the unit's cgroup memory.peak reset at the start of each "
          "configuration's step (page cache included, as MemoryMax counts it), and the summed RSS of the process tree "
          "sampled every 0.2 s. The plain map is read once before the configurations and stays in memory through "
          "them (F6 reads its compact map inside its own step, after the plain one is dropped).", ""]
    if mem:
        L += ["| Configuration | Scenario rows | Peak MB, max | Peak MB, median | RSS tree MB, max | Rows over 2,048 MB |",
              "|---|---|---|---|---|---|"]
        for c in ["off"] + FIX_ROWS:
            v = mem.get(c)
            if v:
                L.append(f"| {c} | {v['rows']} | {v['max_mb']:,.0f} | {v['median_mb']:,.0f} | {v['rss_max_mb']:,.0f} | "
                         f"{v['over_2g']} |")
        ml = mem.get("map_load")
        if ml:
            L.append(f"\nThe plain map's load alone: peak {ml['max_mb']:,.0f} MB max, {ml['median_mb']:,.0f} MB median.")
        o = mem.get("off")
        over = [c for c in FIX_ROWS if o and mem.get(c) and mem[c]["max_mb"] > 2048]
        if o and o["max_mb"] <= 2048:
            L.append("\nEvery switch off (v2.5.1 behaviour) stays under 2 GB (largest " f"{o['max_mb']:,.0f} MB). " + (
                "Over 2 GB with a fix: " + ", ".join(f"{c} ({mem[c]['max_mb']:,.0f} MB)" for c in over) + "."
                if over else "No fix configuration goes over 2 GB."))
        elif o:
            L.append(f"\nEvery switch off (v2.5.1 behaviour) itself goes over 2 GB (largest {o['max_mb']:,.0f} MB), so "
                     "the 2 GB kill is not caused by a fix.")
    else:
        L.append("Not recorded yet.")
    up = unit_peaks()
    gate["unit_peaks"] = up
    L += ["", "For comparison, the peak the systemd journal recorded for each Track C selection unit (the whole "
          "`v26_eval.py select` process for that project, every configuration together, page cache included; "
          "side-slice units are capped at 2 GB, so 2,048 MB there means the cap was reached):", "",
          "| Unit | Ended (UTC) | Peak MB | Killed |", "|---|---|---|---|"]
    L += [f"| {u['unit']} | {u['at']} | {u['peak_mb']:,.0f} | {'**yes (oom-kill)**' if u['oom'] else 'no'} |" for u in up] \
        or ["| none found | | | |"]
    # ---------------------------------------------------------------- per project (B1)
    L += ["", "## B1 per development project (mean time share change, pp; cases completed)", "",
          "| Project | Rows | Off mean | " + " | ".join(FIX_ROWS) + " |", "|---|---|---|" + "---|" * len(FIX_ROWS)]
    projs = sorted({p for r in table.values() for p in ((r.get("b1") or {}).get("per_project") or {})})
    for p in projs:
        base = (table["F1"].get("b1") or {}).get("per_project", {}).get(p) or {}
        cells = []
        for c in FIX_ROWS:
            v = ((table[c].get("b1") or {}).get("per_project") or {}).get(p)
            cells.append("–" if not v else f"{100 * (v['after'] - v['before']):+.1f}" +
                         (f" ({v['completed']}/{v['incomplete_before']})" if v["incomplete_before"] else ""))
        L.append(f"| {p} | {base.get('rows', '')} | {pct(base['before']) if base else ''} | " + " | ".join(cells) + " |")
    # ---------------------------------------------------------------- made incomplete
    brk = [(c, b, x) for c in FIX_ROWS for b, v in table[c].items() if not b.startswith("_")
           for x in v["made_incomplete_cases"]]
    if brk:
        L += ["", "## Cases made incomplete", ""] + [f"- {c}, {b}: {p} {i} {s}" for c, b, (p, i, s) in brk]
    # ---------------------------------------------------------------- benefit side (user, 2026-12-17)
    L += ["", "## Benefit side: cases completed and made incomplete, per configuration", ""] + _flag + [
          "A case is incomplete when the visible rule finds a confirmed failure missed. Completed: incomplete with off, "
          "complete with the configuration. Made incomplete: complete with off, incomplete with the configuration. "
          "Over the parts measured so far.", "",
          "| Configuration | B1 completed / made incomplete (incomplete with off) | B1b | B3" + (" ‡" if _ncb3 else "") + " |", "|---|---|---|---|"]
    for c in FIX_ROWS:
        L.append(f"| {c} | " + " | ".join(
            (f"{v['completed']} / {v['made_incomplete']} ({v['incomplete_before']} of {v['rows']})"
             if (v := table[c].get(b)) else "not measured") for b in ("b1", "b1b", "b3")) + " |")
    L += ["", "Case ids:", ""]
    for c in FIX_ROWS:
        for b in ("b1", "b1b", "b3"):
            v = table[c].get(b)
            if not v:
                continue
            if v["completed_cases"]:
                L.append(f"- {c}, {b.upper()} completed: " + ", ".join(f"{p} {i} {s}" for p, i, s in v["completed_cases"]))
            if v["made_incomplete_cases"]:
                L.append(f"- {c}, {b.upper()} made incomplete: " + ", ".join(f"{p} {i} {s}" for p, i, s in v["made_incomplete_cases"]))
    if not any(table[c].get(b, {}).get("completed_cases") or table[c].get(b, {}).get("made_incomplete_cases")
               for c in FIX_ROWS for b in ("b1", "b1b", "b3")):
        L.append("- none")
    L += ["", "By project (completed / made incomplete; incomplete with off in brackets):", "",
          "| Bench | Project | " + " | ".join(FIX_ROWS) + " |", "|---|---|" + "---|" * len(FIX_ROWS)]
    for b in ("b1", "b1b", "b3"):
        projs_b = sorted({p for c in FIX_ROWS for p in ((table[c].get(b) or {}).get("per_project") or {})})
        for p in projs_b:
            cells = []
            for c in FIX_ROWS:
                v = ((table[c].get(b) or {}).get("per_project") or {}).get(p)
                cells.append("–" if not v else f"{v['completed']} / {v['made_incomplete']} ({v['incomplete_before']})")
            L.append(f"| {b.upper()} | {p} | " + " | ".join(cells) + " |")
    # ---------------------------------------------------------------- F2: the cases it leaves incomplete (user, 2026-12-18)
    left = f2_left(data)
    gate["f2_left"] = left
    L += ["", "## F2: the cases it leaves incomplete, and why", "",
          "Cases incomplete with off and still incomplete with F2 (order-in-file mode), with the cause of the tests "
          "it still misses, from the stored diagnosis (`results/b3/MISS_DIAGNOSIS_B3.notes.md`). F2 orders the tests "
          "that share a build; it does not reach a test whose miss has another cause.", ""]
    if left:
        L += ["| Bench | Case | Missed with off | Missed with F2 | Cause |", "|---|---|---|---|---|"]
        for e in left:
            L.append(f"| {e['bench'].upper()} | {e['id'] if e['bench'] != 'b1' else e['project'] + ' ' + e['id'][:12] + ' ' + e['scenario']} | "
                     f"{e['missed_off']} | {e['missed_F2']} | {e['cause']} |")
        L += ["", "Tests F2 still misses (first 3 per case):", ""]
        L += [f"- {e['id'][:60]}: " + ", ".join(f"`{t}`" for t in e["examples"]) for e in left]
    else:
        L.append("None.")
    # ---------------------------------------------------------------- F3's skipped dunders
    skipped = collections.defaultdict(set)
    compared = collections.Counter()
    for b in ("b1", "b1b", "b3"):
        for p, i, sc, recs, x in data.get(b, []):
            for c in ("F3", "default", "default+F2"):
                for k, src in ((recs.get(c) or {}).get("dunders_untracked") or {}).items():
                    skipped[(b, p, k, src)].add(f"{i[:12]} {sc}")
                for k in (recs.get(c) or {}).get("dunder_keys") or []:
                    if c == "F3":
                        compared[(b, p, k)] += 1
    L += ["", "## F3: dunders not compared because their value comes from a file git does not track", "",
          "How it is detected: before each snapshot the tool lists the tree's untracked .py files "
          "(`git ls-files --others -- '*.py'`, ignored files included; an export has none). In the snapshot process, "
          "a module-level dunder is skipped when its value is the very object that one of those modules holds "
          "(`from ._version import version as __version__`). None, booleans and numbers are never matched. The skip "
          "applies to both sides of the comparison.", ""]
    if skipped:
        L += ["| Benchmark | Project | Dunder | Untracked file | Scenario rows |", "|---|---|---|---|---|"]
        for (b, p, k, src), ids in sorted(skipped.items()):
            L.append(f"| {b} | {p} | `{k}` | {src} | {len(ids)} |")
    else:
        L.append("None on the rows measured so far.")
    L += ["", "Dunders that F3 compared and found changed (scenario rows):", ""]
    L += [f"- {b} {p}: `{k}` in {n} rows" for (b, p, k), n in sorted(compared.items())] or ["- none"]
    # ---------------------------------------------------------------- F6 load times
    ls = [(r[0], (r[3].get("F6") or {}).get("load_s")) for b in data for r in data[b] if (r[3].get("F6") or {}).get("load_s")]
    if ls:
        L += ["", f"F6's map load: median {statistics.median(v for _, v in ls):.2f} s, max {max(v for _, v in ls):.2f} s "
                  f"({len(ls)} loads; the memory is measured separately on sqlalchemy)."]
    L += ["", "## F6: in the default set, on two conditions", "",
          "User, 2026-12-16: the memory condition is met (VALUERTS_MEMORY.md, 6f291835: ValueRTS's own peak on "
          "sqlalchemy 3,836 to 4,540 MB PSS over 10 cold v2.5.1 selections, 6 of 10 above 4,096 MB). F6 goes into "
          "the default set provided (1) its selection equals off's on every Track C row (the F6 row of the gate "
          "table: " + ("every selection unchanged" if all(v["same_selection"] == v["rows"] for k, v in table["F6"].items()
                                                         if not k.startswith("_")) else "**a selection changed**")
          + ") and (2) its memory and time are reported before and after (below). It stays exempt from the +3 pp "
          "rule, since it selects nothing.", ""]
    f6 = V.jl(os.path.join(RES, "valuerts_memory", "sqlalchemy-f6.json"))
    if not f6 or not f6.get("results"):
        L.append("Before and after on sqlalchemy (`v26_f6mem.py`): not measured yet; it runs on the main slice with "
                 "Track C's sqlalchemy item.")
    else:
        L += [f"Before and after on sqlalchemy (`v26_f6mem.py`, src commit {f6.get('src_head')}"
              f"{' (uncommitted src)' if f6.get('src_dirty') else ''}, status {f6.get('status')}): "
              "per pair and scenario, one fresh process each, a cold selection; off = PROVISO_FIX=\"\" (json.load), "
              "F6 = PROVISO_FIX=F6 (the compact loader). PSS and RSS are summed over the process tree, sampled every "
              "0.2 s; MB is MiB.", "",
              "| Pair | Sc | Map MB | Load s off → F6 | Select s off → F6 | Peak PSS MB off → F6 | VmHWM MB off → F6 "
              "| Same selection |", "|---|---|---|---|---|---|---|---|"]
        agg = collections.defaultdict(list)
        for c, rec in f6["results"].items():
            for sc, cf in rec.get("scenarios", {}).items():
                o, n = cf.get("off") or {}, cf.get("F6") or {}
                po = max(o.get("load_pss_sum_peak_mb") or 0, o.get("rest_pss_sum_peak_mb") or 0)
                pn = max(n.get("load_pss_sum_peak_mb") or 0, n.get("rest_pss_sum_peak_mb") or 0)
                for k, a, b in (("load", o.get("load_s"), n.get("load_s")), ("select", o.get("select_s"), n.get("select_s")),
                                ("pss", po, pn), ("hwm", o.get("vmhwm_end_mb"), n.get("vmhwm_end_mb"))):
                    if a is not None and b is not None:
                        agg[k].append((a, b))
                L.append(f"| {c[:12]} | {sc} | {rec.get('map_mb')} | {o.get('load_s')} → {n.get('load_s')} | "
                         f"{o.get('select_s')} → {n.get('select_s')} | {po} → {pn} | {o.get('vmhwm_end_mb')} → "
                         f"{n.get('vmhwm_end_mb')} | {'yes' if o.get('equal') and n.get('equal') else '**no**'} |")
        L.append("")
        for k, label in (("pss", "peak PSS MB"), ("hwm", "VmHWM MB"), ("load", "map load s"), ("select", "selection s")):
            if agg[k]:
                L.append(f"- {label}: median {statistics.median(a for a, _ in agg[k]):,.1f} → "
                         f"{statistics.median(b for _, b in agg[k]):,.1f}; max {max(a for a, _ in agg[k]):,.1f} → "
                         f"{max(b for _, b in agg[k]):,.1f} ({len(agg[k])} selections)")
    # ---------------------------------------------------------------- largest increases (development pairs)
    L += ["", "## Per fix: the 5 development pairs with the largest increase in tests selected", "",
          "From `v26_explain.py` (its pick rule is fixed in the script: B1 development projects only, the increase "
          "over off in selected tests, the larger of the pair's scenarios). The reason is the tool's own: its "
          "full-suite reason when it runs everything, otherwise its impact report (edited functions, import-time "
          "values that changed, the tests that depend on it) and the order-in-file count. Each pair is selected "
          "again for this; \"same as Track C\" says whether that gave Track C's selection.", ""]
    import v26_explain as X
    ex = V.jl(os.path.join(X.out_dir(), "picks.json"))
    if not ex:
        L.append("Not picked yet (`v26_explain.py pick` runs when Track C's records are in).")
    else:
        L.append(f"Picked {ex.get('written')} from the records then measured; pairs with any increase: "
                 + ", ".join(f"{c} {n}" for c, n in ex.get("pairs_with_an_increase", {}).items()) + ".")
        gate["largest_increases"] = {}
        f3v = V.jl(os.path.join(V.OUTR, "f3_version.json"))
        for c in FIX_ROWS:
            ps = ex["picks"].get(c) or []
            L += ["", f"**{c}** ({WHAT[c]})" + ("" if ps else ": no development pair selects more tests than off.")]
            out = []
            for p in ps:
                e = V.jl(os.path.join(X.out_dir(), p["project"], f"{p['id'][:12]}-{p['scenario']}.json"))
                acc = ((e or {}).get("configs") or {}).get(c) or {}
                why = acc.get("reason") or "; ".join(x.strip(" -") for x in (acc.get("impact_report") or [])[1:]) or (
                    "not explained yet" if not acc else "(no report)")
                if acc.get("order_in_file"):
                    why += f"; order in file: {acc['order_in_file'].get('tests_added')} tests added in " \
                           f"{acc['order_in_file'].get('files')} files"
                if acc.get("import_keys_added_vs_off"):
                    why += "; import-time values changed only with the fix: " + ", ".join(
                        f"`{k}`" for k in acc["import_keys_added_vs_off"][:6]) + (
                        f" (+{len(acc['import_keys_added_vs_off']) - 6})" if len(acc["import_keys_added_vs_off"]) > 6 else "")
                add = acc.get("added_vs_off")
                if isinstance(add, dict) and add.get("tests"):
                    why += f"; added over off: {add['tests']} tests in {add['files']} files (" + ", ".join(
                        f"{f} {n}" for f, n in add.get("top_files", [])[:3]) + ")"
                elif add:
                    why += f"; added over off: {add}"
                same = acc.get("equal_track_c")
                L.append(f"- {p['project']} {p['id'][:12]} {p['scenario']}: {p['off_selected']} → {p['selected']} "
                         f"(+{p['increase']}). {why}" + ("" if same in (None, True) else " (**not the same as Track C**)")
                         + (f" [explained at src {e.get('src_head')}]" if e and e.get("src_head") else ""))
                out.append({**p, "reason": why, "same_as_track_c": same})
                # (user, 2026-12-17) for F3: where the pair's __version__ comes from (v26_f3version.py)
                fv = ((f3v or {}).get("largest_increase_pairs") or {}).get(f"{p['project']} {p['id'][:12]}")
                if c in ("F3", "default") and fv:
                    L.append(f"  - `__version__`: {fv['source']} file"
                             + (f" ({fv['tracked_assignments'][0]})" if fv["tracked_assignments"] else "")
                             + ("; the pair's own diff changes it (" + " → ".join(fv["diff_changes_version"][:2]) + ")"
                                if fv["diff_changes_version"] else "; the pair's diff does not change it"))
            gate["largest_increases"][c] = out
        if f3v:
            L += ["", "**F3: pairs per B1 project whose `__version__` changes** (`v26_f3version.py`, "
                  "results/v26/f3_version.json): F3 compares a changed `__version__` / the pair's diff changes a tracked "
                  "`__version__` assignment, of the project's measured pairs; and the pairs in which F3 compares another "
                  "changed value that carries a version (`__git_revision__`, `__version_info__`, `__version_tuple__`, "
                  "`__display_version__`).", "",
                  "| Project | Pairs | F3 compares a changed `__version__` | Diff changes a tracked assignment | "
                  "F3 compares another changed version value |",
                  "|---|---|---|---|---|"]
            for pn, v in f3v["per_project"].items():
                ov = v.get("f3_other_version_values") or {}
                L.append(f"| {pn} | {v['pairs']} | {v['f3_compares_changed_version']} | "
                         f"{v['diff_changes_version_assignment']} | "
                         + ("; ".join(f"`{d}` {len(ps)}" for d, ps in ov.items()) or "0") + " |")
    os.makedirs(V.OUTR, exist_ok=True)
    json.dump(gate, open(out_json + ".new", "w"), indent=1, default=str)
    os.replace(out_json + ".new", out_json)
    open(out_md + ".new", "w").write("\n".join(L) + "\n")
    os.replace(out_md + ".new", out_md)
    print("written", out_md)


if __name__ == "__main__":
    import sys as _sys
    _w = [x.split("=", 1)[1] for x in _sys.argv[1:] if x.startswith("--without=")]
    write(preliminary="--preliminary" in _sys.argv[1:], without=tuple(_w[0].split(",")) if _w else ())
