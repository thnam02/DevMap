"""ValueRTS-only redo of finished B1 / B1b rows with a given tool checkout (run this script from that checkout: its src/
gives the recorder and the selection). Per finished row: the row's test outcomes, universe, reference sets, the
traditional variant and every other tool's result are kept; only ValueRTS's recording (a new map at the parent),
import-time snapshot (taken fresh) and selection are redone; the new row is written to
results/b1/<project>/valuerts-<tag>/rows.jsonl (B1b: results/b1b/valuerts-<tag>/rows.jsonl), the old row stays.
Ablation entries (proviso-<part>) and offline re-scores (proviso-<version>) depend on the old map and are left out of
the new row (listed under valuerts_only.dropped_tools). The universe and the references are computed from the row's
stored map and outcomes, as in the original row.

  python research/v2/valuerts_only.py b1 PROJECT --tag TAG [--ids ID,ID] [--first N]
  python research/v2/valuerts_only.py b1b --tag TAG [--ids ID,ID] [--first N]
  python research/v2/valuerts_only.py compare b1 PROJECT --tag TAG    # new rows against the stored ones
Env: PROVISO_WORK, PROVISO_WORKERS (cores for one recording)."""
from __future__ import annotations

import copy
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
from dc_engine import impact as I  # noqa: E402

TIMING = {"record_s", "secs", "selection_s", "selection_cold_s"}


def _arg(a, k, default=None):
    return a[a.index(k) + 1] if k in a else default


def _redo_tools(row_sc, cov_new, cov_old, tree, universe, plain, edited_tests):
    """The scenario's tools with ValueRTS redone on cov_new (the tree is in the scenario's state)."""
    ref, _ = b1.affected(tree, cov_old, universe)   # the row's reference sets (from its stored map)
    s, why, cold, warm = b1._proviso(tree, cov_new, universe)
    sets = {"proviso": set(universe) if s is None else s}
    extra = {"proviso": {"full": s is None, "reason": why.get("reason"), "selection_cold_s": round(cold, 2),
                         "selection_s": round(warm, 2), "changed_functions": len(why.get("changed_functions", [])),
                         "import_state_changed": len(why.get("import_state_changed", []))}}
    new = b1.score(sets, extra, universe, plain, row_sc.get("failing", []), ref, edited_tests)["proviso"]
    tools = {k: v for k, v in row_sc["tools"].items() if not k.startswith("proviso")}
    dropped = sorted(k for k in row_sc["tools"] if k.startswith("proviso-"))
    tools["proviso"] = new
    return tools, dropped


def _write(out_dir, row):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "rows.jsonl"), "a") as fh:
        fh.write(json.dumps(row) + "\n")


