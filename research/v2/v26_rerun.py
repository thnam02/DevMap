"""v26_rerun.py (user, 2026-12-16): Track E of the v2.6 fix round (results/V26_ROUND.md). Right after the tag
proviso-v2.6.0, ValueRTS's selection and its scoring are redone on every benchmark from the stored recordings (the
stored maps, base outcomes and confirmed failures): no test is run, no recording is redone, no environment is touched.

Per item (a B1 or held-out pair's scenarios S and F, a B1b instance's scenario R, a B3 case's scenario A), in one tree
and with the map loaded once, three selections are made with the tagged checkout's src:
  check         every switch off: must give the stored v2.5.1 entry (raw selection, selected, files, time, missed
                tests, visible misses, SafeR counts). Recorded in the row (rerun.check), never written as a row.
  v2.6.0        the default set as released
  v2.6.0+order  the default set with F2's order-in-file mode (optional, off by default: user 2026-12-16)
The switches each configuration uses come from results/v26/release.json (written at the tag, Track D; `release`).

Rows: each v2.5.1 row is copied and only ValueRTS's entry is replaced. The row keeps every other tool's entry, the
outcomes, the confirmed failures and the universe definition of the v2.5.1 row; ablation and old-version entries
(tools "proviso-*") are dropped (they belong to v2.5.1's code). `format` ends in /2.6.0, `proviso` names the tag,
`rerun` says what was redone and holds the check. One file per configuration, beside the v2.5.1 rows:
  B1        results/b1/<project>/rerun-v2.6.0[-orderinfile]/rows.jsonl
  held-out  results/heldout/b1/<project>/rerun-v2.6.0[-orderinfile]/rows.jsonl
  B1b       results/b1b/rerun-v2.6.0[-orderinfile]/rows.jsonl
  B3        results/b3/rerun-v2.6.0[-orderinfile]/rows.jsonl
The folders are not named valuerts-*: scripts glob valuerts-*/rows.jsonl as ValueRTS-only redo rows (a new map
recorded), which these are not. The raw selections (before the cut to the universe) go to a side file per scenario,
<PROVISO_WORK>/v26rerun/<bench>/<project>/<id>/<sc>_selections.json, referenced as <sc>.selections_rerun.

Which v2.5.1 rows (status ok, with a ValueRTS entry):
  B1        abl251.v251_rows: the ValueRTS-only redo rows on v2.5.1, or the project's own rows where it ran in full on
            v2.5.1 (sphinx, xarray, dask, sqlalchemy); the map abl251.map_of names
  held-out  results/heldout/b1/<project>/rows.w*.jsonl (all ran on v2.5.1); the pair's own map; heldout_b1.register()
            gives the project's set-up (its generated files: urllib3's _version.py) and every project but networkx
            selects inside the same network namespace its rows ran in
  B1b       results/b1b/valuerts-v2.5.1/rows.jsonl, plus results/b1b/rows.w*.jsonl rows of format */2.5.1 (sympy,
            run in full on v2.5.1); the map beside the stored R selection; the tree as the ValueRTS-only redo built it
            (the map's fixed commit, pytest's install-written _version.py, the fix's source part reversed)
  B3        results/b3/rows.w*.jsonl, reproduced; the tree is the base commit with the agent patch as B3 applied it
Every row is redone whatever its inclusion; reports count rows as the v2.5.1 reports do (inclusion kept in the row).

Scoring, as the rows were scored (b1.score, visible.annotate_sc; B3: b3.session_visible and b3.summary): the
selection cut to the row's universe (b1.universe_at with its universe_def), plus universe tests the map lacks, plus
the tests of edited test files; reference sets (SafeR) from b1.affected with every switch off. In a redo row the map's
test ids that hold the v2.5.1 redo's own tree paths are renamed as that redo renamed them (retree), and nothing else.
The import-time snapshot runs in the interpreter the rows ran with (B1: b1run.sh's, v26_eval.b1_python; held-out: the
project's b1-venv; B1b and B3: the instance's environment, set by configure). Timing fields (selection_s,
selection_cold_s) come from this run on the side slice and are marked timing_unusable; Track F times v2.6.0.

  v26_rerun.py release --commit C --env check=VALUE --env v2.6.0=VALUE --env v2.6.0+order=VALUE --set F1,F3,...
                                       results/v26/release.json (VALUE: the PROVISO_FIX string, or "unset")
  v26_rerun.py preflight               the tag, its commit, this checkout's HEAD and a clean src/ (exit 1 if not)
  v26_rerun.py b1 PROJECT | heldout PROJECT | b1b [REPO] | b3 [REPO]
  v26_rerun.py status                  rows written per benchmark against rows to do
Test mode (before the tag): V26E_TEST_OUT=<dir> writes every row and side file under <dir> instead, with a test release
(V26E_TEST_RELEASE, a release.json) and no tag check; rows carry "test": true. Run from the tagged worktree."""
from __future__ import annotations

