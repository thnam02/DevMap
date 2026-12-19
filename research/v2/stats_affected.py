"""(user, 2026-12-19) PLAN.md section 8, Part 1: affected tests against failing tests. Stored data only.

Safe by affected tests: the tool skips no test of NameRTS's SafeR reference (tests that ran a modified function, own
record or through a fixture record; classic.md's `skipped_func`, stored per row and tool). Fair variant: the same
without the skipped reference tests whose reached modified functions all compile to the same code before and after
(X3's independent check, stats_explore._verdict). Safe by failing tests: no unselected confirmed failing test (visible
rule; original beside). Rows: v2.5.1 for testmon, NameRTS, EkstaP and the traditional rule; ValueRTS v2.6.0 default
(Track E). B1 and held-out S and F, B1b R, B3 A (counted).

  python stats_affected.py fair      -> <work>/tri/part8/fair.jsonl: the fair variant's recomputation, one line per
                                        pair (resumable; side slice; maps decoded one test at a time)
  python stats_affected.py write     -> results/stats/explore_part8_affected.json, results/stats/AFFECTED_VS_FAILING.md
"""
from __future__ import annotations

import collections
import difflib
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stats_ab as SA  # noqa: E402
import stats_explore as SX  # noqa: E402
import stats_causes as SC  # noqa: E402

OUT, RES, W = SA.OUT, SA.RES, SA.W
PART = os.path.join(W, "tri", "part8", "fair.jsonl")
JS = os.path.join(OUT, "explore_part8_affected.json")
MD = os.path.join(OUT, "AFFECTED_VS_FAILING.md")
TOOLS = [("proviso", "ValueRTS v2.6.0"), ("testmon", "testmon"), ("namerts", "NameRTS"), ("ekstap", "EkstaP"),
         ("traditional", "traditional rule")]
BENCHES = ["B1", "held-out", "B1b", "B3"]


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def entry(c, sc, tool):
    """(entry, row) for the tool: ValueRTS from the v2.6.0 row, the others from the v2.5.1 row."""
    row = SC.rerun_row(c, "rerun-v2.6.0") if tool == "proviso" else c["row"]
    if row is None:
        return None, None
    e = ((row.get(sc) or {}).get("tools") or {}).get(tool)
    if not isinstance(e, dict) or "error" in e or e.get("did_not_run"):
        return None, row
    return e, row


def items():
    cases, _ = SA.load()
    for c in cases:
        for sc in SC.scs(c):
            if isinstance(c["row"].get(sc), dict):
                yield c, sc


# ======================================================================================================== fair
_CHANGES = {}


def changes(c):
    """{path: (old, new)} of the package source files the change touches, and the edited test files (F, B3)."""
    import import_split as IS
    if c["bench"] in ("B1", "held-out"):
        import b1
        import pipeline as PL
        if c["bench"] == "held-out":
            import heldout_b1 as H
            H.register().use(c["project"])
        else:
            b1.use(c["project"])
        pkg = PL.CFG["pkg"]
        repo = os.path.join(PL.WORK, "src")
        if not os.path.exists(os.path.join(repo, ".git")):
            repo = SX._clone(c["project"]) or repo
        r = c["row"]
        ns = IS.git(repo, "diff", "--name-only", "--no-renames", r["parent"], r["id"]).stdout.decode().split()
        files = {f: (IS.show(repo, r["parent"], f), IS.show(repo, r["id"], f)) for f in ns if IS.in_pkg(f, pkg)}
        edited = {f for f in ns if IS.I._is_test_path(f) and f.endswith(".py")}
        return files, {"S": set(), "F": edited}
    if c["bench"] not in _CHANGES:
        fn = IS.b1b_changes if c["bench"] == "B1b" else IS.b3_changes
        _CHANGES[c["bench"]] = {r["id"]: (files, err) for _, r, files, pkg, err in fn()}
    files, err = _CHANGES[c["bench"]].get(c["id"], ({}, "no change record"))
    if err:
        raise RuntimeError(err)
    ed = set((c["row"].get("A") or {}).get("edited_test_files") or []) if c["bench"] == "B3" else set()
    return files, {"R": set(), "A": ed}


def _paths(c, sc):
    r6 = SC.rerun_row(c, "rerun-v2.6.0") or {}
    mp = (r6.get("rerun") or {}).get("map")
    side = ((c["row"].get(sc) or {}).get("selections") or {}).get("file")
    side6 = ((r6.get(sc) or {}).get("selections_rerun") or {}).get("file")
    return (os.path.join(W, mp) if mp else None), (os.path.join(W, side) if side else None), \
        (os.path.join(W, side6) if side6 else None)


