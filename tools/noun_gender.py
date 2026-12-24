#!/usr/bin/env python3
"""Does the gender agree: card of a noun, its declension table, the headword of its entry? And is one lemma used for two words (a man and a town of one name)?
It corrects nothing. noun_gender.py writes tools/stages/pending/noun_gender.tsv (what is not decided, with the address of every word); --check only compares (exit 1: something new, or a decision that nothing needs any more).
Decisions: tools/noun_genders.tsv, lemma<TAB>class<TAB>what is allowed<TAB>places (* = all)<TAB>kind<TAB>ground. Classes:
  card      the gender of a card is not that of the table: allowed = m, f, n. Common gender, heteroclites (σῖτος, σῖτα), a by-form
  entry     the article of the headword is not the gender of the table
  headword  the headword is not the lemma (Attic or usual spelling of one word)
  name      one lemma for a person and a place, or a meaning that names both; or lemma_merge.json joins two entries that a dictionary keeps apart by gender
kind OPEN: looked at, not decided; it stays in the list."""
import collections, glob, json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'tools', 'noun_genders.tsv'); OUT = os.path.join(R, 'tools', 'stages', 'pending', 'noun_gender.tsv')
G = {'masculine': 'm', 'feminine': 'f', 'neuter': 'n'}; ART = {'ὁ': 'm', 'οἱ': 'm', 'ἡ': 'f', 'αἱ': 'f', 'τό': 'n', 'τά': 'n'}
PLACE = r'\b(city|town|river|island|mountain|cape|region|district|deme|village|country|capital|spring|citadel|port|gate|plain|lake|promontory|peninsula|sea|gulf|strait)\b'
PERSON = r'\b(king|queen|son|daughter|father|mother|brother|wife|sophist|poet|god|goddess|nymph|friend|general|commander|officer|philosopher|satrap|hero|heroine|painter|sculptor|historian|tyrant|Athenian|Spartan|Persian|captain|man|woman|priestess|companion|statesman)\b'
bare = lambda s: re.sub('[²³⁴]', '', s).split(' (')[0].strip()
def articles(s):
    """genders the headword names: 'γείτων, ονος, ὁ/ἡ' → fm. An article inside the word or its forms is none"""
    return {ART[x] for x in re.split(r'[\s,/().;]+', U.normalize('NFC', s or '')) if x in ART}
def agrees(gender, table): return not gender or not table or gender in table
def referents(meaning):
    """the parts of a meaning that name a person, and those that name a place"""
    k = set()
    for part in re.split(r';|\balso\b', re.sub(r'\([^()]*\)', lambda m: m[0].replace(';', ','), meaning or '')):
        pl, pe = re.search(PLACE, part), re.search(PERSON, part)
        k.add('place' if pl and (not pe or pl.start() < pe.start()) else 'person' if pe else '')
    return k - {''}
def entries(name):
    """genders under which the dictionaries of the site (Cherny, Weisman) enter this very name: Κόρινθος 1. ἡ город … 2. ὁ сын Зевса"""
    out = set()
    for f in ('chdict', 'weisman'):
        s = U.normalize('NFC', str(DIC.setdefault(f, json.load(open(os.path.join(R, 'data', f + '.json'), encoding='utf8'))).get(bare(name)) or '')); a = {ART[m[1]] for m in re.finditer(r'(?:^|[\s,.;])([ὁἡ])(?=\s*(?:—|' + re.escape(bare(name)[:1]) + r'\.|' + re.escape(bare(name)) + r'\b))', s)}; first = re.search(r'(?:^|[\s,])([ὁἡ])(?=[\s,])', s[:60])
        if first: a.add(ART[first[1]])
        out |= a if len(a) > 1 else set()
    return out
DIC = {}
def sections(d):
    return {i: f'{p[0]}.{s[0]}' if not isinstance(p[0], str) or '.' not in str(s[0]) else str(s[0]) for p in d['pages'] for s in p[1] if len(s) > 2 and s[2] for i in range(s[2][0], s[2][1] + 1)}