import contextlib
import copy
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v26_eval as V  # noqa: E402  (helpers only: rows_of, jl, Caches, gate; Track C's code is not changed)

RES = V.RES
TAG = "proviso-v2.6.0"
VERSION = "2.6.0"
TOP = os.path.dirname(os.path.dirname(HERE))
CONFS = [("v2.6.0", "rerun-v2.6.0"), ("v2.6.0+order", "rerun-v2.6.0-orderinfile")]
NAMES = ["check"] + [c for c, _ in CONFS]
NOT_IN_HISTORY = "which is not in the current history"   # impact.map_base's reason when the map's commit is not an ancestor
REPRO = ("selected", "files", "time_share", "test_s", "skipped_exec", "skipped_func")
TEST_OUT = os.environ.get("V26E_TEST_OUT")
TIMING_NOTE = os.environ.get("V26E_TIMING_NOTE") or ("selection times measured on the side slice (nice 19, idle) "
                                                     "beside other jobs: not for timing (Track F times v2.6.0)")
TREE = "v26e"


def release_path():
    if TEST_OUT:
        return os.environ.get("V26E_TEST_RELEASE") or os.path.join(TEST_OUT, "release.json")
    return os.path.join(V.OUTR, "release.json")


def git(*a, cwd=TOP):
    return subprocess.run(["git", "-C", cwd, *a], capture_output=True, text=True).stdout.strip()


def load_release():
    rel = V.jl(release_path())
    if not rel or any(n not in (rel.get("env") or {}) for n in NAMES):
        sys.exit(f"v26_rerun: no usable release record at {release_path()} (`v26_rerun.py release` at the tag)")
    return rel


def write_release(a):
    """Track D writes the record of the tag: its commit, the default set and the switches of each configuration."""
    env, commit, fixset = {}, None, None
    it = iter(a)
    for x in it:
        if x == "--env":
            k, _, v = next(it).partition("=")
            env[k] = {"PROVISO_FIX": None if v == "unset" else v}
        elif x == "--commit":
            commit = next(it)
        elif x == "--set":
            fixset = next(it).split(",")
    if sorted(env) != sorted(NAMES) or not commit or fixset is None:
        sys.exit("v26_rerun release: --commit, --set and --env for each of " + ", ".join(NAMES))
    full = git("rev-parse", f"{commit}^{{commit}}")
    tagc = git("rev-parse", f"{TAG}^{{commit}}")
    if not TEST_OUT and full != tagc:
        sys.exit(f"v26_rerun release: {commit} is not the commit of {TAG} ({tagc or 'no such tag'})")
    rel = {"tag": TAG, "version": VERSION, "commit": full, "default_set": fixset, "env": env,
           "written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **({"test": True} if TEST_OUT else {})}
    p = release_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p + ".new", "w").write(json.dumps(rel, indent=1) + "\n")
    os.replace(p + ".new", p)
    print("written", p)


def preflight(rel=None):
    """The tagged commit is this checkout's HEAD, src/ is clean, and dc_engine is imported from this checkout."""
    rel = rel or load_release()
    from dc_engine import impact as I
    head = git("rev-parse", "HEAD")
    dirty = git("status", "--porcelain", "--", "src")
    tagc = git("rev-parse", f"{TAG}^{{commit}}")
    src_ok = os.path.realpath(I.__file__).startswith(os.path.realpath(os.path.join(TOP, "src")) + os.sep)
    bad = []
    if not TEST_OUT and tagc != rel["commit"]:
        bad.append(f"{TAG} is {tagc or 'missing'}, the release record says {rel['commit']}")
    if head != rel["commit"]:
        bad.append(f"this checkout's HEAD is {head[:12]}, not the release commit {rel['commit'][:12]}")
    if dirty:
        bad.append("src/ has uncommitted changes")
    if not src_ok:
        bad.append(f"dc_engine is imported from {I.__file__}, not this checkout's src/")
    if bad:
        sys.exit("v26_rerun preflight: " + "; ".join(bad))
    return {"commit": head[:12], "src_dirty": False, "tag": TAG}


