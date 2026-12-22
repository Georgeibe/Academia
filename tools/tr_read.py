#!/usr/bin/env python3
"""What of a translation was READ beside the Greek, and for what, in the state it is in now (stage A05).
The owner's rule (Dec 22, 2026): every translation (Plato, Xenophon, other prose) is read whole, section by section, for its sense. Later only what
changed, what was never read well enough, and the context that depends on it. Programs (cuts, speakers, counts) do not replace it.
Two scopes, never one for the other:
  sense   the section says what the Greek section says (answers question 5 of references/translations.md)
  cut     only that the section BEGINS at the right word (question 4). It says nothing about the sense of what follows
Completeness, the translator's words and the speakers (questions 1-3) are the business of programs and are not recorded here.

One line per section and scope in tools/stages/evidence/WORK/A05.read.tsv: file, language, section, scope, verdict, reader, date, note, hash of what
was read. sense: the Greek and the translation of the section and, where a Greek sentence runs over a border, the neighbour on the other side of it.
cut: the last and first 15 words on both sides of the border, Greek and translation. If the text behind the hash changes, this line no longer
counts, and no other.
usage: tr_read.py coverage [WORK]                    all works: cuts and sections with valid proof, by language: what is left
       tr_read.py status WORK [LANG]                 sense: read / to read again (changed) / never read, per file and language
       tr_read.py todo TEXT LANG [N]                  the next N sections to read: Greek and translation side by side, with their context
       tr_read.py record TEXT LANG LINES.tsv --by READER [--scope cut]
                                                      LINES: section<TAB>ok|error<TAB>note. READER = main-ai, agent, human:NAME
       tr_read.py import LINES.tsv --by READER --date DATE --evidence FILE --at COMMIT
                                                      earlier proof kept in another journal. LINES: file<TAB>language<TAB>section<TAB>cut|sense. A line is taken
                                                      over only if the text read (the state of COMMIT) is the text of now; READER may be "ai" (which: see FILE)
A line is written for each section named, never for "all". "error" needs a note and keeps the stage open until the section is corrected and
read again. A "human" line only from that person's own words; Claude does not write one for him."""
import datetime, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stages as s
READERS = ('main-ai', 'agent'); SCOPES = ('sense', 'cut'); EDGE = 15; HEAD = '#file\tlanguage\tsection\tscope\tverdict\tread by\tdate\tnote\thash of what was read\n'
def path(work): return s.evp(work, 'A05', 'read')
def family(text): return re.sub(r'-\d+$', '', text)
def tr_of(T, page, n):
    for k in (f"{page}{'abcde'[n - 1]}" if isinstance(n, int) and 1 <= n <= 5 else None, f'{page}.{n}'):
        if k and k in T: return T[k] if isinstance(T[k], str) else json.dumps(T[k], ensure_ascii=False)
    return ''
def table(d, lang): T = d['tr'][lang]; return [(f'{p[0]}.{x[0]}', x[1].strip(), tr_of(T, p[0], x[0]).strip()) for p in d['pages'] for x in p[1]]
def edges(d, lang):
    """{section: hash of the words round its beginning}; the first section has no cut"""
    S = table(d, lang); last, first = lambda t: ' '.join(t.split()[-EDGE:]), lambda t: ' '.join(t.split()[:EDGE])
    return {k: s.h('\x1f'.join((last(g0), last(t0), first(g), first(t)))) for (_, g0, t0), (k, g, t) in zip(S, S[1:])}
def hashes(d, lang, scope): return edges(d, lang) if scope == 'cut' else {k: v[0] for k, v in state(d, lang).items()}
def state(d, lang):
    """{section: (hash, [sections the hash covers])} of one translation"""
    S = table(d, lang); out = {}
    ends = lambda g: bool(re.search(r'[.;!·:][\s\]⟩†”"»)]*$', g))                    # the Greek sentence (or colon) ends with the section
    for i, (k, g, t) in enumerate(S):
        dep = ([i - 1] if i and not ends(S[i - 1][1]) else []) + [i] + ([i + 1] if i + 1 < len(S) and not ends(g) else [])
        out[k] = (s.h('\x1f'.join(S[j][1] + '\x1e' + S[j][2] for j in dep)), [S[j][0] for j in dep])
    return out
def lines(work, scope='sense'):
    """the last line of each (file, language, section) for this scope"""
    return {tuple(r[:3]): r for r in s.rows(path(work), '\t') if len(r) == 9 and r[3] == scope}
def survey(work, scope='sense'):
    """[(file, language, {section: 'read' | 'error' | 'changed' | 'never'})]"""
    L = lines(work, scope); out = []
    for _, name, d in s.parts(work):
        for lang in (l for l, t in (d.get('tr') or {}).items() if t):
            st = {}
            for k, hash_ in hashes(d, lang, scope).items():
                r = L.get((name, lang, k)); st[k] = 'never' if not r else 'changed' if r[8] != hash_ else 'read' if r[4] == 'ok' else 'error'
            out.append((name, lang, st))
    return out
