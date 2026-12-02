"""xarray_segfault.py (user, 2026-12-02): read-only diagnosis of B1 xarray's empty plain runs (all 50 pairs skipped on
v2.5.1: "does not build here: 0 of 0 test files"). The tool is not changed.

  xarray_segfault.py full COMMIT          the plain run at COMMIT as B1 runs it (10 GB address-space cap), pytest -v,
                                          faulthandler on, stdout and stderr kept whole -> <PROVISO_WORK>/xarray/segv/
  xarray_segfault.py alone COMMIT TARGET  TARGET (a test file or node) alone three ways: 10 GB cap, no cap, 32 GB cap;
                                          exit status and peak resident memory (GNU time) each"""
from __future__ import annotations

import json
import os
import re
import resource
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402

OUT = None


def _tree(commit):
    b1.use("xarray")
    tree = PL.make_tree("segv", commit)
    b1.use_targets(tree)
    b1.to_parent(tree, commit)
    return tree


def _cap(gb):
    def f():
        if gb:
            lim = int(gb * 2 ** 30)
            resource.setrlimit(resource.RLIMIT_AS, (lim, lim))
    return f


def full(commit):
    tree = _tree(commit)
    d = os.path.join(PL.WORK, "segv")
    os.makedirs(d, exist_ok=True)
    e = PL.env(tree, [PL.PLUG])
    e["OUTCOMES_OUT"] = os.path.join(d, f"outcomes-{commit[:10]}.json")
    e["PYTHONFAULTHANDLER"] = "1"
    so, se = os.path.join(d, f"full-{commit[:10]}.stdout"), os.path.join(d, f"full-{commit[:10]}.stderr")
    t = time.time()
    with open(so, "w") as o, open(se, "w") as er:
        r = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "outcomes", "-p", "no:randomly",
                            "--maxfail=1000000", "--tb=no", "-v", "--continue-on-collection-errors", *PL.CFG["pytest_args"],
                            *PL.CFG["targets"]], cwd=tree, env=e, stdout=o, stderr=er, timeout=3600,
                           preexec_fn=_cap(PL.mem_limit_gb()))
    lines = open(so).read().splitlines()
    last = [l for l in lines if "::" in l][-3:]
    err = open(se).read()
    m = re.search(r"Fatal Python error: (\w+).*?\n\n(Current thread.*?)(?:\n\n|\Z)", err, re.S)
    res = {"commit": commit, "cap_gb": PL.mem_limit_gb(), "rc": r.returncode, "secs": round(time.time() - t),
           "outcomes_written": os.path.exists(e["OUTCOMES_OUT"]), "last_test_lines": last,
           "fatal": m.group(1) if m else None, "python_stack": (m.group(2) if m else err[-3000:])[:4000],
           "extension_modules": (re.search(r"Extension modules: (.*)", err) or [None, ""])[1][:600],
           "dmesg": subprocess.run(["bash", "-c", "dmesg 2>/dev/null | grep -i segfault | tail -3"], capture_output=True,
                                   text=True).stdout.strip(),
           "stdout": so, "stderr": se}
    json.dump(res, open(os.path.join(d, f"full-{commit[:10]}.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("python_stack",)}, indent=1))
    print(res["python_stack"][:3000])


def alone(commit, target):
    tree = _tree(commit)
    d = os.path.join(PL.WORK, "segv")
    os.makedirs(d, exist_ok=True)
    out = []
    for label, gb in (("10 GB cap", 10), ("no cap", 0), ("32 GB cap", 32)):
        e = PL.env(tree, [PL.PLUG])
        e["PYTHONFAULTHANDLER"] = "1"
        tf = os.path.join(d, "time.txt")
        t = time.time()
        r = subprocess.run(["/usr/bin/time", "-v", "-o", tf, PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p",
                            "no:randomly", "-q", "--tb=line", *PL.CFG["pytest_args"], target], cwd=tree, env=e,
                           capture_output=True, text=True, timeout=3600, preexec_fn=_cap(gb))
        tt = open(tf).read() if os.path.exists(tf) else ""
        rss = re.search(r"Maximum resident set size \(kbytes\): (\d+)", tt)
        sig = re.search(r"Command terminated by signal (\d+)", tt)
        text = r.stdout + r.stderr
        summary = next((l for l in reversed(text.splitlines()) if re.search(r"\d+ (passed|failed|error)", l)), "")
        rec = {"how": label, "cap_gb": gb, "rc": r.returncode, "signal": int(sig.group(1)) if sig else None,
               "crashed": bool(sig) or "Segmentation fault" in text, "summary": summary.strip("= "),
               "peak_rss_mb": round(int(rss.group(1)) / 1024) if rss else None, "secs": round(time.time() - t),
               "fatal": (re.search(r"Fatal Python error: .*", text) or [None])[0]}
        out.append(rec)
        print(json.dumps(rec), flush=True)
    json.dump({"commit": commit, "target": target, "runs": out},
              open(os.path.join(d, f"alone-{commit[:10]}-{re.sub(r'[^A-Za-z0-9]+', '_', target)[-60:]}.json"), "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "full":
        full(a[1])
    elif a[0] == "alone":
        alone(a[1], a[2])
    else:
        sys.exit(__doc__)
