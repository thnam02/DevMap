"""visible.py (user, 2026-12-03): the "visible" scoring rule, beside the original one. Re-score only: nothing is rerun and
no stored row is replaced; each tool's entry gets `missed_visible` beside `missed`, and each scenario `visible_rule`
(the rule's id and, per tool, how its file-level misses were decided).

Rule ("visible"): a file-level failure (a failing entry without "::": the test file fails to import or collect in the
changed state) is caught by a tool when the tool's own run of its selection shows the error:
  ValueRTS (and its variants), traditional, TDAD: at least one selected test id of that file (TDAD: base id), in the
    selection before the cut to the universe where it is stored (the pair's <scenario>_selections.json); else as scored.
  NameRTS, EkstaP: the file is among the selected files (stored selection; else as scored).
  testmon: the file was collected by testmon in its selection run (among that run's collection errors or its items),
    not ignored as stable: from the run itself (`testmon_collect_errors` in the selections side file and
    `collect_errors` on testmon's entry, stored from 2026-12-03 on) or, for earlier rows, from testmon_file_level.py's
    re-run of that selection (stored testmondata, collection only: <work>/tmfl/); else as scored.
A failing test id (with "::") is scored as before, and so is every entry the original rule catches (the tool selected a
universe test of that file, and running it imports the file).

  visible.py annotate [--groups "B1,B1 redo,B1b,B1b redo,held-out"] [--projects a,b] [--dry]
        add the fields to the stored rows (rewritten in place, atomically, every existing field unchanged and checked;
        a rows file whose project is still running is skipped: sqlalchemy and xarray are done after each ends)
  visible.py pending   file-level entries testmon misses with no evidence of its collection yet (to derive)
  visible.py write     results/SCORING_VISIBLE.md"""
from __future__ import annotations

import collections
import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
RULE_ID = "visible/2026-12-03"
FILE_TOOLS = ("namerts", "ekstap")
RESCORED = ("re-scored", "redone from the new map")


def _file(n):
    return n.split("::", 1)[0]


def _jl(p, d=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError, TypeError):
        return d


# ------------------------------------------------------------------------------------------------ the rule

def tm_from_run(raw, entry=None):
    """testmon's collection in its selection run, when the run stored it: f -> True (collected) / False (not)."""
    errs = (raw or {}).get("testmon_collect_errors")
    if errs is None:
        errs = (entry or {}).get("collect_errors")
    if errs is None:
        return None
    seen = {_file(n) for n in errs} | {_file(n) for n in ((raw or {}).get("testmon") or [])}
    return lambda f: f in seen


def b3_missed_visible(r, t):
    """(user, 2026-12-09) A B3 case, tool t: its missed failing tests under the visible rule, from the tool's
    `missed_visible`, when the case's collection failure is not session-level (a session-level failure is scored in the
    row's `b3` summary already: session_visible). None when the row's stored `b3` summary is the score (made from
    `missed`, which is the same as the visible rule wherever no test file fails to import or collect)."""
    A = r.get("A") or {}
    s = (r.get("b3") or {}).get(t) or {}
    v = (A.get("tools") or {}).get(t) or {}
    if A.get("failing") and r.get("collect_failure") != "session" and "missed_visible" in v and "shows_error" not in s:
        return list(v["missed_visible"])
    return None


def file_seen(tool, f, raw, tm=None):
    """True when the tool's own run of its selection shows file f's error, False when it does not, None when the
    stored data cannot tell (the entry is then scored as before)."""
    if tool == "testmon":
        return None if tm is None else tm(f)
    if raw is None or tool not in raw:
        return None
    sel = raw[tool]
    if sel is None:   # the full suite
        return True
    if tool in FILE_TOOLS:
        return f in set(sel)
    return any(_file(n) == f for n in sel)


