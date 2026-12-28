"""Which page of a site text a handout example comes from, by its reference, also when the example has no link (Pl. Phdr. 275e → phaedrus-275): handouts_tokens.py takes the site's own cards there, test_handouts.py compares them."""
import json, os, re, unicodedata as U
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
PLATO = {'Apol.': 'apology', 'Euthphr.': 'euthyphro', 'Crito': 'crito', 'Phd.': 'phaedo', 'Alc. 1': 'alcibiades', 'Hp. Ma.': 'hippiasmajor', 'Lach.': 'laches', 'Chrm.': 'charmides', 'Ion': 'ion', 'Prt.': 'protagoras', 'Meno': 'meno', 'Grg.': 'gorgias',
         'Phdr.': 'phaedrus', 'Symp.': 'psymposium', 'Tht.': 'theaetetus', 'Soph.': 'sophist', 'Plt.': 'statesman', 'Parm.': 'parmenides'}
def page(e):
    """'phaedrus-275' of an example, or None"""
    if e.get('anchor'): return e['anchor']
    m = re.match(r'Pl\. (.+?) (\d+)[a-e]', e['ref'])
    return f'{PLATO[m[1]]}-{m[2]}' if m and m[1] in PLATO and os.path.exists(os.path.join(DATA, PLATO[m[1]] + '.json')) else None
wn = lambda w: re.sub(r"[^\w’']", '', U.normalize('NFC', U.normalize('NFD', w).replace('\u0345', '').replace('\u0300', '\u0301')).lower()).replace("'", '’').replace('ʼ', '’')
TEXT = {}
def site(anchor):
    """(data, word numbers of the page and its neighbours)"""
    a = anchor.split('-'); f, pg = ('-'.join(a[:2]), a[2]) if a[0] in ('anabasis', 'cyropaedia', 'memorabilia') else (a[0], a[1])
    if f not in TEXT: TEXT[f] = json.load(open(os.path.join(DATA, f + '.json'), encoding='utf8'))
    d = TEXT[f]; k = next((k for k, p in enumerate(d['pages']) if str(p[0]) == pg), None)
    return None if k is None else (d, [i for p in d['pages'][max(0, k - 1):k + 2] for s in p[1] for i in range(s[2][0] - 1, s[2][1])])
def against_site(H):
    """words of examples from texts on the site whose lemma or parse is not that of the text, found by three words in a row; the pronouns of the reflexive class (their name differs on purpose) apart, and what handouts_token_fixes.tsv decides"""
    FX = {tuple(l.split('|')[:2]) + (l.split('|')[2].split('#')[0],) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'handouts_token_fixes.tsv'), encoding='utf8') if l[0] != '#' and l.count('|') == 4}; out = []
    for h in (H.values() if isinstance(H, dict) else H):
        D = h.get('D') or h
        for n, e in enumerate(h['examples'], 1):
            pg = page(e); sp = site(pg) if pg else None
            if not sp or e.get('tok'): continue
            d, idx = sp; sf = [wn(d['W'][i][0]) for i in idx]; ws = [D['W'][j] if j is not None else None for j in e['w']]
            for q in range(1, len(ws) - 1):
                if None in ws[q - 1:q + 2]: continue
                at = [x for x in range(1, len(sf) - 1) if sf[x - 1:x + 2] == [wn(ws[k][0]) for k in (q - 1, q, q + 1)]]
                if len(at) != 1: continue
                w = d['W'][idx[at[0]]]; want = (d['L'][w[1]][0], d['P'][w[2]][0]); got = (D['L'][ws[q][1]][0], D['P'][ws[q][2]][0])
                if want != got and not got[1].startswith(('reflexive', 'reciprocal')) and (h['id'], str(n), ws[q][0]) not in FX: out.append((h['id'], n, ws[q][0], want, got))
    return out
