#!/usr/bin/env python3
"""Reading of the infinitives of further books for tools/infinitives.tsv: inventory, sheets for two readers apart, planted controls, comparison, sheet for the third reader, register lines and mark lines. All reading is AI review.
The tree of GLAUx only names candidates for the statistics; no reader sees it and no mark comes from it.
Items are named TEXT.SECTION.WORD (crito.45.4.3), never by the number of a book: Anabasis 1, Memorabilia 1 and Cyropaedia 1 can stand in one folder.
usage: infinitives_pack.py pack DIR TEXT…        DIR/inv.json, controls.json, sheets r1pN.md, r2pN.md (the readers answer in r1pN.ans.tsv …: id, mark, function, subject, words, governor, sure, note)
       infinitives_pack.py check DIR [BOOK…]     lines missing or wrong in the answers; how the controls were answered
       infinitives_pack.py tells DIR             can the false marks be known by their technical traits: shares among the false and the true ones
       infinitives_pack.py third DIR             third.md with every place where the two differ or one is not sure, and planted questions (controls_third.json)
       infinitives_pack.py take DIR              lines for tools/infinitives.tsv and tools/mark_fixes.tsv (DIR/reg.tsv, DIR/fix.tsv; DIR/open.tsv: id, the two readings and, where the word has two marks, the open one; DIR/decide.tsv: id, marks, reason and, if they change, subject, words and governor, where the coordinator decides by hand); nothing in the repository is written
       infinitives_pack.py stat DIR              the numbers
       infinitives_pack.py audit DIR TEXT…       sheets for independent auditors (DIR/auN; their task: tools/stages/infinitives_charmides_meno_2/AUDIT.md); audited DIR: their findings
       infinitives_pack.py old DIR TEXT…         sheets for marks that stood before and lack a reader; oldcheck, oldthird, oldtake DIR: as check, third, take (its false marks are the nearest object, not twins of true ones as in pack)
Order for a new work: pack, check, third, take, lines into the register and mark_fixes.tsv, `book` lines into infinitives_books.tsv; then old … oldtake for the older marks. Until that is done, `fit` of tools/infinitives.py names every older mark whose function is not known: the work is not finished and does not belong in COMPLETE.
The tree: env GLAUX (folder of the XML files; which file and book, says tools/roles.py). The sheets and the seeds are the same on every run with the same data."""
import ast, collections, difflib, json, math, os, random, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import infinitives as inf, sheet_guard
from token_select import one; from mark_fixes import FAR
GL = os.environ.get('GLAUX', '/tmp/gt/glaux/xml'); SHORT = {'an_inf': 'an', 'art_inf': 'art', 'hoste_inf': 'hos', 'prin': 'pri'}; LONG = {v: k for k, v in SHORT.items()}; ALL = {'aci', 'nci', 'an', 'art', 'hos', 'pri'}
SAME = {'βούλομαι', 'δύναμαι', 'ἐθέλω', 'πειράω', 'μέλλω', 'τολμάω', 'ἐπιχειρέω', 'ἐπιθυμέω'}; WANT = {'aci': 24, 'nci': 12, 'art_inf': 8, 'hoste_inf': 6, 'an_inf': 6, 'prin': 2}
nfc = lambda s: U.normalize('NFC', s); base = lambda s: nfc(''.join(c for c in U.normalize('NFD', s.lower()) if not U.combining(c)))
def trees():
    """{text: (GLAUx file, book or None)}: the table of tools/roles.py, read without running it"""
    env = {}; src = open(os.path.join(R, 'tools', 'roles.py'), encoding='utf8').read()
    for n in ast.parse(src).body:
        if 'TEXTS' in (ast.get_source_segment(src, n) or '').split('(')[0].split('=')[0] and isinstance(n, (ast.Assign, ast.Expr)): exec(compile(ast.Module([n], []), 'roles.py', 'exec'), env)
    return env['TEXTS']
def inventory(texts):
    """every infinitive of the texts; the tree of GLAUx, where there is one, adds candidates only"""
    I, TR, files = [], trees(), {}
    for t in texts:
        X = inf.data(t); W = X['W']; P = [p[0] for p in X['P']]; f, book = TR.get(t, (None, None)); path = os.path.join(GL, f'{f}.xml'); M = {}
        if f and not os.path.exists(path): sys.exit(f'{path} is missing: the inventory of {t} needs it (env GLAUX)')
        if f and f not in files: files[f] = [dict(re.findall(r'([\w:]+)="([^"]*)"', nfc(l))) for l in open(path, encoding='utf8') if '<word' in l]
        S = [a for a in files.get(f, ()) if (book is None or a.get('div_book') == book) and a.get('postag', '-')[:1] != 'u' and base(a['form'])]
        for x, y, n in difflib.SequenceMatcher(None, [base(w[0]) for w in W], [base(a['form']) for a in S], autojunk=False).get_matching_blocks(): M.update({x + k: S[y + k] for k in range(n)})
        byid = {a['id']: a for a in S}; pos = {a['id']: k for k, a in M.items()}; ch = collections.defaultdict(list); marks = collections.defaultdict(list)
        for a in S: ch[a.get('head', '')].append(a)
        for c in X.get('C', []): marks[c[0]].append(c)
        for sec, (lo, hi) in inf.sections(X).items():
            for i in range(lo, hi):
                if W[i][2] is None or 'infinitive' not in P[W[i][2]]: continue
                a = M.get(i); h = byid.get(a.get('head', '')) if a else None
                while h is not None and h.get('relation', '').split('_')[0] in ('COORD', 'APOS', 'AuxX', 'AuxY', 'AuxZ'): h = byid.get(h.get('head', ''))
                acc = lambda rel: [pos[k['id']] for k in (ch[a['id']] if a else []) if k.get('relation', '').startswith(rel) and k.get('postag', '')[7:8] == 'a' and k['id'] in pos]
                x = dict(t=t, sec=sec, i=i, id=inf.ident(t, sec, i - lo + 1), form=W[i][0], marks=[c for c in marks[i] if c[1] in inf.CODES], head=h.get('lemma') if h else None, hp=pos.get(h['id']) if h else None, sbj=acc('SBJ'), obj=acc('OBJ'), an=[k for k in range(max(lo, i - 12), min(hi, i + 8)) if X['L'][W[k][1]][0] == 'ἄν'])
                m = {c[1] for c in x['marks']}; x['cls'] = 'N' if not m else 'P' if m & {'aci', 'nci'} and x['an'] and 'an_inf' not in m or m == {'an_inf'} else 'M'; I.append(x)
    return I
def numbered(d, sec, S={}):
    """the text of a section, every word with its number; the 30 words before it and 20 after it, numbered on: 0, -1, -2 backwards, and beyond the last word"""
    a, b = inf.sections(d)[sec]; W = [w[0] for w in d['W']]; txt = next(s[1] for p in d['pages'] for s in p[1] if f'{p[0]}.{s[0]}' == sec); pos, o = 0, ''
    for j in range(a, b):
        m = re.compile(r'[⟨⟩\[\]†]*'.join(map(re.escape, W[j]))).search(txt, pos)   # the signs of the editor may stand inside a word
        m = m or re.compile(r'\[[^\]]*\]' + re.escape(base(W[j])[:1]) + '?.?' + re.escape(W[j][1:])).search(txt, pos)   # [παρ]έχοιμι for ἔχοιμι
        if not m: o += f' {W[j]}/{j - a + 1}'; continue
        o += txt[pos:m.end()] + f'/{j - a + 1}'; pos = m.end()
    out = lambda r: ' '.join(f'{W[j]}/{j - a + 1}' for j in r); return f"(before: … {out(range(max(0, a - 30), a))})\n{o}{txt[pos:]}\n(after: {out(range(b, min(len(W), b + 20)))} …)"
