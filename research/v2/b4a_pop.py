"""b4a_pop.py (user, 2026-12-09): B4a extended to the population, by results/b4a/RULE.md addendum A6 (09b1aa7, committed
before the store was listed for it; A6.1 amended in b3e336b: log artifacts removed population-wide). Read-only: no tool and no test is run, nothing in src/ changes; sessions are
downloaded once into <PROVISO_WORK>/swe/trajs/files/ (outside the repository, shared with b4a.py) and classified by
b4a.py's own extraction, unchanged. The 165-session study (results/b4a/REPORT.md) stays as it is.

  python research/v2/b4a_pop.py list      store listing -> results/b4a/population.json, step-1 counts (no download)
  python research/v2/b4a_pop.py match     comparison group (A6.4): report checks and the seeded draw -> results/b4a/
                                          comparison_draw.json (no session is downloaded or read)
  python research/v2/b4a_pop.py fetch     both groups' sessions (stops if over the A6.2 20 GB gate or the user's 10 GB,
                                          or after 4 h downloading; pauses while C: has under 20 GB free)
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
import urllib.request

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


# --------------------------------------------------------------------------------------------- A6.4 comparison group

DRAW = os.path.join(OUT, "comparison_draw.json")
FETCHED = os.path.join(TF.CACHE, "pop_fetch.json")          # what was downloaded, with sha256; outside the repository
ALERTS = os.path.expanduser("~/proviso-logs/nightwatch.alerts")
OVLOG = os.path.expanduser("~/proviso-logs/overnight.log")
C_MIN = 20 * 2 ** 30           # (user, 2026-12-12) the download pauses while C: has less than 20 GB free, and says so
USER_MAX_BYTES = 10 * 10 ** 9  # (user, 2026-12-11) stop before downloading if it would exceed 10 GB ...
USER_MAX_S = 4 * 3600          # ... or once the downloading itself has taken 4 hours


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def alert(msg):
    line = f"{now()} B4A FETCH: {msg}\n"
    for p in (ALERTS, OVLOG):
        with open(p, "a") as fh:
            fh.write(line)
    print(line, end="", flush=True)


def report_check(split, sub, inst):
    """A6.4 "broke no test on SWE-bench's lists" for (submission, instance): returns (outcome, why, store key).
    outcome "ok": the submission's own report.json (<split>/<sub>/logs/<I>/report.json, else the same under bash-only/)
    says the patch applied, has tests_status, and its PASS_TO_PASS failure list is empty. "fails": the report is read
    and one of those does not hold. "unreadable": no report read (missing, refused, not JSON, no entry for I). A refused
    request is recorded and not retried another way. Each report is fetched once and kept in pop_reports/ (outside the
    repository); a rerun reads the kept copy, so the draw is the same."""
    os.makedirs(REPORTS, exist_ok=True)
    cache = os.path.join(REPORTS, f"{split}__{sub}__{inst}.json")
    rec = TF.jload(cache, None)
    if rec is None:
        rec = {"tried": []}
        for key in (f"{split}/{sub}/logs/{inst}/report.json", f"bash-only/{sub}/logs/{inst}/report.json"):
            wait_window()
            TF.gate(f"b4a_pop report:{key}")
            try:
                body = TF.http(TF.BUCKET + urllib.parse.quote(key))
            except urllib.error.HTTPError as e:
                rec["tried"].append([key, f"HTTP {e.code}"])
                if e.code == 404:
                    continue
                break
            except Exception as e:  # noqa: BLE001
                rec["tried"].append([key, f"{type(e).__name__}: {str(e)[:120]}"])
                break
            rec.update(key=key, body=body.decode("utf-8", "replace"), sha256=hashlib.sha256(body).hexdigest())
            break
        rec["fetched"] = now()
        TF.jdump(rec, cache)
        time.sleep(0.1)
    if "body" not in rec:
        return "unreadable", "no report.json read (" + "; ".join(f"{k}: {s}" for k, s in rec["tried"]) + ")", None
    try:
        doc = json.loads(rec["body"])
    except ValueError:
        return "unreadable", "report.json is not JSON", rec["key"]
    r = doc.get(inst) if isinstance(doc, dict) else None
    if not isinstance(r, dict):
        return "unreadable", "report.json has no entry for the instance", rec["key"]
    if r.get("patch_successfully_applied") is not True:
        return "fails", "the report does not say the patch applied", rec["key"]
    ts = r.get("tests_status")
    if not isinstance(ts, dict) or not ts:
        return "fails", "the report has no tests_status", rec["key"]
    p2p = ts.get("PASS_TO_PASS")
    fail = p2p.get("failure") if isinstance(p2p, dict) else None
    if not isinstance(fail, list):
        return "fails", "tests_status has no PASS_TO_PASS failure list", rec["key"]
    if fail:
        return "fails", f"PASS_TO_PASS failure list has {len(fail)} test(s)", rec["key"]
    return "ok", "", rec["key"]


def do_match():
    """A6.4 draw, before any session is read. The readable regressing cases (log artifacts left out), sorted by id, are
    shuffled with random.Random(20261213); in that order each case draws, with the same random stream, one candidate at
    a time (rng.randrange over its candidates sorted by (split, submission)) from the readable sessions of the same
    instance by another submission of the same framework, among the population's submissions, that is not a
    (submission, instance) of regressions.jsonl and not drawn before; a candidate whose report check is not "ok" is
    skipped and the next one drawn. Writes results/b4a/comparison_draw.json. Downloads no session."""
    doc = json.load(open(POP))
    reg = sorted((c for c in doc["cases"] if c["readable"] and not c["log_artifact"]), key=lambda c: c["id"])
    by = {c["id"]: c for c in reg}
    order = [c["id"] for c in reg]
    rng = random.Random(SEED_MATCH)
    rng.shuffle(order)
    pool = doc["comparison_pool"]
    used, out, outcomes = set(), [], collections.Counter()
    for k, cid in enumerate(order):
        c = by[cid]
        cands = sorted((x for x in pool.get(f"{c['instance']}|{c['framework']}", [])
                        if x["agent"] != c["agent"] and (x["split"], x["agent"], c["instance"]) not in used),
                       key=lambda x: (x["split"], x["agent"]))
        rec = {"case": cid, "order": k, "instance": c["instance"], "repo": c["repo"], "framework": c["framework"],
               "in_core": c.get("in_core", False), "candidates": len(cands), "tried": [], "match": None}
        while cands:
            x = cands.pop(rng.randrange(len(cands)))
            outcome, why, rkey = report_check(x["split"], x["agent"], c["instance"])
            outcomes[outcome] += 1
            rec["tried"].append({"split": x["split"], "agent": x["agent"], "outcome": outcome, "why": why,
                                 "report": rkey})
            if outcome == "ok":
                used.add((x["split"], x["agent"], c["instance"]))
                rec["match"] = {"id": f"{c['instance']}::{x['split']}/{x['agent']}", "split": x["split"],
                                "agent": x["agent"], "store_key": x["key"], "bytes": x["bytes"], "report": rkey}
                break
        out.append(rec)
        if k % 100 == 0:
            print(time.strftime("%H:%M:%S"), f"draw {k}/{len(order)}; matched so far",
                  sum(1 for r in out if r["match"]), dict(outcomes), flush=True)
    m = [r for r in out if r["match"]]
    counts = {"regressing_readable": len(out), "matched": len(m),
              "no_candidate": sum(1 for r in out if r["candidates"] == 0),
              "candidates_all_failed": sum(1 for r in out if r["candidates"] and not r["match"]),
              "report_checks": dict(outcomes), "comparison_bytes": sum(r["match"]["bytes"] for r in m),
              "core_regressing_readable": sum(1 for r in out if r["in_core"]),
              "core_matched": sum(1 for r in m if r["in_core"])}
    TF.jdump({"written": now(), "rule": "results/b4a/RULE.md addendum A6.4 (09b1aa7)", "seed": SEED_MATCH,
              "script": "research/v2/b4a_pop.py match", "counts": counts, "cases": out}, DRAW)
    print(json.dumps(counts, indent=1))
    return counts


def _c_free():
    st = os.statvfs("/mnt/c")
    return st.f_bavail * st.f_frsize


def _stream(url, dest):
    """Download URL to DEST through DEST.part, in 1 MB pieces (a session can be over 1 GB); (bytes, sha256). Transient
    errors are tried 3 times as traj_feasibility.http does; 403 and 404 are raised at once (not retried another way)."""
    err = None
    for k in range(3):
        try:
            h, n = hashlib.sha256(), 0
            with urllib.request.urlopen(url, timeout=60) as r, open(dest + ".part", "wb") as fh:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    fh.write(b)
                    h.update(b)
                    n += len(b)
            os.replace(dest + ".part", dest)
            return n, h.hexdigest()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                raise
            err = e
        except OSError as e:
            err = e
        time.sleep(5 * (k + 1))
    raise err


def do_fetch():
    """Download the readable sessions of both groups that are not here yet: the regressing cases (log artifacts left
    out), then the comparison cases of comparison_draw.json. Stops before any download if the total is over the A6.2
    gate (20 GB) or the user's 10 GB; stops once the downloading itself has taken 4 h. Between files: waits while
    overnight/main.window exists, at the side gate (side.hold, the memory guard's side.pause), and while C: has under
    20 GB free (alert on pause and on resume). Records each file's size and sha256 in pop_fetch.json."""
    import urllib.request  # noqa: F401
    doc, draw = json.load(open(POP)), json.load(open(DRAW))
    items, seen = [], set()
    for c in sorted((c for c in doc["cases"] if c["readable"] and not c["log_artifact"]), key=lambda c: c["id"]):
        items.append({"group": "regressing", "id": c["id"], "store_key": c["store_key"], "bytes": c["bytes"]})
    for r in draw["cases"]:
        if r["match"]:
            m = r["match"]
            items.append({"group": "comparison", "id": m["id"], "for": r["case"], "store_key": m["store_key"],
                          "bytes": m["bytes"]})
    todo = []
    for it in items:
        if it["store_key"] not in seen and not os.path.exists(b4a.local(it["store_key"])):
            todo.append(it)
        seen.add(it["store_key"])
    total = sum(it["bytes"] for it in todo)
    msg = (f"{len(todo)} files to download ({sum(it['group'] == 'regressing' for it in todo)} regressing, "
           f"{sum(it['group'] == 'comparison' for it in todo)} comparison), {total / 1e9:.2f} GB")
    if total > GATE_BYTES or total > USER_MAX_BYTES:
        alert(f"STOPPED before any download: {msg}, over the {'A6.2 20 GB gate' if total > GATE_BYTES else '10 GB limit'}")
        return 2
    alert(f"starts: {msg}; C: {_c_free() / 2 ** 30:.1f} GB free")
    got = TF.jload(FETCHED, {}) or {}
    active, t_wall, done_b, paused = 0.0, time.time(), 0, False
    for n, it in enumerate(todo):
        wait_window()
        TF.gate(f"b4a_pop fetch:{it['id']}")
        while _c_free() < C_MIN:
            if not paused:
                alert(f"PAUSED: C: has {_c_free() / 2 ** 30:.2f} GB free, under 20 GB; {n} of {len(todo)} files done")
                paused = True
            time.sleep(60)
        if paused:
            alert(f"resumed: C: has {_c_free() / 2 ** 30:.2f} GB free")
            paused = False
        if active > USER_MAX_S:
            alert(f"STOPPED after 4 h of downloading: {n} of {len(todo)} files, {done_b / 1e9:.2f} GB done")
            TF.jdump(got, FETCHED)
            return 3
        dest = b4a.local(it["store_key"])
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        t = time.time()
        try:
            nb, sha = _stream(TF.BUCKET + urllib.parse.quote(it["store_key"]), dest)
        except urllib.error.HTTPError as e:
            got[it["store_key"]] = {**it, "error": f"HTTP {e.code} {e.reason} (refused; not retried another way)"}
            print("REFUSED", it["id"], e.code, flush=True)
            continue
        except Exception as e:  # noqa: BLE001
            got[it["store_key"]] = {**it, "error": f"{type(e).__name__}: {str(e)[:160]} (not retried another way)"}
            print("FAILED", it["id"], flush=True)
            continue
        finally:
            active += time.time() - t
        done_b += nb
        got[it["store_key"]] = {**it, "bytes_local": nb, "sha256": sha, "fetched": now(),
                                "size_differs": nb != it["bytes"]}
        if n % 25 == 0:
            TF.jdump(got, FETCHED)
            print(time.strftime("%H:%M:%S"), f"{n + 1}/{len(todo)} {done_b / 1e9:.2f} GB, {active / 60:.0f} min "
                  f"downloading; C: {_c_free() / 2 ** 30:.1f} GB", flush=True)
        time.sleep(0.2)
    TF.jdump(got, FETCHED)
    bad = [k for k, v in got.items() if v.get("error")]
    alert(f"done: {len(todo) - len(bad)} of {len(todo)} files, {done_b / 1e9:.2f} GB, {active / 60:.0f} min "
          f"downloading, {(time.time() - t_wall) / 60:.0f} min in all; {len(bad)} refused or failed; "
          f"C: {_c_free() / 2 ** 30:.1f} GB free")
    return 0



def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        do_list()
    elif cmd == "step1":
        step1(json.load(open(POP)))
    elif cmd == "match":
        do_match()
    elif cmd == "fetch":
        sys.exit(do_fetch())
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
