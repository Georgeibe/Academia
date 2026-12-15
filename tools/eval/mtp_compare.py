"""Pilot (Dec 2026): compare the Greek of moderntranslationproject.com (<work>/greek/text/: Perseus checked by that project against photographs of Burnet's printing; source texts public domain per its copyright page) with the site's text.
usage: mtp_compare.py GREEK_HTML SITE_DATA_JSON OUT.tsv"""
import re, html, json, sys, unicodedata as U, difflib
src, data, out = sys.argv[1:4]
s = open(src, encoding='utf8').read()
s = re.sub(r'<details.*?</details>', ' ', s, flags=re.S)
s = re.sub(r'<span[^>]*popover[^>]*>.*?</span>', ' ', s, flags=re.S)
s = re.sub(r'<button.*?</button>', ' ', s, flags=re.S)
a = s.find('<article'); b = s.find('</article>', a); s = s[a:b]
s = re.sub(r'<a class="sec[^"]*" id="s(\d+[a-e])"[^>]*>[^<]*</a>', r' ⟦\1⟧ ', s)
s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
LAB = r'\b[ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ]{2,}\.'
def norm(w):
    w = U.normalize('NFD', w).replace('̀', '́')
    w = re.sub(r'[^\ẁ-ͯ]', '', w)
    return U.normalize('NFC', w.lower().replace('ς', 'σ'))
def words(t, keep_brackets):
    t = re.sub(LAB, ' ', t)                     # speaker labels
    t = re.sub(r'[“”"«»‘’ʼ\'·;,.:!?—–()\-]', lambda m: "’" if m.group() in "’ʼ'‘" else ' ', t)
    out, br = [], False
    for w in t.split():
        if w.startswith('['): br = True
        if not (br and not keep_brackets):
            x = norm(w.replace('[', '').replace(']', '').replace('⟨', '').replace('⟩', '').replace('†', ''))
            if x: out.append((x, w))
        if w.endswith(']'): br = False
    return out
M = {}
for part in re.split(r'⟦', s)[1:]:
    k, txt = part.split('⟧', 1); M[k] = M.get(k, '') + ' ' + txt
d = json.load(open(data, encoding='utf8'))
rows = []; cnt = {}
for pg in d['pages']:
    for sc in pg[1]:
        k = f"{pg[0]}{'abcde'[sc[0] - 1]}"
        A = words(M.get(k, ''), False); B = [(norm(w[0]), w[0]) for w in d['W'][sc[2][0] - 1:sc[2][1]] if norm(w[0])]
        sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in B], autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'equal': continue
            ma = ' '.join(x[1] for x in A[i1:i2]); mb = ' '.join(x[1] for x in B[j1:j2])
            ctx = ' '.join(x[1] for x in A[max(0, i1 - 5):i2 + 5])
            # classify: accent/breathing only; crasis/elision/joining; real
            na = ''.join(x[0] for x in A[i1:i2]); nb = ''.join(x[0] for x in B[j1:j2])
            strip = lambda z: re.sub(r'[̀-ͯ]', '', U.normalize('NFD', z))
            kind = 'join' if na == nb else 'diacritic' if strip(na) == strip(nb) else 'elision' if strip(na).replace('’', '') == strip(nb).replace('’', '') else 'word'
            cnt[kind] = cnt.get(kind, 0) + 1
            rows.append([k, kind, ma, mb, ctx])
with open(out, 'w', encoding='utf8') as f:
    f.write('section\tkind\tMTP (Burnet-checked)\tsite\tcontext (MTP)\n')
    for r in rows: f.write('\t'.join(r) + '\n')
missing = [f"{pg[0]}{'abcde'[sc[0]-1]}" for pg in d['pages'] for sc in pg[1] if f"{pg[0]}{'abcde'[sc[0]-1]}" not in M]
print(src.split('/')[-1], cnt, 'sections missing in MTP:', missing[:10])
