#!/usr/bin/env python3
"""Which word cards of a text were READ in their sentence (lemma, part of speech, parse, case after a preposition, sentence member), in the state they are in now.
Programs (stage A06, A12, tools/table_check.py) see only where they differ from something; where all agree they may all be wrong. This is the reading they
do not replace, and it carries their open items along, so nobody reads a sentence twice.
One line per section in tools/stages/evidence/WORK/cards.read.tsv: file, section, words, corrections found, reader, date, hash of the cards read. When a card or
the text of the section changes, its line no longer counts, and no other.
usage: card_read.py coverage [WORK]
       card_read.py pack DIR TEXT [--words 1900] [--key KEY.json]  sheets for agents: only sections without a valid line; open items of A06 and A12 and tables beside them;
                                                                       KEY.json: wrong cards to show in their place, {text|section|word index: [form, lemma, parse, member, case]} (a copy in DIR is used by take; never shown to the reader)
       card_read.py take DIR SHEET ANSWER --by READER                  the answer (lines: section, word, verdict, …) is taken only if complete and the cards are still the sheet's;
                                                                       planted errors are counted and taken out; what is left goes to DIR/SHEET.found.tsv
Answer lines: section<TAB>form#n<TAB>FIX|ALT|ASK|MEANING<TAB>lemma (empty = right)<TAB>parse (empty = right)<TAB>sentence member or case (empty = right)<TAB>reason
              F-number<TAB>OK|FIX<TAB>reason   for every open item of a program;   last line: END<TAB>number of sections read"""
import collections, datetime, glob, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stages as s
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HEAD = '#file\tsection\twords\tcorrections\tread by\tdate\thash of the cards\n'; READERS = ('main-ai', 'agent')
nfc = lambda x: unicodedata.normalize('NFC', x); family = lambda t: re.sub(r'-\d+$', '', t); ledger = lambda t: s.evp(family(t), 'cards', 'read')
load = lambda t: json.load(open(os.path.join(R, 'data', t + '.json'), encoding='utf8'))
BARE = {'μὴ': 'adverb', 'οὐ': 'adverb', 'οὐδὲ': 'adverb', 'οὐδ’': 'adverb', 'οὐκ': 'adverb', 'οὐχ': 'adverb', 'οὕτως': 'adverb', 'ἐνταῦθα': 'adverb', 'δέ': 'conjunction', 'δὲ': 'conjunction', 'δ’': 'conjunction', 'εἰ': 'conjunction', 'καί': 'conjunction', 'καὶ': 'conjunction', 'μήτε': 'conjunction', 'οὔτε': 'conjunction', 'τε': 'conjunction', 'τ’': 'conjunction', 'ἀλλὰ': 'conjunction', 'ἀλλ’': 'conjunction', 'ἐπεὶ': 'conjunction', 'ὅτι': 'conjunction', 'γάρ': 'particle', 'γε': 'particle', 'γὰρ': 'particle', 'δή': 'particle', 'δὴ': 'particle', 'μέν': 'particle', 'μὲν': 'particle', 'οὖν': 'particle', 'ἂν': 'particle', 'ἄν': 'particle', 'εἰς': 'preposition', 'σὺν': 'preposition', 'ἀπὸ': 'preposition', 'ἐκ': 'preposition', 'ἐν': 'preposition', 'ἐξ': 'preposition'}   # shown without a class only when the class is this one: before December 23, 2026 the sheet showed them bare always, and no reader could see a wrong one
SHORT = [(' pronoun: ', '.pron '), ('nominative', 'nom'), ('genitive', 'gen'), ('dative', 'dat'), ('accusative', 'acc'), ('vocative', 'voc'), ('singular', 'sg'), ('plural', 'pl'), ('dual (dualis)', 'du'), ('masculine', 'm'), ('feminine', 'f'), ('neuter', 'n'), ('present', 'pres'), ('imperfect', 'impf'), ('aorist', 'aor'), ('pluperfect', 'plpf'), ('perfect', 'pf'), ('future', 'fut'),
         ('active', 'act'), ('middle/passive', 'm/p'), ('middle', 'mid'), ('passive', 'pass'), ('indicative', 'ind'), ('subjunctive', 'subj'), ('optative', 'opt'), ('imperative', 'imp'), ('infinitive', 'inf'), ('participle', 'ptc'), (' person', ''), ('3rd ', '3'), ('2nd ', '2'), ('1st ', '1'), ('verb: ', 'V '), ('noun: ', 'N '), ('adjective: ', 'A '), ('definite article: ', ''), ('comparative', 'comp'), ('superlative', 'sup'), ('conjunction', 'conj'), ('particle', 'part'), ('preposition', 'prep'), ('adverb', 'adv')]
