"""B1b environment quality: results/b1b/BASE_FAILURES.md.
  python research/v2/b1b_base_failures.py messages   # per environment, one instance's base failures re-run for messages
  python research/v2/b1b_base_failures.py write
Counts come from the rows (base_tests, base_failing, universe, universe_s). The rows keep no failure messages, so per
SWE environment the base-failing tests of one ok instance are run again in a scratch tree (fixed version on PYTHONPATH,
as B1b runs it; no install, no environment change), at most 400 of them, with pytest's short summary (-rfE)."""
from __future__ import annotations

import collections
import json
import os
import re
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1b as B  # noqa: E402
import pipeline as PL  # noqa: E402
import swe_probe as P  # noqa: E402

OUTJ = os.path.join(PL.BASE_WORK, "swe", "base_failure_messages.json")


def norm(msg):
    m = re.sub(r"0x[0-9a-fA-F]+|\d+(\.\d+)?", "N", msg)
    m = re.sub(r"'[^']{40,}'", "'...'", m)
    return m.strip()[:140]


def messages():
    meta, envs = P.load_instances(), B.envs_ok()
    rows = [r for r in B.rows().values() if r.get("status") == "ok"]
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["repo"], r["version"])].append(r)
    out = PL.jload(OUTJ, {}) or {}
    t = os.path.join(PL.BASE_WORK, "swe", "basefail-tree")
    for (repo, ver), rs in sorted(by.items()):
        key = f"{repo} {ver}"
        if key in out:
            continue
        r = max(rs, key=lambda r: r.get("base_failing", 0))   # the instance with most base failures
        d = os.path.join(PL.BASE_WORK, f"b1b-{repo}", "b1b", r["id"])
        base = PL.jload(os.path.join(d, "base_outcomes.json"), {})
        failing = sorted(n for n, (ok, _) in base.items() if not ok and "::" in n)
        if not failing:
            out[key] = {"instance": r["id"], "failing": 0, "messages": {}}
            continue
        step = max(1, len(failing) // 400)
        pick = failing[::step][:400]
        x = meta[r["id"]]
        B.configure(repo, envs[(repo, ver)])
        subprocess.run(["rm", "-rf", t])
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", P.repo_clone(repo), t], check=True)
        subprocess.run(["git", "-C", t, "checkout", "-q", "-f", x["base_commit"]], check=True)
        for what in ("test_patch", "patch"):
            if x.get(what):
                subprocess.run(["git", "-C", t, "apply", "-"], input=x[what] if x[what].endswith("\n") else x[what] + "\n",
                               text=True, capture_output=True)
        e = PL.env(t, [PL.PLUG])
        e["COLUMNS"] = "1000"   # pytest cuts short-summary lines to the terminal width
        try:
            p = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=no", "-rfE",
                                "-p", "no:randomly", *pick], cwd=t, env=e, capture_output=True, text=True, timeout=1800)
            text = p.stdout + p.stderr
        except subprocess.TimeoutExpired:
            text = "timeout"
        c = collections.Counter()
        for l in text.splitlines():
            m = re.match(r"(FAILED|ERROR) \S+ - (.*)", l)
            if m:
                c[norm(m.group(2))] += 1
        versions = {}
        for pkg in ("werkzeug", "flask", "jinja2", "markupsafe", "itsdangerous", "click", "pytest"):
            q = subprocess.run([PL.PY, "-c", f"import importlib.metadata as m; print(m.version('{pkg}'))"],
                               capture_output=True, text=True)
            if q.returncode == 0:
                versions[pkg] = q.stdout.strip()
        out[key] = {"instance": r["id"], "failing": len(failing), "rerun": len(pick), "messages": dict(c.most_common(8)),
                    "summary": (text.strip().splitlines() or [""])[-1][:200], "versions": versions}
        PL.jdump(out, OUTJ)
        print(key, r["id"], len(failing), "->", c.most_common(3), flush=True)
    subprocess.run(["rm", "-rf", t])
    PL.jdump(out, OUTJ)


