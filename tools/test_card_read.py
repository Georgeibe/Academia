#!/usr/bin/env python3
"""Tests of card_read.py, the program that hands out sheets of word cards and takes the answers: on a small text of its own in a temporary root, through the command line.
Every bad answer must be refused, with a reason and without a traceback, and must write nothing; a good one is recorded, and the state of a section follows from the kept answers and the data alone.
CARD_READ=FILE runs the same cases against another version of the program (so the faults of the first version were shown, December 23, 2026)."""
import json, os, re, shutil, subprocess, sys, tempfile
import importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); cr_ = importlib.import_module('card_read')
HERE = os.path.dirname(os.path.abspath(__file__)); TOOL = os.environ.get('CARD_READ', os.path.join(HERE, 'card_read.py')); T = tempfile.mkdtemp(); ROOT = os.path.join(T, 'root'); bad = n = 0; num = 0
def ok(name, x):
    global bad, n; n += 1
    if not x: bad += 1; print('FAIL', name)
    return x
def put(p, x): p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)); return p
def get(p): p = os.path.join(ROOT, p); return open(p, encoding='utf8').read() if os.path.exists(p) else ''
ART, NOM = 'definite article: nominative singular masculine', 'noun: nominative singular masculine'
TEXT = [('1', 'ὁ παῖς ὁρᾷ τὸν ἵππον, καὶ ὁ ἵππος τρέχει.', [('ὁ', 'ὁ', ART, 't'), ('παῖς', 'παῖς', NOM, 's'), ('ὁρᾷ', 'ὁράω', 'verb: present active indicative, 3rd person singular', 'p'), ('τὸν', 'ὁ', 'definite article: accusative singular masculine', 't'),
          ('ἵππον', 'ἵππος', 'noun: accusative singular masculine', 'o'), ('καὶ', 'καί', 'conjunction', 'c'), ('ὁ', 'ὁ', ART, 't'), ('ἵππος', 'ἵππος', NOM, 's'), ('τρέχει', 'τρέχω', 'verb: present active indicative, 3rd person singular', 'p')]),
        ('2', 'εἰ δέοι, πλοῖα ἂν ἔχοιεν.', [('εἰ', 'εἰ', 'conjunction', 'c'), ('δέοι', 'δέω', 'verb: present active optative, 3rd person singular', 'p'), ('πλοῖα', 'πλοῖον', 'noun: nominative plural neuter', 's'), ('ἂν', 'ἄν', 'particle', '-'), ('ἔχοιεν', 'ἔχω', 'verb: present active optative, 3rd person plural', 'p')]),
        ('3', 'ταῦτα εἶπον.', [('ταῦτα', 'οὗτος', 'demonstrative pronoun: accusative plural neuter', 'o'), ('εἶπον', 'λέγω', 'verb: aorist active indicative, 1st person singular', 'p')])]
def data(text=TEXT, marks=((10, 'ei_opt', [9], [13]), (13, 'pot_opt', [12], []))):
    W, L, P, R, S, a = [], [], [], '', [], 0; ix = lambda l, x: (l.append([x]) if [x] not in l else None, l.index([x]))[1]
    for k, g, C in text:
        for f, l, p, r in C: W.append([f, ix(L, l), ix(P, p)]); R += r
        S.append([k, g, [a + 1, a + len(C)]]); a += len(C)
    return {'pages': [['1', S]], 'W': W, 'L': L, 'P': P, 'R': R, 'C': [list(m) for m in marks]}
def change(k, i, **v):
    """the text with one card changed: lemma, parse, member"""
    X = [(a, g, list(C)) for a, g, C in TEXT]
    for a, g, C in X:
        if a == k: c = C[i]; C[i] = (c[0], v.get('lemma', c[1]), v.get('parse', c[2]), v.get('member', c[3]))
    return X
def run(*a, tool=None):
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'card_read.py'), *a], capture_output=True, text=True, env=dict(os.environ, ANAGNOSIS_ROOT=ROOT, ANAGNOSIS_OUT=os.path.join(T, 'out'))); r.out = r.stdout + r.stderr; return r
LEDGER = 'tools/stages/evidence/demo/cards.read.tsv'; FLAG = '#id\tkey\tfp\tsource\twhat\nmorph:demo:12:πλοῖα\tsec:1.2\tx\tmorpheus\tPARSE: πλοῖον · accusative\n'
def fresh(d=None):
    """an empty ledger, the text as at the beginning"""
    shutil.rmtree(os.path.join(ROOT, 'tools/stages/evidence'), ignore_errors=True); put('data/demo.json', d or data()); put('tools/stages/evidence/demo/A06.items.tsv', FLAG)
def sheet(*opt, key=None):
    global num; num += 1; d = os.path.join(T, f'd{num}'); os.makedirs(d, exist_ok=True); o = list(opt)
    if key is not None: p = os.path.join(d, 'KEY.json'); json.dump({'demo|' + q: v for q, v in key.items()}, open(p, 'w', encoding='utf8'), ensure_ascii=False); o += ['--key', p]
    r = run('pack', d, 'demo', *o); return d, r
def code_of(d, n='demo.01'): p = os.path.join(d, n + '.meta.json'); return json.load(open(p, encoding='utf8')).get('code') if os.path.exists(p) else None
def coded(d, text): c = code_of(d); return re.sub(r'(?m)^(END\t\w+)$', r'\1\t' + c, text) if c else text          # an honest reader copies the code of his sheet
def take(d, text, rid='r1', role='first', *opt):
    a = os.path.join(d, rid + '.ans.tsv'); open(a, 'w', encoding='utf8').write(coded(d, text)); return run('take', d, 'demo.01', a, '--by', 'agent', '--id', rid, '--role', role, *opt)
def states():
    r = run('coverage', 'demo', '--list'); m = {l.split('\t')[1]: l.split('\t')[2] for l in r.stdout.split('\n') if l.startswith('demo\t')}; return [m.get(f'1.{i}', 'confirmed') for i in (1, 2, 3)]
def L(*x): return '\t'.join(x)
for f in ('stages.py', 'safe_store.py', 'table_check.py', 'nominal_forms.py'): put('tools/' + f, open(os.path.join(HERE, f), encoding='utf8').read())
put('tools/card_read.py', open(TOOL, encoding='utf8').read()); put('tools/stages/works.tsv', 'demo|plato|managed|\n'); put('js/app.js', open(os.path.join(HERE, '..', 'js', 'app.js'), encoding='utf8').read())
for f in ('nouns', 'adjs', 'prons', 'gov'): put(f'data/{f}.json', {})
put('data/words.json', {'W': [], 'P': [[p] for p in (NOM, 'definite article: accusative plural feminine', 'verb: aorist active optative, 3rd person plural', 'relative pronoun: vocative dual neuter', 'demonstrative pronoun: dative', 'crasis of ὁ + ἀνήρ · adjective: subjunctive passive')]})   # the parses other texts have
put('data/verbs/a.json', {}); put('tools/stages/registry.json', '{}')
FIX = L('1.2', 'πλοῖα', 'FIX', '', 'noun: accusative plural neuter', 'o', 'object of ἔχοιεν'); F1 = L('F1', 'FIX', 'object'); END = 'END\t3\n'; GOOD = FIX + '\n' + F1 + '\n' + END; NONE = L('F1', 'OK', 'nominative') + '\n' + END

