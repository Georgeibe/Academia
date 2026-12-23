#!/usr/bin/env python3
"""The one form of a sheet for agents and of their answer, and the program that takes it over (.claude/skills/anagnosis-publication/references/coordination.md, "Form of sheets and answers").
Sheet: items that begin with a line `### ID text section`. Answer: TSV, `id<TAB>verdict<TAB>value<TAB>reason`, a line for every item, last line `END<TAB>number`.
Cards have their own sheets (card_read.py), translations theirs (tr_read.py): use this for everything else (lists of doubtful words, classes, second readings).
usage: packets.py check SHEET ANSWER [--key KEY.json]      refuses an incomplete or careless answer (exit 1); KEY: list whose first fields are the ids of planted errors, more than one and over a quarter missed = refused
       packets.py compare SHEET ANSWER_A ANSWER_B [--out F] the items on which two readers differ, as a sheet for the third (their reasons beside it, without names)"""
import collections, json, os, re, sys
VERDICTS = {'A', 'B', 'OK', 'FIX', 'ALT', 'BOTH', 'ADV', 'ADJ'}; NEEDS = {'FIX', 'ALT', 'BOTH'}
def items(sheet): return collections.OrderedDict((b.split(None, 1)[0], b.rstrip('\n')) for b in re.split(r'(?m)^### ', open(sheet, encoding='utf8').read())[1:])
def read(sheet, answer):
    """→ ({id: (verdict, value, reason)}, [errors])"""
    I, A, E = items(sheet), collections.OrderedDict(), []; heads = re.findall(r'(?m)^### (\S+)', open(sheet, encoding='utf8').read())
    if not heads: E.append('the sheet has no items')
    if len(heads) != len(I): E.append(f'the sheet has an id twice: {" ".join(k for k, v in collections.Counter(heads).items() if v > 1)}')
    L = [l.rstrip('\n').split('\t') for l in open(answer, encoding='utf8') if l.strip()]
    if not L or L[-1][0] != 'END': E.append('no END line: the answer broke off')
    else:
        if L[-1][1:2] != [str(len(L) - 1)]: E.append(f'END says {L[-1][1:]}, there are {len(L) - 1} lines')
        L.pop()
    for r in L:
        r = (r + ['', '', ''])[:4]; k, v, val, why = (x.strip() for x in r)
        if k not in I: E.append(f'{k}: not on the sheet'); continue
        if k in A: E.append(f'{k}: answered twice'); continue
        if v not in VERDICTS: E.append(f'{k}: verdict {v!r}')
        if v in NEEDS and not val: E.append(f'{k}: {v} without a value')
        if not why: E.append(f'{k}: no reason')
        A[k] = (v, val, why)
    miss = [k for k in I if k not in A]
    if miss: E.append(f'{len(miss)} items without an answer: {" ".join(miss[:8])}')
    c = collections.Counter(x[2] for x in A.values())
    if len(A) >= 20 and c and c.most_common(1)[0][1] > len(A) * .3: E.append(f'one reason for {c.most_common(1)[0][1]} of {len(A)} items: {c.most_common(1)[0][0]!r}')
    return A, E
def differ(A, B): return [k for k in A if k in B and (A[k][0] != B[k][0] or A[k][0] in NEEDS and A[k][1] != B[k][1])]
def score(A, planted): return [k for k in planted if A.get(k, ('OK',))[0] != 'OK'], [k for k in planted if A.get(k, ('OK',))[0] == 'OK']
def judge(A, key, sheet):
    """the planted errors of this sheet; one in four missed = the reading is not worth taking over (the missed ones are looked at in any case)"""
    k = [x for x in key if x in sheet]; f, m = score(A, k); print(f'planted errors found {len(f)} of {len(k)} on this sheet ({len(key)} in the key); missed: {" ".join(m)}')
    return ['no id of the key stands on the sheet: wrong key'] if not k else [f'{len(m)} of {len(k)} planted errors missed'] if len(m) * 4 > len(k) and len(m) > 1 else []
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda n: a[a.index(n) + 1] if n in a else None
    if len(a) < 3 or a[0] not in ('check', 'compare'): sys.exit(__doc__)
    A, E = read(a[1], a[2]); print(a[2], len(A), 'items', dict(collections.Counter(x[0] for x in A.values())))
    if opt('--key'):
        E += judge(A, [r[0] for r in json.load(open(opt('--key'), encoding='utf8'))], items(a[1]))
    if a[0] == 'compare':
        B, F = read(a[1], a[3]); E += F; D = differ(A, B); I = items(a[1]); print(len(D), 'items differ')
        if opt('--out'): open(opt('--out'), 'w', encoding='utf8').write('\n\n'.join(f'### {I[k]}\nreader 1: ' + ' · '.join(A[k]) + '\nreader 2: ' + ' · '.join(B[k]) for k in D) + '\n')
    for e in E[:30]: print('  REFUSED', e)
    sys.exit(bool(E))