def annotate_sc(sc, raw_for, tm=None):
    """Add `missed_visible` to every tool entry of a scenario dict (and `visible_rule`). raw_for(tool): that tool's
    stored selection side file (dict) or None; tm: testmon's collection (f -> bool | None) or None."""
    tools = (sc or {}).get("tools")
    if not isinstance(tools, dict):
        return False
    basis = {}
    for t, e in tools.items():
        if not isinstance(e, dict) or "missed" not in e:
            continue
        mv = []
        for x in e.get("missed") or []:
            if "::" in x:
                mv.append(x)
                continue
            seen = file_seen(t, x, raw_for(t), tm)
            b = basis.setdefault(t, {"file_level_missed": 0, "seen": [], "not_seen": [], "as_scored": []})
            b["file_level_missed"] += 1
            if seen is None:
                b["as_scored"].append(x)
                mv.append(x)
            elif seen:
                b["seen"].append(x)
            else:
                b["not_seen"].append(x)
                mv.append(x)
        e["missed_visible"] = mv
    sc["visible_rule"] = {"rule": RULE_ID, **({"file_level": basis} if basis else {})}
    return True


def annotate_new(sc, raw):
    """For a scenario just scored by a run (b1.scenario, b1b.run_instance): its own side-file selections."""
    try:
        annotate_sc(sc, lambda t: raw, tm_from_run(raw, ((sc.get("tools") or {}).get("testmon") or {})))
    except Exception as e:  # noqa: BLE001  (never let the extra fields break a pair)
        sc["visible_rule"] = {"rule": RULE_ID, "error": repr(e)[:300]}


def annotate_redo(sc, raw_redo, raw_orig, tmkey=None):
    """For a ValueRTS-only redo scenario: tools re-scored there use the redo's selections, kept tools the original.
    tmkey: (project | "b1b", id) of an earlier re-run of testmon's selection, when the run itself kept no record."""
    st = sc.get("rescore_status") or {}
    try:
        def raw_for(t):
            return raw_redo if st.get(t, "re-scored") in RESCORED else raw_orig
        tm_raw = raw_for("testmon")
        annotate_sc(sc, raw_for, tm_from_run(tm_raw, (sc.get("tools") or {}).get("testmon")) or _tm_from_tmfl(tmkey))
    except Exception as e:  # noqa: BLE001
        sc["visible_rule"] = {"rule": RULE_ID, "error": repr(e)[:300]}


# ------------------------------------------------------------------------------------------------ stored rows

def _tm_from_tmfl(key):
    """Earlier rows: testmon_file_level.py's re-run of the pair's selection (<work>/tmfl/<project|b1b>/<id>.json)."""
    if not key:
        return None
    r = _jl(os.path.join(W, "tmfl", key[0], key[1] + ".json"))
    if not r or "files" not in r:
        return None
    files = r["files"]
    return lambda f: (None if f not in files else
                      bool(files[f].get("testmon_reports_error") or files[f].get("testmon_collected_from_file")))


def sources():
    """[(group, project-or-None, rows path)]"""
    out = []
    for p in sorted(glob.glob(f"{RES}/b1/*/rows.w*.jsonl")):
        out.append(("B1", os.path.relpath(p, RES).split("/")[1], p))
    for p in sorted(glob.glob(f"{RES}/b1/*/valuerts-*/rows.jsonl")):
        out.append(("B1 redo", os.path.relpath(p, RES).split("/")[1], p))
    for p in sorted(glob.glob(f"{RES}/b1b/rows.w*.jsonl")):
        out.append(("B1b", None, p))
    for p in sorted(glob.glob(f"{RES}/b1b/valuerts-*/rows.jsonl")):
        out.append(("B1b redo", None, p))
    for p in sorted(glob.glob(f"{RES}/heldout/*/rows.w*.jsonl")):
        out.append(("held-out", os.path.relpath(p, RES).split("/")[1], p))
    return out


