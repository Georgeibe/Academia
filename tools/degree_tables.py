#!/usr/bin/env python3
"""Tables of the comparatives and superlatives: data/degs.json, from tools/degrees.tsv (one line for each formation: βελτίων, ἀμείνων and κρείττων are three words, not one table).
Declension: -τερος, -τατος, -ιστος like ἄξιος / ἀγαθός, recessive (Smyth 287, 313, 318); -ίων, -ων like βελτίων, two endings, with the short forms βελτίω, βελτίους beside βελτίονα, βελτίονες, βελτίονας (Smyth 293); the vocative singular is the
nominative-accusative of the neuter. The neuter of -ων is written out in the line, because its accent depends on the quantity of the vowel (μεῖζον, ἔλαττον, θᾶττον). ων- is a word without the short forms: πλέων has πλέονες, but πλείους, πλείω belong to πλείων (LSJ πλείων, FORMS: Attic inscriptions have ει before ου and ω always).
What is found of each form: the rule of tools/adj_evidence.py (EDITORIAL.md §16) for this formation, gender, number, case and degree; words of GLAUx: tools/deg_att.json.gz (noun_attest.py --degrees).
data/degs.json: {"deg": {lemma of the cards: [[comparatives], [superlatives]]} (no key L, T or W: that is a text of the site; a form "=lemma:nominative" is the table of another lemma, whose word serves as a degree of this one too: κρείττων for ἀγαθός), "tab": {nominative: entry as in data/adjs.json},
"adv": {lemma: [[comparative adverbs], [superlative adverbs]]} without declension, "own": {lemma: degree} where the table of data/adjs.json is itself a comparative or superlative, "gl": {nominative: [en, ru, ka]} meanings of the irregular formations (degree_meanings.tsv)}
Words that lawfully stand outside their cell (dialect of a quotation; a crasis that the rule does not open): tools/degree_known.tsv
usage: degree_tables.py            write data/degs.json
       degree_tables.py --check    exit 1 when the file is not what the lines and the evidence give, or a card stands against its table
       degree_tables.py --cards    every comparative and superlative of the cards that is not in the cell of its parse
       degree_tables.py --stats    evidence counted by cells, by variants in the cells and by different spellings, dual included
       degree_tables.py --list NOMINATIVE"""
import collections, functools, glob, gzip, json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import noun_evidence as ne, adj_evidence as ae, nominal_forms as nf
from noun_evidence import ROW
nfc = lambda s: U.normalize('NFC', s); D = lambda s: U.normalize('NFD', s); ACC = '\u0300\u0301\u0342'
bare = lambda s: nfc(''.join(c for c in D(s) if c not in ACC))
VOW = 'αεηιουω'
def acute(stem):
    """the acute on the last vowel of a stem without an accent; a diphthong carries it on its second letter, before the iota subscript"""
    s = D(stem); p = max(i for i, c in enumerate(s) if c.lower() in VOW); j = p + 1
    while j < len(s) and U.combining(s[j]) and s[j] != '\u0345': j += 1
    return nfc(s[:j] + '\u0301' + s[j:])
def circumflex(s): return nfc(D(s).replace('\u0301', '\u0342'))
def vowel_stem(nom, fem):
    """-τερος, -τατος, -ιστος: [ten cells m, f, n], duals. πλεῖστος, ῥᾷστος, λῷστος: the long vowel stands in the penult and has the circumflex before a short ending"""
    st = nfc(nom)[:-2]; b = bare(st); near = '\u0342' in D(st); far = None
    m = re.match(r'(.*)(τερ|τατ|ιστ)$', b)
    if near: s = st; l = acute(b)                               # πλεῖστ-, πλείστ-
    else:
        if not m: raise ValueError(nom)
        s = acute(m[1]) + m[2]; l = m[1] + {'τερ': 'τέρ', 'τατ': 'τάτ', 'ιστ': 'ίστ'}[m[2]]
        if m[2] == 'ιστ' and '\u0308' in D(st): l = acute(b)
    e = {'α': ('α', 'ας', 'ᾳ', 'αν'), 'η': ('η', 'ης', 'ῃ', 'ην')}[fem]
    M = [s + 'ος', l + 'ου', l + 'ῳ', s + 'ον', s + 'ε', s + 'οι', l + 'ων', l + 'οις', l + 'ους', s + 'οι']
    F = [l + e[0], l + e[1], l + e[2], l + e[3], l + e[0], s + 'αι', l + 'ων', l + 'αις', l + 'ας', s + 'αι']
    N = [s + 'ον', l + 'ου', l + 'ῳ', s + 'ον', s + 'ον', s + 'α', l + 'ων', l + 'οις', s + 'α', s + 'α']
    return [list(map(nfc, x)) for x in (M, F, N)], [f'{l}ω|{l}οιν', f'{l}α|{l}αιν', f'{l}ω|{l}οιν'], 0
