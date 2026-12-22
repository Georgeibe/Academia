#!/usr/bin/env python3
"""One control sample of planted errors for every program that compares a prose text with the print, with Perseus, or a translation with
the Greek. Each program is run on the clean text and on the same damaged copies; an error counts as found if a report that the clean
text did not have stands in its section. One error per section, so nothing else can explain a new report there.
usage: bench_prose.py print|digital|cuts CONFIG.json OUT.json     CONFIG = {"name": {"root": TREE, "cmd": "… {text} {out} …", "report": "tsv"|"stdout", "sec": column}, …}
Nothing in the repository is changed: the damaged texts are written into --work (default /tmp/bench/work)."""
import collections, json, os, random, re, shutil, subprocess, sys, time, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); WORK = os.environ.get('BENCH_WORK', '/tmp/bench/work'); SRC = os.environ.get('BENCH_DATA', os.path.join(R, 'data'))
strip = lambda w: re.sub(r'^[^\w]+|[^\w’]+$', '', w)
ACUTE, GRAVE, CIRC, SMOOTH, ROUGH = '\u0301', '\u0300', '\u0342', '\u0313', '\u0314'
def load(t): return json.load(open(os.path.join(SRC, t + '.json'), encoding='utf8'))
class Text:
    """a text as sections of (printed word, [tokens]); written back with consistent word numbers"""
    def __init__(s, t):
        s.d = load(t); s.sec = []
        for p, ss in s.d['pages']:
            for x in ss:
                toks = s.d['W'][x[2][0] - 1:x[2][1]]; out = []; i = 0
                for w in x[1].split(' '):
                    n = ''; k = []; key = lambda z: ''.join(c for c in U.normalize('NFD', z.lower()) if c.isalpha())
                    while i < len(toks) and key(w).startswith(n + key(toks[i][0])) and n != key(w): n += key(toks[i][0]); k.append(toks[i]); i += 1
                    out.append([w, k])
                s.sec.append([p, x[0], out, i == len(toks)])
    def json(s):
        d = dict(s.d); W = []; P = collections.OrderedDict()
        for p, n, ws, _ in s.sec:
            a = len(W) + 1; W += [t for w in ws for t in w[1]]; P.setdefault(p, []).append([n, ' '.join(w[0] for w in ws), [a, len(W)]])
        d['W'] = W; d['pages'] = [[p, x] for p, x in P.items()]
        for k in ('C', 'R', 'S', 'Q', 'I', 'PC', 'AC', 'TN'): d.pop(k, None)
        return d
def mark(w, a, b): return U.normalize('NFC', U.normalize('NFD', w).replace(a, b, 1))
def damage(kind, ws, i, pool, rng):
    """change word i of the section; False if this word does not allow it"""
    w, t = ws[i]; core = strip(w); nw = None
    if len(t) != 1 or not core: return False
    nf = U.normalize('NFD', core)
    if kind == 'other word': nw = next((x for x in rng.sample(pool, 40) if abs(len(x) - len(core)) <= 2 and len(x) > 2 and x.lower() != core.lower()), None) if len(core) > 2 else None
    elif kind == 'ending':
        for a, b in (('ους', 'ου'), ('οις', 'οι'), ('ων', 'ον'), ('ον', 'ων'), ('ας', 'α'), ('εν', 'ε'), ('ῳ', 'ῷ')):
            if core.endswith(a) and len(core) > 3 and a != 'ῳ': nw = core[:-len(a)] + b; break
    elif kind == 'accent':
        if CIRC in nf: nw = mark(core, CIRC, ACUTE)
        elif ACUTE in nf and len(core) > 4: nw = mark(core, ACUTE, CIRC) if re.search('[ηωαιυ]' + ACUTE, nf) else None
    elif kind == 'breathing': nw = mark(core, SMOOTH, ROUGH) if SMOOTH in nf else mark(core, ROUGH, SMOOTH) if ROUGH in nf else None
    elif kind == 'punctuation':
        if w[-1] in ',·;.' : ws[i][0] = w[:-1] + {',': '·', '·': ',', ';': '.', '.': ';'}[w[-1]]; return True
        return False
    elif kind == 'dropped': del ws[i]; return True
    elif kind == 'added': x = rng.choice(pool); ws.insert(i, [x, [[x, *t[0][1:]]]]); return True
    elif kind == 'swapped':
        if len(ws[i + 1][1]) != 1 or strip(ws[i + 1][0]).lower() == core.lower(): return False
        ws[i], ws[i + 1] = ws[i + 1], ws[i]; return True
    if not nw or nw == core: return False
    ws[i] = [w.replace(core, nw), [[nw, *t[0][1:]]]]; return True
