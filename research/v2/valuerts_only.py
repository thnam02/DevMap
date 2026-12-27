"""ValueRTS-only redo of finished B1 / B1b rows with a given tool checkout (run this script from that checkout: its src/
gives the recorder and the selection). Per finished row:
  universe  (2026-11-29) P's plain run: tests with an outcome in base_outcomes.json minus tests failing (or in files
            failing to collect) at P (b1.universe_at "plain"), whatever the stored row used (its definition and size
            are kept as universe_stored); universe tests the new map lacks are listed (new_map_missing) and count as
            selected (ValueRTS and traditional);
  kept      the row's test outcomes and confirmed failures, cut to that universe (a confirmed failure outside it is
            listed in failing_outside_universe; a failing test inside it that the stored row left out unconfirmed is
            listed in failing_unconfirmed and not counted: no test is run);
  redone    ValueRTS's recording (a new map at the parent), import-time snapshot (taken fresh) and selection; the
            reference sets (ref exec / func, ref_files) and the traditional variant from the new map;
  re-scored every other tool (run_all, testmon, NameRTS, EkstaP, TDAD) against the new universe and reference sets: its
            selection step is rerun from the pair's saved data (testmon's database, NameRTS's and EkstaP's caches,
            copied first so the saved data stays as it is; TDAD re-indexed at the parent), no test is run and no tool
            recording is redone. Reproduction check, on the stored universe: the rerun selection must give the stored
            selected count, files and missed tests; only then does the tool get its numbers on the new universe
            (selected, files, time, missed, SafeR), the stored ones kept beside them where they differ ("stored"). A
            mismatch, missing saved data, or a failed selection leaves the tool "skipped_not_rescored" with the reason
            and its stored numbers, which are on the stored universe ("numbers_universe").
Every tool's full selection (before the cut to the universe) is kept in a side file per scenario (b1.save_selections).
The new row goes to results/b1/<project>/valuerts-<tag>/rows.jsonl (B1b: results/b1b/valuerts-<tag>/rows.jsonl); the old
row stays. Ablation entries (proviso-<part>) and offline re-scores (proviso-<version>) depend on the old map and are left
out of the new row (valuerts_only.dropped_tools).

  python research/v2/valuerts_only.py b1 PROJECT --tag TAG [--ids ID,ID] [--first N] [--map-from TAG0]
  python research/v2/valuerts_only.py b1b --tag TAG [--ids ID,ID] [--first N] [--map-from TAG0]
  (--map-from: take the new map an earlier redo TAG0 recorded for the pair instead of recording, or "stored": the
   row's own map; for checks only)
  python research/v2/valuerts_only.py compare b1 PROJECT --tag TAG    # new rows against the stored ones, counts
Env: PROVISO_WORK, PROVISO_WORKERS (cores for one recording)."""
from __future__ import annotations

import collections
import copy
import glob
import json
import os
import re
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
from dc_engine import impact as I  # noqa: E402

TIMING = {"record_s", "secs", "selection_s", "selection_cold_s"}
# (2026-11-30) Why this run's timing fields are not to be used (e.g. a run in the side slice beside B1), written into
# every row as timing_unusable; unset: the row's timing fields are usable.
TIMING_NOTE = os.environ.get("VO_TIMING_NOTE", "").strip()
OWN = ("proviso", "traditional")          # redone from the new map
REPRO = ("selected", "files", "missed")   # what a rerun selection must reproduce
METRICS = ("selected", "files", "testr", "time_share", "test_s", "missed")   # a tool's numbers on a universe


def _stored_rows(out_dir):
    """(2026-11-30) The stored rows whatever Proviso version wrote them: b1.rows / b1b's rows keep only rows of this
    checkout's ROW_FORMAT (maps format / Proviso version), so a tool checkout of another version (v2.5: "23/2.5")
    would see none of the stored "23/2.3" rows. Rows of this checkout's maps format, the last one per id."""
    fmt = PL.ROW_FORMAT.split("/")[0]
    out = {}
    for path in sorted(glob.glob(os.path.join(out_dir, "rows.w*.jsonl"))):
        for line in open(path):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if str(r.get("format", "")).split("/")[0] == fmt:
                out[r["id"]] = r
    return out


def _arg(a, k, default=None):
    return a[a.index(k) + 1] if k in a else default


