#!/bin/bash
# Regression tests: run before every publish (tools/publish.sh calls this).
# usage: tools/check.sh [--no-browser]
cd "$(dirname "$0")/.." || exit 1
rc=0
echo "== data structure";   python3 tools/test_data.py     || rc=1
echo "== word cards";       python3 tools/test_corpus.py   || rc=1
echo "== translations";     python3 tools/tr_check.py | tail -12; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
echo "== morphology check"; python3 tools/test_lemming_six.py | tail -6; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
echo "== ledger, text base, other texts"; python3 tools/checks.py --check | tail -8; [ "${PIPESTATUS[0]}" = 0 ] || rc=1; python3 tools/test_integrity.py | tail -6; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
echo "== decisions";       python3 tools/test_decisions.py | tail -8; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
echo "== verb tables";      python3 tools/verbs/test_gen.py | tail -1; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
python3 tools/verbs/apply_hand.py --check || rc=1
echo "== other analyses";  python3 tools/test_alt_forms.py || rc=1
echo "== tool fixes";      python3 tools/test_fixes.py || rc=1
echo "== stage gate";      python3 tools/test_stages.py | tail -4; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
echo "== provenance";       python3 tools/test_provenance.py | tail -3; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
python3 tools/eval/verbs_vs_lemming.py /tmp/verbs_vs_lemming.tsv 2>&1 | tail -1; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
echo "== participles";      python3 tools/test_ptc.py | tail -4; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
echo "== syntax handouts";  python3 tools/test_handouts.py | tail -3; [ "${PIPESTATUS[0]}" = 0 ] || rc=1
for t in text_tokens print_compare prose_compare tr_anchor; do echo "== $t"; python3 tools/test_$t.py | tail -6; [ "${PIPESTATUS[0]}" = 0 ] || rc=1; done   # tools/test_text_tokens.py tools/test_print_compare.py tools/test_prose_compare.py tools/test_tr_anchor.py
if [ "$1" != "--no-browser" ]; then
  echo "== browser"
  python3 tools/test_browser.py; b=$?
  if [ $b = 2 ]; then echo "(browser test skipped)"; elif [ $b != 0 ]; then rc=1; fi
fi
[ $rc = 0 ] && echo "ALL CHECKS PASSED" || echo "CHECKS FAILED"
exit $rc
