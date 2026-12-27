"""tree_path_ids.py (user, 2026-12-03): read-only. Test ids that name the absolute path of the tree they ran in
(parametrized tests) differ between trees; where a map or a tool's selection was made in another tree than the plain
run's, such ids never match the universe. Per project (every B1 project, every B1b repository), original run and every
ValueRTS-only redo: maps and saved selections whose ids name another tree than the plain run's, zero included. And
B1 pylint's redo before and after its re-score with the ids renamed.

  tree_path_ids.py   -> results/TREE_PATH_IDS.md"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import statistics
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
W = os.path.abspath(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"))
WHY = "re-scored with test ids renamed to the plain run's tree path"


def _trees_re(projdir):
    names = sorted(os.listdir(os.path.join(projdir, "trees")) if os.path.isdir(os.path.join(projdir, "trees")) else [],
                   key=len, reverse=True)
    if not names:
        return None
    return re.compile(re.escape(os.path.join(projdir, "trees")) + "/(" + "|".join(re.escape(n) for n in names)
                      + r")(?=[/\]\-\"]|$)")


def _scan(path, rx, chunk=1 << 24):
    """Tree names an rx finds in a file, read in chunks (maps can be large)."""
    c = collections.Counter()
    tail = ""
    with open(path, errors="replace") as fh:
        while True:
            s = fh.read(chunk)
            if not s:
                break
            buf = tail + s
            cut = max(0, len(buf) - 400)
            c.update(m.group(1) for m in rx.finditer(buf, 0) if m.start() < cut or not s)
            tail = buf[cut:]
        c.update(m.group(1) for m in rx.finditer(tail))
    return c


def _projects():
    out = []
    for d in sorted(glob.glob(os.path.join(W, "*", "b1"))):
        out.append(("B1", os.path.basename(os.path.dirname(d)), os.path.dirname(d), d))
    for d in sorted(glob.glob(os.path.join(W, "b1b-*", "b1b"))):
        out.append(("B1b", os.path.basename(os.path.dirname(d))[4:], os.path.dirname(d), d))
    return out


def check():
    rows = []
    for kind, proj, projdir, pairs in _projects():
        rx = _trees_re(projdir)
        stat = collections.defaultdict(lambda: collections.Counter())
        for d in sorted(glob.glob(os.path.join(pairs, "*/"))):
            base = os.path.join(d, "base_outcomes.json")
            if not os.path.exists(base) or rx is None:
                continue
            plain = set(_scan(base, rx))
            for f in [os.path.join(d, "covmap.json")] + sorted(glob.glob(os.path.join(d, "valuerts-*", "covmap.json"))):
                if not os.path.exists(f):
                    continue
                run = "original" if os.path.dirname(f).rstrip("/") == d.rstrip("/") else os.path.basename(os.path.dirname(f))
                other = {k: v for k, v in _scan(f, rx).items() if k not in plain}
                stat[(run, "map")]["files"] += 1
                if other:
                    stat[(run, "map")]["with"] += 1
                    stat[(run, "map")]["ids"] += sum(other.values())
            for f in sorted(glob.glob(os.path.join(d, "*_selections.json")) + glob.glob(os.path.join(d, "valuerts-*", "*_selections.json"))):
                run = "original" if os.path.dirname(f).rstrip("/") == d.rstrip("/") else os.path.basename(os.path.dirname(f))
                try:
                    raw = json.load(open(f))
                except ValueError:
                    continue
                for tool, ids in raw.items():
                    if not isinstance(ids, list):
                        continue
                    other = sum(1 for n in ids for m in [rx.search(n)] if m and m.group(1) not in plain)
                    stat[(run, tool)]["files"] += 1
                    if other:
                        stat[(run, tool)]["with"] += 1
                        stat[(run, tool)]["ids"] += other
        rows.append((kind, proj, stat))
    return rows


def _pylint_before_after(tag="v2.5.1"):
    old = {}
    for line in open(os.path.join(RES, "b1", "pylint", "superseded.jsonl")):
        r = json.loads(line)
        if WHY in str(r.get("superseded", "")) and r.get("valuerts_only", {}).get("tag") == tag:
            old[r["id"]] = r
    new = {}
    f = os.path.join(RES, "b1", "pylint", f"valuerts-{tag}", "rows.jsonl")
    for line in (open(f) if os.path.exists(f) else []):
        r = json.loads(line)
        if r.get("map_reused"):
            new[r["id"]] = r
    out = []
    for sc in ("S", "F"):
        for t in ("proviso", "testmon", "traditional"):
            def stats(rs):
                xs = [r for r in rs if sc in r and t in r[sc].get("tools", {}) and "error" not in r[sc]["tools"][t]]
                if not xs:
                    return "-"
                g = lambda r: r[sc]["tools"][t]
                brk = [r for r in xs if r[sc].get("failing")]
                pct = statistics.median(100 * g(r)["selected"] / max(1, r["universe"]) for r in xs)
                tim = statistics.median(100 * g(r).get("time_share", 0) for r in xs)
                return (f"{pct:.1f}% / {tim:.1f}% ; missed {sum(bool(g(r)['missed']) for r in brk)}/{len(brk)} pairs, "
                        f"{sum(len(g(r)['missed']) for r in brk)} tests ({len(xs)} pairs)")
            out.append((sc, t, stats([old[i] for i in sorted(old)]), stats([new[i] for i in sorted(new)])))
    return len(old), len(new), out


def write():
    rows = check()
    L = ["# Test ids that name another tree", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/tree_path_ids.py` (read-only). "
         "Parametrized tests that take a path under the tree put that absolute path in their id (pylint's "
         "`test_crash[...]` and `test_project_root_in_sys_path[...]`, flask's `test_prepare_import[...]`). A map or a "
         "tool's selection made in another tree than the plain run's names that tree, so those ids never match the "
         "universe: a map lacking them counts them as selected by ValueRTS, a selection lacking them counts them as not "
         "selected. Per project, every map (`covmap.json`, the original's and each redo's) and every saved selection "
         "(`<scenario>_selections.json`; the original B1b run kept none), against the trees the plain run's ids name.", "",
         "| Run | Project | Original run: maps / selections with other-tree ids | Redo runs: maps / selections with other-tree ids (per tag) |",
         "|---|---|---|---|"]
    for kind, proj, stat in rows:
        orig = [f"{k[1]} {v['with']}/{v['files']}" for k, v in sorted(stat.items()) if k[0] == "original"]
        redo = collections.defaultdict(list)
        for k, v in sorted(stat.items()):
            if k[0] != "original":
                redo[k[0]].append(f"{k[1]} {v['with']}/{v['files']}" + (f" ({v['ids']} ids)" if v["with"] else ""))
        o_bad = sum(v["with"] for k, v in stat.items() if k[0] == "original")
        r_bad = sum(v["with"] for k, v in stat.items() if k[0] != "original")
        L.append(f"| {kind} | {proj} | **{o_bad}** ({', '.join(orig) or 'none kept'}) | **{r_bad}** "
                 f"({'; '.join(f'{t}: ' + ', '.join(xs) for t, xs in sorted(redo.items())) or 'no redo'}) |")
    L.append("")
    n_old, n_new, ba = _pylint_before_after()
    L += ["## B1 pylint redo (v2.5.1): before and after the re-score with renamed ids", "",
          f"{n_old} rows superseded (results/b1/pylint/superseded.jsonl), {n_new} re-scored from their recorded maps "
          "(`map_reused` on the row). Median % of the universe's tests / median % of its time; misses over the pairs "
          "that break a test.", "",
          "| Scenario | Tool | Before | After |", "|---|---|---|---|"]
    L += [f"| {sc} | {t} | {b} | {a} |" for sc, t, b, a in ba]
    L.append("")
    p = os.path.join(RES, "TREE_PATH_IDS.md")
    open(p, "w").write("\n".join(L) + "\n")
    print(p)


if __name__ == "__main__":
    write()
