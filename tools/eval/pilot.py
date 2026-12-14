"""Pilot comparison (Dec 2026) of the site's word cards with other analysers on 1000 Plato/Xenophon tokens.
Sources per token: Academia (data/<text>.json, current card) · GLAUx (original lemma/postag, and whether the sentence is
hand-annotated: then it comes from Perseus AGDT, Pedalion or Gorman, see DATA_SOURCES.md) · Morpheus (all analyses of the
form, no context) · Lemming database (table `blt` of lemmatizer.sqlite: all lemma/postag pairs of the form, no context —
NOT the Lemming program, which could not be run here).
usage: pilot.py OUT.tsv   (needs /tmp/gt/glaux/xml, MORPHEUS=/home/claude/morpheus, LEMDB=/tmp/ev/lemdb/lemmatizer.sqlite)
Writes one row per token with normalised features and agreement flags; tools/eval/README.md explains the columns."""
import sys, os, re, json, random, sqlite3, subprocess, collections, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
GX = '/tmp/gt/glaux/xml/'
MORPH = os.environ.get('MORPHEUS', '/home/claude/morpheus')
LEMDB = os.environ.get('LEMDB', '/tmp/ev/lemdb/lemmatizer.sqlite')
OUT = sys.argv[1]
src = open(os.path.join(ROOT, 'tools/roles.py'), encoding='utf8').read()
TEXTS = eval(re.search(r'TEXTS = (\{.*?\})\n', src, re.S).group(1))
for line in re.findall(r'TEXTS\.update\((.*)\)\n', src): TEXTS.update(eval(line))

def nfc(s): return U.normalize('NFC', s)
def plain(s): return ''.join(c for c in U.normalize('NFD', s.lower()) if not U.combining(c)).replace('ς', 'σ')
def lemkey(l): return plain(re.sub(r'[¹²³⁴0-9]', '', l.split(' (')[0])).strip()

# ---- feature normalisation: dict pos, per, num, tns, mood, voice, gen, case
AG = dict(per={'1': '1', '2': '2', '3': '3'}, num={'s': 'sg', 'p': 'pl', 'd': 'du'},
          tns={'p': 'pres', 'i': 'impf', 'r': 'perf', 'l': 'plpf', 't': 'fperf', 'f': 'fut', 'a': 'aor'},
          mood={'i': 'ind', 's': 'subj', 'o': 'opt', 'n': 'inf', 'm': 'imp', 'p': 'part'},
          voice={'a': 'act', 'm': 'mid', 'p': 'pass', 'e': 'mp'}, gen={'m': 'm', 'f': 'f', 'n': 'n', 'c': 'c'},
          case={'n': 'nom', 'g': 'gen', 'd': 'dat', 'a': 'acc', 'v': 'voc'})
def agdt(t):
    t = (t or '---------').ljust(9, '-')
    f = {'pos': {'b': 'c'}.get(t[0], t[0]) if t[0] != '-' else ''}   # GLAUx 'b' = conjunction (coordinating)
    for k, i in (('per', 1), ('num', 2), ('tns', 3), ('mood', 4), ('voice', 5), ('gen', 6), ('case', 7)):
        v = AG[k].get(t[i]); 
        if v: f[k] = v
    if f['pos'] == 'v' and f.get('mood') == 'part': f['pos'] = 'v'
    return f
POSW = [('definite article', 'l'), ('crasis', ''), ('noun', 'n'), ('verb', 'v'), ('adjective', 'a'), ('adverb', 'd'),
        ('pronoun', 'p'), ('preposition', 'r'), ('conjunction', 'c'), ('particle', 'g'), ('interjection', 'i'), ('numeral', 'm')]
