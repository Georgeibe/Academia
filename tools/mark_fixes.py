#!/usr/bin/env python3
"""Hand corrections of the syntax marks of the treebank texts: tools/mark_fixes.tsv → data[...]['C']. Run after constructions.py (which rebuilds the marks from the trees); --check only verifies.
line: text<TAB>section<TAB>add|also|drop<TAB>code<TAB>marked word<TAB>members<TAB>governor<TAB>reason.   Words as FORM, or FORM#n (n-th in the section) where the section has the form more than once: without #n such a line is refused. Members separated by a space. The study texts have tools/syntax_review.tsv instead.
A member or governor that stands in another section (the sentence runs over the cut): FORM@SECTION, FORM#n@SECTION.
A mark is [marked word, code, members, governors].
drop  removes the mark of this word and code; members and governors are compared when they are given ('-' = the mark has none). It must mean one mark, and it is refused if the word has only marks of this code with other members or governors.
add   puts the mark there. It never replaces: if the word has another mark of the same code, a drop line for that one is needed.
also  the same for a second construction of the same word and code, on purpose: it stands beside the other.
All drops are done before all adds. Each line must be true of the data afterwards. Every line of every text is checked first; if one is wrong, no file is written."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from token_select import one, write_all
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(R, 'tools', 'mark_fixes.tsv')
CODES = set('aci nci art_inf an_inf prin hoste_inf hoste_ind gen_abs acc_abs tygx perc fut_ptc pot_opt final_opt iter_opt obl_opt ei_opt wish_opt unreal hort_q'.split())
REPORT = 999   # FORM@@SECTION, a governing word farther back than FAR: one verb of saying carries a whole report (Xen. Ap. 2-9). Only for the places of tools/far_governors.tsv, each with its reason; the limit FAR stays for everything else
FAR = 99   # words before or after a section that a line, or a reader's answer (tools/infinitives_pack.py), may name
def at(W, S, sec, form):
    """one() for a word of the section sec, or of another section named after @: 'ὥστε@50.5', 'δεῖ#2@43.3' (a sentence may run over the end of a section). S: {section: (a, b)}"""
    f, sep, s = form.partition('@'); far = s.startswith('@'); s = s[1:] if far else s
    if sep and s not in S: raise ValueError(f'no such section: {form}')
    if sep and not s or s == sec: raise ValueError(f'{form}: another section is named after @, not the section of the line itself')
    j = one(W, *S[s or sec], f); a, b = S[sec]
    near = a - FAR <= j < b + FAR
    if far and (near or not 0 < a - j <= REPORT): raise ValueError(f'{form}: @@ is only for a governing word more than {FAR} words back, and at most {REPORT}')
    if not near and not far: raise ValueError(f'{form}: too far from the section {sec} for one sentence')
    return j
def far():
    """{(text, section, infinitive, governing word FORM@@SECTION): reason}, tools/far_governors.tsv"""
    L = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools', 'far_governors.tsv'), encoding='utf8') if l.strip() and l[0] != '#']; return {tuple(r[:4]): r[4] for r in L if len(r) == 5 and len(r[4]) > 20}
def correct(d, lines):
    """the marks of the text after the lines, and [(line, what is wrong)]"""
    W = d['W']; S = {f'{g[0]}.{x[0]}': (x[2][0] - 1, x[2][1]) for g in d['pages'] for x in g[1]}; C = [list(c) for c in d.get('C') or []]; L, bad = [], []
    for r in lines:
        try:
            if len(r) != 8 or not r[7].strip(): raise ValueError('8 columns are needed, the last one is the reason')
            if r[2] not in ('add', 'also', 'drop'): raise ValueError('add, also or drop')
            if r[3] not in CODES: raise ValueError(f'unknown code {r[3]}')
            if r[1] not in S: raise ValueError('no such section')
            if '@@' in r[5]: raise ValueError('@@ is for a governing word, never for a word of the mark')
            if '@@' in r[6] and (r[0], r[1], r[4], r[6]) not in far(): raise ValueError(f'{r[6]}: no line in tools/far_governors.tsv')
            words = lambda s: None if not s.strip() else [] if s.strip() == '-' else sorted(at(W, S, r[1], x) for x in s.split())
            mem, gov = words(r[5]), words(r[6]); x = (r[2], one(W, *S[r[1]], r[4]), r[3], *((mem, gov) if r[2] == 'drop' else (mem or [], gov or [])))
            if x in [y for _, y in L]: raise ValueError('the same line twice')
            L.append((r, x))
        except ValueError as e: bad.append((r, str(e)))
    key = lambda c: (c[0], c[1]); put = [[*x[1:]] for _, x in L if x[0] != 'drop']; gone = []
    for r, x in L:
        if x[0] != 'drop': continue
        same = [c for c in C if key(c) == x[1:3]]; hit = [c for c in same if (x[3] is None or sorted(c[2]) == x[3]) and (x[4] is None or sorted(c[3]) == x[4])]
        if [*x[1:]] in put: bad.append((r, 'the same mark is dropped and added'))
        elif sum(c not in put for c in hit) > 1: bad.append((r, f'means {len(hit)} marks: name members and governor'))   # marks of the add lines stand there on a second run
        gone.append((r, x, same, hit))
    out = [c for c in C if not any(c in h for *_, h in gone)]
    for r, x, same, hit in gone:
        rest = [c for c in same if c in out and c not in put]
        if not hit and rest: bad.append((r, f'the mark there has other members or governors: {show(W, rest)}'))
    for r, x in L:
        if x[0] == 'drop': continue
        m = [*x[1:]]
        if x[0] == 'add':
            two = [y for _, y in L if y[0] == 'add' and y[1:3] == x[1:3]]; rest = [c for c in out if key(c) == x[1:3] and c not in put]
            if len(two) > 1: bad.append((r, 'two add lines for this word and code: remove one, or say also')); continue
            if rest: bad.append((r, f'the word has another mark of this code: {show(W, rest)}; drop it, or say also')); continue
        if m not in out: out.append(m)
    return sorted(out), bad
def show(W, C): f = lambda I: ' '.join(W[i][0] for i in I) or '-'; return '; '.join(f'{W[c[0]][0]} ({f(c[2])} ← {f(c[3])})' for c in C)
def main(check):
    L = [l.rstrip('\n').split('\t') for l in open(F, encoding='utf8') if l.strip() and l[0] != '#']; bad = 0; new = {}
    for t in sorted({r[0] for r in L}):
        p = os.path.join(R, 'data', t + '.json')
        if not os.path.exists(p): print('no such text:', t); bad += 1; continue
        d = json.load(open(p, encoding='utf8')); C, wrong = correct(d, [r for r in L if r[0] == t])
        for r, why in wrong: print('wrong line:', *r[:7], '—', why)
        bad += len(wrong)
        if C != sorted(d.get('C') or []) and not wrong:
            if check: print(t, 'marks differ from tools/mark_fixes.tsv: run tools/mark_fixes.py'); bad += 1
            else: d['C'] = C; new[p] = d
    if not bad: write_all(new)
    elif not check: print('nothing written')
    print(f'mark corrections: {len(L)} lines; FAIL: {bad}'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main('--check' in sys.argv))
