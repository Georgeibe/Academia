"""Syntax handouts: copy reviewed handout JSON files into data/handouts/ and write the index.
usage: python3 tools/handouts_build.py SRC_DIR   (SRC_DIR holds <id>.json in the handout format)"""
import json, os, sys
CATS = [('cases', ['acc_resp', 'acc_ext', 'double_acc', 'gen_part', 'gen_comp', 'gen_causae', 'gen_sep', 'gen_obj', 'gen_subj', 'gen_mat', 'gen_abund', 'gen_pretii',
                    'dat_instr', 'dat_poss', 'dat_auct', 'dat_resp', 'dat_causae', 'dat_modi', 'dat_mens',
                    'gen_crim', 'gen_excl', 'gen_temp', 'acc_int', 'acc_ret', 'dat_comm', 'dat_soc', 'dat_eth', 'dat_temp']),
        ('inf', ['acc_inf', 'nom_inf', 'art_inf']),
        ('ptc', ['gen_abs', 'acc_abs', 'ptc_coni', 'ptc_attr', 'ptc_subst', 'suppl_ptc', 'acc_ptc']),
        ('moods', ['pot_opt', 'opt_desid', 'subj_hort', 'subj_delib', 'subj_prohib', 'hort_aor', 'verbal_adj']),
        ('clauses', ['cond', 'purpose', 'hoste', 'temporal', 'causal', 'concessive', 'relative', 'rel_attr', 'prin', 'timendi', 'curandi', 'impediendi']),
        ('other', ['orat_obl', 'obl_opt', 'interrog', 'negation', 'ad_sensum', 'attica']),
        ('particles', ['an', 'part_conn', 'part_emph', 'part_adv'])]
# inside each section: most frequent first (tools/handouts_freq.json); a top-10 list "start here" across sections
FREQ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'handouts_freq.json'), encoding='utf8'))['counts']
CATS = [(c, sorted(ids, key=lambda i: -FREQ.get(i, 0))) for c, ids in CATS]
TOP = [i for i in sorted(FREQ, key=lambda i: -FREQ[i]) if i not in ('part_conn', 'part_emph', 'part_adv', 'negation', 'an')][:10]
ORDER = [i for _, ids in CATS for i in ids]
CAT = {i: c for c, ids in CATS for i in ids}
import re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from handouts_schemas import insert as add_schema
def strip_map(h):
    out, pos, i = [], [], 0
    while i < len(h):
        if h[i] == '<':
            j = h.find('>', i); i = (j + 1) if j >= 0 else len(h); continue
        out.append(h[i]); pos.append(i); i += 1
    return ''.join(out), pos
def balanced(frag):
    st = []
    for m in re.finditer(r'<(/?)([a-zA-Z]+)[^>]*?(/?)>', frag):
        if m.group(3): continue
        if m.group(1):
            if not st or st[-1] != m.group(2).lower(): return False
            st.pop()
        else: st.append(m.group(2).lower())
    return not st
def linkify(h, me, TT):
    # wrap every mention of another handout's full title in a link to it (titles of the same language only)
    for tid, title in TT:
        if tid == me or len(title) < 8: continue
        txt, pos = strip_map(h); k = 0; parts = []; last = 0
        while True:
            a = txt.find(title, k)
            if a < 0: break
            b = a + len(title); k = b
            ra, rb = pos[a], pos[b - 1] + 1
            frag = h[ra:rb]
            before = h[:ra]
            if not balanced(frag) or before.count('<a ') > before.count('</a>'): continue
            parts.append(h[last:ra] + f'<a class="hlink" href="#syntax/{tid}">' + frag + '</a>'); last = rb
        if parts: h = ''.join(parts) + h[last:]
    return h
src = sys.argv[1]; dst = os.path.join(os.path.dirname(__file__), '..', 'data', 'handouts')
TT = {l: [] for l in ('en', 'ru', 'ka')}
for i in ORDER:
    p = os.path.join(src, i + '.json')
    if os.path.exists(p):
        for l, v in json.load(open(p, encoding='utf8'))['title'].items(): TT[l].append((i, v))
for l in TT: TT[l].sort(key=lambda x: -len(x[1]))
idx = []; nl = 0; OUT = {}
for i in ORDER:
    p = os.path.join(src, i + '.json')
    if not os.path.exists(p): continue
    H = json.load(open(p, encoding='utf8'))
    for e in H['examples']:
        for k in ('rel', 'lit', 'tr'): assert all(e[k].get(l) for l in ('en', 'ru', 'ka')), (i, e['ref'], k)
    for b in H['intro']:
        for l in ('en', 'ru', 'ka'):
            if b['html'].get(l):
                new = linkify(b['html'][l], i, TT[l]); nl += new.count('class="hlink"') - b['html'][l].count('class="hlink"'); b['html'][l] = new
    # deep links: anchor of a site text + the section of the reference (Anab. 6.6.1 → anabasis-6-6-1; Pl. Apol. 21b → apology-21-b)
    for e in H['examples']:
        a = e.get('anchor')
        if not a or a.count('-') > (2 if re.match(r'(anabasis|cyropaedia|memorabilia)-', a) else 1): continue
        nums = re.findall(r'(\d+)([a-e])?', e['ref'].split(' ', 2)[-1])
        if re.match(r'apology-', a) and e['ref'].startswith('Pl.'):
            m = re.search(r'(\d+)([a-e])', e['ref'])
            if m and a == f'apology-{m.group(1)}': e['anchor'] = f'{a}-{m.group(2)}'
        elif a == 'xapology-1' and nums: e['anchor'] = f'{a}-{nums[0][0]}'
        elif nums:
            parts = [n for n, _ in nums]
            want = a.split('-')[1:]
            if parts[:len(want)] == want and len(parts) > len(want): e['anchor'] = a + '-' + parts[len(want)]
    add_schema(H)
    OUT[i] = H
    # search keywords: Latin terms (in <i>) and Greek words (<span lang="grc">) of the theory, in all languages
    blob = ' '.join(b['html'][l] for b in H['intro'] if not b.get('schema') for l in ('en', 'ru', 'ka') if b['html'].get(l))
    kw = set(re.findall(r'<i>([^<]{3,40})</i>', blob)) | set(re.findall(r'<span lang="grc">([^<]{1,30})</span>', blob))
    idx.append({'id': i, 'gr': H['gr'], 'title': H['title'], 'n': len(H['examples']), 'cat': CAT[i], 'f': FREQ.get(i, 0), **({'top': TOP.index(i) + 1} if i in TOP else {}), 'kw': ' · '.join(sorted(kw))[:1500]})
links = {i: set(re.findall(r'href="#syntax/([a-z_]+)"', json.dumps(H['intro'], ensure_ascii=False).replace('\\"', '"'))) - {i} for i, H in OUT.items()}
for i, H in OUT.items():
    H['see'] = [j for j in ORDER if j in OUT and (j in links[i] or i in links.get(j, ()))]
    json.dump(H, open(os.path.join(dst, i + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
json.dump(idx, open(os.path.join(dst, 'index.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(idx), 'handouts,', nl, 'cross-links')
