#!/usr/bin/env python3
"""What is found of each form in the pronoun tables (data/prons.json), by the rule of the nouns and adjectives (EDITORIAL.md §16); letters, accents, movable ν, capitals, cards and quotations: tools/noun_evidence.py, the marks a u s d g p
and the form of the entry: tools/adj_evidence.py (without degrees). What is different in pronouns:
- Gender. Kind 0 (οὗτος, ἑαυτοῦ): each gender for itself, a source without a gender proves none. Kind 1 (τίς, τις, οὔτις): the sources call the form of masculine and feminine "common"; the table has one column "m./f." and its mark
  says that the form is found there, not in which of the two. Kind 2 (ἐγώ, σύ, ἕ): no gender.
- Accent. Of σοῦ/σου, ἐμοί/μοι, ἕ/ἑ each form has its own evidence: σου is no proof of σοῦ, nor σοῦ of σου. An enclitic without its accent (τινος) is the form of the table (τινός) where the cell has no other form of these letters; so is an
  accentless form that has the accent of the next enclitic (μού τι).
- Two words. ὅ τι: the cards have ὅστις on ὅ and on τι; it counts only where the two stand side by side with one parse. ἡμῶν αὐτῶν, σφᾶς αὐτούς as the plural of the reflexives: the same two words also mean "us ourselves", so they count only where the sentence was read and is reflexive
  (tools/pron_evidence_read.tsv).
- Genitive and dative of the dual are one form, nominative, accusative and vocative another; the automatic parse of GLAUx calls nearly every τούτοιν a dative (of 25 places read, 22 were genitives): for the dual no source proves anything before the sentence was read, a card of the site no more than GLAUx.
- ἔγωγε, οὑτοσί, elided forms (μ’, ταῦτ’) and crasis (κἀμοί, ταὐτά) are other forms and prove no full one.
usage: pron_evidence.py            write the marks (after any change of the tables, cards or evidence; tools/nominal_tables.py takes the marks from here)
       pron_evidence.py --check    exit 1 when a mark is not the one the evidence gives now
       pron_evidence.py --list LEMMA"""
import collections, functools, gzip, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import noun_evidence as ne, adj_evidence as ae
from noun_evidence import ROW, CASE, dual, misread
ENCLITIC = {'τις', 'ἐγώ', 'σύ', 'ἕ', 'σφεῖς', 'νιν', 'μιν'}
@functools.lru_cache(None)
def other():
    o = collections.defaultdict(list)
    for r in ROW('pron_lemmas.tsv'): o[r[0]].append(r[1])
    return o
def lemma_names(l): return [re.sub('[¹²³⁴]', '', l), *other().get(l, ())]
def label(p):
    x = ae.label(p); return x[:2] if x and not x[2] else None
@functools.lru_cache(None)
def cards():
    """(lemma, cell 0-14) → {(form, gender or '-', a | u | s)}"""
    O = collections.defaultdict(collections.Counter)
    for l, (i, g), form, q in ne.site_words(label): O[l, i][form, g, q] += 1
    return O
@functools.lru_cache(None)
def corpus(): return json.loads(gzip.open(os.path.join(R, 'tools', 'pron_att.json.gz'), 'rt', encoding='utf8').read())
@functools.lru_cache(None)
def homonyms(): return {r[0] for r in ROW('pron_homonyms.tsv')}
@functools.lru_cache(None)
def read(): return {(r[0], r[1], r[2]): r[3] for r in ROW('pron_evidence_read.tsv')}
@functools.lru_cache(None)
def refused(): return {(r[0], r[1], r[2]) for r in ROW('pron_evidence_fixes.tsv')}
@functools.lru_cache(None)
def given(): return {(r[0], r[1], r[2]) for r in ROW('pron_dict_forms.tsv')}
bare = lambda s: ne.nfc(''.join(c for c in ne.D(s) if c not in '\u0300\u0301\u0342'))
def same(lem, cell, y, form, i, card=False):
    """is this word of a text the form y of this cell (its forms joined by /)"""
    if 'ὅ τι' in (y, form): return y == form      # noun_evidence.site_words puts the two words together
    if ne.same(y, form, i, card): return True
    f, x = ne.norm(form), ne.norm(y); acc = lambda s: bare(s) != s
    return lem in ENCLITIC and acc(f) != acc(x) and ne.same(bare(x), bare(f), i, card) and not any(z != y and bare(ne.norm(z)) == bare(x) for z in cell.split('/'))
def found(lem, i, form, kind=0, cell=None):
    """[(mark a u s, gender m f n, '-' not told, '*' no gender, tokens, place)] for one form in one cell"""
    cell = cell or form; g_ = lambda g: '*' if kind == 2 else 'm' if kind == 1 and g != 'n' else g; k = 'spd'[i // 5]; c = 'ngdav'[i % 5]; out = []
    out += [('a', g_(g), 1, read()[lem, f'{g}{i}', form]) for g in 'mfn' if i < 10 and (lem, f'{g}{i}', form) in read()]      # read in its sentence: counts whatever the automatic parse says
    if ' ' in form and form != 'ὅ τι': return out
    for l in lemma_names(lem): out += [(q, g_(g), n, 'site') for (f, g, q), n in cards().get((l, i), {}).items() if (q != 'u' or i < 10) and same(lem, cell, form, f, i, True)]
    for name in lemma_names(lem):
        for key, (h, a, at) in corpus().get(name, {}).items():
            tag, f = key.split('|', 1); g = tag[1] if tag[1] in 'mfn' else '-'; x = (lem, f'{g}{i}', form); seen = i < 10 and x in read()      # a dual: dual_read.tsv, word by word
            if i >= 10: h -= misread().get(('a', name, key), 0)
            if tag[0] != k or tag[2] != c or tag[3:].strip('+') or not same(lem, cell, form, f, i) or i < 10 and x in refused() or not seen and (lem in homonyms() or i >= 10 and h < 1): continue
            out.append(('a' if h or seen else 'u', g_(g), h + a, at))
    return out + [('a', g_(g), 1, at) for f, g, at in dual().get(('p', lem, i), ()) if same(lem, cell, form, f, i)]
def entry(lem, v):
    """the entry with the marks that the evidence gives"""
    C = {(i, y): x for g in range(3) for i, x in enumerate(ae.cells(v, g)) for y in x.split('/')}
    return ae.entry(lem, v, lambda l, i, y, kind: found(l, i, y, kind, C[i, y]), given)
def main():
    p = os.path.join(R, 'data', 'prons.json'); P = json.load(open(p, encoding='utf8'))
    if '--list' in sys.argv:
        l = sys.argv[sys.argv.index('--list') + 1]; v = P[l]; print(l, v)
        for i in range(15):
            for x in dict.fromkeys(ae.cells(v, g)[i] for g in range(3)):
                for y in x.split('/') if x else (): print(' ', 'spd'[i // 5], CASE[i % 5], y, found(l, i, y, v[6], x))
        return 0
    M = {l: entry(l, v) for l, v in P.items()}; bad = [l for l in P if P[l] != M[l]]; c = collections.Counter(x for v in M.values() for s in v[3:6] + (v[8] if len(v) > 8 and v[8] else []) for x in s); del c['-']
    print(f'pronoun tables: {len(P)}; marks: {dict(c)}; ' + (f'not as the evidence gives them: {len(bad)} {bad[:8]}' if '--check' in sys.argv else f'changed: {len(bad)}'))
    if '--check' in sys.argv: return 1 if bad else 0
    if bad: json.dump(M, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
if __name__ == '__main__': sys.exit(main())
