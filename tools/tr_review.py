#!/usr/bin/env python3
"""Second reader and sample control for the reading of translations (skill anagnosis-translation-review). Sheets and answers live outside the repository.
usage: tr_review.py found OUT.tsv ANSWER.tsv …        the errors of the first readers as a list: text|lang|section, old words, new words, reason. What cannot be read as old → new is printed: by hand
       tr_review.py pairs LIST.tsv PREFIX             PREFIX.txt for the second reader: each place in two versions [1] [2] in random order; PREFIX.key says which is new. The reader never gets the key or the reason
       tr_review.py result PREFIX FIX.tsv             PREFIX.out.tsv (number, 1|2|=|0, why, own text) against the key: what he chose goes to FIX.tsv (for tr_fix.py), the rest is printed: the main AI decides beside the Greek
       tr_review.py settle FIX.tsv NOTE --by READER [--settled 'TEXT|LANG|SECTION …']   after tr_fix.py: the corrected sections, and the neighbours whose proof they touched, are recorded as read.
                                                      Only where nothing else changed: with the corrections taken back, the text must be the one that was read; the rest is printed, to be read again.
                                                      A finding does not vanish: a section with an open finding is recorded only if its note holds nothing but these corrections
                                                      (old → new, Greek words beside them), or if it is named in --settled: somebody looked at the rest of the note and it is settled.
                                                      The former note is kept in the new one
       tr_review.py sample DIR KEY WORK … [--share 5] [--planted 27] [--seed N]   sheets of about 90: a random share of the sections read as ok among sections with planted errors (KEY). Look at the planted ones: some change nothing the Greek says
       tr_review.py score KEY ANSWER.tsv …            planted errors found and missed; new findings in the sample
       tr_review.py cuts WORK OUT.txt                 cuts whose proof is out of date, words before ‖ after, Greek and translation (then tr_read.py record … --scope cut)
Tried on December 22, 2026: tools/stages/translation_review_2026-12-22.md."""
import collections, itertools, os, random, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tr_read as R
read = lambda f: [l.rstrip('\n').split('\t') for l in open(f, encoding='utf8') if l.strip() and l[0] != '#']
CACHE = {}
def tab(t, g): return CACHE.setdefault((t, g), R.table(R.data(t), g))
def sec(key): t, g, k = key.split('|'); T = tab(t, g); i = next(i for i, r in enumerate(T) if r[0] == k); return T, i
def found(out, files):
    n = 0
    with open(out, 'w', encoding='utf8') as o:
        for r in (r for f in files for r in read(f) if len(r) > 1 and r[1] == 'error'):
            T, i = sec(r[0]); x = T[i][2]; a = b = None
            if len(r) > 5 and r[4].strip() and r[5].strip(): a, b = r[4], r[5]
            elif len(r) > 3 and ' → ' in r[3]:
                l, b = r[3].rsplit(' → ', 1); b = b.strip(); a = next((l[j:] for j in range(len(l)) if (j == 0 or l[j - 1] in ' «"') and x.count(l[j:]) == 1), None)
            if a and a != b and x.count(a) == 1: o.write('\t'.join((r[0], a, b, r[3])) + '\n'); n += 1
            else: print('BY HAND', '\t'.join(r)[:600])
    print(f'{n} corrections → {out}')
def pairs(lst, pre):
    rows = read(lst); rnd = random.Random(''.join(r[0] for r in rows)); o, key, bad = [], [], 0
    for r in rows:
        T, i = sec(r[0]); g, x = T[i][1:]
        if x.count(r[1]) != 1: print(f'{r[0]}: the old words stand {x.count(r[1])} times: {r[1]}'); bad = 1; continue
        p = x.index(r[1]); s = max(0, x.rfind(' ', 0, max(0, p - 220))); v = [x[s:p + len(r[1]) + 220], x[s:p] + r[2] + x[p + len(r[1]):][:220]]; new = rnd.choice((1, 2)); v = v if new == 2 else v[::-1]
        o.append(f'### {len(o) + 1} {r[0]}\nGREEK: {T[i - 1][1][-160:] if i else ""} ‖ {g} ‖ {T[i + 1][1][:160] if i + 1 < len(T) else ""}\n[1] …{v[0]}…\n[2] …{v[1]}…\n'); key.append('\t'.join((str(len(o)), r[0], str(new), *r[1:4])))
    open(pre + '.txt', 'w', encoding='utf8').write('\n'.join(o)); open(pre + '.key', 'w', encoding='utf8').write('\n'.join(key) + '\n'); print(len(o), 'places'); return bad
