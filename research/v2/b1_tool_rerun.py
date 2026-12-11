"""(2026-12-06, user) Rerun of NameRTS and EkstaP on the B1 pairs where their stored run did not run (`did_not_run`:
their own pytest run stopped at collection), after the general rule (cfg_excluded.py: a test file the project's own
configuration excludes from collection on this Python is not passed to any tool by name). First use: B1 sqlalchemy,
whose `*_py314.py` files stopped both tools on every pair written before the rule (results/b1/NAMERTS_DID_NOT_RUN.md).

Per pair: each tool's set-up at P (its own instrumented run of the suite) and its selection in S and F, scored against
the stored outcomes (the row's failing tests, universe and plain-run times), as namerts_setting_rerun.py does for
NameRTS. Every other tool's numbers stay.
  NameRTS: in its own isolation mode, `xargs -a tests_to_run.txt pytest -n <n> --dist=isolation` (NAMERTS_WORKERS=n).
           n: NRRERUN_POOL if set; else the first pair runs at n = 2 with each process's memory sampled, and the later
           pairs use NameRTS's own value for projects it never configured (NameBDP's default, 60) if it fits
           NRRERUN_BUDGET_MB (default 6144) with a 2x margin per worker, else the largest n >= 2 that does. Each entry
           states its n.
           (2026-12-11, user) NRRERUN_POOL=1: one process, `xargs -a tests_to_run.txt pytest`, as B1's own runs after the
           rule; the entry's mode says so. RERUN_TIMING_NOTE, when set, is kept with each tool's entry (timing_note).
  EkstaP:  as NameRTS's artifact runs it (evaluate_ekstazip: use_isolation=False), one process.
  Check (first pair): NameRTS as it ran (one process, the rule off) must reproduce the stored "did not run".

  python b1_tool_rerun.py run PROJECT TAG        -> results/b1/PROJECT/tools_rerun_TAG.json (resumable per pair)
  python b1_tool_rerun.py apply PROJECT TAG      -> rows rewritten (both tools' S and F entries; the old entry under
                                                    `as_is`); old rows -> superseded.jsonl. Refused while the project's
                                                    own B1 run is going (sqlalchemy: overnight/sqla.done not a file).
"""
import contextlib
import copy
import fcntl
import json
import os
import shutil
import sys
import threading
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import visible  # noqa: E402
from namerts_setting_rerun import _rows  # noqa: E402

DEFAULT_N = 60
BUDGET = int(os.environ.get("NRRERUN_BUDGET_MB", "6144"))


@contextlib.contextmanager
def slot():
    """NRRERUN_LOCK (a file): held during each tool run; the main slice's TOOL_COST runs take the same lock for their
    whole duration (toolcost_main.sh), so a tool run never overlaps them."""
    lk = os.environ.get("NRRERUN_LOCK")
    if not lk:
        yield
        return
    with open(lk, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)
TOOLS = ("namerts", "ekstap")
SHORT = {"namerts": "nr", "ekstap": "ek"}


class Sampler(threading.Thread):
    """Peak resident memory, per second: the largest single isolated worker, and everything else together (MB)."""

    def __init__(self):
        super().__init__(daemon=True)
        self.worker, self.base, self.stop = 0, 0, False
        self.me = os.getpid()

    def _kids(self):
        kids, todo = [], [self.me]
        allp = {}
        for p in os.listdir("/proc"):
            if p.isdigit():
                try:
                    allp[int(p)] = int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1])
                except (OSError, ValueError, IndexError):
                    pass
        while todo:
            q = todo.pop()
            for pid, ppid in allp.items():
                if ppid == q:
                    kids.append(pid)
                    todo.append(pid)
        return kids

    def run(self):
        while not self.stop:
            w, b = 0, 0
            for pid in self._kids():
                try:
                    rss = next(int(x.split()[1]) for x in open(f"/proc/{pid}/status") if x.startswith("VmRSS")) // 1024
                    cmd = open(f"/proc/{pid}/cmdline").read()
                except (OSError, StopIteration, ValueError):
                    continue
                if "exec(eval(sys.stdin.readline()))" in cmd or "execnet" in cmd:   # an xdist worker
                    w = max(w, rss)
                else:
                    b += rss
            self.worker, self.base = max(self.worker, w), max(self.base, b)
            time.sleep(1)


