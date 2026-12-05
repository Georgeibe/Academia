"""Hand corrections of OCR errors, checked against the scan: tools/weisman/fixes.json (lemma -> full entry text).
Run after build.py: python3 tools/weisman/apply_fixes.py"""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(here, '..', '..', 'data', 'weisman.json')
W = json.load(open(p, encoding='utf-8'))
F = json.load(open(os.path.join(here, 'fixes.json'), encoding='utf-8'))
for k, v in F.items():
    if k not in W: print('not in weisman.json:', k)
    W[k] = v
json.dump(W, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(F), 'entries corrected')
