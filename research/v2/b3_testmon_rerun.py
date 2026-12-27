"""(user, 2026-12-17, audit of testmon's package lists, groups 3 and 4) testmon only, rerun for six B3 cases whose stored
testmon database's package list differs from the environment's at selection (results/audit/testmon_env.json):
  pydata__xarray-6744, 4 submissions: the database was recorded at 03:44 with one xarray install, the cases from
    04:22 on ran with another (the first case, 04:05, selected 26 tests; these four every test, 11,666 of 11,666:
    testmon's package check re-selects everything when the lists differ). testmon's stored status message is empty
    ("testmon: "), so the stored data does not show the check's message itself.
  sphinx-doc__sphinx-9602 and -10757, one submission each: rows rerun on 12-14 against the database recorded on 12-07
    (Sphinx's dev version carries the install date); testmon's selection failed (no collection output).
For each instance: its SWE environment is copied (under the environment's lock, for the copy only), the instance's base
tree is installed into the copy (b3.base_tree, worker tree w7), a fresh testmon database is recorded there, and each
case's patch is applied (b3's rule) and selected with pipeline.testmon_select, whose package check (2026-12-17) confirms
with testmon's own function that the database and the environment agree before selecting. No live environment is
changed. Nothing else is rerun: the case's ground truth (failing tests), universe and test times are the stored row's.
The new entry is scored as B3 scores it (b1.score, visible.annotate_new, b3.session_visible, b3.summary).

  python3 b3_testmon_rerun.py run     # -> results/b3/testmon_rerun.jsonl (one line per case)
  python3 b3_testmon_rerun.py apply   # rows rewritten (testmon only); each old row -> results/b3/superseded.jsonl
"""
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import b1b  # noqa: E402
import b3  # noqa: E402
import pipeline as PL  # noqa: E402
import swe_envlock  # noqa: E402
import swe_eval as E  # noqa: E402
import swe_install_edits as IE  # noqa: E402
import swe_probe as P  # noqa: E402
import visible  # noqa: E402

TARGETS = {
    "pydata__xarray-6744": [
        "pydata__xarray-6744::verified/20250122_autocoderover-v2.1-claude-3-5-sonnet-20241022",
        "pydata__xarray-6744::verified/20241002_lingma-agent_lingma-swe-gpt-7b",
        "pydata__xarray-6744::verified/20251201_mini-v1.17.1_glm-4.6",
        "pydata__xarray-6744::verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct"],
    "sphinx-doc__sphinx-9602": ["sphinx-doc__sphinx-9602::verified/20250726_mini-v1.0.0_gemini-2.5-pro"],
    "sphinx-doc__sphinx-10757": ["sphinx-doc__sphinx-10757::test/20240620_sweagent_claude3.5sonnet"],
}
WHY = ("testmon rerun (user, 2026-12-17): the stored database's package list differed from the environment's at "
       "selection (results/audit/testmon_env.json); database recorded and selection made in one copy of the SWE "
       "environment, confirmed equal by testmon's own function before selecting (b3_testmon_rerun.py)")
OUTF = os.path.join(b3.OUT, "testmon_rerun.jsonl")
TREE_I = 7
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
COPIES = os.path.join(W, "swe", "envcopies")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def stored_rows():
    last = {}
    for f in sorted(os.listdir(b3.OUT)):
        if f.startswith("rows.w") and f.endswith(".jsonl"):
            for line in open(os.path.join(b3.OUT, f)):
                if line.strip():
                    r = json.loads(line)
                    last[r["id"]] = (f, r)
    return last


def env_copy(py):
    """A copy of the SWE environment `py` belongs to, taken while holding that environment's lock (and with no other
    process running from it), so the copy is consistent; the live environment is only read."""
    src = os.path.dirname(os.path.dirname(py))
    dst = os.path.join(COPIES, os.path.basename(src) + ".b3tm")
    swe_envlock.hold(py, wait_busy=True, log=b3.log)
    try:
        if os.path.exists(dst):
            shutil.rmtree(dst)
        os.makedirs(COPIES, exist_ok=True)
        subprocess.run(["cp", "-a", src, dst], check=True)
    finally:
        swe_envlock.release()
    return os.path.join(dst, "bin", "python")


