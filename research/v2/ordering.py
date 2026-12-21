"""ordering.py (user, 2026-12-21; PLAN.md section 13): failure-first ordering of each tool's stored selection.
Exploratory, added after the main results were seen. Stored data only: no test runs, no change under src.

Cases: the counted breaking cases of B1 S, B1b R, B3 A and held-out (stats_ab's case list with the v2.6.0 row set, as
sim10.py). Per case and tool: the stored selection (v2.6.0 and v2.6.0+order: Track E's selections_rerun; the others:
the benchmark's stored selections; a full-suite or not-valid entry is the full suite, marked), the plain run's
per-test base durations (base_outcomes.json beside the stored selections), the failing tests a tool catches (the case's
failing tests minus the tool's missed_visible; original rule beside: minus missed), and for O2 the design audit's
per-test counts (design_audit.py side files: changed functions and keys reached, own-body flag).

  python ordering.py smoke         5 B1 cases, every tool and ordering, the per-test order of the first printed
  python ordering.py all           every case -> results/stats/ordering.json and results/stats/ORDERING.md

Positions: a failing entry with "::" is reached when that test is reached; a file-level entry (no "::") when the first
selected test of that file is reached; a caught entry no selected test reaches (a collection-level catch) counts at
time 0 of the run. T1 = summed base durations up to and including the first failing entry reached, over the full
suite's test time (the universe's summed base durations, the run-all entry's test_s). Selection time not included.
"""
from __future__ import annotations

import collections
import json
import math
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_checks as PC  # noqa: E402
import stats_ab as SA  # noqa: E402

W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
RES = SA.RES
OUT = os.path.join(RES, "stats")
# the PC's audit side files, then the cloud units' (pulled to W/design_audit_cloud/<unit>, user 2026-12-21)
import glob as _glob  # noqa: E402
DA = [os.path.join(W, "design_audit")] + sorted(_glob.glob(os.path.join(W, "design_audit_cloud", "*")))
# held-out O2 side files: their own folder (user, 2026-12-21 ~05:55Z; design_audit.py HOUTW)
HO = os.path.join(W, "ordering_heldout")
BUDGETS = (0.01, 0.05, 0.10, 0.25)
BENCHES = ("B1", "B1b", "B3", "held-out")
TOOLS = ("v2.6.0", "v2.6.0+order", "testmon", "namerts", "ekstap", "traditional", "full")
ORDS = ("O0", "O1", "O2", "OR")
BKEY = {"B1": "b1", "B1b": "b1b", "B3": "b3", "held-out": "heldout"}
LABEL = "Exploratory, added after the main results were seen (PLAN.md section 13)."


def jl(p):
    try:
        return json.load(open(p))
    except Exception:  # noqa: BLE001
        return None


def cases():
    PC.with_rowset("v2.6.0")
    cs, _ = SA.load("v2.6.0")
    return [c for c in cs if c.get("breaking") and c["bench"] in BENCHES]


_ORDER_ROWS: dict = {}


def order_sel(c):
    """v2.6.0+order's stored selection (Track E's order-in-file rows)."""
    b = BKEY[c["bench"]]
    p = {"b1": os.path.join(RES, "b1", c["project"], "rerun-v2.6.0-orderinfile", "rows.jsonl"),
         "heldout": os.path.join(RES, "heldout", "b1", c["project"], "rerun-v2.6.0-orderinfile", "rows.jsonl"),
         "b1b": os.path.join(RES, "b1b", "rerun-v2.6.0-orderinfile", "rows.jsonl"),
         "b3": os.path.join(RES, "b3", "rerun-v2.6.0-orderinfile", "rows.jsonl")}[b]
    if p not in _ORDER_ROWS:
        _ORDER_ROWS[p] = {json.loads(l)["id"]: json.loads(l) for l in open(p) if l.strip()} if os.path.exists(p) else {}
    r = _ORDER_ROWS[p].get(c["row"]["id"])
    return r


def sel_of(rel, key):
    if not rel:
        return "missing"
    f = rel.get("file") if isinstance(rel, dict) else rel
    d = jl(f if os.path.isabs(f) else os.path.join(W, f))
    if d is None:
        return "missing"
    return d.get(key, "missing")


