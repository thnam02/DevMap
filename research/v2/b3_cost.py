"""b3_cost.py (user, 2026-12-07): read-only cost breakdown of B3's counted cases -> results/b3/COST_BREAKDOWN.md.

  python b3_cost.py data [--only INSTANCE]   # -> <B3 work>/cost_breakdown.json (the per-case split; resumable by instance)
  python b3_cost.py hot                      # -> <B3 work>/hot_functions.json (pylint, pytest: section 5)
  python b3_cost.py write                    # -> results/b3/COST_BREAKDOWN.md from the rows and that json

From the B3 rows (counted = reproduced cases of included instances). For every counted case where ValueRTS selects more
than 50% of test time, its selection (the row's stored list) is split by the rule that put each test in, from the
instance's saved map and the patch, with Proviso v2.5.1's own helpers (frozen worktree, imported read-only); no test,
tool or import-time snapshot is run:
  - a full-suite answer: the row's reason (the 90% shortcut, or a fallback: the code no longer parses or imports, ...);
  - otherwise each selected test, in this order: reached by a changed function (its saved record holds one); else
    always selected (its record says the recorder could not see what ran); else the rest, which only the import-time
    value rule and the name rules that follow it add (class use, names in the test file).
Shares are of the selected tests' plain-run time (base_outcomes.json). Changed functions are computed as the tool does
(line-based on a -U0 diff of the base against the patched files, plus by-name matching); docstring- or format-only
edits are not taken out here, so this count can be slightly above the tool's.
"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.expanduser("~/devmap-v251-6de5486")
sys.path.insert(0, os.path.join(WT, "src"))
from dc_engine import impact as I  # noqa: E402  (read-only use of the frozen tool's helpers)

RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
OUTJ = os.path.join(W, "b3-cost", "cost_breakdown.json")
SAMPLE = os.path.join(RES, "swe", "sample.json")
TOOLS = ["proviso", "testmon", "namerts", "traditional"]
NAMES = {"proviso": "ValueRTS", "testmon": "testmon", "namerts": "NameRTS", "traditional": "traditional"}


def rows():
    out = {}
    for f in sorted(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl"))):
        for line in open(f):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("b3_format") == 2:
                out[r["id"]] = r
    return out


def counted(r):
    return r.get("status") == "ok" and r.get("reproduced") and bool((r.get("inclusion") or {}).get("included"))


def pct(r, t):
    return ((r.get("b3") or {}).get(t) or {}).get("pct_time")


def wmedian(pairs):
    """Weighted median of (value, weight)."""
    pairs = sorted(pairs)
    tot = sum(w for _, w in pairs)
    acc = 0.0
    for i, (v, w) in enumerate(pairs):
        acc += w
        if abs(acc - tot / 2) < 1e-9 and i + 1 < len(pairs):
            return (v + pairs[i + 1][0]) / 2
        if acc > tot / 2:
            return v
    return pairs[-1][0] if pairs else None


def full_rule(reason):
    if not reason:
        return None
    if reason.startswith("your edited functions run in"):
        return "the 90% shortcut"
    if "no longer parses" in reason:
        return "fallback: a changed file no longer parses"
    if "no longer imports" in reason:
        return "fallback: the package no longer imports"
    if "values computed at import time" in reason:
        return "fallback: over 200 import-time values changed"
    return "fallback: " + reason


# ------------------------------------------------------------------------------------------------ the per-case split

def git(d, *a, inp=None):
    return subprocess.run(["git", "-C", d, *a], input=inp, capture_output=True, text=True,
                          errors="surrogateescape")


def sample():
    s = json.load(open(SAMPLE))["instances"]
    return {x["instance"]: x for x in s}


def patch_of(x, cid):
    split, sub = cid.split("::", 1)[1].split("/", 1)
    return open(os.path.join(W, "swe", "patches", split, sub, x["instance"] + ".diff"), "rb").read().decode(
        "utf-8", errors="surrogateescape")


def clone_for(repo):
    for d in (os.path.join(W, f"b3-{repo}", "trees", "w0"), os.path.join(W, "swe", "repos", repo)):
        if os.path.isdir(d):
            return d
    raise RuntimeError(f"no clone for {repo}")


def py_only(patch):
    """The patch's sections for .py files (binary and other files do not bear on changed functions)."""
    parts = re.split(r"(?m)^(?=diff --git )", patch)
    return "".join(p for p in parts if p.startswith("diff --git ") and re.match(r"diff --git a/\S+ b/\S+\.py\s", p))