KINDS = ('other word', 'ending', 'accent', 'breathing', 'punctuation', 'dropped', 'added', 'swapped')
def greek_sample(texts, per=20, seed=20261222):
    """[(text, damaged data, {section: kind})]: several copies of each text, one error in a section, never two next to each other"""
    out = []; rng = random.Random(seed); left = {(t, k): per for t in texts for k in KINDS}
    for t in texts:
        while any(v for (x, _), v in left.items() if x == t):
            T = Text(t); pool = [strip(w[0]) for s in T.sec for w in s[2] if len(w[1]) == 1 and strip(w[0]).islower()]; done = {}; todo = [k for k in KINDS for _ in range(left[t, k])]; rng.shuffle(todo)
            idx = [i for i, s in enumerate(T.sec) if s[3] and len(s[2]) > 8]; rng.shuffle(idx); used = set()
            for k in todo:
                for i in list(idx):
                    if {i - 1, i, i + 1} & used: continue
                    ws = T.sec[i][2]; spots = list(range(2, len(ws) - 3)); rng.shuffle(spots)
                    if any(damage(k, ws, j, pool, rng) for j in spots): used.add(i); done[f'{T.sec[i][0]}.{T.sec[i][1]}'] = k; left[t, k] -= 1; break
                else: continue
            if not done: break
            out.append((t, T.json(), done))
    return out
def clause_sample(texts, langs, per=25, seed=20261222):
    """clauses moved over a section boundary (both ways), by length; negation removed; a clause dropped; a name exchanged"""
    out = []; rng = random.Random(seed); CL = r'[.!?;·:,»”]$'
    for t in texts:
        d0 = load(t); ks = [f'{p[0]}.{s[0]}' for p in d0['pages'] for s in p[1]]; pc = re.compile(CL)
        for lang in langs:
            jobs = [k for k in ('moved 3-5', 'moved 6-10', 'moved 11+', 'clause dropped', 'negation removed') for _ in range(per)]; rng.shuffle(jobs)
            while jobs:
                d = json.loads(json.dumps(d0, ensure_ascii=False)); T = d['tr'][lang]; used = set(); done = {}; rest = []
                for k in jobs:
                    order = list(range(1, len(ks) - 1)); rng.shuffle(order); ok = False
                    for i in order:
                        if {i - 2, i - 1, i, i + 1, i + 2} & used: continue
                        w = T.get(ks[i], '').split(); b = [j for j in range(3, len(w) - 2) if pc.search(w[j - 1])]
                        if k.startswith('moved'):
                            lo, hi = {'moved 3-5': (3, 5), 'moved 6-10': (6, 10), 'moved 11+': (11, 40)}[k]; f = [j for j in b if lo <= j <= hi and len(w) - j > 3]; e = [j for j in b if lo <= len(w) - j <= hi and j > 3]
                            if e and (not f or rng.random() < .5): j = rng.choice(e); T[ks[i + 1]] = ' '.join(w[j:]) + ' ' + T[ks[i + 1]]; T[ks[i]] = ' '.join(w[:j]); where = (ks[i], ks[i + 1])
                            elif f: j = rng.choice(f); T[ks[i - 1]] += ' ' + ' '.join(w[:j]); T[ks[i]] = ' '.join(w[j:]); where = (ks[i - 1], ks[i])
                            else: continue
                        elif k == 'clause dropped':
                            c = [(x, y) for x, y in zip(b, b[1:]) if 4 <= y - x <= 12]
                            if not c or len(w) < 20: continue
                            x, y = rng.choice(c); T[ks[i]] = ' '.join(w[:x] + w[y:]); where = (ks[i],)
                        else:
                            n = [j for j, x in enumerate(w) if x.lower() in {'ru': ('не', 'ни'), 'en': ('not',), 'ka': ('არ', 'ვერ')}[lang]]
                            if not n: continue
                            j = rng.choice(n); T[ks[i]] = ' '.join(w[:j] + w[j + 1:]); where = (ks[i],)
                        used.add(i); [done.__setitem__(x, k) if x == where[0] else None for x in where]; done[where[0]] = (k, where); ok = True; break
                    if not ok: rest.append(k)
                if not done: break
                out.append((t, d, done, lang)); jobs = rest
    return out
