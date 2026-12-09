"""b4a_pop.py (user, 2026-12-09): B4a extended to the population, by results/b4a/RULE.md addendum A6 (09b1aa7, committed
before the store was listed for it; A6.1 amended in b3e336b: log artifacts removed population-wide). Read-only: no tool and no test is run, nothing in src/ changes; sessions are
downloaded once into <PROVISO_WORK>/swe/trajs/files/ (outside the repository, shared with b4a.py) and classified by
b4a.py's own extraction, unchanged. The 165-session study (results/b4a/REPORT.md) stays as it is.

  python research/v2/b4a_pop.py list      store listing -> results/b4a/population.json, step-1 counts (no download)
  python research/v2/b4a_pop.py fetch     regressing sessions (stops if the A6.2 gate is over 20 GB)
  python research/v2/b4a_pop.py match     comparison group (A6.4): report checks, draw, fetch
  python research/v2/b4a_pop.py extract   both groups -> results/b4a/population_extract.jsonl
  python research/v2/b4a_pop.py report    results/b4a/POPULATION.md, POP_SAMPLE_SHEET.csv, POP_SAMPLE_KEY.csv
Waits while overnight/main.window exists, between items."""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import math
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import traj_feasibility as TF  # noqa: E402
import b4a  # noqa: E402

OUT = b4a.OUT
SWE = TF.SWE
LISTING = os.path.join(TF.CACHE, "pop_listing.json")       # outside the repository
REPORTS = os.path.join(TF.CACHE, "pop_reports")             # report.json of drawn candidates, outside the repository
POP = os.path.join(OUT, "population.json")
EXTRACT = os.path.join(OUT, "population_extract.jsonl")
REPOS = ["sympy__sympy", "sphinx-doc__sphinx", "pydata__xarray", "pytest-dev__pytest", "psf__requests",
         "pylint-dev__pylint", "mwaskom__seaborn", "pallets__flask"]
GATE_BYTES = 20 * 10 ** 9
SEED_MATCH, SEED_SAMPLE, SEED_SHUFFLE = 20261213, 20261214, 20261215
INST = re.compile(r"^([A-Za-z0-9_.-]+?__[A-Za-z0-9_.-]+?-\d+)(?:[./]|$)")

# A6.3: framework from the submission name (after the date); the first keyword that matches wins; no match -> the name
FRAMEWORKS = [
    (r"mini-v", "mini-swe-agent"), (r"livesweagent", "Live-SWE-agent"), (r"sweagent", "SWE-agent"),
    (r"SAGE", "Salesforce SAGE"), (r"opendevin|openhands|OpenHands", "OpenHands (OpenDevin)"),
    (r"epam-ai-run", "epam-ai-run"), (r"RepoGraph", "RepoGraph"), (r"Isoform", "Isoform"), (r"emergent", "emergent"),
    (r"KGCompass", "KGCompass"), (r"marscode-agent", "MarsCode Agent"), (r"^gru$", "Gru"),
    (r"lingma-agent", "Lingma Agent"), (r"^solver$", "Solver"), (r"nfactorial", "nFactorial"),
    (r"composio_swekit", "Composio SWE-Kit"), (r"^tools_claude", "Anthropic tools scaffold"),
    (r"agentless", "Agentless"), (r"autocoderover", "AutoCodeRover"), (r"^devlo$", "devlo"), (r"navie", "AppMap Navie"),
    (r"moatless", "Moatless Tools"), (r"amazon-q-developer-agent", "Amazon Q Developer"), (r"SWE-Fixer", "SWE-Fixer"),
    (r"blackboxai_agent", "Blackbox AI"), (r"codefuse", "CodeFuse"), (r"codeshell", "CodeShell"),
    (r"Refact_Agent", "Refact Agent"), (r"cortexa", "Cortexa"), (r"augment_agent", "Augment Agent"),
    (r"^trae", "TRAE"), (r"patchpilot", "PatchPilot"), (r"ExpeRepair", "ExpeRepair"), (r"Skywork-SWE", "Skywork-SWE"),
    (r"deepswerl_r2eagent", "DeepSWE (R2E-Gym agent)"), (r"entroPO", "entroPO"), (r"^warp$", "Warp"),
    (r"atlassian-rovo-dev", "Rovo Dev"), (r"Lingxi", "Lingxi"), (r"zai_glm", "Z.ai GLM"), (r"Prometheus", "Prometheus"),
    (r"sonar-foundation-agent", "Sonar Foundation Agent"), (r"^frog", "frog (frogboss/frogmini)"),
    (r"artemis_agent", "Artemis"), (r"nebius", "Nebius search"),
]


