"""(user, 2026-12-17) The audit's tables, rendered from the committed outputs of audit_part1.py, audit_rescore.py and
audit_sample.py (results/audit/*.json). Formatting only: no number is computed here beyond sums of the stored counts.

  python3 research/v2/audit_tables.py > results/audit/tables.md
"""
import collections
import json
import os

V = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(V, "results", "audit")
TOOLS = ["proviso", "traditional", "testmon", "namerts", "ekstap", "tdad", "run_all"]


def J(n):
    p = os.path.join(A, n)
    return json.load(open(p)) if os.path.exists(p) else None


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


def part1(P):
    L = ["## Part 1 tables", ""]
    for b in ("B1", "B1-H"):
        x = P[b]
        L += [f"### {b}: cases (pairs)", ""]
        reasons = sorted({k for v in x["projects"].values() for k in v["case_buckets"]})
        rows = []
        for p, v in x["projects"].items():
            cb = v["case_buckets"]
            rows.append([p, v["planned"], v["in_rows_files"]] + [cb.get(k, 0) for k in reasons]
                        + [sum(cb.values()), "yes" if sum(cb.values()) == v["planned"] else "**no**"])
        tot = [sum(r[i] for r in rows) for i in range(1, len(rows[0]) - 1)]
        rows.append(["**all**"] + tot + ["yes" if tot[-1] == tot[0] else "**no**"])
        L += table(["Project", "Planned", "With a live row"] + reasons + ["Sum", "Adds up"], rows)
        L += ["", f"Planned list: {next(iter(x['projects'].values()))['planned_from']}.", ""]
        L += [f"### {b}: per tool and scenario, over the planned cases", ""]
        tools = sorted({t for v in x["projects"].values() for sc in v["tools"].values() for t in sc},
                       key=lambda t: (TOOLS.index(t) if t in TOOLS else 99, t))
        for sc in ("S", "F"):
            keys = sorted({k for v in x["projects"].values() for t in tools for k in v["tools"][sc].get(t, {})})
            rows = []
            for t in tools:
                agg = collections.Counter()
                for v in x["projects"].values():
                    agg.update(v["tools"][sc].get(t, {}))
                inproj = [p for p, v in x["projects"].items() if t in v["tools"][sc]]
                planned = sum(x["projects"][p]["planned"] for p in inproj)
                rows.append([t] + [agg.get(k, 0) for k in keys] + [sum(agg.values()), planned,
                             "yes" if sum(agg.values()) == planned else "**no**",
                             "all" if len(inproj) == len(x["projects"]) else ", ".join(inproj)])
            L += [f"Scenario {sc}:", ""] + table(["Tool"] + keys + ["Sum", "Planned (projects with the tool)", "Adds up", "Projects"], rows) + [""]
    for b in ("B1b", "B3"):
        x = P[b]
        L += [f"### {b}: cases", "", f"Planned {x['planned']} ({x['planned_from']}); with a live row {x['with_row']}; "
              f"rows not in the planned list {x['rows_not_planned']}.", ""]
        cb = sorted(x["case_buckets"].items(), key=lambda kv: (-kv[1], kv[0]))
        L += table(["Bucket", "Cases"], cb + [("**sum**", f"{x['bucket_total']} (planned {x['planned']}: "
                                                         f"{'adds up' if x['bucket_total'] == x['planned'] else 'DOES NOT add up'})")])
        L += ["", f"{b}: per tool, over the {x['case_buckets'].get('counted', 0)} counted cases", ""]
        keys = sorted({k for v in x["tools_on_counted"].values() for k in v})
        L += table(["Tool"] + keys, [[t] + [v.get(k, 0) for k in keys] for t, v in x["tools_on_counted"].items()]) + [""]
    L += ["### Cases with more than one stored row", "",
          "Rows: live rows (rows.w*.jsonl) and superseded rows (superseded.jsonl) of the same case. The row used is the "
          "last live row in the rows files (each benchmark's own reader), named file:line.", ""]
    for b in ("B1", "B1b", "B3"):
        d = P[b]["duplicates"]
        L += [f"{b}: {len(d)} cases.", ""]
        L += table(["Case", "Rows", "Row used", "Why"],
                   [[(y.get("project", "") + "/" if y.get("project") else "") + y["id"], y["rows"], y["used"], y["why"].replace("|", "/")] for y in d])
        L += [""]
    L += ["### Report numbers against a recount from the raw rows", ""]
    for b, ms in (("B1 report.md", P["B1"]["report_mismatches"]), ("B1-H report.md", P["B1-H"]["report_mismatches"]),
                  ("VALUERTS_V25.md (B1 v2.5.1 and B1b redo)", P["B1_v251_view"]["mismatches"]),
                  ("b1b/report.md", P["B1b"]["report_mismatches"]), ("b3/report.md", P["B3"]["report_mismatches"])):
        L += [f"{b}: {len(ms)} mismatches." + ("" if not ms else ""), ""] + [f"- {m}" for m in ms] + [""]
    dnr = P["B1_v251_view"].get("did_not_run_entries_counted_by_the_report") or {}
    if dnr:
        L += ["did_not_run entries the v2.5.1 report counts (pairs / with a miss / tests missed):", ""]
        L += [f"- {k}: {v['n']} / {v['with_miss']} / {v['tests']}" for k, v in dnr.items()] + [""]
    L += ["### Queued jobs marked done with 0 rows (log lines)", ""] + [f"- {l}" for l in P["done_jobs_zero_rows"]] + [""]
    return L


