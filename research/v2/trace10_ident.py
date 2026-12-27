"""trace10_ident.py ROOT MODULE...: run in the row's interpreter (python -I), the base package exported at ROOT first on
sys.path; prints {"mods": {module: {name: id(value)}}, "failed": {module: error}} for module globals whose value is not
None, a bool or a number (shared objects, left out as importstate leaves them out). Part of trace10.py (PLAN.md 10c
point 3: object identity in the base package)."""
import importlib
import json
import sys

root, mods = sys.argv[1], sys.argv[2:]
sys.path.insert(0, root)
out, failed = {}, {}
for m in mods:
    try:
        mod = importlib.import_module(m)
    except BaseException as e:  # noqa: BLE001
        failed[m] = repr(e)[:200]
        continue
for m in mods:
    mod = sys.modules.get(m)
    if mod is None:
        continue
    try:
        d = dict(vars(mod))
    except TypeError:
        continue
    out[m] = {k: id(v) for k, v in d.items() if not (v is None or isinstance(v, (bool, int, float, complex)))}
sys.stdout.write(json.dumps({"mods": out, "failed": failed}))
