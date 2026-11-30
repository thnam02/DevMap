"""Rules audit with the frozen Proviso (v2.3.2): which rules cost time and which do nothing. Selection only, from the
saved maps of finished B1 pairs (scenarios S and F) and B1b instances; scored against the confirmed failures in the rows.

  python research/v2/rules_audit.py select PROJECT      # $PROVISO_WORK/PROJECT/audit/<id12>.json (resumable)
  python research/v2/rules_audit.py select b1b          # $PROVISO_WORK/swe/audit/<instance>.json
  python research/v2/rules_audit.py write PROJECT...    # results/b1/RULES_AUDIT.md

Per item: the normal selection (checked against the stored v2.3.2 size: an item that does not reproduce is left out),
then each PROVISO_OFF part alone: the precision parts hints, docs, callers, bindings on every item; the fallback parts
newfiles, config, data, syntax on items whose normal selection is the full suite or more than 90% of test time."""
from __future__ import annotations

import ast
import collections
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

PRECISION = ["hints", "docs", "callers", "bindings"]
FALLBACK = ["newfiles", "config", "data", "syntax"]
MAX_LOAD = float(os.environ.get("AUDIT_MAX_LOAD", "10"))


def wait_load(item=""):
    import sidegate   # waits here, between items, while the memory guard pauses side lanes
    sidegate.gate(item)
    while os.getloadavg()[0] > MAX_LOAD:
        time.sleep(60)


def category(reason):
    r = reason or ""
    if not r:
        return None
    if r.startswith("new or deleted source file"):
        return "new or deleted source file"
    if "configuration changed" in r:
        return "config file changed"
    if "no longer parses" in r:
        return "file that does not parse"
    if re.search(r"file (the code may read|read while|in the package changed that no recorded test read)", r):
        return "data file with no record"
    if "edited functions run in" in r:
        return "90% shortcut (edited functions reach most test time)"
    if "could not compare import-time state" in r or "no longer imports" in r:
        return "could not compare import-time state"
    if "values computed at import time" in r:
        return "too many changed values"
    return "other: " + r[:60]


def variants(tree, cov, universe, plain, total):
    """{part or '': selection record} for the tree's current change."""
    out = {}
    old = os.environ.get("PROVISO_OFF")

    def run(part):
        if part:
            os.environ["PROVISO_OFF"] = part
        else:
            os.environ.pop("PROVISO_OFF", None)
        try:
            t = time.time()
            sel, why = I.selection(tree, cov, PL.PY)
            s = None if sel is None else sorted(PL.within(sel, universe))
            return {"sel": s, "reason": why.get("reason"), "secs": round(time.time() - t, 1),
                    "time_share": 1.0 if s is None else round(sum(plain.get(n, 0) for n in s) / total, 4)}
        finally:
            if old is None:
                os.environ.pop("PROVISO_OFF", None)
            else:
                os.environ["PROVISO_OFF"] = old
    out[""] = run("")
    for p in PRECISION:
        out[p] = run(p)
    if out[""]["sel"] is None or out[""]["time_share"] > 0.9:
        for p in FALLBACK:
            out[p] = run(p)
    return out


def select_b1(name):
    b1.use(name)
    od = os.path.join(PL.WORK, "audit")
    os.makedirs(od, exist_ok=True)
    rows = sorted((r for r in b1.rows(name).values() if r.get("status") == "ok"), key=lambda r: r.get("rank", 0))
    for k, r in enumerate(rows):
        f = os.path.join(od, f"{r['id'][:12]}.json")
        if os.path.exists(f):
            continue
        wait_load(r["id"])
        p, c = r["parent"], r["id"]
        d = os.path.join(PL.WORK, "b1", c[:12])
        cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        res = {"id": c, "project": name}
        if not cov or not base or (cov.get("__base__") or {}).get("commit") != p:
            res["error"] = "no usable saved map/base outcomes at P"
        else:
            universe = set(PL.universe_of(cov, PL.failing(base)))
            plain = {kk: tt for kk, (ok_, tt) in base.items()}
            total = sum(plain.get(n, 0) for n in universe) or 1e-9
            tree = PL.make_tree("audit", p)
            b1.use_targets(tree)
            for sc in ("S", "F"):
                if sc not in r or r[sc].get("timeout"):
                    continue
                b1.to_parent(tree, p)
                if sc == "S":
                    b1.apply_source(tree, p, c)
                    edited = []
                else:
                    b1.apply_full(tree, p, c)
                    edited = [x for _, x in b1._changed(tree, p, c) if I._is_test_path(x) and x.endswith(".py")]
                try:
                    res[sc] = {"variants": variants(tree, cov, universe, plain, total), "edited": edited}
                except Exception as e:  # noqa: BLE001
                    res[sc] = {"error": repr(e)[:300]}
            b1.to_parent(tree, p)
        PL.jdump(res, f)
        print(time.strftime("%H:%M:%S"), name, f"[{k + 1}/{len(rows)}] {c[:10]}",
              {sc: len(res[sc].get("variants", {})) for sc in ("S", "F") if sc in res} or res.get("error"), flush=True)


