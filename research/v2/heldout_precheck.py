"""heldout_precheck.py (user, 2026-12-02): Step 4 of the held-out selection, applied once, before any tool runs.

Plain setup only: no RTS tool, no map, no test is run. For each confirmed project (selection.json, in list order):
  1. its environment, built as the selection check built it (Python 3.12; the project's test dependencies by the fixed
     rule at the newest commit, uv --exclude-newer at the fixed date), in <work>/heldout/<project>/env-precheck; its
     packages are compared with the pins in selection.json;
  2. at each of the 50 pairs' parents: the project installed into that environment (uv pip install --no-deps -e ., as
     the selection check did at the oldest commit) and pytest --collect-only, offline (no network namespace).
A pair is usable when the project installs at its parent and pytest collects at least one test there (collection
errors in some files are counted and shown, not disqualifying). The failing share at the parent is not part of this
pre-check (it needs the suite run; the B1 inclusion rule applies to it later).

  heldout_precheck.py run      -> <work>/heldout/<project>/precheck.json (resumable), then USABLE_PAIRS.md
  heldout_precheck.py write    -> results/heldout/USABLE_PAIRS.md from the precheck.json files
Run on one CPU (the caller's unit sets CPUQuota=100%), lowest priority, side slice, one project per side-lane turn."""
from __future__ import annotations

import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heldout_select as H  # noqa: E402

MIN_USABLE = 40
COLLECT_LIMIT = 1800
SUM_RE = re.compile(r"(\d+) tests? collected")
ERR_RE = re.compile(r"(\d+) errors?\b")


def _selection():
    return H.jload(os.path.join(H.OUTD, "selection.json"))


def _env(name, proj, rec):
    d = os.path.join(H.HW, name, "repo")
    venv = os.path.join(H.HW, name, "env-precheck")
    py = os.path.join(venv, "bin", "python")
    if rec.get("env", {}).get("ok") and os.path.exists(py):
        return d, py
    newest = proj["pairs"][0]["commit"]
    import shutil
    shutil.rmtree(venv, ignore_errors=True)
    H.sh([H.UV, "venv", "-q", "-p", "3.12", venv], check=True)
    H._checkout(d, newest)
    args, rule = H._test_deps(d)
    rc, log = H.sh([H.UV, "pip", "install", "-q", "--python", py, "--exclude-newer", H.FIXED] + args, cwd=d, timeout=3600)
    _, freeze = H.sh([H.UV, "pip", "freeze", "--python", py])
    got = sorted(l for l in freeze.splitlines() if "==" in l and not l.startswith("-e"))
    want = sorted(l for l in proj.get("pins", []) if "==" in l)
    rec["env"] = {"ok": rc == 0, "rc": rc, "tail": log.strip().splitlines()[-3:], "test_deps": rule,
                  "pins_match": got == want, "only_here": sorted(set(got) - set(want))[:20],
                  "only_in_selection": sorted(set(want) - set(got))[:20]}
    H.jdump(rec, os.path.join(H.HW, name, "precheck.json"))
    if rc:
        raise RuntimeError(f"{name}: the environment does not install at the newest commit: {rec['env']['tail']}")
    return d, py


def _collect(d, py):
    cmd = ["unshare", "-rn", "sh", "-c", 'ip link set lo up && exec "$@"', "sh",
           py, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "-p", "no:randomly",
           "--continue-on-collection-errors"]
    env = {**{k: v for k, v in os.environ.items() if not k.startswith(("PROVISO", "COVMAP", "PYTEST_ADDOPTS"))},
           "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": os.path.join(os.path.dirname(d), "tmp")}
    os.makedirs(env["TMPDIR"], exist_ok=True)
    t = time.monotonic()
    try:
        rc, log = H.sh(cmd, cwd=d, timeout=COLLECT_LIMIT, env=env)
    except Exception as e:  # noqa: BLE001  (timeout)
        return {"rc": None, "tests": 0, "errors": None, "secs": round(time.monotonic() - t, 1), "tail": [repr(e)[:300]]}
    lines = log.strip().splitlines()
    summ = next((l for l in reversed(lines) if SUM_RE.search(l) or "no tests collected" in l or "error" in l.lower()), "")
    m = SUM_RE.search(summ)
    n = int(m.group(1)) if m else sum(1 for l in lines if "::" in l and not l.startswith(("ERROR", "E ", "FAILED")))
    e = ERR_RE.search(summ)
    return {"rc": rc, "tests": n, "errors": int(e.group(1)) if e else 0, "secs": round(time.monotonic() - t, 1),
            "summary": summ.strip()[:200], "tail": lines[-3:] if n == 0 else []}


