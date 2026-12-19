"""v26_switch_one.py (user, 2026-12-19): one Track E row's ValueRTS selection with each fix switch alone, from the stored
row and map only (no test run), for a row Track C did not run: off, F1, F3, F5, F6 and the default set (F1,F3,F5,F6).

Track E's own code (v26_rerun.py, from the tagged worktree) does the work in its test mode: rows and side files go to
OUT, never to results/; the release record is replaced by test records whose three configuration slots hold the
switches (two passes: off, F1, F3; then F5, F6, default). The tree is v26_rerun's scratch tree of the row's repository;
no SWE environment is changed.

  python v26_switch_one.py b3 REPO ID OUT     (with ~/proviso-work/venv-v26/bin/python, cwd ~/devmap-v26/research/v2)
  -> OUT/switches.json: per switch, the entry (selected, missed, missed_visible, ...) and the raw selection."""
import json
import os
import sys

bench, repo, rid, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
os.environ["V26E_TEST_OUT"] = os.path.join(out, "pass0")
sys.path.insert(0, os.getcwd())
import v26_rerun as E  # noqa: E402

base = json.load(open(os.path.join(E.V.OUTR, "release.json")))
PASSES = [{"check": "", "v2.6.0": "F1", "v2.6.0+order": "F3"},
          {"check": "F5", "v2.6.0": "F6", "v2.6.0+order": "F1,F3,F5,F6"}]
res = {}
for k, slots in enumerate(PASSES):
    d = os.path.join(out, f"pass{k}")
    os.makedirs(d, exist_ok=True)
    rel = dict(base, env={n: {"PROVISO_FIX": v} for n, v in slots.items()}, test=True)
    json.dump(rel, open(os.path.join(d, "release.json"), "w"), indent=1)
    E.TEST_OUT = d
    os.environ["V26E_TEST_OUT"] = d
    os.environ["V26E_TEST_RELEASE"] = os.path.join(d, "release.json")
    {"b3": E.rerun_b3, "b1b": E.rerun_b1b}[bench](repo, {rid})
    rows = {conf: next((r for r in E.V.rows_of([os.path.join(E.rows_dir(bench, None, cd), "rows.jsonl")]) if r["id"] == rid), None)
            for conf, cd in E.CONFS}
    sc = "A" if bench == "b3" else "R"
    side = E.V.jl(os.path.join(E.side_dir(bench, None, rid), f"{sc}_selections.json")) or {}
    for name, label in zip(E.NAMES, slots.values()):
        lab = label or "off"
        if name == "check":
            r = rows["v2.6.0"]
            ent = (r or {}).get(sc, {}).get("rerun_off_entry")
        else:
            r = rows[name]
            ent = (r or {}).get(sc, {}).get("tools", {}).get("proviso")
        res[lab] = {"entry": ent, "raw": side.get(name, "missing")}
json.dump(res, open(os.path.join(out, "switches.json"), "w"), indent=1)
for lab, x in res.items():
    e = x["entry"] or {}
    print(f"{lab:12} selected {e.get('selected')} full {e.get('full')} missed {len(e.get('missed') or [])} "
          f"visible {len(e.get('missed_visible') or [])} reason {e.get('reason')}")
