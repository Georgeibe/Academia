#!/usr/bin/env python3
"""Register of the infinitives (tools/infinitives.tsv): every infinitive of the finished books has one line, so none can lack a mark unnoticed.
Which books are finished stands apart from it, in tools/stages/infinitives_books.tsv, with the answer files of the readers and their hashes: a book that vanishes from the register, a changed answer file, or a reader column that is not the saved answer, is an error.
marks     what stands in data[...]['C'] on this word: aci, nci, an_inf, art_inf, hoste_inf, prin
function  S subject (or predicate infinitive) of an impersonal verb or expression (Smyth 1984-85, Goodwin 1879 §259) · C complement or object of a verb of will, power, effort, command (Smyth 1989-2000, Goodwin §260.1) ·
          O indirect discourse (Smyth 2016-22, Goodwin §260.2) · F purpose (Smyth 2008-10, Goodwin §265) · E with an adjective, adverb or noun (Smyth 2001-07, Goodwin §261) · A articular · R result · T with πρίν · B absolute (Smyth 2012) · · not asked
subject   acc its own, in the accusative · accp left out, an accusative predicate or participle shows it (Smyth 1978, 1980): marked aci like acc, the page adds "subject understood" (tools/infinitives.py writes the list into data[...]['CP']) · nom personal construction · nomp a nominative predicate shows it · same that of the governing verb, understood ·
          an open place keeps the code of the reading its readers prefer · obj / dat / gen a word of the governing clause · ctx another, from the context · gnr people in general · imp none: impersonal, or a clause or infinitive · - none
status    marked before · added (from this reading; the mark itself comes from tools/mark_fixes.tsv) · no mark (read, none of the six) · taken out (a mark that stood before was wrong; the drop line is in mark_fixes.tsv) · open (the Greek allows two
          readings; no mark was put)
Rules (EDITORIAL.md §15, rule 14): aci only with a subject of its own, expressed in the accusative or shown by an agreeing accusative; an accusative that is the object of the infinitive or of the governing verb makes none.
reader1, reader2, third: mark, function, subject, ? = not sure, as answered (tools/stages/infinitives_1/ and so on; an item there is TEXT.SECTION.WORD, the word counted in its section; in the first two folders the bare number of the book of the Anabasis stands for the text)
usage: infinitives.py [--check]   problems, exit 1 · --write   put CP into the data · --stats   the numbers · --unmarked   list of the read infinitives without a mark · --count   write the numbers of the register down, after a change that is meant · --suspects TEXT…   places for a further look: second subjects, cases of predicates · --old-aci   the older aci of all texts with nothing but an adjective or participle for their words (kept in tools/stages/aci_to_check.tsv)"""
import collections, hashlib, json, os, re, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); from token_select import one, write_all; from mark_fixes import at, far, FAR
F = os.path.join(R, 'tools', 'infinitives.tsv'); BOOKS = os.path.join(R, 'tools', 'stages', 'infinitives_books.tsv'); CODES = ('aci', 'nci', 'an_inf', 'art_inf', 'hoste_inf', 'prin'); ST = {'marked before', 'added', 'no mark', 'open', 'taken out'}
FU = dict(S='subject', C='complement or object of a verb', O='indirect discourse', F='purpose', E='with an adjective, adverb or noun', A='articular', R='result', T='πρίν', B='absolute'); SU = set('acc accp nom nomp same obj dat gen ctx gnr imp - ·'.split())
def lines(): return [l.rstrip('\n').split('\t') for l in open(F, encoding='utf8') if l.strip() and l[0] != '#']
def data(t): return json.load(open(os.path.join(R, 'data', t + '.json'), encoding='utf8'))
def sections(d): return {f'{p[0]}.{s[0]}': (s[2][0] - 1, s[2][1]) for p in d['pages'] for s in p[1]}
def books():
    """{text: (book number, folder of the answers)}, {answer file: hash}"""
    L = [l.rstrip('\n').split('\t') for l in open(BOOKS, encoding='utf8') if l.strip() and l[0] != '#']; return {r[1]: (r[2], r[3]) for r in L if r[0] == 'book'}, {r[1]: r[2] for r in L if r[0] == 'file'}
COMPLETE = {'anabasis': 7, 'crito': 1, 'euthyphro': 1, 'apology': 1, 'laches': 1, 'ion': 1, 'charmides': 1, 'meno': 1, 'hippiasmajor': 1, 'alcibiades': 1, 'protagoras': 1, 'xapology': 1, 'phaedo': 1, 'gorgias': 1, 'phaedrus': 1, 'psymposium': 1, 'theaetetus': 1, 'sophist': 1, 'statesman': 1, 'cyropaedia': 8, 'memorabilia': 4, 'symposium': 1, 'oeconomicus': 1, 'parmenides': 1}   # works whose infinitives are all done, and the number of their books: the third anchor, for a book gone from the register and from the list at once
def required(): return [f'{w}-{k}' if n > 1 else w for w, n in COMPLETE.items() for k in range(1, n + 1)]
def missing(rows, bk, req=()):
    have = {r[0] for r in rows}; return [('a finished book has no lines in the register', t) for t in bk if t not in have] + [('not in the list of finished books', t) for t in sorted(have - set(bk))] + [('a book of a complete work is gone from the list of finished books', t) for t in req if t not in bk]
def sets(bk): return sorted({f for _, f in bk.values()} | {f for t, _, f in more() if t in bk})
def on_disk(f, deep=False):
    p = os.path.join(R, 'tools', 'stages', f); return sorted(os.path.relpath(os.path.join(a, x), p) for a, _, X in os.walk(p) for x in X if x.endswith(('.tsv', '.json', '.md')) and (deep or a == p))
def files(listed):
    """the answer files against the hashes of the list"""
    now = {f'{f}/{x}': hashlib.sha256(open(os.path.join(R, 'tools', 'stages', f, x), 'rb').read()).hexdigest()[:12] for f in sorted(set(sets(books()[0])) | {k.split('/', 1)[0] for k in listed}) for x in on_disk(f, True)}
    return [('an answer file changed since it was recorded, or is gone', k) for k, h in listed.items() if now.get(k) != h] + [('an answer file that is not in the list', k) for k in now if k not in listed]
