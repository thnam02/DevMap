"""Trace which link selects the missed test under PROVISO_OFF=callers / =bindings (frozen v2.3.2, read-only:
the selection runs on a scratch clone; the tool is only called, with two of its methods wrapped to record)."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.expanduser("~/proviso-dev/research/v2"))
import pipeline as PL  # noqa: E402
import b1b as B  # noqa: E402
import swe_probe as P  # noqa: E402
import rescore_v232 as RS  # noqa: E402
from dc_engine import impact as I  # noqa: E402

meta, envs = P.load_instances(), B.envs_ok()
rows = B.rows()
CASES = {"pydata__xarray-4758": "xarray/tests/test_missing.py", "pydata__xarray-4911": "xarray/tests/test_duck_array_ops.py::test_docs"}
scratch = os.path.expanduser("~/proviso-scratch/missdiag/trace")
os.makedirs(scratch, exist_ok=True)
log = {}
orig_reaches, orig_fn = I._DepView.reaches, I._file_names
cur = {}


def reaches(self, node, s, tag):
    r = orig_reaches(self, node, s, tag)
    if r and cur.get("target") and (node == cur["target"] or node.startswith(cur["target"] + "::")):
        hit = self.own(node) & s
        via = "own"
        if not hit:
            for k in self.tests[node].get("fx", ()):
                if k in self.fx and self.fx[k][0] & s:
                    hit, via = self.fx[k][0] & s, f"fixture {k}"
                    break
        cur["links"].append({"node": node, "rule": tag if isinstance(tag, str) else list(tag), "via": via,
                             "matched": sorted(map(list, hit))[:8]})
    return r


def file_names(path):
    ns = orig_fn(path)
    if cur.get("target") and path.endswith(cur["target"].split("::")[0]):
        cur["test_file_names"] = ns
    return ns


I._DepView.reaches = reaches
I._file_names = file_names

for iid, target in CASES.items():
    r = rows[iid]
    x = meta[iid]
    B.configure(r["repo"], envs[(r["repo"], r["version"])])
    d = os.path.join(PL.WORK, "b1b", iid)
    cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
    fc = cov["__base__"]["commit"]
    universe = set(PL.universe_of(cov, PL.failing(base)))
    tree = os.path.join(scratch, iid)
    src = os.path.join(PL.WORK, "trees", "rs-diag-v232")
    if not os.path.isdir(os.path.join(tree, ".git")):
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, tree], check=True)
    subprocess.run(["git", "-C", tree, "fetch", "-q", src, fc], check=True)
    subprocess.run(["git", "-C", tree, "checkout", "-q", "-f", fc], check=True)
    subprocess.run(["git", "-C", tree, "clean", "-q", "-fdx", "-e", ".dc-engine"], check=True)
    B.reverse(tree, fc, B.source_part(x["patch"]))
    tnodes = sorted(n for n in universe if n == target or n.startswith(target + "::"))
    print("=" * 10, iid, "target nodes in universe:", len(tnodes), tnodes[:3], flush=True)
    in_map = sorted(n for n in I.tests_of(cov) if n == target or n.startswith(target + "::"))
    print("   target nodes in the map:", len(in_map), flush=True)
    for off in ("", "callers", "bindings"):
        if off:
            os.environ["PROVISO_OFF"] = off
        else:
            os.environ.pop("PROVISO_OFF", None)
        cur.clear(); cur.update(target=target, links=[])
        sel, why = I.selection(tree, cov, PL.PY)
        keys = sorted(why.get("import_state_changed", []))
        attrs = {k.rsplit(":", 1)[1].rsplit(".", 1)[-1] for k in keys}
        tn = cur.get("test_file_names") or set()
        sel_t = None if sel is None else sorted(n for n in sel if n == target or n.startswith(target + "::"))
        print(f"--- PROVISO_OFF={off or '(none)'}: selected {None if sel is None else len(PL.within(sel, universe))}; "
              f"target selected: {'FULL' if sel is None else len(sel_t)}", flush=True)
        seen = set()
        for L in cur["links"]:
            k = (L["rule"] if isinstance(L["rule"], str) else tuple(L["rule"]), L["via"], tuple(map(tuple, L["matched"])))
            if k in seen:
                continue
            seen.add(k)
            print("   link:", json.dumps(L), flush=True)
        print("   test-file names matching changed values:", sorted(tn & attrs), flush=True)
        log[(iid, off)] = {"keys": keys, "links": cur["links"][:20], "names": sorted(tn & attrs)}
    subprocess.run(["git", "-C", tree, "checkout", "-q", "-f", fc])
os.environ.pop("PROVISO_OFF", None)
json.dump({f"{a}|{b}": v for (a, b), v in log.items()},
          open(os.path.expanduser("~/proviso-work/v2/missdiag/trace_links.json"), "w"), indent=1)
