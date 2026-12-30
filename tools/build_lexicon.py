#!/usr/bin/env python3
"""Build the site lexicon from the corpus, E. Cherny's dictionary and LSJ.

data/lexicon.json  = {"h": [[lemma, display, pos, en, ru, ka, count, main?], ...],   headwords (sorted); main = main
                                                                         dictionary entry of a morphological lemma
                      "f": {plain_form: [headword idx, ...]}}                  inflected forms seen in the texts
                      "a": {adverb: adjective}}                                adverbs whose cards belong to an adjective
                      "x": {lemma: {src, ka, note: [en, ru, ka]}}}             additional entries (tools/lexicon_extra.tsv): in no text, in neither dictionary; 0 uses
                      "s": {lemma: {ru|en|ka: "words"}}}                       everyday words that only the search reads (tools/lexicon_words.tsv)
data/lexex.json    = {lemma: [[hash, label, before, form, after], ...]}        examples for verbs and those adverbs from the site's texts

A verb whose middle is a word of its own (tools/voice_heads.tsv: διαλέγω "sort", διαλέγομαι "converse") has two headwords: the parse of each form says which one it
belongs to (tools/voice_uses.py). A form of the middle leads to the middle first and to the lemma after it; "v" {middle: lemma} tells the page where the dictionaries, the government and the table are.

An adverb such as ἀνδρείως has the card of ἀνδρεῖος in the texts (parse "adverb"), and that stays so. Here it is a headword of its
own, with meanings from tools/adverbs.tsv, so that a reader finds it by a form, by «храбро», "bravely" or „მამაცურად“.

Meanings (Cherny, LSJ) and verb government are read by the page from data/chdict.json,
data/lsj.json and data/gov.json, the same files the word card uses.
Run after apply_glosses.py:  python3 tools/build_lexicon.py
"""
import json, os, re, unicodedata as ud
from collections import defaultdict
from voice_uses import heads as voice_heads, voice

here = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(here, '..', 'data')

# (file stem, text id, book or None, label prefix, authored text?)
TEXTS = [('apology', 'apology', None, 'Apol.', True), ('euthyphro', 'euthyphro', None, 'Euthphr.', True), ('crito', 'crito', None, 'Crit.', True), ('phaedo', 'phaedo', None, 'Phd.', True), ('alcibiades', 'alcibiades', None, 'Alc. 1', True), ('hippiasmajor', 'hippiasmajor', None, 'Hp. Ma.', True), ('laches', 'laches', None, 'La.', True), ('charmides', 'charmides', None, 'Chrm.', True), ('ion', 'ion', None, 'Ion', True), ('protagoras', 'protagoras', None, 'Prt.', True), ('meno', 'meno', None, 'Men.', True), ('gorgias', 'gorgias', None, 'Grg.', True), ('phaedrus', 'phaedrus', None, 'Phdr.', True), ('psymposium', 'psymposium', None, 'Smp.', True), ('theaetetus', 'theaetetus', None, 'Tht.', True), ('sophist', 'sophist', None, 'Sph.', True), ('statesman', 'statesman', None, 'Plt.', True), ('parmenides', 'parmenides', None, 'Prm.', True)]
TEXTS += [(f'anabasis-{b}', 'anabasis', b, 'Anab.', True) for b in range(1, 8)]
TEXTS += [(f'cyropaedia-{b}', 'cyropaedia', b, 'Cyr.', True) for b in range(1, 9)]
TEXTS += [(f'memorabilia-{b}', 'memorabilia', b, 'Mem.', True) for b in range(1, 5)]
TEXTS += [('xapology', 'xapology', None, 'Xen. Apol.', True), ('symposium', 'symposium', None, 'Symp.', True), ('oeconomicus', 'oeconomicus', None, 'Oec.', True)]
TEXTS += [(f'cherny-{b}', 'cherny', b, 'Cherny ' + 'I' * b, False) for b in range(1, 4)]
TEXTS += [('kuehner', 'kuehner', None, 'Kühner', False), ('white', 'white', None, 'White', False), ('rouse', 'rouse', None, 'Rouse', False), ('yanzina', 'yanzina', None, 'Yanzina', False)]