def one(tool, tree, p, c, d, row, cache, setting):
    """`tool`'s set-up at P and selection in S and F with `setting` (env vars). Scored per scenario."""
    keep = {k: os.environ.get(k) for k in setting}
    os.environ.update(setting)
    try:
        b1.to_parent(tree, p)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, PL.PY)
        shutil.rmtree(cache, ignore_errors=True)
        t = time.time()
        if tool == "namerts":
            PL.nrinit(tree, cache)
        else:
            b1.ekstap("init", tree, cache)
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
            got = PL.namerts("select", tree, cache) if tool == "namerts" else b1.ekstap("select", tree, cache)
            secs = round(time.time() - t, 1)
            b1.to_parent(tree, p)
            edited = [f for f in changed if b1.I._is_test_path(f) and f.endswith(".py")] if sc == "F" else []
            s = {n for n in universe if n.split("::", 1)[0] in set(got)}
            extra = {"selection_s": secs, "files": len(set(got))}
            if dnr:
                extra["did_not_run"] = dnr
            e = b1.score({tool: s}, {tool: extra}, universe, plain, row[sc]["failing"],
                         ref if ref_ok else {}, edited)[tool]
            fake = {"tools": {tool: e}}
            visible.annotate_sc(fake, lambda t_: {tool: sorted(got)})
            out[sc] = {"entry": e, "visible_rule": fake.get("visible_rule"), "ref_reproduced": ref_ok,
                       "selected_files": sorted(got)}
        cx = PL.jload(os.path.join(d, "config_excluded.json")) or {}
        out["config_excluded"] = (cx.get(os.path.basename(cache)) or [{}])[-1].get("excluded")
        return out
    finally:
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def check(tree, p, c, d):
    """NameRTS's set-up as it ran (one process, the general rule off): must stop at collection, as stored."""
    keep = {k: os.environ.get(k) for k in ("NAMERTS_WORKERS", "HARNESS_CFG_EXCLUDE")}
    os.environ.update({"NAMERTS_WORKERS": "1", "HARNESS_CFG_EXCLUDE": "0"})
    cache = os.path.join(d, "nr-cache-asis-check")
    err = None
    try:
        b1.to_parent(tree, p)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, PL.PY)
        shutil.rmtree(cache, ignore_errors=True)
        t = time.time()
        try:
            PL.nrinit(tree, cache)
        except Exception as e:  # noqa: BLE001
            err = repr(e)[:300]
        dnr = b1.tool_run_interrupted(tree, t)
    finally:
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    # (2026-12-06, user) only a stop at collection reproduces the stored row; a run killed for memory does not
    return {"pair": c[:12], "did_not_run": dnr, "error": err, "reproduced": bool(dnr and "interrupted at collection" in dnr),
            "init_s": round(time.time() - t, 1)}


