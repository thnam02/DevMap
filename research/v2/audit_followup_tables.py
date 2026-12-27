"""(user, 2026-12-17) The audit follow-up's tables, rendered from the committed outputs: report_changes.json
(audit_report_diff.py), namerts_sources.json (audit_namerts_sources.py), unscored.json (audit_unscored.py) and
sample_plan.json (audit_sample_plan.py). Formatting only: nothing is computed here beyond sums of the stored counts.

  python3 research/v2/audit_followup_tables.py > results/audit/followup_tables.md
"""
import collections
import json
import os
import re

V = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(V, "results", "audit")
NUM = re.compile(r"-?\d+(?:\.\d+)?")


def J(n):
    p = os.path.join(A, n)
    return json.load(open(p)) if os.path.exists(p) else None


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows]
    return out


def same_numbers(a, b):
    return [float(x) for x in NUM.findall(a or "")] == [float(x) for x in NUM.findall(b or "")]


def changes(C):
    L = ["## Follow-up 1: every number that changed in the four regenerated reports", "",
         "Before: the kept copy (`<report>.<date>.md`). After: the regenerated report. Cause: **stale**, the rows changed "
         "after the report was written (the old generator on today's rows gives the after value); **fix**, the generator "
         "fix (audit A1 to A4; the old generator on today's rows gives the before value); **both**. Cells whose numbers "
         "are equal and differ only in format (\"0\" and \"0.0\") are left out and counted.", ""]
    key = lambda c: (c["section"], c["row"], c["column"])
    for k, (al, st, fx) in enumerate(zip(C["all"], C["stale"], C["fix"])):
        name = fx["new"]
        stk = {key(c) for c in st["changed_cells"]}
        fxk = {key(c) for c in fx["changed_cells"]}
        rows, fmt = [], 0
        for c in al["changed_cells"]:
            if same_numbers(c["before"], c["after"]):
                fmt += 1
                continue
            cause = "both" if key(c) in stk and key(c) in fxk else "stale" if key(c) in stk else "fix" if key(c) in fxk else "?"
            rows.append([c["section"], c["row"], c["column"], c["before"], c["after"], cause])
        L += [f"### {name} (old copy {os.path.basename(al['old'])})", "",
              f"{len(rows)} numbers changed; {fmt} format-only cells left out.", ""]
        if rows:
            L += table(["Section", "Row", "Column", "Before", "After", "Cause"], rows) + [""]
        for lab, xs, src in (("Rows only in the old report", al["rows_only_before"], (st, fx, "rows_only_before")),
                             ("Rows only in the new report", al["rows_only_after"], (st, fx, "rows_only_after"))):
            if not xs:
                continue
            sk = {(r["section"], r["row"]) for r in src[0][src[2]]}
            g = collections.OrderedDict()
            for r in xs:
                g.setdefault(r["section"], []).append(r)
            L += [f"{lab} ({len(xs)}), by section:", ""]
            for s, rs in g.items():
                cause = "stale" if all((r["section"], r["row"]) in sk for r in rs) else "fix"
                L.append(f"- {s} ({cause}): " + "; ".join(
                    f"{r['row']} [{', '.join(r['cells'][len(r['row'].split(' | ')):])}]" for r in rs))
            L.append("")
        tb = [t for t in al["text_only_before"] if not t["line"].startswith("Written")]
        ta = [t for t in al["text_only_after"] if not t["line"].startswith("Written")]
        if tb or ta:
            L += ["Text lines changed (the \"Written\" line left out):", ""]
            L += [f"- before, {t['section']}: {t['line'][:400]}" for t in tb]
            L += [f"- after, {t['section']}: {t['line'][:400]}" for t in ta]
            L.append("")
    return L


def namerts(N):
    L = ["## Follow-up 2: each B1 and B1b NameRTS figure, its report, and the not-run entries in its set", "",
         "Not-run entries: NameRTS entries marked `did_not_run` (its own run did not run) on a row the figure's set "
         "covers. \"Counted them\": whether the figure's generator counted them as cases (audit A1: only vo_report.py, "
         "VALUERTS_V25.md, before 2026-12-17). \"Of them breaking\": on a case with a failing test, the set a \"with a "
         "miss\" figure is over. Before and after: the kept copy and the regenerated report. Visible rule where the "
         "report has it. Rows with no not-run entry in their set are listed too (\"—\").", ""]
    rows = []
    for x in N:
        b = x["before"] or {}
        f = lambda k: (x[k] if (b.get(k) or "") == (x[k] or "") else f"{b.get(k) or '—'} → {x[k] or '—'}")
        nr = (str(x["not_run_in_set"]) if x["not_run_in_set"] == x["not_run_in_set_before"]
              else f"{x['not_run_in_set_before']} → {x['not_run_in_set']}")
        nb = (str(x["not_run_in_set_breaking"]) if x["not_run_in_set_breaking"] == x["not_run_in_set_breaking_before"]
              else f"{x['not_run_in_set_breaking_before']} → {x['not_run_in_set_breaking']}")
        cnt = ("yes → no" if x["counted_before"] and (x["not_run_in_set_before"] or x["not_run_in_set"])
               else "no" if (x["not_run_in_set_before"] or x["not_run_in_set"]) else "—")
        rows.append([x["report"].replace("results/", ""), x["section"], x["row"], x["scenario"], f("counted"),
                     f("with_miss"), f("tests_missed") or "", nr, nb, cnt])
    L += table(["Report", "Section", "Row", "Sc.", "Counted", "With a miss", "Tests missed", "Not-run in set",
                "of them breaking", "Counted them"],
               rows) + [""]
    return L