def short(p):
    for a, b in SHORT: p = re.sub(r'(?<![a-z])' + re.escape(a) + r'(?![a-z])' if a[0].isalpha() and a[-1].isalpha() else re.escape(a), b, p)
    return p.replace(',', '')
def sections(d): return [(f'{p[0]}.{x[0]}', x[1], x[2][0] - 1, x[2][1]) for p in d['pages'] for x in p[1]]
def cards(d, a, b):
    PC, W = d.get('PC') or {}, d['W']
    return [(W[i][0], d['L'][W[i][1]][0] if W[i][1] is not None else '', d['P'][W[i][2]][0] if W[i][2] is not None else '', d['R'][i] if d.get('R') else '-', PC.get(str(i), '')) for i in range(a, b)]
def hashed(d): return {k: s.h(json.dumps(cards(d, a, b), ensure_ascii=False)) for k, _, a, b in sections(d)}
def valid(t): H = hashed(load(t)); return {r[1] for r in s.rows(ledger(t), '\t') if len(r) > 6 and r[0] == t and H.get(r[1]) == r[6]}
def nth(C, i): return f'{C[i][0]}#{sum(c[0] == C[i][0] for c in C[:i + 1])}' if sum(c[0] == C[i][0] for c in C) > 1 else C[i][0]
def show(c):
    f, l, p, r, pc = c; art = p.startswith('definite article'); q = short(p); m = f'/{r}' if r not in '-ct' else ''
    if BARE.get(f) == p: return f + (f'‹+{pc}›' if pc else '')
    if art: return f'{f}‹{q}›'
    return f'{f}‹{"" if nfc(l) == nfc(f) else l + " "}{q}{m}{" +" + pc if pc else ""}›'
def alternatives(d):
    """other analyses of the same form that the paradigms allow (word card, "other analyses"): the stuff wrong cards are planted from. Whether the sentence excludes one is for the maker of the key to judge"""
    A = collections.defaultdict(list)
    for v in (d.get('AF') or {}).values():
        for x in v: A[nfc(x[0])].append((x[1], d['AP'][x[3]][0]))
    return [(k, i, c, [y for y in A.get(nfc(c[0]), []) if y != (c[1], c[2])]) for k, _, a, b in sections(d) for i, c in enumerate(cards(d, a, b))]
def pack(d_, t, size, key=None):
    os.makedirs(d_, exist_ok=True); d = load(t); done = valid(t); S = [x for x in sections(d) if x[0] not in done]; sh, cur, n = [], [], 0
    for x in S:
        if n and n + x[3] - x[2] > size: sh.append(cur); cur, n = [], 0
        cur.append(x); n += x[3] - x[2]
    if cur: sh.append(cur)
    F = collections.defaultdict(list)
    for r in flags(t, d): F[r[0]].append(r)
    code = collections.defaultdict(list)
    for c in d.get('C') or []: code[c[0]].append(c)
    P = json.load(open(key, encoding='utf8')) if key else {}
    for j, part in enumerate(sh, 1):
        out, nf, meta = [], 0, {'text': t, 'sections': {}, 'flags': {}}
        for k, g, a, b in part:
            C = cards(d, a, b); meta['sections'][k] = s.h(json.dumps(C, ensure_ascii=False)); V = [tuple(P.get(f'{t}|{k}|{i}', c)) for i, c in enumerate(C)]
            out.append(f'## {k}\n' + ' '.join(show(c) for c in V))
            for i in range(a, b):
                for c in code.get(i, []): out.append(f'  mark {c[1]}: ' + ' '.join(d['W'][x][0] for x in c[2]) + (' ← ' + ' '.join(d['W'][x][0] for x in c[3]) if c[3] else ''))
            for r in F[k]:
                nf += 1; meta['flags'][f'F{nf}'] = r[1:3]; out.append(f'  F{nf} {nth(C, r[2] - a) if a <= r[2] < b else "?"}: {r[3]}')
        f = os.path.join(d_, f'{t}.{j:02d}'); open(f + '.txt', 'w', encoding='utf8').write('\n'.join(out) + '\n'); json.dump(meta, open(f + '.meta.json', 'w', encoding='utf8'), ensure_ascii=False)
        print(f'{f}.txt: {len(part)} sections, {sum(x[3] - x[2] for x in part)} words, {nf} open items')
