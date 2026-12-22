"""Burnet's critical signs from the Modern Translation Project corpus (used with permission; the corpus itself is
not part of this repository): ⟦ ⟧ words the editor deletes, ⟨ ⟩ words the editor adds, † corrupt passage.
Writes tools/critical_signs.tsv (our own record: text, page.section, sign, the words as printed in OUR text, status)
for the texts the site has; apply_glosses.py shows them in the reading text (brackets around the words, cards unchanged).
usage: mtp_critical_signs.py MTP_JSON"""
import json, os, re, sys, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'eval'))
from mtp_corpus_compare import MAP, PLATO, nfc, LAB, strip, ACC
W = json.load(open(sys.argv[1], encoding='utf8'))['works']
rows = []; checked = {}   # sections read per text (for the stage journal)
def plain(s): return strip(re.sub(r'[^\w\s̀-ͯ’]', ' ', nfc(s)), ACC).lower().split()
for t in PLATO:
    d = json.load(open(os.path.join(ROOT, 'data', t + '.json'), encoding='utf8'))
    secs = {f"{pg[0]}{'abcde'[sc[0] - 1]}": (f'{pg[0]}.{sc[0]}', sc[1]) for pg in d['pages'] for sc in pg[1]}
    for p in W[MAP.get(t, t)]['parts']:
        for s in p['sections']:
            if s['ref'] not in secs: continue
            checked[t] = checked.get(t, 0) + 1
            ref, ours = secs[s['ref']]
            txt = LAB.sub(' ', nfc(s['text']))
            # MTP tokens with their sign, aligned with our words: a deleted/added word that aligns with one of ours is in our text
            A = []   # (plain word, sign, group id)
            g = 0; mode = ''; tail = {}
            for m in re.finditer(r'[⟦⟧⟨⟩†]|[^\s⟦⟧⟨⟩†]+', txt):
                x = m.group()
                if x in '⟦⟨': mode = 'deleted' if x == '⟦' else 'added'; g += 1; continue
                if x in '⟧⟩': mode = ''; continue
                if x == '†':
                    if A: A[-1] = (A[-1][0], A[-1][1] or 'crux', A[-1][2] if A[-1][1] else -1)
                    continue
                for w in plain(x): A.append((w, mode, g if mode else 0)); tail[len(A) - 1] = bool(re.search(r'[^\w’]$', x))   # does the sign enclose the punctuation after the word?
            # brackets our text already shows (an earlier run) are not part of the words: without this a second run reads '[λόγους]' as the word and the brackets are doubled
            ow = [w for w in re.findall(r'\S+', re.sub(r'[\[\]⟨⟩]', '', ours))]
            B = [(plain(w)[0] if plain(w) else '', w) for w in ow]
            B = [b for b in B if b[0]]
            import difflib
            sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in B], autojunk=False)
            where = {}
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == 'equal':
                    for k in range(i2 - i1): where[i1 + k] = j1 + k
            groups = {}
            for i, (w, sg, gid) in enumerate(A):
                if sg in ('deleted', 'added'): groups.setdefault(gid, []).append(i)
                elif sg == 'crux': rows.append([t, ref, 'crux', (B[where[i]][1] if i in where else w), 'crux after the word' if i in where else 'crux: word not found'])
            for gid, idx in groups.items():
                sg = A[idx[0]][1]; words = ' '.join(A[i][0] for i in idx)
                if all(i in where for i in idx):
                    js = [where[i] for i in idx]
                    if js == list(range(js[0], js[0] + len(js))):
                        prev = B[js[0] - 1][1] if js[0] else ''
                        ws = ' '.join(B[j][1] for j in js)
                        if not tail.get(idx[-1]): ws = re.sub(r'[^\w’]+$', '', ws)
                        # "after τοῦ#2": the words follow the 2nd of several identical places of the section (Prm. 162a: τοῦ μὴ occurs twice)
                        same = [j for j in range(len(B)) if j + len(js) <= len(B) and [x[0] for x in B[j:j + len(js)]] == [B[x][0] for x in js] and (B[j - 1][1] if j else '') == prev]
                        nth = f'#{same.index(js[0]) + 1}' if len(same) > 1 else ''
                        rows.append([t, ref, sg, ws, 'in our text' + (f' after {prev}{nth}' if prev else ' at the start')]); continue
                rows.append([t, ref, sg, words, 'not in our text' if not any(i in where for i in idx) else 'partly in our text'])
# texts already in the file keep their lines: once the brackets are shown in our text, a new run would misread them
CS = os.path.join(ROOT, 'tools', 'critical_signs.tsv')
old = [l.rstrip('\n').split('|') for l in open(CS, encoding='utf8') if l.strip() and not l.startswith('#')] if os.path.exists(CS) else []
done = {r[0] for r in old}
rows = old + [r for r in rows if r[0] not in done]
with open(CS, 'w', encoding='utf8') as f:
    f.write("# Burnet's critical signs (source: Modern Translation Project corpus, checked against our text; see DATA_SOURCES.md)\n")
    f.write('# text|page.section|sign (deleted ⟦⟧ = shown [ ], added ⟨⟩, crux †)|words|status\n')
    for r in rows: f.write('|'.join(r) + '\n')
import collections; print(collections.Counter((r[2], r[4]) for r in rows))
for t, n in checked.items(): print(f'CHECKED\t{t}\t{n}')
