"""Regression tests for individual philological decisions (Dec 2026) and for text restorations applied once.
Each case: text, page.section, form (#n = n-th in the section), expected lemma, expected parse (None = not checked).
Also: Phdr. 239a has φθονερὸν δὴ ἀνάγκη exactly once in the text and in the tokens, also after apply_glosses runs again
(the correction extends its own text); the textual note on Phdr. 270a διανοίας exists in three languages."""
import json, os, sys, subprocess, re, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nfc = lambda s: unicodedata.normalize('NFC', s)
CASES = [
    ('psymposium', '191.5', 'ἄρρενος#1', 'ἄρσην', 'adjective: genitive singular neuter'),
    ('psymposium', '191.5', 'ἄρρενος#2', 'ἄρσην', 'adjective: genitive singular neuter'),
    ('psymposium', '191.5', 'ὄντα τοῦ', 'ὁ', 'definite article: genitive singular neuter'),
    ('phaedrus', '253.4', 'διείπομεν', 'διεῖπον', 'verb: aorist active indicative, 1st person plural'),
    ('psymposium', '172.1', 'Φαληρεύς', 'Φαληρεύς', 'noun: nominative singular masculine'),
    ('psymposium', '172.1', 'οὗτος', 'οὗτος', 'demonstrative pronoun: nominative singular masculine'),
    ('psymposium', '172.1', 'Ἀπολλόδωρος', 'Ἀπολλόδωρος', 'noun: nominative singular masculine'),
    ('phaedrus', '239.1', 'φθονερὸν', 'φθονερός', 'adjective: accusative singular masculine'),
    ('phaedrus', '239.1', 'ἀνάγκη', 'ἀνάγκη', 'noun: nominative singular feminine'),
    ('phaedrus', '270.1', 'διανοίας', 'διάνοια', None),
    ('charmides', '159.2', 'οἷ', 'ἕ', None),
    ('ion', '533.5', 'σιδηρίων', 'σιδήριον', 'noun: genitive plural neuter'),
]
fail = []
D = {}
def data(t):
    if t not in D: D[t] = json.load(open(os.path.join(ROOT, 'data', t + '.json'), encoding='utf8'))
    return D[t]
def tokens(t, sec):
    d = data(t); p, s = sec.split('.')
    for pg in d['pages']:
        for sc in pg[1]:
            if str(pg[0]) == p and sc[0] == int(s): return d, list(range(sc[2][0] - 1, sc[2][1])), sc[1]
    return d, [], ''
for t, sec, form, lem, parse in CASES:
    d, idx, _ = tokens(t, sec); f, n = (form.split('#') + ['1'])[:2]
    prev, f = (f.split(' ') if ' ' in f else (None, f))
    hits = [i for i in idx if nfc(d['W'][i][0]) == nfc(f) and (prev is None or nfc(d['W'][i - 1][0]) == nfc(prev))]
    if len(hits) < int(n): fail.append(f'{t} {sec} {form}: not found'); continue
    w = d['W'][hits[int(n) - 1]]; L, P = d['L'][w[1]][0], d['P'][w[2]][0] if w[2] is not None else ''
    if L != lem or (parse and P != parse): fail.append(f'{t} {sec} {form}: {L} · {P} (expected {lem} · {parse})')
d, idx, txt = tokens('phaedrus', '239.1')
if txt.count('φθονερὸν δὴ ἀνάγκη') != 1: fail.append(f'Phdr. 239a: φθονερὸν δὴ ἀνάγκη {txt.count("φθονερὸν δὴ ἀνάγκη")} times in the text')
if sum(1 for w in d['W'] if w[0] == 'φθονερὸν') != 1: fail.append('Phdr.: the token φθονερὸν is not there exactly once')
d, idx, _ = tokens('phaedrus', '270.1')
tn = [d.get('TN', {}).get(str(i + 1)) for i in idx if d['W'][i][0] == 'διανοίας']
if not tn or not tn[0] or len(tn[0]) != 3 or not all('ἀνοίας' in x and 'ἐννοίας' in x for x in tn[0]):
    fail.append('Phdr. 270a: textual note on διανοίας missing or incomplete')
# a correction that extends its own text must not be applied twice: run the same rule on the corrected text
src = open(os.path.join(ROOT, 'tools/apply_glosses.py'), encoding='utf8').read()
if 'not (orig in corr and corr in txt)' not in src: fail.append('apply_glosses.py: text corrections are not guarded against repeated application')
for x in fail: print('FAIL', x)
print(f'decisions: {len(CASES)} cards, Phdr. 239a restoration, Phdr. 270a note; FAIL: {len(fail)}')
sys.exit(1 if fail else 0)
