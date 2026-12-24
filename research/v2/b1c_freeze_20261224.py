"""b1c_freeze_20261224.py (user, 24 Dec 2026; GO for B1c scoring, step 1 and step 2): the freeze of B1c's scored rows
and the stop check. No comparison between tools is computed or written here: no outcome, no complete count, no share.

  python b1c_freeze_20261224.py [--md results/b1c/FREEZE_20261224.md] [--json results/b1c/freeze_20261224.json]
                                [--checks DIR] [--jobs N] [--no-flag-check] [--no-db-hash] [--decide P:RANK:START]
  python b1c_freeze_20261224.py --mark [--decide P:RANK:START] [--no-flag-check]

Order (B1C_PREREG.md 6d43fe4a1, item 2): first `--mark` once (it appends a "duplicate, not scored" marker line, a line
without "rank", to the row file of every non-scored duplicate row, then stops; nothing else is written), then the
freeze itself, which hashes the row files with the markers in them. The freeze's stop check fails while a non-scored
duplicate is not marked.

Runs on the cloud (the rows, plain-run outcomes, maps and testmon databases are there), in ~/proviso-work/venv-stats,
from the repo's research/v2 (or from a copy elsewhere with the repo's research/v2 as the working directory).
Exit 0: the stop check passes. Exit 2: it fails (the files are still written; the list is printed). Exit 1: error.

What it writes (B1C_PREREG.md as amended; the row rule of 24 Dec ~07:55Z, "Which B1c row scoring reads"):
  files      sha256 and size of every row file the scoring script reads (pairs.json, plain.jsonl, superseded.jsonl,
             tools.jsonl, tools_superseded.jsonl, tools_pertool.jsonl, every tools-ROUND.jsonl a replaced_by_round names,
             more.jsonl and tools-nrek.jsonl for the descriptive rows), and of the files this freeze itself reads
             (loadcheck/kindA_ref, sqlalchemy_attached_schema.json, loguru/testmon_short.json).
  pairs      per project and pair: part, breaking in S (pairs.json, the counted plain row: b1c.rows, and every scored
             row's S.failing must agree; else the label is unsettled), the import-time class (B1's classifier,
             import_split.classify on P..C, as import_split.b1_changes applies it), and per tool (ValueRTS, testmon)
             the scored row: (file, line, rank, start, round, sha256 of the line), with the chain of rows that led to it.
  The row rule: the first-round step-4 row (tools.jsonl, round vt or none, machine cloud, status ok, not in
             tools_superseded.jsonl) unless that tool's entry was superseded (tools_superseded.jsonl: whole row;
             tools_pertool.jsonl: one tool), then the rerun row that replaced it: the next such row of the rank in
             tools.jsonl that ran the tool, or the row of the round named by replaced_by_round (tools-ROUND.jsonl).
             tools-cmp40*.jsonl are never read. Marker lines (no rank) are skipped. tools_pertool.jsonl lines: a line
             with a start supersedes its superseded_tools on that row and re-establishes its standing_tools (the last
             line for a row and tool wins); a line without a start (or with an empty one) and no superseded tools that
             corrects or cancels (corrects_line_at / cancelled) revokes the earlier replaced_by_round lines of that
             rank for its standing tools; a line with an empty start that supersedes is ignored (listed; dask r49's
             02:14:31Z line, corrected by its 02:18:55Z line); note lines are listed.
  flags      second flags: every scored row that is a rerun (chain longer than one) is checked by B1's own overload
             check (b1c_loadcheck.check_row, unchanged; kinds B and C of the scored tool, testmon_short); rows of a
             later round (tmcg) are checked with their round's artefacts. --checks DIR: use DIR/PROJECT.jsonl
             (b1c_loadcheck.py check output) for rows found there (matched on rank and start) instead.
  short      testmon recordings short by more than 1% (B1C_PREREG.md, 24 Dec ~02:55Z, item 1; b1c_loadcheck's rule):
             tests with a database entry (b1c_loadcheck.testmon_entries) against the plain run's tests at the parent,
             the plain run's skips not counted as missing; for every scored testmon row, from its own database
             (WORK/PROJECT/b1/ID12, the round's folder, or proviso-work/v2/kept/), the one whose mtime lies in the
             row's run (b1c_loadcheck.in_window).
  duplicates rows from the same adjustment (several rows at one step of a chain: same file, round, tools_on): the
             earliest complete one is scored (complete: every test of the plain run recorded; testmon by the 24 Dec
             check on the row's own database, ValueRTS by the row's universe_map_missing 0); none complete: the latest;
             completeness not shown from stored evidence: passed over, the earliest row shown complete is scored (B1C_PREREG.md
             f6dad3a58); --decide overrides. Rows named by a marker line are never
             read. Also listed: entries that stand in rows not read (the other tool's rerun row: a by-product) and the
             descriptive files' pairs with more than one ok row.
  gone       for every scored testmon row whose database is gone (short status unknown), why: the database in the
             folder belongs to a later run (named), or the folder was emptied by a later run (named; b1c_tools.run
             removes the pair folder first), or no database anywhere; kept copies looked at.
  processes  the recording-process count of every scored ValueRTS row (mem.record_processes; else the row's workers).
Stop check: every listed pair has a scored row for ValueRTS and for testmon (status ok, the tool's entry present in S),
and every breaking label is settled. Any failure: exit 2, with the list.
"""
from __future__ import annotations

import argparse
import collections
import glob
import hashlib
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE if os.path.isdir(os.path.join(HERE, "results", "b1c")) else os.getcwd()
if not os.path.isdir(os.path.join(REPO, "results", "b1c")):
    sys.exit("run from research/v2 (results/b1c not found)")
sys.path.insert(0, REPO)
RES = os.path.join(REPO, "results", "b1c")
WORK = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
KEPT = os.path.join(WORK, "kept")
PROJECTS = ["datasette", "loguru", "pvlib", "pygments", "pylint", "seaborn", "sqlglot", "sympy", "xarray", "dask",
            "sqlalchemy", "sphinx"]
EXPECTED_PAIRS = 657
TOOLS = ("proviso", "testmon")          # row keys; tools_pertool.jsonl calls ValueRTS "valuerts"
PT_NAME = {"valuerts": "proviso", "testmon": "testmon", "proviso": "proviso"}
FLAG_WORDS = ("kind", "flag", "overload", "short", "worker", "recorded under")
MARK_TEXT = "duplicate, not scored"
MARK_WHY = ("two rows from the same adjustment; the earliest complete one is scored (user, 24 Dec 2026; "
            "B1C_PREREG.md 6d43fe4a1; fallback f6dad3a58: the earliest row whose completeness can be shown)")
