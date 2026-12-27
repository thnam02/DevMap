"""heldout_offline_confirm.py (user, 2026-12-06): before a held-out project's timed run, its offline check pair confirms
that the network namespace changes nothing but the network.

  python research/v2/heldout_offline_confirm.py PROJECT    # results/heldout/OFFLINE_CONFIRM_<PROJECT>.md; exit 0 = passed

On the project's newest check row (results/heldout/check/b1/<p>/rows.w*.jsonl, highest rank):
  (a) every tool ran to the end offline: the row is ok and ran in the namespace ("network": offline, heldout_b1.py),
      every tool (run_all, ValueRTS, traditional, testmon, NameRTS, TDAD) has a result without an error in S and in F,
      and the tools' own set-up steps (testmon's recording, NameRTS's set-up, TDAD's index) have their times;
  (b) the plain run gives the selection probe's offline outcomes: the tests failing in the plain run (at the parent,
      base_outcomes.json; and at the commit, F_outcomes.json) against the tests failing or in error in the probe's
      offline suite run at the project's newest qualifying commit (<PROVISO_WORK>/heldout/<p>/newest_offline.xml,
      heldout_select.py, 2026-12-02); and the failing tests are left out of the universe (universe_def "plain":
      every test of the plain run at the parent except the failing ones and the files that fail to collect).
The probe ran at the newest qualifying commit, which is the first pair's commit: (b) is a pass condition when the check
pair is that pair, and is reported only otherwise. Test ids: pytest's node id a/b.py::C::t is junit's classname a.b.C
with name t."""
from __future__ import annotations

import glob
import json
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
SIX = ["run_all", "proviso", "traditional", "testmon", "namerts", "tdad"]
SETUP = {"testmon_record_s": "testmon's recording", "namerts_init_s": "NameRTS's set-up", "tdad_index_s": "TDAD's index"}


def junit_key(nodeid):
    parts = nodeid.split("::")
    mod = parts[0][:-3] if parts[0].endswith(".py") else parts[0]
    return ".".join([mod.replace("/", ".")] + parts[1:-1]) + "::" + parts[-1] if len(parts) > 1 else mod.replace("/", ".")


def probe_failing(xml):
    out = set()
    for tc in ET.parse(xml).getroot().iter("testcase"):
        if tc.find("failure") is not None or tc.find("error") is not None:
            out.add((tc.get("classname") or "") + "::" + tc.get("name") if tc.get("classname") else tc.get("name"))
    return out


