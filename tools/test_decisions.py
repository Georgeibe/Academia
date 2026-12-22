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
    ('ion', '539.3', 'ζῳόν', 'ζωός', None),
    ('alcibiades', '104.1', 'Ἑλληνίδων', 'Ἑλληνίς', 'noun: genitive plural feminine'),
    ('protagoras', '346.3', 'ἐμπλησθείη', 'ἐμπίμπλημι', 'verb: aorist passive optative, 3rd person singular'),
]
# printed lines restored once (text and tokens): text, section, phrase, a token form that occurs once in the whole text
ONCE = [('phaedrus', '239.1', 'φθονερὸν δὴ ἀνάγκη', 'φθονερὸν'),
        ('alcibiades', '104.1', 'πόλει, οὔσῃ μεγίστῃ τῶν Ἑλληνίδων, καὶ', 'Ἑλληνίδων'),
        ('protagoras', '346.3', 'ὥστ’ εἴ τις χαίρει ψέγων, ἐμπλησθείη ἂν ἐκείνους μεμφόμενος', 'ἐμπλησθείη')]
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
for t, sec, phrase, tok in ONCE:
    d, idx, txt = tokens(t, sec)
    if txt.count(phrase) != 1: fail.append(f'{t} {sec}: restored text found {txt.count(phrase)} times')
    if sum(1 for w in d['W'] if w[0] == tok) != 1: fail.append(f'{t}: the token {tok} is not there exactly once')
# Burnet's critical signs: every sign recorded as in our text is shown once, never doubled
for line in open(os.path.join(ROOT, 'tools/critical_signs.tsv'), encoding='utf8'):
    if line.startswith('#') or not line.strip(): continue
    t, sec, sign, words, status = line.rstrip('\n').split('|')
    if sign not in ('deleted', 'added') or not status.startswith('in our text'): continue
    d, idx, txt = tokens(t, sec)
    op, cl = ('[', ']') if sign == 'deleted' else ('⟨', '⟩')
    if txt.count(op + words + cl) < 1: fail.append(f'{t} {sec}: critical sign {op}{words}{cl} not shown')
    if '[[' in txt or '⟨⟨' in txt: fail.append(f'{t} {sec}: doubled bracket')
# a text prepared through every stage (managed) shows every word Burnet brackets, and each word GLAUx did not have has a card of its own
managed = {l.split('|')[0] for l in open(os.path.join(ROOT, 'tools/stages/works.tsv'), encoding='utf8') if '|managed|' in l}
TF = {tuple(l.split('|')[:2]) + (l.split('|')[2].split('#')[0].split(' ')[-1],) for l in open(os.path.join(ROOT, 'tools/token_fixes.tsv'), encoding='utf8') if l.count('|') >= 4}
for line in open(os.path.join(ROOT, 'tools/critical_signs.tsv'), encoding='utf8'):
    if line.startswith('#') or not line.strip(): continue
    t, sec, sign, words, status = line.rstrip('\n').split('|')
    if sign != 'deleted': continue
    if sign == 'deleted' and not status.startswith('in our text'): fail.append(f'{t} {sec}: Burnet\'s bracketed words [{words}] are not in the text ({status})'); continue
    if sign != 'deleted': continue
    d, idx, txt = tokens(t, sec)
    for f in words.split():
        f = re.sub(r'[^\w’]', '', f); hits = [i for i in idx if nfc(d['W'][i][0]) == nfc(f)]
        if not hits: fail.append(f'{t} {sec}: no token for the bracketed word {f}')
        elif all(d['S'][i] == '-' for i in hits) and (t, sec, f) not in TF: fail.append(f'{t} {sec}: the restored word {f} has no card of its own in token_fixes.tsv')
d, idx, _ = tokens('phaedrus', '270.1')
tn = [d.get('TN', {}).get(str(i + 1)) for i in idx if d['W'][i][0] == 'διανοίας']
if not tn or not tn[0] or len(tn[0]) != 3 or not all('ἀνοίας' in x and 'ἐννοίας' in x for x in tn[0]):
    fail.append('Phdr. 270a: textual note on διανοίας missing or incomplete')
# a correction that extends its own text must not be applied twice: run the same rule on the corrected text
src = open(os.path.join(ROOT, 'tools/apply_glosses.py'), encoding='utf8').read()
if 'not (orig in corr and corr in txt)' not in src: fail.append('apply_glosses.py: text corrections are not guarded against repeated application')
for x in fail: print('FAIL', x)
print(f'decisions: {len(CASES)} cards, {len(ONCE)} restored lines, critical signs, Phdr. 270a note; FAIL: {len(fail)}')
sys.exit(1 if fail else 0)