def project(name, proj):
    path = os.path.join(H.HW, name, "precheck.json")
    rec = H.jload(path) or {"project": name, "pairs": {}}
    if rec.get("done"):
        return rec
    rec.setdefault("start", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))   # (2026-12-03, user) per-project times
    d, py = _env(name, proj, rec)
    for i, p in enumerate(proj["pairs"], 1):
        if p["parent"] in rec["pairs"]:
            continue
        H._checkout(d, p["parent"])
        t = time.monotonic()
        rc, log = H.sh([H.UV, "pip", "install", "-q", "--python", py, "--no-deps", "--exclude-newer", H.FIXED, "-e", "."],
                       cwd=d, timeout=1800)
        r = {"i": i, "commit": p["commit"], "install_rc": rc, "install_s": round(time.monotonic() - t, 1)}
        if rc:
            r.update(usable=False, why="does not install at the parent", tail=log.strip().splitlines()[-3:])
        else:
            c = _collect(d, py)
            r["collect"] = c
            r["usable"] = c["tests"] > 0
            r["why"] = None if r["usable"] else f"pytest collected no tests (exit {c['rc']})"
        rec["pairs"][p["parent"]] = r
        H.jdump(rec, path)
        print(time.strftime("%H:%M:%S"), name, i, p["parent"][:10], r.get("usable"), (r.get("collect") or {}).get("tests"),
              (r.get("collect") or {}).get("errors"), r.get("why") or "", flush=True)
    rec["done"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    H.jdump(rec, path)
    return rec


def _t(s):
    import calendar
    return calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))


def _start(name, rec):
    """The project's start: recorded since 2026-12-03; for the run of 2026-12-02, the creation (birth) time of its
    env-precheck directory, the first thing the project's step makes (right after it took the side lock)."""
    if rec.get("start"):
        return rec["start"], "recorded"
    import subprocess
    try:
        b = int(subprocess.run(["stat", "-c", "%W", os.path.join(H.HW, name, "env-precheck")], capture_output=True,
                               text=True).stdout.strip())
    except ValueError:
        b = 0
    return (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(b)), "env-precheck created") if b > 0 else (None, None)


def _main_slice(start, end):
    """B1 pairs on the main slice whose activity overlaps [start, end]: a pair's span as overlap_note.py takes it (from
    its plain run's start, base_outcomes.json's write time minus the row's base_s, to the last file written in its
    folder; the folder's first file minus 10 minutes when the row is unknown)."""
    import glob
    import json
    s0, e0 = _t(start), _t(end)
    out = []
    for proj_dir in sorted(glob.glob(os.path.join(H.W, "*", "b1"))):
        project = os.path.basename(os.path.dirname(proj_dir))
        rows = {}
        for f in glob.glob(os.path.join(H.HERE, "results", "b1", project, "rows.w*.jsonl")):
            for line in open(f):
                if line.strip():
                    r = json.loads(line)
                    rows[r["id"][:12]] = r
        for d in sorted(glob.glob(os.path.join(proj_dir, "*/"))):
            files = [os.path.join(dp, f) for dp, _, fs in os.walk(d) for f in fs]
            if not files:
                continue
            mt = [os.path.getmtime(f) for f in files]
            pair = os.path.basename(d.rstrip("/"))
            r = rows.get(pair)
            b = os.path.join(d, "base_outcomes.json")
            s = (os.path.getmtime(b) - r["base_s"]) if (r and r.get("base_s") and os.path.exists(b)) else min(mt) - 600
            if s < e0 and max(mt) > s0:
                out.append(f"{project} {pair}")
    return out


