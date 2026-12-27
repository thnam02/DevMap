"""(user, 2026-12-17) Audit part 3: an independent re-scoring of every counted row from the raw stored outputs.

Imports nothing from the harness or the tool (no b1, b1b, b3, visible, pipeline, tdad_select, dc_engine): the rules are
restated below from the harness's documentation and applied to the stored raw data only:
  universe   P's plain-run outcomes (base_outcomes.json) or the coverage map's test keys (row `universe_def`: "plain" or
             "map"), less tests failing at P and tests of files failing to collect at P. A scenario whose rebuilt universe
             is not the stored size (`universe`) is not re-scored (reason given).
  missing    plain universe tests the coverage map lacks: counted as selected for ValueRTS and its traditional mode.
  selected   (raw = the tool's full selection in the side file; None = the full suite)
             run_all: the universe;  proviso / traditional / proviso-*: raw ids in the universe, plus every universe test of
             a raw whole-file entry (no "::"), plus missing;  testmon: (raw ∩ universe) ∪ testmon_always_added;
             namerts / ekstap: universe tests whose file is in raw;  tdad: universe tests whose base id (parameters dropped,
             per-backend class suffix `_<a>+<b>[_<n>]` removed) is in raw;  every tool, scenario F of B1 / B1-H and B3:
             plus the universe tests of the test files the change edits (B1: `git diff --name-status --no-renames P C`,
             test paths: under tests/, test_*.py or conftest.py, ending .py; B3: the row's `edited_test_files`).
  missed     (original rule) failing tests (the scenario's stored `failing`) not selected; a file-level failing entry
             (no "::": a test file that fails to import or collect) is caught when any selected test is of that file.
  visible    (visible/2026-12-03) a missed file-level entry is caught when the tool's own run shows the error:
             namerts / ekstap: the file is in raw; testmon: the file is in testmon's collect errors or its raw selection
             (else the tmfl re-run's file list); other tools: any raw id of that file; raw None: the full suite (seen);
             no raw for the tool: as scored. B3 session-level collection failures: complete when the tool selected at
             least one test, or its own run crashed on the error ("no collection output").
             The B3 report scores a session-level case the same way under both rules (b3/report.md, session_visible).
  verdict    complete = no missed failing test (visible rule main, original beside).
  re-runs    a tool entry replaced by a later re-run (EkstaP/NameRTS `rerun`, testmon `adjustment`, b1_tool_rerun.py
             `mode`, TDAD rescore_status "rerun ...") is re-scored from its own stored selection (`selection_raw`) when it
             has one; otherwise it is not re-scored (its selection is not stored; the side file holds the earlier run's).
  missing    a scenario's stored `new_map_missing` (the ValueRTS-only redo: the new map is not kept) when present.

  python3 research/v2/audit_rescore.py [OUT_JSON]   (default results/audit/part3.json)
"""
import collections
import glob
import json
import os
import re
import subprocess
import sys

V = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(V, "results")
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
B1_PROJECTS = "pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy".split()
FILE_TOOLS = ("namerts", "ekstap")
BACKEND = re.compile(r"_[A-Za-z0-9]+\+[A-Za-z0-9]+(?:_[0-9_]+)?$")
NOT_RUNNABLE = {"pylint-dev__pylint-8683", "pylint-dev__pylint-8757", "pylint-dev__pylint-8799",
                "pylint-dev__pylint-8819", "pytest-dev__pytest-8250"}


def fileof(n):
    return n.split("::", 1)[0]


def base_id(n):
    parts = n.split("[", 1)[0].split("::")
    return "::".join([parts[0]] + [BACKEND.sub("", p) for p in parts[1:]])


def is_test_path(p):
    b = p.rsplit("/", 1)[-1]
    return p.startswith("tests/") or "/tests/" in p or b.startswith("test_") or b == "conftest.py"


def jload(p, d=None):
    try:
        with open(p) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return d


def jl(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path) if l.strip()]


