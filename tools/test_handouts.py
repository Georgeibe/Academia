"""Automatic quality checks for the syntax handouts (data/handouts/*.json).
usage: python3 tools/test_handouts.py [--strict]
Exit code 1 if any check fails. These checks do not replace philological review."""
import json, glob, os, re, sys, unicodedata as U

here = os.path.dirname(os.path.abspath(__file__))
data = os.path.join(here, '..', 'data')
HD = os.path.join(data, 'handouts')
ROLES = {'subj', 'pred', 'pnom', 'obj', 'iobj', 'attr', 'adv', 'isubj', 'ipred', 'conj', 'art', '-', 'gov', 'comp', 'mod'}
LANGS = ('en', 'ru', 'ka')
fails, warns = [], []
def F(msg): fails.append(msg)
def Wn(msg): warns.append(msg)
N = lambda s: U.normalize('NFC', s)
def wjs(t):   # = wNorm in js/app.js
    return re.sub(r"[^\w’']|[\d_]", '', N(t).lower()).replace("'", '’')
def words(g):
    out = []
    for t in re.findall(r'\[|\]|\s+|[^\s\[\]]+', g):
        if t in '[]' or t.isspace() or not wjs(t): continue
        out.append(t)
    return out
def base(s): return N(''.join(c for c in U.normalize('NFD', s) if not U.combining(c))).lower()

# 1. JSON files parse; index consistent
try: IDX = json.load(open(os.path.join(HD, 'index.json')))
except Exception as e: F(f'index.json: {e}'); IDX = []
ids = [h['id'] for h in IDX]
files = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(HD, '*.json')) if not p.endswith('index.json'))
if sorted(ids) != files: F(f'index ids differ from files: {set(ids) ^ set(files)}')
titles = {}
H = {}
for i in files:
    try: H[i] = json.load(open(os.path.join(HD, i + '.json')))
    except Exception as e: F(f'{i}: broken JSON: {e}')
site_anchors = set()
for p in glob.glob(os.path.join(data, '*.json')):
    try: d = json.load(open(p))
    except Exception: continue
    if isinstance(d, dict) and 'pages' in d and 'W' in d:
        tid = os.path.basename(p)[:-5]
        for pg in d['pages']: site_anchors.add(f'{tid}-{pg[0]}')
        for pg in d['pages']:
            for vs, _, _ in pg[1]: site_anchors.add(f'{tid}-{pg[0]}-{vs}'); site_anchors.add(f'{tid}-{pg[0]}-' + ' abcde'[vs] if vs <= 5 else '')