def corpus():
    """every noun of the texts: (lemma, gender or '') → [(text, section, word)]; lemma → (headword, English meaning)"""
    C = collections.defaultdict(list); E = {}
    for f in sorted(glob.glob(os.path.join(R, 'data', '*.json'))):
        d = json.load(open(f, encoding='utf8'))
        if not (isinstance(d, dict) and 'W' in d and 'pages' in d and 'P' in d): continue
        t = os.path.basename(f)[:-5]; sec = sections(d)
        for i, w in enumerate(d['W']):
            if w[1] is None or w[2] is None or not d['P'][w[2]][0].startswith('noun'): continue
            l = d['L'][w[1]]; g = re.search('masculine|feminine|neuter', d['P'][w[2]][0]); E.setdefault(l[0], (l[1], l[3])); C[l[0], G[g[0]] if g else ''].append((t, sec.get(i, '?'), w[0]))
    return C, E
def findings(C, E, N, merge):
    """(class, lemma, what) → [text, what it is, addresses]"""
    out = {}
    for (l, g), v in C.items():
        t = N[l][2] if l in N else ''
        if not agrees(g, t): out['card', l, g] = (f'cards {g}, table {t}', [f'{a} {b} {c}' for a, b, c in v])
    for l, (h, m) in E.items():
        t = N[l][2] if l in N else ''; a = articles(h)
        if t and a and a != set(re.findall('[mfn]', t)): out['entry', l, ''.join(sorted(a))] = (f'headword {h!r}, table {t}', [])
        first = re.split(r',| \(', U.normalize('NFC', h or ''))[0].strip()
        if first != bare(l): out['headword', l, first] = (f'headword {h!r}', [])
        places = [f'{a} {b} {c}' for (x, g), v in C.items() if x == l for a, b, c in v]
        if l[:1].isupper():
            both = len(referents(m)) > 1; two = entries(l)
            if both: out['name', l, 'person and place'] = (f'meaning {m!r}', places)
            if len(two) > 1 and l + '²' not in E and not l.endswith('²'): out['name', l, 'two genders in the dictionary'] = (f'cards {"".join(sorted(g for x, g in C if x == l))}', places)
    for a, b in merge.items():
        if b in E and a[:1].isupper() and len(entries(b)) > 1 and b + '²' not in E: out['name', b, 'joined with ' + a] = ('lemma_merge.json', [])
    return out
def decided(): return {tuple(l.rstrip('\n').split('\t')[i] for i in (1, 0, 2)): l.rstrip('\n').split('\t')[3:] for l in open(D, encoding='utf8') if l.strip() and l[0] != '#'} if os.path.exists(D) else {}
def survey():
    C, E = corpus(); N = json.load(open(os.path.join(R, 'data/nouns.json'), encoding='utf8')); F = findings(C, E, N, json.load(open(os.path.join(R, 'tools/lemma_merge.json'), encoding='utf8'))); A = decided(); left = {}; bad = []
    for k, (what, where) in F.items():
        d = A.get(k)
        if d and d[1] != 'OPEN' and d[0] == '*': continue
        if d and d[1] != 'OPEN': where = [x for x in where if ' '.join(x.split(' ')[:2]) not in d[0].split('; ')]
        if not d or d[1] == 'OPEN' or where: left[k] = (what, where, d[2] if d and d[1] == 'OPEN' else '')
    for k, d in A.items():
        if len(d) != 3 or not d[2].strip(): bad.append(f'line without a ground: {k}')
        if k not in F: bad.append(f'decision that nothing needs any more: {k}')
    return F, left, bad
def body(left): return '# Nouns whose card, table, headword or meaning do not agree: found by tools/noun_gender.py, not corrected. The last column: why it is still open.\n# class<TAB>lemma<TAB>what<TAB>explanation<TAB>places<TAB>why open\n' + ''.join('\t'.join((*k, v[0], '; '.join(v[1]), v[2])) + '\n' for k, v in sorted(left.items()))
if __name__ == '__main__':
    F, left, bad = survey(); n = collections.Counter(k[0] for k in F); o = collections.Counter(k[0] for k in left); new = [k for k, v in left.items() if not v[2]]
    print('found:', dict(n), '| open:', dict(o), '| not yet looked at:', len(new)); [print('FAIL', b) for b in bad]; [print('NEW', *k, left[k][0], '; '.join(left[k][1][:4])) for k in new]
    if '--check' in sys.argv: same = os.path.exists(OUT) and open(OUT, encoding='utf8').read() == body(left); print('' if same else 'FAIL: not the list in tools/stages/pending/noun_gender.tsv (run noun_gender.py)'); sys.exit(bool(bad or new or not same))
    open(OUT, 'w', encoding='utf8').write(body(left))
