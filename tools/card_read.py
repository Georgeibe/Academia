#!/usr/bin/env python3
"""Which word cards of a text were READ in their sentence (lemma, part of speech, parse, case after a preposition, sentence member, syntax marks), in the state they are in now.
Programs (stage A06, A12, tools/table_check.py) see only where they differ from something; where all agree they may all be wrong. This is the reading they
do not replace, and it carries their open items along, so nobody reads a sentence twice.
usage: card_read.py pack DIR TEXT [--role first|second|third] [--words 1900] [--key KEY.json] [--trial] [--old] [--pending]
                 sheets for agents (their task: tools/stages/trial_cards/BRIEF.md). first: sections nobody has read as they are now; second: those with a first reading only; third: those where readers
                 differ or ask, with these questions as F-items (OK = the card as it is now stays). --pending (third): also proposals that were not entered in the data, for the last word on them (OK = refused, with the reason). --old: also sections that have only an old proof (see below). KEY.json: wrong cards to show in their place, {text|section|word index: [form,
                 lemma, parse, member, case]}; never shown to the reader. The .meta.json beside the sheet holds what the sheet was made from: give the reader the .txt alone.
                 --trial: every section, whether read or not; the answers are scored and never enter the ledger
       card_read.py take DIR SHEET ANSWER --by main-ai|agent --id READER [--role first|second|third] [--key KEY.json] [--key-wrong FILE]
                 --key-wrong: planted errors that proved to be no error, or not that one (section|index TAB reason and source); they do not count, and the list is kept with the sheet.
                 the whole answer is refused, with the reason for each line, and nothing is written, unless all of it is understood (BRIEF.md is the rule), complete, free of contradictions, and about
                 the cards as they are now. --role must be the one the sheet was packed for (a sheet for a third reader shows the earlier proposals), here and in replay. The seal in the .meta.json covers all that
                 stands there (kind, key, role …): it stops accidents, not forgers. The key must be the one the sheet was made with (path and hash stand in the .meta.json; --key only if the file was moved)
       card_read.py coverage [WORK] [--list]         the state of every section, counted from the kept answers and the data; --list: one line per section that is not confirmed, with the reason
       card_read.py replay DIR|ANSWER… [--sheets DIR[,DIR]] [--at COMMIT] [--key KEY.json] [--record first|second|third [--partly] [--by main-ai|agent] [--id READER]]
                 kept answers (*.ans.tsv) once more through the receiver, against the data the sheet was made from: the .meta.json has them, for sheets made before December 23, 2026 (hashes only) they come
                 from --at COMMIT and are compared with the hashes and with the sheet word by word. Writes nothing without --record; --partly records also an answer with refused lines: each of them
                 stays an open question of its section, for a third reader
       card_read.py planted [WORK] [--each]          the planted errors of all kept answers, counted anew: found in full, in part, missed (by work and by role), accepted and refused sheets apart, by the key as it was and with the key checked against the cards of today
       card_read.py import INDEX.tsv --at COMMIT [--doubts FILE]
                 links the answers of the reading of December 23, 2026 (list with sha256 and role of each file; answers, sheets and decisions of the third readers beside it) like replay --partly. Every file must have
                 the hash of the list. --doubts: file, section, words, state, …, what to look at (last column): sections of the state CHECK or RECOVERED get that as an open question
Planted errors on a production sheet are allowed: they measure the very reading that is credited, not another one. Each is counted as one of three: found in full = a FIX or MEANING restores every falsified field;
found in part = at least one falsified field is restored, another is not; missed = none is. In part is never reported as found. Where a false value was left standing the word counts as missed for the acceptance of the sheet; where
another value was given for the second field, this is a finding about the true card, for a third reader.
Acceptance: full 1, in part 0.5, missed 0; under 75 % the answer is refused, after the key itself has been looked at (--key-wrong). Sheets packed before this rule (no "accept" in their record) keep the old one: more than one in four missed. Of a missed one the reader never saw the true card, nor missed
nothing: that word stays an open question of its section. What he says about other fields of a word with a planted error counts as said of the true card.
Record: tools/stages/evidence/WORK/cards.read.tsv, one line per section, role and answer; lines are added, never replaced. The answer, and the sheet with the cards, marks and Greek it showed (.sheet.json.gz),
are kept in tools/stages/evidence/WORK/cards_answers/. Lines of 7 columns are older: a hash of the cards only, no answer: shown apart as "old proof" and never counted as read.
States: open = put off for the whole site (tools/stages/card_deferred.tsv), or without a third reader's decision: an ASK, a proposal on which two readers differ, a card or mark changed since otherwise than any reader proposed, or a new item of a program · read = answer taken, proposals not yet entered in the data · corrected = every
proposal is entered or decided (or there was none) · confirmed = the same, and two independent readers (or the third where they differ) hold the cards as they are now. No one types a state."""
import collections, datetime, functools, glob, gzip, hashlib, json, lzma, os, re, secrets, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stages as s, safe_store as store
R = s.ROOT; READERS = ('main-ai', 'agent'); ROLES = ('first', 'second', 'third'); STATES = ('confirmed', 'corrected', 'read', 'open', 'old proof', 'changed since', 'not read')
HEAD = '#file\tsection\twords\tcorrections\tread by\tdate\thash of the cards\trole\treader\thash of all shown (Greek, cards, marks, context; w: = words without punctuation)\thash of the open items shown\tanswer (cards_answers/)\thash of the answer\n'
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
def old_proof(t, d): H = hashed(d); return {r[1] for r in s.rows(ledger(t), '\t') if len(r) == 7 and r[0] == t and H.get(r[1]) == r[6]}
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
def state(d):
    """{section: what a reader is shown of it}: Greek with punctuation, cards, marks [marked word, code, members, governors] (word numbers within the section; words outside it by name), the words before and after"""
    S = sections(d); code = collections.defaultdict(list); out = {}
    for c in d.get('C') or []: code[c[0]].append(c)
    for n, (k, g, a, b) in enumerate(S):
        M = [[i - a, c[1], [x - a for x in c[2]], [x - a for x in c[3]]] for i in range(a, b) for c in code.get(i, [])]
        out[k] = {'greek': g, 'cards': [list(c) for c in cards(d, a, b)], 'marks': M, 'outside': {str(x): d['W'][x + a][0] for m in M for x in m[2] + m[3] if not 0 <= x < b - a}, 'start': a,
                  'before': ' '.join(S[n - 1][1].split()[-25:]) if n else '', 'after': ' '.join(S[n + 1][1].split()[:15]) if n + 1 < len(S) else ''}
    return out
def shash(x, form=2): j = lambda o: s.h(json.dumps(o, ensure_ascii=False)); return j([x[y] for y in ('greek', 'cards', 'marks', 'outside', 'before', 'after')]) if form == 2 else 'w:' + j([x[y] for y in ('cards', 'marks', 'outside')])
def word(x, i, n=True): return x['outside'].get(str(i), '?') if not 0 <= i < len(x['cards']) else nth(x['cards'], i) if n else x['cards'][i][0]
def show_mark(x, m, form=2):
    """form 1 (sheets before December 23, 2026): without #n and without the marked word, so two marks could look the same"""
    w = lambda I: ' '.join(word(x, i, form == 2) for i in I); return f'  mark {m[1]}: {w(m[2])}' + (' ← ' + w(m[3]) if m[3] else '') + (' @ ' + word(x, m[0]) if form == 2 and m[0] not in m[2] + m[3] else '')
def seal(m): return s.h(json.dumps({k: v for k, v in m.items() if k not in ('seal', 'key_cards', 'lenient', 'doubts', 'key_wrong')}, ensure_ascii=False, sort_keys=True))
def flaw(m, role=None):
    """why this sheet proves nothing, or nothing in this role; sheets from before the review of December 23, 2026 have no seal, those of the older form no role either"""
    if m.get('seal') and m['seal'] != seal(m): return 'the sheet or its .meta.json was changed after it was made'
    return f'the sheet was packed for a {m["role"]} reading, not for a {role} one' if role and m.get('role', role) != role else ''
def raw(p): return lzma.open(p).read() if p.endswith('.xz') else open(p, 'rb').read()
def sha(p): return hashlib.sha256(raw(p)).hexdigest()       # of the content, also of a packed file
def read_key(p, t, X):
    """the planted errors of a text: {section|index: card}. One that is no error, or that the sheet would not show, is a mistake in the key"""
    out = {}
    for q, v in json.load(open(p, encoding='utf8')).items():
        u, k, i = q.split('|'); i = int(i)
        if u != t: continue
        c = X[k]['cards'][i] if k in X and 0 <= i < len(X[k]['cards']) else None
        if c is None or len(v) != 5 or nfc(v[0]) != nfc(c[0]): sys.exit(f'key: {q} is not this word of the text')
        if show(v) == show(c): sys.exit(f'key: {q}: the sheet would show no difference')
        out[f'{k}|{i}'] = list(v)
    return out
