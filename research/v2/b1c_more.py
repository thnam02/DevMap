"""b1c_more.py (user, 2026-12-22 ~12:25Z, item B; B1C_PREREG.md "descriptive rows"): the selection-only tools on a B1c
pair whose ValueRTS + testmon row is done. No test is run and no map is recorded: each tool selects on the pair's
stored data and is scored with B1's scoring (b1.score, visible rule) on the row's universe and confirmed failures.

  order      ValueRTS (the tag proviso-v2.6.2, the tool b1c_tools.py checks) with F2's order-in-file mode on:
             PROVISO_FIX="default,F2" (results/v26/release.json's v2.6.0+order switches). The selection is redone on
             the pair's stored map (PL.WORK/b1/ID12/covmap.json, recorded by the step-4 row) by v26_rerun.redo, which
             also redoes the default set ("check"): it is compared with the step-4 row's ValueRTS entry and the
             result kept in the row (a reproduction check; not a comparison between tools).
  impacted   pytest-impacted (impacted.py: its environment, its select(), changed-files check), configurations
             "default" and "no-dep-files"; settings per project from results/impacted/settings.json ("b1c/PROJECT",
             decided from the layout only).

Rows: results/b1c/PROJECT/more.jsonl, one per (pair, tool, configuration), machine="cloud" or "pc", tag, tool_commit.

  python b1c_more.py pair PROJECT RANK              both tools on a B1c pair (needs its good step-4 row)
  python b1c_more.py smoke-order PROJECT B1_ID      order on a B1 pair: compared with the stored rerun-v2.6.0 rows
  python b1c_more.py smoke-impacted PROJECT B1_ID   impacted on a B1 pair: compared with results/impacted/rows.jsonl
  python b1c_more.py smoke-nodep PROJECT N         impacted no-dep-files against default on N B1 pairs (user, 22 Dec
                                                    ~16:00Z): with no dependency file changed (pytest-impacted's own
                                                    list, pytest_impacted.globs) the two selections must be equal; with
                                                    one changed, no-dep-files must be a subset of default
Smoke results: results/b1c/smoke/{order,impacted}-PROJECT-ID12.json, nodep-PROJECT.json (selection only)."""
import json
import os
import socket
import sys
import time

if len(sys.argv) != 4 or sys.argv[1] not in ("pair", "smoke-order", "smoke-impacted", "smoke-nodep"):
    sys.exit(__doc__)
MODE, NAME, ARG = sys.argv[1:]
sys.argv = ["b1c_tools.py"]
import b1c_tools as T  # noqa: E402  (the tag's src, checked)

C, PL, B, I = T.C, T.PL, T.B, T.I
import impacted as IM  # noqa: E402
import v26_eval as V  # noqa: E402
import v26_rerun as R26  # noqa: E402
import visible  # noqa: E402

assert IM.I is I and R26.V is V, "a second copy of the tool's src"
HERE = os.path.dirname(os.path.abspath(__file__))
REL = {"env": {"check": {"PROVISO_FIX": None}, "v2.6.0": {"PROVISO_FIX": None},
               "v2.6.0+order": {"PROVISO_FIX": "default,F2"}}}
# one tree per pair (22 Dec 20:3xZ): one shared tree per project let concurrent pair runs collide on git's index.lock
# and check out under each other; every row before MORE_FIX_T is superseded (results/b1c/P/more_superseded.jsonl)
TREE = f"b1cmore-r{ARG}" if MODE == "pair" else "b1cmore"
MORE_FIX_T = "2026-12-22T20:35:00Z"
REPRO = ("selected", "files", "time_share", "test_s", "skipped_exec", "skipped_func", "missed", "missed_visible")


RUN = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())   # this run's id, in every row it writes


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def good_row(p, rank):
    f = os.path.join(C.OUT, p, "tools.jsonl")
    sf = os.path.join(C.OUT, p, "tools_superseded.jsonl")
    sup = {(x["rank"], x["start"]) for x in map(json.loads, open(sf))} if os.path.exists(sf) else set()
    got = None
    for r in map(json.loads, open(f)) if os.path.exists(f) else []:
        if r.get("rank") == rank and r.get("status") == "ok" and (r["rank"], r.get("start")) not in sup:
            got = r
    return got


def scens(r):
    return [sc for sc in ("S", "F") if sc in r and not r[sc].get("timeout") and "failing" in r[sc]
            and isinstance((r[sc].get("tools") or {}).get("proviso"), dict)]


def apply(tree, p, c, sc):
    B.to_parent(tree, p)
    if sc == "S":
        return sorted(B.apply_source(tree, p, c)), []
    B.apply_full(tree, p, c)
    st = sorted(f for _, f in B._changed(tree, p, c))
    return st, [f for f in st if I._is_test_path(f) and f.endswith(".py")]