def rows_files(d):
    return sorted(glob.glob(os.path.join(d, "rows.w*.jsonl")), key=lambda f: int(re.search(r"w(\d+)", os.path.basename(f)).group(1)))


def last_rows(paths):
    out = {}
    for p in paths:
        for r in jl(p):
            out[r["id"]] = r
    return out


_MAPKEYS = {}


def map_tests(path):
    """Top-level keys of a coverage map not starting "__", read in chunks (maps reach 800 MB)."""
    if path in _MAPKEYS:
        return _MAPKEYS[path]
    dec, keys, CH = json.JSONDecoder(), [], 1 << 24
    with open(path, encoding="utf-8") as fh:
        buf, i, eof = fh.read(CH), 0, False

        def more():
            nonlocal buf, i, eof
            c = fh.read(CH)
            if not c:
                eof = True
                return False
            buf, i = buf[i:] + c, 0
            return True

        def ws():
            nonlocal i
            while True:
                while i < len(buf) and buf[i] in " \t\r\n":
                    i += 1
                if i < len(buf) or not more():
                    return

        def value():
            nonlocal i
            while True:
                try:
                    v, end = dec.raw_decode(buf, i)
                    if end >= len(buf) and not eof and more():
                        continue
                    i = end
                    return v
                except ValueError:
                    if not more():
                        raise

        ws()
        assert buf[i] == "{", path
        i += 1
        while True:
            ws()
            if buf[i] == "}":
                break
            k = value()
            ws()
            assert buf[i] == ":", (path, i)
            i += 1
            ws()
            value()
            if not k.startswith("__"):
                keys.append(k)
            ws()
            if buf[i] == ",":
                i += 1
    _MAPKEYS.clear()
    _MAPKEYS[path] = set(keys)
    return _MAPKEYS[path]


def find_up(start, name, levels=3):
    d = start
    for _ in range(levels):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
        d = os.path.dirname(d)
    return None


def universe(row, sel_dir, inst_dir=None):
    """(U, missing, note) or (None, None, why)."""
    base_p = (os.path.join(inst_dir, "base_outcomes.json") if inst_dir else None) or find_up(sel_dir, "base_outcomes.json")
    if not base_p or not os.path.exists(base_p):
        return None, None, "no base_outcomes.json"
    base = jload(base_p)
    if not isinstance(base, dict):
        return None, None, "base_outcomes.json unreadable"
    bf = {n for n, v in base.items() if not v[0]}
    bad = {k for k in bf if "::" not in k}
    ok = lambda n: n not in bf and fileof(n) not in bad
    how = row.get("universe_def") or "map"
    cov_p = (os.path.join(sel_dir, "covmap.json") if os.path.exists(os.path.join(sel_dir, "covmap.json")) else
             (os.path.join(inst_dir, "covmap.json") if inst_dir else find_up(sel_dir, "covmap.json")))
    if how == "map":
        if not cov_p:
            return None, None, "map universe, no covmap.json"
        U = {n for n in map_tests(cov_p) if ok(n)}
        missing = set()
    else:
        U = {n for n in base if ok(n)}
        missing = (U - map_tests(cov_p)) if cov_p else None
    if row.get("universe") is not None and len(U) != row["universe"]:
        return None, None, f"universe rebuilt {len(U)} != stored {row['universe']} ({how})"
    if missing is None:
        sm = row.get("universe_map_missing_ids")
        missing = set(sm or [])
    return U, missing, how


def edited_b1(project, parent, cid):
    src = os.path.join(W, project, "src")
    if not os.path.isdir(src):
        src = os.path.join(W, "heldout", project, "repo")
    try:
        out = subprocess.run(["git", "-C", src, "diff", "--name-status", "--no-renames", parent, cid],
                             capture_output=True, text=True, timeout=120).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    if not out and parent != cid:
        return None
    files = [l.split("\t", 1)[1] for l in out.splitlines() if "\t" in l]
    return {f for f in files if is_test_path(f) and f.endswith(".py")}