def saved_assets(d, tag, side, tmp, nr_sub="nr-cache", ek_sub="ek-cache"):
    """Assets for b1.selections from the pair's saved tool data (copies), and per tool why it cannot be reused."""
    a, why = {}, {}
    avail = b1.tools_available()
    tm = os.path.join(d, "testmondata")
    if not avail["testmon"]:
        why["testmon"] = "testmon not installed in this environment"
    elif os.path.isfile(tm):
        a["testmon"] = tm   # testmon_select works on a copy in the tree
    else:
        why["testmon"] = "saved data missing: testmondata not kept for this pair"
    for tool, sub, key, tkey, short in (("namerts", nr_sub, "nr_cache", "nr_tree", "nr"),
                                        ("ekstap", ek_sub, "ek_cache", "ek_tree", "ek")):
        src = os.path.join(d, sub)
        if not avail[tool]:
            why[tool] = f"{tool} not available in this run"
        elif not os.path.isfile(os.path.join(src, "dependencies.json")):
            why[tool] = f"saved data missing: {sub}/dependencies.json"
        else:
            cp = os.path.join(tmp, sub)
            shutil.copytree(src, cp)
            a[key], a[tkey] = cp, side(f"vo-{short}-{tag}")
    if avail["tdad"] and PL.REPO not in PL.TDAD_SKIP:
        try:
            import tdad_select as T
            tt = side(f"vo-tdad-{tag}")
            shutil.rmtree(os.path.join(tt, ".tdad"), ignore_errors=True)
            T.index(tt)   # re-indexed at the parent (TDAD's index is not kept per pair)
            a["tdad_tree"] = tt
        except Exception as e:  # noqa: BLE001
            why["tdad"] = f"re-index failed: {repr(e)[:200]}"
    else:
        why["tdad"] = PL.TDAD_SKIP.get(PL.REPO, "not installed")
    return a, why


def _norm(v, k):
    return sorted(v) if k == "missed" and isinstance(v, list) else v


def _merge(row_sc, sc, chk, why, old_def):
    """New tools dict and per-tool re-score status. sc: scored on the new universe and reference sets; chk: the same
    selections cut to the stored universe and scored against the stored failures (the reproduction check)."""
    tools, status = {}, {}
    for t, st in row_sc["tools"].items():
        if t.startswith("proviso-"):
            continue
        if t in OWN:
            tools[t] = sc[t]
            status[t] = "redone from the new map"
            continue
        base = {k: v for k, v in st.items() if not k.startswith("skipped_")}
        kept = {**base, "numbers_universe": f"{old_def} (the stored row's)"}
        new, ch = sc.get(t), chk.get(t)
        if "error" in st:
            tools[t], status[t] = st, "not re-scored: the stored row has an error for this tool"
        elif t in why:
            tools[t], status[t] = {**kept, "skipped_not_rescored": why[t]}, f"not re-scored: {why[t]}"
        elif new is None or "error" in new or ch is None or "error" in ch:
            r = f"selection rerun failed: {(new or ch or {}).get('error', 'no result')}"[:300]
            tools[t], status[t] = {**kept, "skipped_not_rescored": r}, f"not re-scored: {r}"
        else:
            mism = {k: [st.get(k) if k != "missed" else len(st.get(k) or []),
                        ch.get(k) if k != "missed" else len(ch.get(k) or [])]
                    for k in REPRO if _norm(st.get(k), k) != _norm(ch.get(k), k)}
            if mism:
                tools[t] = {**kept, "skipped_not_rescored": "reproduction check failed", "reproduction_mismatch": mism}
                status[t] = f"not re-scored: reproduction mismatch {mism}"
            else:
                moved = {k: st.get(k) for k in METRICS if _norm(st.get(k), k) != _norm(new.get(k), k)}
                tools[t] = {**base, **{k: new[k] for k in METRICS if k in new},
                            **{k: v for k, v in new.items() if k.startswith("skipped_")},
                            **({"stored": moved} if moved else {}),
                            "rescored": "numbers on the plain-run universe, SafeR against the new map's reference sets "
                                        "(selection rerun from saved data)"}
                if t == "tdad":   # re-indexed: matches on count, files and missed tests only
                    tools[t]["membership_unverified"] = ("the re-indexed selection matched the stored selected count, "
                                                         "files and missed tests; membership could not be verified "
                                                         "test by test (the old row kept counts only)")
                status[t] = "re-scored"
    return tools, status


def _cut(sets, u):
    return {t: (s & u if isinstance(s, set) else s) for t, s in sets.items()}


def _truth(r_sc, u_old, u_new, outcomes, base):
    """(failures counted on the new universe, confirmed failures outside it, failing tests inside it that the stored row
    left out unconfirmed as 'new tests')."""
    files = b1._files(u_new)
    inside = lambda n: n in u_new or ("::" not in n and n in files)
    conf = list(r_sc.get("failing", []))
    ok = PL.ok_filter(PL.failing(base))
    old_files = b1._files(u_old)
    unconf = sorted(n for n in PL.failing(outcomes or {}) if ok(n) and inside(n) and n not in conf
                    and n not in u_old and not ("::" not in n and n in old_files))
    return [n for n in conf if inside(n)], [n for n in conf if not inside(n)], unconf


# the original worker trees: <work>/<project folder>/trees/w<i> (B1b) or b1-w<i> (B1), the name ending at a non-digit
WTREE_RE = re.compile(re.escape(os.path.abspath(PL.BASE_WORK)) + r"/[^/\s\[\]]+/trees/(?:b1-)?w\d+(?!\d)")