def select_b1b():
    B = RS._b1b()
    import swe_probe as P
    meta, envs = P.load_instances(), B.envs_ok()
    od = os.path.join(P.WORK, "audit")
    os.makedirs(od, exist_ok=True)
    rows = [r for r in B.rows().values() if r.get("status") == "ok" and "tools" in (r.get("R") or {})]
    for k, r in enumerate(sorted(rows, key=lambda r: r["id"])):
        f = os.path.join(od, f"{r['id']}.json")
        if os.path.exists(f):
            continue
        wait_load(r["id"])
        x = meta[r["id"]]
        repo = r["repo"]
        B.configure(repo, envs[(repo, r["version"])])
        d = os.path.join(PL.WORK, "b1b", r["id"])
        cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        res = {"id": r["id"], "project": repo}
        try:
            tree = os.path.join(PL.WORK, "trees", "audit")
            want = ((cov or {}).get("__base__") or {}).get("commit", "")
            fc = RS._fetch_commit(tree, P.repo_clone(repo), want) or RS._fixed_commit(tree, P.repo_clone(repo), x)
            if not cov or not base or fc != want:
                raise RuntimeError(f"fixed commit {fc[:10]} is not the map's {want[:10]}")
            universe = set(PL.universe_of(cov, PL.failing(base)))
            plain = {kk: tt for kk, (ok_, tt) in base.items()}
            total = sum(plain.get(n, 0) for n in universe) or 1e-9
            B.reverse(tree, fc, B.source_part(x["patch"]))
            res["R"] = {"variants": variants(tree, cov, universe, plain, total), "edited": []}
            b1.to_parent(tree, fc)
        except Exception as e:  # noqa: BLE001
            res["error"] = repr(e)[:300]
        PL.jdump(res, f)
        print(time.strftime("%H:%M:%S"), "b1b", f"[{k + 1}/{len(rows)}] {r['id']}", res.get("error", ""), flush=True)


# --------------------------------------------------------------------------------------------- report

def _items(projects):
    """(set, project, row, scenario, audit record, universe, plain, failing) for every audited item."""
    for name in projects:
        b1.use(name)
        for r in b1.rows(name).values():
            a = PL.jload(os.path.join(PL.WORK, "audit", f"{r['id'][:12]}.json")) or {}
            for sc in ("S", "F"):
                if sc in a and "variants" in a[sc]:
                    d = os.path.join(PL.WORK, "b1", r["id"][:12])
                    u, plain = RS._universe(d)
                    stored = ((r[sc].get("tools") or {}).get("proviso-v2.3.2") or
                              ((r[sc].get("tools") or {}).get("proviso") if (r.get("proviso") or {}).get("tag") == "proviso-v2.3.2"
                               else None) or {}).get("selected")
                    yield "b1", name, r, sc, a[sc], u, plain, r[sc].get("failing", []), stored
    B = RS._b1b()
    import swe_probe as P
    for r in B.rows().values():
        a = PL.jload(os.path.join(P.WORK, "audit", f"{r['id']}.json")) or {}
        if "R" in a and "variants" in a["R"]:
            d = os.path.join(PL.BASE_WORK, f"b1b-{r['repo']}", "b1b", r["id"])
            u, plain = RS._universe(d)
            t = r["R"].get("tools") or {}
            stored = (t.get("proviso-v2.3.2") or (t.get("proviso") if (r.get("proviso") or {}).get("tag") == "proviso-v2.3.2"
                                                    else None) or {}).get("selected")
            yield "b1b", r["repo"], r, "R", a["R"], u, plain, r["R"].get("failing", []), stored


def _score(v, u, plain, failing, edited):
    s, full = RS._scored({"sel": v["sel"]}, u, plain, failing, edited)
    return {"pct_tests": 100 * s["selected"] / max(1, len(u)), "pct_time": 100 * s["time_share"],
            "missed": set(s["missed"]), "selected": s["selected"], "set": full}


