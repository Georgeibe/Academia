"""Case governed by each preposition token that can take several cases (for the "← here" mark in the card).

Writes data/<text>.json "PC": {token index: "g" | "d" | "a" | ""}  ("" = no mark).
Rule: the case of the word the preposition governs, not of the first word with a case:
  * an article right after the preposition gives the case of the whole group (περὶ τῶν ..., ἐπὶ τὰς βασιλέως θύρας);
  * an accusative or dative right after it is the governed word;
  * a genitive right after it is governed, unless the genitive (chain) is followed by a noun-like word in another
    case the preposition allows: then the place is ambiguous (ἐπὶ βασιλέως θύρας "to the king's gates" vs
    διὰ Φρυγίας σταθμὸν ἕνα "through Phrygia, one stage") and needs a reviewed decision;
  * postpositive particles (δέ, μέν, γάρ ...) are skipped; punctuation, a finite verb or another preposition end the search;
  * anastrophe (τούτων πέρι), numerals and adverbs right after the preposition also need a decision.
Reviewed decisions: tools/prep_case_fixes.tsv. Undecided ambiguous places get no mark.
A reviewed line whose word is not in the section stops the run; nothing is written.
"""
import json, glob, os, re, sys, unicodedata

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from token_select import number, write_all
N = lambda s: unicodedata.normalize('NFC', s)
PR = json.load(open(os.path.join(here, '..', 'data', 'preps.json'), encoding='utf-8'))
MC = {k: ''.join(c for c in 'gda' if v.get(c)) for k, v in PR.items()}
MC = {k: v for k, v in MC.items() if len(v) > 1}
CS = {'genitive': 'g', 'dative': 'd', 'accusative': 'a'}
SK = {N(x) for x in ('δέ', 'δὲ', 'δ’', 'μέν', 'μὲν', 'γάρ', 'γὰρ', 'τε', 'τ’', 'οὖν', 'δή', 'δὴ', 'γε', 'γ’', 'μήν', 'μὴν',
                     'τοι', 'ἄρα', 'αὖ', 'τοίνυν', 'μέντοι')}
PUN = re.compile(r'[,.;·:!?·;]|¶')
NOUNLIKE = re.compile(r'(noun|adjective|demonstrative|personal pronoun|possessive|numeral|verb: .*participle)')

FX = {}
for line in open(os.path.join(here, 'prep_case_fixes.tsv'), encoding='utf-8'):
    if line.strip() and not line.startswith('#'):
        t, sec, form, v = [N(x) for x in line.rstrip('\n').split('|')]
        try: f, n = number(form)
        except ValueError as e: sys.exit(f'prep_case_fixes.tsv: {line.strip()}: {e}')
        if not n or (t, sec, f, n) in FX: sys.exit(f'prep_case_fixes.tsv: {line.strip()}: ' + ('a second line for this word' if n else 'the word needs its number, FORM#n'))
        FX[(t, sec, f, n)] = '' if v == '-' else v


def case(p):
    m = re.search(r'(genitive|dative|accusative)', p)
    return CS[m.group(1)] if m else None


def anastrophe(form, lem):
    if lem == 'πρός':
        return False
    s = unicodedata.normalize('NFD', form)
    vs = [k for k, c in enumerate(s) if c in 'αεηιουω']
    ac = [k for k, c in enumerate(s) if c in '́̀͂']
    return len(vs) > 1 and bool(ac) and ac[0] < vs[1]


def auto(d, i, lem, pa):
    W, P = d['W'], d['P']
    al = MC[lem]
    if anastrophe(N(W[i][0]), lem) or PUN.search(pa[i]):
        return None
    seq = []
    for j in range(i + 1, min(len(W), i + 12)):
        if N(W[j][0]) in SK:
            if PUN.search(pa[j]):
                break
            continue
        seq.append(j)
        if len(seq) >= 6 or PUN.search(pa[j]):
            break
    if not seq:
        return None
    p = P[W[seq[0]][2]][0]
    c1 = case(p)
    if p.startswith('definite article') or p.startswith('crasis of ὁ'):
        return c1 if c1 and c1 in al else None
    if not c1 or c1 not in al:
        return None
    if c1 != 'g' or p.startswith('relative pronoun'):
        return c1
    for j in seq[1:]:
        if PUN.search(pa[j - 1]):
            break
        q = P[W[j][2]][0]
        c2 = case(q)
        if c2 == 'g':
            continue
        if c2 in ('a', 'd') and c2 in al and NOUNLIKE.match(q):
            return None          # ambiguous: needs a reviewed decision
        break
    return 'g'


def run():
    tot = fx = 0; new = {}; there = set(); used = set(); texts = set()
    for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        if not isinstance(d, dict) or 'W' not in d or 'pages' not in d:
            continue
        t = os.path.basename(f)[:-5]
        W = d['W']
        texts.add(t)
        pa = [''] * len(W)
        loc = {}
        for pg in d['pages']:
            for sc in pg[1]:
                txt = N(sc[1]); pos = 0; a, b = sc[2]; seen = {}
                for i in range(a - 1, b):
                    fm = N(W[i][0]); k = txt.find(fm, pos)
                    if k < 0:
                        k = pos
                    if i > a - 1:
                        pa[i - 1] = txt[pos:k]
                    pos = k + len(fm)
                    seen[fm] = seen.get(fm, 0) + 1
                    loc[i] = (f'{pg[0]}.{sc[0]}', fm, seen[fm])
                    there.add((t, *loc[i]))
                pa[b - 1] = txt[pos:] + '¶'
        pc = {}
        for i, w in enumerate(W):
            lem = d['L'][w[1]][0]
            if lem not in MC:
                continue
            sec, fm, n = loc.get(i, ('', N(w[0]), 0))
            k = (t, sec, fm, n)
            if k in FX:
                c = FX[k]; fx += 1; used.add(k)
            else:
                c = auto(d, i, lem, pa) or ''
            pc[str(i)] = c
            tot += 1
        if d.get('PC') != pc:
            d['PC'] = pc
            new[f] = d
    lost = [k for k in FX if k[0] in texts and k not in there]
    if lost: sys.exit(f'prep_case_fixes.tsv: no such word, nothing written: {lost}')
    write_all(new)
    for k in FX:
        if k[0] in texts and k not in used: print('  reviewed line without effect (no longer a preposition of several cases):', *k)
    print('preposition cases', tot, 'reviewed', fx, 'of', len(FX))


if __name__ == '__main__':
    run()