def more():
    """further readings of finished books: [(text, prefix of the ids, folder)]"""
    return [(r[1], r[2], r[3]) for r in (l.rstrip('\n').split('\t') for l in open(BOOKS, encoding='utf8')) if r[0] == 'more']
def names(bk, extra=()):
    """{folder: {prefix of its item ids: text}}. The prefix is the text itself (anabasis-4.5.20.11, crito.45.4.3); the folders infinitives_1 and _2 have the bare number of the book, which means a book of the Anabasis there and nowhere else.
    A prefix that means two texts in one folder, or a bare number in another folder, is refused: Anabasis 1, Memorabilia 1 and Cyropaedia 1 must never meet."""
    F = {}
    for t, n, f in [(t, n, f) for t, (n, f) in bk.items()] + list(extra):
        if F.setdefault(f, {}).setdefault(n, t) != t: raise ValueError(f'{f}: the prefix {n} means {F[f][n]} and {t}')
        if n != t and not (f in ('infinitives_1', 'infinitives_2') and t == f'anabasis-{n}'): raise ValueError(f'{f}: the prefix of {t} must be the text itself, not {n}')
    return F
def place(k, pre):
    """item id -> (text, section, word from 1), or None for a text the folder does not know"""
    b, rest = k.split('.', 1); sec, n = rest.rsplit('.', 1); return (pre[b], sec, int(n)) if b in pre else None
def ident(t, sec, n): return f'{t}.{sec}.{n}'
def saved(f):
    """the answer lines of one folder: [(reader 1, 2 or 3, fields)]; planted questions are left out"""
    p = os.path.join(R, 'tools', 'stages', f); js = lambda x: json.load(open(os.path.join(p, x), encoding='utf8')) if os.path.exists(os.path.join(p, x)) else {}
    fake = {k for v in js('controls_third.json').values() for k in v}; foil = set(js('foils.json')); o = []
    for x in on_disk(f):
        if not x.endswith('.ans.tsv'): continue
        who = 3 if x.startswith('third') else int(x[1]) if x[0] == 'r' else 0
        for l in open(os.path.join(p, x), encoding='utf8') if who else ():
            r = l.rstrip('\n').split('\t')
            if r[0] not in (fake if who == 3 else foil): o.append((who, r))
    return o
def answers(bk, texts, extra=()):
    """{(text, word): {1, 2, 3: 'mark function subject[ ?]'}} from the saved files"""
    A = {}; S = {t: sections(d) for t, d in texts.items()}
    for f, pre in names(bk, extra).items():
        for who, r in saved(f):
            z = place(r[0], pre)
            if z is None or z[1] not in S.get(z[0], {}): A.setdefault((f'{f}: no such text or section in the list', r[0]), {}); continue
            if not 1 <= z[2] <= S[z[0]][z[1]][1] - S[z[0]][z[1]][0]: A.setdefault((f'{f}: no such word in the section', r[0]), {}); continue
            k = (z[0], S[z[0]][z[1]][0] + z[2] - 1); say = f"{'+'.join(sorted(r[1].split('+')))} {r[2]} {r[3] or '-'}{'' if r[6] == '1' else ' ?'}"
            if who in A.setdefault(k, {}) and not (who == 3 and f in {z_[2] for z_ in extra}):   # a third reader of a further reading decides anew
                A.setdefault((f'{f}: two answers of reader {who}', r[0]), {}); continue
            A[k][who] = say
    return A
def predicates(d, js):
    """genitives among the words js that are the predicate itself (member n), with article, attributes and apposition in the same case beside them: they belong to an aci or nci (rule of the owner, 31 December 2026); a dependent genitive does not"""
    R = d.get('R') or ''; par = lambda j: d['P'][d['W'][j][2]][0] if d['W'][j][2] is not None else ''; G = [j for j in js if 'genitive' in par(j)]; end = lambda j: par(j).split('genitive')[-1].split()[:1]
    head = {j for j in G if R and R[j] == 'n'}; return head | {j for j in G if R and R[j] in 'taP' and any(abs(j - k) < 12 and end(j) == end(k) for k in head)}
def rule(d, js):
    """the words of an aci or nci by the rule of EDITORIAL.md: without ἄν, οὐ and μή, prepositional phrases and dependent genitives; a genitive that is itself the predicate (member n) stays with its article and attributes (rule of the owner, 31 December 2026), and a mark of genitives only is left as it is"""
    par = lambda j: d['P'][d['W'][j][2]][0] if d['W'][j][2] is not None else ''; lem = lambda j: d['L'][d['W'][j][1]][0]; js = sorted(set(js)); out = {j for j in js if lem(j) == 'ἄν'}
    for j in js:
        if not par(j).startswith('preposition'): continue
        out.add(j); k = j + 1
        while k in js:   # the article and attributes of the governed word, and that word
            out.add(k); case = lambda n: par(n).split(':')[-1].split()[:1]
            if lem(k) != 'ὁ' and not (par(k).startswith('numeral (indeclinable') or par(k).startswith(('adjective', 'numeral')) and case(k + 1) == case(k) and lem(k + 1) != 'ὁ'): break
            k += 1
    left = [j for j in js if j not in out and lem(j) not in ('οὐ', 'μή')]; pred = predicates(d, left); return [j for j in left if 'genitive' not in par(j) or j in pred] or left
def decisions():
    """{(text, section, infinitive, what, other value, decided value): reason} from tools/stages/infinitives_decisions.tsv; a line without all its seven fields decides nothing"""
    L = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools', 'stages', 'infinitives_decisions.tsv'), encoding='utf8') if l.strip() and l[0] != '#']; return {tuple(r[:6]): r[6] for r in L if len(r) == 7 and all(v.strip() for v in r) and len(r[6].strip()) > 9}
