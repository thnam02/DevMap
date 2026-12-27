"""(user, 2026-12-19) PLAN.md section 8 (and 8a), Part 2: one cause for every incomplete case, every tool, every
benchmark. Stored data only: rows, Track E rows, the stored diagnoses (read only); no tool or test is run.

Incomplete case: (tool, benchmark, pair-scenario) with an unselected confirmed failing test under the visible rule.
Tools: ValueRTS v2.6.0 default (Track E rows), testmon, NameRTS, EkstaP (v2.5.1 rows). Benchmarks: B1 (S, F),
held-out (S, F), B1b (R), B3 (A, counted cases).

  python stats_causes.py run     -> results/stats/explore_part8_causes.json
  python stats_causes.py write   -> results/stats/CAUSES_ALL_TOOLS.md
"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stats_ab as SA  # noqa: E402

OUT, RES, W = SA.OUT, SA.RES, SA.W
JS = os.path.join(OUT, "explore_part8_causes.json")
MD = os.path.join(OUT, "CAUSES_ALL_TOOLS.md")

IMP, DATA, WITHIN, ACROSS = ("import-time value", "file read as data", "state shared within a test file",
                             "state shared across test files")
REM, COLL, TOOL, ND = ("removed or renamed name", "file that fails to import or collect", "tool-specific",
                       "not diagnosed")
# (user, 2026-12-24; PLAN.md 15) NameRTS and EkstaP only, checked before every other rule, the whole case: every missed
# failing test is a non-Python item (its file part does not end in .py), which their test-file heuristic never holds
# (NameRTS f1acdae src/utils.py 124-160, src/framework.py 40 and 383)
NONPY = "failing test is not a Python test file, which the tool does not treat as a test"
NONPY_TOOLS = ("namerts", "ekstap")
ORDER = [NONPY, IMP, DATA, WITHIN, ACROSS, REM, COLL, TOOL, ND]


def nonpy(t):
    return not t.split("::", 1)[0].endswith(".py")
TOOLS = [("proviso", "ValueRTS v2.6.0"), ("testmon", "testmon"), ("namerts", "NameRTS"), ("ekstap", "EkstaP")]
BENCH = {"B1": "b1", "held-out": "heldout", "B1b": "b1b", "B3": "b3"}

SD_TM = {"not linked: an earlier test of the same file ran the changed code in the recording (cache)": (WITHIN, None),
         "not linked: no test of its file ran the changed code before it": (TOOL, "testmon: no record holds the changed block"),
         "not linked: the test reads source files as text and runs none of their code": (DATA, None),
         "no record for the test in testmon's database": (COLL, None)}
SD_VR = {"test file fails to import or collect (a file-level id)": (COLL, None),
         "its own record has a changed function": (TOOL, "ValueRTS: not traced")}
TW_VR = {"shared build, marked": (ACROSS, None), "shared build, unmarked": (ACROSS, None),
         "cross-file state": (ACROSS, None), "name lookup": (TOOL, "ValueRTS: name lookup")}
MD_TOOL = {"ValueRTS": "proviso", "testmon": "testmon", "NameRTS": "namerts", "EkstaP": "ekstap"}


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sd_vr(label):
    if label.startswith("cache:"):
        return WITHIN, None
    if label.startswith("not linked;"):
        return TOOL, "ValueRTS: not linked"
    return SD_VR.get(label, (ND, None))


# ======================================================================================================= rows
_RR = {}


def rerun_row(c, d):
    import v26_report as VR
    b = BENCH[c["bench"]]
    key = (b, c["project"], d)
    if key not in _RR:
        try:
            _RR[key] = VR.reruns(b, c["project"], d)
        except FileNotFoundError:
            _RR[key] = {}
    return _RR[key].get(c["id"])


def scs(c):
    return {"B1": ("S", "F"), "held-out": ("S", "F"), "B1b": ("R",), "B3": ("A",)}[c["bench"]]


def missed(c, row, sc, tool):
    """(visible missed list, original missed list) or None when the tool has no result."""
    if row is None:
        return None
    if c["bench"] == "B3":
        import visible as VIS
        e = ((row.get("A") or {}).get("tools") or {}).get(tool)
        if not isinstance(e, dict) or "error" in e or e.get("did_not_run"):
            return None
        try:
            mv = VIS.b3_missed_visible(row, tool)
        except Exception:  # noqa: BLE001
            mv = e.get("missed_visible")
        if mv is None and e.get("selected") == 0:
            # (user, 2026-12-24) a tool that selected nothing misses every failing test: b3_missed_visible returns
            # None for a session-level case (the b3 summary is the score), which was read as no miss
            mv = list((row.get("A") or {}).get("failing") or e.get("missed") or [])
        return list(mv or []), list(e.get("missed") or [])
    e = SA._entry({"row": row}, sc, tool)
    if not e or "missed_visible" not in e:
        return None
    return list(e.get("missed_visible") or []), list(e.get("missed") or [])


# =================================================================================================== evidence
def stored():
    sd = json.load(open(os.path.join(RES, "fix_estimate", "sympy_diag.json")))
    tw = json.load(open(os.path.join(RES, "b3", "testmon_why.json")))["cases"]
    md = json.load(open(os.path.join(RES, "b3", "miss_diagnosis_b3.json")))
    nv = json.load(open(os.path.join(RES, "namerts_verify.json")))
    mc = {}
    for f in glob.glob(os.path.join(W, "*", "misscause", "*.json")):
        d = json.load(open(f))
        mc[(d["kind"], d["project"] if d["kind"] == "b1" else None, d["id"][:12] if d["kind"] == "b1" else d["id"])] = d
    nvw = {}
    for proj, P in nv["projects"].items():
        for m in P.get("misses", []):
            if m.get("why"):
                nvw[(proj, m["commit"], m["scenario"], m["test"])] = m["why"]["kind"]
    return {"sd_tm": {x["case"]: x for x in sd["testmon"]}, "sd_vr": {x["case"]: x for x in sd["valuerts"]},
            "tw": tw, "md": {x["case"]: x for x in md}, "mc": mc, "nvw": nvw}


_CHG = {}


def changed_names(c):
    """Names the pair removes or renames (import_split.classify): removed, removed_args, changed_names."""
    k = (c["bench"], c["id"])
    if k in _CHG:
        return _CHG[k]
    import import_split as IS
    names = set()
    try:
        if c["bench"] == "B1":
            import b1
            import pipeline as PL
            b1.use(c["project"])
            repo, pkg = os.path.join(PL.WORK, "src"), PL.CFG["pkg"]
            r = c["row"]
            ns = IS.git(repo, "diff", "--name-only", "--no-renames", r["parent"], r["id"]).stdout.decode().split()
            files = {f: (IS.show(repo, r["parent"], f), IS.show(repo, r["id"], f)) for f in ns if IS.in_pkg(f, pkg)}
            cl = IS.classify(files, pkg)
        elif c["bench"] == "B1b":
            if "b1b" not in _CHG:
                _CHG["b1b"] = {r["id"]: (files, pkg) for _, r, files, pkg, err in IS.b1b_changes()}
            files, pkg = _CHG["b1b"].get(c["id"], ({}, ""))
            cl = IS.classify(files, pkg) if files else {}
        else:
            cl = {}
        names = set(cl.get("removed", [])) | set(cl.get("removed_args", [])) | set(cl.get("changed_names", []))
    except Exception as e:  # noqa: BLE001
        names = {"__error__: " + str(e)[:100]}
    _CHG[k] = names
    return names


NAME_RE = [re.compile(r"cannot import name '([^']+)'"), re.compile(r"has no attribute '([^']+)'"),
           re.compile(r"name '([^']+)' is not defined")]


def per_test(c, sc, tool, tests, ev):
    """Rule 2 (MISS_CAUSES evidence) for B1 S and B1b R: {test: (cause, name, source)}."""
    out = {}
    if not ((c["bench"] == "B1" and sc == "S") or c["bench"] == "B1b") or tool == "proviso":
        return out
    key = ("b1", c["project"], c["id"][:12]) if c["bench"] == "B1" else ("b1b", None, c["id"])
    d = ev["mc"].get(key)
    if not d:
        return out
    vr = d.get("valuerts") or {}
    rr = d.get("rerun") or {}
    for t in tests:
        if tool not in (d.get("missed") or {}).get(t, []):
            continue
        f = t.split("::", 1)[0]
        fi = (rr.get("files") or {}).get(f) or {}
        msg = ((rr.get("tests") or {}).get(t) or {}).get("message") or fi.get("error") or ""
        if fi.get("failed_to_collect"):
            out[t] = (COLL, None, "MISS_CAUSES: whole file failed to import or collect")
            continue
        hit = {m.group(1) for rx in NAME_RE for m in rx.finditer(msg)}
        if hit:
            rem = changed_names(c)
            both = sorted(x for x in hit if x in rem or x.rsplit(".", 1)[-1] in rem)
            if both:
                out[t] = (REM, None, f"MISS_CAUSES message names {', '.join(both)}, which the pair removes or renames")
                continue
        if vr.get("import_state_changed") and not vr.get("changed_functions"):
            out[t] = (IMP, None, "MISS_CAUSES: ValueRTS's view lists import-time values and no changed function")
            continue
        if vr.get("full") and "configuration" in str(vr.get("reason") or ""):
            out[t] = (TOOL, f"{dict(TOOLS)[tool]}: does not track pytest's configuration",
                      f"MISS_CAUSES: ValueRTS ran the full suite ({vr.get('reason')})")
            continue
    return out


def case_counts(c, sc, tool, mv, ev):
    """Stored case-level counts (rule 1) as [(cause, name, n, source)], then per-test evidence; the rest not diagnosed."""
    n = len(mv)
    got, left = [], n
    if tool in NONPY_TOOLS and n and all(nonpy(t) for t in mv):
        return [(NONPY, None, n, "PLAN.md 15: every missed failing test is a non-Python item")]
    if c["bench"] == "B3" and c["row"].get("collect_failure") == "session":
        # (user, 2026-12-24; PLAN.md 15a) the patched package does not import: every test file fails to collect
        return [(COLL, None, n, "B3 row: session-level collection failure caused by the patch (b3.py causal rule)")]
    if c["bench"] == "B3":
        cid = c["id"]
        src = []
        if tool == "testmon" and cid in ev["sd_tm"]:
            src = [(SD_TM.get(k, (ND, None)), v, "sympy_diag.json (testmon)") for k, v in ev["sd_tm"][cid]["cause_counts"].items()]
        elif tool == "proviso" and cid in ev["sd_vr"]:
            src = [(sd_vr(k), v, "sympy_diag.json (ValueRTS, an earlier version's misses)")
                   for k, v in ev["sd_vr"][cid]["cause_counts"].items()]
        elif tool == "proviso" and cid in ev["tw"]:
            src = [(TW_VR.get(k, (ND, None)), v, "testmon_why.json (ValueRTS, an earlier version's misses)")
                   for k, v in (ev["tw"][cid].get("causes") or {}).items() if v]
        if not src and cid in ev["md"]:
            x = ev["md"][cid]
            lab = {v: k for k, v in MD_TOOL.items()}[tool]
            sb = ((x.get("per_tool") or {}).get(lab) or {}).get("shared_build") or 0
            if sb:
                mfiles = {t.split("::", 1)[0] for t in mv}
                hfiles = {h.split("::", 1)[0] for g in x.get("groups") or [] for h in g.get("holders") or []}
                cause = WITHIN if hfiles and hfiles <= mfiles and len(mfiles) == 1 else ACROSS
                src = [((cause, None), sb, "miss_diagnosis_b3.json (shared build; holders' files against the missed tests')")]
        for (cause, name), v, s in src:
            k = min(v, left)
            if k > 0:
                got.append((cause, name, k, s))
                left -= k
    elif tool == "proviso" and c["bench"] == "B1" and c["id"].startswith("b0c50ba7bc") and sc == "F" \
            and c["project"] == "pylint":
        got.append((DATA, None, n, "MISS_DIAGNOSIS_B1.md (8a: harness scoring, the whole-file entry is cut)"))
        left = 0
    if left > 0:
        pt = per_test(c, sc, tool, mv, ev)
        agg = collections.Counter((v[0], v[1], v[2]) for v in pt.values())
        for (cause, name, s), k in agg.items():
            k = min(k, left)
            got.append((cause, name, k, s))
            left -= k
    if left > 0:
        got.append((ND, None, left, None))
    return got


def main_cause(got):
    by = collections.Counter()
    for cause, name, k, _ in got:
        by[(cause, name)] += k
    best = sorted(by.items(), key=lambda kv: (-kv[1], ORDER.index(kv[0][0])))
    return best[0][0], {f"{c}{'' if n is None else ' (' + n + ')'}": k for (c, n), k in by.items()}


# ======================================================================================================== run
def run():
    cases, _ = SA.load()
    ev = stored()
    out = {"written": now(), "cases": [], "match": collections.Counter()}
    for c in cases:
        for sc in scs(c):
            if c["bench"] != "B3" and sc not in c["row"]:
                continue
            r6 = rerun_row(c, "rerun-v2.6.0")
            r6o = rerun_row(c, "rerun-v2.6.0-orderinfile")
            m6 = missed(c, r6, sc, "proviso")
            m6o = missed(c, r6o, sc, "proviso")
            out["match"][f"{c['bench']} v2.6.0 row {'found' if r6 else 'missing'}"] += 1
            for tool, label in TOOLS:
                m = m6 if tool == "proviso" else missed(c, c["row"], sc, tool)
                if not m or not m[0]:
                    continue
                mv, mo = m
                got = case_counts(c, sc, tool, mv, ev)
                (cause, name), counts = main_cause(got)
                rec = {"bench": c["bench"], "project": c["project"], "id": c["id"], "sc": sc, "tool": tool,
                       "missed_visible": len(mv), "missed_original": len(mo), "cause": cause, "name": name,
                       "mixed": len(counts) > 1, "counts": counts, "sources": sorted({g[3] for g in got if g[3]}),
                       "tests": mv[:50],
                       "v26_complete": None if m6 is None else not m6[0],
                       "v26_order_complete": None if m6o is None else not m6o[0]}
                if c["bench"] == "B3":
                    rec["universe"] = c["row"].get("universe")
                    rec["testmon_record_s"] = c["row"].get("testmon_record_s")
                    rec["run_s"] = (c["row"].get("A") or {}).get("run_s") or c["row"].get("universe_s")
                if tool == "namerts" and c["bench"] == "B1":
                    ks = collections.Counter(ev["nvw"].get((c["project"], c["id"][:12], sc, t)) for t in mv)
                    rec["namerts_why_kind"] = {str(k): v for k, v in ks.items()}
                out["cases"].append(rec)
    out["match"] = dict(out["match"])
    print(json.dumps(out["match"]), len(out["cases"]), "incomplete cases", flush=True)
    json.dump(out, open(JS + ".new", "w"), indent=1, default=str)
    os.replace(JS + ".new", JS)


# ====================================================================================================== write
def _lab(x):
    return x["cause"] + ("" if not x["name"] else f" ({x['name']})")


def write():
    d = json.load(open(JS))
    cs = d["cases"]
    benches = ["B1", "held-out", "B1b", "B3"]
    L = ["# One cause for every incomplete case, every tool, every benchmark", "",
         f"Written {now()} by `research/v2/stats_causes.py write` from `results/stats/explore_part8_causes.json` (run "
         f"{d['written']}). PLAN.md section 8 and 8a, Part 2: **exploratory, decided after the main results were "
         "seen**; stored data only. Incomplete case: a tool's pair-scenario with an unselected confirmed failing test "
         "under the visible rule (B1 and held-out S and F, B1b R, B3 A counted). ValueRTS is v2.6.0 default (Track E); "
         "testmon, NameRTS and EkstaP are the v2.5.1 rows (NameRTS one process). One cause per case: the cause holding "
         "most of its missed tests (ties: the earlier cause in the list); mixed cases list every count.", "",
         "**As far as the stored diagnoses go** (written before Part 1's fair variant; nothing new was diagnosed).", "",
         "Causes come from the stored diagnoses only (fix_estimate/sympy_diag.json, b3/testmon_why.json, "
         "b3/miss_diagnosis_b3.json, the MISS_CAUSES records, MISS_DIAGNOSIS_B1.md), by PLAN.md 8's mapping. Stored "
         "diagnoses of ValueRTS on B3 describe an earlier version's misses; they are applied to v2.6.0's case only "
         "where v2.6.0 still misses, and capped at its missed count.", ""]
    L += ["## Tool x cause x benchmark (cases)", "",
          "| Tool | Cause | " + " | ".join(benches) + " | All |", "|---|---|" + "---|" * (len(benches) + 1)]
    for tool, label in TOOLS:
        mine = [x for x in cs if x["tool"] == tool]
        labs = sorted({_lab(x) for x in mine}, key=lambda s: (ORDER.index(next(o for o in ORDER if s.startswith(o))), s))
        for lb in labs:
            row = [sum(1 for x in mine if _lab(x) == lb and x["bench"] == b) for b in benches]
            L.append(f"| {label} | {lb} | " + " | ".join(str(v) for v in row) + f" | {sum(row)} |")
        tot = [sum(1 for x in mine if x["bench"] == b) for b in benches]
        L.append(f"| {label} | **all incomplete** | " + " | ".join(str(v) for v in tot) + f" | {sum(tot)} |")
    L += ["", "## Not diagnosed, per tool", "", "| Tool | Not diagnosed | Of incomplete cases | Mixed cases |",
          "|---|---|---|---|"]
    for tool, label in TOOLS:
        mine = [x for x in cs if x["tool"] == tool]
        L.append(f"| {label} | {sum(x['cause'] == ND for x in mine)} | {len(mine)} | {sum(x['mixed'] for x in mine)} |")
    tm3 = [x for x in cs if x["tool"] == "testmon" and x["bench"] == "B3" and x["cause"] == ND]
    est = sum((x.get("testmon_record_s") or 0) + (x.get("run_s") or 0) for x in tm3)
    L += ["", f"### The {len(tm3)} undiagnosed testmon cases on B3", "",
          "A diagnosis as FIX_ESTIMATE 1c and testmon_why.py made one, per case: the case's testmondata at the base "
          "(re-recorded if not kept), the changed blocks' fingerprints at the patched state (testmon's own "
          "`process_code`), each missed test's records against those blocks, and a rerun of the missed tests' files at "
          "the patched state for the failure message and the collection check. Not run.",
          f"Time, from the rows' own recorded times (testmon's recording plus the case's patched-state run, an upper "
          f"bound per case): {est / 3600:.1f} h on the main slice, side slice slower. Cases:", ""]
    for x in tm3:
        L.append(f"- {x['project']} `{x['id']}`: {x['missed_visible']} missed (visible), universe {x.get('universe')}, "
                 f"testmon recording {x.get('testmon_record_s')} s, run {x.get('run_s')} s")
    L += ["", "## Per cause: how many of its pair-scenarios ValueRTS v2.6.0 completes", "",
          "| Cause | Pair-scenarios with that cause (any tool) | v2.6.0 default completes | v2.6.0 + order-in-file completes |",
          "|---|---|---|---|"]
    for cause in ORDER:
        ps = {}
        for x in cs:
            if x["cause"] == cause:
                ps[(x["bench"], x["id"], x["sc"])] = x
        k6 = sum(1 for x in ps.values() if x["v26_complete"])
        ko = sum(1 for x in ps.values() if x["v26_order_complete"])
        n6 = sum(1 for x in ps.values() if x["v26_complete"] is not None)
        L.append(f"| {cause} | {len(ps)} | {k6} of {n6} | {ko} of {sum(1 for x in ps.values() if x['v26_order_complete'] is not None)} |")
    L += ["", "## Every case", ""]
    for tool, label in TOOLS:
        L += [f"### {label}", ""]
        for x in sorted((x for x in cs if x["tool"] == tool), key=lambda x: (benches.index(x["bench"]), x["project"], x["id"])):
            extra = "" if not x.get("namerts_why_kind") else "; namerts_verify why: " + ", ".join(
                f"{k} {v}" for k, v in x["namerts_why_kind"].items())
            L.append(f"- {x['bench']} {x['project']} `{x['id'][:40]}` {x['sc']}: {x['missed_visible']} missed visible "
                     f"({x['missed_original']} original) -> **{_lab(x)}**" + (" (mixed: " + ", ".join(
                         f"{k} {v}" for k, v in x["counts"].items()) + ")" if x["mixed"] else "")
                     + ("; source: " + "; ".join(x["sources"]) if x["sources"] else "") + extra)
        L.append("")
    open(MD + ".new", "w").write("\n".join(L) + "\n")
    os.replace(MD + ".new", MD)


if __name__ == "__main__":
    {"run": run, "write": write}[sys.argv[1]]()