def part3(Q):
    L = ["## Part 3 tables", ""]
    by = collections.defaultdict(collections.Counter)
    for c in Q["counts"]:
        by[(c["bench"], c["tool"])][c["outcome"]] += c["n"]
    outs = sorted({c["outcome"] for c in Q["counts"]}, key=lambda o: (o != "agree", o != "DISAGREE", o))
    benches = sorted({b for b, _ in by}, key=lambda b: ["B1", "B1 v2.5.1 redo", "B1-H", "B1b", "B1b v2.5.1 redo", "B3"].index(b)
                     if b in ["B1", "B1 v2.5.1 redo", "B1-H", "B1b", "B1b v2.5.1 redo", "B3"] else 9)
    for b in benches:
        tools = sorted({t for bb, t in by if bb == b}, key=lambda t: (TOOLS.index(t) if t in TOOLS else 99, t))
        ks = [o for o in outs if any(by[(b, t)].get(o) for t in tools)]
        L += [f"### {b}", ""] + table(["Tool"] + ks, [[t] + [by[(b, t)].get(o, 0) for o in ks] for t in tools]) + [""]
    notes = Q.get("notes") or []
    if notes:
        L += ["Verdicts agree but a detail differs (counts):", ""]
        L += table(["Benchmark", "Tool", "Note", "n"], [[n["bench"], n["tool"], n["note"], n["n"]] for n in notes]) + [""]
    L += [f"### Disagreements ({len(Q['disagreements'])})", ""]
    for d in Q["disagreements"]:
        L.append(f"- {d['bench']} {d['id']} {d['scenario']} {d['tool']}: "
                 + "; ".join(f"{k}: stored complete {v['stored_complete']}, recomputed {v['recomputed_complete']}"
                             f" (stored {v.get('stored_missed_visible', v.get('stored_missed'))}, recomputed "
                             f"{v.get('recomputed_missed_visible', v.get('recomputed_missed'))})"
                             for k, v in d.items() if isinstance(v, dict)) + (f" — {d['reason']}" if d.get("reason") else ""))
    return L + [""]


def sample(S):
    L = ["## Part 2 sample (drawn and committed before any part 2 run)", "",
         f"Seed {S['seed']}; populations (counted cases): " + ", ".join(f"{k} {v}" for k, v in S["population"].items()) + ".", ""]
    for b, ids in S["sample"].items():
        add = set(S["sympy_added"].get(b) or [])
        L += [f"{b} ({len(ids)}):", ""] + [f"{k + 1}. {x}" + (" (sympy added to reach 3)" if x in add else "") for k, x in enumerate(ids)] + [""]
    return L


def main():
    L = []
    P, Q, S = J("part1.json"), J("part3.json"), J("sample.json")
    if P:
        L += part1(P)
    if S:
        L += sample(S)
    if Q:
        L += part3(Q)
    print("\n".join(L))


if __name__ == "__main__":
    main()
