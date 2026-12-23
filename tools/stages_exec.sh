#!/bin/bash
# Runs the stages the gate names as STALE or FAIL, works side by side, the stages of one work in order.
#   bash tools/stages_exec.sh [PROCESSES]          the list comes from stages.py gate
#   bash tools/stages_exec.sh [PROCESSES] LIST     LIST: lines "work stage"
# It decides nothing and records nothing. A06 of several works may run side by side: lemming_six.py locks its cache.
cd "$(dirname "$0")/.." || exit 2
N=${1:-2}; L=$(mktemp); export L
if [ -n "$2" ]; then grep -E '^[a-z]+ A[01][0-9]' "$2" > "$L"
else G=$(python3 tools/stages.py gate 2>&1); echo "$G" | grep -qE '^(PUBLICATION BLOCKED by the stage gate|stage gate: ok)' || { echo "the gate broke off:"; echo "$G" | tail -5; exit 2; }
     echo "$G" | grep -E '^ +[a-z]+ A[01][0-9] .*: (STALE|NOT_STARTED|FAIL)' | awk '{print $1,$2}' > "$L"; fi
[ -s "$L" ] || { echo "no stage to run"; exit 0; }
one() { grep "^$1 " "$L" | while read -r w s; do
  case $s in A04|A07|A09|A10|A11) c=run;; *) c=exec;; esac
  r=$(python3 tools/stages.py $c "$w" "$s" 2>&1 | tail -1)
  echo "$w $s: ${r:0:250}"; done; }
export -f one
cut -d' ' -f1 "$L" | sort -u | xargs -P "$N" -I{} bash -c 'one {}' | tee "$L.out"
grep -qvE 'PASS|IN_PROGRESS|items not decided' "$L.out"; R=$?       # a stage that failed or broke off: exit 1
rm -f "$L" "$L.out"; [ $R = 1 ]
