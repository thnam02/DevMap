"""collectfix_outcome.py (user, 2026-12-14): B3 counts before and after the reruns of the rows superseded by the
collect_text fix and the collect_stage change (results/b3/superseded.jsonl), and which tools missed the rerun cases
(visible rule, main; original rule beside). Read-only; prints only."""
import json, glob, collections, os
B3 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "b3")
now = {}
for f in glob.glob(f"{B3}/rows.w*.jsonl"):
    for l in open(f):
        if l.strip():
            r = json.loads(l); now[r["id"]] = r
sup = [json.loads(l) for l in open(f"{B3}/superseded.jsonl")]
today = {d["id"]: d for d in sup if "after the collect_text fix" in d["superseded"] or "after the collect_stage change" in d["superseded"]}
ids = set(today)
def counts(rows, repo):
    rs = [r for r in rows if r["id"].startswith(repo)]
    c = collections.Counter(r.get("status") for r in rs)
    return {"rows": len(rs), **dict(c), "reproduced": sum(1 for r in rs if r.get("reproduced")),
            "file-level": sum(1 for r in rs if r.get("reproduced") and r.get("collect_failure") == "files"),
            "session": sum(1 for r in rs if r.get("reproduced") and r.get("collect_failure") == "session")}
before = [today.get(i, r) if i in ids else r for i, r in now.items()]
before = [today[i] if i in ids else r for i, r in now.items()]
for repo in ("sympy__sympy", "sphinx-doc__sphinx"):
    print(repo, "before", counts(before, repo)); print(repo, "after ", counts(list(now.values()), repo))
allb, alla = counts(before, ""), counts(list(now.values()), "")
print("B3 all before", allb); print("B3 all after ", alla)
tools = collections.Counter(); seen = collections.Counter()
for i in sorted(ids):
    r = now[i]; T = (r.get("A") or {}).get("tools") or {}
    for t, e in T.items():
        if isinstance(e, dict) and "missed_visible" in e:
            seen[t] += 1; tools[t] += bool(e["missed_visible"])
print("of the 18, cases with visible misses per tool:", {t: f"{tools[t]}/{seen[t]}" for t in sorted(seen)})
print("superseded today:", len(ids))
orig = collections.Counter()
for i in sorted(ids):
    for t, e in ((now[i].get("A") or {}).get("tools") or {}).items():
        if isinstance(e, dict) and "missed" in e:
            orig[t] += bool(e["missed"])
print("of the 18, cases with misses under the original rule:", {t: f"{orig[t]}/{seen[t]}" for t in sorted(seen)})