FLAG_OF = {"proviso": ("valuerts_B", "valuerts_C"), "testmon": ("testmon_B", "testmon_C", "testmon_short")}


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha_file(path, block=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(block)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def rel(path):
    return os.path.relpath(path, REPO)


def read_lines(path):
    """[(line number from 1, raw text, parsed dict or None)]; marker lines (no rank) are kept, the reader skips them."""
    out = []
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for i, raw in enumerate(fh, 1):
            s = raw.rstrip("\n")
            if not s.strip():
                continue
            try:
                d = json.loads(s)
            except ValueError:
                d = None
            out.append((i, s, d))
    return out


def line_sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# ================================================================================================ the row rule
def pertool_state(lines):
    """-> ({(rank, start): {tool: ("sup" | "stand", line dict)}}, [ignored lines], [revocations], [notes]).
    An explicit line for a row and tool wins over tools_superseded.jsonl: the per-tool amendment (23 Dec ~15:00Z)
    re-established the clean tool's entry of rows already rerun with both tools (their whole row is listed in
    tools_superseded.jsonl, their standing tool in tools_pertool.jsonl). A per-tool supersession stands once written,
    unless a correction line takes it back."""
    eff = collections.defaultdict(dict)
    ignored, revoked, notes = [], [], []
    for _, _, x in lines:
        if not x or "rank" not in x:
            continue
        st = x.get("start")
        sup = [PT_NAME[t] for t in x.get("superseded_tools") or [] if t in PT_NAME]
        stand = [PT_NAME[t] for t in x.get("standing_tools") or [] if t in PT_NAME]
        if x.get("note") and not sup and "standing_tools" not in x:
            notes.append(x)
            continue
        if st:
            for t in sup:
                eff[(x["rank"], st)][t] = ("sup", x)
            for t in stand:
                # standing_tools re-establish a tool against tools_superseded.jsonl only, never against an earlier
                # per-tool line (datasette r64/r66: the 24 Dec testmon line lists valuerts as standing on a row whose
                # ValueRTS entry the 23 Dec line had superseded, with the ValueRTS-only rerun row in tools.jsonl);
                # only a correction (corrects_line_at / cancelled) takes a per-tool supersession back
                if eff[(x["rank"], st)].get(t, (None,))[0] != "sup" or x.get("corrects_line_at"):
                    eff[(x["rank"], st)][t] = ("stand", x)
            continue
        if sup:
            ignored.append(x)        # a superseding line with no row to name (empty start)
            continue
        if x.get("corrects_line_at") or x.get("cancelled"):
            for (rk, rst), d in eff.items():
                if rk != x["rank"]:
                    continue
                for t in stand:
                    kind, ln = d.get(t, (None, None))
                    if kind == "sup" and ln.get("replaced_by_round") and ln.get("at", "") < x.get("at", ""):
                        d[t] = ("stand", x)
                        revoked.append({"rank": rk, "start": rst, "tool": t, "line_at": ln.get("at"),
                                        "revoked_by_at": x.get("at"), "why": (x.get("why") or "")[:200]})
        else:
            notes.append(x)
    return eff, ignored, revoked, notes


def superseded_for(rank, start, t, wsup, eff):
    """None (the tool's entry of the row stands), or the superseding line (a dict; {} for a whole-row line)."""
    kind, ln = eff.get((rank, start), {}).get(t, (None, None))
    if kind == "sup":
        return ln
    if kind == "stand":
        return None
    return {} if (rank, start) in wsup else None


def ran_tool(r, t):
    if t == "proviso":
        return True
    on = r.get("tools_on")
    return on is None or t in on


def entry_present(r, t):
    e = (((r.get("S") or {}).get("tools")) or {}).get(t)
    return isinstance(e, dict)


def same_adjustment(rows):
    """The leading rows of `rows` (sorted by start) that come from the same adjustment as the first: same file, same
    round, same tools_on (two runs of one rerun or round job, e.g. datasette r5/r6's two tmcg rows of 24 Dec)."""
    a = rows[0]
    key = lambda x: (x[0], x[3].get("round") or "vt", tuple(x[3].get("tools_on") or []))  # noqa: E731
    return [x for x in rows if key(x) == key(a)]


def pick_duplicate(group, complete_of, decision):
    """The general rule (user, 24 Dec 2026 ~14:50Z; B1C_PREREG.md 6d43fe4a1, item 2): of two or more rows from the same
    adjustment the earliest complete one is scored (datasette r5/r6: "the earlier re-recording if it is complete,
    otherwise the later"). Fallback (user, 24 Dec 2026; B1C_PREREG.md f6dad3a58): a row whose completeness cannot be
    shown from stored evidence (its database, the row's own counts) is passed over: the earliest row whose completeness
    can be shown is scored. If no row is shown complete: the latest (listed). --decide (the user's decision) overrides.
    -> (row or None, info)."""
    info = {"rows": [], "picked": None, "how": None}
    for x in group:
        c, ev = complete_of(x)
        info["rows"].append({"file": x[0], "line": x[1], "start": x[3].get("start"), "complete": c, "evidence": ev})
    if decision:
        ch = next((x for x in group if x[3].get("start") == decision), None)
        if ch is None:
            info["how"] = f"--decide names {decision}, not a row of this group"
            return None, info
        info["picked"], info["how"] = ch[3]["start"], "the user's decision (--decide)"
        return ch, info
    passed = []
    for x, d in zip(group, info["rows"]):
        if d["complete"]:
            info["picked"] = d["start"]
            info["how"] = ("the earliest complete row" if not passed else
                           "the earliest row whose completeness can be shown (fallback, B1C_PREREG.md f6dad3a58); passed "
                           "over: " + "; ".join(passed))
            return x, info
        passed.append(f"{d['start']} ({'completeness not shown from stored evidence' if d['complete'] is None else 'not complete'})")
    info["picked"] = group[-1][3]["start"]
    info["how"] = "no row shown complete: the latest (listed for the user); passed over: " + "; ".join(passed[:-1] or ["-"])
    return group[-1], info


def resolve(p, rank, base_rows, round_rows, wsup, eff, marked=frozenset(), dup=None):
    """Per tool: {"row": (file, line, raw, dict), "chain": [...], "problem": str|None, "ambiguous": [...], "duplicate"}.
    marked: {(file, rank, start)} named by a "duplicate, not scored" marker line: never read. dup(t, group) -> (row or
    None, info): the rule for several rows from the same adjustment at one step of the chain."""
    base_rows = [x for x in base_rows if (x[0], x[3]["rank"], x[3].get("start")) not in marked]
    round_rows = {k: [x for x in v if (x[0], x[3]["rank"], x[3].get("start")) not in marked] for k, v in round_rows.items()}
    cands = sorted([x for x in base_rows if x[3]["rank"] == rank], key=lambda x: x[3].get("start", ""))
    # rows on the project's machine (every B1c project is on the cloud since 23 Dec); whole-row supersession
    # (tools_superseded.jsonl) is applied per tool in the chain below, after the per-tool lines
    elig = [x for x in cands if (x[3].get("round") or "vt") == "vt" and x[3].get("machine") == "cloud"]
    errs = [x for x in elig if x[3].get("status") != "ok"]
    elig = [x for x in elig if x[3].get("status") == "ok"]
    out = {}
    for t in TOOLS:
        res = {"row": None, "chain": [], "steps": [], "step_kinds": [], "problem": None, "ambiguous": [], "duplicate": None}
        first = next((x for x in elig if ran_tool(x[3], t)), None)
        if first is None:
            res["problem"] = "no first-round row" + (f" ({len(errs)} error rows)" if errs else "")
            out[t] = res
            continue
        cur = first
        res["chain"].append(cur)
        guard = 0
        while True:
            ln = superseded_for(rank, cur[3].get("start"), t, wsup, eff)
            if ln is None:
                break
            guard += 1
            why = ln.get("why") if ln else wsup.get((rank, cur[3].get("start")), "")
            # a whole-row supersession for a harness fault (CPU-quota check, overwritten selections) is followed by the
            # next attempt; one for a flag (kinds, overload, worker count, short recording) and every per-tool line is
            # a rerun in the sense of the rerun rules
            kind = "flag" if ln or any(w in (why or "").lower() for w in FLAG_WORDS) else "harness"
            res["steps"].append(("tools_pertool.jsonl: " if ln else "tools_superseded.jsonl: ") + f"[{kind}] "
                                + (why or "")[:160])
            res["step_kinds"].append(("pertool" if ln else "whole") + ":" + kind)
            if guard > 5:
                res["problem"] = "supersession chain longer than 5"
                break
            rnd = ln.get("replaced_by_round")
            pool = round_rows.get(rnd, []) if rnd else elig
            nxt = sorted([x for x in pool if x[3].get("rank") == rank and x[3].get("start", "") > cur[3].get("start", "")
                          and x[3].get("status") == "ok" and ran_tool(x[3], t)
                          and (not rnd or (x[3].get("round") == rnd))], key=lambda x: x[3]["start"])
            if not nxt:
                res["problem"] = (f"{t} entry of the row started {cur[3].get('start')} superseded "
                                  f"({'round ' + rnd if rnd else 'tools.jsonl'}), no rerun row")
                break
            # several later rows: the earliest is the replacement (a whole-row supersession for a harness fault is
            # followed by the next attempt); kept only when it is the last step (see standing_rows_not_read)
            # (only a per-tool line names a rerun of one tool: there, several candidates are an ambiguity)
            res["ambiguous"] = [(x[0], x[1], x[3]["start"]) for x in nxt] if len(nxt) > 1 and ln else []
            grp = same_adjustment(nxt) if len(nxt) > 1 and ln else [nxt[0]]
            if len(grp) > 1 and dup is not None:
                ch, info = dup(t, grp)
                info["not_scored"] = [{"file": x[0], "line": x[1], "start": x[3].get("start")} for x in grp if x is not ch]
                res["duplicate"] = info
                res["ambiguous"] = []
                if ch is None:
                    res["problem"] = (f"{len(grp)} rows from the same adjustment ({grp[0][0]}, starts "
                                      + ", ".join(x[3]['start'] for x in grp) + f"): {info['how']}")
                    break
                cur = ch
            else:
                cur = nxt[0]
            res["chain"].append(cur)
        if res["problem"] is None:
            res["row"] = cur
            if not entry_present(cur[3], t):
                res["problem"] = f"scored row (start {cur[3].get('start')}) has no {t} entry in S"
        out[t] = res
    return out, elig


# ================================================================================================ testmon short
def plain_dir(p, pr, i12):
    d = (pr or {}).get("outcomes_dir") or os.path.join(WORK, p, "b1c", i12)
    return d if os.path.isabs(d) else os.path.join(WORK, d)


_RANKS = {}


def kept_ranks(top):
    """kept/TOP/RANKS.txt ("rank id12 row-start" per line) -> {(rank, id12, start): folder name} (empty if none)."""
    if top not in _RANKS:
        out = {}
        f = os.path.join(KEPT, top, "RANKS.txt")
        if os.path.exists(f):
            for line in open(f):
                w = line.split()
                if len(w) >= 3 and w[0].isdigit():
                    out[(int(w[0]), w[1][:12], w[2])] = f"r{w[0]}-{w[1][:12]}"
        _RANKS[top] = out
    return _RANKS[top]


def db_candidates(p, r):
    """[(path, where)]: the pair folder (round folder first for a later round's row), then kept copies
    (proviso-work/v2/kept/, comparison rounds left out) of this project and pair."""
    i12 = r["id"][:12]
    rnd = r.get("round") or "vt"
    out = [(os.path.join(WORK, p, "b1", i12, "testmondata"), "pair folder")]
    if rnd != "vt":
        out.insert(0, (os.path.join(WORK, p, f"b1c-{rnd}", "b1", i12, "testmondata"), f"round {rnd} folder"))
    for f in sorted(glob.glob(os.path.join(KEPT, "*", "**", "testmondata"), recursive=True)):
        top = os.path.relpath(f, KEPT).split(os.sep)[0]
        if top.startswith("cmp40"):
            continue        # comparison rounds: never scored
        if not (top.startswith(p + "-") or top.startswith(p + "_")):
            continue        # kept folders are named PROJECT-...
        if i12 in f or top.startswith(f"{p}-r{r['rank']}-"):
            out.append((f, "kept"))
    return out


def testmon_short(p, r, plain_rows, LC, folder_starts):
    """b1c_loadcheck's 24 Dec rule on the scored row's own database. No outcome of any selection is read.
    Which database is the row's:
      - the pair folder (or the round's folder): only if its mtime lies in the row's run (in_window) and no later row of
        the same folder started before that mtime (a later run of the pair deletes the folder first, b1c_tools.run;
        in_window's 600 s slack alone would accept it);
      - else a kept copy (proviso-work/v2/kept/, kept before a ValueRTS-only rerun removed the folder): matched by
        RANKS.txt (rank, id12 and the row's start) where the kept folder has one, else by the commit's id12 in its path
        and its mtime in the row's run (copies keep their mtimes).
    The database is never opened in place: b1c_loadcheck.testmon_entries copies it with its -wal and -shm to /dev/shm
    and reads the copy."""
    i12 = r["id"][:12]
    pr = next((x for x in plain_rows if x.get("start") == r.get("plain_start") and x.get("rank") == r["rank"]), None)
    pdir = plain_dir(p, pr, i12)
    base = LC.stored(os.path.join(pdir, "base_outcomes.json"))
    if base is None:
        return {"checkable": False, "why": f"no plain outcomes at the parent in {pdir}"}
    sk = {}
    if os.path.exists(os.path.join(pdir, "base_outcomes.json.skips")):
        sk = json.load(open(os.path.join(pdir, "base_outcomes.json.skips")))
    coll = {n for n in base if "::" in n}
    hits, seen = [], []
    rnd = r.get("round") or "vt"
    for f, where in dict.fromkeys(db_candidates(p, r)):
        if not os.path.exists(f):
            continue
        okw, mt = LC.in_window(f, r)
        why = None
        if where != "kept":
            fam = rnd if f"{os.sep}b1c-{rnd}{os.sep}" in f else "vt"
            m = os.stat(f).st_mtime
            if okw and any(LC.epoch(r["start"]) < LC.epoch(s) <= m for s in folder_starts.get(fam, []) if s):
                okw, why = False, "written by a later run of the pair"
            how = "pair folder: mtime in the row's run" if okw else None
        else:
            top = os.path.relpath(f, KEPT).split(os.sep)[0]
            rk = kept_ranks(top)
            if rk:
                sub = os.path.relpath(f, os.path.join(KEPT, top)).split(os.sep)[0]
                key = (r["rank"], i12, r.get("start"))
                okw = rk.get(key) == sub
                how = "kept: RANKS.txt rank, id12 and row start" if okw else None
                why = None if okw else "RANKS.txt names another row (rank/id12/start)"
            else:
                how = "kept: id12 in path, mtime in the row's run" if okw else None
        if not okw and why is None:
            why = f"mtime {mt} outside the row's run"
        seen.append({"db": rel_or(f), "where": where, "mtime": mt, "accepted": bool(okw), "why_not": None if okw else why})
        if okw:
            hits.append((f, mt, how))
    if not hits:
        return {"checkable": False, "why": "no testmon database of this row: " + (
                "; ".join(f"{x['db']} ({x['why_not']})" for x in seen) if seen else
                "none in the pair folder or in kept/ (removed by a later run of the pair, no copy kept)"),
                "looked_at": seen}
    f, mt, how = hits[0]
    ent = LC.testmon_entries(f)
    miss = coll - ent
    miss_sk = miss & set(sk)
    short = bool(coll) and len(miss - miss_sk) > 0.01 * len(coll)
    return {"checkable": True, "db": rel_or(f), "db_source": how, "db_mtime": mt,
            "db_other_accepted": [rel_or(x) for x, _, _ in hits[1:]], "looked_at": seen,
            "plain_tests": len(coll), "entries": len(ent), "short_n": len(miss), "short_skipped_in_plain_n": len(miss_sk),
            "short_not_skipped_n": len(miss - miss_sk),
            "short_not_skipped_frac": round(len(miss - miss_sk) / len(coll), 4) if coll else None,
            "short_gt_1pct": short}


def gone_reason(r, fam_rows, ts, LC):
    """Why a scored testmon row's database is gone (B1C_PREREG.md 6d43fe4a1, item 1: listed with the reason). fam_rows:
    [(file, line, raw, row)] of the pair's folder (tools.jsonl rows for the pair folder WORK/PROJECT/b1/ID12, the round's
    rows for WORK/PROJECT/b1c-ROUND/b1/ID12). b1c_tools.run removes the pair's folder before every run."""
    st = r.get("start", "")
    later = sorted([x for x in fam_rows if x[3].get("rank") == r["rank"] and x[3].get("start", "") > st],
                   key=lambda x: x[3]["start"])
    desc = lambda x: (f"{os.path.basename(x[0])}:{x[1]} started {x[3]['start']} (tools_on {x[3].get('tools_on')}"  # noqa: E731
                      + (", a ValueRTS-only rerun" if x[3].get("tools_on") == [] else "") + ")")
    seen = ts.get("looked_at") or []
    folder = [x for x in seen if x.get("where") != "kept"]
    kept = [x for x in seen if x.get("where") == "kept"]
    if folder:
        m = LC.epoch(folder[0]["mtime"]) if folder[0].get("mtime") else None
        by = next((x for x in reversed(later) if m is not None and LC.epoch(x[3]["start"]) - 60 <= m
                   <= LC.epoch(x[3]["start"]) + (x[3].get("secs") or 0) + 600), None)
        kind = "database in folder belongs to a later run"
        txt = (f"database in folder belongs to a later run: {desc(by)}; database mtime {folder[0]['mtime']}" if by else
               f"database in folder is from {folder[0]['mtime']}, outside this row's run"
               + (f"; later runs of the pair: {len(later)}, first {desc(later[0])}" if later else ""))
    elif later:
        kind = "pair folder emptied by a later run"
        txt = (f"pair folder emptied by the later run {desc(later[0])} (b1c_tools.run removes the folder first)"
               + (f"; {len(later)} later runs of the pair" if len(later) > 1 else ""))
    else:
        kind, txt = "no database anywhere", "no database anywhere and no later run of the pair in its row file"
    txt += ", no copy kept" if not kept else "; kept copies looked at, none this row's: " + "; ".join(
        f"{x['db']} ({x['why_not']})" for x in kept)
    return {"kind": kind, "text": txt}


def rel_or(path):
    for root, tag in ((WORK, "WORK"),):
        if path.startswith(root + os.sep):
            return tag + "/" + os.path.relpath(path, root)
    return path


# ================================================================================================ second flags
def _flag_one(args):
    p, r, rnd = args
    import b1c_loadcheck as LC
    plain_rows = LC.jl(os.path.join(RES, p, "plain.jsonl"))
    nrek, more = LC.jl(os.path.join(RES, p, "tools-nrek.jsonl")), LC.jl(os.path.join(RES, p, "more.jsonl"))
    if rnd == "vt":
        return LC.check_row(p, r, plain_rows, nrek, more)
    # a later round's artefacts: WORK/PROJECT/b1c-ROUND/b1/ID12; check_row reads WORK_BASE/PROJECT/b1/ID12 and the plain
    # outcomes at WORK_BASE/PROJECT/b1c/ID12 (or the plain row's outcomes_dir): a temporary root of two links
    tmp = tempfile.mkdtemp(prefix="b1cfreeze-", dir="/dev/shm" if os.path.isdir("/dev/shm") else None)
    try:
        os.makedirs(os.path.join(tmp, p))
        os.symlink(os.path.join(WORK, p, f"b1c-{rnd}", "b1"), os.path.join(tmp, p, "b1"))
        os.symlink(os.path.join(WORK, p, "b1c"), os.path.join(tmp, p, "b1c"))
        old = LC.WORK_BASE
        LC.WORK_BASE = tmp
        try:
            pr = [dict(x) for x in plain_rows]
            for x in pr:       # an absolute outcomes_dir stays; a relative one is read under the real root
                if x.get("outcomes_dir") and not os.path.isabs(x["outcomes_dir"]):
                    x["outcomes_dir"] = os.path.join(WORK, x["outcomes_dir"])
            return LC.check_row(p, r, pr, nrek, more)
        finally:
            LC.WORK_BASE = old
    finally:
        for q in (os.path.join(tmp, p, "b1"), os.path.join(tmp, p, "b1c")):
            if os.path.islink(q):
                os.unlink(q)
        os.rmdir(os.path.join(tmp, p))
        os.rmdir(tmp)


def slim_check(c, tool):
    k = "valuerts" if tool == "proviso" else "testmon"
    d = (c or {}).get(k) or {}
    kinds = d.get("kinds") or {}
    out = {"flag_reasons": [f for f in (c or {}).get("flag_reasons", []) if f in FLAG_OF[tool]],
           "not_checkable": ((c or {}).get("not_checkable") or {}).get(k) or ((c or {}).get("not_checkable") or {}).get("all"),
           "kinds_n": {x: len(kinds.get(x) or []) for x in ("A", "B", "C", "A_fail", "A_declared", "attached_schema")},
           "B_ids": (kinds.get("B") or [])[:20], "C_ids": (kinds.get("C") or [])[:20]}
    if tool == "testmon":
        out["short"] = {x: d.get(x) for x in ("entries", "plain_tests", "short_not_skipped_n", "short_not_skipped_frac",
                                              "short")}
    return out


# ================================================================================================ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--md", default=os.path.join(RES, "FREEZE_20261224.md"))
    ap.add_argument("--json", default=os.path.join(RES, "freeze_20261224.json"))
    ap.add_argument("--checks", help="DIR with b1c_loadcheck.py check outputs DIR/PROJECT.jsonl to reuse")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--no-flag-check", action="store_true")
    ap.add_argument("--no-db-hash", action="store_true")
    ap.add_argument("--projects", default=",".join(PROJECTS))
    ap.add_argument("--decide", action="append", default=[], metavar="PROJECT:RANK:START",
                    help="the user's decision for a duplicate group the rule cannot settle: the row (its start) scored")
    ap.add_argument("--mark", action="store_true",
                    help="append a 'duplicate, not scored' marker line for every non-scored duplicate row to its row "
                         "file, then stop (run once, BEFORE the freeze that is committed: that freeze hashes the files "
                         "after the markers)")
    a = ap.parse_args()
    decisions = {}
    for d_ in a.decide:
        dp, dr, ds = d_.split(":", 2)
        decisions[(dp, int(dr))] = ds
    import b1c as C
    import b1c_loadcheck as LC
    import import_split as IS
    import b1 as B
    import pipeline as PL
    projects = a.projects.split(",")
    doc = {"written": now(), "script": "research/v2/b1c_freeze_20261224.py", "host_work": WORK,
           "rule": "B1C_PREREG.md, 'Which B1c row scoring reads' (user, 24 Dec 2026 ~07:55Z)", "files": {},
           "projects": {}, "stop_check": {}, "notes": []}
    files = set()
    stop_missing, stop_unsettled, warnings = [], [], []
    flag_jobs = []
    for p in projects:
        d = os.path.join(RES, p)
        pj_path = os.path.join(d, "pairs.json")
        pj = json.load(open(pj_path))
        files |= {pj_path, os.path.join(d, "plain.jsonl")}
        for f in ("superseded.jsonl", "tools.jsonl", "tools_superseded.jsonl", "tools_pertool.jsonl", "more.jsonl",
                  "tools-nrek.jsonl"):
            if os.path.exists(os.path.join(d, f)):
                files.add(os.path.join(d, f))
        base = [(rel(os.path.join(d, "tools.jsonl")), i, s, x) for i, s, x in read_lines(os.path.join(d, "tools.jsonl"))
                if x and "rank" in x]
        wsup = {(x.get("rank"), x.get("start")): x.get("why") or "" for _, _, x in
                read_lines(os.path.join(d, "tools_superseded.jsonl")) if x}
        ptl = read_lines(os.path.join(d, "tools_pertool.jsonl"))
        eff, ignored, revoked, notes = pertool_state(ptl)
        rounds = sorted({ln.get("replaced_by_round") for _, _, ln in ptl if ln and ln.get("replaced_by_round")})
        round_rows = {}
        for rnd in rounds:
            if rnd.startswith("cmp40"):
                sys.exit(f"{p}: replaced_by_round names a comparison round ({rnd}): refused")
            f = os.path.join(d, f"tools-{rnd}.jsonl")
            files.add(f)
            round_rows[rnd] = [(rel(f), i, s, x) for i, s, x in read_lines(f) if x and "rank" in x]
        plain_counted = C.rows(p)
        plain_all = LC.jl(os.path.join(d, "plain.jsonl"))
        marked, marker_lines = set(), []
        for f in [os.path.join(d, "tools.jsonl")] + [os.path.join(d, f"tools-{x}.jsonl") for x in rounds]:
            for i, _, x in read_lines(f):
                if x and "rank" not in x and x.get("marker") == MARK_TEXT and isinstance(x.get("applies_to"), dict):
                    marked.add((rel(f), x["applies_to"].get("rank"), x["applies_to"].get("start")))
                    marker_lines.append({"file": rel(f), "line": i, **x["applies_to"], "scored_row_start":
                                         x.get("scored_row_start"), "how": x.get("how"), "evidence": x.get("evidence")})
        cfg = {**PL.REPOS.get(p, {}), **B.PROJECTS.get(p, {})}
        pkg, src = cfg["pkg"], os.path.join(PL.BASE_WORK, p, "src")
        P = {"pairs": [], "n_pairs": len(pj["pairs"]), "core": sum(1 for x in pj["pairs"] if x["part"] == "core"),
             "extension": sum(1 for x in pj["pairs"] if x["part"] == "extension"),
             "breaking_pairs_json": sum(1 for x in pj["pairs"] if x.get("breaking_S")),
             "pertool_ignored": ignored, "pertool_revoked": revoked,
             "pertool_notes": [{k: v for k, v in x.items() if k in ("rank", "at", "note", "why")} for x in notes],
             "rounds_read": rounds, "duplicates": [], "markers_read": marker_lines, "testmon_db_gone": []}
        used = set()
        for x in pj["pairs"]:
            k, cid = x["rank"], x["id"]
            fs = {"vt": [y[3].get("start") for y in base if y[3].get("rank") == k]}
            for rnd_, rws in round_rows.items():
                fs[rnd_] = [y[3].get("start") for y in rws if y[3].get("rank") == k]

            def complete_of(row, t=None):
                """complete = every test of the plain run recorded (B1C_PREREG.md 6d43fe4a1, item 2). testmon: the 24 Dec
                check on the row's own database, no test of the plain run without an entry (plain skips aside).
                ValueRTS: the row's universe_map_missing (tests of the plain run absent from its map) is 0."""
                r_ = row[3]
                if t == "testmon":
                    s_ = testmon_short(p, r_, plain_all, LC, fs)
                    if not s_.get("checkable"):
                        return None, "not established: " + str(s_.get("why"))[:400]
                    return s_["short_not_skipped_n"] == 0, (f"{s_['db']} ({s_['db_source']}): {s_['entries']} entries, "
                                                            f"{s_['short_not_skipped_n']} of {s_['plain_tests']} "
                                                            "plain-run tests without an entry (plain skips aside)")
                um = r_.get("universe_map_missing")
                if um is None:
                    return None, "not established: the row has no universe_map_missing"
                return um == 0, f"universe_map_missing {um}"

            def dup(t, grp):
                return pick_duplicate(grp, lambda x: complete_of(x, t), decisions.get((p, k)))
            res, elig = resolve(p, k, base, round_rows, wsup, eff, marked, dup)
            e = {"rank": k, "id": cid, "parent": x["parent"], "part": x["part"], "breaking_pairs_json": bool(x.get("breaking_S")),
                 "tools": {}, "label_problems": []}
            pr = plain_counted.get(k)
            if pr is None or pr.get("status") != "ok" or pr.get("id") != cid:
                e["label_problems"].append("no counted ok plain row for the pair" if pr is None else
                                           f"counted plain row status {pr.get('status')} / id {str(pr.get('id'))[:12]}")
            else:
                e["plain_start"] = pr.get("start")
                e["breaking_plain"] = bool(pr.get("breaking_S"))
                if e["breaking_plain"] != e["breaking_pairs_json"]:
                    e["label_problems"].append("pairs.json and the counted plain row disagree on breaking in S")
                pf = sorted((pr.get("S") or {}).get("failing") or [])
            for t in TOOLS:
                rr = res[t]
                te = {"problem": rr["problem"], "ambiguous_rerun_rows": rr["ambiguous"], "superseded_because": rr["steps"],
                      "chain": [{"file": c[0], "line": c[1], "start": c[3].get("start"), "round": c[3].get("round") or "vt",
                                 "tools_on": c[3].get("tools_on")} for c in rr["chain"]]}
                if rr["row"]:
                    f_, ln, raw, r = rr["row"]
                    used.add((f_, ln))
                    te.update({"file": f_, "line": ln, "rank": r["rank"], "start": r.get("start"),
                               "round": r.get("round") or "vt", "line_sha256": line_sha(raw),
                               "rerun": any(k.endswith(":flag") for k in rr["step_kinds"]),
                               "after_harness_fault": any(k.endswith(":harness") for k in rr["step_kinds"]),
                               "plain_start": r.get("plain_start"),
                               "machine": r.get("machine"), "cpu_model": (r.get("settings") or {}).get("cpu_model")})
                    if pr is not None and r.get("plain_start") != pr.get("start"):
                        e["label_problems"].append(f"{t} row read the plain run started {r.get('plain_start')}, "
                                                   f"not the counted one ({pr.get('start')})")
                    rf = sorted((r.get("S") or {}).get("failing") or [])
                    if pr is not None and pr.get("status") == "ok" and rf != pf:
                        e["label_problems"].append(f"{t} row's S.failing differs from the counted plain row's")
                    if t == "proviso":
                        mem = r.get("mem") or {}
                        rp = mem.get("record_processes")
                        te["record_processes"] = rp if rp is not None else (r.get("workers") or "not established")
                        te["record_processes_source"] = ("row mem.record_processes" if rp is not None else
                                                         "row workers" if r.get("workers") else "none in the row")
                        te["cpu_set"] = r.get("cpu_set")
                    else:
                        te["testmon_short"] = testmon_short(p, r, plain_all, LC, fs)
                        if not te["testmon_short"].get("checkable"):
                            fam = base if (r.get("round") or "vt") == "vt" else round_rows[r["round"]]
                            g_ = gone_reason(r, fam, te["testmon_short"], LC)
                            te["testmon_short"]["gone"] = g_
                            P["testmon_db_gone"].append({"rank": k, "start": r.get("start"), "round": r.get("round") or "vt",
                                                         **g_})
                    if te["rerun"] and not a.no_flag_check:
                        flag_jobs.append((p, k, t, r, r.get("round") or "vt"))
                e["tools"][t] = te
                if rr["duplicate"]:
                    info = rr["duplicate"]
                    for y in info["not_scored"]:
                        y["marked"] = (y["file"], k, y["start"]) in marked
                    P["duplicates"].append({"rank": k, "tool": t, **info})
                    if info["picked"] is None and t == "testmon":
                        P["testmon_db_gone"].append({"rank": k, "start": None, "round": "?", "kind": "duplicate rows, "
                                                     "no pick", "text": "two rows from the same adjustment; " + info["how"]})
                if rr["problem"]:
                    stop_missing.append(f"{p} rank {k}: {t}: {rr['problem']}")
                if rr["ambiguous"]:
                    warnings.append(f"{p} rank {k}: {t}: more than one rerun row; the earliest is read: {rr['ambiguous']}")
            if e["label_problems"]:
                stop_unsettled.append(f"{p} rank {k}: " + "; ".join(e["label_problems"]))
            e["breaking"] = None if e["label_problems"] else e["breaking_pairs_json"]
            # import-time class (B1's classifier, as import_split.b1_changes applies it): labels only, no tool read
            try:
                names = IS.git(src, "diff", "--name-only", "--no-renames", x["parent"], cid)
                if names.returncode:
                    raise IS.Missing("diff: " + names.stderr.decode(errors="replace")[:120])
                fl = {f: (IS.show(src, x["parent"], f), IS.show(src, cid, f))
                      for f in names.stdout.decode().split() if IS.in_pkg(f, pkg)}
                cl = IS.classify(fl, pkg)
                e["import_time_class"], e["import_time"] = cl["class"], (True if cl["class"] in IS.YES else
                                                                         False if cl["class"] in IS.NO else None)
            except IS.Missing as ex:
                e["import_time_class"], e["import_time"], e["import_time_why"] = "undecided", None, str(ex)
            P["pairs"].append(e)
        in_chain = {(c["file"], c["line"]) for e2 in P["pairs"] for t in TOOLS for c in e2["tools"][t]["chain"]}
        listed = {x["rank"] for x in pj["pairs"]}
        unused = [{"file": f_, "line": i, "start": r.get("start"), "rank": r.get("rank"), "tools_on": r.get("tools_on"),
                   "status": r.get("status")} for f_, i, _, r in base
                  if (f_, i) not in in_chain and r.get("rank") in listed
                  and (r.get("rank"), r.get("start")) not in wsup and (r.get("round") or "vt") == "vt"]
        P["standing_rows_not_read"] = unused
        # entries that stand (not superseded for the tool) in rows that are not the tool's scored row: listed; a row that
        # is the other tool's rerun row carries this tool's entry as a by-product
        sen = []
        for e2 in P["pairs"]:
            for t in TOOLS:
                ch = {(c["file"], c["line"]) for c in e2["tools"][t]["chain"]}
                oth = {(c["file"], c["line"]) for c in e2["tools"][[u for u in TOOLS if u != t][0]]["chain"]}
                for f_, i, _, r in base:
                    if (r.get("rank") != e2["rank"] or (f_, i) in ch or r.get("status") != "ok" or not ran_tool(r, t)
                            or (f_, r["rank"], r.get("start")) in marked
                            or superseded_for(r["rank"], r.get("start"), t, wsup, eff) is not None):
                        continue
                    sen.append({"rank": e2["rank"], "tool": t, "file": f_, "line": i, "start": r.get("start"),
                                "why": "by-product: the row is the other tool's rerun row" if (f_, i) in oth else
                                "other (not the other tool's rerun row)"})
        P["standing_entries_not_read"] = sen
        if any(x["why"].startswith("other") for x in sen):
            warnings.append(f"{p}: standing entries not read that are no other tool's rerun row: "
                            + ", ".join(f"r{x['rank']} {x['tool']} {x['start']}" for x in sen if x["why"].startswith("other")))
        mu = collections.Counter()
        for f, kind in (("more.jsonl", "more"), ("tools-nrek.jsonl", "nrek")):
            g = collections.Counter()
            for _, _, x in read_lines(os.path.join(d, f)):
                if not x or "rank" not in x or x.get("status") not in (None, "ok") or x.get("error"):
                    continue
                g[(x["rank"], kind if kind == "nrek" else str(x.get("tool")) + (f":{x['config']}" if x.get("config") else ""))] += 1
            for (rk, key), c in g.items():
                if c > 1:
                    mu[key] += 1
        P["descriptive_multi"] = dict(mu)
        P["breaking"] = sum(1 for e in P["pairs"] if e["breaking"])
        P["unsettled"] = sum(1 for e in P["pairs"] if e["label_problems"])
        P["import_time_core"] = dict(collections.Counter(e["import_time_class"] for e in P["pairs"] if e["part"] == "core"))
        P["scored_rerun_rows"] = {t: sum(1 for e in P["pairs"] if e["tools"][t].get("rerun")) for t in TOOLS}
        P["record_processes"] = dict(collections.Counter(str(e["tools"]["proviso"].get("record_processes"))
                                                         for e in P["pairs"] if e["tools"]["proviso"].get("file")))
        ts = [e["tools"]["testmon"].get("testmon_short") or {} for e in P["pairs"]]
        P["testmon_short_gt_1pct"] = [e["rank"] for e, s in zip(P["pairs"], ts) if s.get("short_gt_1pct")]
        P["testmon_short_not_checkable"] = [e["rank"] for e, s in zip(P["pairs"], ts)
                                            if e["tools"]["testmon"].get("file") and not s.get("checkable")]
        P["testmon_db_sources"] = dict(collections.Counter(s.get("db_source") or "none" for s in ts))
        doc["projects"][p] = P
        print(f"{p}: {P['n_pairs']} pairs, breaking {P['breaking']}, unsettled {P['unsettled']}, short>1% "
              f"{len(P['testmon_short_gt_1pct'])}, short not checkable {len(P['testmon_short_not_checkable'])}",
              flush=True)
    # ------------------------------------------------------------------------------------------- duplicates
    to_mark = [(p, dd["rank"], dd["tool"], x, dd) for p in projects for dd in doc["projects"][p]["duplicates"]
               if dd["picked"] for x in dd["not_scored"] if not x["marked"]]
    no_pick = [(p, dd) for p in projects for dd in doc["projects"][p]["duplicates"] if not dd["picked"]]
    if a.mark:
        done = set()
        for p, k, t, x, dd in to_mark:
            if (x["file"], k, x["start"]) in done:
                continue
            f = os.path.join(REPO, x["file"])
            with open(f, "rb") as fh:
                fh.seek(0, 2)
                size, last = fh.tell(), b"\n"
                if size:
                    fh.seek(-1, 2)
                    last = fh.read(1)
            tail_nl = last == b"\n"
            m = {"marker": MARK_TEXT, "applies_to": {"rank": k, "start": x["start"]}, "scored": False, "marked_at": now(),
                 "machine": "cloud", "why": MARK_WHY, "scored_row_start": dd["picked"], "how": dd["how"],
                 "evidence": dd["rows"]}
            with open(f, "a", encoding="utf-8") as fh:
                fh.write(("" if tail_nl else "\n") + json.dumps(m) + "\n")
            done.add((x["file"], k, x["start"]))
            print(f"marked: {x['file']}: rank {k} start {x['start']} (line {x['line']}): {MARK_TEXT}; scored "
                  f"{dd['picked']} ({dd['how']})")
        for p, dd in no_pick:
            print(f"NOT marked: {p} rank {dd['rank']}: {dd['how']}")
        print(f"{len(done)} marker lines appended; {len(no_pick)} groups without a pick")
        sys.exit(2 if no_pick else 0)
    stop_dup = [f"{p} rank {k}: {x['file']}:{x['line']} (start {x['start']}) is a duplicate, not scored, and not marked "
                "yet: run --mark first, then the freeze" for p, k, t, x, dd in to_mark]
    # ------------------------------------------------------------------------------------------- second flags
    pre = {}
    if a.checks:
        for p in projects:
            for rec in LC.jl(os.path.join(a.checks, f"{p}.jsonl")):
                if "rank" in rec:
                    pre[(p, rec["rank"], rec.get("start"))] = rec
    todo, got = [], {}
    for p, k, t, r, rnd in flag_jobs:
        if (p, k, r.get("start")) in pre:
            got[(p, k, r.get("start"))] = ("--checks", pre[(p, k, r.get("start"))])
        elif (p, k, r.get("start")) not in {(q, kk, rr.get("start")) for q, kk, _, rr, _ in todo}:
            todo.append((p, k, t, r, rnd))
    if todo:
        print(f"overload check on {len(todo)} rerun rows ({a.jobs} processes)", flush=True)
        import multiprocessing as mp
        with mp.get_context("fork").Pool(a.jobs) as pool:
            for (p, k, t, r, rnd), c in zip(todo, pool.imap(_flag_one, [(p, r, rnd) for p, k, t, r, rnd in todo])):
                got[(p, k, r.get("start"))] = ("b1c_loadcheck.check_row", c)
    second = collections.defaultdict(list)
    for p, k, t, r, rnd in flag_jobs:
        src_, c = got[(p, k, r.get("start"))]
        s = slim_check(c, t)
        s["source"] = src_
        e = next(e for e in doc["projects"][p]["pairs"] if e["rank"] == k)
        e["tools"][t]["second_check"] = s
        if s["flag_reasons"]:
            second[p].append({"rank": k, "tool": t, "start": r.get("start"), "flags": s["flag_reasons"],
                              "kinds_n": s["kinds_n"], "rerun_after": (e["tools"][t]["superseded_because"] or [""])[-1]})
        if s["not_checkable"]:
            warnings.append(f"{p} rank {k}: {t} rerun row not checkable by the overload check: {s['not_checkable']}")
    for p in projects:
        doc["projects"][p]["rows_kept_with_second_flag"] = second.get(p, [])
    # ------------------------------------------------------------------------------------------- files
    for f in sorted(files | set(glob.glob(os.path.join(RES, "loadcheck", "kindA_ref", "*.json")))
                    | {os.path.join(RES, "sqlalchemy_attached_schema.json"), os.path.join(RES, "loguru", "testmon_short.json")}):
        if os.path.exists(f):
            doc["files"][rel(f)] = {"sha256": sha_file(f), "bytes": os.path.getsize(f),
                                    "read_by": "score" if f in files else "freeze"}
    for f in ("b1c_freeze_20261224.py", "b1c_loadcheck.py", "b1c.py", "b1.py", "import_split.py", "stats_ab.py"):
        q = os.path.join(REPO, f) if f != "b1c_freeze_20261224.py" else os.path.abspath(__file__)
        if os.path.exists(q):
            doc["files"]["code:" + f] = {"sha256": sha_file(q), "bytes": os.path.getsize(q), "read_by": "code"}
    if not a.no_db_hash:
        for p in projects:
            for e in doc["projects"][p]["pairs"]:
                s = e["tools"]["testmon"].get("testmon_short") or {}
                if s.get("db"):
                    f = s["db"].replace("WORK/", WORK + "/", 1)
                    s["db_sha256"], s["db_bytes"] = sha_file(f), os.path.getsize(f)
    n = sum(P["n_pairs"] for P in doc["projects"].values())
    doc["stop_check"] = {"pairs": n, "expected": EXPECTED_PAIRS, "missing_scored_row": stop_missing,
                         "unsettled_label": stop_unsettled, "duplicates_not_marked": stop_dup, "warnings": warnings,
                         "passes": not stop_missing and not stop_unsettled and not stop_dup}
    write(doc, a.md, a.json)
    print(json.dumps({"pairs": n, "expected": EXPECTED_PAIRS, "missing": len(stop_missing),
                      "unsettled": len(stop_unsettled), "duplicates_not_marked": len(stop_dup), "warnings": len(warnings),
                      "passes": doc["stop_check"]["passes"]}))
    if not doc["stop_check"]["passes"]:
        for x in stop_missing + stop_unsettled + stop_dup:
            print("STOP:", x)
        sys.exit(2)


def write(doc, md, js):
    os.makedirs(os.path.dirname(os.path.abspath(js)), exist_ok=True)
    json.dump(doc, open(js + ".new", "w"), indent=1, default=str)
    os.replace(js + ".new", js)
    sc = doc["stop_check"]
    L = ["# B1c freeze of the scored rows (24 December 2026)", "",
         f"Written {doc['written']} by `research/v2/b1c_freeze_20261224.py` (numbers: `{os.path.basename(js)}`). "
         "Step 1 of the user's GO for B1c scoring (24 Dec). **No comparison between tools is in this file**: no "
         "outcome, no complete count, no share. Row rule: " + doc["rule"] + ": per pair and tool the first-round step-4 "
         "row (tools.jsonl) unless that tool's entry was superseded (tools_superseded.jsonl, whole row; "
         "tools_pertool.jsonl, one tool), then the rerun row that replaced it (tools.jsonl, or the round named by "
         "replaced_by_round); comparison rounds (tools-cmp40*.jsonl) never; marker lines skipped.", "",
         f"**Stop check: {'passes' if sc['passes'] else 'FAILS'}.** Pairs {sc['pairs']} (expected {sc['expected']}); "
         f"pairs without a scored row for ValueRTS or testmon: {len(sc['missing_scored_row'])}; unsettled breaking "
         f"labels: {len(sc['unsettled_label'])}; non-scored duplicate rows not yet marked: "
         f"{len(sc['duplicates_not_marked'])}.", ""]
    for x in sc["missing_scored_row"] + sc["unsettled_label"] + sc["duplicates_not_marked"]:
        L.append(f"- STOP: {x}")
    if sc["warnings"]:
        L += ["", "Warnings (not stop conditions):", ""] + [f"- {w}" for w in sc["warnings"]]
    L += ["", "## Per project", "",
          "| project | pairs | core / extension | breaking in S | unsettled | core import-time (only + both) | scored rerun rows "
          "ValueRTS / testmon | rows kept with a second flag | testmon short > 1% | short not checkable | ValueRTS "
          "recording processes (rows) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for p, P in doc["projects"].items():
        it = P["import_time_core"]
        L.append(f"| {p} | {P['n_pairs']} | {P['core']} / {P['extension']} | {P['breaking']} | {P['unsettled']} | "
                 f"{it.get('import-time only', 0) + it.get('both', 0)} of {P['core']} | {P['scored_rerun_rows']['proviso']} / "
                 f"{P['scored_rerun_rows']['testmon']} | {len(P['rows_kept_with_second_flag'])} | "
                 f"{len(P['testmon_short_gt_1pct'])} | {len(P['testmon_short_not_checkable'])} | "
                 + ", ".join(f"{k}: {v}" for k, v in sorted(P["record_processes"].items())) + " |")
    tot = lambda k: sum(P[k] if isinstance(P[k], int) else len(P[k]) for P in doc["projects"].values())  # noqa: E731
    L += [f"| all | {tot('n_pairs')} | {tot('core')} / {tot('extension')} | {tot('breaking')} | {tot('unsettled')} | | | "
          f"{tot('rows_kept_with_second_flag')} | {tot('testmon_short_gt_1pct')} | {tot('testmon_short_not_checkable')} | |", ""]
    L += ["## Rows kept with a second flag", "",
          "Scored rerun rows that B1's overload check (b1c_loadcheck.check_row) flags again for the scored tool (kinds B, "
          "C; testmon also short by more than 1%). Kept as recorded (B1C_PREREG.md, \"Reruns at most once\").", "",
          "| project | rank | tool | row start | flags | kinds B / C | rerun after |", "|---|---|---|---|---|---|---|"]
    for p, P in doc["projects"].items():
        for x in P["rows_kept_with_second_flag"]:
            L.append(f"| {p} | {x['rank']} | {'ValueRTS' if x['tool'] == 'proviso' else 'testmon'} | {x['start']} | "
                     f"{', '.join(x['flags'])} | {x['kinds_n'].get('B')} / {x['kinds_n'].get('C')} | "
                     f"{x['rerun_after'][:120]} |")
    L += ["", "## testmon recordings short by more than 1%", "",
          "Tests with a database entry against the plain run's tests at the parent, the plain run's skips not counted "
          "(b1c_loadcheck's rule of 24 Dec), on each scored testmon row's own database. These pairs leave the declared "
          "sensitivity analysis.", "", "| project | rank | row start | round | plain-run tests | with an entry | missing "
          "(not skipped) | share |", "|---|---|---|---|---|---|---|---|"]
    for p, P in doc["projects"].items():
        for e in P["pairs"]:
            s, te = e["tools"]["testmon"].get("testmon_short") or {}, e["tools"]["testmon"]
            if s.get("short_gt_1pct"):
                L.append(f"| {p} | {e['rank']} | {te.get('start')} | {te.get('round')} | {s['plain_tests']} | {s['entries']} | "
                         f"{s['short_not_skipped_n']} | {100 * s['short_not_skipped_frac']:.2f}% |")
    L += ["", "Database used per scored testmon row (source): " + "; ".join(
        f"{p}: " + ", ".join(f"{k} {v}" for k, v in sorted(P["testmon_db_sources"].items()))
        for p, P in doc["projects"].items())]
    gone = [(p, x) for p, P in doc["projects"].items() for x in P["testmon_db_gone"]]
    kinds = collections.Counter(x["kind"] for _, x in gone)
    L += ["", "### Short status unknown: the database is gone", "",
          f"{len(gone)} scored testmon rows (B1C_PREREG.md 6d43fe4a1, item 1: H1 and H2 on all pairs unaffected; the "
          "sensitivity analysis is reported (a) with these counted as not short, (b) with these left out together with "
          "the known short ones). Reasons: " + "; ".join(f"{k} {v}" for k, v in sorted(kinds.items())) + ". Per project: "
          + "; ".join(f"{p} {n}" for p, n in collections.Counter(p for p, _ in gone).items()) + ".", "",
          "| project | rank | row start | round | why the database is gone |", "|---|---|---|---|---|"]
    for p, x in gone:
        L.append(f"| {p} | {x['rank']} | {x['start'] or '–'} | {x['round']} | {x['text']} |")
    dups = [(p, x) for p, P in doc["projects"].items() for x in P["duplicates"]]
    L += ["", "## Rows from the same adjustment (duplicates)", "",
          "General rule (user, 24 Dec 2026 ~14:50Z; B1C_PREREG.md 6d43fe4a1, item 2): where a pair has two rows from the "
          "same adjustment, the earliest complete one is scored (complete: every test of the plain run recorded; testmon "
          "by the 24 Dec check on the row's own database); a row whose completeness cannot be shown from stored evidence is "
          "passed over and the earliest row shown complete is scored (fallback, user, 24 Dec; B1C_PREREG.md f6dad3a58). The other row gets a marker "
          "line \"duplicate, not scored\" in its row file (`--mark`, before this freeze). Rows from one step of a row's "
          "supersession chain, same file, round and tools_on.", ""]
    if not dups:
        L.append("None.")
    else:
        L += ["| project | rank | tool | rows (start: complete; evidence) | scored | how | not scored (marked) |",
              "|---|---|---|---|---|---|---|"]
        for p, x in dups:
            L.append(f"| {p} | {x['rank']} | {'ValueRTS' if x['tool'] == 'proviso' else 'testmon'} | "
                     + "<br>".join(f"{os.path.basename(y['file'])}:{y['line']} {y['start']}: {y['complete']}; "
                                   f"{y['evidence'][:220]}" for y in x["rows"])
                     + f" | {x['picked'] or 'NO PICK'} | {x['how']} | "
                     + ", ".join(f"{y['start']} ({'marked' if y['marked'] else 'not yet'})" for y in x["not_scored"]) + " |")
    mk = [(p, x) for p, P in doc["projects"].items() for x in P["markers_read"]]
    if mk:
        L += ["", "Marker lines read (rows never scored): " + "; ".join(
            f"{p} {os.path.basename(x['file'])}:{x['line']} rank {x.get('rank')} start {x.get('start')} (scored instead: "
            f"{x.get('scored_row_start')}; {x.get('how')}; evidence: " + " / ".join(
                f"{y.get('start')}: complete {y.get('complete')}, {str(y.get('evidence'))[:200]}" for y in x.get("evidence") or [])
            + ")" for p, x in mk)]
    bp = {p: P.get("standing_entries_not_read") or [] for p, P in doc["projects"].items()}
    if any(bp.values()):
        L += ["", "Standing entries not read (not duplicates): a later row of the pair that is the rerun row read for "
              "the other tool also carries this tool's entry, a by-product of that rerun; the tool's first-round entry "
              "stands. " + "; ".join(f"{p} " + ", ".join(f"r{x['rank']} {x['tool']} {x['start']}" for x in v)
                                     for p, v in bp.items() if v)]
    dd = {p: P.get("descriptive_multi") for p, P in doc["projects"].items() if P.get("descriptive_multi")}
    if dd:
        L += ["", "Descriptive rows (more.jsonl, tools-nrek.jsonl) with more than one ok row for a pair and tool "
              "(the score reads the last row of the pair in the frozen prefix; not H1/H2): " + "; ".join(
                  f"{p}: " + ", ".join(f"{k} {v}" for k, v in sorted(x.items())) for p, x in dd.items())]
    L += ["", "## Scored rows", "", "Per pair: part, breaking in S, import-time class (B1's classifier), and per tool the "
          "row read (file:line, start; `*` a rerun row) and ValueRTS's recording processes.", "",
          "| project | rank | part | breaking | import-time class | ValueRTS row | processes | testmon row |",
          "|---|---|---|---|---|---|---|---|"]
    for p, P in doc["projects"].items():
        for e in P["pairs"]:
            v, t = e["tools"]["proviso"], e["tools"]["testmon"]
            fmt = lambda x: "—" if not x.get("file") else (f"{os.path.basename(x['file'])}:{x['line']} {x['start']}"  # noqa: E731
                                                          + (" *" if x.get("rerun") else ""))
            L.append(f"| {p} | {e['rank']} | {e['part']} | {'yes' if e['breaking'] else ('no' if e['breaking'] is False else '?')} | "
                     f"{e['import_time_class']} | {fmt(v)} | {v.get('record_processes', '—')} | {fmt(t)} |")
    L += ["", "## Files", "", "| file | bytes | sha256 | read by |", "|---|---|---|---|"]
    for f, x in doc["files"].items():
        L.append(f"| {f} | {x['bytes']:,} | `{x['sha256']}` | {x['read_by']} |")
    open(md + ".new", "w").write("\n".join(L) + "\n")
    os.replace(md + ".new", md)
    print(md)
    print(js)


if __name__ == "__main__":
    main()