def _base(mp, side):
    for d in [os.path.dirname(mp), os.path.dirname(os.path.dirname(mp))] + \
             ([os.path.dirname(side), os.path.dirname(os.path.dirname(side))] if side else []):
        p = os.path.join(d, "base_outcomes.json")
        if os.path.exists(p):
            return json.load(open(p)), p
    return None, None


def fair_pair(c, scens):
    from dc_engine import impact as I
    files, edited = changes(c)
    ol = {}
    for f, (o, n) in files.items():
        d = "\n".join(difflib.unified_diff((o or "").splitlines(), (n or "").splitlines(), f"a/{f}", f"b/{f}", n=0,
                                           lineterm=""))
        ol.update(I._changed_old_lines(d))
    funcs = set()
    for f, lines in ol.items():
        src = files[f][0]
        if src is None:
            continue
        units, _ = I._units(f, src)
        for ln in lines:
            inner = [u for u in units if u[1] <= ln <= u[2]]
            best = min(inner, key=lambda u: u[2] - u[1]) if inner else None
            if best is not None and best[3]:
                funcs.add((f, best[1]))
    verdict = {}
    for f, ln in funcs:
        o, n = files[f]
        verdict[f"{f}:{ln}"] = "differs" if n is None else SX._verdict(o, n, ln)["verdict"]
    mp, side0, _ = _paths(c, scens[0])
    if not mp or not os.path.exists(mp):
        raise RuntimeError(f"map not found: {mp}")
    base, basep = _base(mp, side0)
    tests, fx = SX._load_reduced(mp, funcs)
    uni = None if base is None else {SX._norm(n) for n, v in base.items() if not isinstance(v, list) or v[0]}
    out = {"key": f"{c['bench']} {c['project']} {c['id']}", "map": os.path.relpath(mp, W),
           "base": None if not basep else os.path.relpath(basep, W), "funcs": len(funcs),
           "unchanged_funcs": sum(v == "unchanged" for v in verdict.values()), "scenarios": {}}
    for sc in scens:
        _, side, side6 = _paths(c, sc)
        ref = {}
        for n, (own, keys) in tests.items():
            nn = SX._norm(n)
            if (uni is not None and nn not in uni) or n.split("::", 1)[0] in edited.get(sc, set()):
                continue
            via = set()
            for k in keys:
                via |= fx.get(k, set())
            if own or via:
                ref[nn] = own | via
        raw = json.load(open(side)) if side and os.path.exists(side) else {}
        raw6 = json.load(open(side6)) if side6 and os.path.exists(side6) else {}
        S = {"ref": len(ref), "tools": {}}
        for tool, _ in TOOLS:
            s = raw6.get("v2.6.0", "missing") if tool == "proviso" else raw.get(tool, "missing")
            if s == "missing":
                S["tools"][tool] = {"note": "no stored selection"}
                continue
            if s is None:
                S["tools"][tool] = {"skipped": 0, "skipped_fair": 0}
                continue
            sel = {SX._norm(x) for x in s} | ({SX._norm(x) for x in raw.get("testmon_always_added") or []}
                                             if tool == "testmon" else set())
            sk = sorted(n for n in ref if not SX._under(n, sel))
            fair = [n for n in sk if any(verdict.get(f"{f}:{ln}") != "unchanged" for f, ln in ref[n])]
            e, _ = entry(c, sc, tool)
            S["tools"][tool] = {"skipped": len(sk), "skipped_fair": len(fair),
                                "stored_skipped_func": None if not e else e.get("skipped_func"),
                                "fair_examples": fair[:5]}
        out["scenarios"][sc] = S
    del tests, fx
    return out


def fair():
    os.makedirs(os.path.dirname(PART), exist_ok=True)
    done = set()
    if os.path.exists(PART):
        for line in open(PART):
            done.add(json.loads(line)["key"])
    todo = collections.OrderedDict()
    for c, sc in items():
        need = any(((entry(c, sc, t)[0] or {}).get("skipped_func") or 0) > 0 for t, _ in TOOLS)
        if need:
            todo.setdefault((c["bench"], c["project"], c["id"]), [c, []])[1].append(sc)
    print(len(todo), "pairs need the fair recomputation;", len(done), "done", flush=True)
    for k, (c, scens) in todo.items():
        key = f"{c['bench']} {c['project']} {c['id']}"
        if key in done:
            continue
        t0 = time.time()
        try:
            e = fair_pair(c, scens)
        except Exception:  # noqa: BLE001
            e = {"key": key, "error": traceback.format_exc()[-600:]}
        e["secs"] = round(time.time() - t0, 1)
        with open(PART, "a") as fh:
            fh.write(json.dumps(e, default=str) + "\n")
        print(key[:60], e.get("secs"), "error" if "error" in e else "", flush=True)


