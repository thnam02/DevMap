"""Whole-file re-score of the stored B1 / B1b rows (user decision 2026-11-30). Wherever a selection was cut to the
universe, a whole-file entry (a test file the tool runs whole, e.g. one whose collection reads a changed file) is now
expanded to that file's universe tests (pipeline.within), for every tool that can return one: ValueRTS, its variants and
its traditional mode (NameRTS, EkstaP and TDAD were already scored per file; testmon returns test ids). Rows whose numbers
change are rewritten in place with the new numbers; the old row goes to the project's superseded.jsonl.

  python research/v2/wholefile_rescore.py check b1 PROJECT | b1b    # what would change, no write
  python research/v2/wholefile_rescore.py write b1 PROJECT | b1b    # rewrite the rows that change
Run from the frozen v2.3.2 checkout (eval-pc) with the project's interpreter, after `rescore_v232.py select v232w ...`.

Per row and scenario:
  rows with saved selections (b1.save_selections, rows since 2026-11-28): every tool's set is rebuilt from its saved
    raw selection as b1.selections builds it (ValueRTS-family entries with within), the exec reference from the saved
    traditional selection (within), the func reference from the map and the change (tree in the scenario's state), and
    every tool is scored again (b1.score). Reproduction check first: with the old plain cut the rebuilt sets must give
    the stored selected count and missed tests of every tool, else the row is left as it is.
  other rows: the offline v2.3.2 selection (rescore TAG v232w: plain-cut ids, whole-file entries, traditional) gives
    ValueRTS v2.3.2 (tools["proviso-v2.3.2"], or tools["proviso"] where the row ran on v2.3.2) and traditional. A tool is
    re-scored only if its plain cut reproduces the stored selected count and missed tests. Their SafeR columns are
    recomputed with the scenario's reference sets (exec from the v2.3.2 traditional selection with within; func from
    the map and the change). Other tools' selections were not kept: where the exec reference grew, their skipped_exec
    columns are marked stale (skipped_exec_stale). Where ValueRTS changed, its ablation variants (proviso-<part>) are
    selected again from the same map on a tree in the scenario's state (b1_ablate_rows.ablate, v2.3.2).
Every change is logged to results/wholefile_rescore.jsonl."""
from __future__ import annotations

import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import rts as SEL  # noqa: E402
from dc_engine import impact as I  # noqa: E402

TAG = os.environ.get("WHOLEFILE_TAG", "v232w")
V232 = "a36ffe0"
RESULTS = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
LOG = os.path.join(RESULTS, "wholefile_rescore.jsonl")
NUM = ("selected", "files", "testr", "time_share", "test_s", "missed")
REPRO = ("selected", "missed")
REASON = ("superseded 2026-11-30: whole-file entries in ValueRTS-family selections were cut away when scoring "
          "(results/b1/MISS_DIAGNOSIS_B1.md); re-scored with them expanded to the file's universe tests "
          "(wholefile_rescore.py)")


def fam(t):
    return t in ("proviso", "traditional") or t.startswith("proviso-")


def _edited(ctx, sc):
    """Test files the commit edits (scenario F counts their tests as selected, as b1.scenario does)."""
    if sc != "F" or ctx.kind != "b1":
        return []
    fs = [f for _, f in b1._changed(PL.src_repo(), ctx.r["parent"], ctx.r["id"])]
    return [f for f in fs if I._is_test_path(f) and f.endswith(".py")]


def _func_ref(tree, cov, u):
    ch = SEL.Change(tree, [PL.CFG["pkg"]])
    if ch.new_files:
        return None
    funcs, _ = ch.units()
    return {n for n in u if I.test_funcs(cov, n) & funcs}


def _sets(raw, u, missing, expand):
    cut = (lambda v: PL.within(v, u)) if expand else (lambda v: set(v) & u)
    sets = {"run_all": set(u)}
    for t, v in raw.items():
        if t == "testmon_always_added":
            continue
        if fam(t):
            sets[t] = set(u) if v is None else cut(v) | set(missing)
        elif t == "testmon":
            sets[t] = (set(v) & u) | (set(raw.get("testmon_always_added") or []) & u)
        elif t in ("namerts", "ekstap"):
            fs = set(v)
            sets[t] = {n for n in u if n.split("::", 1)[0] in fs}
        elif t == "tdad":
            import tdad_select as T
            sets[t] = T.expand(v, u)
    return sets


def _differs(a, b, keys):
    return {k: [a.get(k), b.get(k)] for k in keys if a.get(k) != b.get(k)}


