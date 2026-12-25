"""Other analyses of the same word form, for the word card (shown folded under the main analysis).
Writes into data/<text>.json:
  AF {form key: [[form, lemma, lemma display, AP index, source], …]}   key = form without breathing, grave → acute
  AP [[en, ru, ka parse], …]                                          parse lines of these analyses
  PG [signature of each P entry]                                      to tell the token's own analysis apart
Sources, only the site's own checked data (nothing from Morpheus, Lemming or other outside tools):
  c  the same form with this lemma and parse in a word card whose review status is m, h or i (tools/provenance.py)
     in any text of the site — pronouns, articles, numerals, participles, finite verbs, infinitives, homonyms
  t  the cell of the word's own table (data/nouns.json, data/adjs.json, data/verbs) that has exactly this form;
     for another word's table only attested forms, each form of a cell by its own mark (nouns, adjectives a u s, tools/noun_evidence.py and adj_evidence.py; verbs without '*'): of σῷ/σῶοι the one says
     nothing of the other. A noun of two genders found without a gender proves neither: it stands here as "common". Pronouns and participles come only from cards
The browser sorts them into: other cells of the same paradigm · homonymous forms of other words · forms that differ
only in breathing (an editor's choice); readings in context come separately from AC (tools/alt_context.tsv).
usage: alt_forms.py   (after provenance.py)"""
import os, re, json, glob, unicodedata as U, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data')
def nfc(s): return U.normalize('NFC', s)
def acute(s): return nfc(U.normalize('NFD', nfc(s)).replace('̀', '́'))
def key(s):   # breathing dropped: αὐτόν / αὑτόν share a key
    return nfc(''.join(c for c in U.normalize('NFD', acute(s).lower()) if c not in '̓̔'))
def form(s): return acute(s).lower()
CASES = ['nominative', 'genitive', 'dative', 'accusative', 'vocative']
GEN = {'m': 'masculine', 'f': 'feminine', 'n': 'neuter'}
def sig(en):
    """features of a parse line, 'common' gender and the crasis prefix ignored"""
    h = en.split(' · ')[-1]; kind = h.split(':')[0].strip()
    f = [kind.replace(' (comparative)', '').replace(' (superlative)', '').replace(' (indeclinable)', '')]
    for w in re.findall(r'nominative|genitive|dative|accusative|vocative|singular|plural|dual|masculine|feminine|neuter|'
                        r'future perfect|pluperfect|imperfect|present|future|aorist|perfect|active|middle/passive|middle|passive|'
                        r'indicative|subjunctive|optative|imperative|infinitive|participle|[123](?:st|nd|rd) person|comparative|superlative', h):
        if w not in f: f.append(w)
    return ' '.join(f)

TEXTS = []
for f in sorted(glob.glob(os.path.join(D, '*.json'))):
    try: d = json.load(open(f, encoding='utf8'))
    except Exception: continue
    if isinstance(d, dict) and 'W' in d and 'Q' in d: TEXTS.append((f, d))
EN = {}; DISP = {}
for f, d in TEXTS:
    for p in d['P']: EN.setdefault(p[0], p)
    for l in d['L']: DISP.setdefault(l[0], l[1])
# c: checked cards of the whole site
IDX = collections.defaultdict(set)
for f, d in TEXTS:
    for i, w in enumerate(d['W']):
        if d['Q'][i] in 'mhi' and w[2] is not None:
            IDX[key(w[0])].add((form(w[0]), d['L'][w[1]][0], d['P'][w[2]][0], 'c'))
# t: tables
TAB = collections.defaultdict(set)   # key -> (form, lemma, en, own_only)
def add(fm, lem, en, attested):
    for v in fm.split('/'):
        v = v.strip()
        if not v: continue
        star = v.startswith('*'); v = v.lstrip('*')
        if en in EN: TAB[key(v)].add((form(v), lem, en, not (attested and not star)))
