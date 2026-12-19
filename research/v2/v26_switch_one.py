"""v26_switch_one.py (user, 2026-12-19): one Track E row's ValueRTS selection with each fix switch alone, from the stored
row and map only (no test run), for a row Track C did not run: off, F1, F3, F5, F6 and the default set (F1,F3,F5,F6).

Track E's own code (v26_rerun.py, from the tagged worktree) does the work in its test mode: rows and side files go to
OUT, never to results/; the release record is replaced by test records whose three configuration slots hold the
switches (two passes: off, F1, F3; then F5, F6, default). The tree is v26_rerun's scratch tree of the row's repository;
no SWE environment is changed.

  python v26_switch_one.py b3 REPO ID OUT     (with ~/proviso-work/venv-v26/bin/python, cwd ~/devmap-v26/research/v2)
  -> OUT/switches.json: per switch, the entry (selected, missed, missed_visible, ...) and the raw selection.
(2026-12-19, user's follow-up) Also b1b REPO ID OUT and heldout PROJECT ID OUT [SC] (held-out: run inside the network
namespace its rows ran in, as v26_rerun does; ID a 12-character prefix is enough); and each setting's own account of
the selection (import-state keys changed, changed functions, reason: impact.selection's second value, the last call
made with that setting) under "why"."""
import json
import os
import sys

bench, repo, rid, out = sys.argv[1:5]
SC = sys.argv[5] if len(sys.argv) > 5 else {"b3": "A", "b1b": "R"}.get(bench, "S")
os.makedirs(out, exist_ok=True)
if bench == "heldout" and os.environ.get("HELDOUT_NETNS") not in ("1", "2"):
    sys.path.insert(0, os.getcwd())
    import heldout_b1 as H0
    if repo not in H0.ONLINE:
        ns = H0.netns(repo)
        if ns is H0.NETNS2:
            H0.netns_hosts()
        os.environ["HELDOUT_NETNS"] = "2" if ns is H0.NETNS2 else "1"
        os.execvp(ns[0], ns + [sys.executable, os.path.abspath(__file__)] + sys.argv[1:])
os.environ["V26E_TEST_OUT"] = os.path.join(out, "pass0")
sys.path.insert(0, os.getcwd())
import v26_rerun as E  # noqa: E402
from dc_engine import impact as _I  # noqa: E402

WHY = {}
_orig_selection = _I.selection


def _selection(*a, **k):
    sel, why = _orig_selection(*a, **k)
    WHY[os.environ.get("PROVISO_FIX")] = {"selected": None if sel is None else len(sel),
                                          **{x: why.get(x) for x in ("reason", "changed_functions", "import_state_changed",
                                                                     "import_state_n", "dunders_untracked")}}
    return sel, why


_I.selection = _selection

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
    if bench == "heldout":
        E.rerun_b1(repo, "heldout", {rid[:12]})
    else:
        {"b3": E.rerun_b3, "b1b": E.rerun_b1b}[bench](repo, {rid})
    proj = repo if bench in ("b1", "heldout") else None
    rows = {conf: next((r for r in E.V.rows_of([os.path.join(E.rows_dir(bench, proj, cd), "rows.jsonl")])
                        if r["id"] == rid or (proj and r["id"].startswith(rid))), None)
            for conf, cd in E.CONFS}
    sc = SC
    full_id = next((r["id"] for r in rows.values() if r), rid)
    side = E.V.jl(os.path.join(E.side_dir(bench, proj, full_id), f"{sc}_selections.json")) or {}
    for name, label in zip(E.NAMES, slots.values()):
        lab = label or "off"
        if name == "check":
            r = rows["v2.6.0"]
            ent = (r or {}).get(sc, {}).get("rerun_off_entry")
        else:
            r = rows[name]
            ent = (r or {}).get(sc, {}).get("tools", {}).get("proviso")
        res[lab] = {"entry": ent, "raw": side.get(name, "missing"), "why": WHY.get(label)}
json.dump(res, open(os.path.join(out, "switches.json"), "w"), indent=1)
for lab, x in res.items():
    e = x["entry"] or {}
    print(f"{lab:12} selected {e.get('selected')} full {e.get('full')} missed {len(e.get('missed') or [])} "
          f"visible {len(e.get('missed_visible') or [])} reason {e.get('reason')}")
