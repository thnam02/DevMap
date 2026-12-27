"""heldout_write.py: results/heldout/SELECTION.md and results/heldout/selection.json from heldout_select.py's walk."""
from __future__ import annotations

import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heldout_select as H  # noqa: E402


def _named_in_research(name):
    """research/ files naming the package by its bare name (dependency pins, requirements, test names, prose)."""
    r = subprocess.run(["grep", "-rliw", "--exclude-dir=__pycache__", "--exclude-dir=heldout", name,
                        os.path.join(H.ROOT, "research")], capture_output=True, text=True)
    return sorted(os.path.relpath(p, H.ROOT) for p in r.stdout.split())


def _nums(r):
    runs = r.get("runs") or {}
    off, old = runs.get("newest_offline") or {}, runs.get("oldest_offline") or {}
    f = lambda x: (f"{x.get('failed', 0) + x.get('errors', 0)} of {x.get('passed', 0) + x.get('failed', 0) + x.get('errors', 0)}"
                   f" ({100 * (x.get('fail_share') or 0):.1f}%)") if x.get("junit") else "-"
    return (r.get("test_files", "-"), off.get("secs", "-"), off.get("tests", "-"), f(off), f(old))


def _verdict(r):
    if r.get("pass") is True:
        return "**pass**"
    if "judgement" in r:
        return f"**judgement call, stopped**: {r['judgement']}"
    if r.get("pass") is None:
        return r.get("note", "")
    return f"fail {r.get('failed')}: {r.get('reason')}"


DRAFT = ("> **Draft, not final** (2026-12-02): this list is not confirmed. No tool (ValueRTS, testmon, NameRTS, EkstaP, "
         "TDAD) runs on any held-out project until the user confirms it.")
FINAL = ("> **Final, awaiting confirmation** (2026-12-02): six projects accepted by the rule. No tool (ValueRTS, testmon, "
         "NameRTS, EkstaP, TDAD) runs on any held-out project until the user confirms the list.")
CONFIRMED_ON = "2026-12-02"   # (user) the list confirmed; from this commit on the list and the criteria do not change
CONFIRMED = (f"> **Final, confirmed by the user on {CONFIRMED_ON}**: networkx, boto3, packaging, urllib3, s3transfer, "
             "fsspec, in that order. From this commit on the list and the criteria do not change. Held-out runs start "
             "only after B1 sqlalchemy and xarray, on the main slice, in list order, with the B1 protocol (50 pairs, "
             "scenarios S and F, all six tools, plain-run universe, v2.5.1); before the first one, the no-change check "
             "and the \"every tool ran\" check are run on it and reported. A miss or cost problem on a held-out project "
             "is diagnosed and reported; the tool is not changed.")
RECHECK = {   # candidates first rejected for a reason of our tooling, then checked again (user, 2026-12-02)
    "aiobotocore": "first check failed C6 on our uv (0.13.10; the project requires uv >=0.8.4,<0.10); checked again "
                   "with a separate uv in that range, for this probe only (the installed uv and every environment "
                   "untouched)",
    "botocore": "first check failed C6 because our test-dependency rule installed requirements-dev.txt together with "
                "its lock file (packaging 24.1 / 25.0); checked again with the lock file left out",
    "httpx": "first check failed C6: pytest stopped before collecting (PytestConfigWarning: Failed to import filter "
             "module 'trio', raised as an error by the project's own filterwarnings = [\"error\", ...] in pyproject.toml). "
             "trio was absent because our test-dependency rule found no test or dev requirements and installed none; the "
             "project's own scripts/install, run by its CI, installs the root requirements.txt, which pins trio 0.31.0 "
             "and pytest 8.4.1 at the fixed date. So the failure was ours, not the project's; checked again with the root "
             "requirements.txt as the rule's last step (only httpx reaches that step)",
    "cffi": "fails C2 because the wheel build needs the system header ffi.h, which this machine lacks (a system package "
            "was not installed); the outcome would be C2 anyway: the repository builds a C extension "
            "(src/c/_cffi_backend.c), so its wheel cannot be none-any",
}
ORG = {"networkx": "NetworkX developers (networkx org)", "boto3": "Amazon Web Services (boto org)",
       "packaging": "Python Packaging Authority (pypa)", "urllib3": "urllib3 maintainers (urllib3 org)",
       "s3transfer": "Amazon Web Services (boto org)", "aiobotocore": "aio-libs community (aio-libs org)",
       "fsspec": "fsspec maintainers (fsspec org)", "httpx": "Encode (encode org)"}