MAX_EX = 8          # examples per verb
CROP = 75           # characters kept on each side of the form when the sentence is long


def plain(s):
    s = ud.normalize('NFD', s)
    s = ''.join(c for c in s if not ud.combining(c)).lower()
    return s.replace('ς', 'σ').replace('ϲ', 'σ')


def sentence(txt, i, j):
    """Sentence around txt[i:j], cropped to about CROP characters on each side."""
    a = max(txt.rfind(c, 0, i) for c in '.;·!?')
    a = 0 if a < 0 else a + 1
    bs = [txt.find(c, j) for c in '.;·!?']
    bs = [b for b in bs if b >= 0]
    b = min(bs) + 1 if bs else len(txt)
    pre, post = txt[a:i].lstrip(), txt[j:b].rstrip()
    if len(pre) > CROP:
        k = pre.find(' ', len(pre) - CROP)
        pre = '… ' + pre[k + 1:] if k >= 0 else pre
    if len(post) > CROP:
        k = post.rfind(' ', 0, CROP)
        post = post[:k] + ' …' if k > 0 else post
    return pre, post


ADV = defaultdict(list)          # lemma of the card -> [(plain adverb, headword, en, ru, ka)]
for l in open(os.path.join(here, 'adverbs.tsv'), encoding='utf-8'):
    if l.strip() and l[0] != '#':
        c = l.rstrip('\n').split('\t')
        ADV[c[0]].append((plain(c[1]), c[1], *c[2:5]))
        if c[1] in ('θύραζε', 'μακράν'): ADV[c[1]].append((plain(c[1]), c[1], *c[2:5]))      # adverbs that some cards have as their own headword: examples from there too
VOICE, VN = voice_heads(), defaultdict(lambda: defaultdict(int))   # lemma -> its two words; words of the texts of each; forms -> the middle
FROM, ADVN = {}, defaultdict(int)   # adverb headword -> adjective; its words in the texts that are filed under the adjective

DEG, NOADV = defaultdict(lambda: defaultdict(int)), defaultdict(int)   # comparative or superlative form -> its adverbs with the places; the places where it is the adjective

heads = {}                       # lemma -> [display, pos, en, ru, ka, count]
MAIN, MAINCNT = {}, {}           # morphological lemma -> main dictionary entry; main entry -> words counted under it
forms = defaultdict(set)         # plain form -> lemmas
cands = defaultdict(lambda: defaultdict(list))   # verb lemma -> text id -> [(len, ex)]

