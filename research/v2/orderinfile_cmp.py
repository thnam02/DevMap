"""orderinfile_cmp.py (user, 2026-12-23): the order-in-file rows of proviso-v2.6.2 (v262_rerun.py, folders
orderinfile-v2.6.2) against the stored v2.6.0+order rows of Track E (folders rerun-v2.6.0-orderinfile), on B1,
held-out, B1b and B3. Rows are matched by id (the last row of an id counts in each file).

Compared, per scenario: ValueRTS's entry (tools.proviso), the raw selection of the order-in-file configuration (the
side file each row names: "v2.6.0+order" against "v2.6.2+order"), the every-switch-off entry (rerun_off_entry), the
reason fields (rerun_why), the visible rule (visible_rule_rerun); per row: status, not_valid, the check against the
stored v2.5.1 entry (rerun.check), B3's summary (b3.proviso). Left out as run facts, not results: selection times
(selection_s, selection_cold_s, secs, and e2e_pct, e2e_cold_pct, which carry them), dates, the tool/version/format fields, file paths and hashes of side files,
timing notes.

  orderinfile_cmp.py      -> results/ORDERINFILE_V262.md and results/stats/orderinfile_v262.json"""
from __future__ import annotations

import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
WORK = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
OLD, NEW = "rerun-v2.6.0-orderinfile", "orderinfile-v2.6.2"
OLD_C, NEW_C = "v2.6.0+order", "v2.6.2+order"
# e2e_pct, e2e_cold_pct: clock fields, they carry the selection time (user, 2026-12-26; ABLATION_V262_PLAN.md section 6)
DROP = {"selection_s", "selection_cold_s", "e2e_pct", "e2e_cold_pct", "secs", "at", "file", "sha256", "configurations"}


def rows(p):
    out = {}
    for line in (open(p) if os.path.exists(p) else []):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        out[r["id"]] = r
    return out


def benches():
    """(benchmark, project, old folder, new folder)."""
    out = []
    for d in sorted(glob.glob(os.path.join(RES, "b1", "*", OLD))):
        out.append(("B1", os.path.basename(os.path.dirname(d)), d, os.path.join(os.path.dirname(d), NEW)))
    for d in sorted(glob.glob(os.path.join(RES, "heldout", "b1", "*", OLD))):
        out.append(("held-out", os.path.basename(os.path.dirname(d)), d, os.path.join(os.path.dirname(d), NEW)))
    for b in ("b1b", "b3"):
        out.append((b.upper(), "", os.path.join(RES, b, OLD), os.path.join(RES, b, NEW)))
    return out


def diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in DROP:
                continue
            if k not in a or k not in b:
                out.append((f"{path}.{k}", a.get(k, "<absent>"), b.get(k, "<absent>")))
            else:
                diff(a[k], b[k], f"{path}.{k}", out)
    elif a != b:
        out.append((path, a, b))


def raw_sel(r, sc, conf):
    f = ((r.get(sc) or {}).get("selections_rerun") or {}).get("file")
    if not f:
        return "<no side file named>"
    p = os.path.join(WORK, f)
    try:
        x = json.load(open(p))
    except (OSError, ValueError):
        return "<side file missing>"
    return x.get(conf, "<configuration absent>")


def scens(r):
    return [sc for sc in ("S", "F", "R", "A") if isinstance(r.get(sc), dict)]


