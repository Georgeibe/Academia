"""Targeted tests: a token_fixes line marks as checked (Q 'i') exactly the tokens apply_glosses.py corrected.
usage: python3 tools/test_provenance.py"""
import os, sys, json, unicodedata as U
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from token_select import token_hits
fails = []
# 1. the selector on a made-up section: plain form, '#n', previous word
d = {'pages': [[1, [[2, '', [1, 6]]]]], 'W': [['ἐστιν'], ['τὸ'], ['καὶ'], ['τὸ'], ['ἐστιν'], ['τὸ']]}
for form, want in (('τὸ', [1, 3, 5]), ('τὸ#2', [3]), ('τὸ#3', [5]), ('ἐστιν τὸ', [1, 5]), ('ἐστιν τὸ#2', [5]), ('τὸ#4', []), ('οὐ', [])):
    got = token_hits(d, '1.2', form)
    if got != want: fails.append(f'selector {form!r}: {got} instead of {want}')
if token_hits(d, '9.9', 'τὸ'): fails.append('selector: unknown section matched')
# 2. the published data: a line with '#n' or a previous word gives 'i' to its token only
REV = {l.split('|')[0] for l in open(os.path.join(here, 'review_log.tsv'), encoding='utf8') if l.strip() and not l.startswith('#')}
lines = [l.rstrip('\n').split('|') for l in open(os.path.join(here, 'token_fixes.tsv'), encoding='utf8') if l.strip() and not l.startswith('#')]
plain_tok = {}
for x in lines:
    if '#' not in x[2] and ' ' not in x[2]: plain_tok.setdefault((x[0], x[1], U.normalize('NFC', x[2])), True)
cache = {}; n2 = 0
for t, sec, form, *_ in lines:
    if ('#' not in form and ' ' not in form) or t in REV: continue
    if t not in cache: cache[t] = json.load(open(os.path.join(here, '..', 'data', t + '.json'), encoding='utf8'))
    D = cache[t]
    if 'Q' not in D: continue
    hits = token_hits(D, sec, form)
    for i in hits:
        if D['Q'][i] not in 'id': fails.append(f'{t} {sec} {form}: corrected token has status {D["Q"][i]!r}')
    base = U.normalize('NFC', form.split('#')[0].rpartition(' ')[2])
    others = [i for i in token_hits(D, sec, base) if i not in hits]
    # another token of the same form keeps its own status unless some other line names it
    named = set()
    for t2, s2, f2, *_ in lines:
        if t2 == t and s2 == sec and U.normalize('NFC', f2.split('#')[0].rpartition(' ')[2]) == base: named.update(token_hits(D, s2, f2))
    for i in others:
        if i not in named and D['Q'][i] == 'i': fails.append(f'{t} {sec} {form}: token {i + 1} marked checked but not corrected')
    n2 += 1
# 3. every line of token_fixes.tsv, fully reviewed texts included: its token must exist; the decision in force (the
#    last line naming a token) must still be the card, lemma included, up to the documented conventions
#    (tools/token_select.py: equivalent); a line overridden in full by a later one is stale; the token is marked checked
from token_select import equivalent, last_fixes
import re as _re
_src = open(os.path.join(here, 'provenance.py'), encoding='utf8').read()
_roles = open(os.path.join(here, 'roles.py'), encoding='utf8').read()
REQ = set(eval(_re.search(r'TEXTS = (\{.*?\})\n', _roles, _re.S).group(1)))
for l in _re.findall(r'TEXTS\.update\((.*)\)\n', _roles): REQ.update(eval(l))
REQ.update(eval(_re.search(r'STUDY = (\[.*?\])', _src).group(1)))
allc = {}
for t in sorted(REQ | {x[0] for x in lines}):
    try: allc[t] = json.load(open(os.path.join(here, '..', 'data', t + '.json'), encoding='utf8'))
    except FileNotFoundError: fails.append(f'{t}: no data file'); allc[t] = None; continue
    if t in REQ and ('Q' not in allc[t] or len(allc[t]['Q']) != len(allc[t]['W'])):
        fails.append(f'{t}: review status Q missing or out of date (rerun tools/provenance.py)')
