"""Markdown tables for DATASETTE_V25.md from the diagnosis outputs (q1.json, q24.json, q7.json, maps-*.json)."""
import json, os, statistics
D = os.path.expanduser("~/proviso-work/v2/diag-ds")
q1 = json.load(open(f"{D}/q1.json"))
q24 = {r["id"]: r for r in json.load(open(f"{D}/q24.json"))}
q7 = json.load(open(f"{D}/q7.json"))
ten = open(f"{D}/pairs10.txt").read().split()
med = lambda xs: round(statistics.median(xs), 1)
mean = lambda xs: round(statistics.mean(xs), 1)
print("## Q1\n")
print("| Scenario | v2.3.2, stored universe: median % tests / % time | v2.3.2, plain-run universe | v2.5, plain-run universe | Mean % tests v2.3.2 / v2.5 | Pairs equal (same tests) / v2.5 more / v2.5 fewer |")
print("|---|---|---|---|---|---|")
for sc in ("S", "F"):
    xs = [x[sc] for x in q1]
    eq = sum(1 for x in xs if x["v232_plain_pct"] == x["v25_pct"] and x["v232_plain_time"] == x["v25_time"])
    up = sum(1 for x in xs if x["v25_pct"] > x["v232_plain_pct"])
    dn = sum(1 for x in xs if x["v25_pct"] < x["v232_plain_pct"])
    print(f"| {sc} | {med([x['v232_map_pct'] for x in xs])} / {med([x['v232_map_time'] for x in xs])} | "
          f"{med([x['v232_plain_pct'] for x in xs])} / {med([x['v232_plain_time'] for x in xs])} | "
          f"{med([x['v25_pct'] for x in xs])} / {med([x['v25_time'] for x in xs])} | "
          f"{mean([x['v232_plain_pct'] for x in xs])} / {mean([x['v25_pct'] for x in xs])} | {eq} / {up} / {dn} |")
print()
for sc in ("S", "F"):
    lo = sorted(x[sc]["v232_plain_pct"] for x in q1)
    print(f"{sc}: v2.3.2 sorted values 23rd-32nd: {lo[22:32]}; v2.5: {sorted(x[sc]['v25_pct'] for x in q1)[22:32]}")
print("\n## Q2\n")
print("| Pair (rank) | Sc | v2.3.2 | v2.5 on the stored v2.3.2 map | v2.5 on the v2.5 map | v2.5 map, testimports off | v2.5 map, clsnames off | v2.5 map, volatile off | v2.5 map, dyndoc off | v2.5 map, all four off | stored map, all four off |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
f = lambda v: f"{v[0]} / {v[1]}"
for c in ten:
    r = q24[c]
    for sc in ("S", "F"):
        x = r[sc]
        print(f"| {c[:10]} ({r['rank']}) | {sc} | {f(x['v232'])} | {f(x['v25_stored_map'])} | {f(x['v25_new_map'])} | {f(x['v25_new_testimports_off'])} | "
              f"{f(x['v25_new_clsnames_off'])} | {f(x['v25_new_volatile_off'])} | {f(x['v25_new_dyndoc_off'])} | {f(x['v25_new_all4_off'])} | {f(x['v25_stored_all4_off'])} |")
print("\n## Q4\n")
print("| Pair | Sc | Tests v2.5 adds | By reason | Changed values (import-time) | Changed functions | Test-side file supplying the name |")
print("|---|---|---|---|---|---|---|")
for c in ten:
    r = q24[c]
    for sc in ("S", "F"):
        x = r[sc]
        if not x["added"] and not x["removed"]:
            continue
        print(f"| {c[:10]} | {sc} | {x['added']} (removed {x['removed']}) | " + "; ".join(f"{k}: {v}" for k, v in x["added_by_reason"].items())
              + f" | {', '.join(x['changed_attrs'][:6])} | {x['changed_functions']} | {', '.join(f'{a} ({b})' for a, b in x['testimports_supplied_by'])} |")
print("\n## Q7\n")
print("| Pair | Recording | Tests | Always | Worker groups | Unrecorded | Tests whose functions differ from the redo map | S selected | F selected |")
print("|---|---|---|---|---|---|---|---|---|")
for r in q7:
    print(f"| {r['id'][:10]} | redo map (v2.5) | | {r['redo']['always']} | {r['redo']['groups']} | {r['redo']['unrecorded']} | | {q24[r['id']]['S']['v25_new_map'][0]}% | {q24[r['id']]['F']['v25_new_map'][0]}% |")
    for v in ("normal", "mpshare", "mprecord"):
        x = r[v]
        print(f"| | {'again, normal' if v == 'normal' else 'PROVISO_OFF=' + v} | {x['tests']} | {x['always']} | {x['groups']} | {x['unrecorded']} | {x['tests_with_other_funcs_than_redo']} | {x['S']} | {x['F']} |")
print("\n## Q8\n")
print("| Project | Pairs | Always tests per pair, median (min-max) v2.3.2 / v2.5 | Their share of suite time, median v2.3.2 / v2.5 | Pairs with more / fewer always tests in v2.5 | Pairs with worker groups v2.3.2 / v2.5 | Groups per pair | Tests listing a group | Functions per group | Groups marked always |")
print("|---|---|---|---|---|---|---|---|---|---|")
for p in ("datasette", "pvlib", "pygments", "loguru", "sqlglot"):
    res = json.load(open(f"{D}/maps-{p}.json"))
    a = lambda r, v: r[v]["always_own"] + r[v]["always_via_fx"]
    ao, an = [a(r, "old") for r in res], [a(r, "new") for r in res]
    gl = sorted({x for r in res for x in r["new"]["tests_listing_group"]})
    gf = sorted({x for r in res for x in r["new"]["group_funcs"]})
    print(f"| {p} | {len(res)} | {med(ao)} ({min(ao)}-{max(ao)}) / {med(an)} ({min(an)}-{max(an)}) | "
          f"{med([r['old']['always_time_pct'] for r in res])}% / {med([r['new']['always_time_pct'] for r in res])}% | "
          f"{sum(y > x for x, y in zip(ao, an))} / {sum(y < x for x, y in zip(ao, an))} | "
          f"{sum(r['old']['groups'] > 0 for r in res)} / {sum(r['new']['groups'] > 0 for r in res)} | "
          f"{'-' if not gl else ', '.join(str(x) for x in sorted({r['new']['groups'] for r in res}))} | {'-' if not gl else f'{gl[0]}-{gl[-1]}'} | "
          f"{'-' if not gf else f'{gf[0]}-{gf[-1]}'} | {sum(r['new']['groups_always'] for r in res)} |")