@contextlib.contextmanager
def env_of(e):
    old = os.environ.get("PROVISO_FIX")
    v = (e or {}).get("PROVISO_FIX")
    if v is None:
        os.environ.pop("PROVISO_FIX", None)
    else:
        os.environ["PROVISO_FIX"] = v
    try:
        yield
    finally:
        if old is None:
            os.environ.pop("PROVISO_FIX", None)
        else:
            os.environ["PROVISO_FIX"] = old


def out_root():
    return TEST_OUT or RES


def side_dir(bench, proj, rid):
    import pipeline as PL
    base = os.path.join(TEST_OUT, "work") if TEST_OUT else os.path.join(PL.BASE_WORK, "v26rerun")
    return os.path.join(base, bench, proj or "-", re.sub(r"[^A-Za-z0-9_.-]+", "_", rid))


def rows_dir(bench, proj, conf_dir):
    sub = {"b1": ["b1", proj], "heldout": ["heldout", "b1", proj], "b1b": ["b1b"], "b3": ["b3"]}[bench]
    return os.path.join(out_root(), *sub, conf_dir)


def done_ids(bench, proj):
    sets = []
    for _, d in CONFS:
        sets.append({r["id"] for r in V.rows_of([os.path.join(rows_dir(bench, proj, d), "rows.jsonl")])})
    return set.intersection(*sets) if sets else set()


def append_row(bench, proj, conf_dir, row):
    d = rows_dir(bench, proj, conf_dir)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "rows.jsonl"), "a") as fh:
        fh.write(json.dumps(row) + "\n")


# ------------------------------------------------------------------------------------------------ one scenario

def retree(cov, U, redo):
    """(map, renamed tree paths). A row of the ValueRTS-only redo on v2.5.1 was scored with the map's test ids that
    hold the redo's own trees' paths (vo-v2.5.1, -nr, -ek, -tdad: pylint's and flask's parametrized ids) renamed to
    the plain run's worker tree (valuerts_only._retree); the same renaming is done here, and nothing else, so both
    versions are scored on the same footing (a map the v2.5 redo recorded keeps its ids, as in v2.5.1's rows). Rows
    run in full on v2.5.1 were scored with the map's ids as they are."""
    if not redo:
        return cov, []
    import pipeline as PL
    import valuerts_only as VO
    from dc_engine import impact as I
    trees = [os.path.join(PL.WORK, "trees", f"vo{s}-v2.5.1") for s in ("", "-nr", "-ek", "-tdad")]
    rt0 = VO._retree(set(U), trees)
    if rt0 is None:
        return cov, []
    # (user, 2026-12-18) the wider rename, as the counted rows were re-scored: any stored redo tree (trees/vo*, e.g. a
    # map the v2.5 redo recorded in trees/vo-v2.5 and the v2.5.1 redo reused) also goes to the plain run's tree
    up = {m.group(0) for n in U for m in VO.WTREE_RE.finditer(n)}.pop()
    vo_rx = re.compile(re.escape(os.path.abspath(PL.BASE_WORK)) + r"/[^/\s\[\]]+/trees/vo[^/\s\[\]]*")

    def rt(n):
        n = rt0(n)
        return vo_rx.sub(up, n) if "/trees/vo" in n else n
    hit = sorted({m.group(0) for n in I.tests_of(cov) if "/trees/vo" in n for m in vo_rx.finditer(n)})
    return (VO._retree_map(cov, rt), hit) if hit else (cov, [])


class Ctx:
    """What a scenario is scored against, all from the v2.5.1 row and its stored files. redo: the row is a ValueRTS-only
    redo row (valuerts-v2.5.1/rows.jsonl)."""

    def __init__(self, base, udef, truth, edited, stored_entry, stored_sel, session=False, redo=False):
        self.base, self.udef, self.truth, self.edited = base, udef, list(truth or []), list(edited or [])
        self.plain = {n: tt for n, (ok_, tt) in base.items()}
        self.stored, self.stored_sel, self.session, self.redo = stored_entry or {}, stored_sel, session, redo


def stored_raw(sel_rel):
    import pipeline as PL
    x = V.jl(os.path.join(PL.BASE_WORK, sel_rel or "-"))
    return "missing" if x is None else x.get("proviso", "missing")