def selected_set(tool, raw, U, missing, edited):
    if tool == "run_all":
        return set(U)
    if tool not in raw:
        return None
    sel = raw[tool]
    if sel is None:
        s = set(U)
    elif tool == "proviso" or tool == "traditional" or tool.startswith("proviso-"):
        whole = {x for x in sel if "::" not in x}
        s = (set(sel) & U) | {n for n in U if fileof(n) in whole} | set(missing)
    elif tool == "testmon":
        s = (set(sel) & U) | set(raw.get("testmon_always_added") or [])
    elif tool in FILE_TOOLS:
        fs = set(sel)
        s = {n for n in U if fileof(n) in fs}
    elif tool == "tdad":
        bs = set(sel)
        s = {n for n in U if base_id(n) in bs}
    else:
        return None
    return s | {n for n in U if fileof(n) in edited}


def missed_of(truth, s):
    files = {fileof(n) for n in s}
    return sorted(t for t in truth if t not in s and not ("::" not in t and t in files))


def seen_fn(tool, raw, entry, tmfl_key):
    if tool == "testmon":
        errs = raw.get("testmon_collect_errors")
        if errs is None:
            errs = (entry or {}).get("collect_errors")
        if errs is not None:
            seen = {fileof(n) for n in errs} | {fileof(n) for n in (raw.get("testmon") or [])}
            return lambda f: f in seen
        r = None
        for k in ((tmfl_key[1], tmfl_key[1][:12]) if tmfl_key else ()):
            r = r or jload(os.path.join(W, "tmfl", tmfl_key[0], k + ".json"))
        if r and "files" in r:
            fl = r["files"]
            return lambda f: None if f not in fl else bool(fl[f].get("testmon_reports_error") or fl[f].get("testmon_collected_from_file"))
        return lambda f: None
    if tool not in raw:
        return lambda f: None
    sel = raw[tool]
    if sel is None:
        return lambda f: True
    if tool in FILE_TOOLS:
        fs = set(sel)
        return lambda f: f in fs
    fs = {fileof(n) for n in sel}
    return lambda f: f in fs


def visible_of(missed, seen):
    return [x for x in missed if "::" in x or not seen(x)]


# ------------------------------------------------------------------------------------------------ one scenario

class Tally:
    def __init__(self):
        self.c = collections.Counter()
        self.dis = []
        self.notes = collections.Counter()

    def skip(self, bench, tool, why, n=1):
        self.c[(bench, tool, "not re-scored: " + why)] += n


def rerun_marker(t, e, rs):
    if isinstance(e, dict):
        if "rerun" in e:
            return f"{t} re-run: " + str((e["rerun"] or {}).get("option", ""))[:40] if isinstance(e["rerun"], dict) else f"{t} re-run"
        if "adjustment" in e:
            return f"{t} re-run with an adjusted setting"
        if "mode" in e:
            return f"{t} re-run in another mode (b1_tool_rerun.py)"
    if str(rs.get(t, "")).startswith("rerun"):
        return "rescore_status: " + str(rs[t])[:50]
    return None


def stored_counted(e):
    return isinstance(e, dict) and not e.get("error") and not e.get("did_not_run")


