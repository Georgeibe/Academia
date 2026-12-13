#!/bin/bash
# Regression tests: run before every publish (tools/publish.sh calls this).
# usage: tools/check.sh [--no-browser]
cd "$(dirname "$0")/.." || exit 1
rc=0
echo "== data structure";   python3 tools/test_data.py     || rc=1
echo "== word cards";       python3 tools/test_corpus.py   || rc=1
echo "== participles";      python3 tools/test_ptc.py | tail -4; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
echo "== syntax handouts";  python3 tools/test_handouts.py | tail -3; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
if [ "$1" != "--no-browser" ]; then
  echo "== browser"
  python3 tools/test_browser.py; b=$?
  if [ $b = 2 ]; then echo "(browser test skipped)"; elif [ $b != 0 ]; then rc=1; fi
fi
[ $rc = 0 ] && echo "ALL CHECKS PASSED" || echo "CHECKS FAILED"
exit $rc
