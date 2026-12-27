#!/usr/bin/env python3
"""Tests of tools/sheet_guard.py: a true sheet passes, every small change of its Greek is named; the programs that make and take sheets stop at it."""
import os, re, shutil, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import sheet_guard as g, infinitives as inf, infinitives_pack as pk
n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
T = 'meno'; S, W, _, _ = g.text(T); d = inf.data(T); P = {f'{q[0]}.{x[0]}': x[1] for q in d['pages'] for x in q[1]}; s = '91.3'; a, b = S[s]
sheet = f"## {T}.{s}\n(before: … {' '.join(W[a - 25:a])})\n{P[s]}\n(after: {' '.join(W[b:b + 20])} …)\n- λωβηθῆναι | hoste_inf: ὥστε ← μανία | function R | subject accp | governor μανία | cards ἐλθόντα=S/x | note: ἀλλότριον\n"
num = f"## {T}.{s}\n" + pk.numbered(d, s) + f"\n- [{T}.{s}.{W[a:b].index('λωβηθῆναι') + 1}] λωβηθῆναι · now: hos words 24 governor 22\n    A: - R accp · note ἄλλο\n"
ok(f'a true sheet {g.check(sheet)[:2]}', g.check(sheet) == []); ok(f'a true sheet with numbers {g.check(num)[:2]}', g.check(num) == [])
ok('a heading with the section alone, the text named', g.check(sheet.replace(f'## {T}.{s}', f'## {s}'), of=T) == [] and g.check(sheet.replace(f'## {T}.{s}', f'## {s}')))
ok('λάβοι → μανία, as on 26 December 2026', any('λάβοι' in str(x) or 'μανία' in str(x) for x in g.check(sheet.replace('λάβοι', 'μανία'))))
for why, x, y in (('an accent', 'μανία λάβοι', 'μανια λάβοι'), ('a capital', 'Ἡράκλεις', 'ἡράκλεις'), ('a word left out', 'παρὰ τούτους', 'τούτους'), ('two words changed about', 'παρὰ τούτους', 'τούτους παρὰ'), ('a word put in', 'παρὰ τούτους', 'παρὰ πάντας τούτους')):
    ok(f'{why}: {x}', x in sheet and g.check(sheet.replace(x, y)))
ok('the end of the section is missing', g.check(sheet.replace(P[s], ' '.join(P[s].split()[:-3])))); ok('the words before the section are others', g.check(sheet.replace(' '.join(W[a - 25:a]), ' '.join([*W[a - 25:a - 2], 'μανία', W[a - 1]]))))
ok('a form of the list that is not there', g.check(sheet.replace('← μανία', '← μανίαν'))); ok('the note is free', g.check(sheet.replace('ἀλλότριον', 'οὐδαμοῦ')) == [])
for why, x, y in (('two numbers exchanged', 'μανία/22 λάβοι/23', 'μανία/23 λάβοι/22'), ('a number more by ten', 'μανία/22', 'μανία/32')): ok(why, x in num and g.check(num.replace(x, y)))
other = pk.numbered(d, '80.1').split('\n')[0]; ok('the words before another section', g.check(num.replace(num.split('\n')[1], other))); ok('the words after it are left out', g.check('\n'.join(l for l in num.split('\n') if not l.startswith('(after'))))
ok('the id names another word', g.check(num.replace('] λωβηθῆναι', '] ὠφελοῦσιν'))); ok('nothing to compare is an error', g.check('no heading') and g.check('## 91.3\nτί;') and g.check(f'## {T}.999.9\nτί;') and g.check('## nosuch.1.1\nτί;'))
dc = inf.data('cyropaedia-4'); q = pk.numbered(dc, '2.24'); ok('a word with the signs of the editor inside stands once', 'κατα⟩καινόντων/28·' in q and q.count('καινόντων') == 1 and g.check('## cyropaedia-4.2.24\n' + q) == [])
# one word of a sheet against one word of the site: every letter counts, only true signs of the editor are free (until December 27, 2026 the first letter was not compared and anything could stand before the word)
for z, w, y in (('μανία', 'μανία', 1), ('φανία', 'μανία', 0), ('ἀμανία', 'μανία', 0), ('ανία', 'μανία', 0), ('μανίαν', 'μανία', 0), ('⟨κατα⟩καινόντων', 'κατακαινόντων', 1), ('⟨μετα⟩καινόντων', 'κατακαινόντων', 0), ('[παρ]έχοιμι', 'ἔχοιμι', 1), ('[παρ]ἕχοιμι', 'ἔχοιμι', 0),
                ('[παρ]έχοιμεν', 'ἔχοιμι', 0), ('[παρ]άχοιμι', 'ἔχοιμι', 0), ('παρέχοιμι', 'ἔχοιμι', 0), ('.’ ὦ', 'ὦ', 1), ('’στι', 'στι', 1), ('ὁ ὦ', 'ὦ', 0), ('[ὁ] ὦ', 'ὦ', 0), ('τ’', 'τ’', 1), ('; […]', '[…]', 1), ('— “[…]', '[…]', 1), ('Σμ. ὑμῖν', 'ὑμῖν', 1), ('Σμ. ἡμῖν', 'ὑμῖν', 0), ('ὁ. ὑμῖν', 'ὑμῖν', 0), ('Σμ ὑμῖν', 'ὑμῖν', 0), ('[…]', 'ὦ', 0), ('ὦ', '[…]', 0), ('ὦ […]', '[…]', 0), ('δ’', 'τ’', 0), ('τ', 'τ’', 0)):
    ok(f'{z} is{"" if y else " not"} {w}', g.is_word(z, w) == bool(y))