def write():
    rows = list(B.rows().values())
    ok = [r for r in rows if r.get("status") == "ok"]
    msgs = PL.jload(OUTJ, {}) or {}
    L = ["# B1b environment quality: tests failing at base", "",
         "Per B1b instance: tests at base (the fixed version), failing at base, universe (tests with a record, not "
         "failing at base) and its plain-run time, from the rows. Failure messages: per environment, the base-failing "
         "tests of the instance with most of them, run again in a scratch tree (at most 400; no environment change). "
         "`research/v2/b1b_base_failures.py`.", "",
         "## Per SWE environment", "",
         "| Environment | Instances (ok) | Median share failing at base | Median universe (tests) | Median universe time (s) | Three most common failure messages (re-run instance) |",
         "|---|---|---|---|---|---|"]
    by = collections.defaultdict(list)
    for r in ok:
        by[(r["repo"], r["version"])].append(r)
    for (repo, ver), rs in sorted(by.items()):
        share = statistics.median(r.get("base_failing", 0) / max(1, r.get("base_tests", 1)) for r in rs)
        m = msgs.get(f"{repo} {ver}", {})
        top = "; ".join(f"{n} x `{k[:90]}`" for k, n in list((m.get("messages") or {}).items())[:3]) or \
              ("(no base failures)" if m.get("failing") == 0 else "(not re-run)")
        L.append(f"| {repo.split('__')[1]} {ver} | {len(rs)} | {100 * share:.1f}% | "
                 f"{statistics.median(r.get('universe', 0) for r in rs):.0f} | "
                 f"{statistics.median(r.get('universe_s', 0) for r in rs):.1f} | {top} |")
    fl = {k: v for k, v in msgs.items() if k.startswith("pallets__flask")}
    L += ["", "## flask", ""]
    for k, v in sorted(fl.items()):
        L.append(f"- {k}: {v.get('failing')} failing at base on {v.get('instance')}; installed versions "
                 f"{v.get('versions')}; most common: "
                 + "; ".join(f"{n} x `{m[:110]}`" for m, n in list((v.get('messages') or {}).items())[:3]))
    if fl:
        pk = sum(n for v in fl.values() for m, n in (v.get("messages") or {}).items() if "pkgutil.get_loader" in m)
        wz = sum(n for v in fl.values() for m, n in (v.get("messages") or {}).items() if "werkzeug.urls" in m)
        tot = sum(v.get("rerun") or 0 for v in fl.values())
        wv = sorted({(v.get("versions") or {}).get("werkzeug", "?") for v in fl.values()})
        L += ["", f"**Cause.** Of {tot} re-run failures across the flask environments, {pk} "
              f"({100 * pk / max(1, tot):.0f}%) are `DeprecationWarning: 'pkgutil.get_loader' is deprecated`: flask's "
              "own code calls `pkgutil.get_loader`, which Python 3.12 deprecates, and flask's pytest configuration "
              "turns warnings into errors, so every test that builds an app fails. "
              f"{wz} ({100 * wz / max(1, tot):.0f}%) are werkzeug's own deprecation of `werkzeug.urls.url_parse` "
              f"(werkzeug {', '.join(wv)} installed), failing the same way.", "",
              "**Proposed fix (not applied; no environment changed).**",
              "- werkzeug: pin `werkzeug<2.3` (e.g. 2.2.3, the last release before `url_parse` was deprecated) in the "
              "flask environments: removes the werkzeug part only.",
              "- `pkgutil.get_loader`: no package pin removes it; it comes from Python 3.12 itself, and Proviso needs "
              "3.12. It would need the test run to stop turning that one warning into an error (e.g. pytest "
              "`-W \"ignore:'pkgutil.get_loader' is deprecated:DeprecationWarning\"` for flask), a change to how B1b "
              "runs flask's tests, for you to decide.", ""]
    else:
        L += ["", "(flask messages not collected)", ""]
    other = {"mwaskom__seaborn 0.12": "pandas too new for these commits (`mode.use_inf_as_null` removed in pandas 2.x): "
                                      "a pin such as `pandas<2.1` would address most",
             "pydata__xarray 0.18": "pandas too new (`Grouper(base=...)`, `Index.get_loc(method=...)` removed in pandas 2.x)",
             "pydata__xarray 0.19": "pandas too new (same)", "pydata__xarray 2022.03": "pandas too new (same)"}
    L += ["Other environments with many base failures (not asked to fix; for the record): "
          + "; ".join(f"{k}: {v}" for k, v in other.items() if k in msgs) + ".", ""]
    # proposed rule
    excl = [r for r in ok if r.get("base_failing", 0) > 0.10 * max(1, r.get("base_tests", 1)) or r.get("universe_s", 0) < 5]
    L += ["## Proposed rule (not applied)", "",
          "An instance counts only if at most 10% of its tests fail at base and its universe takes at least 5 s. "
          f"It would exclude {len(excl)} of {len(ok)} ok instances:", "",
          "| Instance | Environment | Failing at base | Universe time (s) | Why |", "|---|---|---|---|---|"]
    for r in sorted(excl, key=lambda r: (r["repo"], r["version"], r["id"])):
        sh = r.get("base_failing", 0) / max(1, r.get("base_tests", 1))
        why = " and ".join(w for w, c in (("over 10% failing", sh > 0.10), ("universe under 5 s", r.get("universe_s", 0) < 5)) if c)
        L.append(f"| {r['id']} | {r['repo'].split('__')[1]} {r['version']} | {r.get('base_failing')}/{r.get('base_tests')} "
                 f"({100 * sh:.0f}%) | {r.get('universe_s')} | {why} |")
    # tool version per row
    c = collections.Counter(((r.get("proviso") or {}).get("commit"), (r.get("proviso") or {}).get("tag") or
                             {"9e6e45f6da7b": "proviso-v2.3.1", "a36ffe0eb513": "proviso-v2.3.2"}.get(
                                 (r.get("proviso") or {}).get("commit"))) for r in rows)
    diff_sel, diff_miss, both = [], [], 0
    for r in ok:
        t = (r.get("R") or {}).get("tools") or {}
        if "proviso" in t and "proviso-v2.3.2" in t and "error" not in t["proviso-v2.3.2"]:
            both += 1
            a, b = t["proviso"], t["proviso-v2.3.2"]
            if a.get("selected") != b.get("selected"):
                diff_sel.append(r["id"])
            if sorted(a.get("missed") or []) != sorted(b.get("missed") or []):
                diff_miss.append(r["id"])
    L += ["", "## Tool version of each B1b row's main `proviso` column", "",
          "| proviso.commit | Tag | Rows |", "|---|---|---|"] + [f"| {k[0]} | {k[1]} | {n} |" for k, n in c.most_common()]
    L += ["", f"Rows with both the main column and the offline v2.3.2 selection (tools[proviso-v2.3.2]): {both}; "
          f"selected tests differ in {len(diff_sel)}{' (' + ', '.join(diff_sel[:8]) + ')' if diff_sel else ''}; "
          f"missed tests differ in {len(diff_miss)}{' (' + ', '.join(diff_miss[:8]) + ')' if diff_miss else ''}. "
          "Rows recorded after the switch (v2.3.2) have no separate offline column: their main column is v2.3.2.", ""]
    open(os.path.join(B.OUT, "BASE_FAILURES.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:30]))


if __name__ == "__main__":
    {"messages": messages, "write": write}[sys.argv[1]]()
