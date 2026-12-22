"""Tests of tools/print_compare.py on a made-up text and a made-up scan (no network, no site data).
Every class must fire on a case that has it and stay silent on one that has not. usage: python3 tools/test_print_compare.py"""
import json, os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); fails = []; n = 0
def ok(name, c, out=''):
    global n; n += 1
    if not c: fails.append(f'{name}: {str(out)[-500:]}')
def text(secs):
    W, pages, pos = [], [[1, []]], 0
    for i, s in enumerate(secs, 1):
        ws = s.split(); W += [[w.strip('.,·;'), 0, 0] for w in ws]; pages[0][1].append([i, s, [pos + 1, pos + len(ws)]]); pos += len(ws)
    return {'id': 'demo', 'scheme': 'section', 'pages': pages, 'W': W}
def scan(leaves):
    out = '<DjVuXML><BODY>'
    for lines in leaves:
        out += '<OBJECT width="2000" height="3000"><HIDDENTEXT>'
        for y, l in enumerate(lines):
            out += '<LINE>' + ''.join(f'<WORD coords="{100 + 90 * x},{200 + 60 * y},{180 + 90 * x},{150 + 60 * y}" x-confidence="90">{w} </WORD>' for x, w in enumerate(l.split())) + '</LINE>'
        out += '</HIDDENTEXT></OBJECT>'
    return out + '</BODY></DjVuXML>'
def run(secs, leaves, forms='', *extra):
    t = tempfile.mkdtemp(prefix='pc_'); os.makedirs(t + '/data')
    json.dump(text(secs), open(t + '/data/demo.json', 'w'), ensure_ascii=False); json.dump(text([forms or 'ἄλλο']), open(t + '/data/other.json', 'w'), ensure_ascii=False); open(t + '/scan.xml', 'w').write(scan(leaves))
    more = [f'{t}/s{q}.xml' for q in range(len(extra))]
    for q, x in zip(more, extra): open(q, 'w').write(scan(x))
    p = subprocess.run([sys.executable, os.path.join(here, 'print_compare.py'), 'demo', t + '/scan.xml', *more], env=dict(os.environ, ANAGNOSIS_ROOT=t), capture_output=True, text=True)
    it = [l.split('\t') for l in p.stdout.splitlines() if l.startswith('ITEM\t')]; return p, it
