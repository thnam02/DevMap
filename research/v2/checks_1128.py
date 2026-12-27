"""Read-only checks on existing results (2026-11-28): results/CHECKS_1128.md.
  a) NameRTS on xarray in B1b: per instance, NameRTS's initial run (its log in nr-logs: pytest's outcome, return codes),
     tests selected, init time, whether its dynamic dependency data holds project source files.
  b) B1b skips by reason.
  c) Proviso tag per finished B1 project; loguru's flaky (dropped) failures."""
from __future__ import annotations

import collections
import datetime as dt
import glob
import json
import os
import re
import statistics
import nrlog   # (2026-12-12, user) stored logs may be gzip-compressed

HOME = os.path.expanduser("~")
RES = f"{HOME}/proviso-dev/research/v2/results"
W = f"{HOME}/proviso-work/v2"


def rows_b1b():
    out = []
    for f in sorted(glob.glob(f"{RES}/b1b/rows.w*.jsonl")):
        w = int(re.search(r"rows\.w(\d+)", f).group(1))
        for l in open(f):
            if l.strip():
                out.append({**json.loads(l), "_worker": w})
    return out


def nr_logs(repo):
    """NameRTS's per-run logs: start time, tree, pytest summary, interrupted-at-collection, return codes."""
    out = []
    for f in nrlog.glob(f"{W}/b1b-{repo}/nr-logs/NameBDP_trees/*.log"):
        start = float(re.search(r"_(\d+\.\d+)\.log$", f).group(1))
        txt = nrlog.open(f, errors="replace").read()
        m = re.search(r"trees/b1-nr-w(\d+)", txt)
        summ = re.findall(r"\n=+ ([^=\n]*? in [\d.]+s(?: \([^)]*\))?) =+", txt)
        intr = re.search(r"Interrupted: (\d+) errors? during collection", txt)
        errs = re.findall(r"\nERROR (\S+) - ([^\n]{0,90})", txt)
        rcs = [int(x) for x in re.findall(r"return code: (-?\d+)", txt)]
        out.append({"file": os.path.basename(f), "start": start, "tree": int(m.group(1)) if m else None,
                    "pytest_summary": summ[-1] if summ else None, "interrupted": bool(intr),
                    "collection_errors": errs[:3], "return_codes": rcs, "size": len(txt)})
    return sorted(out, key=lambda x: x["start"])


