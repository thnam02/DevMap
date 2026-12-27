"""cloud_unpulled_1226.py (user, 2026-12-26): list the cloud result files that were never pulled into the repository.

Source: the PC copy made 2026-12-25 03:05Z (NIGHT_WATCH_1221.md, 03:05Z and 03:08Z entries) at
~/proviso-work/cloud-results-1225 (outside the repo). Read only: no file there is moved, changed or committed.

One row per file: path (relative to the copy's root), size, modified time (UTC, as kept by the copy), sha256, the run it
belongs to, the repository row it is the detail of ("own row"), and whether the repository holds a NEWER row for the same
pair and tool (defined in the md's header, per kind of file). Nothing here scores or summarises results.

  python cloud_unpulled_1226.py [OUT_MD]     (default results/CLOUD_FILES_UNPULLED_1226.md)
"""
from __future__ import annotations

import collections
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser("~/proviso-work/cloud-results-1225")
RES = os.path.join(HERE, "results")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, "CLOUD_FILES_UNPULLED_1226.md")
EXPECTED = 2298


def ts(s):
    if not s:
        return None
    return dt.datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)


def fmt(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ") if t else ""


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def jsonl(p):
    out = []
    with open(p) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


# ---------------------------------------------------------------- repository rows: trace10 and design_audit
def study_rows(study):
    """rows of a study, each with the copy-relative path of the side file it points to ("own path")."""
    rows, seen = [], set()
    files = glob.glob(os.path.join(RES, study, "*.jsonl"))
    files += glob.glob(os.path.join(RES, "cloud", study, "*", "*.jsonl"))
    files += glob.glob(os.path.join(RES, "cloud", study, "*", "results", "*.jsonl"))
    for fp in sorted(files):
        rel = os.path.relpath(fp, HERE)
        parts = os.path.relpath(fp, RES).split(os.sep)
        job_of_file = parts[2] if parts[0] == "cloud" else None
        for r in jsonl(fp):
            side = str(r.get("side") or "")
            base = os.path.basename(side)
            own = None
            if "/work/" in side and "results/cloud/" in side:
                job = side.split("results/cloud/", 1)[1].split("/")[1]
                if job_of_file:
                    job = job_of_file
                own = f"cloud/{study}/{job}/work/" + side.split("/work/", 1)[1]
            key = (r.get("bench"), r.get("project"), base)
            dedup = (key, own, r.get("at"))
            if dedup in seen:
                continue
            seen.add(dedup)
            rows.append({"key": key, "own": own, "at": ts(r.get("at")), "id": r.get("id"), "sc": r.get("sc"),
                         "machine": r.get("machine") or ("cloud" if own else "pc"), "from": rel})
    by_key = collections.defaultdict(list)
    for r in rows:
        by_key[r["key"]].append(r)
    return by_key


# ---------------------------------------------------------------- classification of each file
def classify(rel, mtime, ctx):
    """returns (run, kind, tool, pair, own_row, newer, note)"""
    p = rel.split("/")
    if p[0] == "cloud_equiv":
        name = p[1]
        m = re.match(r"(b1b?|b3|heldout)-(.+?)\.([^.]+)\.json$", name)
        bench, proj, run = m.group(1), m.group(2), m.group(3)
        try:
            at = ts(json.load(open(os.path.join(ROOT, rel))).get("at"))
        except (ValueError, OSError, AttributeError):
            at = None
        cands = []
        for fp in glob.glob(os.path.join(RES, "cloud_equiv", f"{bench}-{proj}*.json")):
            if not re.match(re.escape(f"{bench}-{proj}") + r"(\.[^.]+)?\.json$", os.path.basename(fp)):
                continue
            try:
                a = ts(json.load(open(fp)).get("at"))
            except (ValueError, OSError, AttributeError):
                a = None
            if a and at and a > at:
                cands.append(f"{os.path.relpath(fp, HERE)} at {fmt(a)}")
        return ("cloud_equiv (old runs)", "equivalence result", "cloud/equiv.py (cloud-vs-PC equivalence)",
                f"{bench} {proj} run {run} (at {fmt(at)})", "", ("yes: " + "; ".join(sorted(cands))) if cands else "no",
                "")
    if p[1] == "warm_pairs2":
        # the md's first table names its pairs (project | pair); their rows are in either round's pairs.jsonl
        listed = []
        for line in open(os.path.join(ROOT, rel)):
            m = re.match(r"\| ([a-z_]+) \| ([0-9a-f]{10}) \|", line)
            if m:
                listed.append(m.groups())
        rows = []
        for x in ("a", "b"):
            pj = os.path.join(RES, "cloud", "warm_pairs2", x, "pairs.jsonl")
            for r in (jsonl(pj) if os.path.exists(pj) else []):
                if (r.get("project"), str(r.get("id", ""))[:10]) in listed:
                    rows.append((x, r))
        later = [(x, r) for x, r in rows if ts(r.get("at")) and ts(r["at"]) > mtime]
        own = "; ".join(f"results/cloud/warm_pairs2/{x}/pairs.jsonl {r['project']} at {r['at']}" for x, r in rows) or "none"
        return (f"warm_pairs2/{p[2]}", "summary md", "warm_pairs2.py (warm base round 2)",
                ", ".join(f"{a} {b}" for a, b in listed),
                own, ("yes: " + ", ".join(r["project"] for _, r in later)) if later else "no",
                "the md is generated from the rows; no PAIRS.md in the repo")
    if p[1] == "jobs":
        return classify_job(rel, p[2], ctx)
    study, job = p[1], p[2]
    run = f"{study}/{job}"
    if p[-1] == "STOPPED_SPLIT":
        return (run, "marker", "trace10", "", "", "n/a", "marker written by trace_split.sh (job split into 6 chunks)")
    if p[3] == "work" and p[4] == "ident":
        m = re.search(r"_([0-9a-f]{12})\.json$", p[-1])
        return (run, "identity cache", "trace10 (trace10_ident.py)", f"base {m.group(1) if m else '?'}", "", "n/a",
                "per-base cache of module-global object ids; no row of its own")
    bench, proj, base = p[4], p[5], p[-1]
    tool = "trace10 (v2.6.0 default, traced)" if study == "trace10" else "design_audit (default and the audited designs)"
    rows = ctx[study].get((bench, proj, base), [])
    own = [r for r in rows if r["own"] == rel]
    newer = [r for r in rows if r["own"] != rel and r["at"] and r["at"] > mtime]
    pair = ""
    src = (own or rows or [None])[0]
    if src:
        pair = f"{bench} {proj} {src['id']} {src['sc']}"
    else:
        pair = f"{bench} {proj} {base[:-5]}"
    own_s = "; ".join(f"{r['from']} at {fmt(r['at'])}" for r in own[:2]) + (f" (+{len(own) - 2})" if len(own) > 2 else "")
    new_s = ("yes: " + "; ".join(f"{r['from']} ({r['machine']}) at {fmt(r['at'])}" for r in newer[:2])
             + (f" (+{len(newer) - 2})" if len(newer) > 2 else "")) if newer else "no"
    return (run, "per-scenario detail (side file)", tool, pair, own_s or "none", new_s, "")


def classify_job(rel, name, ctx):
    path = os.path.join(ROOT, rel)
    try:
        rec = json.load(open(path))
    except (ValueError, OSError):
        rec = {}
    start, end = ts(rec.get("start")), ts(rec.get("end"))
    status = f"{rec.get('result')} (exit {rec.get('exit')})"
    repo_same = os.path.join(RES, "cloud", "jobs", name)
    m = re.match(r"imp_(b1b|b1|b3|heldout)_(.+)_(default|no-dep-files)\.json$", name)
    if m:
        bench, proj, cfg = m.groups()
        rows = [r for r in ctx["impacted"] if (r.get("bench"), r.get("project"), r.get("config")) == (bench, proj, cfg)]
        inrun = [r for r in rows if ts(r.get("at")) and start and end and start <= ts(r["at"]) <= end]
        later = [r for r in rows if ts(r.get("at")) and end and ts(r["at"]) > end]
        untimed = sum(1 for r in rows if not r.get("at"))
        if inrun:
            own = f"results/impacted/rows.jsonl: {len(inrun)} rows stamped inside the job" + (
                f" (+{untimed} without a time)" if untimed else "")
        else:
            own = f"none ({len(rows)} rows for this bench/project/config, {untimed} without a time)"
        return ("jobs/imp (pytest-impacted runs, 12-23/24)", "job record", "pytest-impacted",
                f"{bench} {proj} config {cfg} (all pairs; {status}; {fmt(start)}..{fmt(end)})",
                own, f"yes: {len(later)} rows after the job's end" if later else "no", "")
    m = re.match(r"nriso-(heldout)-(.+?)\.aside-[a-z]+-(\d{4})-(c\d)\.json$", name)
    if m:
        bench, proj, hhmm, chunk = m.groups()
        fin = os.path.join(RES, "cloud", "jobs", f"nriso-{bench}-{proj}-{chunk}.json")
        newer = "no"
        if os.path.exists(fin):
            f = json.load(open(fin))
            if ts(f.get("end")) and end and ts(f["end"]) > end:
                newer = f"yes: results/cloud/jobs/nriso-{bench}-{proj}-{chunk}.json ({f.get('result')}, end {f.get('end')})"
        out = os.path.join(RES, "cloud", "nriso", f"{bench}-{proj}-{chunk}.json")
        return ("jobs/nriso aside (NameRTS isolation, requeued attempts, 12-24)", "job record (set-aside attempt)",
                "NameRTS isolation", f"{bench} {proj} chunk {chunk} ({status}; {fmt(start)}..{fmt(end)})",
                "none (attempt stopped before any row)", newer,
                "set aside and requeued" + (f"; the chunk's final output is results/cloud/nriso/{bench}-{proj}-{chunk}.json"
                                            if os.path.exists(out) else ""))
    m = re.match(r"b1ct-(.+)-r(\d+)-([a-z0-9]+)-a(\d+)\.json(\..+)?$", name)
    if m:
        proj, rank, rnd, att, suffix = m.group(1), int(m.group(2)), m.group(3), m.group(4), m.group(5)
        tools = {"tmcg": "testmon (round tmcg)", "nrek": "NameRTS + EkstaP (round nrek)"}.get(rnd, f"round {rnd}")
        tf = os.path.join(RES, "b1c", proj, f"tools-{rnd}.jsonl")
        rows = [r for r in jsonl(tf) if r.get("rank") == rank] if os.path.exists(tf) else []
        inrun = [r for r in rows if ts(r.get("start")) and start and end and start <= ts(r["start"]) <= end]
        later = [r for r in rows if ts(r.get("start")) and end and ts(r["start"]) > end]
        pid = rows[0]["id"][:12] if rows else "?"
        same = ""
        if os.path.exists(repo_same):
            same = ("; the same file is in the repo (results/cloud/jobs, sha256 equal)"
                    if sha256(repo_same) == sha256(path) else "; a different file of this name is in the repo")
        return ("jobs/b1ct (B1c tools, 12-24/25)", "job record" + (f" ({suffix[1:]})" if suffix else ""), tools,
                f"b1 {proj} rank {rank} ({pid}) attempt {att} ({status}; {fmt(start)}..{fmt(end)})",
                (f"results/b1c/{proj}/tools-{rnd}.jsonl: {len(inrun)} row(s) started inside the job" if inrun else "none") + same,
                ("yes: " + "; ".join(f"{r.get('status')} row started {r.get('start')}" for r in later)) if later else "no",
                "")
    return ("jobs/other", "job record", "?", name, "", "?", "not classified")


def main():
    files = []
    for dp, dn, fn in os.walk(ROOT):
        dn.sort()
        for f in sorted(fn):
            files.append(os.path.relpath(os.path.join(dp, f), ROOT))
    files.sort()
    ctx = {"trace10": study_rows("trace10"), "design_audit": study_rows("design_audit"),
           "impacted": jsonl(os.path.join(RES, "impacted", "rows.jsonl"))}
    out = []
    for rel in files:
        st = os.stat(os.path.join(ROOT, rel))
        mt = dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc).replace(microsecond=0)
        run, kind, tool, pair, own, newer, note = classify(rel, mt, ctx)
        repo_copy = os.path.join(RES, rel)    # cloud/X was results/cloud/X, cloud_equiv/X was results/cloud_equiv/X
        sh = sha256(os.path.join(ROOT, rel))
        in_repo = os.path.exists(repo_copy) and sha256(repo_copy) == sh
        out.append(dict(path=rel, size=st.st_size, mtime=mt, sha=sh, run=run, kind=kind, tool=tool, pair=pair,
                        own=own, newer=newer, note=note, in_repo=in_repo))

    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    n = len(out)
    yes = sum(1 for r in out if r["newer"].startswith("yes"))
    no = sum(1 for r in out if r["newer"] == "no")
    na = n - yes - no
    inrepo = sum(1 for r in out if r["in_repo"])
    L = [f"# Cloud result files never pulled into the repository (list only, {fmt(now)})", "",
         f"Generated by `cloud_unpulled_1226.py` (user, 2026-12-26). Source: the PC copy `~/proviso-work/cloud-results-1225`"
         f" (made 2026-12-25 ~03:05Z with a sha256 check against the cloud, NIGHT_WATCH_1221.md 03:05Z and 03:08Z entries;"
         f" outside the repo). The cloud machine was not reached. No file was moved, changed, deleted or committed; this"
         f" md is the only output.", "",
         f"**Count: {n} files** (expected {EXPECTED}: {'equal' if n == EXPECTED else 'DIFFERS'}). Total size "
         f"{sum(r['size'] for r in out) / 1e6:.1f} MB. Of these, {inrepo} are byte-identical (sha256) to a file already in"
         f" the repo at the same path under results/ (pulled with the B1c round on 12-25), so {n - inrepo} are in no form"
         f" in the repo.", "",
         f"**Newer row for the same pair and tool: {yes} yes, {no} no, {na} not applicable** (markers and caches that"
         f" belong to no single pair).", "",
         "## Definitions", "",
         "- **path**: relative to `~/proviso-work/cloud-results-1225`; `cloud/X` was `results/cloud/X` on the cloud,"
         " `cloud_equiv/X` was `results/cloud_equiv/X`. **modified (UTC)**: the copy's mtime, which kept the cloud's.",
         "- **run**: the cloud job that wrote the file (the folder under trace10/ or design_audit/, the job-record family"
         " under jobs/, the old equivalence runs, the warm_pairs2 round).",
         "- **own row**: the repository row this file is the detail of (trace10/design_audit: a row whose `side` points to"
         " this very file; job records: rows the job wrote, i.e. stamped inside its start..end).",
         "- **newer row for the same pair and tool** (the user's definition: same project, same pair, same tool, later"
         " timestamp), per kind of file:",
         "  - trace10 / design_audit side file: a row in results/trace10/, results/design_audit/ or"
         " results/cloud/<study>/*/ for the same study (= tool), bench, project and scenario (pair id + S/F/R/A, matched by"
         " the side file's name) whose `at` is later than the file's modified time and which is NOT the file's own row"
         " (its own row is written by the same run and is not a newer one).",
         "  - pytest-impacted job record (imp_*): a row in results/impacted/rows.jsonl for the same bench, project and"
         " config whose `at` is later than the job's end.",
         "  - B1c tools job record (b1ct-*): a row in results/b1c/PROJECT/tools-ROUND.jsonl for the same rank (pair) and"
         " round (tool set) whose `start` is later than the job's end.",
         "  - NameRTS isolation set-aside record (nriso-*.aside-*): the chunk's final job record in results/cloud/jobs"
         " ending later than this attempt (the chunk = the pairs it covers; isolation rows are kept per chunk).",
         "  - cloud_equiv old run: a file results/cloud_equiv/BENCH-PROJECT[.x].json whose `at` is later than this file's.",
         "  - warm_pairs2 PAIRS.md: a row of results/cloud/warm_pairs2/X/pairs.jsonl stamped later than the md.",
         "  - not applicable: trace10 identity caches (work/ident, one per base tree, no row of their own) and the"
         " STOPPED_SPLIT marker.", "",
         ]
    # per-family and per-run summaries
    def table(keyf, title):
        g = collections.OrderedDict()
        for r in sorted(out, key=lambda r: keyf(r)):
            g.setdefault(keyf(r), []).append(r)
        L.extend([f"## {title}", "", "| run | files | MB | modified (UTC) | own row in repo | newer row: yes | no | n/a |",
                  "|---|---|---|---|---|---|---|---|"])
        for k, rs in g.items():
            lo, hi = min(r["mtime"] for r in rs), max(r["mtime"] for r in rs)
            ownc = sum(1 for r in rs if r["own"] and not r["own"].startswith("none"))
            y = sum(1 for r in rs if r["newer"].startswith("yes"))
            nn = sum(1 for r in rs if r["newer"] == "no")
            L.append(f"| {k} | {len(rs)} | {sum(r['size'] for r in rs) / 1e6:.1f} | {fmt(lo)[:16]} .. {fmt(hi)[:16]} |"
                     f" {ownc} | {y} | {nn} | {len(rs) - y - nn} |")
        L.append(f"| **total** | {n} | {sum(r['size'] for r in out) / 1e6:.1f} | | "
                 f"{sum(1 for r in out if r['own'] and not r['own'].startswith('none'))} | {yes} | {no} | {na} |")
        L.append("")
    table(lambda r: r["run"].split("/")[0] if r["run"].split("/")[0] in ("trace10", "design_audit") else r["run"],
          "Summary per family")
    table(lambda r: r["run"], "Summary per run")
    L.extend(["## Files", "",
              "| path | size | modified (UTC) | sha256 | run | kind | tool | pair | own row in repo | newer row | note |",
              "|---|---|---|---|---|---|---|---|---|---|---|"])
    for r in out:
        note = r["note"] + ("; byte-identical copy already in the repo" if r["in_repo"] else "")
        cells = [r["path"], str(r["size"]), fmt(r["mtime"]), r["sha"], r["run"], r["kind"], r["tool"], r["pair"],
                 r["own"], r["newer"], note.strip("; ")]
        L.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    L.append("")
    with open(OUT, "w") as f:
        f.write("\n".join(L))
    print(f"{OUT}: {n} files, newer yes {yes}, no {no}, n/a {na}, identical in repo {inrepo}")


if __name__ == "__main__":
    main()
