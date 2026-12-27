"""Agent regression rate over time and by agent strength (user, 2026-12-10): read-only, from SWE-bench's published
evaluation reports, on exactly the population behind the paper's corrected figure (6,270 regressing of 42,116 scanned
patches, results/swe/INSTALL_EDITS_POPULATION.md).

  python3 research/v2/swe_trend.py fetch     pin the experiments repository to the scan's date, list and fetch the
                                             report.json files (S3, anonymous HTTPS) into $PROVISO_WORK/swe/trend/
  python3 research/v2/swe_trend.py recount   the population again from the fetched reports, by swe_regressions.py's
                                             rules and the sphinx artifact removal; compared with the stored figures
  python3 research/v2/swe_trend.py tables    results/swe/REGRESSION_TREND.md (only when the recount matches)
  python3 research/v2/swe_trend.py splits    appends sections 8 and 9 to it (user, 2026-12-10): "fixed but broke"
                                             over the patches that fix the issue; B3's cases by agent strength and date

Pinning (user, 2026-12-10): the experiments repository (github.com/swe-bench/experiments) is cloned treeless with its
history and checked out at its last commit on or before the commit time of 004b7db ("SWE-bench agent regressions",
2026-11-06 02:28:02 +11:00 = 2026-11-05T15:28:02Z), which stored the scan's results. The submissions, their metadata.yaml
and results/results.json come from that commit only. report.json is fetched only for those submissions and only for the
eight repositories of the scan (swe_regressions.USABLE), from s3://swe-bench-submissions. Submissions whose logs are
in their own GitHub repository (metadata.yaml assets.repo) were read from that repository by the scan
(swe_regressions.reports_git: a depth-1 clone, logs/<instance>/report.json); they are fetched the same way (user,
2026-12-10): anonymous, read-only, a blob-less clone with history checked out at its last commit on or before the scan
time, or at its current state when it has none that early, marked "not pinned" in the manifest and the report. One process, a few
threads, waiting at swe_regressions' side gate (sidegate.gate: side.hold, the memory guard's side.pause) and while
overnight/main.window exists, before every submission. Cache: $PROVISO_WORK/swe/trend/ (not committed), with
manifest.jsonl (submission, instances, bytes, fetch time). Stops before downloading when the listing exceeds 5 GB or
the projected time exceeds 3 h (user's limits), writing trend/STOPPED with the numbers."""
from __future__ import annotations

import collections
import concurrent.futures as cf
import glob
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import swe_regressions as SR  # noqa: E402  (USABLE, log_location, report_body: the scan's own rules)
import sidegate  # noqa: E402

RES = os.path.join(HERE, "results", "swe")
PW = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
T = os.path.join(PW, "swe", "trend")
EXP = os.path.join(T, "experiments")
CACHE = os.path.join(T, "reports")
MANIFEST = os.path.join(T, "manifest.jsonl")
LISTING = os.path.join(T, "listing.jsonl")
PIN = os.path.join(T, "pin.json")
STOPPED = os.path.join(T, "STOPPED")
LOG = os.path.join(T, "fetch.log")
OV = os.path.join(PW, "overnight")
SCAN_TIME = "2026-11-05T15:28:02Z"     # commit time of 004b7db
SPLITS = ["verified", "lite", "test"]    # swe_regressions.py's default --splits
BUCKET_URL = "https://swe-bench-submissions.s3.amazonaws.com/"
MAX_BYTES = 5 * 1024 ** 3
MAX_S = 3 * 3600
THREADS = 4
TARGET = {"scanned": 42116, "regressing": 6270, "genuine": 6912, "rows": 7081, "submissions": 212, "artifacts": 642}


def say(msg):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}"
    print(line, flush=True)
    os.makedirs(T, exist_ok=True)
    with open(LOG, "a") as fh:
        fh.write(line + "\n")


def wait_gate(item):
    """sidegate (side.hold, side.pause), then the quiet-machine window, then trend/PAUSE (user, 2026-12-09: written by
    sqlapace.sh when a B1 sqlalchemy pair runs over 15% slower than the earlier median; removed when sqlalchemy ends)"""
    sidegate.gate(item)
    told = False
    while os.path.exists(os.path.join(OV, "main.window")) or os.path.exists(os.path.join(T, "PAUSE")):
        if not told:
            why = "overnight/main.window" if os.path.exists(os.path.join(OV, "main.window")) else "trend/PAUSE"
            say(f"waiting: {why} exists (before {item})")
            told = True
        time.sleep(60)
        sidegate.gate(item)


def git(*a, check=True):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    r = subprocess.run(["git", "-C", EXP, *a], capture_output=True, text=True, env=env)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(a)}: {r.stderr[:300]}")
    return r.stdout


def get(url, tries=4):
    url = urllib.parse.quote(url, safe=":/?&=%")
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-script"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404) or k == tries - 1:
                return e.code, b""
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                return repr(e)[:120], b""
        time.sleep(2 * (k + 1))
    return "failed", b""


# --------------------------------------------------------------------------------------------- pin