for n, x in enumerate(lines):
    if allc.get(x[0]) is not None and not token_hits(allc[x[0]], x[1], x[2]): fails.append(f'token_fixes {x[0]} {x[1]} {x[2]}: no such token (stale line)')
F = last_fixes(lines, allc); inforce = {v[0] for v in F.values()}; nall = 0
for n, x in enumerate(lines):
    D = allc.get(x[0])
    if D is not None and token_hits(D, x[1], x[2]) and n not in inforce:
        fails.append(f'token_fixes {x[0]} {x[1]} {x[2]}: overridden in full by a later line (stale)')
for (t, i), (n, lem, en) in F.items():
    D = allc[t]; w = D['W'][i]; L = D['L'][w[1]]; P0 = D['P'][w[2]][0] if w[2] is not None else ''; nall += 1
    nb = (D['W'][i - 1][0] if i else '', D['W'][i + 1][0] if i + 1 < len(D['W']) else '')
    if not equivalent(lem, en, L[0], L[2], P0, w[0], nb):
        fails.append(f'token_fixes {t} {lines[n][1]} {lines[n][2]}: card {L[0]} / {P0} differs from the decision {lem or "(lemma kept)"} / {en}')
    elif 'Q' in D and D['Q'][i] not in 'idh': fails.append(f'token_fixes {t} {lines[n][1]} {lines[n][2]}: status {D["Q"][i]!r}, not checked')
# 6. the reading by AI: AR is what card_read.py counts from the kept answers for the cards as they are now; r only there, no a left there
sys.path.insert(0, here); import card_read as _c
def _conf(t, D): E_ = _c.evaluate(t, D) if os.path.exists(_c.ledger(t)) else {}; return {i for k, _, a, b in _c.sections(D) if E_.get(k, {}).get('state') == 'confirmed' for i in range(a, b)}
nread = 0
for t in sorted(REQ):
    D = allc.get(t)
    if not D or 'Q' not in D: continue
    want, got = _conf(t, D), {i for a, b in D.get('AR', []) for i in range(a - 1, b)}; nread += len(got)
    if want != got: fails.append(f'{t}: reading by AI shown for {len(got - want)} words without proof, not shown for {len(want - got)} (rerun tools/provenance.py)')
    bad = [i + 1 for i, q in enumerate(D['Q']) if (q == 'r') != (i in got and q in 'ra')]
    if bad: fails.append(f'{t}: status and reading contradict each other at word {bad[:5]}')
_D = json.loads(json.dumps(allc['crito'])); _x = _D['pages'][0][1][0][2]; _i = next(i for i in range(_x[0] - 1, _x[1]) if _D['W'][i][2] is not None); _D['W'][_i][2] = (_D['W'][_i][2] + 1) % len(_D['P'])
if _conf('crito', allc['crito']) >= set(range(_x[0] - 1, _x[1])) and _conf('crito', _D) & set(range(_x[0] - 1, _x[1])): fails.append('self-test: a card changed after the reading still counts as read')
import stages as _s; _load = _s.load
for name, q, ar, bad in (('r with its section', 'rra', [[1, 2]], False), ('r outside', 'rrr', [[1, 2]], True), ('r without any section', 'raa', [], True), ('no r', 'aaa', [], False)):
    _s.load = lambda w, d_={'W': [0] * 3, 'S': 'xxx', 'Q': q, 'AR': ar}: [('', d_)]
    if bool(_s.chk_prov('crito')[0]) != bad: fails.append(f'self-test of the stage: {name}: {_s.chk_prov("crito")[0]}')
