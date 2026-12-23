"""Syntax marks for texts that have no treebank (Cherny, Kühner, White, Rouse).

The treebank texts get data['C'] from tools/constructions.py, which reads the dependency tree.
These study texts have no tree, so only constructions that can be found reliably from the
morphology and a marker word inside one clause (between punctuation marks) are detected:

  pot_opt    optative + ἄν                       unreal     past indicative + ἄν
  wish_opt   optative with εἴθε / εἰ γάρ, or an independent optative without ἄν
  ei_opt     εἰ + optative                       final_opt  ἵνα / ὅπως + optative
  iter_opt   ὁπότε / ὅτε / ἐπειδή / ἐπεί + optative   obl_opt  ὅτι + optative
  hoste_inf  ὥστε + infinitive                   hoste_ind  ὥστε + indicative
  prin       πρίν + infinitive                   art_inf    neuter article + infinitive
  fut_ptc    ὡς + future participle, or one with a verb of motion                 tygx       τυγχάνω / λανθάνω / φθάνω + participle

Accusative with infinitive (aci) and the genitive absolute (gen_abs) need the tree: they come from
an automatic dependency parse (stanza, grc perseus model) cached in tools/parse/<text>.json, with the
word lists of tools/constructions.py and our own morphology. Checked on Xenophon against the treebank and
by hand on samples of the study texts: roughly 3 in 4 aci and 4 in 5 gen_abs marks are right.
A section whose words changed since the parse is skipped until it is parsed again (tools/parse_texts.py).
Writes data['C'] = [[head, code, [members], []], ...] and data['Csrc'] = 'rules'.
usage: constructions_rules.py data/rouse.json [...]   (apply_glosses.py runs it on the study texts)"""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from token_select import number, one

TEXTS = ['cherny-1', 'cherny-2', 'cherny-3', 'kuehner', 'white', 'rouse', 'yanzina']
PUNCT = re.compile(r'[,.;·:!?«»“”"()\[\]—]')
SUBORD = {'εἰ', 'ἐάν', 'ἵνα', 'ὅπως', 'ὡς', 'ὅτε', 'ὁπότε', 'ἐπεί', 'ἐπειδή', 'ὅτι', 'ὅς', 'ὅστις', 'οἷος', 'ὅσος',
          'ὁπόσος', 'ὁποῖος', 'πρίν', 'ἕως', 'ὥστε', 'ὅπου', 'ὅθεν', 'οὗ', 'ἔνθα', 'ἡνίκα', 'μέχρι', 'ἄχρι'}
MOTION = {'ἔρχομαι', 'εἶμι', 'ἥκω', 'πορεύω', 'πορεύομαι', 'ἀφικνέομαι', 'πέμπω', 'ἐκπέμπω', 'ἀποστέλλω', 'στέλλω',
          'βαίνω', 'ἀπέρχομαι', 'ἐξέρχομαι', 'εἰσέρχομαι', 'πλέω', 'ἐλαύνω', 'ἄγω', 'ὁρμάω', 'καλέω', 'ἐξειμι', 'ἄπειμι'}
FEAR = {'δείδω', 'δέδοικα', 'φοβέω', 'φοβέομαι', 'κίνδυνος', 'ὀκνέω', 'εὐλαβέομαι', 'δέος', 'φόβος'}
QUEST = {'τίς', 'πότερος', 'ποῖος', 'πόσος', 'πῶς', 'ποῦ', 'ποῖ', 'πόθεν', 'πότε', 'πότερον', 'ὅστις', 'ὁποῖος', 'ὁπόσος'}
SEP = {'ὅτι', 'ὡς', 'εἰ', 'ἐάν', 'ἵνα', 'ὅπως', 'ὅτε', 'ὁπότε', 'ἐπεί', 'ἐπειδή', 'ὅς', 'ὅστις', 'οἷος', 'ὅσος', 'πρίν', 'ἕως',
       'ὥστε', 'τίς', 'πῶς', 'ποῦ', 'ποῖ', 'πόθεν', 'πότε', 'πότερον', 'ὅπου', 'ὅθεν'}
