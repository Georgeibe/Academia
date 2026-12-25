#!/usr/bin/env python3
"""What is found of each form in the adjective tables (data/adjs.json), by the rule of the nouns (EDITORIAL.md §16; tools/noun_evidence.py, whose functions for letters, accents, movable ν, capitals, cards and quotations are used here).
A form counts only for this very adjective in this very cell: gender, number, case and degree. The same letters in another gender, case, number or degree, or of another word, prove nothing.
Marks a u s d g (what each means: noun_evidence.py), one for each cell of each gender; p = the forms of the cell differ.
- Gender: the masculine and the feminine of an adjective of two endings each have their own mark, though the page has one column for them. A source that does not tell the gender proves the form, but none of the genders.
- Degree: a table holds one degree, mostly the positive (tools/adj_degree.tsv names the others: πρότερος, ἐλάττων); a word counts only if it is tagged with this very degree. Exceptions one by one: tools/adj_degree_tags.tsv.
- Used as a noun (οἱ σοφοί, tagged or parsed as a noun) it is still this adjective, unless the site has a noun of its own for it (data/nouns.json: ἀδελφός, δοῦλος): then it belongs to the noun.
- Crasis (τἀγαθά), elision (ἀγάθ’) and dialect forms are other forms and prove no full Attic form; an adverb is no adjective.
- Homonyms in LSJ (tools/adj_homonyms.tsv), words with an index of the site (Λύκιος²), and forms that a noun of the site has in the same cell (Βυζάντιον the city, μουσική the art): GLAUx counts only after reading (tools/adj_evidence_read.tsv; refused: adj_evidence_fixes.tsv).
Entry: [m, f, n: ten cells each; three rows of ten marks; kind 0 three endings, 1 one form for m. and f., 2 no gender; three duals 'nom.acc.voc.|gen.dat.'; three rows of five marks nom gen dat acc voc; 1 = an ordinary adjective with a
        dual; details]. The last four only where needed, 0 for one that is missing before a later one. Details: {gender + cell (m0 … n14): a mark for each form of a cell marked p; c + cell: {form: mark} of what is found where the gender is not told}
usage: adj_evidence.py            write the marks (after any change of the tables, cards or evidence; tools/nominal_tables.py takes the marks from here)
       adj_evidence.py --check    exit 1 when a mark is not the one the evidence gives now
       adj_evidence.py --list LEMMA"""
import collections, functools, gzip, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import noun_evidence as ne
from noun_evidence import ROW, CASE, BEST, same, dual, misread
LAB = re.compile(r'(adjective|numeral|noun|(?:\w+ )?pronoun): (\w+) (singular|plural|dual)(?: \(dualis\))?(?: (masculine|feminine|neuter|common))?(?: \((comparative|superlative)\))?$')
@functools.lru_cache(None)
def other():
    o = collections.defaultdict(list)
    for r in ROW('adj_lemmas.tsv'): o[r[0]].append(r[1])
    return o
@functools.lru_cache(None)
def noun_forms():
    """(gender, cell, form) of every noun of the site: where a noun has the same letters in the same cell (Βυζάντιον, ἱερόν, μουσική, θεαταί), GLAUx often puts it under the adjective"""
    N = json.load(open(os.path.join(R, 'data', 'nouns.json'), encoding='utf8')); return {(g, i, ne.norm(y)) for v in N.values() if v[1] != 'indecl' for i, x in enumerate(ne.cells(v)) for y in x.split('/') if y for g in ('mf' if v[2] == 'mf' else v[2])}
def lemma_names(l): return [re.sub('[¹²³⁴]', '', l), *other().get(l, ())]
def label(p):
    """the parse of a card → (cell 0-14, gender or '-', degree '' c s, is it parsed as a noun)"""
    m = LAB.match(p)
    return (CASE.index(m[2]) + {'singular': 0, 'plural': 5, 'dual': 10}[m[3]], {'c': '-'}.get((m[4] or '-')[0], (m[4] or '-')[0]), (m[5] or '')[:1], m[1] == 'noun') if m and m[2] in CASE else None
@functools.lru_cache(None)
def cards():
    """(lemma, cell 0-14) → {(form, gender or '-', degree, parsed as a noun, a | u | s)}"""
    O = collections.defaultdict(collections.Counter)
    for l, (i, g, d, n), form, q in ne.site_words(label): O[l, i][form, g, d, n, q] += 1
    return O
@functools.lru_cache(None)
def corpus(): return json.loads(gzip.open(os.path.join(R, 'tools', 'adj_att.json.gz'), 'rt', encoding='utf8').read())
@functools.lru_cache(None)
def own_noun():
    """lemmas that have a table of their own as nouns"""
    return set(json.load(open(os.path.join(R, 'data', 'nouns.json'), encoding='utf8')))
@functools.lru_cache(None)
def degree(): return {r[0]: r[1] for r in ROW('adj_degree.tsv')}
@functools.lru_cache(None)
def degree_tags():
    """(lemma, lemma of GLAUx, tag of degree) that counts though it is not the degree of the table: tools/adj_degree_tags.tsv, each with its ground"""
    return {(r[0], r[1], r[2].strip('-')) for r in ROW('adj_degree_tags.tsv')}
def degree_ok(lem, name, d):
    """is a word of this lemma (name: the site's or GLAUx's), tagged with this degree ('' c s), of the degree of the table? No tag means the positive; under the very lemma of a table that is itself a comparative or
    superlative (πρῶτος, ὕστερος) it only means that nobody wrote the degree down, for this lemma has no other"""
    D = degree().get(lem, ''); return d == D or bool(D) and not d and name == lemma_names(lem)[0] or (lem, name, d) in degree_tags()
