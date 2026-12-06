"""SWE-bench's own install-step edits inside agent patches (user, 2026-12-06: B3 point 1, and the population check of
point 2).

SWE-bench's harness edits some repositories' config files before the agent works and before a submission is evaluated
(the spec's "pre_install" sed commands). A patch made in that environment (`git diff`) carries those edits as hunks of
its own. At evaluation the tree already has them, so `git apply` fails on those hunks, and the harness's last fallback,
`patch --batch --fuzz=5`, takes each such hunk as "Reversed (or previously applied)" and applies it in reverse. For
sphinx, that takes `-rA` out of tox.ini's pytest command: the log then lists no passing test, and every pass-to-pass test
of the run counts as failed.

Sources, read as text and never executed (SWE-bench's published specs, github.com/SWE-bench/SWE-bench):
  - tag v2.0.13, swebench/harness/constants.py; tag v4.0.4, swebench/harness/constants/python.py. sphinx's steps are
    the same in both. astropy's pyproject.toml step: 4.1-5.2 (v2.0.13), and v5.3 too (v4.0.4); pytest 6.3's setup.cfg
    step only in v4.0.4. Other repositories of the sample have none touching these four files.
  - Apply chains: v2.0.13 run_evaluation.py: "git apply --allow-empty -v", then "patch --batch --fuzz=5 -p1 -i";
    v3.0.17 and v4.0.4 GIT_APPLY_CMDS: "git apply --verbose", "git apply --verbose --reject",
    "patch --batch --fuzz=5 -p1 -i" (the next is tried while the last one failed).

The sed steps used are `s/PATTERN/REPLACEMENT/` without flags: per line, the first match. Patterns are BREs whose only
special characters here are `.` (any character) and backslash escapes; replacements have no `&`.

A hunk of one of the four files is
  - "install" when every line it removes and adds is a pair (X, sed(X)) of the version's steps,
  - "own" when none is,
  - "mixed" otherwise (its install pairs are taken out, its own lines kept).
strip() takes the install pairs out of a patch: each "-X" becomes the context line " X", its "+sed(X)" is dropped, and a
hunk left with no change is dropped. B3 applies the rest forward only (b3.py).

Usage:
  python3 swe_install_edits.py classify     # the sample's patches editing the four files -> results/swe/install_edits.json
  python3 swe_install_edits.py report       # results/swe/INSTALL_EDITS.md from install_edits.json
  python3 swe_install_edits.py population   # regressions.jsonl, read-only -> results/swe/INSTALL_EDITS_POPULATION.md
"""
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results", "swe")
HOME = os.path.expanduser("~")
WORK = os.environ.get("PROVISO_WORK", os.path.join(HOME, "proviso-work", "v2"))
FILES = ("setup.py", "tox.ini", "setup.cfg", "pyproject.toml")
SOURCE = ("SWE-bench tag v2.0.13 swebench/harness/constants.py and tag v4.0.4 swebench/harness/constants/python.py "
          "(pre_install)")
CHAINS = {
    "v2.0.13": [["git", "apply", "--allow-empty", "-v"], ["patch", "--batch", "--fuzz=5", "-p1", "-i"]],
    "v3.0.17/v4.0.4": [["git", "apply", "--verbose"], ["git", "apply", "--verbose", "--reject"],
                       ["patch", "--batch", "--fuzz=5", "-p1", "-i"]],
}


# --------------------------------------------------------------------------------------------- the published steps

def _s(file, pat, rep, guard=None, alt=None):
    return {"file": file, "s": (pat, rep), "guard": guard, "alt": alt}


_SPHINX_30_44 = [
    _s("setup.py", "Jinja2>=2.3", "Jinja2<3.0"),
    _s("setup.py", "sphinxcontrib-applehelp", "sphinxcontrib-applehelp<=1.0.7"),
    _s("setup.py", "sphinxcontrib-devhelp", "sphinxcontrib-devhelp<=1.0.5"),
    _s("setup.py", "sphinxcontrib-qthelp", "sphinxcontrib-qthelp<=1.0.6"),
    _s("setup.py", "alabaster>=0.7,<0.8", "alabaster>=0.7,<0.7.12"),
    _s("setup.py", "'packaging',", "'packaging', 'markupsafe<=2.0.1',"),
]
_SPHINX_42_44 = [
    _s("setup.py", "sphinxcontrib-htmlhelp>=2.0.0", "sphinxcontrib-htmlhelp>=2.0.0,<=2.0.4"),
    _s("setup.py", "sphinxcontrib-serializinghtml>=1.1.5", "sphinxcontrib-serializinghtml>=1.1.5,<=1.1.9"),
]
_SPHINX_41 = [
    _s("setup.py", "sphinxcontrib-htmlhelp>=2.0.0", "sphinxcontrib-htmlhelp>=2.0.0,<=2.0.4",
       guard="sphinxcontrib-htmlhelp>=2.0.0", alt=("sphinxcontrib-htmlhelp", "sphinxcontrib-htmlhelp<=2.0.4")),
    _s("setup.py", "sphinxcontrib-serializinghtml>=1.1.5", "sphinxcontrib-serializinghtml>=1.1.5,<=1.1.9",
       guard="sphinxcontrib-serializinghtml>=1.1.5",
       alt=("sphinxcontrib-serializinghtml", "sphinxcontrib-serializinghtml<=1.1.9")),
]
_SPHINX_30_40 = [
    _s("setup.py", "sphinxcontrib-htmlhelp", "sphinxcontrib-htmlhelp<=2.0.4"),
    _s("setup.py", "sphinxcontrib-serializinghtml", "sphinxcontrib-serializinghtml<=1.1.9"),
]


