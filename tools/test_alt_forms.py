#!/usr/bin/env python3
"""alt_forms.py must give the same data on every run (it iterates over sets; python randomises their order).
Runs it twice with different hash seeds on a copy of a few texts and compares the files byte for byte."""
import os, sys, shutil, subprocess, tempfile, hashlib, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTS = ['crito', 'protagoras', 'hippiasmajor', 'cyropaedia-1', 'apology']   # crasis cards with and without the label
def digest(d):
    h = hashlib.sha256()
    for f in sorted(glob.glob(os.path.join(d, 'data', '*.json'))): h.update(open(f, 'rb').read())
    return h.hexdigest()
tmp = tempfile.mkdtemp(prefix='altf_')
try:
    os.makedirs(os.path.join(tmp, 'tools')); os.makedirs(os.path.join(tmp, 'data'))
    shutil.copy(os.path.join(ROOT, 'tools', 'alt_forms.py'), os.path.join(tmp, 'tools'))
    for t in TEXTS + ['nouns', 'adjs', 'ptc', 'prons']:
        p = os.path.join(ROOT, 'data', t + '.json')
        if os.path.exists(p): shutil.copy(p, os.path.join(tmp, 'data'))
    shutil.copytree(os.path.join(ROOT, 'data', 'verbs'), os.path.join(tmp, 'data', 'verbs'))
    got = []
    for seed in ('1', '2', '3', '5', '8', '13', '21', '77'):
        r = subprocess.run([sys.executable, os.path.join(tmp, 'tools', 'alt_forms.py')], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONHASHSEED=seed))
        if r.returncode: print('FAIL: alt_forms.py exit', r.returncode, r.stderr[-300:]); sys.exit(1)
        got.append(digest(tmp))
    if len(set(got)) != 1: print('FAIL: alt_forms.py output depends on the hash seed', got); sys.exit(1)
    print('alt_forms: deterministic over 8 hash seeds,', len(TEXTS), 'texts')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