def pack(d_, t, size, key=None, role='first', trial=False, old=False, pending=False):
    os.makedirs(d_, exist_ok=True); d = load(t); X = state(d); F = collections.defaultdict(list); E = evaluate(t, d, pending) if not trial else {}
    if glob.glob(os.path.join(glob.escape(d_), t + '.[0-9][0-9].*')): sys.exit(f'{d_} already holds sheets of {t}: take another folder')
    for r in flags(t, d): F[r[0]].append(list(r[1:4]))
    has = lambda k, *ro: any(r['role'] in ro for r in E[k]['readings'])
    want = {'first': lambda k: E[k]['state'] in ('not read', 'changed since') or old and E[k]['state'] == 'old proof', 'second': lambda k: has(k, 'first') and not has(k, 'second'), 'third': lambda k: E[k]['ask'] or E[k]['new']}[role]
    S = [x for x in sections(d) if trial or want(x[0])]; n = sum(e['state'] == 'old proof' for e in E.values())
    if n and role == 'first' and not old: print(f'{n} sections left out: they have an old proof (hash of the cards only, answers not kept); --old packs them too')
    if role == 'third':
        for x in S: F[x[0]] = [f for f in F[x[0]] if f[0] in E[x[0]]['new']] + E[x[0]]['ask']
    P = read_key(key, t, X) if key else {}; sh, cur, n = [], [], 0
    for x in S:
        if n and n + x[3] - x[2] > size: sh.append(cur); cur, n = [], 0
        cur.append(x); n += x[3] - x[2]
    if cur: sh.append(cur)
    on = {x[0] for x in S}; off = [q for q in P if q.split('|')[0] not in on]
    if off: print(f'{len(off)} planted errors stand in sections that are not packed')
    order = [x[0] for x in sections(d)]; at = {k: i for i, k in enumerate(order)}
    for j, part in enumerate(sh, 1):
        f = os.path.join(d_, f'{t}.{j:02d}'); here = [x[0] for x in part]; pl = {q: v for q, v in P.items() if q.split('|')[0] in here}; out, nf = [], 0
        m = {'form': 2, 'kind': 'trial' if trial else 'with planted errors' if pl else 'plain', 'role': role, 'text': t, 'commit': s.head(), 'key': {'path': os.path.abspath(key), 'sha': sha(key)} if key else None, 'planted': len(pl), **({'accept': ACCEPT} if pl else {}), 'sections': {}, 'flags': {}, 'S': {}}
        for n, k in enumerate(here):
            x = m['S'][k] = X[k]; out.append(f'## {k}\n' + ' '.join(show(pl.get(f'{k}|{i}', c)) for i, c in enumerate(x['cards'])) + '\n  Greek: ' + x['greek'])
            if x['before'] and (not n or at[here[n - 1]] != at[k] - 1): out.append('  before: … ' + x['before'])
            if x['after'] and (n + 1 == len(here) or at[here[n + 1]] != at[k] + 1): out.append('  after: ' + x['after'] + ' …')
            out += [show_mark(x, y) for y in x['marks']]
            for r in F[k]:
                nf += 1; m['flags'][f'F{nf}'] = [k, *r]; out.append(f'  F{nf} {word(x, r[1] - x["start"])}: {r[2]}')
            m['sections'][k] = {'cards': s.h(json.dumps(x['cards'], ensure_ascii=False)), 'state': shash(x), 'items': s.h(json.dumps(F[k], ensure_ascii=False))}
        m['code'] = secrets.token_hex(3); out.append(f'\nCODE of this sheet: {m["code"]}')
        open(f + '.txt', 'w', encoding='utf8').write('\n'.join(out) + '\n'); m['sheet'] = sha(f + '.txt'); m['seal'] = seal(m); json.dump(m, open(f + '.meta.json', 'w', encoding='utf8'), ensure_ascii=False)
        print(f'{f}.txt: {len(part)} sections, {sum(x[3] - x[2] for x in part)} words, {nf} open items; {m["kind"]}' + (f', {len(pl)} planted' if pl else ''))
ACCEPT = 75      # per cent a sheet must reach (found in full = 1, in part = 0.5, missed = 0); it stands in the sheet's own record. Sheets without it were judged by the rule of their day: more than one in four missed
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
    import table_check as T, nominal_forms as NF
    V = NF.decided()
    global TB; TB = globals().get('TB') or T.Tables()
    for r in T.check(t, TB)[1]:
        if r[6] in ('CELL', 'ABSENT') and not NF.settled(r, V): out.append((at.get(r[2], '?'), f'table:{t}:{r[2] + 1}:{r[3]}', r[2], f'table of {r[4]}: ' + ('form stands in other cells: ' + r[7] if r[6] == 'CELL' else 'form not in the table; ' + r[7])))
    return sorted(out, key=lambda r: r[2])
WHY = {}
def reports(t):
    """what Morpheus and Lemming themselves say (their reports stay outside the repository)"""
    for f in sorted(glob.glob(os.path.join(s.OUT, '*', family(t), 'A06', t, '*.tsv')), key=os.path.getmtime):
        for l in open(f, encoding='utf8'):
            r = l.rstrip('\n').split('\t')
            if f.endswith('/morph.tsv') and len(r) > 5 and r[0].isdigit(): WHY[t, 'morph', int(r[0]) - 1] = 'Morpheus: ' + re.sub(r'\s+', ' ', short(' '.join(r[5:])))[:170]
            if f.endswith('lem_flagged.tsv') and r[0] == t: WHY[t, 'lem', int(r[2]) - 1] = 'Lemming: ' + short(' | '.join(x for x in r[9:11] if x))[:160]
# ---------- the answer ----------
MEMBER = {'subject': 's', 'finite verb': 'p', 'predicate': 'n', 'predicate noun': 'n', 'predicate adjective': 'n', 'predicate participle': 'n', 'object': 'o', 'object (accusative)': 'o', 'attribute': 'a', 'apposition': 'a', 'adverbial': 'd', 'none': '-', '(none)': '-',
          'subject of an infinitive': 'S', 'subject of infinitive': 'S', 'subject of a participle': 'S', 'infinitive as verbal core': 'P', 'participle as verbal core': 'P', 'indirect object': 'i', 'indirect object (dative)': 'i', 'object or complement (dative)': 'i',
          'object or complement (genitive)': 'i', 'complement in the dative': 'i', 'complement in the genitive': 'i', 'object in the dative': 'i', 'object in the genitive': 'i', 'dative complement': 'i', **{x: x for x in 'spnoiadSP-'}}
CASE = {'accusative': 'a', 'genitive': 'g', 'dative': 'd', **{x: x for x in 'agd'}}; FIELDS = ('', 'lemma', 'parse', 'member', 'case'); form_of = lambda w: re.sub("['ʼ᾽]", '’', nfc(w.strip()))
def codes():
    """the codes of the syntax marks the site has (js/app.js SXF: each has its colour and its text there)"""
    m = re.search(r'const SXF = \{(.*?)\};', open(os.path.join(R, 'js', 'app.js'), encoding='utf8').read(), re.S); return set(re.findall(r'(\w+): *\'', m[1]))
@functools.lru_cache(None)
def parse_words():
    """the words the parses of the texts are made of"""
    D = [x for f in glob.glob(os.path.join(R, 'data', '*.json')) for x in [json.load(open(f, encoding='utf8'))] if isinstance(x, dict) and 'W' in x]; return {w for x in D for p in x['P'] + (x.get('AP') or []) for w in split_parse(p[0])}
def split_parse(p): return [w for w in re.split(r'[\s,:;()+·]+', nfc(p)) if w]
def value(c, lem, par, mem):
    """the card as the reader wants it: empty = as it is. Two spellings of the same thing are one (article: = definite article:, medio-passive, dual; the member by its name)"""
    new = [nfc(x) for x in c]; par = re.sub(r'^article:', 'definite article:', re.sub(r'\s+', ' ', nfc(par.strip()))); par = re.sub(r'\bdual\b(?! \(dualis\))', 'dual (dualis)', re.sub('medio-passive|middle-passive', 'middle/passive', par)); mem = mem.strip()
    if lem.strip():
        if not re.fullmatch(r"[Ͱ-Ͽἀ-῿̀-ͯ’'ʼ\-]+[²³]?(?: [Ͱ-Ͽἀ-῿̀-ͯ’'ʼ\-]+[²³]?)*(?: \([^()]+\))?", nfc(lem.strip())): raise ValueError(f'lemma not understood: {lem!r}')
        new[1] = nfc(lem.strip())
    if par:
        no = [w for w in split_parse(par) if w not in parse_words() and not ('crasis' in par and re.match('[Ͱ-Ͽἀ-῿]', w))]      # a crasis names its Greek words
        if no or not split_parse(par): raise ValueError(f'parse not understood: {par!r}: no parse of the site has {", ".join(map(repr, no))}')
        new[2] = par
    if mem:
        prep = new[2] == 'preposition'; T = CASE if prep else MEMBER; x = re.fullmatch(r'(.+?) \(([spnoiadSP])\)', mem); v = T.get(mem.lstrip('+ ') if prep else mem)
        if v is None and x and not prep and T.get(x[1]) == x[2]: v = x[2]
        if v is None: raise ValueError(f'{"case" if prep else "member"} not understood: {mem!r}')
        new[4 if prep else 3] = v
    return new
