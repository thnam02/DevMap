"""(user, 2026-12-17) The audit's regeneration runner: each target entry's selection is made again from the pair's saved
data and compared with the stored entry. Procedure: the ValueRTS-only redo's replay (valuerts_only.redo_b1 / redo_b1b)
in a tree of its own, with its reproduction check (the selection cut to the stored row's universe and scored against
the stored failures: selected, files, missed), which this runner keeps per tool and compares with the target entry.

Targets (results/audit/regen_sample.json, regen_v251.json, regen_prior.json):
  - the 59 + 200 sample, without the 72 entries the redo reproduced (counted as checked) and the 60 ValueRTS v2.3
    entries (dropped: "not checked, version not used in the paper"); AUDIT.md c606ab92;
  - every v2.5.1 entry (295); the 57 whose map is not on disk are recorded anew: "a fresh run and not a replay".
Environments:
  - B1 testmon entries selected before 2026-11-28: a copy of the B1 venv without httpx and httpcore (`prepare-env b1`);
  - B1b testmon entries: a copy of the instance's SWE environment (taken under its lock) with the instance installed
    (editable, no dependencies, as b3.base_tree), made per instance and removed after it;
  - testmon's own package check (pipeline.testmon_package_check, run by testmon_select) confirms each database against
    the environment before selecting; when they differ the entry is "not regenerable" with the check's result.
  - everything else: the environment the redo uses (B1 venv; B1b the SWE environment, read only).
Source: the stored row's Proviso commit. 6de5486a (proviso-v2.5.1) runs from a root with v2.5.1's src and this
checkout's harness (`prepare-root`); a36ffe0e (proviso-v2.3.2) from this checkout. Any other: not regenerable.
Kept per target: the stored entry, the regenerated one (reproduction check, and for a v2.5.1-redo ValueRTS entry the
redo's own numbers on the plain-run universe, which the stored redo entry used), full error text, the selections file.
Stop rule (user): any disagreement with a stored verdict (selected, files or missed tests differ, or the missed /
missed_visible verdict differs) stops the run (exit 3, "REGEN STOP") and nothing goes on until the user decides.

  python regen_run.py plan                       -> results/audit/regen_plan.json
  python regen_run.py prepare-env b1             -> $W/regen-envs/venv-nohttpx (a copy; the live venv only read)
  python regen_run.py prepare-root               -> $W/regen-root (v2.5.1 src + this harness)
  python regen_run.py run SRC ENV [N]            -> results/audit/regen_rows.jsonl (SRC v2.3.2|v2.5.1; ENV as-is|
                                                    b1-nohttpx|swe-copy-installed; N pairs at most)
  python regen_run.py report                     -> results/audit/REGEN.md

(user, 2026-12-18) Stages and filters, read by `run` from the environment (none changes a selection):
  REGEN_TARGET_TOOLS  comma list: only targets of these tools (e.g. proviso)
  REGEN_MAPS          "on-disk": only targets whose map is on disk (map_from set: the stored or the v2.5.1 map)
  REGEN_IDS           comma list of row-id prefixes: only these pairs (the trial)
  REGEN_RUN_TOOLS     comma list of the other tools the replay may run (testmon, namerts, ekstap, tdad); any not
                      listed is reported "not run in this stage" instead of being run (stage 1: empty, so no NameRTS)
  REGEN_TAG_SUFFIX    added to the redo's tag, so a stage that runs fewer tools has its own output folder and trees
                      (the redo skips a pair already in its folder)
  REGEN_RETRY         comma list of row-id prefixes run again although they have a row written before
                      REGEN_RETRY_BEFORE (ISO time): a harness fault such as `uv` or NameRTS's deps missing from the
                      lane's environment, or a B1 pair run with the wrong project environment (2026-12-18). The new row
                      is added beside the old one and the report takes the last. Give the retry its own
                      REGEN_TAG_SUFFIX (the redo skips a pair already in its output folder).
  next SRC ENV        prints the next pending pair as "kind project row-id" (same filters), or nothing
  REGEN_SKIP          a file of row ids (one per line) to leave out: pairs killed at the side cap, deferred to the
                      main slice (user, 2026-12-17: a kill at the cap is not a disagreement)

(user, 2026-12-18) The stored redo's tree paths: a test id that holds a tree path (pylint's test_crash[...]) names
the tree its map was recorded in. The redo renames its own trees' paths to the plain run's tree (_retree); a replay of
a stored map (map_from) recorded in the stored redo's tree (trees/vo-v2.5.1, ...) also holds that tree's path, which
the replay's own rename does not cover, so those tests fell out of the cut to the universe and came back as "tests the
map lacks" (B1b pylint-4175 R: 63 against 54). Every run now also renames <work>/<project>/trees/vo* paths to the plain
run's tree, as _retree does for the redo's own trees. Nothing else in the selection or the scoring changes.
  REGEN_RESCORE=1     `run`/`next` re-score instead: the targets with a row in regen_rows.jsonl (agrees or
                      DISAGREES, ValueRTS), each replayed with ValueRTS's selection taken from that target's
                      regenerated selections file (no selection is made again; times 0, marked), the scoring as above;
                      rows to results/audit/regen_rescore.jsonl; a disagreement is listed, the run goes on.
(user, 2026-12-18, after the re-score) The stop rule: any verdict disagreement stops, and so does a selected-count
difference, unless the path rename explains it: a ValueRTS/traditional redo entry whose stored row counted tests with
tree-path ids as missing from the map that the regenerated run finds in it, the selected difference being exactly
those tests (result "agrees after the path rename", not a stop; B1 pylint 38b63ac1d9c1 and c66868215665).
"""
from __future__ import annotations