def pick(e):
    return None if not isinstance(e, dict) else {k: (len(e[k]) if isinstance(e.get(k), list) else e.get(k))
                                                 for k in REPRO if k in e}


def order(r, mp, base, stored_check=None):
    """{sc: {...}}: v26_rerun.redo on the stored map; check = the default set against stored_check (default: the
    row's own ValueRTS entry)."""
    p, c = r["parent"], r["id"]
    tree = PL.make_tree(TREE, p)
    B.use_targets(tree)
    caches = V.Caches(tree)
    cov = R26.load_map(mp, REL)
    out = {}
    try:
        for sc in scens(r):
            _, edited = apply(tree, p, c, sc)
            st = (stored_check or {}).get(sc) if stored_check else r[sc]["tools"]["proviso"]
            ctx = R26.Ctx(base, r.get("universe_def") or B.universe_def(NAME), r[sc].get("failing"), edited, st,
                          R26.stored_raw((r[sc].get("selections") or {}).get("file")))
            res, check = R26.redo(tree, cov, ctx, caches, REL)
            out[sc] = {"order": res["v2.6.0+order"]["entry"], "order_why": res["v2.6.0+order"]["why"],
                       "order_visible_rule": res["v2.6.0+order"]["visible_rule"],
                       "order_raw_selected": None if res["v2.6.0+order"]["raw"] is None else len(res["v2.6.0+order"]["raw"]),
                       "check": check, "default_raw_equals_check": res["v2.6.0"]["raw"] == res["check"]["raw"],
                       "selection_s": res["v2.6.0+order"]["secs"]}
    finally:
        B.to_parent(tree, p)
        PL.reset(tree)
    return out


def impacted(r, cov, base, config, st):
    """{sc: {...}} as impacted.run, on the given row's universe, failures and stored diff."""
    p, c = r["parent"], r["id"]
    plain = {k: tt for k, (ok_, tt) in base.items()}
    universe = PL.universe_of(cov, PL.failing(base))
    tree = PL.make_tree(TREE, p)
    out = {}
    try:
        for sc in ("S", "F"):
            if sc not in r or r[sc].get("timeout") or "failing" not in r[sc]:
                continue
            stored, edited = apply(tree, p, c, sc)
            ref, _ = B.affected(tree, cov, universe)
            IM.commit_state(tree)
            files, changed, secs, err = IM.select(tree, p, st, config)
            e = {"changed_files_tool": changed, "changed_files_stored": stored,
                 "changed_files_equal": changed is not None and set(changed) == set(stored)}
            truth = set(r[sc]["failing"])
            if err or files is None:
                e["impacted"] = {"error": err or "no result", "did_not_run": True, "selection_s": secs}
            else:
                sel = {n for n in universe if n.split("::", 1)[0] in set(files)}
                sc_out = {"tools": B.score({"impacted": sel}, {"impacted": {"selection_s": secs, "files": len(files),
                                                                            "selected_files": files}},
                                           universe, plain, truth, ref, edited)}
                visible.annotate_sc(sc_out, lambda t: {"impacted": files})
                e["impacted"] = sc_out["tools"]["impacted"]
                e["visible_rule"] = sc_out.get("visible_rule")
            e["failing"], e["universe"] = sorted(truth), len(universe)
            out[sc] = e
    finally:
        B.to_parent(tree, p)
        PL.reset(tree)
    return out


def write(path, rec):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a") as fh:
        fh.write(json.dumps(rec) + "\n")


def head(r, tool, config=None):
    return {"project": NAME, "id": r["id"], "parent": r["parent"], "rank": r.get("rank"), "tool": tool,
            "config": config, "machine": os.environ.get("B1C_MACHINE", "pc"), "host": socket.gethostname(),
            "tag": T.TAG, "tool_commit": T.COMMIT, "start": now(), "run": RUN, "tree": TREE,
            "note": "selection only on the pair's stored data; selection seconds indicative only, not for timing"}


def settings():
    s = json.load(open(IM.SETTINGS))
    st = s.get(f"b1c/{NAME}") or s.get(f"b1/{NAME}")
    if not st:
        raise SystemExit(f"no pytest-impacted settings for {NAME} (results/impacted/settings.json)")
    return st