def redo_b1(name, tag, ids=None, first=None):
    b1.use(name)
    rows = sorted((r for r in b1.rows(name).values() if r.get("status") == "ok"), key=lambda r: r.get("rank", 0))
    if ids:
        rows = [r for r in rows if any(r["id"].startswith(i) for i in ids)]
    elif first:
        rows = rows[:int(first)]
    out_dir = os.path.join(b1.res(), f"valuerts-{tag}")
    done = {json.loads(l)["id"] for l in open(os.path.join(out_dir, "rows.jsonl"))} \
        if os.path.exists(os.path.join(out_dir, "rows.jsonl")) else set()
    for r in rows:
        if r["id"] in done:
            continue
        t0 = time.time()
        p, c = r["parent"], r["id"]
        d = os.path.join(PL.WORK, "b1", c[:12])
        cov_old, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        universe = PL.universe_of(cov_old, PL.failing(base))
        plain = {k: tt for k, (ok_, tt) in base.items()}
        tree = PL.make_tree(f"vo-{tag}", p)
        b1.use_targets(tree)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, PL.PY)
        shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)   # the snapshot is taken fresh
        vd = os.path.join(d, f"valuerts-{tag}")
        os.makedirs(vd, exist_ok=True)
        t = time.time()
        cov_new = b1.covmap_at(tree, os.path.join(vd, "covmap.json"), p,
                               int(os.environ.get("PROVISO_WORKERS", PL.WORKERS)))
        record_s = round(time.time() - t, 1)
        new, dropped = copy.deepcopy(r), set()
        try:
            for sc in ("S", "F"):
                if sc not in r or r[sc].get("timeout") or "tools" not in r[sc]:
                    continue
                b1.to_parent(tree, p)
                if sc == "S":
                    b1.apply_source(tree, p, c)
                    edited = []
                else:
                    b1.apply_full(tree, p, c)
                    edited = [f for _, f in b1._changed(tree, p, c) if I._is_test_path(f) and f.endswith(".py")]
                new[sc]["tools"], dr = _redo_tools(r[sc], cov_new, cov_old, tree, universe, plain, edited)
                dropped |= set(dr)
        finally:
            b1.to_parent(tree, p)
        new["record_s"] = record_s
        new["proviso"] = b1.proviso_version()
        new["valuerts_only"] = {"tag": tag, "of_row_proviso": r.get("proviso"), "redone": ["recording", "snapshot",
                                                                                           "selection"],
                                "kept": "outcomes, universe, reference sets, traditional, every other tool",
                                "dropped_tools": sorted(dropped), "map": os.path.join(vd, "covmap.json"),
                                "secs": round(time.time() - t0, 1), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        _write(out_dir, new)
        print(time.strftime("%H:%M:%S"), name, c[:10], {sc: (new[sc]["tools"]["proviso"]["selected"],
                                                             len(new[sc]["tools"]["proviso"]["missed"]))
                                                        for sc in ("S", "F") if sc in new and "tools" in new[sc]},
              f"record {record_s} s", flush=True)


def redo_b1b(tag, ids=None, first=None):
    """B1b: the instance's fixed commit rebuilt in a tree of its own without installing (rescore_v232's way: the
    package imports from the tree, which comes first on the path), reference fix reversed as scenario R."""
    import rescore_v232 as RS
    import swe_probe as P
    B = RS._b1b()
    meta, envs = P.load_instances(), B.envs_ok()
    rows = sorted((r for r in B.rows().values() if r.get("status") == "ok" and "tools" in (r.get("R") or {})),
                  key=lambda r: r["id"])
    if ids:
        rows = [r for r in rows if r["id"] in ids]
    elif first:
        rows = rows[:int(first)]
    out_dir = os.path.join(B.OUT, f"valuerts-{tag}")
    done = {json.loads(l)["id"] for l in open(os.path.join(out_dir, "rows.jsonl"))} \
        if os.path.exists(os.path.join(out_dir, "rows.jsonl")) else set()
    for r in rows:
        if r["id"] in done:
            continue
        t0 = time.time()
        x, repo = meta[r["id"]], r["repo"]
        B.configure(repo, envs[(repo, r["version"])])
        d = os.path.join(PL.WORK, "b1b", r["id"])
        cov_old, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        universe = PL.universe_of(cov_old, PL.failing(base))
        plain = {k: tt for k, (ok_, tt) in base.items()}
        tree = os.path.join(PL.WORK, "trees", f"vo-{tag}")
        want = (cov_old.get("__base__") or {}).get("commit", "")
        f = RS._fetch_commit(tree, P.repo_clone(repo), want) or RS._fixed_commit(tree, P.repo_clone(repo), x)
        if f != want:
            print(r["id"], f"fixed commit {f[:10]} is not the map's {want[:10]}: skipped", flush=True)
            continue
        shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
        vd = os.path.join(d, f"valuerts-{tag}")
        os.makedirs(vd, exist_ok=True)
        t = time.time()
        cov_new = b1.covmap_at(tree, os.path.join(vd, "covmap.json"), f,
                               int(os.environ.get("PROVISO_WORKERS", PL.WORKERS)))
        record_s = round(time.time() - t, 1)
        new = copy.deepcopy(r)
        try:
            B.reverse(tree, f, B.source_part(x["patch"]))
            new["R"]["tools"], dropped = _redo_tools(r["R"], cov_new, cov_old, tree, universe, plain, [])
        finally:
            b1.to_parent(tree, f)
        new["record_s"] = record_s
        new["proviso"] = b1.proviso_version()
        new["valuerts_only"] = {"tag": tag, "of_row_proviso": r.get("proviso"), "redone": ["recording", "snapshot",
                                                                                           "selection"],
                                "kept": "outcomes, universe, reference sets, traditional, every other tool",
                                "dropped_tools": dropped, "map": os.path.join(vd, "covmap.json"),
                                "secs": round(time.time() - t0, 1), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        _write(out_dir, new)
        print(time.strftime("%H:%M:%S"), r["id"], new["R"]["tools"]["proviso"]["selected"],
              len(new["R"]["tools"]["proviso"]["missed"]), f"record {record_s} s", flush=True)


def _diff(a, b, path=""):
    """Differences between two JSON values, timing fields aside."""
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in TIMING:
                continue
            if k not in a or k not in b:
                out.append(f"{path}.{k}: only in {'new' if k not in a else 'stored'}")
            else:
                out += _diff(a[k], b[k], f"{path}.{k}")
    elif a != b:
        out.append(f"{path}: stored {str(a)[:120]} / new {str(b)[:120]}")
    return out


def compare(kind, name, tag):
    """Each new row's ValueRTS result against the stored row's (`proviso`, and `proviso-<tag>` if the row has an
    offline re-score with that tag); the rest of the row is copied, so only ValueRTS can differ."""
    b1.use(name)
    stored = b1.rows(name)
    path = os.path.join(b1.res(), f"valuerts-{tag}", "rows.jsonl")
    res = []
    for line in open(path):
        n = json.loads(line)
        s = stored[n["id"]]
        for sc in ("S", "F"):
            if sc not in n or "tools" not in n[sc]:
                continue
            new_p = n[sc]["tools"]["proviso"]
            for key in ("proviso", f"proviso-{tag}"):
                old_p = s[sc]["tools"].get(key)
                if old_p is None:
                    continue
                old_p = {k: v for k, v in old_p.items() if k not in ("offline", "import_state_changed") or key == "proviso"}
                d = _diff(old_p, new_p)
                res.append({"id": n["id"][:10], "scenario": sc, "against": key, "differences": d})
                print(n["id"][:10], sc, "vs", key, "identical" if not d else d, flush=True)
            others = {k: v for k, v in s[sc]["tools"].items() if not k.startswith("proviso")}
            assert others == {k: v for k, v in n[sc]["tools"].items() if k != "proviso"}, "other tools changed"
        rest = _diff({k: v for k, v in s.items() if k not in ("S", "F", "proviso")},
                     {k: v for k, v in n.items() if k not in ("S", "F", "proviso", "valuerts_only")})
        print(n["id"][:10], "rest of the row:", "identical" if not rest else rest, flush=True)
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    ids = _arg(a, "--ids")
    ids = ids.split(",") if ids else None
    if a[0] == "compare":
        compare(a[1], a[2], _arg(a, "--tag"))
    elif a[0] == "b1":
        redo_b1(a[1], _arg(a, "--tag"), ids, _arg(a, "--first"))
    elif a[0] == "b1b":
        redo_b1b(_arg(a, "--tag"), ids, _arg(a, "--first"))
    else:
        sys.exit(__doc__)
