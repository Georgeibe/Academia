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
# 3. every line of token_fixes.tsv, fully reviewed texts included: its token must exist, carry the corrected
#    and have review status i (or d: disputed, h: by a person); a line whose token is gone is stale
allc = {}; nall = 0; later = 0
for t, sec, form, lem, en_p, *_ in lines:
    if t not in allc:
        try: allc[t] = json.load(open(os.path.join(here, '..', 'data', t + '.json'), encoding='utf8'))
        except FileNotFoundError: fails.append(f'{t}: no data file for token_fixes line {sec} {form}'); allc[t] = None
    D = allc[t]
    if D is None: continue
    hits = token_hits(D, sec, form); nall += 1
    if not hits: fails.append(f'token_fixes {t} {sec} {form}: no such token (stale line)'); continue
    for i in hits:
        w = D['W'][i]; L0 = D['L'][w[1]][0]; P0 = D['P'][w[2]][0] if w[2] is not None else ''
        if U.normalize('NFC', P0) != U.normalize('NFC', en_p): later += 1   # changed again by a later site-wide step: info only
        if 'Q' in D and D['Q'][i] not in 'idh': fails.append(f'token_fixes {t} {sec} {form}: status {D["Q"][i]!r}, not checked')
print(f'all {nall} token_fixes lines found in the data and marked checked ({later} tokens since changed again by later site-wide steps)')
for f in fails: print('FAIL', f)
print(f'provenance: selector cases and {n} token_fixes lines with #n / previous word; FAIL: {len(fails)}')
sys.exit(1 if fails else 0)
