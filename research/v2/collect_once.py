"""collect_once.py (user, 2026-12-02): read-only. One B1b instance's suite collected once (pytest --collect-only, one
CPU), in the tree B1b builds for it (b1b.fixed_tree: base commit + test patch + reference fix), output kept whole in
<PROVISO_WORK>/collect/<instance>.txt. No tool runs.

  collect_once.py INSTANCE_ID"""
from __future__ import annotations

import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline as PL  # noqa: E402


def main(iid):
    import b1b as B
    import swe_probe as P
    meta, envs = P.load_instances(), B.envs_ok()
    x = meta[iid]
    repo = iid.rsplit("-", 1)[0]
    B.configure(repo, envs[(repo, x["version"])])
    tree, f, inst = B.fixed_tree(x, 8)
    if not any(os.path.exists(os.path.join(tree, t_)) for t_ in PL.CFG["targets"]):
        alt = os.path.join(PL.CFG["pkg"], "tests")
        if os.path.isdir(os.path.join(tree, alt)):
            PL.CFG["targets"] = [alt]
    e = PL.env(tree, [PL.PLUG])
    t = time.time()
    r = subprocess.run([PL.PY, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", *PL.PYTEST,
                        *PL.CFG["pytest_args"], *PL.CFG["targets"]], cwd=tree, env=e, capture_output=True, text=True,
                       timeout=1800)
    d = os.path.join(os.environ["PROVISO_WORK"], "collect")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f"{iid}.txt")
    with open(p, "w") as fh:
        fh.write(f"instance {iid} version {x['version']} python {PL.PY} targets {PL.CFG['targets']} installed "
                 f"{not inst} exit {r.returncode} {round(time.time() - t, 1)} s\n--- stdout\n{r.stdout}\n--- stderr\n{r.stderr}")
    print(p, "exit", r.returncode)
    print("\n".join((r.stdout + r.stderr).splitlines()[-25:]))


if __name__ == "__main__":
    main(sys.argv[1])
