"""The real b3.run() worker loop in a throwaway unit (worker index 7, output in the test folder), with fake instances:
fake-1's case holds 300 MB in a child process (as a pytest run would) until it ends; fake-2's case returns at once.
On its second run (the retry), fake-1's case returns at once. Nothing touches the real lanes' files."""
import json
import os
import subprocess
import sys
import time

D = sys.argv[1]
H = os.path.expanduser("~")
sys.path.insert(0, f"{H}/proviso-dev/research/v2")
import b3  # noqa: E402

LOG = os.path.join(D, "harness.log")


def say(msg):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}"
    print(line, flush=True)
    open(LOG, "a").write(line + "\n")


b3.OUT = os.path.join(D, "out")
b3.OV = os.path.join(D, "ov")
os.makedirs(b3.OV, exist_ok=True)
b3.say = say
b3.log = lambda *a: say(" ".join(str(x) for x in a))
b3.PL.WORK = D
xs = {f"fake-{k}": {"instance_id": f"fake-{k}", "version": "0", "base_commit": "HEAD"} for k in (1, 2)}
b3.P.load_instances = lambda: xs
b3.cases = lambda limit=None: [({"instance": f"fake-{k}", "repo": "fake__repo", "version": "0"},
                                [{"id": f"fake-{k}::test/kill", "split": "test", "submission": "kill", "broken": [],
                                  "k": 0}]) for k in (1, 2)]
b3.b1b.envs_ok = lambda: {("fake__repo", "0"): sys.executable}
b3.configure = lambda *a: None
b3.setup_instance = lambda meta, i, with_fix=False: {"status": "ok", "tree": D, "f": "HEAD", "row": {"universe_s": 1}}
b3.patch_text = lambda c: ""
b3.b1.proviso_version = lambda: "killtest"
b3.b1.fingerprint = lambda: {}
b3.b1b.deps_fingerprint = lambda *a: {}
b3.b1b.inclusion = lambda r: {"included": False}
b3.b1.to_parent = lambda *a: None


def fake_case(ctx, x, c, patch):
    mark = os.path.join(D, c["id"].split("::")[0] + ".ran")
    if c["id"].startswith("fake-1") and not os.path.exists(mark):
        open(mark, "w").write("1")
        say(f"case {c['id']}: child holds 300 MB (as a pytest run) until it ends")
        p = subprocess.run([sys.executable, os.path.join(D, "alloc.py"), "300", "b3case", D])
        say(f"case {c['id']}: child ended with {p.returncode}")
        return {"reproduced": False, "not_reproduced_why": f"child exit {p.returncode}"}
    say(f"case {c['id']}: runs to the end")
    return {"reproduced": True}


b3.run_case = fake_case
rc = b3.run(7)
say(f"b3.run(7) returned {rc}")