SHORT = {'an_inf': 'an', 'art_inf': 'art', 'hoste_inf': 'hos', 'prin': 'pri'}; USED = set()   # the decisions that a check has needed
def decided(kept, *k):
    if k in kept: USED.add(k)
    return k in kept
def idle(kept, texts): return [('a decision of infinitives_decisions.tsv that nothing needs', *k) for k in kept if k[0] in texts and k not in USED]
def loose(d, js):
    """the words without an adverb that qualifies a participle (τοὺς ἄνω ὄντας, τὰ νῦν πεπραγμένα): readers take it in or leave it out, neither is an error, so it is not compared"""
    par = lambda j: d['P'][d['W'][j][2]][0] if d['W'][j][2] is not None else ''; return {j for j in js if not (par(j).startswith('adverb') and any(k in js and 'participle' in par(k) for k in (j + 1, j + 2)))}
def governs(d, j):
    """can this word govern an infinitive at all? A number one too high or too low mostly falls on a word that cannot"""
    w = d['W'][j]; return w[2] is not None and not d['P'][w[2]][0].startswith(('particle', 'conjunction', 'preposition', 'definite')) and d['L'][w[1]][0] not in ('οὐ', 'μή', 'ὁ')
def spot(d, sec, js):
    """words by their places, not only their spelling: FORM, FORM#n where the section has the form more than once, @SECTION beyond the section sec"""
    S = sections(d); o = []
    for j in js: s = next(k for k, (a, b) in S.items() if a <= j < b); o.append(name(d, '', s, j) + ('' if s == sec else ('@' if S[sec][0] - FAR <= j < S[sec][1] + FAR else '@@') + s))
    return ' '.join(o) or '-'
def governed(rows, texts, bk=None, extra=None, kept=None):
    """the governing word of a line is the one the readers settled (the third, or the two where they agree) unless infinitives_decisions.tsv decides for exactly another word, and that of the mark is the same. Two readers who name different words, and no third: a decision is needed, whatever the mark. aci, nci: the mark names the word of the register, none only where that has '-'. art_inf, hoste_inf, prin, an_inf: by the custom of the site the mark may leave the word out (the article, ὥστε, πρίν, ἄν say what the infinitive is), but if it names one, it is that of the register"""
    kept = decisions() if kept is None else kept
    bk = bk or {t: v for t, v in books()[0].items() if t in texts}; extra = [z for z in more() if z[0] in bk] if extra is None else extra; F = names(bk, extra); late = {z[2] for z in extra}; A = {}; bad = []
    for f in sorted(F, key=lambda f: f in late):
        for who, r in saved(f):
            z = place(r[0], F[f])
            if z is None or z[1] not in sections(texts[z[0]]) or len(r) < 6: continue   # answers() names it
            A.setdefault((z[0], sections(texts[z[0]])[z[1]][0] + z[2] - 1), {})[who] = [sections(texts[z[0]])[z[1]][0] + int(n) - 1 for n in re.findall(r'(?<!\d)-?\d+', r[5])][:1]
    for r in rows:
        if r[0] not in texts: continue
        d = texts[r[0]]; S = sections(d); W = d['W']
        try: i = one(W, *S[r[1]], r[2]); g = [] if r[6] == '-' else [at(W, S, r[1], r[6])]
        except (KeyError, ValueError): continue   # problems() names it
        v = A.get((r[0], i), {}); want = v[3] if 3 in v else v[1] if 1 in v and 2 in v and v[1] == v[2] else None
        say = lambda js: spot(d, r[1], js)
        if want is not None and want != g and not decided(kept, *r[:3], 'governor', say(want), r[6]): bad.append(('the governing word is not the one the readers settled, and no decision says so', *r[:3], r[6], say(want)))
        if 1 in v and 2 in v and 3 not in v and v[1] != v[2] and not decided(kept, *r[:3], 'governor', f'{say(v[1])} | {say(v[2])}', r[6]): bad.append(('the two readers name different governing words and nobody decided', *r[:3], r[6], say(v[1]), say(v[2])))
        bad += [('the mark has another governing word than the register', *r[:3], c[1], say(c[3]), r[6]) for c in d['C'] if c[0] == i and c[1] in CODES and c[3] != g and (c[3] or c[1] in ('aci', 'nci')) and not decided(kept, *r[:3], 'governor of the mark', say(c[3]), r[6])]
    return bad
def excepted():
    """{(text, section, infinitive, code, words by their places): what the answers have}: marks whose words were decided against the readers' answers, tools/stages/infinitives_words.tsv; a line without its seven fields and a real reason excuses nothing"""
    L = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools', 'stages', 'infinitives_words.tsv'), encoding='utf8') if l.strip() and l[0] != '#']; return {tuple(r[:5]): r[5] for r in L if len(r) == 7 and all(v.strip() for v in r) and len(r[6].strip()) > 9}
