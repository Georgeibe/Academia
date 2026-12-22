"""Tests of tools/sources.py on a made-up repository, without the network. usage: python3 tools/test_sources.py"""
import json, os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(prefix='src_'); fails = []; N = 0
def w(rel, x): p = os.path.join(T, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(x if isinstance(x, str) else json.dumps(x))
def run(*a, **env):
    p = subprocess.run([sys.executable, os.path.join(here, 'sources.py'), *a], env=dict(os.environ, ANAGNOSIS_ROOT=T, ANAGNOSIS_OUT=T + '/_out', **env), capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
def ok(name, c, out=''):
    global N; N += 1
    if not c: fails.append(f'{name}: {str(out)[-300:]}')
S = {n: {'path': f'{T}/src/{n}', 'env': n.upper()} for n in ('lemming_db', 'morpheus', 'glaux_dir', 'mtp')}; S['print'] = {'path': T + '/src/{f}', 'env': 'PRINTDIR', 'files': {'demo': 'print.txt'}}; S['lemming_db']['pin'] = {'*': 'otherversion'}
w('tools/stages/sources.json', S); w('tools/stages/works.tsv', 'demo|plato|managed|\n'); w('data/demo.json', {'pages': [], 'W': [], 'L': [], 'P': []})
w('tools/stages/registry.json', {'legacy_cutoff': '0123abc', 'profiles': {'plato': {}}, 'stages': {'A02': {'kind': 'reviewed', 'producers': [{'name': 'x', 'sources': ['print']}]}, 'A06': {'kind': 'reviewed', 'producers': [{'name': 'y', 'sources': ['lemming_db']}]}}})
rc, out = run('env'); ok('what is missing is a SKIPPED line with the way to get it', 'SKIPPED: not available: Lemming database: python3 tools/sources.py fetch lemming_db' in out and 'git fetch --depth' in out, out)
w('src/lemming_db', 'x'); rc, out = run('env'); ok('what is there is no SKIPPED line', 'available: Lemming database\n' in out and 'SKIPPED: not available: Lemming' not in out, out)
rc, out = run('status', 'demo'); ok('status: missing and other version, exit 1', rc == 1 and 'missing' in out and 'other version lemming_db' in out and 'pin lemming_db demo' in out, out)
w('else/print.txt', 'x'); rc, out = run('status', 'demo', PRINTDIR=T + '/else'); ok('status: the folder named by the environment', 'here          print' in out, out)
rc, out = run('fetch', 'mtp'); ok('a private source is not fetched', rc != 0 and 'owner attaches it' in out, out); rc, out = run('fetch', 'glaux_dir'); ok('fetch asks for the work', rc != 0 and 'name the work' in out, out)
rc, out = run('compare', 'lemming_db', 'demo'); ok('compare without a recorded run says so', rc != 0 and 'nothing to compare' in out, out)
shutil.rmtree(T); print(f'sources: {N} cases; FAIL: {len(fails)}'); print('\n'.join(fails)) if fails else None; sys.exit(1 if fails else 0)