def unscored(U):
    L = ["## Follow-up 3: the 10,107 entries that could not be re-scored", "",
         f"Check against part 3: {U['check']['part3_total']} in part 3, {U['check']['this_total_without_late_rows']} here, "
         f"{len(U['check']['differences'])} differences.", "", "### By benchmark and reason", ""]
    by = collections.Counter()
    for x in U["by_bench_project_tool"]:
        by[(x["bench"], x["reason"])] += x["n"]
    L += table(["Benchmark", "Reason", "Entries"], [[b, r, n] for (b, r), n in sorted(by.items())]) + [""]
    L += ["### By benchmark, project and tool", ""]
    g = collections.defaultdict(collections.Counter)
    for x in U["by_bench_project_tool"]:
        g[(x["bench"], x["project"])][x["tool"]] += x["n"]
    tools = sorted({t for c in g.values() for t in c})
    L += table(["Benchmark", "Project"] + tools + ["Total"],
               [[b, p] + [c.get(t, "") for t in tools] + [sum(c.values())] for (b, p), c in sorted(g.items())]) + [""]
    L += ["### Counted breaking cases of ValueRTS, testmon and NameRTS (B1, B1b; B1b redo: included instances)", "",
          "A case here is a scenario-pair (B1: a commit's S or F; B1b: an instance's R). Units: commits (B1) or "
          "instances (B1b).", ""]
    L += table(["Benchmark", "Tool", "Entry", "Breaking cases", "Re-scorable", "Not re-scorable", "Units", "Units with any not re-scorable"],
               [[c["bench"], c["tool"], c["key"], c["pairs"], c["pairs_rescorable"], c["pairs_not"], c["units"],
                 c["units_with_any_not_rescorable"]] for c in U["counted_breaking"]]) + [""]
    M = U["missed_not_rescorable"]
    L += [f"### Counted entries with a miss that could not be re-scored ({len(M)})", ""]
    L += table(["Benchmark", "Project", "Case", "Sc.", "Tool", "Why", "Missed (visible / original)", "Selection s",
                "Row format", "Stored inputs"],
               [[x["bench"], x["project"], x["id"], x["scenario"], x["tool"], x["why"], f"{x['miss_visible']} / {x['miss']}",
                 x.get("selection_s"), x.get("format"), ", ".join(k for k, v in (x.get("stored") or {}).items() if v) or "none"]
                for x in M]) + [""]
    L += ["Regeneration from stored inputs, without running tests (selection time stored plus 15 s per pair for the "
          "checkout):", ""]
    L += table(["Tool", "Entries", "Inputs kept", "Pairs", "Selection s (stored, sum)", "Estimate s"],
               [[t, v["entries"], v["inputs_kept"], v["pairs"], v["selection_s_sum"], v["estimate_s"]]
                for t, v in U["regeneration"].items()]) + [""]
    return L


def plan(P):
    L = ["## Part 2 run plan (fixed 2026-12-17, before any part 2 run)", "", P["rules"], "",
         "Kept cases: " + ", ".join(f"{b} {len(v)}" for b, v in P["kept"].items()) + ".", "", "### Dropped cases", ""]
    dr = [[b, x["id"], x["reason"]] for b, v in P["dropped"].items() for x in v]
    L += (table(["Benchmark", "Case", "Reason"], dr) if dr else ["None."]) + [""]
    L += [f"### Re-run entries with no stored selection that a kept case covers ({len(P['rerun_entries_covered'])} of "
          f"{P['rerun_entries_total']})", "",
          "This fresh run is the only check these entries get; the others of the "
          f"{P['rerun_entries_total']} are not checked.", ""]
    L += table(["Benchmark", "Case", "Sc.", "Tool", "Why"],
               [[x["bench"], x["id"], x["scenario"], x["tool"], x["why"]] for x in P["rerun_entries_covered"]]) + [""]
    E = P["estimate"]
    L += ["### Time estimate", ""]
    L += table(["Benchmark", "Cases", "Baseline h", "ValueRTS v2.6.0 extra h", "Serial h", "of which sympy h"],
               [[b, v["cases"], v["baseline_h"], v["v260_extra_h"], v["serial_h"], v["sympy_serial_h"]]
                for b, v in E["per_benchmark"].items()]
               + [["Total", E["total"]["cases"], "", "", E["total"]["serial_h"], ""]]) + [""]
    L += [f"Wall clock, longest case first onto 3 workers: about {E['total']['wall_h_3_workers']} h; longest case "
          f"{E['total']['longest_case_h']} h.", ""]
    return L


def main():
    L = []
    C, N, U, P = J("report_changes.json"), J("namerts_sources.json"), J("unscored.json"), J("sample_plan.json")
    if P:
        L += plan(P)
    if C:
        L += changes(C)
    if N:
        L += namerts(N)
    if U:
        L += unscored(U)
    print("\n".join(L))


if __name__ == "__main__":
    main()
