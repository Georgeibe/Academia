#!/usr/bin/env python3
"""Rules of EDITORIAL.md 15 about marks and members that a program can see (29 December 2026). Usage: test_marks_rules.py [DIR with data/]
1. a mark that names ὅ of ὅ τι names τι too; 2. hoste_inf names a form of εἰμί as governor only at the places read (εἰμί in its full sense); 3. the person beside προτρέπω is not S and has no aci;
4. οὐδέν τι, μηδέν τι: οὐδέν accusative d, τι accusative a; 5. participles in the genitive joined by καί, ἤ, τε under one verb of hearing or perceiving: all marked or none (places read otherwise are named);
6. art_inf, hoste_inf, prin: the words are the article, ὥστε (ὡς), πρίν alone, and the infinitive has no aci beside them (its subject is the member S);
7. aci, nci, acc_abs, perc: a word in the genitive only where a reader found it to be the predicate or the subject itself (mark_words_2026-12-29.tsv, or a member n, s, S), and no conjunction; the marks read there and in mark_words_2_2026-12-29.tsv have the words decided there (the later list holds);
8. aci, nci: a governing word, or the reason why none (mark_governors_2026-12-29.tsv, infinitives.tsv); the word is that read, and no word of its own mark; a mark taken out does not come back;
9. perc: the participle has member P (rule of the owner, 31 December 2026; a participle used as a noun has no perc), a governing word, and is no word of its own mark.
10. tygx: the supplementary participle has member P (rule of the owner, 1 January 2027); each one that two blind readers found (tools/stages/participles_tygchano_2027-01-01.tsv) stands in a mark with its verb, each one they refused stands in none."""
import glob, json, os, sys, unicodedata as ud
from infinitives import predicates as PRED
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1] if len(sys.argv) > 1 else R; nf = lambda s: ud.normalize('NFC', s); bad = 0; n = [0] * 11
KEY = {'art_inf': {'τὸ', 'τό', 'τοῦ', 'τῷ'}, 'hoste_inf': {'ὥστε', 'ὥστ’', 'ὥσθ’', 'ὡς', 'ὥς'}, 'prin': {'πρὶν', 'πρίν'}}
FULL = {tuple(l.split('\t')[1:4]) for l in open(os.path.join(R, 'tools/stages/syntax_backlog_2026-12-29.tsv'), encoding='utf8') if l.startswith('ὥστε\t') and 'governor kept' in l} | {('cyropaedia-5', '4.41', 'ἄγειν')}   # the last: read with all infinitives of the Cyropaedia (mark_governors_2_2026-12-31.tsv)
READ = {tuple(r[:4]): (r[5], r[8]) for f in ('mark_words_2026-12-29.tsv', 'mark_words_2_2026-12-29.tsv', 'mark_words_3_2026-12-29.tsv', 'mark_words_4_2026-12-30.tsv', 'mark_words_5_2026-12-31.tsv', 'mark_words_6_2026-12-31.tsv') for r in (l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools/stages', f), encoding='utf8') if l[0] != '#')}      # the second list holds where both have the mark
GONE = {k for k, v in READ.items() if v[1] == 'taken out'}; READ = {k: v for k, v in READ.items() if k not in GONE}
READ.pop(('cherny-2', '97.6', 'aci', 'ἀναδοθῆναι'), None)     # the word is ἀναδοθῆναί since the page was looked at (30 December 2026): fourth list
READ.pop(('statesman', '301.5', 'aci', 'γίγνεσθαι'), None)      # personal since the second list: nci
TAB = lambda f: [r for l in open(os.path.join(R, 'tools', f), encoding='utf8') if l.strip() and l[0] != '#' and (r := l.rstrip('\n').split('\t'))]
GOV = {tuple(r[:4]): (r[5], r[6]) for r in TAB('stages/mark_governors_2026-12-29.tsv') + TAB('stages/mark_governors_2_2026-12-31.tsv')}      # rule 8: text, section, mark, infinitive -> governing word, decision
BARE = {tuple(r[:3]) for r in TAB('infinitives.tsv') if r[6] == '-'}                          # the register names none, with its reason there
COMP = ('aci', 'nci', 'acc_abs', 'perc')
TYGX = ('τυγχάνω', 'λανθάνω', 'φθάνω', 'διατελέω', 'διαλανθάνω'); TY = {}
NOT_PHRASE = {('theaetetus', '146.4')}                 # οὐδέν. τί δ’ ὅταν …: two sentences
HEAR = {'ἀκούω', 'αἰσθάνομαι', 'πυνθάνομαι'}; APART = {('laches', '188.3'), ('alcibiades', '110.2')}     # σοφίας ὄντος ἀνδρός: attribute; ὄντος … ἀποροῦντος: read apart
def fail(*a):
    global bad
    bad += 1; print('FAIL', *a)
for f in sorted(glob.glob(os.path.join(A, 'data', '*.json'))):
    d = json.load(open(f, encoding='utf8')); t = os.path.basename(f)[:-5]
    if not isinstance(d, dict) or not {'W', 'P', 'L', 'C', 'pages'} <= d.keys(): continue
    W, P, L, M = d['W'], d['P'], d['L'], d.get('R'); sec = {}
    for p in d['pages']:
        for s in p[1]:
            for i in range(s[2][0] - 1, s[2][1]): sec[i] = (f'{p[0]}.{s[0]}', s[2][0] - 1)
    w = lambda i: nf(W[i][0]); par = lambda i: P[W[i][2]][0]; lem = lambda i: L[W[i][1]][0]; form = lambda i: (lambda js: w(i) + (f'#{js.index(i) + 1}' if len(js) > 1 else ''))([j for j in range(sec[i][1], len(W)) if sec.get(j, ('',))[0] == sec[i][0] and w(j) == w(i)])
    marks = {}
    for c in d['C']:
        marks.setdefault(c[0], []).append(c)
        for j in c[2]:
            if c[1] in ('obl_opt', 'iter_opt', 'ei_opt', 'final_opt') and w(j) == 'ὅ' and j + 1 < len(W) and w(j + 1) in ('τι', 'τί'):
                n[1] += 1
                if j + 1 not in c[2]: fail('half of ὅ τι in a mark:', t, sec[j][0], w(c[0]))
        if c[1] == 'hoste_inf' and len(c) > 3 and c[3] and lem(c[3][0]).split(' ')[0] in ('εἰμί', 'εἰμι'):
            n[2] += 1
            if (t, sec[c[0]][0], form(c[0])) not in FULL: fail('ὥστε with εἰμί as governor at a place nobody has read as its full sense:', t, sec[c[0]][0], form(c[0]))
        if c[1] in KEY and c[0] in sec:
            n[6] += 1
            if not c[2] or any(w(j).lower() not in KEY[c[1]] for j in c[2]): fail(f'words of {c[1]}:', t, sec[c[0]][0], form(c[0]), [w(j) for j in c[2]])
        if c[1] in COMP and c[0] in sec:
            n[7] += 1; read = READ.pop((t, sec[c[0]][0], c[1], form(c[0])), None); now = ' '.join(w(j) for j in c[2]) or '-'
            if read and read[0] != now: fail(f'words of {c[1]} are not those read:', t, sec[c[0]][0], form(c[0]), now, '|', read[0])
            for j in c[2]:
                if par(j) == 'conjunction' or not read and 'genitive' in par(j) and 'genitive' not in par(c[0]) and M and M[j] not in 'nsS' and j not in PRED(d, c[2]): fail(f'word that is neither subject nor predicate in {c[1]}:', t, sec[c[0]][0], form(c[0]), w(j), par(j))
        if c[1] == 'perc' and c[0] in sec:
            n[9] += 1
            if M and M[c[0]] != 'P': fail('the participle of perc has not the member P:', t, sec[c[0]][0], form(c[0]), M[c[0]])
            if len(c) < 4 or not c[3]: fail('perc without a governing word:', t, sec[c[0]][0], form(c[0]))
            if c[0] in c[2]: fail('the participle is a word of its own mark perc:', t, sec[c[0]][0], form(c[0]))
        if c[1] == 'tygx' and c[0] in sec:
            ps_ = [j for j in c[2] if 'participle' in par(j)] if lem(c[0]) in TYGX and c[2] else [c[0]]; n[10] += len(ps_)
            if not ps_ or any('participle' not in par(j) for j in ps_): fail('tygx without a participle:', t, sec[c[0]][0], form(c[0]))
            for j in ps_:
                if M and M[j] != 'P': fail('the participle with τυγχάνω, λανθάνω, φθάνω, διατελέω has not the member P:', t, sec[j][0], form(j), M[j])
                TY.setdefault((t, c[0] if lem(c[0]) in TYGX and c[2] else (c[3] or [None])[0]), set()).add(j)
        if c[1] in ('aci', 'nci') and c[0] in sec:
            n[8] += 1; k = (t, sec[c[0]][0], c[1], form(c[0])); g = GOV.get(k)
            if k in GONE: fail('a mark that was taken out is there again:', *k)
            if not c[3] and (not g or g[1] not in ('none', 'open')) and (k[0], k[1], k[3]) not in BARE: fail('no governing word, and no reason for it in mark_governors_2026-12-29.tsv or infinitives.tsv:', *k)
            if c[3] and g and (g[0] == '-' or w(c[3][0]) != g[0].split('@')[0].split('#')[0]): fail('governing word is not that read:', *k, w(c[3][0]), '|', g[0])
            if set(c[2]) & set(c[3]): fail('the governing word is a word of its own mark:', *k)
        if c[1] == 'aci' and len(c) > 3 and c[3] and lem(c[3][0]) == 'προτρέπω': fail('aci under προτρέπω:', t, sec[c[0]][0], w(c[0]))
    for i, cs in marks.items():
        if i in sec and any(c[1] == 'aci' for c in cs) and any(c[1] in KEY for c in cs): fail('aci beside the article, ὥστε or πρίν:', t, sec[i][0], form(i))
    for i in range(len(W) - 1):
        if w(i).lower() in ('οὐδέν', 'οὐδὲν', 'μηδέν', 'μηδὲν') and w(i + 1) == 'τι' and M and (t, sec[i][0]) not in NOT_PHRASE:
            n[4] += 1
            if M[i] + M[i + 1] != 'da' or 'accusative' not in par(i) or 'accusative' not in par(i + 1): fail('οὐδέν τι:', t, sec[i][0], M[i] + M[i + 1], par(i))
        if any(c[1] == 'perc' and len(c) > 3 and c[3] and lem(c[3][0]) in HEAR for c in marks.get(i, [])) and 'genitive' in par(i) and i in sec:
            n[5] += 1
            for j in range(i + 1, min(i + 16, len(W))):
                if 'participle' in par(j) and par(j).split('genitive')[1:] == par(i).split('genitive')[1:] and j not in marks and w(j - 1) in ('καὶ', 'ἢ') and (t, sec[i][0]) not in APART: fail('joined participle without the mark of the first:', t, sec[j][0], w(i), w(j))
sys.path.insert(0, os.path.join(R, 'tools')); from token_select import one_in; D_ = {}
for l in open(os.path.join(R, 'tools', 'stages', 'participles_tygchano_2027-01-01.tsv'), encoding='utf8'):
    r = l.rstrip('\n').split('\t')
    if l[0] == '#' or r[3] == 'no participle': continue
    if r[0] not in D_: D_[r[0]] = json.load(open(os.path.join(A, 'data', r[0] + '.json'), encoding='utf8'))
    d = D_[r[0]]; p_, _, s_ = r[3].partition('@')
    try: v_, j = one_in(d, r[1], r[2]), one_in(d, s_ or r[1], p_)
    except ValueError as e: fail('participle read with τυγχάνω …: no such word', *r[:4], e); continue
    n[10] += 1
    if (j in TY.get((r[0], v_), ())) != (r[8] == 'yes'): fail('supplementary participle and mark are not as read:', *r[:4], r[8])
if READ: fail('marks read that are not in the data:', sorted(READ)[:5])
print(f'rules of marks: {n[1]} marks with ὅ τι, {n[2]} ὥστε under εἰμί, {n[4]} οὐδέν τι, {n[5]} genitives after hearing, {n[6]} art_inf, hoste_inf, prin, {n[7]} aci, nci, acc_abs, perc, {n[8]} aci, nci with their governing word or the reason why none, {n[9]} perc with the participle P, {n[10]} participles with τυγχάνω, λανθάνω, φθάνω, διατελέω; FAIL: {bad}'); sys.exit(bad > 0)