def steps(repo, version):
    """SWE-bench's pre_install edits of the four files for repo/version, in order (union of v2.0.13 and v4.0.4)."""
    repo = repo.replace("/", "__")
    if repo == "sphinx-doc__sphinx":
        out = [_s("tox.ini", "pytest", "pytest -rA")]
        if version in ("3.0", "3.1", "3.2", "3.3", "3.4", "3.5", "4.0", "4.1", "4.2", "4.3", "4.4"):
            out += _SPHINX_30_44
            out += _SPHINX_42_44 if version in ("4.2", "4.3", "4.4") else _SPHINX_41 if version == "4.1" else _SPHINX_30_40
        return out
    if repo == "astropy__astropy" and version in ("4.1", "4.2", "4.3", "5.0", "5.1", "5.2", "v5.3"):
        return [_s("pyproject.toml", r'requires = \["setuptools",', r'requires = \["setuptools==68.0.0",')]
    if repo == "pytest-dev__pytest" and version == "6.3":
        return [_s("setup.cfg", ">=>=", ">=")]
    return []


def _bre(p):
    out, i = [], 0
    while i < len(p):
        if p[i] == "\\" and i + 1 < len(p):
            out.append(re.escape(p[i + 1]))
            i += 2
            continue
        out.append("." if p[i] == "." else re.escape(p[i]))
        i += 1
    return "".join(out)


def _rep(r):
    assert "&" not in r
    return re.sub(r"\\(.)", r"\1", r)


def _sed_line(line, subs):
    for pat, rep in subs:
        line = re.sub(_bre(pat), lambda _m, r=_rep(rep): r, line, count=1)
    return line


def effective(repo, version, texts):
    """{file: [(pattern, replacement)]} with the 4.1 grep guards decided on the files' text before the edits
    (texts: {file: base text}); also returns {file: text after SWE-bench's edits}."""
    texts = dict(texts)
    eff = collections.defaultdict(list)
    for st in steps(repo, version):
        f = st["file"]
        if f not in texts:
            continue
        sub = st["s"]
        if st["guard"] and not re.search(_bre(st["guard"]), texts[f]):
            sub = st["alt"]
        eff[f].append(sub)
        texts[f] = "".join(_sed_line(l_, [sub]) for l_ in texts[f].splitlines(keepends=True))
    return dict(eff), texts


# --------------------------------------------------------------------------------------------- patches

_HUNK = re.compile(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)")


def parse(patch):
    """(preamble, [file]) with file = {"path", "head": [lines], "hunks": [{"os","oc","ns","nc","tail","lines"}],
    "trail": [lines]}; lines keep their newlines."""
    pre, files, cur, left = [], [], None, None
    for line in patch.splitlines(keepends=True):
        if line.startswith("diff --git "):
            m = re.match(r"diff --git a/(\S+) b/(\S+)", line)
            cur = {"path": m.group(2) if m else "", "head": [line], "hunks": [], "trail": []}
            files.append(cur)
            left = None
            continue
        if cur is None:
            pre.append(line)
            continue
        m = _HUNK.match(line)
        if m and (left is None or left == [0, 0]):
            h = {"os": int(m[1]), "oc": int(m[2]) if m[2] is not None else 1, "ns": int(m[3]),
                 "nc": int(m[4]) if m[4] is not None else 1, "tail": m[5], "lines": []}
            cur["hunks"].append(h)
            left = [h["oc"], h["nc"]]
            continue
        if left is not None and (left != [0, 0] or line.startswith("\\")):
            cur["hunks"][-1]["lines"].append(line)
            c = line[:1]
            if c in (" ", "-"):
                left[0] -= 1
            if c in (" ", "+"):
                left[1] -= 1
            if line == "\n":      # an empty context line written without its space
                left[0] -= 1
                left[1] -= 1
            continue
        (cur["trail"] if cur["hunks"] else cur["head"]).append(line)
    return pre, files


def _hunk_text(h, ns):
    oc = sum(1 for l_ in h["lines"] if l_[:1] in (" ", "-") or l_ == "\n")
    nc = sum(1 for l_ in h["lines"] if l_[:1] in (" ", "+") or l_ == "\n")
    return f"@@ -{h['os']},{oc} +{ns},{nc} @@{h['tail']}\n" + "".join(h["lines"]), nc - oc


def render(pre, files):
    out = list(pre)
    for f in files:
        if f["hunks"] is None:
            continue
        out += f["head"]
        delta = 0
        for h in f["hunks"]:
            txt, d = _hunk_text(h, h["os"] + delta if h["os"] else h["ns"])
            out.append(txt)
            delta += d
        out += f["trail"]
    return "".join(out)


def _strip_nl(l_):
    return l_[1:].rstrip("\n")


def classify_hunk(h, subs):
    """(class, pairs, stripped hunk lines or None when no change is left)."""
    minus = [i for i, l_ in enumerate(h["lines"]) if l_.startswith("-")]
    plus = [i for i, l_ in enumerate(h["lines"]) if l_.startswith("+")]
    free = {i: _strip_nl(h["lines"][i]) for i in plus}
    pairs = []
    for i in minus:
        x = _strip_nl(h["lines"][i])
        y = _sed_line(x, subs)
        if y == x:
            continue
        j = next((j for j, v in free.items() if v == y), None)
        if j is not None:
            del free[j]
            pairs.append((i, j))
    if not pairs:
        return "own", [], h["lines"]
    cls = "install" if len(pairs) == len(minus) == len(plus) else "mixed"
    drop = {j for _, j in pairs}
    ctx = {i for i, _ in pairs}
    lines = []
    for k, l_ in enumerate(h["lines"]):
        if k in drop:
            continue
        lines.append(" " + l_[1:] if k in ctx else l_)
    changed = any(l_[:1] in ("+", "-") for l_ in lines)
    return cls, [(_strip_nl(h["lines"][i]), _strip_nl(h["lines"][j])) for i, j in pairs], (lines if changed else None)