def find(x, w):
    """the one word of the section that the reader names"""
    f, h, n = w.partition('#'); f = form_of(f); I = [i for i, c in enumerate(x['cards']) if form_of(c[0]) == f]
    if not I or not f: raise ValueError(f'the word {w!r} does not stand in the section')
    if h and not (re.fullmatch(r'[1-9]\d*', n) and int(n) <= len(I)): raise ValueError(f'{w!r}: the word stands there {len(I)} times')
    if not h and len(I) > 1: raise ValueError(f'{w!r} stands {len(I)} times in the section: which one? (#n)')
    return I[int(n) - 1 if h else 0]
def find_mark(x, field, K):
    """mark CODE: words → ('mark', the mark that is there); mark+ CODE: words → ('mark+', code, words), which must not be there. The words of `mark` are those of the sheet, or enough of them to mean one mark only"""
    m = re.fullmatch(r'mark(\+?) (\w+): *(\S.*)', field)
    if not m: raise ValueError(f'not of the form "mark CODE: words": {field!r}')
    if m[2] not in K: raise ValueError(f'the site has no mark {m[2]!r}')
    W = [w for w in re.sub(r'\s+#(?=\d)', '#', m[3]).split() if w not in ('←', '@')]; same = [y for y in x['marks'] if y[1] == m[2]]; T = lambda y: {y[0], *y[2], *y[3]}
    if not W: raise ValueError('no words given')
    if m[1]:
        I = sorted({find(x, w) for w in W}); have = [y for y in same if set(I) <= T(y)]
        if have: raise ValueError(f'this mark is there already:{show_mark(x, have[0])[6:]}')
        return ('mark+', m[2], I)
    def fits(y, w): f, h, n = w.partition('#'); return any(form_of(word(x, i, False)) == form_of(f) and (not h or word(x, i) == nth(x['cards'], i) and 0 <= i < len(x['cards']) and sum(form_of(c[0]) == form_of(f) for c in x['cards'][:i + 1]) == int(n if n.isdigit() else 0)) for i in T(y))
    c = [y for y in same if all(fits(y, w) for w in W)]; norm = lambda z: re.sub(r'\s+', ' ', nfc(z)).strip()
    if len(c) > 1: c = [y for y in c if norm(field) in (norm(show_mark(x, y)), norm(show_mark(x, y, 1)))] or c
    if len(c) != 1: raise ValueError(f'{"no" if not c else len(c)} marks {m[2]} of the section have these words' + ('' if c else f' (there: {" /".join(show_mark(x, y)[6:] for y in same) or "none"})'))
    return ('mark', c[0])
def loose(x, field):
    """what a refused line on a mark can only have meant, to see whether it was entered: ('q', code, words) = such a mark is missing, ('r', marks) = one of these is wrong; None = not to be known"""
    m = re.match(r'(?:line: )?mark(\+?)\s*(\w+)(?:#(\d+))?\s*:?\s*(.*)', field)
    if not m or m[2] not in codes(): return None
    f = [form_of(w.partition('#')[0]) for w in m[4].split() if w not in ('←', '@')]; f = [w for w in f if w in {form_of(c[0]) for c in x['cards']}]; c = [y for y in x['marks'] if y[1] == m[2]]
    if m[1]: return ('q', json.dumps([m[2], f], ensure_ascii=False)) if f else None
    if m[3]: c = c[int(m[3]) - 1:int(m[3])]
    c = [y for y in c if set(f) <= forms(x, y)] or c; return ('r', json.dumps(c)) if c else None
def forms(x, y): return {form_of(word(x, i, False)) for i in (y[0], *y[2], *y[3])}
def asked_by(f, w):
    """what an open item asks about: the points in which readers differ; a program (Morpheus, Lemming, the tables, the grammar check) asks about lemma and parse, case_role about case and member"""
    return [tuple(g) for g, _ in f[4]] if len(f) > 4 else [('w', w, j) for j in ((2, 3) if f[1].startswith('gram:case_role:') else (1, 2))]
def marks_in(t):
    """[(code, words)] of a target that is about marks; words None: not known by number"""
    y = json.loads(t[1]); return [(y[0], None if t[0] == 'q' else set(y[1]))] if t[0] in 'pq' else [(z[1], {z[0], *z[2], *z[3]}) for z in (y if t[0] == 'r' else [y])]
def touches(g, t, w, stays):
    """does the correction t change what the open item g on the word w asks about; stays: does it contradict the answer that this stays as it is (another mark on the same word does not)"""
    if g[0] == 'l': return not stays                                           # a question about a whole line: any correction in the section answers it
    if g[0] == 'w' or t[0] == 'w': return t == g
    if not stays: return any(w in I for _, I in marks_in(t))
    if g[0] in 'pq' and t[0] in 'pq' and any(I and w in I for _, I in marks_in(g)) and not any(J is None or w in J for _, J in marks_in(t)): return False     # the mark is entered without this word: for the word nothing changes
    return not (g[0] in 'pq' and t[0] == 'm') and any(c == e and (I is None or I <= J or J <= I) for c, I in marks_in(g) for e, J in marks_in(t))
def score(count, keys=None):
    """(points, number): found in full 1, in part 0.5, missed 0"""
    Q = [(q, x) for q, x in (('full', 1), ('part', .5), ('missed', 0)) for z in count[q] if keys is None or z in keys]; return sum(x for _, x in Q), len(Q)