def select(tree, db, universe):
    """b1.selections' testmon block, alone (raw kept for the side file; full error text kept)."""
    sets, extra, raw = {}, {}, {}
    always = {n for n in universe if n.split("::", 1)[0] in set(PL._noext_test_files(tree))}
    try:
        got, secs = b1._timed(PL.testmon_select, tree, db)
        raw["testmon"] = sorted(got)
        errs = PL.TESTMON_LAST.get("collect_errors")
        raw["testmon_collect_errors"] = errs
        raw["testmon_always_added"] = sorted(always)
        sets["testmon"] = (set(got) & universe) | always
        extra["testmon"] = {"selection_s": secs, "collect_errors": errs, "status": PL.TESTMON_LAST.get("status")}
        full = None
    except Exception as e:  # noqa: BLE001
        sets["testmon"] = {"error": repr(e)[:300]}
        full = repr(e)
    return sets, extra, raw, full


def run():
    stored = stored_rows()
    meta = P.load_instances()
    plan = {x["instance"]: (x, cs) for x, cs in b3.cases()}
    envs = b1b.envs_ok()
    for inst, ids in TARGETS.items():
        x, cs = plan[inst]
        cs = [c for c in cs if c["id"] in ids]
        if len(cs) != len(ids) or any(c["id"] not in stored or stored[c["id"]][1].get("status") != "ok" for c in cs):
            raise SystemExit(f"{inst}: the target cases are not all stored ok rows")
        old0 = stored[cs[0]["id"]][1]
        py = env_copy(envs[(x["repo"], x["version"])])
        b3.configure(x["repo"], x["version"], py)
        m = meta[inst]
        tree, f, inst_info = b3.base_tree(m, TREE_I)
        if f != old0.get("base_commit_tree"):
            raise SystemExit(f"{inst}: base tree commit {f} differs from the stored {old0.get('base_commit_tree')}")
        if not any(os.path.exists(os.path.join(tree, t_)) for t_ in PL.CFG["targets"]):   # as b3.setup_instance
            alt = os.path.join(PL.CFG["pkg"], "tests")
            if os.path.isdir(os.path.join(tree, alt)):
                PL.CFG["targets"], PL.CFG["test_dirs"] = [alt], alt
        d_old = os.path.join(PL.WORK, "b3", inst)
        d = os.path.join(PL.WORK, "b3tm", inst)
        os.makedirs(d, exist_ok=True)
        base = {k: tuple(v) for k, v in PL.jload(os.path.join(d_old, "base_outcomes.json")).items()}
        base_fail = PL.failing(base)
        cov = PL.jload(os.path.join(d_old, "covmap.json"))
        universe, missing = b1.universe_at(cov, base, base_fail, "plain")
        if len(universe) != old0.get("universe"):
            raise SystemExit(f"{inst}: universe {len(universe)} differs from the stored {old0.get('universe')}")
        plain = {k: tt for k, (ok_, tt) in base.items()}
        db = os.path.join(d, "testmondata")
        for s_ in ("", "-wal", "-shm"):
            if os.path.exists(db + s_):
                os.remove(db + s_)
        t = time.time()
        made = PL.testmon(tree, db)
        rec_s = round(time.time() - t, 1)
        rec_check = PL.testmon_package_check(tree, db) if made else {"result": "not checked", "why": "no database"}
        b3.log(inst, "testmon recorded in", rec_s, "s; package check", rec_check.get("result"))
        tp_files = set(__import__("re").findall(r"(?m)^diff --git a/\S+ b/(\S+)", m.get("test_patch") or ""))
        for c in cs:
            fn, old = stored[c["id"]]
            agent, _ = E.without_files(b3.patch_text(c), tp_files)

            def base_text(p_):
                p_ = os.path.join(tree, p_)
                return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
            agent, _ = IE.strip(agent, inst.rsplit("-", 1)[0], m.get("version") or "", base_text)
            dc = os.path.join(d, __import__("re").sub(r"[^A-Za-z0-9_.-]+", "_", f"{c['split']}-{c['submission']}"))
            os.makedirs(dc, exist_ok=True)
            b3.apply_forward(tree, agent)
            try:
                ref, _ = b1.affected(tree, cov, universe)
                if made:
                    sets, extra, raw, full = select(tree, db, universe)
                else:
                    sets, extra, raw, full = {"testmon": {"error": "testmon recorded no executions"}}, {}, {}, None
                oldA = old["A"]
                entry = b1.score(sets, extra, universe, plain, oldA.get("failing") or [], ref,
                                 oldA.get("edited_test_files") or [])["testmon"]
                A = {k: v for k, v in oldA.items() if k not in ("tools", "visible_rule", "selections")}
                A["tools"] = {"testmon": entry}
                visible.annotate_new(A, raw)
                if old.get("collect_failure") == "session":
                    b3.session_visible(A)
                summ = b3.summary(A, old["universe_s"], old["universe"]).get("testmon")
                sel_ref = b1.save_selections(dc, "A", raw)
            finally:
                b1.to_parent(tree, f)
            out = {"id": c["id"], "instance": inst, "split": c["split"], "submission": c["submission"],
                   "rows_file": fn, "why": WHY, "at": now(), "env_copy": os.path.relpath(os.path.dirname(os.path.dirname(py)), W),
                   "base_commit_tree": f, "testmon_record_s": rec_s, "database": os.path.relpath(db, W),
                   "record_package_check": rec_check, "package_check": PL.TESTMON_LAST.get("package_check"),
                   "A_testmon": entry, "A_visible_rule": A.get("visible_rule"), "b3_testmon": summ,
                   "selections": sel_ref, "error_full": full,
                   "stored": {"A_testmon": old["A"]["tools"].get("testmon"), "b3_testmon": (old.get("b3") or {}).get("testmon")}}
            with open(OUTF, "a") as fh:
                fh.write(json.dumps(out) + "\n")
            b3.log(c["id"], "testmon", entry.get("selected"), "selected; stored", (out["stored"]["A_testmon"] or {}).get("selected"))


