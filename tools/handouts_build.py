"""Syntax handouts: copy reviewed handout JSON files into data/handouts/ and write the index.
usage: python3 tools/handouts_build.py SRC_DIR   (SRC_DIR holds <id>.json in the handout format)"""
import json, os, sys
CATS = [('cases', ['acc_resp', 'acc_ext', 'double_acc', 'gen_part', 'gen_comp', 'gen_causae', 'gen_sep', 'gen_obj', 'gen_subj', 'gen_mat', 'gen_abund', 'gen_pretii',
                    'dat_instr', 'dat_poss', 'dat_auct', 'dat_resp', 'dat_causae', 'dat_modi', 'dat_mens']),
        ('inf', ['acc_inf', 'nom_inf', 'art_inf']),
        ('ptc', ['gen_abs', 'acc_abs', 'ptc_coni', 'ptc_attr', 'ptc_subst', 'suppl_ptc']),
        ('moods', ['pot_opt', 'opt_desid', 'subj_hort', 'subj_delib', 'subj_prohib', 'verbal_adj']),
        ('clauses', ['cond', 'purpose', 'hoste', 'temporal', 'causal', 'concessive', 'relative', 'rel_attr']),
        ('other', ['orat_obl', 'obl_opt', 'negation', 'ad_sensum'])]
ORDER = [i for _, ids in CATS for i in ids]
CAT = {i: c for c, ids in CATS for i in ids}
src = sys.argv[1]; dst = os.path.join(os.path.dirname(__file__), '..', 'data', 'handouts')
idx = []
for i in ORDER:
    p = os.path.join(src, i + '.json')
    if not os.path.exists(p): continue
    H = json.load(open(p, encoding='utf8'))
    for e in H['examples']:
        for k in ('rel', 'lit', 'tr'): assert all(e[k].get(l) for l in ('en', 'ru', 'ka')), (i, e['ref'], k)
    json.dump(H, open(os.path.join(dst, i + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    idx.append({'id': i, 'gr': H['gr'], 'title': H['title'], 'n': len(H['examples']), 'cat': CAT[i]})
json.dump(idx, open(os.path.join(dst, 'index.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(idx), 'handouts')
