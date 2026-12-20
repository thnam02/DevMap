"""(user, 2026-12-20) Before any held-out check on a machine (the cloud): verify that heldout_b1.py's offline
namespaces (NETNS for boto3, NETNS2 for the others) really have no network, with the same prefixes the runs use.
Inside each: DNS lookups of outside names fail, TCP connects to outside addresses (by IP: 1.1.1.1:443, 8.8.8.8:53,
the default gateway) fail, an HTTPS fetch of pypi.org fails, `localhost` resolves to the loopback, and a loopback
server answers. Outside (control): the same outside connect succeeds, so the probe can tell. Writes
results/cloud_equiv/netns_probe-<host>.json; exit 1 if any namespace reaches the network.
  python cloud/netns_probe.py"""
import json
import os
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import heldout_b1 as HB  # noqa: E402

PROBE = r'''
import json, socket, ssl, threading, urllib.request
r = {}
def tcp(h, p):
    try:
        s = socket.create_connection((h, p), timeout=3); s.close(); return "connected"
    except Exception as e:
        return "failed: " + type(e).__name__ + ": " + str(e)[:80]
for name in ("pypi.org", "github.com", "google.com"):
    try:
        r["dns " + name] = "resolved " + socket.gethostbyname(name)
    except Exception as e:
        r["dns " + name] = "failed: " + type(e).__name__
for h, p in (("1.1.1.1", 443), ("8.8.8.8", 53), ("151.101.0.223", 443), ("169.254.169.254", 80), (GW, 80)):
    r[f"tcp {h}:{p}"] = tcp(h, p)
try:
    urllib.request.urlopen("https://pypi.org/simple/", timeout=5); r["https pypi.org"] = "fetched"
except Exception as e:
    r["https pypi.org"] = "failed: " + type(e).__name__
try:
    r["localhost"] = socket.gethostbyname("localhost")
except Exception as e:
    r["localhost"] = "failed: " + type(e).__name__
srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(1)
threading.Thread(target=lambda: srv.accept(), daemon=True).start()
r["loopback server"] = tcp("127.0.0.1", srv.getsockname()[1])
print(json.dumps(r))
'''


def gateway():
    for ln in open("/proc/net/route").read().splitlines()[1:]:
        f = ln.split()
        if f[1] == "00000000":
            return socket.inet_ntoa(bytes.fromhex(f[2])[::-1])
    return "10.0.0.1"


def run(prefix):
    code = PROBE.replace("GW", repr(gateway()))
    p = subprocess.run(prefix + [sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=120)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        return {"error": f"rc {p.returncode}: {p.stderr[-500:]}"}


def offline(r):
    if "error" in r:
        return False
    bad = [k for k, v in r.items() if (k.startswith(("dns", "tcp", "https")) and not v.startswith("failed"))]
    return not bad and r.get("loopback server") == "connected" and r.get("localhost", "").startswith("127.")


res = {"host": socket.gethostname(), "machine": "cloud", "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "gateway": gateway(), "control (no namespace)": run([]),
       "NETNS (boto3)": run(HB.NETNS), "NETNS2 (other held-out)": run(HB.NETNS2)}
res["control_reaches_network"] = res["control (no namespace)"].get("tcp 1.1.1.1:443") == "connected"
res["NETNS offline"] = offline(res["NETNS (boto3)"])
res["NETNS2 offline"] = offline(res["NETNS2 (other held-out)"])
res["ok"] = res["control_reaches_network"] and res["NETNS offline"] and res["NETNS2 offline"]
os.makedirs(os.path.join(HERE, "results", "cloud_equiv"), exist_ok=True)
json.dump(res, open(os.path.join(HERE, "results", "cloud_equiv", "netns_probe-cloud.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
sys.exit(0 if res["ok"] else 1)
