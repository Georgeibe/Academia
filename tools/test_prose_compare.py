"""Tests of tools/prose_compare.py on a made-up text. usage: python3 tools/test_prose_compare.py"""
import json, os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); fails = []; n = 0
def ok(name, c, out=''):
    global n; n += 1
    if not c: fails.append(f'{name}: {str(out)[-400:]}')
S = ['Κῦρος δὲ ταῦτ’ ἀκούσας ἀνέβη ἐπὶ τὸν ἵππον καὶ ἤλαυνεν.', 'οἱ δὲ στρατιῶται ἠκολούθουν αὐτῷ πάντες ἑκόντες.']
def xml(secs, book='5'): return '<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>' + ''.join(f'<div type="textpart" subtype="book" n="{b}"><head>Κύρου</head><div type="textpart" subtype="chapter" n="1">' + ''.join(f'<div type="textpart" subtype="section" n="{i}"><p>{x}</p></div>' for i, x in enumerate(v, 1)) + '</div></div>' for b, v in (('4', ['ἄλλο τι.', 'ἄλλο τι.']), (book, secs))) + '</body></text></TEI>'
def run(site, per, name='demo-5'):
    t = tempfile.mkdtemp(prefix='pr_'); os.makedirs(t + '/data'); json.dump({'pages': [[1, [[i, s, [1, 1]] for i, s in enumerate(site, 1)]]], 'W': []}, open(f'{t}/data/{name}.json', 'w')); open(t + '/p.xml', 'w').write(xml(per))
    p = subprocess.run([sys.executable, os.path.join(here, 'prose_compare.py'), name, t + '/p.xml'], env=dict(os.environ, ANAGNOSIS_ROOT=t), capture_output=True, text=True); return p, [l.split('\t') for l in p.stdout.splitlines() if l.startswith('ITEM')]
K = lambda it: sorted(i[1].split(':')[2] for i in it)
p, it = run(S, [x.replace('’', 'ʼ') for x in S]); ok('same text, other apostrophe: silent; the right book is read', p.returncode == 0 and not it and 'CHECKED\t2' in p.stdout, p.stdout + p.stderr)
p, it = run([S[0], S[1].replace('πάντες ', '')], S); ok('word lost', K(it) == ['missing'], it)
p, it = run([S[0], S[1].replace('ἑκόντες', 'ἄκοντες')], S); ok('other word', K(it) == ['word'], it)
p, it = run([S[0].replace('ἀνέβη', 'ἀνεβῇ'), S[1]], S); ok('accent and iota', K(it) == ['accent'], it)
p, it = run([S[0].replace('ἐπὶ', 'ἐπί'), S[1]], S); ok('grave / acute is no difference', not it, it)
p, it = run(S, [S[0], S[1].replace('πάντες', '<del>πάντες</del>')]); ok('deleted by the editor, not shown', K(it) == ['sign'], it)
p, it = run(S, [S[0], S[1].replace('πάντες', '[πάντες]')]); ok('bracket printed as a character', K(it) == ['sign'], it)
p, it = run([S[0], S[1].replace('πάντες', '[πάντες]')], [S[0], S[1].replace('πάντες', '<del>πάντες</del>')]); ok('shown in [ ]: silent', not it, it)
p, it = run(S, [S[0], S[1] + '<note>a note δέ</note>']); ok('notes are no text', not it, it)
p, it = run(S, S[:1]); ok('half of the sections missing: refused', p.returncode != 0 and 'CHECKED' not in p.stdout, p.stdout)
p, it = run(S, ['τῇ δὲ ὑστεραίᾳ ἧκεν ἄγγελος λέγων ὅτι λελοιπὼς εἴη.', S[1]]); ok('another text under the same numbers: refused', p.returncode != 0, p.stdout)
p, it = run([S[0].replace('ἤλαυνεν.', 'ἤλαυνεν;'), S[1]], S); ok('punctuation', K(it) == ['punct'], it)
print(f'prose_compare: {n} cases; FAIL: {len(fails)}'); print('\n'.join(fails)); sys.exit(1 if fails else 0)