def site(p):
    head = p.split(' · ')[-1]
    f = {'pos': next((c for w, c in POSW if head.startswith(w) or (w == 'pronoun' and 'pronoun' in head.split(':')[0])), '')}
    for k, d in (('case', {'nominative': 'nom', 'genitive': 'gen', 'dative': 'dat', 'accusative': 'acc', 'vocative': 'voc'}),
                 ('num', {'singular': 'sg', 'plural': 'pl', 'dual': 'du'}), ('gen', {'masculine': 'm', 'feminine': 'f', 'neuter': 'n', 'common': 'c'}),
                 ('mood', {'indicative': 'ind', 'subjunctive': 'subj', 'optative': 'opt', 'imperative': 'imp', 'infinitive': 'inf', 'participle': 'part'})):
        for w, v in d.items():
            if re.search(r'\b' + w + r'\b', head): f[k] = v; break
    for w, v in (('future perfect', 'fperf'), ('pluperfect', 'plpf'), ('imperfect', 'impf'), ('present', 'pres'), ('future', 'fut'), ('aorist', 'aor'), ('perfect', 'perf')):
        if re.search(r'\b' + w + r'\b', head): f['tns'] = v; break
    for w, v in (('middle/passive', 'mp'), ('middle-passive', 'mp'), ('passive', 'pass'), ('middle', 'mid'), ('active', 'act')):
        if w in head: f['voice'] = v; break
    m = re.search(r'([123])(?:st|nd|rd) person', head)
    if m: f['per'] = m.group(1)
    return f
MO = dict(tns={'pres': 'pres', 'imperf': 'impf', 'fut': 'fut', 'aor': 'aor', 'perf': 'perf', 'plupf': 'plpf', 'futperf': 'fperf'},
          mood={'ind': 'ind', 'subj': 'subj', 'opt': 'opt', 'imperat': 'imp', 'inf': 'inf', 'part': 'part'},
          voice={'act': 'act', 'mid': 'mid', 'pass': 'pass', 'mp': 'mp'}, num={'sg': 'sg', 'pl': 'pl', 'dual': 'du'},
          per={'1st': '1', '2nd': '2', '3rd': '3'})
def morph(s):
    f = {}
    for tok in re.split(r'[\s]+', s.strip()):
        for k, d in MO.items():
            if tok in d: f[k] = d[tok]
    cs = [c for c in ('nom', 'gen', 'dat', 'acc', 'voc') if re.search(r'\b' + c + r'\b', s)]
    gs = [g for g, w in (('m', 'masc'), ('f', 'fem'), ('n', 'neut')) if w in s]
    out = []
    for c in cs or ['']:
        for g in gs or ['']:
            x = dict(f)
            if c: x['case'] = c
            if g: x['gen'] = g
            out.append(x)
    return out
MORPHK = ('per', 'num', 'tns', 'mood', 'voice', 'gen', 'case')
def same_morph(a, b, keys=MORPHK):
    """a ⊆ b on the keys both mark; voice mp matches mid or pass; gender c matches m/f"""
    for k in keys:
        x, y = a.get(k), b.get(k)
        if not x or not y: continue
        if k == 'voice' and 'mp' in (x, y) and {x, y} & {'mid', 'pass', 'mp'} == {x, y}: continue
        if k == 'gen' and 'c' in (x, y) and {x, y} <= {'m', 'f', 'c'}: continue
        if x != y: return False
    return True

# ---- tokens: site cards aligned to GLAUx words (alignment as in tools/constructions.py)
def glaux(text):
    xf, book = TEXTS[text]; toks = []; sid = 0; man = {}
    for m in re.finditer(r'<sentence ([^>]*)>|<word ([^>]*)/>', open(GX + xf + '.xml', encoding='utf8').read()):
        if m.group(2) is None:
            sid += 1; man[sid] = 'analysis="manual"' in m.group(1); continue
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(2)))
        if book and a.get('div_book') != book: continue
        a['sid'] = sid; a['man'] = man[sid]; a['form'] = nfc(a['form']); a['lemma'] = nfc(a.get('lemma', ''))
        toks.append(a)
    return [t for t in toks if (t.get('postag') or 'u')[0] != 'u' and t['form'] not in ('', '·', ',', '.', ';')]