def framework(sub):
    name = sub.split("_", 1)[1] if re.match(r"^\d{8}_", sub) else sub
    for k, v in FRAMEWORKS:
        if re.search(k, name):
            return v
    return name


def wait_window():
    b4a.wait_window()


def jsonl(p):
    out = []
    for l in open(p):
        try:
            out.append(json.loads(l))
        except ValueError:
            pass
    return out


# --------------------------------------------------------------------------------------------- A6.1 population

def log_artifacts():
    """(A6.1 amended, b3e336b) every sphinx regressing patch that swe_install_edits.py population (2026-12-06) marked
    `artifact` (SWE-bench's tox.ini install-step hunk, -rA lost under SWE-bench's apply chain, broken tests that fit a
    log with no results); B3's own 36 sampled log artifacts are among them (checked here). Returns (ids, sphinx rows
    checked)."""
    rows = json.load(open(os.path.join(SWE, "install_edits_sphinx.json")))["rows"]
    bad = [r["case"] for r in rows if r.get("status") != "ok"]
    if bad:
        raise SystemExit(f"install_edits_sphinx.json: {len(bad)} patches not checked ({bad[:3]}); A6.1 needs all")
    ids = set()
    for r in rows:
        if r["artifact"]:
            split, sub, inst = r["case"].split("/", 2)
            ids.add(f"{inst}::{split}/{sub}")
    b3 = set()
    for f in sorted(os.listdir(os.path.join(TF.RES, "b3"))):
        if re.match(r"rows\.w\d+\.jsonl$", f):
            for r in jsonl(os.path.join(TF.RES, "b3", f)):
                if r.get("not_reproduced_sub") == "SWE-bench log artifact":
                    b3.add(r["id"])
    if b3 - ids:
        raise SystemExit(f"B3 log artifacts not among the population's: {sorted(b3 - ids)[:5]}")
    return ids, {f"{r['case'].split('/', 2)[2]}::{r['case'].rsplit('/', 1)[0]}" for r in rows}


def population():
    raw = jsonl(os.path.join(SWE, "regressions.jsonl"))
    raw = [r for r in raw if r["repo"] in REPOS]
    art, checked = log_artifacts()
    gen = [r for r in raw if r["p2p_failed_genuine"]]
    miss = [r for r in gen if r["repo"] == "sphinx-doc__sphinx"
            and f"{r['instance']}::{r['split']}/{r['submission']}" not in checked]
    if miss:
        raise SystemExit(f"{len(miss)} sphinx regressing patches have no install-step check (A6.1 amended)")
    cases = []
    for r in gen:
        cid = f"{r['instance']}::{r['split']}/{r['submission']}"
        cases.append({"id": cid, "instance": r["instance"], "repo": r["repo"], "split": r["split"],
                      "agent": r["submission"], "framework": framework(r["submission"]),
                      "broken": r["p2p_failed_genuine"], "log_artifact": cid in art})
    return raw, cases


# --------------------------------------------------------------------------------------------- A6.2 store listing

def ls_all(prefix):
    keys, token = [], None
    while True:
        q = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
        if token:
            q["continuation-token"] = token
        t = TF.http(TF.BUCKET + "?" + urllib.parse.urlencode(q)).decode()
        keys += [(re.search(r"<Key>(.*?)</Key>", b).group(1), int(re.search(r"<Size>(\d+)</Size>", b).group(1)))
                 for b in re.findall(r"<Contents>(.*?)</Contents>", t, re.S)]
        m = re.search(r"<NextContinuationToken>(.*?)</NextContinuationToken>", t)
        if "<IsTruncated>true</IsTruncated>" in t and m:
            token = m.group(1).replace("&amp;", "&")
            time.sleep(0.2)
            continue
        return keys