def diff_u0(clone, base, patch):
    """(-U0 diff of the base against the patched files, {path: (old, new)}), in a scratch repo."""
    paths = sorted(set(re.findall(r"^diff --git a/(\S+) b/", patch, re.M)) |
                   set(re.findall(r"^diff --git a/\S+ b/(\S+)", patch, re.M)))
    with tempfile.TemporaryDirectory(prefix="b3cost-") as d:
        git(d, "init", "-q")
        old = {}
        for p in paths:
            r = git(clone, "show", f"{base}:{p}")
            if r.returncode == 0:
                os.makedirs(os.path.dirname(os.path.join(d, p)) or d, exist_ok=True)
                open(os.path.join(d, p), "w", errors="surrogateescape").write(r.stdout)
                old[p] = r.stdout
        git(d, "add", "-A")
        git(d, "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-q", "--allow-empty", "-m", "base")
        r = git(d, "apply", "--whitespace=nowarn", "--recount", "-", inp=patch if patch.endswith("\n") else patch + "\n")
        if r.returncode:   # (2026-12-07) as patch(1) would apply it (an offset git apply refuses)
            q = subprocess.run(["patch", "-p1", "-s", "--no-backup-if-mismatch", "-d", d],
                               input=patch if patch.endswith("\n") else patch + "\n", capture_output=True, text=True,
                               errors="surrogateescape")
            if q.returncode:
                raise RuntimeError("git apply: " + r.stderr[-200:] + " / patch: " + (q.stdout + q.stderr)[-200:])
        git(d, "add", "-A")
        u0 = git(d, "diff", "--cached", "-U0", "HEAD").stdout
        new = {}
        for p in paths:
            fp = os.path.join(d, p)
            new[p] = open(fp, errors="surrogateescape").read() if os.path.isfile(fp) else None
    return u0, {p: (old.get(p), new.get(p)) for p in paths}


def changed_units(u0, files):
    funcs, module_level = set(), set()
    for f, lines in I._changed_old_lines(u0).items():
        if I._is_test_path(f) or not f.endswith(".py"):
            continue
        src = files.get(f, (None, None))[0]
        if src is None:
            continue
        units, _ = I._units(f, src)
        for ln in lines:
            inner = [u for u in units if u[1] <= ln <= u[2]]
            best = min(inner, key=lambda u: u[2] - u[1]) if inner else None
            if best is not None and best[3]:
                funcs.add((f, best[1]))
            elif not I._is_test_support(f):
                module_level.add(f)
        cur = files.get(f, (None, None))[1]
        if cur is not None:
            funcs |= I._changed_by_name(f, src, cur)
    return funcs, module_level


