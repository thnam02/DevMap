"""TDAD with and without its cap (user, 2026-12-07; read-only, no test runs, no src change).

For every finished B1 pair scenario and every counted B1b and B3 case where TDAD (cap 50, as run) missed a failing test:
TDAD's selection again on the same base tree and changed files, with cap 50 and with no cap (tdad_select.select with
cap=None), scored against the stored failing tests, universe and edited test files of that row.

Each base tree is rebuilt in this script's own clones (W/tdadcap/<project>, `git clone --shared` of the project's
source clone; the lanes' trees are never touched) and indexed by TDAD there, one at a time:
  B1   P (the pair's parent commit)
  B1b  F = base commit + reference tests + reference fix (as b1b.fixed_tree; the change is the fix reversed)
  B3   B = base commit + reference tests (as b3.base_tree; the change is the agent's patch, as b3.run_case_once)
The changed files passed to TDAD are as the run passed them: rts.Change's files (non-test files under the package that
the change modifies or deletes, and new .py files), or every changed path if there are none.
Checked against the row: the capped selection stored with the row (its _selections.json), cut to the universe, must
give the stored number selected and the stored misses; the rebuilt changed files must match the row's changed_src_py.

  tdad_uncapped.py run [B1|B1b|B3 ...]   W/tdadcap/results.jsonl (one line per target; done targets are skipped)
  tdad_uncapped.py write                 results/TDAD_UNCAPPED.md and results/tdad_uncapped.json
Pauses between targets while overnight/side.pause or overnight/main.window exists."""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline as PL  # noqa: E402
import tdad_select as T  # noqa: E402
import rts as SEL  # noqa: E402
from dc_engine import impact as I  # noqa: E402

RES = os.path.join(HERE, "results")
W = PL.BASE_WORK
OUTD = os.path.join(W, "tdadcap")
OUT = os.path.join(OUTD, "results.jsonl")
OV = os.path.join(W, "overnight")


def git(tree, *a, inp=None, check=True):
    r = subprocess.run(["git", "-C", tree, *a], input=inp, capture_output=True, text=True,
                       errors="surrogateescape")
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(a[:2])}: {r.stderr[-300:]}")
    return r.stdout


def load_rows(pat):
    rows = {}
    for f in sorted(glob.glob(pat)):
        for line in open(f):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            rows[r["id"]] = r
    return rows


def tdad_missed(s):
    t = ((s or {}).get("tools") or {}).get("tdad") or {}
    return isinstance(t, dict) and "error" not in t and bool(t.get("missed"))


# --------------------------------------------------------------------------------------------- targets

def targets(which=("B1", "B1b", "B3")):
    out = []
    if "B1" in which:
        for d in sorted(glob.glob(os.path.join(RES, "b1", "*/"))):
            proj = os.path.basename(d.rstrip("/"))
            for r in load_rows(d + "rows.w*.jsonl").values():
                if r.get("status") != "ok":
                    continue
                sc = [k for k in ("S", "F") if tdad_missed(r.get(k))]
                if sc:
                    out.append({"bench": "B1", "project": proj, "key": f"B1:{proj}:{r['id'][:12]}", "row": r,
                                "scenarios": sc})
    if "B1b" in which:
        for r in load_rows(os.path.join(RES, "b1b", "rows.w*.jsonl")).values():
            if r.get("status") == "ok" and (r.get("inclusion") or {}).get("included") and tdad_missed(r.get("R")):
                out.append({"bench": "B1b", "project": r["id"].rsplit("-", 1)[0], "key": f"B1b:{r['id']}", "row": r,
                            "scenarios": ["R"]})
    if "B3" in which:
        by = collections.defaultdict(list)
        for r in load_rows(os.path.join(RES, "b3", "rows.w*.jsonl")).values():
            if (r.get("status") == "ok" and r.get("reproduced") and (r.get("inclusion") or {}).get("included")
                    and tdad_missed(r.get("A"))):
                by[r["instance"]].append(r)
        for inst, rs in sorted(by.items()):
            out.append({"bench": "B3", "project": rs[0]["repo"], "key": f"B3:{inst}", "rows": rs,
                        "scenarios": ["A"]})
    return out