def _retree(universe, redo_trees=()):
    """(2026-12-03, user) Test ids that hold the absolute path of the tree they ran in (parametrized tests: pylint's
    test_crash[...], flask's test_prepare_import[...], where pytest may join the path to the next parameter with '-')
    are renamed to the plain run's tree before scoring: the universe comes from the original worker tree, the redo
    records and selects in its own trees (redo_trees: their absolute paths, replaced as they are). None when the
    universe names no worker tree (or more than one)."""
    paths = {m.group(0) for n in universe for m in WTREE_RE.finditer(n)}
    if len(paths) != 1:
        return None
    up = paths.pop()
    trees = sorted({os.path.abspath(t) for t in redo_trees if t}, key=len, reverse=True)

    def rt(n):
        if "/trees/" in n:
            for t in trees:
                n = n.replace(t, up)
        return n
    return rt


def _retree_map(cov, rt):
    """The map with its test ids (and the test ids inside its fixture records' keys) renamed by rt."""
    if rt is None:
        return cov
    out = {(k if k.startswith("__") else rt(k)): v for k, v in cov.items()}
    if isinstance(cov.get("__fixtures__"), dict):
        out["__fixtures__"] = {rt(k): v for k, v in cov["__fixtures__"].items()}
    return out


def _scenario(tree, r_sc, cov_new, u_old, u_new, old_def, plain, base, assets, why, p, apply_to, changed, edited, vd,
              which):
    """One scenario, the tree already in its changed state. u_old: the stored row's universe; u_new: P's plain run."""
    rt = _retree(set(u_new) | set(u_old), [tree, assets.get("nr_tree"), assets.get("ek_tree"), assets.get("tdad_tree")])
    cov_new = _retree_map(cov_new, rt)   # (2026-12-03) ids as in the plain run's tree, before any cut to the universe
    missing = sorted(set(u_new) - set(I.tests_of(cov_new)))
    ref, ch = b1.affected(tree, cov_new, u_new)
    sets, extra = b1.selections(tree, cov_new, set(u_old) | set(u_new), assets, p, apply_to, ch.files or changed,
                                rename=rt)
    raw = extra.pop("_raw", {})
    sel_ref = b1.save_selections(vd, which, raw)
    chk = b1.score(_cut(sets, set(u_old)), extra, u_old, plain, r_sc.get("failing", []), {}, edited)
    sets = _cut(sets, set(u_new))
    for t in OWN:
        sets[t] = set(sets[t]) | set(missing)
    truth, outside, unconf = _truth(r_sc, u_old, u_new, PL.jload(os.path.join(os.path.dirname(vd),
                                                                              f"{which}_outcomes.json")), base)
    sc = b1.score(sets, extra, u_new, plain, truth, ref, edited)
    tools, status = _merge(r_sc, sc, chk, why, old_def)
    out = {**r_sc, "failing": truth, "failing_outside_universe": outside, "failing_unconfirmed": unconf,
           "tools": tools, "ref": {k: (None if v is None else len(v)) for k, v in ref.items()},
           "ref_files": {k: (None if v is None else len(b1._files(v))) for k, v in ref.items()},
           "new_map_missing": missing, "selections": sel_ref, "rescore_status": status}
    try:   # (2026-12-03, user) the visible rule beside the original: missed_visible, visible_rule
        import visible
        if status.get("testmon") in visible.RESCORED and isinstance(tools.get("testmon"), dict):
            tools["testmon"]["collect_errors"] = raw.get("testmon_collect_errors")
        d0 = os.path.dirname(vd)
        visible.annotate_redo(out, raw, PL.jload(os.path.join(d0, f"{which}_selections.json")),
                              ("b1b", os.path.basename(d0)) if "/b1b/" in d0 else (PL.REPO, os.path.basename(d0)))
    except Exception as e:  # noqa: BLE001
        out["visible_rule"] = {"error": repr(e)[:300]}
    return out,sorted(k for k in r_sc["tools"] if k.startswith("proviso-"))


def _universes(r, cov_old, base):
    """(stored row's universe, its definition, P's plain-run universe)."""
    old_def = r.get("universe_def", "map")
    u_old, _ = b1.universe_at(cov_old, base, PL.failing(base), old_def)
    u_new, _ = b1.universe_at(cov_old, base, PL.failing(base), "plain")
    return set(u_old), old_def, set(u_new)


def _universe_fields(new, u_old, old_def, u_new, plain):
    new["universe_def"] = "plain"
    new["universe"] = len(u_new)
    new["universe_s"] = round(sum(plain.get(n, 0) for n in u_new), 2)
    new["universe_stored"] = {"def": old_def, "size": len(u_old), "only_stored": sorted(u_old - u_new)[:20],
                              "only_stored_n": len(u_old - u_new), "only_plain": sorted(u_new - u_old)[:20],
                              "only_plain_n": len(u_new - u_old)}


