#!/usr/bin/env python3
"""Rules of EDITORIAL.md 15 about marks and members that a program can see (29 December 2026). Usage: test_marks_rules.py [DIR with data/]
1. a mark that names ὅ of ὅ τι names τι too; 2. hoste_inf names a form of εἰμί as governor only at the places read (εἰμί in its full sense); 3. the person beside προτρέπω is not S and has no aci;
4. οὐδέν τι, μηδέν τι: οὐδέν accusative d, τι accusative a; 5. participles in the genitive joined by καί, ἤ, τε under one verb of hearing or perceiving: all marked or none (places read otherwise are named);
6. art_inf, hoste_inf, prin: the words are the article, ὥστε (ὡς), πρίν alone, and the infinitive has no aci beside them (its subject is the member S);
7. aci, nci, acc_abs, perc: a word in the genitive only where a reader found it to be the predicate or the subject itself (mark_words_2026-12-29.tsv, or a member n, s, S), and no conjunction; the marks read there and in mark_words_2_2026-12-29.tsv have the words decided there."""
import glob, json, os, sys, unicodedata as ud
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1] if len(sys.argv) > 1 else R; nf = lambda s: ud.normalize('NFC', s); bad = 0; n = [0] * 8
KEY = {'art_inf': {'τὸ', 'τό', 'τοῦ', 'τῷ'}, 'hoste_inf': {'ὥστε', 'ὥστ’', 'ὥσθ’', 'ὡς', 'ὥς'}, 'prin': {'πρὶν', 'πρίν'}}
FULL = {tuple(l.split('\t')[1:4]) for l in open(os.path.join(R, 'tools/stages/syntax_backlog_2026-12-29.tsv'), encoding='utf8') if l.startswith('ὥστε\t') and 'governor kept' in l}
READ = {tuple(r[:4]): (r[5], r[8]) for f in ('mark_words_2026-12-29.tsv', 'mark_words_2_2026-12-29.tsv') for r in (l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools/stages', f), encoding='utf8') if l[0] != '#') if r[8] != 'taken out'}      # the second list holds where both have the mark
READ.pop(('statesman', '301.5', 'aci', 'γίγνεσθαι'), None)      # personal since the second list: nci
COMP = ('aci', 'nci', 'acc_abs', 'perc')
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
                if par(j) == 'conjunction' or not read and 'genitive' in par(j) and 'genitive' not in par(c[0]) and M and M[j] not in 'nsS': fail(f'word that is neither subject nor predicate in {c[1]}:', t, sec[c[0]][0], form(c[0]), w(j), par(j))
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
if READ: fail('marks read that are not in the data:', sorted(READ)[:5])
print(f'rules of marks: {n[1]} marks with ὅ τι, {n[2]} ὥστε under εἰμί, {n[4]} οὐδέν τι, {n[5]} genitives after hearing, {n[6]} art_inf, hoste_inf, prin, {n[7]} aci, nci, acc_abs, perc; FAIL: {bad}'); sys.exit(bad > 0)