def redo(tree, cov, ctx, caches, rel):
    """{name: {raw, entry, why, secs}} for check, v2.6.0 and v2.6.0+order, and the check against the stored entry."""
    import b1
    import pipeline as PL
    import visible
    from dc_engine import impact as I
    U, missing = b1.universe_at(cov, ctx.base, PL.failing(ctx.base), ctx.udef)
    cov, renamed = retree(cov, U, ctx.redo)
    if renamed:
        missing = sorted(set(U) - set(I.tests_of(cov)))
    caches.use("check")
    with env_of(rel["env"]["check"]):
        ref, _ = b1.affected(tree, cov, U)
    out = {}
    for name in NAMES:
        caches.use(name)
        with env_of(rel["env"][name]):
            t = time.time()
            sel, why = I.selection(tree, cov, PL.PY)
            cold = round(time.time() - t, 2)
            t = time.time()
            sel2, _ = I.selection(tree, cov, PL.PY)
            warm = round(time.time() - t, 2)
        raw = None if sel is None else sorted(sel)
        S = set(U) if sel is None else set(PL.within(sel, U)) | set(missing)
        extra = {"full": sel is None, "reason": why.get("reason"), "selection_cold_s": cold, "selection_s": warm,
                 "changed_functions": len(why.get("changed_functions", [])),
                 "import_state_changed": len(why.get("import_state_changed", []))}
        e = b1.score({"proviso": S}, {"proviso": extra}, set(U), ctx.plain, ctx.truth, ref, ctx.edited)["proviso"]
        vs = {"tools": {"proviso": e}}
        visible.annotate_sc(vs, lambda t_, raw=raw: {"proviso": raw})
        if ctx.session:   # b3.session_visible: a session-level collection failure shows when anything is selected
            e["missed_visible"] = [] if e.get("selected") else list(e.get("missed") or [])
        keys = why.get("import_state_changed") or []
        if NOT_IN_HISTORY in str(why.get("reason") or ""):
            # (user, 2026-12-18) the map's commit is not in the tree's history: refused, not a full-suite selection
            e = {"not_valid": f"refused: {why.get('reason')}"}
        out[name] = {"raw": raw, "entry": e, "secs": round(cold + warm, 2),
                     "warm_equal": (None if sel2 is None else sorted(sel2)) == raw,
                     "why": {**{k: why[k] for k in ("order_in_file", "dunders_untracked") if k in why},
                             "dunder_keys": [k for k in keys if re.search(r":__\w+__$", k)][:50]},
                     "visible_rule": vs.get("visible_rule")}
    caches.done()
    st, c = ctx.stored, out["check"]["entry"]
    diff = {k: [c.get(k), st.get(k)] for k in REPRO if k in st and c.get(k) != st.get(k)}
    for k in ("missed", "missed_visible"):
        if k in st and sorted(c.get(k) or []) != sorted(st.get(k) or []):
            diff[k] = [len(c.get(k) or []), len(st.get(k) or [])]
    sr = ctx.stored_sel
    raw_equal = None if sr == "missing" else (out["check"]["raw"] == (None if sr is None else sorted(sr)))
    check = {"equal": not diff and raw_equal is not False, "raw_equal": raw_equal, "differs": diff,
             "universe": len(U), "map_missing": len(missing), "renamed_tree_paths": renamed}
    return out, check


