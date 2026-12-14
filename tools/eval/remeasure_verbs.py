"""Re-measure the verb tables on the adjudicated sample (tools/eval/verbs_sample_300.tsv + verbs_verdicts.tsv):
how many forms judged wrong are now right, and whether any form judged right has changed.
usage: remeasure_verbs.py"""
import csv, json, os, collections, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E = os.path.join(ROOT, 'tools/eval')
def h(s):
    x = 5381
    for c in s: x = (x * 33 + ord(c)) & 0xffffffff
    return x % 64
PN = ['1s', '2s', '3s', '1p', '2p', '3p']; cache = {}
def cur(lem, g, cell):
    p = os.path.join(ROOT, 'data/verbs/%d.json' % h(lem))
    if p not in cache: cache[p] = json.load(open(p, encoding='utf8'))
    c = cache[p].get(lem, {}).get(g)
    return c.split('|')[PN.index(cell)].lstrip('*') if c else None
N = lambda s: U.normalize('NFC', s or '')
inp = {r[0]: r for r in csv.reader(open(os.path.join(E, 'verbs_sample_300.tsv'), encoding='utf8'), delimiter='\t')}
c = collections.Counter(); bad = []
for v in csv.reader(open(os.path.join(E, 'verbs_verdicts.tsv'), encoding='utf8'), delimiter='\t'):
    if v[0] not in inp: continue
    x = inp[v[0]]; now = cur(x[1], x[2], x[3]); old = x[4].lstrip('*')
    if v[1] == 'SITE_WRONG':
        st = 'fixed' if N(now) == N(v[3]) else 'removed' if not now else 'changed' if N(now) != N(old) else 'still wrong'
    elif v[1] in ('SITE_OK', 'SITE_VARIANT'):
        st = 'same' if N(now) == N(old) else 'removed' if not now else 'changed'
    else: continue
    c[(v[1], st)] += 1
    if st in ('still wrong', 'changed', 'removed'): bad.append((v[1], st, x[1], x[2], x[3], old, now, v[3]))
for k in sorted(c): print(*k, c[k])
for b in bad: print('  ', *b)
