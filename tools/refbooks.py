#!/usr/bin/env python3
"""The books of the library that serve as sources, and what was read in them (EDITORIAL.md 16a).

  python3 tools/refbooks.py check            the two lists hold together; no book file lies in the repository
  python3 tools/refbooks.py find WORD        books by title, author, special field
  python3 tools/refbooks.py leaf ID PAGE     which leaf of the file has the printed page

tools/refbooks/sources.tsv (the books) and tools/refbooks/readings.tsv (one line for one place read for one question). A line of readings is proof that a page was opened only as far as its reader is honest;
what a program can see is refused: a book that cannot be opened, a page and a leaf that do not fit, a text layer that is no proof, a person's name among the readings of AI.
"""
import os, re, subprocess, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'refbooks')
ACCESS = ('pages', 'text-part', 'none', 'untried', 'absent'); TEXT = ('good', 'latin', 'bad', 'no', '?'); HOW = ('image', 'text'); RESULT = ('supports', 'against', 'silent', 'partly')
RULE = re.compile(r'p(//2)?([+-]\d+)?$'); LONG = 400
def rows(d, f): return [l.rstrip('\n').split('\t') for l in open(os.path.join(d, f), encoding='utf8') if l.strip() and l[0] != '#']
def leaf(rule, p): m = RULE.match(rule); return (p // 2 if m[1] else p) + int(m[2] or 0)
def check(d=D):
    e, B = [], {}
    for r in rows(d, 'sources.tsv'):
        w = f'sources.tsv {r[0]}: '
        if len(r) != 8: e.append(w + f'{len(r)} columns, not 8'); continue
        if r[0] in B: e.append(w + 'named twice')
        B[r[0]] = r
        if not all(x.strip() for x in r): e.append(w + 'an empty field')
        if r[4] not in ACCESS: e.append(w + f'access {r[4]!r}')
        if r[5] not in TEXT: e.append(w + f'text {r[5]!r}')
        if r[6] != '-' and not RULE.match(r[6]): e.append(w + f'no rule for the leaf: {r[6]!r}')
        if re.search(r'https?://|drive\.google', '\t'.join(r)): e.append(w + 'a link: the library is private')
    for r in rows(d, 'readings.tsv'):
        w = f'readings.tsv {" ".join(r[:2])}: '
        if len(r) != 11: e.append(w + f'{len(r)} columns, not 11'); continue
        if not all(x.strip() for x in r): e.append(w + 'an empty field')
        if re.search(r'https?://|drive\.google', '\t'.join(r)): e.append(w + 'a link: the library is private')
        if r[4] not in HOW: e.append(w + f'how {r[4]!r}')
        if r[6] not in RESULT: e.append(w + f'result {r[6]!r}')
        if not re.match(r'ai:\S+$', r[9]): e.append(w + f'read by {r[9]!r}: only ai:NAME; a person signs elsewhere (EDITORIAL.md 16a)')
        if not re.match(r'\d{4}-\d\d-\d\d$', r[10]): e.append(w + f'date {r[10]!r}')
        if len(r[7]) > LONG: e.append(w + 'too long: say it in our own words, shortly')
        b = B.get(r[0])
        if not b or len(b) != 8: e.append(w + 'no such source'); continue
        if b[4] != 'pages': e.append(w + f'the book was not opened (access: {b[4]})')
        if r[4] == 'text' and b[5] != 'good': e.append(w + f'the text layer ({b[5]}) is for finding, no proof: look at the page')
        if not r[3].isdigit(): e.append(w + 'no leaf of the file named')
        elif b[6] != '-' and RULE.match(b[6]):
            if not r[2].isdigit(): e.append(w + 'no printed page named')
            elif leaf(b[6], int(r[2])) != int(r[3]): e.append(w + f'page {r[2]} stands on leaf {leaf(b[6], int(r[2]))}, not {r[3]}')
    return e
def books():
    """files of the repository that look like a book or a scan of one"""
    o = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], capture_output=True, text=True, cwd=os.path.dirname(os.path.dirname(D)))
    return [x for x in o.stdout.split('\n') if re.search(r'\.(pdf|djvu?|epub|mobi)"?$', x, re.I)]
def main():
    a = sys.argv[1:]
    if a == ['check']:
        e = check() + [f'a book in the repository: {b}' for b in books()]; [print('FAIL', x) for x in e]
        print(f'reference books: {len(rows(D, "sources.tsv"))} books, {len(rows(D, "readings.tsv"))} places read; FAIL: {len(e)}'); return bool(e)
    if a[:1] == ['find'] and len(a) == 2: [print(' · '.join(r)) for r in rows(D, 'sources.tsv') if a[1].lower() in ' '.join(r).lower()]; return 0
    if a[:1] == ['leaf'] and len(a) == 3 and a[2].isdigit():
        r = [r for r in rows(D, 'sources.tsv') if r[0] == a[1]]
        if not r or r[0][6] == '-': sys.exit('no such book, or no rule for its leaves')
        print(leaf(r[0][6], int(a[2]))); return 0
    sys.exit(__doc__)
if __name__ == '__main__': sys.exit(main())
