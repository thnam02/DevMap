"""Map comparison per pair, stored v2.3.2 map against the v2.5 redo map (read-only): always tests (own, through a
fixture record) and their share of the plain-run time, worker groups (<workers>@...), fixture records that gained or
lost functions. Usage: python dmaps.py PROJECT OUT.json [--list ID12]"""
import json, os, sys, glob, statistics
W = os.path.expanduser("~/proviso-work/v2")
R = os.path.expanduser("~/proviso-dev/research/v2/results/b1")
proj, out = sys.argv[1], sys.argv[2]
redo = [json.loads(l) for l in open(f"{R}/{proj}/valuerts-v2.5/rows.jsonl") if l.strip()]


def stats(m, plain):
    tests = {k: v for k, v in m.items() if not k.startswith("__")}
    fx = m.get("__fixtures__", {})
    fa = {k for k, x in fx.items() if x.get("always")}
    own = {t for t, v in tests.items() if v.get("always")}
    via = {t for t, v in tests.items() if not v.get("always") and set(v.get("fx", ())) & fa}
    groups = {k: x for k, x in fx.items() if k.startswith("<workers>")}
    tot = sum(plain.values()) or 1e-9
    return tests, fx, {"tests": len(tests), "always_own": len(own), "always_via_fx": len(via),
                       "always_time_pct": round(100 * sum(plain.get(t, 0) for t in own | via) / tot, 1),
                       "unrecorded": sum(bool(v.get("unrecorded")) for v in tests.values()),
                       "always_fx_keys": sorted(fa)[:10],
                       "groups": len(groups), "groups_always": sum(bool(x.get("always")) for x in groups.values()),
                       "group_funcs": sorted(len(x.get("funcs", [])) for x in groups.values()),
                       "tests_listing_group": sorted(sum(k in v.get("fx", ()) for v in tests.values()) for k in groups)}, own | via


res = []
for n in redo:
    d = f"{W}/{proj}/b1/{n['id'][:12]}"
    try:
        old = json.load(open(f"{d}/covmap.json"))
        new = json.load(open(f"{d}/valuerts-v2.5/covmap.json"))
        base = json.load(open(f"{d}/base_outcomes.json"))
    except (OSError, ValueError) as e:
        res.append({"id": n["id"][:12], "error": repr(e)[:200]})
        continue
    plain = {k: tt for k, (ok_, tt) in base.items()}
    to, fo, so, alo = stats(old, plain)
    tn, fn, sn, aln = stats(new, plain)
    common = set(fo) & set(fn)
    gained = {k: len({tuple(x) for x in fn[k].get("funcs", [])} - {tuple(x) for x in fo[k].get("funcs", [])}) for k in common}
    lost = {k: len({tuple(x) for x in fo[k].get("funcs", [])} - {tuple(x) for x in fn[k].get("funcs", [])}) for k in common}
    tg = {t: len({tuple(x) for x in tn[t].get("funcs", [])} - {tuple(x) for x in to[t].get("funcs", [])}) for t in set(to) & set(tn)}
    row = {"id": n["id"][:12], "old": so, "new": sn,
           "always_only_new": sorted(aln - alo)[:10], "always_only_old": sorted(alo - aln)[:10],
           "fx_records_old": len(fo), "fx_records_new": len(fn), "fx_only_new": len(set(fn) - set(fo)), "fx_only_old": len(set(fo) - set(fn)),
           "fx_gained_n": sum(v > 0 for v in gained.values()), "fx_gained_funcs": sum(gained.values()),
           "fx_gained_top": sorted(((v, k) for k, v in gained.items() if v), reverse=True)[:5],
           "fx_lost_n": sum(v > 0 for v in lost.values()), "fx_lost_funcs": sum(lost.values()),
           "tests_gained_n": sum(v > 0 for v in tg.values()), "tests_gained_funcs": sum(tg.values())}
    res.append(row)
    if "--list" in sys.argv and n["id"].startswith(sys.argv[sys.argv.index("--list") + 1]):
        tests = {k: v for k, v in new.items() if not k.startswith("__")}
        fa = {k for k, x in new["__fixtures__"].items() if x.get("always")}
        print("ALWAYS own:", sorted(t for t, v in tests.items() if v.get("always")))
        print("ALWAYS via fx:", sorted((t, sorted(set(v["fx"]) & fa)) for t, v in tests.items() if not v.get("always") and set(v.get("fx", ())) & fa))
    print(json.dumps({k: row[k] for k in ("id", "fx_gained_n", "fx_gained_funcs", "fx_lost_n", "tests_gained_n")}
                     | {"always": (so["always_own"] + so["always_via_fx"], sn["always_own"] + sn["always_via_fx"]),
                        "groups": (so["groups"], sn["groups"])}), flush=True)
json.dump(res, open(out, "w"), indent=1)
ok = [r for r in res if "error" not in r]
med = lambda xs: statistics.median(xs) if xs else None
print("SUMMARY", proj, "pairs", len(ok), "errors", len(res) - len(ok),
      "| always (own+fx) median v2.3.2 / v2.5:", med([r["old"]["always_own"] + r["old"]["always_via_fx"] for r in ok]), "/",
      med([r["new"]["always_own"] + r["new"]["always_via_fx"] for r in ok]),
      "| always time % median:", med([r["old"]["always_time_pct"] for r in ok]), "/", med([r["new"]["always_time_pct"] for r in ok]),
      "| pairs with groups:", sum(r["old"]["groups"] > 0 for r in ok), "/", sum(r["new"]["groups"] > 0 for r in ok),
      "| groups median (pairs with any):", med([r["new"]["groups"] for r in ok if r["new"]["groups"]]),
      "| pairs where always differs:", sum((r["old"]["always_own"] + r["old"]["always_via_fx"]) != (r["new"]["always_own"] + r["new"]["always_via_fx"]) for r in ok),
      "| pairs with fixture records gaining funcs:", sum(r["fx_gained_n"] > 0 for r in ok))
