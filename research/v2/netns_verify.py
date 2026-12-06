"""netns_verify.py (user, 2026-12-06): the held-out namespace from packaging on (heldout_b1.py NETNS2: the loopback as
on the host) checked on the selection probe's own suite runs, before urllib3 runs.

  python research/v2/netns_verify.py run P...   # per project: the probe's suite at its newest qualifying commit in NETNS2
  python research/v2/netns_verify.py write      # results/heldout/NETNS2_VERIFY.md (+ netns2_verify.json)

As the probe ran its offline suite (heldout_select.py check_run, _run_suite): the probe's repo at the newest qualifying
commit, the probe's venv with the project reinstalled there (`uv pip install --no-deps -e .`, online, as the probe
reinstalled it at the oldest commit), then `pytest -q -p no:cacheprovider -p no:randomly --continue-on-collection-errors`
with the project's own configuration, limit 3600 s, only the namespace prefix changed (NETNS2 for NETNS). Each test's
outcome is compared with the probe's online and offline runs (newest_online.xml, newest_offline.xml)."""
from __future__ import annotations

import json
import os
import sys
import time
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heldout_b1 as HB      # noqa: E402
import heldout_select as HS  # noqa: E402

OUT = os.path.join(HS.HW, "netns2-verify")
RES = os.path.join(HERE, "results", "heldout")


def outcomes(xml):
    out = {}
    for tc in ET.parse(xml).getroot().iter("testcase"):
        st, msg = "passed", ""
        for tag in ("failure", "error", "skipped"):
            e = tc.find(tag)
            if e is not None:
                st, msg = tag, (e.get("message") or "")[:200].replace("\n", " ")
                break
        out[f"{tc.get('classname')}::{tc.get('name')}"] = (st, msg)
    return out