# ---------- a good answer, then every bad one
fresh(); d, r = sheet(); txt = open(os.path.join(d, 'demo.01.txt'), encoding='utf8').read()
ok('the sheet shows Greek with punctuation, marks, the open item', 'Greek: εἰ δέοι, πλοῖα ἂν ἔχοιεν.' in txt and 'mark ei_opt: εἰ ← ἔχοιεν @ δέοι' in txt and 'F1 πλοῖα:' in txt)
def refused(name, text, say='', d=d, **k):
    was = get(LEDGER); r = take(d, text, **k); return ok(f'{name}: refused, nothing written ({(r.out.strip().splitlines() or [""])[-1][:90]})', r.returncode and get(LEDGER) == was and 'Traceback' not in r.out) and ok(f'{name}: the reason is given: {r.out[:300]}', say in r.out)
extra = lambda *x: L(*x) + '\n' + GOOD
for name, text, say in (
    ('END missing', FIX + '\n' + F1 + '\n', 'no END line'), ('END with a wrong number', GOOD.replace('END\t3', 'END\t2'), 'number of sections'), ('END twice', GOOD + END, 'more than one END'), ('END not last', END + FIX + '\n' + F1 + '\n', 'lines after END'),
    ('END with a word for the number', GOOD.replace('END\t3', 'END\tthree'), 'number of sections'), ('END without a number', GOOD.replace('END\t3', 'END'), 'number of sections'), ('an empty answer', '', 'no END line'),
    ('section not on the sheet', extra('9.9', 'παῖς', 'FIX', '', '', 'o', 'x'), 'not on the sheet'), ('a line that is no line', 'Here are my findings:\n' + GOOD, 'not on the sheet'), ('too few fields', extra('1.1', 'παῖς', 'FIX', 'o'), 'fields instead of 7'), ('unknown verdict', extra('1.1', 'παῖς', 'WRONG', '', '', 'o', 'x'), 'verdict'),
    ('no reason', GOOD.replace('object of ἔχοιεν', ''), 'no reason'), ('word not in the section', extra('1.1', 'πλοῖα', 'FIX', '', '', 'o', 'x'), 'does not stand in the section'), ('word twice there, without #n', extra('1.1', 'ὁ', 'FIX', '', 'relative pronoun: nominative singular masculine', '', 'x'), '#n'),
    ('#0', extra('1.1', 'ὁ#0', 'ALT', '', '', 's', 'x'), 'times'), ('#-1', extra('1.1', 'ὁ#-1', 'ALT', '', '', 's', 'x'), 'times'), ('#3 of two', extra('1.1', 'ὁ#3', 'ALT', '', '', 's', 'x'), 'times'), ('# without a number', extra('1.1', 'ὁ#', 'ALT', '', '', 's', 'x'), 'times'),
    ('F answered twice', GOOD.replace(F1, F1 + '\n' + F1), 'answered twice'), ('F not on the sheet', extra('F7', 'OK', 'x'), 'not on the sheet'), ('F without an answer', GOOD.replace(F1 + '\n', ''), 'has no answer'), ('F with ALT', GOOD.replace('F1\tFIX', 'F1\tALT'), 'only OK or FIX'), ('F without a reason', GOOD.replace('F1\tFIX\tobject', 'F1\tFIX\t'), 'no reason'),
    ('F FIX without its line', L('1.1', 'παῖς', 'FIX', '', '', 'n', 'x') + '\n' + F1 + '\n' + END, 'without a FIX line'), ('F FIX with only an ALT', GOOD.replace('πλοῖα\tFIX', 'πλοῖα\tALT'), 'without a FIX line'),
    ('FIX that changes nothing', extra('1.1', 'παῖς', 'FIX', 'παῖς', NOM, 's', 'x'), 'changes nothing'), ('FIX with nothing to put', extra('1.1', 'παῖς', 'FIX', '', '', '', 'x'), 'changes nothing'), ('two lines that contradict', extra('1.2', 'πλοῖα', 'FIX', '', 'noun: vocative plural neuter', '', 'x'), 'contradicts'), ('FIX and ASK on one word', extra('1.2', 'πλοῖα', 'ASK', '', '', '', 'x'), 'contradicts'),
    ('F OK, and a FIX of what was asked', GOOD.replace('F1\tFIX', 'F1\tOK'), 'OK, but'), ('F FIX, and only another field changed', GOOD.replace('noun: accusative plural neuter', ''), 'what was asked (lemma, parse)'), ('F FIX, and only a mark of the word changed', L('1.2', 'mark+ aci: πλοῖα ← ἔχοιεν', 'FIX', '', '', '', 'x') + '\n' + F1 + '\n' + END, 'what was asked'),
    ('a parse of words no parse has', extra('1.1', 'παῖς', 'FIX', '', 'blah blah', '', 'x'), 'parse not understood'), ('a parse with one such word', extra('1.1', 'παῖς', 'FIX', '', 'noun: nominativ singular masculine', '', 'x'), "'nominativ'"), ('a Greek word for a parse', extra('1.1', 'παῖς', 'FIX', '', 'ἵππος', '', 'x'), 'parse not understood'),
    ('unknown member', extra('1.1', 'παῖς', 'FIX', '', '', 'q', 'x'), 'not understood'),
    ('mark without words', extra('1.2', 'mark pot_opt', 'FIX', '', '', '', 'x'), 'not of the form'), ('mark with an unknown code', extra('1.2', 'mark pot: ἂν', 'FIX', '', '', '', 'x'), 'no mark'), ('mark that is not there', extra('1.2', 'mark aci: πλοῖα', 'FIX', '', '', '', 'x'), 'no marks aci'),
    ('mark with a word that is not there', extra('1.2', 'mark pot_opt: ἵππος', 'FIX', '', '', '', 'x'), 'have these words'), ('mark+ with an unknown code', extra('1.2', 'mark+ nonsense: πλοῖα', 'FIX', '', '', '', 'x'), 'no mark'), ('mark+ with a word that is not there', extra('1.2', 'mark+ aci: ἵππον', 'FIX', '', '', '', 'x'), 'does not stand'),
    ('mark+ that is there', extra('1.2', 'mark+ pot_opt: ἂν', 'FIX', '', '', '', 'x'), 'there already'), ('mark+ with a word that stands twice', extra('1.1', 'mark+ nci: ὁ ← ὁρᾷ', 'FIX', '', '', '', 'x'), '#n')): refused(name, text, say)
a = os.path.join(d, 'x.ans.tsv'); open(a, 'w', encoding='utf8').write(GOOD); r = run('take', d, 'demo.01', a, '--by', 'agent'); ok('without the reader\'s name: refused', r.returncode and not get(LEDGER))
r = take(d, GOOD.replace(END, L('1.2', 'mark+ aci: πλοῖα ← ἔχοιεν', 'FIX', '', '', '', 'x') + '\n' + L('1.2', 'mark pot_opt: ἂν', 'FIX', '', '', '', 'x') + '\n' + L('1.1', 'ὁ #2', 'ALT', '', 'demonstrative pronoun: nominative singular masculine', '', 'x') + '\n' + END), 'r0')
ok('a good answer with every kind of line is taken: ' + r.out[:200], r.returncode == 0 and len(get(LEDGER).splitlines()) == 4)
one = [l.split('\t') for l in get(LEDGER).splitlines()[1:]]; ok('its lines name role, reader, hashes and the kept answer', all(len(x) == 13 and x[7:9] == ['first', 'r0'] for x in one) and get(f'tools/stages/evidence/demo/cards_answers/{one[0][11]}.ans.tsv').endswith(coded(d, END)))
refused('the same answer again', GOOD, 'already', rid='r0')
fresh(); d, _ = sheet(); r = take(d, FIX.replace('noun: accusative plural neuter', '') + '\n' + NONE); ok('F OK beside a correction of the member only: the parse that was asked stays: ' + r.out[-200:], r.returncode == 0)
fresh(); d, _ = sheet(); r = take(d, L('1.1', 'παῖς', 'FIX', '', 'crasis of ὁ + παῖς · noun: nominative singular masculine', '', 'x') + '\n' + GOOD); ok('a crasis of words no text has yet: taken', r.returncode == 0)
fresh(); put('tools/stages/evidence/demo/A12.items.tsv', FLAG.split('\n')[0] + '\ngram:case_role:demo:1.2:12:πλοῖα\tsec:1.2\tx\tgrammar\tcase_role: πλοῖα: sentence member = subject\n'); put('tools/stages/evidence/demo/A06.items.tsv', ''); d, _ = sheet(); M1 = FIX.replace('noun: accusative plural neuter', '') + '\n'
refused('an item about the member: OK, and a FIX of the member', M1 + NONE, 'OK, but', d=d); r = take(d, M1 + F1 + '\n' + END); ok('… FIX with it: taken: ' + r.out[-200:], r.returncode == 0)

