#!/bin/bash
# lanes/wp_gate.sh (user, 2026-12-21): the round-2 replay starts after the 18-pair cache check. Every 60 s: the rows of the
# PC and of the cloud; when all 18 projects have passed (four files byte-identical, no step left to the first selection,
# selection equal; a file may differ only in entries in which v2.6.1 differs from itself between its own takes: counted
# apart in PAIRS.md) ~/cloud-queue/wr2.go is made on the cloud and B1 pylint's replay runs here; a pair that fails holds
# the gate and is logged. Log ~/proviso-logs/wp_gate.log
V=$HOME/proviso-dev/research/v2; L=$HOME/proviso-logs/wp_gate.log; PY=$HOME/proviso-work/venv-v26/bin/python; said=
while true; do
  mkdir -p /tmp/wpgate; rm -f /tmp/wpgate/c
  ssh -o BatchMode=yes -o ConnectTimeout=20 cloud 'cat ~/proviso-dev/research/v2/results/cloud/warm_pairs2/*/pairs.jsonl; true' > /tmp/wpgate/c 2>/dev/null
  r=$($PY - $V/results/warm_base2/pairs.jsonl /tmp/wpgate/c <<'P'
import json, sys
ok, bad = set(), set()
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l); s = r["first_selection"]
        good = len(r["files"]) == 4 and all(x["identical"] or x["present"] and x["v261_differs_from_itself"] and not x["only_with_warmed"] for x in r["files"].values()) and r["selection_equal"] and \
            not (s["base_samples"] or s["import_passes"] or s["analyses"])
        (ok if good else bad).add(r["project"])
print("GO" if len(ok) == 18 and not bad else "WAIT", len(ok), "passed; failed:", ",".join(sorted(bad)) or "none")
P
)
  [ "$r" != "$said" ] && { echo "$(date -u +%FT%TZ) wp_gate: $r" >> $L; said=$r; }
  case $r in GO*) ssh -o BatchMode=yes cloud 'touch ~/cloud-queue/wr2.go' && break ;; esac
  sleep 60
done
cd $V; systemd-run --user --quiet --collect --slice=app.slice --unit=side-wr2-pylint -p MemoryMax=8G -p Nice=10 -p LimitNOFILE=65536 -p WorkingDirectory=$V \
  -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -E WB_ROUND=2 -E WB_TREE=wr2-pylint -E WARM_SRC=$HOME/proviso-warm/src \
  -E V26E_TEST_OUT=$HOME/proviso-work/v2/warm_base2/pylint bash -c "$PY -u warm_replay.py b1 pylint >> $HOME/proviso-logs/wr2_pylint.log 2>&1; echo \$(date -u +%FT%TZ) wp_gate: pylint replay exit \$? >> $L"
echo "$(date -u +%FT%TZ) wp_gate: REPORT 18 pairs passed; the replay started on the cloud, B1 pylint on the PC" >> $L