def on_stem(nom, neut, short=True):
    l = nfc(nom)[:-2]; b = bare(l); o = b + 'όν'; L = l + 'ονα'; S = l + 'ω'; P = l + 'ους'; j = lambda a, c: f'{a}/{c}' if short else a
    M = [nom, l + 'ονος', l + 'ονι', j(L, S), neut, j(l + 'ονες', P), o + 'ων', l + 'οσι', j(l + 'ονας', P), j(l + 'ονες', P)]
    N = [neut, l + 'ονος', l + 'ονι', neut, neut, j(L, S), o + 'ων', l + 'οσι', j(L, S), j(L, S)]
    d = f'{l}ονε|{o}οιν'; return [list(map(nfc, x)) for x in (M, M, N)], [nfc(d)] * 3, 1
def table(nom, model, neut=''):
    C, d, kind = on_stem(nom, neut, model == 'ων') if model[:2] == 'ων' else vowel_stem(nom, 'α' if model == 'τερος' else 'η'); return ['|'.join(x) for x in C] + ['-' * 10] * 3 + [kind, d, 0, 1]
@functools.lru_cache(None)
def lines():
    """[lemma, degree c | s, nominative, model τερος | τατος | ιστος | ων | adv | =, neuter of -ων, or the owner lemma of a table named with =, source, date]"""
    return ROW('degrees.tsv')