def compare(o, n):
    out = []
    for k in ("status", "not_valid"):
        if o.get(k) != n.get(k):
            out.append((k, o.get(k), n.get(k)))
    diff((o.get("rerun") or {}).get("check"), (n.get("rerun") or {}).get("check"), "rerun.check", out)
    diff((o.get("b3") or {}).get("proviso"), (n.get("b3") or {}).get("proviso"), "b3.proviso", out)
    so, sn = scens(o), scens(n)
    if so != sn:
        out.append(("scenarios", so, sn))
    for sc in so:
        if sc not in sn:
            continue
        a, b = o[sc], n[sc]
        diff((a.get("tools") or {}).get("proviso"), (b.get("tools") or {}).get("proviso"), f"{sc}.tools.proviso", out)
        for k in ("rerun_off_entry", "rerun_why", "visible_rule_rerun"):
            diff(a.get(k), b.get(k), f"{sc}.{k}", out)
        ra, rb = raw_sel(o, sc, OLD_C), raw_sel(n, sc, NEW_C)
        if ra != rb:
            if isinstance(ra, list) and isinstance(rb, list):
                out.append((f"{sc}.raw_selection", f"{len(ra)} tests, {len(set(ra) - set(rb))} not in new",
                            f"{len(rb)} tests, {len(set(rb) - set(ra))} not in old"))
            else:
                out.append((f"{sc}.raw_selection", ra if not isinstance(ra, list) else f"{len(ra)} tests",
                            rb if not isinstance(rb, list) else f"{len(rb)} tests"))
    return out


GONE = "not run: the admitted rebuilt tree is gone (deleted after its ablation run); no second rebuild"


def groups():
    """{"B1B"/"B3": (planned ids, {id: reason})} for the cases without a replay row: the ablation's reasons
    (ABLATION_V262_PLAN.md sections 3-5) and the 23 rebuilt cases (section 7)."""
    import abl262_b3rebuilt as B3R
    import abl262_finish as F
    import v26_rerun as R
    parts = os.path.join(WORK, "abl262parts")
    b = {**F.not_reproducible(), **F.not_run()}
    b.update({i: GONE for i in rows(os.path.join(parts, "b1b-rebuilt.jsonl"))})
    t = {i: why for i, (st, why) in B3R.states().items() if st == "not reproducible"}
    t.update({i: GONE for i in rows(os.path.join(parts, "b3-rebuilt.jsonl"))})
    return {"B1B": (set(R.b1b_rows()), b), "B3": (set(R.b3_rows()), t)}


def coverage(res):
    """Coverage per set (recorded, not reproducible, not run) and the replay rows equal to the stored ones."""
    g = groups()
    L = ["## Coverage and result per set", "",
         "| Set | Planned | Recorded | Not reproducible | Not run | In no group | Equal to the stored row | Differ |",
         "|---|---|---|---|---|---|---|---|"]
    why, out = {}, {}
    for x in res:
        name = f"{x['benchmark']} {x['project']}".strip()
        have = set(x.pop("_new"))
        plan, rs = g.get(x["benchmark"], (set(x.pop("_old")), {}))
        x.pop("_old", None)
        st = {i: rs[i] for i in plan - have if i in rs}
        nr = [i for i, w in st.items() if w.startswith("not reproducible")]
        nn = [i for i, w in st.items() if w.startswith("not run")]
        left = sorted(plan - have - set(st))
        x["coverage"] = {"planned": len(plan), "recorded": len(have & plan), "not_reproducible": sorted(nr),
                         "not_run": sorted(nn), "in_no_group": left, "outside_plan": sorted(have - plan)}
        L.append(f"| {name} | {len(plan)} | {len(have & plan)} | {len(nr)} | {len(nn)} | {len(left)} | "
                 f"{x['identical']} of {x['compared']} | {len(x['differences'])} |")
        for i, w in st.items():
            why.setdefault((name, w), []).append(i)
        out[name] = (len(plan), len(have & plan), len(nr), len(nn), len(left))
    L += ["", "Cases without a replay row, by reason:", ""]
    L += [f"- {n}, {w}: {len(v)}: " + ", ".join(f"`{i}`" for i in sorted(v)) for (n, w), v in sorted(why.items())] or ["- none"]
    dif = [(f"{x['benchmark']} {x['project']}".strip(), i) for x in res for i in sorted(x["differences"])]
    L += ["", f"Rows that differ from the stored order-in-file row: {len(dif)}", ""]
    L += [f"- {n}: `{i}`" for n, i in dif] or ["- none"]
    return L + [""], out


