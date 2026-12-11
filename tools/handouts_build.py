"""Syntax handouts: copy reviewed handout JSON files into data/handouts/ and write the index.
usage: python3 tools/handouts_build.py SRC_DIR   (SRC_DIR holds <id>.json in the handout format)"""
import json, os, sys
ORDER = ['gen_abs', 'acc_inf', 'nom_inf', 'double_acc', 'gen_part', 'gen_comp', 'dat_instr', 'acc_resp',
         'art_inf', 'hoste', 'pot_opt', 'cond', 'purpose', 'verbal_adj', 'suppl_ptc', 'obl_opt']
src = sys.argv[1]; dst = os.path.join(os.path.dirname(__file__), '..', 'data', 'handouts')
idx = []
for i in ORDER:
    p = os.path.join(src, i + '.json')
    if not os.path.exists(p): continue
    H = json.load(open(p, encoding='utf8'))
    for e in H['examples']:
        for k in ('rel', 'lit', 'tr'): assert all(e[k].get(l) for l in ('en', 'ru', 'ka')), (i, e['ref'], k)
    json.dump(H, open(os.path.join(dst, i + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    idx.append({'id': i, 'gr': H['gr'], 'title': H['title'], 'n': len(H['examples'])})
json.dump(idx, open(os.path.join(dst, 'index.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(idx), 'handouts')