CONV = set('οὔτε μήτε οὐδέ μηδέ ὅστις ὅσπερ ὅσοσπερ λέγω ὁράω καθοράω συνοράω προοράω περιοράω ἐφοράω ἐνοράω ἐπειδή μάλα πολύς καταλείπω ἀπολείπω κρατύς ἀγαθός ἐλαχύς αὐτός συλλέγω ἐκπίπτω ἐμπίπτω συμπίπτω προσπίπτω '
           'ἐάν σκοπέω σεαυτοῦ συμμείγνυμι ἐπιμείγνυμι ἀναμείγνυμι καταμείγνυμι τοιγαροῦν οἰκτίρω ἐμπίμπλημι κάθημαι ἀπαγορεύω ἀναγορεύω προσαναγορεύω τρισκαίδεκα διανοέω ἐχθρός ἔρχομαι ἐπικουρέω ἀνίσχω'.split())
def convention(d, tok, src, what):
    """differences that are no question about the card: names Morpheus does not know or writes small; lemmas the site files by its own rule (EDITORIAL.md 1, 2, 5; suppletive verbs and
    comparatives; οὔτε, οὐδέ read by the programs as two words). The card itself is read in its sentence all the same"""
    l = d['L'][d['W'][tok][1]][0]; k = what.split(':')[0].strip()
    return l in CONV and k in ('LEMMA', 'lemma') or l[:1].isupper() and (src == 'morph' or k in ('pos', 'lemma'))
def flags(t, d):
    """(section, stage, token, what the program says): the undecided items of A06 and A12 and the cards that do not fit their table"""
    w = family(t); at = {i: k for k, _, a, b in sections(d) for i in range(a, b)}; out = []
    for sid in ('A06', 'A12'):
        dec = {r[0] for r in s.rows(s.evp(w, sid, 'decisions'), '\t')}
        for i in s.read_items(w, sid):
            if i['id'] in dec: continue
            q = i['id'].split(':')
            if q[0] == 'morph' and q[1] == t: tok = int(q[2]) - 1
            elif q[0] == 'lem' and q[1] == t: tok = int(q[3]) - 1
            elif q[0] == 'gram' and q[2] == t: tok = int(q[-2]) - 1
            else: continue
            if convention(d, tok, q[0], i['what']): continue
            out.append((at.get(tok, '?'), i['id'], tok, WHY.get((t, q[0], tok), i['what'].split(' | ')[0])))
    import table_check as T
    global TB; TB = globals().get('TB') or T.Tables()
    for r in T.check(t, TB)[1]:
        if r[6] in ('CELL', 'ABSENT'): out.append((at.get(r[2], '?'), f'table:{t}:{r[2] + 1}:{r[3]}', r[2], f'table of {r[4]}: ' + ('form stands in other cells: ' + r[7] if r[6] == 'CELL' else 'form not in the table; ' + r[7])))
    return sorted(out, key=lambda r: r[2])
WHY = {}
def reports(t):
    """what Morpheus and Lemming themselves say (their reports stay outside the repository)"""
    for f in sorted(glob.glob(os.path.join(s.OUT, '*', family(t), 'A06', t, '*.tsv')), key=os.path.getmtime):
        for l in open(f, encoding='utf8'):
            r = l.rstrip('\n').split('\t')
            if f.endswith('/morph.tsv') and len(r) > 5 and r[0].isdigit(): WHY[t, 'morph', int(r[0]) - 1] = 'Morpheus: ' + re.sub(r'\s+', ' ', short(' '.join(r[5:])))[:170]
            if f.endswith('lem_flagged.tsv') and r[0] == t: WHY[t, 'lem', int(r[2]) - 1] = 'Lemming: ' + short(' | '.join(x for x in r[9:11] if x))[:160]