# --------------------------------------------------------------------------------------------- trees

def clone(src, name):
    d = os.path.join(OUTD, "trees", name)
    if not os.path.isdir(os.path.join(d, ".git")):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, d], check=True)
    return d


def at(d, commit, src):
    if subprocess.run(["git", "-C", d, "cat-file", "-e", commit + "^{commit}"], capture_output=True).returncode:
        git(d, "fetch", "-q", src, commit, check=False)   # a local fetch from the project's own clone only
    git(d, "checkout", "-q", "-f", commit)
    git(d, "clean", "-q", "-fdx")


def apply(d, patch, reverse=False):
    git(d, "apply", *(["-R"] if reverse else []), "-", inp=patch if patch.endswith("\n") else patch + "\n")


def src_files(entries, pkg):
    """rts.Change's files from [(status, path)]: under pkg, not a test path; modified/deleted any file, added .py."""
    out = set()
    for st, f in entries:
        if not (f == pkg or f.startswith(pkg.rstrip("/") + "/")) or I._is_test_path(f):
            continue
        if st in ("M", "D") or (st == "A" and f.endswith(".py")):
            out.add(f)
    return sorted(out)


def patch_entries(patch, reverse=False):
    """[(status, path)] of a unified diff (renames as delete + add); reversed: added <-> deleted."""
    out = []
    for blk in re.split(r"(?m)^(?=diff --git )", patch):
        m = re.match(r"diff --git a/(\S+) b/(\S+)", blk)
        if not m:
            continue
        a, b = m.groups()
        if re.search(r"(?m)^new file mode", blk):
            ent = [("A", b)]
        elif re.search(r"(?m)^deleted file mode", blk):
            ent = [("D", a)]
        elif a != b:
            ent = [("D", a), ("A", b)]
        else:
            ent = [("M", a)]
        if reverse:
            ent = [({"A": "D", "D": "A"}.get(s, s), p) for s, p in ent]
        out += ent
    return out


# --------------------------------------------------------------------------------------------- one target

def universe(base_path, how="plain", cov_path=None, stored=None):
    """(universe, test times, definition used). A row without universe_def may be on either definition (B1b's rows
    stored before 2026-11-30 and early B1 rows used the map's tests): the one giving the stored size is used."""
    base = PL.jload(base_path, None)
    if base is None:
        raise RuntimeError(f"{base_path} missing")
    base_fail = PL.failing(base)
    plain = {k: v[1] for k, v in base.items()}
    ok = PL.ok_filter(base_fail)
    U = {n for n in base if ok(n)}
    if how == "map" or (stored is not None and len(U) != stored and os.path.exists(cov_path or "-")):
        Um = PL.universe_of(PL.jload(cov_path, {}), base_fail)
        if how == "map" or len(Um) == stored:
            return Um, plain, "map"
    return U, plain, "plain"


def score(bases, U, plain, truth, edited):
    s = T.expand(bases, U) | edited
    tot = sum(plain.get(n, 0) for n in U) or 1e-9
    return {"selected": len(s), "share": round(len(s) / max(1, len(U)), 4),
            "time_share": round(sum(plain.get(n, 0) for n in s) / tot, 4),
            "missed": SEL.missed(truth, s)}


def one_scenario(tree, files, U, plain, truth, edited, stored, raw_tdad):
    """Selections with cap 50 and no cap, plus the check against the stored row."""
    chk = {}
    if raw_tdad is not None:
        rb = score(set(raw_tdad), U, plain, truth, edited)
        chk = {"stored_selected": stored.get("selected"), "rebuilt_selected": rb["selected"],
               "stored_missed": len(stored.get("missed") or []), "rebuilt_missed": len(rb["missed"]),
               "matches": rb["selected"] == stored.get("selected")
               and sorted(rb["missed"]) == sorted(stored.get("missed") or [])}
    t = time.time()
    capped = T.select(tree, files, 50)
    cap_s = time.time() - t
    t = time.time()
    unc = T.select(tree, files, None)
    unc_s = time.time() - t
    c, u = score(capped, U, plain, truth, edited), score(unc, U, plain, truth, edited)
    return {"check": chk, "truth": len(truth), "universe": len(U), "files": files,
            "stored": {"selected": stored.get("selected"), "missed": len(stored.get("missed") or []),
                       "time_share": stored.get("time_share")},
            "capped": {**c, "bases": len(capped), "same_as_stored": raw_tdad is not None and set(raw_tdad) == capped,
                       "selection_s": round(cap_s, 2)},
            "sel": {"capped": sorted(capped), "uncapped": sorted(unc)},
            "uncapped": {**u, "bases": len(unc), "selection_s": round(unc_s, 2),
                         "missed_ids": u["missed"][:50]},
            "uncapped_superset_of_capped": capped <= unc}