@functools.lru_cache(None)
def homonyms(): return {r[0] for r in ROW('adj_homonyms.tsv')}
@functools.lru_cache(None)
def read():
    """(lemma, gender + cell of the tag, form) → '-' where the sentence does not show the gender, else ''"""
    return {(r[0], r[1], r[2]): r[6] if len(r) > 6 else '' for r in ROW('adj_evidence_read.tsv')}
@functools.lru_cache(None)
def refused(): return {(r[0], r[1], r[2]) for r in ROW('adj_evidence_fixes.tsv')}
@functools.lru_cache(None)
def given(): return {(r[0], r[1], r[2]) for r in ROW('adj_dict_forms.tsv')}
def found(lem, i, form, kind=0, att=None, deg=None, skip=None):
    """[(mark a u s, gender m f n or '-', tokens, place)] for one form in one cell, all genders; kind 2 = a word without genders: every source counts for the one column.
    For tools/degree_tables.py: att = another collection of words of GLAUx, deg = the degree that the table has (then only words with this very degree), skip(gender, cell) = tags that prove nothing before they are read"""
    own = lemma_names(lem)[0]; ok = lambda name, d, noun, seen=False: (d == deg if deg else degree_ok(lem, name, d)) and (seen or not (noun and lem in own_noun())); g_ = lambda g: '*' if kind == 2 else g
    out = [(q, g_(g), n, 'site') for (f, g, d, noun, q), n in cards().get((lem, i), {}).items() if ok(own, d, noun) and same(form, f, i, True)]; k = 'spd'[i // 5]; c = 'ngdav'[i % 5]
    for name in lemma_names(lem):
        for key, (h, a, at) in (corpus() if att is None else att).get(name, {}).items():
            tag, f = key.split('|', 1)
            g = tag[1] if tag[1] in 'mfn' else '-'; x = (lem, f'{g}{i}', form); seen = i < 10 and x in read()      # a dual: dual_read.tsv, place by place
            if tag[0] != k or tag[2] != c or not ok(name, tag[3:].strip('+'), tag.endswith('+'), seen) or not same(form, f, i): continue
            if i >= 10: h -= misread().get(('a', name, key), 0)
            if i < 10 and x in refused() or not seen and (skip and skip(g, i) or i >= 10 and h < 1 or lem in homonyms() or lem[-1] in '¹²³⁴' or (g, i, ne.norm(form)) in noun_forms()): continue
            out.append(('a' if h or seen else 'u', g_(seen and read()[x] or g), h + a, at))
    return out + [('a', g_(g), 1, at) for f, g, at in dual().get(('a', lem, i), ()) if same(form, f, i)]
def cells(v, g):
    """the forms of the fifteen cells of one gender"""
    d = (v[7][g] if len(v) > 7 and v[7] else '|').split('|'); return v[g].split('|') + [d[0], d[1], d[1], d[0], d[0]]
def marks(lem, v, find=None, gave=None):
    """(three rows of fifteen marks, details); find, gave: the evidence, here that of the adjectives; pron_evidence.py gives its own"""
    find, gave = find or found, gave or given
    S, X, C = ['', '', ''], {}, collections.defaultdict(dict)
    for g in range(3):
        for i, x in enumerate(cells(v, g)):
            if not x: S[g] += '-'; continue
            o = ''
            for y in x.split('/'):
                E = find(lem, i, y, v[6]); q = BEST({e[0] for e in E if e[1] in ('*', 'mfn'[g])}); o += 'd' if q == 'g' and (lem, f'{"mfn"[g]}{i}', y) in gave() else q
                c = BEST({e[0] for e in E if e[1] == '-'})
                if 'ausg'.index(c) < 'ausg'.index(q): C[i][y] = c      # known better without a gender than for this one
            S[g] += o[0] if len(set(o)) == 1 else 'p'
            if S[g][-1] == 'p': X[f'{"mfn"[g]}{i}'] = o
    for i, c in C.items(): X[f'c{i}'] = c
    return S, X
def entry(lem, v, find=None, gave=None):
    """the entry with the marks that the evidence gives"""
    if v == 'indecl': return v
    S, X = marks(lem, v, find, gave); tail = [v[7] if len(v) > 7 and v[7] else 0]; tail += [[s[10:] for s in S] if tail[0] else 0, 1 if len(v) > 9 and v[9] else 0, X or 0]
    while tail and not tail[-1]: tail.pop()
    return [*v[:3], *(s[:10] for s in S), v[6], *tail]
def main():
    p = os.path.join(R, 'data', 'adjs.json'); A = json.load(open(p, encoding='utf8'))
    if '--list' in sys.argv:
        l = sys.argv[sys.argv.index('--list') + 1]; v = A[l]; print(l, v)
        for i in range(15):
            for y in dict.fromkeys(y for g in range(3) for y in cells(v, g)[i].split('/') if y): print(' ', 'spd'[i // 5], CASE[i % 5], y, found(l, i, y, v[6]))
        return 0
    M = {l: entry(l, v) for l, v in A.items()}; bad = [l for l in A if A[l] != M[l]]; c = collections.Counter(x for v in M.values() if v != 'indecl' for s in v[3:6] + (v[8] if len(v) > 8 and v[8] else []) for x in s); del c['-']
    print(f'adjective tables: {len(A)}; marks: {dict(c)}; ' + (f'not as the evidence gives them: {len(bad)} {bad[:8]}' if '--check' in sys.argv else f'changed: {len(bad)}'))
    if '--check' in sys.argv: return 1 if bad else 0
    if bad: json.dump(M, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
if __name__ == '__main__': sys.exit(main())