def judge(m, planted, text):
    """the answer to a sheet, read by the rules of BRIEF.md → problems [(line, section or None, line text, why)], proposals [{k, verdict, why, word|mark|mark+ …}], open items answered, planted errors found and missed. Uses only the sheet's own record"""
    E, props, left, F, seen, on = [], [], [], {}, {}, {}; L = [(i, l.rstrip('\r').split('\t')) for i, l in enumerate(text.lstrip('\ufeff').split('\n'), 1) if l.strip()]; K = codes(); S = m['S']; got = {}
    ends = [n for n, (i, r) in enumerate(L) if r[0].strip() == 'END']
    if not ends: E.append((0, None, '', 'no END line: the answer broke off'))
    elif len(ends) > 1: E.append((L[ends[1]][0], None, 'END', 'more than one END line'))
    elif ends[0] != len(L) - 1: E.append((L[ends[0]][0], None, 'END', 'lines after END'))
    for n in ends:
        i, r = L[n]
        if len(r) != 2 + ('code' in m) or r[1].strip() != str(len(S)): E.append((i, None, '\t'.join(r), f'END must have the number of sections, {len(S)}' + ', and the code of the sheet' * ('code' in m)))
        elif 'code' in m and r[2].strip() != m['code']: E.append((i, None, '\t'.join(r), 'END has the code of another sheet: this is not an answer to this one'))
    for n, (i, r) in enumerate(L):
        if n in ends: continue
        k, line = r[0].strip(), '\t'.join(r)
        if re.fullmatch(r'F\d+', k):
            sec = m['flags'][k][0] if k in m['flags'] else None
            why = 'this number is not on the sheet' if not sec else 'answered twice' if k in F else f'{len(r)} fields instead of 3' if len(r) != 3 else f'verdict {r[1]!r}: only OK or FIX for an F-number' if r[1] not in ('OK', 'FIX') else 'no reason' if not r[2].strip() else ''
            if why: E.append((i, sec, line, why))
            if sec: F.setdefault(k, (i, r[1] if len(r) > 1 else '', line))
            continue
        if k not in S: E.append((i, None, line, 'this section is not on the sheet')); continue
        try:
            if len(r) != 7: raise ValueError(f'{len(r)} fields instead of 7')
            if r[2] not in ('FIX', 'ALT', 'ASK', 'MEANING'): raise ValueError(f'verdict {r[2]!r}')
            if not r[6].strip(): raise ValueError('no reason')
            x = S[k]; p = {'k': k, 'line': i, 'verdict': r[2], 'why': r[6], 'was': None}
            if r[1].startswith('mark'):
                if r[2] == 'MEANING': raise ValueError('MEANING is for a word')
                t = find_mark(x, r[1], K); p['mark' if t[0] == 'mark' else 'mark+'] = t[1] if t[0] == 'mark' else list(t[1:]); key = (k, json.dumps(t)); val = r[3:6]
            else:
                w = find(x, r[1]); q = f'{k}|{w}'; c = [nfc(y) for y in planted.get(q, x['cards'][w])]; new = value(c, *r[3:6]); key = (k, w); val = new; p.update(word=w, was=c, new=new)
                if r[2] in ('FIX', 'MEANING') and new == c:
                    if w not in x.get('hidden', []) or not any(y.strip() for y in r[3:6]): raise ValueError('changes nothing against the card shown')
                    on[k] = on.get(k, []) + [('w', w, j) for j in range(1, 5) if [*r[3:5], r[5], r[5]][j - 1].strip()]; continue                                     # the sheet showed no card, the reader named the one that is there: he agrees
            fix = r[2] in ('FIX', 'MEANING')
            if key in seen:
                o = seen[key]
                if fix and o['fix'] and 'word' in p and all(a == c or b == c or a == b for a, b, c in zip(new, o['new'], p['was'])): o['new'] = [b if b != c else a for a, b, c in zip(new, o['new'], p['was'])]     # two halves of one correction
                elif o['verdict'] != r[2] or o['val'] != val: raise ValueError(f'contradicts line {o["line"]} on the same word or mark')
                continue
            p.update(fix=fix, val=val); seen[key] = p; props.append(p)
        except ValueError as e:
            E.append((i, k, line, str(e))); t = loose(S[k], r[1]) if len(r) > 2 and r[2] == 'FIX' else None
            if t or 'changes nothing' not in str(e) or not any(y.strip() for y in r[3:6]): left.append({'k': k, 'verdict': 'FIX' if t else 'ASK', 'fix': bool(t), 'why': line, 'text': line, 'target': t or ('l', line)})
    for f, q in m['flags'].items():
        k, _, tok, what = q[:4]; w = tok - S[k]['start']; G = asked_by(q, w); said = F[f][1] if f in F else None; T = [t for p in seen.values() if p['fix'] and p['k'] == k for t, _ in targets(p)]; why = ''
        names = ', '.join(dict.fromkeys(FIELDS[g[2]] if g[0] == 'w' else 'line' if g[0] == 'l' else 'mark' for g in G))
        if not said: E.append((0, k, f, f'the open item {f} has no answer'))
        elif said == 'OK' and any(touches(g, t, w, True) for g in G for t in T): why = f'OK, but a FIX line changes what was asked ({names}) for the word {word(S[k], w)}'
        elif said == 'FIX' and not any(touches(g, t, w, False) for g in G for t in T + on.get(k, [])): why = f'FIX without a FIX line that changes what was asked ({names}) for the word {word(S[k], w)}'
        if why: E.append((F[f][0], k, F[f][2], why))
        if not said or why and len(q) > 4: left.append({'k': k, 'verdict': 'ASK', 'fix': False, 'why': what, 'text': what, 'target': ('l', f'{f} {what}')})      # what readers differ about is not decided by a contradiction
    miss = []; count = {'full': [], 'part': [], 'missed': []}
    for q, v in planted.items():
        k, i = q.split('|'); i = int(i); true = [nfc(y) for y in S[k]['cards'][i]]; p = seen.get((k, i)); false = [j for j in range(1, 5) if nfc(v[j]) != true[j]]
        if p: props.remove(p)
        right = [j for j in false if p and p['fix'] and p['new'][j] == true[j]]; count['full' if len(right) == len(false) else 'part' if right else 'missed'].append(q)
        if not right or any(p['new'][j] == nfc(v[j]) for j in false):       # nothing false may stay and a true value must be named
            miss.append((q, 'not reported' if not p else 'reported, but the right value was not named')); props.append({'k': k, 'line': 0, 'word': i, 'was': true, 'new': true, 'verdict': 'ASK', 'fix': False, 'why': 'a wrong card was shown here in its place and not recognised: nobody has judged the true one', 'val': []})
        if p and p['verdict'] != 'ASK':                                       # what he says beyond the planted error is about the real card
            new = [true[j] if j in false and p['new'][j] in (true[j], nfc(v[j])) or p['new'][j] == nfc(v[j]) else p['new'][j] for j in range(5)]
            if new != true: props.append(dict(p, was=true, new=new))
    wrong = m.get('key_wrong') or {}; said = {}        # places where the key itself was found wrong (take --key-wrong): no error of the reader, not counted
    for q, v in planted.items(): p = seen.get((q.split('|')[0], int(q.split('|')[1]))); said[q] = p['new'] if p and p['fix'] else [nfc(y) for y in v]
    pts = [score(count, [q])[0] for q in planted if q not in wrong]
    if m.get('accept'):
        if pts and 100 * sum(pts) < m['accept'] * len(pts): E.append((0, None, '', f'{100 * sum(pts) / len(pts):.0f} % of the planted errors ({sum(pts):g} of {len(pts)}), {m["accept"]} % are needed: the reading is not taken over. First look whether the key is right: ' + '; '.join(f'{q} (key {" · ".join(true_[1:])}, reader {" · ".join(said[q][1:])})' for q in planted if q not in wrong and score(count, [q])[0] < 1 for true_ in [S[q.split("|")[0]]["cards"][int(q.split("|")[1])]])))
    elif len(miss) * 4 > len(planted): E.append((0, None, '', f'{len(miss)} of {len(planted)} planted errors missed: the reading is not taken over'))
    bad = {e[1] for e in E if e[1]}
    return {'problems': E, 'props': props, 'left': left, 'flags': {f: F[f][1] for f in m['flags'] if f in F}, 'planted': len(planted), 'count': count, 'said': said, 'missed': miss, 'whole': not any(e[1] is None for e in E), 'good': [k for k in S if k not in bad]}
def judge_third(m, text):
    """the decisions of a third reader of December 23, 2026: D-number, YES | NO | OWN | number of the proposal taken, lemma, parse, member, reason; m['third'] = what each D-number asked"""
    A = {r[0]: r + [''] * 6 for l in text.split('\n') for r in [l.split('\t')]}; props, asked = [], collections.defaultdict(list)
    for n, q in m['third'].items():
        k, r = q[2], A[n]; x = m['S'][k]; add = lambda t, *v: asked[k].append((t, list(v)))
        if q[0] == 'card':
            c = [nfc(y) for y in x['cards'][q[3]]]; val = {'NO': ('', '', ''), 'OWN': r[2:5]}.get(r[1]) or q[4][int(r[1]) - 1][0][1:]
            try: new = value(c, *val)
            except ValueError: props.append({'k': k, 'verdict': 'ASK', 'fix': False, 'why': '\t'.join(r[:6]), 'text': '', 'target': ('l', '\t'.join(r[:6]))}); continue
            said = [None]
            for y in q[4]:
                try: said.append(value(c, *y[0][1:]))
                except ValueError: pass
            for j in range(1, 5): add(('w', q[3], j), *[y and y[j] for y in said])
            if new != c: props.append({'k': k, 'word': q[3], 'was': c, 'new': new, 'verdict': 'FIX', 'fix': True, 'why': r[5], 'val': []})
        else:
            f = re.sub(r'\s+(FIX|ALT|ASK|MEANING)\b.*', '', q[3]); T = [t for t in [loose(x, f)] if t]
            try: t = find_mark(x, f, codes()); T.append(('m', json.dumps(t[1])) if t[0] == 'mark' else ('p', json.dumps(list(t[1:]))))
            except ValueError: pass
            for t in T: add(t, 'change', None)
            own = loose(x, 'mark+ ' + r[5]) if r[1] == 'OWN' else None
            for t in ([] if r[1] == 'NO' or not T else [T[-1]] if r[1] != 'OWN' or not f.startswith('mark+') else []) + ([own] if own else []): props.append({'k': k, 'verdict': 'FIX', 'fix': True, 'why': q[3], 'text': q[3], 'target': t})
    return {'problems': [], 'props': props, 'left': [], 'asked': asked, 'whole': True, 'good': list(m['S']), 'missed': [], 'planted': 0}
# ---------- the states, from the kept answers and the data ----------
def folder(t): return os.path.join(s.SD, 'evidence', family(t), 'cards_answers')
@functools.lru_cache(None)
def kept(p):
    """a kept answer with its sheet, read again by the receiver"""
    a = p + '.ans.tsv'; g = p + '.sheet.json.gz'
    if not (os.path.exists(a) and os.path.exists(g)): return None
    m = json.loads(gzip.open(g, 'rb').read())
    if flaw(m): return None
    t = open(a, encoding='utf8').read(); j = judge_third(m, t) if 'third' in m else judge(m, m['key_cards'], t)
    if m.get('lenient') and j['whole']: j['props'] += j['left']; j['good'] = list(m['S'])
    return m, j
def targets(p):
    """what a proposal wants changed: [(target, value)]; a question (ASK) has the value None"""
    if p['verdict'] == 'ALT': return []
    ask = p['verdict'] == 'ASK'
    if 'target' in p: return [(tuple(p['target']), None if ask else 'change')]
    if 'word' in p: return [(('w', p['word'], j), None if ask else p['new'][j]) for j in range(1, 5) if ask or p['new'][j] != p['was'][j]]
    t = ('m', json.dumps(p['mark'])) if 'mark' in p else ('p', json.dumps(p['mark+'])); return [(t, None if ask else 'change')]
@functools.lru_cache(None)
def rules():
    """tools/stages/card_rules.tsv: a rule of the owner that writes one thing for a whole class of cards (πρῶτος always "superlative"). A reader who confirmed the card in its old wording confirmed all that needs reading in the sentence"""
    return [(nfc(r[0]), nfc(r[1]), re.compile(r[2]), r[3]) for r in s.rows(os.path.join(s.SD, 'card_rules.tsv'), '\t')]
def ruled(old, new, form=''):
    """is the difference between these two cards (lemma, parse) nothing but such a rule"""
    b = lambda w: ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if not unicodedata.combining(c))
    return any(nfc(old[0]) == l and nfc(new[0]) == n and x.fullmatch(old[1]) and x.fullmatch(old[1]).expand(to) == new[1] and (l == n or b(form).startswith(b(n)[:-2])) for l, n, x, to in rules())