def run(cfg, text, data, extra=''):
    """reports of one program on one state of a text: Counter of (section, whole row)"""
    root = os.path.join(WORK, 'root'); shutil.rmtree(root, ignore_errors=True); os.makedirs(root + '/data')
    for f in os.listdir(SRC):
        if f.endswith('.json') and os.path.isfile(os.path.join(SRC, f)): os.symlink(os.path.join(SRC, f), f'{root}/data/{f}')
    os.remove(f'{root}/data/{text}.json'); json.dump(data, open(f'{root}/data/{text}.json', 'w', encoding='utf8'), ensure_ascii=False); out = os.path.join(WORK, 'out')
    t0 = time.time(); p = subprocess.run(cfg['cmd'].replace('{text}', text).replace('{out}', out).replace('{lang}', extra), shell=True, cwd=cfg['root'], env=dict(os.environ, ANAGNOSIS_ROOT=root), capture_output=True, text=True); dt = time.time() - t0
    if p.returncode: raise SystemExit(f'{cfg["cmd"]}: {p.stderr[-800:]}{p.stdout[-300:]}')
    L = [l.split('\t') for l in (open(out + '.tsv', encoding='utf8').read().split('\n')[1:] if cfg['report'] == 'tsv' else p.stdout.split('\n')) if '\t' in l and not l.startswith('CHECKED')]
    if cfg.get('only'): L = [l for l in L if l[0] == cfg['only']]
    S = lambda l: re.sub(r'^.*:', '', l[cfg['sec']]); drop = set(cfg.get('volatile', []))
    # only what the program says about the word itself counts; the context it prints beside it changes with any error in the section
    row = lambda l: re.search(cfg['row'], '\t'.join(l)).group(0) if cfg.get('row') else '\t'.join(x for i, x in enumerate(l) if i not in drop)
    return collections.Counter((S(l), row(l)) for l in L), dt, (p.stdout.strip().split('\n') or [''])[-1]
def main():
    mode, C, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]; os.makedirs(WORK, exist_ok=True); res = {}
    texts = C.pop('texts'); langs = C.pop('langs', ['']); per = C.pop('per', 20); sample = greek_sample(texts, per) if mode != 'cuts' else clause_sample(texts, langs, per); clean = {t: load(t) for t in texts}
    for name, cfg in C.items():
        found, tot, miss, secs = collections.Counter(), collections.Counter(), [], 0; base = {}
        for t in texts:
            for l in langs: base[t, l] = run(cfg, t, clean[t], l)
        for s in sample:
            t, d, done = s[:3]; l = s[3] if mode == 'cuts' else ''; r, dt, _ = run(cfg, t, d, l); secs += dt; new = {k for (k, row), n in (r - base[t, l][0]).items()}
            for sec, k in done.items():
                where = (sec,) if mode != 'cuts' else k[1]; k = k if mode != 'cuts' else k[0]; tot[k] += 1
                if set(where) & new: found[k] += 1
                else: miss.append([t, l, sec, k])
        res[name] = {'found': {k: [found[k], tot[k]] for k in tot}, 'all': [sum(found.values()), sum(tot.values())], 'reports on the clean text': {f'{t} {l}'.strip(): sum(base[t, l][0].values()) for t, l in base}, 'last line': {f'{t} {l}'.strip(): base[t, l][2] for t, l in base}, 'seconds a run': round(secs / max(1, len(sample)), 1), 'missed': miss}
        print(name, json.dumps({k: v for k, v in res[name].items() if k != 'missed'}, ensure_ascii=False), flush=True)
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__': main()
