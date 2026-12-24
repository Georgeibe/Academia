#!/usr/bin/env python3
"""Every finite verb form and infinitive of the texts against the paradigm its card opens: the form must stand in the cell the card's parse names
(tools/table_check.py makes the comparison; participles: tools/ptc_occ.py). It decides nothing: the table can be wrong, or incomplete, or the card.
Never add a form to a table because it was found here; look it up first.
Counted as the same form: grave for acute, the accent an enclitic throws back, movable ν, elision, the by-forms of tools/verbs/byforms.tsv, and
the spellings of SPELL below (documented, no second paradigm). Not compared: the dual (the tables do not show it).
The rest is grouped (class = what is missing, not who is wrong):
  no table        the verb has no paradigm            no group     the whole tense and mood is missing from it
  empty cell      the tense is there, not this person  other form   the cell has another form (second stem, dialect, wrong table or wrong card)
  accent          only accent or breathing differ      other cell   the form stands in the table, but not where the parse says
tools/verbs/form_known.tsv is the list of what is known and not yet decided (lemma, form, parse, class, number, first place, neighbour cells).
tools/verbs/form_exceptions.tsv: decided, the paradigm is right without the form (reason and source).
usage: verb_forms.py            compare with the known list; exit 1 = a mismatch that is not in it, or a line that is no longer true
       verb_forms.py --update   write the known list anew (then read the difference: git diff)
       verb_forms.py --list LEMMA"""
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from table_check import Tables, same as _same, norm, strip, ENCL, R
KNOWN, EXC = os.path.join(R, 'tools/verbs/form_known.tsv'), os.path.join(R, 'tools/verbs/form_exceptions.tsv')
CLASSES = ('no table', 'no group', 'empty cell', 'other form', 'accent', 'other cell')
# spelling, not another form: old Attic ξυν-, ἐς-; ττ/σσ, ρρ/ρσ; 2nd singular middle -ει/-ῃ (Smyth 628); pluperfect -ειν/-η, -ει (Smyth 701); augment ηυ/ευ, ει (Smyth 435); κάω, κλάω (Smyth 396); θέλω beside ἐθέλω
SPELL = [(r'^ξυ', 'συ'), (r'^ες(?=[βπτκφ])', 'εις'), ('ττ', 'σσ'), ('ρρ', 'ρσ'), (r'ῃ$', 'ει'), (r'ειν$', 'η'), (r'(?<=[κλ])α(?=[ωοει])', 'αι'), ('^ηυ', 'ευ'), ('^θελ', 'εθελ')]
def same(form, cell):
    """table_check.same, but ν is movable only after ε, ι (and η: ᾔδη, ᾔδην): ἔλυσαν is not the 1st person ἔλυσα"""
    f = norm(form)
    for c in re.split('[/,]', cell):
        n = norm(c); a, b = sorted((f, n), key=len)
        if c and _same(form, c) and not (a + 'ν' == b and strip(a)[-1:] not in ('ε', 'ι', 'η')): return True
    return False
def soft(s):
    """without accents, one spelling for each pair of SPELL"""
    s = ''.join(c for c in __import__('unicodedata').normalize('NFD', norm(s)) if c == '\u0345' or not __import__('unicodedata').combining(c)).replace('η\u0345', 'ῃ').replace('\u0345', '')
    for a, b in SPELL: s = re.sub(a, b, s)
    return s
def spelled(form, cell):
    """the accent must be right except where the spelling itself moves it"""
    return any(c and soft(c) == soft(form) and strip(norm(c)).rstrip('ν') != strip(norm(form)).rstrip('ν') for c in re.split('[/,]', cell))
def encl(form, cell):
    """the accent left out (enclitics); ἔστ’ and ἔσθ’ for ἐστί(ν)"""
    f = strip(norm(form)); el = form[-1] in '’ʼ\''; C = [strip(norm(c)) for c in re.split('[/,]', cell) if c]
    return any(c.rstrip('ν') == f.rstrip('ν') or el and len(f) > 1 and re.sub('[ιεαο]ν?$', '', c) in (f, re.sub('θ$', 'τ', f), re.sub('φ$', 'π', f)) for c in C)
