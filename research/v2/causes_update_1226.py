"""causes_update_1226.py (user, 26 Dec): move ValueRTS v2.6.0's 3 B1 incomplete cases from "not diagnosed" to a new
cause, "test fails while recorded (established)", in results/stats/CAUSES_ALL_TOOLS.md and its JSON
(explore_part8_causes.namerts_final.json). No other case changes. Stored data only; nothing is run or re-scored.

The 3 cases are B1 sphinx S, tool proviso (ValueRTS v2.6.0), each missing only
tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs. The stored checks:
  - results/ORDER_DEPENDENT.md (results/order_dependent.json): the test fails with its file run alone at the parent of
    pairs 1156555fcc63, dcfaa98e8072, fdf5411c1c32 (and 465b758a35f6, f7b98a03c631, not ValueRTS cases).
  - results/RECORDER_ONLY_FAILURES.md, section "test_import_native_module_stubs (B1 sphinx)": the recorder runs the file
    in its own process, the pyximport finder installed by test_ext_autodoc.py is never installed, and the map entry is
    `ok: false` in every B1 sphinx map that holds the test (40 of 50); established (MISS_DIAGNOSIS_SPHINX.md).
  - results/CALLFAIL_ALWAYS_REPLAY.md, "Cases the variant changes": B1 S made complete exactly these 3 pairs when a
    call-phase-failing map entry is always selected.

The JSON is read as stored, the 3 cases changed, and the md re-rendered with stats_causes.write (unchanged; the new
cause is added to its ORDER before "not diagnosed" in this process only). The md's header notes and closing section
are carried over from the current md; the check asserts that the current json re-rendered gives the current md's body.

  causes_update_1226.py keep    current md and json copied to *.pre-20261226.* (refuses to overwrite)
  causes_update_1226.py check   output to /dev/shm/cu1226 only
  causes_update_1226.py write   results/stats/CAUSES_ALL_TOOLS.md and explore_part8_causes.namerts_final.json
"""
import copy
import json
import os
import shutil
import sys
import time