def split_case(r, x, cov, dep, times):
    p = r["A"]["tools"]["proviso"]
    sel = json.load(open(os.path.join(W, r["A"]["selections"]["file"])))["proviso"]
    if sel is None:   # a full-suite answer stores no list: every test of the map
        sel = list(dep.tests)
    u0, files = diff_u0(clone_for(r["repo"]), r["base_commit_tree"], py_only(patch_of(x, r["id"])))
    funcs, module_level = changed_units(u0, files)
    glob_funcs = {tuple(f) for f in (cov.get("__global__") or {}).get("funcs", [])}
    t = collections.Counter()
    n = collections.Counter()
    for node in sel:
        if node not in dep.tests:
            k = "not in the map"
        elif dep.reaches(node, funcs, ("funcs", r["id"])):   # the view memoizes per tag: one tag per case
            k = "changed functions"
        elif dep.always(node):
            k = "always selected"
        else:
            k = "import-time values and the name rules"
        t[k] += times.get(node, 0.0)
        n[k] += 1
    tot = sum(t.values()) or 1.0
    names = {}
    for f, ln in funcs:
        units, _ = I._units(f, files.get(f, ("", None))[0] or "")
        names[(f, ln)] = next((u[0] for u in units if u[1] == ln and u[3]), "?")
    reach = []
    for fn in funcs:   # each changed function alone: share of the selected time whose records hold it
        s = sum(times.get(nd, 0.0) for nd in sel if nd in dep.tests and dep.reaches(nd, {fn}, ("one",) + fn))
        reach.append((round(100 * s / tot, 1), f"{fn[0]}:{names[fn]}"))
    reach.sort(reverse=True)
    return {"funcs": len(funcs), "func_reach": reach[:6], "module_level_files": sorted(module_level),
            "import_time_funcs": sorted(f"{a}:{names[(a, b)]}" for a, b in funcs & glob_funcs),
            "row_changed_functions": p.get("changed_functions"), "import_state_changed": p.get("import_state_changed"),
            "selected": len(sel), "share": {k: round(100 * v / tot, 1) for k, v in t.items()}, "n": dict(n)}


G_INST = "sphinx-doc__sphinx-10323"


def data(only=None):
    rs = [r for r in rows().values() if counted(r) and ((pct(r, "proviso") or 0) > 50 or r["instance"] == G_INST)]
    xs = sample()
    out = json.load(open(OUTJ)) if os.path.exists(OUTJ) else {}
    by = collections.defaultdict(list)
    for r in rs:
        if r["id"] in out and "error" not in out[r["id"]]:
            continue
        by[r["instance"]].append(r)
    for inst, cs in sorted(by.items()):
        if only and inst != only:
            continue
        d = os.path.join(W, f"b3-{cs[0]['repo']}", "b3", inst)
        cov = json.load(open(os.path.join(d, "covmap.json")))
        base = json.load(open(os.path.join(d, "base_outcomes.json")))
        times = {k: (v[1] if isinstance(v, list) else 0.0) or 0.0 for k, v in base.items()}
        dep = I._DepView(cov)
        for r in cs:
            try:
                out[r["id"]] = split_case(r, xs[inst], cov, dep, times)
            except Exception as e:  # noqa: BLE001
                out[r["id"]] = {"error": repr(e)[:300]}
            print(r["id"], json.dumps(out[r["id"]])[:300], flush=True)
        del cov, dep
        os.makedirs(os.path.dirname(OUTJ), exist_ok=True)
        json.dump(out, open(OUTJ + ".tmp", "w"), indent=1)
        os.replace(OUTJ + ".tmp", OUTJ)


# ------------------------------------------------------------------------------------------------ the report

def b1_medians():
    """ValueRTS's % of test time on B1, from results/b1/<project>/rows.w*.jsonl: per project (its row version) and
    pooled, scenarios S and F together."""
    per = collections.defaultdict(list)
    ver = {}
    for d in sorted(glob.glob(os.path.join(RES, "b1", "*", ""))):
        p = d.rstrip("/").split("/")[-1]
        redo = os.path.join(d, "valuerts-v2.5.1", "rows.jsonl")
        # as vo_report.py: the ValueRTS-only redo on v2.5.1 where there is one, else a project run in full on v2.5.1
        paths, fmt = ([redo], None) if os.path.exists(redo) else (sorted(glob.glob(d + "rows.w*.jsonl")), "2.5.1")
        got = {}
        for f in paths:
            for line in open(f):
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("status") == "ok" and (fmt is None or str(r.get("format", "")).endswith(fmt)):
                    got[r["id"]] = r
        for r in got.values():
            for sc in ("S", "F"):
                t = (((r.get(sc) or {}).get("tools") or {}).get("proviso") or {})
                if "time_share" in t:
                    per[p].append((sc, 100 * t["time_share"]))
        if got:
            ver[p] = "2.5.1 redo" if fmt is None else "2.5.1 run"
    return per, ver


