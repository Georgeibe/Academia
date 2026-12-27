#!/usr/bin/env python3
"""Verbs whose active and middle are two dictionary words (διαλέγω "sort", διαλέγομαι "converse"): what each form MEANS, read place by place, apart from what its form is called (διελέχθην is an aorist passive in form and means "conversed").
tools/voice_uses.tsv has one line for each form in the texts, made from the kept answers of two readers (tools/stages/voice_uses, strict intake of tools/echo_uses.py). tools/voice_heads.tsv has the headwords; from both: data/voice.json, read by js/app.js and tools/build_lexicon.py.
Codes of the readers: C converse, D dialectic (both the deponent) · S sort (the active word) · V true passive · X something else. A place where the meaning is not that of its voice stops this program: then a list of exceptions is needed, not a silent choice.
usage: voice_uses.py [--write]      exit 1 on a fault"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import echo_uses as e, infinitives as inf
HERE = os.path.join(e.R, 'tools', 'stages', 'voice_uses'); FILE = os.path.join(e.R, 'tools', 'voice_uses.tsv'); HEADS = os.path.join(e.R, 'tools', 'voice_heads.tsv'); OUT = os.path.join(e.R, 'data', 'voice.json')
STUDY = [f'cherny-{k}' for k in (1, 2, 3)] + ['kuehner', 'rouse', 'white', 'yanzina']; TEXTS = e.TEXTS + STUDY; CODES = {'C': 'm', 'D': 'm', 'S': 'a', 'V': None, 'X': None}
HEAD = '''# διαλέγω / διαλέγομαι, every form in the texts: which of the two words it is. Two AI readers apart; no person has checked it. Written by tools/voice_uses.py --write, never by hand.
# lemma<TAB>text<TAB>section<TAB>form (FORM#n)<TAB>word: a active, m deponent<TAB>codes of the two readers<TAB>note
'''
def rows(f): return [l.rstrip('\n').split('\t') for l in open(f, encoding='utf8') if l.strip() and l[0] != '#']
def heads():
    H = collections.defaultdict(dict)
    for r in rows(HEADS):
        if len(r) != 7 or not all(r) or r[1] not in 'am' or r[1] in H[r[0]]: raise SystemExit(f'voice_heads.tsv: {r[:3]}')
        H[r[0]][r[1]] = r[2:6]
    return dict(H)
def voice(parse):
    """the word the parse stands for: \\bactive\\b does not find 'passive'"""
    return 'a' if re.search(r'\bactive\b', parse) else 'm' if re.search('middle|passive', parse) else None
def answers():
    out = ({}, {}); now, bad = e.kept(HERE)
    for f in sorted(now):
        m = re.fullmatch(r'r([12])p\d\.ans\.tsv', f)
        if m: bad += e.take(f, HERE, CODES, out[int(m[1]) - 1])
    return out, bad
SHEETS = {}
def places(t, d, H):
    if (t, id(d)) not in SHEETS: SHEETS[t, id(d)] = (d, e.sheet(t, d, lambda j: d['L'][d['W'][j][1]][0] in H, True, 45, 12))
    return SHEETS[t, id(d)][1]
def made(D, A, H):
    bad, out, ids = [], [], set()
    for t, d in D.items():
        W, S = d['W'], inf.sections(d)
        for i, a, j, line in places(t, d, H):
            ids.add(i); x, y = A[0].get(i), A[1].get(i); s = i[len(t) + 1:].rsplit('.', 1)[0]; size = max(map(int, re.findall(r'/(\d+)', line)))
            if not x or not y: bad.append(('not read by two', i)); continue
            odd = [('unusable answer', i, w) for w in (e.fault(q, CODES) for q in (x, y)) if w] or [('a word that is not there', i, c) for q in (x, y) if q[1] != '-' for c in q[1].split(',') for n, _, f in [c.partition(':')] if int(n) > size or W[a + int(n) - 1][0] != f]
            if odd: bad += odd; continue
            k, v = {CODES[q[0]] for q in (x, y)}, voice(d['P'][W[j][2]][0])
            if len(k) != 1 or None in k: bad.append(('the readers differ, or it is neither word: read it again', i, x[0], y[0])); continue
            if k != {v}: bad.append(('meaning and voice part here: an exception is needed', i, *k, v)); continue
            out.append([d['L'][W[j][1]][0], t, s, inf.spot(d, s, [j]), v, x[0] + y[0], next((q[3] for q in (x, y) if q[3]), '')])
    return out, bad + [('an answer for no place', i) for i in (A[0].keys() | A[1].keys()) - ids]
def check(have, D, A, H):
    want, bad = made(D, A, H); a, b = {tuple(r) for r in have}, {tuple(r) for r in want}
    return bad + [('not what the readers say', *r) for r in sorted(a - b)] + [('missing', *r) for r in sorted(b - a)] + ([('twice',)] if len(have) != len(a) else [])
if __name__ == '__main__':
    D = {t: inf.data(t) for t in TEXTS}; H = heads(); A, b = answers()
    if '--write' in sys.argv:
        R, w = made(D, A, H); [print(*x) for x in b + w]
        if b or w: sys.exit(1)
        open(FILE, 'w', encoding='utf8').write(HEAD + '\n'.join('\t'.join(r) for r in R) + '\n'); open(OUT, 'w', encoding='utf8').write(json.dumps(H, ensure_ascii=False, separators=(',', ':')))
    R = rows(FILE); b += check(R, D, A, H)
    if json.load(open(OUT, encoding='utf8')) != H: b.append(('data/voice.json is not made from tools/voice_heads.tsv',))
    [print(*x) for x in b]; print(len(R), 'forms;', dict(collections.Counter((r[0], r[4]) for r in R)), '; wrong:', len(b)); sys.exit(1 if b else 0)
