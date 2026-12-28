#!/usr/bin/env python3
"""Tests of refbooks.py: the register of books and the record of what was read in them. Each bad line must be refused with its reason."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import refbooks as l
bad = n = 0
def ok(name, x):
    global bad, n; n += 1
    if not x: bad += 1; print('FAIL', name)
S = 'b1\tA\tT\tsyntax\tpages\tlatin\tp//2+14\tnote\nb2\tA\tT\tsyntax\tnone\t?\t-\tnote\nb3\tA\tT\tsyntax\tpages\tgood\t-\tnote\n'
R = 'b1\t§ 5\t471\t249\timage\tq\tsupports\town words\tfile\tai:main\t2026-12-28\n'
def errors(s=S, r=R):
    with tempfile.TemporaryDirectory() as d:
        for f, x in (('sources.tsv', s), ('readings.tsv', r)): open(os.path.join(d, f), 'w', encoding='utf8').write('# head\n' + x)
        return l.check(d)
def refused(name, why, **k): e = errors(**k); ok(f'{name}: {e}', any(why in x for x in e))
ok(f'a good register: {errors()}', errors() == [])
refused('a reading in a book that was never opened', 'not opened', r=R.replace('b1', 'b2'))
refused('a book not in the register', 'no such source', r=R.replace('b1', 'zz'))
refused('page and leaf that cannot both be right', 'leaf', r=R.replace('249', '250'))
refused('a text layer that is not good as proof', 'text layer', r=R.replace('image', 'text'))
ok('a good text layer is allowed, without a page where the file has none', errors(r='b3\t§ 5\t-\t7\ttext\tq\tsilent\tw\tf\tai:x\t2026-12-28\n') == [])
refused('no leaf', 'leaf', r=R.replace('249', '-'))
refused('a page left out where the book has pages', 'page', r=R.replace('471', '-'))
refused('a person named in the list of AI', 'read by', r=R.replace('ai:main', 'human:George'))
refused('a result of another name', 'result', r=R.replace('supports', 'proves'))
refused('no place named', 'empty', r=R.replace('§ 5', ''))
refused('a long passage', 'too long', r=R.replace('own words', 'word ' * 90))
refused('a column missing', 'columns', r=R.replace('\t2026-12-28', ''))
refused('two books of one name', 'twice', s=S + S.split('\n')[0] + '\n')
refused('an unknown state of access', 'access', s=S.replace('pages\tlatin', 'seen\tlatin'))
refused('a rule for the leaf that is no rule', 'rule', s=S.replace('p//2+14', 'open(1)'))
refused('a link into the library', 'link', s=S.replace('note\nb2', 'https://drive.google.com/x\nb2'))
ok('the leaf of a page', l.leaf('p//2+14', 471) == 249 and l.leaf('p//2-171', 543) == 100 and l.leaf('p+24', 126) == 150)
e = l.check(l.D); ok(f'the register of the site: {e}', e == [])
b = l.books(); ok(f'no book file in the repository: {b}', b == [])
print(f'reference books: {n - bad} of {n} cases; FAIL: {bad}'); sys.exit(bool(bad))
