#!/usr/bin/env python3
"""List of Burnet's [ ] and ⟨ ⟩ words that a published Plato dialogue does not show, or shows at another place
(EDITORIAL.md §4a: every word Burnet prints in square brackets stands on the site in square brackets).
Reads the MTP text (outside the repository) and data/*.json; changes nothing. Output: a TSV for the owner's decision.
usage: missing_signs.py MTP_JSON OUT.tsv [TEXT …]"""
import difflib, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mtp_corpus_compare import MAP, PLATO, ROOT, LAB, nfc, strip, ACC, BR, IOTA
def words(s):
    """[(plain word, sign or '', the word as written)]"""
    out = []; mode = ''
    for m in re.finditer(r'[⟦⟧⟨⟩\[\]†]|[^\s⟦⟧⟨⟩\[\]†—]+', s):
        x = m.group()
        if x in '⟦[': mode = 'deleted'
        elif x == '⟨': mode = 'added'
        elif x in '⟧]⟩': mode = ''
        elif x != '†':
            p = strip(re.sub(r'[^\w’]', '', x), ACC | BR | {IOTA}).lower()
            if p: out.append((p, mode, x))
    return out
def audit(ours, theirs):
    """[(sign, words, 'absent' | 'no sign' | 'sign without support', context)] for one section"""
    A, B = words(re.sub(r'(?<=⟨)[Α-Ω]{2,5}\.', ' ', LAB.sub(' ', nfc(theirs)))), words(nfc(ours)); at = {}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [a[0] for a in A], [b[0] for b in B], autojunk=False).get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1): at[i1 + k] = j1 + k
    res = []; i = 0
    while i < len(A):
        if A[i][1]:
            j = i
            while j < len(A) and A[j][1] == A[i][1]: j += 1
            hit = [k for k in range(i, j) if k in at]; op, cl = '[]' if A[i][1] == 'deleted' else '⟨⟩'
            st = 'absent' if not hit else 'partly absent' if len(hit) < j - i else '' if all(B[at[k]][1] == A[i][1] for k in hit) else 'no sign'
            if st: res.append((A[i][1], ' '.join(a[2] for a in A[i:j]).strip('.,;·'), st, ' '.join(a[2] for a in A[max(0, i - 5):i]) + f' {op}' + ' '.join(a[2] for a in A[i:j]) + f'{cl} ' + ' '.join(a[2] for a in A[j:j + 5])))
            i = j
        else: i += 1
    inv = {v: k for k, v in at.items()}
    for j, b in enumerate(B):
        if b[1] and j in inv and not A[inv[j]][1]: res.append((b[1], b[2].strip('.,;·'), 'sign at another place', ' '.join(x[2] for x in B[max(0, j - 5):j + 6])))
    return res
if __name__ == '__main__':
    M = json.load(open(sys.argv[1], encoding='utf8'))['works']; n = collections.Counter(); out = []
    for t in (sys.argv[3:] or PLATO):
        d = json.load(open(os.path.join(ROOT, 'data', t + '.json'), encoding='utf8')); mt = {}
        for p in M[MAP.get(t, t)]['parts']:
            for s in p['sections']: mt[s['ref']] = mt.get(s['ref'], '') + ' ' + s['text']
        for pg in d['pages']:
            for sc in pg[1]:
                ref = f"{pg[0]}{'abcde'[sc[0] - 1]}"
                for r in audit(sc[1], mt.get(ref, '')): out.append((t, ref) + r); n[t, r[2]] += 1
    with open(sys.argv[2], 'w', encoding='utf8') as f:
        f.write('# Burnet\'s editorial signs missing or displaced on the site (from the MTP text; NOT yet seen on the printed page, nothing changed)\n# text\tsection\tsign\twords\tstate\tcontext\n')
        f.writelines('\t'.join(r) + '\n' for r in out)
    print(len(out)); [print(k, v) for k, v in n.items()]
