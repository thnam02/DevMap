#!/bin/bash
# b1b_freeze_rows.sh (user, 2026-12-17): the three B1b sympy v2.5.1 instances in progress during the disk freeze
# (2026-12-16T20:35:27Z to 2026-12-17T02:24:48Z): sympy__sympy-20428 (worker 0), -23117 (worker 1), -24152 (worker 2).
# When each row is written: its status, each tool's status, the timing fields and each step's files against the
# freeze window go to ~/proviso-logs/b1b-freeze-rows.log, and one line to nightwatch.alerts. Reads only; decides nothing.
# The rule (user): a tool that hit a time limit or failed during the window -> the instance is run again after B1b ends,
# both rows kept; all tools finished normally -> the selections are kept and the timings are not used in any time figure.
IDS="sympy__sympy-20428 sympy__sympy-23117 sympy__sympy-24152"
R=$HOME/devmap-v251-b1b/research/v2/results/b1b; I=$HOME/proviso-work/v2/b1b-sympy__sympy/b1b
LOG=$HOME/proviso-logs/b1b-freeze-rows.log; A=$HOME/proviso-logs/nightwatch.alerts
seen=""
while true; do
  for id in $IDS; do
    case " $seen " in *" $id "*) continue ;; esac
    grep -qh "\"id\": \"$id\"" $R/rows.w*.jsonl 2>/dev/null || continue
    sleep 30   # the row is complete once its line is
    python3 - "$id" "$R" "$I" >> $LOG 2>&1 <<'P'
import glob, json, os, sys, time
iid, R, I = sys.argv[1:4]
W0, W1 = "2026-12-16T20:35:27Z", "2026-12-17T02:24:48Z"
ts = lambda s: time.mktime(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
w0, w1 = ts(W0), ts(W1)
row, wf = None, None
for f in sorted(glob.glob(os.path.join(R, "rows.w*.jsonl"))):
    for line in open(f):
        if f'"id": "{iid}"' in line:
            row, wf = json.loads(line), os.path.basename(f)
when = lambda t: "before" if t < w0 else ("DURING" if t <= w1 else "after")
iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))
print(f"===== {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {iid} ({wf}); freeze window {W0} .. {W1}")
print("status:", row.get("status"), "| why/error:", (row.get("why") or row.get("error") or "")[:300])
Rr = row.get("R") or {}
print("R.timeout:", Rr.get("timeout", False), "| suite_limit_s:", row.get("suite_limit_s"), "| tools_available:", row.get("tools_available"))
for t, v in (Rr.get("tools") or {}).items():
    if isinstance(v, dict) and (v.get("error") or v.get("did_not_run")):
        print(f"  tool {t}: NOT OK: {(v.get('error') or v.get('did_not_run'))!s:.300}")
    elif isinstance(v, dict):
        print(f"  tool {t}: ok, selected {v.get('selected')}")
print("timings:", {k: row.get(k) for k in ("secs", "base_s", "universe_s", "record_s", "testmon_record_s", "namerts_init_s", "ekstap_init_s")}, "R.run_s:", Rr.get("run_s"))
d = os.path.join(I, iid)
print("files (mtime, against the window):")
for n in sorted(os.listdir(d), key=lambda n: os.lstat(os.path.join(d, n)).st_mtime):
    t = os.lstat(os.path.join(d, n)).st_mtime
    print(f"  {iso(t)} {when(t):6} {n}")
P
    seen="$seen $id"
    echo "$(date -u +%FT%TZ) B1B FREEZE ROW: $id written; tool statuses in ~/proviso-logs/b1b-freeze-rows.log (rerun or timings marked, per the user's rule)" >> $A
  done
  [ $(echo $seen | wc -w) = 3 ] && { echo "$(date -u +%FT%TZ) all three rows seen" >> $LOG; break; }
  sleep 120
done