rows = []
for text in TEXTS:
    d = json.load(open(os.path.join(ROOT, 'data', text + '.json'), encoding='utf8'))
    W = d['W']; BW = [plain(w[0]) for w in W]
    sec = {}
    for p, ss in d['pages']:
        for s in ss:
            for i in range(s[2][0] - 1, s[2][1]): sec[i] = f'{p}.{s[0]}'
    words = glaux(text); wi = 0
    for k, t in enumerate(words):
        f = plain(t['form']); j0 = None
        for j in range(wi, min(wi + 6, len(W))):
            if BW[j] == f: j0 = j; break
        if j0 is None: continue
        wi = j0 + 1; w = W[j0]
        rows.append(dict(text=text, i=j0 + 1, sec=sec.get(j0, ''), form=w[0], a_lem=d['L'][w[1]][0], a_parse=d['P'][w[2]][0] if w[2] is not None else '',
                         g_lem=t['lemma'], g_tag=t.get('postag', ''), manual=t['man'],
                         ctx=' '.join(x[0] for x in W[max(0, j0 - 7):j0]) + ' ⟦' + w[0] + '⟧ ' + ' '.join(x[0] for x in W[j0 + 1:j0 + 8])))

# ---- sample: 400 random hand-annotated + 300 hard hand-annotated + 300 hard automatic (seeded)
def hard(r):
    f = plain(r['form']); a = r['a_parse']
    return (f in {'οτι', 'ο τι', 'η', 'αν', 'ην', 'ει', 'ω', 'ου', 'ως', 'τι', 'τις', 'ταυτα', 'αυτη', 'ταυτη', 'οιον', 'ουν', 'μη', 'ποτε', 'που', 'πως', 'ειεν', 'εαν', 'ταυτον'}
            or '’' in r['form'] or 'crasis' in a or re.search(r'θη|θε[ιν]', f) and 'aorist' in a or 'neuter' in a and ('nominative' in a or 'accusative' in a)
            or 'participle' in a or 'dual' in a or re.search(r'(ει|ου|ω)σι?ν?$', f) and 'verb' in a)
random.seed(20261214)
man = [r for r in rows if r['manual']]; aut = [r for r in rows if not r['manual']]
samp = random.sample(man, 400)
rest = [r for r in man if r not in samp and hard(r)]
samp += random.sample(rest, 300) + random.sample([r for r in aut if hard(r)], 300)
for n, r in enumerate(samp): r['set'] = 'random_manual' if n < 400 else 'hard_manual' if n < 700 else 'hard_auto'

# ---- Morpheus (all analyses of the form)
sys.argv = ['x', os.path.join(ROOT, 'data/euthyphro.json'), '/dev/null']
BETA = {'α': 'a', 'β': 'b', 'γ': 'g', 'δ': 'd', 'ε': 'e', 'ζ': 'z', 'η': 'h', 'θ': 'q', 'ι': 'i', 'κ': 'k', 'λ': 'l', 'μ': 'm',
        'ν': 'n', 'ξ': 'c', 'ο': 'o', 'π': 'p', 'ρ': 'r', 'σ': 's', 'ς': 's', 'τ': 't', 'υ': 'u', 'φ': 'f', 'χ': 'x', 'ψ': 'y', 'ω': 'w'}
MARK = {'̓': ')', '̔': '(', '́': '/', '̀': '/', '͂': '=', 'ͅ': '|', '̈': '+'}
UNB = {v: k for k, v in BETA.items() if k != 'ς'}
def beta(w): return ''.join(BETA.get(c, MARK.get(c, '')) for c in U.normalize('NFD', w.lower())) + ("'" if w.endswith(('’', '᾽', 'ʼ')) else '')
forms = sorted({r['form'] for r in samp})
out = subprocess.run([os.path.join(MORPH, 'bin/cruncher'), '-d'], input='\n'.join(beta(f) for f in forms) + '\n', capture_output=True, text=True,
                     env={**os.environ, 'MORPHLIB': os.path.join(MORPH, 'stemlib')}).stdout