nwords = nex = 0
for i, h in H.items():
    # 2. three language versions everywhere
    for k in ('title',):
        for l in LANGS:
            if not (h.get(k) or {}).get(l): F(f'{i}: {k}.{l} missing')
    for b in h.get('intro', []):
        for l in LANGS:
            if not b['h'].get(l) or not b['html'].get(l): F(f'{i}: intro block "{b["h"].get("en")}" missing {l}')
        for l in LANGS:   # html sanity: balanced tags
            st = []
            for m in re.finditer(r'<(/?)([a-zA-Z0-9]+)[^>]*?(/?)>', b['html'].get(l, '')):
                if m.group(3) or m.group(2).lower() in ('br', 'hr', 'img'): continue
                if m.group(1):
                    if not st or st[-1] != m.group(2).lower(): F(f'{i}: unbalanced HTML in intro "{b["h"].get("en")}" [{l}]'); break
                    st.pop()
                else: st.append(m.group(2).lower())
    # 3. internal links point to existing handouts / texts
    blob = json.dumps(h['intro'], ensure_ascii=False)
    for t in re.findall(r'#syntax/([a-z_]+)', blob):
        if t not in H: F(f'{i}: link to missing handout {t}')
    for t in h.get('see', []):
        if t not in H: F(f'{i}: "see" lists missing handout {t}')
    D = h.get('D') or {}
    W, L, P = D.get('W', []), D.get('L', []), D.get('P', [])
    if len(h['examples']) != 20: F(f'{i}: {len(h["examples"])} examples (expected 20)')
    for n, e in enumerate(h['examples'], 1):
        nex += 1; tag = f'{i} ex {n} ({e.get("ref")})'
        for k in ('rel', 'lit', 'tr'):
            for l in LANGS:
                if not (e.get(k) or {}).get(l): F(f'{tag}: {k}.{l} missing')
        if e['g'].count('[') != e['g'].count(']'): F(f'{tag}: unbalanced [ ]')
        if e.get('anchor') and e['anchor'] not in site_anchors: F(f'{tag}: anchor {e["anchor"]} not found on the site')
        ws = words(e['g']); nwords += len(ws)
        # 4. cards: one index per word, index valid, card form matches the word
        wi = e.get('w') or []
        if len(wi) != len(ws): F(f'{tag}: {len(ws)} words but {len(wi)} card indices')
        for q, (w, j) in enumerate(zip(ws, wi)):
            if j is None: F(f'{tag}: no card for "{w}"'); continue
            if not (0 <= j < len(W)): F(f'{tag}: bad card index {j}'); continue
            c = W[j]
            if base(wjs(c[0])) != base(wjs(w)): F(f'{tag}: card form "{c[0]}" ≠ word "{w}"')
            if not (0 <= c[1] < len(L)) or not (0 <= c[2] < len(P)): F(f'{tag}: card "{w}" points outside L/P'); continue
            lem = L[c[1]]
            if not lem[0]: F(f'{tag}: empty lemma for "{w}"')
            if not (lem[3] or lem[4] or lem[6]): Wn(f'{tag}: no gloss for lemma {lem[0]}')
            if not P[c[2]][0]: F(f'{tag}: empty parse for "{w}"')
        # 5. roles: one per word, valid codes
        r = e.get('r')
        if r is None: F(f'{tag}: no sentence-member roles')
        else:
            if len(r) != len(ws): F(f'{tag}: {len(ws)} words but {len(r)} roles')
            bad = [x for x in r if x not in ROLES]
            if bad: F(f'{tag}: unknown roles {bad}')
            # a part of speech that the form cannot have: a declined adjective called adverb (πρώτης), an adverb in -ως called adjective without a case
            for j in wi:
                if j is None or not (0 <= j < len(W)): continue
                w_, l_, pe = base(W[j][0]), L[W[j][1]], P[W[j][2]][0]
                if pe.split(' (')[0] in ('adverb', 'particle', 'conjunction', 'preposition') and l_[2] == 'adjective' and re.search(r'(ηι|ης|ος|ου|ους|ων|ην|ας|αις|οις|ησι|οισι)$', w_.replace('ῃ', 'ηι')): F(f'{tag}: "{W[j][0]}" ({l_[1]}) is called {pe}')
                if pe in ('adjective', 'noun', 'adjective (comparative)', 'adjective (superlative)'): F(f'{tag}: "{W[j][0]}" ({l_[1]}) is called {pe} without a case')
            # πλήν before a genitive with no verb of its own is the preposition; μᾶλλον, ὀρθότατα … beside a verb are adverbs (EDITORIAL.md 15.3), πότερα "whether" the particle (15.9)
            for q, j in enumerate(wi):
                if j is None: continue
                pe = P[W[j][2]][0]; nx = next((P[W[k][2]][0] for k in wi[q + 1:q + 2] if k is not None), '')
                if L[W[j][1]][0] == 'πλήν' and 'genitive' in nx and pe != 'preposition': F(f'{tag}: πλήν before a genitive is called {pe}')
                if base(W[j][0]) == 'ποτερα' and 'nominative' not in pe and pe != 'particle': F(f'{tag}: πότερα is called {pe}')
            # verbs: a finite verb card should not be tagged as a noun role, and vice versa (consistency of manual roles and morphology)
            for q, (w, j) in enumerate(zip(ws, wi)):
                if j is None or q >= len(r) or not (0 <= j < len(W)): continue
                pe = P[W[j][2]][0]
                if r[q] == 'pred' and not re.match(r'verb: .*(indicative|subjunctive|optative|imperative)|verbal adjective|adjective', pe) and not pe.startswith('verb'):
                    Wn(f'{tag}: "{w}" tagged pred but card says "{pe}"')
                if r[q] == 'ipred' and pe.startswith('verb') and not re.search(r'infinitive|participle', pe):
                    Wn(f'{tag}: "{w}" tagged ipred but card says "{pe}"')
                if r[q] in ('art',) and 'article' not in pe:
                    Wn(f'{tag}: "{w}" tagged art but card says "{pe}"')
        # 6. analysed words occur in the Greek
        for p in e['parts']:
            if len(p) < 3: F(f'{tag}: part without role: {p[0]}'); continue
            for l in LANGS:
                if not p[1].get(l): F(f'{tag}: part "{p[0]}" missing {l}')
            gw = {wjs(x) for x in ws}
            for x in p[0].split():
                if wjs(x) and wjs(x) not in gw: F(f'{tag}: part word "{x}" not in the Greek')
    titles[i] = h['title']
import handouts_site as hs
for i, n, w, want, got in hs.against_site(H): F(f'{i} ex {n}: "{w}" is {got} here, {want} in the text of the site')
import handouts_role_fixes as rf
RF = rf.fixes()
for x in rf.problems(RF, H) + rf.against(H) + rf.tygchano(H): F(' '.join(map(str, x)))
# the check itself: a role put back, a word that is not there and a genitive of comparison as object must each be found
f0 = next(f for f in RF if f[6].startswith('genitive of comparison') and f[0] == 'gen_comp'); e0 = H[f0[0]]['examples'][int(f0[1]) - 1]; k0 = int(f0[2]) - 1; r0 = e0['r'][k0]; e0['r'][k0] = 'iobj'
s0 = H['gen_part']; k0 = rf.words(s0['examples'][7]['g']).index('ὄν'); r0 = s0['examples'][7]['r'][k0]; s0['examples'][7]['r'][k0] = 'pnom'      # a supplementary participle coded pnom must be noticed (1 January 2027)
if r0 != 'ipred' or not any('ὄν' in x for x in rf.tygchano({'gen_part': s0})): F('a participle with τυγχάνω coded pnom passes')
s0['examples'][7]['r'][k0] = r0
if not rf.problems(RF, H) or not rf.against({f0[0]: H[f0[0]]}): F('a genitive of comparison coded iobj passes')
e0['r'][k0] = r0
if not rf.problems([[*f0[:3], 'οὐδέν', *f0[4:]]], H): F('a correction of another word passes')
print(f'{len(H)} handouts, {nex} examples, {nwords} Greek words')
print(f'FAIL: {len(fails)}   WARN: {len(warns)}')
for m in fails[:200]: print('  FAIL', m)
if '--strict' in sys.argv or '-v' in sys.argv:
    for m in warns[:300]: print('  warn', m)
sys.exit(1 if fails else 0)