def pair_dir(group, proj, r):
    if group in ("B1b", "B1b redo"):
        return os.path.join(W, f"b1b-{r['repo']}", "b1b", r["id"])
    if group == "held-out":
        return os.path.join(W, proj, "b1", r["id"][:12])
    return os.path.join(W, proj, "b1", r["id"][:12])


def _raw_orig(d, sc, r):
    ref = ((r.get(sc) or {}).get("selections") or {}).get("file")
    if ref and "valuerts-" not in ref and os.path.exists(os.path.join(W, ref)):
        return _jl(os.path.join(W, ref))
    return _jl(os.path.join(d, f"{sc}_selections.json"))


def annotate_row(group, proj, path, r):
    if r.get("status") not in (None, "ok"):
        return False
    d = pair_dir(group, proj, r)
    key = ("b1b", r["id"]) if group.startswith("B1b") else (proj, r["id"][:12])
    changed = False
    for sc in ("S", "F", "R"):
        s = r.get(sc)
        if not isinstance(s, dict) or not isinstance(s.get("tools"), dict):
            continue
        orig = _raw_orig(d, sc, r)
        if "redo" in group:
            tag = path.split("/valuerts-")[1].split("/")[0]
            redo = _jl(os.path.join(d, f"valuerts-{tag}", f"{sc}_selections.json"))
            st = s.get("rescore_status") or {}
            raw_for = lambda t, redo=redo, orig=orig, st=st: redo if st.get(t, "re-scored") in RESCORED else orig
        else:
            raw_for = lambda t, orig=orig: orig
        tm_raw = raw_for("testmon")
        tm = tm_from_run(tm_raw, (s["tools"].get("testmon") or {})) or _tm_from_tmfl(key)
        changed |= annotate_sc(s, raw_for, tm)
    return changed


def _strip(o):
    """A row without the fields this module adds (to check that nothing else changed)."""
    o = json.loads(json.dumps(o))
    for sc in ("S", "F", "R"):
        s = o.get(sc)
        if isinstance(s, dict):
            s.pop("visible_rule", None)
            for e in (s.get("tools") or {}).values():
                if isinstance(e, dict):
                    e.pop("missed_visible", None)
    return o


def _running():
    """Projects whose rows are being written now (b1.py PROJECT / b1b.py / valuerts_only.py processes)."""
    out = set()
    try:
        ps = subprocess.run(["ps", "-eo", "args"], capture_output=True, text=True).stdout.splitlines()
    except OSError:
        return out
    for a in ps:
        if "research/v2/b1.py " in a:
            parts = a.split("research/v2/b1.py ", 1)[1].split()
            if parts:
                out.add(("B1", parts[0]))
        if "b1b.py" in a and "report" not in a:
            out.add(("B1b", None))
        if "valuerts_only.py" in a:
            out.add(("redo", None))
    return out


def _open_by_other(path):
    real = os.path.realpath(path)
    for fd in glob.glob("/proc/[0-9]*/fd/*"):
        try:
            if os.readlink(fd) == real and not fd.startswith(f"/proc/{os.getpid()}/"):
                return True
        except OSError:
            pass
    return False


def annotate(groups=None, projects=None, dry=False):
    run = _running()
    report = []
    for g, proj, path in sources():
        if groups and g not in groups:
            continue
        if projects and proj not in projects:
            continue
        if ("B1", proj) in run or (g in ("B1b",) and ("B1b", None) in run) or ("redo" in g and ("redo", None) in run):
            report.append((g, proj, path, "skipped: still being written"))
            continue
        lines = open(path).read().splitlines()
        out, n_rows, n_changed = [], 0, 0
        for line in lines:
            if not line.strip():
                out.append(line)
                continue
            try:
                r = json.loads(line)
            except ValueError:
                out.append(line)
                continue
            before = json.loads(line)
            n_rows += 1
            if annotate_row(g, proj, path, r):
                if _strip(r) != _strip(before):
                    raise SystemExit(f"{path}: a field other than the added ones changed in {r.get('id')}")
                new = json.dumps(r)
                n_changed += new != line
                out.append(new)
            else:
                out.append(line)
        if n_changed and not dry:
            if _open_by_other(path):
                report.append((g, proj, path, "skipped: open by another process"))
                continue
            tmp = path + ".visible-tmp"
            open(tmp, "w").write("\n".join(out) + ("\n" if lines else ""))
            if [json.loads(x) for x in open(tmp).read().splitlines() if x.strip()].__len__() != n_rows:
                os.remove(tmp)
                raise SystemExit(f"{path}: row count changed")
            os.replace(tmp, path)
        report.append((g, proj, path, f"{n_rows} rows, {n_changed} changed" + (" (dry)" if dry else "")))
    for x in report:
        print(*x)
    return report


