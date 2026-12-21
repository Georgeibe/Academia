"""Reproduces, on the first version of the gate (commit fbbd1b6), the defects found in the independent code review
of Dec 21, 2026. Kept as a record; the regression tests of the fixed version are in tools/test_stages.py.
usage: python3 tools/stages/repro_fbbd1b6.py   (needs git; works in a temporary folder)"""
import json, os, shutil, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = tempfile.mkdtemp(prefix='repro_')
old = os.path.join(T, 'old_stages.py'); open(old, 'w').write(subprocess.run(['git', '-C', R, 'show', 'fbbd1b6:tools/stages.py'], capture_output=True, text=True).stdout)
oldpub = subprocess.run(['git', '-C', R, 'show', 'fbbd1b6:tools/publish.sh'], capture_output=True, text=True).stdout
def w(rel, s): p = os.path.join(T, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(s)
def run(*a): p = subprocess.run([sys.executable, old, *a], env=dict(os.environ, ANAGNOSIS_ROOT=T), capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
def data(text='τί ἐστι νόμος;', pages=None):
    w('data/demo.json', json.dumps({'id': 'demo', 'scheme': 'stephanus', 'W': [['τί', 0, 0], ['ἐστι', 1, 0], ['νόμος', 2, 0]], 'L': [[x, x, 'n', 'a', 'b', 1, 'c'] for x in ('τίς', 'εἰμί', 'νόμος')], 'P': [['p']],
        'pages': pages or [[17, [[1, text, [1, 3]]]]], 'tr': {'en': {'17a': 'x'}}, 'S': 'xxx', 'Q': 'aaa'}, ensure_ascii=False))
REG = {'required_checks': [], 'stages': {'A02': {'title': 't', 'kind': 'reviewed', 'depends': ['greek'], 'items_from': 'x', 'tools': ['tools/cmp.py']},
       'A04': {'title': 's', 'kind': 'auto', 'depends': ['sections'], 'builtin': ['sections']}}, 'profiles': {'plato': {}}, 'section_order_allowed': {'demo': {'17': 'x'}}}
w('js/app.js', "  { id: 'demo', file: 'data/demo.json' },\n"); w('tools/check.sh', ''); w('tools/stages/registry.json', json.dumps(REG)); w('tools/stages/works.tsv', 'demo|plato|managed|\n'); w('tools/cmp.py', 'v1'); data()
out = []
def ev(items, dec): w('tools/stages/evidence/demo/A02.items.tsv', '#id\n' + ''.join(i + '\n' for i in items)); w('tools/stages/evidence/demo/A02.decisions.tsv', ''.join('\t'.join(r) + '\n' for r in dec))
ev([], []); out.append(('1 empty item list, no program run → PASS', run('record', 'demo', 'A02')[0] == 0))
ev(['d1'], [['d1', 'accepted', '', 'ok']]); run('record', 'demo', 'A02'); data('τί ἔστι νόμος;'); out.append(('2 data changed, old decisions recorded again → PASS', run('record', 'demo', 'A02')[0] == 0))
ev(['d1'], [['d1', 'fixed', 'tools/nothing.tsv: no such line', '']]); out.append(('2 reference to a correction that does not exist → PASS', run('record', 'demo', 'A02')[0] == 0))
ev(['d1'], [['d1', 'unresolved', '', ''], ['d1', 'accepted', '', 'ok']]); out.append(('2 two contradicting decisions for one item → PASS', run('record', 'demo', 'A02')[0] == 0))
w('tools/stages/works.tsv', 'demo|plato|legacy|\n'); a = run('gate')[0]; data('ἄλλο κείμενον'); out.append(('3 content of a legacy text changed → gate passes', a == 0 and run('gate')[0] == 0))
w('tools/stages/works.tsv', 'demo|plato|managed|\n'); data(); ev(['d1'], [['d1', 'accepted', '', 'ok']]); run('record', 'demo', 'A02'); run('run', 'demo', 'A04'); a = run('gate')[0]; w('tools/cmp.py', 'v2 different algorithm')
out.append(('4 comparison program changed after the check → still PASS', a == 0 and run('gate')[0] == 0))
w('tools/stages/human_signoff.tsv', 'demo|A02|N. N.|2026-12-01\n'); run('record', 'demo', 'A02', '--type', 'human'); data('τί ἔστι νόμος;'); out.append(('5 old human sign-off accepted for changed data', run('record', 'demo', 'A02', '--type', 'human')[0] == 0 and run('gate')[0] == 0))
data(pages=[[17, [[3, 'τί', [1, 1]], [1, 'ἐστι', [2, 2]], [2, 'νόμος;', [3, 3]]]]]); out.append(('6 any permutation of sections in an "allowed" chapter → PASS', run('run', 'demo', 'A04')[0] == 0))
# 8 publish.sh: the check runs before the pull, so what the pull brings in is pushed unchecked
G = lambda d, *a: subprocess.run(['git', '-C', d, '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True, text=True)
rem, a_, b_ = (os.path.join(T, x) for x in ('remote.git', 'A', 'B')); subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', rem]); subprocess.run(['git', 'clone', '-q', rem, a_], capture_output=True)
for rel, s in (('tools/check.sh', '#!/bin/bash\n! test -f BROKEN\n'), ('tools/publish.sh', oldpub.replace('python3 tools/stages.py gate', 'true')), ('index.html', '<script src="js/app.js?v=c1"></script><link href="css/style.css?v=s1">'), ('js/app.js', '')):
    p = os.path.join(a_, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s); os.chmod(p, 0o755)
G(a_, 'checkout', '-q', '-b', 'main'); G(a_, 'add', '-A'); G(a_, 'commit', '-qm', 'init'); G(a_, 'push', '-q', '-u', 'origin', 'main'); subprocess.run(['git', 'clone', '-q', rem, b_], capture_output=True)
open(os.path.join(b_, 'BROKEN'), 'w').write('x'); G(b_, 'add', '-A'); G(b_, 'commit', '-qm', 'breaks the checks'); G(b_, 'push', '-q')
open(os.path.join(a_, 'note.txt'), 'w').write('x'); subprocess.run(['bash', 'tools/publish.sh', 'my change'], cwd=a_, capture_output=True, env=dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t'))
tip = subprocess.run(['git', '-C', rem, 'log', '-1', '--format=%s', 'main'], capture_output=True, text=True).stdout.strip()
out.append(('8 publish.sh pushed a tree in which the checks fail (checked before the pull)', tip == 'my change'))
for n, r in out: print(('REPRODUCED  ' if r else 'not reproduced  ') + n)
shutil.rmtree(T, ignore_errors=True)