def apply():
    """Each case's stored row: testmon's entry and summary replaced by the rerun's; the old row kept in superseded.jsonl.
    Refused while a B3 worker unit is active (its rows files are written then), or if a rerun's package check is not
    'same'."""
    act = subprocess.run(["systemctl", "--user", "list-units", "--state=active", "--no-legend", "b3-w*"],
                         capture_output=True, text=True).stdout.strip()
    if act:
        raise SystemExit("a B3 worker unit is active; apply later:\n" + act)
    new = {}
    for line in open(OUTF):
        if line.strip():
            r = json.loads(line)
            new[r["id"]] = r
    bad = [i for i, r in new.items() if (r.get("package_check") or {}).get("result") != "same"]
    if bad:
        raise SystemExit(f"package check not 'same' for {bad}: not applied")
    by_file = {}
    for i, r in new.items():
        by_file.setdefault(r["rows_file"], {})[i] = r
    sup = os.path.join(b3.OUT, "superseded.jsonl")
    for fn, rs in by_file.items():
        p = os.path.join(b3.OUT, fn)
        lines = open(p).read().splitlines()
        out, done = [], set()
        for line in lines:
            r = json.loads(line) if line.strip() else None
            if r is not None and r["id"] in rs and r["id"] not in done and r.get("status") == "ok" and \
                    line == next(l_ for l_ in reversed(lines) if l_.strip() and json.loads(l_)["id"] == r["id"]):
                n = rs[r["id"]]
                with open(sup, "a") as fh:
                    fh.write(json.dumps({**r, "superseded": {"at": now(), "by": "b3_testmon_rerun.py", "why": WHY}}) + "\n")
                r["A"]["tools"]["testmon"] = n["A_testmon"]
                r.setdefault("b3", {})["testmon"] = n["b3_testmon"]
                r["testmon_rescored"] = {"at": n["at"], "why": WHY, "old_row": "superseded.jsonl (beside this rows file)",
                                         "database": n["database"], "package_check": n["package_check"],
                                         "selections": n["selections"]}
                line = json.dumps(r)
                done.add(r["id"])
            out.append(line)
        with open(p + ".new", "w") as fh:
            fh.write("\n".join(out) + "\n")
        os.replace(p + ".new", p)
        print(fn, "rewritten:", sorted(done))


def check():
    """Read only: the targets are stored ok rows, the instances and patches load, and each instance's universe rebuilt
    from its stored base outcomes and map has the stored size."""
    stored = stored_rows()
    plan = {x["instance"]: (x, cs) for x, cs in b3.cases()}
    envs = b1b.envs_ok()
    for inst, ids in TARGETS.items():
        x, cs = plan[inst]
        cs = [c for c in cs if c["id"] in ids]
        old0 = stored[ids[0]][1]
        b3.configure(x["repo"], x["version"], envs[(x["repo"], x["version"])])
        d_old = os.path.join(PL.WORK, "b3", inst)
        base = {k: tuple(v) for k, v in PL.jload(os.path.join(d_old, "base_outcomes.json")).items()}
        universe, _ = b1.universe_at(PL.jload(os.path.join(d_old, "covmap.json")), base, PL.failing(base), "plain")
        print(inst, "cases", len(cs), "of", len(ids), "stored ok", all(stored[i][1].get("status") == "ok" for i in ids),
              "universe", len(universe), "stored", old0.get("universe"), "patches",
              [len(b3.patch_text(c)) for c in cs], "env", envs[(x["repo"], x["version"])])


if __name__ == "__main__":
    {"run": run, "apply": apply, "check": check}[sys.argv[1]]()
