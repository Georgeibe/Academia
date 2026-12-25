#!/usr/bin/env python3
"""What is found of each form in the noun tables (data/nouns.json), by the strict rule of EDITORIAL.md §16: a form is shown plain only if this very noun has this very form in this very cell (number, case, gender)
in a text: a card of the site, or a word of the Attic prose of GLAUx outside the works of the site (tools/noun_att.json.gz). The same letters in another case, number or gender, or of another word, prove nothing.
Two things are told apart: where the form is found, and how sure its parse is. One mark for a form:
  a  an ancient text, the parse checked: a card of an ancient work of the site; a sentence of GLAUx annotated by hand; a sentence of GLAUx read by an AI (tools/noun_evidence_read.tsv)
  u  an ancient text, but only the automatic parse of GLAUx, read by nobody
  s  only a study book of the site (Rouse, Cherny, Kühner, White): the sentence may be the author's own. A quotation compared with an edition of the ancient author (Yanzina, all phrases without ⚠; tools/noun_quotations.tsv) is an ancient text
  d  no text, but this very form stands in a dictionary (tools/noun_dict_forms.tsv)
  g  the pattern only; a form found nowhere stays in the table
The mark of a cell is that of its forms; p = they differ, then the last field has the mark of each.
Entry: [declension, model, gender, ten cells, ten marks, dual 'nom.acc.voc.|gen.dat.', five marks nom gen dat acc voc, {cell 0-14: one mark for each form in it}]; the last field only where a mark is p.
Nouns of two genders (mf): in the last field three marks for each form: as a masculine, as a feminine, and where the source does not tell the gender (παῖδες "common"), which proves neither of the two.
A homonym in LSJ (tools/noun_homonyms.tsv; κόρος "satiety" and "boy") for which the site has no two words: GLAUx has one lemma for all its meanings, so its word counts only after it was read in its sentence.
usage: noun_evidence.py            write the marks (run last after any change of the tables; tools/nominal_tables.py takes the marks from here)
       noun_evidence.py --check    exit 1 when a mark is not the one the evidence gives now
       noun_evidence.py --list LEMMA"""
import collections, functools, glob, gzip, json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); from table_check import movable
CASE = ('nominative', 'genitive', 'dative', 'accusative', 'vocative'); nfc = lambda s: U.normalize('NFC', s); D = lambda s: U.normalize('NFD', s)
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
def same(cell, form, i, card=False):
    """is this word of a text this form of the table: accent, breathing, letters. Movable ν only in the dative plural in -σι, -ξι, -ψι, accented or not (table_check.movable, Smyth 134); an elided word proves no full form. A name and a common noun are two words:
    a capital of the text stands for a small letter of the table only on a card, whose lemma was read and whose capital is that of a sentence (cards()); never in GLAUx, never the other way round"""
    f, c = norm(form), norm(cell); eq = lambda f: f == c or i == 7 and movable(c, 'dat.p') and f == c + 'ν'
    return eq(f) or card and c[:1] == c[:1].lower() and f[:1] != f[:1].lower() and eq(nfc(D(f)[:1].lower() + D(f)[1:]))
def starts(before):
    """does a sentence begin after these words"""
    b = before.rstrip(' \n«“"(—–‘[<†⟨'); return not b or b[-1] in '.;·:!?…'
STUDY = ('rouse', 'cherny-1', 'cherny-2', 'cherny-3', 'kuehner', 'white', 'yanzina')
@functools.lru_cache(None)
def unchecked_phrases():
    """Yanzina's phrases whose Greek could not be compared with an edition (⚠ under the phrase): [(lesson, number)]"""
    P = json.load(open(os.path.join(R, 'tools', 'yanzina', 'phrases.json'), encoding='utf8'))['lessons']; return [(l, x[0]) for l, v in P.items() for x in v if not x[3]]
def compared(text, page, section):
    """is this section of a study text the quotation of a named ancient place that was compared with an edition"""
    return text == 'yanzina' and (str(page), section) not in unchecked_phrases()