import collections
import json
import os
import shutil
import subprocess
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.environ.get("REGEN_RESULTS") or os.path.join(HERE, "results")
AUD = os.path.join(RES, "audit")
PLAN = os.path.join(AUD, "regen_plan.json")
ROWS = os.path.join(AUD, "regen_rows.jsonl")
NOT_IN_HISTORY = "which is not in the current history"   # impact.map_base's reason (user, 2026-12-18: refused)
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
ENVS = os.path.join(W, "regen-envs")
ROOT251 = os.path.join(W, "regen-root")
B1_VENV = os.path.expanduser("~/proviso-work/venv")
SRC_OF = {"6de5486a11ba": "v2.5.1", "a36ffe0eb513": "v2.3.2"}
TESTMON_CUTOFF = "2026-11-28"
DROP_HTTP = ("httpx", "httpcore")
REPRO = ("selected", "files", "missed")
RESCORE = os.environ.get("REGEN_RESCORE") == "1"
if RESCORE:
    ROWS_FIRST, ROWS = ROWS, os.path.join(AUD, "regen_rescore.jsonl")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def jl(p):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return None


def tkey(t):
    return (t["bench"], t["project"], t["id"], t["scenario"], t["tool"])


# ------------------------------------------------------------------------------------------------------------ plan
def _stored_row(bench, project, rid):
    """The stored row an entry belongs to (last per id) and its file."""
    b1b = bench.startswith("B1b")
    base = os.path.join(RES, "b1b") if b1b else os.path.join(RES, "b1", project)
    files = ([os.path.join(base, "valuerts-v2.5.1", "rows.jsonl")] if "v2.5.1 redo" in bench
             else sorted(os.path.join(base, f) for f in os.listdir(base) if f.startswith("rows.w") and f.endswith(".jsonl")))
    got = None
    for f in files:
        for line in open(f) if os.path.exists(f) else []:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("id", "").startswith(rid):
                got = (os.path.relpath(f, RES), r)
    return got