os.environ.setdefault("PART8_PLAIN", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stats_causes as SC  # noqa: E402

OUT = os.path.join(HERE, "results", "stats")
MD, JS = os.path.join(OUT, "CAUSES_ALL_TOOLS.md"), os.path.join(OUT, "explore_part8_causes.namerts_final.json")
KEEP = [(MD, os.path.join(OUT, "CAUSES_ALL_TOOLS.pre-20261226.md")),
        (JS, os.path.join(OUT, "explore_part8_causes.namerts_final.pre-20261226.json"))]
TMP = "/dev/shm/cu1226"
NEW = "test fails while recorded (established)"
TEST = "tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs"
PAIRS = {"1156555fcc63", "dcfaa98e8072", "fdf5411c1c32"}
SOURCES = [
    "ORDER_DEPENDENT.md (order_dependent.json): the test fails with its file run alone at the parent of this pair",
    "RECORDER_ONLY_FAILURES.md, test_import_native_module_stubs (B1 sphinx): the recorder runs the file in its own "
    "process, test_ext_autodoc.py's pyximport finder is never installed, the map entry is ok false (established, "
    "MISS_DIAGNOSIS_SPHINX.md)",
    "CALLFAIL_ALWAYS_REPLAY.md, Cases the variant changes: B1 S made complete by always selecting call-phase failures"]
SPLIT = "## Tool x cause x benchmark (cases)"
TAIL = "## testmon's new incomplete cases"


def render(d, ordered):
    """stats_causes.write's body for json d (from the table section to its end)."""
    os.makedirs(TMP, exist_ok=True)
    js, md = os.path.join(TMP, "in.json"), os.path.join(TMP, "render.md")
    json.dump(d, open(js, "w"), indent=1, default=str)
    SC.JS, SC.MD, SC.ORDER = js, md, ordered
    SC.write()
    t = open(md).read()
    return t[t.index(SPLIT):]


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "keep":
        for _, b in KEEP:
            if os.path.exists(b):
                sys.exit(f"{b} exists: not overwritten")
        for a, b in KEEP:
            shutil.copy2(a, b)
            print(b)
        return
    if mode not in ("check", "write"):
        sys.exit(__doc__)
    if mode == "write":
        for _, b in KEEP:
            if not os.path.exists(b):
                sys.exit(f"{b} missing: run keep (and commit it) first")
    old_md, d = open(MD).read(), json.load(open(JS))
    order0 = list(SC.ORDER)
    order1 = order0[:order0.index(SC.ND)] + [NEW] + order0[order0.index(SC.ND):]
    # the current json re-rendered must give the current md between its header and its closing section
    head, rest = old_md[:old_md.index(SPLIT)], old_md[old_md.index(SPLIT):]
    body0 = render(d, order0)
    assert rest.startswith(body0.rstrip("\n")), "current json does not re-render to the current md body"
    tail = rest[len(body0.rstrip("\n")):]
    assert TAIL in tail and tail.strip().startswith(TAIL), "unexpected closing section"
    # the 3 cases
    hit = [c for c in d["cases"] if c["tool"] == "proviso" and c["bench"] == "B1" and c["cause"] == SC.ND]
    assert len(hit) == 3, len(hit)
    for c in hit:
        assert c["project"] == "sphinx" and c["sc"] == "S" and c["id"][:12] in PAIRS and c["tests"] == [TEST] \
            and c["missed_visible"] == 1 and not c["mixed"], c
    assert {c["id"][:12] for c in hit} == PAIRS
    new = copy.deepcopy(d)
    moved = []
    for c in new["cases"]:
        if c["tool"] == "proviso" and c["bench"] == "B1" and c["cause"] == SC.ND:
            c["cause"], c["name"], c["counts"], c["sources"] = NEW, None, {NEW: 1}, list(SOURCES)
            moved.append(f"B1 sphinx {c['id'][:12]} S")
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    new["update_20261226"] = {"written": stamp, "by": f"causes_update_1226.py {mode}", "moved": moved,
                              "from": SC.ND, "to": NEW, "sources": SOURCES}
    body1 = render(new, order1)
    note = (f"**Updated {stamp} by `research/v2/causes_update_1226.py {mode}` (user, 26 Dec): ValueRTS v2.6.0's 3 B1 "
            f"incomplete cases** (sphinx S {', '.join(sorted(PAIRS))}; each misses only `{TEST}`) moved from \"not "
            f"diagnosed\" to a new cause, \"{NEW}\". The test fails with its file run alone at the parent "
            "(ORDER_DEPENDENT.md), and fails under the recorder because the recorder runs its file in its own process, "
            "where the pyximport finder installed by test_ext_autodoc.py is never installed (RECORDER_ONLY_FAILURES.md, "
            "section on test_import_native_module_stubs; established in MISS_DIAGNOSIS_SPHINX.md); always selecting "
            "call-phase failures makes exactly these 3 complete (CALLFAIL_ALWAYS_REPLAY.md). No other case changed; "
            "the totals and the per-cause table follow. Still exploratory. The version before this one: "
            "`CAUSES_ALL_TOOLS.pre-20261226.md` (json `explore_part8_causes.namerts_final.pre-20261226.json`).")
    hl = head.split("\n")
    at = 3 if hl[2].startswith("**Scoring rule") else 2   # after the rule line and its blank line
    hl[at:at] = [note, ""]
    out_md = "\n".join(hl) + body1.rstrip("\n") + tail
    if mode == "check":
        md, js = os.path.join(TMP, "CAUSES_ALL_TOOLS.md"), os.path.join(TMP, "explore_part8_causes.namerts_final.json")
    else:
        md, js = MD, JS
    json.dump(new, open(js + ".new", "w"), indent=1, default=str)
    os.replace(js + ".new", js)
    open(md + ".new", "w").write(out_md)
    os.replace(md + ".new", md)
    print(md, js, moved)


if __name__ == "__main__":
    main()