def base_outcomes(c):
    sc = c["row"][c["sc"]]
    f = (sc.get("selections") or {}).get("file") or (sc.get("selections_rerun") or {}).get("file")
    if not f:
        return None, None
    d = os.path.dirname(os.path.join(W, f))
    for k in range(4):
        p = os.path.join(d, "base_outcomes.json")
        if os.path.exists(p):
            return jl(p), p
        d = os.path.dirname(d)
    return None, None


def o2_side(c):
    rid = re.sub(r"[^A-Za-z0-9_.-]+", "_", c["row"]["id"]) + f"_{c['sc']}.json"
    proj = c["project"] if c["bench"] in ("B1", "held-out") else c["row"].get("repo") or c["project"]
    for root in ([HO] if c["bench"] == "held-out" else DA):
        p = os.path.join(root, BKEY[c["bench"]], proj, rid)
        if os.path.exists(p):
            return (jl(p) or {}).get("o2")
    return None


_TRACE: dict = {}


def trace_row(c):
    """The trace row (results/trace10/rows-<bench>.jsonl) of the case, or None. Held-out has none (section 9's audit
    traces held-out for O2 only)."""
    b = BKEY[c["bench"]]
    if b not in _TRACE:
        p = os.path.join(RES, "trace10", f"rows-{b}.jsonl")
        _TRACE[b] = {}
        if os.path.exists(p):
            for l in open(p):
                r = json.loads(l)
                _TRACE[b][(r["id"], r["sc"])] = r
    return _TRACE[b].get((c["row"]["id"], c["sc"]))


