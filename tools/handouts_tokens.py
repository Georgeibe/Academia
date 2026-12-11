"""Word cards for the syntax handouts: align every Greek word of every example with the GLAUx treebank
(lemma + morphological tag) and store a small text-like table per handout (W, L, P as in the text files)
plus, per example, the index of each word ("w").  Run after handouts_build.py:
  python3 tools/handouts_tokens.py"""
import json, glob, os, re, sys, unicodedata as U, collections
here = os.path.dirname(os.path.abspath(__file__)); data = os.path.join(here, '..', 'data')
sys.path.insert(0, here); import handouts_gx as gx
N = lambda s: U.normalize('NFC', s)
def wn(w): return re.sub(r"[^\w’']", '', N(w).lower()).replace("'", '’').replace('ʼ', '’')
# --- site resources
LEX = {h[0]: h for h in json.load(open(os.path.join(data, 'lexicon.json')))['h']}
MERGE = json.load(open(os.path.join(here, 'lemma_merge.json')))
for ln in open(os.path.join(here, 'lemma_fixes.tsv'), encoding='utf8'):
    p = ln.rstrip('\n').split('|')
    if len(p) == 3 and p[0] == '*': MERGE[p[1]] = p[2]
PMAP, CAT = {}, collections.defaultdict(collections.Counter)
for f in glob.glob(os.path.join(data, '*.json')):
    try: d = json.load(open(f))
    except Exception: continue
    if not (isinstance(d, dict) and 'P' in d and 'W' in d): continue
    for p in d['P']:
        if len(p) >= 3 and p[2]: PMAP[p[0]] = p[:3]
    for w in d['W']:
        CAT[d['L'][w[1]][0]][d['P'][w[2]][0].split(':')[0].split(' (')[0]] += 1
LSJ = json.load(open(os.path.join(data, 'lsj.json')))
HG = json.load(open(os.path.join(here, 'handouts_glosses.json')))
CS = dict(n='nominative', g='genitive', d='dative', a='accusative', v='vocative')
NM = dict(s='singular', p='plural', d='dual'); GN = dict(m='masculine', f='feminine', n='neuter', c='common')
TN = dict(p='present', i='imperfect', f='future', a='aorist', r='perfect', l='pluperfect', t='future perfect')
VC = dict(a='active', m='middle', p='passive', e='middle/passive')
MD = dict(i='indicative', s='subjunctive', o='optative', m='imperative')
POS = dict(n='noun', a='adjective', l='definite article', d='adverb', c='conjunction', r='preposition', g='particle', i='interjection', m='numeral', p='pronoun')
def en_parse(tag, lem):
    t = (tag + '---------')[:9]; pos = t[0]
    cng = lambda: ' '.join(x for x in (CS.get(t[7]), NM.get(t[2]), GN.get(t[6])) if x)
    if pos == 'v':
        tn, vc = TN.get(t[3], 'present'), VC.get(t[5], 'active')
        if t[4] == 'n': return [f'verb: {tn} {vc} infinitive', f'verb: {tn} {vc.replace("middle/passive","middle")} infinitive']
        if t[4] == 'p': return [f'verb: {tn} {vc} participle, {cng()}', f'verb: {tn} {vc.replace("middle/passive","middle")} participle, {cng()}']
        per = {'1': '1st', '2': '2nd', '3': '3rd'}.get(t[1], '3rd')
        a = f'verb: {tn} {vc} {MD.get(t[4], "indicative")}, {per} person {NM.get(t[2], "singular")}'
        return [a, a.replace('middle/passive', 'middle'), a.replace('middle/passive', 'passive')]
    cat = CAT[lem].most_common(1)[0][0] if CAT.get(lem) else POS.get(pos, 'particle')
    if cat == 'verb': cat = 'adjective'
    deg = ' (comparative)' if t[8] == 'c' else ' (superlative)' if t[8] == 's' else ''
    if cat in ('adverb', 'conjunction', 'preposition', 'particle', 'interjection'): return [cat + deg, cat]
    c = cng()
    return [f'{cat}: {c}{deg}', f'{cat}: {c}'] if c else [cat]
def lsj_short(lem):
    v = LSJ.get(lem) or ''
    v = re.split(r';', v)[0][:80]
    return v
# --- align
AU = {'Xen.': ['Xenophon'], 'Pl.': ['Plato'], 'Lys.': ['Lysias'], 'Thuc.': ['Thucydides'], 'Hdt.': ['Herodotus'], 'Dem.': ['Demosthenes'], '[Dem.]': ['Demosthenes'], 'Isoc.': ['Isocrates'], '[Xen.]': ['Pseudo-Xenophon']}
SENTS = {}
def sents(a):
    if a not in SENTS:
        SENTS[a] = [w for f, _, _ in gx.files(a) for _, w in gx.sentences(f)]
    return SENTS[a]
miss = tot = 0
for p in sorted(glob.glob(os.path.join(data, 'handouts', '*.json'))):
    if p.endswith('index.json'): continue
    H = json.load(open(p)); W, L, P, Li, Pi = [], [], [], {}, {}
    for e in H['examples']:
        words = [x for x in re.split(r'\s+', e['g'].replace('[', ' ').replace(']', ' ')) if wn(x)]
        cands = []
        for a in AU.get(e['ref'].split()[0], []): cands += sents(a)
        segs = sorted((s for s in re.split(r'…', e['g'].replace('[', '').replace(']', '')) if wn(s)), key=len, reverse=True)
        key = ''.join(wn(x) for x in segs[0].split())[:60] if segs else ''
        gw = []
        for s in cands:   # the example may span two treebank sentences: take the hit and the next one
            if key and key in ''.join(wn(x['form']) for x in s):
                i = cands.index(s); gw = s + (cands[i + 1] if i + 1 < len(cands) else []) + (cands[i - 1] if i else []); break
        forms = [wn(x['form'].replace('-', '')) for x in gw]
        e['w'] = []
        for w in words:
            k = wn(w); tot += 1; hit = None
            for j, f in enumerate(forms):
                if f == k or (j + 1 < len(forms) and f + forms[j + 1] == k) or (j + 1 < len(forms) and forms[j + 1] == k and f.endswith('')) and False:
                    hit = j if f == k else j + 1; break
            if hit is None:
                for j in range(len(forms) - 1):
                    if forms[j] + forms[j + 1] == k or (forms[j + 1] == k): hit = j + 1; break
            if hit is None: miss += 1; e['w'].append(None); continue
            x = gw[hit]; forms[hit] = '\0'
            lem = MERGE.get(N(x['lemma']), N(x['lemma']))
            if lem not in Li:
                h = LEX.get(lem)
                Li[lem] = len(L)
                pos0 = en_parse(x['postag'], lem)[0].split(':')[0].split(' (')[0]
                g = HG.get(lem)
                L.append([lem, h[1], h[2], h[3], h[4], h[6], h[5]] if h else [lem, g[0], pos0, g[1], g[2], 0, g[3]] if g else [lem, lem, pos0, lsj_short(lem), '', 0, ''])
            cand = en_parse(x['postag'], lem)
            pe = next((c for c in cand if c in PMAP), None)
            trip = PMAP[pe] if pe else [cand[0], cand[0], cand[0]]
            if trip[0] not in Pi: Pi[trip[0]] = len(P); P.append(trip)
            e['w'].append(len(W)); W.append([w.strip('.,;·:!?()«»“”'), Li[lem], Pi[trip[0]]])
    H['D'] = {'W': W, 'L': L, 'P': P}
    json.dump(H, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('words', tot, 'not aligned', miss)
