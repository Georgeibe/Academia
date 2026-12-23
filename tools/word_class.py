"""Words of one class (tools/word_class.tsv): the rule for apply_glosses.py and the test. wrong(d) -> (token, class it must have)."""
import os, unicodedata
_n = lambda w: unicodedata.normalize('NFC', unicodedata.normalize('NFD', w.strip(',.·;—()[]⟨⟩«»').lower()).replace('\u0300', '\u0301'))
RULES, JOINS = {}, set()
for _l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'word_class.tsv'), encoding='utf8'):
    if _l[0] == '=': JOINS.add(tuple(_n(x) for x in _l[1:].split('|')[0].split()))
    elif _l.strip() and _l[0] != '#':
        _w, _c, _b, _ = _l.rstrip('\n').split('|')
        for _x in _w.split(): RULES[_n(_x)] = (_c, set(_b.split()))
TE = {_n(x) for x in ('τε', 'τέ', 'τ’', 'θ’')}
def able(d, i):
    """τε of οἷός τε "able, possible": after a form of οἷος, except where it joins (the lines with = of word_class.tsv: οἷός τε and the next word)"""
    W, L = d['W'], d['L']
    return _n(W[i][0]) in TE and i > 0 and W[i - 1][1] is not None and L[W[i - 1][1]][0] == 'οἷος' and tuple(_n(x[0]) for x in W[i - 1:i + 2]) not in JOINS
def wrong(d):
    for i, w in enumerate(d['W']):
        r = RULES.get(_n(w[0])) if w[2] is not None else None
        if not r: continue
        c = d['P'][w[2]][0]
        if able(d, i):
            if c != 'particle': yield i, 'particle'
        elif c in r[1]: yield i, r[0]
