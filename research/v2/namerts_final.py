"""namerts_final.py (user, 2026-12-23 ~05:30Z: "the NameRTS isolation queue is empty: send me the final
NAMERTS_ISOLATED_VS_ONEPROCESS.md and the final NameRTS tables for B1, B1b, B3 and held-out (complete cases, cases with
no failing test selected, mean and median share of test time), with the number of isolated and single-process pairs per
project").

NameRTS's result per counted case: the isolated entry where the pair has one (nriso_compare.pairs(): the PC's
results/namerts_isolation_full.json and the cloud's merged results/cloud/nriso/BENCH-PROJECT.json; a pair with an error,
listed by a memory record as not run, or whose isolated run gave no selection, has none), else NameRTS's stored
single-process entry of the v2.6.0 rowset (stats_ab.load, the paper's case set), labelled with why it is single-process.
Pairs finished in isolation stay isolated (user, 2026-12-22). Scores are the entries' own (stored outcomes, plain-run
universe and times): missed_visible the main rule, the original (missed) in brackets.

Per bench and project: cases, breaking cases (a failing test), complete (breaking, no failing test missed), no failing
test selected (breaking, every failing test missed), mean and median test-time share over the cases with a share,
NameRTS did not run (no selection: left out of the share, never complete), pairs isolated and single-process. Pooled per
bench beside the same figures from the stored single-process entries for every case.

(user, 2026-12-23) Held-out: go given for its isolation (cloud/nriso_cloud.sh heldout, records keyed HO/PROJECT/ID12,
bench "held-out"); its pairs with an isolated record are isolated as B1's, the others keep the stored rows ("one
process, provisional"), labelled as not yet run.

(2026-12-25) Held-out isolation finished on the cloud (results/cloud/nriso/heldout-*.json, 300 pairs; machine "cloud",
no timing claim): pooled held-out is also given without fsspec (standing decision: fsspec kept, pooled with and
without it); the rule line at the top.

Output: results/stats/NAMERTS_FINAL.md and namerts_final.json.
"""
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nriso_compare as NC  # noqa: E402

OUT = os.path.join(HERE, "results", "stats")
ARROW = "→"
HO_NOFS = "held-out without fsspec"   # (2026-12-25) pooled held-out with and without fsspec
RULE = ("**Scoring rule: missed_visible (the visible rule) is the main figure; the original rule (missed) "
        "beside it in brackets.**")

# why a project's pairs without an isolated entry are single-process (from the records named)
WHY = {
    ("B1", "sympy"): "did not run in isolation (memory): one live process per test file, ~195 GB per pair, 125 GiB machine",
    ("B1", "pylint"): "NameRTS's own mode for pylint is one process (ISOLATION_MULTIPROC_N = 1): the stored rows are its mode",
    ("B1b", "pylint-dev__pylint"): "NameRTS's own mode for pylint is one process (n = 1): the stored rows are its mode",
    ("B3", "pylint-dev__pylint"): "NameRTS's own mode for pylint is one process (n = 1): the stored rows are its mode",
    ("B1b", "pytest-dev__pytest"): "no isolation run planned: NameRTS's own run recorded nothing on these pairs "
                                   "(NAMERTS_FULL_RERUN_PLAN.md)",
    ("B3", "pytest-dev__pytest"): "no isolation run planned: as B1b pytest (NameRTS's own run records nothing)",
    ("B1", "sqlalchemy"): "isolation not run: queued but never started on the cloud; NameRTS's stored runs stop at "
                          "collection on two *_py314.py files (results/b1/NAMERTS_DID_NOT_RUN.md)",
    # (user, 2026-12-23) go given: held-out isolation on the cloud (cloud/nriso_cloud.sh heldout)
    ("held-out", "*"): "isolation rerun: go given 2026-12-23 (user); these pairs have no isolated result yet (not yet "
                       "run): the stored rows, marked \"one process, provisional\"",
}


def why(bench, proj, mem):
    for d in mem.get((bench, proj), []):
        if d.get("pair_ids") == "all":     # a job left out (user, 2026-12-22): its record's own reason
            return f"{d['status']}: {d['why']} ({d['file']})"
    if (bench, proj) in WHY:
        return WHY[(bench, proj)]
    if bench == "held-out":
        return WHY[("held-out", "*")]
    return None


def iso_index(ps, mem):
    """{(bench, project, id): isolated entry} for pairs with an isolated record (no error, not listed as not run)"""
    skip = {}
    for (b, p), v in mem.items():
        for d in v:
            if isinstance(d.get("pair_ids"), list):
                skip.setdefault((b, p), set()).update(i[:12] for i in d["pair_ids"])
    out = {}
    for k, r in ps.items():
        b, p, i = r.get("bench"), r.get("project"), str(r.get("id"))
        if r.get("error") or i[:12] in skip.get((b, p), ()) or not r.get("isolated"):
            continue
        out[(b, p, i)] = r["isolated"]
    return out