def rescore(T, bench, key, row, sc_name, sc, raw_ref_dir, edited, tmfl_key, session=False, b3sum=None, inst_dir=None):
    tools = {t: e for t, e in (sc.get("tools") or {}).items() if (stored_counted(e) if b3sum is None else t in b3sum)}
    if not tools:
        return
    sref = sc.get("selections") or {}
    if not sref.get("file"):
        for t in tools:
            T.skip(bench, t, "no stored selection side file (older row)")
        return
    sel_path = os.path.join(W, sref["file"])
    raw = jload(sel_path)
    if not isinstance(raw, dict):
        for t in tools:
            T.skip(bench, t, "selection side file missing or unreadable")
        return
    U, missing, how = universe(row, os.path.dirname(sel_path), inst_dir)
    if U is not None and isinstance(sc.get("new_map_missing"), list):
        missing = set(sc["new_map_missing"])
    if U is None:
        for t in tools:
            T.skip(bench, t, how)
        return
    if edited is None:
        for t in tools:
            T.skip(bench, t, "edited test files not recoverable (git diff failed)")
        return
    truth = list(sc.get("failing") or [])
    rs = sc.get("rescore_status") if isinstance(sc.get("rescore_status"), dict) else {}
    for t, e in tools.items():
        if str(rs.get(t, "")).startswith("not re-scored"):
            T.skip(bench, t, "stored numbers kept from the earlier scoring (rescore_status: not re-scored)")
            continue
        mark = rerun_marker(t, e, rs)
        raw_t = raw
        if isinstance(e, dict) and isinstance(e.get("selection_raw"), list):
            raw_t = {**raw, t: e["selection_raw"]}
        elif mark:
            T.skip(bench, t, "entry from a later re-run whose selection is not stored (" + mark + ")")
            s0 = selected_set(t, raw, U, missing, edited)
            if s0 is not None:
                T.notes[(bench, t, "re-run entry: verdict against the earlier side file "
                         + ("agrees" if (not missed_of(truth, s0)) == (not (e or {}).get("missed")) else "differs"))] += 1
            continue
        raw = raw_t
        s = selected_set(t, raw, U, missing, edited)
        if s is None and session and "no collection output" in str((e or {}).get("error") or ""):
            s = set()   # no selection stored: its own run crashed on the session's collection error (the rule needs none)
        if s is None:
            T.skip(bench, t, "tool not in the side file")
            continue
        m = missed_of(truth, s)
        if session:
            err = str((e or {}).get("error") or "")
            mv = [] if (len(s) > 0 or "no collection output" in err) else list(m)
        else:
            mv = visible_of(m, seen_fn(t, raw, e, tmfl_key))
        st_m = (e or {}).get("missed")
        st_mv = (e or {}).get("missed_visible", st_m)
        rec = {"bench": bench, "id": key, "scenario": sc_name, "tool": t}
        agree = True
        if b3sum is not None:
            # B3: the report's verdicts. Original: b3[t].all_broken_selected. Visible: missed_visible when the case is
            # not session-level and the entry has it (and the summary has no shows_error); else the b3 summary.
            orig_stored = bool(b3sum[t].get("all_broken_selected"))
            if (not session) and isinstance(e, dict) and "missed_visible" in e and "shows_error" not in b3sum[t] and truth:
                vis_stored = not e["missed_visible"]
            else:
                vis_stored = orig_stored if not session else bool(b3sum[t].get("all_broken_selected"))
            orig_mine, vis_mine = (not mv if session else not m), not mv
        else:
            orig_stored, vis_stored = not st_m, not st_mv
            orig_mine, vis_mine = not m, not mv
        if vis_mine != vis_stored:
            agree = False
            rec["visible"] = {"stored_complete": vis_stored, "recomputed_complete": vis_mine,
                              "stored_missed_visible": (st_mv or [])[:8], "recomputed_missed_visible": mv[:8]}
        if orig_mine != orig_stored:
            agree = False
            rec["original"] = {"stored_complete": orig_stored, "recomputed_complete": orig_mine,
                               "stored_missed": (st_m or [])[:8], "recomputed_missed": m[:8]}
        if b3sum is None and st_m is not None and sorted(st_m) != m:
            if agree:
                T.notes[(bench, t, "missed set differs")] += 1
                if len(T.dis) < 4000:
                    T.dis.append({**rec, "set_only": True, "stored_missed": sorted(st_m)[:8], "recomputed_missed": m[:8]})
        sel_st = (e or {}).get("selected") if t in raw else None
        if isinstance(sel_st, int) and sel_st != len(s):
            T.notes[(bench, t, "selected count differs")] += 1
            if len(T.dis) < 4000:
                T.dis.append({**rec, "selected_only": True, "stored_selected": sel_st, "recomputed_selected": len(s)})
        T.c[(bench, t, "agree" if agree else "DISAGREE")] += 1
        if not agree:
            T.dis.append(rec)