def judge(form, lemma, parse, T):
    """None = in its cell; 'dual' = not compared; else (class, cells beside it)"""
    if ' dual' in parse: return 'dual', ''
    c = T.cells(lemma, parse)
    if c is None: return 'no table', ''
    C, want = c; cell = ' / '.join(filter(None, (C.get(k, '') for k in want)))
    if any(same(form, C.get(k, '')) or spelled(form, C.get(k, '')) or lemma in ENCL and encl(form, C.get(k, '')) for k in want): return None
    hit = [k for k, x in C.items() if x and same(form, x)]
    if hit: return 'other cell', ' '.join(hit[:6])
    if any(encl(form, C.get(k, '')) for k in want): return 'accent', cell
    if cell: return 'other form', cell
    return ('empty cell' if any(k[:3] == w[:3] for k, x in C.items() if x for w in want) else 'no group'), ''
def texts():
    for f in sorted(glob.glob(os.path.join(R, 'data/*.json'))):
        d = json.load(open(f, encoding='utf8'))
        if isinstance(d, dict) and 'W' in d and 'pages' in d: yield os.path.basename(f)[:-5], d
def exceptions(): return {tuple(l.split('\t')[:2]): l.rstrip('\n').split('\t')[2] for l in open(EXC, encoding='utf8') if l.strip() and l[0] != '#'}
def survey(T=None, src=None):
    T = T or Tables(); E = exceptions(); n = collections.Counter(); out = {}
    for t, d in src or texts():
        at = {i: f'{p[0]}.{s[0]}' for p in d['pages'] for s in p[1] for i in range(s[2][0] - 1, s[2][1])}
        for i, w in enumerate(d['W']):
            if w[1] is None or w[2] is None: continue
            P = d['P'][w[2]][0]; L = d['L'][w[1]][0]
            if not P.startswith('verb:') or 'participle' in P: continue
            r = judge(w[0], L, P, T); n['tokens'] += 1
            if r is None: n['in their cell'] += 1
            elif r[0] == 'dual': n['dual, not compared'] += 1
            elif (L, norm(w[0])) in E: n['documented exceptions'] += 1
            else: n[r[0]] += 1; k = (L, norm(w[0]), P[6:], r[0]); x = out.setdefault(k, [0, f'{t} {at.get(i, "?")}', r[1]]); x[0] += 1
    return n, out
def known(): return {tuple(c[:4]): c[4:] for c in (l.rstrip('\n').split('\t') for l in open(KNOWN, encoding='utf8') if l.strip() and l[0] != '#')} if os.path.exists(KNOWN) else {}
def main():
    a = sys.argv[1:]; n, out = survey(); st = ', '.join(f'{k} {v}' for k, v in n.items()); verbs = len({k[0] for k in out})
    if '--list' in a:
        for k, v in sorted(out.items()):
            if k[0] == a[-1]: print(*k, *v, sep=' | ')
        return 0
    if '--update' in a:
        with open(KNOWN, 'w', encoding='utf8') as f:
            f.write('# Finite forms of the texts that their paradigm does not have: known, not decided (tools/verb_forms.py --update). Not a list of errors: the table, the card or neither may be wrong.\n# lemma<TAB>form<TAB>parse<TAB>class<TAB>number<TAB>first place<TAB>what the cell has, or where the form stands\n')
            f.writelines('\t'.join(map(str, (*k, *v))) + '\n' for k, v in sorted(out.items(), key=lambda x: (CLASSES.index(x[0][3]), x[0])))
        print('known list written:', len(out), 'forms of', verbs, 'verbs;', st); return 0
    K = known(); new = [k for k in out if k not in K]; gone = [k for k in K if k not in out]
    for k in new[:20]: print('FAIL form not in its paradigm, and not in form_known.tsv:', *k, *out[k][1:])
    for k in gone[:20]: print('FAIL line of form_known.tsv no longer true (verb_forms.py --update):', *k)
    print(f'verb forms against their paradigms: {st}; {len(out)} known forms of {verbs} verbs; FAIL: {len(new) + len(gone)}'); return 1 if new or gone else 0
if __name__ == '__main__': sys.exit(main())
