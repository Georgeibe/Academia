#!/usr/bin/env python3
"""Which sections of a translation were READ beside the Greek, in the state they are in now (stage A05).
The owner's rule (Dec 22, 2026): at the first full check of a work every translation is read whole, section by section, for its sense. Later
only what changed, what was never read well enough, and the context that depends on it. Programs (cuts, speakers, counts) do not replace it.

One line per section in tools/stages/evidence/WORK/A05.read.tsv: file, language, section, verdict, reader, date, note, hash. The hash covers the
Greek and the translation of the section and, where a Greek sentence runs over a section border, the neighbour on the other side of it: if
one of them changes, this section is to be read again, and no other.
usage: tr_read.py status WORK [LANG]                         read / to read again (changed) / never read, per file and language
       tr_read.py todo TEXT LANG [N]                          the next N sections to read: Greek and translation side by side, with their context
       tr_read.py record TEXT LANG LINES.tsv --by READER      LINES: section<TAB>ok|error<TAB>note. READER = main-ai, agent, human:NAME
A line is written for each section named, never for "all". "error" needs a note and keeps the stage open until the section is corrected and
read again. A "human" line only from that person's own words; Claude does not write one for him."""
import datetime, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stages as s
READERS = ('main-ai', 'agent')
def path(work): return s.evp(work, 'A05', 'read')
def family(text): return re.sub(r'-\d+$', '', text)
def tr_of(T, page, n):
    for k in (f"{page}{'abcde'[n - 1]}" if isinstance(n, int) and 1 <= n <= 5 else None, f'{page}.{n}'):
        if k and k in T: return T[k] if isinstance(T[k], str) else json.dumps(T[k], ensure_ascii=False)
    return ''
def state(d, lang):
    """{section: (hash, [sections the hash covers])} of one translation"""
    T = d['tr'][lang]; S = [(f'{p[0]}.{x[0]}', x[1].strip(), tr_of(T, p[0], x[0]).strip()) for p in d['pages'] for x in p[1]]; out = {}
    ends = lambda g: bool(re.search(r'[.;!·:][\s\]⟩†”"»)]*$', g))                    # the Greek sentence (or colon) ends with the section
    for i, (k, g, t) in enumerate(S):
        dep = ([i - 1] if i and not ends(S[i - 1][1]) else []) + [i] + ([i + 1] if i + 1 < len(S) and not ends(g) else [])
        out[k] = (s.h('\x1f'.join(S[j][1] + '\x1e' + S[j][2] for j in dep)), [S[j][0] for j in dep])
    return out
def lines(work):
    """the last line of each (file, language, section)"""
    return {tuple(r[:3]): r for r in s.rows(path(work), '\t') if len(r) == 8}
def survey(work):
    """[(file, language, {section: 'read' | 'error' | 'changed' | 'never'})]"""
    L = lines(work); out = []
    for _, name, d in s.parts(work):
        for lang in (l for l, t in (d.get('tr') or {}).items() if t):
            st = {}
            for k, (hash_, _) in state(d, lang).items():
                r = L.get((name, lang, k)); st[k] = 'never' if not r else 'changed' if r[7] != hash_ else 'read' if r[3] == 'ok' else 'error'
            out.append((name, lang, st))
    return out
def check(work):
    """for the stage: (what is missing, how many sections there are)"""
    err = []; n = 0
    for name, lang, st in survey(work):
        n += len(st); c = lambda v: [k for k, x in st.items() if x == v]
        for v, what in (('never', 'never read beside the Greek'), ('changed', 'changed since it was read (or its context did)'), ('error', 'read, with an error still open')):
            if c(v): err.append(f'{name} {lang}: {len(c(v))} of {len(st)} sections {what}: {", ".join(c(v)[:4])}{" …" if len(c(v)) > 4 else ""}')
    return err, n
def status(work, only=None):
    for name, lang, st in survey(work):
        if only and lang != only: continue
        c = lambda v: sum(x == v for x in st.values()); print(f'{name:<16}{lang:<5}{c("read"):>5} read  {c("changed"):>4} to read again  {c("never"):>4} never read  {c("error"):>3} with an open error   of {len(st)}')
def data(text): return next(d for _, n, d in s.parts(family(text)) if n == text)
def todo(text, lang, n=10):
    d = data(text); st = next(x[2] for x in survey(family(text)) if x[:2] == (text, lang)); S = state(d, lang); G = {f'{p[0]}.{x[0]}': (x[1], tr_of(d['tr'][lang], p[0], x[0])) for p in d['pages'] for x in p[1]}
    for k in [k for k, v in st.items() if v != 'read'][:n]:
        print(f'=== {k}  ({st[k]})')
        for j in S[k][1]: print(('' if j == k else f'  [context {j}] ') + G[j][0] + '\n' + ('' if j == k else '    ') + G[j][1])
def record(text, lang, file, by):
    if by not in READERS and not re.fullmatch(r'human:\S.*', by): sys.exit(f'refused: --by {" | ".join(READERS)} | human:NAME')
    work = family(text); S = state(data(text), lang); new = s.rows(file, '\t'); err = []; seen = set()
    for r in new:
        r += [''] * (3 - len(r))
        if r[0] not in S: err.append(f'{r[0]}: no such section')
        elif r[0] in seen: err.append(f'{r[0]}: twice')
        elif r[1] not in ('ok', 'error'): err.append(f'{r[0]}: verdict {r[1]!r} (ok or error)')
        elif r[1] == 'error' and not r[2].strip(): err.append(f'{r[0]}: an error needs a note')
        seen.add(r[0])
    if err or not new: sys.exit(f'refused, nothing written: {"; ".join(err[:5]) or "no lines"}')
    old = [r for r in s.rows(path(work), '\t') if not (r[:2] == [text, lang] and r[2] in seen)]
    old += [[text, lang, r[0], r[1], by, datetime.date.today().isoformat(), r[2].strip(), S[r[0]][0]] for r in new]
    os.makedirs(os.path.dirname(path(work)), exist_ok=True)
    open(path(work), 'w', encoding='utf8').write('#file\tlanguage\tsection\tverdict\tread by\tdate\tnote\thash of what was read\n' + ''.join('\t'.join(r) + '\n' for r in old)); print(f'{text} {lang}: {len(new)} sections recorded as read by {by}')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['status'] and len(a) > 1: status(a[1], a[2] if len(a) > 2 else None)
    elif a[:1] == ['todo'] and len(a) > 2: todo(a[1], a[2], int(a[3]) if len(a) > 3 else 10)
    elif a[:1] == ['record'] and len(a) == 6 and a[4] == '--by': record(a[1], a[2], a[3], a[5])
    else: sys.exit(__doc__)