for stem, tid, book, lab, authored in TEXTS:
    d = json.load(open(os.path.join(DATA, stem + '.json'), encoding='utf-8'))
    L, W, P = d['L'], d['W'], d['P']
    steph = d.get('scheme') != 'section'
    for l in L:
        lem, disp, pos, en, ru, cnt, ka = l[0], l[1], l[2], l[3], l[4], l[5], (l[6] if len(l) > 6 else '')
        h = heads.get(lem)
        if h is not None and stem in ('cherny-1', 'kuehner') and en and en != h[2]:
            # a lemma glossed differently per text (Κῦρος: the Younger in the Anabasis, the Great in the Cyropaedia):
            # the general gloss of the textbooks covers both
            h[0:5] = [disp, pos, en, ru, ka]
        if len(l) > 7:
            MAIN[lem] = l[7]
            MAINCNT[l[7]] = MAINCNT.get(l[7], 0) + cnt
        if h is None:
            heads[lem] = [disp, pos, en, ru, ka, cnt]
        else:
            h[5] += cnt
            for k, v in ((0, disp), (1, pos), (2, en), (3, ru), (4, ka)):
                if not h[k] and v:
                    h[k] = v
    for pg in d['pages']:
        p = pg[0]
        for sc in pg[1]:
            vs, txt, (r0, r1) = sc[0], sc[1], sc[2]
            key = f'{p}{"abcde"[vs - 1]}' if steph else f'{p}.{vs}'
            place = (f'{book}.' if book and tid != 'cherny' else '') + key
            label = f'{lab} {place}'
            hsh = tid + (f'-{book}' if book else '') + f'-{p}'
            cur = 0
            for wi in range(r0 - 1, r1):
                w = W[wi]
                f = w[0]
                if not any(c.isalpha() for c in f):
                    continue
                lem = L[w[1]][0]
                forms[plain(f)].add(lem)
                if len(L[w[1]]) > 7:               # morphological lemma (εἶμι form): also under its main entry
                    lem = L[w[1]][7]
                    forms[plain(f)].add(lem)
                vx = VOICE.get(lem) and voice(P[w[2]][0])
                if vx:
                    VN[lem][vx] += 1; lem = VOICE[lem][vx][0]; forms[plain(f)].add(lem)
                i = txt.find(f, cur)
                if i < 0:
                    continue
                cur = i + len(f)
                if P[w[2]][0].startswith('adverb') and L[w[1]][0] in ADV:
                    own = [a[1] for a in ADV[L[w[1]][0]] if a[0] == plain(f)]
                    # a comparative or superlative leads to every adverb of its adjective (θᾶττον: ταχέως, ταχύ)
                    for a in own or ([a[1] for a in ADV[L[w[1]][0]]] if '(' in P[w[2]][0] else []):
                        forms[plain(f)].add(a)
                        DEG[plain(f)][a] += 0 if own else 1
                    if not own: continue
                    lem = own[0]; ADVN[lem] += L[w[1]][2] != 'adverb'      # ἀτεχνῶς is a lemma itself: its words are counted already, only the examples are taken here
                elif L[w[1]][2] != 'verb':
                    if L[w[1]][0] in ADV: NOADV[plain(f)] += 1
                    continue
                pre, post = sentence(txt, i, cur)
                ex = [hsh, label, pre, f, post]
                # prefer authored texts and short, complete sentences
                n = len(pre) + len(post)
                score = abs(n - 90) + (0 if authored else 50) + (40 if '…' in pre + post else 0) + (80 if n < 25 else 0)
                cands[lem][tid].append((score, ex))

# lemmas no longer used by any text (left over from earlier tagging, glossed with notes about other words'
# forms) are not headwords; if a dictionary has them, they stay as dictionary-only entries
CURATED = set(json.load(open(os.path.join(here, 'gloss_en_fixes.json'), encoding='utf-8')))
dicts = set()
for fn in ('chdict', 'lsj'):
    dicts |= set(json.load(open(os.path.join(DATA, fn + '.json'), encoding='utf-8')))
for lem in [l for l, h in heads.items() if h[5] == 0]:
    if lem in dicts:
        h = heads[lem]
        heads[lem] = h if lem in CURATED else [lem, '', '', '', '', 0]   # keep glosses corrected by hand
    else:
        del heads[lem]
heads.pop('G', None)                              # gap marker of the texts, not a word
# headwords from the two dictionaries that the texts do not have
for fn in ('chdict', 'lsj'):
    for lem in json.load(open(os.path.join(DATA, fn + '.json'), encoding='utf-8')):
        heads.setdefault(lem, [lem, '', '', '', '', 0])
for lem in json.load(open(os.path.join(here, 'lemma_merge.json'), encoding='utf-8')):   # spelling duplicates merged into one lemma
    if heads.get(lem, [0] * 6)[5] == 0:
        heads.pop(lem, None)

# adverbs filed under an adjective: a headword of their own; one that has a headword already keeps its meanings
KEY = {}
for adj, L_ in ADV.items():
    if adj not in heads: raise SystemExit(f'adverbs.tsv: no lemma {adj}')
    for _, a, en, ru, ka in L_:
        h = heads.get(a)
        k = a if h is None or h[1] in ('', 'adverb') else a + ' (adv.)'       # εὐθύς is also the adjective itself
        KEY[a] = k
        if h is None or h[1] != 'adverb': heads[k] = [a, 'adverb', en, ru, ka, 0]
        heads[k][5] += ADVN[a]
        if k != adj: FROM[k] = adj
        if k != a:
            for ls in forms.values():
                if a in ls and ADVN[a] and adj in ls: ls.add(k)
for a, k in KEY.items():
    if k != a and a in cands: cands[k] = cands.pop(a)