def new_rows(row, scens, res, checks, rel, src, meta, bench, proj, b3_universe=None):
    """{conf: row} for each configuration: the v2.5.1 row with ValueRTS's entry replaced."""
    import pipeline as PL
    sd = side_dir(bench, proj, row["id"])
    os.makedirs(sd, exist_ok=True)
    sel_refs = {}
    for sc in scens:
        p = os.path.join(sd, f"{sc}_selections.json")
        json.dump({n: res[sc][n]["raw"] for n in NAMES}, open(p + ".new", "w"))
        os.replace(p + ".new", p)
        sel_refs[sc] = {"file": os.path.relpath(p, PL.BASE_WORK) if not TEST_OUT else p,
                        "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest()[:16], "configurations": NAMES}
    out = {}
    for conf, _ in CONFS:
        new = copy.deepcopy(row)
        dropped = set()
        for sc in scens:
            tools = {}
            for t, v in new[sc]["tools"].items():
                if t.startswith("proviso-"):
                    dropped.add(t)
                    continue
                tools[t] = v
            tools["proviso"] = res[sc][conf]["entry"]
            new[sc]["tools"] = tools
            new[sc]["selections_rerun"] = sel_refs[sc]
            new[sc]["rerun_why"] = res[sc][conf]["why"]
            # (user, 2026-12-18) the every-switch-off entry on the same map, beside the stored v2.5.1 one
            new[sc]["rerun_off_entry"] = res[sc]["check"]["entry"]
            new[sc]["visible_rule_rerun"] = res[sc][conf]["visible_rule"]
            if isinstance(new[sc].get("rescore_status"), dict):
                new[sc]["rescore_status"] = {k: v for k, v in new[sc]["rescore_status"].items() if not k.startswith("proviso-")}
                new[sc]["rescore_status"]["proviso"] = f"redone on the stored map with {TAG} ({conf})"
        if bench == "b3":
            import b3 as B3
            A = new["A"]
            s = B3.summary({"failing": A.get("failing"), "visible_rule": A.get("visible_rule"),
                            "tools": {"proviso": A["tools"]["proviso"]}}, new.get("universe_s"), b3_universe)
            new.setdefault("b3", {})["proviso"] = s.get("proviso")
        new["format"] = str(row.get("format", "23/")).split("/")[0] + "/" + VERSION
        new["proviso"] = {"version": VERSION, "commit": src["commit"], "tag": TAG, "src_dirty": False,
                          "configuration": conf, "fix_env": rel["env"][conf], "default_set": rel["default_set"]}
        new["rerun"] = {**meta, "configuration": conf, "dropped_tools": sorted(dropped),
                        "check": {sc: checks[sc] for sc in scens},
                        "secs": round(sum(res[sc][n]["secs"] for sc in scens for n in NAMES), 1)}
        new["timing_unusable"] = TIMING_NOTE
        if bench == "b3" and row["id"] in V.b3_map_commits():
            new["map_rerecorded"] = ("the instance map was recorded again on 12-14/15: the stored v2.5.1 row was "
                                     "selected with a map that no longer exists; compare v2.6.0 with rerun_off_entry "
                                     "(every switch off, same map), not with the stored entry (user, 2026-12-18)")
        bad = sorted({res[sc][n]["entry"]["not_valid"] for sc in scens for n in NAMES
                      if "not_valid" in res[sc][n]["entry"]})
        if bad:   # (user, 2026-12-18) a row with a refused selection is marked not valid and counted nowhere
            new["status"] = "not valid"
            new["not_valid"] = bad
        if TEST_OUT:
            new["test"] = True
        out[conf] = new
    return out


def meta_of(row_file, row, map_path, map_kind=None):
    import pipeline as PL
    return {"track": "E", "script": "research/v2/v26_rerun.py", "python": PL.PY,
            "of_row": {"file": os.path.relpath(row_file, RES), "format": row.get("format"), "proviso": row.get("proviso")},
            "map": os.path.relpath(map_path, PL.BASE_WORK), **({"map_kind": map_kind} if map_kind else {}),
            "redone": "ValueRTS's selection on the stored map with the tagged src, scored on the v2.5.1 row's universe "
                      "and confirmed failures (check, v2.6.0, v2.6.0+order); no test run, no recording",
            "kept": "every other tool's entry, the outcomes, confirmed failures, universe and timing of the v2.5.1 row",
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def load_map(path, rel):
    """The map, read as the released default reads it (F6's loader when the set has it; its content equals json.load's)."""
    from dc_engine import impact as I
    import pipeline as PL
    with env_of(rel["env"]["v2.6.0"]):
        return I.load_map(path) if hasattr(I, "load_map") else PL.jload(path)


def _log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def _summary(res, checks, scens):
    return {sc: {"sel": {n: (None if res[sc][n]["raw"] is None else len(res[sc][n]["raw"])) for n in NAMES},
                 "check": "equal" if checks[sc]["equal"] else checks[sc]["differs"] or "raw differs"} for sc in scens}


# ------------------------------------------------------------------------------------------------ B1 and held-out

def heldout_rows(name):
    d = os.path.join(RES, "heldout", "b1", name)
    out = {}
    for p in sorted(glob.glob(os.path.join(d, "rows.w*.jsonl"))):
        for r in V.rows_of([p]):
            if r.get("status") == "ok" and str(r.get("format", "")).endswith("/2.5.1"):
                out[r["id"]] = (p, r)
    return out


def _heldout_netns(name):
    """Every held-out project but networkx selects inside the network namespace its rows ran in."""
    import heldout_b1 as H
    if name in H.ONLINE or os.environ.get("HELDOUT_NETNS") in ("1", "2"):
        return
    ns = H.netns(name)
    if ns is H.NETNS2:
        H.netns_hosts()
    os.environ["HELDOUT_NETNS"] = "2" if ns is H.NETNS2 else "1"
    _log(f"heldout {name}: selecting inside the network namespace (NETNS{os.environ['HELDOUT_NETNS']})")
    os.execvp(ns[0], ns + [sys.executable, os.path.abspath(__file__)] + sys.argv[1:])


def rerun_b1(name, bench="b1", ids=None):
    import abl251 as A
    import b1
    import pipeline as PL
    from dc_engine import impact as I
    rel = load_release()
    src = preflight(rel) if not TEST_OUT else {"commit": git("rev-parse", "--short=12", "HEAD"), "tag": TAG}
    if bench == "heldout":
        _heldout_netns(name)
        import heldout_b1 as H
        b1m = H.register()
        b1m.use(name)
        PL.PY = os.path.join(H.HW, name, "b1-venv", "bin", "python")   # the interpreter its rows ran with
        rows = heldout_rows(name)
    else:
        b1.use(name)
        PL.PY = V.b1_python(name)   # the project's interpreter (b1run.sh): the snapshot imports the project in it
        path = (os.path.join(RES, "b1", name, "valuerts-v2.5.1", "rows.jsonl") if name not in A.NATIVE else None)
        rows = {i: (path or _native_file(name, i), r) for i, r in A.v251_rows(name).items()}
    done = done_ids(bench, name)
    todo = sorted((v for k, v in rows.items() if k not in done and (not ids or k[:12] in ids)),
                  key=lambda x: x[1].get("rank", 0))
    _log(bench, name, len(rows), "rows,", len(done & set(rows)), "done,", len(todo), "to do")
    tree = None
    for k, (rf, r) in enumerate(todo):
        scens = A._scs(r)
        if not scens:
            continue
        V.gate(f"v26rerun {bench} {name} {r['id'][:10]}")
        p, c = r["parent"], r["id"]
        if bench == "heldout":
            mp, kind = os.path.join(PL.WORK, "b1", c[:12], "covmap.json"), "the pair's own map (run on v2.5.1)"
        else:
            mp, kind = A.map_of(PL.WORK, name, r)
        base = PL.jload(os.path.join(PL.WORK, "b1", c[:12], "base_outcomes.json")) or {}
        tree = PL.make_tree(TREE, p)
        b1.use_targets(tree)
        caches = V.Caches(tree)
        cov = load_map(mp, rel)
        res, checks = {}, {}
        try:
            for sc in scens:
                b1.to_parent(tree, p)
                if sc == "S":
                    b1.apply_source(tree, p, c)
                    edited = []
                else:
                    b1.apply_full(tree, p, c)
                    edited = [g for _, g in b1._changed(tree, p, c) if I._is_test_path(g) and g.endswith(".py")]
                ctx = Ctx(base, r.get("universe_def") or b1.universe_def(name), r[sc].get("failing"), edited,
                          r[sc]["tools"]["proviso"], stored_raw((r[sc].get("selections") or {}).get("file")),
                          redo="valuerts-v2.5.1" in rf)
                res[sc], checks[sc] = redo(tree, cov, ctx, caches, rel)
        except Exception as e:  # noqa: BLE001
            _log(bench, name, c[:10], "error", repr(e)[:300])
            b1.to_parent(tree, p)
            continue
        b1.to_parent(tree, p)
        del cov
        rows_new = new_rows(r, scens, res, checks, rel, src, meta_of(rf, r, mp, kind), bench, name)
        for conf, d in CONFS:
            append_row(bench, name, d, rows_new[conf])
        _log(bench, name, f"[{k + 1}/{len(todo)}] {c[:10]}", _summary(res, checks, scens))
    if tree:
        PL.reset(tree)


def _native_file(name, rid):
    for p in sorted(glob.glob(os.path.join(RES, "b1", name, "rows.w*.jsonl"))):
        if any(r["id"] == rid for r in V.rows_of([p])):
            return p
    return os.path.join(RES, "b1", name, "rows.w?.jsonl")


# ------------------------------------------------------------------------------------------------ B1b

def b1b_rows():
    """{id: (file, row)}: the ValueRTS-only redo rows on v2.5.1, and rows run in full on v2.5.1 (sympy)."""
    out = {}
    redo = os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")
    for r in V.rows_of([redo]):
        if r.get("status") == "ok" and "tools" in (r.get("R") or {}):
            out[r["id"]] = (redo, r)
    for p in sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))):
        for r in V.rows_of([p]):
            if (r.get("status") == "ok" and str(r.get("format", "")).endswith("/2.5.1") and "tools" in (r.get("R") or {})
                    and r["id"] not in out):
                out[r["id"]] = (p, r)
    return out