def always_groups(names):
    """Per project: the map's always tests by what their code does (the map records no reason for the mark)."""
    out = {}
    pat_w = re.compile(r"\bmultiprocessing\b|ProcessPoolExecutor|\bPool\(|os\.fork|get_context\(")
    pat_s = re.compile(r"\bsubprocess\b|sys\.executable|Popen|check_output|os\.system|pexpect")
    for name in names:
        b1.use(name)
        rows = sorted((r for r in b1.rows(name).values() if r.get("status") == "ok"), key=lambda r: r.get("rank", 0))
        if not rows:
            continue
        r = rows[0]
        cov = PL.jload(os.path.join(PL.WORK, "b1", r["id"][:12], "covmap.json")) or {}
        tree = PL.make_tree("audit", r["parent"])
        tests = I.tests_of(cov)
        total = sum((v.get("time") or 0) for v in tests.values()) or 1e-9
        dep = I._DepView(cov)
        groups = collections.defaultdict(list)
        for n, v in tests.items():
            if not dep.always(n):
                continue
            f = n.split("::", 1)[0]
            src = ""
            try:
                text = open(os.path.join(tree, f), errors="replace").read()
                fn = re.sub(r"\[.*\]$", "", n.rsplit("::", 1)[1])
                for node in ast.walk(ast.parse(text)):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == fn:
                        src = ast.get_source_segment(text, node) or ""
                        break
            except (OSError, SyntaxError, ValueError):
                text = ""
            if v.get("unrecorded"):
                g, how = "not recorded (the test's recording was lost)", "no record"
            elif pat_w.search(src):
                g, how = "worker processes", pat_w.search(src).group(0)
            elif pat_s.search(src):
                g, how = "Python subprocess", pat_s.search(src).group(0)
            elif pat_w.search(text):
                g, how = "worker processes (in the file's helpers or fixtures)", pat_w.search(text).group(0)
            elif pat_s.search(text):
                g, how = "Python subprocess (in the file's helpers or fixtures)", pat_s.search(text).group(0)
            else:
                g, how = "other", ""
            groups[g].append((n, v.get("time") or 0, how))
        out[name] = {"pair": r["id"][:10], "total": total, "tests": len(tests), "groups": groups}
    return out