def _pool(res):
    if os.environ.get("NRRERUN_POOL"):
        return int(os.environ["NRRERUN_POOL"]), "NRRERUN_POOL"
    cal = res.get("calibration")
    if not cal:
        return 2, "calibration pair: n = 2, each process's memory sampled"
    per, base = max(1, cal["worker_mb"]), cal["base_mb"]
    fit = int((BUDGET - base) // (2 * per))
    if fit >= DEFAULT_N:
        return DEFAULT_N, f"NameRTS's own value for projects it never configured (60); it fits {BUDGET} MB"
    return max(2, fit), (f"NameRTS's own value (60) does not fit {BUDGET} MB with a 2x margin per worker "
                         f"(about {per} MB per worker, {base} MB besides): the largest that does")


def run(project, tag):
    b1.use(project)
    out_path = os.path.join(b1.OUT, project, f"tools_rerun_{tag}.json")
    res = PL.jload(out_path) or {}
    res.update({"project": project, "python": PL.PY, "pairs": res.get("pairs", {})})
    todo = [(rf, r) for rf, r in _rows(project)
            if any(((r.get(sc) or {}).get("tools") or {}).get(t, {}).get("did_not_run") for sc in ("S", "F") for t in TOOLS)]
    res["todo"] = [r["id"][:12] for _, r in todo]

    def save():
        json.dump(res, open(out_path + ".tmp", "w"), indent=1, default=str)
        os.replace(out_path + ".tmp", out_path)
    for k, (rf, row) in enumerate(todo):
        c, p = row["id"], row["parent"]
        rec = res["pairs"].get(c) or {"rows_file": os.path.relpath(rf, b1.OUT), "rank": row.get("rank")}
        d = os.path.join(PL.WORK, "b1", c[:12])
        for tool in TOOLS:
            if tool in rec and "error" not in rec[tool]:
                continue
            try:
              with slot():
                tree = PL.make_tree(f"rerun-{SHORT[tool]}-w0", p)
                b1.use_targets(tree)
                if tool == "namerts" and not res.get("check"):
                    res["check"] = check(tree, p, c, d)
                    save()
                    if not res["check"]["reproduced"]:
                        raise RuntimeError("check failed: NameRTS as it ran (one process, rule off) did not stop at "
                                           "collection, unlike the stored row")
                setting, why = ({}, "one process, as NameRTS's artifact runs EkstaP (use_isolation=False)")
                if tool == "namerts":
                    n, why = _pool(res)
                    setting = {"NAMERTS_WORKERS": str(n)}
                    sm = Sampler()
                    sm.start()
                cache = os.path.join(d, f"{SHORT[tool]}-cache-{tag}")
                o = one(tool, tree, p, c, d, row, cache, setting)
                if tool == "namerts":
                    sm.stop = True
                    sm.join(3)
                    o["memory_mb"] = {"largest_worker": sm.worker, "besides": sm.base}
                    if not res.get("calibration") and not os.environ.get("NRRERUN_POOL"):
                        res["calibration"] = {"pair": c[:12], "n": n, "worker_mb": sm.worker, "base_mb": sm.base}
                    o["mode"] = ({"mode": "one process", "pool": 1, "command": "xargs -a tests_to_run.txt pytest",
                                  "why": why} if n == 1 else
                                 {"mode": "isolation", "pool": n,
                                  "command": f"xargs -a tests_to_run.txt pytest -n {n} --dist=isolation", "why": why})
                else:
                    o["mode"] = {"mode": "one process", "command": "xargs -a tests_to_run.txt pytest", "why": why}
                if os.environ.get("RERUN_TIMING_NOTE"):
                    o["timing_note"] = os.environ["RERUN_TIMING_NOTE"]
                rec[tool] = o
            except Exception:  # noqa: BLE001
                rec[tool] = {"error": traceback.format_exc()[-1500:]}
            res["pairs"][c] = rec
            save()
            o = rec[tool]
            print(time.strftime("%H:%M:%S"), project, k, c[:12], tool, (o.get("error") or "")[-200:] or
                  {"init_s": o["init_s"], "did_not_run": o.get("did_not_run"), "excluded": o.get("config_excluded"),
                   **{sc: o[sc]["entry"]["selected"] for sc in ("S", "F") if sc in o}}, flush=True)


def apply(project, tag):
    b1.use(project)
    if project == "sqlalchemy" and not os.path.isfile(os.path.join(PL.BASE_WORK, "overnight", "sqla.done")):
        sys.exit("refused: B1 sqlalchemy is still running (overnight/sqla.done is not a file)")
    res = json.load(open(os.path.join(b1.OUT, project, f"tools_rerun_{tag}.json")))
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    why = ("NameRTS and EkstaP re-run (user, 2026-12-06) after the general rule (cfg_excluded.py: test files the "
           "project's own configuration excludes on this Python are not passed to any tool by name); their stored run "
           "had stopped at collection. Set-up and selection redone, scored against the stored outcomes "
           f"(results/b1/{project}/tools_rerun_{tag}.json; results/TOOL_ADJUSTMENTS.md)")
    by_file = {}
    for c, rec in res["pairs"].items():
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
            done = {}
            for tool in TOOLS:
                o = rec.get(tool) or {}
                if "error" in o or not o:
                    print("not applied", r["id"][:12], tool, (o.get("error") or "missing")[-200:])
                    continue
                for sc in ("S", "F"):
                    if sc not in o:
                        continue
                    prev = r[sc]["tools"].get(tool) or {}
                    e = dict(o[sc]["entry"])
                    e["mode"] = o["mode"]
                    if o.get("timing_note"):
                        e["timing_note"] = o["timing_note"]
                    e["as_is"] = {k: prev.get(k) for k in ("selected", "files", "time_share", "test_s", "missed",
                                                           "missed_visible", "did_not_run") if k in prev}
                    new[sc]["tools"][tool] = e
                    vr = (o[sc].get("visible_rule") or {}).get("file_level", {}).get(tool)
                    if vr is not None:
                        new[sc].setdefault("visible_rule", {}).setdefault("file_level", {})[tool] = vr
                done[tool] = {"init_s": o["init_s"], "config_excluded": o.get("config_excluded"), "mode": o["mode"],
                              **({"timing_note": o["timing_note"]} if o.get("timing_note") else {})}
            if not done:
                lines.append(line if line.endswith("\n") else line + "\n")
                continue
            new["tools_rerun"] = {"at": at, "why": why, **done, "as_is_init_s": {
                "namerts": r.get("namerts_init_s"), "ekstap": r.get("ekstap_init_s")},
                "old_row": "superseded.jsonl (beside this rows file)"}
            lines.append(json.dumps(new) + "\n")
            old.append(r)
        open(rf + ".tmp", "w").writelines(lines)
        os.replace(rf + ".tmp", rf)
        with open(os.path.join(os.path.dirname(rf), "superseded.jsonl"), "a") as fh:
            for r in old:
                fh.write(json.dumps({"superseded": f"superseded {at}: {why}", **r}) + "\n")
        print(rf, "rows re-scored", len(old))


if __name__ == "__main__":
    a = sys.argv[1:]
    {"run": lambda: run(a[1], a[2]), "apply": lambda: apply(a[1], a[2])}[a[0]]()