def do_listing(subs):
    lst = TF.jload(LISTING, {}) or {}
    for split, sub in sorted(subs):
        key = f"{split}/{sub}"
        if lst.get(key, {}).get("done"):
            continue
        wait_window()
        TF.gate(f"b4a_pop listing:{key}")
        rec = {"prefix": None, "files": {}, "errors": []}
        for top in (f"{split}/{sub}/trajs/", f"bash-only/{sub}/trajs/"):
            try:
                k, pre = TF.ls(top, 3, "/")
            except Exception as e:  # noqa: BLE001
                rec["errors"].append(f"{top}: {str(e)[:160]}")
                continue
            if k or pre:
                rec["prefix"] = top
                break
        if rec["prefix"]:
            for repo in REPOS:
                try:
                    keys = ls_all(rec["prefix"] + repo + "-")
                except Exception as e:  # noqa: BLE001
                    rec["errors"].append(f"{rec['prefix']}{repo}-: {str(e)[:160]} (not retried another way)")
                    continue
                for k, s in keys:
                    m = INST.match(k[len(rec["prefix"]):])
                    if m:
                        rec["files"].setdefault(m.group(1), []).append([k, s])
                time.sleep(0.2)
        rec["done"] = True
        lst[key] = rec
        TF.jdump(lst, LISTING)
        print(time.strftime("%H:%M:%S"), "listed", key, rec["prefix"], len(rec["files"]), "instances",
              ("errors: " + "; ".join(rec["errors"])) if rec["errors"] else "", flush=True)
    return lst


def session_of(files):
    """(key, size) of the readable session (A6.2): the first .traj / .traj.json in key order, else None."""
    tr = sorted((k, s) for k, s in files if k.endswith((".traj", ".traj.json")))
    return tuple(tr[0]) if tr else None


def fmt_of(files):
    kinds = sorted({TF.traj_kind(k) for k, _ in files})
    return "; ".join(kinds)


def do_list():
    raw, cases = population()
    subs = {(c["split"], c["agent"]) for c in cases}
    lst = do_listing(subs)
    core = {c["id"] for c in (TF.jload(os.path.join(OUT, "sessions.json"), {}) or {}).get("cases", [])}
    for c in cases:
        rec = lst.get(f"{c['split']}/{c['agent']}") or {}
        files = rec.get("files", {}).get(c["instance"]) or []
        c["publishes_session"] = bool(files)
        c["session_files"] = [k.rsplit("/", 1)[-1] for k, _ in files][:8]
        c["session_formats"] = fmt_of(files) if files else None
        s = session_of(files)
        c["store_key"], c["bytes"] = (s if s else (None, None))
        c["readable"] = bool(s)
        c["in_core"] = c["id"] in core
        c["listing_error"] = bool(rec.get("errors")) and not rec.get("prefix")
    # the comparison pool's size (A6.4 candidates before the report check), for the download estimate only
    reg_raw = {(r["submission"], r["instance"]) for r in raw}
    insts = {c["instance"] for c in cases}
    fw_of = {(c["split"], c["agent"]): c["framework"] for c in cases}
    pool = collections.defaultdict(list)
    for key, rec in lst.items():
        split, sub = key.split("/", 1)
        for inst, files in (rec.get("files") or {}).items():
            if inst in insts and (sub, inst) not in reg_raw:
                s = session_of(files)
                if s:
                    pool[(inst, fw_of[(split, sub)])].append({"split": split, "agent": sub, "key": s[0], "bytes": s[1]})
    doc = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "rule": "results/b4a/RULE.md addendum A6 (09b1aa7; A6.1 amended b3e336b)",
           "source": "results/swe/regressions.jsonl (p2p_failed_genuine not empty) x the public swe-bench-submissions "
                     "store's trajs/ listing, read " + time.strftime("%Y-%m-%d"),
           "frameworks": {s: framework(s) for s in sorted({c["agent"] for c in cases})},
           "raw_rows": len(raw), "genuine_rows": len(cases),
           "cases": cases,
           "comparison_pool": {f"{i}|{f}": v for (i, f), v in sorted(pool.items())}}
    TF.jdump(doc, POP)
    step1(doc)
    return doc