_s.load = _load
import key_check as _k, types as _t
_ctx = lambda: _t.SimpleNamespace(corr=[], signs=[], allow={}, used=set(), old={f: '' for f in _k.FILES}, new={f: '' for f in _k.FILES})
_txt = lambda q, ar: {'W': [['α', 0, 0], ['β', 0, 0]], 'L': [['α', 'α', 'particle', 'x', 'x', 2, 'x']], 'P': [['particle', '', '']], 'pages': [[1, [[1, 'α β', [1, 2]]]]], 'S': 'xx', 'Q': q, 'R': '--', **({'AR': ar} if ar else {})}
for name, q, ar, n_ in (('r of a read section needs no line', 'rr', [[1, 2]], 0), ('r outside is an undeclared change', 'rr', [[1, 1]], 1), ('h is one everywhere', 'hr', [[1, 2]], 1)):
    if len(_k.compare('t', _txt('aa', None), _txt(q, ar), _ctx())['bad']) != n_: fails.append(f'self-test of key_check: {name}')
print(f'{nread} words read in their sentence by two AI readers (proof kept, cards unchanged since)')
# 5. nouns of both genders: the gender in the card agrees with the article right before it (Rouse 63.14 τῶν αἰγῶν)
NG = json.load(open(os.path.join(here, '..', 'data', 'nouns.json'), encoding='utf8')); _g = lambda p: _re.search(r'\b(masculine|feminine)\b', p)
for t in REQ:
    D = allc.get(t)
    if not D: continue
    for i in range(1, len(D['W'])):
        w = D['W'][i]; L = D['L'][w[1]]; n_ = NG.get(U.normalize('NFC', L[0]))
        if not (isinstance(n_, list) and n_[2] == 'mf') or w[2] is None: continue
        pn, pa = D['P'][w[2]][0], D['P'][D['W'][i - 1][2]][0] if D['W'][i - 1][2] is not None else ''
        if pn.startswith('noun') and pa.startswith('definite article') and pn.split(':')[1].split()[:2] == pa.split(':')[1].split()[:2]:
            if _g(pa) and _g(pn) and _g(pa).group(1) != _g(pn).group(1): fails.append(f'{t} token {i + 1} {w[0]}: article {_g(pa).group(1)}, noun {_g(pn).group(1)}')
print(f'{nall} tokens with an individual decision: card agrees (documented conventions allowed); {len(REQ)} texts need review status')
# 4. the conventions themselves (tools/token_select.py)
E = lambda *a: equivalent(*a)
for args, want in [(('', 'verb: present middle indicative, 3rd person plural', 'χρίω', 'verb', 'verb: present middle/passive indicative, 3rd person plural', 'χρίονται', ('', '')), True),
                   (('', 'verb: aorist middle indicative, 3rd person plural', 'χρίω', 'verb', 'verb: aorist middle/passive indicative, 3rd person plural', 'ἐχρίσαντο', ('', '')), False),
                   (('', 'definite article: genitive plural feminine', 'ὁ', 'definite article', 'definite article: genitive plural masculine', 'τῶν', ('', '')), False),
                   (('', 'personal pronoun: dative singular masculine', 'ἐγώ', 'personal pronoun', 'personal pronoun: dative singular', 'μοι', ('', '')), True),
                   (('', 'noun: accusative plural masculine', 'πρέσβυς', 'adjective', 'adjective: accusative plural masculine', 'πρέσβεις', ('', '')), False),   # 'envoys' is a noun
                   (('', 'noun: accusative plural masculine', 'φίλος', 'adjective', 'adjective: accusative plural masculine', 'φίλους', ('', '')), False),   # stated in the decision, never folded
                   (('ἐξέρχομαι', 'verb: present active subjunctive, 3rd person singular', 'ἔξειμι (εἶμι)', 'verb', 'verb: present active subjunctive, 3rd person singular', 'ἐξίῃ', ('', '')), True),
                   (('ὅς', 'relative pronoun: nominative singular neuter', 'ὅστις', 'relative pronoun', 'relative pronoun: nominative singular neuter', 'ὅ', ('', 'τι')), True),
                   (('ὅς', 'relative pronoun: nominative singular neuter', 'ὅστις', 'relative pronoun', 'relative pronoun: nominative singular neuter', 'ὅ', ('', 'καί')), False),
                   (('', 'adverb', 'πρῶτος', 'adjective', 'adverb (superlative)', 'πρῶτον', ('', '')), True),   # the degree of πρῶτος is a rule (EDITORIAL.md §16)
                   (('', 'adverb', 'πρῶτος', 'adjective', 'adverb (comparative)', 'πρῶτον', ('', '')), False),
                   (('', 'adverb', 'πρῶτος', 'adjective', 'adjective: accusative singular neuter (superlative)', 'πρῶτον', ('', '')), False),
                   (('', 'adverb', 'ὕστερος', 'adjective', 'adverb (superlative)', 'ὕστατον', ('', '')), False),   # and of no other word
                   (('πείθω', 'verb: present active indicative, 1st person singular', 'πειθώ', 'noun', 'verb: present active indicative, 1st person singular', 'πείθω', ('', '')), False)]:
    if E(*args) != want: fails.append(f'convention case {args[0] or args[2]} {args[1]!r} vs {args[4]!r}: expected {want}')