FOUND = tuple('aus')      # marks of the noun and adjective tables that stand for a text
NOUNS = json.load(open(os.path.join(D, 'nouns.json'), encoding='utf8'))
for lem, n in NOUNS.items():
    if not isinstance(n, list) or len(n) < 4 or not n[3]: continue
    st = n[4] if len(n) > 4 and isinstance(n[4], str) else ''
    for i, fm in enumerate(n[3].split('|')):
        for g in (n[2] if n[2] in ('m', 'f', 'n', 'mf') else ''):   # 'mf': common gender, both readings
            for k, y in enumerate(fm.split('/')):      # p: some forms of the cell, or one gender, are found (tools/noun_evidence.py)
                if not y: continue
                p = st[i:i + 1] == 'p'; o = st[i:i + 1] if not p else n[7][str(i)][k] if n[2] != 'mf' else n[7][str(i)][3 * k + 'mf'.index(g)]; cell = f"noun: {CASES[i % 5]} {'singular' if i < 5 else 'plural'}"
                add(y, lem, f'{cell} {GEN[g]}', o in FOUND)
                if p and n[2] == 'mf' and n[7][str(i)][3 * k + 2] in FOUND: add(y, lem, f'{cell} common', True)
OWNDEG = {r.split('\t')[0]: {'c': ' (comparative)', 's': ' (superlative)'}[r.split('\t')[1]] for r in open(os.path.join(ROOT, 'tools', 'adj_degree.tsv'), encoding='utf8') if r.strip() and r[0] != '#'}      # the table is itself a comparative or superlative (πρῶτος, ὕστερος, ἐλαχύς)
ADJS = json.load(open(os.path.join(D, 'adjs.json'), encoding='utf8'))
for lem, a in ADJS.items():
    if a == 'indecl' or not isinstance(a, list): continue
    for k, g in enumerate('mfn'):
        if not a[k]: continue
        st = a[3 + k] if isinstance(a[3 + k], str) else ''
        for i, fm in enumerate(a[k].split('|')):
            for j, y in enumerate(fm.split('/')):
                if y: add(y, lem, f"adjective: {CASES[i % 5]} {'singular' if i < 5 else 'plural'} {GEN[g]}{OWNDEG.get(lem, '')}", (a[10][f'{g}{i}'][j] if st[i:i + 1] == 'p' else st[i:i + 1]) in FOUND)
TN = dict(p='present', i='imperfect', f='future', a='aorist', r='perfect', l='pluperfect')
MD = dict(i='indicative', s='subjunctive', o='optative', m='imperative', n='infinitive')
PER = ['1st person singular', '2nd person singular', '3rd person singular', '1st person plural', '2nd person plural', '3rd person plural']
VT = {l: V for vf in glob.glob(os.path.join(D, 'verbs', '*.json')) for l, V in json.load(open(vf, encoding='utf8')).items()}
OWNER = {b: l for l, V in VT.items() for b in V.get('+', '').split('|') if b}      # a by-form (ἀποκτείνυμι) belongs to the entry of its verb (byforms.tsv)
for lem, V in ((OWNER.get(l, l), V) for l, V in VT.items()):
    for g, cells in V.items():
        if len(g) != 3 or g[1] not in MD or g[0] not in TN or not isinstance(cells, str): continue
        vo = {'a': 'active', 'p': 'passive', 'm': 'middle' if g[0] in 'af' else 'middle/passive'}[g[2]]
        head = f'verb: {TN[g[0]]} {vo} {MD[g[1]]}'
        if g[1] == 'n': add(cells, lem, head, True)
        else:
            for i, fm in enumerate(cells.split('|')[:6]):
                if fm: add(fm, lem, f'{head}, {PER[i]}', True)

POSF = {'verb': 'v', 'noun': 'n', 'adjective': 'a', 'numeral': 'a', 'adverb': 'd', 'definite article': 'l', 'preposition': 'r',
        'conjunction': 'c', 'particle': 'c', 'interjection': 'i'}
LPOS = {}
for f_, d_ in TEXTS:
    for l in d_['L']: LPOS.setdefault(l[0], l[2])
# one word under two entries of the site (ἄριστος and ἀγαθός superlative, κρείττων and κρατύς, ἁπλοῦς and ἁπλόος; tools/adj_lemmas.tsv) is no homonym of itself;
# a noun beside its adjective (Θρᾷξ, Θρᾴκιος) and a numeral beside an adjective (μύριοι, μυρίος) are two words
TWIN = collections.defaultdict(set); pos_ = lambda l: LPOS.get(l) or ('adjective' if l in ADJS else 'noun')
for r_ in open(os.path.join(ROOT, 'tools', 'adj_lemmas.tsv'), encoding='utf8'):
    x_ = r_.split('\t')
    if r_[0] != '#' and len(x_) > 1 and 'noun' not in (pos_(x_[0]), pos_(x_[1])) and (pos_(x_[0]) == 'numeral') == (pos_(x_[1]) == 'numeral'): TWIN[x_[0]].add(x_[1]); TWIN[x_[1]].add(x_[0])
