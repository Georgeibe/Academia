"""Pattern checks for the word cards of the site texts (data/*.json with W, L, P).
The patterns come from error types found in the review of the syntax handouts (Dec 2026).
usage: python3 tools/test_corpus.py [--list FILE]   (writes every hit with context to FILE)
Exit code 1 if a SURE check fires. SUSPECT checks only list places to look at; they are not errors by themselves."""
import json, glob, os, re, sys, unicodedata as U, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lemma_entries

here = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(here, '..', 'data')
N = lambda s: U.normalize('NFC', s)
def plain(s): return ''.join(c for c in U.normalize('NFD', N(s).lower()) if not U.combining(c)).replace('’', "'").strip(".,;·:!?()«»“”'—")
ART_CASE = {'nominative', 'genitive', 'dative', 'accusative', 'vocative'}
def feats(p):
    """case / number / gender from an English parse string"""
    w = set(re.findall(r'[a-z]+', p))
    return (next((x for x in ('nominative', 'genitive', 'dative', 'accusative', 'vocative') if x in w), None),
            next((x for x in ('singular', 'plural', 'dual') if x in w), None),
            next((x for x in ('masculine', 'feminine', 'neuter') if x in w), None))
SKIP_AFTER_ART = {'μεν', 'δε', 'γαρ', 'τε', 'γε', 'δη', 'ουν', 'αυ', 'τοι', 'μεντοι', 'αρα', 'περ'}
ADV_ως_OK = {'αγηρως', 'ιλεως', 'αθανατως', 'πλεως', 'εκπλεως', 'αξιοχρεως', 'μεστος', 'ως', 'πως', 'πως', 'εως', 'οπως', 'ουτως', 'ωσαυτως', 'ωσπερ', 'καθαπερ', 'ομως', 'ισως', 'ταχεως', 'αλλως'}

checks = collections.defaultdict(list)   # name -> [(file, index, msg)]
SURE = {'h_d_hos', 'ouden_lemma', 'crasis_junk', 'eimi_lemma', 'eipon_lemma', 'oude_lemma', 'oute_lemma', 'hn_d_egw', 'aor_pass_as_mid', 'prwtos_proteros', 'neg_split', 'verb_lemma_nonverb'}
ACC = set('\u0301\u0300\u0342')
def n_accents(s): return sum(1 for c in U.normalize('NFD', s) if c in ACC)

def ctx(W, i, n=5):
    return ' '.join(('⟦' + W[k][0] + '⟧') if k == i else W[k][0] for k in range(max(0, i - n), min(len(W), i + n + 1)))