ASK = {'ἐρωτάω', 'ἐπερωτάω', 'ἔρομαι', 'ἐπανερωτάω', 'βουλεύω', 'βουλεύομαι', 'σκοπέω', 'συμβουλεύομαι', 'πυνθάνομαι', 'ἀπορέω'}
WANT = {'βούλομαι', 'ἐθέλω', 'δύναμαι', 'πειράω', 'σπεύδω'}
SKIP_ART = {'particle', 'conjunction', 'adverb'}


def clauses(d):
    """yield lists of token indices, one list per clause (split at punctuation in the text)"""
    W = d['W']; sid = [0]
    for _ch, secs in d['pages']:
        for _v, txt, (a, b) in secs:
            cur, pos = [], 0
            sid[0] += 1
            for i in range(a - 1, b):
                f = W[i][0].replace('’', '').replace("'", '')
                j = txt.find(f, pos) if f else -1
                if j < 0:
                    cur.append(i); continue
                gap = txt[pos:j]
                if PUNCT.search(gap) and cur:
                    yield cur, sid[0]; cur = []
                    if re.search(r'[.;·!?]', gap): sid[0] += 1
                cur.append(i); pos = j + len(f)
            if cur: yield cur, sid[0]


def detect(d):
    W, L, P = d['W'], d['L'], d['P']
    lem = lambda i: L[W[i][1]][0]
    pos = lambda i: L[W[i][1]][2]
    parse = lambda i: P[W[i][2]][0]
    mood = lambda i: W[i][4]
    tense = lambda i: W[i][3]
    C = []
    sent = {}
    for cl, s in clauses(d):
        sent.setdefault(s, []).extend(cl)
    for cl, s in clauses(d):
        lems = [lem(i) for i in cl]
        an = [i for i in cl if lem(i) == 'ἄν']
        # each ἄν belongs to one verb: a finite form (optative, subjunctive, past indicative) not cut off from it by
        # a subordinating or interrogative word, the first one after ἄν, else the nearest before it; an infinitive
        # or participle only when it stands right after ἄν; a finite verb right before ἄν (κατακόψειεν ἄν) takes it first;
        # infinitive and no such finite form follows
        fin = [j for j in cl if pos(j) == 'verb' and (mood(j) in ('O', 'S') or (mood(j) == 'I' and tense(j) in ('I', 'A', 'Y')))]
        nonfin = [j for j in cl if pos(j) == 'verb' and mood(j) in ('N', 'P')]
        owner = {}
        for a_ in an:
            ok = [j for j in fin if not any(lem(x) in SEP for x in range(min(j, a_) + 1, max(j, a_)) if x in set(cl))]
            after = [j for j in ok if j > a_]; bef = [j for j in ok if j < a_]
            nf = [j for j in nonfin if j == a_ + 1]
            best = bef[-1] if bef and bef[-1] == a_ - 1 else (after[0] if after else (nf[0] if nf else (bef[-1] if bef else None)))
            if best is not None: owner.setdefault(best, a_)
        used = set()   # each ὥστε / πρίν / article introduces one infinitive only
        for k, i in enumerate(cl):
            m, l = mood(i), lem(i)
            before = cl[:k]
            def last(words):
                hits = [j for j in before if lem(j) in words]
                return hits[-1] if hits else None
            if m == 'O' and pos(i) == 'verb':
                if i in owner:
                    C.append([i, 'pot_opt', [owner[i]], []]); continue
                sub_here = last({'εἰ', 'ἵνα', 'ὅπως', 'ὁπότε', 'ὅτε', 'ἐπειδή', 'ἐπεί', 'ὅτι'})
                if an and sub_here is None:   # coordinated optative sharing the ἄν of another
                    C.append([i, 'pot_opt', an[:1], []]); continue
                j = last({'εἴθε'})
                if j is None:
                    e = last({'εἰ'})
                    if e is not None and e + 1 < len(W) and lem(e + 1) == 'γάρ': j = e
                if j is not None:
                    C.append([i, 'wish_opt', [j], []]); continue
                e = last({'εἰ'})
                if e is not None and any(lem(j) in ASK for j in sent[s] if j < e):   # ἐρωτάω εἰ … : indirect question
                    C.append([i, 'obl_opt', [e], []]); continue
                for words, code in (({'ἵνα', 'ὅπως'}, 'final_opt'), ({'εἰ'}, 'ei_opt'),
                                    ({'ὁπότε', 'ὅτε', 'ἐπειδή', 'ἐπεί'}, 'iter_opt'), ({'ὅτι'}, 'obl_opt')):
                    j = last(words)
                    if j is not None:
                        C.append([i, code, [j], []]); break
                else:
                    prev = [j for j in sent[s] if j < i]
                    q = [j for j in prev if lem(j) in QUEST]
                    if q:   # indirect question in secondary sequence
                        C.append([i, 'obl_opt', [q[-1]], []]); continue
                    if any(lem(j) == 'μή' for j in before) and any(lem(j) in FEAR for j in sent[s]):
                        continue   # fear clause (μή + optative): not a wish
                    if not any(lem(j) in SUBORD or mood(j) == 'O' for j in prev) and not any(lem(j) == 'ἄν' for j in sent[s]):
                        C.append([i, 'wish_opt', [], []])
            elif m == 'I' and tense(i) in ('I', 'A', 'Y') and i in owner:
                C.append([i, 'unreal', [owner[i]], []])
            if m == 'N':
                j = last({'ὥστε'})
                if j is not None:
                    if j not in used: C.append([i, 'hoste_inf', [j], []]); used.add(j)
                    continue
                j = last({'πρίν'})
                if j is not None:
                    if j not in used: C.append([i, 'prin', [j], []]); used.add(j)
                    continue
                # neuter singular article right before the infinitive (only particles, adverbs, μή between)
                for j in reversed(before):
                    if lem(j) == 'ὁ' and 'neuter' in parse(j) and 'singular' in parse(j):
                        C.append([i, 'art_inf', [j], []]); break
                    if pos(j) not in SKIP_ART: break
            elif m in ('I', 'D') and lem(i) != 'ἄν':
                j = last({'ὥστε'})
                if j is not None and m == 'I' and j not in used: C.append([i, 'hoste_ind', [j], []]); used.add(j)
            if m == 'P' and tense(i) == 'F':
                # purpose: ὡς + future participle, or a future participle with a verb of motion / sending
                mem = [cl[k - 1]] if k and lem(cl[k - 1]) == 'ὡς' else []
                if mem or any(lem(j) in MOTION for j in cl):
                    C.append([i, 'fut_ptc', mem, []])
            if l in ('τυγχάνω', 'λανθάνω', 'φθάνω') and m in ('I', 'O', 'S', 'N', 'D'):
                near = [j for j in cl if 0 < abs(j - i) <= 3]
                gen = l == 'τυγχάνω' and any('genitive' in parse(j) and pos(j) in ('noun', 'personal pronoun', 'definite article', 'adjective') for j in near if abs(j - i) <= 2)
                pt = [j for j in near if mood(j) == 'P' and 'nominative' in parse(j) and lem(j) not in WANT and (m != 'N' or j > i)]
                if pt and not gen: C.append([i, 'tygx', pt[:1], []])
    return C