def fam(kind): return 'p' if 'pronoun' in kind else POSF.get(kind.split(' (')[0], kind)
def prune(out, corpus):
    """drop: cards whose part of speech contradicts their lemma's (stray card errors); table rows whose word class
    differs from the corpus label of the same lemma (δύο: numeral, not an adjective table); less specific duplicates"""
    ck = {(lem, fam(sig(en).split(' ')[0] if False else en.split(' · ')[-1].split(':')[0])) for (_f, lem, en, _s) in corpus}
    keep = {}
    for k, (fm, lem, en, src) in out.items():
        kind = en.split(' · ')[-1].split(':')[0].strip(); fk = fam(kind)
        lp = LPOS.get(lem)
        if lp and 'crasis' not in en and fam(lp) != fk and {fam(lp), fk} - {'a', 'p'}: continue
        if src == 't' and any(l_ == lem for (l_, _k) in ck) and (lem, fk) not in ck: continue
        if src == 't' and any(e.split(' · ')[-1].startswith('numeral') for (_f, l_, e, _s) in corpus if l_ == lem): continue
        keep[k] = (fm, lem, en, src)
    out = {}
    for k, v in keep.items():
        fs = set(k[2].split(' '))
        if any(k2 != k and k2[0] == k[0] and k2[1] == k[1] and fs < set(k2[2].split(' ')) for k2 in keep): continue
        out[k] = v
    return out

def run(f, d):
    W, L, P = d['W'], d['L'], d['P']
    keys = {key(w[0]) for w in W}
    own = collections.defaultdict(set)   # key -> lemmas of this text with that form (their own tables are used fully)
    mine = collections.defaultdict(set)  # key -> (lemma, signature) of this text's own cards
    for w in W:
        own[key(w[0])].add((L[w[1]][0], L[w[1]][7] if len(L[w[1]]) > 7 and L[w[1]][7] else L[w[1]][0]))
        if w[2] is not None: mine[key(w[0])].add((L[w[1]][0], sig(P[w[2]][0])))
    AP, API, AF = [], {}, {}
    for k in sorted(keys):
        lems = {x for pair in own[k] for x in pair}
        cards = {x[1] for x in IDX.get(k, ())}; twin = lambda lem: lem not in lems and TWIN.get(lem, set()) & lems      # the other entry of this very word
        out = {}
        # sets have no stable order: of two labels with one signature the same one must win on every run
        # (the crasis label, else the last in sort order), or a rebuild changes the data at random
        for (fm, lem, en, src) in sorted(IDX.get(k, ()), key=lambda x: ('crasis' in x[2], x)):
            if not twin(lem): out[(fm, lem, sig(en))] = (fm, lem, en, src)
        for (fm, lem, en, own_only) in sorted(TAB.get(k, ())):
            if own_only and lem not in lems or twin(lem) or lem not in lems and TWIN.get(lem, set()) & cards: continue      # the last: the cards show it under its other entry already
            out.setdefault((fm, lem, sig(en)), (fm, lem, en, 't'))
        out = prune(out, IDX.get(k, ()))
        if not out or len(out) == 1 and all((lem, sg) in mine[k] for (_f, lem, sg) in out): continue   # a single analysis, the token's own
        rows = []
        for (fm, lem, en, src) in sorted(out.values()):
            if en not in API: API[en] = len(AP); AP.append(list(EN[en][:3]) if en in EN else [en, en, en])
            rows.append([fm, lem, DISP.get(lem, lem), API[en], src])
        AF[k] = rows
    d['AF'] = AF; d['AP'] = AP; d['PG'] = [sig(p[0]) for p in P]
    for i, a in enumerate(AP): a.append(sig(a[0]))   # [en, ru, ka, signature]
    json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    return len(AF)

if __name__ == '__main__':
    for f, d in TEXTS: print(os.path.basename(f), run(f, d), 'forms with other analyses')
