#!/bin/bash
# misswatch.sh (user, 2026-12-01): every new ValueRTS v2.5.1 miss (B1 rows run on v2.5.1, redo rows valuerts-v2.5.1, B1b
# rows on v2.5.1) is reported at once in overnight.log and, for B1, diagnosed as the sphinx misses were (diag_miss.py:
# side slice, side lock, ahead of the held-out probe), then results/b1/MISS_DIAGNOSIS_<PROJECT>.md is rewritten and
# committed. Every 10 minutes. (2026-12-07) Also B3: each case where ValueRTS did not select every broken test. Seen misses: ~/proviso-logs/misswatch.seen.
W=$HOME/proviso-work/v2; RES=$HOME/proviso-dev/research/v2/results; DEV=$HOME/proviso-dev; WT=$HOME/devmap-v251-6de5486
NB=$W/nrbench-venvs; SQ=$HOME/proviso-work/venv/bin/python; LOCK=$W/overnight/side.lock; L=$HOME/proviso-logs/resume.log
SEEN=$HOME/proviso-logs/misswatch.seen; G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
touch $SEEN
pyof() { case $1 in sqlglot|pygments|datasette) echo $SQ ;; *) echo $NB/$1/bin/python ;; esac; }
u() {   # u UNIT DIR "ENV" PY ARGS...
  local unit=$1 dir=$2 envs=$3 py=$4; shift 4
  local E=""; for e in $envs; do E="$E -E $e"; done
  systemctl --user reset-failed $unit 2>/dev/null
  flock $LOCK systemd-run --user --wait --collect --unit=$unit --slice=app-side.slice -p Nice=19 -p CPUWeight=1 -p IOWeight=1 \
    -p OOMScoreAdjust=900 -p LimitNOFILE=65536 -p MemoryMax=6G -p StandardOutput=append:$HOME/proviso-logs/diag.log \
    -p StandardError=append:$HOME/proviso-logs/diag.log -p WorkingDirectory=$dir -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES \
    -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $E $py "$@" > /dev/null
  echo "$(date -u +%FT%TZ) misswatch: $unit $* exit $?" >> $L
}
while true; do
  python3 - "$RES" "$SEEN" "$W" <<'PY' > $HOME/proviso-logs/misswatch.new
import glob, json, os, sys
res, seen_f, w = sys.argv[1:]
seen = set(l.strip() for l in open(seen_f))
for d in sorted(glob.glob(f"{res}/b1/*/")):
    p = d.rstrip("/").rsplit("/", 1)[1]
    srcs = [(f, "native") for f in glob.glob(f"{d}rows.w*.jsonl")] + [(f"{d}valuerts-v2.5.1/rows.jsonl", "redo")]
    for f, kind in srcs:
        if not os.path.exists(f):
            continue
        for line in open(f):
            try: r = json.loads(line)
            except ValueError: continue
            if r.get("status") != "ok" or (kind == "native" and not str(r.get("format", "")).endswith("/2.5.1")):
                continue
            for sc in ("S", "F"):
                for t in (((r.get(sc) or {}).get("tools") or {}).get("proviso") or {}).get("missed") or []:
                    key = f"b1 {p} {r['id'][:12]} {sc} {t}"
                    if key not in seen:
                        mp = ""
                        if kind == "redo":
                            m = str(r.get("record_s", ""))
                            mp = os.path.join(w, p, "b1", r["id"][:12], "valuerts-v2.5" if m.startswith("map from valuerts-v2.5") else "valuerts-v2.5.1", "covmap.json")
                        print(json.dumps({"key": key, "kind": "b1", "project": p, "pair": r["id"][:12], "sc": sc, "test": t,
                                          "rows": f if kind == "redo" else "", "map": mp}))
for f in glob.glob(f"{res}/b1b/rows.w*.jsonl") + glob.glob(f"{res}/b1b/valuerts-v2.5.1/rows.jsonl"):
    for line in open(f):
        try: r = json.loads(line)
        except ValueError: continue
        if r.get("status") != "ok" or ("valuerts" not in f and not str(r.get("format", "")).endswith("/2.5.1")):
            continue
        for t in (((r.get("R") or {}).get("tools") or {}).get("proviso") or {}).get("missed") or []:
            key = f"b1b {r['id']} R {t}"
            if key not in seen:
                print(json.dumps({"key": key, "kind": "b1b", "project": r.get("repo"), "pair": r["id"], "sc": "R", "test": t}))
# (user, 2026-12-07) B3: every reproduced case where ValueRTS did not select every broken test (b3.proviso
# all_broken_selected false), one line per case, reported at once; diagnosed by hand in results/b3/MISS_DIAGNOSIS_B3.md
for f in sorted(glob.glob(f"{res}/b3/rows.w*.jsonl")):
    for line in open(f):
        try: r = json.loads(line)
        except ValueError: continue
        b = ((r.get("b3") or {}).get("proviso") or {})
        if r.get("status") != "ok" or not r.get("reproduced") or not b or b.get("all_broken_selected"):
            continue
        A = r.get("A") or {}
        missed = ((A.get("tools") or {}).get("proviso") or {}).get("missed") or []
        incl = "counted" if (r.get("inclusion") or {}).get("included") else "not counted (inclusion rule)"
        key = (f"b3 {r['id']} A: ValueRTS v2.5.1 did not select every broken test ({len(missed)} of "
               f"{len(A.get('failing') or [])} missed; {incl}; collect_failure {r.get('collect_failure')})")
        if key not in seen:
            print(json.dumps({"key": key, "kind": "b3", "project": r.get("repo"), "pair": r["id"], "sc": "A",
                              "test": (missed or ["?"])[0]}))
PY
  projects=""
  while read -r line; do
    [ -z "$line" ] && continue
    key=$(echo "$line" | python3 -c "import json,sys;print(json.load(sys.stdin)['key'])")
    grep -qxF "$key" $SEEN && continue
    echo "$key" >> $SEEN
    echo "$(date -u +%FT%TZ) V25 MISS: $key (ValueRTS v2.5.1)" >> $HOME/proviso-logs/overnight.log
    eval "$(echo "$line" | python3 -c "import json,sys,shlex;d=json.load(sys.stdin);print(' '.join(f'{k}={shlex.quote(str(v))}' for k,v in d.items() if k!='key'))")"
    [ "$kind" = b1 ] || continue
    py=$(pyof $project); envs="NAMERTS_DEPS=$W/nr-deps-3.13"; [ -n "$rows" ] && envs="$envs DIAG_ROWS=$rows DIAG_MAP=$map"
    u side-diag-$pair $WT "PROVISO_TAG=proviso-v2.5.1 $envs" $py research/v2/diag_miss.py run $project $pair $sc "$test"
    u side-diag232-$pair $DEV "$envs" $py research/v2/diag_miss.py v232 $project $pair $sc "$test"
    projects="$projects $project"
  done < $HOME/proviso-logs/misswatch.new
  for p in $(echo $projects | tr ' ' '\n' | sort -u); do
    (cd $WT && PROVISO_WORK=$W RESCORE_RESULTS=$RES $(pyof $p) research/v2/diag_miss.py write $p >> $HOME/proviso-logs/diag.log 2>&1)
    f=research/v2/results/b1/MISS_DIAGNOSIS_${p^^}.md
    (cd $DEV && git add -- $f && { git diff --cached --quiet -- $f || $G commit -q -m "MISS_DIAGNOSIS_${p^^}.md: new ValueRTS v2.5.1 miss diagnosed" -- $f; } && GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap')
  done
  sleep 600
done
