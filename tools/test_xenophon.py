#!/usr/bin/env python3
"""Tests of the comparisons for texts in books, chapters and sections (Xenophon): burnet_compare.py (edition typed by Perseus),
print_compare.py (OCR of the printed page), tr_align.py --greek (cuts of the translations). Made-up text and made-up page for the
first two; for the third clauses of the real Anabasis I are moved over a boundary and must be found. usage: test_xenophon.py [-v]"""
import json, os, random, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import burnet_compare as bc, print_compare as pc, tr_align as ta
V = '-v' in sys.argv; fails = []; N = 0
def ok(name, cond, out=''):
    global N; N += 1
    if V: print(('ok   ' if cond else 'FAIL ') + name)
    if not cond: fails.append(f'{name}: {str(out)[:400]}')
S = {'1.1': 'Δαρείου καὶ Παρυσάτιδος γίγνονται παῖδες δύο, πρεσβύτερος μὲν Ἀρταξέρξης, νεώτερος δὲ Κῦρος·', '1.2': 'ἐπεὶ δὲ ἠσθένει Δαρεῖος καὶ ὑπώπτευε τελευτὴν τοῦ βίου, οὔτε τὼ παῖδε ἐβούλετο παρεῖναι.',
     '2.1': 'ὁ μὲν οὖν πρεσβύτερος παρὼν ἐτύγχανε· Κῦρον δὲ μεταπέμπεται ἀπὸ τῆς ἀρχῆς ἧς αὐτὸν σατράπην ἐποίησε.'}
def text(sec=S):
    W, pages = [], {}
    for k, t in sec.items():
        c, s = k.split('.'); a = len(W) + 1
        for w in t.split():
            w = re.sub(r'^\W+|[^\w’]+$', '', w); W += [['οὔ', 0, 0], ['τε', 0, 0]] if w == 'οὔτε' else [[w, 0, 0]]
        pages.setdefault(int(c), []).append([int(s), t, [a, len(W)]])
    return {'scheme': 'section', 'W': W, 'pages': [[c, s] for c, s in pages.items()]}
D = {}
def load(name): return D[name]
bc.load = load; tmp = tempfile.mkdtemp()
# ---------- the edition typed by Perseus ----------
def tei(b1, other='ἄλλο βιβλίον ἐστὶ τοῦτο.'):
    div = lambda lv, n, x: f'<div type="textpart" subtype="{lv}" n="{n}">{x}</div>'
    def book(n, sec):
        ch = {}; [ch.setdefault(k.split('.')[0], []).append(div('section', k.split('.')[1], f'<p>{t}</p>')) for k, t in sec.items()]
        return div('book', n, '<head>Κύρου Ἀναβάσεως</head>' + ''.join(div('chapter', c, ''.join(x)) for c, x in ch.items()))
    p = os.path.join(tmp, 'e.xml'); open(p, 'w', encoding='utf8').write('<TEI><text><body><div type="edition">' + book('1', b1) + book('2', {'1.1': other}) + '</div></body></text></TEI>'); return p
def edition(sec, name='demo-1', site=S):
    D[name] = text(site); bc.PART.clear(); sys.argv = ['x', name, tei(sec), os.path.join(tmp, 'o')]; out = sys.stdout; sys.stdout = open(os.devnull, 'w')
    try: bc.main()
    finally: sys.stdout = out
    return [l.rstrip('\n').split('\t') for l in open(os.path.join(tmp, 'o.tsv'), encoding='utf8')][1:]
r = edition(S); ok('E1 same text, οὔτε in two tokens, title and other book left out: no difference', r == [], r)
r = edition(dict(S, **{'1.2': S['1.2'].replace('ὑπώπτευε', 'ὑπώπτευσε')})); ok('E2 another word is reported in its section', [x[:4] for x in r] == [['spelling', '1.2', 'ὑπώπτευε', 'ὑπώπτευσε']], r)
r = edition(dict(S, **{'2.1': S['2.1'].replace('παρὼν', 'παρὼν <del>καὶ ὁ ἀδελφὸς</del>')})); ok('E3 bracketed words the site lacks', r[0][0] == 'bracketed word missing' and r[0][1] == '2.1' and r[0][3] == 'καὶ ὁ ἀδελφὸς', r)
r = edition(dict(S, **{'2.1': S['2.1'].replace('παρὼν', '<choice><sic>παρῶν</sic><corr>παρὼν</corr></choice>')})); ok('E4 a corrected typing error counts once, corrected', r == [], r)
r = edition({'1.1': S['1.1'] + ' ἐπεὶ δὲ', '1.2': S['1.2'][len('ἐπεὶ δὲ '):], '2.1': S['2.1']}); ok('E5 a section beginning elsewhere', len(r) == 1 and r[0][:2] == ['boundary', '1.2'], r)
r = edition(S, 'demo-2', {'1.1': 'ἄλλο βιβλίον ἐστὶ τοῦτο.'}); ok('E6 the book comes from the file name', r == [], r)
# ---------- the printed page ----------
def page(lines):
    o = '<OBJECT width="1000" height="2000">'
    for y, l in enumerate(lines): o += '<LINE>' + ''.join(f'<WORD coords="{100 + 90 * i},{60 * y + 50},{180 + 90 * i},{60 * y + 10}" x-confidence="90">{w}</WORD>' for i, w in enumerate(l.split())) + '</LINE>\n'
    return o + '</OBJECT>\n'