for f in sorted(glob.glob(os.path.join(DATA, '*.json'))):
    try: d = json.load(open(f, encoding='utf8'))
    except Exception: continue
    if not isinstance(d, dict) or not all(k in d for k in ('W', 'L', 'P')): continue
    tid = os.path.basename(f)[:-5]
    W, L, P = d['W'], d['L'], d['P']
    def lem(i): return L[W[i][1]][0]
    def par(i): return P[W[i][2]][0]
    for i, w in enumerate(W):
        form, pf = w[0], plain(w[0])
        lm, pa = lem(i), par(i)
        # 1. οὐδέ / μηδέ (also elided) lemmatized as δέ
        if lm == 'δέ' and re.match(r"^(ου|μη)δ", pf):
            checks['oude_lemma'].append((tid, i, f'{form}: lemma δέ → {"οὐδέ" if pf.startswith("ου") else "μηδέ"}'))
        # 2. οὔτε / μήτε / εἴτε lemmatized as τε
        if lm == 'τε' and re.match(r"^(ου|μη|ει)τ", pf):
            checks['oute_lemma'].append((tid, i, f'{form}: lemma τε → {pf[:2]}τε'))
        # 3. ἦν δ’ ἐγώ / ἦ δ’ ὅς ('said I / said he') under εἰμί
        if pf in ('ην', 'η') and lm == 'εἰμί' and i + 2 < len(W) and plain(W[i + 1][0]) in ("δ", "δε") and plain(W[i + 2][0]) in ('εγω', 'ος'):
            checks['hn_d_egw'].append((tid, i, f'{form} δ’ {W[i + 2][0]}: lemma εἰμί → ἠμί'))
        # 4. aorist passive forms (-θη-/-θε-) parsed as aorist middle
        if 'aorist middle' in pa and re.search(r'θ(ην|ης|η|ημεν|ητε|ησαν|εις|εισα|εισαν|εν|εντ\w*|εισ\w*|ω|ωσι|ωσιν|ηναι|ειην|ειης|ειη|ειεν|ητι|ητω)$', pf) and not plain(lm).endswith(('τιθημι', 'θεω', 'πυνθανομαι')) and not re.search(r'(σθ|θεμ)', pf[-6:]):
            checks['aor_pass_as_mid'].append((tid, i, f'{form}: {pa}'))
        # 5. πρῶτος forms under πρότερος
        if lm == 'πρότερος' and pf.startswith('πρωτ'):
            checks['prwtos_proteros'].append((tid, i, f'{form}: lemma πρότερος → πρῶτος'))
        # 6. (suspect) adverb in -ως parsed as adjective / noun
        if pf.endswith('ως') and pf not in ADV_ως_OK and pa.startswith('adjective') and not plain(lm).endswith(('ως', 'ων')):
            checks['adv_ws'].append((tid, i, f'{form}: {pa} (adverb?)'))
        # 7. (suspect) ὁ ἐμός: article + ἐμοί/σοί etc. lemmatized as the personal pronoun
        if lm in ('ἐγώ', 'σύ') and i and lem(i - 1) == 'ὁ' and pf in ('εμοι', 'σοι', 'εμου', 'σου', 'εμε', 'σε', 'εμον', 'σον', 'εμην', 'σην'):
            checks['art_pron'].append((tid, i, f'{W[i - 1][0]} {form}: lemma {lm} → possessive ἐμός/σός?'))
        # 8. (suspect) article not agreeing with the next noun/adjective/participle
        if pa.startswith('definite article'):
            j = i + 1
            pron = j < len(W) and plain(W[j][0]) in ('μεν', 'δε')            # ὁ μέν / ὁ δέ: the article used as a pronoun
            if j < len(W) and not pron and re.match(r'(noun|adjective|verb: .*participle)', par(j)):
                a, b = feats(pa), feats(par(j))
                inf_near = any('infinitive' in par(k) for k in range(j, min(len(W), j + 6)))
                if a[0] and b[0] and a[0] != b[0] and b[0] != 'genitive' and not inf_near and plain(lem(j)) not in ('ἕνεκα',):
                    checks['art_case'].append((tid, i, f'{form} ({a[0]}) + {W[j][0]} ({b[0]})'))
        # 9. (suspect) participle / adjective gender not matching its article (same case)
            if j < len(W) and re.match(r'(noun|adjective|verb: .*participle)', par(j)):
                a, b = feats(pa), feats(par(j))
                inf_near = any('infinitive' in par(k) for k in range(j, min(len(W), j + 6)))
                if a[0] == b[0] and a[2] and b[2] and a[2] != b[2] and not par(j).startswith('noun') and not inf_near:
                    checks['art_gender'].append((tid, i, f'{form} ({a[2]}) + {W[j][0]} ({b[2]})'))
        # 10. οὔ τε / μή τε / οὐ δέ / μὴ δέ split by the tagger: the halves must carry the whole word's card
        if i + 1 < len(W) and pf in ('ου', 'μη') and plain(W[i + 1][0]) in ('τε', 'τ', 'δε', 'δ') and lm not in ('οὔτε', 'μήτε', 'οὐδέ', 'μηδέ'):
            sec = next((sc for pg in d['pages'] for sc in pg[1] if sc[2][0] - 1 <= i < sc[2][1]), None)
            if sec and (N(W[i][0]) + N(W[i + 1][0])) in N(sec[1]):
                checks['neg_split'].append((tid, i, f'{form} {W[i + 1][0]}: printed as one word, card says {lm} + {lem(i + 1)}'))
        # 11. a verb lemma with a non-verb parse (εἰκότως filed under ἔοικα); -τέον verbal adjectives are allowed
        if L[W[i][1]][2] == 'verb' and not pa.startswith(('verb', 'crasis')) and not pf.endswith(('τεον', 'τεα', 'τεοι', 'τεοσ')):
            checks['verb_lemma_nonverb'].append((tid, i, f'{form}: lemma {lm} (verb) but parse {pa}'))
        # 13. εἶμι forms must carry the εἶμι morphological lemma linked to the ἔρχομαι entry (EDITORIAL.md §1); εἶπον is λέγω (§2)
        if lm in lemma_entries.MAIN2IBO and lemma_entries.stem_kind(form):
            checks['eimi_lemma'].append((tid, i, f'{form}: under {lm}, should be {lemma_entries.ibo_key(lemma_entries.MAIN2IBO[lm])}'))
        if lm == 'εἶπον':
            checks['eipon_lemma'].append((tid, i, f'{form}: lemma εἶπον → λέγω'))
        # 14. ἦ δ’ ὅς / ἦ δ’ ἥ / ἦ δ’ ἐγώ "said he / she / I": ἦ is ἠμί, not the particle ἦ
        if pf == 'η' and i + 2 < len(W) and plain(W[i + 1][0]) in ('δ', 'δε') and plain(W[i + 2][0]) in ('ος', 'η', 'εγω') and lm != 'ἠμί':
            checks['h_d_hos'].append((tid, i, f'{form} {W[i + 1][0]} {W[i + 2][0]}: lemma {lm}, should be ἠμί'))
        # 15. οὐδέν / μηδέν (pronoun) filed under the adverb οὐδέ / μηδέ
        if pf in ('ουδεν', 'μηδεν') and lm in ('οὐδέ', 'μηδέ'):
            checks['ouden_lemma'].append((tid, i, f'{form}: lemma {lm}, should be {"οὐδείς" if pf[0] == "ο" else "μηδείς"}'))
        # 16. tagger debris "crasis of - + …" on a word that is no crasis
        if pa.startswith('crasis of -'):
            checks['crasis_junk'].append((tid, i, f'{form}: parse "{pa[:40]}…"'))
        # 12. (suspect) τίς parsed as interrogative where the previous word has a second accent (enclitic chain): indefinite τις
        if pa.startswith('interrogative') and pf in ('τις', 'τι') and i and n_accents(W[i - 1][0]) >= 2:
            checks['tis_enclitic'].append((tid, i, f'{W[i - 1][0]} {form}: interrogative → indefinite τις?'))