# ---------- the sheet as it was made, and its neighbours
fresh(); d, _ = sheet('--words', '5'); X12 = lambda **g: data([(k, g.get('s' + k, t), C) for k, t, C in TEXT]); a = os.path.join(d, 'n.ans.tsv'); open(a, 'w', encoding='utf8').write(L('F1', 'OK', 'x') + f'\nEND\t1\t{code_of(d, "demo.02")}\n'); n2 = lambda: run('take', d, 'demo.02', a, '--by', 'agent', '--id', 'n')
for name, x in (('before', X12(s1='ὁ παῖς ὁρᾷ τὸν ἵππον, καὶ ὁ ἵππος τρέχει;')), ('after', X12(s3='ταῦτα, εἶπον.'))): put('data/demo.json', x); r = n2(); ok(f'only the section {name} it changed: refused: {r.out[-150:]}', r.returncode and 'changed since the sheet was made' in r.out and not get(LEDGER))
put('data/demo.json', data()); ok('… and as it was: taken', n2().returncode == 0 and len(get(LEDGER).splitlines()) == 2)
def edit(d, **v): p = os.path.join(d, 'demo.01.meta.json'); m = json.load(open(p, encoding='utf8')); m.update(v); [m.pop(k) for k in v if v[k] is None]; json.dump(m, open(p, 'w', encoding='utf8'), ensure_ascii=False)
fresh(); d, _ = sheet('--trial'); edit(d, kind='plain'); refused('a trial edited to a plain sheet', GOOD, 'changed after it was made', d=d); os.rename(os.path.join(d, 'r1.ans.tsv'), os.path.join(d, 'demo.01.ans.tsv')); r = run('replay', d, '--record', 'first'); ok('… nor through replay', 'changed after it was made' in r.out and not get(LEDGER))
for v in ({'role': 'second'}, {'planted': 1}, {'commit': 'x'}, {'flags': {}}): fresh(); d, _ = sheet(); edit(d, **v); refused(f'.meta.json with another {list(v)[0]}', GOOD, 'changed after it was made', d=d, role=v.get('role', 'first'))
fresh(); d, _ = sheet(); edit(d, seal=None, role=None); refused('a sheet whose seal was taken away', GOOD, 'without seal', d=d)

for v in ({'seal': None, 'role': None}, {'seal': None, 'role': None, 'code': None}, {'code': None}): fresh(); d, _ = sheet(); edit(d, **v); open(os.path.join(d, 'demo.01.ans.tsv'), 'w', encoding='utf8').write(GOOD); r = run('replay', d, '--record', 'first', '--id', 'r1'); ok(f'… nor through replay --record, {len(v)} fields taken away: ' + r.out[-200:], 'pack it again' in r.out + '' or 'changed after it was made' in r.out); ok('… and nothing is recorded', not get(LEDGER))

# ---------- an answer belongs to one sheet and one reader (review of December 23, 2026)
fresh(); d, _ = sheet(); d2, _ = sheet(); raw_ = lambda d, t, rid, role='first': (open(os.path.join(d, 'raw.tsv'), 'w', encoding='utf8', newline='').write(t), run('take', d, 'demo.01', os.path.join(d, 'raw.tsv'), '--by', 'agent', '--id', rid, '--role', role))[1]
r = raw_(d2, coded(d, GOOD), 'r1'); ok('the answer to another sheet of the same sections: refused', r.returncode and 'another sheet' in r.out and not get(LEDGER)); r = raw_(d2, GOOD, 'r1'); ok('an answer without the code: refused', r.returncode and 'the code of the sheet' in r.out and not get(LEDGER))
r = raw_(d, coded(d, GOOD), 'r1'); was = get(LEDGER); ok('the answer with the code of its sheet: taken', r.returncode == 0 and was)
for nm, t in (('with a blank line', '\n' + coded(d, GOOD)), ('with other line ends', coded(d, GOOD).replace('\n', '\r\n'))): r = raw_(d, t, 'r2'); ok(f'a copy {nm} under another name: refused: {r.out[-120:]}', r.returncode and 'answered already' in r.out and get(LEDGER) == was)
e, _ = sheet('--role', 'second'); r = raw_(e, coded(d, GOOD), 'r2', 'second'); ok('… nor as the answer to the sheet of the second reader', r.returncode and get(LEDGER) == was); r = raw_(e, coded(e, GOOD), 'r2', 'second'); ok('two readers with the same findings, each with his own sheet: both count', r.returncode == 0 and len(get(LEDGER).splitlines()) == 7)
a = os.path.join(d, 'u16.tsv'); open(a, 'w', encoding='utf16').write(GOOD); r = run('take', d, 'demo.01', a, '--by', 'agent', '--id', 'u'); ok('an answer that is not UTF-8: refused without a traceback', r.returncode and 'Traceback' not in r.out and 'UTF-8' in r.out)
fresh(); d, _ = sheet(); refused('a lemma that is none', L('1.1', 'παῖς', 'FIX', 'blah 123', '', '', 'x') + '\n' + GOOD, 'lemma not understood', d=d)
# a kept sheet changed by hand proves nothing
fresh(); d, _ = sheet(); take(d, GOOD); import gzip, glob as G_; g_ = G_.glob(os.path.join(ROOT, 'tools/stages/evidence/demo/cards_answers/*.sheet.json.gz'))[0]; m_ = json.loads(gzip.open(g_).read()); m_['commit'] = 'x'; open(g_, 'wb').write(gzip.compress(json.dumps(m_, ensure_ascii=False).encode())); ok('a kept sheet changed by hand: its reading no longer counts', states() == ['changed since'] * 3)
# a mark nobody proposed is not explained by a mark taken away
fresh(); d, _ = sheet(); NOPOT = GOOD.replace(END, L('1.2', 'mark pot_opt: ἂν', 'FIX', '', '', '', 'x') + '\n' + END); take(d, NOPOT); e, _ = sheet('--role', 'second'); take(e, NOPOT.replace('object of', 'the object of'), 'r2', 'second')
put('data/demo.json', data(change('2', 2, parse='noun: accusative plural neuter', member='o'), marks=((10, 'ei_opt', [9], [13]),))); s1 = states(); put('data/demo.json', data(change('2', 2, parse='noun: accusative plural neuter', member='o'), marks=((10, 'ei_opt', [9], [13]), (13, 'aci', [12], [])))); ok(f'the mark is taken away as both ask: {s1}; another one is put there that nobody read: open: {states()}', s1[1] == 'confirmed' and states()[1] == 'open')

