#!/usr/bin/env python3
"""Participles in the site's texts: where each form of each participle occurs.

Writes data/ptco/<n>.json (n = the same hash of the lemma as data/verbs, so a verb's chunk is fetched only when
its participle table is opened):
  {lemma: {key: {cell: [count, [[hash, label, before, form, after, ref], …]]}}}
key = tense + 'p' + voice as in data/verbs (ppa, ppm, apa, apm, app, fpa, fpm, fpp, rpa, rpm, tpa, tpm);
cell = 0…35 (m, f, n × sg N G D A V, pl N G D A V, du NAV GD), from the token's own parse, not from its spelling.
At most MAX examples with context per cell; the count is complete. ref = the section key of the text's
translation (D.tr[lang][ref]), so the page can show the translation of an example on demand.

Also checks every participle token against the generated paradigm (js/ptc.js through tools/ptc_node.js) and writes
tools/verbs/ptc_site_report.json: coverage and the tokens the paradigm does not contain.
usage: ptc_occ.py [--check]
"""
import json, os, sys, re, unicodedata as ud, subprocess, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verbs'))
import ptc_att as PA

ROOT = PA.ROOT; DATA = os.path.join(ROOT, 'data'); OUT = os.path.join(DATA, 'ptco')
TEXTS = [('apology', 'apology', None, 'Apol.'), ('euthyphro', 'euthyphro', None, 'Euthphr.'), ('crito', 'crito', None, 'Crit.'), ('phaedo', 'phaedo', None, 'Phd.'), ('alcibiades', 'alcibiades', None, 'Alc. 1'), ('hippiasmajor', 'hippiasmajor', None, 'Hp. Ma.'), ('laches', 'laches', None, 'La.'), ('charmides', 'charmides', None, 'Chrm.'), ('ion', 'ion', None, 'Ion'), ('protagoras', 'protagoras', None, 'Prt.'), ('meno', 'meno', None, 'Men.'), ('gorgias', 'gorgias', None, 'Grg.'), ('phaedrus', 'phaedrus', None, 'Phdr.'), ('psymposium', 'psymposium', None, 'Smp.'), ('theaetetus', 'theaetetus', None, 'Tht.'), ('sophist', 'sophist', None, 'Sph.'), ('statesman', 'statesman', None, 'Plt.'), ('parmenides', 'parmenides', None, 'Prm.')]
TEXTS += [(f'anabasis-{b}', 'anabasis', b, 'Anab.') for b in range(1, 8)]
TEXTS += [(f'cyropaedia-{b}', 'cyropaedia', b, 'Cyr.') for b in range(1, 9)]
TEXTS += [(f'memorabilia-{b}', 'memorabilia', b, 'Mem.') for b in range(1, 5)]
TEXTS += [('xapology', 'xapology', None, 'Xen. Apol.'), ('symposium', 'symposium', None, 'Symp.'), ('oeconomicus', 'oeconomicus', None, 'Oec.')]
TEXTS += [(f'cherny-{b}', 'cherny', b, 'Cherny ' + 'I' * b) for b in range(1, 4)]
TEXTS += [('kuehner', 'kuehner', None, 'Kühner'), ('white', 'white', None, 'White'), ('rouse', 'rouse', None, 'Rouse'), ('yanzina', 'yanzina', None, 'Yanzina')]
MAX, CROP = 4, 60
EIMI_TAG = ' (εἶμι)'
TENSE = {'present': 'p', 'aorist': 'a', 'future': 'f', 'perfect': 'r', 'future perfect': 't'}
CASE = {'nominative': 0, 'genitive': 1, 'dative': 2, 'accusative': 3, 'vocative': 4}


def vb_hash(s):  # = vbHash in js/app.js
    x = 5381
    for c in s: x = (x * 33 + ord(c)) & 0xffffffff
    return x % 64


def parse_key(p):
    """'verb: aorist passive participle, genitive plural feminine' → ('app', cell) or None"""
    p = p.split(' · ')[-1]
    m = re.match(r'verb: (present|aorist|future perfect|future|perfect) (active|middle/passive|middle|passive) participle, (\w+) (singular|plural|dual) (masculine|feminine|neuter)', p)
    if not m: return None
    t, v, c, n, g = m.groups()
    v = 'a' if v == 'active' else 'p' if (v == 'passive' and t in 'af' or v == 'passive' and t in ('aorist', 'future')) else 'm'
    k = TENSE[t] + 'p' + v
    gi = 'mfn'.index(g[0])
    if n == 'dual': ci = 10 + (0 if c in ('nominative', 'accusative', 'vocative') else 1)
    else: ci = CASE[c] + (5 if n == 'plural' else 0)
    return k, gi * 12 + ci


def sentence(txt, i, j):
    a = max(txt.rfind(c, 0, i) for c in '.;·!?'); a = 0 if a < 0 else a + 1
    bs = [b for b in (txt.find(c, j) for c in '.;·!?') if b >= 0]; b = min(bs) + 1 if bs else len(txt)
    pre, post = txt[a:i].lstrip(), txt[j:b].rstrip()
    if len(pre) > CROP:
        k = pre.find(' ', len(pre) - CROP); pre = '… ' + pre[k + 1:] if k >= 0 else pre
    if len(post) > CROP:
        k = post.rfind(' ', 0, CROP); post = post[:k] + ' …' if k > 0 else post
    return pre, post