def rerun_b1b(repo=None, ids=None):
    import b1
    import b1b as B
    import pipeline as PL
    import rescore_v232 as RS
    import swe_probe as P
    import valuerts_only as VO
    rel = load_release()
    src = preflight(rel) if not TEST_OUT else {"commit": git("rev-parse", "--short=12", "HEAD"), "tag": TAG}
    meta, envs = P.load_instances(), B.envs_ok()
    rows = b1b_rows()
    done = done_ids("b1b", None)
    todo = sorted((v for k, v in rows.items() if k not in done and (repo is None or v[1]["repo"] == repo)
                   and (not ids or k in ids)), key=lambda x: (x[1]["repo"], x[1]["id"]))
    _log("b1b", repo or "all", len(todo), "to do")
    for k, (rf, r) in enumerate(todo):
        V.gate(f"v26rerun b1b {r['id']}")
        x = meta[r["id"]]
        B.configure(r["repo"], envs[(r["repo"], r["version"])])
        sel_rel = (r["R"].get("selections") or {}).get("file") or "-"
        mp = os.path.join(os.path.dirname(os.path.join(PL.BASE_WORK, sel_rel)), "covmap.json")
        tree = os.path.join(PL.WORK, "trees", TREE)
        fc = None
        try:
            cov = load_map(mp, rel)
            want = (cov.get("__base__") or {}).get("commit", "")
            fc = RS._fetch_commit(tree, P.repo_clone(r["repo"]), want)
            if not fc:
                raise RuntimeError(f"the map's fixed commit {want[:10]} is in no B1b worker tree")
            VO._b1b_targets(tree)
            VO._b1b_install_files(tree, r["repo"], fc)
            B.keep_generated(tree)
            B.reverse(tree, fc, B.source_part(x["patch"]))
            base = PL.jload(os.path.join(os.path.dirname(mp), "base_outcomes.json")) or \
                PL.jload(os.path.join(PL.WORK, "b1b", r["id"], "base_outcomes.json")) or {}
            ctx = Ctx(base, r.get("universe_def") or "plain", r["R"].get("failing"), [], r["R"]["tools"]["proviso"],
                      stored_raw(sel_rel), redo="valuerts-v2.5.1" in rf)
            res, checks = {}, {}
            res["R"], checks["R"] = redo(tree, cov, ctx, V.Caches(tree), rel)
        except Exception as e:  # noqa: BLE001
            _log("b1b", r["id"], "error", repr(e)[:300])
            continue
        finally:
            if fc:
                with contextlib.suppress(Exception):
                    b1.to_parent(tree, fc)
        del cov
        rows_new = new_rows(r, ["R"], res, checks, rel, src, meta_of(rf, r, mp), "b1b", None)
        for conf, d in CONFS:
            append_row("b1b", None, d, rows_new[conf])
        _log("b1b", f"[{k + 1}/{len(todo)}] {r['id']}", _summary(res, checks, ["R"]))


