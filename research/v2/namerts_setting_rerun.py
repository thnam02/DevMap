"""(2026-12-05, user) NameRTS rerun with one of NameRTS's own per-project settings that our driver did not pass
(results/TOOL_ADJUSTMENTS.md, "NameRTS's settings against NameRTS's own configuration"). NameRTS only: its set-up
(init: NameRTS's own instrumented run of the suite at P) and its selection in scenarios S and F, then scored against
the stored outcomes (the row's failing tests, universe and plain-run times). Every other tool's numbers stay.

Setting = environment variables for namerts_driver.py, e.g. NAMERTS_REGISTRY_KEYWORDS=register (dask).

  python namerts_setting_rerun.py run PROJECT TAG K=V [K=V ...] [--check N] [--skip ID12,...]
        every ok B1 row of PROJECT -> results/b1/PROJECT/namerts_<TAG>.json (resumable: done pairs are kept).
        --check N: for the first N pairs, also NameRTS as it ran (the setting unset), which must reproduce the row.
        --skip: pairs (first 12 hex digits) left for later, e.g. rows about to be superseded and run again.
  python namerts_setting_rerun.py apply PROJECT TAG
        rows rewritten (NameRTS's S and F entries only; the old entry under its `as_is`); old rows -> superseded.jsonl
"""
import copy
import glob
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import visible  # noqa: E402


def _rows(project):
    out = []
    for f in sorted(glob.glob(os.path.join(b1.OUT, project, "rows.w*.jsonl"))):
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                if r.get("status") == "ok":
                    out.append((f, r))
    return out


def one(tree, p, c, d, row, cache, setting):
    """NameRTS init at P and selection in S and F with `setting` (env vars; {} = as it ran). Scored per scenario."""
    keep = {k: os.environ.get(k) for k in setting}
    os.environ.update(setting)
    try:
        b1.to_parent(tree, p)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, PL.PY)
        shutil.rmtree(cache, ignore_errors=True)
        t = time.time()
        PL.nrinit(tree, cache)
        init_s = round(time.time() - t, 1)
        dnr = b1.tool_run_interrupted(tree, t)
        base = PL.jload(os.path.join(d, "base_outcomes.json"))
        cov = PL.jload(os.path.join(d, "covmap.json"))
        plain = {k: tt for k, (ok_, tt) in base.items()}
        universe, _ = b1.universe_at(cov, base, PL.failing(base), row.get("universe_def") or "map")
        universe = set(universe)
        out = {"init_s": init_s, "did_not_run": dnr, "universe": len(universe), "universe_row": row.get("universe")}
        for sc in ("S", "F"):
            if not isinstance((row.get(sc) or {}).get("tools"), dict):
                continue
            if sc == "S":
                changed = b1.apply_source(tree, p, c)
            else:
                b1.apply_full(tree, p, c)
                changed = [f for _, f in b1._changed(tree, p, c)]
            ref, _ch = b1.affected(tree, cov, universe)
            ref_ok = {k: (None if v is None else len(v)) for k, v in ref.items()} == (row[sc].get("ref") or {})
            t = time.time()
            got = PL.namerts("select", tree, cache)
            secs = round(time.time() - t, 1)
            b1.to_parent(tree, p)
            edited = [f for f in changed if b1.I._is_test_path(f) and f.endswith(".py")] if sc == "F" else []
            s = {n for n in universe if n.split("::", 1)[0] in set(got)}
            extra = {"selection_s": secs, "files": len(set(got))}
            if dnr:
                extra["did_not_run"] = dnr
            e = b1.score({"namerts": s}, {"namerts": extra}, universe, plain, row[sc]["failing"],
                         ref if ref_ok else {}, edited)["namerts"]
            fake = {"tools": {"namerts": e}}
            visible.annotate_sc(fake, lambda t_: {"namerts": sorted(got)})
            out[sc] = {"entry": e, "visible_rule": fake.get("visible_rule"), "ref_reproduced": ref_ok,
                       "selected_files": sorted(got)}
        return out
    finally:
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def _same(entry, stored):
    # (2026-12-06, user) a run that did not run (killed for memory) never reproduces a row that ran
    return (all(entry.get(k) == stored.get(k) for k in ("selected", "files", "missed"))
            and bool(entry.get("did_not_run")) == bool(stored.get("did_not_run")))