def take(d_, sheet, ans, by):
    m = json.load(open(os.path.join(d_, sheet + '.meta.json'), encoding='utf8')); t = m['text']; d = load(t); H = hashed(d); L = [l.rstrip('\n').split('\t') for l in open(ans, encoding='utf8') if l.strip()]
    bad = [k for k, h in m['sections'].items() if H.get(k) != h]
    if bad: sys.exit(f'the cards changed since the sheet was made: {bad[:5]}')
    if not L or L[-1][0] != 'END' or int(L[-1][1]) != len(m['sections']): sys.exit('no END line with the number of sections: the answer is not complete')
    got = {r[0]: r for r in L if re.fullmatch(r'F\d+', r[0])}; miss = [f for f in m['flags'] if f not in got]
    if miss: sys.exit(f'{len(miss)} open items without an answer: {miss[:10]}')
    kf = os.path.join(d_, 'KEY.json'); K = json.load(open(kf, encoding='utf8')) if os.path.exists(kf) else {}; S = {k: (a, b) for k, _, a, b in sections(d)}; found, plan, err = [], {}, []
    mine = {k: v for k, v in K.items() if k.split('|')[0] == t and k.split('|')[1] in m['sections']}
    for r in L[:-1]:
        if r[0] in got: continue
        r += [''] * (7 - len(r))
        if r[0] not in S or r[2] not in ('FIX', 'ALT', 'ASK', 'MEANING'): err.append(r); continue
        C = cards(d, *S[r[0]]); i = [i for i in range(len(C)) if r[1] in (nth(C, i), C[i][0] + '#1' if sum(c[0] == C[i][0] for c in C) == 1 else '')]
        if not i: i = [i for i in range(len(C)) if C[i][0] == r[1]]
        if not i: err.append(r); continue
        q = f'{t}|{r[0]}|{i[0]}'
        if q in mine: plan[q] = r
        else: found.append([t, r[0], nth(C, i[0]), str(S[r[0]][0] + i[0]), C[i[0]][1], C[i[0]][2], C[i[0]][3] + C[i[0]][4]] + r[2:7])
    open(os.path.join(d_, sheet + '.found.tsv'), 'w', encoding='utf8').write(''.join('\t'.join(x) + '\n' for x in found))
    open(os.path.join(d_, sheet + '.flags.tsv'), 'w', encoding='utf8').write(''.join('\t'.join([m['flags'][f][0], *got[f][1:]]) + '\n' for f in m['flags']))
    p = ledger(t); old = [r for r in s.rows(p, '\t') if not (r[0] == t and r[1] in m['sections'])]; n = collections.Counter(x[1] for x in found if x[7] == 'FIX'); day = datetime.date.today().isoformat()
    rows = old + [[t, k, str(S[k][1] - S[k][0]), str(n[k]), by, day, h] for k, h in m['sections'].items()]
    open(p, 'w', encoding='utf8').write(HEAD + ''.join('\t'.join(r) + '\n' for r in rows))
    print(f'{sheet}: {len(m["sections"])} sections; planted {len(mine)}, found {len(plan)}; findings {len(found)} {dict(collections.Counter(x[7] for x in found))}; open items {len(got)}; lines not understood {len(err)}')
    for q in mine:
        if q not in plan: print('  missed', q, K[q][1:])
    for r in err[:8]: print('  ?', r)
def coverage(works):
    for w in works:
        n = k = 0
        for _, t, d in s.parts(w): v = valid(t); S = sections(d); n += len(S); k += sum(x[0] in v for x in S)
        print(f'{w:14} {k:5} of {n} sections: every card read in its sentence, valid for the cards as they are now')
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda n, v=None: a[a.index(n) + 1] if n in a else v
    if not a: sys.exit(__doc__)
    if a[0] == 'coverage': coverage([a[1]] if len(a) > 1 else [w for w in s.works()])
    elif a[0] == 'pack': reports(a[2]); pack(a[1], a[2], int(opt('--words', 1900)), opt('--key'))
    elif a[0] == 'take':
        by = opt('--by'); assert by in READERS, 'reader: ' + ', '.join(READERS); take(a[1], a[2], a[3], by)