def step1(doc, out=None):
    cs = doc["cases"]
    kept = [c for c in cs if not c["log_artifact"]]
    L = []
    pub = [c for c in kept if c["publishes_session"]]
    rd = [c for c in kept if c["readable"]]
    new = [c for c in rd if not os.path.exists(b4a.local(c["store_key"]))]
    nb = sum(c["bytes"] for c in new)
    pool = doc["comparison_pool"]
    pool_by = collections.defaultdict(list)
    for k, v in pool.items():
        pool_by[k.split("|", 1)[1]] += v
    # estimate of the comparison download: one candidate per readable regressing case that has one, at the mean size
    # of its (instance, framework) pool
    est = 0
    n_match = 0
    for c in rd:
        v = pool.get(f"{c['instance']}|{c['framework']}") or []
        v = [x for x in v if x["agent"] != c["agent"]]
        if v:
            n_match += 1
            est += sum(x["bytes"] for x in v) / len(v)
    L += [f"Raw rows on the 8 repositories: {doc['raw_rows']}; with a genuine broken test (A6.1): {doc['genuine_rows']}; "
          f"log artifacts left out: {len(cs) - len(kept)}; cases: {len(kept)}.",
          f"Publish a session (any file for the instance under trajs/): {len(pub)}; in a format the rule reads "
          f"(.traj / .traj.json): {len(rd)}; already downloaded (B4a core or earlier): {len(rd) - len(new)}.",
          f"Distinct (submission, instance) among the readable ones: {len({(c['agent'], c['instance']) for c in rd})}.",
          f"Download, regressing group: {len(new)} files, {nb / 1e9:.2f} GB. Comparison group (estimate, A6.4 before the "
          f"report check): {n_match} regressing cases have a candidate; about {est / 1e9:.2f} GB. Total about "
          f"{(nb + est) / 1e9:.2f} GB; gate 20 GB.", ""]

    def table(name, key):
        g = collections.defaultdict(list)
        for c in kept:
            g[key(c)].append(c)
        rows = [f"| {name} | Regressing cases | Publish a session | Readable format | MB to download |",
                "|---|---|---|---|---|"]
        for k in sorted(g, key=lambda k: (-sum(c['readable'] for c in g[k]), -len(g[k]), k)):
            v = g[k]
            rows.append(f"| {k} | {len(v)} | {sum(c['publishes_session'] for c in v)} | {sum(c['readable'] for c in v)} | "
                        f"{sum(c['bytes'] for c in v if c['readable'] and c in new) / 1e6:.0f} |")
        rows.append(f"| **all** | {len(kept)} | {len(pub)} | {len(rd)} | {nb / 1e6:.0f} |")
        return rows + [""]
    L += ["### Per repository", ""] + table("Repository", lambda c: c["repo"])
    L += ["### Per framework", ""] + table("Framework", lambda c: c["framework"])
    L += ["### Per agent (submission)", ""] + table("Agent", lambda c: c["agent"])
    fm = collections.Counter(c["session_formats"] for c in pub if not c["readable"])
    L += ["Formats of the sessions the rule does not read: " + (", ".join(f"{k} {n}" for k, n in fm.most_common()) or "none") + ".", ""]
    L += ["Comparison pool (readable sessions of non-regressing patches of the same instances, by framework; before the "
          "report check): " + ", ".join(f"{k} {len(v)}" for k, v in sorted(pool_by.items(), key=lambda x: -len(x[1]))) + ".", ""]
    errs = [k for k, v in (TF.jload(LISTING, {}) or {}).items() if v.get("errors")]
    if errs:
        L += [f"Listing errors (recorded, not retried another way): {len(errs)} submissions: " + ", ".join(errs[:20]) + "."]
    text = "\n".join(L)
    open(out or os.path.join(TF.CACHE, "pop_step1.md"), "w").write(text + "\n")
    print(text)
    return text, nb + est


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        do_list()
    elif cmd == "step1":
        step1(json.load(open(POP)))
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
