"""Targeted tests: a token_fixes line marks as checked (Q 'i') exactly the tokens apply_glosses.py corrected.
usage: python3 tools/test_provenance.py"""
import os, sys, json, unicodedata as U
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from token_select import token_hits
fails = []
# 1. the selector on a made-up section: plain form, '#n', previous word
d = {'pages': [[1, [[2, '', [1, 6]]]]], 'W': [['ἐστιν'], ['τὸ'], ['καὶ'], ['τὸ'], ['ἐστιν'], ['τὸ']]}
for form, want in (('τὸ', [1, 3, 5]), ('τὸ#2', [3]), ('τὸ#3', [5]), ('ἐστιν τὸ', [1, 5]), ('ἐστιν τὸ#2', [5]), ('τὸ#4', []), ('οὐ', [])):
    got = token_hits(d, '1.2', form)
    if got != want: fails.append(f'selector {form!r}: {got} instead of {want}')
if token_hits(d, '9.9', 'τὸ'): fails.append('selector: unknown section matched')
# 2. the published data: a line with '#n' or a previous word gives 'i' to its token only
REV = {l.split('|')[0] for l in open(os.path.join(here, 'review_log.tsv'), encoding='utf8') if l.strip() and not l.startswith('#')}
lines = [l.rstrip('\n').split('|') for l in open(os.path.join(here, 'token_fixes.tsv'), encoding='utf8') if l.strip() and not l.startswith('#')]
plain_tok = {}
for x in lines:
    if '#' not in x[2] and ' ' not in x[2]: plain_tok.setdefault((x[0], x[1], U.normalize('NFC', x[2])), True)
cache = {}; n = 0
for t, sec, form, *_ in lines:
    if ('#' not in form and ' ' not in form) or t in REV: continue
    if t not in cache: cache[t] = json.load(open(os.path.join(here, '..', 'data', t + '.json'), encoding='utf8'))
    D = cache[t]
    if 'Q' not in D: continue
    hits = token_hits(D, sec, form)
    for i in hits:
        if D['Q'][i] not in 'id': fails.append(f'{t} {sec} {form}: corrected token has status {D["Q"][i]!r}')
    base = U.normalize('NFC', form.split('#')[0].rpartition(' ')[2])
    others = [i for i in token_hits(D, sec, base) if i not in hits]
    # another token of the same form keeps its own status unless some other line names it
    named = set()
    for t2, s2, f2, *_ in lines:
        if t2 == t and s2 == sec and U.normalize('NFC', f2.split('#')[0].rpartition(' ')[2]) == base: named.update(token_hits(D, s2, f2))
    for i in others:
        if i not in named and D['Q'][i] == 'i': fails.append(f'{t} {sec} {form}: token {i + 1} marked checked but not corrected')
    n += 1
for f in fails: print('FAIL', f)
print(f'provenance: selector cases and {n} token_fixes lines with #n / previous word; FAIL: {len(fails)}')
sys.exit(1 if fails else 0)
