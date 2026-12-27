"""b3_patches.py (user, 2026-12-03): download B3's agent patches again, nothing else.

B3's fixed sample (results/swe/sample.json: 181 instances, 449 cases) names each case's patch by a path on the machine
that made the sample (/home/nam/...); those files are not on this PC. This script fetches each case's patch.diff from
where swe_regressions.py took it (the public SWE-bench submissions: the swe-bench-submissions bucket over HTTPS, or the
submission's own GitHub repository; located from evaluation/<split>/<submission>/metadata.yaml of
github.com/swe-bench/experiments), with no credentials, into the same layout under this PC's work directory:
  $PROVISO_WORK/swe/patches/<split>/<submission>/<instance>.diff
No test is run and nothing is applied. A file already there is kept. A case whose patch cannot be fetched is listed
with the reason (blocked or missing sources are reported, not worked around).

  b3_patches.py fetch   -> the patch files, then results/swe/b3_patches.json (per case: source, bytes, sha256, status)
Network only, little memory: run on a side lane (1 CPU)."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "swe")
WORK = os.path.join(os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2")), "swe")
BUCKET = "swe-bench-submissions"
S3 = f"https://{BUCKET}.s3.amazonaws.com/"
RAW = "https://raw.githubusercontent.com/swe-bench/experiments/main/evaluation"
MANIFEST = os.path.join(OUT, "b3_patches.json")


def http(url, tries=3):
    err = None
    for k in range(tries):
        try:
            return urllib.request.urlopen(url, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                raise
            err = e
        except OSError as e:
            err = e
        time.sleep(5 * (k + 1))
    raise err


def location(split, sub):
    """('s3', prefix) or ('git', repo url), as swe_regressions.log_location reads metadata.yaml."""
    import yaml
    try:
        meta = yaml.safe_load(http(f"{RAW}/{split}/{sub}/metadata.yaml")) or {}
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        meta = {}
    assets = meta.get("assets") or {}
    logs = assets.get("logs") or ""
    if logs.startswith("s3://"):
        return "s3", logs[len(f"s3://{BUCKET}/"):].rstrip("/")
    if assets.get("repo"):
        return "git", assets["repo"]
    return "s3", f"{split}/{sub}/logs"


def git_patch(url, sub, inst, dest):
    d = os.path.join(WORK, "patchrepos", sub)
    if not os.path.isdir(os.path.join(d, ".git")):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", url, d],
                       check=True, timeout=1800, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    n = f"logs/{inst}/patch.diff"
    r = subprocess.run(["git", "-C", d, "checkout", "-q", "HEAD", "--", n], capture_output=True, text=True,
                       timeout=600, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if r.returncode != 0:
        raise FileNotFoundError(f"{n} not in {url}: {r.stderr.strip()[:200]}")
    data = open(os.path.join(d, n), "rb").read()
    return data


def fetch():
    sample = json.load(open(os.path.join(OUT, "sample.json")))["instances"]
    cases = [(i["repo"], c["split"], c["submission"], i["instance"]) for i in sample for c in i["cases"]]
    locs, rows = {}, []
    for k, (repo, split, sub, inst) in enumerate(cases, 1):
        dest = os.path.join(WORK, "patches", split, sub, inst + ".diff")
        row = {"repo": repo, "split": split, "submission": sub, "instance": inst,
               "path": os.path.relpath(dest, os.path.dirname(WORK))}
        try:
            if (split, sub) not in locs:
                locs[(split, sub)] = location(split, sub)
            kind, where = locs[(split, sub)]
            row["source"] = (S3 + f"{where}/{inst}/patch.diff") if kind == "s3" else f"{where} logs/{inst}/patch.diff"
            if os.path.exists(dest):
                data, row["status"] = open(dest, "rb").read(), "kept"
            else:
                data = http(S3 + urllib.parse.quote(f"{where}/{inst}/patch.diff")) if kind == "s3" \
                    else git_patch(where, sub, inst, dest)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                open(dest, "wb").write(data)
                row["status"] = "ok"
            row["bytes"], row["sha256"] = len(data), hashlib.sha256(data).hexdigest()
            if not data.strip():
                row["status"] = "empty"
        except urllib.error.HTTPError as e:
            row["status"], row["reason"] = ("missing" if e.code == 404 else "blocked"), f"HTTP {e.code}"
        except Exception as e:  # noqa: BLE001
            row["status"], row["reason"] = "error", f"{type(e).__name__}: {str(e)[:200]}"
        rows.append(row)
        if k % 25 == 0 or row["status"] not in ("ok", "kept"):
            print(f"{k}/{len(cases)} {split}/{sub}/{inst}: {row['status']} {row.get('reason', '')}", flush=True)
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    doc = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sample": "results/swe/sample.json",
           "cases": len(rows), "instances": len({r["instance"] for r in rows}), "status": counts,
           "locations": {f"{s}/{n}": list(v) for (s, n), v in sorted(locs.items())}, "rows": rows}
    json.dump(doc, open(MANIFEST, "w"), indent=1)
    print("written", MANIFEST, counts, flush=True)
    return 0 if set(counts) <= {"ok", "kept"} else 2


if __name__ == "__main__":
    if sys.argv[1:] != ["fetch"]:
        sys.exit(__doc__)
    sys.exit(fetch())