def _b1b_targets(tree):
    """(2026-12-02) As b1b.run_instance: the repository's test folder moved over its history (seaborn: seaborn/tests,
    later tests); when no configured target exists at this commit, use <package>/tests if it does. Without it the redo
    recorded no tests for seaborn's older instances (mwaskom__seaborn-2389)."""
    if not any(os.path.exists(os.path.join(tree, t_)) for t_ in PL.CFG["targets"]):
        alt = os.path.join(PL.CFG["pkg"], "tests")
        if os.path.isdir(os.path.join(tree, alt)):
            PL.CFG["targets"] = [alt]
            PL.CFG["test_dirs"] = alt


# (2026-12-03, user) What b1b.fixed_tree's editable install leaves in the tree that the redo (no install) lacks.
# pytest: setuptools_scm writes src/_pytest/_version.py at install (write_to); _pytest/terminal.py imports it, so
# without it pytest does not import from the tree and the map records no tests (pytest-dev__pytest-11125 stopped the
# redo on 2026-12-02). The file is written as that install wrote it (vcs-versioning's layout, as in the B1b trees),
# with the version string of the original install: the editable wheel uv built for it, kept in uv's cache
# (pytest-<version>-0.editable-py3-none-any, version +g<fixed commit>); no new version is computed. From 2026-12-03
# (user) it is kept through scenario R (b1.KEEP_ON_CLEAN) and copied into the other tools' trees (b1b.keep_generated).
_VERSION_FILE = '''# file generated by vcs-versioning
# don't change, don't track in version control
from __future__ import annotations

__all__ = [
    "__version__",
    "__version_tuple__",
    "version",
    "version_tuple",
    "__commit_id__",
    "commit_id",
]

version: str
__version__: str
__version_tuple__: tuple[int | str, ...]
version_tuple: tuple[int | str, ...]
commit_id: str | None
__commit_id__: str | None

__version__ = version = {version!r}
__version_tuple__ = version_tuple = {vtuple!r}

__commit_id__ = commit_id = {commit_id!r}
'''
VERSION_FILES = {"pytest-dev__pytest": ("pytest", "src/_pytest/_version.py")}


def _original_version(dist, f):
    """The version the original B1b install of fixed commit F produced: from uv's cache of editable builds."""
    import re
    import subprocess
    uv = shutil.which("uv") or os.path.expanduser("~/.local/bin/uv")
    cache = (subprocess.run([uv, "cache", "dir"], capture_output=True, text=True).stdout.strip()
             if os.path.exists(uv) else "") or os.path.expanduser("~/.cache/uv")
    found = {re.sub(r"-0\.editable-py3-none-any(\.whl)?$", "", os.path.basename(w))[len(dist) + 1:]
             for w in glob.glob(os.path.join(cache, "sdists-v*", "editable", "*", "*", f"{dist}-*-0.editable-py3-none-any*"))
             if f"+g{f[:9]}" in os.path.basename(w)}
    if len(found) != 1:
        raise RuntimeError(f"{dist}: the original install's version for {f[:10]} is not unique in uv's cache: {sorted(found)}")
    return found.pop()


def _vtuple(v):
    """setuptools_scm's version tuple: release numbers, then devN, then the local parts."""
    pub, _, local = v.partition("+")
    parts = []
    for p in pub.split("."):
        parts.append(int(p) if p.isdigit() else p)
    return tuple(parts + (local.split(".") if local else []))


def _b1b_install_files(tree, repo, f):
    """The redo tree's copy of what the original install wrote there (VERSION_FILES); returns what was written."""
    if repo not in VERSION_FILES:
        return None
    dist, rel = VERSION_FILES[repo]
    p = os.path.join(tree, rel)
    if os.path.exists(p):
        return None
    v = _original_version(dist, f)
    local = v.partition("+")[2]
    with open(p, "w") as fh:
        fh.write(_VERSION_FILE.format(version=v, vtuple=_vtuple(v), commit_id=local.split(".")[0] if local else None))
    return {"file": rel, "version": v}