# 5. a missing source is BLOCKED: said for each text, exit code 3, nothing written (Dec 24, 2026: a text without its GLAUx file was passed over and kept old statuses)
import subprocess, tempfile, hashlib
with tempfile.TemporaryDirectory() as T_:
    dg = lambda t: hashlib.sha256(open(os.path.join(here, '..', 'data', t + '.json'), 'rb').read()).hexdigest()
    def pv(*a, **e): p = subprocess.run([sys.executable, os.path.join(here, 'provenance.py'), *a], capture_output=True, text=True, env=dict(os.environ, **e)); return p.returncode, p.stdout + p.stderr
    os.makedirs(os.path.join(T_, 'glaux')); os.makedirs(os.path.join(T_, 'gorman')); was = {t: dg(t) for t in ('crito', 'anabasis-3', 'cherny-1')}
    for what, args, names in (('no GLAUx file', ('crito',), ('crito',)), ('a study text asked for with one that has no source', ('cherny-1', 'crito'), ('crito',)), ('GLAUx and Gorman missing', ('anabasis-3',), ('anabasis-3',)), ('all texts', (), ('crito', 'anabasis-3'))):
        rc, out = pv(*args, ANAGNOSIS_GLAUX=os.path.join(T_, 'glaux'), ANAGNOSIS_GORMAN=os.path.join(T_, 'gorman'))
        if rc != 3 or not all(f'BLOCKED {n}:' in out for n in names) or 'skipped' in out: fails.append(f'missing source, {what}: exit code {rc}, {out[-200:]!r}')
    open(os.path.join(T_, 'glaux', '0032-006.xml'), 'w').close()
    rc, out = pv('anabasis-3', ANAGNOSIS_GLAUX=os.path.join(T_, 'glaux'), ANAGNOSIS_GORMAN=os.path.join(T_, 'gorman'))
    if rc != 3 or 'Xen_Anab_book_3.xml' not in out: fails.append(f'missing Gorman file alone: exit code {rc}, {out[-200:]!r}')
    gx = '0059-003'      # the Crito in GLAUx
    for what, body in (('an empty file', ''), ('a file cut off', '<treebank><sentence id="1"><word id="1" form="τί"/>'), ('a file without words', '<treebank></treebank>')):
        open(os.path.join(T_, 'glaux', gx + '.xml'), 'w', encoding='utf8').write(body)
        rc, out = pv('crito', ANAGNOSIS_GLAUX=os.path.join(T_, 'glaux'), ANAGNOSIS_GORMAN=os.path.join(T_, 'gorman'))
        if rc != 3 or 'BLOCKED crito:' not in out: fails.append(f'{what} as the source: exit code {rc}, {out[-200:]!r}')
    rc, out = pv('nosuchtext')
    if rc != 3 or 'unknown text' not in out: fails.append(f'unknown text: exit code {rc}')
    if {t: dg(t) for t in was} != was: fails.append('missing source: a data file was changed')
for f in fails: print('FAIL', f)
print(f'provenance: selector cases and {n2} token_fixes lines with #n / previous word; FAIL: {len(fails)}')
sys.exit(1 if fails else 0)