def write():
    walk = H.jload(os.path.join(H.OUTD, "walk.json")) or {"plan": [], "walk": []}
    top = H.jload(os.path.join(H.OUTD, "top-pypi-packages.json")) or {}
    ex = H.jload(os.path.join(H.OUTD, "exclusions.json")) or {}
    taken = [r for r in walk["plan"] if r.get("pass")] + [r for r in walk["walk"] if r.get("pass")]
    n_taken = len([r for r in walk["plan"] if r.get("pass")] + [r for r in walk["walk"] if r.get("pass")])
    L = ["# Held-out projects: selection by a fixed rule", "", (CONFIRMED if CONFIRMED_ON else FINAL) if n_taken >= H.WANT else DRAFT, "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/heldout_select.py` (walk) and "
         "`heldout_write.py`. Plain test suites only: no ValueRTS, testmon, NameRTS, EkstaP or TDAD run on any "
         "candidate, no map recorded; a candidate's source was read only for the criteria (language bytes, build and "
         "pytest configuration, test file names, test dependency declarations). Fixed date: "
         f"{H.FIXED}; commits, releases and dependencies (`uv --exclude-newer`) are taken before it.", "",
         "## Rule as applied", "",
         "- **C1** Python is the language with the most bytes among tracked source-code files; pytest is configured "
         "(pyproject `[tool.pytest]`, pytest.ini, setup.cfg `[tool:pytest]`, tox.ini), or there is a conftest.py, or the "
         "noxfile or a CI workflow runs pytest.",
         "- **C2** Every wheel of the latest release before the fixed date is `none-any`. Otherwise: a build backend that "
         "always compiles (meson-python, maturin, scikit-build-core, setuptools-rust, py-build-cmake) fails; any other "
         "backend has a wheel built from the default branch at the fixed date with no build options, and passes only "
         "if that wheel is `none-any`.",
         f"- **C3** At least {H.MIN_FILES} test files (pytest's default names `test_*.py`, `*_test.py`); the plain suite "
         f"at the newest qualifying commit, offline, takes over {H.MIN_SECS:g} s here (side slice, nice 19).",
         "- **C4** The suite runs at the newest qualifying commit online and offline (a network namespace with loopback "
         "only). A test that passes online and fails offline with a network error (DNS, connection, URL errors) fails C4.",
         "- **C5** The repository is not in the exclusion list below, and the package is not pytest, a pytest-dev "
         "project or a pytest plugin (name `pytest-*`, or the classifier `Framework :: Pytest`).",
         f"- **C6** Python 3.12. The {H.N_COMMITS} most recent qualifying commits: first-parent history of the default "
         "branch before the fixed date, each with its first parent, changing at least one non-test `.py` file (a test "
         "path: a `test`/`tests`/`testing` directory, `test_*.py`, `*_test.py`, `conftest.py`). One environment, built "
         "at the newest of them: the project editable with its test extras (`test`, `tests`, `testing`), dependency "
         "groups of those names and requirements files with `test` in the name, plus pytest; if it declares none of "
         "these, its `dev` ones. At the newest and at the oldest commit (the project reinstalled there, same "
         "environment) it installs, pytest collects tests, and at most 10% of the tests that ran fail (failed + errors "
         "over passed + failed + errors), offline. `pytest -p no:cacheprovider -p no:randomly "
         "--continue-on-collection-errors` with the project's own configuration, serial unless that configuration says "
         f"otherwise, limit {H.SUITE_LIMIT} s. \"Building\" was checked at the two ends; the pairs between are checked "
         "by the later runs (step 4).",
         f"- **C7** (added 2026-12-02 by the user, applied to every candidate from then on) The plain suite finishes "
         f"within {H.SUITE_LIMIT} s at the newest and at the oldest qualifying commit, offline. Reason: feasibility on one "
         "machine; decided before any tool ran on any candidate. setuptools (rank 10) is excluded by it.",
         "- **C8** (added 2026-12-02 by the user, decided before any tool ran on any candidate) The project's build "
         "configuration (pyproject.toml, setup.py or setup.cfg) is at the root of its repository; source in a subfolder "
         "(src/, lib/) is fine. A project that is one directory of a larger repository fails C8: the tool's documented "
         "limit since v2.2 is that the project is the whole git repository.",
         "- **Order** (2026-12-02): the criteria are evaluated in order, C1 to C8, before any judgement call; the first "
         "that fails is recorded (the suite runs for C3's time, C4, C6 and C7 happen only for a candidate that passes the "
         "cheap ones). Candidates checked before that date keep the result recorded then.",
         "- **C0** (added 2026-12-02 by the user, decided before any tool ran on any candidate) The package's PyPI "
         "metadata names a source repository; without one no criterion can be checked (protobuf, rank 32, fails it).",
         "- **Test dependencies** (2026-12-02): a lock file next to its source file (`requirements-dev-lock.txt` beside "
         "`requirements-dev.txt`) is not installed together with it, since the two can pin different versions; the "
         "source file is used.",
         "- **Judgement calls**: none remain (2026-12-02). A check that could not be carried out at all stops the walk "
         "with its error.", ""]
    L += ["## C5: exclusion list", "",
          "Built from the repository: every GitHub repository named in `research/` by URL or as an instance id "
          "(`owner__repo-N`), B1 (`b1.PROJECTS`), B1b (`results/b1b-*`), NameRTS's benchmark (`nrbench.py` and the "
          "paper's list); plus pytest, pytest-dev projects and pytest plugins.", "",
          "| Repository | Why | Named in (first files) |", "|---|---|---|"]
    for k in sorted(ex):
        L.append(f"| {k} | {'; '.join(ex[k]['roles'])} | {', '.join('`' + w + '`' for w in ex[k]['where'][:2])} |")
    L += ["", "Not excluded: a project named in `research/` only by its bare package name (a dependency pin, a "
          "requirements line, a test or module name, prose), not by its repository or as an instance id. For the "
          "plan's candidates and the projects taken:", ""]
    for n in H.PLAN + [r["package"] for r in walk["walk"] if r.get("pass")]:
        fs = _named_in_research(n)
        L.append(f"- {n}: " + (", ".join(f"`{f}`" for f in fs[:6]) + (f" and {len(fs) - 6} more" if len(fs) > 6 else "")
                              if fs else "not named"))
    L += ["", "## Step 1: the plan's six candidates", "",
          "| Candidate | Repository | Result | Test files | Suite s (newest, offline) | Tests | Failing, newest | Failing, oldest |",
          "|---|---|---|---|---|---|---|---|"]
    for r in walk["plan"]:
        L.append(f"| {r['package']} | {r.get('repository') or '-'} | {_verdict(r)} | " + " | ".join(str(x) for x in _nums(r)) + " |")
    L += ["", "mypy: 20 of 15,220 tests fail offline with a network error; the rule was fixed before probing and is "
          "applied as written (user, 2026-12-02)."]
    L += ["", "## Step 2: replacements from the top PyPI packages", "",
          f"List: hugovk/top-pypi-packages release `{top.get('tag')}` (published {top.get('published_at')}, the release "
          f"closest before 2026-11-01; data of {top.get('last_update')}), {top.get('url')} ({top.get('release')}). "
          "Walked from rank 1; every package looked at is listed, up to the last one taken.", "",
          "| Rank | Package | Repository | Result | Test files | Suite s | Tests | Failing, newest | Failing, oldest |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in walk["walk"]:
        L.append(f"| {r.get('rank')} | {r['package']} | {r.get('repository') or '-'} | {_verdict(r)} | "
                 + " | ".join(str(x) for x in _nums(r)) + " |")
    if walk.get("stopped"):
        s = walk["stopped"]
        L += ["", f"**Stopped for your answer at {s.get('package')}" + (f" (rank {s['rank']})" if s.get("rank") else "")
              + f": {s.get('why')}.**"]
    rc = [(r, RECHECK[r["package"]]) for r in walk["walk"] if r.get("package") in RECHECK]
    if rc:
        L += ["", "Checked again because the first rejection was a reason of our tooling, not of the project (2026-12-02):", ""]
        for r, why in rc:
            L.append(f"- {r['package']} (rank {r.get('rank')}): {why}; result: {_verdict(r)}")
    acc = [r for r in walk["plan"] if r.get("pass")] + [r for r in walk["walk"] if r.get("pass")]
    if acc:
        L += ["", "## Accepted projects", "", "| Project | Repository | Tests (newest commit, offline) | Suite seconds | Maintained by |",
              "|---|---|---|---|---|"]
        for r in acc:
            off = (r.get("runs") or {}).get("newest_offline") or {}
            L.append(f"| {r['package']} | {r.get('repository')} | {off.get('tests', '-')} | {off.get('secs', '-')} | "
                     f"{ORG.get(r['package'], (r.get('repository') or '').split('/')[-2] if r.get('repository') else '-')} |")
    L += ["", "## Step 3: final order", "",
          "Surviving plan candidates in the plan's order, then replacements in rank order.", ""]
    sel = []
    for i, r in enumerate(taken, 1):
        runs = r.get("runs") or {}
        off = runs.get("newest_offline") or {}
        sel.append({"order": i, "package": r["package"], "repository": r["repository"], "branch": r.get("branch"),
                    "pairs": [{"commit": c["commit"], "parent": c["parent"]} for c in r.get("commits", [])],
                    "suite_secs": off.get("secs"), "tests": off.get("tests"), "python": "3.12",
                    "test_deps": r.get("test_deps"), "pins": r.get("pins", [])})
        L += [f"### {i}. {r['package']}", "",
              f"Repository {r['repository']} (branch `{r.get('branch')}`); suite {off.get('secs')} s and {off.get('tests')} "
              f"tests at the newest commit (offline); test dependencies: {r.get('test_deps')}; "
              f"{len(r.get('pins', []))} pinned packages (selection.json).", "",
              "Pairs (commit / parent), newest first: " + ", ".join(f"`{c['commit'][:10]}`/`{c['parent'][:10]}`"
                                                                  for c in r.get("commits", [])), ""]
    if len(taken) < H.WANT:
        L += [f"{len(taken)} of {H.WANT} taken so far.", ""]
    L += ["## Step 4 (for the later runs)", "",
          "A pair that fails the inclusion rule (over 10% failing at the parent) is skipped like any other. If fewer "
          "than 40 of a project's 50 pairs are usable, the project is dropped and the next package in the ranking takes "
          "its place, decided from plain runs only.", "",
          "**Clarification of Step 4 (2026-12-02, decided before any tool ran on any held-out project):**", "",
          "1. Step 4 is applied once, before any tool runs, and never afterwards, as a pre-check of plain setup only "
          "(side slice, low priority, one CPU, no RTS tool and no map): for each of the six projects, at each of the 50 "
          "pairs' parents, does the project install in its environment and does pytest collect tests (collect-only, "
          "offline). Usable pairs per project are recorded in USABLE_PAIRS.md (`research/v2/heldout_precheck.py`).",
          "2. A project with fewer than 40 usable pairs in this pre-check is replaced by the next package in the ranking "
          "that passes C0 to C8 and the same pre-check. The replacement is reported before it is made.",
          "3. Once the pre-check is committed, the list is locked. From the first tool run on, no project is replaced "
          "for any reason: a project that ends below 40 usable pairs stays, and its count and the reasons are reported.",
          "4. The pre-check runs when the side slice is free and never beside a timed main-slice job with more than one "
          "CPU of its own (it is held to one CPU).", ""]
    os.makedirs(H.OUTD, exist_ok=True)
    open(os.path.join(H.OUTD, "SELECTION.md"), "w").write("\n".join(L) + "\n")
    H.jdump({"fixed_date": H.FIXED, "top_pypi": {k: top.get(k) for k in ("tag", "published_at", "url")},
             "projects": sel, "stopped": walk.get("stopped"),
             "status": (f"final, confirmed by the user on {CONFIRMED_ON}: the list and the criteria do not change"
                        if CONFIRMED_ON and len(sel) >= H.WANT else
                        ("final, awaiting confirmation (2026-12-02)" if len(sel) >= H.WANT else "draft, not final (2026-12-02)")
                        + ": no tool runs on these projects until the user confirms the list")}, os.path.join(H.OUTD, "selection.json"))
    print("\n".join(L[:12]))