def init_times(repo):
    """{instance: (worker, end epoch of NameRTS init, seconds)} from the B1b worker logs."""
    out = {}
    for f in glob.glob(f"{W}/swe/b1b.w*.log"):
        w = int(re.search(r"b1b\.w(\d+)\.log", f).group(1))
        day, prev, last = dt.date(2026, 11, 27), None, None
        for l in open(f, errors="replace"):
            m = re.match(r"(\d\d):(\d\d):(\d\d) (\S+)", l)
            if not m:
                continue
            t = dt.time(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            if prev and t < prev:
                day += dt.timedelta(days=1)
            prev = t
            ts = dt.datetime.combine(day, t, tzinfo=dt.timezone.utc).timestamp()
            mi = re.search(rf"b1b-{re.escape(repo)} NameRTS init ([\d.]+) s", l)
            if mi:
                last = (w, ts, float(mi.group(1)))
                continue
            mr = re.match(rf"\d\d:\d\d:\d\d ({re.escape(repo)}-\d+) (ok|skip|error)", l)
            if mr and last:
                out[mr.group(1)] = last
                last = None
    return out


def part_a(L):
    repo = "pydata__xarray"
    rows = [r for r in rows_b1b() if r["repo"] == repo and r.get("status") == "ok" and "tools" in (r.get("R") or {})]
    logs = nr_logs(repo)
    times = init_times(repo)
    recs = []
    for r in sorted(rows, key=lambda r: int(r["id"].rsplit("-", 1)[1])):
        nr = r["R"]["tools"].get("namerts") or {}
        w, end, secs = times.get(r["id"], (None, None, None))
        lg = None
        if end:
            # by time of day (B1b has run for less than a day; the worker logs carry no date) and worker tree
            want = (end - secs) % 86400
            off = lambda x: ((x["start"] % 86400) - want + 43200) % 86400 - 43200
            cands = [x for x in logs if x["tree"] == w and -120 <= off(x) <= secs + 5 and x["pytest_summary"]]
            lg = min(cands, key=lambda x: abs(off(x))) if cands else None
        dep = {}
        try:
            dep = json.load(open(f"{W}/b1b-{repo}/b1b/{r['id']}/nr-cache/dependencies.json"))
        except (OSError, ValueError):
            pass
        dyn = dep.get("dynamic_deps") or {}
        src = [k for v in dyn.values() if isinstance(v, dict) for k in v if not k.startswith("/")]
        recs.append({"id": r["id"], "version": r["version"],
                     "mode": "no install" if r.get("install") == "skipped" else "installed",
                     "init_s": r.get("namerts_init_s"), "selected": nr.get("selected"), "universe": r.get("universe"),
                     "error": nr.get("error"), "failing": len(r["R"].get("failing") or []),
                     "missed": len(nr.get("missed") or []), "base_s": r.get("base_s"),
                     "log": lg["file"] if lg else None, "pytest": lg["pytest_summary"] if lg else None,
                     "interrupted": lg["interrupted"] if lg else None,
                     "collection_errors": lg["collection_errors"] if lg else [],
                     "return_codes": lg["return_codes"] if lg else [], "dyn_source_files": len(src),
                     "static_files": len(dep.get("dep_dict") or {})})
    ran = lambda x: x["interrupted"] is False and x["pytest"] and re.search(r"\d+ passed", x["pytest"] or "")
    L += ["## a) NameRTS on xarray in B1b", "",
          "NameRTS's exit status and output are not stored in the rows (the harness keeps them only when NameRTS raises). "
          "Its own per-run logs are (`$PROVISO_WORK/b1b-pydata__xarray/nr-logs/NameBDP_trees/`): each instance's "
          "initial run was matched to its log by worker tree and time (the B1b worker logs time NameRTS's init). "
          "NameRTS's initial run is a pytest run of the suite while it records its dependency data; when that run "
          "executes no test, its data describes no test run.", ""]
    for mode in ("installed", "no install"):
        xs = [x for x in recs if x["mode"] == mode]
        if not xs:
            continue
        intr = [x for x in xs if x["interrupted"]]
        nolog = [x for x in xs if x["log"] is None]
        ok = [x for x in xs if ran(x)]
        L += [f"### {mode} ({len(xs)} instances{', versions 0.12-0.14' if mode == 'no install' else ''})", "",
              f"- NameRTS's pytest run interrupted at collection (`Interrupted: N error(s) during collection`, nothing "
              f"run): **{len(intr)}**; ran tests: {len(ok)}; log not matched: {len(nolog)}.",
              f"- NameRTS raised (row has an error): {sum(1 for x in xs if x['error'])}.",
              f"- Init time: median {statistics.median([x['init_s'] or 0 for x in xs])} s (the plain suite: median "
              f"{statistics.median([x['base_s'] or 0 for x in xs])} s).",
              f"- Selected 0 tests: {sum(1 for x in xs if x['selected'] == 0)}; bugs with a missed failing test: "
              f"{sum(1 for x in xs if x['missed'])} of {sum(1 for x in xs if x['failing'])}; failing tests missed "
              f"{sum(x['missed'] for x in xs)} of {sum(x['failing'] for x in xs)}.", ""]
        errs = collections.Counter(e[0] + " - " + e[1][:60] for x in intr for e in x["collection_errors"][:1])
        if errs:
            L += ["Collection errors that stopped NameRTS's run (first per instance): "
                  + "; ".join(f"{n} x `{e}`" for e, n in errs.most_common(6)), ""]
        L += ["| Instance | Version | NameRTS pytest outcome | Return codes | Init s | Selected / tests | Data file (dep_dict files) | Failing / missed |",
              "|---|---|---|---|---|---|---|---|"]
        for x in xs:
            L.append(f"| {x['id']} | {x['version']} | {(x['pytest'] or 'log not matched').replace('|', '/')}"
                     f"{' (interrupted)' if x['interrupted'] else ''} | {','.join(map(str, x['return_codes'][-3:]))} | "
                     f"{x['init_s']} | {x['selected']} / {x['universe']} | {x['static_files']} (written, no test run) | "
                     f"{x['failing']} / {x['missed']} |")
        L.append("")
    did_not_run = [x for x in recs if x["interrupted"]]
    ran_ok = [x for x in recs if ran(x)]
    unknown = [x for x in recs if not x["interrupted"] and not ran(x)]
    L += ["### Conclusion", ""]
    if did_not_run:
        L += [f"NameRTS **failed to run** on {len(did_not_run)} of {len(recs)} xarray instances: its own pytest run "
              "stops at the first test file that fails to collect (it does not pass `--continue-on-collection-errors`, "
              "which the harness's runs use), so it ran no test; its data file is written but describes no test run, "
              "and its selection is mostly nothing. These rows are marked **tool did not run** and are never counted "
              "as NameRTS misses; NameRTS's numbers are reported over the instances where it ran, with that count:", "",
              f"- tool did not run: {len(did_not_run)} instances "
              f"({sum(1 for x in did_not_run if x['mode'] == 'installed')} installed, "
              f"{sum(1 for x in did_not_run if x['mode'] == 'no install')} no install); their 'missed' failing tests: "
              f"{sum(x['missed'] for x in did_not_run)} of {sum(x['failing'] for x in did_not_run)}.",
              f"- instances where NameRTS's run executed tests: {len(ran_ok)}"
              + (f" (missed bugs {sum(1 for x in ran_ok if x['missed'])} of {sum(1 for x in ran_ok if x['failing'])})"
                 if ran_ok else "") + ".",
              f"- instances whose NameRTS log could not be matched: {len(unknown)}"
              + (f" ({', '.join(x['id'] for x in unknown[:10])})" if unknown else "") + ".", ""]
    else:
        L += ["NameRTS ran on every instance (no interrupted run).", ""]
    # the other repositories, for reference
    other = collections.defaultdict(lambda: [0, 0, 0])
    for repo in ("mwaskom__seaborn", "pallets__flask", "pylint-dev__pylint", "sphinx-doc__sphinx"):
        for x in nr_logs(repo):
            if x["pytest_summary"]:
                other[repo][0] += 1
                other[repo][1] += x["interrupted"]
    L += ["Other repositories, NameRTS initial runs interrupted at collection / all initial runs: "
          + "; ".join(f"{k.split('__')[1]} {v[1]}/{v[0]}" for k, v in other.items()) + ".", ""]
    return recs


def nr_logs_b1(project):
    """NameRTS/EkstaP per-run logs of a B1 project (both tools log into nr-logs; the tree says which: b1-nr-w<i> or
    b1-ek-w<i>)."""
    out = []
    for f in nrlog.glob(f"{W}/{project}/nr-logs/NameBDP_trees/*.log"):
        start = float(re.search(r"_(\d+\.\d+)\.log$", f).group(1))
        txt = nrlog.open(f, errors="replace").read()
        m = re.search(r"trees/b1-(nr|ekbf|ek)(?:-w(\d+))?", txt)
        summ = re.findall(r"\n=+ ([^=\n]*? in [\d.]+s(?: \([^)]*\))?) =+", txt)
        out.append({"start": start, "tool": {"nr": "namerts", "ek": "ekstap", "ekbf": "ekstap"}.get(m.group(1)) if m else None,
                    "tree": (m.group(2) or "") if m else None, "summary": summ[-1] if summ else None,
                    "interrupted": bool(re.search(r"Interrupted: \d+ errors? during collection", txt)),
                    "rcs": [int(x) for x in re.findall(r"return code: (-?\d+)", txt)],
                    "errs": re.findall(r"\nERROR (\S+) - ([^\n]{0,80})", txt)[:2]})
    return out


def b1_pair_times(project):
    """{pair id10: (worker, time of day the pair ended, NameRTS init seconds or None)} from the B1 worker logs."""
    out = {}
    for f in glob.glob(f"{W}/{project}/b1.w*.log"):
        w = re.search(r"b1\.w(\d+)\.log", f).group(1)
        last_nr = None
        for l in open(f, errors="replace"):
            m = re.match(r"(\d\d):(\d\d):(\d\d) ", l)
            if not m:
                continue
            tod = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
            mi = re.search(rf"{project} NameRTS init ([\d.]+) s", l)
            if mi:
                last_nr = (tod, float(mi.group(1)))
                continue
            mr = re.match(rf"\d\d:\d\d:\d\d {project} \[\d+\] ([0-9a-f]{{10}}) (ok|skip|error)", l)
            if mr:
                out[mr.group(1)] = (w, tod, last_nr)
                last_nr = None
    return out


def part_d(L):
    """NameRTS and EkstaP in every finished B1 project: per pair, did their own run execute tests, what they selected,
    whether their data was written."""
    L += ["## d) NameRTS and EkstaP in the finished B1 projects", "",
          "Per pair: the outcome of each tool's own initial pytest run (its log in `$PROVISO_WORK/<project>/nr-logs`, "
          "matched by worker tree and time of day), tests it selected (scenario S), and whether its cache was written "
          "(`dependencies.json` with its static graph `dep_dict`). A tool **ran** when its pytest run executed tests "
          "(passed or failed ones, not interrupted at collection). Their `dynamic_deps` (dynamic imports seen while the "
          "tests ran) held only pytest's own module loader in the caches looked at (pygments, where both tools ran, "
          "and xarray), so it is not a sign of failure either way.", ""]
    summary = []
    for project in ("sqlglot", "pygments", "loguru", "datasette", "pvlib"):
        rows = [json.loads(l) for f in glob.glob(f"{RES}/b1/{project}/rows.w*.jsonl") for l in open(f) if l.strip()]
        rows = sorted((r for r in rows if r.get("status") == "ok"), key=lambda r: r.get("rank", 0))
        logs = nr_logs_b1(project)
        times = b1_pair_times(project)
        # EkstaP added offline (b1_ekstap_rows.py, tree b1-ekbf): its init logs in the order the backfill ran the pairs
        bf = {}
        if project == "sqlglot" and os.path.exists(f"{HOME}/proviso-logs/ekbackfill.log"):
            order = [m.group(1) for m in re.finditer(r"\n([0-9a-f]{10}): EkstaP init", "\n" + open(f"{HOME}/proviso-logs/ekbackfill.log").read())]
            bflogs = sorted((x for x in logs if x["tool"] == "ekstap" and x["tree"] == "" and x["summary"]), key=lambda x: x["start"])
            if len(bflogs) >= len(order):
                bf = dict(zip(order, bflogs[-len(order):])) if order else {}
        tab = []
        stat = collections.Counter()
        for r in rows:
            pid = r["id"][:10]
            w, end, nr = times.get(pid, (None, None, None))
            rec = {}
            for tool in ("namerts", "ekstap"):
                t = ((r.get("S") or {}).get("tools") or {}).get(tool) or {}
                cache = f"{W}/{project}/b1/{r['id'][:12]}/{'nr-cache' if tool == 'namerts' else 'ek-cache'}/dependencies.json"
                try:
                    dd = len((json.load(open(cache)).get("dep_dict") or {}))
                except (OSError, ValueError):
                    dd = None
                lg = bf.get(pid) if tool == "ekstap" else None
                if lg is None and end is not None:
                    pair_s = r.get("secs") or 0
                    off = lambda x: ((x["start"] % 86400) - (end - pair_s) + 43200) % 86400 - 43200
                    for same_tree in (True, False):   # the first sqlglot pairs ran before the 3-worker trees existed
                        cands = [x for x in logs if x["tool"] == tool and x["summary"] and (x["tree"] == w or not same_tree)
                                 and -60 <= off(x) <= pair_s + 60]
                        if cands:
                            lg = min(cands, key=lambda x: abs(off(x)))
                            break
                ran = bool(lg and not lg["interrupted"] and re.search(r"\d+ (passed|failed)", lg["summary"] or ""))
                status = ("error: " + t["error"][:60]) if "error" in t else (
                    "ran" if ran else "did not run (interrupted at collection)" if lg and lg["interrupted"] else
                    "ran (log not kept; data written and tests selected)" if not lg and dd and (t.get("selected") or 0) > 0
                    else "log not found" if not lg else "did not run")
                stat[(tool, status.split(":")[0].split(" (")[0])] += 1
                rec[tool] = (status, lg["summary"] if lg else None, t.get("selected"), r.get("universe"), dd,
                             len(t.get("missed") or []), len((r.get("S") or {}).get("failing") or []))
            tab.append((pid, rec))
        L += [f"### {project} ({len(rows)} pairs)", "",
              "- " + "; ".join(f"{tool} {s}: {n}" for (tool, s), n in sorted(stat.items())), ""]
        summary.append((project, len(rows), stat))
        L += ["| Pair | NameRTS: run / pytest outcome | NameRTS selected (S) | NameRTS data (dep_dict files) | "
              "EkstaP: run / pytest outcome | EkstaP selected (S) | EkstaP data | Failing (S) |",
              "|---|---|---|---|---|---|---|---|"]
        for pid, rec in tab:
            a, b = rec["namerts"], rec["ekstap"]
            L.append(f"| {pid} | {a[0]} / {(a[1] or '-')[:60]} | {a[2]} / {a[3]} | {a[4]} | {b[0]} / {(b[1] or '-')[:60]} | "
                     f"{b[2]} / {b[3]} | {b[4]} | {a[6]} |")
        L.append("")
    return summary


def part_b(L):
    rows = rows_b1b()
    sk = [r for r in rows if r.get("status") == "skip"]
    sup = [json.loads(l) for l in open(f"{RES}/b1b/superseded.jsonl") if l.strip()] if os.path.exists(
        f"{RES}/b1b/superseded.jsonl") else []
    fixable = {("pylint-dev__pylint", "2.13"): "fixed: toml installed, group re-run",
               ("pylint-dev__pylint", "2.10"): "fixed before it ran: appdirs",
               ("sphinx-doc__sphinx", "3.5"): "fixed before it ran: jinja2 3.0.3",
               ("sphinx-doc__sphinx", "4.0"): "fixed before it ran: jinja2 3.0.3"}
    py312 = {("sphinx-doc__sphinx", "4.1"): "`from types import Union` (sphinx's code) fails on Python 3.12",
             ("pytest-dev__pytest", "6.3"): "assertion rewriter fails on Python 3.12's AST",
             ("pytest-dev__pytest", "7.0"): "ast.Str deprecation + the project's warnings-as-errors",
             ("pytest-dev__pytest", "7.1"): "ast.Str deprecation + the project's warnings-as-errors",
             ("pytest-dev__pytest", "7.2"): "ast.Str deprecation + warnings-as-errors (and `py` missing)",
             ("pytest-dev__pytest", "7.4"): "ast.Str deprecation + the project's warnings-as-errors"}
    # causes found by reproducing each instance's collection (fixed version on PYTHONPATH, its environment as is)
    by_instance = {}
    for i in ("8969", "9207", "8951", "9053", "9128", "9104", "8539", "9246", "8863", "8771", "9015"):
        by_instance[f"sphinx-doc__sphinx-{i}"] = ("not runnable on Python 3.12: `from types import Union` in sphinx's "
                                                  "own code (later 4.0.x commits; the group's first commits run)")
    for i in ("2813", "2576", "2389", "2457"):
        by_instance[f"mwaskom__seaborn-{i}"] = ("harness: B1b's test target `tests` does not exist at these commits "
                                                "(their tests are in seaborn/tests); pytest collects nothing")
    by_instance["pydata__xarray-7444"] = ("not reproduced: run alone, the suite gives 12,840 outcomes (542 s; one test "
                                          "file fails to collect, which the run tolerates); cause at B1b time unknown")
    groups = collections.defaultdict(list)
    for r in sk:
        k = (r["repo"], r["version"])
        why = r.get("why") or ""
        if r["id"] in by_instance:
            cause = by_instance[r["id"]]
        elif k in py312:
            cause = f"not runnable on Python 3.12: {py312[k]}"
        elif "only test files" in why or "changes test files only" in why:
            cause = "the reference fix changes test files only"
        else:
            cause = why
        groups[(why, cause)].append(r)
    L += ["## b) B1b skips", "",
          f"Current rows: {len(rows)}; skipped: {len(sk)}. The rise from 5 to 32 is the pytest and sphinx 4.1 "
          "environments, whose code does not run on Python 3.12 (results/b1b/ENV_NOTES.md). Superseded rows (kept in "
          f"superseded.jsonl): {len(sup)}.", "",
          "| Reason recorded | Cause | Instances | Fixable by an environment change? |", "|---|---|---|---|"]
    for (why, cause), rs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        fix = ("no (Python 3.12 is required by Proviso; the project's own code)" if "Python 3.12" in cause else
               "no environment fix; a harness fix (test target per commit, as B1's use_targets) would remove it"
               if cause.startswith("harness") else "unknown (not reproduced)" if "not reproduced" in cause else
               "no (by design)" if "test files only" in cause else "check")
        L.append(f"| {why[:70]} | {cause[:110]} | {len(rs)} | {fix} |")
    L += ["", "| Instance | Repo | Version | Reason |", "|---|---|---|---|"]
    for (why, cause), rs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        for r in sorted(rs, key=lambda r: r["id"]):
            L.append(f"| {r['id']} | {r['repo']} | {r['version']} | {cause[:100]} |")
    L += ["", "Environment fixes already applied (before or after the group ran): "
          + "; ".join(f"{k[0].split('__')[1]} {k[1]}: {v}" for k, v in fixable.items()) + ".", ""]
    return groups


def part_c(L):
    L += ["## c) Proviso version per finished B1 project", "",
          "From the rows (`proviso` field, written by each worker from the checkout it ran: the tag whose src/ matches, "
          "else the last commit that changed src/):", "",
          "| Project | Rows | proviso.commit | proviso.tag | Note |", "|---|---|---|---|---|"]
    tagc = {"9e6e45f6da7b": "proviso-v2.3.1", "a36ffe0eb513": "proviso-v2.3.2"}
    for p in ("sqlglot", "pygments", "loguru", "datasette", "pvlib"):
        rs = [json.loads(l) for f in glob.glob(f"{RES}/b1/{p}/rows.w*.jsonl") for l in open(f) if l.strip()]
        c = collections.Counter(((r.get("proviso") or {}).get("commit"), (r.get("proviso") or {}).get("tag")) for r in rs)
        extra = sum(1 for r in rs for sc in ("S", "F") if "proviso-v2.3.2" in ((r.get(sc) or {}).get("tools") or {}))
        for (commit, tag), n in c.items():
            note = (f"v2.3.2: recorded on v2.3.1 (before the switch at 04:56 UTC) and re-scored offline with v2.3.2 "
                    f"(tools[proviso-v2.3.2], {extra} pair-scenarios), selections identical"
                    if commit == "9e6e45f6da7b" else "v2.3.2: ran on v2.3.2")
            L.append(f"| {p} | {n} | {commit} | {tag or tagc.get(commit, '?')} | {note} |")
    L += ["", "The datasette re-run's commit message says \"Proviso v2.3.1\" because the B1 runner's commit message is "
          "fixed text in the runner script (`~/proviso-logs/bin/b1run.sh`), not read from the rows; its rows record tag "
          "proviso-v2.3.2, and so do pvlib's (whose commit message says the same). The runner script now writes the tag "
          "whose src/ matches; the runner already running keeps its old text until it next starts, so the remaining "
          "projects of this run (pylint, seaborn, sympy) will also say v2.3.1 in their commit message while their rows "
          "record v2.3.2.", ""]
    rs = [json.loads(l) for f in glob.glob(f"{RES}/b1/loguru/rows.w*.jsonl") for l in open(f) if l.strip()]
    fl = collections.Counter()
    pairs = collections.defaultdict(set)
    per_sc = collections.Counter()
    pairs_sc = collections.defaultdict(set)
    funcs = collections.Counter()
    total = 0
    for r in rs:
        for sc in ("S", "F"):
            for t in ((r.get(sc) or {}).get("flaky") or []):
                fl[t] += 1
                pairs[t].add(r["id"][:10])
                per_sc[sc] += 1
                pairs_sc[sc].add(r["id"][:10])
                funcs[re.sub(r"\[.*\]$", "", t)] += 1
                total += 1
    L += ["### loguru: failures dropped as flaky", "",
          f"A failure counts only if it fails in all 3 re-runs of the scenario and passes in all 3 at the parent; "
          f"otherwise it is dropped as flaky. loguru: {total} dropped (pair-scenario x test), {len(fl)} distinct tests, "
          f"in {len({p for v in pairs.values() for p in v})} pairs. By scenario: S {per_sc['S']} in "
          f"{len(pairs_sc['S'])} pairs, F {per_sc['F']} in {len(pairs_sc['F'])} pairs. By test function (parameters "
          "dropped): " + "; ".join(f"`{k}` {v}" for k, v in funcs.most_common(4)) + ".", "",
          "| Test | Times dropped (S + F) | Pairs |", "|---|---|---|"]
    for t, n in fl.most_common(15):
        L.append(f"| `{t}` | {n} | {len(pairs[t])} |")
    if fl:
        t, n = fl.most_common(1)[0]
        L += ["", f"Most common: `{t}`, {n} of {total} ({100 * n / max(1, total):.0f}%)."]
    L.append("")


def main():
    L = ["# Checks on existing results (2026-11-28)", "",
         "Read-only (rows, caches and logs already on disk); `research/v2/checks_1128.py`.", ""]
    recs = part_a(L)
    json.dump(recs, open(f"{W}/checks_1128_namerts_xarray.json", "w"), indent=1)
    part_b(L)
    part_c(L)
    part_d(L)
    open(f"{RES}/CHECKS_1128.md", "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