out = sys.argv[sys.argv.index('--list') + 1] if '--list' in sys.argv else None
lines = []
# suspect places already checked by a reader and found correct: name<TAB>text<TAB>index<TAB>form
REV = set()
_rp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_corpus_reviewed.tsv')
if os.path.exists(_rp):
    REV = {tuple(l.rstrip('\n').split('\t')[:4]) for l in open(_rp, encoding='utf8') if l.strip() and not l.startswith('#')}
new_suspects = 0
for name in sorted(checks):
    hits = checks[name]
    fresh = [h for h in hits if (name, h[0], str(h[1]), h[2].split(':')[0]) not in REV]
    if name not in SURE:
        new_suspects += len(fresh)
    print(f"{'SURE   ' if name in SURE else 'SUSPECT'} {name:16} {len(hits)}" + ('' if name in SURE else f'  (not yet reviewed: {len(fresh)})'))
    if name not in SURE:
        for tid, i, msg in fresh[:20]:
            print(f'    new: {tid} {i} {msg}')
    for tid, i, msg in hits:
        d = json.load(open(os.path.join(DATA, tid + '.json'), encoding='utf8')) if False else None
        lines.append(f'{name}\t{tid}\t{i}\t{msg}')
if out:
    cache = {}
    with open(out, 'w', encoding='utf8') as fh:
        for l in lines:
            name, tid, i, msg = l.split('\t'); i = int(i)
            if tid not in cache: cache[tid] = json.load(open(os.path.join(DATA, tid + '.json'), encoding='utf8'))['W']
            fh.write(f'{l}\t{ctx(cache[tid], i)}\n')
sure_left = sum(1 for n in SURE for h in checks[n] if (n, h[0], str(h[1]), h[2].split(':')[0]) not in REV)
sys.exit(1 if sure_left or new_suspects else 0)