WHAT = {'never': 'never read beside the Greek', 'changed': 'changed since it was read (or its context did)', 'error': 'read, with an error still open'}
def check(work):
    """for the stage: (what is missing, how many sections there are). An error found and left open always counts"""
    old = published(work); err = open_errors(work, 'cut'); n = 0
    for name, lang, st in survey(work):
        n += len(st)
        for v, what in WHAT.items():
            c = [k for k, x in st.items() if x == v]
            if c and not (v == 'never' and lang in old): err.append(f'{name} {lang}: {len(c)} of {len(st)} sections {what}: {", ".join(c[:4])}{" …" if len(c) > 4 else ""}')
    return err, n
def published(work):
    """the languages in which this work was on the site before the rule; only a section NEVER read is excused there, not one read and changed since, and no new translation"""
    return s.registry().get('sense_reading', {}).get('published_before', {}).get(work, [])
def open_errors(work, *scopes):
    """errors found by a reading and not yet corrected: they stop every work, also a published one of which only the changes are reviewed"""
    if not os.path.exists(path(work)): return []
    return [f'{name} {lang}: {len(c)} sections read ({scope}), with an error still open: {", ".join(c[:4])}' for scope in scopes or SCOPES for name, lang, st in survey(work, scope) for c in [[k for k, x in st.items() if x == 'error']] if c]
def debt(work):
    """a work on the site before the rule: what is still to be read for its sense, or ''. It keeps the stage at PARTIAL, never PASS"""
    n = r = 0
    for _, _, st in survey(work): n += len(st); r += sum(v == 'read' for v in st.values())
    return f'sense read beside the Greek: {r} of {n} sections; the rest is still to be read (tr_read.py coverage {work})' if r < n else ''
def coverage(only=None):
    print(f'{"work":<14}{"lang":<6}{"cuts read":>16}{"sense read":>18}   (valid proof for the text as it is now; programs are not counted)'); T = [0] * 4
    for work in ([only] if only else s.works()):
        agg = {}
        for scope, at in (('cut', 0), ('sense', 2)):
            for _, lang, st in survey(work, scope): a = agg.setdefault(lang, [0] * 4); a[at] += sum(v == 'read' for v in st.values()); a[at + 1] += len(st)
        for lang, a in agg.items(): print(f'{work:<14}{lang:<6}{a[0]:>8} of {a[1]:<5}{a[2]:>8} of {a[3]:<5}'); T = [x + y for x, y in zip(T, a)]
    print(f'{"all":<20}{T[0]:>8} of {T[1]:<5}{T[2]:>8} of {T[3]:<5}')
def status(work, only=None):
    for name, lang, st in survey(work):
        if only and lang != only: continue
        c = lambda v: sum(x == v for x in st.values()); print(f'{name:<16}{lang:<5}{c("read"):>5} read  {c("changed"):>4} to read again  {c("never"):>4} never read  {c("error"):>3} with an open error   of {len(st)}')
def norm(k, S):
    """107b and 107.2 are the same section"""
    m = re.fullmatch(r'(\d+)([a-e])', k); return f'{m[1]}.{"abcde".index(m[2]) + 1}' if m and k not in S else k
def write(work, new):
    key = {tuple(r[:4]) for r in new}; old = [r for r in s.rows(path(work), '\t') if tuple(r[:4]) not in key]
    os.makedirs(os.path.dirname(path(work)), exist_ok=True); open(path(work), 'w', encoding='utf8').write(HEAD + ''.join('\t'.join(r) + '\n' for r in old + new))
def data(text): return next((d for _, n, d in s.parts(family(text)) if n == text), None) or sys.exit(f'no text {text}')
def todo(text, lang, n=10):
    d = data(text); st = next(x[2] for x in survey(family(text)) if x[:2] == (text, lang)); S = state(d, lang); G = {f'{p[0]}.{x[0]}': (x[1], tr_of(d['tr'][lang], p[0], x[0])) for p in d['pages'] for x in p[1]}
    for k in [k for k, v in st.items() if v != 'read'][:n]:
        print(f'=== {k}  ({st[k]})')
        for j in S[k][1]: print(('' if j == k else f'  [context {j}] ') + G[j][0] + '\n' + ('' if j == k else '    ') + G[j][1])
