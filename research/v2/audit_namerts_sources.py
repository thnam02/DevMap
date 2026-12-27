"""(user, 2026-12-17) Audit follow-up 2: every NameRTS figure for B1 and B1b in the four regenerated reports (instances or
commits counted, with a miss, tests missed; the visible rule), before and after the regeneration, which report and table
it comes from, how many NameRTS entries whose own run did not run (`did_not_run`) are in the set the figure covers, and
whether the figure counted them.

Read-only. The reports are read with audit_report_diff.parse; the not-run entries are counted from the stored rows. Which
generator counts them (from the code, audit A1): vo_report.py (VALUERTS_V25.md) did before 2026-12-17; b1.py report,
b1b.py report and visible.py write never did.

  python3 research/v2/audit_namerts_sources.py [OUT_JSON]   (default results/audit/namerts_sources.json)
"""
import json
import os
import re
import sys

V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
import audit_report_diff as D  # noqa: E402
import audit_rescore as A  # noqa: E402

RES = A.RES
REPORTS = [("b1/report.md", "b1/report.2026-12-15.md", "b1.py report"),
           ("b1/VALUERTS_V25.md", "b1/VALUERTS_V25.2026-12-16.md", "vo_report.py"),
           ("b1b/report.md", "b1b/report.2026-12-09.md", "b1b.py report"),
           ("SCORING_VISIBLE.md", "SCORING_VISIBLE.2026-12-10.md", "visible.py write")]
COUNTED_BEFORE = {"vo_report.py"}   # audit A1


def dnr_sets():
    """{(group, project, scenario): [not-run entries, of them included (B1b), of them breaking, included and breaking]}
    (breaking: the scenario has a failing test, the set a "with a miss" figure is over)"""
    out = {}

    def add(k, inc, brk):
        a = out.setdefault(k, [0, 0, 0, 0])
        a[0] += 1
        a[1] += bool(inc)
        a[2] += bool(brk)
        a[3] += bool(inc) and bool(brk)
    for p in A.B1_PROJECTS:
        for g, rows in (("B1", A.last_rows(A.rows_files(os.path.join(RES, "b1", p)))),
                        ("B1 redo", A.last_rows([os.path.join(RES, "b1", p, "valuerts-v2.5.1", "rows.jsonl")]))):
            for r in rows.values():
                for sc in "SF":
                    e = ((r.get(sc) or {}).get("tools") or {}).get("namerts")
                    if r.get("status") == "ok" and isinstance(e, dict) and e.get("did_not_run"):
                        add((g, p, sc), True, (r.get(sc) or {}).get("failing"))
    main = A.last_rows(A.rows_files(os.path.join(RES, "b1b")))
    inc = {k: (v.get("inclusion") or {}).get("included") for k, v in main.items()}
    for g, rows in (("B1b", main), ("B1b redo", A.last_rows([os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")]))):
        for r in rows.values():
            e = ((r.get("R") or {}).get("tools") or {}).get("namerts")
            if isinstance(e, dict) and e.get("did_not_run"):
                add((g, r["repo"], "R"), inc.get(r["id"]), (r.get("R") or {}).get("failing"))
    return out


def figures(path):
    """[(section, row, scenario, counted, with a miss, tests missed)] of the NameRTS rows of one report."""
    rows, _ = D.parse(path)
    out = []
    for (sec, _h, lab, *n), (h, c) in rows.items():
        if not any("namerts" in x.lower() for x in c[:3]) or "Adjustments" in sec:
            continue
        cell = dict(zip(h, c))
        g = lambda *names: next((cell[k] for k in names if k in cell), "")
        sc = cell.get("Scenario") or (re.search(r"Scenario (\w)", sec).group(1) if "Scenario" in sec else "R")
        counted = g("Pairs", "Bugs (ran / instances)", "Breaking pairs") or g("Full suite").split(" of ")[-1]
        miss = g("Breaking pairs with a missed failure", "Bugs with a missed failure", "Visible rule", "(b) visible")
        tests = g("Failing tests missed")
        out.append({"section": sec, "row": lab + (n[0] if n else ""), "scenario": sc, "counted": counted,
                    "with_miss": miss, "tests_missed": tests})
    return out


def set_of(report, f):
    """The (group, project) the figure covers; project None for a total."""
    s = f["section"]
    if report == "b1/report.md":
        return [("B1", s.split(" / ")[0])]
    if report == "b1/VALUERTS_V25.md":
        if s.startswith("B1b (all"):
            return [("B1b redo", None)]
        if s.startswith("B1b (run in full"):
            return [("B1b", "sympy__sympy")]
        m = re.match(r"B1 (\w+)( \(run in full)?", s)
        return [("B1" if m.group(2) else "B1 redo", m.group(1))] if m else []
    if report == "b1b/report.md":
        return [("B1b", s.split(" / ")[0])]
    grp = s.split(" / ")[0]
    proj = f["row"].split(" | ")[0] if " | " in f["row"] else None
    return [(grp, proj)] if grp in ("B1", "B1 redo", "B1b", "B1b redo") else []


def main():
    out_p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, "audit", "namerts_sources.json")
    dnr = dnr_sets()
    res = []
    for new, old, gen in REPORTS:
        before = {(f["section"], f["row"]): f for f in figures(os.path.join(RES, old))}
        for f in figures(os.path.join(RES, new)):
            sets = set_of(new, f)
            if not sets:
                continue
            n_dnr = n_inc = n_brk = n_incbrk = 0
            for grp, proj in sets:
                for (g, p, sc), (a, b, c, d) in dnr.items():
                    if g == grp and (proj is None or p == proj) and sc == f["scenario"]:
                        n_dnr += a
                        n_inc += b
                        n_brk += c
                        n_incbrk += d
            # the B1b views count included instances (b1b/report.md's main table; VALUERTS_V25.md and SCORING_VISIBLE.md
            # from 2026-12-17); its "every instance that ran" table (row numbered #2) counts all
            every = (new == "b1b/report.md" and f["row"].endswith("#2")) or not sets[0][0].startswith("B1b")
            in_set = n_dnr if every else n_inc
            in_set_brk = n_brk if every else n_incbrk
            b = before.get((f["section"], f["row"]))
            res.append({"report": "results/" + new, "generator": gen, **f,
                        "before": None if b is None else {k: b[k] for k in ("counted", "with_miss", "tests_missed")},
                        "not_run_in_set": in_set, "not_run_in_set_breaking": in_set_brk,
                        "not_run_in_set_breaking_before": (n_brk if sets[0][0] == "B1b redo" else in_set_brk),
                        "not_run_in_set_before": (n_dnr if sets[0][0] == "B1b redo"
                                                  else in_set),
                        "counted_before": gen in COUNTED_BEFORE, "counted_after": False})
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    json.dump(res, open(out_p, "w"), indent=1)
    for x in res:
        if x["not_run_in_set"] or x["not_run_in_set_before"]:
            print(x["report"], "|", x["section"], "|", x["row"], "|", x["before"], "->",
                  {k: x[k] for k in ("counted", "with_miss", "tests_missed")}, "| dnr", x["not_run_in_set_before"], "->",
                  x["not_run_in_set"], "| counted before", x["counted_before"])
    print(len(res), "figures;", out_p)


if __name__ == "__main__":
    main()