@functools.lru_cache(None)
def quoted():
    """tools/noun_quotations.tsv: single words of the other study books that stand in a quotation of a named ancient place, compared: (text, word number, form)"""
    return {(r[0], int(r[1]), r[2]) for r in ROW('noun_quotations.tsv')}
@functools.lru_cache(None)
def spoken():
    """tools/noun_capitals.tsv: cards of a common noun with a capital inside a sentence because a speech or a quotation opens there (τὸ Ἐγγύη πάρα δ’ ἄτη): (text, word number, form)"""
    return {(r[0], int(r[1]), r[2]) for r in ROW('noun_capitals.tsv')}
READ = 'mirh'      # DEVELOPMENT.md: annotated by hand, the token's own correction or a text read whole, read by AI, read by a person
def site_words(label):
    """every word of the site's cards whose parse label(text of the parse) → x is not None: (lemma, x, form, a | u | s). A small-letter lemma with a capital inside a sentence (Νύμφαις, Θεῶν Ὄχημα) is used as a name and
    proves no form of the common word: left out. ὅ τι: one form where ὅ and τι, both of ὅστις and with one parse, stand side by side in one section; each of the two alone proves nothing. A form of the dual
    (cells 10-14: one form for nominative, accusative, vocative, one for genitive and dative) counts only where the card was read, in a study book too. Used for nouns here, for adjectives and pronouns by adj_evidence.py, pron_evidence.py"""
    for f in sorted(glob.glob(os.path.join(R, 'data', '*.json'))):
        d = json.load(open(f, encoding='utf8')); text = os.path.basename(f)[:-5]
        if not (isinstance(d, dict) and 'W' in d and 'P' in d): continue
        K = {i: x for i, p in enumerate(d['P']) if (x := label(p[0])) is not None}
        for page, secs in (x[:2] for x in d['pages']):
            last = ''
            for n, txt, (a, b) in (x[:3] for x in secs):
                q = 0
                for k in range(a - 1, b):
                    w = d['W'][k]; j = txt.find(w[0], q); before = last + ' ' + txt[:j] if j >= 0 else 'x'; q = j + len(w[0]) if j >= 0 else q
                    if w[1] is None or w[2] not in K: continue
                    l = d['L'][w[1]][0]; form = nfc(w[0]); read = d['Q'][k] in READ
                    if l == 'ὅστις' and norm(form).lower() in ('ὅ', 'τι', 'τί'):
                        v = d['W'][k + 1] if k + 1 < b else None
                        if norm(form).lower() != 'ὅ' or not v or norm(v[0]) not in ('τι', 'τί') or v[1:3] != w[1:3] or not txt[q:].startswith(' ' + v[0]): continue
                        form = 'ὅ τι'; read = read and d['Q'][k + 1] in READ
                    if K[w[2]][0] >= 10 and not read: continue
                    if w[0][:1] != w[0][:1].lower() and l[:1] == l[:1].lower() and not starts(before) and (text, k + 1, w[0]) not in spoken(): continue
                    yield l, K[w[2]], form, 's' if text in STUDY and not compared(text, page, n) and (text, k + 1, w[0]) not in quoted() else 'a' if read else 'u'
                last = txt[-3:]
def noun_label(p):
    """the parse of a noun card → (cell 0-14, gender or '-'); a card in crasis has another form and proves none"""
    m = re.match(r'noun: (\w+) (singular|plural|dual)(?: \(dualis\))?(?: (masculine|feminine|neuter|common))?$', p)
    return (CASE.index(m[1]) + {'singular': 0, 'plural': 5, 'dual': 10}[m[2]], {'c': '-'}.get((m[3] or '-')[0], (m[3] or '-')[0])) if m and m[1] in CASE else None
@functools.lru_cache(None)
def cards():
    """(lemma, cell 0-14) → {(form, gender or '-', a | u | s)} from the cards of the site"""
    O = collections.defaultdict(collections.Counter)
    for l, (i, g), form, q in site_words(noun_label): O[l, i][form, g, q] += 1
    return O