def entered(t, v, x, shown=None):
    """stands the proposed value v now in the text x? shown: the section as the reader saw it. A rule of the owner completes a proposal made in the old wording; whoever saw the card as it is now and wants the old wording back has an objection, and that is not entered"""
    if t[0] == 'w' and nfc(x['cards'][t[1]][t[2]]) != v and t[2] in (1, 2) and shown and nfc(shown['cards'][t[1]][t[2]]) != nfc(x['cards'][t[1]][t[2]]):
        c = x['cards'][t[1]]; o = [c[1], c[2]]; o[t[2] - 1] = v; return ruled(o, c[1:3], c[0])
    if t[0] == 'w': return nfc(x['cards'][t[1]][t[2]]) == v
    if t[0] == 'm': return json.loads(t[1]) not in x['marks']
    if t[0] == 'q': c, f = json.loads(t[1]); return any(y[1] == c and set(f) <= forms(x, y) for y in x['marks'])
    if t[0] == 'r': return any(y not in x['marks'] for y in json.loads(t[1]))
    if t[0] not in 'p': return False
    c, I = json.loads(t[1]); return any(y[1] == c and set(I) <= {y[0], *y[2], *y[3]} for y in x['marks'])
def changes(a, b):
    """what differs between the state read and the state now"""
    return {('w', i, j) for i, (c, e) in enumerate(zip(a['cards'], b['cards'])) for j in range(1, 5) if nfc(c[j]) != nfc(e[j]) and not (j < 3 and ruled(c[1:3], e[1:3], e[0]))} | {('m', json.dumps(y)) for y in a['marks'] if y not in b['marks']} | {('+', json.dumps(y)) for y in b['marks'] if y not in a['marks']}
def explains(t, c, x):
    """does the entered proposal t account for the change c"""
    if t == c: return True
    if t[0] == 'r': return any(explains(('m', json.dumps(y)), c, x) for y in json.loads(t[1]))
    if c[0] != '+' or t[0] not in 'pq': return False                   # a mark taken away explains no new mark: that one nobody has read
    y, o = json.loads(c[1]), json.loads(t[1]); T = {y[0], *y[2], *y[3]}
    if t[0] == 'q': return y[1] == o[0] and set(o[1]) <= forms(x, y)
    return y[1] == o[0] and set(o[1]) <= T
def settle(now, rd, new=()):
    """the state of one section. rd: [{role, id, sha, form, x (the section as shown), props, asked: {target: [values]}}] in the order in which they were made, new: open items of the programs that no reader was given.
    A decision of a third reader covers what he was asked, and what was proposed before it. Whoever proposes the same later, or a value he was not shown, has brought something new: it is open until somebody is asked about it after that. A mark that he refused and that was entered all the same is open too"""
    same = lambda r: ([c[0] for c in r['x']['cards']] == [c[0] for c in now['cards']]) and (r['form'] != 2 or all(r['x'][y] == now[y] for y in ('greek', 'before', 'after'))); ex = lambda t, c: explains(t, c, now)
    rd = [dict(r, n=n, t=[(t, v) for p in r['props'] for t, v in targets(p)], ch=changes(r['x'], now)) for n, r in enumerate(rd) if same(r)]; R12 = [r for r in rd if r['role'] != 'third']; R3 = [r for r in rd if r['role'] == 'third']
    if not R12: return {'state': None, 'why': [], 'ask': [], 'readings': []}
    done = {id(r): [t for t, v in r['t'] if v is not None and entered(t, v, now, r['x'])] for r in rd}; decided = {t: r for r in R3 for t in r['asked']}       # the last decision holds
    after = lambda r, t: t in decided and decided[t]['n'] >= r['n']; again = lambda r, t: t in decided and decided[t]['n'] < r['n']
    settled = lambda r, t, v: after(r, t) and (v in decided[t]['asked'][t] or (t, v) in decided[t]['t']); ok3 = lambda c: c in decided or any(ex(t, c) for t in decided)
    ask, pend = [], []
    for r in R12:
        for t, v in r['t']:
            if settled(r, t, v) or v is not None and entered(t, v, now, r['x']): continue
            (ask if v is None or again(r, t) or len(R12) > 1 and any((t, v) not in o['t'] for o in R12) else pend).append((t, v))
        ask += [(c, 'now') for c in r['ch'] if not ok3(c) and not any(ex(t, c) for q in rd for t in done[id(q)])]                                      # nobody proposed what stands there now
    for r in R3:
        for t, v in r['t']:
            if decided.get(t) is not r and settled(r, t, v) or v is not None and entered(t, v, now, r['x']): continue
            (ask if v is None or t in decided and decided[t] is not r else pend).append((t, v))
        ask += [(t, 'now') for t in r['asked'] if decided[t] is r and t in r['ch'] and t not in done[id(r)]]                                          # decided "stays" or another value, but it was changed
        for t in r['asked']:                                                                                                                       # he refused a missing mark, and it was entered: his word is against what stands, until a later one sees it
            if decided[t] is not r or t[0] not in 'pq' or t in done[id(r)]: continue
            ask += [(c, 'now') for c in r['ch'] if c[0] == '+' and ex(t, c) and not (c in decided and decided[c]['n'] > r['n']) and not any(ex(q, c) for o in R3 if o['n'] >= r['n'] for q in done[id(o)])]
    own = lambda r: all(any(ex(t, c) for t in done[id(r)]) or ok3(c) for c in r['ch'])
    two = any(a['role'] == 'first' and b['role'] == 'second' and a['id'].casefold() != b['id'].casefold() and a['sha'] != b['sha'] and own(a) and own(b) for a in R12 for b in R12)
    differ = [(c, 'now') for r in R12 for c in r['ch'] if len({o['role'] for o in R12}) > 1 and not ok3(c) and not any(ex(t, c) for t in done[id(r)])]  # entered, but another reader did not ask for it
    name = lambda t: f'{word(now, t[1])} {FIELDS[t[2]]}' if t[0] == 'w' else {'m': 'mark ', 'p': 'mark+ ', '+': 'new mark ', 'q': 'mark+ ', 'r': 'mark ', 'l': 'line '}[t[0]] + t[1]
    why = [f'{name(t)}: ' + ('question' if v is None else 'changed otherwise than proposed' if v == 'now' else f'proposed {v}') for t, v in dict.fromkeys(ask + pend)] + [f'new item of a program: {i}' for i in new]
    return {'state': 'open' if ask or new else 'read' if pend else 'confirmed' if two else 'corrected', 'why': why, 'ask': list(dict.fromkeys(ask + differ)), 'pend': list(dict.fromkeys(pend)), 'readings': rd}
def deferred(t, X):
    """tools/stages/card_deferred.tsv: text, section, word, what is not decided, where it waits: a question that is settled for the whole site at one time. Until then the section is open, whatever the readers answered: "it stays for now" is no judgement that the card is right"""
    out = collections.defaultdict(list)
    for r in s.rows(os.path.join(s.SD, 'card_deferred.tsv'), '\t'):
        if r[0] != t: continue
        if len(r) != 5 or r[1] not in X or not any(word(X[r[1]], i) == r[2] for i in range(len(X[r[1]]['cards']))): sys.exit(f'card_deferred.tsv: no such word: {" ".join(r[:3])}')
        out[r[1]].append(f'put off: {r[2]}: {r[3]} ({r[4]})')
    return out
def evaluate(t, d, pending=False):
    """{section: state, reasons, readings that still hold, questions for a third reader}"""
    X = state(d); rd, given, bad = collections.defaultdict(list), collections.defaultdict(set), collections.defaultdict(list); old = old_proof(t, d); rows = [r for r in s.rows(ledger(t), '\t') if r[0] == t]; was = {r[1] for r in rows}
    for r in rows:
        if len(r) != 13: continue
        p = os.path.join(folder(t), r[11]); K = kept(p); k = r[1]
        if not K or sha(p + '.ans.tsv')[:12] != r[12] or k not in K[1]['good'] or not K[1]['whole'] or K[0]['kind'] == 'trial' or K[0].get('role', r[7]) != r[7] or shash(K[0]['S'][k], K[0]['form']) != r[9]: bad[k].append(f'line without its proof: {r[11]}'); continue
        m, j = K; asked = collections.defaultdict(list)
        for f in m['flags'].values():
            if f[0] != k: continue
            given[k].add(f[1])
            for g, v in (f[4] if len(f) > 4 else []): asked[tuple(g)].append(v)
        for g, v in j['asked'].get(k, []) if 'asked' in j else []: asked[g] += v
        for q in [m['doubts'][k]] if k in m.get('doubts', {}) else []: j = dict(j, props=j['props'] + [{'k': k, 'verdict': 'ASK', 'fix': False, 'why': q, 'text': q, 'target': ('l', q)}])
        rd[k].append({'role': r[7], 'id': r[8], 'sha': r[12], 'form': m['form'], 'x': m['S'][k], 'props': [p for p in j['props'] if p['k'] == k], 'asked': asked})
    fl = collections.defaultdict(list)
    if rd:
        for f in flags(t, d): fl[f[0]].append(f[1])
    out = {}; off = deferred(t, X)
    for k, x in X.items():
        new = [i for i in fl[k] if i not in given[k]]; e = settle(x, rd[k], new) if rd[k] else {'state': None, 'why': [], 'ask': [], 'readings': []}; e['new'] = new; e['why'] += bad[k]; e['ask'] = e['ask'] + (e.get('pend', []) if pending else [])
        if not e['state']: e['state'] = 'old proof' if k in old else 'changed since' if k in was else 'not read'
        if k in off: e['state'] = 'open' if e['state'] in ('confirmed', 'corrected', 'read') else e['state']; e['why'] += off[k]
        by = {}; A = []
        for g, v in e['ask']: by.setdefault(g[1] if g[0] == 'w' else g, []).append((g, v))
        for g, l in sorted(by.items(), key=str):                               # one question for a word, whatever the number of fields and of readers
            o = None if isinstance(g, int) or g[0] == 'l' else json.loads(g[1]); say = []
            w = g if isinstance(g, int) else 0 if g[0] == 'l' else o[1][0] if g[0] == 'p' else o[0] if g[0] in 'm+' else o[0][0] if g[0] == 'r' else next((i for i, c in enumerate(x['cards']) if form_of(c[0]) in o[1]), 0)
            for r in e['readings']:
                for p in r['props']:
                    if any(explains(t_, c_, x) for t_, _ in targets(p) for c_, _ in l):
                        say.append(('question: ' + p['why'] if p['verdict'] == 'ASK' else p['text']).replace('\t', ' ') if p['verdict'] == 'ASK' or 'target' in p else ', '.join(f'{FIELDS[t_[2]]} {v_}' for t_, v_ in targets(p)) if 'word' in p else ('wrong mark?' + show_mark(x, p['mark'])[6:] if 'mark' in p else f'missing mark? {p["mark+"][0]}: ' + ' '.join(word(x, i) for i in p['mark+'][1])))
            l += [z for r in e['readings'] for p in r['props'] for z in targets(p) if z not in l and any(z[0] == g_ for g_, _ in l)]
            if any(v_ == 'now' for _, v_ in l): say.append('entered since, not proposed by every reader: ' + ', '.join(sorted({f'{FIELDS[c_[2]]} {x["cards"][c_[1]][c_[2]] or "none"}' if c_[0] == 'w' else ('new mark' if c_[0] == '+' else 'removed: mark') + show_mark(x, json.loads(c_[1]))[6:] for c_, v_ in l if v_ == 'now' and c_[0] in 'wm+'})))
            A.append([f'read:{t}:{k}:{s.h(json.dumps(l, ensure_ascii=False))}', x['start'] + w, 'readers differ or ask: ' + ' | '.join(sorted(set(say))), l])
        e['ask'] = A; out[k] = e
    return out