# ======================================================================================================= write
def write():
    fairs = {}
    if os.path.exists(PART):
        for line in open(PART):
            e = json.loads(line)
            fairs[e["key"]] = e
    causes = {}
    if os.path.exists(SC.JS):
        for x in json.load(open(SC.JS))["cases"]:
            causes[(x["bench"], x["id"], x["sc"], x["tool"])] = x
    res = {"written": now(), "fair_pairs": len(fairs), "fair_errors": [k for k, e in fairs.items() if "error" in e],
           "tables": {}, "breaking": {}, "lists": {}, "mismatch": [], "b3": {}}
    per = collections.defaultdict(list)
    for c, sc in items():
        key = f"{c['bench']} {c['project']} {c['id']}"
        for tool, _ in TOOLS:
            e, row = entry(c, sc, tool)
            if e is None:
                continue
            m = SC.missed(c, row, sc, tool)
            if m is None:
                continue
            mv, mo = m
            k = e.get("skipped_func")
            aff = None if k is None else k == 0
            fr = ((fairs.get(key) or {}).get("scenarios") or {}).get(sc, {}).get("tools", {}).get(tool)
            if aff is None:
                aff_fair = None
            elif aff:
                aff_fair = True
            elif fr and "skipped_fair" in fr:
                aff_fair = fr["skipped_fair"] == 0
                if fr.get("skipped") != k:
                    res["mismatch"].append({"case": key, "sc": sc, "tool": tool, "stored": k, "recomputed": fr.get("skipped")})
            else:
                aff_fair = None
            brk = bool((row.get(sc) or {}).get("failing")) if c["bench"] != "B3" else True
            per[(c["bench"], tool)].append({"key": key, "project": c["project"], "id": c["id"], "sc": sc, "breaking": brk,
                                            "aff": aff, "aff_fair": aff_fair, "fail_v": not mv, "fail_o": not mo,
                                            "missed": mv})
    for (b, tool), xs in per.items():
        T = {}
        for ref in ("aff", "aff_fair"):
            for rule in ("fail_v", "fail_o"):
                ys = [x for x in xs if x[ref] is not None]
                T[f"{ref}/{rule}"] = {"n": len(ys), "not_computable": len(xs) - len(ys),
                                      "both": sum(x[ref] and x[rule] for x in ys),
                                      "affected_only": sum(x[ref] and not x[rule] for x in ys),
                                      "failing_only": sum((not x[ref]) and x[rule] for x in ys),
                                      "neither": sum((not x[ref]) and not x[rule] for x in ys)}
        res["tables"][f"{b}|{tool}"] = T
        Bk = {}
        for ref in ("aff_fair", "aff"):
            ys = [x for x in xs if x["breaking"] and x[ref] is not None]
            k = [x for x in ys if x[ref] and not x["fail_v"]]
            Bk[ref] = {"k": len(k), "n": len(ys), "share": None if not ys else round(len(k) / len(ys), 4),
                       "wilson": SA.wilson(len(k), len(ys)),
                       "not_computable": sum(1 for x in xs if x["breaking"] and x[ref] is None)}
            if tool in ("namerts", "testmon"):
                res["lists"].setdefault(f"{b}|{tool}|{ref}", [
                    {"project": x["project"], "pair": x["id"], "sc": x["sc"], "missed": x["missed"],
                     "cause": (causes.get((b, x["id"], x["sc"], tool)) or {}).get("cause"),
                     "cause_name": (causes.get((b, x["id"], x["sc"], tool)) or {}).get("name")} for x in k])
        res["breaking"][f"{b}|{tool}"] = Bk
    res["b3"] = {"pairs_in_fair": sum(1 for k in fairs if k.startswith("B3 ")),
                 "errors": [k for k, e in fairs.items() if k.startswith("B3 ") and "error" in e],
                 "rerecorded_maps": sorted({c["id"] for c, sc in items() if c["bench"] == "B3" and
                                            (SC.rerun_row(c, "rerun-v2.6.0") or {}).get("map_rerecorded")})}
    json.dump(res, open(JS + ".new", "w"), indent=1, default=str)
    os.replace(JS + ".new", JS)
    _md(res)


