#!/usr/bin/env python3
"""A prose text on the site against the Perseus digital text of it, by book.chapter.section (Plato has burnet_compare.py).
The site's text CAME from this one (Perseus → GLAUx → site). So agreement proves only that nothing was altered on the way:
an error of Perseus is on the site too and is NOT seen here. The independent witness is the print (print_compare.py).

  word / missing / extra   another word, a word lost, a word added on the way      accent   same letters, other accent or breathing
  punct     another punctuation mark after the same word
  sign      Perseus marks the word: <del> deleted by the editor, <add> added, <sic>/<corr> corrupt, <gap/>; not shown on the site
  section   a section one of the two does not have
usage: prose_compare.py TEXT PERSEUS_grc.xml     (TEXT = data file, anabasis-3 = book 3)
prints ITEM<TAB>id<TAB>sec:KEY<TAB>description and CHECKED<TAB>sections; exit 1 if the file is another text."""
import difflib, hashlib, json, os, re, sys, unicodedata as U, xml.etree.ElementTree as ET
ROOT = os.environ.get('ANAGNOSIS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def bare(s): return ''.join(c for c in U.normalize('NFD', s.lower()) if 'α' <= c <= 'ω').replace('ς', 'σ')
def norm(s): return U.normalize('NFC', ''.join(c for c in U.normalize('NFD', s.lower()).replace('\u0300', '\u0301') if (c.isalpha() and not U.category(c) == 'Lm') or U.combining(c)).replace('ς', 'σ'))
def words(s): return [(norm(w), w) for w in re.split(r'[\s—–]+', s) if bare(w)]
SIGN = {'del': 'deleted by the editor', 'add': 'added by the editor', 'sic': 'corrupt', 'gap': 'gap'}
def perseus(path, book):
    """{chapter.section: (text, [(sign, words)])}"""
    out = {}; tag = lambda e: e.tag.split('}')[-1] if isinstance(e.tag, str) else ''
    def text(e, signs, skip=('note', 'bibl', 'head', 'corr')):
        t = '' if tag(e) in skip else (e.text or '')
        for c in e:
            if tag(c) not in skip: t += text(c, signs)
            t += c.tail or ''
        if tag(e) in SIGN: signs.append((tag(e), ' '.join(t.split())))
        return t
    def walk(e, ref):
        sub = e.get('subtype') if tag(e) == 'div' else None
        if sub in ('book', 'chapter', 'section'):
            if sub == 'book' and book and e.get('n') != book: return
            ref = dict(ref, **{sub: e.get('n')})
        if sub == 'section':
            signs = []; t = ' '.join(text(e, signs).split()); k = f"{ref.get('chapter', '1')}.{ref['section']}"; a = out.get(k, ('', [])); out[k] = ((a[0] + ' ' + t).strip(), a[1] + signs); return
        for c in e: walk(c, ref)
    walk(ET.parse(path).getroot(), {}); return out
def compare(text, path):
    d = json.load(open(os.path.join(ROOT, 'data', text + '.json'), encoding='utf8')); m = re.search(r'-(\d+)$', text); B = perseus(path, m.group(1) if m else None)
    S = {f'{p}.{s[0]}': s[1] for p, ss in d['pages'] for s in ss}; items = []; seen = {}
    if len(set(S) & set(B)) < 0.8 * len(S): return None, f'{os.path.basename(path)} has {len(set(S) & set(B))} of the {len(S)} sections of {text}: another text?'
    def hit(kind, k, a, b, what):
        h = hashlib.sha256(f'{a}|{b}'.encode()).hexdigest()[:6]; n = seen[(kind, k, h)] = seen.get((kind, k, h), 0) + 1
        items.append((f'perseus:{text}:{kind}:{k}:{h}' + (f'#{n}' if n > 1 else ''), f'sec:{k if k in S else next(iter(S))}', f'{kind}: {what}'))
    for k in list(S) + [k for k in B if k not in S]:
        if k not in S or k not in B: hit('section', k, k in S, k in B, 'only on the site' if k in S else 'only in Perseus'); continue
        a, b = words(S[k]), words(B[k][0])
        if len(a) > 8 and difflib.SequenceMatcher(None, [x[0] for x in a], [x[0] for x in b], autojunk=False).ratio() < 0.3: return None, f'{k}: another text in {os.path.basename(path)}'
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [x[0] for x in a], [x[0] for x in b], autojunk=False).get_opcodes():
            if op == 'equal': continue
            x, y = ' '.join(w[1] for w in a[i1:i2]), ' '.join(w[1] for w in b[j1:j2]); same = ''.join(bare(w[1]) for w in a[i1:i2]) == ''.join(bare(w[1]) for w in b[j1:j2])
            hit('accent' if same else {'replace': 'word', 'delete': 'extra', 'insert': 'missing'}[op], k, x, y, f'site «{x}» / Perseus «{y}»')
        marks = B[k][1] + [('del', m) for m in re.findall(r'\[([^\]]*)\]', B[k][0])] + [('add', m) for m in re.findall(r'[⟨<]([^⟩>]*)[⟩>]', B[k][0])] + ([('sic', '†')] if '†' in B[k][0] else [])   # some files print the signs as characters
        pun = lambda t: [(w, p) for w, p in re.findall(r'([^\W\d_]+)[’ʼ᾽\]⟩>†”"»)]*\s*([.,;·:!]?)', U.normalize('NFC', t).replace('\u0387', '·').replace('\u037e', ';')) if bare(w)]
        x, y = pun(S[k]), pun(B[k][0])
        if [bare(w) for w, _ in x] == [bare(w) for w, _ in y]:
            for (w, p), (_, q) in zip(x, y):
                if p != q: hit('punct', k, w + p, w + q, f'site «{w}{p}» / Perseus «{w}{q}»')
        if S[k].count('†') and S[k].count('†') != B[k][0].count('†') and '†' in B[k][0]: hit('sign', k, '††', str(B[k][0].count('†')), f'{S[k].count("†")} daggers on the site, {B[k][0].count("†")} in Perseus')
        for sg, t in marks:
            shown = {'del': '[', 'add': '⟨', 'sic': '†', 'gap': '…'}[sg]
            if shown not in S[k]: hit('sign', k, sg, t, f'«{t}»: {SIGN[sg]} (Perseus <{sg}>); the site shows no sign')
    return items, len(S)
if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    items, n = compare(sys.argv[1], sys.argv[2])
    if items is None: print(n); sys.exit(1)
    for it in items: print('ITEM\t' + '\t'.join(it))
    print(f'CHECKED\t{n}')
