"""design_audit_9f2.py (user, 2026-12-23): the design audit's section 9f-2 (PLAN.md 9f, "the function-body gap"), B1
only, from the audit's stored rows (design_audit_report.load: results/design_audit/rows-b1.jsonl and the finished cloud
units), the counted, reproduced rows only (as design_audit_report.main). No test run, no change under src.

Rows: function-body-only changes (design_audit.gap: changed functions > 0, no import-time key, no module-level or
class-body edit, no new source file, no edited test file) where v2.6.0 selects more test time than testmon (testmon's
stored entry valid). E = v2.6.0's selection minus testmon's (its list plus the tests it always adds), the edited test
files' tests left out (added to the selection at scoring). Each test of E has one cause, first match (PLAN 9f-2): (a) fallback: the row is a full-suite
selection; (b) fixture or session target: reaches a changed function only through a linked record, or is always-run;
(c) whole test file: every test of its file selected by v2.6.0, testmon selects some but not all of that file;
(d) function-level against line-level: its own record holds a changed function, testmon does not select it; (e) other.
The row's cause: the cause with the largest share of E's test time; a row whose E is empty is listed apart: v2.6.0's
own selection adds no test over testmon's, and the stored shares differ by tests E leaves out.

Test time: the audit stores each cause's share of the row's full plain test time; seconds = share x the row's run-all
test time (Track E's stored row, rowset v2.6.0, S/F tools.run_all.test_s).

  python design_audit_9f2.py   -> results/audit/DESIGN_AUDIT_9f2.md, results/audit/design_audit_9f2.json"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design_audit_report as DR  # noqa: E402

OUT = os.path.join(HERE, "results", "audit")
NAMES = {"fallback": "(a) fallback (full-suite selection)", "fixture_or_session": "(b) fixture or session target",
         "whole_file": "(c) whole test file", "function_vs_line": "(d) function-level against line-level",
         "other": "(e) other", None: "E empty: v2.6.0's own selection adds no test over testmon's"}
ORDER = ["fallback", "fixture_or_session", "whole_file", "function_vs_line", "other", None]


def run_all_secs():
    import paper_checks as PC
    import stats_ab as SA
    PC.with_rowset("v2.6.0")
    cs = SA.load("v2.6.0")
    cs = cs[0] if isinstance(cs, tuple) else cs
    out = {}
    for c in cs:
        if c["bench"] != "B1":
            continue
        for sc in ("S", "F"):     # the case set counts B1 scenario S; the same stored row holds F
            e = (((c["row"].get(sc) or {}).get("tools") or {}).get("run_all") or {})
            out.setdefault((c["project"], str(c["id"])[:12], sc), e.get("test_s"))
    return out


def main():
    rows, pend, _, _ = DR.load()
    cnt = DR.counted()
    ok = {k: r for k, r in rows.items() if k[0] == "b1" and (k[0], k[1]) not in pend and k in cnt
          and r.get("reproduced") is True and not r.get("error")}
    secs = run_all_secs()
    fbo = [r for r in ok.values() if r.get("changed_functions") and not r.get("keys") and not r.get("module_level")
           and not r.get("new_src") and not r.get("agent_tests")]
    gap = [r for r in ok.values() if isinstance(r.get("gap"), dict) and r["gap"].get("more")]
    tm_invalid = sum(1 for r in ok.values() if isinstance(r.get("gap"), dict) and r["gap"].get("testmon_valid") is False)
    not_more = sum(1 for r in ok.values() if isinstance(r.get("gap"), dict) and r["gap"].get("testmon_valid")
                   and not r["gap"].get("more"))
    per = collections.defaultdict(lambda: {"rows": 0, "pts": 0.0, "secs": 0.0, "secs_missing": 0})
    tab = []
    for r in gap:
        g = r["gap"]
        cs = dict(g.get("cause_share") or {})
        if r.get("fallback"):        # PLAN 9f-2 (a): the whole of E is the fallback's
            cs = {"fallback": sum(cs.values())}
        rc = max(cs, key=cs.get) if cs else None
        s = secs.get((r["project"], str(r["id"])[:12], r["sc"]))
        per[rc]["rows"] += 1
        for c, v in cs.items():
            per[c]["pts"] += 100 * v
            if s is None:
                per[c]["secs_missing"] += 1
            else:
                per[c]["secs"] += v * s
        tab.append({"project": r["project"], "id": r["id"], "sc": r["sc"], "share_v26": g["share_v26"],
                    "share_testmon": g["share_testmon"], "gap_pts": round(100 * (g["share_v26"] - g["share_testmon"]), 2),
                    "extra_tests": g.get("extra_tests"), "cause_share": cs, "row_cause": rc, "run_all_s": s,
                    "gap_s": None if s is None else round((g["share_v26"] - g["share_testmon"]) * s, 1)})
    tab.sort(key=lambda x: -x["gap_pts"])
    projs = sorted({k[1] for k in cnt if k[0] == "b1"})
    pend_b1 = sorted(p for b, p in pend if b == "b1")
    L = ["# Design audit 9f-2: the function-body gap on B1 (ValueRTS v2.6.0 against testmon)", "",
         "Exploratory, reporting only (PLAN.md section 9, 9f-2; definitions fixed there before any number): nothing about "
         "the tool is chosen or changed because of it. Stored data only: the design audit's traced rows (reproduced, "
         "counted rows of B1, scenarios S and F), no test run. Generated by `research/v2/design_audit_9f2.py`.", "",
         f"B1 rows audited and counted: {len(ok)} (projects pending in the audit, none of their rows used: "
         f"{', '.join(pend_b1) or 'none'}). Function-body-only rows: {len(fbo)}; of these, testmon's entry not valid: "
         f"{tm_invalid}; v2.6.0 selects no more test time than testmon: {not_more}; **v2.6.0 selects more: {len(gap)}**.", "",
         "Cause of each extra test (first match, PLAN 9f-2), the row's cause being the one with the largest share of the "
         "extra tests' time. Test time per cause pooled over the rows: in share points (sum over rows of the cause's "
         "share of that row's full test time) and in seconds (share x the row's run-all test time).", "",
         "| Cause | Rows (row's cause) | Extra test time, share points | Extra test time, s |", "|---|---|---|---|"]
    for c in ORDER:
        if c in per:
            v = per[c]
            L.append(f"| {NAMES[c]} | {v['rows']} | {v['pts']:.1f} | {v['secs']:.0f}"
                     f"{' (' + str(v['secs_missing']) + ' rows without a run-all time)' if v['secs_missing'] else ''} |")
    tp = sum(v["pts"] for v in per.values())
    ts = sum(v["secs"] for v in per.values())
    L.append(f"| All | {len(gap)} | {tp:.1f} | {ts:.0f} |")
    pc = collections.Counter(x["project"] for x in tab)
    L += ["", "Rows by project: " + ", ".join(f"{p} {n}" for p, n in sorted(pc.items())) + ".", "",
          "## The 10 rows with the largest gap", "",
          "Gap = v2.6.0's test-time share minus testmon's, in points of the row's full test time.", "",
          "| Project | Commit | Sc | v2.6.0 share % | testmon share % | Gap pts | Gap s | Extra tests | Row's cause | "
          "Cause shares (pts) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for x in tab[:10]:
        cs = ", ".join(f"{NAMES[c].split(' ', 1)[0]} {100 * v:.1f}" for c, v in sorted(x["cause_share"].items(),
                                                                                       key=lambda kv: -kv[1]))
        L.append(f"| {x['project']} | {x['id'][:10]} | {x['sc']} | {100 * x['share_v26']:.1f} | "
                 f"{100 * x['share_testmon']:.1f} | {x['gap_pts']:.1f} | {x['gap_s'] if x['gap_s'] is not None else '—'} | "
                 f"{x['extra_tests']} | {NAMES[x['row_cause']]} | {cs or '—'} |")
    L += ["", "Notes: the audit stores, per row, each cause's share of the extra time and the count of extra tests, not "
          "the per-test list; the row's cause and the pooled time come from those. (a) applies when the row's v2.6.0 "
          "selection is a full-suite fallback (none of the function-body-only gap rows here, if the table shows no (a) "
          "line). A row with an empty extra set: v2.6.0's own selection adds no test over testmon's; the stored shares "
          "differ by tests the audit leaves out of E (the edited test files' tests, added at scoring). Why testmon's stored "
          "entry does not hold the same added tests on those rows is not established from the stored data; it is not "
          "counted in any cause."]
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "DESIGN_AUDIT_9f2.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    json.dump({"rows_counted": len(ok), "function_body_only": len(fbo), "testmon_invalid": tm_invalid,
               "not_more": not_more, "more": len(gap), "pending": pend_b1,
               "per_cause": {str(k): v for k, v in per.items()}, "rows": tab},
              open(os.path.join(OUT, "design_audit_9f2.json"), "w"), indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