def fmt(v):
    return "–" if v is None else f"{v:.1f}"


def short(cid):
    inst, rest = cid.split("::", 1)
    return f"{inst.split('__', 1)[1]} {rest.split('/', 1)[1][:28]}"


def most(s, r):
    """The rule behind most of the selected time (s: the json split)."""
    p = r["A"]["tools"]["proviso"]
    if p.get("full"):
        return full_rule(p.get("reason"))
    sh = s.get("share") or {}
    k = max(sh, key=sh.get) if sh else None
    if k == "import-time values and the name rules":
        return "changed import-time values" if p.get("import_state_changed") else "name rules (class use, test-file names)"
    return k or "?"


def write():
    rs = rows()
    cnt = [r for r in rs.values() if counted(r)]
    split = json.load(open(OUTJ)) if os.path.exists(OUTJ) else {}
    L = ["# B3: what ValueRTS's selection costs, and why (2026-12-07)", "",
         "Read-only, from the B3 rows (results/b3/rows.w0.jsonl), the instances' saved maps and the patches; no test, "
         "tool or import-time snapshot was run, and the tool is unchanged (v2.5.1). Script: `research/v2/b3_cost.py` "
         "(`data`, then `write`). *Counted*: reproduced cases of included instances, as in report.md. *% of test time*: "
         "the selected tests' share of the universe's plain-run time (the rows' `b3.<tool>.pct_time`).", ""]
    # 1
    by = collections.defaultdict(list)
    for r in cnt:
        by[r["repo"]].append(r)
    L += ["## 1. Per repository, counted cases: median % of test time", "",
          "| Repository | Cases | ValueRTS | testmon | NameRTS | traditional |", "|---|---|---|---|---|---|"]
    for repo in sorted(by):
        cells = []
        for t in TOOLS:
            xs = [pct(r, t) for r in by[repo] if pct(r, t) is not None]
            cells.append((fmt(statistics.median(xs)) if xs else "–") + (f" (n {len(xs)})" if 0 < len(xs) < len(by[repo]) else ""))
        L.append(f"| {repo} | {len(by[repo])} | " + " | ".join(cells) + " |")
    pooled, equal = [], []
    for t in TOOLS:
        xs = [(pct(r, t), r["repo"]) for r in cnt if pct(r, t) is not None]
        nrep = collections.Counter(rp for _, rp in xs)
        pooled.append(fmt(statistics.median([v for v, _ in xs])) + f" (n {len(xs)})")
        equal.append(fmt(wmedian([(v, 1 / nrep[rp]) for v, rp in xs])))
    L += [f"| **all cases (pooled)** | {len(cnt)} | " + " | ".join(pooled) + " |",
          f"| **repositories weighted equally** | {len(by)} | " + " | ".join(equal) + " |", "",
          "Fewer cases than the row's count (n): testmon's share is unknown where its own selection run crashed on a "
          "session-level collection failure (scored as showing the error); NameRTS has no pytest result (its "
          "selection did not run there). Equal weighting gives each repository's cases a total weight of 1.", ""]
    first = [r for r in list(rs.values())[:134] if counted(r)]
    if first:
        L += [f"The 57.1% in report.md (2026-12-07 03:16Z) was the pooled median of the {len(first)} counted cases "
              f"then (this file's first 134 rows give {fmt(statistics.median([pct(r, 'proviso') for r in first if pct(r, 'proviso') is not None]))}%); "
              f"with {len(cnt)} counted cases it is {fmt(statistics.median([pct(r, 'proviso') for r in cnt if pct(r, 'proviso') is not None]))}%.", ""]
    # 2
    big = sorted([r for r in cnt if (pct(r, "proviso") or 0) > 50], key=lambda r: (r["repo"], r["id"]))
    rule_n = collections.Counter()
    imp_n = collections.Counter()
    L += [f"## 2. Counted cases where ValueRTS selects more than 50% of test time ({len(big)} of {len(cnt)})", "",
          "*Rule*: for a full-suite answer, the row's reason; otherwise the rule behind most of the selected time. "
          "*Split*: the selected tests' plain-run time by the first rule that selects each (changed functions / always "
          "selected / import-time values and the name rules after them); for a full-suite answer it shows what the "
          "changed functions alone would have reached. *Import-time code*: the patch edits module- or class-level "
          "statements (file named) or a function the map records as running at import. *Functions*: the changed "
          "functions reaching the most selected time, each alone.", "",
          "| Case | ValueRTS % | Rule | Split (func / always / values+names) | Functions (each alone) | Import-time code | "
          "testmon % |", "|---|---|---|---|---|---|---|"]
    for r in big:
        s = split.get(r["id"]) or {}
        rule = most(s, r)
        rule_n[rule] += 1
        sh = s.get("share") or {}
        spl = ("error: " + s["error"][:60]) if "error" in s else " / ".join(
            fmt(sh.get(k, 0.0)) for k in ("changed functions", "always selected", "import-time values and the name rules"))
        fr = "; ".join(f"`{n.split(':', 1)[1]}` {v}" for v, n in (s.get("func_reach") or [])[:2]) or "–"
        mods = s.get("module_level_files") or []
        itf = s.get("import_time_funcs") or []
        imp = "yes: " + ", ".join([f"`{m.rsplit('/', 1)[-1]}` (statements)" for m in mods[:2]] +
                                  [f"`{f.split(':', 1)[1]}` (runs at import)" for f in itf[:2]]) if (mods or itf) else "no"
        imp_n["yes" if (mods or itf) else "no"] += 1
        tm = pct(r, "testmon")
        tms = fmt(tm) if tm is not None else "– (its run crashed on the session's collection error)"
        L.append(f"| {short(r['id'])} | {fmt(pct(r, 'proviso'))} | {rule} | {spl} | {fr} | {imp} | {tms} |")
    L += ["", "By rule: " + "; ".join(f"{k} {v}" for k, v in rule_n.most_common()) + ".",
          f"Patch touches import-time code: yes {imp_n['yes']}, no {imp_n['no']}.", ""]
    # 3 (numbers for the paragraph, written by hand below the marker)
    per, ver = b1_medians()
    b1all = [v for xs in per.values() for v in xs]
    L += ["## 3. Why B3's median is far above B1's", "", "<!-- paragraph -->", "",
          "B1 at v2.5.1 (the ValueRTS-only redo where there is one, else the project's own v2.5.1 run; sympy has no "
          "v2.5.1 rows yet), median % of test time per scenario-pair; B3 counted cases.", "",
          "| Project | B1 pairs | B1 S | B1 F | B1 rows | B3 counted | B3 |", "|---|---|---|---|---|---|---|"]
    b3m = {repo.split("__", 1)[1]: statistics.median([pct(r, "proviso") for r in v if pct(r, "proviso") is not None])
           for repo, v in by.items()}
    med = lambda xs: fmt(statistics.median(xs)) if xs else "–"
    for p in sorted(set(per) | set(b3m)):
        xs = per.get(p, [])
        L.append(f"| {p} | {len(xs) // 2} | {med([v for k, v in xs if k == 'S'])} | {med([v for k, v in xs if k == 'F'])} | "
                 f"{ver.get(p, '–')} | {len([r for r in cnt if r['repo'].endswith('__' + p)]) or '–'} | {fmt(b3m.get(p))} |")
    allx = [kv for xs in per.values() for kv in xs]
    L += [f"| **all** | {len(allx) // 2} | {med([v for k, v in allx if k == 'S'])} | {med([v for k, v in allx if k == 'F'])} | | "
          f"{len(cnt)} | {fmt(statistics.median([pct(r, 'proviso') for r in cnt if pct(r, 'proviso') is not None]))} |",
          f"| **projects weighted equally** | | {fmt(wmedian([(v, 1 / len(xs)) for xs in per.values() for k, v in xs if k == 'S']))} | "
          f"{fmt(wmedian([(v, 1 / len(xs)) for xs in per.values() for k, v in xs if k == 'F']))} | | | "
          f"{fmt(wmedian([(pct(r, 'proviso'), 1 / len(by[r['repo']])) for r in cnt if pct(r, 'proviso') is not None]))} |", ""]
    # 4
    g = {k: v for k, v in split.items() if k.startswith(G_INST)}
    L += ["## 4. sphinx-10323: the 3 tests under \"removed method looked up by name\"", "", "<!-- section 4 -->", ""]
    for k, v in sorted(g.items()):
        L.append(f"- `{k}`: changed functions {v.get('funcs')} "
                 f"({', '.join(n.split(':', 1)[1] for _, n in v.get('func_reach') or [])}); statement-level edits: "
                 f"{', '.join(v.get('module_level_files') or []) or 'none'}; changed functions the map records as "
                 f"running at import: {', '.join(v.get('import_time_funcs') or []) or 'none'}; the row's "
                 f"import_state_changed {v.get('import_state_changed')}.")
    L += [""] + hot_section()   # (user, 2026-12-07) section 5
    L += rc_section() + ["<!-- section 6 -->", ""] if os.path.exists(RCJ) else []   # (user, 2026-12-07) section 6
    out = os.path.join(RES, "b3", "COST_BREAKDOWN.md")
    keep = {}
    if os.path.exists(out):   # hand-written parts kept across rewrites
        old = open(out).read()
        for mark in ("<!-- paragraph -->", "<!-- section 4 -->", "<!-- section 5 -->", "<!-- section 6 -->"):
            m = re.search(re.escape(mark) + r"\n(.*?)\n<!-- end -->", old, re.S)
            if m:
                keep[mark] = m.group(1)
    text = "\n".join(L) + "\n"
    for mark, body in keep.items():
        text = text.replace(mark, mark + "\n" + body + "\n<!-- end -->")
    open(out + ".tmp", "w").write(text)
    os.replace(out + ".tmp", out)
    print(out)