S = ['ὁ μὲν ἀνὴρ ἔλεγε πολλὰ καὶ καλὰ τοῖς φίλοις.', 'οἱ δὲ φίλοι ἐθαύμαζον τὴν σοφίαν αὐτοῦ πάντες.']
FILL = ['Σωκράτης δὲ παρὼν ἐσίγα μὲν τότε, ὕστερον δὲ διελέγετο.', 'ταῦτα δὲ ἀκούσαντες ἀπῆλθον οἴκαδε χαίροντες πάντες.']
A = S + FILL; P = ['ό μεν άνηρ ελεγε πολλά και καλά τοΐς φίλοις', 'οι δέ φίλοι εθαύμαζον την σοφίαν αυτοΰ πάντες', 'Σωκράτης δε παρών έσίγα μεν τότε ύστερον δε διελέγετο', 'ταυτα δε άκούσαντες άπήλθον οϊκαδε χαίροντες πάντες']
kinds = lambda it: [i[1].split(':')[2] for i in it]
p, it = run(A, [P]); ok('same letters, wrong accents of the OCR: silent', p.returncode == 0 and not it, p.stdout + p.stderr)
ok('coverage line', 'CHECKED\t4' in p.stdout, p.stdout)
p, it = run(A, [[P[0], P[1].replace('σοφίαν ', ''), *P[2:]]]); ok('word not in the print', kinds(it) == ['extra'], it)
p, it = run(A, [[P[0].replace('πολλά', 'πολλά τε'), *P[1:]]], 'τε'); ok('word only in the print', kinds(it) == ['missing'], it)
p, it = run(A, [[P[0], P[1].replace('σοφίαν', 'φωνήν'), *P[2:]]], 'φωνήν\n'); ok('another real word in the print = reading', kinds(it) == ['reading'], it)
ok('item names section, leaf and crop', it and it[0][2] == 'sec:1.2' and 'n0' in it[0][3] and 'crop=' in it[0][3], it)
p, it = run(A, [[P[0], P[1].replace('σοφίαν', 'σοφίαυ'), *P[2:]]]); ok('no Greek word = noise, listed as such', kinds(it) == ['noise'], it)
p, it = run(A, [[P[0], P[1].replace('αυτοΰ', 'αύτον'), *P[2:]]], 'αὐτόν\n'); ok('confusable letters but a real word is still a reading (αὐτοῦ / αὐτόν)', kinds(it) == ['reading'], it)
p, it = run(A, [[P[0], 'οι δέ φίλοι εθαύμα- ζον την σοφίαν αυτοΰ πάντες', *P[2:]]]); ok('hyphenation at the line end is joined', not it, it)
p, it = run(A, [['ΑΠΟΛΟΓΙΑ ΣΩΚΡΑΤΟΥΣ', '5', *P[:2]], ['Ι ΞΕΝΟΦΩΝΤΟΣ', *P[2:], '1 αυτόν A : αυτοΰ B edd. codd.']]); ok('running heads, line numbers and apparatus are no words of the text', not it, it)
p, it = run(A, [['Πλάτων Ἀρίστων Γλαύκων Κέφαλος Πολέμαρχος Θρασύμαχος']]); ok('a scan of something else: refused, not "no differences"', p.returncode != 0 and 'CHECKED' not in p.stdout, p.stdout + p.stderr)
p, it = run(A, [P[:2]]); ok('scan ends early: refused', p.returncode != 0, p.stdout + p.stderr)
bad = [[P[0], P[1].replace('σοφίαν', 'σοφίαυ'), *P[2:]]]; real = [[P[0], P[1].replace('σοφίαν', 'φωνήν'), *P[2:]]]
p, it = run(A, bad, '', [P]); ok('an error of one OCR is settled by a second scan', not it and '2 scan(s)' in p.stdout, p.stdout)
p, it = run(A, real, 'φωνήν', real); ok('a reading both scans have stays', kinds(it) == ['reading'], it)
p, it = run(A, [[P[0].replace('πολλά', 'πολλά τε'), *P[1:]]], 'τε', [[P[0].replace('πολλά', 'πολλά τε'), *P[1:]]]); ok('a word both scans have and the site lacks stays', kinds(it) == ['missing'], it)
p, it = run(A, [[P[0], P[1].replace('πάντες', 'πάντες9'), *P[2:]]]); ok('junk after a word does not make a σ where no such word exists', not it, it)
p, it = run([*S, 'πολίτας εἶδεν ἐν τῇ ἀγορᾷ.', FILL[1]], [[P[0], P[1], 'πολίτα9 ειδεν εν τη αγορά', P[3]]]); ok('πολίτα9 = πολίτας', not it, it)
gapA = [[P[0].replace('πολλά', 'πολλά μητ€'), *P[1:]]]; gapB = [[P[0].replace('πολλά', 'πολλόν μήτε'), *P[1:]]]
p, it = run(A, gapA, 'μήτε', gapB); ok('a missing word misread by one OCR beside a misread word of the other is not settled', len(it) == 1, p.stdout)
p, it = run(A, [[P[0], 'οι δέ εθαύμαζον φίλοι την σοφίαν αυτοΰ πάντες', *P[2:]]]); ok('two words in another order', it, p.stdout)
p, it = run(A, [['Πλάτων Ἀρίστων Γλαύκων Κέφαλος Πολέμαρχος']], '', [P]); ok('a scan of something else beside a good one: named, not used', not it and 'NOT USED scan.xml' in p.stdout and p.returncode == 0, p.stdout)
p, it = run(A, [P], '', real); ok('the order of the scans does not matter', not it, it)
lost = [[P[0], *P[2:]]]
p, it = run([S[0], *FILL], [[P[0], P[1], P[2], P[3]]], S[1]); ok('a whole printed line the site lacks', kinds(it) == ['missing'] and 'σοφίαν' in it[0][3], it)
print(f'print_compare: {n} cases; FAIL: {len(fails)}'); print('\n'.join(fails)); sys.exit(1 if fails else 0)