def collect():
    """participle tokens of the site's texts: (occ {lemma: {key: {cell: [count, examples]}}}, [(lemma, key, cell, form, label)])"""
    occ = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(lambda: [0, []])))
    toks = []
    for stem, tid, book, lab in TEXTS:
        d = json.load(open(os.path.join(DATA, stem + '.json'), encoding='utf-8'))
        L, W, P = d['L'], d['W'], d['P']
        steph = d.get('scheme') != 'section'
        for pg in d['pages']:
            p = pg[0]
            for sc in pg[1]:
                vs, txt, (r0, r1) = sc[0], sc[1], sc[2]
                key = f'{p}{"abcde"[vs - 1]}' if steph else f'{p}.{vs}'
                label = f'{lab} ' + (f'{book}.' if book and tid != 'cherny' else '') + key
                hsh = tid + (f'-{book}' if book else '') + f'-{p}'
                cur = 0
                for wi in range(r0 - 1, r1):
                    w = W[wi]; f = w[0]
                    if not any(c.isalpha() for c in f): continue
                    i = txt.find(f, cur)
                    if i < 0: continue
                    cur = i + len(f)
                    if len(w) < 3 or w[2] is None: continue
                    pk = parse_key(P[w[2]][0])
                    if not pk: continue
                    # the verb table the card opens: the main entry of a morphological lemma (εἶμι forms → ἔρχομαι, js/app.js show())
                    lem = L[w[1]][7] if len(L[w[1]]) > 7 else L[w[1]][0].replace(EIMI_TAG, '')
                    k, ci = pk
                    o = occ[lem][k][ci]; o[0] += 1
                    if len(o[1]) < MAX:
                        pre, post = sentence(txt, i, cur)
                        o[1].append([hsh, label, pre, f, post, key])
                    toks.append((lem, k, ci, f, label))
    return occ, toks


SCLS = {}
for _ln in open(os.path.join(ROOT, 'tools/verbs/ptc_site_class.tsv'), encoding='utf-8'):
    if _ln.strip() and not _ln.startswith('#'):
        _x = _ln.rstrip('\n').split('\t'); SCLS[(_x[0], _x[1])] = _x[2:]


def main(check=False):
    occ, toks = collect()
    # the generated paradigms of these participles
    files = {}
    import glob
    for pth in glob.glob(os.path.join(DATA, 'verbs', '*.json')): files.update(json.load(open(pth, encoding='utf-8')))
    jobs, where = [], []
    for lem, ks in occ.items():
        V = files.get(lem, {})
        for k in ks:
            if k not in V: continue
            hints = [x for kk, s in V.items() if kk[0] == k[0] and len(kk) == 3 for y in re.split('[|,]', s) for x in y.split('/') if x]
            ms, fs, ns = [x.split('/') for x in (V[k].split(',') + ['', ''])[:3]]
            if not any(ms) and ns and ns[0]: ms = [re.sub('ός$', 'ώς', re.sub('όν$', 'ών', ns[0]))]   # impersonal: only the neuter (ἐξόν)
            for i, m in enumerate(ms):
                if m: jobs.append([m, fs[i] if i < len(fs) else '', ns[i] if i < len(ns) else '', lem, k, hints]); where.append((lem, k))
    res = PA.decline_all(jobs)
    GEN = collections.defaultdict(list)
    for (lem, k), R in zip(where, res):
        if R: GEN[(lem, k)].append([PA.norm(x) for x in PA.cellforms(R)])
    st = collections.Counter(); bad = collections.defaultdict(list)
    for lem, k, ci, f, label in toks:
        st['tokens'] += 1
        f2 = PA.one_accent(PA.norm(f))
        G = GEN.get((lem, k))
        if lem not in files: st['no verb table'] += 1; bad['no verb table'].append([lem, k, ci, f, label]); continue
        if not G: st['no such participle in the table'] += 1; bad['no such participle in the table'].append([lem, k, ci, f, label]); continue
        if any(PA.matches(f2, g[ci]) or PA.elided(f2, g[ci]) for g in G): st['ok'] += 1; continue
        if any(PA.spelling(f2) in (PA.spelling(g[ci]), PA.spelling(g[ci]) + 'ν') for g in G if g[ci]): st['spelling'] += 1; continue
        other = [PA.CELLS[j] for g in G for j, x in enumerate(g) if PA.matches(f2, x)]
        cls = SCLS.get((label, f.replace('’', '')), ['other cell (parse)' if other else 'absent'])[0]
        st[cls] += 1; bad[cls].append([lem, k, ''.join(PA.CELLS[ci]), f, label, ''.join(other[0]) if other else G[0][ci]])
    os.makedirs(OUT, exist_ok=True)
    chunks = collections.defaultdict(dict)
    for lem, ks in occ.items():
        chunks[vb_hash(lem)][lem] = {k: {str(c): v for c, v in sorted(cs.items())} for k, cs in sorted(ks.items())}
    changed = 0
    for n in range(64):
        pth = os.path.join(OUT, f'{n}.json')
        new = json.dumps(chunks.get(n, {}), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
        old = open(pth, encoding='utf-8').read() if os.path.exists(pth) else None
        if new != old:
            changed += 1
            if not check: open(pth, 'w', encoding='utf-8').write(new)
    json.dump({'stat': st, **bad}, open(os.path.join(ROOT, 'tools/verbs/ptc_site_report.json') if not check else '/tmp/ptc_site_check.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(dict(st), 'coverage %.2f%%' % (100 * (st['ok'] + st['spelling']) / max(1, st['tokens'])), 'chunks changed', changed)
    if check and changed: print('data/ptco is not up to date: run tools/ptc_occ.py', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main('--check' in sys.argv))