# ------------------------------------------------------------------------------------------------ hot functions
HOTJ = os.path.join(W, "b3-cost", "hot_functions.json")
HOT_REPOS = ("pylint-dev__pylint", "pytest-dev__pytest")


def code_edits(funcs, files):
    """funcs less those whose code is unchanged apart from docstrings, comments and formatting, as the tool's
    _docstring_only_edits decides (its _func_code; a name defined a different number of times always counts)."""
    drop = set()
    for f in {f for f, _ in funcs}:
        old_src, new_src = files.get(f, (None, None))
        if old_src is None or new_src is None:
            continue
        old, new = I._func_code(old_src), I._func_code(new_src)
        by_start = {v[0]: (key, v) for key, v in old.items()}
        n_old = collections.Counter(q for q, _ in old)
        n_new = collections.Counter(q for q, _ in new)
        for g, ln in funcs:
            if g == f and ln in by_start:
                key, (_, code, _full) = by_start[ln]
                if n_old[key[0]] == n_new[key[0]] and key in new and new[key][1] == code:
                    drop.add((g, ln))
    return funcs - drop, drop


def hot():
    """(user, 2026-12-07) pylint and pytest, every counted case: does the patch change a function that more than half
    of the instance's tests run (their saved records hold it, as the function-edit rule reads them)? The changed
    functions are found as in split_case. Per function: % of the map's tests, and % of their plain-run time."""
    xs = sample()
    by = collections.defaultdict(list)
    for r in rows().values():
        if counted(r) and r["repo"] in HOT_REPOS:
            by[r["instance"]].append(r)
    out = {}
    for inst, cs in sorted(by.items()):
        d = os.path.join(W, f"b3-{cs[0]['repo']}", "b3", inst)
        cov = json.load(open(os.path.join(d, "covmap.json")))
        base = json.load(open(os.path.join(d, "base_outcomes.json")))
        times = {k: (v[1] if isinstance(v, list) else 0.0) or 0.0 for k, v in base.items()}
        dep = I._DepView(cov)
        tests = list(dep.tests)
        ttot = sum(times.get(t, 0.0) for t in tests) or 1.0
        cache = {}
        for r in cs:
            p = r["A"]["tools"]["proviso"]
            o = {"repo": r["repo"], "instance": inst, "pct": pct(r, "proviso"), "full": bool(p.get("full")),
                 "reason": full_rule(p.get("reason")) if p.get("full") else None, "tests": len(tests)}
            try:
                u0, files = diff_u0(clone_for(r["repo"]), r["base_commit_tree"], py_only(patch_of(xs[inst], r["id"])))
                funcs, module_level = changed_units(u0, files)
                funcs, cosmetic = code_edits(funcs, files)
                per = []
                for fn in sorted(funcs):
                    if fn not in cache:
                        hit = [t for t in tests if dep.reaches(t, {fn}, ("hot",) + fn)]
                        units, _ = I._units(fn[0], files.get(fn[0], ("", None))[0] or "")
                        name = next((u[0] for u in units if u[1] == fn[1] and u[3]), "?")
                        cache[fn] = (f"{fn[0]}:{name}", round(100 * len(hit) / max(len(tests), 1), 1),
                                     round(100 * sum(times.get(t, 0.0) for t in hit) / ttot, 1))
                    per.append(list(cache[fn]))
                per.sort(key=lambda v: (-v[1], v[0]))
                o.update({"funcs": per, "hot": any(v[1] > 50 for v in per),
                          "hot_time": any(v[2] > 50 for v in per), "cosmetic_only": len(cosmetic),
                          "row_changed_functions": p.get("changed_functions"), "module_level_files": sorted(module_level)})
            except Exception as e:  # noqa: BLE001
                o["error"] = repr(e)[:300]
            out[r["id"]] = o
            print(r["id"], json.dumps(o)[:240], flush=True)
        del cov, dep
    os.makedirs(os.path.dirname(HOTJ), exist_ok=True)
    json.dump(out, open(HOTJ + ".tmp", "w"), indent=1)
    os.replace(HOTJ + ".tmp", HOTJ)


