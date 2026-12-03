#!/usr/bin/env python3
"""Merge cleaned Goodwin & White notes (Books I-IV) and Boise notes (tools/boise/notes, Books V-VII) (tools/gw/notes/<book>.<chapter>.json = {section: [[greek, note], ...]})
into data/notes/anabasis-<book>.json = {"<chapter>.<section>": [[greek, note], ...]}."""
import json, glob, os, re
here = os.path.dirname(os.path.abspath(__file__))
out = {}
for f in sorted(glob.glob(os.path.join(here, 'notes', '*.json')) + glob.glob(os.path.join(here, '..', 'boise', 'notes', '*.json'))):
    b, c = map(int, re.findall(r'(\d+)\.(\d+)\.json$', f)[0])
    for s, notes in json.load(open(f, encoding='utf-8')).items():
        out.setdefault(b, {})[f'{c}.{s}'] = notes
os.makedirs(os.path.join(here, '..', '..', 'data', 'notes'), exist_ok=True)
for b, d in out.items():
    json.dump(d, open(os.path.join(here, '..', '..', 'data', 'notes', f'anabasis-{b}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('anabasis', b, len(d), 'sections', sum(map(len, d.values())), 'notes')