def _sets():
    """word lists shared with tools/constructions.py"""
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'constructions.py'), encoding='utf-8').read().split('\n')
    names = ('SAMESUBJ', 'GENV', 'SOUNDN', 'TIMEN', 'ACI_GOV'); g = {}; i = 0
    while i < len(src):
        if src[i].split(' =')[0] in names:
            blk = [src[i]]
            while ''.join(blk).count('{') > ''.join(blk).count('}'): i += 1; blk.append(src[i])
            exec('\n'.join(blk), g)
        i += 1
    return g


def parsed(d, path):
    """{token index: (head index or -1, deprel)} from the cached parse, only for sections whose words still match"""
    stem = os.path.splitext(os.path.basename(path))[0]
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parse', stem + '.json')
    if not os.path.exists(f): return {}
    cache = json.load(open(f, encoding='utf-8')); W = d['W']; res = {}
    for p, secs in d['pages']:
        for v, _txt, (a, b) in secs:
            rows = cache.get(f'{p}.{v}')
            if not rows or [r[0] for r in rows] != [W[i][0] for i in range(a - 1, b)]: continue
            for k, (_f, off, rel) in enumerate(rows):
                i = a - 1 + k; res[i] = (i + off if off is not None else -1, rel)
    return res


def detect_tree(d, res):
    S = _sets()
    W, L, P = d['W'], d['L'], d['P']
    parse = lambda i: P[W[i][2]][0]; mood = lambda i: W[i][4]; lem = lambda i: L[W[i][1]][0]; pos = lambda i: L[W[i][1]][2]
    kids = {}
    for i, (h, rel) in res.items(): kids.setdefault(h, []).append((i, rel))
    def gov(i):
        h = res[i][0]
        while h >= 0 and res[i][1] == 'conj' and h in res: i = h; h = res[i][0]
        return h
    C = []
    for i, (h, rel) in res.items():
        g = gov(i)
        if mood(i) == 'N':
            if any(lem(k) == 'ὁ' and 'neuter' in parse(k) for k, r in kids.get(i, [])): continue
            subj = [k for k, r in kids.get(i, []) if r.startswith('nsubj') and 'accusative' in parse(k) and pos(k) != 'definite article']
            if subj and g >= 0 and pos(g) == 'verb' and lem(g) in S['ACI_GOV'] and lem(g) not in S['SAMESUBJ']:
                C.append([i, 'aci', subj[:1], [g]])
        if mood(i) == 'P' and 'genitive' in parse(i):
            subj = [k for k, r in kids.get(i, []) if r.startswith('nsubj') and 'genitive' in parse(k) and lem(k) not in S['TIMEN']]
            if not subj: continue
            g0 = min([i] + subj)
            if i and lem(i - 1) == 'ὁ' and 'genitive' in parse(i - 1): continue                   # attributive τοῦ … -οντος
            if g >= 0 and (lem(g) in S['GENV'] or pos(g) in ('noun', 'preposition')): continue
            if any(lem(x) in S['GENV'] and pos(x) == 'verb' for x in range(max(0, g0 - 5), g0)): continue  # ἀκούω τινὸς λέγοντος
            if any(lem(x) in S['SOUNDN'] or pos(x) == 'preposition' for x in range(max(0, g0 - 2), g0)): continue
            C.append([i, 'gen_abs', subj[:1], [g] if g >= 0 else []])
    return C