def index(tree):
    shutil.rmtree(os.path.join(tree, ".tdad"), ignore_errors=True)
    t = time.time()
    T.index(tree)
    return round(time.time() - t, 1)


def run_b1(tg):
    import b1
    proj, r = tg["project"], tg["row"]
    b1.use(proj)
    src = PL.src_repo()
    d = clone(src, f"b1-{proj}")
    p, c = r["parent"], r["id"]
    at(d, p, src)
    ent = [(line.split("\t", 1)[0][0], line.split("\t", 1)[1])
           for line in git(d, "diff", "--name-status", "--no-renames", p, c).splitlines()]
    pkg = PL.CFG["pkg"]
    files = src_files(ent, pkg)
    idx_s = index(d)
    pair = os.path.join(PL.WORK, "b1", c[:12])
    U, plain, how = universe(os.path.join(pair, "base_outcomes.json"), r.get("universe_def") or "plain",
                             os.path.join(pair, "covmap.json"), r.get("universe"))
    out = {"index_s": idx_s, "universe_ok": len(U) == r.get("universe"), "universe_def": how, "scen": {}}
    for k in tg["scenarios"]:
        s = r[k]
        if k == "S":
            chg = [f for st, f in ent if not I._is_test_path(f)]
            edited = set()
        else:
            chg = [f for _, f in ent]
            et = {f for f in chg if I._is_test_path(f) and f.endswith(".py")}
            edited = {n for n in U if n.split("::", 1)[0] in et}
        fl = files or chg
        raw = PL.jload(os.path.join(W, (s.get("selections") or {}).get("file") or "-"), {})
        res = one_scenario(d, fl, U, plain, s.get("failing") or [], edited, s["tools"]["tdad"], raw.get("tdad"))
        res["files_check"] = {"rebuilt": len(files), "stored": s.get("changed_src_py")}
        out["scen"][k] = res
    return out


def run_swe(tg):
    import swe_probe as P
    import swe_eval as E
    meta = P.load_instances()
    if tg["bench"] == "B1b":
        r = tg["row"]
        inst, rows = r["id"], [r]
    else:
        rows = tg["rows"]
        inst = rows[0]["instance"]
    x = meta[inst]
    repo = inst.rsplit("-", 1)[0]
    pkg = E.LAYOUT[repo][0]
    src = P.repo_clone(repo)
    d = clone(src, f"swe-{repo}")
    at(d, x["base_commit"], src)
    if x.get("test_patch"):
        apply(d, x["test_patch"])
    if tg["bench"] == "B1b":
        apply(d, x["patch"])
    idx_s = index(d)
    out = {"index_s": idx_s, "scen": {}}
    if tg["bench"] == "B1b":
        idir = os.path.join(W, f"b1b-{repo}", "b1b", inst)
        U, plain, how = universe(os.path.join(idir, "base_outcomes.json"), r.get("universe_def") or "plain",
                                 os.path.join(idir, "covmap.json"), r.get("universe"))
        out.update(universe_ok=len(U) == r.get("universe"), universe_def=how)
        ent = patch_entries(x["patch"], reverse=True)
        files = src_files(ent, pkg)
        s = r["R"]
        raw = PL.jload(os.path.join(W, (s.get("selections") or {}).get("file") or "-"), {})
        res = one_scenario(d, files or [f for _, f in ent], U, plain, s.get("failing") or [], set(),
                           s["tools"]["tdad"], raw.get("tdad"))
        res["files_check"] = {"rebuilt": len(files), "stored": s.get("changed_src_py")}
        out["scen"][inst] = res
        return out
    import b3
    import swe_install_edits as IE
    cs = {c["id"]: c for _, cl in b3.cases() for c in cl}
    idir = os.path.join(W, f"b3-{repo}", "b3", inst)
    U, plain, _ = universe(os.path.join(idir, "base_outcomes.json"))
    out["universe_ok"] = all(len(U) == r.get("universe") for r in rows)
    tp_files = set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", x.get("test_patch") or ""))

    def base_text(p_):
        p_ = os.path.join(d, p_)
        return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
    for r in rows:
        A = r["A"]
        agent, _ = E.without_files(b3.patch_text(cs[r["id"]]), tp_files)
        agent, _ = IE.strip(agent, repo, x.get("version") or "", base_text)
        ent = patch_entries(agent)
        files = src_files(ent, pkg)
        edited = {n for n in U if n.split("::", 1)[0] in set(A.get("edited_test_files") or [])}
        raw = PL.jload(os.path.join(W, (A.get("selections") or {}).get("file") or "-"), {})
        res = one_scenario(d, files or b3._paths(agent), U, plain, A.get("failing") or [], edited,
                           A["tools"]["tdad"], raw.get("tdad"))
        res["files_check"] = {"rebuilt": len(files), "stored": A.get("changed_src_py")}
        res["session"] = r.get("collect_failure") == "session"
        out["scen"][r["id"]] = res
    return out