P = ['ΞΕΝΟΦΩΝΤΟΣ 1', 'Δαρείου καὶ Παρυσάτιδος γίγνονται παῖδες δύο, πρεσβύ-', '᾿ , ἊΝ Ν ᾿Α', 'τερος μὲν ᾿Αρταξέρξης, νεώτερος δὲ Κῦρος" ἐπεὶ δὲ ἠσθένει', 'Δαρεῖος καὶ ὑπώπτευε τελευτὴν τοῦ βίου, οὔτε τὼ παῖδε', 'ἐβούλετο παρεῖναι. ὁ μὲν οὖν πρεσβύτερος παρὼν ἐτύγχανε', 'Κῦρον δὲ μεταπέμπεται ἀπὸ τῆς ἀρχῆς ἧς αὐτὸν σατράπην ἐποίησε.', '1 δύο] om. C 5 παρεῖναι] παρῆναι D']
def printed(a, b=None, site=S):
    D['demo-1'] = text(site); bc.PART.clear(); pc.scans = lambda t: ['a', 'b']
    for n, x in (('a', a), ('b', b or a)): open(os.path.join(tmp, n + '_djvu.xml'), 'w', encoding='utf8').write(page(['vacat']) + page(x))
    W, rows, place, cnt = pc.compare('demo-1', tmp); return rows, place
sub = lambda x, y: [l.replace(x, y) for l in P]; short = lambda r: [x[:4] for x in r]
r, pl = printed(P); ok('P1 the same page: nothing reported; divided word, stray accents, header, apparatus understood', r == [], r)
ok('P2 every word has its place on the page', all(p[3].startswith('1:') for p in pl), pl[:3])
r, _ = printed(sub('τελευτὴν', 'τελετὴν')); ok('P3 the print has another word', short(r) == [('different', '1.2', 'τελευτὴν', 'τελετὴν')], r)
r, _ = printed(sub('τελευτὴν', 'τελετὴν'), P); ok('P4 an error of one scan alone is no report', r == [], r)
r, _ = printed(sub('τελευτὴν', 'τεχευ'), sub('τελευτὴν', 'ελκυτὴν')); ok('P5 neither scan can be read: said so, not passed over', short(r)[0][0] == 'unread' and r[0][2] == 'τελευτὴν', r)
r, _ = printed(sub('ἧς', 'ἦς')); ok('P6 another breathing', short(r) == [('accents', '2.1', 'ἧς', 'ἦς')], r)
r, _ = printed(sub('ἧς', 'ἦς'), sub('ἧς', 'ἣς')); ok('P7 accents the scans disagree about are reported', short(r)[0][0] == 'accents unread', r)
r, _ = printed(sub('Δαρεῖος καὶ', 'Δαρεῖος')); ok('P8 a word the print does not have', short(r) == [('not in print', '1.2', 'καὶ', '')], r)
r, _ = printed(sub('παρὼν', 'παρὼν [καὶ ὁ ἀδελφὸς]')); ok('P9 words only the print has', any(x[0] == 'only in print' and x[2] == 'παρὼν' for x in r), r)
r, _ = printed(sub('ὁ μὲν οὖν', 'Ὁ μὲν οὖν')); ok('P10 a capital at the beginning of a paragraph is no difference', r == [], r)
# ---------- cuts of the translations, on the real Anabasis I ----------
os.environ.pop('ANAGNOSIS_ROOT', None); B = ta.books('anabasis-1'); d = B['anabasis-1']; G = ta.greek(d); random.seed(5)
out, n = ta.cuts('anabasis-1', D=B); ok('T1 every section of every translation looked at', n == len(G) * len(d['tr']), n)
ok('T2 few alarms on the published text (each was read on Dec 22, 2026: false)', len(out) <= 25, len(out))
found = tot = 0
for lang in ('en', 'ru', 'ka'):
    T = d['tr'][lang]; W = ta.Weigher(B, lang)
    for (ka, A), (kb, C) in random.sample(list(zip(G, G[1:])), 70):
        wa = ta.split(T[ka]); ps = [i for i in range(3, len(wa) - 5) if re.search(r'[.!?;·:,»”]$', wa[i - 1])]
        if not ps: continue
        p = ps[-1]; g, c, now, _ = ta.cut(W, A, C, ' '.join(wa[:p]), ' '.join(wa[p:]) + ' ' + T[kb]); tot += 1; found += g >= ta.GAIN and abs(c - now) >= ta.WORDS
ok('T3 a clause of six or more words moved over the boundary is found in at least 80 %', found >= .8 * tot, f'{found}/{tot}')
E1 = json.loads(json.dumps(B, ensure_ascii=False)); T = E1['anabasis-1']['tr']['ru']; T['1.3'] = ' '; T['99.1'] = 'x'; out, _ = ta.cuts('anabasis-1', ['ru'], D=E1)
ok('T4 an empty section and a key without Greek are reported', {('1.3', 'no translation of this section'), ('99.1', 'the Greek has no such section')} <= {(r[1], r[4]) for r in out})
import shutil; shutil.rmtree(tmp, ignore_errors=True)
print(f'Xenophon comparisons: {"FAIL" if fails else "ok"} ({N} cases; moved clauses found {found}/{tot})'); [print('  FAIL', f) for f in fails]; sys.exit(1 if fails else 0)
