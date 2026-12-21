"""ordering_followup.py (user, 2026-12-21 ~09:35Z): follow-up to ordering.py (PLAN.md section 13), stored data only,
descriptive. Exploratory, added after the main results were seen.

  1. B1b: why testmon's whole-file D@5% (O1) is far below its test-level D@5%. Per case, recomputed with ordering.py's
     own functions (same selections, durations, failing tests, orderings): in the files holding the case's failing
     tests, the tests testmon and ValueRTS select and those files' test time; testmon's T1 split into the time of the
     files run before the failing file and the time inside the failing file before the first failing test; the
     prior files' time split into tests ValueRTS also selects and tests only testmon selects; testmon's stored entries
     that are whole files (no "::"). Per project.
  2. The primary comparison's McNemar at test granularity (ValueRTS v2.6.0 O2 against testmon O1), per benchmark:
     not the declared comparison.
  3. ValueRTS v2.6.0 O1 against O2, file and test granularity: cases detected within each budget by one and not the
     other.
Rows: results/stats/ordering.json (2 and 3); 1 recomputes B1b's cases. Output: results/stats/ORDERING_FOLLOWUP.md and
ordering_followup.json.
"""
from __future__ import annotations

import collections
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ordering as O  # noqa: E402

OUT = O.OUT
NOTE = "**Not the declared comparison.**"


def med(x):
    return statistics.median(x) if x else None


def fmt(x, nd=1, pct=False):
    if x is None:
        return "-"
    return f"{100 * x:.{nd}f}%" if pct else f"{x:.{nd}f}"


def first_hit(seq, dur, fails):
    """(index, time before the failing file, time inside the failing file before the failing entry, the file)."""
    fs = set(fails)
    whole = {f for f in fs if "::" not in f}
    acc = 0.0
    cur, in_file = None, 0.0
    before = 0.0
    for n in seq:
        f = n.split("::", 1)[0]
        if f != cur:
            before += in_file
            cur, in_file = f, 0.0
        d = dur.get(n) or 0.0
        in_file += d
        acc += d
        if n in fs or f in whole:
            return acc, before, in_file, f
    return 0.0, 0.0, 0.0, None   # caught at collection, before any test (as ordering.t1)


def part1():
    cs = [c for c in O.cases() if c["bench"] == "B1b"]
    rows = []
    for c in cs:
        base, _ = O.base_outcomes(c)
        if not base:
            continue
        dur = {n: v[1] for n, v in base.items()}
        U = list(base)
        sc = c["row"][c["sc"]]
        ra = (sc.get("tools") or {}).get("run_all") or {}
        total = ra.get("test_s") or sum(dur.get(n) or 0 for n in U) or 1e-9
        lists = O.tool_lists(c, U)
        tm, tm_mark = lists["testmon"]
        vr, _ = lists["v2.6.0"]
        o2 = O.o2_side(c)
        if o2 is None:
            t2 = O.o2_from_trace(c)
            o2 = t2["counts"] if t2 else None
        o2 = {k: tuple(v) for k, v in (o2 or {}).items()}
        raw = O.sel_of(sc.get("selections"), "testmon")
        raw = list(raw) + list(O.sel_of(sc.get("selections"), "testmon_always_added") or []) if isinstance(raw, list) else []
        file_entries = [n for n in raw if "::" not in n]
        fail = list(sc.get("failing") or [])
        ffiles = sorted({f.split("::", 1)[0] for f in fail})
        byfile = collections.defaultdict(list)
        for n in U:
            byfile[n.split("::", 1)[0]].append(n)
        tms, vrs = set(tm), set(vr)
        files = []
        for f in ffiles:
            ts = byfile.get(f, [])
            files.append({"file": f, "tests": len(ts), "test_s": sum(dur.get(n) or 0 for n in ts),
                          "testmon_n": sum(1 for n in ts if n in tms), "testmon_s": sum(dur.get(n) or 0 for n in ts if n in tms),
                          "valuerts_n": sum(1 for n in ts if n in vrs), "valuerts_s": sum(dur.get(n) or 0 for n in ts if n in vrs)})
        r = {"project": c["project"], "id": c["row"]["id"], "sc": c["sc"], "total_s": total, "testmon_mark": tm_mark,
             "testmon_selected": len(tm), "valuerts_selected": len(vr), "testmon_file_entries": len(file_entries),
             "testmon_file_entry_tests": sum(len(byfile.get(f, [])) for f in file_entries), "failing_files": files}
        for tool, sel, ordg, fl in (("testmon", tm, "O1", O.caught(c, "testmon")[0]),
                                    ("valuerts", vr, "O2", O.caught(c, "v2.6.0")[0])):
            for g in ("file", "test"):
                seq = O.order(sel, ordg, dur, g, o2)
                h = first_hit(seq, dur, fl) if fl else None
                e = {"T1": None if h is None else h[0] / total}
                if h is not None and h[3] is None:
                    e["collection_catch"] = True
                if h is not None and h[3] is not None and g == "file":
                    e.update({"before_files_s": h[1], "in_file_s": h[2], "file": h[3]})
                    pos = {n: i for i, n in enumerate(seq)}
                    first_f = min(i for n, i in pos.items() if n.split("::", 1)[0] == h[3])
                    prior = seq[:first_f]
                    e["prior_files"] = len({n.split("::", 1)[0] for n in prior})
                    e["prior_s_also_valuerts"] = sum(dur.get(n) or 0 for n in prior if n in vrs)
                    e["prior_s_only_testmon"] = sum(dur.get(n) or 0 for n in prior if n not in vrs)
                    e["prior_tests"] = len(prior)
                    if tool == "testmon":
                        e["prior_s_from_file_entries"] = sum(dur.get(n) or 0 for n in prior
                                                             if n.split("::", 1)[0] in set(file_entries))
                r[f"{tool}_{g}"] = e
        rows.append(r)
    return rows


