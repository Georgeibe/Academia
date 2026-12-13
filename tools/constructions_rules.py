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

Accusative with infinitive, nominative with infinitive, genitive absolute and the other
participle constructions need the tree and are NOT marked here.
Writes data['C'] = [[head, code, [members], []], ...] and data['Csrc'] = 'rules'.
usage: constructions_rules.py data/rouse.json [...]   (apply_glosses.py runs it on the study texts)"""
import sys, json, re

TEXTS = ['cherny-1', 'cherny-2', 'cherny-3', 'kuehner', 'white', 'rouse']
PUNCT = re.compile(r'[,.;·:!?«»“”"()\[\]—]')
SUBORD = {'εἰ', 'ἐάν', 'ἵνα', 'ὅπως', 'ὡς', 'ὅτε', 'ὁπότε', 'ἐπεί', 'ἐπειδή', 'ὅτι', 'ὅς', 'ὅστις', 'οἷος', 'ὅσος',
          'ὁπόσος', 'ὁποῖος', 'πρίν', 'ἕως', 'ὥστε', 'ὅπου', 'ὅθεν', 'οὗ', 'ἔνθα', 'ἡνίκα', 'μέχρι', 'ἄχρι'}
MOTION = {'ἔρχομαι', 'εἶμι', 'ἥκω', 'πορεύω', 'πορεύομαι', 'ἀφικνέομαι', 'πέμπω', 'ἐκπέμπω', 'ἀποστέλλω', 'στέλλω',
          'βαίνω', 'ἀπέρχομαι', 'ἐξέρχομαι', 'εἰσέρχομαι', 'πλέω', 'ἐλαύνω', 'ἄγω', 'ὁρμάω', 'καλέω', 'ἐξειμι', 'ἄπειμι'}
FEAR = {'δείδω', 'δέδοικα', 'φοβέω', 'φοβέομαι', 'κίνδυνος', 'ὀκνέω', 'εὐλαβέομαι', 'δέος', 'φόβος'}
QUEST = {'τίς', 'πότερος', 'ποῖος', 'πόσος', 'πῶς', 'ποῦ', 'ποῖ', 'πόθεν', 'πότε', 'πότερον', 'ὅστις', 'ὁποῖος', 'ὁπόσος'}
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
        used = set()   # each ὥστε / πρίν / article introduces one infinitive only
        for k, i in enumerate(cl):
            m, l = mood(i), lem(i)
            before = cl[:k]
            def last(words):
                hits = [j for j in before if lem(j) in words]
                return hits[-1] if hits else None
            if m == 'O' and pos(i) == 'verb':
                if an:
                    C.append([i, 'pot_opt', an[:1], []]); continue
                j = last({'εἴθε'})
                if j is None:
                    e = last({'εἰ'})
                    if e is not None and e + 1 < len(W) and lem(e + 1) == 'γάρ': j = e
                if j is not None:
                    C.append([i, 'wish_opt', [j], []]); continue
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
            elif m == 'I' and tense(i) in ('I', 'A', 'Y') and an:
                C.append([i, 'unreal', an[:1], []])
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


def run(path):
    d = json.load(open(path, encoding='utf-8'))
    if d.get('C') and d.get('Csrc') != 'rules': return None   # treebank text: leave alone
    d['C'] = detect(d); d['Csrc'] = 'rules'
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return len(d['C'])


if __name__ == '__main__':
    for p in sys.argv[1:]: print(p, run(p))
