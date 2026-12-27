"""tri_equiv.py (user, 2026-12-08): equivalence test for b1.tool_run_interrupted, the version that reads each tool run
log whole (OLD, b1.py before the change) against the version that reads it line by line (NEW).

  python tri_equiv.py OLD_B1 NEW_B1 LOGLIST OUT.json

- Both functions are taken verbatim from the two b1.py files (ast source segments: the function, and in NEW its
  helpers `_scan_tool_log` and the `_TRI_*` patterns), and run with PL.WORK pointing at a folder that holds only the
  log under test (a symlink in nr-logs/NameBDP_trees/), since=0, and PL.oom_kills returning [] (both call it the same
  way; the kernel log is not part of the test).
- Each stored log (LOGLIST, one path per line) is tested with every tree path it names (up to 3), and every 50th log
  also with a tree it does not name. Both results must be equal.
- A log over BIG bytes (1.69 GB NameRTS logs from B3's sympy set-ups) is not read whole: its OLD result is taken from
  a machine-independent reading, the same patterns searched with grep (LC_ALL=C grep -a -P, line by line), and the
  OLD decision applied to what grep found; NEW runs as it is. The grep reading is valid only if the file has no "\\r"
  (OLD's universal newlines would split there) and no summary candidate with an open "(" (the one pattern that can
  cross a line break); both are checked and reported.
- Synthetic logs cover the cases the stored logs may not: a summary whose "(...)" spans lines (matching and not), two
  open candidates, "\\r" line breaks, colour codes, ERROR on the first line (OLD needs a "\\n" before it), a crash on
  the xargs line before and after the xargs text, a collection stop, no summary, no tree.
Writes OUT.json: counts, every difference (must be none), the grep facts for the big logs, and per-case results."""
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import types
import glob as _glob
import nrlog   # (2026-12-12, user) stored logs may be gzip-compressed

BIG = 300 * 1000 * 1000
XARGS = "bash -c 'xargs -a tests_to_run.txt pytest"
TREE_RE = re.compile(r"(/home/[^\s'\"]*?/trees/[A-Za-z0-9._-]+)")


def load(path, names, prefixes=()):
    src = open(path).read()
    tree = ast.parse(src)
    parts = []
    for node in tree.body:
        nm = getattr(node, "name", None)
        tg = [t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)]
        if nm in names or any(t.startswith(p) for t in tg for p in prefixes):
            parts.append(ast.get_source_segment(src, node))
    return "\n\n".join(parts)


def make(path, names, prefixes, work):
    pl = types.SimpleNamespace(WORK=work, oom_kills=lambda since: [])
    ns = {"glob": _glob, "os": os, "re": re, "PL": pl}
    exec(load(path, names, prefixes), ns)
    return ns["tool_run_interrupted"], pl


def trees_in(f):
    found = []
    with open(f, errors="replace") as fh:
        head = fh.read(1 << 20)
    for m in TREE_RE.finditer(head):
        if m.group(1) not in found:
            found.append(m.group(1))
    if not found:
        with open(f, errors="replace") as fh:
            for line in fh:
                m = TREE_RE.search(line)
                if m:
                    found.append(m.group(1))
                    break
    return found[:3]


def grep(args, stdin=None):
    return subprocess.run(["grep", "-a"] + args, input=stdin, capture_output=True, env={**os.environ, "LC_ALL": "C"},
                          text=True, errors="replace").stdout