def part1_md(rows):
    L = ["## 1. B1b: testmon's whole-file D@5% against its test-level D@5%", "",
         "Recomputed with ordering.py's functions (same selections, base durations, failing tests and orderings; "
         "testmon O1, ValueRTS O2). Whole-file rule: each tool's selected tests of a file run together, the files "
         "in order of their best key (O1: the file's shortest selected test); inside a file, collection order.", ""]
    agree = sum(1 for r in rows for t in ("testmon", "valuerts") for g in ("file", "test")
                if r[f"{t}_{g}"]["T1"] is not None)
    L += [f"Cases recomputed: {len(rows)} (T1 values recomputed: {agree}).", "",
          "### Per project: the files holding the failing tests", "",
          "Medians over the project's cases, summed over each case's failing files.", "",
          "| project | cases | testmon D@5% file / test | ValueRTS O2 D@5% file / test | failing files | tests in them "
          "| testmon selects there | ValueRTS selects there | their test time (s) | testmon's share of it | "
          "ValueRTS's share of it |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    byp = collections.defaultdict(list)
    for r in rows:
        byp[r["project"]].append(r)
    d5 = lambda e: e["T1"] is not None and e["T1"] <= 0.05
    for p, rs in sorted(byp.items()):
        ff = [r["failing_files"] for r in rs]
        s = lambda k: med([sum(f[k] for f in x) for x in ff])
        share = lambda k: med([sum(f[k] for f in x) / sum(f["test_s"] for f in x) for x in ff if sum(f["test_s"] for f in x) > 0])
        L.append(f"| {p} | {len(rs)} | {sum(d5(r['testmon_file']) for r in rs)} / {sum(d5(r['testmon_test']) for r in rs)} | "
                 f"{sum(d5(r['valuerts_file']) for r in rs)} / {sum(d5(r['valuerts_test']) for r in rs)} | "
                 f"{fmt(med([len(x) for x in ff]), 0)} | {fmt(s('tests'), 0)} | {fmt(s('testmon_n'), 0)} | "
                 f"{fmt(s('valuerts_n'), 0)} | {fmt(s('test_s'))} | {fmt(share('testmon_s'), 0, True)} | "
                 f"{fmt(share('valuerts_s'), 0, True)} |")
    flip = [r for r in rows if d5(r["testmon_test"]) and not d5(r["testmon_file"])]
    L += ["", f"### The {len(flip)} cases testmon detects within 5% at test level but not with whole files", "",
          "Where testmon's whole-file T1 goes: the files run before the failing file, and inside the failing file before "
          "the first failing test. The prior files' time is split into tests ValueRTS also selects and tests only "
          "testmon selects; and the part from testmon's stored whole-file entries (a file entry, no \"::\": every test "
          "of the file).", "",
          "| project | cases | median T1 file / test | median share of T1 before the failing file | median prior files | "
          "median share of the prior time in tests ValueRTS also selects | median share of the prior time from whole-file "
          "entries | ValueRTS O2 file detects within 5% |", "|---|---|---|---|---|---|---|---|"]
    byp2 = collections.defaultdict(list)
    for r in flip:
        byp2[r["project"]].append(r)
    for p, rs in sorted(byp2.items()) + [("all", flip)]:
        ef = [r["testmon_file"] for r in rs]
        pri = [e["before_files_s"] / (e["before_files_s"] + e["in_file_s"]) for e in ef if e["before_files_s"] + e["in_file_s"] > 0]
        also = [e["prior_s_also_valuerts"] / (e["prior_s_also_valuerts"] + e["prior_s_only_testmon"]) for e in ef
                if e["prior_s_also_valuerts"] + e["prior_s_only_testmon"] > 0]
        fe = [e["prior_s_from_file_entries"] / (e["prior_s_also_valuerts"] + e["prior_s_only_testmon"]) for e in ef
              if e["prior_s_also_valuerts"] + e["prior_s_only_testmon"] > 0]
        L.append(f"| {p} | {len(rs)} | {fmt(med([e['T1'] for e in ef]), 1, True)} / "
                 f"{fmt(med([r['testmon_test']['T1'] for r in rs]), 1, True)} | {fmt(med(pri), 0, True)} | "
                 f"{fmt(med([e['prior_files'] for e in ef]), 0)} | {fmt(med(also), 0, True)} | {fmt(med(fe), 0, True)} | "
                 f"{sum(d5(r['valuerts_file']) for r in rs)} of {len(rs)} |")
    L += ["", "### Selection size", "",
          "| project | cases | median tests selected: testmon / ValueRTS | cases with whole-file entries in testmon's "
          "selection | median tests those entries add |", "|---|---|---|---|---|"]
    for p, rs in sorted(byp.items()):
        fe = [r for r in rs if r["testmon_file_entries"]]
        L.append(f"| {p} | {len(rs)} | {fmt(med([r['testmon_selected'] for r in rs]), 0)} / "
                 f"{fmt(med([r['valuerts_selected'] for r in rs]), 0)} | {len(fe)} | "
                 f"{fmt(med([r['testmon_file_entry_tests'] for r in fe]), 0)} |")
    return L


def mcn(rows, bench, a, b, budget="0.05"):
    pairs = []
    for r in rows:
        if r.get("bench") != bench or "tools" not in r:
            continue
        x = r["tools"].get(a[0], {}).get("orders", {}).get(a[1])
        y = r["tools"].get(b[0], {}).get("orders", {}).get(b[1])
        if x and y:
            pairs.append((x["D"][budget], y["D"][budget]))
    m = O.mcnemar(pairs) if pairs else None
    if m:
        m["both"] = sum(1 for x, y in pairs if x and y)
        m["neither"] = sum(1 for x, y in pairs if not x and not y)
    return m


def main():
    d = json.load(open(os.path.join(OUT, "ordering.json")))
    rows = d["cases"]
    L = ["# Failure-first ordering: follow-up", "",
         f"**{O.LABEL}** Stored data only; descriptive. Generated by `research/v2/ordering_followup.py` from "
         "`results/stats/ordering.json` (2, 3) and ordering.py's own functions (1).", ""]
    p1 = part1()
    L += part1_md(p1)
    # 2
    L += ["", "## 2. ValueRTS O2 against testmon O1, test granularity, D@5%", "", NOTE + " The declared comparison orders "
          "whole test files (ORDERING.md). Exact McNemar per benchmark; Holm over the four benchmarks shown for reference "
          "only.", "", "| benchmark | cases | both | ValueRTS only | testmon only | neither | p | Holm p (reference) |",
          "|---|---|---|---|---|---|---|---|"]
    p2 = {b: mcn(rows, b, ("v2.6.0", "O2/test"), ("testmon", "O1/test")) for b in O.BENCHES}
    p2 = {b: v for b, v in p2.items() if v}
    hp = O.holm({b: v["p"] for b, v in p2.items()})
    for b, v in p2.items():
        v["holm_p"] = hp[b]
        L.append(f"| {b} | {v['n']} | {v['both']} | {v['v_only']} | {v['t_only']} | {v['neither']} | {v['p']:.4g} | "
                 f"{hp[b]:.4g} |")
    # 3
    L += ["", "## 3. ValueRTS v2.6.0: O2 (trace ranking) against O1 (shortest first)", "",
          "Cases detected within each budget by one ordering and not the other (O2 only / O1 only); both orderings run on "
          "the same stored selection. Exact McNemar p at 5%, descriptive.", "",
          "| benchmark | granularity | cases | 1% O2 only / O1 only | 5% O2 only / O1 only | 10% O2 only / O1 only | "
          "25% O2 only / O1 only | net at 5% | p at 5% |", "|---|---|---|---|---|---|---|---|---|"]
    p3 = {}
    for b in O.BENCHES:
        for g in ("file", "test"):
            cells, n = [], None
            for bb in O.BUDGETS:
                m = mcn(rows, b, ("v2.6.0", f"O2/{g}"), ("v2.6.0", f"O1/{g}"), str(bb))
                if not m:
                    continue
                n = m["n"]
                cells.append(m)
                p3.setdefault(f"{b}/{g}", {})[str(bb)] = m
            if not cells:
                continue
            m5 = p3[f"{b}/{g}"]["0.05"]
            L.append(f"| {b} | {g} | {n} | " + " | ".join(f"{m['v_only']} / {m['t_only']}" for m in cells) +
                     f" | {m5['v_only'] - m5['t_only']:+d} | {m5['p']:.3g} |")
    L += ["", "(O2 needs the trace's per-test counts; a case without them has no O2 entry and is left out of both "
          "columns.)", ""]
    os.makedirs(OUT, exist_ok=True)
    json.dump({"part1_b1b": p1, "part2_test_granularity": p2, "part3_o2_vs_o1": p3},
              open(os.path.join(OUT, "ordering_followup.json"), "w"), default=str, indent=1)
    open(os.path.join(OUT, "ORDERING_FOLLOWUP.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
