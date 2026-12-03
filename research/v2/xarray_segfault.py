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
    if os.environ.get("XRSEG_PY"):   # (2026-12-02) a scratch copy of the environment (the real one untouched)
        PL.PY = os.environ["XRSEG_PY"]
    # (2026-12-03) XRSEG_TREE: a tree of its own per concurrent arm (2026-12-02 the three gap arms shared "segv"; two
    # failed at checkout on its git index.lock)
    tree = PL.make_tree(os.environ.get("XRSEG_TREE") or "segv", commit)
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
    lab = os.environ.get("XRSEG_LABEL")
    if lab:   # (2026-12-03) a labelled run already done (e.g. by another side lane) is not run again
        b1.use("xarray")
        done = os.path.join(PL.WORK, "segv", f"full-{commit[:10]}-{lab}.json")
        run = done + ".running"
        if os.path.exists(done):
            print(f"{lab}: already done ({done}); not run again")
            return
        if os.path.exists(run):
            try:
                os.kill(int(open(run).read().strip() or 0), 0)
                print(f"{lab}: running in another lane ({run}); not run again")
                return
            except (OSError, ValueError):
                pass   # a marker left by a run that ended: run it
        os.makedirs(os.path.dirname(run), exist_ok=True)
        open(run, "w").write(str(os.getpid()))
        try:
            return _full(commit)
        finally:
            os.remove(run) if os.path.exists(run) else None
    return _full(commit)


def _full(commit):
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
           "stdout": so, "stderr": se, "cpus_allowed": sorted(os.sched_getaffinity(0))}
    # (2026-12-03) XRSEG_LABEL keeps each run's record apart (the single-core runs)
    lab = os.environ.get("XRSEG_LABEL")
    json.dump(res, open(os.path.join(d, f"full-{commit[:10]}{('-' + lab) if lab else ''}.json"), "w"), indent=1)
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


def variant(commit, target, n, block_h5py, cap=None):
    """TARGET n times (B1's 10 GB cap); block_h5py=1 puts a stub first on the path whose import of h5py fails, so h5py's
    HDF5 is never loaded beside netCDF4's (no environment is changed)."""
    tree = _tree(commit)
    d = os.path.join(PL.WORK, "segv")
    stub = os.path.join(d, "no-h5py")
    os.makedirs(stub, exist_ok=True)
    open(os.path.join(stub, "h5py.py"), "w").write("raise ImportError('h5py blocked for the diagnosis')\n")
    # xarray/tests/__init__.py imports h5py unguarded when h5netcdf is importable: h5netcdf is blocked too
    open(os.path.join(stub, "h5netcdf.py"), "w").write("raise ImportError('h5netcdf blocked for the diagnosis (it needs h5py)')\n")
    gb = PL.mem_limit_gb() if cap is None else float(cap)
    out = []
    for k in range(int(n)):
        e = PL.env(tree, [PL.PLUG])
        e["PYTHONFAULTHANDLER"] = "1"
        if block_h5py == "1":
            e["PYTHONPATH"] = stub + os.pathsep + e.get("PYTHONPATH", "")
        t = time.time()
        r = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:randomly", "-q", "--tb=no",
                            *PL.CFG["pytest_args"], target], cwd=tree, env=e, capture_output=True, text=True,
                           timeout=3600, preexec_fn=_cap(gb))
        text = r.stdout + r.stderr
        m = re.search(r'File "([^"]+)", line (\d+) in (\w+)', text.split("most recent call first", 1)[-1]) if "Fatal Python" in text else None
        summary = next((l for l in reversed(text.splitlines()) if re.search(r"\d+ (passed|failed|error)", l)), "")
        rec = {"run": k + 1, "h5py_blocked": block_h5py == "1", "cap_gb": gb or "none", "rc": r.returncode, "crashed": r.returncode == -11 or "Fatal Python" in text,
               "top_frame": f"{os.path.basename(m.group(1))}:{m.group(2)} {m.group(3)}" if m else None,
               "summary": summary.strip("= "), "secs": round(time.time() - t)}
        out.append(rec)
        print(json.dumps(rec), flush=True)
    name = (f"variant-{'noh5py' if block_h5py == '1' else 'asis'}-{'nocap' if not gb else str(int(gb)) + 'gb'}"
            f"{('-' + os.environ['XRSEG_LABEL']) if os.environ.get('XRSEG_LABEL') else ''}.json")
    prev = json.load(open(os.path.join(d, name))) if os.path.exists(os.path.join(d, name)) else []
    json.dump(prev + out, open(os.path.join(d, name), "w"), indent=1)