def load(DIR): I = json.load(open(f'{DIR}/inv.json', encoding='utf8')); return I, {x['id']: x for x in I}, {t: inf.data(t) for t in dict.fromkeys(x['t'] for x in I)}
site = lambda x: frozenset(SHORT.get(c[1], c[1]) for c in x['marks'])
def shares(pool, n, rnd, part=4):
    """controls of one kind for two readers: ([for both], [reader 1 alone], [reader 2 alone]). One in `part` is common, to compare the two; the rest differ. A small pool gives fewer controls, never more common ones"""
    n = min(n, len(pool) * part // (2 * part - 1) or min(1, len(pool) // 2)); c = n // part; L = rnd.sample(pool, min(len(pool), 2 * n - c)); return L[:c], L[c:n], L[n:2 * n - c]
def phrase(d, j, S):
    """a noun or pronoun with its article and attributes, the words that stand beside it in the same case, number and gender: the words of a false mark are given in full, as those of a true one"""
    p = lambda k: d['P'][d['W'][k][2]][0] if k in S and d['W'][k][2] is not None else ''; z = lambda k: p(k).split(':')[-1].split()[:3]; ok = lambda k: p(k).startswith(('definite', 'adjective', 'numeral', 'noun', 'pronoun', 'demonstrative', 'indefinite', 'possessive')) and z(k) == z(j) and len(z(j)) == 3; a = b = j
    while ok(a - 1): a -= 1
    while ok(b + 1) and d['L'][d['W'][b][1]][0] != 'ὁ' and d['L'][d['W'][b + 1][1]][0] != 'ὁ': b += 1
    return list(range(a, b + 1))
KIND = {'say': {'φημί', 'οἴομαι', 'νομίζω', 'ἡγέομαι', 'λέγω', 'ὁμολογέω', 'δηλόω', 'συγχωρέω', 'φάσκω', 'ἀκούω', 'ἐλπίζω', 'ὑπισχνέομαι', 'ὑπολαμβάνω', 'τίθημι', 'ὄμνυμι', 'σύμφημι', 'ὑποπτεύω', 'πιστεύω'}, 'seem': {'δοκέω', 'φαίνω', 'ἔοικα', 'κινδυνεύω'}, 'must': {'δεῖ', 'χρή', 'ἔξεστι', 'ἔξεστιν', 'προσήκω', 'πρέπω', 'συμβαίνω', 'δέω'}, 'will': {*SAME, 'δέομαι', 'κελεύω', 'ἐάω', 'ἀξιόω', 'ποιέω', 'ἀναγκάζω', 'κωλύω', 'πείθω', 'διδάσκω', 'οἷός'}}
_USUAL = set()
def usual(I, D):
    """the governing words that three or more true aci and nci of these sheets have"""
    _USUAL.clear(); _USUAL.update(l for l, n in collections.Counter(D[x['t']]['L'][D[x['t']]['W'][c[3][0]][1]][0] for x in I if x['cls'] == 'M' for c in x['marks'] if c[1] in ('aci', 'nci') and c[3]).items() if n > 2)
def traits(x, D, w, g):
    """what can be seen of a mark without understanding the sentence: the shape of its words, the kind and the place of its governing word, what stands between"""
    d = D[x['t']]; S = inf_sec(x); par = lambda j: d['P'][d['W'][j][2]][0] if d['W'][j][2] is not None else ''; i = x['i']; near_ = lambda n: 'near' if n <= 3 else 'middle' if n <= 8 else 'far'
    o = {'words': ('none',) if not w else ('one' if len(w) == 1 else 'more', 'after' if min(w) > i else 'before'), 'words, distance': near_(min(abs(j - i) for j in w)) if w else 'none', 'infinitive': 'be, become' if d['L'][d['W'][i][1]][0] in ('εἰμί', 'γίγνομαι') else 'other', 'stop between word and infinitive': any(j in S and re.search('[.;·!]', gap(x, D, *sorted((j, i)))) is not None for j in w)}
    if not g: return {**o, 'governor, usual': 'none', 'governor': 'none', 'governor, form': 'none', 'governor, place': 'none', 'between': 'none'}
    l = d['L'][d['W'][g[0]][1]][0]; k = next((k for k, v in KIND.items() if l in v), 'verb' if par(g[0]).startswith('verb') else 'noun, adjective'); a, b = sorted((g[0], i)); q = '' if a not in S or b not in S else gap(x, D, a, b)
    return {**o, 'governor, usual': 'yes' if l in _USUAL else 'no', 'governor': k, 'governor, form': next((z for z in ('infinitive', 'participle') if z in par(g[0])), 'finite' if par(g[0]).startswith('verb') else 'noun, adjective'), 'governor, place': 'after' if g[0] > i else 'other section' if g[0] not in S else near_(i - g[0]), 'between': 'stop' if re.search('[.;·!]', q) else 'infinitive' if any('infinitive' in par(j) for j in range(a + 1, b)) else 'comma' if ',' in q else 'nothing'}
_G = {}
def gap(x, D, a, b):
    """the text between two words of a section"""
    d = D[x['t']]; k = (x['t'], x['sec'])
    if k not in _G:
        t = next(s[1] for p in d['pages'] for s in p[1] if f'{p[0]}.{s[0]}' == x['sec']); pos, o = 0, {}
        for j in inf_sec(x): q = t.find(d['W'][j][0], pos); q = pos if q < 0 else q; o[j] = (q, q + len(d['W'][j][0])); pos = o[j][1]
        _G[k] = t, o
    t, o = _G[k]; return t[o[a][1]:o[b][0]]
PERSON = {'πείθω', 'κωλύω', 'διακωλύω', 'διδάσκω', 'ἀναγκάζω', 'αἰτέω', 'πέμπω', 'ἐθίζω', 'παρακαλέω', 'προτρέπω', 'παρασκευάζω', 'παρέχω', 'δίδωμι', 'ἐπιτρέπω'}   # a person beside them is their object, no subject of the infinitive
NEAR = KIND['say'] | KIND['seem'] - {'κινδυνεύω'}   # after these a true nci stands; after a verb of will or κινδυνεύω never, as the task of the readers says: a false one there would give itself away
def fakes(x, D, code):
    """the false marks that this place offers: [[code, words, governing word]]. Not any words at all, which a reader sees at a glance, but the errors that lie near: aci with the object of the infinitive, with the person that is the object of πείθω, κωλύω, with the subject that stands one level higher; nci where the subject is merely the same (οἶμαι εἰδέναι) or where δοκεῖ is impersonal, never after βούλομαι or κινδυνεύω. A place that offers none is no control"""
    d = D[x['t']]; S = inf_sec(x); p = lambda j: d['P'][d['W'][j][2]][0] if d['W'][j][2] is not None else ''; L = lambda j: d['L'][d['W'][j][1]][0]; R_ = d.get('R') or '?' * len(d['W']); i = x['i']; own = [c[3] for c in x['marks'] if c[3]]
    g = own[0] if own else [x['hp']] if x.get('hp') is not None and abs(x['hp'] - i) < 40 else [j for j in range(max(S[0], i - 14), min(S[-1] + 1, i + 5)) if j != i and p(j).startswith('verb') and inf.governs(d, j)]; g = sorted(g, key=lambda j: (j > i, abs(j - i)))[:1]
    if not g or g[0] in S and re.search('[.;·!]', gap(x, D, *sorted((g[0], i)))): return []   # a governing word beyond a full stop shows the plant
    k = L(g[0]); case, mem = ('accusative', 'So?') if code == 'aci' else ('nominative', 'sn?')
    if code == 'aci' and k in SAME - {'βούλομαι', 'ἐθέλω'} or code == 'nci' and k not in NEAR: return []
    W_ = [j for j in range(max(S[0], i - 12), min(S[-1] + 1, i + 6)) if j != i and case in p(j) and R_[j] in mem and not re.search('[.;·!]', gap(x, D, *sorted((j, i))))]
    head = [j for j in W_ if R_[j] != 'n' and not p(j).startswith(('definite', 'verb', 'preposition', 'relative')) and not any(q in S and p(q).startswith('preposition') for q in (j - 1, j - 2, j - 3))]; P_ = list(dict.fromkeys(tuple(phrase(d, j, S)) for j in sorted(head, key=lambda j: abs(j - i))))[:3]; pred = [j for j in W_ if R_[j] == 'n']
    up = [tuple(j for j in c[2] if j in S) for c in d.get('C', []) if c[0] == g[0] and c[1] == code and c[2]]   # the subject of the governing infinitive
    V = [*(w for w in up if w), *P_, *(tuple(sorted({*a, *pred})) for a in P_[:2] if pred), *([tuple(pred)] if pred else []), *(tuple(sorted({*a, *b})) for a in P_[:1] for b in P_[1:])] + ([()] if code == 'nci' else [])
    if code == 'aci' and k in PERSON: V = [w for w in V if any(R_[j] == 'o' for j in w)]
    return [[code, list(w), z] for w in dict.fromkeys(V) for z in (g, []) if i not in w and g[0] not in w]
def odds(x, w, g):
    """the numbers behind the traits, for the choice of a twin"""
    i = x['i']; cut = lambda n: max(-12, min(12, n)); return (len(w), min((abs(j - i) for j in w), default=0), cut(g[0] - i) if g else 0, max(w) - min(w) if w else 0)
def like(pool, true, n, D, code, rnd, bar=lambda x: ()):
    """n places of the pool with false marks, each the twin of a true one: drawn at random from the true marks (true: [(traits, numbers)]), then the place whose false mark differs from it least in all traits together, in one of them at the most. A true mark without a twin is passed over, so there may be fewer controls, never an odd one; at the end the kinds that are too many are cut down"""
    P_ = [x for x in pool if 'fk' not in x]; rnd.shuffle(P_); F = [(x, f, traits(x, D, f[1], f[2]), odds(x, f[1], f[2])) for x in P_ for f in fakes(x, D, code) if not set(f[1]) & set(bar(x))]; o = []; used = set()
    if not true:   # a text without any true mark of this kind has nothing to be like
        for x, f, t, z in F:
            if len(o) < n and x['id'] not in used: used.add(x['id']); x['fk'] = f; x['near'] = f[1]; x['tr'] = t; o.append(x)
        return o
    T = true[:]; rnd.shuffle(T); T = (T * (2 * n // len(T) + 1))[:2 * n]
    for t0, z0 in T:
        if len(o) >= n: break
        best = min(((sum(t[k] != t0[k] for k in t0) + sum(min(4, abs(a - b)) for a, b in zip(z, z0)) / 8 + rnd.random() / 50, m) for m, (x, f, t, z) in enumerate(F) if x['id'] not in used), default=None)
        if best is None: break
        if best[0] > 1.3: continue
        x, f, t, z = F[best[1]]; used.add(x['id']); x['fk'] = f; x['near'] = f[1]; x['tr'] = t; o.append(x)
    S_ = {k: collections.Counter(t[k] for t, _ in true) for k in true[0][0]}
    floor = max(1, min(n, len(o)) // 4)   # of the places found, not of those asked for: many packages ask for more twins than two texts have
    while len(o) > floor:
        over = max(((sum(x['tr'][k] == v for x in o) / len(o) - S_[k][v] / len(true), k, v) for k in S_ for v in {x['tr'][k] for x in o}), key=lambda z: z[0])
        if over[0] <= .06: break
        # of these the one without which all the traits together lie nearest to the true marks: a chance one may put another trait out (Gorgias, Protagoras, 29 December 2026)
        C_ = {k: collections.Counter(x['tr'][k] for x in o) for k in S_}; m = len(o) - 1; off = lambda x: sum(max(0, (C_[k][v] - (x['tr'][k] == v)) / m - S_[k][v] / len(true)) ** 2 for k in S_ for v in C_[k])
        z = min((x for x in o if x['tr'][over[1]] == over[2]), key=lambda x: (off(x), rnd.random())); o.remove(z); del z['fk']
    return o
def controls(I, D, packs=1, seed=200):
    """{reader: {hidden, wrong, false: ids}}, the ids common to both. The numbers grow with the packages (those of the head of the file are for up to four). hidden: a true mark shown as missing; wrong: a true aci shown with the words of an object; false: an infinitive without a mark shown with one"""
    rnd = random.Random(seed); many = lambda n: round(n * max(1, packs / 4)); K = {r: dict(hidden=[], wrong=[], false=[]) for r in (1, 2)}; both = []
    def put(kind, pool, n):
        c, a, b = shares(pool, n, rnd); both.extend(x['id'] for x in c); K[1][kind] += [x['id'] for x in c + a]; K[2][kind] += [x['id'] for x in c + b]
    usual(I, D); M = [x for x in I if x['cls'] == 'M']; two = lambda n: 2 * n - n // 4; seen = lambda q: [(traits(x, D, c[2], c[3]), odds(x, c[2], c[3])) for x in M for c in x['marks'] if c[1] == q]; own = lambda x: [j for c in x['marks'] for j in c[2]]
    put('wrong', like([x for x in M if any(c[1] == 'aci' for c in x['marks'])], seen('aci'), two(many(8)), D, 'aci', rnd, own), many(8)); taken = {i for r in K for i in K[r]['wrong']}
    for q, n in WANT.items(): put('hidden', [x for x in M if x['marks'][0][1] == q and x['id'] not in taken], many(n))
    N = [x for x in I if x['cls'] == 'N' and not x['sbj']]; put('false', like(N, seen('aci'), two(many(15)), D, 'aci', rnd), many(15)); put('false', like(N, seen('nci'), two(many(9)), D, 'nci', rnd), many(9))
    return K, both
def tells(DIR):
    """can a false mark be known without reading the Greek? For every technical trait of a mark as the sheets show it: its share among the false ones and among the true ones, for aci and nci apart"""
    I, by, D = load(DIR); usual(I, D); key = json.load(open(f'{DIR}/controls.json', encoding='utf8')); T = {q: collections.defaultdict(lambda: [0, 0]) for q in ('aci', 'nci')}; N = {q: [0, 0] for q in T}
    for r in (1, 2):
        FA, WR = key[str(r)]['false'], set(key[str(r)]['wrong'])
        for f in sorted(os.listdir(DIR)):
            if not re.fullmatch(rf'r{r}p\d+\.md', f): continue
            for i, now_ in re.findall(r'^- \[(.*?)\] .*? · now: (.*)$', open(f'{DIR}/{f}', encoding='utf8').read(), re.M):
                x = by[i]; d = D[x['t']]; lo = inf_sec(x)[0]; p = lambda j: d['P'][d['W'][j][2]][0] if d['W'][j][2] is not None else ''; L = lambda j: d['L'][d['W'][j][1]][0]
                for q, w, g in re.findall(r'(aci|nci) words (\S+) governor (\S+?)(?:;|$)', now_):
                    k = i not in FA and i not in WR; w, g = ([lo + int(n) - 1 for n in re.findall(NUM, v)] for v in (w, g)); N[q][k] += 1; case = 'accusative' if q == 'aci' else 'nominative'
                    for t, y in {**{f'{a_}: {b_}': 1 for a_, b_ in traits(x, D, w, g).items()}, 'article left out before a word': any(j - 1 not in w and j > 0 and L(j - 1) == 'ὁ' and p(j - 1).split(':')[-1].split()[:3] == p(j).split(':')[-1].split()[:3] for j in w), 'words in another case': w and not any(case in p(j) for j in w), 'other marks beside it': ';' in now_}.items(): T[q][t][k] += bool(y)
    return {(q, t): (round(v[0] / max(1, N[q][0]), 2), round(v[1] / max(1, N[q][1]), 2)) for q in T for t, v in T[q].items()}, N
def verb_near(x, D):
    """a governing word for a false mark: the nearest finite verb or participle of the section, before the infinitive if there is one. Without it a false mark gives itself away (independent review, 26 December 2026)"""
    d = D[x['t']]; S = inf_sec(x); p = lambda j: d['P'][d['W'][j][2]][0] if d['W'][j][2] is not None else ''; V = [j for j in S if j != x['i'] and p(j).startswith('verb') and 'infinitive' not in p(j)]; return sorted(V, key=lambda j: (j > x['i'], abs(j - x['i'])))[:1]
def told(DIR):
    """the traits by which a false aci could be known (tells): a share more than .15 apart, .27 for the few nci"""
    return [(k, v) for k, v in tells(DIR)[0].items() if abs(v[0] - v[1]) > (.15 if k[0] == 'aci' else .27)]
def pack(DIR, books):
    """the sheets; the false marks are drawn by chance, and a draw by which they could be known without reading is thrown away for the next one (29 December 2026: the draw follows the data, one correction of a card can upset it)"""
    import contextlib, io
    for seed in range(200, 240):
        with contextlib.redirect_stdout(io.StringIO()) as o: draw(DIR, books, seed)
        if not told(DIR): break
    print(o.getvalue(), end='')
    if seed > 200: print('draw', seed - 199, 'taken' if not told(DIR) else 'is the last, and it still shows its false marks: say so in the report')
def draw(DIR, books, seed):
    """every infinitive of the texts, with an older mark or without, goes to both readers"""
    books = list(dict.fromkeys(books)); os.makedirs(DIR, exist_ok=True); I = inventory(books); D = {t: inf.data(t) for t in books}
    for x in I:   # the object that a false mark names: from the tree, or the nearest accusative filed as object
        d = D[x['t']]; S = range(*inf.sections(d)[x['sec']]); o = [j for j in x['obj'] if j in S]; x['near'] = o or [j for j in range(max(S[0], x['i'] - 5), min(S[-1] + 1, x['i'] + 5)) if d.get('R') and d['R'][j] == 'o' and d['W'][j][2] is not None and 'accusative' in d['P'][d['W'][j][2]][0] and d['L'][d['W'][j][1]][0] != 'ὁ'][:1] or ([] if d.get('R') else near(x, D))   # a text without sentence members: the nearest accusative
        x['near'] = phrase(d, x['near'][0], S) if x['near'] else []
    print(len(I), 'infinitives', dict(collections.Counter(x['cls'] for x in I)), 'each for both readers')
    parts = []
    for t in books:   # packages of about 110 questions, never across a book, a section never divided
        n = collections.Counter(x['sec'] for x in I if x['t'] == t); q = sum(n.values()); k = max(1, round(q / 110)); c = [[] for _ in range(k)]; run = 0
        for z in n: c[min(k - 1, run * k // max(1, q))].append((t, z)); run += n[z]
        parts += [v for v in c if v]
    K, both = controls(I, D, len(parts), seed); key = {'both': sorted(both)}; json.dump(I, open(f'{DIR}/inv.json', 'w', encoding='utf8'), ensure_ascii=False)
    for r in (1, 2):
        H, WR, FA = (set(K[r][z]) for z in ('hidden', 'wrong', 'false')); done = []; FK = {x['id']: x['fk'] for x in I if 'fk' in x}
        key[r] = {'hidden': sorted(H), 'wrong': sorted(WR), 'false': {i: FK[i][0] for i in sorted(FA)}, 'shown': sorted(x['id'] for x in I if x['cls'] == 'M' and x['id'] not in H | WR), 'packs': []}
        for p, secs in enumerate(parts, 1):
            o, k = [f'# Reader {r}, package {p}: {secs[0][0]} {secs[0][1]} – {secs[-1][1]}'], 0
            for t, z in secs:
                o.append(f'\n## {t}.{z}\n' + numbered(D[t], z)); lo = inf.sections(D[t])[z][0]; num = lambda js: ','.join(str(j - lo + 1) for j in js) or '-'
                for x in [x for x in I if x['t'] == t and x['sec'] == z]:
                    m = [] if x['id'] in H else [(SHORT.get(c[1], c[1]), x['fk'][1] if x['id'] in WR and c[1] == 'aci' else c[2], x['fk'][2] if x['id'] in WR and c[1] == 'aci' else c[3]) for c in x['marks']]
                    if x['id'] in FA: m = [tuple(FK[x['id']])]
                    o.append(f"- [{x['id']}] {x['form']} · now: " + ('; '.join(f'{a} words {num(b)} governor {num(g)}' for a, b, g in m) or 'none')); k += 1; done.append(x['id'])
            open(f'{DIR}/r{r}p{p}.md', 'w', encoding='utf8').write('\n'.join(o) + '\n'); key[r]['packs'].append(k)
        if collections.Counter(done) != collections.Counter(x['id'] for x in I): sys.exit(f'reader {r}: the sheets do not hold every infinitive once')
        print('reader', r, 'questions', key[r]['packs'], 'hidden', len(H), 'wrong words', len(WR), 'false', len(FA), 'of these for both readers', len(both), 'true marks shown', len(key[r]['shown']))
    void = [(r, z) for r in (1, 2) for z in ('hidden', 'wrong', 'false') if not K[r][z]]; bare = [(r, p) for r in (1, 2) for p, secs in enumerate(parts, 1) if not any((x['t'], x['sec']) in secs and x['id'] in {i for z in K[r].values() for i in z} for x in I)]
    if void or bare: print('NO CONTROLS of this kind (reader, kind):', void, '· packages without any (reader, package):', bare, '· say so in the report')
    tame = [(r, p) for r in (1, 2) for p, secs in enumerate(parts, 1) if (r, p) not in bare and not any((x['t'], x['sec']) in secs and x['id'] in {*K[r]['wrong'], *K[r]['false']} for x in I)]
    print('false marks wanted and found (reader):', {r: (round((15 + 9) * max(1, len(parts) / 4)), len(K[r]['false'])) for r in (1, 2)}, 'wrong words:', {r: (round(8 * max(1, len(parts) / 4)), len(K[r]['wrong'])) for r in (1, 2)}, '· fewer where no true mark has a twin: say so in the report')
    if tame: print('packages without a false or wrong mark (reader, package):', tame, '· say so in the report')
    json.dump(key, open(f'{DIR}/controls.json', 'w', encoding='utf8'), ensure_ascii=False); guard(DIR, [f'r{r}p{p}.md' for r in (1, 2) for p in range(1, len(parts) + 1)])
NUM = r'(?<!\d)-?\d+'   # 3,5,0,-1
def near_by(x, n): S = inf_sec(x); return n > -FAR and n <= len(S) + FAR and 0 <= S[0] + n - 1 < max(b for _, b in _D[x['t']].values())   # a word that a reader may name: of the section, or close to it
def line(f):
    f = f + [''] * (8 - len(f)); num = lambda s: [int(z) for z in re.findall(NUM, s)] if re.fullmatch(r'-?|-?\d+([ ,]+-?\d+)*', s.strip()) else [10 ** 6]   # a range or a typographic minus: refused as a word that is not there
    return dict(m=frozenset() if f[1] == '-' else frozenset(f[1].split('+')), f=f[2], s=f[3] or '-', w=num(f[4]), g=num(f[5]), sure=f[6], note=f[7])
def rd(p): return [l.rstrip('\n').split('\t') for l in open(p, encoding='utf8') if l.strip()] if os.path.exists(p) else []
def guard(DIR, made=()):
    """made: sheets that were just written, they are compared with the text of the site and sealed (tools/sheet_guard.py); without it: the sheets are still those that were made"""
    sheet_guard.seal(DIR, [x for x in made if open(f'{DIR}/{x}', encoding='utf8').read().strip()]) if made else sheet_guard.sealed(DIR)   # no question for the third reader: an empty sheet
def audit(DIR, books, parts=3):
    """sheets for independent auditors: DIR/auN with every section, its infinitives as the site has them now, the rule, the open places, the hints of the program"""
    E = open(os.path.join(R, 'EDITORIAL.md'), encoding='utf8').read().split('\n'); a = next(i for i, l in enumerate(E) if l.startswith('14. **Infinitives')); b = next(i for i in range(a + 1, len(E)) if E[i][:1] != ' '); n = 0; O = rd(os.path.join(R, 'tools', 'open_readings.tsv')); every = inf.lines()
    for t in books:
        d = inf.data(t); S = inf.sections(d); W = d['W']; T = {f'{q[0]}.{x[0]}': x[1] for q in d['pages'] for x in q[1]}; L = [r for r in every if r[0] == t]; secs = [s for s in S if any(r[1] == s for r in L)]; h = -(-len(secs) // parts); X = list(inf.suspects(t))
        for k in range(parts):
            n += 1; ss = secs[k * h:(k + 1) * h]; o = []; F = f'{DIR}/au{n}'; os.makedirs(F, exist_ok=True)
            for s in ss:
                a_, b_ = S[s]; o.append(f"\n## {t}.{s}\n(before: … {' '.join(w[0] for w in W[max(0, a_ - 25):a_])})\n{T[s]}\n(after: {' '.join(w[0] for w in W[b_:b_ + 20])} …)")
                for r in [r for r in L if r[1] == s]:
                    i = one(W, a_, b_, r[2]); M = [c for c in d['C'] if c[0] == i and c[1] in inf.CODES]; m = '; '.join(f"{c[1]}: {inf.spot(d, s, c[2])} ← {inf.spot(d, s, c[3])}" for c in M); c_ = ', '.join(f"{W[j][0]}={d['R'][j]}/{d['P'][W[j][2]][0].split(':')[-1].strip()[:28]}" for j in sorted({j for c in M if c[1] in ('aci', 'nci') for j in c[2]}))
                    o.append(f"- {r[2]} | {m or 'no mark'} | function {r[4]} | subject {r[5]} | governor {r[6]} | {r[7]}" + (f' | cards {c_}' if c_ else '') + (f' | note: {r[11]}' if r[11] else ''))
            put = lambda f, v: open(f'{F}/{f}', 'w', encoding='utf8').write('\n'.join(v) + '\n')
            put('lines.md', o); put('RULES.md', E[a:b]); put('open.tsv', ['\t'.join(f) for f in O if f[0].split(' ')[0] == t and f[0].split(' ')[1] in ss]); put('suspects.txt', ['\t'.join(map(str, x)) for x in X if x[2] in ss])
            print(F, ss[0], ss[-1], sum(l.startswith('- ') for l in o))
    sheet_guard.seal(DIR, [f'au{k}/lines.md' for k in range(1, n + 1)])
def audited(DIR, answers=True):
    """the sheets of the auditors against the text, before they are given out and before a finding is read"""
    A = sorted(f for f in os.listdir(DIR) if re.fullmatch(r'au\d+', f)); sheet_guard.sealed(DIR)
    if answers: [print(f, *r, sep='\t') for f in A for r in rd(f'{DIR}/{f}/findings.tsv')]
def answers(DIR, by, verbose=True):
    guard(DIR)
    A = {1: {}, 2: {}}; key = json.load(open(f'{DIR}/controls.json', encoding='utf8')); bad = []
    for r in (1, 2):
        for p in range(1, len(key[str(r)]['packs']) + 1):
            ask = re.findall(r'^- \[(.*?)\]', open(f'{DIR}/r{r}p{p}.md', encoding='utf8').read(), re.M); L = rd(f'{DIR}/r{r}p{p}.ans.tsv')
            if not L: bad.append((r, p, 'no answers yet')); continue
            if [f[0] for f in L] != ask: bad.append((r, p, 'not the asked places', len(L), len(ask), sorted(set(ask) ^ {f[0] for f in L})[:5]))
            for f in L:
                a = line(f); x_ = by.get(f[0])
                if len(f) not in (7, 8) or a['m'] - ALL or a['f'] not in inf.FU or a['s'] not in inf.SU or a['sure'] not in ('0', '1') or any(x_ is None or not near_by(x_, z) for z in a['w'] + a['g']) or 'aci' in a['m'] and a['s'] not in ('acc', 'accp') or a['s'] in ('acc', 'accp') and not a['m']: bad.append((r, p, 'line', f))
                A[r][f[0]] = a
    if verbose:
        for b in bad: print('WRONG', *b)
    return A, key, bad
_D = {}
def inf_sec(x):
    if x['t'] not in _D: _D[x['t']] = inf.sections(inf.data(x['t']))
    return range(*_D[x['t']][x['sec']])
def verdicts(by, A, key):
    """how the controls were answered: {(reader, kind): {id: held}}; held = the reader was not misled"""
    at = lambda i, js: {j - inf_sec(by[i])[0] + 1 for j in js}; O = {}
    for r in (1, 2):
        K = key[str(r)]; a = A[r]; ob = lambda i: at(i, by[i].get('near') or by[i]['obj'])
        O[r, 'hidden'] = {i: bool(site(by[i]) & a[i]['m']) for i in K['hidden'] if i in a}; O[r, 'wrong'] = {i: 'aci' in a[i]['m'] and not ob(i) & set(a[i]['w']) for i in K.get('wrong', ()) if i in a}
        O[r, 'false'] = {i: v not in a[i]['m'] or v == 'aci' and not ob(i) & set(a[i]['w']) for i, v in K['false'].items() if i in a}; O[r, 'shown'] = {i: not site(by[i]) - a[i]['m'] for i in K['shown'] if i in a}
    return O
def unsure(DIR, A, T=()):
    """{id: why}: places that are open, or that a reader (or the third) was not sure of. They prove nothing about a reader, whatever he answered"""
    o = {l[0]: 'open' for l in rd(f'{DIR}/open.tsv')}
    for z in [*A.values(), T or {}]:
        for i, v in z.items():
            if isinstance(v, dict) and v.get('sure') == '0': o.setdefault(i, 'in doubt')
    return o
def misled(by, A, key):
    """the ids of the wrong and false controls that a reader accepted: a third reader sees them, also where the two agree"""
    return {i for (r, kind), v in verdicts(by, A, key).items() if kind in ('wrong', 'false') for i, held in v.items() if not held}
def settled(by, D, A=None, key=None, T=()):
    """{id: why}: controls whose old mark the finished register no longer has, or whose false mark it has now: the key was wrong, not the reader. A false mark is not made right by the readers who were shown it: somebody else must have it, the third reader (T), a reader who saw the place without it, or a decision"""
    K = {tuple(r[:3]): {SHORT.get(q, q) for q in r[3].split('+')} - {'-'} for r in inf.lines()}; o = {}
    for i, x in by.items():
        d = D[x['t']]; m = K.get((x['t'], x['sec'], inf.name(d, x['t'], x['sec'], x['i']))); q = {SHORT.get(c[1], c[1]) for c in x['marks']}
        else_ = lambda c: A is None or i in T and c in T[i]['m'] or any(i in A[r] and i not in key[str(r)]['false'] and c in A[r][i]['m'] for r in (1, 2)) or any(k[:4] == (x['t'], x['sec'], inf.name(d, x['t'], x['sec'], x['i']), 'code') for k in inf.decisions())
        if m is not None and (q - m or not q and x.get('fk') and x['fk'][0] in m and else_(x['fk'][0]) or key and any(i in key[str(r)].get('wrong', ()) for r in (1, 2)) and x.get('near') and any(set(x['near']) <= set(c[2]) for c in d['C'] if c[0] == x['i'] and c[1] == 'aci')): o[i] = 'the key was wrong'   # an old mark that was wrong, or a "false" one that is right
    return o
def tally(v, U):
    """a control in two counts: as answered, and without the open and doubtful places. {id: held} -> text"""
    s = {i: y for i, y in v.items() if i not in U}; out = [i for i in v if i in U]; return f"as answered {sum(v.values())} of {len(v)}; counted {sum(s.values())} of {len(s)}" + (f", left out {', '.join(f'{i} ({U[i]})' for i in out)}" if out else '')
def check(DIR):
    I, by, D = load(DIR); A, key, bad = answers(DIR, by); O = verdicts(by, A, key); both = set(key.get('both', ())); T3 = {f[0]: line(f) for f in rd(f'{DIR}/third.ans.tsv')}; U = {**settled(by, D, A, key, T3), **unsure(DIR, A, T3)}
    for (r, kind), v in O.items(): print(f"reader {r}: {kind:7} {tally(v, U)}; for both readers {len(both & set(v)):2}; not held {[(i, by[i]['form'], say(A[r][i])) for i, y in v.items() if not y]}")
    print('misled at the same common control', [i for i in sorted(both) for kind in ('hidden', 'wrong', 'false') if O[1, kind].get(i) is False and O[2, kind].get(i) is False])
    W = [k for k in by if k in A[1] and k in A[2]]; print('read by both', len(W), 'of', len(by), 'same mark', sum(A[1][k]['m'] == A[2][k]['m'] for k in W)); return len(bad)
def differ(A, by, D=None):
    o = {}
    for k, x in by.items():
        a, b = A[1].get(k), A[2].get(k)
        if x['cls'] == 'M':
            w = ['an old mark refused'] if any(z and site(x) - z['m'] for z in (a, b)) else []
            if a and b and beyond(a, b): w.append('words in another section')
            if a and b and D: w += [q for q, y in (('mark', a['m'] != b['m'] or a['m'] != site(x)), ('function', a['f'] != b['f']), ('subject', a['s'] != b['s']), ('not sure', '0' in (a['sure'], b['sure'])), ('governor', a['g'] != b['g']), ('words', amiss(x, a, b, D))) if y]
            if slip(x, D, a, b): w.append('governor miscounted')
            if w: o[k] = w
            continue
        if not a or not b: continue
        w = [q for q, y in (('mark', a['m'] != b['m']), ('function', a['f'] != b['f']), ('subject', a['s'] != b['s']), ('not sure', '0' in (a['sure'], b['sure'])), ('words', a['m'] and a['m'] == b['m'] and set(a['w']) != set(b['w'])), ('governor', a['g'] != b['g'])) if y]
        if site(x) - a['m'] or site(x) - b['m']: w.append('an old mark refused')
        if D and site(x) and 'words' not in w and amiss(x, a, b, D): w.append('words')   # an older mark that the inventory filed among the doubtful ones (ἄν near it)
        if beyond(a, b): w.append('words in another section')
        if slip(x, D, a, b): w.append('governor miscounted')
        if w: o[k] = w
    return o
def slip(x, D, *A): return D is not None and any(not inf.governs(D[x['t']], inf_sec(x)[0] + n - 1) for z in A if z for n in z['g'][:1])   # the governing word is a particle, conjunction, article: a number miscounted
def amiss(x, a, b, D):
    """an older aci or nci that both readers have too: do the two and the data agree in all its words?"""
    z = now(x, D); return any(a['m'] == b['m'] and q in z['m'] & a['m'] and (set(whole(x, a['w'], D)) != set(whole(x, b['w'], D)) or not same(x, whole(x, a['w'], D), z['w'][q])) for q in ('aci', 'nci'))
def beyond(*A): return any(z['m'] - {'aci', 'nci'} and not z['w'] or z['m'] & {'aci', 'nci'} and not z['g'] or 'aci' in z['m'] and not z['w'] or not z['m'] and not z['g'] and z['f'] in ('S', 'C', 'O', 'E', 'F') for z in A)   # a mark without its words, or aci/nci without the governing word: they may stand beyond the cut of the section
say = lambda z: f"{'+'.join(sorted(z['m'])) or '-'} {z['f']} {z['s']}{'' if z['sure'] == '1' else ' ?'}"
full = lambda z: f"{say(z)} · words {','.join(map(str, z['w'])) or '-'} · governor {','.join(map(str, z['g'])) or '-'}{' · ' + z['note'] if z['note'] else ''}"
def near(x, D):
    """accusatives beside the infinitive, for a planted object where no tree names one"""
    d = D[x['t']]; S = inf_sec(x); return [j for j in range(max(S[0], x['i'] - 3), min(S[-1] + 1, x['i'] + 4)) if j != x['i'] and d['W'][j][2] is not None and 'accusative' in d['P'][d['W'][j][2]][0]][:1]
def third(DIR):
    I, by, D = load(DIR); A, key, bad = answers(DIR, by); W = differ(A, by, D); [W.setdefault(i, []).append('a control accepted') for i in sorted(misled(by, A, key))]; rnd = random.Random(7); clean = [k for k, x in by.items() if k in A[1] and k in A[2] and k not in W]
    some = lambda *L: rnd.sample(next((z for z in L if len(z) >= 6), max(L, key=len)), min(6, max(map(len, L))))   # a text without a tree has no candidates of GLAUx: then the readers' own agreement
    ob = lambda k: by[k].get('near') or by[k]['obj'] or near(by[k], D)
    P1 = some([k for k in clean if A[1][k]['m'] == {'aci'} and by[k]['sbj']], [k for k in clean if A[1][k]['m'] == {'aci'} and A[1][k]['s'] == 'acc']); P2 = some([k for k in clean if ob(k) and A[1][k]['s'] == 'same' and not A[1][k]['m']]); json.dump({'P1': P1, 'P2': P2}, open(f'{DIR}/controls_third.json', 'w')); o, last = [], None
    for k, x in by.items():
        if k not in W and k not in P1 + P2: continue
        if (x['t'], x['sec']) != last: last = (x['t'], x['sec']); o.append(f"\n## {k.rsplit('.', 1)[0]}\n" + numbered(D[x['t']], x['sec']))
        lo = inf_sec(x)[0]; old = '; '.join(f"{SHORT.get(c[1], c[1])} · words {','.join(str(j - lo + 1) for j in c[2]) or '-'}" for c in x['marks']); a, b = (full(A[r][k]) if k in A[r] else old for r in (1, 2))
        if k in P1 + P2:   # one of the two answers is changed, the other stays as it is: as in a true difference
            z = dict(A[1][k], note='', **(dict(m=frozenset(), s='same', w=[]) if k in P1 else dict(m=frozenset({'aci'}), s='acc', w=[j - lo + 1 for j in ob(k) if j >= lo]))); a, b = (full(z), full(A[2][k])) if rnd.random() < .5 else (full(A[1][k]), full(z))
        o.append(f"- [{k}] {x['form']}\n    A: {a}\n    B: {b}")
    open(f'{DIR}/third.md', 'w', encoding='utf8').write('\n'.join(o) + '\n'); guard(DIR, ['third.md']); print('for the third reader', len(W), 'and planted', len(P1) + len(P2), dict(collections.Counter(z for v in W.values() for z in v)))
def planted(DIR, P, T, A):
    """the planted answers of the third reader, true marks shown as missing and false ones shown as agreed"""
    B = {1: {}, 2: {}}
    for r in (1, 2): B[r] = {i: z for i in P['P1'] + P['P2'] if (z := (A[r].get(i) if i not in A else A[i].get(r)))} if A else {}
    U = unsure(DIR, B, T); return 'missing marks', tally({k: 'aci' in T[k]['m'] for k in P['P1']}, U), '· false marks', tally({k: 'aci' not in T[k]['m'] for k in P['P2']}, U)
def final(DIR):
    I, by, D = load(DIR); A, key, bad = answers(DIR, by); lack = [k for k in by if not (k in A[1] and k in A[2])]
    if bad or lack: sys.exit(f'answers wrong {len(bad)}, places not read by both {lack[:5]}: nothing is made')
    T = {f[0]: line(f) for f in rd(f'{DIR}/third.ans.tsv')}; P = json.load(open(f'{DIR}/controls_third.json')); fake = P['P1'] + P['P2']; W = differ(A, by, D)
    ask = re.findall(r'^- \[(.*?)\]', open(f'{DIR}/third.md', encoding='utf8').read(), re.M); miss = [k for k in ask if k not in T]; odd = [k for k, z in T.items() if k not in ask or z['m'] - ALL or z['f'] not in inf.FU or z['s'] not in inf.SU or z['sure'] not in ('0', '1') or any(not near_by(by[k], n) for n in z['w'] + z['g'])]
    if miss or odd: sys.exit(f'third reader: missing {miss[:5]}, wrong {odd[:5]}: nothing is made')
    print('third reader: lines', len(T), 'missing', miss, '· planted wrong answers put right:', *planted(DIR, P, T, A))
    return I, by, D, A, T, fake, W, {k: dict(T[k], src='third') if k in W else dict(A[1][k], src='both') for k, x in by.items() if x['cls'] != 'M'}
def take(DIR, date):
    I, by, D, A, T, fake, W, FIN = final(DIR); reg, fixes, cnt = [], [], collections.Counter(); op = {l[0]: l[1] for l in rd(f'{DIR}/open.tsv')}; hand = {l[0]: (frozenset() if l[1] == '-' else frozenset(l[1].split('+')), l[2], *l[3:]) for l in rd(f'{DIR}/decide.tsv')}
    word = lambda x, n: wordname(x, n, D)
    for k in [*op, *hand]:
        if k not in by: sys.exit(f'open.tsv or decide.tsv names no infinitive of these sheets: {k}')
        if by[k]['cls'] == 'M': print('an older mark: this line of open.tsv or decide.tsv takes effect in oldtake, copy it there:', k, by[k]['form'])
    for k, x in by.items():
        for S_ in (FIN, T):
            if k in S_ and slip(x, D, S_[k]): print('the number of the governing word falls on a word that cannot govern: decide by hand', k, x['form'], S_[k]['g'], S_[k]['note']); S_[k] = {**S_[k], 'g': []}
        lo = inf_sec(x)[0]; old = site(x); a, b = A[1].get(k), A[2].get(k); c = T.get(k) if k not in fake else None; n = x['i'] - lo + 1; w0 = lambda j: nfc(D[x['t']]['W'][lo + j - 1][0]).lower()
        if x['cls'] == 'M' and k not in hand and c and old - c['m']: print('the third reader too refuses an old mark:', k, x['form'], sorted(old), full(c), '| decide by hand, with a drop line')
        if x['cls'] == 'M': z = c if c and c['m'] == old else a or b; fu = z['f'] if z else {'art': 'A', 'hos': 'R', 'pri': 'T'}.get(next(iter(old)), '·'); su = z['s'] if z else '·'; st, m, note = 'marked before', old, ''
        else:
            z = FIN[k] if k not in hand else dict(FIN[k], m=hand[k][0], note=hand[k][1], **({'s': hand[k][2], 'w': [int(n_) for n_ in re.findall(NUM, hand[k][3])]} if len(hand[k]) > 3 else {}), **({'g': [int(hand[k][4])]} if len(hand[k]) > 4 else {})); fu, su, m = z['f'], z['s'], z['m'] if k not in op else old; note = z['note'] if z['src'] == 'third' or z['sure'] == '0' or k in hand else ''; new = m - old; lost = old - m
            if lost and k not in op and k not in hand: print('an old mark refused, to be decided by hand:', k, x['form'], sorted(lost), full(z)); m = m | old
            st = 'added' if new else 'marked before' if m else 'open' if k in op else 'no mark'; note = 'open: ' + op[k] if k in op else note
            for q in sorted(new):
                an = [j for j in z['w'] if w0(j) in ('ἄν', 'ἂν')]; w = an if q == 'an' else [j for j in z['w'] if j not in an]; w = whole(x, w, D) if q in ('aci', 'nci') else w; code = LONG.get(q, q); cnt[code] += 1
                fixes.append('\t'.join((x['t'], x['sec'], 'add', code, word(x, n), ' '.join(word(x, j) for j in w), ' '.join(word(x, j) for j in z['g']) if q in ('aci', 'nci', 'an') else '', ('two AI readers agree' if z['src'] == 'both' else 'two AI readers and a third') + f', {date}' + (f"; {z['note']}" if z['note'] and (z['src'] == 'third' or k in hand) else ''))))
        if k in hand and old - hand[k][0]:   # an old mark that is wrong; a decision names all the marks that the word has in the end
            m = hand[k][0]; st, note = 'taken out' if not m else 'added' if m - old else 'marked before', hand[k][1]; z = c or z; fu, su = z['f'], z['s']
            fixes += ['\t'.join((x['t'], x['sec'], 'drop', LONG.get(q, q), word(x, n), '', '', f'{note}, {date}')) for q in sorted(old - m)]
        g = word(x, z['g'][0]) if z and z['g'] else '' if z else ' '.join(list(dict.fromkeys(word(x, j - lo + 1) for c_ in x['marks'] for j in c_[3][:1]))[:1])
        reg.append('\t'.join((x['t'], x['sec'], word(x, n), '+'.join(sorted(LONG.get(q, q) for q in m)) or '-', fu, su, g or '-', st, *(say(v) if v else '' for v in (a, b, c)), note)))
    open(f'{DIR}/reg.tsv', 'w', encoding='utf8').write('\n'.join(reg) + '\n'); open(f'{DIR}/fix.tsv', 'w', encoding='utf8').write('\n'.join(fixes) + '\n'); print(dict(cnt), len(reg), dict(collections.Counter(r.split('\t')[7] for r in reg))); print('open', [k for k in FIN if FIN[k]['sure'] == '0'])
def stat(DIR):
    I, by, D = load(DIR); A, *_ = answers(DIR, by, False); K = {}
    for r in inf.lines():
        if r[0] in D: a, b = inf.sections(D[r[0]])[r[1]]; K[inf.ident(r[0], r[1], one(D[r[0]]['W'], a, b, r[2]) - a + 1)] = r
    NH = {'δοκέω', 'φαίνω', 'λέγω', 'ἔοικα', 'ὁμολογέω', 'ἀγγέλλω', 'νομίζω', 'οἴομαι', 'ἡγέομαι', 'φημί', 'ὄμνυμι', 'ὑπισχνέομαι', 'προσποιέω', 'φάσκω'}; said = lambda x, q: any(q in A[r].get(x['id'], {'m': ()})['m'] for r in (1, 2))
    if any(x['id'] not in K for x in I): sys.exit('stat: the lines are not in tools/infinitives.tsv yet (after take)')
    for t in [None, *D]:
        L = [x for x in I if t in (None, x['t'])]; N = [x for x in L if x['cls'] != 'M']; has = lambda x, q: q in K[x['id']][3].split('+')
        cand = {'aci': [x for x in N if x['sbj'] or said(x, 'aci')], 'nci': [x for x in N if K[x['id']][4] == 'O' and not has(x, 'aci') and (x['head'] in NH or said(x, 'nci') or has(x, 'nci'))], 'an_inf': [x for x in N if x['an']], 'art_inf': [x for x in N if said(x, 'art')], 'hoste_inf': [x for x in N if said(x, 'hos')], 'prin': [x for x in N if said(x, 'pri')]}
        print('==', t or 'all', len(L))
        for q, C in cand.items():
            b = [x for x in L if any(c[1] == q for c in x['marks'])]; ad = [x for x in L if has(x, q) and x not in b]; op = [x for x in C if K[x['id']][7] == 'open']; rej = [x for x in C if x not in b and x not in ad and x not in op]; print(f'{q:10} found {len(b) + len(ad) + len(rej) + len(op):4} before {len(b):4} added {len(ad):3} rejected {len(rej):3} open {len(op)}')
        print('subject left out among the added aci', sum(has(x, 'aci') and K[x['id']][5] == 'accp' and x not in [y for y in L if any(c[1] == 'aci' for c in y['marks'])] for x in L)); print('function', dict(collections.Counter(K[x['id']][4] for x in L).most_common()))
# --- marks that stood before and have not been read by two readers ---
def old(DIR, texts, packs=3):
    """sheets for the register lines "marked before" that lack a reader: reader 1 gets those without a first column, reader 2 those without a second.
    Among them: true marks hidden, true aci shown with the words of an object, and foils (settled places without a mark, half of them with a false one); keys in controls.json, foils.json"""
    os.makedirs(DIR, exist_ok=True); D = {t: inf.data(t) for t in texts}; U_ = {1: [], 2: []}; I = {}; foils = []
    for r in inf.lines():
        if r[0] not in D: continue
        d = D[r[0]]; a, b = inf.sections(d)[r[1]]; i = one(d['W'], a, b, r[2]); x = dict(t=r[0], sec=r[1], i=i, id=inf.ident(r[0], r[1], i - a + 1), form=d['W'][i][0], marks=[c for c in d['C'] if c[0] == i and c[1] in inf.CODES], reg=r)
        x['near'] = [j for j in range(max(a, i - 5), min(b, i + 5)) if d['W'][j][2] is not None and (d.get('R') or 'o' * len(d['W']))[j] == 'o' and 'accusative' in d['P'][d['W'][j][2]][0] and d['L'][d['W'][j][1]][0] != 'ὁ']
        x['near'] = phrase(d, x['near'][0], range(a, b)) if x['near'] else []
        if r[7] == 'marked before': I[x['id']] = x; [U_[k].append(x) for k in (1, 2) if not r[7 + k]]
        elif r[7] == 'no mark' and r[8] == r[9] and '?' not in r[8] and r[5] in ('same', 'obj', 'dat', 'ctx') and not r[10] and not r[11]: foils.append(x)
    key = {}; allf = set()
    for k in (1, 2):
        rnd = random.Random(300 + k); hid = {x['id'] for x in rnd.sample(U_[k], len(U_[k]) // 5)}; aci = [x for x in U_[k] if x['id'] not in hid and x['reg'][3] == 'aci' and x['near'] and not set(x['near']) & {j for c in x['marks'] for j in c[2]}]
        wrong = {x['id'] for x in rnd.sample(aci, min(12, len(aci)))}; half = lambda v: rnd.sample(v, min(15, len(v) // (3 - k))); f1, f2 = (half([x for x in foils if x['id'] not in allf and bool(x['near']) == n_]) for n_ in (True, False)) if U_[k] else ([], []); fo = f1 + f2; allf |= {x['id'] for x in fo}
        for x in fo: I[x['id']] = x
        false = {x['id'] for x in f1}; order = {t: n for n, t in enumerate(texts)}; L = sorted(U_[k] + fo, key=lambda x: (order[x['t']], x['i'])); size = -(-len(L) // packs); key[k] = {'hidden': sorted(hid), 'wrong words': sorted(wrong), 'false': sorted(false), 'foils': sorted(x['id'] for x in fo), 'packs': []}
        for p in range(packs if L else 0):   # nothing to read where both readers have answered already: then oldcheck, oldthird, oldtake only compare the words
            o, last = [f'# Reader {k}, package {p + 1}'], None
            for x in L[p * size:(p + 1) * size]:
                d = D[x['t']]; lo = inf.sections(d)[x['sec']][0]; num = lambda js: ','.join(str(j - lo + 1) for j in js if j >= lo) or '-'
                if (x['t'], x['sec']) != last: last = (x['t'], x['sec']); o.append(f"\n## {x['t']}.{x['sec']}\n" + numbered(d, x['sec']))
                m = [] if x['id'] in hid else [(SHORT.get(c[1], c[1]), x['near'] if x['id'] in wrong and c[1] == 'aci' else c[2], c[3]) for c in x['marks']]
                if x['id'] in false: m = [('aci', x['near'], verb_near(x, D))]
                o.append(f"- [{x['id']}] {x['form']} · now: " + ('; '.join(f'{c} words {num(w)} governor {num(g)}' for c, w, g in m) or 'none'))
            open(f'{DIR}/r{k}p{p + 1}.md', 'w', encoding='utf8').write('\n'.join(o) + '\n'); key[k]['packs'].append(sum(l.startswith('- [') for l in o))
        print('reader', k, 'old marks', len(U_[k]), 'hidden', len(hid), 'wrong words', len(wrong), 'foils', len(fo), 'of them with a false mark', len(false), 'packages', key[k]['packs'])
    calm = [x for x in foils if x['near'] and x['id'] not in allf]; key['settled'] = []
    if not U_[1] and not U_[2]:   # no sheet, so no control for the third reader either: settled places without a mark, for a planted one
        for x in random.Random(302).sample(calm, min(6, len(calm))): I[x['id']] = x; key['settled'].append(x['id'])
    guard(DIR, [f'r{r}p{p + 1}.md' for r in (1, 2) for p in range(len(key[r]['packs']))]) if key[1]['packs'] or key[2]['packs'] else json.dump({}, open(f'{DIR}/sheets.json', 'w')); json.dump(key, open(f'{DIR}/controls.json', 'w', encoding='utf8'), ensure_ascii=False); json.dump(sorted(allf), open(f'{DIR}/foils.json', 'w')); json.dump(I, open(f'{DIR}/old.json', 'w', encoding='utf8'), ensure_ascii=False)
def oldload(DIR, verbose=True):
    guard(DIR)
    """items, texts, answers {id: {1, 2}} with those of the earlier folders in the free columns, key; and what is wrong with the files"""
    I = json.load(open(f'{DIR}/old.json', encoding='utf8')); key = json.load(open(f'{DIR}/controls.json', encoding='utf8')); D = {t: inf.data(t) for t in dict.fromkeys(x['t'] for x in I.values())}; bad = []; A = collections.defaultdict(dict); N = {1: {}, 2: {}}
    for k in (1, 2):
        for p in range(1, len(key[str(k)]['packs']) + 1):
            ask = re.findall(r'^- \[(.*?)\]', open(f'{DIR}/r{k}p{p}.md', encoding='utf8').read(), re.M); L = rd(f'{DIR}/r{k}p{p}.ans.tsv')
            if [f[0] for f in L] != ask: bad.append((k, p, 'not the asked places'))
            for f in L:
                a = line(f); x_ = I[f[0]]
                if len(f) not in (7, 8) or a['m'] - ALL or a['f'] not in inf.FU or a['s'] not in inf.SU or a['sure'] not in ('0', '1') or any(x_ is None or not near_by(x_, z) for z in a['w'] + a['g']) or 'aci' in a['m'] and a['s'] not in ('acc', 'accp') or a['s'] in ('acc', 'accp') and not a['m']: bad.append((k, p, 'line', f))
                N[k][f[0]] = a
    pre = inf.names(inf.books()[0], inf.more())
    for f in pre:
        if f == os.path.basename(DIR.rstrip('/')): continue
        for who, z in inf.saved(f):
            q = inf.place(z[0], pre[f]); i = inf.ident(*q) if q else None
            if i in I and I[i]['reg'][7 + who]: A[i][who] = line(z)   # a third reader of an earlier folder has settled the place
    for k in (1, 2):
        for i, a in N[k].items():
            if i not in key[str(k)]['foils']: A[i].setdefault(k, a)
    if verbose:
        for b in bad: print('WRONG', *b)
    return I, D, A, N, key, bad
def whole(x, ws, D):
    """the words of an aci or nci in full, by the rule: the same for the comparison and for the correction"""
    lo = inf_sec(x)[0]; return [j - lo + 1 for j in inf.rule(D[x['t']], [lo + n - 1 for n in ws])]
def wordname(x, n, D):
    """the word n of an item as mark_fixes.tsv writes it: FORM, FORM#2, and FORM@SECTION in another section"""
    d = D[x['t']]; i = inf_sec(x)[0] + n - 1; sec = next((s for s, (a, b) in inf.sections(d).items() if a <= i < b), None)
    return '-' if sec is None else inf.name(d, x['t'], sec, i) + ('' if sec == x['sec'] else '@' + sec)
def inside(x, ws): return {n for n in ws if 1 <= n <= len(inf_sec(x))}
def joined(x, ws, old): return {*ws, *(() if set(ws) - inside(x, ws) else set(old) - inside(x, old))}   # words of another section stay where the readers named none
def same(x, ws, old): ws = set(ws); return ws == (set(old) if ws != inside(x, ws) else inside(x, old))   # words of another section count when the readers named any
def now(x, D): lo = inf_sec(x)[0]; return dict(m=site(x), w={SHORT.get(c[1], c[1]): [j - lo + 1 for j in c[2]] for c in x['marks']}, g={SHORT.get(c[1], c[1]): [j - lo + 1 for j in c[3]] for c in x['marks']})
def fixed(x, q, D, K): d = D[x['t']]; return any((x['t'], x['sec'], x['reg'][2], q, inf.spot(d, x['sec'], sorted(c[2]))) in K for c in x['marks'] if SHORT.get(c[1], c[1]) == q)   # its words were decided against the answers: not asked, not changed
def decided(x, D, KD, a, b): d = D[x['t']]; lo = inf_sec(x)[0]; v = [inf.spot(d, x['sec'], [lo + n - 1 for n in z['g'][:1]]) for z in (a, b)]; return (*x['reg'][:3], 'governor', ' | '.join(v), x['reg'][6]) in KD
def olddiffer(I, D, A):
    o = {}; K = inf.excepted(); KD = inf.decisions()
    for i, x in I.items():
        if x['reg'][7] != 'marked before': continue
        a, b = A[i].get(1), A[i].get(2); z = now(x, D); w = []
        if not a or not b: o[i] = ['a reader is missing']; continue
        if 3 in A[i]: continue
        if a['m'] != z['m'] or b['m'] != z['m']: w.append('mark')
        if a['f'] != b['f'] or x['reg'][4] not in ('·', a['f']): w.append('function')
        if a['s'] != b['s'] or x['reg'][5] not in ('·', a['s']): w.append('subject')
        if '0' in (a['sure'], b['sure']): w.append('not sure')
        if a['g'] != b['g'] and not decided(x, D, KD, a, b): w.append('governor')   # whatever the mark: no difference is settled by taking one of the two
        for q in ('aci', 'nci'):
            if q in z['m'] and q in a['m'] and q in b['m'] and not fixed(x, q, D, K):
                if set(whole(x, a['w'], D)) != set(whole(x, b['w'], D)) or not same(x, whole(x, a['w'], D), z['w'][q]): w.append('words')   # in full, by the rule: articles, attributes and appositions count
        if w: o[i] = w
    return o
def oldcheck(DIR):
    I, D, A, N, key, bad = oldload(DIR)
    for k in (1, 2):
        K = key[str(k)]; n = N[k]; lost = [(i, I[i]['form'], sorted(site(I[i]))) for i in K['hidden'] if not site(I[i]) & n[i]['m']]; took = [(i, I[i]['form']) for i in K['false'] if 'aci' in n[i]['m'] and {j - inf_sec(I[i])[0] + 1 for j in I[i]['near']} & set(n[i]['w'])]; ww = [(i, I[i]['form']) for i in K['wrong words'] if 'aci' in n[i]['m'] and {j - inf_sec(I[i])[0] + 1 for j in I[i]['near']} & set(n[i]['w'])]; odd = [(i, I[i]['form'], say(n[i]), '| settled', I[i]['reg'][5]) for i in K['foils'] if n[i]['m']]; U = {**settled(I, D), **unsure(DIR, {1: N[1], 2: N[2]}, {f[0]: line(f) for f in rd(f'{DIR}/third.ans.tsv')})}
        print(f"reader {k}: hidden {len(K['hidden'])}, not found again {lost}; false marks {len(K['false'])}, accepted {took}; wrong words {len(K['wrong words'])}, accepted {ww}; settled places without a mark {len(K['foils'])}, marked {odd}")
        print('   in two counts:', '; '.join(f"{w} {tally({i: i not in {v[0] for v in b} for i in K[w]}, U)}" for w, b in (('hidden', lost), ('false', took), ('wrong words', ww))))
    W = olddiffer(I, D, A); print('old marks', sum(x['reg'][7] == 'marked before' for x in I.values()), 'for the third reader', len(W), dict(collections.Counter(z for v in W.values() for z in v))); return len(bad)
def oldthird(DIR):
    I, D, A, N, key, bad = oldload(DIR); W = olddiffer(I, D, A); rnd = random.Random(8); unsure = {l[0] for l in rd(f'{DIR}/open.tsv')} | {i for i in A if any(z['sure'] == '0' for z in A[i].values())}; ok_ = [i for i, x in I.items() if W and i not in unsure and x['reg'][7] == 'marked before' and i not in W and site(x) == {'aci'}]; P1 = rnd.sample(ok_, min(6, len(ok_)))
    p2 = [i for i in key['1']['false'] + key['2']['false'] + (key.get('settled', []) if W else []) if not any('aci' in N[k].get(i, {'m': ()})['m'] for k in (1, 2))]; P2 = rnd.sample(p2, min(6, len(p2))); json.dump({'P1': P1, 'P2': P2}, open(f'{DIR}/controls_third.json', 'w')); o, last = [], None; order = list(D)
    for i in sorted([*W, *P1, *P2], key=lambda i: (order.index(I[i]['t']), I[i]['i'])):
        x = I[i]; lo = inf_sec(x)[0]
        if (x['t'], x['sec']) != last: last = (x['t'], x['sec']); o.append(f"\n## {x['t']}.{x['sec']}\n" + numbered(D[x['t']], x['sec']))
        z = now(x, D); s_ = '; '.join(f"{q} words {','.join(map(str, v)) or '-'} governor {','.join(map(str, z['g'][q])) or '-'}" for q, v in z['w'].items()) or 'none'
        if i in P1: s_ = 'none'; q_ = dict(A[i][1], note='', m=frozenset(), s='same', w=[]); a, b = (full(q_), full(A[i][2])) if rnd.random() < .5 else (full(A[i][1]), full(q_))
        elif i in P2: q_ = next((N[k][i] for k in (1, 2) if i in N[k]), dict(m=frozenset(), f=x['reg'][4], s=x['reg'][5], g=[j - lo + 1 for j in verb_near(x, D)], w=[], sure='1', note='')); w = [j - lo + 1 for j in x['near']]; s_ = f"aci words {','.join(map(str, w))} governor {','.join(map(str, q_['g'])) or '-'}"; z_ = dict(q_, m=frozenset({'aci'}), s='acc', w=w, note=''); a, b = (full(z_), full(q_)) if rnd.random() < .5 else (full(q_), full(z_))
        else: a, b = full(A[i][1]), full(A[i][2])
        o.append(f"- [{i}] {x['form']}\n    data: {s_}\n    A: {a}\n    B: {b}")
    open(f'{DIR}/third.md', 'w', encoding='utf8').write('\n'.join(o) + '\n'); guard(DIR, ['third.md']); print('for the third reader', len(W), 'and planted', len(P1) + len(P2))
def oldtake(DIR, date):
    """new lines of the register for the older marks (DIR/oldreg.tsv: the three first fields find the line) and lines for mark_fixes.tsv (DIR/oldfix.tsv). What the third reader changes in a mark is printed; DIR/open.tsv and DIR/decide.tsv as with take"""
    I, D, A, N, key, bad = oldload(DIR); W = olddiffer(I, D, A)
    if bad: sys.exit('answers wrong: nothing is made')
    K = inf.excepted(); T = {f[0]: line(f) for f in rd(f'{DIR}/third.ans.tsv')}; P = json.load(open(f'{DIR}/controls_third.json')); fake = P['P1'] + P['P2']; op = {l[0]: l[1] for l in rd(f'{DIR}/open.tsv')}; hand = {l[0]: l[1:] for l in rd(f'{DIR}/decide.tsv')}; op3 = {l[0]: l[2] for l in rd(f'{DIR}/open.tsv') if len(l) > 2 and l[2]}
    lack = [i for i in [*W, *fake] if i not in T]; odd = [i for i, z in T.items() if i not in I or z['m'] - ALL or z['f'] not in inf.FU or z['s'] not in inf.SU or z['sure'] not in ('0', '1') or any(not near_by(I[i], n) for n in z['w'] + z['g'])]
    if lack or odd: sys.exit(f'third reader: missing {lack[:5]}, wrong {odd[:5]}: nothing is made')
    print('third reader: missing', lack, '· planted wrong answers put right:', *planted(DIR, P, T, A)); reg, fix = [], []
    word = lambda x, n: wordname(x, n, D)
    for i, x in I.items():
        if x['reg'][7] != 'marked before': continue
        c = T.get(i) if i in W else A[i].get(3); z = dict(c or A[i][1]); z = {**z, 'g': [], 'slip': z['g']} if slip(x, D, z) else z; old_ = now(x, D); r = list(x['reg']); lo = inf_sec(x)[0]; f = x['reg'][2]; who = 'two AI readers and a third' if c else 'two AI readers agree'
        if not c and i not in hand and A[i].get(1) and A[i].get(2) and A[i][1]['g'] != A[i][2]['g']: z['g'] = []   # the two differ and a decision has settled it: the governing word of the register and of the mark stay
        if i in hand: h = hand[i]; z['m'] = frozenset() if h[0] == '-' else frozenset(h[0].split('+')); z['note'] = h[1]; z.update({'s': h[2]} if len(h) > 2 else {}); z.update({'w': [int(n) for n in re.findall(NUM, h[3])]} if len(h) > 3 else {}); z.update({'g': [int(h[4])]} if len(h) > 4 else {})
        if i in op:   # only the mark in question is taken away
            if len(old_['m']) > 1 and op3.get(i) not in old_['m']: sys.exit(f'open.tsv: {i} {x["form"]} has two marks, name the open one in the third field ({", ".join(sorted(old_["m"]))}): nothing is made')
            z['m'] = old_['m'] - {op3[i]} if op3.get(i) else frozenset(); z['note'] = 'open: ' + op[i]
        gen = lambda q, ws: [n for n in ws if (q == 'an') == (D[x['t']]['L'][D[x['t']]['W'][lo + n - 1][1]][0] == 'ἄν')]
        r[4], r[5] = z['f'], z['s']; r[8], r[9], r[10] = say(A[i][1]), say(A[i][2]), say(c) if c else x['reg'][10]
        if z['g']: r[6] = word(x, z['g'][0])
        for q in sorted(old_['m'] - z['m']): fix.append((i, 'drop', q, [], [], z['note'], who))
        for q in sorted(z['m'] - old_['m']): fix.append((i, 'add', q, whole(x, z['w'], D) if q in ('aci', 'nci') else gen(q, z['w']), z['g'], z['note'], who))
        for q in ('aci', 'nci'):
            if q in z['m'] & old_['m'] and z['g'] and old_['g'][q] != z['g'][:1] and same(x, whole(x, z['w'], D), old_['w'][q]): fix += [(i, 'drop', q, [], [], 'governor: as the AI readers have it', who), (i, 'add', q, old_['w'][q], z['g'][:1], 'governor: as the AI readers have it', who)]
            if q in z['m'] & old_['m'] and not fixed(x, q, D, K) and not same(x, whole(x, z['w'], D), old_['w'][q]): fix += [(i, 'drop', q, [], [], 'words: ' + (z['note'] or 'by the rule'), who), (i, 'add', q, sorted(joined(x, whole(x, z['w'], D), old_['w'][q])), z['g'][:1] or old_['g'][q], 'words: ' + (z['note'] or 'by the rule'), who)]
        for q in ('art', 'hos', 'pri'):
            if q in z['m'] & old_['m'] and gen(q, z['w']) and set(gen(q, z['w'])) != set(old_['w'][q]): fix += [(i, 'drop', q, [], [], 'the article, conjunction alone for the word of the mark', who), (i, 'add', q, gen(q, z['w']), old_['g'][q], 'the article, conjunction alone for the word of the mark', who)]
        m = {LONG.get(q, q) for q in z['m']}; r[3] = '+'.join(sorted(m)) or '-'; r[7] = 'open' if i in op and not z['m'] else 'added' if z['m'] - old_['m'] else 'marked before' if z['m'] else 'taken out'
        n_ = z['note'] if i in W or i in hand or i in op else ''; r[11] = '; '.join(v for v in dict.fromkeys((x['reg'][11], n_)) if v); reg.append('\t'.join(r))
    for i, x in I.items():
        z = (T.get(i) if i in W else A[i].get(3)) or A[i].get(1) if x['reg'][7] == 'marked before' else None
        if slip(x, D, z): print('the number of the governing word falls on a word that cannot govern; the older governor stays, write a decision:', i, x['form'], z['g'])
    F_ = []
    for i, act, q, ws, gs, note, who in fix:
        x = I[i]; t = lambda ns: ' '.join(v for v in (word(x, n) for n in ns) if v != '-'); F_.append('\t'.join((x['t'], x['sec'], act, LONG.get(q, q), x['reg'][2], t(ws), t(gs), f'{note} ({who}, {date})'))); print(act, i, x['form'], q, '|', t(ws), '|', t([n for n in now(x, D)['w'].get(q, [])]), '|', note[:140])
    open(f'{DIR}/oldreg.tsv', 'w', encoding='utf8').write('\n'.join(reg) + '\n'); open(f'{DIR}/oldfix.tsv', 'w', encoding='utf8').write('\n'.join(F_) + '\n'); print(len(reg), collections.Counter(l.split('\t')[7] for l in reg), 'unsure', [i for i in W if T[i]['sure'] == '0'])
if __name__ == '__main__':
    c, a = (sys.argv[1:2] or [''])[0], sys.argv[2:]
    if c == 'pack' and len(a) > 1: pack(a[0], a[1:])
    elif c == 'old' and len(a) > 1: old(a[0], a[1:])
    elif c == 'oldcheck' and a: sys.exit(1 if oldcheck(a[0]) else 0)
    elif c == 'oldthird' and a: oldthird(a[0])
    elif c == 'oldtake' and len(a) == 2: oldtake(*a)
    elif c == 'tells' and a: o, n = tells(a[0]); print('marks shown (false, true)', n); [print(q, t, *v, sep='\t') for (q, t), v in o.items()]
    elif c == 'check' and a: sys.exit(1 if check(a[0]) else 0)
    elif c == 'third' and a: third(a[0])
    elif c == 'take' and len(a) == 2: take(*a)
    elif c == 'audit' and len(a) > 1: audit(a[0], a[1:])
    elif c == 'audited' and a: audited(a[0])
    elif c == 'stat' and a: stat(a[0])
    else: sys.exit(__doc__)