class Ctx:
    """One row: universe, outcomes, map, and a lazily built tree in a scenario's state (for the func reference)."""

    def __init__(self, kind, r, d):
        self.kind, self.r, self.d = kind, r, d
        self.cov = PL.jload(os.path.join(d, "covmap.json"))
        base = PL.jload(os.path.join(d, "base_outcomes.json"))
        self.plain = {k: tt for k, (ok_, tt) in base.items()}
        self.u, self.missing = b1.universe_at(self.cov, base, PL.failing(base), r.get("universe_def", "map"))
        self.u = set(self.u)

    def ablation(self, sc, x, truth, edited):
        """B1 only: the ablation variants again (b1_ablate_rows.ablate, which now keeps whole-file entries), on a tree
        in the scenario's state, with the scenario's reference sets (b1.affected)."""
        import b1_ablate_rows as ABL
        r = self.r
        p, c = r["parent"], r["id"]
        tree = PL.make_tree("wf-rescore", p)
        b1.use_targets(tree)
        b1.to_parent(tree, p)
        try:
            (b1.apply_source if sc == "S" else b1.apply_full)(tree, p, c)
            ref, _ = b1.affected(tree, self.cov, self.u)
            scored, check = ABL.ablate(tree, self.cov, ABL.no_fixture_attribution(self.cov), self.u, self.plain,
                                       set(truth), ref, edited, x["tools"])
            return scored, check
        finally:
            b1.to_parent(tree, p)

    def func_ref(self, sc):
        r = self.r
        if self.kind == "b1":
            p, c = r["parent"], r["id"]
            tree = PL.make_tree("wf-rescore", p)
            b1.use_targets(tree)
            b1.to_parent(tree, p)
            try:
                (b1.apply_source if sc == "S" else b1.apply_full)(tree, p, c)
                return _func_ref(tree, self.cov, self.u)
            finally:
                b1.to_parent(tree, p)
        import rescore_v232 as RS
        import swe_probe as P
        B = RS._b1b()
        x = P.load_instances()[r["id"]]
        tree = os.path.join(PL.WORK, "trees", "wf-rescore")
        want = (self.cov.get("__base__") or {}).get("commit", "")
        fc = RS._fetch_commit(tree, P.repo_clone(r["repo"]), want) or RS._fixed_commit(tree, P.repo_clone(r["repo"]), x)
        if fc != want:
            raise RuntimeError(f"fixed commit {fc[:10]} is not the map's {want[:10]}")
        try:
            B.reverse(tree, fc, B.source_part(x["patch"]))
            return _func_ref(tree, self.cov, self.u)
        finally:
            b1.to_parent(tree, fc)


def _score_one(ctx, s, sc, truth, edited, ref):
    return b1.score({"x": s}, {}, ctx.u, ctx.plain, truth, ref, edited)["x"]


def rescore_saved(ctx, sc, x, log):
    """Scenario with saved selections: every tool again. Returns (new scenario or None, notes)."""
    raw = PL.jload(os.path.join(PL.BASE_WORK, x["selections"]["file"]))
    truth, edited = x.get("failing", []), _edited(ctx, sc)
    old = _sets(raw, ctx.u, ctx.missing, False)
    new = _sets(raw, ctx.u, ctx.missing, True)
    if all(old.get(t) == new.get(t) for t in new) and \
            (raw.get("traditional") is None or set(raw["traditional"]) & ctx.u == PL.within(raw["traditional"], ctx.u)):
        return None, "no whole-file entry adds a test"
    chk = b1.score(old, {}, ctx.u, ctx.plain, truth, {}, edited)
    bad = {t: _differs(x["tools"][t], chk[t], REPRO) for t in chk if t in x["tools"] and "error" not in x["tools"][t]}
    bad = {t: v for t, v in bad.items() if v}
    if bad:
        return None, f"not re-scored: the saved selections do not reproduce the stored numbers {bad}"
    ref = {"exec": set(ctx.u) if raw.get("traditional") is None else PL.within(raw["traditional"], ctx.u),
           "func": ctx.func_ref(sc) if x.get("ref", {}).get("func") is not None else None}
    sc_new = b1.score(new, {}, ctx.u, ctx.plain, truth, ref, edited)
    out, changed = dict(x), []
    out["tools"] = dict(x["tools"])
    for t, st in x["tools"].items():
        if t not in sc_new or "error" in st:
            continue
        # a tool whose set is unchanged keeps its numbers (NameRTS's and EkstaP's 'files' is the raw file count);
        # only its SafeR columns follow the reference sets
        same = old.get(t) == new.get(t)
        nv = {k: v for k, v in sc_new[t].items() if (k in NUM and not same) or k.startswith("skipped_")}
        moved = {k: st.get(k) for k in nv if st.get(k) != nv[k]}
        if moved:
            out["tools"][t] = {**st, **nv, "wholefile": {"stored": moved}}
            changed.append(t)
            log.append({"tool": t, "sc": sc, "stored": moved, "new": {k: nv[k] for k in moved}})
    out["ref"] = {k: (None if v is None else len(v)) for k, v in ref.items()}
    out["ref_files"] = {k: (None if v is None else len(b1._files(v))) for k, v in ref.items()}
    return (out, changed) if changed else (None, "numbers unchanged")


