"""Word cards for the syntax handouts: align every Greek word of every example with the GLAUx treebank
(lemma + morphological tag) and store a small text-like table per handout (W, L, P as in the text files)
plus, per example, the index of each word ("w").  Run after handouts_build.py:
  python3 tools/handouts_tokens.py"""
import difflib, json, glob, os, re, sys, unicodedata as U, collections
here = os.path.dirname(os.path.abspath(__file__)); data = os.path.join(here, '..', 'data')
sys.path.insert(0, here); import handouts_gx as gx; import lemma_entries, handouts_site as hs
N = lambda s: U.normalize('NFC', s)
def wn(w): return re.sub(r"[^\w’']", '', N(U.normalize('NFD', w).replace('\u0345', '').replace('\u0300', '\u0301')).lower()).replace("'", '’').replace('ʼ', '’')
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
# parse strings the site texts do not contain (e.g. 2nd person dual), with their translations
PMAP.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'handouts_parse_extra.json'), encoding='utf8')))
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
    # the commonest part of speech of the lemma must fit the form: πρώτῃ is no adverb because πρῶτον often is one, εὐπετέως no adjective
    fixed = ('adverb', 'conjunction', 'preposition', 'particle', 'interjection')
    neuter = t[6] == 'n' and t[7] == 'a'         # GLAUx tags σαφέστερον, ὀρθότατα beside a verb as adjectives: here the use on the site speaks
    if pos == 'r' and CAT.get(lem, {}).get('preposition'): cat = 'preposition'          # πλὴν ταύτης, though πλήν is oftener a conjunction
    elif cng() and cat in fixed and not neuter: cat = next((c for c, _ in CAT[lem].most_common() if c not in fixed and c != 'verb'), POS.get(pos, 'adjective'))
    elif pos == 'd' and not cng() and cat not in fixed: cat = 'adverb'
    deg = ' (comparative)' if t[8] == 'c' else ' (superlative)' if t[8] == 's' else ''
    if cat in ('adverb', 'conjunction', 'preposition', 'particle', 'interjection'): return [cat + deg, cat]
    c = cng()
    return [f'{cat}: {c}{deg}', f'{cat}: {c}'] if c else [cat]
def lsj_short(lem):
    v = LSJ.get(lem) or ''
    v = re.split(r';', v)[0][:80]
    return v
# --- examples from texts on the site take the site's (corrected) tokens
SITE = {}
def site_page(anchor):
    if anchor not in SITE:
        a = anchor.split('-'); f, pg = ('-'.join(a[:2]), a[2]) if a[0] in ('anabasis', 'cyropaedia', 'memorabilia') else (a[0], a[1])
        try: d = json.load(open(os.path.join(data, f + '.json')))
        except Exception: SITE[anchor] = None; return None
        pi = next((k for k, p_ in enumerate(d['pages']) if str(p_[0]) == pg), None)
        if pi is None: SITE[anchor] = None; return None
        idx = [i for p_ in d['pages'][max(0, pi - 1):pi + 2] for sc in p_[1] for i in range(sc[2][0] - 1, sc[2][1])]   # neighbouring pages too: sentences cross page breaks
        SITE[anchor] = (d, idx)
    return SITE[anchor]
_RF = ('reflexive pronoun', 'возвратное местоимение', 'უკუქცევითი ნაცვალსახელი')
REFL = {k: _RF for k in ('ἑαυτοῦ', 'ἐμαυτοῦ', 'σεαυτοῦ', 'σαυτοῦ', 'αὑτοῦ', 'ἡμῶν αὐτῶν')}
REFL['ἀλλήλων'] = ('reciprocal pronoun', 'взаимное местоимение', 'ურთიერთობითი ნაცვალსახელი')
_op = os.path.join(here, 'handouts_gloss_overrides.json')
OVR = json.load(open(_op, encoding='utf8')) if os.path.exists(_op) else {}
FIX = {}
def fixlem(w, lem):
    # the treebank sometimes lemmatizes οὐδέ / μηδέ (also elided) as δέ
    k = wn(w)
    if lem == 'δέ' and k.startswith(('οὐδ', 'μηδ')): return 'οὐδέ' if k.startswith('οὐ') else 'μηδέ'
    return lem