# ------------------------------------------------------------------------------------------------ report

GROUP_KIND = {"B1": "b1", "B1 redo": "b1", "B1b": "b1b", "B1b redo": "b1b", "held-out": "heldout"}


def counts(entries, kind_proj):
    """entries: [(row, tool entry, failing)] of breaking scenario-pairs -> {(a|b|c): (pairs with a miss, tests missed)}.
    a: the original rule; b: visible; c: visible with the pair's order-dependent tests excluded (orderdep.py)."""
    try:
        import orderdep as OD
        wo = lambda r, m: OD.missed_wo(kind_proj[0], kind_proj[1] or r.get("repo"), r["id"], m)
    except ImportError:
        wo = lambda r, m: m
    a = [e.get("missed") or [] for _, e in entries]
    b = [e.get("missed_visible", e.get("missed")) or [] for _, e in entries]
    c = [wo(r, e.get("missed_visible", e.get("missed")) or []) for r, e in entries]
    pend = sum(1 for _, e in entries if "missed_visible" not in e)
    return {"a": (sum(bool(x) for x in a), sum(map(len, a))), "b": (sum(bool(x) for x in b), sum(map(len, b))),
            "c": (sum(bool(x) for x in c), sum(map(len, c))), "pending": pend}


def cell(entries, kind_proj, which):
    c = counts(entries, kind_proj)
    s = f"{c[which][0]} / {c[which][1]}"
    return s + (f" ({c['pending']} not yet re-scored)" if c["pending"] and which != "a" else "")


def report_cells(breaking, sc, t, kind, proj):
    """(visible, visible with order-dependent tests excluded) cells for a report table: breaking scenario-pairs of one
    tool -> "pairs with a miss / tests missed" each (b1.report, b1b.report)."""
    ents = [(r, r[sc]["tools"][t]) for r in breaking]
    return cell(ents, (kind, proj), "b"), cell(ents, (kind, proj), "c")


TOOLS = ["proviso", "proviso-v2.3.2", "traditional", "testmon", "namerts", "ekstap", "tdad"]
LABEL = {"proviso": "ValueRTS (the row's version)", "traditional": "traditional", "testmon": "testmon",
         "namerts": "NameRTS", "ekstap": "EkstaP", "tdad": "TDAD", "proviso-v2.3.2": "ValueRTS v2.3.2 (whole-file re-score)"}


