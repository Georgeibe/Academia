#!/usr/bin/env python3
"""alt_forms.py must give the same data on every run (it iterates over sets; python randomises their order).
Runs it with different hash seeds on a copy of a few texts and compares the files byte for byte. Then a small made-up site: each form of a cell, each gender, by its own mark; then two places of the real data."""
import json, os, re, sys, shutil, subprocess, tempfile, hashlib, glob, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTS = ['crito', 'protagoras', 'hippiasmajor', 'cyropaedia-1', 'apology']   # crasis cards with and without the label
def digest(d):
    h = hashlib.sha256()
    for f in sorted(glob.glob(os.path.join(d, 'data', '*.json'))): h.update(open(f, 'rb').read())
    return h.hexdigest()
def key(s): return U.normalize('NFC', ''.join(c for c in U.normalize('NFD', s.lower()).replace('\u0300', '\u0301') if c not in '\u0313\u0314'))
tmp = tempfile.mkdtemp(prefix='altf_')
try:
    os.makedirs(os.path.join(tmp, 'tools')); os.makedirs(os.path.join(tmp, 'data'))
    shutil.copy(os.path.join(ROOT, 'tools', 'alt_forms.py'), os.path.join(tmp, 'tools')); shutil.copy(os.path.join(ROOT, 'tools', 'adj_lemmas.tsv'), os.path.join(tmp, 'tools')); shutil.copy(os.path.join(ROOT, 'tools', 'adj_degree.tsv'), os.path.join(tmp, 'tools'))
    for t in TEXTS + ['nouns', 'adjs', 'ptc', 'prons']:
        p = os.path.join(ROOT, 'data', t + '.json')
        if os.path.exists(p): shutil.copy(p, os.path.join(tmp, 'data'))
    shutil.copytree(os.path.join(ROOT, 'data', 'verbs'), os.path.join(tmp, 'data', 'verbs'))
    got = []
    for seed in ('1', '2', '3', '5', '8', '13', '21', '77'):
        r = subprocess.run([sys.executable, os.path.join(tmp, 'tools', 'alt_forms.py')], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONHASHSEED=seed))
        if r.returncode: print('FAIL: alt_forms.py exit', r.returncode, r.stderr[-300:]); sys.exit(1)
        got.append(digest(tmp))
    if len(set(got)) != 1: print('FAIL: alt_forms.py output depends on the hash seed', got); sys.exit(1)
    print('alt_forms: deterministic over 8 hash seeds,', len(TEXTS), 'texts')
    # a made-up site: a text with the words below, a second word for each of them in the tables
    shutil.rmtree(os.path.join(tmp, 'data')); os.makedirs(os.path.join(tmp, 'data', 'verbs')); X = [''] * 10
    def T(**c): v = X[:]; [v.__setitem__(int(k[1:]), x) for k, x in c.items()]; return '|'.join(v)
    def M(**c): v = ['-'] * 10; [v.__setitem__(int(k[1:]), x) for k, x in c.items()]; return ''.join(v)
    AN, NN, VN = 'adjective: {} {}', 'noun: {} {}', 'verb: present active indicative, 3rd person plural'
    P = [AN.format('dative singular', 'masculine'), AN.format('nominative plural', 'masculine'), AN.format('nominative plural', 'feminine'), *(NN.format('dative plural', g) for g in ('masculine', 'feminine', 'common')), NN.format('nominative singular', 'masculine'), VN,
         'indefinite pronoun: genitive singular common', 'verb: present active participle, dative plural masculine']
    words = [('σῷ', 'σός', 'adjective', 0), ('σώοι', 'ἄλλος', 'adjective', 1), ('παισί', 'παίς', 'noun', 6), ('κυσί', 'κύς', 'noun', 6), ('βουσί', 'βούς', 'noun', 6), ('λύουσι', 'λύων', 'noun', 6), ('λύωσι', 'λύων', 'noun', 6), ('χαλκοί', 'χαλκίς', 'noun', 6), ('χαλκώ', 'χαλκίς', 'noun', 6), ('σόφοι', 'σόφος', 'adjective', 1), ('ἄριστοι', 'ἀγαθός', 'adjective', 1)]
    L = [[l, l, k, '', '', 1, ''] for l, k in dict.fromkeys((w[1], w[2]) for w in words)]; ix = {l[0]: i for i, l in enumerate(L)}
    J = lambda n, x: json.dump(x, open(os.path.join(tmp, 'data', n), 'w', encoding='utf8'), ensure_ascii=False)
    J('demo.json', {'W': [[w[0], ix[w[1]], w[3]] for w in words], 'L': L, 'P': [[p, p, p] for p in P], 'Q': 'i' * len(words), 'pages': []})
    J('adjs.json', {'σῶς': [T(c5='σῷ/σῶοι/σώοι'), T(c5='σῷ/σῶοι/σώοι'), T(), M(c5='p'), M(c5='g'), M(), 1, 0, 0, 0, {'m5': 'gua'}], 'χαλκοῦς': [T(c5='χαλκοί/χαλκώ'), T(), T(), M(c5='p'), M(), M(), 0, 0, 0, 0, {'m5': 'sd'}],
                    'ἄριστος': [T(c5='ἄριστοι'), T(c5='ἄριστοι'), T(), M(c5='a'), M(c5='a'), M(), 1], 'σόφος': [T(c0='σόφοι', c5='σόφοι'), T(c5='σόφοι'), T(), M(c0='g', c5='a'), M(c5='g'), M(), 1]})
    J('nouns.json', {'παῖς': [3, '', 'mf', T(c7='παισί'), M(c7='p'), '', '', {'7': 'aga'}], 'κύων': [3, '', 'mf', T(c7='κυσί'), M(c7='p'), '', '', {'7': 'gga'}], 'βοῦς': [3, '', 'mf', T(c7='βουσί/βούσι'), M(c7='a')]})
    J('verbs/1.json', {'λύω': {'pia': '|||||λύουσι/*λύωσι'}}); J('prons.json', {}); J('ptc.json', {})
    r = subprocess.run([sys.executable, os.path.join(tmp, 'tools', 'alt_forms.py')], capture_output=True, text=True); bad = [] if not r.returncode else [r.stderr[-400:]]
    d = json.load(open(os.path.join(tmp, 'data', 'demo.json'), encoding='utf8')); got = {w: sorted((x[1], d['AP'][x[3]][0]) for v in d.get('AF', {}).values() for x in v if x[0] == w and x[4] == 't') for w, *_ in words}
    for why, w, want in (('a form of the cell that is only a model', 'σῷ', []), ('the form beside it that is found, in the gender where it is', 'σώοι', [('σῶς', P[1])]),
                         ('two genders: the masculine proved, once untold', 'παισί', [('παῖς', P[3])]), ('two genders: only untold', 'κυσί', [('κύων', P[5])]), ('two genders: both proved', 'βουσί', [('βοῦς', P[4]), ('βοῦς', P[3])]),
                         ('a verb: the form without *', 'λύουσι', [('λύω', VN)]), ('a verb: the form with *', 'λύωσι', []), ('found in a study book', 'χαλκοί', [('χαλκοῦς', P[1])]), ('only in a dictionary', 'χαλκώ', []),
                         ('one word under two entries is no homonym', 'ἄριστοι', []), ('its own paradigm: model forms too', 'σόφοι', [('σόφος', P[2])])):
        if sorted(want) != [x for x in got[w] if x[1] != AN.format('nominative singular', 'masculine')]: bad.append(f'{why}: {w} {got[w]}, expected {want}')
    # the real data: two places named by the external audit of December 25, 2026
    for t, w, lem, there in (('apology', 'σῷ', 'σῶς', 0), ('apology', 'σῷ', 'σός', 1), ('anabasis-1', 'ἐλευθερίαν', 'ἐλευθέριος', 0), ('anabasis-1', 'ἐλευθερίαν', 'ἐλευθερία', 1)):
        d = json.load(open(os.path.join(ROOT, 'data', t + '.json'), encoding='utf8')); n = [x for v in d['AF'].values() for x in v if x[0] == w and x[1] == lem]
        W = [x for x in d['W'] if x[0].lower() == w and d['L'][x[1]][0] == lem]
        if there and not n and not W or not there and n: bad.append(f'{t} {w}: {lem} {n}')
    # no form of another word that its table holds for a model stands in any text of the site
    DEG = dict(l.split('\t')[:2] for l in open(os.path.join(ROOT, 'tools', 'adj_degree.tsv'), encoding='utf8') if l.strip() and l[0] != '#')      # πρῶτος, ὕστερος: every analysis of them names the degree
    A, N = (json.load(open(os.path.join(ROOT, 'data', x + '.json'), encoding='utf8')) for x in ('adjs', 'nouns')); C = ['nominative', 'genitive', 'dative', 'accusative', 'vocative']; seen = 0
    for f in sorted(glob.glob(os.path.join(ROOT, 'data', '*.json'))):
        d = json.load(open(f, encoding='utf8'))
        if not isinstance(d, dict) or 'AF' not in d: continue
        own = {}
        for w in d['W']: own.setdefault(key(w[0]), set()).update((d['L'][w[1]][0], d['L'][w[1]][7] if len(d['L'][w[1]]) > 7 else ''))
        for rows in d['AF'].values():
            for fm, lem, _, ap, src in rows:
                p = d['AP'][ap][0].split(': '); T_ = {'noun': N, 'adjective': A}.get(p[0])
                dg = {'c': '(comparative)', 's': '(superlative)'}.get(DEG.get(lem, '')) if p[0] == 'adjective' and src == 't' else None
                if dg and dg not in p[1]: bad.append(f'{os.path.basename(f)} {fm}: {lem} {p[1]} without its degree {dg}')
                if len(p) > 1: p[1] = re.sub(r' \((comparative|superlative)\)$', '', p[1])
                if src != 't' or not T_ or p[1].endswith('common'): continue
                c, num, g = p[1].split(' '); i = C.index(c) + 5 * (num == 'plural'); v = T_[lem]; k = 'mfn'.index(g[0]); cell = (v[3] if T_ is N else v[k]).split('|')[i].split('/'); low = [x.lower() for x in cell]
                if fm not in low: bad.append(f'{f} {fm} {lem} {p}: not in its cell'); continue
                j = low.index(fm); st = v[4] if T_ is N else v[3 + k]; m = st[i]
                if m == 'p': m = (v[7][str(i)][3 * j + k] if v[2] == 'mf' else v[7][str(i)][j]) if T_ is N else v[10][f'{g[0]}{i}'][j]
                seen += 1
                if m not in 'aus' and not lem in own.get(key(fm), ()): bad.append(f'{os.path.basename(f)} {fm}: {lem} {p[1]} is only a model')
    if seen < 3000: bad.append(f'only {seen} analyses from tables: the test sees nothing')
    for b in bad[:20]: print('FAIL:', b)
    if bad: sys.exit(1)
    print(f'alt_forms: each form by its own mark (11 made-up cases, {seen} analyses of the site)')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