def short(v):
    s = json.dumps(v) if not isinstance(v, str) else v
    return s if len(s) <= 160 else s[:157] + "..."


def main():
    res, L = [], []
    tot = {}
    for bench, proj, od, nd in benches():
        O, N = rows(os.path.join(od, "rows.jsonl")), rows(os.path.join(nd, "rows.jsonl"))
        both = sorted(set(O) & set(N))
        d = {i: compare(O[i], N[i]) for i in both}
        x = {"benchmark": bench, "project": proj, "old_rows": len(O), "new_rows": len(N), "compared": len(both),
             "identical": sum(1 for i in both if not d[i]), "only_old": sorted(set(O) - set(N)),
             "only_new": sorted(set(N) - set(O)),
             "_old": sorted(O), "_new": sorted(N),
             "differences": {i: [[p, a, b] for p, a, b in v] for i, v in d.items() if v}}
        res.append(x)
        t = tot.setdefault(bench, [0, 0, 0, 0])
        t[0] += len(O)
        t[1] += len(both)
        t[2] += x["identical"]
        t[3] += len(x["only_old"])
    L += ["# Order-in-file mode: proviso-v2.6.2 against the stored v2.6.0+order rows", "",
          f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/orderinfile_cmp.py`. New rows: "
          "`research/v2/v262_rerun.py` (Track E's v26_rerun.py with proviso-v2.6.2, PROVISO_FIX=default,F2, stored "
          "recordings only). Old rows: Track E's rerun-v2.6.0-orderinfile (proviso-v2.6.0). Compared: ValueRTS's "
          "entry per scenario, the raw order-in-file selection, the every-switch-off entry, the reason fields, the "
          "visible rule, status, the v2.5.1 check and B3's summary; the clock fields (selection_s, "
          "selection_cold_s, e2e_pct, e2e_cold_pct) and run metadata are left out.", "",
          "| Benchmark | Old rows | Compared | Identical | Differ | Not yet replayed |", "|---|---|---|---|---|---|"]
    for b, (n, c, i, oo) in tot.items():
        L.append(f"| {b} | {n} | {c} | {i} | {c - i} | {oo} |")
    L.append("")
    cl, cov = coverage(res)
    L += cl
    for x in res:
        name = f"{x['benchmark']} {x['project']}".strip()
        L.append(f"## {name}")
        L.append("")
        L.append(f"Old {x['old_rows']} rows, new {x['new_rows']}; compared {x['compared']}, identical {x['identical']}."
                 + (f" Not replayed: {len(x['only_old'])}." if x["only_old"] else "")
                 + (f" New only: {', '.join(i[:12] for i in x['only_new'])}." if x["only_new"] else ""))
        if x["differences"]:
            L += ["", "| Item | Field | Old (v2.6.0+order) | New (v2.6.2+order) |", "|---|---|---|---|"]
            for i, v in sorted(x["differences"].items()):
                for p, a, b in v:
                    L.append(f"| {i[:60]} | {p} | {short(a)} | {short(b)} |".replace("\n", " "))
        L.append("")
    out = os.path.join(RES, "ORDERINFILE_V262.md")
    open(out + ".new", "w").write("\n".join(L) + "\n")
    os.replace(out + ".new", out)
    js = os.path.join(RES, "stats", "orderinfile_v262.json")
    open(js + ".new", "w").write(json.dumps(res, indent=1) + "\n")
    os.replace(js + ".new", js)
    print(out)
    print(js)
    for n, v in cov.items():
        print(f"{n}: planned %d, recorded %d, not reproducible %d, not run %d, in no group %d" % v)
    for b, (n, c, i, oo) in tot.items():
        print(f"{b}: old {n}, compared {c}, identical {i}, differ {c - i}, not replayed {oo}")


if __name__ == "__main__":
    sys.exit(main())