def strip(patch, repo, version, base_text):
    """(patch without SWE-bench's install-step edits, [hunk record]) for repo/version; base_text(path) gives the file's
    text at the base (for the 4.1 guards), or None."""
    pre, files = parse(patch)
    texts = {}
    for f in files:
        if f["path"] in FILES and any(s_["file"] == f["path"] for s_ in steps(repo, version)):
            t = base_text(f["path"])
            if t is not None:
                texts[f["path"]] = t
    eff, _ = effective(repo, version, texts)
    recs = []
    for f in files:
        if f["path"] not in FILES:
            continue
        subs = eff.get(f["path"], [])
        keep = []
        for h in f["hunks"]:
            head = f"@@ -{h['os']},{h['oc']} +{h['ns']},{h['nc']} @@"
            cls, pairs, lines = classify_hunk(h, subs) if subs else ("own", [], h["lines"])
            recs.append({"file": f["path"], "hunk": head, "class": cls,
                         "install_pairs": [{"from": a, "to": b} for a, b in pairs],
                         "own_lines": [l_.rstrip("\n") for l_ in (lines or []) if l_[:1] in ("+", "-")]})
            if lines is not None:
                keep.append({**h, "lines": lines})
        if subs:
            f["hunks"] = keep if keep else None
    return render(pre, files), recs


_BIN = re.compile(r"(?m)^(GIT binary patch|Binary files .* differ)$")


def drop_binary(patch):
    """(patch without its binary-file sections, [their paths]), as swe_eval.apply_patch leaves them out (git cannot
    apply them without their contents; they take no part in the tests)."""
    parts = re.split(r"(?m)^(?=diff --git )", patch)
    binary = [p_.split("\n", 1)[0][len("diff --git "):].split(" b/")[-1].strip('"') for p_ in parts
              if p_.startswith("diff --git ") and _BIN.search(p_)]
    return "".join(p_ for p_ in parts if not (p_.startswith("diff --git ") and _BIN.search(p_))), binary


def has_change(patch):
    return bool(re.search(r"(?m)^diff --git ", patch))


# --------------------------------------------------------------------------------------------- simulation

def _run(cmd, cwd, inp=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, input=inp)
    return r.returncode, (r.stdout + r.stderr)


def _git(d, *a):
    return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True).stdout


def _tree_id(d):
    _git(d, "add", "-A", "--", ".", ":!*.rej", ":!*.orig")
    return _git(d, "write-tree").strip()


def _reset(d, base):
    _git(d, "reset", "-q", "--hard")
    _git(d, "checkout", "-q", "-f", base)
    _git(d, "clean", "-q", "-fdx")


def _install_state(d, eff):
    for f, subs in eff.items():
        p = os.path.join(d, f)
        t = open(p).read()
        open(p, "w").write("".join(_sed_line(l_, subs) for l_ in t.splitlines(keepends=True)))


def simulate(d, base, patch, stripped, eff, pfile, spfile):
    """SWE-bench's apply chains on the evaluation tree (base + its install edits); our forward rule on the base."""
    open(pfile, "w").write(patch if patch.endswith("\n") else patch + "\n")
    open(spfile, "w").write(stripped if stripped.endswith("\n") else stripped + "\n")
    out = {}
    _reset(d, base)
    _install_state(d, eff)
    istate = {f: open(os.path.join(d, f)).read() for f in eff}
    rc, _ = _run(["git", "apply", spfile], d)
    expected = _tree_id(d) if not rc else None
    for name, chain in CHAINS.items():
        _reset(d, base)
        _install_state(d, eff)
        steps_, txt = [], ""
        for cmd in chain:
            rc, txt = _run(cmd + [pfile], d)
            steps_.append({"cmd": " ".join(c_ for c_ in cmd if c_ != "-i") if cmd[0] == "git"
                           else "patch --batch --fuzz=5", "rc": rc})
            if not rc:
                break
        rev = re.findall(r"patching file (\S+)\nReversed \(or previously applied\) patch detected!", txt)
        undone = sorted(f for f in eff if open(os.path.join(d, f)).read() != istate[f])
        tox = os.path.join(d, "tox.ini")
        out[name] = {"steps": steps_, "applied": not steps_[-1]["rc"],
                     "reversed_files": sorted(set(rev)), "install_edits_undone": undone,
                     "rA_removed": ("tox.ini" in eff and os.path.exists(tox) and "-rA" not in open(tox).read()),
                     "tree_as_intended": expected is not None and _tree_id(d) == expected,
                     "tail": txt.strip()[-300:] if steps_[-1]["rc"] else ""}
    _reset(d, base)
    fwd, _ = drop_binary(stripped)
    open(spfile, "w").write(fwd if fwd.endswith("\n") else fwd + "\n")
    rc, txt = _run(["git", "apply", "--check", spfile], d)
    if not has_change(fwd):
        out["forward_on_base"] = "nothing left to apply (every hunk is an install-step edit)"
    elif rc:
        rc3, txt3 = _run(["git", "apply", "--3way", spfile], d)
        out["forward_on_base"] = "git apply --3way" if not rc3 else f"does not apply: {(txt + ' | ' + txt3).strip()[-300:]}"
    else:
        out["forward_on_base"] = "git apply"
    _reset(d, base)
    rc, txt = _run(["git", "apply", "--check", pfile], d)
    out["whole_patch_on_base"] = "git apply" if not rc else f"does not apply: {txt.strip()[-200:]}"
    return out