def plan():
    samp, v251, prior = (jl(os.path.join(AUD, f)) for f in ("regen_sample.json", "regen_v251.json", "regen_prior.json"))
    pri = {tkey(t): t for t in prior["targets"]}
    envchk = {(e["bench"], e["project"], e["id"][:12], e["scenario"]): e
              for e in (jl(os.path.join(AUD, "testmon_env.json")) or {}).get("all", [])}
    out, dropped = [], collections.Counter()
    for group, ts in (("sample", samp["with_miss"] + samp["sample_without_miss"]), ("v2.5.1", v251["targets"])):
        for t in ts:
            p = pri.get(tkey(t), {}).get("prior", "") if group == "sample" else ""
            if p == "reproduced":
                dropped["reproduced by the redo: counted as checked"] += 1
                continue
            if t["tool"] in ("proviso", "proviso-v2.3.2") and p.startswith("not tried"):
                dropped["ValueRTS v2.3: not checked, version not used in the paper"] += 1
                continue
            e = {"group": group, **{k: t[k] for k in ("bench", "project", "id", "scenario", "tool")},
                 "prior": p or None, "kind": "b1b" if t["bench"].startswith("B1b") else "b1"}
            sr = _stored_row(t["bench"], t["project"], t["id"])
            if not sr:
                e.update(status="not regenerable", why="stored row not found")
                out.append(e)
                continue
            e["stored_file"], row = sr
            e["full_id"] = row["id"]
            commit = ((row.get("proviso") or {}).get("commit") or "")[:12]
            if "v2.5.1 redo" in t["bench"]:
                commit = "6de5486a11ba"   # the redo rows were written by proviso-v2.5.1 (valuerts_only meta)
            e["src"] = SRC_OF.get(commit)
            if not e["src"] and t["tool"] in ("testmon", "namerts"):
                # testmon's and NameRTS's selections do not run Proviso: the row's Proviso version does not enter them
                e["src"] = "v2.3.2"
                e["src_note"] = f"row written by Proviso {commit}; the {t['tool']} selection does not use Proviso's code"
            redo = "v2.5.1 redo" in t["bench"]
            e["map_from"] = ("v2.5.1" if t.get("map_on_disk", True) else None) if redo else "stored"
            if redo and not t.get("map_on_disk", True):
                e["note"] = "a fresh run and not a replay: the map is recorded anew"
            env = "as-is"
            if t["tool"] == "testmon":
                if e["kind"] == "b1b":
                    env = "swe-copy-installed"
                else:
                    ec = envchk.get((t["bench"], t["project"], t["id"][:12], t["scenario"])) or \
                        envchk.get(("B1", t["project"], t["id"][:12], t["scenario"]))
                    when = (ec or {}).get("selection_time") or ""
                    e["testmon_selection_time"] = when or None
                    env = "b1-nohttpx" if (not when or when < TESTMON_CUTOFF) else "as-is"
            e["env"] = env
            if not e["src"]:
                e.update(status="not regenerable", why=f"no checkout for the row's Proviso commit {commit or '(none)'}")
            else:
                e["status"] = "to run"
            out.append(e)
    jobs = collections.defaultdict(list)
    for e in out:
        if e["status"] == "to run":
            jobs[(e["src"], e["env"], e["kind"], e["project"], e["full_id"], e["map_from"])].append(e)
    res = {"written": now(), "targets": out, "dropped": dict(dropped),
           "counts": collections.Counter(f"{e['group']} {e['status']} {e.get('src')} {e.get('env')}"
                                         for e in out),
           "pairs": {f"{k[0]} {k[1]}": sum(1 for j in jobs if j[:2] == k[:2]) for k in jobs}}
    os.makedirs(AUD, exist_ok=True)
    json.dump(res, open(PLAN + ".new", "w"), indent=1)
    os.replace(PLAN + ".new", PLAN)
    print(json.dumps({k: res[k] for k in ("dropped", "counts", "pairs")}, indent=1))


# ----------------------------------------------------------------------------------------------------- environments
def prepare_env_b1():
    dst = os.path.join(ENVS, "venv-nohttpx")
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(ENVS, exist_ok=True)
    subprocess.run(["cp", "-a", B1_VENV, dst], check=True)
    py = os.path.join(dst, "bin", "python")
    r = subprocess.run(["uv", "pip", "uninstall", "--python", py, *DROP_HTTP], capture_output=True, text=True)
    print(r.stdout[-800:], r.stderr[-800:])
    left = subprocess.run([py, "-c", "import importlib.util as u;print([m for m in ('httpx','httpcore') if u.find_spec(m)])"],
                          capture_output=True, text=True).stdout.strip()
    print("copy", dst, "left:", left)
    if left != "[]":
        sys.exit("prepare-env: httpx/httpcore still importable in the copy")


