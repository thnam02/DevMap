"""(user, 2026-12-20) Export a PC environment's exact contents for an identical cloud build: Python version and every
installed distribution (name==version), with any direct-URL source (editable or local path) kept apart.
Run with the environment's own python:  python envspec.py OUT.json"""
import json
import sys
import importlib.metadata as M

out = {"python": sys.version.split()[0], "prefix": sys.prefix, "base_prefix": sys.base_prefix, "pins": [], "direct": []}
for d in sorted(M.distributions(), key=lambda d: (d.metadata["Name"] or "").lower()):
    name, ver = d.metadata["Name"], d.version
    if not name:
        continue
    du = d.read_text("direct_url.json")
    if du:
        out["direct"].append({"name": name, "version": ver, "direct_url": json.loads(du)})
    else:
        out["pins"].append(f"{name}=={ver}")
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(sys.argv[1], out["python"], len(out["pins"]), "pins,", len(out["direct"]), "direct")