def pair(rank):
    C.use(NAME)
    if os.environ.get("B1C_MACHINE", "pc") != C.machine_of(NAME):
        sys.exit(f"{NAME} runs on the {C.machine_of(NAME)}")
    r = good_row(NAME, rank)
    if r is None:
        sys.exit(f"{NAME} rank {rank}: no good ValueRTS + testmon row yet")
    cpus = os.environ.get("B1C_CPUS")
    if cpus:
        os.sched_setaffinity(0, {int(x) for x in cpus.split(",")})
    d = os.path.join(PL.WORK, "b1", r["id"][:12])
    mp = os.path.join(d, "covmap.json")
    base = T.stored(os.path.join(PL.WORK, "b1c", r["id"][:12], "base_outcomes.json"))
    out = os.path.join(C.OUT, NAME, "more.jsonl")
    info = IM.tool_info()
    st = settings()
    # B1C_IMPACTED_CONFIGS (default "default"): no-dep-files waits for the user (no stored B1 row to smoke-test it against)
    cfgs = [c_ for c_ in os.environ.get("B1C_IMPACTED_CONFIGS", "default").split(",") if c_ in IM.CONFIGS]
    jobs = [("order", None)] + [("impacted", cfg) for cfg in cfgs]
    done = {(x["rank"], x["tool"], x.get("config")) for x in map(json.loads, open(out)) if x.get("start", "") >= max(r["start"], MORE_FIX_T)
            and not x.get("error")} if os.path.exists(out) else set()
    for tool, cfg in jobs:
        if (rank, tool, cfg) in done:
            continue
        rec, t = head(r, tool, cfg), time.time()
        try:
            if not base or not os.path.exists(mp):
                raise RuntimeError("no stored map / base outcomes for the pair")
            if tool == "order":
                rec.update(order(r, mp, base))
            else:
                rec["tool_info"], rec["settings"] = info, st
                rec.update(impacted(r, PL.jload(mp), base, cfg, st))
        except Exception as e:  # noqa: BLE001
            rec["error"] = repr(e)[:600]
        rec["secs"], rec["end"] = round(time.time() - t, 1), now()
        write(out, rec)
        print(now(), NAME, rank, tool, cfg or "", "error" if rec.get("error") else "ok", flush=True)


def smoke_order(b1_id):
    """On a B1 pair: the stored v2.6.0 rerun rows (default and order-in-file) give the row, the map and the stored
    entries; v2.6.2's default ("check") is compared with v2.6.0's default entry, v2.6.2's order-in-file with v2.6.0's."""
    C.use(NAME)
    rows = {}
    for d in ("rerun-v2.6.0", "rerun-v2.6.0-orderinfile"):
        for x in open(os.path.join(HERE, "results", "b1", NAME, d, "rows.jsonl")):
            y = json.loads(x)
            if y["id"].startswith(b1_id):
                rows[d] = y
    r, ro = rows["rerun-v2.6.0"], rows["rerun-v2.6.0-orderinfile"]
    mp = os.path.join(PL.BASE_WORK, r["rerun"]["map"])
    base = PL.jload(os.path.join(PL.WORK, "b1", r["id"][:12], "base_outcomes.json"))
    t = time.time()
    res = order(r, mp, base, {sc: r[sc]["tools"]["proviso"] for sc in scens(r)})
    cmp = {sc: {"order_v262": pick(res[sc]["order"]), "order_v260_stored": pick(ro[sc]["tools"]["proviso"]),
                "order_same": pick(res[sc]["order"]) == pick(ro[sc]["tools"]["proviso"]),
                "default_v262_vs_v260_check": res[sc]["check"]} for sc in res}
    rec = {"project": NAME, "id": r["id"], "tool": "order", "compare": cmp,
           "all_same": bool(cmp) and all(v["order_same"] for v in cmp.values()), "secs": round(time.time() - t, 1),
           "tag": T.TAG, "machine": os.environ.get("B1C_MACHINE", "pc"), "at": now()}
    return rec


def smoke_impacted(b1_id):
    C.use(NAME)
    stored = [json.loads(x) for x in open(IM.ROWS)]
    stored = [x for x in stored if x.get("bench") == "b1" and x["project"] == NAME and x["id"].startswith(b1_id)]
    r = next(x for x in IM.rows_of("b1", NAME) if x["id"].startswith(b1_id))
    d = os.path.join(PL.WORK, "b1", r["id"][:12])
    cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
    st, t, cmp = json.load(open(IM.SETTINGS))[f"b1/{NAME}"], time.time(), {}
    for cfg in IM.CONFIGS:
        res = impacted(r, cov, base, cfg, st)
        old = next((x for x in stored if x.get("config", "default") == cfg), None)
        for sc in res:
            a, b = pick(res[sc]["impacted"]), pick(((old or {}).get(sc) or {}).get("impacted"))
            cmp[f"{cfg} {sc}"] = {"smoke": a, "stored": b, "same": b is not None and a == b,
                                  "changed_files_equal": res[sc]["changed_files_equal"]}
    return {"project": NAME, "id": r["id"], "tool": "impacted", "compare": cmp,
            "all_same": bool(cmp) and all(v["same"] for v in cmp.values()), "secs": round(time.time() - t, 1),
            "tag": T.TAG, "machine": os.environ.get("B1C_MACHINE", "pc"), "at": now()}