def result(pre, fix):
    Q = read(pre + '.out.tsv'); A = {r[0]: r for r in Q}; K = read(pre + '.key'); n = 0; ids = [k[0] for k in K]
    bad = [f'{r[0]}: ' + ('not on the sheet' if r[0] not in ids else 'fewer than 2 fields' if len(r) < 2 else f'{r[1]!r} is no answer (1, 2, = or 0)') for r in Q if r[0] not in ids or len(r) < 2 or r[1] not in ('1', '2', '=', '0')] + [f'{i}: answered {c} times' for i, c in collections.Counter(r[0] for r in Q).items() if c > 1] + [f'{i}: no answer' for i in ids if i not in A]
    if bad: sys.exit(f'refused, nothing written: {len(bad)}: {"; ".join(bad[:8])}')
    with open(fix, 'w', encoding='utf8') as o:
        for k in K:
            a = A[k[0]]
            if a[1] == k[2]: o.write('\t'.join((k[1], *k[3:6])) + '\n'); n += 1
            else: print(f'NOT CONFIRMED {k[1]} [{ {"=": "equal", "0": "neither"}.get(a[1], "the old text") }] {k[3]} → {k[4]} | {" | ".join(a[2:])}')
    print(f'{n} of {len(K)} confirmed'); return 0
def covers(note, pairs):
    """the note holds these corrections, old → new, and no other word of a finding (Greek words name the place)"""
    for a, b in pairs:
        if (x := re.sub(r'(?<!\w)["«„“]?' + re.escape(a) + r'["»“”]? → ["«„“]?' + re.escape(b) + r'["»“”]?(?!\w)', '', note)) == note: return False
        note = x
    return not re.search(r'[^\W\u0370-\u03ff\u1f00-\u1fff]|→', note)
def settle(fix, note, by, settled=()):
    M = collections.defaultdict(list); left = []; rows = read(fix)
    if short := [r[0] for r in rows if len(r) < 3 or r[0].count('|') != 2]: sys.exit(f'refused, nothing written: a line needs text|lang|section, old words, new words: {", ".join(short[:5])}')
    if same := [r[0] for r in rows if r[1] == r[2]]: sys.exit(f'refused, nothing written: old words = new words, no correction: {", ".join(same)}')
    for r in rows: t, g, k = r[0].split('|'); M[t, g].append((k, r[1], r[2]))
    for (t, g), v in M.items():
        st = next((x[2] for x in R.survey(R.family(t)) if x[:2] == (t, g)), {})
        if no := [k for k, _, _ in v if k not in st]: sys.exit(f'refused: {t}|{g} has no section {", ".join(no[:5])}')
        prev = R.lines(R.family(t)); L = {}; F = collections.defaultdict(list); [F[k].append((a, b)) for k, a, b in v]
        dep = R.state(R.data(t), g, R.beside(t, g)); then = undone(t, g, F)
        for k in st:
            p = prev.get((t, g, k)); hit = k in F or bool(set(dep[k][1]) & set(F))
            if not hit or st[k] == 'read': continue
            if not p or p[8] not in then(k): left.append(f'{t}|{g}|{k}: ' + ('never read as a whole' if not p else 'changed by more than these corrections since it was read')); continue
            if f := R.flaw(p): left.append(f'{t}|{g}|{k}: {R.WHAT[f]}: no reading that a correction could carry on'); continue
            if k in F and p[4] != 'ok' and not covers(p[7], F[k]) and f'{t}|{g}|{k}' not in settled: left.append(f'{t}|{g}|{k}: the correction does not cover the {p[4]} noted there: {p[7]}'); continue
            L[k] = ('ok', f'corrected ({note}): ' + '; '.join(f'{a} → {b}' for a, b in F[k]) + (f'; was {p[4]}: {p[7]}' if p[7] else '')) if k in F else (p[4], p[7] if p[4] != 'ok' or p[7] else 'neighbour of a corrected section, its own words unchanged')
        if L:
            with tempfile.NamedTemporaryFile('w', suffix='.tsv', encoding='utf8') as f: f.write(''.join(f'{k}\t{a}\t{b}\n' for k, (a, b) in L.items())); f.flush(); R.record(t, g, f.name, by)
    if left: print(f'{len(left)} NOT recorded, to be read again (tr_read.py pack):'); print('\n'.join('  ' + x for x in left)); return 1
def undone(t, g, F, most=4000):
    """for a section: the hashes its proof can have had before the corrections F {section: [(old, new)]}. Where the new words stand more than once every place is tried"""
    S = R.table(R.data(t), g); near = R.beside(t, g); ix = {r[0]: i for i, r in enumerate(S)}; V = {}
    for k, c in F.items():
        X = {S[ix[k]][2]}
        for a, b in reversed(c): X = set(list(dict.fromkeys(x[:i] + a + x[i + len(b):] for x in X for i in range(len(x) - len(b) + 1) if x.startswith(b, i)))[:most])
        V[k] = {x.strip() for x in X}
    def then(k):
        i = ix[k]; at = lambda j: S[j] if 0 <= j < len(S) else near(-1 if j < 0 else 1); D = R.covered(at(i - 1), S[i], at(i + 1))
        return {R.sig([(n, gr, y) for (n, gr, _), y in zip(D, c)]) for c in itertools.islice(itertools.product(*[sorted(V[n]) if n in V else [x] for n, _, x in D]), most * 10)}
    return then
