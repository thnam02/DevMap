"""shm_window.py (user, 2026-12-01): the maps recorded while /dev/shm was at or above 90% full (2026-12-01, from about
01:37Z until it was emptied at 06:55Z): checked against the pair's plain run, re-recorded, old rows kept as superseded.

  shm_window.py check                         every map written 00:40-06:58Z: plain-run tests and files in the map
  shm_window.py supersede-redo PROJECT IDS    the redo rows (valuerts-v2.5.1) of IDS -> valuerts-v2.5.1/superseded.jsonl,
                                              their maps renamed covmap.shm-window.json (so the redo records them again)
  shm_window.py replace-stored PROJECT TAG    each row of valuerts-TAG (re-recorded) replaces the stored row of the same
                                              pair in rows.w*.jsonl; the stored row goes to superseded.jsonl
  shm_window.py write                         results/v25/SHM_WINDOW.md
Selection is not changed; the rows are the lane's own (valuerts_only.py)."""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
CHECK = os.path.join(RES, "v25", "shm_window_check.json")
OUT = os.path.join(RES, "v25", "SHM_WINDOW.md")
LO, HI = "2026-12-01 00:40:00", "2026-12-01 06:58:00"
WINDOW_FROM = "2026-12-01 01:36:00"   # conservative: one recording before the estimated 90% crossing (about 01:37Z)
WHY = "map recorded while /dev/shm was at or above 90% full (2026-12-01 01:37Z-06:55Z); re-recorded (shm_window.py)"
EMPTY12 = ["tests/test_table_html.py", "tests/test_table_resource_identity.py", "tests/test_tasks_endpoint.py",
           "tests/test_template_context.py", "tests/test_token_handler.py", "tests/test_tracer.py", "tests/test_utils.py",
           "tests/test_utils_check_callable.py", "tests/test_utils_permissions.py", "tests/test_utils_sql_analysis.py",
           "tests/test_write_sql_operation_decisions.py", "tests/test_write_wrapper.py"]


def check():
    import b1
    import pipeline as PL
    paths = subprocess.run(["find", W, "-name", "covmap.json", "-newermt", LO, "!", "-newermt", HI, "-path", "*/b1/*"],
                           capture_output=True, text=True).stdout.split()
    out = []
    for mp in sorted(paths, key=os.path.getmtime):
        rel = os.path.relpath(mp, W)
        project, _, pair = rel.split("/")[:3]
        b1.use(project)
        d = os.path.join(W, project, "b1", pair)
        cov, base = PL.jload(mp), PL.jload(os.path.join(d, "base_outcomes.json"))
        u, missing = b1.universe_at(cov, base, PL.failing(base), "plain")
        t = {n: v for n, v in cov.items() if not n.startswith("__")}
        files_u = {n.split("::", 1)[0] for n in u}
        files_m = {n.split("::", 1)[0] for n in t}
        always = {n for n, v in t.items() if v.get("always")}
        out.append({"map": rel, "project": project, "pair": pair,
                    "written": time.strftime("%H:%M:%S", time.gmtime(os.path.getmtime(mp))),
                    "in_window": os.path.getmtime(mp) >= time.mktime(time.strptime(WINDOW_FROM, "%Y-%m-%d %H:%M:%S")) - time.timezone,
                    "plain_tests": len(u), "map_tests": len(t), "plain_files": len(files_u),
                    "missing_tests": sorted(missing)[:50], "missing_n": len(missing),
                    "missing_files": sorted(files_u - files_m),
                    "defects": sorted(n for n in missing if n not in always)[:50],
                    "always": len(always), "not_ok": sum(1 for v in t.values() if v.get("ok") is False),
                    "no_functions": sorted(n for n, v in t.items() if not v.get("funcs") and not v.get("always"))})
    # the 12 files whose parts were written empty in the hung recording of 926c6ed2cb: their tests in its plain run
    b1.use("datasette")
    base = PL.jload(os.path.join(W, "datasette", "b1", "926c6ed2cbc7", "base_outcomes.json")) or {}
    per = {f: sum(1 for n in base if n.split("::", 1)[0] == f) for f in EMPTY12}
    json.dump({"maps": out, "empty12_tests_in_plain_run": per}, open(CHECK, "w"), indent=1)
    print(CHECK, len(out), "maps")