# ---------- taking over ----------
def tally(c): return f'planted {sum(map(len, c.values()))}: found in full {len(c["full"])}, in part {len(c["part"])}, missed {len(c["missed"])}'
def recount(m, j, now):
    """the planted errors of one answer against the card as it stands now, where the word is unchanged: since the sheet was made other readers have judged these cards, and where they corrected a field the key had taken from the old card, the key was wrong, not the reader.
    → {section|index: (points or None = the planted card was right, so there was no error; the fields in which the key was wrong)}"""
    out = {}; plain = lambda y: re.sub(r' \((?:dualis|superlative)\)', '', y)
    for q, v in m['key_cards'].items():
        k, i = q.split('|'); i = int(i); key = [nfc(y) for y in m['S'][k]['cards'][i]]; c = now.get(k); new = [nfc(y) for y in c[i]] if c and len(c) == len(m['S'][k]['cards']) and nfc(c[i][0]) == key[0] else key
        F = [f for f in range(1, 5) if nfc(v[f]) != key[f]]; real = [f for f in F if nfc(v[f]) != new[f]]; right = [f for f in real if plain(j['said'][q][f]) == plain(new[f])]
        out[q] = (None if not real else 1 if len(right) == len(real) else .5 if right else 0, [f for f in F if new[f] != key[f]])
    return out
def planted(work=None, each=False):
    """the planted errors of the kept answers, judged once more; nothing is read again and nothing written. Accepted sheets (cards_answers/) and refused ones (cards_refused/) apart; first by the key as it was made before the reading: only this score is independent;
    then by the key revised since (recount): some of the corrections go back to these very readers, so this one is not. Neither is the accuracy of the corpus. Both keys, error by error: tools/stages/evidence/control_keys_2026-12-24.tsv"""
    D = {}
    def now(t):
        if t not in D: d = load(t); D[t] = {k: cards(d, a, b) for k, _, a, b in sections(d)}
        return D[t]
    for kind, sub in (('accepted', 'cards_answers'), ('refused', 'cards_refused')):
        A = collections.defaultdict(lambda: {'full': [], 'part': [], 'missed': []}); n = collections.Counter(); B = collections.defaultdict(collections.Counter); fld = collections.Counter(); low = []; low0 = 0
        for p in sorted(glob.glob(os.path.join(s.SD, 'evidence', '*', sub, '*.ans.tsv*'))):
            w = p.split(os.sep)[-3]
            if work and w != work: continue
            K = kept(p[:p.index('.ans.tsv')])
            if not K or not K[1].get('planted'): n['sheets without planted errors'] += 1; continue
            m, j = K; n['sheets with planted errors'] += 1; R = recount(m, j, now(m['text'])); c = j['count']; low0 += 100 * score(c)[0] < ACCEPT * score(c)[1]
            for k in (w, 'role ' + m.get('role', '?'), 'all'):
                for x in c: A[k][x] += c[x]
                for pt, bad in R.values(): B[k][{None: 'no error', 1: 'full', .5: 'part', 0: 'missed'}[pt]] += 1; B[k]['key wrong'] += bool(bad)
            for pt, bad in R.values(): fld.update(FIELDS[f] for f in bad)
            pts = [pt for pt, _ in R.values() if pt is not None]
            if pts and 100 * sum(pts) < ACCEPT * len(pts): low.append((os.path.basename(p)[:p.index('.ans.tsv') - len(os.path.dirname(p)) - 1], sum(pts), len(pts), [(q, x) for q, x in R.items() if x[0] in (0, .5)], j))
        if not n['sheets with planted errors']: print(f'== {kind} sheets: none kept'); continue
        print(f'== {kind} sheets: {n["sheets with planted errors"]} with planted errors, {n["sheets without planted errors"]} without')
        order = lambda k: (k == 'all', k.startswith('role'), k)
        for k in sorted(A, key=order): pt, t = score(A[k]); b = B[k]; t2 = b['full'] + b['part'] + b['missed']; print(f'{k:16} {tally(A[k])}, score {100 * pt / t:.1f} % by the original key (independent); NOT independent, by the key revised after the readings: {t2} errors, {b["full"]}/{b["part"]}/{b["missed"]}, score {100 * (b["full"] + b["part"] / 2) / max(t2, 1):.1f} % (key wrong in {b["key wrong"]} places, {b["no error"]} of them no error at all)')
        print(f'fields in which the key was wrong: {dict(fld)}; sheets under {ACCEPT} %: {low0} by the key as it was, {len(low)} with the key checked')
        for name, a, b, Q, j in low:
            print(f'  {name}: {a:g} of {b}')
            if each: [print(f'     {q}: {x[0]}: said {" · ".join(j["said"][q][1:])}') for q, x in Q]
def report(name, j, all_=False):
    for i, k, l, w in j['problems'][:None if all_ else 40]: print(f'  REFUSED {name}' + (f' line {i}' if i else '') + (f' [{k}]' if k and not l.startswith(k) else '') + f': {w}' + (f'   {l[:150]!r}' if l else ''))
    for q, w in j['missed']: print(f'  planted error missed: {q}: {w}')
def record(m, planted, j, ans, role, by, rid, name, note=''):
    """the answer and its sheet into the evidence, a line for each section it proves; refuses a second reading that is not independent"""
    if by not in READERS or role not in ROLES or not re.fullmatch(r'[\w:-]+', rid or ''): sys.exit(f'needed: --by {"|".join(READERS)}, --role {"|".join(ROLES)}, --id NAME (letters, digits, -)')
    with store.lock(ledger(m['text'])): return record_locked(m, planted, j, ans, role, by, rid, name, note)       # several readers finish at once: what is there is read, judged and written by one at a time
def record_locked(m, planted, j, ans, role, by, rid, name, note):
    t = m['text']; p = ledger(t); H = sha(ans)[:12]; good = list(m['S']) if m.get('lenient') and j['whole'] else j['good']; old = [r for r in s.rows(p, '\t')]; mine = [r for r in old if len(r) == 13 and r[0] == t and r[1] in good]
    if any(r[12] == H for r in mine): sys.exit('this very answer is in the ledger already')
    if 'code' in m and any(json.loads(gzip.open(g, 'rb').read()).get('code') == m['code'] for r in {x[11] for x in mine} for g in [os.path.join(folder(t), r + '.sheet.json.gz')] if os.path.exists(g)): sys.exit('this sheet has been answered already: another reader needs a sheet of his own (pack --role second); a copy is no second reading')
    if any(r[8].casefold() == rid.casefold() and r[7] != role for r in mine): sys.exit(f'{rid} has read these sections in another role: not an independent reading')
    no = [k for k in good if role != 'first' and not any(r[1] == k and r[7] == 'first' for r in mine)]; good = [k for k in good if k not in no]
    if no: print(f'  {len(no)} sections have no first reading: a {role} one is not recorded for them')
    if not good: sys.exit('no section to credit')
    n = f'{name}.{role}.{rid.replace(":", "-")}.{H[:8]}'; f = os.path.join(folder(t), n); os.makedirs(folder(t), exist_ok=True); c = collections.Counter(x['k'] for x in j['props'] if x['fix']); day = datetime.date.today().isoformat()
    open(f + '.ans.tsv', 'wb').write(raw(ans)); open(f + '.sheet.json.gz', 'wb').write(gzip.compress(json.dumps(dict(m, key_cards=planted), ensure_ascii=False).encode(), mtime=0))
    new = [[t, k, str(len(m['S'][k]['cards'])), str(c[k]), by, day, m['sections'][k]['cards'], role, rid, m['sections'][k]['state'], m['sections'][k]['items'], n, H] for k in good]
    store.put(p, HEAD + ''.join(dict.fromkeys(l + '\n' for l in [*(open(p, encoding='utf8').read().split('\n') if os.path.exists(p) else []), note] if l.startswith('#') and not l.startswith('#file\t'))) + ''.join('\t'.join(r) + '\n' for r in old + new)); return len(new)