def composition(texts, extra=None, bk=None, kept=None):
    """marks aci and nci whose words are not those the readers settled in full: the third reader, or the two where they agree; differences of the two that nobody decided. kept: the reasoned exceptions of tools/stages/infinitives_words.tsv"""
    bk = bk or {t: v for t, v in books()[0].items() if t in texts}; extra = [z for z in more() if z[0] in bk] if extra is None else extra; A = {}; bad = []; S = {t: sections(d) for t, d in texts.items()}
    if kept is None: kept = excepted()
    F = names(bk, extra); late = {z[2] for z in extra}
    for f in sorted(F, key=lambda f: f in late):   # a further reading comes after the first
        for who, r in saved(f):
            z = place(r[0], F[f])
            if z is None or z[1] not in S.get(z[0], {}) or len(r) < 5: continue   # answers() names it
            a = S[z[0]][z[1]][0]; k = (z[0], z[1], a + z[2] - 1); A.setdefault(k, {})[who] = (set(r[1].split('+')), [a + int(n) - 1 for n in re.findall(r'(?<!\d)-?\d+', r[4])])
    used = set()
    for (t, sec, i), v in A.items():
        d = texts[t]
        for _, c, m, _ in [c for c in d['C'] if c[0] == i and c[1] in ('aci', 'nci')]:
            has_ = [set(rule(d, v[n][1])) for n in (3, 1, 2) if n in v and c in v[n][0]]; w = lambda js: '' if not js else spot(d, sec, sorted(js)); key = (t, sec, name(d, t, sec, i), c, w(m) or '-')
            if 3 in v and c in v[3][0]: want = has_[0]
            elif len(has_) == 2 and 3 not in v: want = has_[0] if loose(d, has_[0]) == loose(d, has_[1]) else None
            else: continue   # one reader only, or the third refused: the mark itself is the question, not its words
            here = lambda js: {j for j in js if S[t][sec][0] <= j < S[t][sec][1]}; m_ = {j for j in m if d['L'][d['W'][j][1]][0] != 'ἄν'}
            if want is not None and loose(d, want) == loose(d, m_ if want != here(want) else here(m_)): continue   # words of another section count when the readers named any (before the Crito they could not)
            said = (w(want) or '-') if want is not None else 'the two readers differ: ' + ' | '.join(map(w, has_))
            if key in kept and kept[key] == said: used.add(key); continue
            bad.append(('the words of the mark are not those the readers settled', *key[:4], w(m), said))
    return bad + [('an exception of infinitives_words.tsv that nothing needs', *k) for k in kept if k[0] in texts and k not in used]
def name(d, t, sec, i):
    a, b = sections(d)[sec]; f = unicodedata.normalize('NFC', d['W'][i][0]); js = [j for j in range(a, b) if unicodedata.normalize('NFC', d['W'][j][0]) == f]; return f if len(js) == 1 else f'{f}#{js.index(i) + 1}'
def unlike(rows, texts, A):
    bad, seen = [], set()
    for r in rows:
        if r[0] not in texts: continue
        try: k = (r[0], one(texts[r[0]]['W'], *sections(texts[r[0]])[r[1]], r[2]))
        except (KeyError, ValueError): continue   # problems() names it
        seen.add(k); a = A.get(k, {})
        bad += [('a reader column is not the saved answer', *r[:3], f'reader {n}', c or 'nothing', a.get(n, 'nothing')) for n, c in zip((1, 2, 3), r[8:11]) if c != a.get(n, '')]
    return bad + [('an answer without a line', *k) for k in A if k not in seen]
def reread(rows, texts, L=None):
    """the second reading of the subjects left out (tools/stages/infinitives_1_accp: a, b, and c where they differed): two of its readers for accp and the register must agree"""
    p = os.path.join(R, 'tools', 'stages', 'infinitives_1_accp'); V = {}; bad = []
    for x in 'abc':
        for l in open(os.path.join(p, x + '.ans.tsv'), encoding='utf8') if L is None else L.get(x, []): r = l.split('\t'); V.setdefault(r[0], []).append(r[1])
    K = {}; BK_ = books()[0]
    for r in rows:
        if BK_.get(r[0], ('', ''))[1] == 'infinitives_1' and r[0] in texts and r[1] in sections(texts[r[0]]):
            a, b = sections(texts[r[0]])[r[1]]
            try: K[f"{BK_[r[0]][0]}.{r[1]}.{one(texts[r[0]]['W'], a, b, r[2]) - a + 1}"] = r
            except ValueError: continue   # problems() names it
    for k, v in V.items():
        r = K.get(k)
        if not r or (v.count('accp') > 1) != (r[5] == 'accp') or (v.count('aci') > 1) != (r[5] == 'acc'): bad.append(('the second reading of the subjects left out says otherwise', k, v, r and r[3:8]))
    return bad
def old_aci():
    """aci of every text whose words hold no expressed subject by their look: none at all, or only adjectives, participles, numerals and nouns filed as predicate; without those the register has settled"""
    done = {(r[0], r[1], r[2]) for r in lines() if r[8] and r[9] or r[7] != 'marked before' or r[5] == 'accp'}; o = []
    for f in sorted(x for x in os.listdir(os.path.join(R, 'data')) if x.endswith('.json')):
        d = json.load(open(os.path.join(R, 'data', f), encoding='utf8'))
        if not isinstance(d, dict) or not d.get('C') or 'pages' not in d: continue
        W = d['W']; par = lambda i: d['P'][W[i][2]][0] if W[i][2] is not None else ''; S = sections(d)
        for i, code, m, g in d['C']:
            if code != 'aci' or not all(par(j).startswith('noun') and d.get('R') and d['R'][j] == 'n' or par(j).startswith(('adjective', 'numeral')) and d['L'][W[j][1]][0] != 'ὁ' or 'participle' in par(j) for j in m): continue
            sec = next(s for s, (a, b) in S.items() if a <= i < b); a, b = S[sec]
            def name(j):
                f_ = unicodedata.normalize('NFC', W[j][0]); js = [q for q in range(a, b) if unicodedata.normalize('NFC', W[q][0]) == f_]; return f_ if len(js) == 1 else f'{f_}#{js.index(j) + 1}' if j in js else f_ + '(other section)'
            if (f[:-5], sec, name(i)) not in done: o.append('\t'.join((f[:-5], sec, name(i), ' '.join(map(name, m)) or '-', ' '.join(map(name, g)) or '-')))
    return o