def _bench():
    """{group: {project: {scenario: [rows counted as the benchmark's report counts them]}}}"""
    import b1
    import b1b as B
    import vo_report as VO
    out = collections.OrderedDict()
    g = out.setdefault("B1", collections.OrderedDict())
    for p in VO.B1_ORDER:
        rs =[r for r in b1.rows(p, any_version=True).values() if r.get("status") == "ok"] \
            if os.path.isdir(os.path.join(RES, "b1", p)) else []
        if rs:
            g[p] = {sc: [r for r in rs if sc in r and not r[sc].get("timeout")] for sc in ("S", "F")}
    g = out.setdefault("B1 redo", collections.OrderedDict())
    for p in VO.B1_ORDER:
        rs = list(VO._rows([os.path.join(RES, "b1", p, f"valuerts-{VO.TAG}", "rows.jsonl")]).values())
        if rs:
            g[p] = {sc: [r for r in rs if isinstance(r.get(sc), dict) and "tools" in r[sc]] for sc in ("S", "F")}
    g = out.setdefault("B1b", collections.OrderedDict())
    for r in (B.counted(x) for x in B.rows().values()):
        if r.get("status") == "ok" and "tools" in r.get("R", {}) and (r.get("inclusion") or B.inclusion(r))["included"]:
            g.setdefault(r["repo"], {"R": []})["R"].append(r)
    g = out.setdefault("B1b redo", collections.OrderedDict())
    inc = VO._b1b_inclusion()   # (user, 2026-12-17, audit A4) the included instances, as VALUERTS_V25.md counts them
    for r in VO._rows([os.path.join(RES, "b1b", f"valuerts-{VO.TAG}", "rows.jsonl")]).values():
        if isinstance(r.get("R"), dict) and "tools" in r["R"] and inc.get(r["id"], (False, ""))[0]:
            g.setdefault(r["repo"], {"R": []})["R"].append(r)
    g = out.setdefault("held-out", collections.OrderedDict())
    # (user, 2026-12-17, audit A3) the held-out rows are at results/heldout/b1/<project>/rows.w*.jsonl (the earlier glob,
    # results/heldout/*/rows.w*.jsonl, matched none); the last row of an id counts, as in b1.rows
    for d in sorted(glob.glob(f"{RES}/heldout/b1/*/")):
        proj = os.path.basename(d.rstrip("/"))
        last = {}
        for p in sorted(glob.glob(os.path.join(d, "rows.w*.jsonl"))):
            for l in open(p):
                if l.strip():
                    r = json.loads(l)
                    last[r["id"]] = r
        rs = [r for r in last.values() if r.get("status") == "ok"]
        if rs:
            g[proj] = {sc: [r for r in rs if sc in r and not r[sc].get("timeout")] for sc in ("S", "F")}
    return out


def _b3_section():
    """(user, 2026-12-17, audit A3) B3 under both rules, case-level as results/b3/report.md scores it."""
    import b3 as B3
    rep = [r for r in B3.rows().values() if r.get("status") == "ok" and r.get("reproduced")
           and (r.get("inclusion") or {}).get("included")]
    L = ["## B3", "",
         "Counted cases as results/b3/report.md counts them: status ok, reproduced, included by the inclusion rule. Each "
         "tool over the counted cases where it has a result (as the report's per-tool table; its three main tables keep "
         "only the cases where every tool has one). Each cell: cases with a missed failure / cases. (a) the original "
         "rule: the row's stored summary (`b3`, from `missed`). (b) the visible rule: b3.py's view (`missed_visible`; a "
         "session-level case is scored the same way under both). (c) (b) with the case's order-dependent tests left out "
         "(a case whose broken tests are all order-dependent is left out of (c)).", "",
         "| Repository | Tool | Counted cases | (a) original | (b) visible | (c) visible, order-dependent excluded |",
         "|---|---|---|---|---|---|"]
    tot = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for repo in sorted({r["repo"] for r in rep}):
        rr = [r for r in rep if r["repo"] == repo]
        views = {r["id"]: {**r, "b3": B3._vis_view(r)} for r in rr}
        for t in B3.TOOLS:
            cs = [r for r in rr if t in (r.get("b3") or {})]
            if not cs:
                continue
            a = sum(1 for r in cs if not r["b3"][t].get("all_broken_selected"))
            b = sum(1 for r in cs if not views[r["id"]]["b3"][t].get("all_broken_selected"))
            wo = [B3._all_wo_od(views[r["id"]], t) for r in cs]
            c, cn = sum(1 for x in wo if x is False), sum(1 for x in wo if x is not None)
            for i, v in enumerate((len(cs), a, b, c, cn)):
                tot[t][i] += v
            L.append(f"| {repo} | {t} | {len(cs)} | {a} / {len(cs)} | {b} / {len(cs)} | {c} / {cn} |")
    L += ["", "Total, B3:", "", "| Tool | Counted cases | (a) original | (b) visible | (c) visible, order-dependent excluded |",
          "|---|---|---|---|---|"]
    for t in B3.TOOLS:
        if t in tot:
            n, a, b, c, cn = tot[t]
            L.append(f"| {t} | {n} | {a} / {n} | {b} / {n} | {c} / {cn} |")
    return L + [""]


