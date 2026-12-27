"""Read-only: why ValueRTS (v2.5.1) selects sympy's test_code_quality.py::test_files in B3 cases testmon misses it:
the tool's own rule functions applied to each case's stored map and stored changed files."""
import json, os, glob, sys
H = os.path.expanduser("~"); W = H + "/proviso-work/v2"; R = H + "/proviso-dev/research/v2/results"
sys.path.insert(0, H + "/devmap-v251-6de5486/src")
from dc_engine import impact as I
T = "sympy/testing/tests/test_code_quality.py::test_files"
sd = json.load(open(R + "/fix_estimate/sympy_diag.json"))
cases = [e["case"] for e in sd["testmon"] if any(t["test"] == T for t in e["tests"])]
rows = {}
for f in glob.glob(R + "/b3/rows.w*.jsonl"):
    for l in open(f):
        if l.strip():
            x = json.loads(l); rows[x["id"]] = x
seen, picked = set(), []
for c in cases:
    inst = c.split("::")[0]
    if inst not in seen:
        seen.add(inst); picked.append(c)
summary = {"code_read_rule": 0, "files_record_has_changed": 0, "n": 0}
for c in [x for x in cases]:
    r = rows[c]; inst = c.split("::")[0]
    cov = json.load(open(f"{W}/b3-sympy__sympy/b3/{inst}/covmap.json"))
    e = cov[T]
    ch = r["A"]["changed"]
    changed = [(x[0], x[1]) if isinstance(x, (list, tuple)) else ("M", x) for x in ch]
    test_files = {n.split("::", 1)[0] for n in I.tests_of(cov)}
    code = I._code_reads(changed, test_files)
    sel, whole, _, notes = I._data_readers(cov, code, code=True)
    in_files = [p for _, p in code if p in set(e.get("files") or ())]
    summary["n"] += 1
    summary["code_read_rule"] += T in sel
    summary["files_record_has_changed"] += bool(in_files)
    if c in picked[:2]:
        print("==", c)
        print("  changed (stored A.changed):", changed[:6])
        print("  test_files' record: funcs", len(e["funcs"]), "(files:", sorted({f for f, _ in e["funcs"]}), ")",
              "files read", len(e["files"]), "dirs listed", len(e["dirs"]), "fixture records", e["fx"])
        print("  changed .py files read by test_files:", in_files)
        print("  _data_readers(code=True): selects test_files", T in sel, "| notes", notes[:4])
        print("  readers of the changed file(s):", len(sel), "tests:", sorted(sel)[:8])
        print("  ValueRTS selection stored (A_selections.json) has it:",
              T in (json.load(open(W + "/" + r["A"]["selections"]["file"])).get("proviso") or []))
print("all", summary["n"], "test_files cases: selected by the code-read rule", summary["code_read_rule"],
      "| its files record holds a changed .py file", summary["files_record_has_changed"])