def write():
    sel = _selection()
    L = ["# Held-out projects: usable pairs (Step 4 pre-check)", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/heldout_precheck.py`. Step 4 is "
         "applied once, before any tool runs (SELECTION.md, clarification of 2026-12-02). Plain setup only: no RTS tool, "
         "no map, no test run. At each of the 50 pairs' parents: does the project install in its environment "
         "(`uv pip install --no-deps -e .` into the environment built from the test dependencies at the newest commit, "
         f"uv --exclude-newer {H.FIXED}) and does pytest collect tests (`--collect-only`, offline, no network namespace). "
         "A pair is usable when both hold; collection errors in some files are counted, not disqualifying. The failing "
         "share at the parent is not part of this pre-check: the B1 inclusion rule applies to it in the runs.", "",
         f"A project with fewer than {MIN_USABLE} usable pairs is replaced (Step 4) by the next package in the ranking "
         "that passes C0 to C8 and this same pre-check; the replacement is reported before it is made. After this file "
         "is committed with every project at 40 or more, the list is locked: from the first tool run on, no project is "
         "replaced for any reason.", "",
         "| # | Project | Usable pairs | Install fails | No tests collected | Pairs with collection errors | Tests collected (min-max) | Environment matches selection.json pins |",
         "|---|---|---|---|---|---|---|---|"]
    below, detail, times = [], [], []
    for k, proj in enumerate(sel["projects"], 1):
        name = proj["package"]
        rec = H.jload(os.path.join(H.HW, name, "precheck.json")) or {"pairs": {}}
        rows = [rec["pairs"].get(p["parent"]) for p in proj["pairs"]]
        done = [r for r in rows if r]
        use = sum(1 for r in done if r.get("usable"))
        inst = sum(1 for r in done if r.get("install_rc"))
        none = sum(1 for r in done if not r.get("install_rc") and not r.get("usable"))
        cerr = sum(1 for r in done if (r.get("collect") or {}).get("errors"))
        ns = [r["collect"]["tests"] for r in done if r.get("collect") and r["collect"]["tests"]]
        env = rec.get("env") or {}
        state = "" if len(done) == len(rows) else f" ({len(done)} of {len(rows)} checked)"
        L.append(f"| {k} | {name} | **{use}** of 50{state} | {inst} | {none} | {cerr} | "
                 f"{(str(min(ns)) + '-' + str(max(ns))) if ns else '-'} | "
                 f"{'yes' if env.get('pins_match') else ('no: ' + ', '.join(env.get('only_here', [])[:3] + ['selection: ' + x for x in env.get('only_in_selection', [])[:3]]) if env else '-')} |")
        if len(done) == len(rows) and use < MIN_USABLE:
            below.append(name)
        st, how = _start(name, rec)
        if st or rec.get("done"):
            times.append((k, name, st, how, rec.get("done")))
        bad = [(p, r) for p, r in zip(proj["pairs"], rows) if r and not r.get("usable")]
        if bad:
            detail += [f"### {name}", ""] + [f"- pair {r['i']} `{p['commit'][:10]}` (parent `{p['parent'][:10]}`): {r['why']}; "
                                             f"{' | '.join(r.get('tail') or (r.get('collect') or {}).get('tail') or [])[:300]}"
                                             for p, r in bad] + [""]
    L += ["", ("**Below 40: " + ", ".join(below) + ".** Step 4 applies; the replacement is reported before it is made."
               if below else "Every checked project has 40 or more usable pairs.") , ""]
    if times:   # (2026-12-03, user) so that overlaps with timed main-slice pairs can be traced
        L += ["## When each project was checked (UTC)", "",
              "One CPU (CPUQuota=100%), lowest priority, side slice. Start: the project's turn began (recorded from "
              "2026-12-03; for the run of 2026-12-02, the creation time of its env-precheck directory, the first thing its "
              "step makes). End: its last pair checked. Main-slice B1 pairs active in the window: a pair's span as "
              "`overlap_note.py` takes it (plain-run start to the last file written in its folder).", "",
              "| # | Project | Start | End | Minutes | Main-slice B1 pairs active in the window |", "|---|---|---|---|---|---|"]
        for k, name, st, how, en in times:
            mins = round((_t(en) - _t(st)) / 60, 1) if st and en else "-"
            ms = _main_slice(st, en) if st and en else []
            L.append(f"| {k} | {name} | {st or '-'}{' (' + how + ')' if how == 'env-precheck created' else ''} | {en or '-'} | "
                     f"{mins} | {', '.join(ms) if ms else 'none'} |")
        L.append("")
    if detail:
        L += ["## Pairs not usable", ""] + detail
    p = os.path.join(H.OUTD, "USABLE_PAIRS.md")
    open(p, "w").write("\n".join(L) + "\n")
    print(p, "below 40:", below)
    return below


def run():
    sel = _selection()
    if not str(sel.get("status", "")).startswith("final, confirmed"):
        sys.exit("the list is not confirmed")
    for proj in sel["projects"]:
        with H._turn(f"precheck {proj['package']}"):
            project(proj["package"], proj)
        write()
    return write()


if __name__ == "__main__":
    {"run": run, "write": write}[sys.argv[1]]()