def record(text, lang, file, by, scope='sense'):
    if by not in READERS and not re.fullmatch(r'human:\S.*', by): sys.exit(f'refused: --by {" | ".join(READERS)} | human:NAME')
    if scope not in SCOPES: sys.exit(f'refused: --scope {" | ".join(SCOPES)}')
    work = family(text); S = hashes(data(text), lang, scope); text_of = {k: t for k, _, t in table(data(text), lang)}; new = s.rows(file, '\t'); err = []; seen = set()
    for r in new:
        r += [''] * (3 - len(r)); r[0] = norm(r[0], S)
        if r[0] not in S: err.append(f'{r[0]}: no such section')
        elif r[0] in seen: err.append(f'{r[0]}: twice')
        elif r[1] not in ('ok', 'error'): err.append(f'{r[0]}: verdict {r[1]!r} (ok or error)')
        elif r[1] == 'error' and not r[2].strip(): err.append(f'{r[0]}: an error needs a note')
        elif r[1] == 'ok' and not text_of.get(r[0], '').strip(): err.append(f'{r[0]}: there is no translation to read')
        seen.add(r[0])
    if err or not new: sys.exit(f'refused, nothing written: {"; ".join(err[:5]) or "no lines"}')
    write(work, [[text, lang, r[0], scope, r[1], by, datetime.date.today().isoformat(), r[2].strip(), S[r[0]]] for r in new]); print(f'{text} {lang}: {len(new)} sections recorded as read by {by} ({scope})')
def take_over(file, by, date, evidence, at):
    if by not in READERS + ('ai',): sys.exit('refused: earlier proof is by main-ai, agent or ai; a person signs for himself')
    if not re.fullmatch(r'\d{4}-\d\d-\d\d', date) or not os.path.exists(os.path.join(s.ROOT, evidence)): sys.exit('refused: --date YYYY-MM-DD and --evidence FILE of the repository')
    git = lambda *a: subprocess.run(['git', '-C', s.ROOT, *a], capture_output=True, text=True)
    if git('cat-file', '-e', f'{at}^{{commit}}').returncode: sys.exit(f'refused: no commit {at}')
    if git('cat-file', '-e', f'{at}:{evidence}').returncode: sys.exit(f'refused: {evidence} did not exist at {at}: name the commit whose text was read, with its evidence')
    if (day := git('show', '-s', '--format=%cs', at).stdout.strip()) > date: sys.exit(f'refused: {at} is of {day}, later than the reading ({date}): the text read must not be younger than its reading')
    now, then, W, no = {}, {}, {}, []; rows_ = s.rows(file, '\t'); seen = set()
    if any(len(r) != 4 for r in rows_): sys.exit('refused: a line needs file, language, section, cut|sense')
    def H(cache, get, t, l, sc):
        if (t, l, sc) not in cache: d = get(t); cache[t, l, sc] = hashes(d, l, sc) if d and (d.get('tr') or {}).get(l) else {}
        return cache[t, l, sc]
    def old(t): r = subprocess.run(['git', '-C', s.ROOT, 'show', f'{at}:data/{t}.json'], capture_output=True); return json.loads(r.stdout) if r.returncode == 0 else None
    for t, l, k, sc in rows_:
        if sc not in SCOPES: sys.exit(f'refused: scope {sc!r}')
        a, b = H(now, data, t, l, sc), H(then, old, t, l, sc); k = norm(k, a)
        if (t, l, k, sc) in seen: continue
        seen.add((t, l, k, sc))
        if k not in a or a[k] != b.get(k): no.append(f'{t} {l} {k}'); continue
        if (x := lines(family(t), sc).get((t, l, k)) if (family(t), sc) not in W else W[family(t), sc].get((t, l, k))) and x[8] == a[k]: continue     # already proved for this state
        W.setdefault((family(t), sc), lines(family(t), sc)); W.setdefault(('new', family(t)), []).append([t, l, k, sc, 'ok', by, date, evidence, a[k]])
    n = 0
    for k, v in W.items():
        if k[0] == 'new': write(k[1], v); n += len(v)
    print(f'{n} of {len(rows_)} taken over; the text changed since, or no such section: {len(no)}' + (f' ({", ".join(no[:6])})' if no else ''))
if __name__ == '__main__':
    a = sys.argv[1:]; opt = {}
    while any(x.startswith('--') for x in a[:-1]): i = next(i for i, x in enumerate(a) if x.startswith('--')); opt[a[i][2:]] = a[i + 1]; del a[i:i + 2]
    if a[:1] == ['status'] and len(a) > 1: status(a[1], a[2] if len(a) > 2 else None)
    elif a[:1] == ['coverage']: coverage(a[1] if len(a) > 1 else None)
    elif a[:1] == ['todo'] and len(a) > 2: todo(a[1], a[2], int(a[3]) if len(a) > 3 else 10)
    elif a[:1] == ['record'] and len(a) == 4 and 'by' in opt and not set(opt) - {'by', 'scope'}: record(a[1], a[2], a[3], opt['by'], opt.get('scope', 'sense'))
    elif a[:1] == ['import'] and len(a) == 2 and set(opt) == {'by', 'date', 'evidence', 'at'}: take_over(a[1], opt['by'], opt['date'], opt['evidence'], opt['at'])
    else: sys.exit(__doc__)