def selftest_b1b_version(iid="pytest-dev__pytest-11125"):
    """(2026-12-03) The redo's tree for a pytest instance, with the original install's version file: the map it records
    must hold tests (written to <work>/b1b/<id>/selftest-version/covmap.json; the redo's own rows are not touched)."""
    import rescore_v232 as RS
    import swe_probe as P
    B = RS._b1b()
    meta, envs = P.load_instances(), B.envs_ok()
    r = _stored_rows(B.OUT)[iid]
    B.configure(r["repo"], envs[(r["repo"], r["version"])])
    d = os.path.join(PL.WORK, "b1b", iid)
    cov_old = PL.jload(os.path.join(d, "covmap.json"))
    tree = os.path.join(PL.WORK, "trees", "vo-selftest")
    want = (cov_old.get("__base__") or {}).get("commit", "")
    f = RS._fetch_commit(tree, P.repo_clone(r["repo"]), want) or RS._fixed_commit(tree, P.repo_clone(r["repo"]), meta[iid])
    shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
    _b1b_targets(tree)
    wrote = _b1b_install_files(tree, r["repo"], f)
    out = os.path.join(d, "selftest-version", "covmap.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    cov = b1.covmap_at(tree, out, f, int(os.environ.get("PROVISO_WORKERS", PL.WORKERS)))
    keys = {k for k in cov if not k.startswith("__")}
    old = {k for k in cov_old if not k.startswith("__")}
    res = {"instance": iid, "fixed_commit_matches_map": f == want, "version_file": wrote, "tests_recorded": len(keys),
           "original_map_tests": len(old), "same_test_ids": len(keys & old), "only_redo": sorted(keys - old)[:20],
           "only_original": sorted(old - keys)[:20], "passed": bool(keys)}
    PL.jdump(res, os.path.join(d, "selftest-version", "result.json"))
    print(json.dumps(res))
    return res


def selftest_b1b_layout(iid="mwaskom__seaborn-2389"):
    """The redo's tree for a B1b instance whose tests live under <package>/tests: the map it records must hold tests
    there (written to <work>/b1b/<id>/selftest-layout/covmap.json; the redo's own rows are not touched)."""
    import rescore_v232 as RS
    import swe_probe as P
    B = RS._b1b()
    meta, envs = P.load_instances(), B.envs_ok()
    r = _stored_rows(B.OUT)[iid]
    B.configure(r["repo"], envs[(r["repo"], r["version"])])
    d = os.path.join(PL.WORK, "b1b", iid)
    cov_old = PL.jload(os.path.join(d, "covmap.json"))
    tree = os.path.join(PL.WORK, "trees", "vo-selftest")
    want = (cov_old.get("__base__") or {}).get("commit", "")
    f = RS._fetch_commit(tree, P.repo_clone(r["repo"]), want) or RS._fixed_commit(tree, P.repo_clone(r["repo"]), meta[iid])
    before = list(PL.CFG["targets"])
    _b1b_targets(tree)
    out = os.path.join(d, "selftest-layout", "covmap.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    cov = b1.covmap_at(tree, out, f, int(os.environ.get("PROVISO_WORKERS", PL.WORKERS)))
    keys = [k for k in cov if not k.startswith("__")]
    old = [k for k in cov_old if not k.startswith("__")]
    res = {"instance": iid, "fixed_commit_matches_map": f == want, "targets_configured": before,
           "targets_used": PL.CFG["targets"], "tests_recorded": len(keys),
           "under_pkg_tests": sum(1 for k in keys if k.startswith(PL.CFG["pkg"] + "/tests/")),
           "original_map_tests": len(old), "same_test_ids": len(set(keys) & set(old)),
           "passed": bool(keys) and all(k.startswith(PL.CFG["pkg"] + "/tests/") for k in keys)}
    PL.jdump(res, os.path.join(d, "selftest-layout", "result.json"))
    print(json.dumps(res))
    return res


def _stalled(out_dir, r, tag, e):
    """(2026-12-01) recwatch: the recording stalled twice: the pair is marked "recorder stalled" and the redo moves on."""
    _write(out_dir, {"id": r["id"], "status": "recorder stalled", "why": str(e)[:500],
                     "valuerts_only": {"tag": tag, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}})
    print(time.strftime("%H:%M:%S"), r["id"][:10], "recorder stalled:", str(e)[:200], flush=True)


def _new_map(d, vd, tree, commit, map_from):
    """(new map, record seconds or the redo it was taken from)."""
    if map_from == "stored":   # a logic check only: the stored row's own map
        return PL.jload(os.path.join(d, "covmap.json")), "the stored row's map"
    if map_from:
        return PL.jload(os.path.join(d, f"valuerts-{map_from}", "covmap.json")), f"map from valuerts-{map_from}"
    t = time.time()
    cov = b1.covmap_at(tree, os.path.join(vd, "covmap.json"), commit, int(os.environ.get("PROVISO_WORKERS", PL.WORKERS)))
    return cov, round(time.time() - t, 1)


def _gate(item):
    """(2026-11-30) Wait at the side-lane gate (research/v2/sidegate.py) before an item, as the other side lanes do."""
    try:
        import sidegate
    except ImportError:
        return
    sidegate.gate(item)


def _write(out_dir, row):
    if TIMING_NOTE:
        row["timing_unusable"] = TIMING_NOTE
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "rows.jsonl"), "a") as fh:
        fh.write(json.dumps(row) + "\n")


def _done(out_dir):
    p = os.path.join(out_dir, "rows.jsonl")
    return {json.loads(l)["id"] for l in open(p) if l.strip()} if os.path.exists(p) else set()