def prepare_root():
    if os.path.exists(ROOT251):
        shutil.rmtree(ROOT251)
    os.makedirs(os.path.join(ROOT251, "research"))
    wt = os.path.expanduser("~/devmap-v251-6de5486")
    tag = subprocess.run(["git", "-C", wt, "describe", "--tags", "--exact-match"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", wt, "status", "--porcelain", "--", "src"], capture_output=True, text=True).stdout
    if tag != "proviso-v2.5.1" or dirty:
        sys.exit(f"prepare-root: {wt} is not a clean proviso-v2.5.1 ({tag!r}, src changes: {bool(dirty)})")
    subprocess.run(["cp", "-a", os.path.join(wt, "src"), os.path.join(ROOT251, "src")], check=True)
    subprocess.run(["rsync", "-a", "--exclude", "results", "--exclude", "__pycache__", "--exclude", "lanes",
                    HERE + "/", os.path.join(ROOT251, "research", "v2") + "/"], check=True)
    os.symlink(RES, os.path.join(ROOT251, "research", "v2", "results"))
    head = subprocess.run(["git", "-C", HERE, "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip()
    json.dump({"src": "proviso-v2.5.1 (6de5486a)", "harness_from": f"eval-pc {head}", "at": now()},
              open(os.path.join(ROOT251, "ROOT.json"), "w"))
    print("root", ROOT251, "harness eval-pc", head)


def _swe_copy(py):
    import swe_envlock
    src = os.path.dirname(os.path.dirname(py))
    dst = os.path.join(ENVS, os.path.basename(src) + ".regen")
    swe_envlock.hold(py, wait_busy=True, log=print)
    try:
        if os.path.exists(dst):
            shutil.rmtree(dst)
        os.makedirs(ENVS, exist_ok=True)
        subprocess.run(["cp", "-a", src, dst], check=True)
    finally:
        swe_envlock.release()
    return os.path.join(dst, "bin", "python")


# ------------------------------------------------------------------------------------------------------------- run
FULL_ERR, LAST_CHK = {}, [None]
LAST_RT, CUR = [None], {"dir": None, "which": None, "used": []}


def _hooks(env):
    """Wrappers around the redo (none changes a selection): the reproduction check kept per scenario, full error text
    kept, and for B1b testmon the environment copy with the instance installed."""
    import b1
    import b1b
    import pipeline as PL
    import valuerts_only as VO
    m0, s0, tm0, nr0 = VO._merge, VO._scenario, PL.testmon_select, PL.namerts

    def merge(r_sc, sc, chk, why, old_def):
        LAST_CHK[0] = chk
        return m0(r_sc, sc, chk, why, old_def)

    def scenario(*a, **k):
        out, dr = s0(*a, **k)
        out["regen_check"] = {t: ({"error": v["error"]} if "error" in v else {x: v.get(x) for x in REPRO})
                              for t, v in (LAST_CHK[0] or {}).items() if isinstance(v, dict)}
        out["regen_full_errors"] = dict(FULL_ERR)
        out["regen_testmon_package_check"] = PL.TESTMON_LAST.get("package_check")
        FULL_ERR.clear()
        return out, dr

    def tm(*a, **k):
        try:
            return tm0(*a, **k)
        except Exception:
            FULL_ERR["testmon"] = traceback.format_exc()
            raise

    def nr(*a, **k):
        try:
            return nr0(*a, **k)
        except Exception:
            FULL_ERR["namerts"] = traceback.format_exc()
            raise
    VO._merge, VO._scenario, PL.testmon_select, PL.namerts = merge, scenario, tm, nr
    b1.PL.testmon_select, b1.PL.namerts = tm, nr
    # (user, 2026-12-18) the stored redo's tree paths renamed too (see the module's docstring)
    import re
    r0 = VO._retree
    vo_rx = re.compile(re.escape(os.path.abspath(PL.BASE_WORK)) + r"/[^/\s\[\]]+/trees/vo[^/\s\[\]]*")

    def retree(universe, redo_trees=()):
        rt = r0(universe, redo_trees)
        if rt is None:
            LAST_RT[0] = None
            return None
        up = {m.group(0) for n in universe for m in VO.WTREE_RE.finditer(n)}.pop()

        def rt2(n):
            n = rt(n)
            return vo_rx.sub(up, n) if "/trees/vo" in n else n
        LAST_RT[0] = rt2
        return rt2
    VO._retree = retree
    if RESCORE:   # ValueRTS's selection from the target's regenerated selections file, not made again
        p0 = b1._proviso
        s1 = VO._scenario

        def scenario_rs(*a, **k):
            CUR["which"] = k.get("which", a[-1] if a else None)
            return s1(*a, **k)

        def proviso(tree, cov, universe, off=None):
            if off:
                return p0(tree, cov, universe, off)
            f = os.path.join(PL.BASE_WORK, CUR["dir"], f"{CUR['which']}_selections.json")
            raw = (jl(f) or {}).get("proviso", "missing")
            if raw == "missing":
                raise RuntimeError(f"re-score: no regenerated ValueRTS selection in {f}")
            CUR["used"].append(os.path.relpath(f, PL.BASE_WORK))
            if raw is None:
                b1._LAST_RAW[0] = None
                return None, {"reason": "re-scored: the full suite"}, 0.0, 0.0
            rt = LAST_RT[0] or (lambda n: n)
            raw = sorted({rt(n) for n in raw})
            b1._LAST_RAW[0] = raw
            return PL.within(raw, universe), {"reason": None, "rescored_from": os.path.relpath(f, PL.BASE_WORK)}, 0.0, 0.0
        VO._scenario, b1._proviso = scenario_rs, proviso
    if "REGEN_RUN_TOOLS" in os.environ:   # (user, 2026-12-18) stage 1: the other tools are not run
        allow = {x for x in os.environ["REGEN_RUN_TOOLS"].split(",") if x}
        ta0 = b1.tools_available

        def tools_available():
            return {t: (ok and t in allow) for t, ok in ta0().items()}
        b1.tools_available = tools_available
    if env == "swe-copy-installed":
        c0, i0 = b1b.configure, VO._b1b_install_files
        state = {}

        def configure(repo, py):
            if state.get("for") != py:
                state.update({"for": py, "copy": _swe_copy(py)})
            return c0(repo, state["copy"])

        def install(tree, repo, f):
            i0(tree, repo, f)
            r = subprocess.run(["uv", "pip", "install", "-q", "--python", PL.PY, "--no-deps", "-e", tree],
                               capture_output=True, text=True, timeout=1800)
            if r.returncode:
                raise RuntimeError(f"install of the instance into the environment copy failed: {r.stderr[-2000:]}")
        b1b.configure, VO._b1b_install_files = configure, install
        return state
    return {}


def _entry_of(row, sc, tool):
    return (((row or {}).get(sc) or {}).get("tools") or {}).get(tool)


def _verdict(e):
    if not isinstance(e, dict) or "error" in e:
        return None
    return {"missed": bool(e.get("missed")), "missed_visible": (bool(e["missed_visible"]) if "missed_visible" in e else None)}


def _compare(t, stored_row, new_row):
    sc, tool = t["scenario"], t["tool"]
    st = _entry_of(stored_row, sc, tool) or {}
    nsc = (new_row or {}).get(sc) or {}
    redo_own = "v2.5.1 redo" in t["bench"] and tool in ("proviso", "traditional")
    got = (nsc.get("tools") or {}).get(tool) if redo_own else (nsc.get("regen_check") or {}).get(tool)
    full_err = (nsc.get("regen_full_errors") or {}).get(tool)
    out = {"stored": {k: st.get(k) for k in (*REPRO, "missed_visible", "error") if k in st},
           "regenerated": None if got is None else {k: got.get(k) for k in (*REPRO, "missed_visible", "error") if k in got},
           "compared_on": "the plain-run universe (the stored redo entry's)" if redo_own else "the stored row's universe",
           "rescore_status": (nsc.get("rescore_status") or {}).get(tool),
           "selections": nsc.get("selections"), "full_error": full_err,
           "testmon_package_check": nsc.get("regen_testmon_package_check") if tool == "testmon" else None}
    if got is None or "error" in got:
        why = (got or {}).get("error") or out["rescore_status"] or "no regenerated entry"
        out["result"] = "not regenerable"
        out["why"] = why if not full_err else full_err.strip().splitlines()[-1][:500]
        if tool == "testmon" and "package list differs" in str(full_err or why):
            out["why"] = "testmon's own package check: the database's package list differs from the environment's"
        return out
    nih = [w for w, e in (("regenerated", got), ("stored", st)) if NOT_IN_HISTORY in str(e.get("reason") or "")]
    if nih:   # (user, 2026-12-18) a map from a commit not in the tree's history: refused, never a full-suite selection
        out["result"] = "not valid"
        out["why"] = f"{' and '.join(nih)} entry: the map was recorded at a commit not in the current history; refused"
        return out
    diff = {k: [st.get(k) if k != "missed" else sorted(st.get(k) or []), got.get(k) if k != "missed" else sorted(got.get(k) or [])]
            for k in REPRO if k in st and (sorted(st.get(k) or []) if k == "missed" else st.get(k)) !=
            (sorted(got.get(k) or []) if k == "missed" else got.get(k))}
    vs, vg = _verdict(st), _verdict({**got, **({"missed_visible": ((nsc.get("tools") or {}).get(tool) or {}).get("missed_visible")}
                                                if "missed_visible" not in got and "missed_visible" in st else {})})
    vdiff = {k: [vs[k], vg[k]] for k in ("missed", "missed_visible") if vs and vg and vs[k] is not None
             and vg[k] is not None and vs[k] != vg[k]}
    out["result"] = "agrees" if not diff and not vdiff else "DISAGREES"
    if diff:
        out["differs"] = diff
    if diff and not vdiff and redo_own and set(diff) <= {"selected", "files"}:
        # (user, 2026-12-18) a selected-count difference the path rename explains does not stop the run: the stored
        # redo counted tests with tree-path ids as missing from the map (new_map_missing) that the wider rename now
        # finds in the map, and the difference is exactly those tests
        st_sc = (stored_row or {}).get(sc) or {}
        tp_old = {n for n in (st_sc.get("new_map_missing") or []) if "/trees/" in n}
        tp_new = {n for n in (nsc.get("new_map_missing") or []) if "/trees/" in n}
        gone = tp_old - tp_new
        d = (st.get("selected") or 0) - (got.get("selected") or 0)
        out["path_rename_check"] = {"stored_tree_path_missing": len(tp_old), "still_missing": len(tp_new),
                                    "selected_difference": d}
        if gone and d == len(gone):
            out["result"] = "agrees after the path rename"
            out["why"] = (f"the stored row counted {len(gone)} tests with tree-path ids as missing from the map; "
                          "the wider rename finds them in the map (path-id artifact in the stored row)")
    if vdiff:
        out["verdict_differs"] = vdiff
    return out


def _done():
    """{target key: time of its last row}"""
    out = {}
    for r in (json.loads(l) for l in open(ROWS) if l.strip()) if os.path.exists(ROWS) else []:
        out[(r["target"]["bench"], r["target"]["project"], r["target"]["id"], r["target"]["scenario"],
             r["target"]["tool"])] = r.get("at", "")
    return out


def _pending(src, env):
    pl = jl(PLAN)
    done = _done()
    f_tools = {x for x in os.environ.get("REGEN_TARGET_TOOLS", "").split(",") if x}
    f_ids = [x for x in os.environ.get("REGEN_IDS", "").split(",") if x]
    on_disk = os.environ.get("REGEN_MAPS") == "on-disk"
    skip = [l.split()[0] for l in open(os.environ["REGEN_SKIP"]) if l.strip()] \
        if os.path.exists(os.environ.get("REGEN_SKIP", "")) else []
    retry = [x for x in os.environ.get("REGEN_RETRY", "").split(",") if x]
    before = os.environ.get("REGEN_RETRY_BEFORE", "")
    jobs = collections.OrderedDict()
    for t in pl["targets"]:
        if t["status"] != "to run" or t["src"] != src or t["env"] != env:
            continue
        k = tkey(t)
        if k in done and not (retry and before and done[k] < before and any(t["full_id"].startswith(x) for x in retry)):
            continue
        if (f_tools and t["tool"] not in f_tools) or (on_disk and not t["map_from"]) \
                or any(t["full_id"].startswith(s) for s in skip) \
                or (f_ids and not any(t["full_id"].startswith(i) for i in f_ids)):
            continue
        jobs.setdefault((t["kind"], t["project"], t["full_id"], t["map_from"]), []).append(t)
    return jobs


RS_DIR = {}


def _pending_rescore(src, env):
    """REGEN_RESCORE: the ValueRTS targets with a row (agrees or DISAGREES) in regen_rows.jsonl, latest row each, not
    yet in regen_rescore.jsonl; each pair's regenerated selections folder in RS_DIR."""
    last = {}
    for r in (json.loads(l) for l in open(ROWS_FIRST) if l.strip()):
        t = r["target"]
        last[(t["bench"], t["project"], t["id"], t["scenario"], t["tool"])] = r
    want = {k: r for k, r in last.items() if k[4] == "proviso" and r.get("result") in ("agrees", "DISAGREES")
            and (r.get("selections") or {}).get("file")}
    done = _done()
    f_ids = [x for x in os.environ.get("REGEN_IDS", "").split(",") if x]
    jobs = collections.OrderedDict()
    for t in jl(PLAN)["targets"]:
        k = tkey(t)
        if k not in want or k in done or t["src"] != src or t["env"] != env:
            continue
        if f_ids and not any(t["full_id"].startswith(i) for i in f_ids):
            continue
        RS_DIR[t["full_id"]] = os.path.dirname(want[k]["selections"]["file"])
        jobs.setdefault((t["kind"], t["project"], t["full_id"], t["map_from"]), []).append(t)
    return jobs


def run(src, env, n=None):
    want = {"v2.5.1": "6de5486a", "v2.3.2": "a36ffe0e"}[src]
    import b1
    import pipeline as PL
    import valuerts_only as VO
    head = subprocess.run(["git", "-C", os.path.dirname(os.path.dirname(HERE)), "log", "-1", "--format=%h", "--", "src"],
                          capture_output=True, text=True).stdout.strip()
    root = jl(os.path.join(os.path.dirname(os.path.dirname(HERE)), "ROOT.json"))
    if src == "v2.5.1" and not (root or {}).get("src", "").startswith("proviso-v2.5.1"):
        sys.exit("run v2.5.1: start it from the regen root (prepare-root)")
    if src == "v2.3.2" and not head.startswith(want[:7]):
        sys.exit(f"run v2.3.2: this checkout's src is {head}, not {want}")
    if env == "b1-nohttpx" and os.path.realpath(sys.prefix) != os.path.realpath(os.path.join(ENVS, "venv-nohttpx")):
        sys.exit("run b1-nohttpx: start it with the copy's python ($W/regen-envs/venv-nohttpx/bin/python)")
    jobs = _pending_rescore(src, env) if RESCORE else _pending(src, env)
    print(now(), "regen re-score" if RESCORE else "regen", "pending", len(jobs), "pairs", sum(len(v) for v in jobs.values()), "targets", flush=True)
    state = _hooks(env)
    tagb = f"regen-{src}-{env}"
    stop = False
    for i, ((kind, project, rid, map_from), ts) in enumerate(jobs.items()):
        if n is not None and i >= n:
            break
        t0 = time.time()
        tag = f"{tagb}-{'map' if map_from else 'fresh'}{os.environ.get('REGEN_TAG_SUFFIX', '')}"
        print(now(), "regen", kind, project, rid[:12], [f"{t['scenario']} {t['tool']}" for t in ts], flush=True)
        err = None
        CUR.update({"dir": RS_DIR.get(rid), "which": None, "used": []})
        try:
            if kind == "b1":
                VO.redo_b1(project, tag, ids=[rid], map_from=map_from)
                out_dir = os.path.join(b1.res(), f"valuerts-{tag}")
            else:
                VO.redo_b1b(tag, ids=[rid], map_from=map_from)
                import rescore_v232 as RS
                out_dir = os.path.join(RS._b1b().OUT, f"valuerts-{tag}")
        except Exception:  # noqa: BLE001
            err, out_dir = traceback.format_exc(), None
        new = None
        if out_dir and os.path.exists(os.path.join(out_dir, "rows.jsonl")):
            for line in open(os.path.join(out_dir, "rows.jsonl")):
                r = json.loads(line)
                if r.get("id") == rid:
                    new = r
        if kind == "b1b" and state.get("copy"):
            shutil.rmtree(os.path.dirname(os.path.dirname(state["copy"])), ignore_errors=True)
            state.clear()
        for t in ts:
            sr = _stored_row(t["bench"], t["project"], t["id"])
            if err or new is None:
                c = {"result": "not regenerable", "why": "the redo did not write a row" if not err else err.strip().splitlines()[-1][:500],
                     "full_error": err}
            elif new.get("status") and new.get("status") != "ok":
                c = {"result": "not regenerable", "why": f"redo status {new.get('status')}: {new.get('why')}"}
            else:
                c = _compare(t, sr[1] if sr else None, new)
            rec = {"target": {k: t.get(k) for k in ("group", "bench", "project", "id", "scenario", "tool", "prior",
                                                    "stored_file", "map_from", "env", "src", "src_note", "note")},
                   **c, "redo_tag": tag, "secs": round(time.time() - t0, 1), "at": now(),
                   "python": sys.executable, "proviso": b1.proviso_version(),
                   **({"rescored_from": list(CUR["used"]), "retree": "stored redo trees (trees/vo*) renamed too"}
                      if RESCORE else {"retree": "stored redo trees (trees/vo*) renamed too"})}
            with open(ROWS, "a") as fh:
                fh.write(json.dumps(rec, default=str) + "\n")
            print("  ", t["scenario"], t["tool"], c["result"], (c.get("why") or c.get("differs") or c.get("verdict_differs") or "")
                  if c["result"] != "agrees" else "", flush=True)
            if c["result"] == "DISAGREES" and not RESCORE:   # a re-score lists it and goes on
                stop = True
        if stop:
            print("REGEN STOP: a regenerated entry disagrees with its stored verdict; nothing goes on until the user decides",
                  flush=True)
            sys.exit(3)
    print(now(), "regen", src, env, "done", flush=True)


# ---------------------------------------------------------------------------------------------------------- report
def report():
    pl = jl(PLAN) or {}
    rows = [json.loads(l) for l in open(ROWS) if l.strip()] if os.path.exists(ROWS) else []
    last = {}
    for r in rows:
        last[tuple(r["target"][k] for k in ("bench", "project", "id", "scenario", "tool"))] = r
    L = ["# Regeneration of audited entries (user, 2026-12-17)", "",
         f"Written {now()} by `research/v2/regen_run.py` from results/audit/regen_plan.json and regen_rows.jsonl. "
         "Rule: any disagreement with a stored verdict stops the run.", "",
         "Left out: " + "; ".join(f"{v} {k}" for k, v in (pl.get("dropped") or {}).items()) + ".", "",
         "| Group | Bench | Tool | Targets | Agree | Disagree | Not regenerable | Not run yet |", "|---|---|---|---|---|---|---|---|"]
    agg = collections.defaultdict(collections.Counter)
    for t in pl.get("targets", []):
        k = (t["group"], t["bench"], t["tool"])
        r = last.get(tkey(t))
        agg[k]["n"] += 1
        res = "not regenerable" if t["status"] == "not regenerable" else (r or {}).get("result", "not run")
        agg[k][res] += 1
    for k, c in sorted(agg.items()):
        L.append(f"| {k[0]} | {k[1]} | {k[2]} | {c['n']} | {c['agrees']} | {c['DISAGREES']} | {c['not regenerable']} | {c['not run']} |")
    L += ["", "## Not regenerable, with the reason", ""]
    for t in pl.get("targets", []):
        r = last.get(tkey(t))
        if t["status"] == "not regenerable" or (r or {}).get("result") == "not regenerable":
            L.append(f"- {t['bench']} {t['project']} {t['id'][:12]} {t['scenario']} {t['tool']}: {(r or {}).get('why') or t.get('why')}")
    dis = [r for r in last.values() if r.get("result") == "DISAGREES"]
    if dis:
        L += ["", "## Disagreements (the run stopped)", ""] + [
            f"- {r['target']['bench']} {r['target']['project']} {r['target']['id'][:12]} {r['target']['scenario']} "
            f"{r['target']['tool']}: {r.get('differs') or ''} {r.get('verdict_differs') or ''}" for r in dis]
    p = os.path.join(AUD, "REGEN.md")
    open(p, "w").write("\n".join(L) + "\n")
    print("\n".join(L[:40]))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["plan"]:
        plan()
    elif a[:2] == ["prepare-env", "b1"]:
        prepare_env_b1()
    elif a[:1] == ["prepare-root"]:
        prepare_root()
    elif a[:1] == ["run"] and len(a) >= 3:
        run(a[1], a[2], int(a[3]) if len(a) > 3 else None)
    elif a[:1] == ["next"] and len(a) >= 3:
        for (kind, project, rid, _m) in (_pending_rescore if RESCORE else _pending)(a[1], a[2]):
            print(kind, project, rid)
            break
    elif a[:1] == ["report"]:
        report()
    else:
        sys.exit(__doc__)
