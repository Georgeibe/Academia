#!/usr/bin/env python3
"""Bring a corrected generator into data/verbs without losing the hand corrections made in data/verbs since the
last full build: a three-way merge.

  base = build with the previous generator (e.g. git show <rev>:tools/verbs/*.py, run build_all.py base.json)
  new  = build with the current generator (build_all.py new.json)
For every group that differs between base and new and matches KEYS: if data/verbs still has the base value (or both
lack it) the new value is written; if data/verbs was changed by hand, the group is reported and left alone.
The participle steps (ptc_att.py) add derived participles and masks to data/verbs; these are not hand corrections:
give the data before them with --hand DIR (a checkout of data/verbs), and they are rerun afterwards.
usage: merge.py base.json new.json [--hand DIR] [--all] [--write]
"""
import json, glob, os, sys, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
base, new = (json.load(open(f, encoding='utf8')) for f in sys.argv[1:3])
# perfect middle/passive of every verb; the active groups of verbs in -μαι
KEY = lambda l, k: k in ('rim', 'rnm', 'rpm', 'lim') or (l.endswith('μαι') and k[2] == 'a')
if '--all' in sys.argv:   # every finite group and infinitive (participle groups are rebuilt by ptc_att.py)
    KEY = lambda l, k: len(k) == 3 and k[1] != 'p'
files = sorted(glob.glob(os.path.join(ROOT, 'data/verbs/*.json')))
D = {p: json.load(open(p, encoding='utf8')) for p in files}
where = {l: p for p, B in D.items() for l in B}
H = {}
if '--hand' in sys.argv:
    for p in glob.glob(os.path.join(sys.argv[sys.argv.index('--hand') + 1], '*.json')): H.update(json.load(open(p, encoding='utf8')))
else: H = {l: V for B in D.values() for l, V in B.items()}
done, conflict = 0, []
for l in sorted(set(base) | set(new)):
    for k in sorted(set(base.get(l, {})) | set(new.get(l, {}))):
        b, n = base.get(l, {}).get(k), new.get(l, {}).get(k)
        if b == n or not KEY(l, k) or l not in where: continue
        V = D[where[l]][l]; d = H.get(l, {}).get(k)
        if d != b: conflict.append((l, k, d, n)); continue
        if n is None: V.pop(k, None)
        else: V[k] = n
        for x in (k + '~', k + '!'): V.pop(x, None)
        done += 1
print('groups updated:', done, 'left (changed by hand):', len(conflict))
for c in conflict[:200]: print('  ', *c)
if '--write' in sys.argv:
    for p, B in D.items():
        open(p, 'w', encoding='utf8').write(json.dumps({l: dict(sorted(V.items())) for l, V in B.items()}, ensure_ascii=False, separators=(',', ':')))
