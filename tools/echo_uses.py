#!/usr/bin/env python3
"""The uses of ἔχω in Plato and Xenophon: tools/echo_uses.tsv has one line for every form (codes in its head). tools/idioms.py takes from here the marks of ἔχω for these texts, instead of looking for εὖ, κακῶς + ἔχω by pattern; the textbooks keep the pattern.
Sources of the classes: LSJ s.v. ἔχω A.III (have means or power, be able; know), B (with adverbs of manner; ἔχων with a present); Smyth 1438, 1441 (adverb, with genitive), 599 b, 1963 (aorist participle; a: in Attic prose ἔχω usually keeps its own force), 2062 a (ἔχων, persistently).
usage: echo_uses.py        checks the register against the texts; exit 1 on a fault"""
import hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import infinitives as inf; from mark_fixes import at
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTS = 'apology euthyphro crito phaedo alcibiades hippiasmajor laches charmides ion protagoras meno gorgias phaedrus psymposium theaetetus sophist statesman parmenides'.split() + \
    [f'anabasis-{k}' for k in range(1, 8)] + [f'cyropaedia-{k}' for k in range(1, 9)] + [f'memorabilia-{k}' for k in range(1, 5)] + ['oeconomicus', 'symposium', 'xapology']
MARK = {'I': {'echo_inf'}, 'A': {'echo_adv', 'eu_echein', 'kakos_echein'}, 'S': {'echo_houtos'}, 'R': {'echo_ptc'}, 'H': {'echo_ptc_own', 'echo_ptc_open'}, 'Q': {'echo_q'}, 'E': {'echo_echon'}, 'M': set(), 'N': set(), 'F': set(), 'P': set()}
IDS = {m for v in MARK.values() for m in v}
OLD = {'eu_echein', 'kakos_echein'}   # marks that stood before the register: with τὸ σῶμα as object they may stay, though the code is P and the place is open (tools/open_readings.tsv)
def lines(): return [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools', 'echo_uses.tsv'), encoding='utf8') if l.strip() and l[0] != '#']
def words(d, S, r): return [at(d['W'], S, r[1], f) for f in r[5].split() if f != '-']
def marks(t, d, rows=None):
    """[[words, id], …] of one text, as in data/TEXT.json"""
    S = inf.sections(d); return [[sorted([inf.one(d['W'], *S[r[1]], r[2]), *words(d, S, r)]), r[4]] for r in (lines() if rows is None else rows) if r[0] == t and r[4] != '-']
def check(rows, D):
    bad = []; seen = set()
    for r in rows:
        no = lambda why, *x: bad.append((why, *r[:3], *x))
        if len(r) != 9: no('not nine fields'); continue
        t, s, f, code, mark, w, sure, who, note = r
        if t not in D or code not in MARK or sure not in ('0', '1') or who not in ('two', 'third'): no('unknown text, code, certainty or reader'); continue
        d = D[t]; W, S = d['W'], inf.sections(d); par = lambda j: d['P'][W[j][2]][0] if W[j][2] is not None else ''
        try: j = inf.one(W, *S[s], f); js = words(d, S, r)
        except (KeyError, ValueError) as e: no('no such place', str(e)); continue
        if (t, j) in seen: no('twice')
        seen.add((t, j))
        if d['L'][W[j][1]][0] != 'ἔχω': no('no form of ἔχω'); continue
        want = MARK[code]
        if mark == '-':
            if want and sure == '1': no('a sure place without its mark')
        elif mark not in want and not (code == 'P' and mark in OLD and ' or A' in note): no('the mark is not that of the code', mark)
        elif (sure == '0') != (mark == 'echo_ptc_open') and not (code == 'P' and mark in OLD): no('unsure, and marked')
        if code == 'I' and any('infinitive' not in par(k) for k in js): no('a word that is no infinitive')
        if code in 'RH' and (not js or any('participle' not in par(k) for k in js)): no('no participle')
        if code == 'E' and ('participle' not in par(j) or not js): no('no participle ἔχων, or no verb')
        if code in 'ISAQ' and not js and len(note) < 5: no('the word to be understood is not named in the note')
    for t, d in D.items():
        S = inf.sections(d); left = [k for k, w in enumerate(d['W']) if d['L'][w[1]][0] == 'ἔχω' and (t, k) not in seen]
        bad += [('an ἔχω without a line', t, inf.spot(d, next(s for s, (a, b) in S.items() if a <= k < b), [k])) for k in left]
    return bad
HERE = os.path.join(R, 'tools', 'stages', 'echo_uses'); PACKS = dict(P=(TEXTS[:18], 7), X=(TEXTS[18:], 5))
SHEETS = {}
def places(t, d):
    if (t, id(d)) not in SHEETS: SHEETS[t, id(d)] = (d, [x[:3] for x in sheet(t, d)])
    return SHEETS[t, id(d)][1]
def sheet(t, d, asked=None, every=False, right=45, back=8):
    """[(id, first word of the shown sentence, the ἔχω, line)] as the readers had it: the number of a word in an answer counts from that first word"""
    W, S = d['W'], inf.sections(d); after = [''] * len(W); out = []; P = {f'{q[0]}.{x[0]}': x[1] for q in d['pages'] for x in q[1]}
    for s, (a, b) in S.items():
        pos = 0
        for j in range(a, b):
            m = re.compile(r'[⟨⟩\[\]†]*'.join(map(re.escape, W[j][0]))).search(P[s], pos)
            if not m: continue
            if j > a: after[j - 1] = P[s][pos:m.start()].strip()
            pos = m.end()
        after[b - 1] = P[s][pos:].strip()
    for s, (first, last) in S.items():
        for j in range(first, last):
            if not (asked(j) if asked else d['L'][W[j][1]][0] == 'ἔχω'): continue
            a = b = j
            while a > 0 and j - a < 45 and not re.search('[.;]', after[a - 1]): a -= 1
            while b < len(W) - 1 and b - j < right and not re.search('[.;]', after[b]): b += 1
            if j - a < 4: a = max(0, a - back)
            par = lambda k: d['P'][W[k][2]][0] if W[k][2] is not None else ''
            num = lambda k: f'/{k - a + 1}' if k == j or every or re.search('infinitive|participle|adverb|interrogative|relative|conjunction', par(k)) or par(k).startswith('verbal') else ''
            out.append((f'{t}.{s}.{j - first + 1}', a, j, ' '.join((f'**{W[k][0]}**' if k == j else W[k][0]) + num(k) + after[k] for k in range(a, b + 1))))
    return out
def rd(f, here=None): return [l.rstrip('\n').split('\t') for l in open(os.path.join(here or HERE, f), encoding='utf8') if l.strip() and l[0] != '#']
def digest(b): return hashlib.sha256(b).hexdigest()
def kept(here):
    """files of a folder of answers that are not as they were recorded (files.tsv)"""
    now = {f: digest(open(os.path.join(here, f), 'rb').read()) for f in os.listdir(here) if f != 'files.tsv'}; was = {f[0]: f[1] for f in rd('files.tsv', here)}
    return now, [('a kept file changed, is gone or is not in the list', f) for f in sorted(now.keys() | was.keys()) if now.get(f) != was.get(f)]
def fault(q, codes, least=1):
    """why an answer [code, companions, sure, note] cannot be used, or None: nothing is guessed for what a reader left out (no certainty is not certainty)"""
    if len(q) != 4: return 'not five fields'
    if q[0] not in set(codes): return f'unknown code {q[0]!r}'
    if q[2] not in ('0', '1'): return f'certainty is neither 0 nor 1: {q[2]!r}'
    for c in q[1].split(',') if q[1] != '-' else []:
        m = re.fullmatch(r'(\d+):(\S+)', c.strip())
        if not m or int(m[1]) < least: return f'not number:word: {c!r}'
def take(f, here, codes, into, least=1, end=True):
    """the answers of one file into {id: [code, companions, sure, note]}; returns what is wrong. A second answer for a place never replaces the first; the last line is END and the number of answers"""
    bad, L = [], rd(f, here); stop = [r for r in L if r[0] == 'END']; L = [r for r in L if r[0] != 'END']
    if end and (len(stop) != 1 or rd(f, here)[-1] != ['END', str(len(L))]): bad.append(('incomplete: the last line is not END and the number of answers', f, len(L)))
    for r in L:
        why = fault(r[1:], codes, least)
        if why: bad.append(('unusable answer', f, r[0], why))
        elif r[0] in into: bad.append(('answered twice', f, r[0]))
        else: into[r[0]] = r[1:]
    return bad
def answers():
    """(first reader, second, third): {id: [code, companions, sure, note]}, the third with the answers to planted differences; and what is wrong with the files"""
    out = ({}, {}, {}); now, bad = kept(HERE)
    for f in sorted(now):
        m = re.fullmatch(r'(?:r([12])[PX]\d|(third))\.ans\.tsv', f)
        if m: bad += take(f, HERE, MARK, out[int(m[1]) - 1 if m[1] else 2], 0, False)     # number 0: a word beyond the sentence shown; these files have no last line
    return out, bad
def expected(D, A, decisions):
    """{(text, index of the ἔχω): (code, companions as indices, sure, who)} that follows from the answers and the decisions; and what is wrong"""
    one, two, third = A; bad, out, used = [], {}, set(); dec = {}
    for r in decisions:
        if len(r) != 5 or len(r[4]) < 20: bad.append(('a decision needs five fields and a reason', *r[:2])); continue
        if r[0] in dec: bad.append(('two decisions for one place', r[0]))
        dec[r[0]] = r
    planted = {k for k in json.load(open(os.path.join(HERE, 'planted_third.json')))}; ids = set()
    for t, d in D.items():
        S = inf.sections(d); W = d['W']
        for i, a, j in places(t, d):
            ids.add(i); x, y, z = one.get(i), two.get(i), third.get(i)
            if not x or not y: bad.append(('not read by two', i)); continue
            differ = x[0] != y[0] or set(x[1].split(',')) != set(y[1].split(',')) and x[0] in 'IASREQ' or '0' in (x[2], y[2])
            if differ and not z: bad.append(('the readers differ and no third decided', i)); continue
            if z and not differ and i not in planted: bad.append(('a third reading that nothing asked for', i))
            code, w, sure = (z if differ else x)[:3]; js = []
            for c in w.split(','):
                n, _, f = c.strip().partition(':')
                if not f: continue
                k = a + int(n) - 1 if int(n) else min((k for k in range(max(0, a), min(len(W), j + 60)) if W[k][0] == f), key=lambda k: abs(k - j), default=-1)
                if k < 0 or W[k][0] != f: bad.append(('a word that is not there', i, c)); continue
                js.append(k)
            who = 'third' if differ else 'two'
            if i in dec:
                _, code2, w2, sure2, why = dec[i]; used.add(i); s = i[len(t) + 1:].rsplit('.', 1)[0]
                try: js2 = [at(W, S, s, f) for f in w2.split() if f != '-']
                except (KeyError, ValueError) as e: bad.append(('decision: no such word', i, str(e))); continue
                if (code2, sorted(js2), sure2) == (code, sorted(js), sure): bad.append(('a decision that decides nothing', i))
                code, js, sure = code2, js2, sure2
            out[t, j] = (code, tuple(sorted(js)) if code in 'IASREQ' or i in dec else (), sure, who)
    bad += [('a decision for no place', i) for i in dec.keys() - used] + [('an answer for no place', i) for i in (one.keys() | two.keys() | third.keys()) - ids if i != 'END']; return out, bad
def against(rows, D, A, decisions):
    """what in the register does not follow from the answers of the readers and the decisions (tools/stages/echo_uses/decisions.tsv)"""
    E, bad = expected(D, A, decisions); seen = set()
    for r in rows:
        try: d = D[r[0]]; S = inf.sections(d); j = inf.one(d['W'], *S[r[1]], r[2]); got = (r[3], tuple(sorted(words(d, S, r))), r[6], r[7])
        except (KeyError, ValueError, IndexError): continue   # check() names it
        e = E.get((r[0], j)); seen.add((r[0], j))
        if e is None: bad.append(('no reading for this line', *r[:3]))
        elif e != got: bad += [(f'not what the readers and decisions say: {w}', *r[:3], str(x), str(y)) for w, x, y in zip(('code', 'words', 'sure', 'who'), got, e) if x != y]
    return bad + [('a reading without a line', t, str(j)) for t, j in E if (t, j) not in seen]
OTHER = {('laches 186.2', 'ἔχειν'), ('charmides 176.2', 'ἔχειν')}   # in the journal for the infinitive, not for the use of ἔχω
def journal(rows, D, listed):
    """an unsure line without its entry in tools/open_readings.tsv, or an entry for a line that is sure"""
    F = {w[0] for d in D.values() for w in d['W'] if d['L'][w[1]][0] == 'ἔχω'}; U = {(f'{r[0]} {r[1]}', r[2].split('#')[0]) for r in rows if r[6] == '0'}; O = {(r[0], r[1]) for r in listed if r[0].split(' ')[0] in D and r[1] in F and r[3] != 'which construction the infinitive has'}   # an open construction of the infinitive ἔχειν (tools/infinitives.tsv) says nothing about the use of ἔχω
    return [('unsure, and not in the journal of open readings', *x) for x in sorted(U - O)] + [('open in the journal, sure in the register', *x) for x in sorted(O - U - OTHER)]
def opened(): return [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools', 'open_readings.tsv'), encoding='utf8') if l.strip() and l[0] != '#']
if __name__ == '__main__':
    import collections
    L = lines(); D = {t: inf.data(t) for t in TEXTS}; A, b = answers(); b += check(L, D) + against(L, D, A, rd('decisions.tsv')) + journal(L, D, opened()); [print(*y) for y in b]; print(len(L), 'forms of ἔχω;', dict(collections.Counter(r[3] for r in L)), '; wrong:', len(b)); sys.exit(1 if b else 0)