RCJ = os.path.join(RES, "b3", "pylint_rc_b3.json")


def rc_section():
    """(user, 2026-12-07) section 6: the five pylint cases at 100% through import-time values, from pylint_rc_b3.py."""
    if not os.path.exists(RCJ):
        return []
    d = json.load(open(RCJ))["cases"]
    two = ("pylint.config:PYLINTRC", "pylint.lint.pylinter:MANAGER")
    L = ["## 6. The five pylint cases at 100% through import-time values: which values changed", "",
         "From `research/v2/pylint_rc_b3.py` (results/b3/pylint_rc_b3.json): each case's B3 base and agent patch rebuilt "
         "in a scratch tree, ValueRTS v2.5.1 run on the instance's stored map, as B1b's probe (pylint_rc_probe.py) did: "
         "once as is, once with the two values that differ between the base copy and the working tree "
         "(`pylint.config:PYLINTRC`, `pylint.lint.pylinter:MANAGER`) filtered out of the import-time comparison. The "
         "tool is unchanged; nothing is installed.", "",
         "| Case | Changed values (row / probe) | The two keys among them | Values the patch changes | ValueRTS % | "
         "Without the two: tests, % of time |", "|---|---|---|---|---|---|"]
    for k in sorted(d):
        v = d[k]
        if "error" in v:
            L.append(f"| {short(k)} | error: {v['error'][:80]} | | | | |")
            continue
        ch = v["with"]["changed_values"]
        real = [c.split(":", 1)[1] for c in ch if c not in two]
        L.append(f"| {short(k)} | {v['row']['import_state_changed']} / {len(ch)} | "
                 f"{'both' if all(t in ch for t in two) else ', '.join(t for t in two if t in ch) or 'none'} | "
                 f"{', '.join(f'`{r}`' for r in real) or 'none'} | {fmt(v['row']['pct_time'])} | "
                 f"{v['without_the_two']['n']}, {fmt(v['without_the_two']['pct_time'])} |")
    return L + [""]