DEPF = """
import json, sys
from pathlib import PurePosixPath
from pytest_impacted.globs import DEFAULT_DEPENDENCY_FILE_PATTERNS as N, DEFAULT_DEPENDENCY_GLOB_PATTERNS as G, matches_any_glob
print(json.dumps([f for f in json.loads(sys.argv[1]) if PurePosixPath(f).name in N or matches_any_glob(f, G)]))
"""


def dep_files(files):
    import subprocess
    r = subprocess.run([os.path.join(IM.VENV, "bin", "python"), "-c", DEPF, json.dumps(files)], capture_output=True,
                       text=True, check=True)
    return json.loads(r.stdout)


def smoke_nodep(n):
    """Both configurations on the same scenario state of N B1 pairs: loguru, the pairs of its stored impacted rows;
    another project, its B1 pairs in Track F's order with those that change a dependency file first."""
    C.use(NAME)
    s = json.load(open(IM.SETTINGS))
    st = s.get(f"b1/{NAME}") or s.get(f"b1c/{NAME}")     # same layout (b1c/: decided from the layout only)
    rows = IM.rows_of("b1", NAME)
    if NAME == "loguru":
        ids = [x["id"] for x in map(json.loads, open(IM.ROWS)) if x.get("bench") == "b1" and x["project"] == NAME]
        rows = [r for r in rows if r["id"] in ids]
    else:
        import subprocess
        def chg(r):
            out = subprocess.run(["git", "-C", PL.src_repo(), "diff", "--name-only", r["parent"], r["id"]],
                                 capture_output=True, text=True).stdout.split()
            return out
        rows = sorted(rows, key=lambda r: 0 if dep_files(chg(r)) else 1)
    rows = rows[:n]
    out, ok = [], True
    for r in rows:
        p, c = r["parent"], r["id"]
        tree = PL.make_tree(TREE, p)
        try:
            for sc in ("S", "F"):
                if sc not in r or r[sc].get("timeout") or "failing" not in r[sc]:
                    continue
                stored, _ = apply(tree, p, c, sc)
                IM.commit_state(tree)
                got = {}
                for cfg in ("default", "no-dep-files"):
                    files, changed, secs, err = IM.select(tree, p, st, cfg)
                    got[cfg] = {"files": files, "changed": changed, "error": err}
                ch = got["default"]["changed"] or stored
                dep = dep_files(ch)
                a, b = got["default"]["files"], got["no-dep-files"]["files"]
                if a is None or b is None:
                    verdict, good = "a configuration gave no result", False
                elif not dep:
                    good = set(a) == set(b)
                    verdict = "no dependency file changed: equal" if good else "no dependency file changed: NOT EQUAL"
                else:
                    good = set(b) <= set(a)
                    verdict = "dependency file changed: subset" if good else "dependency file changed: NOT A SUBSET"
                ok &= good
                out.append({"id": c, "sc": sc, "dependency_files_changed": dep, "default_files": None if a is None else len(a),
                            "nodep_files": None if b is None else len(b), "ok": good, "verdict": verdict,
                            "errors": {k: v["error"] for k, v in got.items() if v["error"]}})
        finally:
            B.to_parent(tree, p)
            PL.reset(tree)
    return {"project": NAME, "tool": "impacted no-dep-files", "settings": st, "pairs": len(rows), "checks": out,
            "all_ok": ok and bool(out), "rule": "no dependency file changed: equal to default; changed: subset of default",
            "tag": T.TAG, "machine": os.environ.get("B1C_MACHINE", "pc"), "at": now()}


if __name__ == "__main__":
    if MODE == "smoke-nodep":
        rec = smoke_nodep(int(ARG))
        f = os.path.join(HERE, "results", "b1c", "smoke", f"nodep-{NAME}.json")
        os.makedirs(os.path.dirname(f), exist_ok=True)
        json.dump(rec, open(f, "w"), indent=1)
        print(json.dumps({"all_ok": rec["all_ok"], "checks": [(x["id"][:10], x["sc"], x["dependency_files_changed"],
                                                               x["default_files"], x["nodep_files"], x["verdict"])
                                                              for x in rec["checks"]]}))
        sys.exit(0)
    if MODE == "pair":
        pair(int(ARG))
    else:
        rec = smoke_order(ARG) if MODE == "smoke-order" else smoke_impacted(ARG)
        f = os.path.join(HERE, "results", "b1c", "smoke", f"{rec['tool']}-{NAME}-{rec['id'][:12]}.json")
        os.makedirs(os.path.dirname(f), exist_ok=True)
        json.dump(rec, open(f, "w"), indent=1)
        print(json.dumps({"all_same": rec["all_same"], "compare": rec["compare"]})[:3000])