def _meta(r, tag, dropped, vd, t0, record_s):
    return {"tag": tag, "of_row_proviso": r.get("proviso"), "redone": ["recording", "snapshot", "selection",
                                                                     "reference sets", "traditional"],
            "rescored": "every other tool's numbers on the plain-run universe and SafeR columns, from its selection rerun "
                        "on saved data, where it reproduces the stored row (see rescore_status)",
            "universe": "P's plain run (universe_stored: the stored row's)",
            "kept": "outcomes and confirmed failures (cut to the universe); a tool not re-scored keeps its stored numbers",
            "dropped_tools": sorted(dropped), "map": os.path.relpath(os.path.join(vd, "covmap.json"), PL.BASE_WORK),
            "record_s": record_s, "secs": round(time.time() - t0, 1),
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def redo_b1(name, tag, ids=None, first=None, map_from=None):
    b1.use(name)
    rows = sorted((r for r in _stored_rows(b1.res()).values() if r.get("status") == "ok"), key=lambda r: r.get("rank", 0))
    if ids:
        rows = [r for r in rows if any(r["id"].startswith(i) for i in ids)]
    elif first:
        rows = rows[:int(first)]
    out_dir = os.path.join(b1.res(), f"valuerts-{tag}")
    done = _done(out_dir)
    import pairclean as PC   # (2026-12-01) per-pair cleanup and the disk pause, as B1
    tmp = PC.lane_tmpdir(f"vo-{name}")
    trees = [os.path.join(PL.WORK, "trees", f"vo{s}-{tag}") for s in ("", "-nr", "-ek", "-tdad")]
    for r in rows:
        if r["id"] in done:
            continue
        PC.wait_disk()
        PC.clean(tmp, trees)
        _gate(f"valuerts_only {name} {r['id'][:10]}")
        t0 = time.time()
        p, c = r["parent"], r["id"]
        d = os.path.join(PL.WORK, "b1", c[:12])
        cov_old, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        u_old, old_def, u_new = _universes(r, cov_old, base)
        plain = {k: tt for k, (ok_, tt) in base.items()}
        tree = PL.make_tree(f"vo-{tag}", p)
        b1.use_targets(tree)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, PL.PY)
        shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)   # the snapshot is taken fresh
        vd = os.path.join(d, f"valuerts-{tag}")
        os.makedirs(vd, exist_ok=True)
        try:
            cov_new, record_s = _new_map(d, vd, tree, p, map_from)
        except Exception as e:  # noqa: BLE001
            if type(e).__name__ != "RecorderStalled":
                raise
            _stalled(out_dir, r, tag, e)
            continue
        new, dropped = copy.deepcopy(r), set()
        _universe_fields(new, u_old, old_def, u_new, plain)
        with tempfile.TemporaryDirectory(prefix="vo-assets-") as tmp:
            assets, why = saved_assets(d, tag, lambda nm: PL.make_tree(nm, p), tmp)
            try:
                for sc in ("S", "F"):
                    if sc not in r or r[sc].get("timeout") or "tools" not in r[sc]:
                        continue
                    b1.to_parent(tree, p)
                    if sc == "S":
                        changed = b1.apply_source(tree, p, c)
                        edited = []
                        apply_to = lambda t_: b1.apply_source(t_, p, c)
                    else:
                        b1.apply_full(tree, p, c)
                        changed = [f for _, f in b1._changed(tree, p, c)]
                        edited = [f for f in changed if I._is_test_path(f) and f.endswith(".py")]
                        apply_to = lambda t_: b1.apply_full(t_, p, c)
                    new[sc], dr = _scenario(tree, r[sc], cov_new, u_old, u_new, old_def, plain, base, assets, why, p,
                                            apply_to, changed, edited, vd, sc)
                    dropped |= set(dr)
            finally:
                b1.to_parent(tree, p)
        new["record_s"] = record_s
        prior = _prior_rows().get(r["id"]) if map_from == tag else None
        if prior:   # (2026-12-03, user) re-scored from this tag's own recorded map: its recording time and date kept
            new["record_s"] = prior.get("record_s")
            new["map_reused"] = {"from": f"valuerts-{tag}/covmap.json",
                                 "recorded": (prior.get("valuerts_only") or {}).get("at"),
                                 "why": "re-scored with test ids renamed to the plain run's tree path"}
        if PL.LAST_STALLS[0] and not map_from:   # (2026-12-01) recwatch: stalled once, retried
            new["recorder_stalls"] = PL.LAST_STALLS[0]
            new["timing_unusable"] = "the recording stalled and was retried (recwatch): record_s not used for overhead"
        new["format"] = PL.ROW_FORMAT
        new["proviso"] = b1.proviso_version()
        new["valuerts_only"] = _meta(r, tag, dropped, vd, t0, record_s)
        new["cleanup"] = PC.clean(tmp, [])
        _write(out_dir, new)
        print(time.strftime("%H:%M:%S"), name, c[:10],
              {sc: (new[sc]["tools"]["proviso"]["selected"], len(new[sc]["tools"]["proviso"]["missed"]),
                    {t: s.split(":")[0] for t, s in new[sc]["rescore_status"].items()})
               for sc in ("S", "F") if sc in new and "rescore_status" in new[sc]}, f"record {record_s} s", flush=True)