def key_of(m, d_, path=None):
    """the planted errors the sheet was made with, from the file it was made with"""
    if not m['key']:
        if path: sys.exit('the sheet was made without a key')
        return {}
    p = path or m['key']['path']
    if not os.path.exists(p): sys.exit(f'the sheet was made with a key that is not there: {p} (--key PATH if it was moved)')
    if sha(p) != m['key']['sha']: sys.exit(f'{p} is not the key the sheet was made with')
    return {q: v for q, v in read_key(p, m['text'], m['S'] if m['kind'] == 'trial' else dict(state(load(m['text'])), **m['S'])).items() if q.split('|')[0] in m['S']}
def take(d_, sheet, ans, by, role, rid, key=None, wrong=None):
    f = os.path.join(d_, sheet); m = json.load(open(f + '.meta.json', encoding='utf8'))
    if m.get('form') != 2: sys.exit('a sheet of the older form: card_read.py replay')
    if sha(f + '.txt') != m['sheet'] or any(shash(m['S'][k]) != h['state'] for k, h in m['sections'].items()): sys.exit('the sheet or its .meta.json was changed after it was made')
    if flaw(m, role): sys.exit(flaw(m, role))
    if not m.get('seal') or not m.get('code'): sys.exit('a sheet without seal or code (made before the review of December 23, 2026, or changed): pack it again')
    t = m['text']; trial = m['kind'] == 'trial'; X = {} if trial else state(load(t)); bad = [] if trial else [k for k, h in m['sections'].items() if k not in X or shash(X[k]) != h['state']]
    if bad: sys.exit(f'text, cards or marks changed since the sheet was made: {bad[:5]}')
    try: text = open(ans, encoding='utf8').read()
    except UnicodeDecodeError: sys.exit('refused: the answer is not UTF-8')
    P = key_of(m, d_, key)
    if wrong:
        W = {r[0]: r[1] for r in s.rows(wrong, '\t') if len(r) > 1 and r[1].strip()}
        if not W or set(W) - set(P): sys.exit(f'--key-wrong: lines section|index TAB reason and source, for planted errors of this sheet; not so: {sorted(set(W) - set(P))[:4]}')
        m['key_wrong'] = W
    j = judge(m, P, text); report(sheet, j)
    if len(P) != m['planted']: sys.exit('the key does not have the planted errors of the sheet')
    print(f'{sheet} ({m["kind"]}): {len(m["S"])} sections; {tally(j["count"])}; findings {dict(collections.Counter(p["verdict"] for p in j["props"]))}; open items {len(j["flags"])} of {len(m["flags"])}; lines refused {len(j["problems"])}')
    if trial: print('trial: nothing recorded'); sys.exit(1 if j['problems'] else 0)
    if j['problems']: sys.exit('refused: nothing was written')
    n = record(m, P, j, ans, role, by, rid, sheet); L = {f: l.split('\t') for l in open(ans, encoding='utf8').read().split('\n') for f in [l.split('\t')[0]]}
    row = lambda p: [t, p['k'], word(m['S'][p['k']], p['word']) if 'word' in p else show_mark(m['S'][p['k']], p['mark'])[2:] if 'mark' in p else f'mark+ {p["mark+"][0]}: ' + ' '.join(word(m['S'][p['k']], i) for i in p['mark+'][1])]
    out = [row(p) + ([str(m['S'][p['k']]['start'] + p['word']), *p['was'][1:3], p['was'][3] + p['was'][4], p['verdict'], *(b if b != a else '' for a, b in zip(p['was'][1:3], p['new'][1:3])), ''.join(b for a, b in zip(p['was'][3:], p['new'][3:]) if a != b)] if 'word' in p else ['', '', '', '', p['verdict'], *p['val']]) + [p['why']] for p in j['props'] if p['line']]
    open(f'{f}.{rid}.found.tsv', 'w', encoding='utf8').write(''.join('\t'.join(x) + '\n' for x in out)); open(f'{f}.{rid}.flags.tsv', 'w', encoding='utf8').write(''.join('\t'.join([m['flags'][g][1], *L[g][1:]]) + '\n' for g in m['flags']))
    print(f'recorded: {n} sections, {role} reading by {rid}' + (f'; open for the word of a missed planted error: {len(j["missed"])}' if j['missed'] else ''))
def old_sheet(meta, txt, d, key, at):
    """a sheet from before December 23, 2026 as a record of today: its .meta.json has hashes of the cards only; Greek, cards and marks come from the data of that time, and every word of the sheet is compared with them"""
    m = json.load(open(meta, encoding='utf8')); X = state(d); t = m['text']; K = json.load(open(key, encoding='utf8')) if key else {}; bad = [k for k, h in m['sections'].items() if k not in X or s.h(json.dumps(X[k]['cards'], ensure_ascii=False)) != h]
    if bad: raise ValueError(f'{len(bad)} of {len(m["sections"])} sections had other cards at {at}')
    T = {b.split('\n', 1)[0].strip(): b.split('\n')[1:] for b in re.split(r'(?m)^## ', raw(txt).decode())[1:]}; planted, fl = {}, {}
    X = {k: dict(x, hidden=[]) for k, x in X.items()}
    if list(T) != list(m['sections']): raise ValueError('sheet and .meta.json have other sections')
    for k, L in T.items():
        x = X[k]; W = re.findall(r'[^\s‹]+(?:‹[^›]*›)?', L[0]); bare = lambda c: c[0] + (f'‹+{c[4]}›' if c[4] else ''); marks = [l for l in L if l.startswith('  mark ')]
        if len(W) != len(x['cards']): raise ValueError(f'{k}: the sheet has {len(W)} words, the data {len(x["cards"])}')
        for i, (w, c) in enumerate(zip(W, x['cards'])):
            v = K.get(f'{t}|{k}|{i}'); ok = lambda c: w == show(c) or c[0] in BARE and w == bare(c)
            if v and ok(v) and not ok(c): planted[f'{k}|{i}'] = v
            elif ok(c) and w != show(c): x['hidden'].append(i)               # sheets of the first form showed a frequent word bare whatever its class
            elif not ok(c): raise ValueError(f'{k}: the sheet shows {w}, the data have {show(c)}: a planted error of another key?')
        if marks != [show_mark(x, y, 1) for y in x['marks']]: raise ValueError(f'{k}: the sheet has other syntax marks than the data')
        for l in L:
            z = re.match(r'  (F\d+) \S+: (.*)', l)
            if z: fl[z[1]] = [k, *m['flags'][z[1]], z[2]]
    if set(fl) != set(m['flags']): raise ValueError('sheet and .meta.json have other open items')
    return {'form': 1, 'kind': 'with planted errors' if planted else 'plain', 'text': t, 'commit': at, 'key': {'path': os.path.abspath(key), 'sha': sha(key)} if planted else None, 'planted': len(planted), 'flags': fl, 'S': {k: X[k] for k in T}, 'sheet': sha(txt),
            'sections': {k: {'cards': m['sections'][k], 'state': shash(X[k], 1), 'items': s.h(json.dumps([f[1:] for f in fl.values() if f[0] == k], ensure_ascii=False))} for k in T}}, planted
