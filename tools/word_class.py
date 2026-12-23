"""Words of one class (tools/word_class.tsv): the rule for apply_glosses.py and the test. wrong(d) -> (token, class it must have)."""
import os, unicodedata
_n = lambda w: unicodedata.normalize('NFC', unicodedata.normalize('NFD', w.strip(',.·;—()[]⟨⟩«»').lower()).replace('\u0300', '\u0301'))
RULES = {}
for _l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'word_class.tsv'), encoding='utf8'):
    if _l.strip() and _l[0] != '#':
        _w, _c, _b, _ = _l.rstrip('\n').split('|')
        for _x in _w.split(): RULES[_n(_x)] = (_c, set(_b.split()))
def wrong(d):
    for i, w in enumerate(d['W']):
        r = RULES.get(_n(w[0]))
        if r and w[2] is not None and d['P'][w[2]][0] in r[1]: yield i, r[0]