PLANT = {'ru': [(r' не (?=\w)', ' '), (r'\bнекоторые\b', 'многие'), (r'\bвсе\b', 'многие'), (r'\bпочти ', ''), (r'\bуже ', ''), (r'\bдва\b', 'три'), (r'\bещё ', ''), (r'\bсразу ', '')],
         'ka': [(r' არ (?=\w)', ' '), (r'\bყველა\b', 'ბევრი'), (r'\bთითქმის ', ''), (r'\bუკვე ', ''), (r'\bორი\b', 'სამი'), (r'\bზოგი\b', 'ყველა'), (r'\bმაშინვე ', '')],
         'en': [(r' not (?=\w)', ' '), (r'\balmost ', ''), (r'\ball the\b', 'some of the'), (r'\btwo\b', 'three'), (r'\bsome\b', 'many'), (r'\bat once ', '')]}
def sample(d, key, works, share, planted, seed):
    rnd = random.Random(seed); pool = [k for w in works for k, r in R.lines(w).items() if r[4] == 'ok' and not r[7].startswith('corrected')]; rnd.shuffle(pool); n = max(15, round(len(pool) * share / 100)); S, rest = pool[:n], pool[n:]; P = {}; used = collections.Counter()
    for x in rest:
        if len(P) >= planted: break
        t, g, k = x; T, i = sec('|'.join(x)); c = [(a, b) for a, b in PLANT.get(g, PLANT['ru' if g.startswith('ru') else 'en']) if len(re.findall(a, T[i][2])) == 1 and used[g, a] < 2]
        if c and used[g] < planted / 2: a, b = rnd.choice(c); m = re.search(a, T[i][2]); P[x] = (re.sub(a, b, T[i][2]), f'{a} → {b or "(left out)"}', T[i][2][max(0, m.start() - 25):m.end() + 25], T[i][1]); used[g, a] += 1; used[g] += 1
    A = S + list(P); rnd.shuffle(A); os.makedirs(d, exist_ok=True); sheets = max(1, round(len(A) / 90))
    with open(key, 'w', encoding='utf8') as o: o.write(''.join('\t'.join(('|'.join(x), *v[1:])) + '\n' for x, v in P.items()))
    for j in range(sheets):
        with open(os.path.join(d, f'sample{j + 1}.txt'), 'w', encoding='utf8') as o:
            for x in A[j::sheets]: T, i = sec('|'.join(x)); near = lambda q, cut: f'{q[1][cut]} / {q[2][cut]}'; o.write(R.item(*x, T[i][1], P[x][0] if x in P else T[i][2]) + f'CONTEXT before (not judged): {near(T[i - 1], slice(-120, None)) if i else ""}\nCONTEXT after (not judged): {near(T[i + 1], slice(120)) if i + 1 < len(T) else ""}\n\n')
    print(f'{n} of {len(pool)} sections read as ok, {len(P)} with a planted error, {sheets} sheets in {d}; key: {key}')
def score(key, files):
    K = {r[0]: r for r in read(key)}; A = {r[0]: r for f in files for r in read(f)}; miss = [k for k in K if k not in A or A[k][1] == 'ok']; print(f'planted: {len(K) - len(miss)} of {len(K)} found')
    [print('  missed', *K[k][:3], '| GREEK:', K[k][3]) for k in miss]; ex = [r for k, r in A.items() if k not in K and r[1] != 'ok']; print(f'sample: {len(ex)} findings in {len(A.keys() - K.keys())} sections'); [print('  ', *r) for r in ex]
def cuts(work, out):
    n = 0; w = lambda s, c: ' '.join(s.split()[c])
    with open(out, 'w', encoding='utf8') as o:
        for t, g, st in R.survey(work, 'cut'):
            T = tab(t, g)
            for i, r in enumerate(T):
                if i and st.get(r[0]) not in ('read', 'never'): o.write(f'### {t}|{g}|{r[0]}\nGREEK: {w(T[i - 1][1], slice(-20, None))} ‖ {w(r[1], slice(20))}\nTRANSLATION: {w(T[i - 1][2], slice(-25, None))} ‖ {w(r[2], slice(25))}\n\n'); n += 1
    print(n, 'cuts →', out)
if __name__ == '__main__':
    a = sys.argv[1:]; opt = {}
    while any(x.startswith('--') for x in a[:-1]): i = next(i for i, x in enumerate(a) if x.startswith('--')); opt[a[i][2:]] = a[i + 1]; del a[i:i + 2]
    c = a[0] if a else ''
    if c == 'found' and len(a) > 2: found(a[1], a[2:])
    elif c == 'pairs' and len(a) == 3: sys.exit(pairs(a[1], a[2]))
    elif c == 'result' and len(a) == 3: sys.exit(result(a[1], a[2]))
    elif c == 'settle' and len(a) == 3 and 'by' in opt and not set(opt) - {'by', 'settled'}: sys.exit(settle(a[1], a[2], opt['by'], opt.get('settled', '').split()))
    elif c == 'sample' and len(a) > 3: sample(a[1], a[2], a[3:], float(opt.get('share', 5)), int(opt.get('planted', 27)), opt.get('seed', '1'))
    elif c == 'score' and len(a) > 2: score(a[1], a[2:])
    elif c == 'cuts' and len(a) == 3: cuts(a[1], a[2])
    else: sys.exit(__doc__)
