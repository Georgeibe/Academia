#!/usr/bin/env python3
"""Nouns, adjectives and pronouns of all texts against the tables their cards open (tools/table_check.py makes the comparison): a LIST OF SUSPECTS, sorted by what differs. It decides and corrects nothing; no table was looked up for it.
Two halves. Explained: the word is another spelling or a compound sign of a form that stands in its cell (rules in EXPLAINED), so the table is not wrong, it only does not show this spelling. Suspect: the rest, by class:
  empty table     the table has no form in this cell            contracted   the table has the open form, the text the contracted one (ἁπλόον, ἁπλοῦν)
  accent          only accent or breathing differ              other cell   the form stands in the table, but not where the card's parse says
  other form      something else: another stem, a dialect, a wrong table or a wrong card
Decided: a form of tools/nominal_variants.tsv is a legitimate variant with its ground; it is counted, not listed. Whole tables decided by hand: tools/nominal_tables.tsv.
Not compared: words without a table, comparatives and superlatives (the tables hold the positive), adjective duals. They are counted.
usage: nominal_forms.py            write tools/stages/pending/nominal_forms.tsv and print the numbers
       nominal_forms.py --check    exit 1 when the list is not the one the data give now
       nominal_forms.py --list LEMMA"""
import collections, os, re, sys, unicodedata as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from table_check import Tables, check, norm, strip, movable, R
OUT = os.path.join(R, 'tools/stages/pending/nominal_forms.tsv'); CLASSES = ('empty table', 'contracted', 'accent', 'other form', 'other cell')
d = lambda s: U.normalize('NFD', s); nfc = lambda s: U.normalize('NFC', s); plain = lambda s: nfc(''.join(c for c in d(s) if c not in '\u0301\u0342\u0308')).replace('ς', 'σ')      # breathing and ι subscript stay
SP = [('ττ', 'σσ'), ('ρρ', 'ρσ'), ('^σμικρ', 'μικρ'), ('^ξυ', 'συ'), (r'^ὑ(?=[οε])', 'υἱ'), ('ωι$', 'ῳ'), ('ηι$', 'ῃ')]
def bare(s):
    for a, b in SP: s = re.sub(a, b, s)
    return s
EXPLAINED = ('-περ', '-γε', 'deictic -ί', 'ὅ τι written apart', 'crasis', 'enclitic accent', 'spelling')
def explained(form, lemma, cells):
    """the rule by which this form is a form of the cell, or None"""
    f = plain(norm(form)); C = [plain(norm(c)) for c in re.split('[/,]| / ', cells) if c.strip()]; has = lambda x: any(x in (c, c + 'ν') or bare(x) == bare(c) or bare(x) == bare(c) + 'ν' and c.endswith('ι') for c in C)
    if f.endswith('περ') and has(f[:-3]): return '-περ'
    if lemma in ('ἐγώ', 'σύ') and re.fullmatch('(ἐγω|ἐμοι|ἐμου|ἐμε|συ)γε?', f) and has(re.sub('γε?$', '', f)): return '-γε'      # ἔγωγε, ἔμοιγε, σύγε: Smyth 186 a, 325 b
    if lemma in ('οὗτος', 'ὅδε', 'ἐκεῖνος', 'τοιοῦτος', 'τοσοῦτος') and f.endswith('ι') and any(f[:-1] in (c, c[:-1]) for c in C): return 'deictic -ί'
    if lemma == 'ὅστις' and f in ('ὁ', 'τι') and any(c in ('ὁτι', 'ὁ τι') for c in C): return 'ὅ τι written apart'
    if lemma in ('τις', 'τίς') and has(f): return 'enclitic accent'
    if re.match('[τχκθὠἁἅὡὢἀ]', f) and any(len(c) > 2 and strip(f)[-len(strip(c)) + 1:] == strip(c)[1:] and strip(f)[-len(strip(c)):] != strip(c) or len(c) > 2 and f != c and strip(f)[:-len(strip(c))] in ('τ', 'κ', 'χ', 'θ') and strip(f).endswith(strip(c)) for c in C) and re.match('τ[αἀοὐ]|κ[ἀα]|χ[ἠωὠ]|θ[ἀα]|ὠ', f): return 'crasis'
    if has(f) and not any(f == c or f == c + 'ν' for c in C): return 'spelling'
    if any(nfc(''.join(x for x in d(norm(form)) if x != '\u0308')) == nfc(''.join(x for x in d(norm(c)) if x != '\u0308')) for c in re.split('[/,]| / ', cells) if c.strip()): return 'spelling'