# ------------------------------------------------------------------------------------------------ benchmarks

def run_b1_like(T, bench, rows, project, tmkey_group, files_scenarios=("S", "F")):
    for cid, r in rows.items():
        if r.get("status") != "ok":
            continue
        for scn in files_scenarios:
            sc = r.get(scn)
            if not sc or sc.get("timeout"):
                continue
            ed = set()
            if scn == "F":
                ed = edited_b1(project, r.get("parent"), cid)
            rescore(T, bench, f"{project}/{cid[:12]}", r, scn, sc, None, ed, (tmkey_group, cid))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, "audit", "part3.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    T = Tally()
    # B1: the committed main report's rows (rows.w*), and the v2.5.1 rows (VALUERTS_V25.md) of the 8 redo projects
    for p in B1_PROJECTS:
        run_b1_like(T, "B1", last_rows(rows_files(os.path.join(RES, "b1", p))), p, p)
        redo = os.path.join(RES, "b1", p, "valuerts-v2.5.1", "rows.jsonl")
        if os.path.exists(redo):
            run_b1_like(T, "B1 v2.5.1 redo", last_rows([redo]), p, p)
        print("B1", p, dict((k[2], v) for k, v in T.c.items() if k[0] == "B1" and k[2] in ("agree", "DISAGREE")), flush=True)
    for p in sorted(os.listdir(os.path.join(RES, "heldout", "b1"))):
        d = os.path.join(RES, "heldout", "b1", p)
        if os.path.isdir(d):
            run_b1_like(T, "B1-H", last_rows(rows_files(d)), p, p)
    print("B1-H done", flush=True)
    # B1b: counted rows (status ok, R has tools, included), main rows and the ValueRTS-only redo
    for bench, rows in (("B1b", last_rows(rows_files(os.path.join(RES, "b1b")))),
                        ("B1b v2.5.1 redo", last_rows([os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")]))):
        for cid, r in rows.items():
            if r.get("status") != "ok" or cid in NOT_RUNNABLE or "tools" not in (r.get("R") or {}):
                continue
            if bench == "B1b" and not (r.get("inclusion") or {}).get("included"):
                continue
            rescore(T, bench, cid, r, "R", r["R"], None, set(), ("b1b", cid))
        print(bench, "done", flush=True)
    # B3: counted cases (status ok, reproduced, included); tools with a result in the row's b3 summary
    for cid, r in last_rows([f for f in rows_files(os.path.join(RES, "b3"))]).items():
        if r.get("b3_format") != 2 or r.get("status") != "ok" or not r.get("reproduced") or not (r.get("inclusion") or {}).get("included"):
            continue
        A = r.get("A") or {}
        inst_dir = os.path.join(W, "b3-" + r["repo"], "b3", r["instance"])
        rescore(T, "B3", cid, r, "A", A, None, set(A.get("edited_test_files") or []), None,
                session=r.get("collect_failure") == "session", b3sum=r.get("b3") or {}, inst_dir=inst_dir)
    print("B3 done", flush=True)
    res = {"counts": [{"bench": k[0], "tool": k[1], "outcome": k[2], "n": v} for k, v in sorted(T.c.items())],
           "notes": [{"bench": k[0], "tool": k[1], "note": k[2], "n": v} for k, v in sorted(T.notes.items())],
           "disagreements": [d for d in T.dis if not d.get("set_only") and not d.get("selected_only")],
           "set_only": [d for d in T.dis if d.get("set_only")][:300],
           "selected_only": [d for d in T.dis if d.get("selected_only")][:300]}
    json.dump(res, open(out, "w"), indent=1)
    print(out)


if __name__ == "__main__":
    main()