def find_iso(idx, bench, proj, rid):
    """the isolated entry of this case's pair: same bench, project and full id (B1 commit ids may be cut to 12; B1b and
    B3 instance ids share their first 12 characters, so they must match whole)"""
    for (b, p, i), e in idx.items():
        if b == bench and NC.same_project(p, proj) and (i == rid or (len(i) >= 12 and len(rid) >= 12 and i.isalnum()
                                                                      and (rid.startswith(i) or i.startswith(rid)))):
            return e
    return None


def usable(e):
    return bool(e) and not e.get("did_not_run") and e.get("selected") is not None


def tally(a, e, x):
    """one case into accumulator a: e = NameRTS's entry, x = the case's scenario record"""
    a["cases"] += 1
    fail = set(x.get("failing") or [])
    a["breaking"] += bool(fail)
    if not usable(e):
        a["did_not_run"] += 1
        return
    if e.get("time_share") is not None:
        a["share"].append(e["time_share"])
    if fail:
        mv, mo = set(e.get("missed_visible") or []) & fail, set(e.get("missed") or []) & fail
        a["complete"] += not mv
        a["complete_o"] += not mo
        a["none"] += fail <= mv
        a["none_o"] += fail <= mo


def new_acc():
    return {"cases": 0, "breaking": 0, "complete": 0, "complete_o": 0, "none": 0, "none_o": 0, "did_not_run": 0,
            "share": [], "pairs_iso": set(), "pairs_single": set(), "pairs_iso_failed": set(), "pairs_iso_crashed": set()}


CRASH = ("node down", "signal 11")


def crashed(iso):
    """(user, 2026-12-23) the isolated run ended by a native crash in the test run: a pytest-xdist worker "node down" or
    terminated by signal 11, with no kill for memory (namerts_isolation.py's did_not_run text)"""
    t = " ".join(str((e or {}).get("did_not_run") or "") for e in (iso or {}).values() if isinstance(e, dict)).lower()
    return any(w in t for w in CRASH) and "kill for memory in the kernel log)" in t and "no kill for memory" in t