def main(p):
    rows = [json.loads(line) for f in glob.glob(os.path.join(RES, "heldout", "check", "b1", p, "rows.w*.jsonl"))
            for line in open(f) if line.strip()]
    if not rows:
        sys.exit(f"no check rows for {p}")
    r = max(rows, key=lambda x: x.get("rank", -1))
    sel = json.load(open(os.path.join(RES, "heldout", "selection.json")))["projects"]
    proj = sel[p] if isinstance(sel, dict) else next(x for x in sel if x.get("package") == p)
    newest = proj["pairs"][0]["commit"]
    lines, ok_a, ok_b = [], True, True
    lines += [f"# {p}: the offline check pair", "",
              f"Written by `research/v2/heldout_offline_confirm.py` (user, 2026-12-06) before {p}'s timed run. Check "
              f"pair {r['id'][:12]} (parent {r.get('parent', '?')[:12]}, rank {r.get('rank')}); the probe's offline "
              f"run was at {newest[:12]}, the newest qualifying commit.", "", "## (a) every tool ran to the end offline", ""]
    net = r.get("network") or {}
    a = [("row status", r.get("status"), r.get("status") == "ok"),
         ("network", f"{net.get('mode', 'online (no network field)')}: `{net.get('command', '')}`", net.get("mode") == "offline")]
    for sc in ("S", "F"):
        tools = (r.get(sc) or {}).get("tools") or {}
        for t in SIX:
            v = tools.get(t)
            good = isinstance(v, dict) and "error" not in v and "selected" in v
            a.append((f"{sc} {t}", "no result" if v is None else (f"error: {str(v.get('error'))[:100]}" if "error" in v
                                                                    else f"{v.get('selected')} selected"), good))
    for k, what in SETUP.items():
        a.append((what, f"{r.get(k)} s" if r.get(k) is not None else "no time", r.get(k) is not None))
    lines += ["| check | value | passes |", "|---|---|---|"] + [f"| {n} | {v} | {'yes' if g else '**no**'} |" for n, v, g in a]
    ok_a = all(g for _, _, g in a)
    lines += ["", "## (b) the plain run against the probe's offline run", ""]
    xml = os.path.join(W, "heldout", p, "newest_offline.xml")
    probe = probe_failing(xml) if os.path.exists(xml) else None
    d = os.path.join(W, "heldout", "check", p, "b1", r["id"][:12])
    base = json.load(open(os.path.join(d, "base_outcomes.json"))) if os.path.exists(os.path.join(d, "base_outcomes.json")) else {}
    fo = json.load(open(os.path.join(d, "F_outcomes.json"))) if os.path.exists(os.path.join(d, "F_outcomes.json")) else {}
    bf = {n for n, (o, _) in base.items() if not o}
    ff = {n for n, (o, _) in fo.items() if not o}
    bad = {k for k in bf if "::" not in k}
    uni = {n for n in base if n not in bf and n.split("::", 1)[0] not in bad}
    gate = r["id"] == newest
    b = []
    if probe is None:
        b.append(("probe's offline run", f"{xml} missing", False))
    else:
        bk, fk = {junit_key(n) for n in bf}, {junit_key(n) for n in ff}
        b.append(("failing in the probe's offline run (failures + errors)", len(probe), True))
        b.append(("failing in the plain run at the parent", f"{len(bf)} (row: {r.get('base_failing')})",
                  len(bf) == r.get("base_failing")))
        b.append(("same tests as the probe's (parent)", "yes" if bk == probe else
                  f"no: {len(bk - probe)} only here, {len(probe - bk)} only in the probe", bk == probe))
        if fo:
            b.append(("failing in the plain run at the commit (F)", len(ff), True))
            b.append(("same tests as the probe's (commit, the probe's own commit)" if gate else "same tests as the probe's (commit)",
                      "yes" if fk == probe else f"no: {len(fk - probe)} only here, {len(probe - fk)} only in the probe",
                      fk == probe))
        b.append(("failing tests left out of the universe", f"universe {r.get('universe')} = {len(base)} plain-run "
                  f"outcomes - {len(bf)} failing - tests in {len(bad)} files that fail to collect: "
                  f"{len(uni)}", r.get("universe_def") == "plain" and r.get("universe") == len(uni) and not (uni & bf)))
        for name, s in (("only here (parent)", sorted(bk - probe)[:10]), ("only in the probe", sorted(probe - bk)[:10])):
            if s:
                lines.append(f"{name}: " + ", ".join(f"`{x}`" for x in s))
    lines += ["| check | value | passes |", "|---|---|---|"] + [f"| {n} | {v} | {'yes' if g else '**no**'} |" for n, v, g in b]
    ok_b = all(g for _, _, g in b)
    verdict = ok_a and (ok_b or not gate)
    lines += ["", f"(b) is a pass condition here: {'yes, the check pair is the probe' + chr(39) + 's commit' if gate else 'no, the check pair is not the probe' + chr(39) + 's commit (reported only)'}.",
              "", f"**Result: {'passed' if verdict else 'FAILED'}** ((a) {'passes' if ok_a else 'fails'}; (b) {'passes' if ok_b else 'fails'}).", ""]
    out = os.path.join(RES, "heldout", f"OFFLINE_CONFIRM_{p.upper()}.md")
    open(out + ".new", "w").write("\n".join(lines))
    os.replace(out + ".new", out)
    print(f"offline confirm {p}: {'passed' if verdict else 'FAILED'} ((a) {ok_a}, (b) {ok_b}, gate {gate}); written {out}")
    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