def write(projects):
    L = ["# Rules audit: which rules cost time and which do nothing (frozen v2.3.2)", "",
         "Selection only, from the saved maps of every finished B1 pair (scenarios S and F) and every B1b instance; "
         "scored against the confirmed failures in the rows (b1.score: the selection within the item's universe, plus "
         "the tests of edited test files in F). Frozen Proviso v2.3.2 (src/ unchanged). `research/v2/rules_audit.py`.", ""]
    sup = glob.glob(os.path.join(PL.BASE_WORK, "*", "audit", "superseded", "*.json"))
    if sup:
        L += [f"{len(sup)} items were rerun after being frozen during run (old records kept in audit/superseded/). "
              "The freezes were caused by a guard that counted page cache, not by memory pressure.", ""]
    items = list(_items(projects))
    bad = [(k, p, r["id"][:10], sc, st, len(_score(a["variants"][""], u, pl, f, a.get("edited", []))["set"]))
           for k, p, r, sc, a, u, pl, f, st in items
           if st is not None and st != _score(a["variants"][""], u, pl, f, a.get("edited", []))["selected"]]
    badkeys = {(x[1], x[2], x[3]) for x in bad}
    L += [f"Reproduction: {len(items)} items audited; the normal selection recomputed here equals the stored v2.3.2 one "
          f"in {len(items) - len(bad)}; {len(bad)} do not and are left out"
          + (f": {[(x[1], x[2], x[3], x[4], x[5]) for x in bad[:10]]}" if bad else "") + ".", ""]
    items = [x for x in items if (x[1], x[2]["id"][:10], x[3]) not in badkeys]
    # ---- A
    L += ["## A. Why the full suite ran", "",
          "Items whose normal selection is the full suite or more than 90% of test time. Reason: the selection's own "
          "`reason` field (empty when the selection is not a fallback, i.e. selected tests that happen to cover most "
          "of the time).", ""]
    rows_a, lose = collections.defaultdict(list), []
    for k, p, r, sc, a, u, pl, f, st in items:
        v = a["variants"]
        n0 = _score(v[""], u, pl, f, a.get("edited", []))
        if not (v[""]["sel"] is None or n0["pct_time"] > 90):
            continue
        cat = category(v[""]["reason"]) or "no fallback reason (reason field empty: a selection over 90% of time)"
        off = {}
        for part in FALLBACK:
            if part in v:
                s = _score(v[part], u, pl, f, a.get("edited", []))
                off[part] = s
                for t in sorted(s["missed"] - n0["missed"]):
                    lose.append((k, p, r["id"][:10], sc, part, t, cat))
        rows_a[cat].append((n0, off, (k, p, r["id"][:10], sc)))
    L += ["Table 1: per reason. 'Off' is the selection with the fallback that matches the reason switched off "
          "(newfiles for new/deleted source files, config, data, syntax); other reasons have no switch of their own.", "",
          "| Reason | Items | Median % time, on | Switch | Median % time, off | Median % tests, off | Failing tests missed with it off |",
          "|---|---|---|---|---|---|---|"]
    match = {"new or deleted source file": "newfiles", "config file changed": "config",
             "data file with no record": "data", "file that does not parse": "syntax"}
    for cat, xs in sorted(rows_a.items(), key=lambda kv: -len(kv[1])):
        part = match.get(cat)
        on = statistics.median(x[0]["pct_time"] for x in xs)
        if part and all(part in x[1] for x in xs):
            offt = statistics.median(x[1][part]["pct_time"] for x in xs)
            offn = statistics.median(x[1][part]["pct_tests"] for x in xs)
            miss = sum(len(x[1][part]["missed"] - x[0]["missed"]) for x in xs)
            L.append(f"| {cat} | {len(xs)} | {on:.1f} | {part} | {offt:.1f} | {offn:.1f} | {miss} |")
        else:
            L.append(f"| {cat} | {len(xs)} | {on:.1f} | (none) | - | - | - |")
    L += ["", "Every fallback switched off alone, on all these items (not only the matching reason):", "",
          "| Switch | Items where it changes the selection | Median % time off (those items) | Failing tests missed off |",
          "|---|---|---|---|"]
    for part in FALLBACK:
        ch = [(x[0], x[1][part]) for xs in rows_a.values() for x in xs if part in x[1] and x[1][part]["set"] != x[0]["set"]]
        miss = sum(len(o["missed"] - n["missed"]) for n, o in ch)
        L.append(f"| {part} | {len(ch)} | {statistics.median(o['pct_time'] for n, o in ch) if ch else 0:.1f} | {miss} |")
    L += ["", "Table 2: items where switching a fallback off loses a failing test (the cases that justify the rule).", "",
          "| Set | Project | Pair | Scenario | Switch off | Failing test no longer selected | Reason |", "|---|---|---|---|---|---|---|"]
    L += [f"| {x[0]} | {x[1]} | {x[2]} | {x[3]} | {x[4]} | `{x[5]}` | {x[6]} |" for x in lose] or ["| none | | | | | | |"]
    # ---- B
    L += ["", "## B. Always-selected tests", "",
          "The map records that a test is always selected but not why. Grouped by what the test's code does (its "
          "function; else its file's helpers and fixtures), on each project's first pair's map.", "",
          "| Project | Group | Tests | Share of suite time |", "|---|---|---|---|"]
    ag = always_groups([p for p in projects])
    slow_lines = []
    for name, x in ag.items():
        for g, ts in sorted(x["groups"].items(), key=lambda kv: -len(kv[1])):
            L.append(f"| {name} | {g} | {len(ts)} | {100 * sum(t for _, t, _ in ts) / x['total']:.1f}% |")
        allts = sorted((t for ts in x["groups"].values() for t in ts), key=lambda t: -t[1])[:3]
        grp = {t[0]: g for g, ts in x["groups"].items() for t in ts}
        for n, t, how in allts:
            slow_lines.append(f"- {name}: `{n}` ({t:.1f} s): {grp[n]}" + (f" (`{how}` in its code)" if how else ""))
        if not x["groups"]:
            L.append(f"| {name} | (none) | 0 | 0% |")
    L += ["", "The three slowest always-selected tests per project:", ""] + (slow_lines or ["- none"])
    # ---- C
    L += ["", "## C. Precision rules, one at a time", "",
          "Each rule switched off alone (PROVISO_OFF=<rule>) on every item. Differs: items whose selection changes. "
          "Median change in % tests and % time over the items that differ. Missed: confirmed failing tests not "
          "selected, with the rule on (normal) and off.", "",
          "| Rule | Project | Items | Differs | Median change % tests | Median change % time | Missed on | Missed off | Verdict |",
          "|---|---|---|---|---|---|---|---|---|"]
    verdicts = {}
    by = collections.defaultdict(list)
    for k, p, r, sc, a, u, pl, f, st in items:
        by[p].append((a, u, pl, f))
    for rule in PRECISION:
        tot_diff, tot_dtime, miss_change = 0, [], 0
        for p, xs in sorted(by.items()):
            diff, dt_, dn, mon, moff = 0, [], [], 0, 0
            for a, u, pl, f in xs:
                v = a["variants"]
                if rule not in v:
                    continue
                n0 = _score(v[""], u, pl, f, a.get("edited", []))
                n1 = _score(v[rule], u, pl, f, a.get("edited", []))
                mon += len(n0["missed"])
                moff += len(n1["missed"])
                if n0["set"] != n1["set"]:
                    diff += 1
                    dt_.append(n1["pct_time"] - n0["pct_time"])
                    dn.append(n1["pct_tests"] - n0["pct_tests"])
            tot_diff += diff
            tot_dtime += dt_
            miss_change += abs(moff - mon)
            L.append(f"| {rule} | {p} | {len(xs)} | {diff} | {statistics.median(dn) if dn else 0:+.2f} | "
                     f"{statistics.median(dt_) if dt_ else 0:+.2f} | {mon} | {moff} | |")
        med = statistics.median(tot_dtime) if tot_dtime else 0
        if tot_diff == 0:
            verdicts[rule] = "no measured effect (changes the selection in no item): candidate to delete"
        elif abs(med) < 1 and miss_change == 0:
            verdicts[rule] = (f"no measured effect on cost (median {med:+.2f} points of % time over {tot_diff} items, "
                              "missed count unchanged): candidate to delete")
        elif miss_change > 0:
            verdicts[rule] = f"keep: switching it off changes the missed count ({miss_change})"
        else:
            verdicts[rule] = f"keep: switching it off costs {med:+.2f} points of median % time over {tot_diff} items"
    L += ["", "Verdicts (nothing deleted):", ""] + [f"- {r}: {v}" for r, v in verdicts.items()]
    # ---- D
    nc = PL.jload(os.path.join(PL.BASE_WORK, "datasette", "v24", "nochange-v2.3.2.json")) or {"pairs": []}
    L += ["", "## D. The pydantic special case (datasette, v2.3.2 baseline)", "",
          "No-change check (ValueRTS's base snapshot of the unchanged parent against a snapshot of it in a second "
          "folder) with v2.3.2 as is: values reported per pair: "
          + ", ".join(f"{x['id']} {x.get('differ')}" for x in nc["pairs"]) + " (expected 0). The comparison with the "
          "v2.5 mechanism comes from the v2.5 worktree.", ""]
    # ---- summary
    costliest = max(rows_a.items(), key=lambda kv: sum(x[0]["pct_time"] for x in kv[1]), default=(None, []))
    saved = [x for x in lose if x[6] == costliest[0]]
    share = "; ".join(f"{n} {100 * sum(t for ts in x['groups'].values() for _, t, _ in ts) / x['total']:.1f}%"
                      for n, x in ag.items())
    short = {r: ("keep" if v.startswith("keep") else "no measured effect" if "no measured" in v else "needs more data")
             for r, v in verdicts.items()}
    by_v = collections.defaultdict(list)
    for r, s in short.items():
        by_v[s].append(r)
    nd = [x.get("differ") for x in nc["pairs"]]
    L += ["## Summary", "",
          f"1. Costliest full-suite reason: {costliest[0]} ({len(costliest[1])} items); switching its fallback off "
          f"{'lost ' + str(len(saved)) + ' failing test(s)' if saved else 'never lost a failing test'}.",
          f"2. Fallbacks: switching one off lost {len(lose)} failing test(s) over all items"
          + (f" ({', '.join(sorted({x[4] for x in lose}))})." if lose else "."),
          f"3. Share of suite time in always-selected tests: {share}.",
          "4. Precision rules: " + "; ".join(f"{s}: {', '.join(rs)}" for s, rs in sorted(by_v.items())) + ".",
          f"5. pydantic case (datasette, v2.3.2): values that differ with no change, per pair: "
          f"{', '.join(str(x) for x in nd) or 'none recorded'} (expected 0)."]
    open(os.path.join(b1.OUT, "RULES_AUDIT.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[-8:]))


def main():
    a = sys.argv[1:]
    if a[0] == "select" and a[1] == "b1b":
        select_b1b()
    elif a[0] == "select":
        select_b1(a[1])
    elif a[0] == "write":
        write(a[1:] or ["sqlglot", "pygments", "loguru", "datasette", "pvlib"])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