def replay(paths, sheets, at, key, role, partly, by, rid):
    A = sorted({f for p in paths for f in (glob.glob(os.path.join(p, '**', '*.ans.tsv'), recursive=True) if os.path.isdir(p) else [p])}); D = {}; tot = collections.Counter(); why = collections.Counter(); C = {}
    if not A: sys.exit('no answers (*.ans.tsv)')
    for a in A:
        n = os.path.basename(a)[:-8]; here = os.path.dirname(a); name = os.path.join(os.path.basename(here), n); txt = os.path.join(here, n + '.txt'); j = None; tot['answers'] += 1
        try:
            mm = [os.path.join(x, n + '.meta.json') for x in [here, *sheets] if os.path.exists(os.path.join(x, n + '.meta.json')) and os.path.exists(os.path.join(x, n + '.txt')) and (not os.path.exists(txt) or sha(os.path.join(x, n + '.txt')) == sha(txt))]
            if not mm: raise ValueError('no .meta.json of this very sheet (--sheets DIR)')
            f = mm[0][:-10]; m = json.load(open(mm[0], encoding='utf8')); t = m['text']; c = at or (m.get('commit') if m.get('form') == 2 else None)
            if m.get('form') == 2:
                if sha(f + '.txt') != m['sheet'] or any(shash(m['S'][k]) != h['state'] for k, h in m['sections'].items()): raise ValueError('the sheet or its .meta.json was changed after it was made')
                if flaw(m, role): raise ValueError(flaw(m, role))
                if role and not (m.get('seal') and m.get('code')): raise ValueError('a sheet without seal or code (made before the review of December 23, 2026, or changed) is not recorded: pack it again')
                P = key_of(m, here, key)
            else:
                if not at: raise ValueError('a sheet of the older form needs --at COMMIT')
                if (t, at) not in D:
                    g = s.git('show', f'{at}:data/{t}.json')
                    if g.returncode: sys.exit(g.stderr.strip())
                    D[t, at] = json.loads(g.stdout)
                k = key or (f[:-len(n)] + 'KEY.json' if os.path.exists(f[:-len(n)] + 'KEY.json') else None); m, P = C[f] if f in C else C.setdefault(f, old_sheet(mm[0], f + '.txt', D[t, at], k, at))
            j = judge(m, P, open(a, encoding='utf8').read()); m = dict(m, lenient=True) if partly else m
        except (ValueError, KeyError, UnicodeDecodeError) as e: print(f'{name}: REFUSED: {e}'); tot['refused'] += 1; continue
        ok = not j['problems']; tot['accepted' if ok else 'refused'] += 1; tot['sections'] += len(m['S']); g = j['good'] if j['whole'] else []; tot['sections clean'] += len(g); tot['lines refused'] += len(j['problems'])
        for x in j['problems']: why[re.sub(r"'.*?'|\"[^\"]*\"|\d+|\(there:.*|(?<=already:).*|(?<=for the word ).*", '…', x[3])] += 1
        print(f'{name}: {"accepted" if ok else "REFUSED"}; sections {len(m["S"])}, without a refused line or a missed planted error {len(g)}; {tally(j["count"])}; {dict(collections.Counter(p["verdict"] for p in j["props"]))}; open items {len(j["flags"])} of {len(m["flags"])}; lines refused {len(j["problems"])}'); report(name, j, True)
        if role and (ok or partly and j['whole']):
            if m['kind'] == 'trial': print('  trial: not recorded'); continue
            print(f'  recorded: {record(m, P, j, a, role, by, rid or os.path.basename(here), n)} sections')
    print('total:', ', '.join(f'{k} {v}' for k, v in tot.items()))
    for w, n in why.most_common(): print(f'{n:6} {w}')
NOTE = '# Readers named file:… : answers of December 23, 2026 found again and linked afterwards (card_read.py import). Proved: separate answer files with different text, their hashes, and the sheets. Not provable any more: which agents wrote them (the logs of the sessions are gone).'
def import_(index, at, doubts):
    """the answers of the reading of the Anabasis: every file by its hash, the sheet compared with the data of that commit, the decisions of the third readers"""
    B = os.path.dirname(os.path.abspath(index)); I = [r for r in s.rows(index, '\t')]; at_ = lambda r: os.path.join(B, r[0]); bad = [r[0] for r in I if not os.path.exists(at_(r)) or sha(at_(r)) != r[3]]; C, D, S_ = {}, {}, {}; tot = collections.Counter()
    if bad: sys.exit(f'{len(bad)} files are missing or are not those of the list: {bad[:4]}')
    look = collections.defaultdict(dict)
    for r in s.rows(doubts, '\t') if doubts else []:
        if r[3] in ('CHECK', 'RECOVERED'): look[r[0]][r[1]] = r[-1]
    def dat(t):
        if t not in D:
            g = s.git('show', f'{at}:data/{t}.json')
            if g.returncode: sys.exit(g.stderr.strip())
            D[t] = json.loads(g.stdout); S_[t] = state(D[t])
        return D[t]
    key = next((at_(r) for r in I if r[4] == 'planted errors of the trial'), None); role = lambda r: {'first reader': 'first', 'second reader': 'second'}.get(r[4]) or ('first' if r[4].startswith('trial reader') and not any(x[4].startswith('trial reader') and x[5] == r[5] for x in I[:I.index(r)]) else 'second' if r[4].startswith('trial reader') else None)
    todo = sorted([(role(r), r) for r in I if r[0].startswith('cards/answers/') and role(r)], key=lambda x: x[0])
    for ro, r in todo:
        n = r[5]; f = [at_(x) for x in I if x[5] == n and x[0].startswith('cards/sheets/')]; t = n.rsplit('.', 1)[0]
        if n not in C: C[n] = old_sheet(next(x for x in f if '.meta.json' in x), next(x for x in f if '.txt' in x), dat(t), key, at)
        m, P = C[n]; m = dict(m, lenient=True, doubts={k: v for k, v in look[t].items() if k in m['S']}); j = judge(m, P, raw(at_(r)).decode())
        if not j['whole']: print(f'{r[0]}: REFUSED'); report(n, j, True); tot['refused'] += 1; continue
        tot[f'{ro}: sections'] += record(m, P, j, at_(r), ro, 'agent', 'file:' + os.path.basename(os.path.dirname(r[0])), n, NOTE); tot['answers'] += 1; tot['refused lines kept as questions or matched with the data'] += len(j['left'])
    for r in (r for r in I if r[4] == 'answer of the third reader'):
        K = json.load(open(at_(r).replace('.ans.tsv', '.key.json'), encoding='utf8')); L = raw(at_(r)).decode().rstrip('\n').split('\n')
        if L[-1] != f'END\t{len(K)}' or [l.split('\t')[0] for l in L[:-1]] != list(K): print(f'{r[0]}: REFUSED: not one line for each question'); tot['refused'] += 1; continue
        for t in sorted({q[5 if q[0] == 'card' else -1].rsplit('.', 1)[0] for q in K.values()}):
            Q = {n: q for n, q in K.items() if q[-1].rsplit('.', 1)[0] == t}; dat(t); m = {'form': 3, 'kind': 'plain', 'text': t, 'commit': at, 'key': None, 'planted': 0, 'flags': {}, 'third': Q, 'S': {k: S_[t][k] for k in dict.fromkeys(q[2] for q in Q.values())}}
            m['sections'] = {k: {'cards': s.h(json.dumps(x['cards'], ensure_ascii=False)), 'state': shash(x, 1), 'items': s.h(json.dumps([q for q in Q.values() if q[2] == k], ensure_ascii=False))} for k, x in m['S'].items()}
            tot['third: sections'] += record(m, {}, judge_third(m, raw(at_(r)).decode()), at_(r), 'third', 'agent', 'file:' + r[5], f'{t}.{r[5]}', NOTE); tot['decisions of third readers'] += len(Q)
    print('imported:', ', '.join(f'{k} {v}' for k, v in tot.items()))
def coverage(works, lst=False):
    print(f'{"sections":14}' + ''.join(f'{x:>14}' for x in STATES) + '      words of the confirmed / of all')
    for w in works:
        n = collections.Counter(); W = collections.Counter(); plain = 0
        for _, t, d in s.parts(w):
            size = {k: b - a for k, _, a, b in sections(d)}
            for k, e in evaluate(t, d).items():
                n[e['state']] += 1; W[e['state']] += size[k]; plain += any(r['form'] != 2 for r in e['readings'])
                if lst and e['state'] != 'confirmed': print(f'{t}\t{k}\t{e["state"]}\t' + ' · '.join(e['why']))
        print(f'{w:14}' + ''.join(f'{n[x]:14}' for x in STATES) + f'{W["confirmed"]:12} / {sum(W.values())}')
        if n['old proof']: print(f'{"":14}old proof: {n["old proof"]} sections, {W["old proof"]} words: first and second reading claimed, answers not linked; the hash covers the cards only, not punctuation, marks and open items')
        if plain: print(f'{"":14}{plain} sections have a reading on a sheet of the older form (without punctuation)')
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda n, v=None: a[a.index(n) + 1] if n in a[:-1] else v; free = [x for i, x in enumerate(a) if not x.startswith('--') and (not i or a[i - 1] not in ('--words', '--key', '--role', '--by', '--id', '--sheets', '--at', '--record', '--key-wrong', '--doubts'))]
    if not a: sys.exit(__doc__)
    if '--role' in a and opt('--role') not in ROLES or '--record' in a and opt('--record') not in ROLES: sys.exit('role: ' + ', '.join(ROLES))
    if '--key' in a and not os.path.exists(opt('--key') or ''): sys.exit(f'no such key: {opt("--key")}')
    if a[0] == 'coverage': coverage(free[1:] or list(s.works()), '--list' in a)
    elif a[0] == 'pack': reports(free[2]); pack(free[1], free[2], int(opt('--words', 1900)), opt('--key'), opt('--role', 'first'), '--trial' in a, '--old' in a, '--pending' in a)
    elif a[0] == 'planted': planted(free[1] if len(free) > 1 else None, '--each' in a)
    elif a[0] == 'take': take(free[1], free[2], free[3], opt('--by'), opt('--role', 'first'), opt('--id'), opt('--key'), opt('--key-wrong'))
    elif a[0] == 'replay': replay(free[1:], [x for x in (opt('--sheets') or '').split(',') if x], opt('--at'), opt('--key'), opt('--record'), '--partly' in a, opt('--by', 'agent'), opt('--id'))
    elif a[0] == 'import' and opt('--at'): import_(free[1], opt('--at'), opt('--doubts'))
    else: sys.exit(__doc__)
