"""c4_recheck.py (user, 2026-12-06): criterion C4's classification checked again for every candidate that reached C4's
runs, accepted or rejected. Read-only: nothing is run, no result or selection is changed, nothing is replaced.

  python research/v2/c4_recheck.py     # results/heldout/C4_RECHECK.md and c4_recheck.json

For each candidate with both C4 runs (<PROVISO_WORK>/heldout/<p>/newest_online.xml and newest_offline.xml, the
selection probe's suite at the newest qualifying commit, online and in its network namespace): every test that passes
online and does not pass offline (fails, errors, skips or is missing), with its offline error text, how the probe
classified it, and how it classifies when the whole error text is read.

How the probe classified (heldout_select.py check_run, _junit): a test counted for C4 when it passed online, failed or
errored offline, and NET_RE matched its stored error text, which is the junit message plus the failure text, cut to its
last 2,000 characters. Skipped tests were never considered (C4 as written: "passes online and fails offline with a
network error").
Re-check: the same rule and the same NET_RE on the whole message and text (no cut). Tests it still does not count are
listed with the line that names their error, and grouped by what that line shows."""
from __future__ import annotations

import glob
import json
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heldout_select as HS  # noqa: E402

RES = os.path.join(HERE, "results", "heldout")


def runs(xml):
    out = {}
    for tc in ET.parse(xml).getroot().iter("testcase"):
        k = f"{tc.get('classname')}::{tc.get('name')}"
        kinds = {c.tag: c for c in tc}
        if "failure" in kinds or "error" in kinds:
            el = kinds["failure"] if "failure" in kinds else kinds["error"]
            out[k] = ("failed" if "failure" in kinds else "error", el.get("message") or "", el.text or "")
        elif "skipped" in kinds:
            out[k] = ("skipped", kinds["skipped"].get("message") or "", "")
        else:
            out.setdefault(k, ("passed", "", ""))
    return out


def eline(msg, txt):
    """The line that names the error: the first `E ` line matching NET_RE, else the message's first line."""
    for line in txt.splitlines():
        if line.startswith("E ") and HS.NET_RE.search(line):
            return line[1:].strip()
    return (msg.strip().splitlines() or [""])[0]


def group(st, msg, txt):
    m = msg + "\n" + txt
    if st == "skipped":
        return f"skipped offline: {msg.strip()[:90]}"
    if HS.NET_RE.search(m):
        return "network error"
    if "link-local IPv6" in m:
        return "no link-local IPv6 interface in the namespace (loopback only)"
    if "unraisable" in m.lower() or "ResourceWarning" in m:
        return "an unclosed-socket warning raised as an error (pytest's unraisable-exception check)"
    return "other: " + (msg.strip().splitlines() or [""])[0][:90]