for ln in open(os.path.join(here, 'handouts_token_fixes.tsv'), encoding='utf8'):
    q = ln.rstrip('\n').split('|')
    if len(q) == 5 and not ln.startswith('#'): FIX[(q[0], int(q[1]), q[2])] = (q[3], q[4])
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
        if e.get('tok'):   # example not in GLAUx (verse): hand-made cards [[lemma, parse], …], one per Greek word
            e['w'] = []
            assert len(e['tok']) == len(words), (H['id'], e['ref'], len(e['tok']), len(words))
            for w, (lem, pe) in zip(words, e['tok']):
                tot += 1
                if lem not in Li:
                    h = LEX.get(lem); g = HG.get(lem); pos1 = pe.split(':')[0].split(' (')[0]
                    Li[lem] = len(L); L.append([lem, h[1], h[2], h[3], h[4], h[6], h[5]] if h else [lem, g[0], pos1, g[1], g[2], 0, g[3]] if g else [lem, lem, pos1, lsj_short(lem), '', 0, ''])
                trip = PMAP.get(pe) or [pe, pe, pe]
                if pe not in PMAP: print('parse not on site:', pe)
                if trip[0] not in Pi: Pi[trip[0]] = len(P); P.append(trip)
                e['w'].append(len(W)); W.append([w.strip('.,;·:!?()«»“”'), Li[lem], Pi[trip[0]]])
            continue
        cands = []
        for a in AU.get(e['ref'].split()[0].strip('[]'), []): cands += sents(a)
        segs = sorted((s for s in re.split(r'…', e['g'].replace('[', '').replace(']', '')) if wn(s)), key=len, reverse=True)
        # several short keys (4 words each, from every segment): crasis split in the treebank (κα- κἄν) or a stray
        # section letter must not stop the whole example from being found
        keys = []
        for sg in segs:
            ws_ = [wn(x) for x in sg.split() if wn(x)]
            n_ = 4 if len(ws_) >= 8 else 2
            for st in range(0, max(1, len(ws_) - n_ + 1), 1 if n_ == 2 else 3): keys.append(''.join(ws_[st:st + n_]))
        keys = [k_ for k_ in keys if len(k_) >= 12] or keys
        gw = []
        if not hasattr(sents, 'J'): sents.J = {}
        ak = e['ref'].split()[0].strip('[]')
        if ak not in sents.J: sents.J[ak] = [''.join(wn(x['form']) for x in s if not x['form'].endswith('-')) for s in cands]
        J = sents.J[ak]
        from collections import Counter as _C
        hits = _C()
        for k_ in set(keys):
            for i, js in enumerate(J):
                if k_ and k_ in js: hits[i] += 1
        if hits:
            i = max(hits, key=lambda x: (hits[x], -x))
            gw = cands[i] + (cands[i + 1] if i + 1 < len(cands) else []) + (cands[i - 1] if i else [])
        forms = ['\0' if x['form'].endswith('-') else wn(x['form'].replace('-', '')) for x in gw]
        e['w'] = []
        at = hs.page(e); sp = site_page(at) if at else None          # also an example without a link: Pl. Phdr. 275e
        SM = {}
        if sp:   # align with the site's own (corrected) tokens of that page; words not found fall back to GLAUx
            d, idx = sp; sf = [wn(d['W'][i][0]) for i in idx]; kw = [wn(w) for w in words]
            # the longest runs of the same words first: a single δέ must not be caught by the nearest other one
            best, score = {}, (0, 0)
            for st in [x for x in range(len(sf)) if sf[x] in kw[:3]]:
                win = sf[max(0, st - 3):st + len(kw) + 40]; B = [b for b in difflib.SequenceMatcher(None, kw, win, autojunk=False).get_matching_blocks() if b.size]
                m = {b.a + x: max(0, st - 3) + b.b + x for b in B for x in range(b.size)}; sc = (len(m), -len(B))
                if sc > score: best, score = m, sc
            if len(best) >= 0.6 * len(kw): SM = {q: idx[jj] for q, jj in best.items()}
        for qi, w in enumerate(words):
            if qi in SM:
                sw = d['W'][SM[qi]]; Ls = d['L'][sw[1]]; Ps = d['P'][sw[2]]; tot += 1; lem = Ls[0]
                occ = sum(1 for ww in words[:qi] if wn(ww) == wn(w)) + 1
                fx = FIX.get((H['id'], H['examples'].index(e) + 1, f"{w.strip('.,;·:!?()«»“”')}#{occ}")) or FIX.get((H['id'], H['examples'].index(e) + 1, w.strip('.,;·:!?()«»“”')))
                if fixlem(w, lem) != lem: fx = (fixlem(w, lem), fx[1] if fx else '')
                if fx and fx[0] and fx[0] != lem:
                    lem = fx[0]; h = LEX.get(lem); Ls = [lem, h[1], h[2], h[3], h[4], h[6], h[5]] if h else [lem, lem, 'particle', '', '', 0, '']
                if lem not in Li: Li[lem] = len(L); L.append((list(Ls[:7]) + [''] * 7)[:7])
                trip = (list(Ps) + ['', ''])[:3]
                if fx and fx[1]:
                    trip = PMAP.get(fx[1]) or [fx[1], fx[1], fx[1]]
                    if fx[1] not in PMAP: print('parse not on site:', fx[1])
                if not trip[2] and trip[0] in PMAP: trip = PMAP[trip[0]]
                if trip[0] not in Pi: Pi[trip[0]] = len(P); P.append(trip)
                e['w'].append(len(W)); W.append([w.strip('.,;·:!?()«»“”'), Li[lem], Pi[trip[0]]])
                k = wn(w)
                if k in forms: forms[forms.index(k)] = '\0'
                continue
            k = wn(w); tot += 1; hit = None
            for j, f in enumerate(forms):
                if f == k or (j + 1 < len(forms) and f + forms[j + 1] == k) or (j + 1 < len(forms) and forms[j + 1] == k and f.endswith('')) and False:
                    hit = j if f == k else j + 1; break
            if hit is None:
                for j in range(len(forms) - 1):
                    if forms[j] + forms[j + 1] == k or (forms[j + 1] == k): hit = j + 1; break
            if hit is None: miss += 1; e['w'].append(None); continue
            x = gw[hit]; forms[hit] = '\0'
            lem = fixlem(w, MERGE.get(N(x['lemma']), N(x['lemma'])))
            if lem not in Li:
                h = LEX.get(lem)
                Li[lem] = len(L)
                pos0 = en_parse(x['postag'], lem)[0].split(':')[0].split(' (')[0]
                g = HG.get(lem)
                L.append([lem, h[1], h[2], h[3], h[4], h[6], h[5]] if h else [lem, g[0], pos0, g[1], g[2], 0, g[3]] if g else [lem, lem, pos0, lsj_short(lem), '', 0, ''])
            occ = sum(1 for ww in words[:len(e['w'])] if wn(ww) == k) + 1
            fx = FIX.get((H['id'], H['examples'].index(e) + 1, f"{w.strip('.,;·:!?()«»“”')}#{occ}")) or FIX.get((H['id'], H['examples'].index(e) + 1, w.strip('.,;·:!?()«»“”')))
            if fx and fx[0]:
                lem = fx[0]
                if lem not in Li:
                    h = LEX.get(lem); Li[lem] = len(L); g = HG.get(lem)
                    pos1 = (fx[1] or 'particle').split(':')[0].split(' (')[0]
                    L.append([lem, h[1], h[2], h[3], h[4], h[6], h[5]] if h else [lem, g[0], pos1, g[1], g[2], 0, g[3]] if g else [lem, lem, 'particle', '', '', 0, ''])
            cand = [fx[1]] if fx and fx[1] else en_parse(x['postag'], lem)
            pe = next((c for c in cand if c in PMAP), None)
            trip = PMAP[pe] if pe else [cand[0], cand[0], cand[0]]
            if fx and fx[1] and not pe: print('parse not on site:', fx[1])
            if trip[0] not in Pi: Pi[trip[0]] = len(P); P.append(trip)
            e['w'].append(len(W)); W.append([w.strip('.,;·:!?()«»“”'), Li[lem], Pi[trip[0]]])
    # reflexive and reciprocal pronouns: the treebank parse says only 'personal pronoun'
    for ww in W:
        lem = L[ww[1]][0]; tr0 = P[ww[2]]
        kind = REFL.get(lem)
        if kind and tr0[0].startswith('personal pronoun'):
            new = [tr0[0].replace('personal pronoun', kind[0]), tr0[1].replace('личное местоимение', kind[1]), tr0[2].replace('პირის ნაცვალსახელი', kind[2])]
            if new[0] not in Pi: Pi[new[0]] = len(P); P.append(new)
            ww[2] = Pi[new[0]]
    # εἶμι forms: morphological lemma linked to the main ἔρχομαι entry, as in the site texts (tools/lemma_entries.py)
    lemma_entries.apply({'W': W, 'L': L}, lambda k: [LEX[k][1], LEX[k][2], LEX[k][3], LEX[k][4], LEX[k][5]] if k in LEX else None)
    for li in L:
        if li[5] == 0 and li[0] in LEX: li[5] = LEX[li[0]][6]
    # handout-specific gloss corrections (where the site lexicon's gloss does not fit the handout examples)
    for li in L:
        o = OVR.get(li[0])
        if o: li[1], li[3], li[4], li[6] = o[0] or li[1], o[1] or li[3], o[2] or li[4], o[3] or li[6]
    H['D'] = {'W': W, 'L': L, 'P': P}
    json.dump(H, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('words', tot, 'not aligned', miss)