def kind(form, cells, k):
    if k == 'CELL': return 'other cell'
    C = [norm(c) for c in re.split('[/,]| / ', cells) if c.strip()]; f = strip(norm(form))
    if not C: return 'empty table'
    if any(f == strip(c) for c in C): return 'accent'
    if any(re.sub('(οο|οου|οοι|οη|οα|οω|εο|εα|εω)(?=[νςι]?$|υς$|ις$)', '', strip(c)) != strip(c) and strip(c)[:2] == f[:2] and len(f) == len(strip(c)) - (0 if strip(c).endswith(('οον', 'οος', 'εον', 'εος')) else 1) and re.search('[οε][οαηω]', strip(c)[-4:]) for c in C): return 'contracted'
    return 'other form'
def decided():
    """tools/nominal_variants.tsv: (lemma, form, parse) → kind. A form that is right though its cell does not have it (epic, Doric, crasis, the accent of an edition …). Kind OPEN is no decision: the form stays in the list of suspects"""
    p = os.path.join(R, 'tools/nominal_variants.tsv'); return {tuple(l.split('\t')[:3]): l.split('\t')[3] for l in open(p, encoding='utf8') if l.strip() and l[0] != '#'} if os.path.exists(p) else {}
SEEN = set()      # every (lemma, form, parse) that its table does not have, decided or not
def settled(r, V=None):
    """a row of table_check.check whose form is right though its cell does not have it: by a rule (explained) or by a decision (nominal_variants.tsv). For card_read.py: no question for a reader"""
    if r[5].startswith('verb') or r[6] not in ('CELL', 'ABSENT'): return False
    V = decided() if V is None else V; cells = r[7][len('cell has: '):] if r[6] == 'ABSENT' else ''
    return bool(cells and explained(r[3], r[4], cells)) or V.get((r[4], norm(r[3]), r[5]), 'OPEN') != 'OPEN'
def survey(texts):
    V = {k: v for k, v in decided().items() if v != 'OPEN'}; T = Tables(); n = collections.Counter(); out = {}; none = collections.Counter()
    for t in texts:
        k, rows = check(t, T); 
        for r in rows:
            if r[5].startswith('verb'): continue
            if r[6] in ('NOTABLE', 'DEGREE'): n[r[6]] += 1; none[r[5].split(':')[0].split(' (')[0], r[4]] += r[6] == 'NOTABLE'; continue
            cells = r[7][len('cell has: '):] if r[6] == 'ABSENT' else ''; e = explained(r[3], r[4], cells) if cells else None
            if e: n['explained: ' + e] += 1; continue
            SEEN.add((r[4], norm(r[3]), r[5]))
            if (r[4], norm(r[3]), r[5]) in V: n['variant: ' + V[r[4], norm(r[3]), r[5]]] += 1; continue
            c = kind(r[3], cells, r[6]); n[c] += 1; x = out.setdefault((c, r[4], norm(r[3]), r[5]), [0, f'{t} {r[1]}', cells or r[7]]); x[0] += 1
    return n, out, none
def texts():
    import glob, json
    for f in sorted(glob.glob(os.path.join(R, 'data/*.json'))):
        x = json.load(open(f, encoding='utf8'))
        if isinstance(x, dict) and 'W' in x and 'pages' in x: yield os.path.basename(f)[:-5]
def body(out): return ''.join('\t'.join(map(str, (*k, *v))) + '\n' for k, v in sorted(out.items(), key=lambda x: (CLASSES.index(x[0][0]), -x[1][0], x[0])))
HEAD = '# Nouns, adjectives and pronouns whose form their table does not have in the cell of the card: suspects, found by tools/nominal_forms.py after the decisions of nominal_tables.tsv and nominal_variants.tsv (kind OPEN there: why it is still here).\n# class<TAB>lemma<TAB>form<TAB>parse<TAB>number<TAB>first place<TAB>what the cell has, or where the form stands\n'
if __name__ == '__main__':
    a = sys.argv[1:]; n, out, none = survey(list(texts()))
    if '--list' in a: [print(*k, *v, sep=' | ') for k, v in out.items() if k[1] == a[-1]]; sys.exit(0)
    if '--check' in a: ok = os.path.exists(OUT) and open(OUT, encoding='utf8').read() == HEAD + body(out); stale = sorted(set(decided()) - SEEN); print('nominal suspects:', len(out), 'as listed' if ok else 'FAIL: not the list in tools/stages/pending/nominal_forms.tsv (run nominal_forms.py)'); print('variants that no card needs any more:', len(stale), stale[:5], 'FAIL' if stale else ''); sys.exit(not ok or bool(stale))
    open(OUT, 'w', encoding='utf8').write(HEAD + body(out))
    print(', '.join(f'{k} {v}' for k, v in sorted(n.items(), key=lambda x: -x[1]))); print(f'suspects: {len(out)} forms, {sum(v[0] for v in out.values())} words, {len({k[1] for k in out})} lemmas')
    P = collections.Counter(); 
    for (p, l), v in none.items(): P[p] += v
    print('without a table:', dict(P)); print('most frequent:', ', '.join(f'{l} {v}' for (p, l), v in none.most_common(12)))