def journal(rows, fixes=None, opened=None):
    """is the status backed by its line? added: an add line of tools/mark_fixes.tsv; taken out: a drop line, or the reason in the note; a place of tools/open_readings.tsv without a mark: open in the register, so that nobody closes it in silence"""
    rd = lambda *p: [l.rstrip('\n').split('\t') for l in open(os.path.join(R, *p), encoding='utf8') if l.strip() and l[0] != '#']
    if fixes is None:
        fixes = collections.defaultdict(set)
        for f in rd('tools', 'mark_fixes.tsv'):
            if len(f) > 4 and f[3] in CODES: fixes[f[0], f[1], f[4]].add(f[2])
    opened = [f for f in rd('tools', 'open_readings.tsv') if len(f) == 9] if opened is None else opened; bad = []; at_ = collections.defaultdict(list)
    for r in rows:
        k = fixes.get(tuple(r[:3]), ()); at_[f'An. {r[0][-1]}.{r[1]}' if r[0].startswith('anabasis-') else f'{r[0]} {r[1]}', r[2].split('#')[0]].append(r[7])
        if r[7] == 'added' and 'add' not in k: bad.append(('added without a line in mark_fixes.tsv', *r[:4]))
        if r[7] == 'taken out' and 'drop' not in k and len(r[11]) < 10: bad.append(('taken out without a drop line or a reason in the note', *r[:3]))
    for (pl, w), v in at_.items():   # an open place has a line that says so, not only one with a certain mark
        L_ = [f[6] for f in opened if f[0] == pl and w in f[1].split()]
        if 'open' in v and L_ and not any(z.startswith(('no infinitive mark', 'no syntax mark', 'only the mark', 'no mark')) for z in L_): bad.append(('open_readings.tsv has a certain mark, the register an open place', pl, w))
    for f in opened:
        if f[4].strip() == f[5].strip(): bad.append(('the same reading twice', *f[:2]))
        v = [z for w in f[1].split() for z in at_.get((f[0], w), ())]
        if v and f[6].startswith(('no infinitive mark', 'no syntax mark')) and 'either case' not in f[6] and 'open' not in v: bad.append(('open_readings.tsv leaves it open, the register does not', *f[:2]))
    return bad
def tallies(rows):
    """{text: its numbers in words}: how many infinitives of each status, how many with a third answer, with a note"""
    o = {}
    for t in dict.fromkeys(r[0] for r in rows):
        v = [r for r in rows if r[0] == t]; c = collections.Counter(r[7] for r in v); o[t] = ' · '.join([f'{k} {c[k]}' for k in sorted(ST) if c[k]] + [f'third {sum(bool(r[10]) for r in v)}', f'notes {sum(bool(r[11].strip()) for r in v)}', hashlib.sha256('\n'.join('\t'.join((*r[1:3], r[7], r[11])) for r in v).encode()).hexdigest()[:10]])
    return o
def counted(rows, said=None):
    """the numbers written down for each book (infinitives_books.tsv, `count`, by --count) are those of the register: a status, a third answer or a note that changes in silence changes them, or the hash of statuses and notes at the end"""
    said = {r[1]: r[2] for r in (l.rstrip('\n').split('\t') for l in open(BOOKS, encoding='utf8')) if r[0] == 'count'} if said is None else said; now = tallies(rows)
    return [('the numbers of the register are not those written down (if the change is meant: infinitives.py --count)', t, now.get(t, 'none'), said.get(t, 'none')) for t in sorted({*now, *said}) if now.get(t) != said.get(t)]
def evidence(rows, bk, texts, root=None):
    """the files beside the answers: none is empty that said something, controls have their false marks, an open place stands in open.tsv of its folder"""
    root = root or os.path.join(R, 'tools', 'stages'); bad = []; one_ = {}
    for t, (_, f) in bk.items(): one_.setdefault(f, []).append(t)
    bad += [('an empty file among the evidence', x) for x in (books()[1] if root == os.path.join(R, 'tools', 'stages') else ()) if os.path.getsize(os.path.join(root, x)) < 2]
    for f, T in one_.items():
        rd = lambda x: open(os.path.join(root, f, x), encoding='utf8').read(); has = lambda x: os.path.exists(os.path.join(root, f, x))
        bad += [('an empty file among the evidence', f, x) for x in on_disk(f) if has(x) and not rd(x).strip()]
        if has('controls.json'):
            K = json.loads(rd('controls.json')); bad += [('controls without a false mark', f, r) for r in '12' if isinstance(K, dict) and isinstance(K.get(r), dict) and 'false' in K[r] and not K[r]['false']]
        if f in LISTED:
            K = json.loads(rd('controls.json')); bad += [('controls without a reader or a kind', f, r, q) for r in '12' for q in ('hidden', 'wrong', 'false', 'shown') if not K.get(r, {}).get(q)]
        if has('open.tsv') and f in LISTED:
            ids = {l.split('\t')[0] for l in rd('open.tsv').split('\n')}
            for r in rows:
                if r[0] in T and r[7] == 'open':
                    d = texts[r[0]]; a, b = sections(d)[r[1]]
                    if f'{r[0]}.{r[1]}.{one(d["W"], a, b, r[2]) - a + 1}' not in ids: bad.append(('open in the register, not in open.tsv of the evidence', *r[:3]))
    return bad
LISTED = {'infinitives_charmides_meno', 'infinitives_hippias_alcibiades'}   # folders whose open.tsv names every open place; the older ones have the later ones in tools/open_readings.tsv alone
def unasked(rows, O=None):
    """every open infinitive of the register has its two readings in tools/open_readings.tsv"""
    O = {(r[0], w) for r in (l.split('\t') for l in open(os.path.join(R, 'tools', 'open_readings.tsv'), encoding='utf8') if l.strip() and l[0] != '#') if len(r) == 9 and all(z.strip() for z in r) for w in r[1].split()} if O is None else O
    left = lambda r: r[7] == 'open' or (r[10] or r[8]).endswith('?')   # open, or the last reader leaves two readings, be it only of the subject or the governing word
    return [('the readers differ and there is no third answer', *r[:3], r[8], r[9]) for r in rows if r[8] and r[9] and r[8] != r[9] and not r[10]] + [('open or in doubt in the register, not in open_readings.tsv', *r[:3]) for r in rows if left(r) and (f'An. {r[0][-1]}.{r[1]}' if r[0].startswith('anabasis-') else f'{r[0]} {r[1]}', r[2].split('#')[0]) not in O] + [('open without the two readings in the note', *r[:3]) for r in rows if r[7] == 'open' and len(r[11]) < 25]