def redo_b1b(tag, ids=None, first=None, map_from=None):
    """B1b: the instance's fixed commit rebuilt in a tree of its own without installing (rescore_v232's way: the
    package imports from the tree, which comes first on the path), reference fix reversed as scenario R."""
    import rescore_v232 as RS
    import swe_probe as P
    B = RS._b1b()
    meta, envs = P.load_instances(), B.envs_ok()
    rows = sorted((r for r in _stored_rows(B.OUT).values() if r.get("status") == "ok" and "tools" in (r.get("R") or {})),
                  key=lambda r: r["id"])
    if ids:
        rows = [r for r in rows if r["id"] in ids]
    elif first:
        rows = rows[:int(first)]
    out_dir = os.path.join(B.OUT, f"valuerts-{tag}")
    import pairclean as PC   # (2026-12-01) per-pair cleanup and the disk pause, as B1
    tmp = PC.lane_tmpdir("vo-b1b")
    done = _done(out_dir)
    for r in rows:
        if r["id"] in done:
            continue
        PC.wait_disk()
        PC.clean(tmp, [os.path.join(PL.WORK, "trees", f"vo{s}-{tag}") for s in ("", "-nr", "-ek", "-tdad")] if PL.WORK else [])
        _gate(f"valuerts_only b1b {r['id']}")
        t0 = time.time()
        x, repo = meta[r["id"]], r["repo"]
        B.configure(repo, envs[(repo, r["version"])])
        d = os.path.join(PL.WORK, "b1b", r["id"])
        cov_old, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        u_old, old_def, u_new = _universes(r, cov_old, base)
        plain = {k: tt for k, (ok_, tt) in base.items()}
        tree = os.path.join(PL.WORK, "trees", f"vo-{tag}")
        want = (cov_old.get("__base__") or {}).get("commit", "")
        f = RS._fetch_commit(tree, P.repo_clone(repo), want) or RS._fixed_commit(tree, P.repo_clone(repo), x)
        if f != want:
            print(r["id"], f"fixed commit {f[:10]} is not the map's {want[:10]}: skipped", flush=True)
            continue
        shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
        _b1b_targets(tree)
        _b1b_install_files(tree, repo, f)   # (2026-12-03) pytest's version file, as the original install wrote it
        B.keep_generated(tree)   # kept through scenario R (b1.to_parent) and copied into the other tools' trees
        vd = os.path.join(d, f"valuerts-{tag}")
        os.makedirs(vd, exist_ok=True)
        try:
            cov_new, record_s = _new_map(d, vd, tree, f, map_from)
        except Exception as e:  # noqa: BLE001
            if type(e).__name__ != "RecorderStalled":
                raise
            _stalled(out_dir, r, tag, e)
            continue
        new = copy.deepcopy(r)
        _universe_fields(new, u_old, old_def, u_new, plain)
        fix = B.source_part(x["patch"])
        with tempfile.TemporaryDirectory(prefix="vo-assets-") as tmp:
            # (2026-11-30) a tool entry written from a B1b re-run (namerts_rerun.py write-rows) is reproduced
            # from the re-run's cache (nr-cache-fix / ek-cache-fix), not the first run's
            rt = r["R"]["tools"]
            assets, why = saved_assets(d, tag, B.side_tree(tree, f), tmp,
                                       "nr-cache-fix" if (rt.get("namerts") or {}).get("rerun") else "nr-cache",
                                       "ek-cache-fix" if (rt.get("ekstap") or {}).get("rerun") else "ek-cache")
            try:
                changed = B.reverse(tree, f, fix)
                new["R"], dropped = _scenario(tree, r["R"], cov_new, u_old, u_new, old_def, plain, base, assets, why,
                                              f, lambda t_: B.reverse(t_, f, fix), changed, [], vd, "R")
            finally:
                b1.to_parent(tree, f)
        new["record_s"] = record_s
        prior = _prior_rows().get(r["id"]) if map_from == tag else None
        if prior:   # (2026-12-03, user) re-scored from this tag's own recorded map: its recording time and date kept
            new["record_s"] = prior.get("record_s")
            new["map_reused"] = {"from": f"valuerts-{tag}/covmap.json",
                                 "recorded": (prior.get("valuerts_only") or {}).get("at"),
                                 "why": "re-scored with test ids renamed to the plain run's tree path"}
        if PL.LAST_STALLS[0] and not map_from:   # (2026-12-01) recwatch: stalled once, retried
            new["recorder_stalls"] = PL.LAST_STALLS[0]
            new["timing_unusable"] = "the recording stalled and was retried (recwatch): record_s not used for overhead"
        new["format"] = PL.ROW_FORMAT
        new["proviso"] = b1.proviso_version()
        new["valuerts_only"] = _meta(r, tag, dropped, vd, t0, record_s)
        new["cleanup"] = PC.clean(tmp, [])
        _write(out_dir, new)
        print(time.strftime("%H:%M:%S"), r["id"], new["R"]["tools"]["proviso"]["selected"],
              len(new["R"]["tools"]["proviso"]["missed"]),
              {t: s.split(":")[0] for t, s in new["R"]["rescore_status"].items()}, f"record {record_s} s", flush=True)