def _git_show(repo, commit, path):
    import subprocess
    p = subprocess.run(["git", "-C", repo, "show", f"{commit}:{path}"], capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


def map_path(c):
    """Track E's map for a B1 row (v26_rerun.py: abl251.map_of; held-out: the pair's own map)."""
    d = os.path.join(W, c["project"], "b1", c["row"]["id"][:12])
    if c["bench"] == "held-out" or c["project"] in ("sphinx", "xarray", "dask", "sqlalchemy"):
        return os.path.join(d, "covmap.json")
    if str(c["row"].get("record_s", "")).startswith("map from valuerts-v2.5"):
        return os.path.join(d, "valuerts-v2.5", "covmap.json")
    return os.path.join(d, "valuerts-v2.5.1", "covmap.json")


def changed_funcs_b1(c, cov):
    """The edited functions as the tag's _selection computes them (impact.py at proviso-v2.6.0, lines 1177-1250),
    with the parent and the change read from the project's clone instead of a worktree: the -U0 diff of the package
    files, each changed old line credited to the innermost function holding it, test-support files' functions as run by
    the map's tests, plus the by-name comparison, less docstring-only and format-only edits. The tool's code is called,
    not changed. Its count is checked against the trace row's changed_functions."""
    import subprocess
    sys.path.insert(0, os.path.expanduser("~/devmap-v26/src"))
    from dc_engine import impact as I
    row = c["row"]
    repo = os.path.join(W, c["project"], "src")
    parent, commit = row.get("parent"), row["id"]
    names = subprocess.run(["git", "-C", repo, "diff", "--name-only", "--no-renames", parent, commit],
                           capture_output=True, text=True).stdout.split()
    pk = [f for f in names if f.endswith(".py") and not I._is_test_path(f)]
    if not pk:
        return set()
    diff = subprocess.run(["git", "-C", repo, "diff", "-U0", parent, commit, "--", *pk], capture_output=True,
                          text=True).stdout
    funcs = set()
    tests = I.tests_of(cov)
    fxs = cov.get("__fixtures__") or {}
    for f, lines in I._changed_old_lines(diff).items():
        if I._is_test_path(f):
            continue
        src = _git_show(repo, parent, f) or ""
        units, _ = I._units(f, src)
        units = units or []
        for ln in lines:
            inner = [u for u in units if u[1] <= ln <= u[2]]
            best = min(inner, key=lambda u: u[2] - u[1]) if inner else None
            if best is not None and best[3]:
                funcs.add((f, best[1]))
                continue
            if I._is_test_support(f):
                funcs |= {tuple(x) for v in tests.values() for x in v.get("funcs", []) if x[0] == f} | \
                    {tuple(x) for r in fxs.values() for x in (r.get("funcs") or []) if x[0] == f}
        cur = _git_show(repo, commit, f)
        if cur is not None:
            funcs |= I._changed_by_name(f, src, cur)
    drop = set()
    for f in {f for f, _ in funcs}:
        old, new = I._func_code(_git_show(repo, parent, f) or ""), I._func_code(_git_show(repo, commit, f) or "")
        by_start = {v[0]: (key, v) for key, v in old.items()}
        n_old = collections.Counter(q for q, _ in old)
        n_new = collections.Counter(q for q, _ in new)
        for g, ln in funcs:
            if g == f and ln in by_start:
                key, (_, code, full) = by_start[ln]
                if n_old[key[0]] == n_new[key[0]] and key in new and new[key][1] == code:
                    drop.add((g, ln))
    return {(p, int(l)) for p, l in funcs - drop}


def o2_from_trace(c, cov=None):
    """O2's per-test counts from stored data when section 9's audit has not reached the case (user, 2026-12-21:
    "reads the stored selections, base durations, failing tests and trace rows directly"): changed functions in the
    test's own record (own) and in the records of its fixtures (linked), from the stored map; changed import-time
    keys: the trace row's keys, counted for a test whose trace reasons include "import" (the trace does not keep which
    key each test reads, so every such test is given all of them; the audit's exact count replaces this when it is
    there). A test with neither a "func" nor an "import" reason scores 0. Returns {test: [n_funcs, n_keys, own]}."""
    tr = trace_row(c)
    if tr is None or tr.get("error") or tr.get("reproduced") is False:
        return None
    side = jl(os.path.join(W, tr["side"])) if tr.get("side") else None
    reasons = (side or {}).get("reasons") or {}
    if c["bench"] not in ("B1", "held-out"):
        return None   # B1b/B3: O2 comes from the audit's side files (section 9 pass)
    if tr.get("full"):
        # a full-suite fallback: every test is selected by the fallback, none by a changed function or key, so all
        # score 0 (PLAN 13) and O2 orders by the ties: shortest first
        return {"counts": {}, "changed": None, "changed_trace": tr.get("changed_functions"), "keys": 0, "full": True}
    if cov is None:
        cov = jl(map_path(c))
    if not cov:
        return None
    ch = changed_funcs_b1(c, cov)
    if len(ch) != tr.get("changed_functions"):
        return None   # not the trace's set: no trace-based O2 (the audit's exact counts fill it)
    fxs = cov.get("__fixtures__") or {}
    nk = len(tr.get("keys") or [])
    out = {}
    for t, why in reasons.items():
        rec = cov.get(t) or {}
        own = {(p, int(l)) for p, l in rec.get("funcs") or []} & ch
        linked = set()
        for fx in rec.get("fx") or []:
            linked |= {(p, int(l)) for p, l in (fxs.get(fx) or {}).get("funcs") or []} & ch
        nf = len(own | linked) if "func" in why else 0
        out[t] = [nf, nk if "import" in why else 0, bool(own) and "func" in why]
    return {"counts": out, "changed": len(ch), "changed_trace": tr.get("changed_functions"), "keys": nk}


def tool_lists(c, U):
    """tool -> (ordered-agnostic set of selected tests, marks)."""
    sc = c["row"][c["sc"]]
    tools = sc.get("tools") or {}
    out = {}
    v = sel_of(sc.get("selections_rerun"), "v2.6.0")
    out["v2.6.0"] = v
    orow = order_sel(c)
    out["v2.6.0+order"] = sel_of(((orow or {}).get(c["sc"]) or {}).get("selections_rerun"), "v2.6.0+order") \
        if orow else "missing"
    if out["v2.6.0+order"] == "missing":
        out["v2.6.0+order"] = sel_of(sc.get("selections_rerun"), "v2.6.0+order")
    for t in ("testmon", "namerts", "ekstap", "traditional"):
        x = sel_of(sc.get("selections"), t)
        if t == "testmon" and isinstance(x, list):
            x = x + list(sel_of(sc.get("selections"), "testmon_always_added") or [])
        e = tools.get(t)
        if not isinstance(e, dict) or any(k in e for k in ("error", "not_valid", "not_run", "skipped")):
            x = ("invalid", x)
        out[t] = x
    out["full"] = None
    files = collections.defaultdict(list)
    for t in U:
        files[t.split("::", 1)[0]].append(t)
    res = {}
    for t, x in out.items():
        mark = None
        if isinstance(x, tuple):
            mark, x = "not valid: full suite", None
        if x == "missing":
            mark, x = "selection missing: full suite", None
        if x is None:
            res[t] = (list(U), mark or ("full suite" if t != "full" else None))
            continue
        s = set()
        for n in x:
            if "::" in n:
                s.add(n)
            else:
                s |= set(files.get(n, ()))
        res[t] = ([n for n in U if n in s] + sorted(n for n in s if n not in set(U)), mark)
    return res


def caught(c, tool):
    sc = c["row"][c["sc"]]
    fail = list(sc.get("failing") or [])
    if tool == "full":
        return fail, fail
    key = {"v2.6.0": "proviso", "v2.6.0+order": "proviso"}.get(tool, tool)
    if tool == "v2.6.0+order":
        orow = order_sel(c)
        e = (((orow or {}).get(c["sc"]) or {}).get("tools") or {}).get("proviso") or {}
    else:
        e = (sc.get("tools") or {}).get(key) or {}
    mv, mo = set(e.get("missed_visible") or []), set(e.get("missed") or [])
    if not e or any(k in e for k in ("error", "not_valid", "not_run", "skipped")):
        return fail, fail   # the full suite for this purpose
    return [f for f in fail if f not in mv], [f for f in fail if f not in mo]


def order(sel, ordering, dur, gran, o2=None, fail=()):
    pos = {n: i for i, n in enumerate(sel)}
    files = collections.OrderedDict()
    for n in sel:
        files.setdefault(n.split("::", 1)[0], []).append(n)
    ffiles = {f.split("::", 1)[0] for f in fail}
    positive = [d for d in dur.values() if d and d > 0]
    dmin = min(positive) if positive else 1e-6

    def d(n):
        x = dur.get(n)
        return x if x and x > 0 else dmin

    def key(n):
        if ordering == "O1":
            return (d(n), pos[n])
        if ordering == "O2":
            nf, nk, own = (o2 or {}).get(n, (0, 0, False))
            return (-(nf + nk) / d(n), 0 if own else 1, d(n), pos[n])
        if ordering == "OR":
            return (0 if n in fail or n.split("::", 1)[0] in ffiles else 1, pos[n])
        return (pos[n],)
    if ordering == "O0":
        return list(sel)
    if gran == "test" and ordering == "OR":
        # PLAN 13 "a failing test first": the failing entries (a failing test; a test of a file that fails as a whole)
        # first, the shortest of them first; then collection order
        whole = {f for f in fail if "::" not in f}
        hit = lambda n: n in fail or n.split("::", 1)[0] in whole
        return sorted(sel, key=lambda n: (0, d(n), pos[n]) if hit(n) else (1, 0, pos[n]))
    if gran == "test":
        return sorted(sel, key=key)
    fk = {f: min(key(n) for n in ns) for f, ns in files.items()}
    return [n for f in sorted(files, key=lambda f: fk[f]) for n in files[f]]


def t1(seq, dur, fails, total):
    if not fails:
        return None
    fs = set(fails)
    ffiles = {f for f in fs if "::" not in f}
    reach = set()
    acc = 0.0
    for n in seq:
        acc += dur.get(n) or 0.0
        if n in fs or n.split("::", 1)[0] in ffiles:
            return acc / total
        reach.add(n)
    return 0.0   # caught at collection, before any test (see the docstring)


def measure(c):
    base, bp = base_outcomes(c)
    if not base:
        return {"error": "no base outcomes"}
    dur = {n: v[1] for n, v in base.items()}
    U = list(base.keys())
    tools = (c["row"][c["sc"]].get("tools") or {})
    ra = tools.get("run_all") or {}
    total = ra.get("test_s") or sum(dur.get(n) or 0 for n in U) or 1e-9
    lists = tool_lists(c, U)
    o2, o2src = o2_side(c), "audit"
    if o2 is None:
        t2 = o2_from_trace(c)
        o2, o2src = (t2["counts"], {"trace": {k: v for k, v in t2.items() if k != "counts"}}) if t2 else (None, None)
    out = {"bench": c["bench"], "project": c["project"], "id": c["row"]["id"], "sc": c["sc"], "total_s": total,
           "o2_available": o2 is not None, "o2_source": o2src, "tools": {}}
    for t, (sel, mark) in lists.items():
        fv, fo = caught(c, t)
        ent = {"mark": mark, "selected": len(sel), "caught_visible": len(fv), "caught_original": len(fo), "orders": {}}
        for o in ORDS:
            if o == "O2" and t not in ("v2.6.0", "v2.6.0+order"):
                continue
            if o == "O2" and o2 is None:
                continue
            for g in ("file", "test"):
                seq = order(sel, o, dur, g, {k: tuple(v) for k, v in (o2 or {}).items()}, fv if o == "OR" else ())
                tv, to = t1(seq, dur, fv, total), t1(seq, dur, fo, total)
                ent["orders"][f"{o}/{g}"] = {"T1": tv, "T1_original": to,
                                             "D": {str(b): (tv is not None and tv <= b) for b in BUDGETS}}
        out["tools"][t] = ent
    out["_seq_example"] = None
    return out


def mcnemar(pairs):
    from scipy.stats import binomtest
    b = sum(1 for x, y in pairs if x and not y)
    c = sum(1 for x, y in pairs if y and not x)
    p = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
    return {"v_only": b, "t_only": c, "n": len(pairs), "p": p}


def holm(ps):
    order_ = sorted(ps, key=lambda k: ps[k])
    m, out, run = len(ps), {}, 0.0
    for i, k in enumerate(order_):
        run = max(run, min(1.0, (m - i) * ps[k]))
        out[k] = run
    return out


def report(rows):
    lines = ["# Failure-first ordering", "", f"**{LABEL}** Stored data only; no test runs. Selection seconds are not "
             "included in any time below.", "",
             "Ordering does not reduce the time needed to confirm that a change breaks nothing; that cost is the "
             "test-time share already reported.", ""]
    primary = {}
    for b in BENCHES:
        rs = [r for r in rows if r.get("bench") == b and "tools" in r]
        if not rs:
            continue
        lines += [f"## {b} ({len(rs)} breaking cases)", "",
                  "| tool | ordering | D 1% | D 5% | D 10% | D 25% | T1 median | T1 mean | not detected |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for t in TOOLS:
            for o in ORDS:
                for g in ("file", "test"):
                    k = f"{o}/{g}"
                    vals = [r["tools"][t]["orders"][k] for r in rs if t in r["tools"] and k in r["tools"][t]["orders"]]
                    if not vals:
                        continue
                    n = len(vals)
                    det = [v["T1"] for v in vals if v["T1"] is not None]
                    ds = [sum(1 for v in vals if v["D"][str(bb)]) for bb in BUDGETS]
                    cell = lambda x: f"{x} ({100 * x / n:.0f}%)"
                    med = f"{100 * statistics.median(det):.1f}%" if det else "-"
                    mean = f"{100 * statistics.mean(det):.1f}%" if det else "-"
                    gl = "" if g == "file" else " (tests)"
                    lines.append(f"| {t} | {o}{gl} | " + " | ".join(cell(x) for x in ds) + f" | {med} | {mean} | {n - len(det)} of {n} |")
        lines.append("")
        pairs = []
        for r in rs:
            v = r["tools"].get("v2.6.0", {}).get("orders", {}).get("O2/file")
            t = r["tools"].get("testmon", {}).get("orders", {}).get("O1/file")
            if v and t:
                pairs.append((v["D"]["0.05"], t["D"]["0.05"]))
        if pairs:
            primary[b] = mcnemar(pairs)
    hp = holm({b: v["p"] for b, v in primary.items()})
    lines += ["## Primary comparison", "", "ValueRTS v2.6.0 default with O2 against testmon with O1, whole test files "
              "ordered, detected within 5% of the full suite's test time. Exact McNemar per benchmark, Holm over the "
              "four benchmarks.", "", "| benchmark | cases | ValueRTS only | testmon only | p | Holm p |",
              "|---|---|---|---|---|---|"]
    for b, v in primary.items():
        lines.append(f"| {b} | {v['n']} | {v['v_only']} | {v['t_only']} | {v['p']:.4g} | {hp[b]:.4g} |")
    lines += ["", "O2 for testmon: testmon's stored data keeps its selected test ids only, not the changed blocks each "
              "test depends on, so O2 is not computed for testmon.", ""]
    return "\n".join(lines), {b: {**v, "holm_p": hp[b]} for b, v in primary.items()}


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("smoke", "all", "checkfuncs"):
        sys.exit(__doc__)
    cs = cases()
    if a[0] == "checkfuncs":
        # the edited-function sets rebuilt from git against the trace's count, every traced B1 breaking case that
        # reached the function step (not a full-suite fallback); a case whose count differs gets no trace-based O2
        n = ok = 0
        bad = []
        for c in cs:
            tr = trace_row(c) if c["bench"] == "B1" else None
            if not tr or tr.get("full") or tr.get("error") or tr.get("reproduced") is False:
                continue
            cov = jl(map_path(c))
            if not cov:
                bad.append((c["project"], c["row"]["id"][:12], "no map")); n += 1; continue
            k = len(changed_funcs_b1(c, cov))
            n += 1
            if k == tr.get("changed_functions"):
                ok += 1
            else:
                bad.append((c["project"], c["row"]["id"][:12], k, tr.get("changed_functions")))
        print(f"edited functions rebuilt: {ok} of {n} equal to the trace's count")
        for b in bad:
            print("  differs:", b)
        return
    if a[0] == "smoke":
        # the first 5 B1 breaking cases (stats_ab's order) whose trace row is reproduced and not a full-suite fallback,
        # so that O2 has scores to order by
        pick = []
        for c in cs:
            tr = trace_row(c) if c["bench"] == "B1" else None
            if tr and not tr.get("full") and not tr.get("error") and tr.get("reproduced") is not False:
                pick.append(c)
            if len(pick) == 5:
                break
        cs = pick
        rows = [measure(c) for c in cs]
        for r in rows:
            print(json.dumps({k: v for k, v in r.items() if k != "tools"}))
            for t, e in (r.get("tools") or {}).items():
                print("  ", t, e["mark"], e["selected"], "caught", e["caught_visible"],
                      {k: (None if v["T1"] is None else round(v["T1"], 4)) for k, v in e["orders"].items()})
        if cs:
            c = cs[0]
            base, _ = base_outcomes(c)
            dur = {n: v[1] for n, v in base.items()}
            lists = tool_lists(c, list(base))
            o2 = o2_side(c) or (o2_from_trace(c) or {}).get("counts") or {}
            o2 = {k: tuple(v) for k, v in o2.items()}
            fv, _ = caught(c, "v2.6.0")
            ff = {f.split("::", 1)[0] for f in fv if "::" not in f}
            print("\nper-test order, case", c["row"]["id"], "tool v2.6.0, O2, tests; failing:", fv)
            print("   # F [changed funcs, changed keys, own] base_s score test")
            dmin = min([v[1] for v in base.values() if v[1] and v[1] > 0] or [1e-6])
            for i, n in enumerate(order(lists["v2.6.0"][0], "O2", dur, "test", o2)):
                nf, nk, own = o2.get(n, (0, 0, False))
                d = dur.get(n) if dur.get(n) and dur.get(n) > 0 else dmin
                fl = "F" if n in fv or n.split("::", 1)[0] in ff else " "
                print(f"{i + 1:4d} {fl} {[nf, nk, own]} {d:.4f} {(nf + nk) / d:.1f} {n}")
        return
    rows = [dict(measure(c), bench=c["bench"]) for c in cs]
    text, prim = report(rows)
    os.makedirs(OUT, exist_ok=True)
    json.dump({"plan": "PLAN.md 13", "cases": rows, "primary": prim}, open(os.path.join(OUT, "ordering.json.new"), "w"),
              default=str)
    os.replace(os.path.join(OUT, "ordering.json.new"), os.path.join(OUT, "ordering.json"))
    open(os.path.join(OUT, "ORDERING.md"), "w").write(text)


if __name__ == "__main__":
    main()