# --------------------------------------------------------------------------------------------- missing results

def _file_of(t):
    if "::" in t:
        return t.split("::")[0]
    m = re.search(r"\(([\w.]+)\)\s*$", t)
    if m:
        return m.group(1).rsplit(".", 1)[0]
    return None


def missing_results(broken, failed, p2p):
    """Whether the broken tests fit a log with no results for their files: every pass-to-pass test of each broken
    test's file failed with it ("per_file"); every pass-to-pass test of the run failed ("all_p2p")."""
    failed, p2p = set(failed), set(p2p)
    all_p2p = bool(p2p) and p2p <= failed
    by_file = collections.defaultdict(set)
    for t in p2p:
        by_file[_file_of(t)].add(t)
    per_file = True
    for t in broken:
        f = _file_of(t)
        if f is None:
            per_file = per_file and all_p2p
            continue
        if not by_file.get(f, {t}) <= failed:
            per_file = False
    return {"per_file": bool(broken) and per_file, "all_p2p": all_p2p}


# --------------------------------------------------------------------------------------------- commands

def _instances():
    out = {}
    for l_ in open(os.path.join(RES, "instances.jsonl")):
        r = json.loads(l_)
        for k in ("PASS_TO_PASS", "FAIL_TO_PASS"):
            if isinstance(r.get(k), str):
                r[k] = json.loads(r[k])
        out[r["instance_id"]] = r
    return out


def _regressions():
    return {(r["split"], r["submission"], r["instance"]): r
            for r in map(json.loads, open(os.path.join(RES, "regressions.jsonl")))}


def _patch_path(c):
    return c["patch"].replace("/home/nam/proviso-work/v2", WORK)