def rescore_offline(ctx, sc, x, rec, row_v232, log):
    """Scenario without saved selections: ValueRTS v2.3.2 and traditional from the offline v2.3.2 selection."""
    truth, edited = x.get("failing", []), _edited(ctx, sc)
    if not rec or "error" in rec:
        return None, [], f"no offline selection ({(rec or {}).get('error', 'missing')})"
    if "ids" not in rec:
        return None, [], "offline selection lacks the plain-cut ids (rerun rescore_v232 select)"
    key = "proviso-v2.3.2" if "proviso-v2.3.2" in x["tools"] else ("proviso" if row_v232 else None)
    cand = []
    if key:
        cand.append((key, rec["ids"], rec.get("whole", [])))
    tr = rec.get("traditional") or {}
    if "traditional" in x["tools"] and "ids" in tr:
        cand.append(("traditional", tr["ids"], tr.get("whole", [])))
    plan, notes = [], []
    for t, ids, whole in cand:
        st = x["tools"][t]
        if "error" in st:
            continue
        s_old = set(ctx.u) if ids is None else (set(ids) & ctx.u) | set(ctx.missing)
        s_new = set(ctx.u) if ids is None else PL.within(list(ids) + list(whole), ctx.u) | set(ctx.missing)
        if s_old == s_new:
            continue
        bad = _differs(st, _score_one(ctx, s_old, sc, truth, edited, {}), REPRO)
        if bad:
            notes.append(f"{t} not re-scored: the offline v2.3.2 selection does not reproduce the stored numbers {bad}")
            continue
        plan.append((t, s_new))
    tr_grew = "ids" in tr and tr["ids"] is not None and PL.within(list(tr["ids"]) + tr.get("whole", []), ctx.u) != set(tr["ids"]) & ctx.u
    if not plan:
        return None, [], "; ".join(notes) or "no whole-file entry adds a test"
    ref = {}
    if any(k.startswith("skipped_") for t, _ in plan for k in x["tools"][t]):
        ref = {"exec": set(ctx.u) if tr.get("ids") is None else PL.within(list(tr["ids"]) + tr.get("whole", []), ctx.u),
               "func": ctx.func_ref(sc) if x.get("ref", {}).get("func") is not None else None}
    out, changed = dict(x), []
    out["tools"] = dict(x["tools"])
    for t, s_new in plan:
        st = x["tools"][t]
        r_ = {k: v for k, v in _score_one(ctx, s_new, sc, truth, edited, ref if any(k.startswith("skipped_") for k in st) else {}).items()
              if k in NUM or k.startswith("skipped_")}
        moved = {k: st.get(k) for k in r_ if st.get(k) != r_[k]}
        if moved:
            out["tools"][t] = {**st, **r_, "wholefile": {"stored": moved,
                                                          "source": f"offline v2.3.2 selection (rescore {TAG})"}}
            changed.append(t)
            log.append({"tool": t, "sc": sc, "stored": moved, "new": {k: r_[k] for k in moved}})
    if tr_grew and ref:
        out["ref"] = {**x.get("ref", {}), "exec": len(ref["exec"])}
        out["ref_files"] = {**x.get("ref_files", {}), "exec": len(b1._files(ref["exec"]))}
        for t, st in x["tools"].items():
            if t not in changed and "skipped_exec" in st:
                out["tools"][t] = {**st, "skipped_exec_stale": "the exec reference grew with the whole-file expansion; "
                                                                "this tool's selection was not kept, so skipped_exec "
                                                                "is the stored one"}
    if not changed:
        return None, [], "; ".join(notes) or "numbers unchanged"
    abl = sorted(t for t in x["tools"] if t.startswith("proviso-") and t != "proviso-v2.3.2")
    if abl and ctx.kind == "b1" and any(t in ("proviso", "proviso-v2.3.2") for t in changed):
        # ValueRTS moved: its ablation variants (selected from the same map) are selected again
        try:
            scored, check = ctx.ablation(sc, x, truth, edited)
            for t in abl:
                if t not in scored:
                    continue
                st = x["tools"][t]
                nv = {k: v for k, v in scored[t].items() if k in NUM or k.startswith("skipped_")}
                moved = {k: st.get(k) for k in nv if st.get(k) != nv[k]}
                if moved:
                    out["tools"][t] = {**st, **nv, "wholefile": {"stored": moved,
                                                                  "source": "ablation variants selected again "
                                                                            "(b1_ablate_rows.ablate, v2.3.2)"}}
                    changed.append(t)
                    log.append({"tool": t, "sc": sc, "stored": moved, "new": {k: nv[k] for k in moved}})
            notes.append(f"ablation variants selected again; ValueRTS check (expanded) {check}")
        except Exception as e:  # noqa: BLE001
            notes.append(f"ablation entries not re-scored: {repr(e)[:200]}")
    return out, changed, "; ".join(notes)