@functools.lru_cache(None)
def corpus(): return json.loads(gzip.open(os.path.join(R, 'tools', 'noun_att.json.gz'), 'rt', encoding='utf8').read())
@functools.lru_cache(None)
def refused():
    """tools/noun_evidence_fixes.tsv: evidence of GLAUx read in its sentence and refused (wrong tag, another word of the same letters): lemma, cell, form"""
    return {(r[0], int(r[1]), r[2]) for r in ROW('noun_evidence_fixes.tsv')}
@functools.lru_cache(None)
def read():
    """tools/noun_evidence_read.tsv: evidence of GLAUx read in its sentence and confirmed: this noun in this meaning, this cell, this form → the gender that the sentence shows (only asked for nouns of two genders)"""
    return {(r[0], int(r[1]), r[2]): r[6] if len(r) > 6 else '' for r in ROW('noun_evidence_read.tsv')}
@functools.lru_cache(None)
def dual():
    """tools/dual_read.tsv: duals of GLAUx read in their sentences. (n noun | a adjective, numeral | p pronoun, lemma, cell 10-14) → [(form, gender or '-', place)]; the cell is the one the sentence shows, whatever the parse says"""
    o = collections.defaultdict(list)
    for r in ROW('dual_read.tsv'):
        if r[3] != '-': o[r[0], r[1], int(r[3])].append((r[4], r[2], r[5]))
    return o
@functools.lru_cache(None)
def tokens(): return json.loads(gzip.open(os.path.join(R, 'tools', 'dual_att.json.gz'), 'rt', encoding='utf8').read())
@functools.lru_cache(None)
def misread():
    """words of GLAUx annotated by hand as a dual that have a line of their own in dual_read.tsv: there the reading decides, not the annotation. (n | a, lemma of GLAUx, key of noun_att / adj_att, pron_att) → how many; only these are taken from the count,
    the other words with the same form and tag stay"""
    seen = {int(r[6]) for r in ROW('dual_read.tsv')}; o = collections.Counter()
    for i, f, place, form, lem, t, hand in tokens():
        if hand and i in seen:
            k = t[2] + t[6] + t[7]; o['a', lem, k + (t[8] if t[8] in 'cs' else '') + ('+' if t[0] == 'n' else '') + '|' + form] += 1
            if t[0] == 'n': o['n', lem, k + '|' + form] += 1
    return o
def dual_bad(rows, toks):
    """lines of dual_read.tsv that do not say what they must, or not of a word that stands in the source: the word id names one word of GLAUx (two equal forms of a section are two words), and its place, form, tag and lemma are those of the line"""
    T = {t[0]: t for t in toks}; bad = []; used = set(); import adj_evidence, pron_evidence; names = {'n': lemma_names, 'a': adj_evidence.lemma_names, 'p': pron_evidence.lemma_names}
    for r in rows:
        why = []; t = T.get(int(r[6])) if len(r) > 6 and r[6].isdigit() else None
        if len(r) != 11 or r[0] not in names: bad.append((r, 'not a line')); continue
        if not t: why.append('no such word in GLAUx')
        else:
            if f'{t[1]} {t[2]}' != r[5]: why.append('another place')
            if norm(t[3]) != norm(r[4]): why.append('another form')
            if t[5][2] + t[5][6] + t[5][7] != r[7]: why.append('another tag')
            if t[4] not in names[r[0]](r[1]): why.append('another lemma')
            if t[0] in used: why.append('read twice')
            used.add(t[0])
        if r[3] not in ('-', '10', '11', '12', '13', '14') or r[3] != '-' and (r[3] in ('11', '12')) != ''.join(c for c in D(r[4]) if U.combining(c) == 0).endswith(('οιν', 'αιν', 'ων')): why.append('cell')
        if r[2] not in ('m', 'f', 'n', '-') or r[0] == 'n' and r[2] == '-' and r[3] != '-': why.append('gender')
        if not r[8].strip() or r[3] == '-' and not re.match('open: |not a dual: ', r[8]): why.append('ground')
        if 'AI' not in r[9] or not re.fullmatch(r'\d{4}-\d\d-\d\d', r[10]): why.append('reader or date')
        if why: bad.append((r[:7], '; '.join(why)))
    return bad
