#!/usr/bin/env python3
"""Tests of tools/infinitives.py: a small text of its own, each fault once, then the real register."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import infinitives as inf
n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
# βούλεται τὸν παῖδα ἐλθεῖν καὶ τὴν πόλιν λαβεῖν | δοκεῖ φίλος εἶναι
W = 'βούλεται τὸν παῖδα ἐλθεῖν καὶ τὴν πόλιν λαβεῖν δοκεῖ φίλος εἶναι'.split(); PA = ['verb: present indicative', 'adjective: accusative singular masculine', 'noun: accusative singular masculine', 'verb: aorist infinitive active', 'conjunction', 'adjective: nominative singular masculine']
IX = [0, 1, 2, 3, 4, 1, 2, 3, 0, 5, 3]; LE = [['x'], ['ὁ']]
def text(C): return {'t': {'pages': [[1, [[1, '', [1, 8]], [2, '', [9, 11]]]]], 'W': [[w, 1 if w in ('τὸν', 'τὴν') else 0, k] for w, k in zip(W, IX)], 'P': [[p] for p in PA], 'L': LE, 'C': C}}
A = [3, 'aci', [1, 2], [0]]; N = [10, 'nci', [9], [8]]
def rows(**k):
    r = {'a': ['t', '1.1', 'ἐλθεῖν', 'aci', 'C', 'acc', 'βούλεται', 'added', 'aci C acc', 'aci C acc', '', ''], 'b': ['t', '1.1', 'λαβεῖν', '-', 'C', 'same', 'βούλεται', 'no mark', '- C same', '- C same', '', ''], 'c': ['t', '1.2', 'εἶναι', 'nci', 'O', 'nomp', 'δοκεῖ', 'added', 'nci O nomp', 'nci O nomp', '', '']}
    for x, (i, v) in k.items(): r[x] = r[x][:i] + [v] + r[x][i + 1:]
    return list(r.values())
P = lambda R, C=(A, N): inf.problems(R, text(list(C))); has = lambda g, w: any(w in x[0] for x in g)
ok('the sound text', P(rows()) == [])
ok('an infinitive without a line', has(P(rows()[:1] + rows()[2:]), 'without a line'))
ok('a mark lost in the text', has(P(rows(), [N]), 'not that of the text'))
ok('a mark in the text that the register does not have', has(P(rows(), [A, N, [7, 'aci', [5, 6], [0]]]), 'not that of the text'))
ok('object taken for a subject: aci with "same"', has(P(rows(a=(5, 'same'))), 'aci without a subject'))
ok('a subject in the accusative left without a mark', has(P(rows(b=(5, 'acc'))), 'no mark'))
ok('nci of a verb of will', has(P(rows(c=(4, 'C'))), 'nci without'))
ok('nci with an accusative', has(P(rows(), [A, [10, 'nci', [2], [8]]]), 'words of the mark'))
ok('aci whose words have no accusative', has(P(rows(), [[3, 'aci', [4], [0]], N]), 'words of the mark'))
ok('status against mark', all(has(P(rows(**k)), 'status against mark') for k in (dict(b=(7, 'added')), dict(a=(7, 'no mark')), dict(a=(7, 'taken out')))))
ok('not read by two', has(P(rows(b=(9, ''))), 'not read by two')); ok('open without the two readings', has(P(rows(b=(7, 'open'))), 'open without'))
ok('unknown code', has(P(rows(b=(4, 'Q'))), 'unknown code')); ok('the same word twice', has(P(rows() + rows()[:1]), 'twice')); ok('a word that is not there', has(P(rows(a=(2, 'ἐλθεῖν#2'))), 'no such word'))
ok('a word that is no infinitive', has(P(rows(b=(2, 'πόλιν'))), 'no infinitive'))
# the real register
L = inf.lines(); T = {t: inf.data(t) for t in dict.fromkeys(r[0] for r in L)}; g = inf.problems(L, T); ok(f'the real register: {g[:3]}', g == []); ok('three books, all infinitives', list(T) == ['anabasis-1', 'anabasis-2', 'anabasis-3'] and len(L) > 900)
K = {tuple(r[:3]): r for r in L}
for k, m, s in ((('anabasis-1', '1.1', 'παρεῖναι'), 'aci', 'acc'), (('anabasis-1', '2.9', 'οἰκοδομῆσαι'), 'nci', 'nom'), (('anabasis-1', '3.11', 'εἶναι#2'), '-', 'imp'), (('anabasis-1', '6.3', 'ὑποδέχεσθαι'), '-', 'dat'), (('anabasis-3', '3.16', 'σφενδονᾶν'), '-', 'same'), (('anabasis-2', '4.3', 'μένειν'), '-', 'obj')): ok(f'{k}: {K.get(k, ["none"])[3:6]}', K.get(k) and K[k][3] == m and K[k][5] == s)
print(f'infinitives: {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