ARTICLES = {('memorabilia-1', '7.4', 'δοκεῖν'), ('memorabilia-3', '10.4', 'βλέπειν'), ('symposium', '1.13', 'ἐλθεῖν')}   # several articles, each with its predicate, or adverb, over one infinitive: τὸ πλούσιον καὶ τὸ ἀνδρεῖον καὶ τὸ ἰσχυρὸν μὴ ὄντα δοκεῖν; τό τε φιλοφρόνως καὶ τὸ ἐχθρῶς βλέπειν
LONE = {'an_inf': ('ἄν',), 'art_inf': ('ὁ',), 'hoste_inf': ('ὥστε', 'ὡς'), 'prin': ('πρίν', 'πρότερος', 'πρότερον')}
def fit(rows, texts):
    """do the words of the marks, their forms and their sentence members agree? Only the books of the register"""
    bad = []
    for r in rows:
        if r[0] not in texts: continue
        d = texts[r[0]]; W, M = d['W'], d.get('R') or '?' * len(d['W']);   # a text without sentence members (Cherny): forms and words only
        par = lambda j: d['P'][W[j][2]][0] if W[j][2] is not None else ''; lem = lambda j: d['L'][W[j][1]][0]
        try: i = one(W, *sections(d)[r[1]], r[2])
        except (KeyError, ValueError): continue
        for h, c, m, g in d['C']:
            if h != i or c not in CODES: continue
            no = lambda why, *x: bad.append((why, *r[:4], *x))
            if i in m or i in g or set(m) & set(g): no('the infinitive or the governing word among the words of the mark')
            if c in LONE and (not m or any(lem(j) not in LONE[c] for j in m) or len({lem(j) for j in m}) != 1 or c != 'an_inf' and len(m) != 1 and not (c == 'art_inf' and tuple(r[:3]) in ARTICLES) or c == 'art_inf' and not all('neuter' in par(j) and 'singular' in par(j) for j in m)): no('this mark has the article, the conjunction or ἄν alone for its word', [W[j][0] for j in m])
            if c in LONE and c != 'an_inf' and m and not 0 < i - min(m) <= 75: no('the word of the mark stands after the infinitive or too far before it', W[m[0]][0])   # the longest true distance is far shorter
            if c in ('aci', 'nci'):
                case, S = ('accusative', 'S') if c == 'aci' else ('nominative', 's')
                for j in m:
                    p = par(j); other = 'nominative' if c == 'aci' else 'accusative'
                    if other in p and lem(j) != 'ὁ': no(f'a word in the {other}', W[j][0])
                    if p.startswith(('conjunction', 'particle')) and W[j][0] != 'ἢ': no('a conjunction or particle among the words', W[j][0])
                    if 'genitive' in p and M[j] not in ('n', S) and j not in predicates(d, m): no('a genitive that depends on the subject is no word of the mark', W[j][0])
                    z = lambda k: tuple(par(k).split(':')[-1].split()[-3:])
                    if j and j - 1 not in m and lem(j - 1) == 'ὁ' and p.startswith(('noun', 'adjective')) and z(j - 1)[:2] == z(j)[:2] and not par(j + 1).startswith('verb') and not (par(j + 1).startswith('adverb') and 'participle' in par(j + 2)) and not any(q[1] == 'art_inf' and j - 1 in q[2] for q in d['C']): no('the article of a word of the mark is missing', W[j][0])
                    if case in p and M[j] in ('o', 's' if c == 'aci' else 'S'): no('the member of a word is not that of the mark', W[j][0], M[j])
                if c == 'aci' and r[5] == 'acc' and d.get('R') and not any(M[j] == S or par(j).endswith('infinitive') or lem(j) == 'ὁ' and j + 1 not in m or par(j).startswith('adverb') for j in m): no('no word of the mark is a subject', [W[j][0] for j in m])
        s = set(r[3].split('+'))
        for q, f in (('art_inf', 'A'), ('prin', 'T')):
            if (q in s) != (r[4] == f): bad.append(('function and mark', *r[:5]))
        if 'hoste_inf' in s and r[4] not in 'RF': bad.append(('function and mark', *r[:5]))
        if r[7] != 'open' and '·' in r[4:6]: bad.append(('function or subject not determined', *r[:6]))
    return bad