k0 = W[a:b].index('λωβηθῆναι') + 1; item = f'[{T}.{s}.{k0}]'; ok('the item stands in the sheet', item in num); L_ = b - a
for why, x, form in (('of another work', f'ion.{s}.{k0}', 'λωβηθῆναι'), ('of the same work and word, but another section', f'{T}.91.4.1', W[b]), ('beyond the last word of the section', f'{T}.{s}.{L_ + 1}', W[b]), ('before its first word', f'{T}.{s}.0', W[a - 1]), ('negative', f'{T}.{s}.-1', W[a - 2]),
                     ('written with a nought', f'{T}.{s}.0{k0}', 'λωβηθῆναι'), ('with a sign', f'{T}.{s}.+{k0}', 'λωβηθῆναι'), ('without the work', f'{s}.{k0}', 'λωβηθῆναι'), ('a text whose name begins alike', f'{T}x.{s}.{k0}', 'λωβηθῆναι')):
    ok(f'an id {why}', any('id' in str(y) for y in g.check(num.replace(f'{item} λωβηθῆναι', f'[{x}] {form}'))))
ok('an id of a work that exists, with the word that stands there', any('id' in str(y) for y in g.check(num.replace(f'{item} λωβηθῆναι', f"[ion.541.1.1] {g.text('ion')[1][g.text('ion')[0]['541.1'][0]]}"))))
last = f'{W[b - 1]}/{L_}'; ok('a word of the next section with its number in the text of this one', last in num and g.check(num.replace(last, f'{last} {W[b]}/{L_ + 1}', 1)))
ok('a word without a number among the numbered', g.check(num.replace(f'{W[a + 3]}/4', W[a + 3], 1))); ok('a first letter exchanged in a line of its own', g.check(num + 'φανία/22\n'))
dg = inf.data('gorgias'); dr = inf.data('rouse'); ok('the abbreviated name of a speaker, a quotation that ends the section', all(g.check(f'## rouse.{x}\n' + pk.numbered(dr, x)) == [] for x in ('80.2', '79.14'))); ok('a gap of the tradition, […], keeps its number', all(g.check(f'## gorgias.{x}\n' + pk.numbered(dg, x)) == [] for x in ('492.5', '493.1')))
with tempfile.TemporaryDirectory() as tmp:
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): pk.audit(tmp, ['ion'], 2)
    ok('sheets of the auditors: every infinitive of the text, once', sum(l.startswith('- ') for k in (1, 2) for l in open(f'{tmp}/au{k}/lines.md', encoding='utf8')) == sum(r[0] == 'ion' for r in inf.lines()))
    ok('... with rule, open places and hints', all(os.path.getsize(f'{tmp}/au1/{f}') > 200 for f in ('RULES.md', 'open.tsv')) and os.path.exists(f'{tmp}/au1/suspects.txt'))
    open(f'{tmp}/au2/findings.tsv', 'w', encoding='utf8').write('541.1\tx\ty\n'); run = lambda: subprocess.run([sys.executable, os.path.join(R, 'tools', 'infinitives_pack.py'), 'audited', tmp], capture_output=True, text=True)
    ok('findings are read', '541.1' in run().stdout and run().returncode == 0); p = f'{tmp}/au2/lines.md'; v = open(p, encoding='utf8').read(); open(p, 'w', encoding='utf8').write(v.replace(' δὲ ', ' καὶ ', 1)); r = run(); ok('no finding of a changed sheet is read', r.returncode and '541.1' not in r.stdout and 'not that of the site' in r.stderr)
    for why, f_ in (('a section left out', lambda z: z[:z.rindex('\n## ')]), ('a section twice', lambda z: z + z[z.rindex('\n## '):]), ('a point for a question mark', lambda z: z.replace(';', '.', 1)), ('an item left out', lambda z: re.sub(r'\n- .*', '', z, count=1)), ('another mark in an item', lambda z: z.replace('| aci:', '| nci:', 1))):
        ok(f'{why}: the sheet is not the one that was made', f_(v) != v and (open(p, 'w', encoding='utf8').write(f_(v)) or run().returncode != 0))
    open(p, 'w', encoding='utf8').write(v); ok('put back as it was, it is read again', run().returncode == 0); os.remove(f'{tmp}/sheets.json'); ok('without the hashes nobody knows', run().returncode != 0)
with tempfile.TemporaryDirectory() as tmp:
    pk.trees = dict   # no tree is needed here: the test must run where GLAUx is not (GitHub Actions)
    with contextlib.redirect_stdout(io.StringIO()): pk.pack(tmp, ['ion'])
    ok('pack: its sheets are true and sealed', g.files([f'{tmp}/r1p1.md', f'{tmp}/r2p1.md']) == [] and g.sealed(tmp) is None); p = f'{tmp}/r1p1.md'; v = open(p, encoding='utf8').read(); open(p, 'w', encoding='utf8').write(re.sub(r'καὶ/(\d+)', r'δὲ/\1', v, count=1)); I_, by, _ = pk.load(tmp)
    try: pk.answers(tmp, by, False); ok('answers to a changed sheet are refused', False)
    except SystemExit as e: ok('answers to a changed sheet are refused', 'not that of the site' in str(e))
print(f'sheet guard: {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
