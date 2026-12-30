#!/bin/bash
# Regression tests: run before every publish (tools/publish.sh calls this).
# usage: tools/check.sh [--no-browser]     exit 0 = everything ran and passed; 1 = a failure; 3 = something could not run
# ANAGNOSIS_CHECK_REPORT=FILE: one line per check there (name, passed / FAILED / not run / partly run, reason, command, exit code, begin,
# seconds) and a last line "#state", the state of all files before and after (stages.py state). `stages.py gate --checks FILE` compares it
# with the tests that are required and the commit to be published: a test that is only named here, or skipped, proves nothing.
cd "$(dirname "$0")/.." || exit 1
TMP=$(mktemp); REP=${ANAGNOSIS_CHECK_REPORT:-$(mktemp)}; : > "$REP"; rc=0; skipped=0; STATE=$(python3 tools/stages.py state 2> /dev/null | tail -1)
trap 'rm -f "$TMP"; [ -n "$ANAGNOSIS_CHECK_REPORT" ] || rm -f "$REP"' EXIT
# t NAME LINES COMMAND…: run, show the last LINES of the output (0 = all). A check that could not run is not a pass: a line "SKIP…"
# anywhere in the output (also above the lines shown) makes the whole run incomplete, and publish.sh refuses it. Exit code 2 without such a line is a
# failure: python gives it for a script that is not there.
t() {
  local name=$1 n=$2; shift 2; echo "== $name"; local at=$(date '+%F %T') s0=$SECONDS; env -u ANAGNOSIS_CHECK_REPORT "$@" > "$TMP" 2>&1; local c=$? skip; skip=$(grep '^SKIP' "$TMP")
  if [ "$n" = 0 ]; then cat "$TMP"; else [ -n "$skip" ] && ! tail -"$n" "$TMP" | grep -q '^SKIP' && echo "$skip"; tail -"$n" "$TMP"; fi
  local s=passed why=
  if [ $c = 2 ] && [ -n "$skip" ]; then s='not run'; why=$skip; skipped=1
  elif [ $c != 0 ]; then s=FAILED; why="exit code $c"; rc=1
  elif [ -n "$skip" ]; then s='partly run'; why=$skip; skipped=1; fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$name" "$s" "$(echo "$why" | sed 's/^SKIP[A-Z]*: *//' | tr '\t\n' ' ;' | sed 's/;$//')" "$*" "$c" "$at" "$((SECONDS - s0))" >> "$REP"
}
t "tools and sources the checks need" 0 python3 tools/sources.py env
t "data structure" 0                    python3 tools/test_data.py
t "start page: icons, subjects, extents" 0 python3 tools/test_library.py
t "section text against word list" 0    python3 tools/test_text_tokens.py
t "word cards: known error classes" 0   python3 tools/test_corpus.py
t "translations: text and completeness" 12 python3 tools/tr_check.py
t "morphology comparison" 6             python3 tools/test_lemming_six.py
t "ledger of checks" 8                  python3 tools/checks.py --check
t "text base, other texts" 6            python3 tools/test_integrity.py
t "register of printed pages" 6         python3 tools/print_register.py --check
t "cards: classes of the full reading" 0 python3 tools/test_cards.py
t "reading of cards: sheets, answers, states" 0 python3 tools/test_card_read.py
t "reading of translations: answers, earlier proof" 0 python3 tools/test_tr_read.py
t "answers of agents: form and completeness" 0 python3 tools/test_packets.py
t "joining of branches" 0                python3 tools/join_data.py --test
t "decisions" 8                         python3 tools/test_decisions.py
t "verb tables: generator" 1            python3 tools/verbs/test_gen.py
t "verb tables: hand corrections" 0     python3 tools/verbs/apply_hand.py --check
t "verb tables against Lemming" 1       python3 tools/eval/verbs_vs_lemming.py /tmp/verbs_vs_lemming.tsv
t "tables against cards" 0             python3 tools/test_table_check.py
t "degrees of comparison" 0            python3 tools/test_degrees.py
t "verbal adjectives in -τέος" 0        python3 tools/test_verbal_adjectives.py
t "infinitives: register and marks" 0      python3 tools/test_infinitives.py
t "uses of ἔχω: register and expressions" 0 python3 tools/test_echo_uses.py
t "ἐπί against, οἴχομαι with participle: registers and marks" 0 python3 tools/test_read_uses.py
t "adverbs in the lexicon" 0             python3 tools/test_adverbs.py
t "διαλέγω, διαλέγομαι: two words" 0      python3 tools/test_voice_uses.py
t "senses chosen by place" 0             python3 tools/test_senses.py
t "headwords: articles and variants" 0      python3 tools/dict_links.py --check
t "expressions settled in the sentence" 0   python3 tools/test_idiom_uses.py
t "sheets for readers and auditors" 0     python3 tools/test_sheet_guard.py
t "verb forms of the texts against their paradigms" 0 python3 tools/test_verb_forms.py
t "cells marked in the verb tables" 0      python3 tools/test_verb_marks.py
t "other analyses" 0                    python3 tools/test_alt_forms.py
t "tool fixes" 0                        python3 tools/test_fixes.py
t "comparisons for Xenophon" 0          python3 tools/test_xenophon.py
t "stage gate: its own tests" 4         python3 tools/test_stages.py
t "reference books: access and places read" 0 python3 tools/test_refbooks.py
t "dictionary page: additional entries, search" 0 python3 tools/test_lexicon.py
t "marks and members: rules a program can see" 0 python3 tools/test_marks_rules.py
t "words of two classes: every place as decided" 0 python3 tools/test_word_class.py
t "genitives with ἄξιος, αἴτιος and of comparison: as decided" 0 python3 tools/test_genitives.py
t "sources" 0                           python3 tools/test_sources.py
t "provenance" 3                        python3 tools/test_provenance.py
t "participles" 4                       python3 tools/test_ptc.py
t "vase painting: steps of the Sophist" 1 python3 tools/vase/sophist_steps.py --check
t "vase painting: steps of the Meno" 1 python3 tools/vase/meno_steps.py --check
t "vase painting: files and stamp of the site" 0 python3 tools/test_vase.py
t "syntax handouts" 3                   python3 tools/test_handouts.py
if [ "$1" = "--no-browser" ]; then echo "SKIPPED: browser test (--no-browser)"; printf 'browser\tnot run\t--no-browser\tpython3 tools/test_browser.py\t\t\t0\n' >> "$REP"; skipped=1
else t "browser" 0 python3 tools/test_browser.py; fi
printf '#state\t%s\t%s\t%s\n' "$STATE" "$(python3 tools/stages.py state 2> /dev/null | tail -1)" "$(date '+%F %T')" >> "$REP"
echo; echo "checks: $(grep -c "	passed	" "$REP") passed, $(grep -c "	FAILED	" "$REP") failed, $(grep -c "	partly run	" "$REP") partly run, $(grep -c "	not run	" "$REP") not run"
if [ $rc != 0 ]; then echo "CHECKS FAILED"; grep "	FAILED	" "$REP"; exit 1; fi
if [ $skipped != 0 ]; then echo "CHECKS INCOMPLETE: not run (this is not a pass):"; grep "	\(partly run\|not run\)	" "$REP"; exit 3; fi
echo "ALL CHECKS PASSED"