def classify():
    S = json.load(open(os.path.join(RES, "sample.json")))["instances"]
    inst, regs = _instances(), _regressions()
    rows, tmp = [], tempfile.mkdtemp(prefix="install-edits-")
    clones = {}
    try:
        for x in S:
            for c in x["cases"]:
                patch = open(_patch_path(c)).read()
                paths = sorted(set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", patch)))
                cfg = [p_ for p_ in paths if p_ in FILES]
                if not cfg:
                    continue
                repo, I = x["repo"].replace("/", "__"), inst[x["instance"]]
                base = I["base_commit"]
                if repo not in clones:
                    d = os.path.join(tmp, repo)
                    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout",
                                    os.path.join(WORK, "swe", "repos", repo), d], check=True)
                    clones[repo] = d
                d = clones[repo]

                def base_text(p_, d=d, base=base):
                    r = subprocess.run(["git", "-C", d, "show", f"{base}:{p_}"], capture_output=True, text=True)
                    return r.stdout if not r.returncode else None
                stripped, recs = strip(patch, repo, x["version"], base_text)
                texts = {f: base_text(f) for f in {s_["file"] for s_ in steps(repo, x["version"])}}
                eff, _ = effective(repo, x["version"], {k: v for k, v in texts.items() if v is not None})
                sim = simulate(d, base, patch, stripped, eff, os.path.join(tmp, "p.diff"), os.path.join(tmp, "s.diff"))
                reg = regs.get((c["split"], c["submission"], x["instance"]), {})
                mr = missing_results(c.get("broken") or [], reg.get("p2p_failed") or [], I.get("PASS_TO_PASS") or [])
                rA = {k: v["rA_removed"] for k, v in sim.items() if isinstance(v, dict)}
                rows.append({
                    "case": f"{c['split']}/{c['submission']}/{x['instance']}", "repo": repo, "version": x["version"],
                    "config_files": cfg, "hunks": recs, "own_change_left": has_change(drop_binary(stripped)[0]),
                    "install_hunks": sum(r_["class"] == "install" for r_ in recs),
                    "own_hunks": sum(r_["class"] == "own" for r_ in recs),
                    "mixed_hunks": sum(r_["class"] == "mixed" for r_ in recs),
                    "swebench_apply": sim, "sample_broken": len(c.get("broken") or []),
                    "p2p_failed": len(reg.get("p2p_failed") or []), "p2p": len(I.get("PASS_TO_PASS") or []),
                    "f2p_ok": reg.get("f2p_ok"), "missing_results": mr,
                    "artifact_candidate": bool(mr["per_file"] and any(rA.values())),
                    "artifact_rule": ("a reversed install-step hunk takes -rA out of tox.ini under a SWE-bench apply "
                                      "chain, and every pass-to-pass test of each sample-broken test's file failed "
                                      "(missing results); confirmed only when B3's full-suite run finds no broken test"),
                })
                print(rows[-1]["case"], [r_["class"] for r_ in recs], rA, mr, sim["forward_on_base"][:60], flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out = {"source": SOURCE, "chains": {k: [" ".join(c_) for c_ in v] for k, v in CHAINS.items()},
           "sample_cases": sum(len(x["cases"]) for x in S), "cases": rows}
    p = os.path.join(RES, "install_edits.json")
    json.dump(out, open(p + ".new", "w"), indent=1)
    os.replace(p + ".new", p)
    print("wrote", p, len(rows))


def report():
    J = json.load(open(os.path.join(RES, "install_edits.json")))
    rows, n = J["cases"], J["sample_cases"]
    cls = collections.Counter(h["class"] for r in rows for h in r["hunks"])
    L = ["# SWE-bench's install-step edits in the B3 sample's patches", "",
         "Made by `swe_install_edits.py classify` / `report` (user, 2026-12-06, B3 point 1). Source of the edits: "
         + J["source"] + ". The sample's patches that edit setup.py, tox.ini, setup.cfg or pyproject.toml: "
         f"**{len(rows)} of {n}**. Hunks of those files: " + ", ".join(f"{v} {k}" for k, v in sorted(cls.items())) + ".",
         "", "A hunk is *install* when every line it changes is a pair (X, sed(X)) of SWE-bench's pre_install steps for "
         "the repository and version, *own* when none is, *mixed* otherwise.", "",
         "## SWE-bench's apply chains on the evaluation tree (base + SWE-bench's install edits)", "",
         "| chain | patch applied by | -rA taken out of tox.ini | tree as the agent meant (base + own hunks) |",
         "|---|---|---|---|"]
    for ch in J["chains"]:
        by = collections.Counter(r["swebench_apply"][ch]["steps"][-1]["cmd"] if r["swebench_apply"][ch]["applied"]
                                 else "nothing (all failed)" for r in rows)
        L.append(f"| {ch}: {' → '.join(J['chains'][ch])} | " + ", ".join(f"{k} {v}" for k, v in by.most_common())
                 + f" | {sum(r['swebench_apply'][ch]['rA_removed'] for r in rows)} | "
                 f"{sum(r['swebench_apply'][ch]['tree_as_intended'] for r in rows)} |")
    fw = collections.Counter(r["swebench_apply"]["forward_on_base"].split(":")[0] for r in rows)
    art = [r for r in rows if r["artifact_candidate"]]
    L += ["", "Our rule (B3, forward only): install hunks removed, binary files left out (as before), the rest applied "
          "on the base with `git apply`, then `git apply --3way`; no `patch` fallback, nothing applied in reverse: "
          + ", ".join(f"{k} {v}" for k, v in fw.most_common()) + ".", "",
          "Cases whose broken tests do not fit missing results (not candidates):", ""]
    for r in rows:
        if not r["artifact_candidate"]:
            sa = r["swebench_apply"]["v3.0.17/v4.0.4"]
            L.append(f"- {r['case']} ({r['version']}): {r['sample_broken']} broken, {r['p2p_failed']} of {r['p2p']} "
                     f"pass-to-pass failed, fail-to-pass passed: {r['f2p_ok']}; -rA taken out: "
                     f"{'yes' if sa['rA_removed'] else 'no (tox.ini not in the patch)' if 'tox.ini' not in r['config_files'] else 'no'}"
                     + ("; hunks are the agent's own" if not r["install_hunks"] else ""))
    L += ["",
          "## Artifacts by the test", "",
          f"- Sample-broken tests consistent with missing results (every pass-to-pass test of each broken test's file "
          f"failed): {sum(r['missing_results']['per_file'] for r in rows)} of {len(rows)}; every pass-to-pass test of "
          f"the run failed: {sum(r['missing_results']['all_p2p'] for r in rows)}.",
          f"- **SWE-bench log artifact candidates** (a reversed install hunk takes -rA out, and the broken tests fit "
          f"missing results): **{len(art)} of {len(rows)}**, {100 * len(art) / n:.1f}% of the {n} sample cases. A "
          "candidate is confirmed when B3's full-suite run finds no broken test (b3.py's sub-reason).",
          "- Patches with no change of their own once the install hunks are out: "
          + (", ".join(r["case"] for r in rows if not r["own_change_left"]) or "none")
          + " (B3 records these as not reproduced without a run: the tree would be the base).", "",
          "## Per case", "", "| case | version | hunks (file, range: class) | -rA out (v2 / v3+) | broken fit missing "
          "results | candidate |", "|---|---|---|---|---|---|"]
    for r in rows:
        hs = "; ".join(f"{h['file']} {h['hunk']}: {h['class']}" for h in r["hunks"])
        sa = r["swebench_apply"]
        L.append(f"| {r['case']} | {r['version']} | {hs} | {'yes' if sa['v2.0.13']['rA_removed'] else 'no'} / "
                 f"{'yes' if sa['v3.0.17/v4.0.4']['rA_removed'] else 'no'} | "
                 f"{'yes' if r['missing_results']['per_file'] else 'no'} ({r['sample_broken']} broken, "
                 f"{r['p2p_failed']} of {r['p2p']} p2p failed) | {'yes' if r['artifact_candidate'] else 'no'} |")
    L += ["", "## Install-step pairs and own lines", ""]
    seen = collections.Counter()
    for r in rows:
        for h in r["hunks"]:
            key = (h["file"], tuple((p_["from"], p_["to"]) for p_ in h["install_pairs"]), len(h["own_lines"]))
            seen[key] += 1
    for (f, pairs, own), v in seen.most_common():
        L.append(f"- {v} hunk(s) of {f}: " + ("; ".join(f"`{a.strip()}` → `{b.strip()}`" for a, b in pairs) or "no pair")
                 + (f"; {own} own changed line(s)" if own else ""))
    p = os.path.join(RES, "INSTALL_EDITS.md")
    open(p + ".new", "w").write("\n".join(L) + "\n")
    os.replace(p + ".new", p)
    print("\n".join(L[:40]))


def population():
    inst, regs = _instances(), list(_regressions().values())
    gen = [r for r in regs if r.get("p2p_failed_genuine")]
    by = collections.defaultdict(collections.Counter)
    for r in gen:
        I = inst.get(r["instance"], {})
        mr = missing_results(r["p2p_failed_genuine"], r.get("p2p_failed") or [], I.get("PASS_TO_PASS") or [])
        c = by[r["repo"]]
        c["regressing"] += 1
        c["per_file"] += mr["per_file"]
        c["all_p2p"] += mr["all_p2p"]
        c["log_edit_repo"] += any(s_["file"] == "tox.ini" for s_ in steps(r["repo"], I.get("version", "")))
    tot = collections.Counter()
    for c in by.values():
        tot.update(c)
    S = json.load(open(os.path.join(RES, "sample.json")))["instances"]
    sph = [(c, x) for x in S for c in x["cases"] if x["repo"].replace("/", "__") == "sphinx-doc__sphinx"]
    tox = sum("diff --git a/tox.ini b/tox.ini" in open(_patch_path(c)).read() for c, _ in sph)
    out = {"regressing": len(gen), "scanned": 42116, "by_repo": {k: dict(v) for k, v in by.items()}, "total": dict(tot),
           "sample_sphinx_cases": len(sph), "sample_sphinx_tox_edits": tox,
           "patch_bytes_mean": sum(os.path.getsize(_patch_path(c)) for x in S for c in x["cases"]) /
           sum(len(x["cases"]) for x in S)}
    regs_k = _regressions()
    smr = collections.Counter()
    for c, x in sph:
        r = regs_k.get((c["split"], c["submission"], x["instance"]), {})
        mr = missing_results(c.get("broken") or [], r.get("p2p_failed") or [], inst[x["instance"]].get("PASS_TO_PASS") or [])
        t = "diff --git a/tox.ini b/tox.ini" in open(_patch_path(c)).read()
        smr[(t, mr["per_file"])] += 1
    out["sample_sphinx_tox_x_fit"] = {f"tox={k[0]},fit={k[1]}": v for k, v in smr.items()}
    print(json.dumps(out, indent=1))
    sp, N, R = by["sphinx-doc__sphinx"], 42116, len(gen)
    m_ = re.search(r"(?m)^\| sphinx-doc__sphinx \| (\d+) \|", open(os.path.join(RES, "summary.md")).read())
    scanned_sphinx = int(m_.group(1)) if m_ else 0
    fit_s = smr[(True, True)] + smr[(False, True)]
    share = smr[(True, True)] / fit_s if fit_s else 0
    pct = lambda k: f"{100 * k / N:.1f}%"
    S_all = sum(len(x["cases"]) for x in S)
    L = ["# How much of the population figure SWE-bench's install-step artifact could explain", "",
         "Made by `swe_install_edits.py population` (user, 2026-12-06, point 2; read-only: regressions.jsonl, "
         "instances.jsonl and the sample's local patches; nothing downloaded).", "",
         f"Paper figure (swe_regressions.py): **{R:,} regressing patches of {N:,} scanned, {pct(R)}**.", "",
         "The artifact needs (a) a patch carrying SWE-bench's install-step hunk of sphinx's tox.ini (the only one of "
         "the published install steps that changes the test log: it adds `-rA`; the setup.py, setup.cfg and "
         "pyproject.toml steps change install pins only), which SWE-bench's `patch` fallback reverses, and (b) broken "
         "tests that fit a log with no results: every pass-to-pass test of each broken test's file failed.", "",
         "## Counts", "",
         "| repository | regressing | broken tests fit missing results (per file) | every pass-to-pass test failed |",
         "|---|---|---|---|"]
    for k, c in sorted(by.items(), key=lambda kv: -kv[1]["regressing"]):
        L.append(f"| {k} | {c['regressing']:,} | {c['per_file']:,} | {c['all_p2p']:,} |")
    L += [f"| **all** | {R:,} | {tot['per_file']:,} | {tot['all_p2p']:,} |", "",
          "Patches editing setup.py, tox.ini, setup.cfg or pyproject.toml: **not countable here for the population** — "
          f"only the sample's {S_all} patches are on this machine (60 of them edit one of the four files; 58 of the "
          f"{len(sph)} sphinx cases edit tox.ini). Counting it needs the {R:,} patch files (see below).", "",
          "## The figure with the possible artifacts removed (lower bounds)", "",
          f"- Remove every sphinx regression whose broken tests fit missing results ({sp['per_file']:,}): "
          f"{R - sp['per_file']:,} of {N:,} = **{pct(R - sp['per_file'])}** (from {pct(R)}). Every artifact is among "
          "these, so this is a lower bound on the figure without the artifact.",
          f"- Sample-based estimate, not a bound: in the sample's {len(sph)} sphinx cases, {smr[(True, True)]} of the "
          f"{fit_s} whose broken tests fit missing results edit tox.ini ({100 * share:.0f}%); applied to the "
          f"{sp['per_file']:,}: about {round(share * sp['per_file']):,} artifacts, "
          f"{R - round(share * sp['per_file']):,} of {N:,} = {pct(R - round(share * sp['per_file']))}. The sample is "
          "not a proportional draw of the population (sample.json's rule), so this is indicative only.",
          f"- For reference, removing every regression in any repository whose broken tests fit missing results "
          f"({tot['per_file']:,}, other causes included, e.g. collection errors or crashes): "
          f"{R - tot['per_file']:,} of {N:,} = {pct(R - tot['per_file'])}.", "",
          "## Making the count exact", "",
          f"Needs each regressing patch's text: the {R:,} patch.diff files of SWE-bench's experiments logs (the public "
          f"bucket swe_regressions.py read them from; about {out['patch_bytes_mean'] / 1024:.0f} KB each on the "
          f"sample's mean, ~{out['patch_bytes_mean'] * R / 2**20:.0f} MB; sphinx's {sp['regressing']:,} alone "
          f"~{out['patch_bytes_mean'] * sp['regressing'] / 2**20:.0f} MB). Not downloaded: waiting for the user's "
          "permission."]
    if os.path.exists(SPHINX_EXACT):
        X = json.load(open(SPHINX_EXACT))["rows"]
        man = json.load(open(SPHINX_MANIFEST))
        ok = [x for x in X if x["status"] == "ok"]
        tox = [x for x in ok if x["tox_install_hunk"]]
        lost = [x for x in tox if any(x["rA_removed"].values())]
        art = [x for x in lost if x["fit"]]
        per_chain = {c_: sum(x["rA_removed"].get(c_, False) for x in tox) for c_ in CHAINS}
        only_install = sum(1 for x in tox if not x.get("own_change_left"))
        fit_no_tox = sum(1 for x in ok if x["fit"] and not x["tox_install_hunk"])
        exact = [
            "## Exact count for sphinx (all 1,649 regressing patches)", "",
            f"Patches: {len(man['rows']):,} ({', '.join(f'{k} {v}' for k, v in man['status'].items())}; "
            f"{man['bytes'] / 2**20:.0f} MB; sha256 per file in results/swe/sphinx_patches.json). Source: "
            f"{man['source']}. Parsed and applied to throwaway clones only. Per patch: results/swe/install_edits_sphinx.json.",
            "", "| step | sphinx patches |", "|---|---|",
            f"| regressing (genuine broken tests) | {len(X):,} |",
            f"| patch read and checked (sha256) | {len(ok):,} |",
            f"| carries SWE-bench's tox.ini install-step hunk | {len(tox):,} |",
            f"| loses -rA in SWE-bench's apply chain | {len(lost):,} (v2.0.13: {per_chain['v2.0.13']:,}; "
            f"v3.0.17/v4.0.4: {per_chain['v3.0.17/v4.0.4']:,}) |",
            f"| and its broken tests fit missing results (**artifacts**) | **{len(art):,}** |", "",
            f"Of the artifacts, {sum(1 for x in art if not x.get('own_change_left')):,} have no change of their own "
            f"once the install hunks are out ({only_install:,} of the {len(tox):,} tox.ini carriers). Sphinx "
            f"regressions that fit missing results without carrying the tox.ini hunk: {fit_no_tox:,} (kept: not this "
            "artifact).", "",
            "## Corrected population figure", "",
            f"- Regressing patches: {R:,} − {len(art):,} artifacts = **{R - len(art):,} of {N:,} scanned = "
            f"{pct(R - len(art))}** (paper: {pct(R)}).",
            f"- sphinx alone: {sp['regressing']:,} − {len(art):,} = {sp['regressing'] - len(art):,} of "
            f"{scanned_sphinx:,} scanned sphinx patches ({100 * (sp['regressing'] - len(art)) / scanned_sphinx:.1f}%, "
            f"from {100 * sp['regressing'] / scanned_sphinx:.1f}%).",
            "- No other repository is affected by this artifact: no other published install step changes the test "
            "log (see above). The denominator is unchanged: an artifact patch was still scanned.", ""]
        k = L.index("## Counts")
        L = L[:k] + exact + L[k:]
        L = L[:L.index("## Making the count exact")]
        L = [l_.replace("## The figure with the possible artifacts removed (lower bounds)",
                        "## Before the exact count (kept for reference)") for l_ in L]
        L = [(f"Patches carrying SWE-bench's install-step edits are counted for sphinx only (above: {len(tox):,} "
              "carry the tox.ini hunk). Other repositories' patches were not downloaded (user, 2026-12-06): their "
              "published install steps (astropy's pyproject.toml, pytest 6.3's setup.cfg) change install pins, not "
              "the test log, and astropy is not among the scanned repositories.")
             if l_.startswith("Patches editing setup.py, tox.ini") else l_ for l_ in L]
    p = os.path.join(RES, "INSTALL_EDITS_POPULATION.md")
    open(p + ".new", "w").write("\n".join(L) + "\n")
    os.replace(p + ".new", p)
    print("\n".join(L))
    return out


# --------------------------------------------------------------------------------------------- sphinx's population

BUCKET_URL = "https://swe-bench-submissions.s3.amazonaws.com/"      # swe_regressions.py's BUCKET, anonymous HTTPS
EXP_RAW = "https://raw.githubusercontent.com/swe-bench/experiments/main/evaluation/{split}/{name}/metadata.yaml"
SPHINX_MANIFEST = os.path.join(RES, "sphinx_patches.json")
SPHINX_EXACT = os.path.join(RES, "install_edits_sphinx.json")


def _get(url, tries=3):
    import time
    import urllib.error
    import urllib.parse
    import urllib.request
    url = urllib.parse.quote(url, safe=":/")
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


def _location(split, name):
    """swe_regressions.log_location from the submission's metadata.yaml, fetched from the experiments repository."""
    import yaml
    st, body = _get(EXP_RAW.format(split=split, name=name))
    meta = (yaml.safe_load(body) or {}) if st == 200 else {}
    assets = meta.get("assets") or {}
    logs = assets.get("logs") or ""
    if logs.startswith("s3://"):
        return "s3", logs[len("s3://swe-bench-submissions/"):].rstrip("/"), st
    if assets.get("repo"):
        return "git", assets["repo"], st
    return "s3", f"{split}/{name}/logs", st


def fetch_sphinx():
    """sphinx's regressing patches (regressions.jsonl rows with genuine broken tests) into $PROVISO_WORK/swe/patches,
    as swe_regressions.py placed them; a file already there is kept. sha256 per file in results/swe/sphinx_patches.json.
    Text only: the files are read and parsed, never run."""
    import concurrent.futures as cf
    import hashlib
    rows = [r for r in _regressions().values() if r["repo"] == "sphinx-doc__sphinx" and r.get("p2p_failed_genuine")]
    subs = sorted({(r["split"], r["submission"]) for r in rows})
    with cf.ThreadPoolExecutor(8) as ex:
        loc = dict(zip(subs, ex.map(lambda s_: _location(*s_), subs)))

    def one(r):
        dest = os.path.join(WORK, "swe", "patches", r["split"], r["submission"], r["instance"] + ".diff")
        kind, where, mst = loc[(r["split"], r["submission"])]
        if kind == "s3":
            url = BUCKET_URL + f"{where}/{r['instance']}/patch.diff"
        else:
            m = re.match(r"https?://github\.com/([^/]+)/([^/.]+)", where)
            url = f"https://raw.githubusercontent.com/{m[1]}/{m[2]}/HEAD/logs/{r['instance']}/patch.diff" if m else where
        rec = {"split": r["split"], "submission": r["submission"], "instance": r["instance"], "url": url,
               "metadata_http": mst}
        if os.path.exists(dest):
            rec["status"] = "already here (swe_regressions.py's run)"
        else:
            st, body = _get(url)
            if st != 200 or not body:
                return {**rec, "status": f"not fetched: {st}"}
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest + ".part", "wb").write(body)
            os.replace(dest + ".part", dest)
            rec["status"] = "fetched"
        data = open(dest, "rb").read()
        return {**rec, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    with cf.ThreadPoolExecutor(8) as ex:
        out = list(ex.map(one, rows))
    st = collections.Counter(o["status"].split(":")[0] for o in out)
    man = {"source": "s3://swe-bench-submissions (anonymous HTTPS) at each submission's logs prefix from "
                     "github.com/swe-bench/experiments evaluation/<split>/<submission>/metadata.yaml, as "
                     "swe_regressions.py; submissions hosting their logs in a GitHub repository: that repository's "
                     "logs/<instance>/patch.diff", "status": dict(st),
           "bytes": sum(o.get("bytes", 0) for o in out), "rows": out}
    json.dump(man, open(SPHINX_MANIFEST + ".new", "w"), indent=1)
    os.replace(SPHINX_MANIFEST + ".new", SPHINX_MANIFEST)
    print(dict(st), man["bytes"], "bytes")
    for o in out:
        if o["status"].startswith("not fetched"):
            print("  ", o["split"], o["submission"], o["instance"], o["status"], o["url"])


def exact_sphinx():
    """Per sphinx regressing patch: SWE-bench's tox.ini install hunk carried? -rA lost under SWE-bench's apply chains?
    broken tests fit missing results? -> results/swe/install_edits_sphinx.json."""
    import hashlib
    man = json.load(open(SPHINX_MANIFEST))
    inst, regs = _instances(), _regressions()
    tmp = tempfile.mkdtemp(prefix="install-edits-sphinx-")
    d = os.path.join(tmp, "s")
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout",
                    os.path.join(WORK, "swe", "repos", "sphinx-doc__sphinx"), d], check=True)
    out = []
    try:
        for k, m in enumerate(man["rows"]):
            r = regs[(m["split"], m["submission"], m["instance"])]
            I = inst[m["instance"]]
            rec = {"case": f"{m['split']}/{m['submission']}/{m['instance']}", "version": I["version"]}
            mr = missing_results(r["p2p_failed_genuine"], r.get("p2p_failed") or [], I.get("PASS_TO_PASS") or [])
            rec["fit"] = mr["per_file"]
            if not m.get("sha256"):
                out.append({**rec, "status": "no patch"})
                continue
            p = os.path.join(WORK, "swe", "patches", m["split"], m["submission"], m["instance"] + ".diff")
            data = open(p, "rb").read()
            if hashlib.sha256(data).hexdigest() != m["sha256"]:
                out.append({**rec, "status": "sha256 differs from sphinx_patches.json"})
                continue
            patch = data.decode("utf-8", errors="surrogateescape")
            base = I["base_commit"]

            def base_text(p_, base=base):
                q = subprocess.run(["git", "-C", d, "show", f"{base}:{p_}"], capture_output=True, text=True)
                return q.stdout if not q.returncode else None
            try:
                stripped, recs = strip(patch, "sphinx-doc__sphinx", I["version"], base_text)
                rec["tox_install_hunk"] = any(h["file"] == "tox.ini" and h["class"] != "own" for h in recs)
                rec["install_hunks"] = sum(h["class"] != "own" for h in recs)
                rec["mixed_hunks"] = sum(h["class"] == "mixed" for h in recs)
                rec["status"] = "ok"
                if rec["tox_install_hunk"]:
                    texts = {f: base_text(f) for f in ("tox.ini", "setup.py")}
                    eff, _ = effective("sphinx-doc__sphinx", I["version"],
                                       {a: b for a, b in texts.items() if b is not None})
                    sim = simulate(d, base, patch, stripped, eff, os.path.join(tmp, "p.diff"),
                                   os.path.join(tmp, "s.diff"))
                    rec["rA_removed"] = {c_: v["rA_removed"] for c_, v in sim.items() if isinstance(v, dict)}
                    rec["own_change_left"] = has_change(drop_binary(stripped)[0])
            except Exception as e:  # noqa: BLE001  recorded, counted in the report
                out.append({**rec, "status": f"error: {repr(e)[:200]}"})
                continue
            rec["artifact"] = bool(rec["tox_install_hunk"] and any((rec.get("rA_removed") or {}).values()) and rec["fit"])
            out.append(rec)
            if k % 100 == 0:
                print(k, len(man["rows"]), flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    json.dump({"rows": out}, open(SPHINX_EXACT + ".new", "w"), indent=1)
    os.replace(SPHINX_EXACT + ".new", SPHINX_EXACT)
    c = collections.Counter((o["status"], o.get("tox_install_hunk"), any((o.get("rA_removed") or {}).values()), o["fit"])
                            for o in out)
    print(c)


if __name__ == "__main__":
    {"classify": classify, "report": report, "population": population, "fetch-sphinx": fetch_sphinx,
     "exact-sphinx": exact_sphinx}[sys.argv[1]]()
