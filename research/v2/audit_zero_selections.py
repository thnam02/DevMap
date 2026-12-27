"""(user, 2026-12-17, decision 5) Harness validity check: every counted entry where a tool selected 0 tests and its run
ended cleanly (no error, no did_not_run), per benchmark, project and tool. Held-out is left out (nothing about it is
investigated before the tag). Read-only; the entries are audit part 3's walk (audit_unscored.entries()).

For each zero: whether the scenario changed any non-test .py source (changed_src_py), whether the pair is breaking
(failing tests in the scenario), and whether the entry has a miss (either rule). A zero with no source change is what a
selection tool is expected to return; a zero on a source change is listed.

  python3 research/v2/audit_zero_selections.py [OUT_JSON]   (default results/audit/zero_selections.json)
"""
import collections
import json
import os
import sys

V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
import audit_unscored as U  # noqa: E402

SKIP_TOOLS = {"run_all"}


def main():
    out_p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(U.RES, "audit", "zero_selections.json")
    rows = []
    for x in U.entries():
        if x["bench"] == "B1-H" or x["tool"] in SKIP_TOOLS:
            continue
        r = x["_r"]
        sc = r.get(x["scenario"]) or {}
        e = (sc.get("tools") or {}).get(x["tool"]) or {}
        if e.get("selected") != 0 or e.get("error") or e.get("did_not_run"):
            continue
        rows.append({"bench": x["bench"], "project": x["project"], "id": x["id"], "scenario": x["scenario"],
                     "tool": x["tool"], "changed_src_py": sc.get("changed_src_py"), "breaking": x["breaking"],
                     "miss": U.has_miss(x), "selection_s": e.get("selection_s"), "files": e.get("files")})
    by = collections.defaultdict(lambda: {"zero": 0, "zero_src_change": 0, "breaking": 0, "with_miss": 0})
    for z in rows:
        g = by[(z["bench"], z["project"], z["tool"])]
        g["zero"] += 1
        g["zero_src_change"] += bool(z["changed_src_py"])
        g["breaking"] += z["breaking"]
        g["with_miss"] += z["miss"]
    out = {"by_bench_project_tool": [{"bench": b, "project": p, "tool": t, **v} for (b, p, t), v in sorted(by.items())],
           "entries": rows}
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    json.dump(out, open(out_p, "w"), indent=1)
    print(len(rows), "zero selections with a clean exit;", sum(1 for z in rows if z["changed_src_py"]), "on a source change")
    print(out_p)


if __name__ == "__main__":
    main()
