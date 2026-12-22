#!/usr/bin/env python3
"""Tests of the comparisons for texts in books, chapters and sections (Xenophon): print_compare.py (the edition typed by
Perseus; the OCR of the printed page), tr_align.py --greek (cuts of the translations). Made-up text and made-up page for the
first two; for the third clauses of the real Anabasis I are moved over a boundary and must be found. usage: test_xenophon.py [-v]"""
import json, os, random, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import print_compare as pc, tr_align as ta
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
pc.load = load; tmp = tempfile.mkdtemp()
# ---------- the edition typed by Perseus ----------
def tei(b1, other='ἄλλο βιβλίον ἐστὶ τοῦτο.'):
    div = lambda lv, n, x: f'<div type="textpart" subtype="{lv}" n="{n}">{x}</div>'
    def book(n, sec):
        ch = {}; [ch.setdefault(k.split('.')[0], []).append(div('section', k.split('.')[1], f'<p>{t}</p>')) for k, t in sec.items()]
        return div('book', n, '<head>Κύρου Ἀναβάσεως</head>' + ''.join(div('chapter', c, ''.join(x)) for c, x in ch.items()))
    p = os.path.join(tmp, 'e.xml'); open(p, 'w', encoding='utf8').write('<TEI><text><body><div type="edition">' + book('1', b1) + book('2', {'1.1': other}) + '</div></body></text></TEI>'); return p
def edition(sec, name='demo-1', site=S):
    D[name] = text(site); out = sys.stdout; sys.stdout = open(os.devnull, 'w')
    try: pc.edition(name, tei(sec), os.path.join(tmp, 'o'))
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
    D['demo-1'] = text(site); pc.scans = lambda t: ['a', 'b']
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
r, _ = printed(P, sub('Δαρεῖος καὶ', 'Δαρεῖος')); ok('P11 one reading lost a word: no report', r == [], r)
r, _ = printed(sub('παρὼν', 'παρὼν δὲ'), sub('παρὼν', 'παρὼν ὐῃ')); ok('P12 a word only the print has, read by one scan, something unreadable in the other', short(r)[:1] == [('only in print', '2.1', 'παρὼν', 'δὲ')], r)
def marks(a, b=None, site=S):
    D['demo-1'] = text(site); pc.scans = lambda t: ['a', 'b']
    for n, x in (('a', a), ('b', b or a)): open(os.path.join(tmp, n + '_djvu.xml'), 'w', encoding='utf8').write(page(['vacat']) + page(x))
    out = sys.stdout; sys.stdout = open(os.devnull, 'w')
    try: pc.punct('demo-1', tmp, '-', os.path.join(tmp, 'm'))
    finally: sys.stdout = out
    return [tuple(l.rstrip('\n').split('\t')[:4]) for l in open(os.path.join(tmp, 'm.tsv'), encoding='utf8')][1:]
base = marks(P); ok('Q1 the raised point read as a quotation mark is no difference', not [x for x in base if x[2].startswith('Κῦρος')], base)
new = lambda *x, **k: [r for r in marks(*x, **k) if r not in base]
r = new(sub('δύο,', 'δύο')); ok('Q2 the print has no comma', [x[:3] for x in r] == [('mark differs', '1.1', 'δύο,')], r)
r = new(sub('τελευτὴν', 'τελευτὴν,')); ok('Q3 the print has a comma more', r == [('mark differs', '1.2', 'τελευτὴν', ',')], r)
r = new(sub('βίου,', 'βίου'), P); ok('Q4 the readings disagree: to be looked at, not passed over', [x[0] for x in r] == ['marks not read'], r)
r = new(P, site=dict(S, **{'1.2': S['1.2'].replace('βίου, ', 'βίου, (')})); ok('Q5 a parenthesis that is not closed', any(x[0] == 'pair not closed' for x in r), r)
# a text with one reading only (Cyropaedia): what it has against the site is reported, not passed over
def one(f, *x, **k):
    real = pc.compare if f is printed else pc.punct
    def alone(*a): pc.scans = lambda t: ['a']; return real(*a)
    setattr(pc, real.__name__, alone)
    try: return f(*x, **k)
    finally: setattr(pc, real.__name__, real)
r, _ = one(printed, P); ok('R1 one reading, the same page: nothing reported', r == [], r)
r, _ = one(printed, sub('Δαρεῖος καὶ', 'Δαρεῖος')); ok('R2 one reading: a word the print does not have', short(r) == [('not in print', '1.2', 'καὶ', '')], r)
r, _ = one(printed, sub('παρὼν', 'παρὼν δὲ')); ok('R3 one reading: a word only the print has', short(r) == [('only in print', '2.1', 'παρὼν', 'δὲ')], r)
r, _ = one(printed, sub('ἐτύγχανε', '[ἐτύγχανε]')); ok('R4 one reading: a bracket', any(x[0] == 'bracket' for x in r) or 'ἐτύγχανε' not in ' '.join(P), r)
b1 = one(marks, P); r = [x for x in one(marks, sub('τελευτὴν', 'τελευτὴν,')) if x not in b1]; ok('R5 one reading: a comma the site does not have', len(r) == 1 and r[0][1:3] == ('1.2', 'τελευτὴν'), r)
D['demo-1'] = dict(text({'1.1': 'δεῖν ἡμᾶς […]· εἰ δὲ σύ πως'})); D['demo-1']['W'][2][0] = '[…]'; ok('R6 a gap […] is no word, and the word after it is one of its own', [x[0] for x in pc.words('demo-1')] == ['δεῖν', 'ἡμᾶς', 'εἰ', 'δὲ', 'σύ', 'πως'], pc.words('demo-1'))
# ---------- cuts of the translations, on the real Anabasis I ----------
os.environ.pop('ANAGNOSIS_ROOT', None); B = ta.books('anabasis-1'); d = B['anabasis-1']; G = ta.greek(d); random.seed(5)
out, n = ta.cuts('anabasis-1', D=B); ok('T1 every section of every translation looked at', n == len(G) * len(d['tr']), n)
ok('T2 few alarms on the published text (each was read on Dec 22, 2026: false)', len(out) <= 40, len(out))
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
E2 = json.loads(json.dumps(B, ensure_ascii=False)); T = E2['anabasis-1']['tr']['en']; a, b = next((a, b) for (a, _), (b, _) in zip(G, G[1:]) if re.search(r', (\S+ ){2,4}\S+\.$', T[a])); i = T[a].rindex(', ') + 1
T[a], T[b] = T[a][:i], T[a][i + 1:] + ' ' + T[b]; ok('T5 a few words moved over the end of a sentence are seen by the stop', any(r[1] == b and 'runs on' in r[4] for r in ta.cuts('anabasis-1', ['en'], D=E2)[0]), (a, b))
import shutil; shutil.rmtree(tmp, ignore_errors=True)
print(f'Xenophon comparisons: {"FAIL" if fails else "ok"} ({N} cases; moved clauses found {found}/{tot})'); [print('  FAIL', f) for f in fails]; sys.exit(1 if fails else 0)