def stale(rows, texts): return [('CP of the data is not that of the register: run tools/infinitives.py --write', t) for t, d in texts.items() if d.get('CP', []) != understood(rows, d, t)]
def marked(): return {(r[0], r[1], r[4], r[6]) for l in open(os.path.join(R, 'tools', 'mark_fixes.tsv'), encoding='utf8') if '@@' in l and len(r := l.rstrip('\n').split('\t')) == 8 and r[2] != 'drop'}   # texts outside the register: the line of the mark uses it
def everything(rows, texts, listed=None): bk, fi = listed or books(); USED.clear(); have = {(*r[:3], r[6]) for r in rows}; return [('a line of far_governors.tsv that the register does not use', *k) for k in far() if k not in have and k not in marked()] + missing(rows, bk, required()) + files(fi) + problems(rows, {t: texts[t] for t in bk}) + unlike(rows, texts, answers(bk, texts, [z for z in more() if z[0] in bk])) + reread(rows, texts) + stale(rows, texts) + unasked(rows) + journal(rows) + counted(rows) + evidence(rows, bk, texts) + fit(rows, texts) + composition({t: texts[t] for t in bk if t in texts}, None, bk) + governed(rows, {t: texts[t] for t in bk if t in texts}, bk) + idle(decisions(), [t for t in bk if t in texts])
def understood(rows, d, t): return sorted(one(d['W'], *sections(d)[r[1]], r[2]) for r in rows if r[0] == t and r[5] == 'accp' and 'aci' in r[3].split('+'))
def problems(rows, texts, kept=None):
    """[what is wrong]; rows: the lines, texts: {name: data} of the texts that must be complete"""
    bad, seen = [], collections.Counter(); kept = decisions() if kept is None else kept
    for r in rows:
        if len(r) != 12 or r[0] not in texts: bad.append(('line', r[:3])); continue
        d = texts[r[0]]; S = sections(d); W, P = d['W'], d['P']; par = lambda i: P[W[i][2]][0] if W[i][2] is not None else ''
        try: i = one(W, *S[r[1]], r[2])
        except (KeyError, ValueError) as e: bad.append(('no such word', r[:3], str(e))); continue
        seen[r[0], i] += 1; M = [c for c in d['C'] if c[0] == i and c[1] in CODES]; have = {c[1] for c in M}; say = set() if r[3] == '-' else set(r[3].split('+'))
        if 'infinitive' not in par(i): bad.append(('no infinitive', r[:3], par(i)))
        if len(M) != len(have): bad.append(('the same mark twice', r[:4]))
        if say != have: bad.append(('the mark is not that of the text', r[:4], sorted(have)))
        if r[4] not in FU and r[4] != '·' or r[5] not in SU or r[7] not in ST: bad.append(('unknown code', r[:8])); continue
        if r[7] in ('marked before', 'added') and not say or r[7] in ('no mark', 'open', 'taken out') and say: bad.append(('status against mark', r[:8]))
        if (r[7] not in ('marked before', 'taken out') or r[0].rsplit('-', 1)[0] in COMPLETE) and (r[4] == '·' or not r[8] or not r[9]): bad.append(('not read by two', r[:4]))
        if r[7] == 'open' and not r[11].startswith('open'): bad.append(('open without the two readings', r[:4]))
        if r[7] == 'added' and 'aci' in say and r[5] not in ('acc', 'accp'): bad.append(('aci without a subject of its own', r[:6]))
        if r[7] == 'added' and 'nci' in say and (r[5] not in ('nom', 'nomp') or r[4] != 'O' and not (r[4] == 'S' and r[5] == 'nomp' and r[6].split('#')[0] in ('δεῖν', 'χρῆναι'))): bad.append(('nci without the subject of the governing verb', r[:6]))
        if r[7] == 'no mark' and r[5] == 'acc': bad.append(('a subject in the accusative and no mark', r[:6]))
        for c in M:
            if c[1] == 'aci' and r[5] == 'accp' and not (c[2] and all(d['L'][W[j][1]][0] == 'ὁ' and j + 1 in c[2] and d['L'][W[j + 1][1]][0] == 'αὐτός' or 'accusative' in par(j) and d.get('R', 'P' * len(W))[j] in 'nPad' and ('pronoun' not in par(j) or d['L'][W[j][1]][0] in ('αὐτός', 'οἷος', 'τοιοῦτος', 'ποῖος') or d['L'][W[j][1]][0] == 'τις' and any(d['L'][W[k][1]][0] in ('ἄλλος', 'ἕτερος', 'ποῖος') for k in c[2]) or d['L'][W[j][1]][0] in ('ὅστις', 'ὁστισοῦν') and any(d.get('R', '')[k] == 'n' and par(k).startswith('noun') for k in c[2])) and d['L'][W[j][1]][0] != 'ὁ' for j in c[2] if j not in predicates(d, c[2]))): bad.append(('accp: a word of the mark is no agreeing predicate or participle', r[:4], [W[j][0] for j in c[2]]))
        v = r[10] or (r[8] if r[8].rstrip(' ?') == r[9].rstrip(' ?') else '')   # what the readers settled; another code needs its line in infinitives_decisions.tsv
        now_ = f"{'+'.join(sorted(SHORT.get(q, q) for q in r[3].split('+')))} {r[4]} {r[5]}"   # mark, function and subject, as the answers write them
        if r[7] != 'open' and v and v.removesuffix(' ?') != now_ and not decided(kept, *r[:3], 'code', v, now_): bad.append(('two readers agree, or the third says it, and the line says something else', r[:3], r[4:6], v))
        if '@@' in r[6] and (*r[:3], r[6]) not in far(): bad.append(('a governing word far back without its line in far_governors.tsv', r[:3], r[6]))
        if r[6] != '-':
            try:
                if not governs(d, at(W, S, r[1], r[6])): bad.append(('a particle, conjunction or article cannot govern: a word miscounted?', r[:3], r[6]))
            except ValueError: bad.append(('no such governing word', r[:3], r[6]))
        if r[7] == 'no mark' and r[5] == 'accp': bad.append(('a subject shown by an accusative but left out and no mark', r[:6]))
        if r[7] == 'added':
            for c in M:
                m = [par(j) for j in c[2]]; low = [unicodedata.normalize('NFC', W[j][0]).lower() for j in c[2]]; m = [par(j) for j in c[2] if j not in predicates(d, c[2])]
                if c[1] == 'aci' and not any('accusative' in p for p in m) and not (r[5] == 'acc' and m and all(p == 'adverb' for p in m)) or c[1] == 'nci' and any('nominative' not in p and 'infinitive' not in p and not p.startswith(('numeral', 'adverb')) for p in m) or c[1] == 'an_inf' and not set(low) & {'ἄν', 'ἂν', 'κἂν', 'κἄν'} \
                        or c[1] == 'art_inf' and not any(d['L'][W[j][1]][0] == 'ὁ' for j in c[2]): bad.append(('the words of the mark do not fit it', r[:4], low))
    for (t, i), n in seen.items():
        if n > 1: bad.append(('twice', t, texts[t]['W'][i][0]))
    for t, d in texts.items():
        for s, (a, b) in sections(d).items():
            for i in range(a, b):
                w = d['W'][i]
                if w[2] is not None and 'infinitive' in d['P'][w[2]][0] and (t, i) not in seen: bad.append(('an infinitive without a line', t, s, w[0]))
    return bad