def run(kind, name, write):
    if kind == "b1":
        b1.use(name)
        paths = sorted(glob.glob(os.path.join(b1.res(), "rows.w*.jsonl")))
        sup = os.path.join(b1.res(), "superseded.jsonl")
        recdir = os.path.join(PL.WORK, "rescore", TAG)
    else:
        import rescore_v232 as RS
        import swe_probe as P
        B = RS._b1b()
        envs = B.envs_ok()
        paths = sorted(glob.glob(os.path.join(B.OUT, "rows.w*.jsonl")))
        sup = os.path.join(B.OUT, "superseded.jsonl")
        recdir = os.path.join(P.WORK, "rescore", TAG)
    counts = {"rows": 0, "changed_rows": 0, "not_reproduced": 0}
    for path in paths:
        rows = [json.loads(l) for l in open(path) if l.strip()]
        moved, out_rows = [], []
        for r in rows:
            scs = ("R",) if kind == "b1b" else ("S", "F")
            if r.get("status") != "ok" or not any("tools" in (r.get(s) or {}) for s in scs):
                out_rows.append(r)
                continue
            counts["rows"] += 1
            if kind == "b1":
                d = os.path.join(PL.WORK, "b1", r["id"][:12])
                rec = PL.jload(os.path.join(recdir, f"{r['id'][:12]}.json")) or {}
            else:
                B.configure(r["repo"], envs[(r["repo"], r["version"])])
                d = os.path.join(PL.WORK, "b1b", r["id"])
                rec = PL.jload(os.path.join(recdir, f"{r['id']}.json")) or {}
            row_v232 = str((r.get("proviso") or {}).get("commit", "")).startswith(V232)
            new, notes, changed_all, log = dict(r), {}, {}, []
            try:
                ctx = Ctx(kind, r, d)
                for sc in scs:
                    x = r.get(sc) or {}
                    if "tools" not in x:
                        continue
                    if x.get("selections"):
                        nx, info = rescore_saved(ctx, sc, x, log)
                        if nx is not None:
                            new[sc], changed_all[sc] = nx, info
                        else:
                            notes[sc] = info
                    else:
                        nx, ch, info = rescore_offline(ctx, sc, x, rec.get(sc), row_v232, log)
                        if nx is not None:
                            new[sc], changed_all[sc] = nx, ch
                        if info:
                            notes[sc] = info
            except Exception as e:  # noqa: BLE001
                notes["error"] = repr(e)[:300]
            if any("does not reproduce" in str(v) or "do not reproduce" in str(v) for v in notes.values()):
                counts["not_reproduced"] += 1
            if changed_all:
                counts["changed_rows"] += 1
                new["wholefile_rescore"] = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                            "changed": changed_all, "notes": notes}
                moved.append({"superseded": REASON, **r})
                out_rows.append(new)
                for e in log:
                    print("CHANGED", name, r["id"][:12], e, flush=True)
                if write:
                    with open(LOG, "a") as fh:
                        for e in log:
                            fh.write(json.dumps({"kind": kind, "project": name, "id": r["id"], **e}) + "\n")
            else:
                out_rows.append(r)
            if notes and any(("not re-scored" in str(v) or "error" in k or "lacks" in str(v) or "no offline" in str(v))
                             for k, v in notes.items()):
                print("NOTE", name, r["id"][:12], notes, flush=True)
        if write and moved:
            tmp = path + ".tmp"
            open(tmp, "w").writelines(json.dumps(r) + "\n" for r in out_rows)
            os.replace(tmp, path)
            with open(sup, "a") as fh:
                fh.writelines(json.dumps(r) + "\n" for r in moved)
    print("SUMMARY", kind, name, counts, "(written)" if write else "(check only)", flush=True)
    return counts


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("check", "write") or a[1] not in ("b1", "b1b"):
        sys.exit(__doc__)
    run(a[1], a[2] if a[1] == "b1" else "b1b", a[0] == "write")