# ---------- several at once
fresh(); P_ = []; D_ = [sheet()[0] for i in range(7)]
for i in range(8): d = D_[min(i, 6)]; a = os.path.join(d, f'c{i}.ans.tsv'); open(a, 'w', encoding='utf8').write(coded(d, GOOD.replace('object of', f'{min(i, 6)}: object of'))); P_.append(['take', d, 'demo.01', a, '--by', 'agent', '--id', f'c{i}'])
P_ = [subprocess.Popen([sys.executable, os.path.join(ROOT, 'tools', 'card_read.py'), *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=dict(os.environ, ANAGNOSIS_ROOT=ROOT, ANAGNOSIS_OUT=os.path.join(T, 'out'))) for a in P_]; o = [p.communicate()[0] for p in P_]
x = [l.split('\t') for l in get(LEDGER).splitlines()[1:]]; ok(f'eight takes at once, two of them the same answer: seven recorded, no line lost ({len(x)} of 21)', len(x) == 21 and len({r[12] for r in x}) == 7 and sum(p.returncode == 0 for p in P_) == 7 and sum('in the ledger already' in y for y in o) == 1)

# ---------- states
for a_, b_, f_, x_ in ((('πρῶτος', 'adverb'), ('πρῶτος', 'adverb (superlative)'), 'πρῶτον', True), (('πρῶτος', 'adjective: accusative singular neuter'), ('πρῶτος', 'adjective: accusative singular neuter (superlative)'), 'πρῶτον', True), (('πρῶτος', 'adverb'), ('πρῶτος', 'adjective: accusative singular neuter (superlative)'), 'πρῶτον', False), (('πρῶτος', 'adjective: accusative singular masculine'), ('πρῶτος', 'adjective: accusative singular neuter (superlative)'), 'πρῶτον', False),
                      (('πρότερος', 'adverb'), ('πρότερος', 'adverb (superlative)'), 'πρότερον', False), (('ὕστερος', 'adverb (superlative)'), ('ὕστατος', 'adverb (superlative)'), 'ὕστατα', True), (('ὕστερος', 'adverb (comparative)'), ('ὕστατος', 'adverb (superlative)'), 'ὕστερον', False), (('ὕστερος', 'adverb (superlative)'), ('ὕστατος', 'adverb (superlative)'), 'ὕστερα', False), (('πρῶτος', 'adjective: dative singular neuter (comparative)'), ('πρῶτος', 'adjective: dative singular neuter (superlative)'), 'πρώτῳ', False)):
    ok(f'a rule of the owner accounts for {a_} → {b_}: {x_}', cr_.ruled(a_, b_, f_) == x_)
ok('… also in the dual', cr_.ruled(('πρῶτος', 'adjective: nominative dual (dualis) masculine'), ('πρῶτος', 'adjective: nominative dual (dualis) masculine (superlative)'), 'πρώτω'))
def sec_(l_, p_, r_='d'): return {'cards': [['πρῶτον', l_, p_, r_, '']], 'marks': [], 'greek': 'πρῶτον', 'before': '', 'after': '', 'outside': {}, 'start': 0}
def st_(now, *R_): return cr_.settle(now, [{'role': o, 'id': o, 'sha': o, 'form': 2, 'x': x, 'props': P_, 'asked': {}} for o, x, P_ in R_])
OLD_, NEW_ = sec_('πρῶτος', 'adverb'), sec_('πρῶτος', 'adverb (superlative)'); want_ = lambda was, v: [{'k': '1', 'verdict': 'FIX', 'word': 0, 'was': was, 'new': [was[0], was[1], v, *was[3:]]}]
ok('read before the rule by two readers, changed by the rule alone: still confirmed', st_(NEW_, ('first', OLD_, []), ('second', OLD_, []))['state'] == 'confirmed')
ok('a reader who sees the new card and objects to the degree is not passed over', st_(NEW_, ('first', NEW_, want_(NEW_['cards'][0], 'adverb')), ('second', NEW_, []))['state'] == 'open')
ok('a proposal in the old wording, entered and then completed by the rule, is entered', st_(NEW_, ('first', sec_('πρῶτος', 'adjective: accusative singular neuter'), want_(sec_('πρῶτος', 'adjective: accusative singular neuter')['cards'][0], 'adverb')))['state'] == 'corrected')
ok('the rule covers no other member', st_(sec_('πρῶτος', 'adverb (superlative)', 'o'), ('first', OLD_, []), ('second', OLD_, []))['state'] == 'open')
# an earlier decision of a third reader does not silence who comes after him: he judged what he was asked, not what is proposed later (X. Smp. 4.55 σου ἤκουον εὐχομένου, found by an independent audit on 28 December 2026)
MK_ = dict(sec_('πρῶτος', 'adverb'), cards=[[w, '', '', 'i', ''] for w in ('σου', 'ἤκουον', 'εὐχομένου')]); PM_ = [{'k': '1', 'verdict': 'FIX', 'mark+': ['perc', [0, 1, 2]], 'text': 'x', 'why': 'x'}]; TM_ = ('p', json.dumps(['perc', [0, 1, 2]])); TW_ = ('w', 0, 3)
def rd_(o, i, P_=(), A_=None, x=MK_): return {'role': o, 'id': i, 'sha': i, 'form': 2, 'x': x, 'props': list(P_), 'asked': A_ or {}}
def member_(v): return [{'k': '1', 'verdict': 'FIX', 'word': 0, 'was': MK_['cards'][0], 'new': [*MK_['cards'][0][:3], v, '']}]
R1_, R2_, C_ = rd_('first', 'a', PM_), rd_('second', 'b', PM_), rd_('third', 'c', (), {TM_: ['change']}); w_ = lambda *R_: cr_.settle(MK_, list(R_))
e = w_(R1_, R2_, C_); ok('two propose a mark, the third refuses it: settled', e['state'] == 'confirmed' and not e['why'])
e = w_(R1_, R2_, C_, rd_('third', 'n', PM_)); ok(f'a later third reader proposes it again without having been asked: open, a question for the next: {e["state"]}', e['state'] == 'open' and [t for t, _ in e['ask']] == [TM_])
e = w_(R1_, R2_, C_, rd_('third', 'n', PM_), rd_('third', 'l', (), {TM_: ['change']})); ok('until somebody is asked about it after that', e['state'] == 'confirmed' and not e['why'])
e = w_(R1_, R2_, rd_('third', 'n', PM_), C_); ok('a decision after the proposal settles it, as before', e['state'] == 'confirmed')
e = w_(R1_, R2_, C_, rd_('third', 'n', [dict(PM_[0], verdict='ASK', target=TM_)])); ok('also a question of the later reader is not dropped', e['state'] == 'open')
e = w_(R1_, C_, rd_('second', 'b', PM_)); ok('a first or second reading made after the decision is new evidence too', e['state'] == 'open')
e = w_(rd_('first', 'a'), rd_('second', 'b'), rd_('third', 'c', (), {TW_: ['o']}), rd_('third', 'n', member_('d'))); ok('another value for the same field, later than the decision: open', e['state'] == 'open')
e = w_(rd_('first', 'a'), rd_('second', 'b'), rd_('third', 'n', member_('d')), rd_('third', 'c', (), {TW_: ['o']})); ok('a later decision about another value of the field does not refuse a value it was not shown', e['state'] in ('open', 'read') and e['why'])
e = w_(rd_('first', 'a'), rd_('second', 'b'), rd_('third', 'n', member_('d')), rd_('third', 'c', (), {TW_: ['o', 'd']})); ok('… and does when it was shown', e['state'] == 'confirmed' and not e['why'])
e = w_(rd_('first', 'a'), rd_('second', 'b'), rd_('third', 'c', (), {TW_: ['o']}), rd_('third', 'n', member_('i'))); ok('a later proposal that stands in the text already asks nothing', e['state'] == 'confirmed')
e = w_(rd_('first', 'a'), rd_('second', 'b'), rd_('third', 'c', member_('d'), {TW_: ['o']})); ok('the own proposal of the reader who decided waits to be entered, no question', e['state'] == 'read')
# a mark entered against the last word of a third reader (Pl. Smp. 198c ἐνενόησα καταγέλαστος ὤν, refused on 24 December because "perc is accusative + participle", entered after the decision of 28 December): the refusal is no proof of what stands now
MN_ = dict(MK_, marks=[[2, 'perc', [0], [1]]]); NT_ = ('+', json.dumps([2, 'perc', [0], [1]])); wn_ = lambda *R_: cr_.settle(MN_, list(R_))
e = wn_(R1_, R2_, C_); ok(f'refused by the last reader and entered all the same: open, the new mark is the question: {e["state"]}', e['state'] == 'open' and [t for t, _ in e['ask']] == [NT_])
e = wn_(R1_, R2_, C_, rd_('third', 'l', (), {NT_: ['now']}, x=MN_)); ok('until a reader is asked about it as it stands', e['state'] == 'confirmed' and not e['why'])
e = wn_(R1_, R2_, C_, rd_('third', 'n', PM_)); ok('… or a later third reader proposes it', e['state'] == 'confirmed')
e = wn_(R1_, R2_, rd_('third', 'c', PM_, {TM_: ['change']})); ok('asked and proposed by the same reader: entered', e['state'] == 'confirmed')
e = wn_(R1_, R2_, rd_('third', 'n', PM_), C_); ok('proposed first and refused afterwards: open', e['state'] == 'open')
fresh(); d, _ = sheet(); ok('not read', states() == ['not read'] * 3); take(d, GOOD); ok('read: the proposal is not entered; without a proposal nothing is left to do', states() == ['corrected', 'read', 'corrected'])
DONE = data(change('2', 2, parse='noun: accusative plural neuter', member='o')); put('data/demo.json', DONE); ok('corrected: entered as proposed', states() == ['corrected'] * 3)
put('data/demo.json', data(change('2', 2, parse='noun: vocative plural neuter', member='o'))); ok('entered otherwise than proposed: open', states()[1] == 'open'); put('data/demo.json', DONE)
refused('the sheet of an older state', GOOD.replace('object of', 'the object of'), 'changed since the sheet was made', rid='r9')
e, r = sheet('--role', 'second'); ok('second: every section with a first reading', '3 sections' in r.stdout); was = get(LEDGER); refused('the first reader as the second', NONE, 'not an independent', d=e, rid='r1', role='second')
refused('the first reader as the second, in capitals', NONE, 'not an independent', d=e, rid='R1', role='second'); refused('a sheet for the second reader as a first reading', NONE, 'packed for a second reading', d=e, rid='r2')
r = take(e, NONE.replace('nominative', 'accusative'), 'r2', 'second'); ok('the second reading is added, the first one stays', get(LEDGER).startswith(was) and len(get(LEDGER).splitlines()) == 7); ok('confirmed: two readers, nothing left', states() == ['confirmed'] * 3)
DF_ = 'tools/stages/card_deferred.tsv'; put(DF_, '# x\ndemo\t1.2\tπλοῖα\ta class not made yet\tTODO.md, row 54\n'); o = run('coverage', '--list'); ok('a question put off for the whole site: the section is not confirmed, and the reason is named', states() == ['confirmed', 'open', 'confirmed'] and 'put off: πλοῖα: a class not made yet (TODO.md, row 54)' in o.stdout)
q_, r = sheet('--role', 'third'); ok('… and nobody is asked about it now', not os.path.exists(os.path.join(q_, 'demo.01.txt')))
put(DF_, 'demo\t1.2\tοὐδέν\tx\ty\n'); o = run('coverage', '--list'); ok('a word that does not stand there is refused, not passed over: ' + (o.stdout + o.stderr)[-150:], o.returncode != 0 and 'οὐδέν' in o.stdout + o.stderr); os.remove(os.path.join(ROOT, DF_)); ok('taken away: as before', states() == ['confirmed'] * 3)
for name, x, want, st in (('a syntax mark', data(change('2', 2, parse='noun: accusative plural neuter', member='o'), ((10, 'ei_opt', [9], [13]),)), 1, 'open'), ('the punctuation', data([(k, g.replace('ταῦτα εἶπον.', 'ταῦτα, εἶπον.'), C) for k, g, C in change('2', 2, parse='noun: accusative plural neuter', member='o')]), 2, 'changed since')):
    put('data/demo.json', x); ok(f'{name} changed: no longer read', states()[want] == st)
put('data/demo.json', DONE); x = get(LEDGER); put(LEDGER, x.replace('\tr2\t', '\tR1\t')); ok('r1 and R1 in the ledger are one reader', states()[0] == 'corrected'); put(LEDGER, x.replace('\tsecond\tr2', '\tthird\tr2')); ok('a line in another role than its sheet proves nothing', 'line without its proof' in run('coverage', 'demo', '--list').stdout); put(LEDGER, x)
p = get(LEDGER).splitlines()[1].split('\t')[-2]; f = f'tools/stages/evidence/demo/cards_answers/{p}.ans.tsv'; x = get(f); put(f, NONE); ok('an answer altered afterwards proves nothing', states()[0] != 'confirmed'); put(f, x)
put('tools/stages/evidence/demo/A06.items.tsv', FLAG + 'morph:demo:2:παῖς\tsec:1.1\tx\tmorpheus\tPARSE: παῖς · vocative\n'); ok('a program has a new question about a section: open', states() == ['open', 'confirmed', 'confirmed'])
# two readers differ, one asks → the third decides
fresh(); d, _ = sheet(); take(d, GOOD.replace(FIX, FIX + '\n' + L('1.3', 'εἶπον', 'ASK', '', '', '', '1st singular or 3rd plural?')), 'r1'); ok('ASK: open', states() == ['corrected', 'read', 'open'])
e, _ = sheet('--role', 'second'); r = take(e, NONE, 'r2', 'second'); ok('two readers differ: open', states() == ['confirmed', 'open', 'open'])
e, r = sheet('--role', 'third'); x = open(os.path.join(e, 'demo.01.txt'), encoding='utf8').read(); ok('the third gets only what is open, as F-items', '## 1.1' not in x and 'F1 πλοῖα: readers differ' in x and 'F2 εἶπον: readers differ or ask: question' in x)
T3 = L('F1', 'OK', 'x') + '\n' + L('F2', 'OK', 'x') + '\n'; refused('the third: OK, and a FIX of what the readers differ about', FIX + '\n' + T3 + 'END\t2\n', 'OK, but', d=e, rid='r3', role='third'); refused('the third: FIX, and a line on a mark', L('1.2', 'mark+ aci: πλοῖα ← ἔχοιεν', 'FIX', '', '', '', 'x') + '\n' + T3.replace('F1\tOK', 'F1\tFIX') + 'END\t2\n', 'what was asked', d=e, rid='r3', role='third')
r = take(e, L('F1', 'OK', 'x') + '\n' + L('1.3', 'εἶπον', 'FIX', '', 'verb: aorist active indicative, 3rd person plural', '', 'they') + '\n' + L('F2', 'FIX', 'they') + '\nEND\t2\n', 'r3', 'third'); ok('decided: the card stays = confirmed; to be entered = read', states() == ['confirmed', 'confirmed', 'read'])
q_, _ = sheet('--role', 'third'); ok('a proposal not entered is not asked again by itself', not os.path.exists(os.path.join(q_, 'demo.01.txt'))); q_, _ = sheet('--role', 'third', '--pending'); x = open(os.path.join(q_, 'demo.01.txt'), encoding='utf8').read(); ok('--pending: the proposal nobody entered, as a question', '## 1.3' in x and '## 1.1' not in x and 'F1 εἶπον' in x)
refused('a sheet with the earlier proposals as a second, blind reading', L('F1', 'OK', 'x') + '\nEND\t1\n', 'packed for a third reading', d=q_, rid='r4', role='second'); os.rename(os.path.join(q_, 'r4.ans.tsv'), os.path.join(q_, 'demo.01.ans.tsv')); r = run('replay', q_, '--record', 'second', '--id', 'r4'); ok('… nor through replay: ' + r.out[:200], 'packed for a third reading' in r.out)
KEEP_ = get(LEDGER); r = take(q_, L('F1', 'OK', 'the card stays: 1st singular') + '\nEND\t1\n', 'r4', 'third'); ok('… refused by the last reader: nothing is left to enter', r.returncode == 0 and states() == ['confirmed'] * 3); put(LEDGER, KEEP_)
put('data/demo.json', data(change('3', 1, parse='verb: aorist active indicative, 3rd person plural'))); ok('entered: confirmed by arbitration', states() == ['confirmed'] * 3)
put('data/demo.json', data(change('2', 2, parse='noun: accusative plural neuter', member='o'))); ok('entered against the decision: open', states()[1] == 'open')
# a question about a syntax mark
fresh(); d, _ = sheet(); take(d, GOOD.replace(END, L('1.2', 'mark pot_opt: ἂν', 'FIX', '', '', '', 'x') + '\n' + END)); e, _ = sheet('--role', 'second'); take(e, GOOD.replace('object of', 'it is the object of'), 'r2', 'second'); e, _ = sheet('--role', 'third'); Q = L('1.2', 'mark pot_opt: ἂν', 'FIX', '', '', '', 'x') + '\n'; Z = 'END\t1\n'
ok('the readers differ about the mark only', 'F1 ἔχοιεν: readers differ' in open(os.path.join(e, 'demo.01.txt'), encoding='utf8').read()); refused('the mark stays, and a FIX of it', Q + L('F1', 'OK', 'x') + '\n' + Z, 'OK, but', d=e, rid='r3', role='third'); refused('the mark is wrong, and only the card changed', L('1.2', 'ἔχοιεν', 'FIX', '', '', 'n', 'x') + '\n' + L('F1', 'FIX', 'x') + '\n' + Z, 'what was asked', d=e, rid='r3', role='third')
r = take(e, L('1.2', 'mark+ aci: πλοῖα ← ἔχοιεν', 'FIX', '', '', '', 'x') + '\n' + L('F1', 'OK', 'x') + '\n' + Z, 'r3', 'third'); ok('the mark stays, and another one is missing: no contradiction: ' + r.out[-200:], r.returncode == 0)
# lines of the first form
fresh(); C = data(); sys.path.insert(0, HERE)
import card_read as M
# two items of one section about the same missing mark, the readers' lines naming a word more or less: the word that does not belong to it stays as it is
P_ = lambda *w: ('p', json.dumps(['hoste_inf', list(w)])); ok('a missing mark accepted without the word asked about: OK for that word is no contradiction', not M.touches(P_(1, 2, 3), P_(2, 3), 1, True)); ok('… but it is one for a word of the mark', M.touches(P_(1, 2, 3), P_(2, 3), 2, True) and M.touches(P_(2, 3), P_(1, 2, 3), 2, True))
H = M.hashed(C); put(LEDGER, '#file\tsection\twords\tcorrections\tread by\tdate\thash of the cards\n' + ''.join(f'demo\t{k}\t3\t0\tagent\t2026-12-23\t{h}\n' for k, h in H.items())); r = run('coverage', 'demo')
ok('old lines are shown apart', states() == ['old proof'] * 3 and 'answers not linked' in r.stdout); d, r = sheet(); ok('and are not packed again, which is said', 'old proof' in r.stdout and not os.path.exists(os.path.join(d, 'demo.01.txt')))
d, r = sheet('--old'); was = get(LEDGER).splitlines()[1:]; take(d, GOOD); ok('a new line stands beside the old one', get(LEDGER).splitlines()[1:4] == was and states()[0] == 'corrected')

# ---------- planted errors
ACC = 'noun: accusative singular masculine'; K1 = {'1.1|1': ['παῖς', 'παῖς', ACC, 's', '']}; RIGHT = L('1.1', 'παῖς', 'FIX', '', NOM, '', 'x') + '\n'
fresh(); d, r = sheet(key=K1); ok('the sheet shows the wrong card', 'παῖς‹N acc sg m/s›' in open(os.path.join(d, 'demo.01.txt'), encoding='utf8').read()); m = json.load(open(os.path.join(d, 'demo.01.meta.json'), encoding='utf8')); ok('its record says so', m.get('kind') == 'with planted errors' and m['key']['sha'])
refused('the only planted error missed', GOOD, '75 % are needed', d=d); refused('a remark on that word without the right value', L('1.1', 'παῖς', 'FIX', '', '', 'o', 'x') + '\n' + GOOD, 'right value was not named', d=d); refused('ASK on it', L('1.1', 'παῖς', 'ASK', '', NOM, '', 'x') + '\n' + GOOD, '75 % are needed', d=d)
key = os.path.join(d, 'KEY.json'); x = open(key, encoding='utf8').read(); os.rename(key, key + '.b'); refused('the key is gone', RIGHT + GOOD, 'not there', d=d); open(key, 'w', encoding='utf8').write(x + ' '); refused('another key', RIGHT + GOOD, 'not the key', d=d); os.remove(key)
r = take(d, RIGHT + GOOD, 'r1', 'first', '--key', key + '.b'); ok('found, the key named: recorded, and the planted error is no finding', r.returncode == 0 and states() == ['corrected', 'read', 'corrected'])
K4 = {**K1, '1.1|7': ['ἵππος', 'ἵππος', ACC, 's', ''], '1.1|2': ['ὁρᾷ', 'ὁράω', 'verb: present active subjunctive, 3rd person singular', 'p', ''], '1.3|1': ['εἶπον', 'λέγω', 'verb: aorist active indicative, 3rd person plural', 'p', '']}
A4 = RIGHT + L('1.1', 'ἵππος', 'FIX', '', NOM, '', 'x') + '\n' + L('1.1', 'ὁρᾷ', 'FIX', '', 'verb: present active indicative, 3rd person singular', '', 'x') + '\n' + GOOD
KM = {'1.1|1': ['παῖς', 'παῖς', ACC, 'o', '']}; Q = lambda n, m: L('1.1', 'παῖς', 'FIX', '', n, m, 'x') + '\n' + GOOD      # two fields falsified: none of the false values may stay, one true value must be named; another value for the other field is a finding about the true card
K2 = {**KM, '1.1|7': ['ἵππος', 'ἵππος', ACC, 's', '']}; H7 = L('1.1', 'ἵππος', 'FIX', '', NOM, '', 'x') + '\n'
fresh(); d, _ = sheet(key=K2); r = take(d, H7 + Q(NOM, 'n')); ok('two false fields: one put right, the other changed to a third value: found in part, never as found, and the third value is a finding: ' + r.out[-200:], r.returncode == 0 and 'planted 2: found in full 1, in part 1, missed 0' in r.stdout and 'παῖς member: proposed n' in run('coverage', 'demo', '--list').stdout)
for name, x in (('one of them left standing', Q(NOM, '')), ('no true value named', Q('', 'n'))): fresh(); d, _ = sheet(key=KM); refused(name, x, '75 % are needed', d=d)
fresh(); d, _ = sheet(key=K4); r = take(d, A4); ok('one of four missed: taken, but the section stays open: nobody saw the true card', r.returncode == 0 and states() == ['corrected', 'read', 'open'])
e, _ = sheet('--role', 'third'); r = take(e, L('F1', 'OK', 'x') + '\nEND\t1\n', 'r3', 'third'); ok('until a third reader has judged the true card: ' + r.out[-200:], r.returncode == 0 and states() == ['corrected', 'read', 'corrected'])
fresh(); d, _ = sheet(key=K1); take(d, L('1.1', 'παῖς', 'FIX', '', NOM, 'n', 'x') + '\n' + GOOD); ok('what a reader says beyond the planted error is a finding about the true card', states()[0] == 'read' and 'παῖς member: proposed n' in run('coverage', 'demo', '--list').stdout)
fresh(); d, _ = sheet(key=K4); take(d, A4.replace(END, L('1.3', 'εἶπον', 'FIX', 'εἶπον', '', '', 'x') + '\n' + END)); ok('also when the planted error itself was missed', 'εἶπον lemma: proposed εἶπον' in run('coverage', 'demo', '--list').stdout and states()[2] == 'open'); fresh(); d, _ = sheet(key=K4); refused('two of four missed', A4.replace(RIGHT, ''), '2 of 4', d=d)
# the score of a sheet: in full 1, in part 0.5, missed 0; 75 % are needed; the key may be the one that is wrong
fresh(); d, _ = sheet(key=K2); ok('the sheet names the score it needs', json.load(open(os.path.join(d, 'demo.01.meta.json'), encoding='utf8')).get('accept') == 75); r = take(d, H7 + Q(NOM, 'n')); ok('one in full, one in part: 75 %, taken: ' + r.out[-200:], r.returncode == 0)
fresh(); d, _ = sheet(key=KM); refused('the only one in part: 50 %', Q(NOM, 'n'), 'First look whether the key is right', d=d)
kw = os.path.join(T, 'wrong.tsv'); open(kw, 'w', encoding='utf8').write('1.1|1\tthe member of the key was wrong (test)\n'); r = take(d, Q(NOM, 'n'), 'r1', 'first', '--key-wrong', kw); ok('taken when the key is shown to be wrong there, with the reason: ' + r.out[-200:], r.returncode == 0)
open(kw, 'w', encoding='utf8').write('1.1|1\t\n'); fresh(); d, _ = sheet(key=KM); r = take(d, Q(NOM, 'n'), 'r1', 'first', '--key-wrong', kw); ok('no reason, no exception', r.returncode != 0)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import card_read as cr
ok('score()', cr.score({'full': ['a', 'b'], 'part': ['c'], 'missed': ['d']}) == (2.5, 4) and cr.score({'full': ['a'], 'part': ['c'], 'missed': []}, ['c']) == (.5, 1))
X = lambda now, said, false=('w', 'w', 'P', 'o', ''), key=('w', 'w', 'Q', 's', ''): cr.recount({'key_cards': {'1|0': list(false)}, 'S': {'1': {'cards': [list(key)]}}}, {'said': {'1|0': list(said)}}, {'1': [list(now)]})['1|0']
ok('recount: found, the key right', X(('w', 'w', 'Q', 's', ''), ('w', 'w', 'Q', 's', '')) == (1, [])); ok('the member of the key corrected since, the reader had it: in full, not in part', X(('w', 'w', 'Q', 'n', ''), ('w', 'w', 'Q', 'n', '')) == (1, [3]))
ok('the member of the key stands: in part', X(('w', 'w', 'Q', 's', ''), ('w', 'w', 'Q', 'd', '')) == (.5, [])); ok('the planted card proved right: no error at all', X(('w', 'w', 'P', 'o', ''), ('w', 'w', 'P', 'o', ''))[0] is None); ok('missed stays missed', X(('w', 'w', 'Q', 's', ''), ('w', 'w', 'P', 'o', ''))[0] == 0)
for name, k in (('a key for another word', {'1.1|1': ['ἵππον', 'x', ACC, 's', '']}), ('a key that changes nothing', {'1.1|1': ['παῖς', 'παῖς', NOM, 's', '']}), ('a key beyond the section', {'1.1|99': ['παῖς', 'παῖς', ACC, 's', '']})): d, r = sheet(key=k); ok(name + ' makes no sheet', r.returncode and not os.path.exists(os.path.join(d, 'demo.01.txt')))
r = run('pack', os.path.join(T, 'dx'), 'demo', '--key', os.path.join(T, 'nokey.json')); ok('a key that does not exist', r.returncode and 'Traceback' not in r.out)
fresh(); d, _ = sheet(); take(d, GOOD); was = get(LEDGER); before = states(); d, r = sheet('--trial', key=K1); ok('a trial takes every section, read or not', '3 sections' in r.stdout); r = take(d, RIGHT + NONE, 't1'); ok('a trial is scored and writes nothing', r.returncode == 0 and 'planted 1: found in full 1' in r.stdout and get(LEDGER) == was and states() == before and not os.path.exists(os.path.join(d, 'demo.01.t1.found.tsv')))
r = run('replay', d, '--record', 'second'); ok('nor through replay', get(LEDGER) == was)

# ---------- replay
fresh(); g = lambda *a: subprocess.run(['git', '-C', ROOT, '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True, text=True); g('init', '-q'); g('add', '-A'); g('commit', '-qm', 'x')
o = os.path.join(T, 'old'); os.makedirs(os.path.join(o, 'q1')); C = data(); S = M.state(C); SH = [f'## {k}\n' + ' '.join('εἰ' if c[0] == 'εἰ' else M.show(c) for c in x['cards']) + ''.join('\n' + M.show_mark(x, y, 1) for y in x['marks']) + ('\n  F1 πλοῖα: Morpheus: acc' if k == '1.2' else '') for k, x in S.items()]
meta = {'text': 'demo', 'sections': M.hashed(C), 'flags': {'F1': ['morph:demo:12:πλοῖα', 11]}}; w = lambda f, x: open(os.path.join(o, f), 'w', encoding='utf8').write(x); w('demo.01.txt', '\n'.join(SH) + '\n'); w('demo.01.meta.json', json.dumps(meta)); w('q1/demo.01.ans.tsv', GOOD)
put('data/demo.json', DONE); R_ = lambda *a: run('replay', os.path.join(o, 'q1'), '--sheets', o, *a)
r = R_('--at', 'HEAD'); ok('an answer to an old sheet, against the data of that commit: accepted, nothing written: ' + r.out[:200], 'q1/demo.01: accepted' in r.stdout and not get(LEDGER))
R_('--at', 'HEAD', '--record', 'first'); ok('recorded on request; the correction made since is recognised', states() == ['corrected'] * 3 and 'without punctuation' in run('coverage', 'demo').stdout)
fresh(DONE); w('q1/demo.01.ans.tsv', L('1.1', 'ὁ', 'FIX', '', '', 's', 'x') + '\n' + GOOD); r = R_('--at', 'HEAD', '--record', 'first'); ok('a refused line: named, not recorded', 'REFUSED q1/demo.01 line 1:' in r.stdout and not get(LEDGER))
R_('--at', 'HEAD', '--record', 'first', '--partly'); ok('--partly: a refused line stays an open question', states() == ['open', 'corrected', 'corrected'])
g('add', '-A'); g('commit', '-qm', 'y'); r = R_('--at', 'HEAD'); ok('the wrong commit is seen', 'had other cards' in r.stdout); w('demo.01.txt', '\n'.join(SH).replace('παῖς‹N nom', 'παῖς‹N acc') + '\n'); r = R_('--at', 'HEAD~1'); ok('a sheet that shows something else than the data is seen', 'another key?' in r.stdout)
# the import of the answers of December 23, 2026
w('demo.01.txt', '\n'.join(SH) + '\n'); h = M.sha; k = os.path.join(T, 'keep'); os.makedirs(k + '/cards/sheets'); IDX = []
def kp(f, role, sh, x): p = os.path.join(k, f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(x); IDX.append('\t'.join([f, '1', '1', h(p), role, sh, '-']))
kp('cards/sheets/demo.01.txt', 'sheet', 'demo.01', '\n'.join(SH) + '\n'); kp('cards/sheets/demo.01.meta.json', 'sections', 'demo.01', json.dumps(meta)); kp('cards/answers/q1/demo.01.ans.tsv', 'first reader', 'demo.01', L('1.2', 'mark ei_opt', 'FIX', '', '', '', 'x') + '\n' + GOOD); kp('cards/answers/s1/demo.01.ans.tsv', 'second reader', 'demo.01', NONE)
kp('cards/third/j1.ans.tsv', 'answer of the third reader', 'j1', 'D1\t1\t\t\t\tobject\nD2\tNO\t\t\t\tright\nEND\t2\n'); kp('cards/third/j1.key.json', 'D-number', 'j1', json.dumps({'D1': ['card', 1, '1.2', 2, [[['FIX', '', 'noun: accusative plural neuter', 'o'], [[0, 'x']]]], 'demo.01'], 'D2': ['mark', 1, '1.2', 'mark ei_opt FIX', [[0, 'x']], 'demo.01']}))
ix, du = os.path.join(k, 'INDEX.tsv'), os.path.join(k, 'doubts.tsv'); open(ix, 'w', encoding='utf8').write('#file\n' + '\n'.join(IDX) + '\n'); open(du, 'w', encoding='utf8').write('demo\t1.3\t2\tCHECK\tq1\tεἶπον: look again\n')
fresh(DONE); put(LEDGER, '#file\tx\n' + ''.join(f'demo\t{a}\t3\t0\tagent\t2026-12-23\t{b}\n' for a, b in M.hashed(DONE).items())); r = run('import', ix, '--at', 'HEAD~1', '--doubts', du); x = get(LEDGER)
ok('import: two answers and the third reader linked, the doubt open: ' + r.out[-300:] + str(states()), states() == ['confirmed', 'confirmed', 'open'] and x.count('\tfile:q1\t') == 3 and x.count('\tfile:s1\t') == 3 and len([l for l in x.split('\n') if len(l.split('\t')) == 7]) == 3)
ok('and the ledger says what cannot be proved', '# Readers named file:' in x and 'Not provable' in x); open(os.path.join(k, 'cards/answers/s1/demo.01.ans.tsv'), 'a').write('\n'); r = run('import', ix, '--at', 'HEAD~1'); ok('a file that is not that of the list stops the import', r.returncode and 'not those of the list' in r.out and get(LEDGER) == x)
sys.path.insert(0, HERE); import glob
# ---------- what became of each proposal (proposals.py): an alternative leaves a trace, a proposal without an answer is open
put('tools/proposals.py', open(os.path.join(HERE, 'proposals.py'), encoding='utf8').read()); CA = 'tools/stages/card_alts.tsv'
def prop(*a): r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'proposals.py'), *a], capture_output=True, text=True, env=dict(os.environ, ANAGNOSIS_ROOT=ROOT)); return r.returncode, r.stdout + r.stderr
fresh(); d1, _ = sheet(); take(d1, GOOD, 'a1'); d2, _ = sheet('--role', 'second'); take(d2, NONE, 'a2', 'second')
d, r = sheet('--role', 'third'); r = take(d, L('1.2', 'πλοῖα', 'ALT', '', 'noun: accusative plural neuter', 'o', 'equally good') + '\n' + 'F1\tOK\tthe card is right\nEND\t1\n', 'N1-9', 'third'); c_, o_ = prop('table', '9', 'N'); ok('an alternative nobody judged is open: ' + r.out[-200:] + o_[-300:], c_ == 1 and 'an alternative nobody judged' in o_)
c_, o_ = prop('alts'); ok('… and stands in the list of alternatives: ' + o_[-200:], 'alts: 1' in o_); put(CA, L('demo', '1.2', 'πλοῖα', 'admissible alternative', 'x', 'the card stays') + '\n'); c_, o_ = prop('table', '9', 'N'); ok('judged: an admissible alternative, the card as it was: ' + o_[-300:], c_ == 0 and 'admissible alternative: 1' in o_ and states()[1] == 'confirmed'); c_, o_ = prop('alts'); ok('… and no longer in the list: ' + o_[-200:], 'alts: 0' in o_)
P_ = os.path.join(HERE, 'stages', 'proposals_2026-12-28.tsv'); LT = os.path.join(HERE, 'stages', 'proposals_later.tsv'); prs = importlib.import_module('proposals')
r = subprocess.run([sys.executable, os.path.join(HERE, 'proposals.py'), 'compare', '2812', 'N', P_], capture_output=True, text=True); ok('the 108 proposals of 28 December and one older: each has a result; the dated table stays as it was, each result that changed since is declared: ' + (r.stdout + r.stderr)[-400:], r.returncode == 0)
O_ = [('t', '1', 'p', 'refused'), ('t', '2', 'q', 'entered')]; ok('a result that changed and is not declared is an error', prs.changed(O_, [('t', '1', 'p', 'entered'), O_[1]], []) != []); ok('declared: none', prs.changed(O_, [('t', '1', 'p', 'entered'), O_[1]], [['t', '1', 'p', 'refused', 'entered', 'why']]) == [])
ok('a declaration that is not true', prs.changed(O_, O_, [['t', '1', 'p', 'refused', 'entered', 'why']]) != []); ok('a proposal lost', prs.changed(O_, O_[:1], []) != []); ok('a declaration without a reason', prs.changed(O_, [('t', '1', 'p', 'entered'), O_[1]], [['t', '1', 'p', 'refused', 'entered', ' ']]) != []); ok('a proposal that is open again', prs.changed(O_, [('t', '1', 'p', 'open'), O_[1]], [['t', '1', 'p', 'refused', 'open', 'why']]) != [])
C = {c[1] for f in glob.glob(os.path.join(HERE, '..', 'data', '*.json')) for x in [json.load(open(f, encoding='utf8'))] if isinstance(x, dict) and 'W' in x for c in x.get('C') or []}; ok(f'every syntax mark of the texts is a code the receiver knows: {C - M.codes()}', C and C <= M.codes())
ok('sheet hides nothing: a wrong class of a frequent word is shown', M.show(('εἰ', 'εἰ', 'adverb', 'c', '')) != M.show(('εἰ', 'εἰ', 'conjunction', 'c', '')) and M.show(('εἰ', 'εἰ', 'conjunction', 'c', '')) == 'εἰ')
shutil.rmtree(T); print(f'reading of cards: {n - bad} of {n} passed'); sys.exit(bool(bad))