def old_by_grep(f, tree):
    """OLD's decision for log f from grep alone (since=0, no kernel kills), plus the facts grep found."""
    fx = {"cr": int(grep(["-c", "\r", f]).strip() or 0)}
    fx["tree"] = bool(grep(["-c", "-m1", "-F", "--", tree, f]).strip() not in ("", "0"))
    fx["interrupted"] = grep(["-c", "-m1", "-P", r"Interrupted: \d+ errors? during collection", f]).strip() not in ("", "0")
    err = None
    for ln in grep(["-n", "-m2", "-P", r"^ERROR \S+ - ", f]).splitlines():
        no, _, text = ln.partition(":")
        if int(no) > 1:
            m = re.match(r"ERROR (\S+) - (.{0,80})", text)
            err = (m.group(1), m.group(2))
            break
    fx["err"] = err
    xl = grep(["-n", "-m1", "-F", "--", XARGS, f])
    fx["xargs"] = bool(xl)
    fx["summary"], fx["crash"], fx["open_candidates"] = False, None, 0
    if xl:
        x = int(xl.split(":", 1)[0])
        first = xl.split(":", 1)[1].rstrip("\n")
        first = first[first.index(XARGS):]
        ansi = r"s/\x1b\[[0-9;]*m//g"
        after = f"tail -n +{x + 1} \"$F\" | sed '{ansi}'"
        sh = lambda cmd, **e: subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, errors="replace",
                                             env={**os.environ, "LC_ALL": "C", "F": f, **e}).stdout
        fx["summary"] = sh(after + r" | grep -a -c -m1 -P '^=+ [^=]*? in [\d.]+s(?: \([^)]*\))? =+'").strip() not in ("", "0")
        fx["open_candidates"] = int(sh(after + r" | grep -a -c -P '^=+ [^=]* in [\d.]+s \([^)]*$'").strip() or 0)
        crash_re = r"node down.{0,80}|worker '?\w+'? crashed.{0,40}|replacing crashed worker \w+|terminated by signal \d+"
        c = grep(["-o", "-m1", "-P", crash_re], stdin=re.sub(r"\x1b\[[0-9;]*m", "", first) + "\n")
        if not c:
            c = sh(after + ' | grep -a -o -m1 -P "$P"', P=crash_re)
        fx["crash"] = c.splitlines()[0] if c else None
    # OLD's decision on these facts
    if not fx["tree"]:
        d = None
    elif fx["interrupted"]:
        d = ("tool did not run: its pytest run was interrupted at collection" + (f" ({err[0]}: {err[1]})" if err else ""))
    elif fx["xargs"] and (not fx["summary"] or fx["crash"]):
        what = (f"pytest-xdist: {fx['crash'].strip()}" if fx["crash"] else "its pytest run ended without a pytest summary")
        d = f"did not run: {what} (no kill for memory in the kernel log)"
    else:
        d = None
    return d, fx


SYNTH = {
    "summary_spans_lines_match": "x {T}\n{X} -n 4'\n..\n=== 5 passed in 1.20s (0:00:01\nwall) ===\n",
    "summary_spans_lines_nomatch": "x {T}\n{X} -n 4'\n..\n=== 5 passed in 1.20s (0:00:01\nwall) and more\n",
    "two_open_candidates": "x {T}\n{X}'\n=== a in 1s (p\n=== b in 2s (q\nz) ===\n",
    "closed_then_open_same_line": "x {T}\n{X}'\n=== a in 1s (p) x in 2s (q\nz) ===\n",
    "summary_single_line": "x {T}\n{X}'\n..\n==== 3 passed in 0.5s ====\n",
    "summary_with_paren_single_line": "x {T}\n{X}'\n==== 3 passed in 0.5s (0:00:00) ====\n",
    "no_summary": "x {T}\n{X}'\n....\n",
    "cr_line_breaks": "x {T}\r{X}'\r....\r=== 2 passed in 1.0s ===\r",
    "cr_inside_open_paren": "x {T}\n{X}'\n=== 2 passed in 1.0s (a\rb) ===\n",
    "ansi_summary": "x {T}\n{X}'\n\x1b[32m=== 2 passed in 1.0s ===\x1b[0m\n",
    "error_first_line_only": "ERROR t.py - boom {T}\nInterrupted: 1 error during collection\n",
    "error_second_line": "x {T}\nERROR tests/t.py - ImportError: no module\nInterrupted: 1 error during collection\n",
    "crash_on_xargs_line_after": "x {T}\n{X}' node down: Not properly terminated\n=== 1 passed in 1s ===\n",
    "crash_on_xargs_line_before": "x {T}\nnode down: early {X}'\n=== 1 passed in 1s ===\n",
    "crash_later": "x {T}\n{X}'\n[gw2] node down: worker crashed\n=== 1 passed in 1s ===\n",
    "worker_crashed": "x {T}\n{X}'\nworker 'gw3' crashed while running t.py::x\n=== 1 passed in 1s ===\n",
    "summary_before_xargs_only": "x {T}\n=== 1 passed in 1s ===\n{X}'\n...\n",
    "no_tree": "x /elsewhere\n{X}'\n....\n",
    "no_trailing_newline": "x {T}\n{X}'\n=== 2 passed in 1.0s ===",
    "equals_inside_open_paren": "x {T}\n{X}'\n=== 2 passed in 1.0s (a\n=== b) ===\n",
}