# the two words of a verb (voice_heads.tsv)
MID = {}
for lem, x in VOICE.items():
    for v in 'am':
        k, en, ru, ka = x[v]
        if v == 'm' and k in heads: raise SystemExit(f'voice_heads.tsv: {k} is a headword already')
        heads[k] = [k, 'verb', en, ru, ka, VN[lem][v]]
    MID[x['m'][0]] = lem

# one vocabulary: a main entry counts the forms filed under its morphological lemmas too
for m, c in MAINCNT.items():
    if m in heads:
        heads[m][5] += c
# additional entries: words that no text has and neither dictionary; spellings beside the headword lead to it
XT, SW = {}, defaultdict(dict)
ROWS = lambda fn: [l.rstrip('\n').split('\t') for l in open(os.path.join(here, fn), encoding='utf-8') if l.strip() and l[0] != '#']
for lem, disp, pos, en, ru, ka, var, kast, note, src in ROWS('lexicon_extra.tsv'):
    if heads.get(lem, [0] * 6)[5]: print(f'lexicon_extra.tsv: {lem} stands in a text now, its card is used; take the line out'); continue
    if lem in heads and heads[lem][1]: raise SystemExit(f'lexicon_extra.tsv: {lem} has an entry already')
    heads[lem] = [disp, pos, en, ru, ka, 0]
    XT[lem] = {'src': src, 'ka': kast, 'note': note.split('|')}
    for v in var.split():
        if v != '-': forms[plain(v)].add(lem)
HV = {}                      # other forms of a headword: the search leads to it, the entry says what they are
for lem, var, note, src in ROWS('head_variants.tsv'):
    if lem not in heads: raise SystemExit(f'head_variants.tsv: no entry {lem}')
    for v in var.split():
        if heads.get(v, [0] * 6)[5]: raise SystemExit(f'head_variants.tsv: {v} has cards of its own')
        heads.pop(v, None); forms[plain(v)] = {lem}
    HV[lem] = note.split('|')
for lem, lg, ws, why in ROWS('lexicon_words.tsv'):
    if lem not in heads: raise SystemExit(f'lexicon_words.tsv: no entry {lem}')
    SW[lem][lg] = ws
order = sorted(heads, key=lambda s: (plain(s), s))
idx = {lem: i for i, lem in enumerate(order)}
H = [[lem] + heads[lem] + ([MAIN[lem]] if lem in MAIN else []) for lem in order]
F = {}
for f, ls in forms.items():
    F[f] = sorted(idx[l] for l in ls if l in idx)
    late = {idx[KEY[a]] for a, k in DEG[f].items() if k and k <= NOADV[f]} if f in DEG else ()
    if late:                     # μεῖζον: 91 of 97 places are the adjective, so μέγας stands before μεγάλως; θᾶττον the other way
        F[f].sort(key=lambda i: i in late)
    if any(m in ls and lem in ls for m, lem in MID.items()):      # the word that is used before the lemma that has the dictionaries
        F[f].sort(key=lambda i: order[i] in MID.values())
# a form identical to the plain headword adds nothing
for i, lem in enumerate(order):
    if F.get(plain(lem)) == [i]:
        del F[plain(lem)]

EX = {}
for lem, by in cands.items():
    pools = []
    for tid, lst in by.items():
        lst.sort(key=lambda x: x[0])
        seen, uniq = set(), []
        for s, ex in lst:
            k = ex[2] + ex[3] + ex[4]
            if k not in seen:
                seen.add(k); uniq.append((s, ex))
        pools.append(uniq)
    pools.sort(key=lambda u: u[0][0])
    out, used = [], set()
    while len(out) < MAX_EX and any(pools):     # one per text in turn, best text first, new forms first
        for u in pools:
            if u and len(out) < MAX_EX:
                k = next((j for j, (_, ex) in enumerate(u) if ex[3] not in used), 0)
                ex = u.pop(k)[1]; used.add(ex[3]); out.append(ex)
    EX[lem] = out

json.dump({'h': H, 'f': F, 'a': FROM, 'v': MID, 'x': XT, 's': SW, 'n': HV}, open(os.path.join(DATA, 'lexicon.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))
json.dump(EX, open(os.path.join(DATA, 'lexex.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))
print('headwords', len(H), 'forms', len(F), 'verbs with examples', len(EX))