@functools.lru_cache(None)
def homonyms():
    """lemmas of data/nouns.json with several entries of the same letters in LSJ: tools/noun_homonyms.tsv"""
    return {r[0] for r in ROW('noun_homonyms.tsv')}
@functools.lru_cache(None)
def given():
    """forms that stand in a dictionary: tools/noun_dict_forms.tsv, (lemma, cell, form); another form of the same cell is not given by it"""
    return {(r[0], int(r[1]), r[2]) for r in ROW('noun_dict_forms.tsv')}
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
    """[(mark a u s, gender, tokens, place)] for one form in one cell"""
    out = [(q, g, n, 'site') for l in dict.fromkeys((lem, *other().get(lem, ()))) for (f, g, q), n in cards().get((l, i), {}).items() if same(form, f, i, True)]; mine = len(out)
    k = 'spd'[i // 5]; c = 'ngdav'[i % 5]; seen = i < 10 and (lem, i, form) in read()      # a dual: dual_read.tsv, place by place
    if (i >= 10 or (lem, i, form) not in refused()) and (seen or lem not in homonyms()):
        for name in lemma_names(lem):
            for key, (h, a, at) in corpus().get(name, {}).items():
                if key[0] == k and key[2] == c and same(form, key[4:], i) and (i < 10 or (h := h - misread().get(('n', name, key), 0)) > 0): out.append(('a' if h or seen else 'u', seen and read()[lem, i, form] or (key[1] if key[1] in 'mfn' else '-'), h + a, at))
    out += [('a', g, 1, at) for f, g, at in dual().get(('n', lem, i), ()) if same(form, f, i)]; t = twins().get(lem, ())
    return [x for n, x in enumerate(out) if (x[1] == '-' or x[1] in gender) and not (n >= mine and t and (x[1] == '-' or any(x[1] in g for g in t)))]
BEST = lambda q: next((x for x in 'aus' if x in q), 'g')
def cells(v):
    """the forms of the fifteen cells"""
    d = (v[5] if len(v) > 5 and v[5] else '|').split('|'); return v[3].split('|') + [d[0], d[1], d[1], d[0], d[0]]
def marks(lem, v):
    """(ten marks, five marks of the dual, {cell: marks of its forms})"""
    s, X = '', {}
    for i, x in enumerate(cells(v)):
        if not x: s += '-'; continue
        o = []
        for y in x.split('/'):
            E = found(lem, genders(v, i, y), i, y); z = 'd' if (lem, i, y) in given() else 'g'
            if v[2] != 'mf': q = BEST({e[0] for e in E}); o.append(z if q == 'g' else q)
            else: q = ''.join(BEST({e[0] for e in E if e[1] == g}) for g in 'mf-'); o.append('ggd' if q == 'ggg' and z == 'd' else q)
        if v[2] != 'mf': s += o[0] if len(set(o)) == 1 else 'p'
        else:
            one = {q[0] if q[0] == q[1] != 'g' else 'g' if q == 'ggg' else 'd' if q == 'ggd' else 'p' for q in o}; s += one.pop() if len(one) == 1 else 'p'
        if s[-1] == 'p': X[str(i)] = ''.join(o)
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
            for y in x.split('/') if x else (): print(' ', 'spd'[i // 5], CASE[i % 5], y, found(l, genders(v, i, y), i, y))
        return 0
    M = {l: entry(l, v) for l, v in N.items()}; bad = [l for l in N if N[l] != M[l]]; c = collections.Counter(x for v in M.values() for x in v[4] + (v[6] if len(v) > 6 else '')); del c['-']
    print(f'noun tables: {len(N)}; marks: {dict(c)}; ' + (f'not as the evidence gives them: {len(bad)} {bad[:8]}' if '--check' in sys.argv else f'changed: {len(bad)}'))
    if '--check' in sys.argv: return 1 if bad else 0
    if bad: json.dump(M, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
if __name__ == '__main__': sys.exit(main())