def _prior_rows():
    """(2026-12-03) Rows superseded for a re-score from their own map (VO_PRIOR_ROWS: a JSON-lines file), by id."""
    p = os.environ.get("VO_PRIOR_ROWS")
    if not p or not os.path.exists(p):
        return {}
    return {json.loads(line)["id"]: json.loads(line) for line in open(p) if line.strip()}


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
    """Each new row against the stored one: ValueRTS and traditional (redone), the reference sets (from the new map),
    every other tool (stored numbers kept; SafeR re-scored or not), the rest of the row (copied); and per tool how many
    pair-scenarios were re-scored."""
    b1.use(name)
    stored = _stored_rows(b1.res())
    path = os.path.join(b1.res(), f"valuerts-{tag}", "rows.jsonl")
    counts = collections.defaultdict(collections.Counter)
    for line in open(path):
        n = json.loads(line)
        s = stored[n["id"]]
        for sc in ("S", "F"):
            if sc not in n or "tools" not in n[sc]:
                continue
            for tool in OWN:
                for key in ((tool, f"proviso-{tag}") if tool == "proviso" else (tool,)):
                    old_p = s[sc]["tools"].get(key)
                    if old_p is None:
                        continue
                    old_p = {k: v for k, v in old_p.items() if key in OWN or k not in ("offline", "import_state_changed")}
                    d = _diff(old_p, n[sc]["tools"][tool])
                    print(n["id"][:10], sc, tool, "vs stored", key, "identical" if not d else d, flush=True)
            d = _diff({k: s[sc][k] for k in ("ref", "ref_files")}, {k: n[sc][k] for k in ("ref", "ref_files")})
            print(n["id"][:10], sc, "reference sets", "identical" if not d else d,
                  "| universe tests missing from the new map:", len(n[sc].get("new_map_missing", [])), flush=True)
            for t, st in n[sc].get("rescore_status", {}).items():
                if t in OWN:
                    continue
                counts[t]["re-scored" if st == "re-scored" else "not re-scored"] += 1
                if st == "re-scored":
                    d = _diff(s[sc]["tools"][t], {k: v for k, v in n[sc]["tools"][t].items() if k != "rescored"})
                    print(n["id"][:10], sc, t, "re-scored; vs stored:", "identical" if not d else d, flush=True)
                else:
                    print(n["id"][:10], sc, t, st, flush=True)
            rest_sc = _diff({k: v for k, v in s[sc].items() if k not in ("tools", "ref", "ref_files")},
                            {k: v for k, v in n[sc].items()
                             if k not in ("tools", "ref", "ref_files", "new_map_missing", "selections", "rescore_status",
                                          "failing_outside_universe", "failing_unconfirmed")})
            print(n["id"][:10], sc, "failures outside the plain-run universe:", n[sc].get("failing_outside_universe"),
                  "| unconfirmed inside it:", n[sc].get("failing_unconfirmed"), flush=True)
            print(n["id"][:10], sc, "rest of the scenario:", "identical" if not rest_sc else rest_sc, flush=True)
        rest = _diff({k: v for k, v in s.items() if k not in ("S", "F", "proviso")},
                     {k: v for k, v in n.items() if k not in ("S", "F", "proviso", "valuerts_only", "universe_def",
                                                              "universe_stored")})
        print(n["id"][:10], "rest of the row:", "identical" if not rest else rest, "| universe stored",
              n.get("universe_stored", {}).get("def"), n.get("universe_stored", {}).get("size"), "-> plain",
              n.get("universe"), flush=True)
    print("RE-SCORE COUNTS (pair-scenarios):", {t: dict(c) for t, c in sorted(counts.items())}, flush=True)
    return counts


if __name__ == "__main__":
    a = sys.argv[1:]
    ids = _arg(a, "--ids")
    ids = ids.split(",") if ids else None
    if a[0] == "selftest-b1b-layout":
        selftest_b1b_layout(*(a[1:2] or []))
        sys.exit(0)
    if a[0] == "selftest-b1b-version":
        selftest_b1b_version(*(a[1:2] or []))
        sys.exit(0)
    if a[0] == "compare":
        compare(a[1], a[2], _arg(a, "--tag"))
    elif a[0] == "b1":
        redo_b1(a[1], _arg(a, "--tag"), ids, _arg(a, "--first"), _arg(a, "--map-from"))
    elif a[0] == "b1b":
        redo_b1b(_arg(a, "--tag"), ids, _arg(a, "--first"), _arg(a, "--map-from"))
    else:
        sys.exit(__doc__)