MA = collections.defaultdict(list); cur = lem = None
for ln in out.split('\n'):
    if ln.startswith(':raw '): cur = ln[5:].strip(); continue
    if ln.startswith(':lem '): lem = ''.join(UNB.get(c, '') for c in re.sub(r'\d', '', ln[5:].strip().split(',')[0].lower())); continue
    if ln.startswith(':end ') and cur: MA[cur].append((lem, re.sub(r'\s+', ' ', ln[5:]).strip()))
# ---- Lemming database (all lemma/postag pairs of the form)
db = sqlite3.connect(LEMDB)
def acute(f): return nfc(U.normalize('NFD', f).replace('\u0300', '\u0301'))
def lemming(f):
    f = acute(f)
    r = db.execute('select distinct lemma,pos from blt where form=?', (f,)).fetchall()
    r += [(l, p.ljust(9, '-')) for l, p in db.execute('select lemma,pos from lemma_to_pos_map where lemma=? and pos in ("c","g","i","r","d","e")', (f,)).fetchall()]
    if not r: r = [(l, 'd--------') for (l,) in db.execute('select lemma from adverbs where form=?', (nfc(f),)).fetchall()]
    if not r:
        r = db.execute('select lemma,pos from common_parses where form=?', (nfc(f),)).fetchall()
    return r

cols = ['set', 'text', 'i', 'sec', 'form', 'a_lem', 'a_parse', 'g_lem', 'g_tag', 'manual', 'morpheus', 'lemming',
        'lem_a_g', 'pos_a_g', 'morph_a_g', 'a_in_morpheus', 'a_in_lemming', 'g_in_morpheus', 'g_in_lemming', 'n_morpheus', 'n_lemming', 'ctx']
with open(OUT, 'w', encoding='utf8') as fh:
    fh.write('\t'.join(cols) + '\n')
    for r in samp:
        A = site(r['a_parse']); G = agdt(r['g_tag'])
        ma = MA.get(beta(r['form']), []); le = lemming(r['form'])
        mfe = [(l, x) for l, s in ma for x in morph(s)]; lfe = [(lemkey(l), agdt(p)) for l, p in le]
        al, gl = lemkey(r['a_lem']), lemkey(r['g_lem'])
        def inn(lem, f, cands): return any((l == lem or l.rstrip('0123456789') == lem) and same_morph(f, x) for l, x in cands)
        r.update(morpheus=' ; '.join(sorted({f'{l}: {s}' for l, s in ma}))[:300], lemming=' ; '.join(sorted({f'{l} {p}' for l, p in le}))[:300],
                 lem_a_g=int(al == gl), pos_a_g=int((A['pos'] or 'x') == (G['pos'] or 'x') or {A['pos'], G['pos']} <= {'p', 'a', 'm'}),
                 morph_a_g=int(same_morph(A, G) and same_morph(G, A)),
                 a_in_morpheus=int(inn(al, A, mfe)) if ma else '', a_in_lemming=int(inn(al, A, lfe)) if le else '',
                 g_in_morpheus=int(inn(gl, G, mfe)) if ma else '', g_in_lemming=int(inn(gl, G, lfe)) if le else '',
                 n_morpheus=len(ma), n_lemming=len(le))
        fh.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
c = collections.Counter()
for r in samp:
    c[(r['set'], 'lemma≠')] += 1 - r['lem_a_g']; c[(r['set'], 'pos≠')] += 1 - r['pos_a_g']; c[(r['set'], 'morph≠')] += 1 - r['morph_a_g']
    c[(r['set'], 'A∉Morpheus')] += r['a_in_morpheus'] == 0; c[(r['set'], 'A∉Lemming')] += r['a_in_lemming'] == 0
    c[(r['set'], 'unknown Morpheus')] += r['n_morpheus'] == 0; c[(r['set'], 'unknown Lemming')] += r['n_lemming'] == 0
for k in sorted(c): print(k, c[k])
