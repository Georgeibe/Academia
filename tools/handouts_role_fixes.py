"""Corrections of the sentence members in the syntax handouts, tools/handouts_role_fixes.tsv: handout|example|word number (from 1)|word|old role|new role|ground.
usage: python3 tools/handouts_role_fixes.py [--check]   writes them into tools/handouts_src/ (roles and the analysed parts that consist of such words); then
handouts_build.py and handouts_tokens.py. --check: every line stands in the source as decided, and the members agree with the texts of the site (function `against`)."""
import json, os, re, sys, glob
R = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, R)
import handouts_site as hs
FILE = os.path.join(R, 'handouts_role_fixes.tsv')
# code of a word card on the site -> role in the handouts
CODE = {'s': 'subj', 'p': 'pred', 'n': 'pnom', 'o': 'obj', 'i': 'iobj', 'a': 'attr', 'd': 'adv', 'S': 'isubj', 'P': 'ipred', 'c': 'conj', 't': 'art'}
def fixes(): return [l.rstrip('\n').split('|') for l in open(FILE, encoding='utf8') if l.strip() and l[0] != '#']
def words(g): return [w for w in (hs.wn(x) for x in g.replace('[', '').replace(']', '').split()) if w]
def problems(F, H):
    """lines that do not stand in the handouts as decided"""
    out = []
    for f in F:
        if len(f) != 7 or f[0] not in H or not 0 < int(f[1]) <= len(H[f[0]]['examples']): out.append((*f[:4], 'no such example')); continue
        e = H[f[0]]['examples'][int(f[1]) - 1]; ws = words(e['g']); q = int(f[2]) - 1
        if q >= len(ws) or ws[q] != hs.wn(f[3]): out.append((*f[:4], 'another word stands there'))
        elif e['r'][q] != f[5]: out.append((*f[:4], f'has {e["r"][q]}, decided {f[5]}'))
        elif not f[6]: out.append((*f[:4], 'no ground'))
    return out
def pairs(H):
    """(handout, example, word number, word, code on the site, role here, text, word index) for every word found once on the page of the site it comes from"""
    for h in H.values():
        D = h.get('D') or h
        for n, e in enumerate(h['examples'], 1):
            pg = hs.page(e); sp = hs.site(pg) if pg else None
            if not sp or 'R' not in sp[0]: continue
            d, idx = sp; sf = [hs.wn(d['W'][i][0]) for i in idx]; ws = words(e['g'])
            for q in range(len(ws)):
                lo = max(0, min(q - 1, len(ws) - 3)); k = ws[lo:lo + 3]; at = [x for x in range(len(sf) - len(k) + 1) if sf[x:x + len(k)] == k]
                if len(at) == 1: i = idx[at[0] + q - lo]; yield h['id'], n, q + 1, ws[q], d['R'][i], e['r'][q], d, i
def against(H):
    """a genitive of comparison (the words the site names, GC in the data) has adv here, as it has d there. A relative attracted into the genitive (πολλαπλασίαν ἧς ἔχεις) keeps
    here the role it has in its own clause, obj: rule of the handouts"""
    return [(*p[:4], f'{p[5]} here, genitive of comparison ({p[4]}) on the site') for p in pairs(H) if str(p[7] + 1) in p[6].get('GC', {}) and p[5] != CODE[p[4]] and not (p[5] == 'obj' and p[6]['P'][p[6]['W'][p[7]][2]][0].startswith('relative pronoun'))]
def tygchano(H):
    """the participle that the site marks as supplementary with τυγχάνω, λανθάνω, φθάνω, διατελέω (tygx, member P) is ipred here (rule of the owner, 1 January 2027)"""
    out = []
    for p in pairs(H):
        d, i = p[6], p[7]
        if 'participle' in d['P'][d['W'][i][2]][0] and any(c[1] == 'tygx' and i in [*c[2], c[0]] for c in d.get('C', [])) and p[5] != 'ipred': out.append((*p[:4], f'{p[5]} here, supplementary participle ({p[4]}) on the site'))
    return out
def load(d): return {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf8')) for f in sorted(glob.glob(os.path.join(d, '*.json'))) if not f.endswith('index.json')}
if __name__ == '__main__':
    F = fixes(); src = os.path.join(R, 'handouts_src')
    if '--check' not in sys.argv:
        H = load(src); n = 0
        for i, ex, q, w, old, new, why in F:
            e = H[i]['examples'][int(ex) - 1]; ws = words(e['g']); k = int(q) - 1; assert ws[k] == hs.wn(w) and e['r'][k] in (old, new), (i, ex, q, w, e['r'][k]); n += e['r'][k] != new; e['r'][k] = new
        for i, ex in {(f[0], f[1]) for f in F}:
            e = H[i]['examples'][int(ex) - 1]; ws = words(e['g']); new = {hs.wn(f[3]): f for f in F if f[:2] == [i, ex]}
            for p in e['parts']:
                pw = [x for x in words(p[0]) if x in ws]; hit = [x for x in pw if x in new]
                if hit and p[2] == new[hit[0]][4]: p[2] = new[hit[0]][5]
        for i in {f[0] for f in F}:
            p = os.path.join(src, i + '.json'); nl = open(p, encoding='utf8').read().endswith('\n'); open(p, 'w', encoding='utf8').write(json.dumps(H[i], ensure_ascii=False, indent=1) + '\n' * nl)
        print(len(F), 'lines,', n, 'roles changed')
    H = load(os.path.join(R, '..', 'data', 'handouts')) if '--check' in sys.argv else load(src)
    b = problems(F, H) + against(H) + tygchano(H); [print(*x) for x in b]; print('wrong:', len(b)); sys.exit(1 if b else 0)
