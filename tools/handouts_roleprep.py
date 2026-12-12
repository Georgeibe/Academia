"""Prepare role-review files: /tmp/ho/roles/<id>.txt (human/agent readable) with token numbers,
current parts, candidate token indices and GLAUx dependency hints."""
import sys, json, re, glob, os, unicodedata as U
sys.path.insert(0, '/tmp/ho'); import gx
N = lambda s: U.normalize('NFC', s)
def wjs(t):  # = JS wNorm
    return re.sub(r"[^\w’']|[\d_]", '', N(t).lower()).replace("'", '’')
AU = {'Xen.': 'Xenophon', 'Pl.': 'Plato', 'Lys.': 'Lysias', 'Thuc.': 'Thucydides', 'Hdt.': 'Herodotus', 'Dem.': 'Demosthenes', 'Isoc.': 'Isocrates'}
SE = {}
def sents(a):
    if a not in SE: SE[a] = [w for f, _, _ in gx.files(a) for _, w in gx.sentences(f)]
    return SE[a]
def wordtoks(g):
    toks = re.findall(r'\[|\]|\s+|[^\s\[\]]+', g); out = []; inside = False
    for t in toks:
        if t == '[': inside = True; continue
        if t == ']': inside = False; continue
        if t.isspace() or not wjs(t): continue
        out.append((t, inside))
    return out
CASE = dict(n='nom', g='gen', d='dat', a='acc', v='voc'); MOOD = dict(i='ind', s='subj', o='opt', n='inf', m='imp', p='ptc')
def hint(x, byid):
    pt = (x.get('postag') or '---------') + '---------'
    s = f"{x['relation']}"
    if pt[0] == 'v': s += f" verb.{MOOD.get(pt[4], '?')}"
    elif pt[7] in CASE: s += f" {pt[0]}.{CASE[pt[7]]}"
    else: s += f" {pt[0]}"
    h = byid.get(x.get('head'))
    if h: s += f" ←{h['form']}"
    return s
def auto(x, B):
    pt = (x.get('postag') or '') + '---------'; r = x['relation'].split('_')[0]; h = B.get(x.get('head'))
    hp = ((h or {}).get('postag') or '') + '---------'
    if pt[0] == 'l' and r == 'ATR': return 'art'
    if r in ('AuxC', 'AuxY', 'AuxZ', 'AuxP', 'COORD', 'AuxV') or pt[0] in ('c', 'r', 'g'): return 'conj'
    if pt[0] == 'v':
        if pt[4] == 'n': return 'ipred'
        if pt[4] == 'p':
            return {'SBJ': 'subj', 'OBJ': 'obj', 'ATR': 'attr'}.get(r, 'ipred')
        return 'pred'
    if r == 'SBJ': return 'isubj' if hp[0] == 'v' and hp[4] in 'np' else 'subj'
    if r in ('PNOM', 'OCOMP'): return 'pnom'
    if r == 'OBJ': return 'obj' if pt[7] == 'a' else 'iobj'
    if r in ('ATR', 'APOS'): return 'attr'
    if r == 'ADV': return 'adv'
    if r == 'PRED': return 'pred'
    return '-'
os.makedirs('/tmp/ho/roles', exist_ok=True)
amb = 0
for p in sorted(glob.glob('/tmp/ho/out/*.json')):
    H = json.load(open(p)); iid = H['id']; out = []
    for n, e in enumerate(H['examples'], 1):
        wt = wordtoks(e['g']); kw = [wjs(t) for t, _ in wt]
        # GLAUx alignment
        a = AU.get(e['ref'].split()[0]); gw = []
        if a:
            segs = sorted((s for s in e['g'].replace('[', '').replace(']', '').split('…') if wjs(s)), key=len, reverse=True)
            key = ''.join(wjs(x) for x in segs[0].split())[:50]
            C = sents(a)
            for i, s in enumerate(C):
                if key and key in ''.join(wjs(x['form'].replace('-', '')) for x in s):
                    gw = (C[i - 1] if i else []) + s + (C[i + 1] if i + 1 < len(C) else []); break
        byid = {}
        for x in gw: byid.setdefault(x['id'], x)
        forms = [wjs(x['form'].replace('-', '')) for x in gw]
        H_ = {}; HX = {}; HB = {x['id']: x for x in gw}
        j0 = 0
        for q, k in enumerate(kw):
            jj = next((j for j in range(j0, len(forms)) if forms[j] == k), None)
            if jj is None: jj = next((j for j in range(len(forms)) if forms[j] == k), None)
            if jj is not None: H_[q] = hint(gw[jj], HB); HX[q] = gw[jj]; j0 = jj + 1
        out.append(f"## ex {n} | {e['ref']} | {e['tr']['en'][:160]}")
        for q, (t, ins) in enumerate(wt):
            x = HX.get(q)
            out.append(f"{q}\t{t}\t{'*' if ins else ''}\t{auto(x, HB) if x else '-'}\t{H_.get(q, '?')}")
        continue
        out.append('  ' + '  '.join(f"{q}:{t}{'*' if ins else ''}" for q, (t, ins) in enumerate(wt)))
        out.append('  (* = inside [ ])')
        for pi, pr in enumerate(e['parts']):
            ws = [w for w in pr[0].split() if wjs(w)]
            used = set(); cand = []
            for w in ws:
                c = [q for q, k in enumerate(kw) if k == wjs(w)]
                cand.append(c)
            flag = ' AMBIG' if any(len(c) != 1 for c in cand) else ''
            amb += bool(flag)
            hs = ' | '.join(f"{w}={c}:{'; '.join(H_.get(q, '?') for q in c)}" for w, c in zip(ws, cand))
            out.append(f"  part {pi}: «{pr[0]}» role={pr[2]}{flag}  || {hs}  || {pr[1]['en'][:70]}")
    open(f'/tmp/ho/roles/{iid}.tsv', 'w').write('\n'.join(out))
print('ambiguous parts', amb)