def wait_windows():
    while any(os.path.exists(os.path.join(OV, f)) for f in ("side.pause", "main.window")):
        time.sleep(60)


def run(which):
    os.makedirs(OUTD, exist_ok=True)
    done = {json.loads(line)["key"] for line in open(OUT)} if os.path.exists(OUT) else set()
    tg = [t for t in targets(which) if t["key"] not in done]
    if os.environ.get("TDADCAP_LIMIT"):   # a trial: the first n targets only
        tg = tg[:int(os.environ["TDADCAP_LIMIT"])]
    print(f"{len(tg)} targets to do ({len(done)} done)", flush=True)
    skip = set(filter(None, os.environ.get("TDADCAP_SKIP", "").split(",")))   # projects left for later (memory)
    only = set(filter(None, os.environ.get("TDADCAP_ONLY", "").split(",")))   # (2026-12-07) sqlalchemy's own run
    tg = [t for t in tg if t["project"] not in skip and (not only or t["project"] in only)]
    for k, t in enumerate(tg):
        wait_windows()
        t0 = time.time()
        # each target in its own child process: TDAD's graph is freed with it, and a kill (the unit's memory cap)
        # loses that target only
        tmp = os.path.join(OUTD, f"child.{os.getpid()}.json")
        pid = os.fork()
        if pid == 0:
            try:
                res = run_b1(t) if t["bench"] == "B1" else run_swe(t)
            except Exception as e:  # noqa: BLE001
                res = {"error": repr(e)[:400]}
            res["peak_rss_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
            with open(tmp, "w") as fh:
                json.dump(res, fh)
            os._exit(0)
        _, st = os.waitpid(pid, 0)
        if os.WIFSIGNALED(st) or not os.path.exists(tmp):
            res = {"error": f"child ended by signal {os.WTERMSIG(st) if os.WIFSIGNALED(st) else '-'} "
                            f"(the unit's memory cap if 9)"}
            if os.WIFSIGNALED(st) and os.WTERMSIG(st) == 9 and os.environ.get("TDADCAP_CAP"):
                res["did_not_complete"] = (f"did not complete: TDAD's index went over the {os.environ['TDADCAP_CAP']} "
                                           "memory cap")
        else:
            res = json.load(open(tmp))
            os.remove(tmp)
        res.update(key=t["key"], bench=t["bench"], project=t["project"], secs=round(time.time() - t0, 1),
                   at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        with open(OUT, "a") as fh:
            fh.write(json.dumps(res) + "\n")
        print(k + 1, t["key"], res.get("error") or f"index {res.get('index_s')} s, {res['secs']} s", flush=True)


# --------------------------------------------------------------------------------------------- report

def _vis(s, part):
    """(user, 2026-12-09) the visible rule on a rerun selection: a file-level failing entry is caught when the selection
    holds a test of that file before the cut to the universe (visible.file_seen for TDAD); in a session-level case, when
    any test is selected"""
    m = list(s[part]["missed"])
    if s.get("session"):
        return m if not s[part]["selected"] else []
    files = {n.split("::", 1)[0] for n in s["sel"][part]}
    return [x for x in m if "::" in x or x not in files]


def _asrun_vis(tg, r, k, s):
    """the visible rule's misses as run, from the stored row (`missed_visible`; B3 session cases: the row's `b3`
    summary); None when the row is not found (then the original count decides)"""
    t = tg.get(r["key"])
    if t is None:
        return None
    if r["bench"] == "B3":
        row, sc = next((x for x in t["rows"] if x["id"] == k), None), "A"
    else:
        row, sc = t["row"], ("R" if r["bench"] == "B1b" else k)
    if row is None:
        return None
    e = ((row.get(sc) or {}).get("tools") or {}).get("tdad") or {}
    if s.get("session"):
        return [] if ((row.get("b3") or {}).get("tdad") or {}).get("all_broken_selected") else list(e.get("missed") or [])
    return list(e.get("missed_visible", e.get("missed")) or [])


def write():
    rows = [json.loads(line) for line in open(OUT)]
    groups = collections.OrderedDict((g, []) for g in ("B1", "B1b", "B3", "B3 (session)"))
    errs = collections.defaultdict(list)
    for r in rows:
        if "error" in r:
            errs[r["bench"]].append(r)
        for k, s in (r.get("scen") or {}).items():
            g = "B3 (session)" if r["bench"] == "B3" and s.get("session") else r["bench"]
            groups[g].append((r, k if r["bench"] != "B1" else f"{r['key']}:{k}", s))
    med = lambda v: v[len(v) // 2] if v else 0  # noqa: E731
    label = {"B1": "B1 (pair scenarios S, F)", "B1b": "B1b (counted cases)",
             "B3": "B3 (counted cases)", "B3 (session)": "B3 (counted cases where the whole session fails to collect)"}
    agg = {}
    L = ["# TDAD with and without its cap", "",
         "Generated by research/v2/tdad_uncapped.py (read-only: no test was run, src unchanged). For every finished B1 "
         "pair scenario and every counted B1b and B3 case where TDAD as run (cap 50, its default) missed a failing "
         "test, TDAD's selection was taken again on the same base tree and changed files, with cap 50 and with no cap "
         "(`tdad_select.select(..., cap=None)`). Each base tree was rebuilt and indexed in a separate clone, one at a "
         "time, on a free core. Scored against the row's own failing tests, universe and edited test files.", "",
         "**Scoring:** the visible rule is the main scoring (2026-12-09; results/SCORING_VISIBLE.md): a test file that "
         "fails to import or collect counts as caught when TDAD's selection holds a test of that file before the cut to "
         "the universe (its own run shows the error); in a case where the whole session fails to collect, when TDAD "
         "selected any test. As run: the row's `missed_visible`. The original rule (`rts.missed`: caught only when a "
         "test of that file in the universe is selected), by which the targets were chosen, is shown beside it. The "
         "share columns are over the cases with a miss under the visible rule.", "",
         "| Benchmark | With a TDAD miss as run | Still a miss, capped rerun | Still a miss, uncapped | "
         "Failing tests missed: as run / uncapped | Uncapped share of tests: median (max) | "
         "Uncapped share of test time: median (max) | Capped share of tests: median | "
         "Original rule: with a miss as run / still a miss uncapped / failing tests missed as run, uncapped |",
         "|---|---|---|---|---|---|---|---|---|"]
    tg = {t["key"]: t for t in targets()}
    vgroups = collections.OrderedDict((g, []) for g in groups)
    for g, sc in groups.items():
        for r, k, s in sc:
            a = _asrun_vis(tg, r, k.rsplit(":", 1)[-1] if r["bench"] == "B1" else k, s)
            s["vis"] = {"asrun": a, "capped": _vis(s, "capped"), "uncapped": _vis(s, "uncapped")}
            if a or (a is None and s["stored"]["missed"]):
                vgroups[g].append((r, k, s))
    for g, sc in groups.items():
        if not sc:
            continue
        sh = sorted(s["uncapped"]["share"] for _, _, s in sc)
        ts = sorted(s["uncapped"]["time_share"] for _, _, s in sc)
        cs = sorted(s["capped"]["share"] for _, _, s in sc)
        withf = [(r, k, s) for r, k, s in sc if s["check"]]
        a = {"scenarios": len(sc), "missed_capped_rerun": sum(1 for _, _, s in sc if s["capped"]["missed"]),
             "missed_uncapped": sum(1 for _, _, s in sc if s["uncapped"]["missed"]),
             "failing_missed_as_run": sum(s["stored"]["missed"] for _, _, s in sc),
             "failing_missed_uncapped": sum(len(s["uncapped"]["missed"]) for _, _, s in sc),
             "share_median": med(sh), "share_max": sh[-1], "time_share_median": med(ts), "time_share_max": ts[-1],
             "capped_share_median": med(cs), "stored_selection_found": len(withf),
             "capped_same_as_stored": sum(1 for _, _, s in withf if s["capped"]["same_as_stored"]),
             "check_mismatch": [k for _, k, s in withf if not s["check"]["matches"]],
             "files_mismatch": [k for _, k, s in sc if s["files_check"]["stored"] is not None
                                and s["files_check"]["rebuilt"] != s["files_check"]["stored"]],
             "universe_mismatch": sorted({r["key"] for r, _, _ in sc if r.get("universe_ok") is False}),
             "universe_map": sorted({r["key"] for r, _, _ in sc if r.get("universe_def") == "map"}),
             "not_superset": [k for _, k, s in sc if not s["uncapped_superset_of_capped"]],
             "index_s_median": med(sorted({r["key"]: r["index_s"] for r, _, _ in sc}.values())),
             "index_s_max": max({r["key"]: r["index_s"] for r, _, _ in sc}.values())}
        vs = vgroups[g]
        vsh = sorted(s["uncapped"]["share"] for _, _, s in vs)
        vts = sorted(s["uncapped"]["time_share"] for _, _, s in vs)
        vcs = sorted(s["capped"]["share"] for _, _, s in vs)
        a["visible"] = {"scenarios": len(vs), "missed_capped_rerun": sum(1 for _, _, s in vs if s["vis"]["capped"]),
                        "missed_uncapped": sum(1 for _, _, s in vs if s["vis"]["uncapped"]),
                        "failing_missed_as_run": sum(len(s["vis"]["asrun"]) if s["vis"]["asrun"] is not None
                                                     else s["stored"]["missed"] for _, _, s in vs),
                        "failing_missed_uncapped": sum(len(s["vis"]["uncapped"]) for _, _, s in vs)}
        agg[g] = a
        b = a["visible"]
        pc = lambda v: f"{med(v):.1%} ({v[-1]:.1%})" if v else "-"   # noqa: E731
        L.append(f"| {label[g]} | {b['scenarios']} | {b['missed_capped_rerun']} | {b['missed_uncapped']} | "
                 f"{b['failing_missed_as_run']} / {b['failing_missed_uncapped']} | {pc(vsh)} | "
                 f"{pc(vts)} | {f'{med(vcs):.1%}' if vcs else '-'} | "
                 f"{a['scenarios']} / {a['missed_uncapped']} / {a['failing_missed_as_run']}, {a['failing_missed_uncapped']} |")
    L += ["", "Per project (visible rule): with a miss as run; still a miss uncapped; uncapped share of tests (median).", ""]
    for g, sc in vgroups.items():
        pp = collections.defaultdict(list)
        for r, _, s in sc:
            pp[r["project"]].append(s)
        if pp:
            L.append(f"- {label[g]}: " + "; ".join(
                f"{p} {len(v)}, {sum(1 for s in v if s['vis']['uncapped'])}, "
                f"{sorted(s['uncapped']['share'] for s in v)[len(v) // 2]:.0%}" for p, v in sorted(pp.items())))
    L += ["", "Checks (over every computed target, chosen by the original rule):", ""]
    for g, a in agg.items():
        L.append(f"- {label[g]}: the stored capped selection (the pair's or case's selection side file, present for "
                 f"{a['stored_selection_found']} of {a['scenarios']}), cut to the universe, gives the stored number "
                 f"selected and misses in {a['stored_selection_found'] - len(a['check_mismatch'])}"
                 + (f" (not: {', '.join(a['check_mismatch'][:8])})" if a["check_mismatch"] else "")
                 + f"; the capped rerun picked the same tests as stored in {a['capped_same_as_stored']} of them"
                 + f"; changed files as the row's changed_src_py in {a['scenarios'] - len(a['files_mismatch'])}"
                 + (f" (not: {', '.join(a['files_mismatch'][:8])})" if a["files_mismatch"] else "")
                 + f"; universe rebuilt to the stored size in "
                 + ("all" if not a["universe_mismatch"] else f"all but {', '.join(a['universe_mismatch'][:8])}")
                 + (f" ({len(a['universe_map'])} on the map's tests, as those rows were stored)" if a["universe_map"] else "")
                 + f"; the uncapped selection contains the capped one in {a['scenarios'] - len(a['not_superset'])}"
                 + f"; index time median {a['index_s_median']} s, max {a['index_s_max']} s.")
    for b, er in errs.items():
        dnc = [r for r in er if r.get("did_not_complete")]
        if dnc:
            L.append(f"- {b}: TDAD {dnc[0]['did_not_complete']} on {', '.join(r['key'] for r in dnc)} "
                     "(user, 2026-12-07: an 8 GB cap, not raised further), as on sympy; reported as \"did not complete\".")
        rest = [r for r in er if not r.get("did_not_complete")]
        if rest:
            L.append(f"- {b}: {len(rest)} target(s) not computed: "
                     + "; ".join(f"{r['key']} ({r['error'][:120]})" for r in rest))
    skipped = [t for t in targets() if t["project"] in set(filter(None, os.environ.get("TDADCAP_SKIP", "sqlalchemy").split(",")))
               and t["key"] not in {r["key"] for r in rows}]
    dnc_proj = {r["project"] for r in rows if r.get("did_not_complete")}
    if any(t["project"] in dnc_proj for t in skipped):
        L.append(f"- Not attempted: {', '.join(t['key'] for t in skipped if t['project'] in dnc_proj)}: TDAD did not "
                 "complete on the first of them, and the run stopped there (user, 2026-12-07); reported as \"did not "
                 "complete\".")
        skipped = [t for t in skipped if t["project"] not in dnc_proj]
    if skipped and not any(r["key"].startswith("B1:sqlalchemy:") for r in rows):
        L.append(f"- Not yet computed: {', '.join(t['key'] for t in skipped)} ({sum(len(t['scenarios']) for t in skipped)} "
                 "scenarios). TDAD's index of SQLAlchemy went over this run's 4 GB memory cap (twice, 2026-12-07 03:58Z "
                 "and 03:59Z, only this run's unit was affected); they run after B1 sqlalchemy has finished, under an 8 GB cap, only while at least 12 GB is available and never "
                 "in the quiet-machine window (user, 2026-12-07).")
    L += ["", "TDAD's ranking has ties at its cap, so a capped rerun may pick a different 50 tests than the run did; the "
          "misses as run are the stored ones. The uncapped selection has no such ties: it is every test TDAD links to "
          "the changed files."]
    with open(os.path.join(RES, "TDAD_UNCAPPED.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    slim = [{**r, "scen": {k: {kk: vv for kk, vv in s.items() if kk not in ("sel", "vis")}
                           for k, s in (r.get("scen") or {}).items()}}
            for r in rows]
    PL.jdump({"summary": agg, "rows": slim}, os.path.join(RES, "tdad_uncapped.json"))
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1:2] == ["run"]:
        run(tuple(sys.argv[2:]) or ("B1", "B1b", "B3"))
    elif sys.argv[1:2] == ["write"]:
        write()
    elif sys.argv[1:2] == ["list"]:
        tg = targets()
        print(collections.Counter(t["bench"] for t in tg), sum(len(t.get("rows") or [1]) for t in tg))
    else:
        sys.exit(__doc__)
