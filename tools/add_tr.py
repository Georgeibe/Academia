#!/usr/bin/env python3
"""Put a translation (JSON {section: text}) into a text's data file under a language key (en, ru, ru2, ka),
for exactly the sections of the text (Stephanus 2a … or chapter.section). Reports sections without translation.
usage: add_tr.py data/TEXT.json LANG TRANSLATION.json"""
import json, sys
dataf, lang, trf = sys.argv[1:4]
d = json.load(open(dataf, encoding='utf8')); T = json.load(open(trf, encoding='utf8'))
st = d.get('scheme') != 'section'
keys = [(f"{pg[0]}{'abcde'[sc[0] - 1]}" if st else f"{pg[0]}.{sc[0]}") for pg in d['pages'] for sc in pg[1]]
d.setdefault('tr', {})[lang] = {k: T[k] for k in keys if T.get(k)}
json.dump(d, open(dataf, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(dataf, lang, len(d['tr'][lang]), 'of', len(keys), 'missing:', [k for k in keys if not T.get(k)], 'unused:', [k for k in T if k not in keys])