def suspects(t):
    """places to look at once more, where readers who agree may have missed the same thing (no errors by themselves): a second coordinated subject or predicate outside the mark; a predicate whose case does not fit the subject code. It does not find everything: what it misses only a reader sees (measured in the report on the Apology, 26 December 2026)"""
    d = data(t); W, M = d['W'], d.get('R') or '?' * len(d['W']); S = sections(d); par = lambda j: d['P'][W[j][2]][0] if W[j][2] is not None else ''; lem = lambda j: d['L'][W[j][1]][0]; cl, se, c, s, o = [0] * len(W), [0] * len(W), 0, 0, []
    for p in d['pages']:
        for x in p[1]:   # clause and sentence of every word, by the punctuation of the text
            pos = 0
            for j in range(x[2][0] - 1, x[2][1] + 1):
                q = x[1].find(W[j][0], pos) if j < x[2][1] else len(x[1]); gap = x[1][pos:q] if q >= 0 else ''; c += bool(re.search('[,.;·!—(]', gap)); s += bool(re.search('[.;·!]', gap))
                if j < x[2][1]: cl[j], se[j] = c, s; pos = q + len(W[j][0]) if q >= 0 else pos
    G = collections.defaultdict(list); [G[cl[j]].append(j) for j in range(len(W))]; used = {j for m in d['C'] for j in m[2]}; join = ('δέ', 'καί', 'οὐδέ', 'μηδέ', 'ἤ', 'ἀλλά', 'οὔτε', 'μήτε', 'τε', 'εἴτε')
    for r in lines():
        if r[0] != t: continue
        i = one(W, *S[r[1]], r[2])
        for m in (m for m in d['C'] if m[0] == i and m[1] in ('aci', 'nci')):
            case, mem = ('accusative', 'S') if m[1] == 'aci' else ('nominative', 's'); found = set()
            near = {j for q in d['C'] if q[1] == m[1] and q[0] != i and set(q[2]) & set(m[2]) for j in q[2]}   # an infinitive beside it, or in the next sentence with the subject carried on, has a word in common and more words
            found |= {j for j in near if se[j] != se[i] and j not in m[2] and M[j] == mem and any(lem(k) in join for k in (*range(max(0, j - 3), j), *range(j + 1, min(len(W), j + 3))))}
            found |= {j for j in range(max(0, i - 40), min(len(W), i + 40)) if se[j] == se[i] and j not in m[2] and lem(j) != 'ὁ' and case in par(j) and M[j] in mem + 'n?' and any(lem(k) in join and (k - 1 in m[2] if k < j else k + 1 in m[2] or k + 2 in m[2]) for k in (j - 1, j - 2, j + 1))}   # joined to a word of the mark without a comma
            for k in range(cl[i] - 1, cl[i] + 2):   # a clause without a verb of its own, joined to that of the infinitive
                g = G.get(k, [])
                if g and se[g[0]] == se[i] and i not in g and not any(par(j).startswith('verb') and 'participle' not in par(j) for j in g) and any(lem(j) in join for j in g[:3]): found |= {j for j in g if case in par(j) and lem(j) != 'ὁ' and M[j] in mem + 'n?' and j not in m[2]}
            found |= {j for j in range(max(0, i - 40), min(len(W), i + 40)) if se[j] == se[i] and M[j] == mem and case in par(j) and j not in m[2] and j not in used - near and any(lem(k) in join for k in (*range(max(0, j - 3), j), *range(j + 1, min(len(W), j + 3))))}
            if found: o.append(('second subject or predicate?', *r[:4], spot(d, r[1], sorted(m[2])), spot(d, r[1], sorted(found))))
        if lem(i) in ('εἰμί', 'γίγνομαι') and r[5] in ('same', 'nom', 'nomp'):
            near = [j for j in range(max(0, i - 6), min(len(W), i + 7)) if M[j] == 'n' and cl[j] == cl[i] and 'accusative' in par(j)]
            if near: o.append(('predicate in the accusative, subject that of the governing verb?', *r[:4], r[5], spot(d, r[1], near)))
    other = [c[0] for c in d['C'] if c[1] in ('art_inf', 'hoste_inf', 'prin')]   # with these the subject stands in no mark
    for sec, (a, b) in S.items() if any(r[0] == t for r in lines()) else (): o += [('an accusative filed as subject of an infinitive that stands in no mark', t, sec, spot(d, sec, [j])) for j in range(a, b) if M[j] == 'S' and 'accusative' in par(j) and j not in used and not any(abs(i - j) < 15 for i in other)]
    return o
def main():
    if '--count' in sys.argv:
        L = [l for l in open(BOOKS, encoding='utf8').read().rstrip('\n').split('\n') if not l.startswith('count\t')]; open(BOOKS, 'w', encoding='utf8').write('\n'.join(L + [f'count\t{t}\t{v}' for t, v in tallies(lines()).items()]) + '\n'); return 0
    if '--suspects' in sys.argv: [print(*x, sep='\t') for t in sys.argv[sys.argv.index('--suspects') + 1:] for x in suspects(t)]; return 0
    L = lines(); T = {t: data(t) for t in books()[0]}; C = collections.Counter
    for t, d in T.items():
        u = understood(L, d, t)
        if u != d.get('CP', []) and '--write' in sys.argv: d['CP'] = u; write_all({os.path.join(R, 'data', t + '.json'): d})
    bad = everything(L, T)
    for b in bad[:20]: print('WRONG', *b)
    if '--stats' in sys.argv:
        for code in CODES: print(f'{code:10} {sum(code in r[3].split("+") for r in L):4}')
        print('status  ', dict(C(r[7] for r in L))); print('function', {k: (v, FU.get(k, 'not asked')) for k, v in C(r[4] for r in L).most_common()}); print('subject ', dict(C(r[5] for r in L).most_common()))
    if '--old-aci' in sys.argv: print('\n'.join(old_aci())); return 0
    if '--unmarked' in sys.argv: [print(*r[:7], sep='\t') for r in L if r[3] == '-']
    print(f'infinitives: {len(L)} in {len(T)} texts; {dict(C(r[7] for r in L))}; wrong: {len(bad)}'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main())