# ------------------------------------------------------------------------------------------------ B3

def b3_rows():
    out = {}
    for p in sorted(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl"))):
        for r in V.rows_of([p]):
            if r.get("status") == "ok" and "tools" in (r.get("A") or {}) and r.get("reproduced"):
                out[r["id"]] = (p, r)
    return out


def rerun_b3(repo=None, ids=None):
    import b1
    import b1b
    import b3 as B3
    import b3_missdiag as MD
    import pipeline as PL
    import rescore_v232 as RS
    rel = load_release()
    src = preflight(rel) if not TEST_OUT else {"commit": git("rev-parse", "--short=12", "HEAD"), "tag": TAG}
    envs = b1b.envs_ok()
    rows = b3_rows()
    done = done_ids("b3", None)
    todo = sorted((v for k, v in rows.items() if k not in done and (repo is None or v[1]["repo"] == repo)
                   and (not ids or k in ids)), key=lambda x: (x[1]["repo"], x[1]["instance"], x[1]["id"]))
    _log("b3", repo or "all", len(todo), "to do")
    for k, (rf, r) in enumerate(todo):
        V.gate(f"v26rerun b3 {r['id'][:40]}")
        x, c = MD.case_of(r["id"])
        B3.configure(r["repo"], x["version"], envs[(r["repo"], x["version"])])
        mp = os.path.join(PL.WORK, "b3", r["instance"], "covmap.json")
        tree = os.path.join(PL.WORK, "trees", TREE)
        fc = r["base_commit_tree"]
        # (user, 2026-12-18, option a) a row whose instance map was re-recorded at a commit that differs from the
        # stored base only in tool cache files: the tree at the map's own commit (results/audit/b3_mapcommit.json)
        fc = V.b3_map_commits().get(r["id"], fc)
        try:
            got = RS._fetch_commit(tree, PL.REPOS[PL.REPO]["url"], fc)
            if not got:
                raise RuntimeError(f"base commit {fc[:10]} is in no B3 worker tree")

            def base_text(p_):
                p_ = os.path.join(tree, p_)
                return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
            _, agent = MD.agent_patch(r, x, c, base_text)
            B3.apply_forward(tree, agent)
            base = PL.jload(os.path.join(PL.WORK, "b3", r["instance"], "base_outcomes.json")) or {}
            A = r["A"]
            edited = A.get("edited_test_files")
            if edited is None:
                edited = [g for g in B3._paths(agent) if b1.I._is_test_path(g) and g.endswith(".py")]
            sel_rel = (A.get("selections") or {}).get("file") or \
                os.path.relpath(os.path.join(MD.case_dir(r), "A_selections.json"), PL.BASE_WORK)
            cov = load_map(mp, rel)
            ctx = Ctx(base, r.get("universe_def") or "plain", A.get("failing"), edited, A["tools"]["proviso"],
                      stored_raw(sel_rel), session=r.get("collect_failure") == "session")
            res, checks = {}, {}
            res["A"], checks["A"] = redo(tree, cov, ctx, V.Caches(tree), rel)
            del cov
        except Exception as e:  # noqa: BLE001
            _log("b3", r["id"][:60], "error", repr(e)[:300])
            continue
        finally:
            with contextlib.suppress(Exception):
                b1.to_parent(tree, fc)
        rows_new = new_rows(r, ["A"], res, checks, rel, src, meta_of(rf, r, mp), "b3", None,
                            b3_universe=r.get("universe"))
        for conf, d in CONFS:
            append_row("b3", None, d, rows_new[conf])
        _log("b3", f"[{k + 1}/{len(todo)}] {r['id'][:60]}", _summary(res, checks, ["A"]))


# ------------------------------------------------------------------------------------------------ status

def status():
    import abl251 as A
    out = {}
    for p in A.B1_ORDER:
        out[f"b1 {p}"] = (len(done_ids("b1", p)), len(A.v251_rows(p)))
    for p in sorted(os.listdir(os.path.join(RES, "heldout", "b1"))):
        if os.path.isdir(os.path.join(RES, "heldout", "b1", p)):
            out[f"heldout {p}"] = (len(done_ids("heldout", p)), len(heldout_rows(p)))
    out["b1b"] = (len(done_ids("b1b", None)), len(b1b_rows()))
    out["b3"] = (len(done_ids("b3", None)), len(b3_rows()))
    for k, (d, n) in out.items():
        print(f"{k:24} {d:5} of {n}")


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    ids = None
    if "--ids" in a:
        i = a.index("--ids")
        ids = set(a[i + 1].split(","))
        a = a[:i] + a[i + 2:]
    if a[0] == "release":
        write_release(a[1:])
    elif a[0] == "preflight":
        print(json.dumps(preflight()))
    elif a[0] in ("b1", "heldout"):
        rerun_b1(a[1], a[0], ids)
    elif a[0] == "b1b":
        rerun_b1b(a[1] if len(a) > 1 else None, ids)
    elif a[0] == "b3":
        rerun_b3(a[1] if len(a) > 1 else None, ids)
    elif a[0] == "status":
        status()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