def _md(res):
    lab = dict(TOOLS)
    L = ["# Affected tests against failing tests", "",
         f"Written {now()} by `research/v2/stats_affected.py write` from `results/stats/explore_part8_affected.json`. "
         "PLAN.md section 8, Part 1: **exploratory, decided after the main results were seen**; stored data only; "
         "nothing about the tool is chosen because of it. Units: pair-scenarios (B1 and held-out S and F, B1b R, B3 A "
         "counted). ValueRTS is v2.6.0 default (Track E rows); the other tools are the v2.5.1 rows (NameRTS one "
         "process).", "",
         "- **Safe by affected tests**: the tool skips no test that ran a modified function (NameRTS's SafeR, "
         "`skipped_func` = 0, as classic.md). **Fair**: the same, without skipped tests whose reached modified "
         "functions all compile to the same code (X3's check).",
         "- **Safe by failing tests**: no unselected confirmed failing test, visible rule (original rule in brackets).",
         ""]
    for ref, title in (("aff_fair", "fair variant (main)"), ("aff", "plain reference")):
        L += [f"## 2x2 per tool and benchmark, {title}", "",
              "| Benchmark | Tool | Pair-scenarios | Safe by both | Affected only | Failing only | Neither | Not computable |",
              "|---|---|---|---|---|---|---|---|"]
        for b in BENCHES:
            for tool, _ in TOOLS:
                T = res["tables"].get(f"{b}|{tool}")
                if not T:
                    continue
                v, o = T[f"{ref}/fail_v"], T[f"{ref}/fail_o"]
                L.append(f"| {b} | {lab[tool]} | {v['n']} | {v['both']} [{o['both']}] | {v['affected_only']} "
                         f"[{o['affected_only']}] | {v['failing_only']} [{o['failing_only']}] | {v['neither']} "
                         f"[{o['neither']}] | {v['not_computable']} |")
        L.append("")
    L += ["## Breaking pair-scenarios: safe by affected tests and still an unselected failing test", "",
          "| Benchmark | Tool | Fair: k / n | Share [Wilson 95%] | Plain: k / n | Share [Wilson 95%] | Not computable (fair) |",
          "|---|---|---|---|---|---|---|"]

    def fmt(x):
        return "—" if x["share"] is None else f"{100 * x['share']:.1f}% [{100 * x['wilson'][0]:.1f}, {100 * x['wilson'][1]:.1f}]"
    for b in BENCHES:
        for tool, _ in TOOLS:
            B = res["breaking"].get(f"{b}|{tool}")
            if not B:
                continue
            f, p = B["aff_fair"], B["aff"]
            L.append(f"| {b} | {lab[tool]} | {f['k']} / {f['n']} | {fmt(f)} | {p['k']} / {p['n']} | {fmt(p)} | "
                     f"{f['not_computable']} |")
    L += ["", "## Every such case for NameRTS and testmon (fair variant; plain-only cases marked)", ""]
    for tool in ("namerts", "testmon"):
        for b in BENCHES:
            fa = res["lists"].get(f"{b}|{tool}|aff_fair") or []
            pl = res["lists"].get(f"{b}|{tool}|aff") or []
            keys = {(x["pair"], x["sc"]) for x in fa}
            rows = fa + [dict(x, plain_only=True) for x in pl if (x["pair"], x["sc"]) not in keys]
            if not rows:
                continue
            L += [f"### {lab[tool]}, {b} ({len(fa)} fair, {len(rows) - len(fa)} plain only)", ""]
            for x in rows:
                cz = x["cause"] or "no stored cause"
                L.append(f"- {x['project']} `{x['pair'][:40]}` {x['sc']}{' (plain reference only)' if x.get('plain_only') else ''}: "
                         f"{len(x['missed'])} missed: " + ", ".join(f"`{t}`" for t in x["missed"][:8])
                         + (f" … (+{len(x['missed']) - 8})" if len(x["missed"]) > 8 else "")
                         + f"; cause: {cz}{'' if not x['cause_name'] else ' (' + x['cause_name'] + ')'}")
            L.append("")
    L += ["## B3: what can and cannot be computed", "",
          "- The plain reference is stored for B3 (each row's `skipped_func`, from the instance's base map and the "
          "agent's patch applied forward), so the 2x2 with the plain reference is computed for every counted case "
          "whose tool entry has it.",
          f"- The fair variant needs the base map and the patch's old and new sources (import_split.b3_changes): "
          f"{res['b3']['pairs_in_fair']} B3 cases recomputed, {len(res['b3']['errors'])} not computable "
          + ("(" + "; ".join(e[:80] for e in res["b3"]["errors"][:10]) + ")" if res["b3"]["errors"] else "") + ".",
          f"- Cases on a map re-recorded on 12-14/15 (flagged, their reference is that map's): "
          f"{len(res['b3']['rerecorded_maps'])}.",
          "- What cannot be computed: a per-test execution reference at the patched state (the maps are recorded at "
          "the base, as for every benchmark), and for testmon its own block-level view on B3 (its testmondata is not "
          "kept for every case).", "",
          f"Recomputed reference against stored `skipped_func`: {len(res['mismatch'])} mismatches"
          + (" (listed in the JSON)" if res["mismatch"] else "") + f"; fair recomputation errors: {len(res['fair_errors'])}.", ""]
    open(MD + ".new", "w").write("\n".join(L) + "\n")
    os.replace(MD + ".new", MD)


if __name__ == "__main__":
    {"fair": fair, "write": write}[sys.argv[1]]()