def run(project, tag, setting, check, skip=()):
    b1.use(project)
    out_path = os.path.join(b1.OUT, project, f"namerts_{tag}.json")
    res = PL.jload(out_path) or {}
    res.update({"project": project, "setting": setting, "python": PL.PY, "pairs": res.get("pairs", {})})
    rows = _rows(project)
    for k, (rf, row) in enumerate(rows):
        c, p = row["id"], row["parent"]
        if (c in res["pairs"] and "error" not in res["pairs"][c]) or c[:12] in skip:
            continue
        d = os.path.join(PL.WORK, "b1", c[:12])
        tree = PL.make_tree("nrset-w0", p)
        b1.use_targets(tree)
        rec = {"rows_file": os.path.relpath(rf, b1.OUT), "rank": row.get("rank")}
        try:
            if k < check:
                a = one(tree, p, c, d, row, os.path.join(d, "nr-cache-asis-check"), {})
                rec["as_is_check"] = {sc: {"reproduced": _same(a[sc]["entry"], row[sc]["tools"].get("namerts") or {}),
                                           "selected": a[sc]["entry"]["selected"], "files": a[sc]["entry"]["files"],
                                           "missed": a[sc]["entry"]["missed"]}
                                      for sc in ("S", "F") if sc in a}
                rec["as_is_check"]["init_s"] = a["init_s"]
            rec.update(one(tree, p, c, d, row, os.path.join(d, f"nr-cache-{tag}"), setting))
        except Exception:  # noqa: BLE001
            import traceback
            rec["error"] = traceback.format_exc()[-1500:]
        res["pairs"][c] = rec
        print(time.strftime("%H:%M:%S"), project, k, c[:12], rec.get("error", "")[-200:] or
              {sc: (rec[sc]["entry"]["selected"], (row[sc]["tools"].get("namerts") or {}).get("selected"))
               for sc in ("S", "F") if sc in rec}, rec.get("as_is_check", ""), flush=True)
        tmp = out_path + ".tmp"
        json.dump(res, open(tmp, "w"), indent=1, default=str)
        os.replace(tmp, out_path)


def apply(project, tag):
    b1.use(project)
    res = json.load(open(os.path.join(b1.OUT, project, f"namerts_{tag}.json")))
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    why = (f"NameRTS re-run (user, 2026-12-05) with NameRTS's own setting for {project} "
           f"({', '.join(f'{k}={v}' for k, v in res['setting'].items())}): set-up and selection redone, scored against "
           f"the stored outcomes (results/b1/{project}/namerts_{tag}.json; results/TOOL_ADJUSTMENTS.md)")
    by_file = {}
    for c, rec in res["pairs"].items():
        if "error" in rec:
            print("not applied", c[:12], rec["error"][-200:])
            continue
        by_file.setdefault(os.path.join(b1.OUT, rec["rows_file"]), {})[c] = rec
    for rf, recs in by_file.items():
        lines, old = [], []
        for line in open(rf):
            if not line.strip():
                continue
            r = json.loads(line)
            rec = recs.get(r["id"])
            if rec is None:
                lines.append(line if line.endswith("\n") else line + "\n")
                continue
            new = copy.deepcopy(r)
            for sc in ("S", "F"):
                if sc not in rec:
                    continue
                prev = r[sc]["tools"].get("namerts") or {}
                e = dict(rec[sc]["entry"])
                e["setting"] = res["setting"]
                e["as_is"] = {k: prev.get(k) for k in ("selected", "files", "time_share", "test_s", "missed",
                                                       "missed_visible", "did_not_run") if k in prev}
                new[sc]["tools"]["namerts"] = e
                vr = (rec[sc].get("visible_rule") or {}).get("file_level", {}).get("namerts")
                if vr is not None:
                    new[sc].setdefault("visible_rule", {}).setdefault("file_level", {})["namerts"] = vr
            new["namerts_rerun"] = {"at": at, "why": why, "setting": res["setting"], "init_s": rec["init_s"],
                                    "as_is_init_s": r.get("namerts_init_s"),
                                    "old_row": "superseded.jsonl (beside this rows file)"}
            lines.append(json.dumps(new) + "\n")
            old.append(r)
        tmp = rf + ".tmp"
        open(tmp, "w").writelines(lines)
        os.replace(tmp, rf)
        with open(os.path.join(os.path.dirname(rf), "superseded.jsonl"), "a") as fh:
            for r in old:
                fh.write(json.dumps({"superseded": f"superseded {at}: {why}", **r}) + "\n")
        print(rf, "rows re-scored", len(old))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        opt = {}
        for o in ("--check", "--skip"):
            if o in a:
                i = a.index(o)
                opt[o] = a[i + 1]
                a = a[:i] + a[i + 2:]
        run(a[1], a[2], dict(x.split("=", 1) for x in a[3:]), int(opt.get("--check", 0)),
            [x for x in opt.get("--skip", "").split(",") if x])
    else:
        apply(a[1], a[2])