def review(d, stem, C):
    """apply tools/syntax_review.tsv (hand review of every mark).
    line: text|ch.sec|headform#n|code <TAB> ok|drop|recode:CODE|fix|add <TAB> reason [<TAB> members]
    members = form#n,form#n (n-th occurrence of the form in the same section) replaces the marked words;
    'add' creates a mark the rules missed. A word that is not there, or two lines for one mark, stop the run."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'syntax_review.tsv')
    if not os.path.exists(f): return C
    V = {}
    for line in open(f, encoding='utf-8'):
        if line.strip() and not line.startswith('#'):
            x = line.rstrip('\n').split('\t')
            if x[0] in V: raise ValueError(f'syntax_review.tsv: two lines for {x[0]}')
            V[x[0]] = (x[1], x[3] if len(x) > 3 else '')
    W = d['W']; sec = {}; secs_by = {}
    for p, secs in d['pages']:
        for v, _t, (a, b) in secs:
            secs_by[f'{p}.{v}'] = (a - 1, b)
            for i in range(a - 1, b): sec[i] = (f'{p}.{v}', a - 1)
    def find(key, fn):
        try: return one(W, *secs_by[key], fn)
        except ValueError as e: raise ValueError(f'syntax_review.tsv: {stem} {key} {fn}: {e}')
    out = []
    for c in C:
        key, a = sec[c[0]]
        n = sum(1 for k in range(a, c[0] + 1) if W[k][0] == W[c[0]][0])
        v, mem = V.pop(f'{stem}|{key}|{W[c[0]][0]}#{n}|{c[1]}', ('ok', ''))
        if v == 'drop': continue
        c = list(c)
        if v.startswith('recode:'): c[1] = v[7:]
        if mem: c[2] = [find(key, m) for m in mem.split(',')]
        out.append(c)
    for k, (v, mem) in V.items():
        if v != 'add' or not k.startswith(stem + '|'): continue
        _s, key, hf, code = k.split('|')
        if key not in secs_by: continue
        out.append([find(key, hf), code, [find(key, m) for m in mem.split(',')] if mem else [], []])
    return out


def audit():
    """for tools/test_data.py: marks with no line in syntax_review.tsv, review lines that match nothing,
    and sections whose cached parse no longer fits the text (their aci / gen_abs marks are missing)"""
    here = os.path.dirname(os.path.abspath(__file__))
    V = {}
    for line in open(os.path.join(here, 'syntax_review.tsv'), encoding='utf-8'):
        if line.strip() and not line.startswith('#'):
            x = line.rstrip('\n').split('\t'); V[x[0]] = x[1]
    unreviewed, seen, unparsed = [], set(), []
    for stem in TEXTS:
        path = os.path.join(here, '..', 'data', stem + '.json')
        d = json.load(open(path, encoding='utf-8')); W = d['W']
        res = parsed(d, path)
        sec = {}
        for p, secs in d['pages']:
            for v, _t, (a, b) in secs:
                if any(W[i][4] for i in range(a - 1, b)) and (a - 1) not in res: unparsed.append(f'{stem} {p}.{v}')
                for i in range(a - 1, b): sec[i] = (f'{p}.{v}', a - 1)
        for c in detect(d) + detect_tree(d, res):
            key, a = sec[c[0]]
            n = sum(1 for k in range(a, c[0] + 1) if W[k][0] == W[c[0]][0])
            k = f'{stem}|{key}|{W[c[0]][0]}#{n}|{c[1]}'
            seen.add(k)
            if k not in V: unreviewed.append(k)
        for k, v in V.items():   # an added mark counts as found when its head word is still there
            if v == 'add' and k.startswith(stem + '|'):
                _s, key, hf, _c = k.split('|'); form, n = number(hf)
                for p, secs in d['pages']:
                    for vv, _t, (a, b) in secs:
                        if f'{p}.{vv}' == key and sum(1 for i in range(a - 1, b) if W[i][0] == form) >= (n or 1): seen.add(k)
    stale = [k for k in V if k not in seen]
    return unreviewed, stale, unparsed


def run(path):
    d = json.load(open(path, encoding='utf-8'))
    if d.get('C') and d.get('Csrc') != 'rules': return None   # treebank text: leave alone
    stem = os.path.splitext(os.path.basename(path))[0]
    d['C'] = review(d, stem, detect(d) + detect_tree(d, parsed(d, path))); d['Csrc'] = 'rules'
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return len(d['C'])


if __name__ == '__main__':
    if sys.argv[1:] == ['--audit']:
        un, stale, unp = audit()
        for k in un: print('UNREVIEWED', k)
        for k in stale: print('STALE', k)
        for k in unp: print('UNPARSED', k)
        print(len(un), 'unreviewed,', len(stale), 'stale,', len(unp), 'unparsed sections')
    else:
        for p in sys.argv[1:]: print(p, run(p))
