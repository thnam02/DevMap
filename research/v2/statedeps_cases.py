"""statedeps_cases.py (user, 2026-12-21): the case list of the exploratory shared-state prototype (PLAN.md section 12).

Cases: every missed case that the cause table (results/stats/explore_part8_causes.json, stats_causes.py) labels as
shared state ("state shared within a test file" or "state shared across test files") for any tool, as the main cause
or among a mixed case's causes (35), plus the 5 B1 sphinx order-dependence rows (results/order_dependent.json /
ORDER_DEPENDENT.md, set b1). No held-out case. Writes results/statedeps/cases.json and prints the list as Markdown.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
SS = ("state shared across test files", "state shared within a test file")


def main():
    rows = json.load(open(os.path.join(R, "stats", "explore_part8_causes.json")))["cases"]
    cases = {}
    for r in rows:
        if r["cause"] in SS or any(k in SS for k in (r.get("counts") or {})):
            k = (r["bench"], r["project"], r["id"], r["sc"])
            c = cases.setdefault(k, {"bench": r["bench"], "project": r["project"], "id": r["id"], "sc": r["sc"],
                                     "source": "cause table", "tools": {}})
            c["tools"][r["tool"]] = {"cause": r["cause"], "missed_visible": r["missed_visible"],
                                     "shared_state_tests": sum(v for k2, v in (r.get("counts") or {}).items() if k2 in SS)}
    od = 0
    for line in open(os.path.join(R, "ORDER_DEPENDENT.md")):
        p = [x.strip() for x in line.split("|")]
        if len(p) > 5 and p[1] == "b1" and p[2] == "sphinx" and len(p[3]) == 12 and p[4].startswith("`"):
            k = ("B1", "sphinx", p[3], "S")
            cases[k] = {"bench": "B1", "project": "sphinx", "id": p[3], "sc": "S", "source": "order dependence",
                        "test": p[4].strip("`"), "missed_by": p[5]}
            od += 1
    assert od == 5, od
    out = sorted(cases.values(), key=lambda c: (c["source"] != "cause table", c["bench"], c["project"], c["id"]))
    os.makedirs(os.path.join(R, "statedeps"), exist_ok=True)
    json.dump({"cases": out}, open(os.path.join(R, "statedeps", "cases.json"), "w"), indent=1)
    for i, c in enumerate(out, 1):
        t = ", ".join(f"{k} {v['shared_state_tests']}" for k, v in sorted(c.get("tools", {}).items()))
        print(f"{i}. {c['bench']} {c['project']} `{c['id']}` {c['sc']}" + (f" (shared-state tests: {t})" if t else f" (order dependence: `{c['test']}`)"))


if __name__ == "__main__":
    main()