def run(p):
    d = os.path.join(HS.HW, p, "repo")
    py = os.path.join(HS.HW, p, "venv", "bin", "python")
    newest = json.load(open(os.path.join(HS.HW, p, "result.json")))["commits"][0]["commit"]
    HS._checkout(d, newest)
    rc, log = HS.sh([HS.UV, "pip", "install", "-q", "--python", py, "--no-deps", "--exclude-newer", HS.FIXED, "-e", "."],
                    cwd=d, timeout=1800)
    if rc:
        raise SystemExit(f"{p}: does not reinstall at {newest[:10]}: {log[-400:]}")
    HB.netns_hosts()
    os.makedirs(OUT, exist_ok=True)
    xml = os.path.join(OUT, f"{p}.xml")
    cmd = HB.NETNS2 + [py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:randomly",
                       "--continue-on-collection-errors", f"--junitxml={xml}", "-o", "junit_family=xunit2"]
    env = {**{k: v for k, v in os.environ.items() if not k.startswith(("PROVISO", "COVMAP", "PYTEST_ADDOPTS"))},
           "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": os.path.join(HS.HW, p, "tmp")}
    os.makedirs(env["TMPDIR"], exist_ok=True)
    if os.path.exists(xml):
        os.remove(xml)
    t = time.monotonic()
    try:
        rc, log = HS.sh(cmd, cwd=d, timeout=HS.SUITE_LIMIT, env=env)
        res = {"rc": rc, "secs": round(time.monotonic() - t, 1), "tail": log.strip().splitlines()[-3:]}
    except Exception as e:  # noqa: BLE001  (timeout)
        res = {"error": repr(e)[:300], "secs": round(time.monotonic() - t, 1)}
    res.update({"commit": newest, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    json.dump(res, open(os.path.join(OUT, f"{p}.json"), "w"), indent=1)
    print(p, res, flush=True)


def table(projects, out):
    rows, data = [], {}
    for p in projects:
        jf, xml = os.path.join(out, f"{p}.json"), os.path.join(out, f"{p}.xml")
        if not os.path.exists(jf):
            rows.append(f"| {p} | not run | | | | |")
            continue
        r = json.load(open(jf))
        if "error" in r or (r.get("rc") or 0) < 0:   # killed (time limit or memory): no outcomes to compare
            why = (f"timed out at the {HS.SUITE_LIMIT} s limit" if "error" in r or r.get("secs", 0) >= HS.SUITE_LIMIT
                   else "killed (rc %s) by the side unit's 2 GB memory limit (OOM killer, journal)" % r.get("rc"))
            data[p] = {"run": r, "finished": False, "why": why}
            rows.append(f"| {p} | did not finish: {why} | {r.get('secs')} s | | | |")
            continue
        probe = json.load(open(os.path.join(HS.HW, p, "result.json")))["runs"]
        on, off = outcomes(os.path.join(HS.HW, p, "newest_online.xml")), outcomes(os.path.join(HS.HW, p, "newest_offline.xml"))
        new = outcomes(xml) if os.path.exists(xml) else {}
        keys = set(on) | set(new)
        d_on = sorted(k for k in keys if on.get(k, ("absent",))[0] != new.get(k, ("absent",))[0])
        d_off = sorted(k for k in set(off) | set(new) if off.get(k, ("absent",))[0] != new.get(k, ("absent",))[0])
        cnt = {s: sum(1 for v in new.values() if v[0] == s) for s in ("passed", "failure", "error", "skipped")}
        data[p] = {"run": r, "counts": cnt, "differ_from_online": [[k, on.get(k, ("absent", ""))[0], *new.get(k, ("absent", ""))]
                                                                   for k in d_on],
                   "differ_from_first_offline": [[k, off.get(k, ("absent", ""))[0], *new.get(k, ("absent", ""))] for k in d_off]}
        rows.append(f"| {p} | {len(new)} ({cnt['passed']} passed, {cnt['failure']} failed, {cnt['error']} errors, "
                    f"{cnt['skipped']} skipped) | {r.get('secs')} s | {probe['newest_online']['secs']} s / "
                    f"{probe['newest_offline']['secs']} s | **{len(d_on)}** | {len(d_off)} |")
    return rows, data


HEAD = ("| Project | Tests (NETNS2) | Suite s (NETNS2) | Probe online / offline s | Tests whose outcome differs from the "
        "probe's online run | ... from its first offline run (NETNS) |", "|---|---|---|---|---|---|")


def write(projects):
    rows, data = table(projects, OUT)
    old = os.path.join(OUT, "default-route")
    rows0, data0 = table(projects, old) if os.path.isdir(old) else ([], {})
    lines = ["# The held-out namespace from packaging on (NETNS2), checked on the probe's suites", "",
             "Written by `research/v2/netns_verify.py` (user, 2026-12-06). Each project's plain suite at its newest "
             "qualifying commit, run as the selection probe ran it, in `heldout_b1.py`'s NETNS2: loopback only, "
             "`localhost.` resolving as on the host (a bind-mounted hosts file), and a route for 240.0.0.0/4 to a dummy "
             "device, so that a connection there times out as on the host (urllib3's tarpit); every other outside "
             "address has no route, as in NETNS. One CPU, nice 19 (side lane), "
             "beside the main-slice lanes, so the seconds are not comparable with the probe's.", "",
             *HEAD, *rows, ""]
    for p, v in data.items():
        if v.get("differ_from_online"):
            lines += [f"{p}, differing from the online run:", ""]
            lines += [f"- `{k}`: online {a}, NETNS2 {b}{(': ' + m) if m else ''}" for k, a, b, m in v["differ_from_online"][:40]]
            lines.append("")
    if rows0:
        lines += ["## First version, with a default route to the dummy device (not used for any row)", "",
                  "Same check, 2026-12-06 04:51-05:26Z. Outcomes matched as below, but every outside connection timed out "
                  "as online instead of failing at once: botocore's credential lookup (instance metadata) waited about "
                  "2 s per client, so s3transfer's suite took 58 s (29 s of test time more than in NETNS, in 14 tests) "
                  "and boto3's reached 17% in 1,877 s (566 s for its whole suite in NETNS) before the side unit's memory limit "
                  "killed it. The route was narrowed to 240.0.0.0/4 before any project ran "
                  "in NETNS2.", "", *HEAD, *rows0, ""]
    open(os.path.join(RES, "NETNS2_VERIFY.md"), "w").write("\n".join(lines))
    data = {"current": data, "default_route": data0}
    json.dump(data, open(os.path.join(RES, "netns2_verify.json"), "w"), indent=1)
    print("written NETNS2_VERIFY.md")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        for p in sys.argv[2:]:
            run(p)
    else:
        write(sys.argv[2:] or ["urllib3", "packaging", "s3transfer", "fsspec", "boto3"])