def _rowfiles(project):
    return sorted(glob.glob(os.path.join(RES, "b1", project, "rows.w*.jsonl")))


def supersede_redo(project, ids):
    import b1
    import pipeline as PL
    b1.use(project)
    ids = [i for i in ids.split(",") if i]
    d = os.path.join(RES, "b1", project, "valuerts-v2.5.1")
    rows = [json.loads(l) for l in open(os.path.join(d, "rows.jsonl")) if l.strip()]
    keep, old = [], []
    for r in rows:
        (old if any(r["id"].startswith(i) for i in ids) else keep).append(r)
    with open(os.path.join(d, "superseded.jsonl"), "a") as fh:
        for r in old:
            fh.write(json.dumps({**r, "superseded": {"why": WHY, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}}) + "\n")
    tmp = os.path.join(d, "rows.jsonl.tmp")
    with open(tmp, "w") as fh:
        for r in keep:
            fh.write(json.dumps(r) + "\n")
    os.replace(tmp, os.path.join(d, "rows.jsonl"))
    for r in old:
        mp = os.path.join(PL.WORK, "b1", r["id"][:12], "valuerts-v2.5.1", "covmap.json")
        if os.path.exists(mp):
            os.replace(mp, mp.replace("covmap.json", "covmap.shm-window.json"))
    print(project, len(old), "redo rows superseded")


def replace_stored(project, tag):
    new = {}
    p = os.path.join(RES, "b1", project, f"valuerts-{tag}", "rows.jsonl")
    for line in (open(p) if os.path.exists(p) else []):
        r = json.loads(line)
        if r.get("status") == "ok":
            new[r["id"]] = r
    sup = open(os.path.join(RES, "b1", project, "superseded.jsonl"), "a")
    n = 0
    for f in _rowfiles(project):
        rows = [json.loads(l) for l in open(f) if l.strip()]
        out = []
        for r in rows:
            if r["id"] in new and not r.get("rerecorded"):
                sup.write(json.dumps({**r, "superseded": {"why": WHY, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                                          "by": f"valuerts-{tag}"}}) + "\n")
                x = new[r["id"]]
                x["rerecorded"] = {"why": WHY, "tag": tag, "map": (x.get("valuerts_only") or {}).get("map")}
                out.append(x)
                n += 1
            else:
                out.append(r)
        tmp = f + ".tmp"
        with open(tmp, "w") as fh:
            for r in out:
                fh.write(json.dumps(r) + "\n")
        os.replace(tmp, f)
    sup.close()
    print(project, n, "stored rows replaced by their re-recorded rows")


def _pairs_cmp(old, new, scs=("S", "F")):
    out = []
    for i, o in sorted(old.items()):
        nw = new.get(i)
        if not nw:
            out.append((i, "-", "not re-recorded yet", "", "", ""))
            continue
        for sc in scs:
            a = ((o.get(sc) or {}).get("tools") or {}).get("proviso")
            b = ((nw.get(sc) or {}).get("tools") or {}).get("proviso")
            if not a or not b:
                continue
            at = ((o.get(sc) or {}).get("tools") or {}).get("traditional") or {}
            bt = ((nw.get(sc) or {}).get("tools") or {}).get("traditional") or {}
            out.append((i, sc, f"{a['selected']} -> {b['selected']}", f"{len(a['missed'])} -> {len(b['missed'])}",
                        f"{at.get('selected')} -> {bt.get('selected')}", "same" if a["selected"] == b["selected"] and
                        a["missed"] == b["missed"] else "CHANGED"))
    return out