@functools.lru_cache(None)
def corpus(): return json.loads(gzip.open(os.path.join(R, 'tools', 'deg_att.json.gz'), 'rt', encoding='utf8').read())
def adverbial(g, i, d): return g == 'n' and (i in (0, 3) if d == 'c' else i in (5, 8))
def found(lem, i, form, d):
    """[(mark, gender, tokens, place)] of one form in one cell, of this lemma and this degree. GLAUx tags the adverbs ἧττον, κάλλιστα as neuters of the adjective, so its neuter singular of a comparative and neuter plural of a superlative
    (nominative, accusative) prove nothing; the cards of the site keep the two apart. A dual counts only from a card that was read"""
    out = [(q, g, n, 'site') for (f, g, x, noun, q), n in ae.cards().get((lem, i), {}).items() if x == d and ne.same(form, f, i, True)]
    if i >= 10 or lem in ae.homonyms(): return out
    for name in ae.lemma_names(lem):
        for key, (h, a, at) in corpus().get(name, {}).items():
            tag, f = key.split('|', 1); g = tag[1] if tag[1] in 'mfn' else '-'
            if tag[0] == 'spd'[i // 5] and tag[2] == 'ngdav'[i % 5] and tag[3:] == d and not adverbial(g, i, d) and ne.same(form, f, i): out.append(('a' if h else 'u', g, h + a, at))
    return out
def tables():
    """nominative → entry; the evidence of every lemma that names the table (ὕστατος stands under ὕστερος and under its own lemma). A dual that no text has is left out, as in data/adjs.json"""
    T = {}; who = collections.defaultdict(list)
    for l, d, nom, model, *_ in lines():
        if model != 'adv': who[nom].append(l)
    for l, d, nom, model, neut, src, *_ in lines():
        if model in ('adv', '='): continue
        if nom in T: raise ValueError(f'{nom} twice')
        given = {(l, 'm0', nom)} if 'LSJ ' + nom in src else set(); e = lambda v: ae.entry(l, v, lambda lem, i, y, kind: [x for m in who[nom] for x in found(m, i, y, d)], lambda: given)
        v = table(nom, model, neut); T[nom] = e(v)
        if not set(''.join(T[nom][8])) - set('g-'): T[nom] = e(v[:7])
    return T
def build():
    L, A = {}, {}
    for l, d, nom, model, own, *_ in lines(): (A if model == 'adv' else L).setdefault(l, [[], []])[d == 's'].append(f'={own}:{nom}' if model == '=' else nom)
    return {'deg': L, 'tab': tables(), 'adv': A, 'own': {l: d for l, d in ae.degree().items() if l in L or l in A}, 'gl': {r[0]: r[1:4] for r in ROW('degree_meanings.tsv')}}
ELI = '’᾽\''
def rough(word):
    """does this word of the text begin with a rough breathing (on its first vowel or diphthong; ῥ aspirates nothing)"""
    s = D((word or '').lstrip('«“"(—–‘[<†⟨ ')); m = re.match('[αεηιουω][αεηιουω]?[\u0300-\u036f]*', s, re.I); return bool(m) and '\u0314' in m[0]
def elided(word, form, nxt=None):
    """is word (norm, small, with its elision mark) this form with its last vowel gone? By the vowels of tools/verb_forms.py (spelled) that a declined word or adverb can lose: short α, ε, ι, ο, never a consonant, a diphthong, η, ω, υ
    or the long ᾱ of the feminine (-τέρᾱ). π, τ, κ are written φ, θ, χ before a word with a rough breathing, and only there (Smyth 124): nxt = the next word of the text"""
    if word[-1:] not in ELI or form[-1:] not in tuple('αειο') or re.search('[αεου]ι$', form) or form.endswith('τέρα'): return False
    f, c = word[:-1], form[:-1]; h = {'τ': 'θ', 'π': 'φ', 'κ': 'χ'}.get(c[-1:]); return f == (c[:-1] + h if h and rough(nxt) else c)
def like(word, form, nxt=None):
    """the word of the text is this form, capital or not, whole or elided before nxt (μάλιστ’, φίλταθ’ before a rough breathing)"""
    f, c = ne.norm(word).lower(), ne.norm(form).lower(); return f == c or elided(f, c, nxt)
# what the contraction leaves (Smyth 62, 63, 66, 68): (first word, cell of the article | '', first vowel of the second word, smooth) → the beginning of the crasis; whatever is not named here is refused and has to stand in degree_known.tsv
CRASIS = {**{('ὁ', c, v): x for c in ('n0', 'n3') for v, x in (('ε', 'τοὐ'), ('ο', 'τοὐ'), ('α', 'τἀ'))}, **{('ὁ', c, v): 'τἀ' for c in ('n5', 'n8') for v in 'αε'}, **{('ὁ', c + '1', v): x for c in 'mn' for v, x in (('ε', 'τοὐ'), ('ο', 'τοὐ'), ('α', 'τἀ'))},
          **{('ὁ', c + '2', v): x for c in 'mn' for v, x in (('ε', 'τὠ'), ('ο', 'τὠ'), ('α', 'τἀ'))}, ('ὁ', 'm0', 'α'): 'ἁ', ('ὁ', 'm0', 'ε'): 'οὑ', ('ὁ', 'm5', 'α'): 'ἁ', ('ὁ', 'm5', 'ε'): 'οὑ', ('ὦ', 'm4', 'α'): 'ὠ', ('ὦ', 'm4', 'ε'): 'ὠ', ('καί', '', 'α'): 'κἀ', ('καί', '', 'ε'): 'κἀ'}
def crased(word, first, lemma, forms, cell=''):
    """is word the crasis of first (ὁ, ὦ, καί) with one of these forms of this cell (m0 … n9): the rule of tools/nominal_forms.py (explained), and besides the vowel of the contraction and every letter after it, ι subscript included (τοὔλαττον, ὤριστε, κἀγαθός)"""
    w = nf.plain(ne.norm(word).lower())
    def fits(y):
        y = nf.plain(ne.norm(y).lower()); b = CRASIS.get((first, cell if first != 'καί' else '', nf.strip(y[:1]))); return '\u0313' in D(y[:1]) and bool(b) and w == b + y[1:]
    return any(fits(y) for y in forms) and nf.explained(word, lemma, '/'.join(forms)) == 'crasis'
@functools.lru_cache(None)
def words():
    """{(lemma, degree, adverb): [nominatives, or adverbs]}, {nominative: table}"""
    L = collections.defaultdict(list); T = {}
    for l, d, nom, model, neut, *_ in lines():
        L[l, d, model == 'adv'].append(nom)
        if model not in ('adv', '='): T[nom] = table(nom, model, neut)
    return L, T
def stands(word, l, p, nxt=None):
    """the table (its nominative) in which this word stands in the cell of its parse p, gender, number, case and degree; the adverb of the list; None = nowhere"""
    L, T = words(); d = re.search(r'\((comparative|superlative)\)', p)[1][0]; x = re.match(r'crasis of (\S+) \+ \S+ · (.*)', p); q = x[2] if x else p
    if 'adverb' in q.split(':')[0]: return next((a for a in L[l, d, True] if (crased(word, x[1], l, [a]) if x else like(word, a, nxt))), None)
    c = ae.LAB.match(q)
    if not c: return None
    i = 'nominative genitive dative accusative vocative'.split().index(c[2]) + {'singular': 0, 'plural': 5, 'dual': 10}[c[3]]
    for nom in L[l, d, False]:
        for g in ('mf' if c[4] == 'common' else c[4][0] if c[4] else 'mfn'):
            F = [y for y in ae.cells(T[nom], 'mfn'.index(g))[i].split('/') if y]
            if F and (crased(word, x[1], l, F, f'{g}{i}') if x else any(ne.same(y, word, i, True) or word[-1] in ELI and like(word, y, nxt) for y in F)): return nom
    return None
def stats(T):
    """three units, never to be mixed: cells (one gender, case and number of one table; the dual has five cases, as the marks do), variants (each form that a cell gives: βελτίονα / βελτίω are two), spellings (a different written form of one table, whatever the number of its cells).
    → {unit: Counter of marks}; a cell or a spelling counts by its best mark (a, u, s, d, g); the total of a Counter is the number of units"""
    best = 'ausdg'; C = {'cells': collections.Counter(), 'variants': collections.Counter(), 'spellings': collections.Counter()}
    for nom, v in T.items():
        X = v[10] if len(v) > 10 and isinstance(v[10], dict) else {}; S = collections.defaultdict(set)
        for g in range(3):
            for i, w in enumerate(ae.cells(v, g)):
                Y = [y for y in w.split('/') if y]
                if not Y: continue
                m = v[3 + g][i] if i < 10 else v[8][g][i - 10]; M = X['mfn'[g] + str(i)] if m == 'p' else m * len(Y)
                if set(M) - set(best) or len(M) != len(Y): raise ValueError(f'{nom} {g}{i}: {w} {m} {M}')
                C['cells'][min(M, key=best.index)] += 1; C['variants'].update(M)
                for y, x in zip(Y, M): S[y].add(x)
        C['spellings'].update(min(x, key=best.index) for x in S.values())
    return C
def degreed():
    """the comparatives and superlatives of the cards whose lemma has lines here: text, section, index, word, lemma, parse, next word"""
    have = {k[0] for k in words()[0]}
    for f in sorted(glob.glob(os.path.join(R, 'data', '*.json'))):
        X = json.load(open(f, encoding='utf8')); text = os.path.basename(f)[:-5]
        if not (isinstance(X, dict) and 'W' in X and 'P' in X): continue
        at = {k: f'{p[0]}.{s[0]}' for p in X['pages'] for s in p[1] for k in range(s[2][0] - 1, s[2][1])}
        for k, w in enumerate(X['W']):
            if w[1] is None or w[2] is None: continue
            p = X['P'][w[2]][0]; l = X['L'][w[1]][0]
            if re.search(r'\((comparative|superlative)\)', p) and l in have: yield text, at.get(k, ''), k, w[0], l, p, X['W'][k + 1][0] if k + 1 < len(X['W']) else ''
def cards():
    """comparatives and superlatives of the cards whose lemma has lines here: (word of the text, why it is not in the cell of its parse)"""
    known = {(r[0], r[1], r[2]): r[3] for r in ROW('degree_known.tsv')}; n = 0; bad = []; used = set()
    for text, at, k, w, l, p, nxt in degreed():
        n += 1; key = (text, at, w)
        if key in known: used.add(key)
        elif not stands(w, l, p, nxt): bad.append((*key, l, p))
    return n, bad, sorted(set(known) - used)
def expected():
    """every different adjective card of a comparative or superlative, for the test of js/app.js (degPick): [lemma, word, parse, next word, the nominative of the table it stands in]; a form of degree_known.tsv stands in none: null"""
    out = {}
    for text, at, k, w, l, p, nxt in degreed():
        if 'adverb' in p: continue
        out[l, w, p, nxt if w[-1] in ELI else ''] = stands(w, l, p, nxt)
    return [[*k, v] for k, v in out.items()]
def main():
    p = os.path.join(R, 'data', 'degs.json')
    if '--list' in sys.argv:
        nom = sys.argv[sys.argv.index('--list') + 1]; l, d, _, model, neut = next(r for r in lines() if r[2] == nom and r[3] not in ('adv', '='))[:5]; v = table(nom, model, neut)
        for i in range(15):
            for y in dict.fromkeys(y for g in range(3) for y in ae.cells(v, g)[i].split('/')): print('spd'[i // 5], ne.CASE[i % 5], y, found(l, i, y, d))
        return 0
    n, bad, old = cards(); print(f'comparatives and superlatives of the cards: {n}; not in their cell: {len(bad)} {bad[:20 if "--cards" not in sys.argv else None]}' + (f'; lines of degree_known.tsv without a word: {old}' if old else ''))
    if '--cards' in sys.argv: return 1 if bad or old else 0
    if '--stats' in sys.argv:
        for u, c in stats(tables()).items(): print(f'{u}: {sum(c.values())}; ' + ', '.join(f'{k} {c[k]}' for k in 'ausdg'))
        return 0
    B = build(); have = json.load(open(p, encoding='utf8')) if os.path.exists(p) else None; c = collections.Counter(x for v in B['tab'].values() for s in v[3:6] for x in s); del c['-']
    print(f'lemmas: {len(B["deg"].keys() | B["adv"].keys())}; tables: {len(B["tab"])}; marks: {dict(c)}; ' + ('as written' if B == have else 'not as written' if '--check' in sys.argv else 'written'))
    if '--check' in sys.argv: return 1 if bad or old or B != have else 0
    if B != have: json.dump(B, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    return 1 if bad or old else 0
if __name__ == '__main__': sys.exit(main())
