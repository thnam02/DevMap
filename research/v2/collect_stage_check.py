"""collect_stage_check.py (user, 2026-12-14): B3's collect_stage before and after a change, on every stored output.

Read-only. Takes collect_stage and session_cause from two b3.py files (OLD, NEW: their source, nothing else of them is
run) and applies both to every stored patched run that gave no outcomes in B3: each case dir's
A_outcomes.json.no-outcomes.txt (run_tests' two attempts, their last 50 lines each). Prints every case whose stage or
session_cause differs, and for the given CASE ids both answers. Writes results/b3/collect_stage_check.json.

  python research/v2/collect_stage_check.py OLD_B3 NEW_B3 [CASE ...]
"""
import ast
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
OUT = os.path.join(os.environ.get("B3_OUT") or os.path.join(HERE, "results", "b3"), "collect_stage_check.json")


def funcs(path):
    tree = ast.parse(open(path).read())
    src = open(path).read()
    ns = {"re": re}
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "CAUSAL_RULE" for t in n.targets):
            exec(ast.get_source_segment(src, n), ns)
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name in ("collect_stage", "session_cause"):
            exec(ast.get_source_segment(src, n), ns)
    return ns["collect_stage"], ns["session_cause"]


def attempts(path):
    out, cur = [], None
    for line in open(path, errors="replace").read().splitlines():
        m = re.match(r"attempt (\d+): exit (-?\d+|None) after ([\d.]+) s$", line)
        if m:
            cur = {"attempt": int(m.group(1)), "rc": None if m.group(2) == "None" else int(m.group(2)), "tail": []}
            out.append(cur)
        elif re.match(r"retry gave (\d+ outcomes|no outcomes either)$", line):
            cur = None
        elif cur is not None:
            cur["tail"].append(line)
    return out


def case_id(p):
    parts = p.split(os.sep)
    inst, cdir = parts[-3], parts[-2]
    split, sub = cdir.split("-", 1)
    return f"{inst}::{split}/{sub}"


def main(old, new, wanted):
    so, co = funcs(old)
    sn, cn = funcs(new)
    rows = {}
    for f in glob.glob(os.path.join(os.path.dirname(OUT), "rows.w*.jsonl")):
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                rows[r["id"]] = r
    res, changed = [], []
    for p in sorted(glob.glob(os.path.join(WORK, "b3-*", "b3", "*", "*", "A_outcomes.json.no-outcomes.txt"))):
        cid = case_id(p)
        at = attempts(p)
        base_n = (rows.get(cid) or {}).get("base_tests") or 1
        e = {"case": cid, "file": p, "row_status": (rows.get(cid) or {}).get("status"),
             "row_collect_failure": (rows.get(cid) or {}).get("collect_failure"),
             "old": {"stages": [so(a["rc"], a["tail"]) for a in at], "caused": co(base_n, at)[0]},
             "new": {"stages": [sn(a["rc"], a["tail"]) for a in at], "caused": cn(base_n, at)[0]},
             "last_line": next((l_.strip() for l_ in reversed(at[-1]["tail"]) if l_.strip()), "") if at else ""}
        e["differs"] = e["old"] != e["new"]
        res.append(e)
        if e["differs"]:
            changed.append(e)
    show = [e for e in res if e["case"] in wanted]
    json.dump({"old": old, "new": new, "outputs": len(res), "differ": len(changed), "changed": changed,
               "shown": show}, open(OUT + ".new", "w"), indent=1)
    os.replace(OUT + ".new", OUT)
    print(f"{len(res)} stored no-outcomes outputs; {len(changed)} classified differently")
    for e in changed + [e for e in show if not e["differs"]]:
        print(f"{'DIFFERS' if e['differs'] else 'same   '} {e['case']} (row: {e['row_status']}"
              f"{', ' + e['row_collect_failure'] if e['row_collect_failure'] else ''}): old {e['old']} -> new {e['new']}"
              f" | {e['last_line'][:120]}")
    missing = [c for c in wanted if c not in {e['case'] for e in res}]
    if missing:
        print("NOT FOUND: " + ", ".join(missing))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