def hot_section():
    if not os.path.exists(HOTJ):
        return []
    hj = json.load(open(HOTJ))
    L = ["## 5. pylint and pytest: patches that change a function more than half the tests run", "",
         "Every counted case of the two repositories. *Hot*: the patch changes a function whose saved records show it "
         "run by more than half of the instance's tests (the map's tests, counted, not timed). Changed functions as in "
         "section 2 (line-based on a -U0 diff, plus by-name matching), less those whose code is unchanged apart from "
         "docstrings, comments and formatting, as the tool drops them. *Hot by time*: the same, with more than half of "
         "the plain-run time instead of the tests. In brackets below: the function's share of the plain-run time.", "",
         "| Repository | Counted cases | Hot (tests) | Share | Hot by time | Share | ValueRTS median, hot | "
         "ValueRTS median, not hot |", "|---|---|---|---|---|---|---|---|"]
    med = lambda v: fmt(statistics.median(v)) if v else "–"
    for repo in HOT_REPOS:
        cs = [v for v in hj.values() if v["repo"] == repo]
        ok = [v for v in cs if "error" not in v]
        h = [v for v in ok if v["hot"]]
        L.append(f"| {repo.split('__', 1)[1]} | {len(cs)}" + (f" ({len(cs) - len(ok)} not computed)" if len(ok) < len(cs) else "") +
                 f" | {len(h)} | {fmt(100 * len(h) / len(ok)) if ok else '–'}% | "
                 f"{len([v for v in ok if v['hot_time']])} | "
                 f"{fmt(100 * len([v for v in ok if v['hot_time']]) / len(ok)) if ok else '–'}% | "
                 f"{med([v['pct'] for v in h if v['pct'] is not None])} | "
                 f"{med([v['pct'] for v in ok if not v['hot'] and v['pct'] is not None])} |")
    L += ["", "<!-- section 5 -->", "",
          "| Case | ValueRTS % | Changed functions (tool's count) | Most-run changed function: % of tests (% of time) | "
          "Hot (tests / time) |", "|---|---|---|---|---|"]
    for k in sorted(hj, key=lambda k: (hj[k]["repo"], k)):
        v = hj[k]
        if "error" in v:
            L.append(f"| {short(k)} | {fmt(v['pct'])} | not computed: {v['error'][:60]} | – | – |")
            continue
        top = v["funcs"][0] if v["funcs"] else None
        tops = f"`{top[0].split(':', 1)[1]}` {fmt(top[1])} ({fmt(top[2])})" if top else "– (statement-level edits only)"
        L.append(f"| {short(k)} | {fmt(v['pct'])}" + (f" ({v['reason']})" if v["full"] else "") +
                 f" | {len(v['funcs'])} ({v.get('row_changed_functions')}) | {tops} | "
                 f"{'yes' if v['hot'] else 'no'} / {'yes' if v['hot_time'] else 'no'} |")
    return L + [""]


if __name__ == "__main__":
    if sys.argv[1] == "data":
        data(sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None)
    elif sys.argv[1] == "hot":
        hot()
    elif sys.argv[1] == "write":
        write()