def write():
    c = json.load(open(CHECK)) if os.path.exists(CHECK) else {"maps": [], "empty12_tests_in_plain_run": {}}
    L = ["# Maps recorded while /dev/shm was filling (2026-12-01)", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/shm_window.py`.", "",
         "## The window", "",
         "Nothing logged /dev/shm's use, so it is reconstructed from the leftover files' last-write times (results/v25/"
         "RECORDER_HANG_926c6ed2cb.md): cumulative 9.1 GB (73% of 12.13 GiB) after 11-30 16h, 9.8 GB at 12-01 01:00, "
         "12.0 GB (97%) at 02:00, full at about 02:05 (the hung recording's parts are empty from 02:05:04). Spreading each "
         "hour's growth over the datasette recordings that wrote it (about 110 MB each), 90% was crossed at about 01:37Z "
         "(between the recordings ending 01:36:15 and 01:38:39). It stayed full until the files were removed at 06:55:01Z. "
         "Window used here, conservatively: maps written from 01:36:00 to 06:58Z (a sphinx map written 06:57 was recording "
         "before 06:55).", "",
         "Which recordings used /dev/shm: only datasette's (its TMPDIR); every other project records with /tmp on the "
         "results disk. A full /dev/shm still reached the others through memory and POSIX semaphores, so they are "
         "checked and re-recorded too.", "",
         "## Every map against its plain run", "",
         "| Map | Written | In window | Plain-run tests | Map tests | Missing tests | Missing files | Defects (missing, not always) | Always | Not ok | No functions |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in c["maps"]:
        L.append(f"| {m['map'].replace('/covmap.json', '')} | {m['written']} | {'yes' if m['in_window'] else 'no'} | "
                 f"{m['plain_tests']} | {m['map_tests']} | {m['missing_n']} | {len(m['missing_files'])} | {len(m['defects'])} | "
                 f"{m['always']} | {m['not_ok']} | {len(m['no_functions'])} |")
    defects = [(m["map"], d) for m in c["maps"] for d in m["defects"]]
    L += ["", f"**Defects (a plain-run test neither recorded nor marked always): {len(defects)}.**" +
          ("" if not defects else " " + "; ".join(f"`{d}` in {mp}" for mp, d in defects[:40])), ""]
    L += ["## The 12 test files whose outputs were written empty (hung recording of 926c6ed2cb)", "",
          "No map was written by that recording (it was stopped). Had it finished, `record.forked` reads each file's part; "
          "with `PROVISO_RECORD_FILE_TIMEOUT` unset (every v2 result), a part that cannot be read gives `{}`: the file's "
          "tests are **missing** from the map, not marked unrecorded/always and not recorded with no functions "
          "(`record.py`: `return _unrecorded(...) if FILE_TIMEOUT else {}`). On the plain-run universe the harness then "
          "adds them to every ValueRTS selection (`b1.add_missing`); on a map-defined universe they would drop out of the "
          "universe. Their tests in that pair's plain run:", ""]
    for f, n in c["empty12_tests_in_plain_run"].items():
        L.append(f"- `{f}`: {n} tests")
    L += ["", "Example: `tests/test_table_html.py`, part 67, created at 02:05:04 with 0 bytes: its "
          f"{c['empty12_tests_in_plain_run'].get('tests/test_table_html.py')} plain-run tests would have no entry in the "
          "map at all.", ""]
    # re-recordings
    L += ["## Re-recorded (old rows kept as superseded)", "",
          "Every pair below: the old row (map recorded in the window) and the new row (map recorded again). The new row "
          "replaces the old one whatever the result, better or worse; the old row stays in superseded.jsonl.", "",
          "| Pair | Scenario | ValueRTS selected (old -> new) | Missed (old -> new) | Traditional selected | |", "|---|---|---|---|---|---|"]
    for proj, oldf, newf in (("datasette", "valuerts-v2.5.1/superseded.jsonl", "valuerts-v2.5.1/rows.jsonl"),
                             ("sympy", "superseded.jsonl", "rows.w*.jsonl"), ("sphinx", "superseded.jsonl", "rows.w*.jsonl")):
        d = os.path.join(RES, "b1", proj)
        old = {}
        for f in glob.glob(os.path.join(d, oldf)):
            for line in open(f):
                r = json.loads(line)
                if (r.get("superseded") or {}).get("why") == WHY:
                    old[r["id"]] = r
        new = {}
        for f in glob.glob(os.path.join(d, newf)):
            for line in open(f):
                r = json.loads(line)
                if r["id"] in old and r.get("status") == "ok" and (proj == "datasette" or r.get("rerecorded")):
                    new[r["id"]] = r
        for row in _pairs_cmp(old, new):
            L.append(f"| {proj} {row[0][:12]} | " + " | ".join(row[1:]) + " |")
    L.append("")
    open(OUT, "w").write("\n".join(L) + "\n")
    print(OUT)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    {"check": lambda: check(), "supersede-redo": lambda: supersede_redo(a[1], a[2]),
     "replace-stored": lambda: replace_stored(a[1], a[2]), "write": lambda: write()}[a[0]]()