def _watched(cmd, cwd, env, cap_gb, so, se, timeout=3600):
    """Run CMD with the address-space cap; sample the process's threads, VmPeak and VmHWM every 0.5 s."""
    import threading
    peak = {"threads": 0, "vmpeak_kb": 0, "vmhwm_kb": 0}
    with open(so, "w") as o, open(se, "w") as er:
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=o, stderr=er, preexec_fn=_cap(cap_gb))
        def mon():
            while p.poll() is None:
                try:
                    for line in open(f"/proc/{p.pid}/status"):
                        k, _, v = line.partition(":")
                        if k == "Threads":
                            peak["threads"] = max(peak["threads"], int(v))
                        elif k == "VmPeak":
                            peak["vmpeak_kb"] = max(peak["vmpeak_kb"], int(v.split()[0]))
                        elif k == "VmHWM":
                            peak["vmhwm_kb"] = max(peak["vmhwm_kb"], int(v.split()[0]))
                except OSError:
                    pass
                time.sleep(0.5)
        th = threading.Thread(target=mon, daemon=True)
        th.start()
        t = time.time()
        try:
            rc = p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            p.kill()
            rc = "timeout"
        th.join(2)
    return rc, round(time.time() - t), peak


def capruns(commit, only=None):
    """(user, 2026-12-02) The plain run exactly as B1 runs it (its command, environment and CPU allowance, inside the
    main-slice unit this is started in), at COMMIT: (a) 10 GB address-space cap, (b) no cap, (c) 32 GB if (a) crashed and
    (b) did not. Per run: exit code, crashing test, peak threads, VmPeak, peak resident memory."""
    tree = _tree(commit)
    d = os.path.join(PL.WORK, "segv", "capruns")
    os.makedirs(d, exist_ok=True)
    tmp = os.path.join("/tmp", "proviso-tmp-b1-xarray", "w0")   # B1's worker TMPDIR
    os.makedirs(tmp, exist_ok=True)
    res = json.load(open(os.path.join(d, "capruns.json"))) if only and os.path.exists(os.path.join(d, "capruns.json")) else []
    plan = [only] if only else [("a", 10), ("b", 0)]
    k = 0
    while k < len(plan):
        label, gb = plan[k]
        b1.to_parent(tree, commit)
        e = PL.env(tree, [PL.PLUG])
        e["TMPDIR"] = tmp
        out = os.path.join(d, f"{label}-outcomes.json")
        if os.path.exists(out):
            os.remove(out)
        e["OUTCOMES_OUT"] = out
        e["PYTHONFAULTHANDLER"] = "1"
        cmd = [PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "outcomes", *PL.PYTEST, *PL.CFG["pytest_args"],
               *PL.CFG["targets"]]
        so, se = os.path.join(d, f"{label}.stdout"), os.path.join(d, f"{label}.stderr")
        rc, secs, peak = _watched(cmd, tree, e, gb, so, se)
        err = open(se).read()
        m = re.search(r"Fatal Python error: (\w+).*?\n\n(Current thread.*?)(?:\n\n|\Z)", err, re.S)
        frames = re.findall(r'File "([^"]+)", line (\d+) in (\w+)', m.group(2)) if m else []
        test = None
        for f, ln, fn in frames:
            if "/tests/" in f:
                test = f"{f.split('/xarray/tests/')[-1] if '/xarray/tests/' in f else f}:{ln} {fn}"
                break
        rec = {"run": label, "cap_gb": gb or "none", "rc": rc, "crashed": rc == -11, "secs": secs,
               "outcomes_written": os.path.exists(out), "outcomes": len(json.load(open(out))) if os.path.exists(out) else 0,
               "crash_test_frame": test, "crash_top_frame": (lambda f: f"{os.path.basename(f[0])}:{f[1]} {f[2]}")(frames[0]) if frames else None,
               "threads_peak": peak["threads"], "vmpeak_gb": round(peak["vmpeak_kb"] / 2 ** 20, 2),
               "rss_peak_gb": round(peak["vmhwm_kb"] / 2 ** 20, 2), "stderr": se}
        res.append(rec)
        print(json.dumps(rec), flush=True)
        if not only and label == "b" and res[0]["crashed"] and not rec["crashed"]:
            plan.append(("c", 32))
        k += 1
    json.dump(res, open(os.path.join(d, "capruns.json"), "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "full":
        full(a[1])
    elif a[0] == "capruns":
        capruns(a[1])
    elif a[0] == "capruns-one":
        capruns(a[1], only=(a[2], float(a[3])))
    elif a[0] == "variant":
        variant(a[1], a[2], a[3], a[4], *(a[5:6]))
    elif a[0] == "alone":
        alone(a[1], a[2])
    else:
        sys.exit(__doc__)
