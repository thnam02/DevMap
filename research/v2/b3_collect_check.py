"""b3_collect_check.py (user, 2026-12-14): B3's collect-only check (b3.collect_text) alone, on stored B3 cases, after
its fix (the plugin folder on its path; a run that ends before collecting raises). No row is written or changed and no
test runs: for each case the patched tree is rebuilt in worker tree w<i> as run_case_once builds it (the base with the
reference tests, SWE-bench's install-step edits stripped, the agent patch applied), then pytest --collect-only runs on
the test files the case's stored full run recorded as failing at file level (A_outcomes.json, base failures left out
as run_case_once leaves them out), and the tree goes back to the base.

Per case it reports both calls on the same tree:
  - after the fix: b3.collect_text as it now is (its exit, pytest's collection summary, the files that still fail to
    collect, the first error line of each), or the error it raised;
  - before the fix: the same pytest call with the old environment (PL.env(tree), without the plugin folder), read the
    old way (b3.collect_errored), which is what the stored row went through.
  - fail-loud test (--loud): collect_text with a plugin that does not exist must raise.
Output: results/b3/collect_check/<case>.json and one summary line per case on stdout.

  python research/v2/b3_collect_check.py CASE_ID [CASE_ID ...] [--loud]
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b3 as B3  # noqa: E402

PL, b1, b1b, swe_envlock = B3.PL, B3.b1, B3.b1b, B3.swe_envlock
OUTD = os.path.join(B3.OUT, "collect_check")
SUMMARY = re.compile(r"\b(no tests|\d+ tests?) collected\b.*|\b\d+ errors? in [\d.]+s\b.*|.*errors? during collection.*")


def first_errors(lines, files):
    """file -> the first 'E   ...' line after its 'ERROR collecting' header (the error pytest reports)."""
    out = {}
    for k, l_ in enumerate(lines):
        m = re.search(r"ERROR collecting (\S+)", l_)
        if m and m.group(1) in files and m.group(1) not in out:
            nxt = next((x.strip() for x in lines[k + 1:k + 80] if x.startswith("E ")), "")
            out[m.group(1)] = nxt[:200]
    return out


def summary_line(lines):
    return next((l_.strip() for l_ in reversed(lines) if SUMMARY.search(l_)), None)


def check(cid, i, loud):
    iid = cid.split("::")[0]
    repo = iid.rsplit("-", 1)[0]
    limit = B3.SUITE_LIMIT.get(repo, B3.DEFAULT_LIMIT)   # the case's own phase (sympy 3600 s, the rest 1800 s)
    B3.META = B3.P.load_instances()
    found = [(x, c) for x, cs in B3.cases(limit) for c in cs if c["id"] == cid]
    if not found:
        raise SystemExit(f"{cid}: not a B3 case")
    x, c = found[0]
    meta = B3.META[iid]
    py = b1b.envs_ok()[(repo, x["version"])]
    lk = swe_envlock.hold(py, wait_busy=True, log=B3.log)
    res = {"id": cid, "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "env_lock": lk,
           "worker_tree": f"w{i}"}
    tree = f = None
    try:
        B3.configure(repo, x["version"], py)
        d = os.path.join(PL.WORK, "b3", iid)
        cd = os.path.join(d, re.sub(r"[^A-Za-z0-9_.-]+", "_", f"{c['split']}-{c['submission']}"))
        outc = PL.jload(os.path.join(cd, "A_outcomes.json"), None)
        base = PL.jload(os.path.join(d, "base_outcomes.json"), None)
        if not outc or not base:
            raise SystemExit(f"{cid}: stored outcomes missing ({cd})")
        ok = PL.ok_filter(PL.failing(base))
        files = sorted(n for n in PL.failing(outc) if ok(n) and "::" not in n)
        res["files_failing_in_full_run"] = len(files)
        tree, f, _ = B3.base_tree(meta, i)
        patch = B3.patch_text(c)
        tp_files = set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", meta.get("test_patch") or ""))
        agent, _ = B3.E.without_files(patch, tp_files)

        def base_text(p_):
            p_ = os.path.join(tree, p_)
            return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
        agent, _ = B3.IE.strip(agent, repo, meta.get("version") or "", base_text)
        B3.apply_forward(tree, agent)
        # after the fix
        t = time.time()
        try:
            lines = B3.collect_text(tree, files)
            still = B3.collect_errored(lines, files)
            res["after_fix"] = {"raised": None, "summary": summary_line(lines), "still_failing": len(still),
                                "collected_now": len(files) - len(still), "still_failing_files": still,
                                "first_error": first_errors(lines, still), "secs": round(time.time() - t, 1)}
        except RuntimeError as e:
            res["after_fix"] = {"raised": str(e)[:400], "secs": round(time.time() - t, 1)}
        # before the fix: the old call, read the old way
        t = time.time()
        r = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:randomly", "--collect-only", "-q",
                            *PL.CFG["pytest_args"], *files], cwd=tree, env=PL.env(tree), capture_output=True, timeout=900)
        old = ((r.stdout or b"") + (r.stderr or b"")).decode(errors="replace").splitlines()
        old_still = B3.collect_errored(old, files)
        res["before_fix"] = {"exit": r.returncode, "summary": summary_line(old), "still_failing": len(old_still),
                             "read_as_collected": len(files) - len(old_still), "still_failing_files": old_still,
                             "last_line": next((l_.strip() for l_ in reversed(old) if l_.strip()), ""),
                             "secs": round(time.time() - t, 1)}
        af = res["after_fix"]
        res["same_answer"] = (af.get("raised") is None and sorted(af["still_failing_files"]) == sorted(old_still))
        if loud:
            keep = list(PL.CFG["pytest_args"])
            PL.CFG["pytest_args"] = keep + ["-p", "b3_collect_check_no_such_plugin"]
            try:
                B3.collect_text(tree, files[:1])
                res["fail_loud"] = "NOT RAISED: a start-up error was read as collected"
            except RuntimeError as e:
                res["fail_loud"] = "raised: " + str(e)[:300]
            finally:
                PL.CFG["pytest_args"] = keep
    finally:
        if tree and f:
            b1.to_parent(tree, f)
        swe_envlock.release()
    os.makedirs(OUTD, exist_ok=True)
    json.dump(res, open(os.path.join(OUTD, re.sub(r"[^A-Za-z0-9_.-]+", "_", cid) + ".json"), "w"), indent=1)
    af, bf = res["after_fix"], res["before_fix"]
    print(f"{cid}: {len(files)} file(s) failing in the full run; after the fix: "
          + (f"RAISED {af['raised'][:160]}" if af.get("raised") else
             f"{af['still_failing']} still fail to collect, {af['collected_now']} collect ({af['summary']})")
          + f"; before the fix: exit {bf['exit']}, {bf['still_failing']} read as failing, {bf['read_as_collected']} read "
            f"as collected (last line: {bf['last_line'][:120]}); same answer: {res['same_answer']}"
          + (f"; fail-loud: {res['fail_loud'][:120]}" if loud else ""))
    return res


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        sys.exit(__doc__)
    B3.STEPS = B3.STEPS or B3.Steps()   # b3.run() sets this up (instrument); base_tree times its install step with it
    for cid in a:
        check(cid, 0, "--loud" in sys.argv)


if __name__ == "__main__":
    main()