def _entries(rs, sc, t):
    ok = [r for r in rs if isinstance(r[sc]["tools"].get(t), dict) and "error" not in r[sc]["tools"][t]
          and not r[sc]["tools"][t].get("did_not_run")]
    return [(r, r[sc]["tools"][t]) for r in ok if r[sc].get("failing")], len(ok)


def write():
    B = _bench()
    L = ["# Scoring: the original rule and the visible rule, every tool", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/visible.py write`. Re-score only: "
         "nothing is rerun and no stored row is replaced; the visible rule's result is stored beside the original "
         "(`missed_visible` on each tool's entry, `visible_rule` on each scenario).", "",
         "**(a) Original rule** (`rts.missed`): a failing test file (a file that fails to import or collect in the "
         "changed state) is caught when the tool's scored set, cut to the universe, holds a test of that file.", "",
         "**(b) Visible rule**: a file-level failure is caught when the tool's own run of its selection shows the error. "
         "ValueRTS, traditional, TDAD: at least one selected test id of that file, before the cut to the universe where "
         "the selection is stored (the pair's side file), else as scored. NameRTS, EkstaP: the file is selected. "
         "testmon: the file was collected by testmon in its selection run (among that run's collection errors or items), "
         "not ignored as stable; from the run itself for rows written from 2026-12-03 on, for earlier rows from a re-run "
         "of the same selection on the pair's stored testmondata, collection only (TESTMON_FILE_LEVEL.md). A failing "
         "test id is scored as before.", "",
         "**(c)** (b) with the pair's order-dependent failing tests excluded (ORDER_DEPENDENT.md).", "",
         "Each cell: breaking pairs with a missed failure / failing tests missed. Rows are counted as each benchmark's "
         "own report counts them: B1 every ok pair (report.md); the B1 redo and B1b redo the ValueRTS-only redo's "
         "v2.5.1 rows (VALUERTS_V25.md; B1b: the instances the inclusion rule keeps, from 2026-12-17); B1b the instances the inclusion rule keeps (b1b/report.md); held-out every ok "
         "pair of results/heldout/b1/<project>/ (heldout/b1/report.md); B3 in its own section, case-level as "
         "b3/report.md scores it. Held-out and B3 rows carry the fields from the start; before 2026-12-17 this file "
         "had neither (audit A3). \"not yet re-scored\": rows of a "
         "project still running (sqlalchemy, xarray), annotated when it ends; until then counted under (a).", ""]
    tot = collections.defaultdict(lambda: collections.defaultdict(list))
    for grp, projs in B.items():
        if not projs:
            continue
        kind = GROUP_KIND[grp]
        L += [f"## {grp}", ""]
        scs = ("R",) if grp.startswith("B1b") else ("S", "F")
        for sc in scs:
            L += [f"### Scenario {sc}", "",
                  "| Project | Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |",
                  "|---|---|---|---|---|---|"]
            for proj, by in projs.items():
                rs = by.get(sc) or []
                for t in TOOLS:
                    ents, n = _entries(rs, sc, t)
                    if not n:
                        continue
                    kp = (kind, None if grp.startswith("B1b") else proj)
                    tot[(grp, sc)][t].append((kp, ents))
                    L.append(f"| {proj} | {LABEL[t]} | {len(ents)} | {cell(ents, kp, 'a')} | {cell(ents, kp, 'b')} | "
                             f"{cell(ents, kp, 'c')} |")
            L += ["", f"Total, {grp} scenario {sc}:", "",
                  "| Tool | Breaking pairs | (a) original | (b) visible | (c) visible, order-dependent excluded |",
                  "|---|---|---|---|---|"]
            for t in TOOLS:
                parts = tot[(grp, sc)].get(t) or []
                if not parts:
                    continue
                cs = [counts(e, kp) for kp, e in parts]
                s = lambda k: f"{sum(c[k][0] for c in cs)} / {sum(c[k][1] for c in cs)}"
                pend = sum(c["pending"] for c in cs)
                L.append(f"| {LABEL[t]} | {sum(len(e) for _, e in parts)} | {s('a')} | {s('b')}"
                         + (f" ({pend} not yet re-scored)" if pend else "") + f" | {s('c')} |")
            L.append("")
    L += _b3_section()
    # how the file-level misses were decided
    L += ["## How each file-level miss was decided", "",
          "Per group and tool, over the counted rows: file-level failures the original rule counts as missed, of them "
          "shown by the tool's own run (caught under the visible rule), not shown (missed under both), and decided as "
          "scored for want of stored data (no selection before the cut kept; testmon: no record of its collection).", "",
          "| Group | Tool | File-level missed (a) | Shown by the run | Not shown | As scored (no data) | Entries as scored |",
          "|---|---|---|---|---|---|---|"]
    for grp, projs in B.items():
        agg = collections.defaultdict(lambda: {"n": 0, "seen": 0, "not": 0, "as": []})
        for proj, by in projs.items():
            for sc, rs in by.items():
                for r in rs:
                    for t, b in ((r[sc].get("visible_rule") or {}).get("file_level") or {}).items():
                        a = agg[t]
                        a["n"] += b["file_level_missed"]
                        a["seen"] += len(b["seen"])
                        a["not"] += len(b["not_seen"])
                        a["as"] += [f"{r['id'][:12] if not grp.startswith('B1b') else r['id']} {x}" for x in b["as_scored"]]
        for t in TOOLS + ["proviso-v2.3.2"]:
            a = agg.get(t)
            if a and a["n"]:
                L.append(f"| {grp} | {LABEL.get(t, t)} | {a['n']} | {a['seen']} | {a['not']} | {len(a['as'])} | "
                         + (", ".join(a["as"][:6]) + (f" and {len(a['as']) - 6} more" if len(a["as"]) > 6 else "")) + " |")
    L.append("")
    p = os.path.join(RES, "SCORING_VISIBLE.md")
    open(p, "w").write("\n".join(L) + "\n")
    print(p)


def pending():
    """File-level entries testmon misses (original rule) whose collection is not known yet: (group, project, id)."""
    out = collections.Counter()
    for g, proj, path in sources():
        for line in open(path):
            if not line.strip():
                continue
            r = json.loads(line)
            for sc in ("S", "F", "R"):
                s = r.get(sc)
                if not isinstance(s, dict):
                    continue
                e = (s.get("tools") or {}).get("testmon") or {}
                b = ((s.get("visible_rule") or {}).get("file_level") or {}).get("testmon") or {}
                fl = [x for x in (e.get("missed") or []) if "::" not in x]
                if fl and ("visible_rule" not in s or b.get("as_scored")):
                    out[(g, proj or r.get("repo"), r["id"] if g.startswith("B1b") else r["id"][:12], sc)] += \
                        len(b.get("as_scored") or fl)
    for k, n in sorted(out.items()):
        print(*k, n)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["annotate"]:
        gs = a[a.index("--groups") + 1].split(",") if "--groups" in a else None
        ps = a[a.index("--projects") + 1].split(",") if "--projects" in a else None
        annotate(gs, ps, "--dry" in a)
    elif a[:1] == ["write"]:
        write()
    elif a[:1] == ["pending"]:
        pending()
    else:
        sys.exit(__doc__)
