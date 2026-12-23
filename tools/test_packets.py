#!/usr/bin/env python3
"""Tests of packets.py: an answer of an agent that is incomplete, contradicts itself or was filled in without reading must be refused; planted errors are counted."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import packets as p
T = tempfile.mkdtemp(); bad = n = 0
def w(name, s): f = os.path.join(T, name); open(f, 'w', encoding='utf8').write(s); return f
def ok(name, x):
    global bad, n; n += 1
    if not x: bad += 1; print('FAIL', name)
sheet = w('s.txt', '### X-1 crito 43.1\nGREEK a\n\n### X-2 crito 43.2\nGREEK b\n\n### X-3 crito 43.3\nGREEK c\n')
good = 'X-1\tOK\t\tobject of ὁρῶ\nX-2\tFIX\tadverb\twith the verb\nX-3\tALT\tconjunction\topen, both read\nEND\t3\n'
def errs(s): return p.read(sheet, w('a.tsv', s))[1]
ok('a complete answer is taken', errs(good) == [])
ok('END missing', errs(good.replace('END\t3\n', '')))
ok('END with a wrong number', errs(good.replace('END\t3', 'END\t4')))
ok('a line missing', errs('X-1\tOK\t\tr1\nX-3\tOK\t\tr3\nEND\t2\n'))
ok('an unknown id', errs(good.replace('X-3', 'X-9')))
ok('the same id twice', errs('X-1\tOK\t\tq\n' + good.replace('END\t3', 'END\t4')))
ok('no reason', errs(good.replace('object of ὁρῶ', '')))
ok('FIX without a value', errs(good.replace('FIX\tadverb', 'FIX\t')))
ok('unknown verdict', errs(good.replace('ALT', 'MAYBE')))
big = w('b.txt', ''.join(f'### Y-{i} crito 43.1\nGREEK\n\n' for i in range(40)))
ok('one reason for all is no reading', p.read(big, w('b.tsv', ''.join(f'Y-{i}\tOK\t\tfine\n' for i in range(40)) + 'END\t40\n'))[1])
A = p.read(sheet, w('a.tsv', good))[0]; B = p.read(sheet, w('c.tsv', good.replace('X-1\tOK\t', 'X-1\tFIX\tparticle')))[0]
ok('two readers compared', p.differ(A, B) == ['X-1'] and p.differ(A, A) == [])
ok('planted errors counted: found and missed', p.score(A, ['X-1', 'X-2']) == (['X-2'], ['X-1']))
ok('two readers who name different values differ, also under ALT', p.differ(A, p.read(sheet, w('d.tsv', good.replace('ALT\tconjunction', 'ALT\tadverb')))[0]) == ['X-3'])
ok('a sheet with one id twice is refused', p.read(w('e.txt', '### X-1 a 1\nq\n\n### X-1 a 2\nr\n'), w('e.tsv', 'X-1\tOK\t\tr\nEND\t1\n'))[1])
ok('an empty sheet is refused', p.read(w('f.txt', ''), w('f.tsv', 'END\t0\n'))[1])
ok('a key of another sheet is refused, most planted errors missed too', p.judge(A, ['Q-1'], p.items(sheet)) and p.judge({'X-1': ('OK', '', 'r'), 'X-2': ('OK', '', 'r')}, ['X-1', 'X-2'], p.items(sheet)) and not p.judge(A, ['X-2', 'X-3'], p.items(sheet)))
print(f'packets: {n - bad} of {n} passed'); sys.exit(bool(bad))