def pin():
    if os.path.exists(PIN):
        return json.load(open(PIN))
    wait_gate("clone experiments")
    if not os.path.isdir(os.path.join(EXP, ".git")):
        os.makedirs(T, exist_ok=True)
        say("cloning github.com/swe-bench/experiments (treeless: commits only; trees and blobs on demand)")
        r = subprocess.run(["git", "clone", "-q", "--filter=tree:0", "--no-checkout",
                            "https://github.com/swe-bench/experiments.git", EXP], capture_output=True, text=True,
                           env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
        if r.returncode:
            raise SystemExit(f"clone failed: {r.stderr[:300]}")
    commit = git("rev-list", "-1", f"--before={SCAN_TIME}", "HEAD").strip()
    info = git("log", "-1", "--format=%H %cI %s", commit).strip()
    git("sparse-checkout", "set", "--no-cone", "/evaluation/*/*/metadata.yaml", "/evaluation/*/*/results/results.json")
    git("-c", "advice.detachedHead=false", "checkout", "-q", commit)
    subs = {}
    for split in SPLITS:
        out = git("ls-tree", "-d", "--name-only", f"{commit}:evaluation/{split}", check=False)
        subs[split] = sorted(x for x in out.split() if x)
    p = {"commit": commit, "commit_info": info, "remote_head_at_clone": git("rev-parse", "refs/remotes/origin/HEAD", check=False).strip(),
         "scan_time": SCAN_TIME, "submissions": subs, "pinned_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(p, open(PIN, "w"), indent=1)
    say(f"pinned to {info}; submissions: " + ", ".join(f"{s} {len(v)}" for s, v in subs.items()))
    return p


# --------------------------------------------------------------------------------------------- listing and fetch

def s3_list(prefix):
    """[(key, size)] of report.json files under prefix/<repo>- for the eight repositories (ListObjectsV2, anonymous)"""
    out = []
    ns = "{http://s3.amazonaws.com/doc/2006-03-01/}"
    for repo in SR.USABLE:
        token = None
        while True:
            q = {"list-type": "2", "prefix": f"{prefix}/{repo}-"}
            if token:
                q["continuation-token"] = token
            st, body = get(BUCKET_URL + "?" + urllib.parse.urlencode(q), tries=5)
            if st != 200:
                raise RuntimeError(f"list {prefix}/{repo}-: {st}")
            x = ET.fromstring(body)
            for c in x.findall(ns + "Contents"):
                k = c.find(ns + "Key").text
                if k.endswith("/report.json"):
                    out.append((k, int(c.find(ns + "Size").text)))
            if (x.findtext(ns + "IsTruncated") or "false") == "true":
                token = x.findtext(ns + "NextContinuationToken")
            else:
                break
    return out


def listing(p):
    done = {}
    if os.path.exists(LISTING):
        for line in open(LISTING):
            r = json.loads(line)
            done[(r["split"], r["name"])] = r
    for split, names in p["submissions"].items():
        for name in names:
            if (split, name) in done:
                continue
            wait_gate(f"list {split}/{name}")
            kind, where = SR.log_location(os.path.join(EXP, "evaluation", split, name), split, name)
            r = {"split": split, "name": name, "kind": kind, "where": where, "keys": []}
            if kind == "s3":
                r["keys"] = s3_list(where)
            else:
                r.update(git_list(split, name, where))
            with open(LISTING, "a") as fh:
                fh.write(json.dumps(r) + "\n")
            done[(split, name)] = r
    return done


def git_list(split, name, url):
    """A GitHub-hosted submission: blob-less clone with history; the commit (last on or before the scan time, else the
    current head, "not pinned"); the report.json paths of the eight repositories there, as reports_git chose them."""
    d = os.path.join(T, "git", split, name)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    if not os.path.isdir(os.path.join(d, ".git")):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        r = subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", url, d], capture_output=True,
                           text=True, env=env)
        if r.returncode:
            return {"keys": [], "error": f"clone failed: {r.stderr[:200]}", "pinned": False, "commit": None}
    g = lambda *a: subprocess.run(["git", "-C", d, *a], capture_output=True, text=True, env=env).stdout.strip()  # noqa: E731
    c = g("rev-list", "-1", f"--before={SCAN_TIME}", "HEAD")
    pinned = bool(c)
    c = c or g("rev-parse", "HEAD")
    names = g("ls-tree", "-r", "--name-only", c).split("\n")
    want = [n for n in names if n.startswith("logs/") and n.endswith("report.json")
            and len(n.split("/")) > 2 and any(n.split("/")[1].startswith(rp + "-") for rp in SR.USABLE)]
    return {"keys": [[n, 0] for n in want], "pinned": pinned, "commit": c,
            "commit_date": g("log", "-1", "--format=%cI", c)}


def git_fetch(split, name, r):
    """Check the report.json files out at the listed commit (blobs fetched on demand) and copy them to the cache."""
    d = os.path.join(T, "git", split, name)
    out = os.path.join(CACHE, split, name)
    os.makedirs(out, exist_ok=True)
    a = time.time()
    want = [k for k, _ in r["keys"]]
    for i in range(0, len(want), 200):
        subprocess.run(["git", "-C", d, "-c", "advice.detachedHead=false", "checkout", "-q", r["commit"], "--",
                        *want[i:i + 200]], capture_output=True, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    n, b, bad = 0, 0, []
    for k in want:
        src = os.path.join(d, k)
        inst = k.split("/")[1]
        if os.path.exists(src):
            body = open(src, "rb").read()
            tmp = os.path.join(out, inst + ".json.tmp")
            open(tmp, "wb").write(body)
            os.replace(tmp, os.path.join(out, inst + ".json"))
            n, b = n + 1, b + len(body)
        else:
            bad.append(inst)
    return {"split": split, "name": name, "source": "github:" + r["where"], "commit": r["commit"],
            "commit_date": r.get("commit_date"), "pinned": r.get("pinned", False), "instances": n, "failed": bad,
            "bytes": b, "secs": round(time.time() - a, 1), "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def fetch():
    p = pin()
    L = listing(p)
    n = sum(len(r["keys"]) for r in L.values())
    s3n = sum(len(r["keys"]) for r in L.values() if r["kind"] == "s3")
    s3size = sum(s for r in L.values() if r["kind"] == "s3" for _, s in r["keys"])
    gitn = n - s3n
    size = s3size + gitn * (s3size / max(1, s3n))   # git blob sizes are not known before the checkout: at the S3 mean
    git_hosted = sorted(f"{s}/{nm}" for (s, nm), r in L.items() if r["kind"] == "git")
    say(f"listing: {len(L)} submissions, {n} report.json files ({s3n} on S3, {s3size / 1e9:.2f} GB; {gitn} in "
        f"{len(git_hosted)} GitHub-hosted submissions, estimated at the S3 mean), about {size / 1e9:.2f} GB in all; "
        f"GitHub-hosted: {git_hosted[:20]}"
        + "; not pinned (no commit on or before the scan time): "
        + str(sorted(f"{s}/{nm}" for (s, nm), r in L.items() if r["kind"] == "git" and not r.get("pinned"))))
    if size > MAX_BYTES:
        open(STOPPED, "w").write(f"listing {size} bytes > 5 GB ({n} files)\n")
        raise SystemExit(say(f"STOPPED: {size / 1e9:.2f} GB is over the 5 GB limit; nothing downloaded"))
    manifest = {}
    if os.path.exists(MANIFEST):
        for line in open(MANIFEST):
            r = json.loads(line)
            manifest[(r["split"], r["name"])] = r
    got, active = 0, 0.0
    for (split, name), r in sorted(L.items()):
        if (split, name) in manifest or not r["keys"]:
            continue
        wait_gate(f"fetch {split}/{name}")
        if r["kind"] == "git":
            a = time.time()
            m = git_fetch(split, name, r)
            got += m["instances"]
            active += m["secs"]
            with open(MANIFEST, "a") as fh:
                fh.write(json.dumps(m) + "\n")
            continue
        d = os.path.join(CACHE, split, name)
        os.makedirs(d, exist_ok=True)

        def one(ks):
            k, s = ks
            inst = k.rsplit("/", 2)[-2]
            path = os.path.join(d, inst + ".json")
            if os.path.exists(path) and os.path.getsize(path) == s:
                return inst, s, True
            st, body = get(BUCKET_URL + k)
            if st != 200:
                return inst, 0, False
            tmp = path + ".tmp"
            open(tmp, "wb").write(body)
            os.replace(tmp, path)
            return inst, len(body), True
        a = time.time()
        with cf.ThreadPoolExecutor(THREADS) as ex:
            res = list(ex.map(one, r["keys"]))
        bad = [i for i, _, ok in res if not ok]
        got += len(res)
        m = {"split": split, "name": name, "source": "s3://swe-bench-submissions/" + r["where"], "pinned": True,
             "instances": len(res) - len(bad), "failed": bad,
             "bytes": sum(b for _, b, _ in res), "secs": round(time.time() - a, 1),
             "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        with open(MANIFEST, "a") as fh:
            fh.write(json.dumps(m) + "\n")
        active += m["secs"]   # fetch time only, not time spent waiting at the gate
        el = active
        if got >= 500 and el / got * n > MAX_S and not os.path.exists(os.path.join(T, "TIME_OK")):
            open(STOPPED, "w").write(f"projected {el / got * n:.0f} s > 3 h after {got} of {n} files\n")
            raise SystemExit(say(f"STOPPED: projected {el / got * n / 3600:.1f} h for {n} files (over 3 h); "
                                 f"{got} fetched so far, kept"))
    say(f"fetch done: {sum(1 for _ in open(MANIFEST))} submissions in the manifest")


# --------------------------------------------------------------------------------------------- recount

def load_reports(split, name):
    d = os.path.join(CACHE, split, name)
    out = {}
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        if f.endswith(".json"):
            try:
                out[f[:-5]] = json.load(open(os.path.join(d, f)))
            except ValueError:
                out[f[:-5]] = {}
    return out


def population():
    """swe_regressions.main's loop over the fetched reports -> (patches, rows): one patch per (split, submission,
    instance) report, scanned as the scan scanned it; rows as regressions.jsonl's, with p2p_failed_genuine"""
    p = json.load(open(PIN))
    patches, rows = [], []
    p2p_pass = collections.defaultdict(collections.Counter)
    for split in SPLITS:
        for name in p["submissions"].get(split, []):
            for inst, rep in sorted(load_reports(split, name).items()):
                v = SR.report_body(rep, inst)
                ts = v.get("tests_status") or {}
                applied = v.get("patch_successfully_applied", True)
                p2f = (ts.get("PASS_TO_PASS") or {}).get("failure") or []
                f2p = ts.get("FAIL_TO_PASS") or {}
                pt = {"split": split, "submission": name, "instance": inst, "repo": inst.rsplit("-", 1)[0],
                      "applied": applied, "has_status": bool(ts), "resolved": bool(v.get("resolved")),
                      "f2p_all_pass": bool(f2p.get("success")) and not f2p.get("failure")}
                patches.append(pt)
                if applied and ts:
                    for t in (ts.get("PASS_TO_PASS") or {}).get("success") or []:
                        p2p_pass[inst][t] += 1
                if p2f and applied:
                    rows.append({**pt, "p2p_failed": p2f})
    for r in rows:
        r["p2p_failed_genuine"] = [t for t in r["p2p_failed"] if p2p_pass[r["instance"]][t] > 0]
    art = {r["case"] for r in json.load(open(os.path.join(RES, "install_edits_sphinx.json")))["rows"] if r.get("artifact")}
    for r in rows:
        r["artifact"] = f"{r['split']}/{r['submission']}/{r['instance']}" in art
    return patches, rows, art


def recount():
    patches, rows, art = population()
    gen = [r for r in rows if r["p2p_failed_genuine"]]
    reg = [r for r in gen if not r["artifact"]]
    stored = [json.loads(line) for line in open(os.path.join(RES, "regressions.jsonl"))]
    key = lambda r: (r["split"], r["submission"], r["instance"])  # noqa: E731
    sk, nk = {key(r) for r in stored}, {key(r) for r in rows}
    ssub, nsub = {(r["split"], r["submission"]) for r in stored}, {(r["split"], r["submission"]) for r in rows}
    sgen = {key(r) for r in stored if r["p2p_failed_genuine"]}
    ngen = {key(r) for r in gen}
    by_repo = collections.Counter(p["repo"] for p in patches)
    summ = open(os.path.join(RES, "summary.md")).read()
    stored_repo = {m.group(1): int(m.group(2)) for m in re.finditer(r"(?m)^\| (\w[\w.-]+__[\w.-]+) \| (\d+) \|", summ)}
    out = {"scanned": len(patches), "genuine": len(gen), "regressing": len(reg), "rows": len(rows),
           "artifacts_found": sum(r["artifact"] for r in gen), "artifact_cases_listed": len(art),
           "submissions_with_rows": len(nsub), "target": TARGET,
           "scanned_by_split": dict(collections.Counter(p["split"] for p in patches)),
           "regressing_by_split": dict(collections.Counter(r["split"] for r in reg)),
           "scanned_by_repo": dict(by_repo), "scanned_by_repo_stored": stored_repo,
           "stored_rows_not_reproduced": len(sk - nk), "new_rows": len(nk - sk),
           "stored_rows_not_reproduced_by_submission": dict(collections.Counter(f"{s}/{n}" for s, n, _ in sk - nk)),
           "new_rows_by_submission": dict(collections.Counter(f"{s}/{n}" for s, n, _ in nk - sk)),
           "stored_submissions_not_reproduced": sorted(f"{s}/{n}" for s, n in ssub - nsub),
           "new_submissions_with_rows": sorted(f"{s}/{n}" for s, n in nsub - ssub),
           "genuine_differs": len(sgen ^ ngen)}
    out["match"] = (out["scanned"] == TARGET["scanned"] and out["regressing"] == TARGET["regressing"])
    out["rows_all_reproduced"] = sk == nk and sgen == ngen
    json.dump(out, open(os.path.join(T, "recount.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))
    return out


# --------------------------------------------------------------------------------------------- tables
# Fixed before any report was fetched (user, 2026-12-10): no grouping is added or changed after the numbers are seen.

SPLIT_SIZE = {"verified": 500, "lite": 300, "test": 2294}   # SWE-bench Verified, Lite, full test


def wilson(k, n, z=1.96):
    if not n:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (max(0.0, c - h), min(1.0, c + h))


def half(date):
    return f"{date.year}H{1 if date.month <= 6 else 2}" if date else "no date"


def spearman(xs, ys):
    import math

    def ranks(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    n = len(xs)
    if n < 3:
        return None, n, None
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / n, sum(ry) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sx = sum((a - mx) ** 2 for a in rx) ** 0.5
    sy = sum((b - my) ** 2 for b in ry) ** 0.5
    rho = sxy / (sx * sy) if sx and sy else 0.0
    t = rho * ((n - 2) / max(1e-12, 1 - rho * rho)) ** 0.5
    return rho, n, math.erfc(abs(t) / 2 ** 0.5)   # normal approximation to the t test: approximate


def submissions_info(patches):
    import datetime
    import yaml  # noqa: F401  (metadata is read only to report it; the date is the folder name's)
    p = json.load(open(PIN))
    info = {}
    for split, names in p["submissions"].items():
        for name in names:
            m = re.match(r"(20\d{2})(\d{2})(\d{2})_", name)
            try:
                date = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None
            except ValueError:
                date = None
            rf = os.path.join(EXP, "evaluation", split, name, "results", "results.json")
            res = None
            if os.path.exists(rf):
                try:
                    rj = json.load(open(rf))
                    if isinstance(rj.get("resolved"), list):
                        res = len(set(rj["resolved"])) / SPLIT_SIZE[split]
                except (ValueError, AttributeError):
                    res = None
            info[(split, name)] = {"split": split, "name": name, "date": date, "resolved_rate": res,
                                   "patches": 0, "reg": 0, "fbb": 0}
    for x in patches:
        s = info[(x["split"], x["submission"])]
        s["patches"] += 1
        s["reg"] += x["reg"]
        s["fbb"] += x["fbb"]
    return info


def group_row(label, ps, info, extra=""):
    n, k = len(ps), sum(x["reg"] for x in ps)
    lo, hi = wilson(k, n)
    subs = collections.Counter((x["split"], x["submission"]) for x in ps)
    top = subs.most_common(1)[0] if subs else (None, 0)
    flags = []
    if 0 < len(subs) < 5:
        flags.append(f"{len(subs)} submission(s)")
    if n and top[1] / n > 0.25:
        flags.append(f"one submission is {100 * top[1] / n:.0f}% of the patches ({top[0][1]})")
    if 0 < n < 300:
        flags.append("under 300 patches")
    return (f"| {label} | {n:,} | {k:,} | {100 * k / n if n else 0:.1f}% | {100 * lo:.1f}–{100 * hi:.1f}% | {len(subs)} |"
            f"{extra} {'; '.join(flags) or ''} |")


HDR = "| Group | Patches | Regressions | Rate | 95% Wilson | Submissions |"


def git_note():
    ms = [json.loads(line) for line in open(MANIFEST)] if os.path.exists(MANIFEST) else []
    g = [m for m in ms if str(m.get("source", "")).startswith("github:")]
    nb = [f"{m['split']}/{m['name']}" for m in g if not m.get("pinned")]
    return (f"{len(g)} submissions keep their logs in their own GitHub repository; the scan read them from there, and "
            f"they were fetched the same way, at each repository's last commit on or before the scan time"
            + (f", except {len(nb)} with no commit that early, fetched at their current state and **not pinned**: "
               + ", ".join(nb) if nb else "; all of them pinned") + ".")


def prepare():
    """The population with each patch's regression and "fixed but broke" flags, date and half-year; the submissions;
    table 3's Verified quartiles (st sorted by resolved rate, cut into groups of `sizes`); table 4's lists. Shared by
    `tables` and `splits`, so the splits use exactly the tables' groups."""
    patches, rows, _ = population()
    regk = {(r["split"], r["submission"], r["instance"]) for r in rows if r["p2p_failed_genuine"] and not r["artifact"]}
    for x in patches:
        x["reg"] = (x["split"], x["submission"], x["instance"]) in regk
        x["fbb"] = x["reg"] and x["f2p_all_pass"]
    info = submissions_info(patches)
    for x in patches:
        x["date"] = info[(x["split"], x["submission"])]["date"]
        x["half"] = half(x["date"])
    assert len(patches) == TARGET["scanned"] and sum(x["reg"] for x in patches) == TARGET["regressing"]
    used = {k: v for k, v in info.items() if v["patches"]}
    ver = [x for x in patches if x["split"] == "verified"]
    vsubs = [v for v in used.values() if v["split"] == "verified"]
    st = sorted([v for v in vsubs if v["resolved_rate"] is not None], key=lambda v: (v["resolved_rate"], v["name"]))
    nq = len(st)
    sizes = [nq // 4 + (1 if i < nq % 4 else 0) for i in range(4)]
    quart, i = [], 0
    for sz in sizes:
        quart.append(st[i:i + sz])
        i += sz
    rec = sorted([v for v in vsubs if v["date"]], key=lambda v: (v["date"], v["name"]), reverse=True)[:10]
    strong = sorted([v for v in vsubs if v["resolved_rate"] is not None],
                    key=lambda v: (v["resolved_rate"], v["name"]), reverse=True)[:10]
    return {"patches": patches, "info": info, "used": used, "ver": ver, "vsubs": vsubs, "st": st, "sizes": sizes,
            "quart": quart, "rec": rec, "strong": strong, "halves": sorted({x["half"] for x in patches})}


def tables():
    import datetime
    rc = json.load(open(os.path.join(T, "recount.json")))
    if not rc.get("match"):
        sys.exit("the recount does not match 42,116 / 6,270: no tables (user, 2026-12-10)")
    P = prepare()
    patches, info, used, ver, vsubs = P["patches"], P["info"], P["used"], P["ver"], P["vsubs"]
    pin_ = json.load(open(PIN))
    L = ["# Agent regression rate over time and by agent strength", "",
         f"Generated by `research/v2/swe_trend.py` on {time.strftime('%Y-%m-%d', time.gmtime())} (read-only; no test run).", "",
         "**Data source.** SWE-bench's published evaluation reports (`report.json` per submission and instance, "
         "s3://swe-bench-submissions, anonymous) for the eight repositories of the scan, and the submission list, "
         f"`metadata.yaml` and `results/results.json` from github.com/swe-bench/experiments at commit "
         f"`{pin_['commit'][:12]}` ({pin_['commit_info'][41:66]}), its last commit on or before the commit time of "
         "004b7db (2026-11-05T15:28:02Z), which stored the scan behind the paper's figure.", "",
         "**GitHub-hosted submissions.** " + git_note() + "", "",
         "**Population.** Exactly the corrected population figure (results/swe/INSTALL_EDITS_POPULATION.md), recounted "
         f"from the fetched reports by swe_regressions.py's own rules: {len(patches):,} patches scanned, "
         f"{sum(x['reg'] for x in patches):,} regressions ({100 * TARGET['regressing'] / TARGET['scanned']:.1f}%). "
         "Totals over every table's groups add back to these.", "",
         "**Definitions.**",
         "- Patch: one (split, submission, instance) with a `report.json` in the eight repositories, as scanned.",
         "- Regression: a patch that applied and broke one or more PASS_TO_PASS tests that another patch of the same "
         "instance left passing (`p2p_failed_genuine`), less the 642 sphinx install-step log artifacts.",
         "- Submission: one folder under `evaluation/<split>/`. Date: the YYYYMMDD in its folder name "
         f"({sum(1 for v in used.values() if v['date'] is None)} of {len(used)} submissions with patches have none).",
         "- Strength: the submission's resolved rate on its own split as stored: `results/results.json`'s `resolved` "
         "list over the split's size (Verified 500, Lite 300, full test 2,294) "
         f"({sum(1 for v in used.values() if v['resolved_rate'] is None)} submissions with patches have no such list).",
         "- \"Fixed but broke\": a regression whose FAIL_TO_PASS tests all pass (none in `failure`, at least one in "
         "`success`).",
         "- 95% intervals: Wilson score intervals on the pooled patches of the group. Groups pool patches, so larger "
         "submissions weigh more. Notes in the last column flag groups with under 5 submissions, under 300 patches, or "
         "one submission above 25% of the group's patches.", ""]
    # 1 by split
    L += ["## 1. By split", "", HDR + " Notes |", "|---|---|---|---|---|---|---|"]
    for s in sorted({x["split"] for x in patches}, key=lambda s: (s not in SPLIT_SIZE, s)):
        L.append(group_row(s, [x for x in patches if x["split"] == s], info))
    L.append(group_row("**all**", patches, info))
    # 2 by half-year
    hs = sorted({x["half"] for x in patches})
    for lab, ps in (("all splits", patches), ("Verified only", ver)):
        L += ["", f"## 2. By half-year of submission date, {lab}", "", HDR + " Notes |", "|---|---|---|---|---|---|---|"]
        for h in hs:
            g = [x for x in ps if x["half"] == h]
            if g:
                L.append(group_row(h, g, info))
        L.append(group_row("**all**", ps, info))
    # 3 by strength, Verified
    st, sizes = P["st"], P["sizes"]
    nq = len(st)
    L += ["", "## 3. By strength, Verified only (quartiles of submissions by resolved rate)", "",
          f"{nq} Verified submissions with patches and a resolved rate, sorted by it and cut into four groups of "
          f"{', '.join(map(str, sizes))}"
          + (f"; {len(vsubs) - nq} without a resolved rate are left out of this table" if len(vsubs) - nq else "") + ".", "",
          "| Group | Patches | Regressions | Rate | 95% Wilson | Submissions | Resolved rate range | Notes |",
          "|---|---|---|---|---|---|---|---|"]
    i = 0
    qrows = []
    for q, sz in enumerate(sizes):
        grp = st[i:i + sz]
        i += sz
        keys = {(v["split"], v["name"]) for v in grp}
        g = [x for x in ver if (x["split"], x["submission"]) in keys]
        rng = f" {100 * grp[0]['resolved_rate']:.1f}–{100 * grp[-1]['resolved_rate']:.1f}% |" if grp else " - |"
        L.append(group_row(f"Q{q + 1} ({['weakest', 'second', 'third', 'strongest'][q]})", g, info, rng))
        qrows.append(g)
    # 4 recent and strongest
    def subrow(v):
        k, n = v["reg"], v["patches"]
        res = "-" if v["resolved_rate"] is None else "%.1f%%" % (100 * v["resolved_rate"])
        return f"| {v['name']} | {v['date'] or '-'} | {res} | {n} | {k} | {100 * k / n:.1f}% |"
    rec, strong = P["rec"], P["strong"]
    for lab, vs in (("The 10 most recent Verified submissions", rec), ("The 10 strongest Verified submissions", strong)):
        k, n = sum(v["reg"] for v in vs), sum(v["patches"] for v in vs)
        lo, hi = wilson(k, n)
        L += ["", f"## 4. {lab}", "", "| Submission | Date | Resolved rate | Patches | Regressions | Rate |",
              "|---|---|---|---|---|---|"] + [subrow(v) for v in vs]
        L.append(f"| **together** | | | {n} | {k} | {100 * k / n if n else 0:.1f}% ({100 * lo:.1f}–{100 * hi:.1f}%) |")
    # 5 fixed instance set
    nv = len(vsubs)
    att = collections.Counter(x["instance"] for x in ver)
    every = {i for i, c in att.items() if c == nv}
    rule = "attempted by every Verified submission"
    if len(every) < 100:
        every = {i for i, c in att.items() if c >= 0.9 * nv}
        rule = (f"attempted by at least 90% of the {nv} Verified submissions (\"every\" leaves "
                f"{sum(1 for c in att.values() if c == nv)}, under 100)")
    fx = [x for x in ver if x["instance"] in every]
    L += ["", "## 5. Fixed instance set, Verified only, by half-year", "",
          f"{len(every)} Verified instances (of the eight repositories) {rule}; {len(fx):,} patches on them.", "",
          HDR + " Notes |", "|---|---|---|---|---|---|---|"]
    for h in hs:
        g = [x for x in fx if x["half"] == h]
        if g:
            L.append(group_row(h, g, info))
    L.append(group_row("**all**", fx, info))
    # 6 fixed but broke
    L += ["", "## 6. \"Fixed but broke\", Verified only, by half-year", "",
          "| Half-year | Patches | Fixed but broke | Share of patches | 95% Wilson | Regressions | Share of regressions | "
          "Submissions |", "|---|---|---|---|---|---|---|---|"]
    for h in hs + ["**all**"]:
        g = ver if h == "**all**" else [x for x in ver if x["half"] == h]
        if not g:
            continue
        f, n, r = sum(x["fbb"] for x in g), len(g), sum(x["reg"] for x in g)
        lo, hi = wilson(f, n)
        L.append(f"| {h} | {n:,} | {f:,} | {100 * f / n:.1f}% | {100 * lo:.1f}–{100 * hi:.1f}% | {r:,} | "
                 f"{100 * f / r if r else 0:.1f}% | {len({x['submission'] for x in g})} |")
    # 7 per repository
    L += ["", "## 7. Per repository, Verified only: earliest and latest half-year with 500 patches or more", "",
          "| Repository | Earliest | Patches | Rate (95% Wilson) | Latest | Patches | Rate (95% Wilson) |",
          "|---|---|---|---|---|---|---|"]
    for repo in SR.USABLE:
        g = [x for x in ver if x["repo"] == repo]
        ok = [h for h in hs if h != "no date" and sum(1 for x in g if x["half"] == h) >= 500]

        def cell(h):
            gg = [x for x in g if x["half"] == h]
            k, n = sum(x["reg"] for x in gg), len(gg)
            lo, hi = wilson(k, n)
            return f"{h} | {n:,} | {100 * k / n:.1f}% ({100 * lo:.1f}–{100 * hi:.1f}%)"
        if not ok:
            L.append(f"| {repo} | no half-year with 500 patches ({len(g):,} Verified patches in all) | | | | | |")
        elif len(ok) == 1:
            L.append(f"| {repo} | {cell(ok[0])} | only one half-year with 500 | | |")
        else:
            L.append(f"| {repo} | {cell(ok[0])} | {cell(ok[-1])} |")
    # correlations
    rr = [(v["resolved_rate"], v["reg"] / v["patches"]) for v in vsubs if v["resolved_rate"] is not None]
    dd = [(v["date"].toordinal(), v["reg"] / v["patches"]) for v in vsubs if v["date"]]
    c1 = spearman([a for a, _ in rr], [b for _, b in rr])
    c2 = spearman([a for a, _ in dd], [b for _, b in dd])
    fmt = lambda c: f"ρ = {c[0]:+.2f}, n = {c[1]}, p ≈ {c[2]:.3f}" if c[0] is not None else f"n = {c[1]}"  # noqa: E731
    L += ["", "## Correlations per submission, Verified only", "",
          "Each submission's own regression rate (its regressions over its patches), unweighted; p from a normal "
          "approximation (approximate).", "",
          f"- Resolved rate vs regression rate: {fmt(c1)}.",
          f"- Date vs regression rate: {fmt(c2)}.", ""]
    # summary paragraph from the numbers
    vh = [h for h in hs if h != "no date" and any(x["half"] == h for x in ver)]

    def rate(g):
        k, n = sum(x["reg"] for x in g), len(g)
        lo, hi = wilson(k, n)
        return f"{100 * k / n:.1f}% ({100 * lo:.1f}–{100 * hi:.1f}%, {n:,} patches)"
    first, last = [x for x in ver if x["half"] == vh[0]], [x for x in ver if x["half"] == vh[-1]]
    fxf, fxl = [x for x in fx if x["half"] == vh[0]], [x for x in fx if x["half"] == vh[-1]]
    rk, rn = sum(v["reg"] for v in rec), sum(v["patches"] for v in rec)
    sk, sn = sum(v["reg"] for v in strong), sum(v["patches"] for v in strong)
    L += ["## Summary (as measured)", "",
          f"In Verified, the regression rate was {rate(first)} in {vh[0]} and {rate(last)} in {vh[-1]}; on the fixed "
          f"instance set, {rate(fxf) if fxf else 'no patches'} in {vh[0]} and {rate(fxl) if fxl else 'no patches'} in "
          f"{vh[-1]}. Per submission, date and regression rate have {fmt(c2)}. By strength, the weakest quartile had "
          f"{rate(qrows[0])} and the strongest {rate(qrows[3])}; resolved rate and regression rate have {fmt(c1)}. "
          f"The 10 most recent Verified submissions together: {rk} of {rn} patches, "
          f"{100 * rk / rn if rn else 0:.1f}%; the 10 strongest: {sk} of {sn}, {100 * sk / sn if sn else 0:.1f}%.", ""]
    # reliability
    L += ["## What limits these tables", "",
          f"- Submissions with patches but no date in the folder name: {sum(1 for v in used.values() if v['date'] is None)}; "
          f"without a resolved rate: {sum(1 for v in used.values() if v['resolved_rate'] is None)}.",
          f"- Submissions in the pinned list with no report in the eight repositories (no patches, no rate): "
          f"{sum(1 for v in info.values() if not v['patches'])}.",
          "- Group notes in each table name the groups with few submissions, few patches, or one submission above 25% "
          "of the group's patches.",
          "- Groups pool patches: a submission that attempted more instances of these eight repositories weighs more. "
          "The per-submission correlations weigh every submission equally.", "",
          "## Splits proposed, not run", "",
          "- By base model family (from `metadata.yaml`), Verified only: the same submission scaffold with different "
          "models, and the same model in different scaffolds.",
          "- By strength on the fixed instance set (table 3 restricted to table 5's instances), so that strength and "
          "instance mix are not confounded.", ""]
    out = os.path.join(RES, "REGRESSION_TREND.md")
    open(out + ".new", "w").write("\n".join(L) + "\n")
    os.replace(out + ".new", out)
    print("\n".join(L))


# --------------------------------------------------------------------------------------------- splits (user, 2026-12-10)
# Two splits proposed after REGRESSION_TREND.md, groupings fixed by the user before any number was produced:
# A. "fixed but broke" over the patches whose FAIL_TO_PASS tests all pass (Verified only), by half-year, by table 3's
#    quartiles, for table 4's two lists; the earlier share of all patches beside it.
# B. B3's counted cases (the B3 report's case set, visible rule) by the strength and date of the submission that made
#    the patch: table 3's Verified quartile boundaries plus a group without a resolved rate; then by half-year.
# Appended to REGRESSION_TREND.md after SPLITS_MARK (a rerun replaces what follows the mark); read-only.

SPLITS_MARK = "<!-- splits (user, 2026-12-10): appended by `swe_trend.py splits` -->"
B3_TOOLS = [("proviso", "ValueRTS"), ("testmon", "testmon"), ("namerts", "NameRTS"), ("ekstap", "EkstaP"),
            ("traditional", "traditional"), ("tdad", "TDAD")]
SMALL_B = 20


def split_a(P):
    ver = P["ver"]

    def row(label, g):
        d = [x for x in g if x["f2p_all_pass"]]
        k, n = sum(x["fbb"] for x in d), len(d)
        lo, hi = wilson(k, n)
        fa, na = sum(x["fbb"] for x in g), len(g)
        alo, ahi = wilson(fa, na)
        subs = len({(x["split"], x["submission"]) for x in g})
        flags = [f for f, c in ((f"{subs} submission(s)", 0 < subs < 5), ("under 300 patches in the denominator", 0 < n < 300)) if c]
        return (f"| {label} | {n:,} | {k:,} | {100 * k / n if n else 0:.1f}% | {100 * lo:.1f}–{100 * hi:.1f}% | "
                f"{na:,} | {100 * fa / na if na else 0:.1f}% ({100 * alo:.1f}–{100 * ahi:.1f}%) | {subs} | {'; '.join(flags)} |")
    hdr = ["| Group | Patches with every FAIL_TO_PASS test passing | Of those, breaking a PASS_TO_PASS test | Share | "
           "95% Wilson | All patches | Earlier figure: share of all patches (95% Wilson) | Submissions | Notes |",
           "|---|---|---|---|---|---|---|---|---|"]
    d_all = [x for x in ver if x["f2p_all_pass"]]
    L = ["", "## 8. \"Fixed but broke\" over the patches that fix the issue, Verified only", "",
         "Denominator: Verified patches whose FAIL_TO_PASS tests all pass (none in `failure`, at least one in "
         "`success`), whether or not they are resolved. Numerator: those of them that are regressions as defined above "
         "(a genuine PASS_TO_PASS failure, sphinx log artifacts removed), so the numerator is table 6's \"fixed but "
         "broke\" count. Beside each row, the earlier figure: the same count over all the group's patches (table 6). "
         f"Verified: {len(ver):,} patches, of which {len(d_all):,} have every FAIL_TO_PASS test passing "
         f"({100 * len(d_all) / len(ver):.1f}%).", "",
         "### 8a. By half-year of submission date", ""] + hdr
    for h in P["halves"]:
        g = [x for x in ver if x["half"] == h]
        if g:
            L.append(row(h, g))
    L.append(row("**all**", ver))
    L += ["", "### 8b. By strength (table 3's quartiles of Verified submissions by resolved rate)", ""] + hdr
    qs = []
    for q, grp in enumerate(P["quart"]):
        keys = {(v["split"], v["name"]) for v in grp}
        g = [x for x in ver if (x["split"], x["submission"]) in keys]
        qs += g
        L.append(row(f"Q{q + 1} ({['weakest', 'second', 'third', 'strongest'][q]}, "
                     f"{100 * grp[0]['resolved_rate']:.1f}–{100 * grp[-1]['resolved_rate']:.1f}%)", g))
    nr = [x for x in ver if P["info"][(x["split"], x["submission"])]["resolved_rate"] is None]
    L.append(row("no resolved rate (not in table 3)", nr))
    L.append(row("**all**", ver))
    assert len(qs) + len(nr) == len(ver)
    L += ["", "### 8c. Table 4's lists", ""] + hdr
    for lab, vs in (("10 most recent", P["rec"]), ("10 strongest", P["strong"])):
        keys = {(v["split"], v["name"]) for v in vs}
        L.append(row(lab, [x for x in ver if (x["split"], x["submission"]) in keys]))
    return L


def b3_cases():
    """The B3 report's case set (b3.report): rows of status ok, reproduced, of included instances, every tool with a
    result; each tool's entry under the visible rule (b3._vis_view). Rows are read once from $B3_OUT as they are."""
    import b3 as B3
    files = sorted(glob.glob(os.path.join(B3.OUT, "rows.w*.jsonl")))
    read_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    stamp = {os.path.basename(f): time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(os.path.getmtime(f))) for f in files}
    rs = list(B3.rows().values())
    for r in rs:
        if r.get("b3"):
            r["b3_orig"], r["b3"] = r["b3"], B3._vis_view(r)
    ok = [r for r in rs if r.get("status") == "ok"]
    rep = [r for r in ok if r.get("reproduced") and (r.get("inclusion") or {}).get("included")]
    every = [r for r in rep if all(t in (r.get("b3") or {}) for t in B3.TOOLS)]
    gone = collections.Counter((r["repo"], ", ".join(t for t in B3.TOOLS if t not in (r.get("b3") or {})))
                               for r in rep if r not in every)
    return every, {"rows": len(rs), "counted": len(rep), "every": len(every), "read_at": read_at, "files": stamp,
                   "gone": gone, "sympy_counted": sum(1 for r in rep if r["repo"] == "sympy__sympy")}


def split_b(P):
    import statistics
    info = P["info"]
    cases, meta = b3_cases()
    bounds = [grp[-1]["resolved_rate"] for grp in P["quart"]]
    qlab = [f"Q{q + 1} ({['weakest', 'second', 'third', 'strongest'][q]}, "
            f"{100 * grp[0]['resolved_rate']:.1f}–{100 * grp[-1]['resolved_rate']:.1f}%)" for q, grp in enumerate(P["quart"])]

    def quart(rr):
        for q, b in enumerate(bounds[:3]):
            if rr <= b:
                return qlab[q]
        return qlab[3]
    unmapped = []
    for r in cases:
        v = info.get((r["split"], r["submission"]))
        if v is None:
            unmapped.append(r["id"])
            r["_q"], r["_half"], r["_rr"] = "no submission found", "no submission found", None
            continue
        r["_rr"] = v["resolved_rate"]
        r["_q"] = "no resolved rate" if v["resolved_rate"] is None else quart(v["resolved_rate"])
        r["_half"] = half(v["date"])
    mapped = len(cases) - len(unmapped)
    norr = sum(1 for r in cases if r["_q"] == "no resolved rate")
    bysplit = collections.Counter(r["split"] for r in cases)
    nonv = [r for r in cases if r["split"] != "verified"]
    sym = sum(1 for r in cases if r["repo"] == "sympy__sympy")

    def table(title, groups):
        L = ["", title, "",
             "| Group | Cases | Verified / Lite / full test | Tool | Every broken test selected | "
             "Every broken test selected, original rule | None selected | Median % test time | Notes |",
             "|---|---|---|---|---|---|---|---|---|"]
        tot = 0
        for lab in groups:
            g = [r for r in cases if r["_g"] == lab]
            if not g:
                continue
            tot += len(g)
            sp = collections.Counter(r["split"] for r in g)
            note = f"too small to read (under {SMALL_B} cases)" if len(g) < SMALL_B else ""
            for j, (t, tn) in enumerate(B3_TOOLS):
                ss = [r["b3"][t] for r in g]
                a = sum(1 for s_ in ss if s_.get("all_broken_selected"))
                o = sum(1 for r in g if (r.get("b3_orig") or r["b3"])[t].get("all_broken_selected"))
                z = sum(1 for s_ in ss if s_.get("none_broken_selected"))
                tm = [s_.get("pct_time") for s_ in ss if s_.get("pct_time") is not None]
                med = f"{statistics.median(tm):.1f}" if tm else "n/a"
                head = (f"| {lab} | {len(g)} | {sp['verified']} / {sp['lite']} / {sp['test']} |" if j == 0 else "| | | |")
                L.append(f"{head} {tn} | {a} ({100 * a / len(g):.0f}%) | {o} ({100 * o / len(g):.0f}%) | "
                         f"{z} ({100 * z / len(g):.0f}%) | {med} | "
                         f"{note if j == 0 else ''} |")
        assert tot == len(cases), (tot, len(cases))
        return L
    for r in cases:
        r["_g"] = r["_q"]
    qgroups = qlab + ["no resolved rate", "no submission found"]
    import b3 as B3
    L = ["", "## 9. B3's measured regressions by the strength and date of the agent that made them", "",
         B3.SCORING_LINE, "",
         f"**Cases.** The B3 report's case set as it stands: rows of status ok, reproduced, of included instances, with "
         f"every tool's result (the report's first tool table), scored by the visible rule. B3 rows read at "
         f"{meta['read_at']} from {', '.join(f'{k} (last written {v})' for k, v in meta['files'].items())}: "
         f"{meta['rows']} rows of 449 sampled cases; {meta['counted']} counted; {meta['every']} with every tool's "
         f"result, used here. Left out for a tool without a result: "
         + ("; ".join(f"{n} {repo} (no {t} result)" for (repo, t), n in sorted(meta["gone"].items())) or "none")
         + f". Sympy cases as far as they are done: {meta['sympy_counted']} counted, {sym} of them in this set.", "",
         f"**Mapping.** Each case's split and submission are in its B3 row (from the sample). {mapped} of "
         f"{len(cases)} cases map to a submission of the pinned list"
         + (f"; {len(unmapped)} do not ({', '.join(unmapped)})" if unmapped else "") + f". {norr} have no resolved rate. "
         f"By split: Verified {bysplit['verified']}, Lite {bysplit['lite']}, full test {bysplit['test']}. "
         f"**The {len(nonv)} non-Verified cases are placed by their submission's resolved rate on its own split** "
         "(Lite over 300, full test over 2,294), not on Verified, against Verified's quartile boundaries; rates on the "
         "full test split run lower than on Verified, so those cases sit lower than their agents would on Verified.", "",
         "**Groups.** Table 3's quartiles of Verified submissions by resolved rate; a case goes to the first quartile "
         f"whose highest resolved rate it does not exceed (upper bounds {', '.join(f'{100 * b:.1f}%' for b in bounds[:3])}; "
         "above the third, Q4; below Q1's lowest, Q1), plus one group for cases without a resolved rate. Per group and "
         "tool: cases with every broken test selected, cases with none selected (no failure seen by the agent), and "
         "the median of the tool's share of the full suite's test time (`pct_time`). Groups with fewer than "
         f"{SMALL_B} cases are marked too small to read."]
    L += table("### 9a. By strength (table 3's Verified quartile boundaries)", qgroups)
    for r in cases:
        r["_g"] = r["_half"]
    L += table("### 9b. By half-year of submission date", sorted({r["_half"] for r in cases}))
    small_q = [g for g in qgroups if 0 < sum(1 for r in cases if r["_q"] == g) < SMALL_B]
    small_h = sorted(g for g in {r["_half"] for r in cases} if sum(1 for r in cases if r["_half"] == g) < SMALL_B)
    L += ["", "**Too small to read (fewer than 20 cases):** by strength: " + (", ".join(small_q) or "none")
          + "; by half-year: " + (", ".join(small_h) or "none") + ".", ""]
    L += diag_9c(cases)
    return L, meta


def diag_9c(cases):
    """(user, 2026-12-10) Post hoc, added after seeing section 9: for the 2025H2 group and the no-resolved-rate group,
    with 2024H2 as the comparison, the cases per repository and per repository ValueRTS's and testmon's every broken
    test selected (visible rule, original rule beside) and median % test time. No other grouping."""
    import statistics
    L = ["", "### 9c. Diagnostic, post hoc, added after seeing section 9", "",
         "**Post hoc, added after seeing section 9** (user, 2026-12-10): not one of the fixed groupings. For the 2025H2 "
         "group and the no-resolved-rate group of section 9, with 2024H2 as the comparison: cases per repository and, "
         "per repository, ValueRTS's and testmon's cases with every broken test selected (visible rule; original rule "
         "beside) and median % test time. The groups overlap (a case can be in 2025H2 and without a resolved rate).", "",
         "| Group | Repository | Cases | ValueRTS: every broken test selected | ValueRTS, original rule | "
         "ValueRTS: median % test time | testmon: every broken test selected | testmon, original rule | "
         "testmon: median % test time |", "|---|---|---|---|---|---|---|---|---|"]

    def cells(g, t):
        n = len(g)
        a = sum(1 for r in g if r["b3"][t].get("all_broken_selected"))
        o = sum(1 for r in g if (r.get("b3_orig") or r["b3"])[t].get("all_broken_selected"))
        tm = [r["b3"][t].get("pct_time") for r in g if r["b3"][t].get("pct_time") is not None]
        return (f"{a} ({100 * a / n:.0f}%) | {o} ({100 * o / n:.0f}%) | "
                f"{statistics.median(tm):.1f}" if tm else f"{a} ({100 * a / n:.0f}%) | {o} ({100 * o / n:.0f}%) | n/a")
    for lab, g in (("2025H2", [r for r in cases if r["_half"] == "2025H2"]),
                   ("no resolved rate", [r for r in cases if r["_q"] == "no resolved rate"]),
                   ("2024H2 (comparison)", [r for r in cases if r["_half"] == "2024H2"])):
        if not g:
            L.append(f"| {lab} | - | 0 | | | | | | |")
            continue
        repos = collections.Counter(r["repo"] for r in g)
        for repo, _ in sorted(repos.items(), key=lambda kv: (-kv[1], kv[0])):
            gg = [r for r in g if r["repo"] == repo]
            L.append(f"| {lab} | {repo} | {len(gg)} | {cells(gg, 'proviso')} | {cells(gg, 'testmon')} |")
        L.append(f"| {lab} | **all** | {len(g)} | {cells(g, 'proviso')} | {cells(g, 'testmon')} |")
    return L + [""]


def splits():
    wait_gate("splits")
    rc = json.load(open(os.path.join(T, "recount.json")))
    if not rc.get("match"):
        sys.exit("the recount does not match 42,116 / 6,270: no splits (user, 2026-12-10)")
    P = prepare()
    out = os.path.join(RES, "REGRESSION_TREND.md")
    base = open(out).read()
    if SPLITS_MARK in base:
        base = base[:base.index(SPLITS_MARK)].rstrip("\n") + "\n"
    LB, meta = split_b(P)
    L = ["", SPLITS_MARK, "", f"Sections 8 and 9: the two splits proposed after the tables (user, 2026-12-10), "
         f"generated by `research/v2/swe_trend.py splits` on {time.strftime('%Y-%m-%d', time.gmtime())}; groupings "
         "fixed before the numbers were produced; read-only (stored reports and stored B3 rows, no test run)."]
    L += split_a(P) + LB
    open(out + ".new", "w").write(base + "\n".join(L) + "\n")
    os.replace(out + ".new", out)
    print("\n".join(L))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "fetch":
        fetch()
    elif cmd == "recount":
        recount()
    elif cmd == "tables":
        tables()
    elif cmd == "splits":
        splits()
    else:
        sys.exit(__doc__)