def main():
    old_b1, new_b1, loglist, out = sys.argv[1:5]
    work = tempfile.mkdtemp(prefix="tri_equiv_")
    d = os.path.join(work, "nr-logs", "NameBDP_trees")
    os.makedirs(d)
    old_f, _ = make(old_b1, {"tool_run_interrupted"}, (), work)
    new_f, _ = make(new_b1, {"tool_run_interrupted", "_scan_tool_log"}, ("_TRI_",), work)
    link = os.path.join(d, "x.log")
    res = {"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "old": old_b1, "new": new_b1,
           "logs": 0, "logs_by_grep": 0, "comparisons": 0, "differences": [], "by_decision": {}, "big": [],
           "synthetic": {}, "logs_without_tree": 0}

    def cmp(label, tree, old_res):
        new_res = new_f(tree, 0)
        res["comparisons"] += 1
        key = "None" if new_res is None else new_res.split(":")[0][:60]
        res["by_decision"][key] = res["by_decision"].get(key, 0) + 1
        if old_res != new_res:
            res["differences"].append({"log": label, "tree": tree, "old": old_res, "new": new_res})

    # synthetic cases
    T = "/home/u/w/proj/trees/b1-nr-w0"
    for name, body in SYNTH.items():
        if os.path.lexists(link):
            os.remove(link)
        with open(link, "w", newline="") as fh:
            fh.write(body.replace("{T}", T).replace("{X}", XARGS))
        o, n = old_f(T, 0), new_f(T, 0)
        res["synthetic"][name] = {"old": o, "new": n, "same": o == n}
        res["comparisons"] += 1
        if o != n:
            res["differences"].append({"log": "synthetic:" + name, "tree": T, "old": o, "new": n})
    os.remove(link)
    # stored logs
    paths = [l.strip() for l in open(loglist) if l.strip()]
    for k, f in enumerate(paths):
        try:
            size = nrlog.getsize(f)
        except OSError:
            continue
        label, f = f, nrlog.materialize(f, work)   # a compressed log: a plain copy, one at a time
        os.symlink(f, link)
        try:
            trees = trees_in(f)
            if not trees:
                res["logs_without_tree"] += 1
            tests = list(trees) + (["/nonexistent/trees/none"] if k % 50 == 0 or not trees else [])
            res["logs"] += 1
            if size > BIG:
                res["logs_by_grep"] += 1
                for t in tests:
                    o, fx = old_by_grep(f, t)
                    res["big"].append({"log": label, "bytes": size, "tree": t, "old_by_grep": o, "facts": fx})
                    cmp(label, t, o)
            else:
                for t in tests:
                    cmp(label, t, old_f(t, 0))
        finally:
            os.remove(link)
        if k % 500 == 0:
            print(time.strftime("%H:%M:%S"), k, len(paths), "differences", len(res["differences"]), flush=True)
    res["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    res["n_differences"] = len(res["differences"])
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("big", "synthetic", "differences")}, indent=1))
    print("big:", json.dumps(res["big"], indent=1)[:3000])
    print("synthetic differences:", [k for k, v in res["synthetic"].items() if not v["same"]])


if __name__ == "__main__":
    main()