def main():
    import paper_checks as PC
    import stats_ab as SA
    PC.with_rowset("v2.6.0")
    cs = SA.load()
    cs = cs[0] if isinstance(cs, tuple) else cs
    ps, _ = NC.pairs()
    mem = NC.memory_skipped()
    idx = iso_index(ps, mem)
    acc, before = {}, {}
    for c in cs:
        b, p, rid, sc = c["bench"], c["project"], str(c["id"]), c["sc"]
        x = c["row"].get(sc) or {}
        stored = (x.get("tools") or {}).get("namerts")
        # (user, 2026-12-23) held-out too: its isolated records (bench "held-out", full commit id) match as B1's
        iso = find_iso(idx, b, p, rid)
        e = (iso or {}).get(sc) if iso else None
        failed = bool(iso) and not usable(e)
        if failed:     # the isolated run gave no selection: the pair takes the stored single-process entry
            e = None
        mode = "isolated" if e else "single"
        a = acc.setdefault((b, p), new_acc())
        if failed:
            a["pairs_iso_failed"].add(rid)
            if crashed(iso):
                a["pairs_iso_crashed"].add(rid)
        a["pairs_iso" if mode == "isolated" else "pairs_single"].add(rid)
        tally(a, e or stored, x)
        tally(before.setdefault(b, new_acc()), stored, x)
        if b == "held-out" and p != "fsspec":
            tally(before.setdefault(HO_NOFS, new_acc()), stored, x)
    pct = lambda v: "—" if v is None else f"{100 * v:.1f}"  # noqa: E731
    mean = lambda v: statistics.mean(v) if v else None  # noqa: E731
    med = lambda v: statistics.median(v) if v else None  # noqa: E731
    L = ["# NameRTS final tables: B1, B1b, B3, held-out", "", RULE, "",
         "Generated by `research/v2/namerts_final.py`. NameRTS's result per counted case (the paper's case set, rowset "
         "v2.6.0): the **isolated** entry where the pair has one (NameRTS's own mode, `pytest -n <n> --dist=isolation`; "
         "files as in NAMERTS_ISOLATED_VS_ONEPROCESS.md), else the stored **single-process** entry, labelled with why. "
         "**missed_visible is the main rule**; the original rule in brackets. *Breaking*: the case has a failing test; "
         "*complete*: breaking and no failing test missed; *no failing test selected*: breaking and every failing test "
         "missed; *did not run*: NameRTS gave no selection (never complete, left out of the share). Share: the selected "
         "tests' share of the plain-run test time, over the cases with one.", "",
         "| Bench | Project | Cases | Pairs isolated | Pairs single-process | Breaking | Complete | No failing test selected "
         "| NameRTS did not run | Mean share % | Median share % |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    tot, js = {}, {}
    order = {"B1": 0, "B1b": 1, "B3": 2, "held-out": 3, HO_NOFS: 4}
    for (b, p), a in sorted(acc.items(), key=lambda kv: (order.get(kv[0][0], 9), kv[0][1])):
        sh = a["share"]
        L.append(f"| {b} | {p} | {a['cases']} | {len(a['pairs_iso'])} | {len(a['pairs_single'])} | {a['breaking']} | "
                 f"{a['complete']} ({a['complete_o']}) | {a['none']} ({a['none_o']}) | {a['did_not_run']} | "
                 f"{pct(mean(sh))} | {pct(med(sh))} |")
        for tb in (b, HO_NOFS) if (b == "held-out" and p != "fsspec") else (b,):
            t = tot.setdefault(tb, new_acc())
            for k in ("cases", "breaking", "complete", "complete_o", "none", "none_o", "did_not_run"):
                t[k] += a[k]
            t["share"] += sh
            for k in ("pairs_iso", "pairs_single", "pairs_iso_failed", "pairs_iso_crashed"):
                t[k] |= {(p, i) for i in a[k]}
        js[f"{b}/{p}"] = {k: (len(v) if isinstance(v, set) else v) for k, v in a.items() if k != "share"} | {
            "mean_share": mean(sh), "median_share": med(sh),
            "single_process_why": why(b, p, mem) if a["pairs_single"] else None}
    L += ["", "Pooled per benchmark (held-out also without fsspec):", "",
          "| Bench | Cases | Pairs isolated | Pairs single-process | Breaking | Complete | No failing test selected | "
          "NameRTS did not run | Mean share % | Median share % |", "|---|---|---|---|---|---|---|---|---|---|"]
    for b, t in sorted(tot.items(), key=lambda kv: order.get(kv[0], 9)):
        L.append(f"| {b} | {t['cases']} | {len(t['pairs_iso'])} | {len(t['pairs_single'])} | {t['breaking']} | "
                 f"{t['complete']} ({t['complete_o']}) | {t['none']} ({t['none_o']}) | {t['did_not_run']} | "
                 f"{pct(mean(t['share']))} | {pct(med(t['share']))} |")
    L += ["", "Pooled, this table against the stored single-process entries for every case (the figures used until "
          "now):", "",
          f"| Bench | Complete: stored {ARROW} final | No failing test selected: stored {ARROW} final | "
          f"Did not run: stored {ARROW} final | Mean share %: stored {ARROW} final | Median share %: stored {ARROW} final |",
          "|---|---|---|---|---|---|"]
    for b, t in sorted(tot.items(), key=lambda kv: order.get(kv[0], 9)):
        o = before[b]
        L.append(f"| {b} | {o['complete']} ({o['complete_o']}) {ARROW} {t['complete']} ({t['complete_o']}) | "
                 f"{o['none']} ({o['none_o']}) {ARROW} {t['none']} ({t['none_o']}) | {o['did_not_run']} {ARROW} "
                 f"{t['did_not_run']} | {pct(mean(o['share']))} {ARROW} {pct(mean(t['share']))} | "
                 f"{pct(med(o['share']))} {ARROW} {pct(med(t['share']))} |")
    L += ["", "Why the single-process pairs are single-process:", ""]
    for k, v in js.items():
        if v["pairs_iso_crashed"]:
            L.append(f"- {k}: {v['pairs_iso_crashed']} of its single-process pairs: **isolated run crashed (native crash "
                     "in the test run)**: a pytest-xdist worker \"node down\" or terminated by signal 11, no kill for "
                     "memory; not rerun (user, 2026-12-23); the stored single-process entry is used, labelled")
        if v["pairs_iso_failed"] - v["pairs_iso_crashed"]:
            L.append(f"- {k}: {v['pairs_iso_failed'] - v['pairs_iso_crashed']} of its single-process pairs: the isolated "
                     "run gave no selection (NameRTS did not run in it); the stored single-process entry is used")
        # (2026-12-23) the pairs whose isolated run gave no selection are listed above; the rest have no isolated result
        if v["pairs_single"] - v["pairs_iso_failed"]:
            L.append(f"- {k}: {v['pairs_single'] - v['pairs_iso_failed']} pairs with no isolated result: "
                     f"{v['single_process_why'] or 'no isolated entry in the files read'}")
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "NAMERTS_FINAL.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    json.dump(js, open(os.path.join(OUT, "namerts_final.json"), "w"), indent=1, default=list)
    print("\n".join(L))


if __name__ == "__main__":
    main()