def main():
    data, lines = {}, []
    for f in sorted(glob.glob(os.path.join(HS.HW, "*", "newest_offline.xml"))):
        p = f.split(os.sep)[-2]
        on_f = os.path.join(HS.HW, p, "newest_online.xml")
        if not os.path.exists(on_f):
            continue
        res = json.load(open(os.path.join(HS.HW, p, "result.json")))
        on, off = runs(on_f), runs(f)
        tail = HS._junit(f)["fail_ids"]   # the probe's own stored text (last 2,000 characters)
        tests = []
        for t in sorted(k for k, v in on.items() if v[0] == "passed"):
            st, msg, txt = off.get(t, ("missing", "", ""))
            if st == "passed":
                continue
            probe = st in ("failed", "error") and bool(HS.NET_RE.search(tail.get(t, "")))
            full = st in ("failed", "error") and bool(HS.NET_RE.search(msg + "\n" + txt))
            tests.append({"test": t, "offline": st, "error": eline(msg, txt)[:300],
                          "probe": "counted (network error)" if probe else
                          ("not counted: C4 counts failures only" if st in ("skipped", "missing") else
                           "not counted: NET_RE does not match the stored last 2,000 characters"),
                          "recheck_counted": full, "group": group(st, msg, txt)})
        n_probe = sum(x["probe"].startswith("counted") for x in tests)
        n_full = sum(x["recheck_counted"] for x in tests)
        before = "passes" if not n_probe else "fails"
        after = "passes" if not n_full else "fails"
        data[p] = {"result": "accepted" if res.get("pass") else f"rejected at {res.get('failed')}",
                   "c4_probe": before, "c4_recheck": after, "counted_probe": n_probe, "counted_recheck": n_full,
                   "tests": tests}
    acc = [p for p, v in data.items() if v["result"] == "accepted"]
    lines += ["# Criterion C4 checked again (2026-12-06)", "",
              "Written by `research/v2/c4_recheck.py` (user, 2026-12-06), read-only: nothing was run again and nothing "
              "is replaced (the held-out list stays as locked on 2026-12-02).", "",
              "**How the probe classified.** A test counted for C4 when it passed online, failed or errored offline, and "
              "`NET_RE` (`heldout_select.py`) matched its stored error text. That text was the junit message and failure "
              "text cut to its **last 2,000 characters**. Skipped tests were never considered: C4 as written counts a "
              "test that \"passes online and fails offline with a network error\".", "",
              "**Re-check.** The same rule and the same `NET_RE` on the whole error text.", "",
              "## Result", "",
              "| Candidate | Selection result | Tests passing online, not passing offline | Counted by the probe | "
              "Counted on the whole text | C4 as the probe found it | C4 on the whole text |",
              "|---|---|---|---|---|---|---|"]
    for p, v in data.items():
        ch = v["c4_probe"] != v["c4_recheck"]
        lines.append(f"| {p} | {v['result']} | {len(v['tests'])} | {v['counted_probe']} | {v['counted_recheck']} | "
                     f"{v['c4_probe']} | {'**' + v['c4_recheck'] + '**' if ch else v['c4_recheck']} |")
    changed = [p for p, v in data.items() if v["c4_probe"] != v["c4_recheck"]]
    lines += ["", f"Candidates whose C4 result changes on the whole text: {', '.join(changed) or 'none'}. "
              f"No other candidate's result changes. Accepted projects: {', '.join(acc)}.", "",
              "Notes:", "",
              "- **fsspec**: `fsspec.implementations.tests.test_reference::test_async_cat_file_ranges` fails offline "
              "with `ReferenceNotReachable`; its cause, `socket.gaierror: [Errno -3] Temporary failure in name "
              "resolution` (then aiohttp's `ClientConnectorDNSError`), sits 8,259 characters before the end of a "
              "10,418-character failure text, outside the 2,000 characters the probe searched. Under C4 as written "
              "fsspec fails. It stays on the list, which was locked on 2026-12-02 before this was found "
              "(SELECTION.md, correction of 2026-12-06).",
              "- **urllib3**: its 32 tests skip themselves offline, so C4 as written never considered them. Both "
              "reasons come from the namespace, not from a need for the outside network: `localhost.` did not "
              "resolve there (the host resolves it through systemd-resolved), and the namespace had no route, so "
              "urllib3's connection to its unroutable tarpit address failed at once instead of timing out. The "
              "held-out namespace from packaging on (`heldout_b1.py` NETNS2) gives both as on the host "
              "(NETNS2_VERIFY.md).",
              "- **anyio** (rejected at C4 by 311 tests): of its 24 other tests, 3 need a link-local IPv6 interface, "
              "which a loopback-only namespace lacks, and 21 fail on an unclosed socket that pytest reports as an "
              "error. Neither changes its result.",
              "- mypy, botocore and httpx: every counted test is a network error on the whole text as well.", ""]
    for p, v in data.items():
        if not v["tests"]:
            continue
        groups = {}
        for x in v["tests"]:
            groups.setdefault(x["group"], 0)
            groups[x["group"]] += 1
        lines += [f"## {p} ({v['result']})", "",
                  "By what the error line shows: " + "; ".join(f"{g}: {n}" for g, n in groups.items()) + ".", "",
                  "| Test | Offline | Error text | Probe | Whole text |", "|---|---|---|---|---|"]
        for x in v["tests"]:
            e = x["error"].replace("|", "\\|").replace("\n", " ")
            lines.append(f"| `{x['test']}` | {x['offline']} | {e[:220]} | {x['probe']} | "
                         f"{'counted (network error)' if x['recheck_counted'] else 'not counted: ' + x['group']} |")
        lines.append("")
    open(os.path.join(RES, "C4_RECHECK.md"), "w").write("\n".join(lines))
    json.dump(data, open(os.path.join(RES, "c4_recheck.json"), "w"), indent=1)
    print("written C4_RECHECK.md; changed:", changed)


if __name__ == "__main__":
    main()
