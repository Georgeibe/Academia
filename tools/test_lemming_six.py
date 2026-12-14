"""Targeted tests for the Lemming/Morpheus comparison of the six dialogues (Dec 2026).
1. coverage: tools/eval/lemming_six_coverage.tsv (written by lemming_six_flag.py) has every token of each dialogue
   (data/<text>.json W) — tokens GLAUx alignment misses are compared too;
2. the strict comparison: a missing feature is not a confirmation, part of speech and degree count, a different lemma
   is not accepted because the morphology matches, explicit conventions are, Morpheus pronoun stems ('indeclform') are
   nominal;
3. lemming_six.py writes candidate lists in full (no [:300] truncation)."""
import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'eval'))
import lemming_six_flag as F
fail = []
cov = {l.split('\t')[0]: l.split('\t') for l in open(os.path.join(ROOT, 'tools/eval/lemming_six_coverage.tsv'), encoding='utf8').read().splitlines()[1:]}
for t in F.TEXTS:
    n = len(json.load(open(os.path.join(ROOT, 'data', t + '.json'), encoding='utf8'))['W'])
    if t not in cov or int(cov[t][1]) != n: fail.append(f'coverage {t}: compared {cov.get(t, ["", "0"])[1]} of {n} tokens')
def row(form, lem, parse, lemming='', morpheus=''):
    return dict(form=form, a_lem=lem, a_parse=parse, lemming=lemming, morpheus=morpheus)
cases = [
    (row('λόγον', 'λόγος', 'noun: accusative singular masculine', 'λόγος n-s---ma-'), 'agree'),
    (row('λόγον', 'λόγος', 'noun: accusative singular masculine', 'λόγος n-s----a-'), 'morph'),          # gender missing in the tool
    (row('λόγον', 'λόγος', 'noun: accusative singular', 'λόγος n-s---ma-'), 'morph'),                    # gender missing on the site
    (row('σιδηρίων', 'σιδήριος', 'adjective: genitive plural neuter', 'σιδήριον n-p---ng-'), 'lemma'),  # other lemma, same morphology
    (row('βελτίων', 'ἀγαθός', 'adjective: nominative singular masculine (comparative)', 'βελτίων a-s---mn-'), 'agree'),
    (row('βελτίων', 'ἀγαθός', 'adjective: nominative singular masculine', 'βελτίων a-s---mn-'), 'degree'),
    (row('καλόν', 'καλός', 'adjective: accusative singular masculine', 'καλός v-s---ma-'), 'pos'),
    (row('τοῦτο', 'οὗτος', 'demonstrative pronoun: nominative singular neuter', '', 'ουτοσ: neut nom/voc/acc sg indeclform pron_adj1'), 'agree'),
    (row('τοῦ', 'ὁ', 'definite article: genitive singular masculine', 'ὁ p-s---mg-'), 'agree'),
    (row('ξύλον', 'ξύλον', 'noun: nominative singular neuter'), 'unknown'),
]
for r, want in cases:
    got = F.verdict(r)[0]
    if got != want: fail.append(f'verdict {r["form"]} {r["a_parse"]} / {r["lemming"] or r["morpheus"]}: {got}, expected {want}')
src = open(os.path.join(ROOT, 'tools/eval/lemming_six.py'), encoding='utf8').read()
if '[:300]' in src: fail.append('lemming_six.py truncates candidate lists')
if 'no_glaux' not in src: fail.append('lemming_six.py does not keep tokens without a GLAUx analysis')
for x in fail: print('FAIL', x)
print(f'Lemming/Morpheus comparison: coverage of {len(F.TEXTS)} texts, {len(cases)} comparison cases; FAIL: {len(fail)}')
sys.exit(1 if fail else 0)
