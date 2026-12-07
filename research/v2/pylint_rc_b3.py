"""(2026-12-07, user) Read-only: for the five B3 pylint cases where ValueRTS selects 100% through import-time values
(pylint-5231: sweagent claude3.5, honeycomb, OpenHands, amazon-q; pylint-4970: agentless MCTS), which import-time values
it found changed: the two that differ between the base copy and the working tree (pylint.config:PYLINTRC,
pylint.lint.pylinter:MANAGER; results/v25/pylint_rc_count.json, B1b) or values the patch really changes, and the
selection with and without those two (pylint_rc_probe.py's filter). ValueRTS v2.5.1 (the frozen worktree's src) on the
instance's stored B3 map; the case's base tree and agent patch rebuilt in a scratch tree of its own (no install, the
shared environment is only run, never changed); the tool is not changed.

  python pylint_rc_b3.py      # -> results/b3/pylint_rc_b3.json
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pylint_rc_probe as RP  # noqa: E402  (its filter and the frozen tool's modules, as B1b's probe used them)
import b3  # noqa: E402
import b3_cost as C  # noqa: E402

PL, I, b1 = RP.PL, RP.I, RP.b1
W = os.path.expanduser("~/proviso-work/v2")
REPO = "pylint-dev__pylint"
OUT = os.path.join(HERE, "results", "b3", "pylint_rc_b3.json")
CASES = ["pylint-dev__pylint-5231::test/20240620_sweagent_claude3.5sonnet",
         "pylint-dev__pylint-5231::test/20240820_honeycomb",
         "pylint-dev__pylint-5231::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022",
         "pylint-dev__pylint-5231::test/20250131_amazon-q-developer-agent-20241202-dev",
         "pylint-dev__pylint-4970::verified/20250627_agentless_MCTS-Refine-7B"]


def git(tree, *a, inp=None, check=True):
    r = subprocess.run(["git", "-C", tree, *a], input=inp, capture_output=True, text=True, errors="surrogateescape")
    if check and r.returncode:
        raise RuntimeError(f"git {a[0]}: {r.stderr[-200:]}")
    return r


def case_tree(row, x, cid):
    """The case's tree: the B3 base (base + reference tests, the map's commit, from worker tree w0) with the agent patch
    applied as B3 applied it (reference test edits left out, install-step hunks removed, binary files dropped)."""
    w0 = os.path.join(W, f"b3-{REPO}", "trees", "w0")
    tree = os.path.join(W, f"b3-{REPO}", "trees", "rc-probe")
    if not os.path.isdir(os.path.join(tree, ".git")):
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", w0, tree], check=True)
    f = row["base_commit_tree"]
    git(tree, "fetch", "-q", w0, f)
    git(tree, "checkout", "-q", "-f", f)
    git(tree, "clean", "-q", "-fdx", "-e", ".dc-engine")

    def base_text(p_):
        r = subprocess.run(["git", "-C", tree, "show", f"{f}:{p_}"], capture_output=True)
        return r.stdout.decode("utf-8", errors="surrogateescape") if r.returncode == 0 else None
    tp_files = set(b3._paths(x.get("test_patch") or ""))
    agent, _ = b3.E.without_files(C.patch_of(x, cid), tp_files)
    agent, _ = b3.IE.strip(agent, REPO, x.get("version") or "", base_text)
    info = b3.apply_forward(tree, agent)
    for k in getattr(b1, "KEEP_ON_CLEAN", []):
        have = os.path.join(W, "swe", "trees", REPO, k)
        if os.path.exists(have) and not os.path.exists(os.path.join(tree, k)):
            import shutil
            shutil.copy(have, os.path.join(tree, k))
    return tree, f, info


def main():
    rows = C.rows()
    xs = C.sample()
    res = {"tool": b1.proviso_version(), "cases": {}}
    for cid in CASES:
        row = rows[next(k for k in rows if k.startswith(cid))]
        x = xs[row["instance"]]
        p = row["A"]["tools"]["proviso"]
        try:
            py = os.path.join(W, "swe", "envs", f"{REPO}__{x['version']}", "bin", "python")
            b3.configure(REPO, x["version"], py)
            d = os.path.join(W, f"b3-{REPO}", "b3", row["instance"])
            cov = PL.jload(os.path.join(d, "covmap.json"))
            base = json.load(open(os.path.join(d, "base_outcomes.json")))
            times = {k: (v[1] if isinstance(v, list) else 0.0) or 0.0 for k, v in base.items()}
            tree, f, info = case_tree(row, x, row["id"])
            want = ((cov.get("__base__") or {}).get("commit") or "").strip()
            sel, why = RP.DG._select(I, tree, cov, py)
            keys = list(why.get("import_state_changed") or [])
            orig = RP.IS.diff

            def filtered(b, c, ignore_added=frozenset()):
                dd = orig(b, c, ignore_added)
                dd["changed"] = [k for k in dd["changed"] if not RP.is_target(k)]
                return dd
            RP.IS.diff = filtered
            try:
                sel2, why2 = RP.DG._select(I, tree, cov, py)
            finally:
                RP.IS.diff = orig
            tests = list(cov.get("__tests__") or []) or [k for k in times]
            tot = sum(times.values()) or 1.0
            share = lambda s: None if s is None else round(100 * sum(times.get(t, 0.0) for t in s) / tot, 1)  # noqa: E731
            res["cases"][row["id"]] = {
                "row": {"import_state_changed": p.get("import_state_changed"), "selected": p.get("selected"),
                        "pct_time": C.pct(row, "proviso")},
                "map_base_matches": want == f, "applied_with": info.get("applied_with"), "python": py,
                "with": {"n": None if sel is None else len(sel), "pct_time": 100.0 if sel is None else share(sel),
                         "reason": why.get("reason"), "changed_values": keys},
                "without_the_two": {"n": None if sel2 is None else len(sel2),
                                    "pct_time": 100.0 if sel2 is None else share(sel2), "reason": why2.get("reason"),
                                    "changed_values": list(why2.get("import_state_changed") or [])},
                "tests_in_map": len(times)}
        except Exception as e:  # noqa: BLE001
            res["cases"][row["id"]] = {"error": repr(e)[:500]}
        print(row["id"], json.dumps(res["cases"][row["id"]])[:900], flush=True)
        json.dump(res, open(OUT + ".tmp", "w"), indent=1)
        os.replace(OUT + ".tmp", OUT)


if __name__ == "__main__":
    main()
