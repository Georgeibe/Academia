#!/usr/bin/env python3
"""What is found of each form in the noun tables (data/nouns.json), by the strict rule of EDITORIAL.md §16: a form is shown plain only if this very noun has this very form in this very cell (number, case, gender)
in a text: a card of the site, or a word of the Attic prose of GLAUx outside the works of the site (tools/noun_att.json.gz). The same letters in another case, number or gender, or of another word, prove nothing.
One mark for a cell: a = every form of the cell is found, g = none, p = some; a form found nowhere stays in the table, grey. d = found in no text, but given by a dictionary (tools/noun_dict_forms.tsv).
Entry: [declension, model, gender, ten cells, ten marks, dual 'nom.acc.voc.|gen.dat.', five marks nom gen dat acc voc, {cell 0-14: one mark for each form in it}]; the last field only where a mark is p.
Nouns of two genders (mf): in the last field m = found as a masculine only, f = as a feminine only, a = both; found in one is p.
usage: noun_evidence.py            write the marks (run last after any change of the tables; tools/nominal_tables.py takes the marks from here)
       noun_evidence.py --check    exit 1 when a mark is not the one the evidence gives now
       noun_evidence.py --list LEMMA"""
import collections, functools, glob, gzip, json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CASE = ('nominative', 'genitive', 'dative', 'accusative', 'vocative'); nfc = lambda s: U.normalize('NFC', s); D = lambda s: U.normalize('NFD', s)
strip = lambda s: ''.join(c for c in D(s) if not U.combining(c))
ROW = lambda f: [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools', f), encoding='utf8') if l.strip() and l[0] != '#']
@functools.lru_cache(None)
def other():
    o = collections.defaultdict(list)
    for r in ROW('noun_lemmas.tsv'): o[r[0]].append(r[1])
    return o
def lemma_names(l): return [re.sub('[¹²³⁴]', '', l), *other().get(l, ())]
def norm(s):
    """acute for grave; one accent (the second comes from an enclitic, Smyth 183); no capital at the beginning of a sentence is taken away: a name and a common noun are two words"""
    s = D(s).replace('\u0300', '\u0301'); p = [i for i, c in enumerate(s) if c in '\u0301\u0342']; return nfc(s[:p[1]] + s[p[1] + 1:] if len(p) > 1 else s)
def same(cell, form, i):
    """is this word of a text this form of the table: accent, breathing, letters. A capital may be that of a sentence; movable ν only in the dative plural in -σι (Smyth 134); an elided word proves no full form"""
    f, c = norm(form), norm(cell)
    if f == c or i == 7 and c.endswith('ι') and f == c + 'ν': return True
    return c[:1] == c[:1].lower() and f[:1] != f[:1].lower() and (g := nfc(D(f)[:1].lower() + D(f)[1:])) is not None and (g == c or i == 7 and c.endswith('ι') and g == c + 'ν')
@functools.lru_cache(None)
def cards():
    """(lemma, cell 0-14) → {(form, gender or '-')} from the cards of the site; a card in crasis has another form and proves none"""
    O = collections.defaultdict(collections.Counter)
    for f in sorted(glob.glob(os.path.join(R, 'data', '*.json'))):
        d = json.load(open(f, encoding='utf8'))
        if not (isinstance(d, dict) and 'W' in d and 'P' in d): continue
        K = {}
        for i, p in enumerate(d['P']):
            m = re.match(r'noun: (\w+) (singular|plural|dual)(?: \(dualis\))?(?: (masculine|feminine|neuter|common))?$', p[0])
            if m and m[1] in CASE: K[i] = (CASE.index(m[1]) + {'singular': 0, 'plural': 5, 'dual': 10}[m[2]], {'c': '-'}.get((m[3] or '-')[0], (m[3] or '-')[0]))
        for w in d['W']:
            if w[1] is not None and w[2] in K: O[d['L'][w[1]][0], K[w[2]][0]][nfc(w[0]), K[w[2]][1]] += 1
    return O
@functools.lru_cache(None)
def corpus(): return json.loads(gzip.open(os.path.join(R, 'tools', 'noun_att.json.gz'), 'rt', encoding='utf8').read())
@functools.lru_cache(None)
def refused():
    """tools/noun_evidence_fixes.tsv: evidence of GLAUx read in its sentence and refused (wrong tag, another word of the same letters): lemma, cell, form"""
    return {(r[0], int(r[1]), r[2]) for r in ROW('noun_evidence_fixes.tsv')}
@functools.lru_cache(None)
def given():
    """cells whose form stands in a dictionary: tools/noun_dict_forms.tsv"""
    return {(r[0], int(r[1])) for r in ROW('noun_dict_forms.tsv')}
@functools.lru_cache(None)
def twins():
    """lemmas whose letters the site has for two words (Κόρινθος, Κόρινθος²): GLAUx has one lemma for both, so its words count only for the one whose gender they have, and for none if the genders agree"""
    N = json.load(open(os.path.join(R, 'data', 'nouns.json'), encoding='utf8')); B = collections.defaultdict(list)
    for l, v in N.items(): B[re.sub('[¹²³⁴]', '', l)].append((l, v[2]))
    return {l: {g for m, g in x if m != l} for x in B.values() if len(x) > 1 for l, _ in x}
def genders(v, i, form):
    """the genders in which this form of the plural may be found: σῖτος has the plural σῖτα, τά, and στάδιον also στάδιοι, οἱ (heteroclites, Smyth 281); else that of the noun"""
    c = v[3].split('|'); P = [y for j in (5, 8) for y in c[j].split('/') if y]
    if v[0] != 2 or not 5 <= i < 10 or v[2] not in 'mn': return v[2]
    n, m = any(strip(y).endswith('α') for y in P), any(strip(y).endswith(('οι', 'ους')) for y in P)
    if v[2] == 'm' and not n or v[2] == 'n' and not m: return v[2]
    e = strip(form); return 'n' if e.endswith('α') else 'm' if e.endswith(('οι', 'ους')) else 'mn' if n and m else 'n'
def found(lem, gender, i, form):
    """[(source, gender, tokens, place)] for one form in one cell"""
    out = [('site', g, n, '') for l in dict.fromkeys((lem, *other().get(lem, ()))) for (f, g), n in cards().get((l, i), {}).items() if same(form, f, i)]
    k = 'spd'[i // 5]; c = 'ngdav'[i % 5]
    for name in lemma_names(lem):
        for key, (h, a, at) in corpus().get(name, {}).items():
            if key[0] == k and key[2] == c and same(form, key[4:], i) and (lem, i, form) not in refused(): out.append(('hand' if h else 'auto', key[1] if key[1] in 'mfn' else '-', h + a, at))
    t = twins().get(lem, ())
    return [x for x in out if (x[1] == '-' or x[1] in gender) and not (x[0] != 'site' and t and (x[1] == '-' or any(x[1] in g for g in t)))]
def cells(v):
    """the forms of the fifteen cells"""
    d = (v[5] if len(v) > 5 and v[5] else '|').split('|'); return v[3].split('|') + [d[0], d[1], d[1], d[0], d[0]]
def marks(lem, v):
    """(ten marks, five marks of the dual, {cell: marks of its forms})"""
    s, X = '', {}
    for i, x in enumerate(cells(v)):
        if not x: s += '-'; continue
        o = ''
        for y in x.split('/'):
            G = {e[1] for e in found(lem, genders(v, i, y), i, y)}
            o += 'g' if not G else 'a' if v[2] != 'mf' or {'m', 'f'} <= G or '-' in G else 'm' if 'm' in G else 'f'
        s += 'a' if set(o) == {'a'} else 'g' if set(o) == {'g'} else 'p'
        if s[-1] == 'p': X[str(i)] = o
        if s[-1] == 'g' and (lem, i) in given(): s = s[:-1] + 'd'
    return s[:10], s[10:], X
def entry(lem, v):
    """the entry with the marks that the evidence gives"""
    if v[1] == 'indecl': return v
    a, b, X = marks(lem, v); dual = v[5] if len(v) > 5 else ''; out = [*v[:4], a]
    if dual or X: out += [dual, b if dual else '']
    return out + [X] if X else out
def main():
    p = os.path.join(R, 'data', 'nouns.json'); N = json.load(open(p, encoding='utf8'))
    if '--list' in sys.argv:
        l = sys.argv[sys.argv.index('--list') + 1]; v = N[l]; print(l, v)
        for i, x in enumerate(cells(v)):
            for y in x.split('/') if x else (): print(' ', 'spd'[i // 5], CASE[i % 5], y, found(l, v[2], i, y))
        return 0
    M = {l: entry(l, v) for l, v in N.items()}; bad = [l for l in N if N[l] != M[l]]; c = collections.Counter(x for v in M.values() for x in v[4] + (v[6] if len(v) > 6 else '')); del c['-']
    print(f'noun tables: {len(N)}; marks: {dict(c)}; ' + (f'not as the evidence gives them: {len(bad)} {bad[:8]}' if '--check' in sys.argv else f'changed: {len(bad)}'))
    if '--check' in sys.argv: return 1 if bad else 0
    if bad: json.dump(M, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
if __name__ == '__main__': sys.exit(main())
