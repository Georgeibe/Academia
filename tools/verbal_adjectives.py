#!/usr/bin/env python3
"""Verbal adjectives in -τέος: which constructions a word has (Smyth 2149-2152; Goodwin, Moods and Tenses 920-926; EDITORIAL.md §16), from tools/verbal_adjectives.tsv, one line for each word of the texts.
Personal ("to be done", agrees with its subject): only of a verb with an accusative object. Impersonal -τέον, rarely -τέα ("one must do"): of any verb, an object in the case that the verb governs. That a form is not met in our texts says nothing of the word:
  found     a personal form is met in a text, or LSJ has the word with three genders                      whole table
  possible  the verb has an accusative object, no personal form was found                                   whole table; what no text has is marked as model, and the card says so
  none      the verb has no accusative object in Attic prose                                                 only the neuter
  open      nothing decides (cognate accusative, accusative of the way, or an accusative only in another sense or voice of the verb, or rarely)   only the neuter, with a note that it is open; nothing is made up
Writes data/teos.json: {word: [verb, government in the letters A G D I 0, f | p | n | o]}, for the note under the table (js/app.js teoNote). The tables themselves stand in data/adjs.json (those decided by hand: tools/nominal_tables.tsv), the marks come from adj_evidence.py.
usage: verbal_adjectives.py            write data/teos.json
       verbal_adjectives.py --check    exit 1 when the file is not what the lines give, or a table or card stands against its line"""
import collections, glob, json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import adj_evidence as ae
from noun_evidence import ROW
KINDS = {'found': 'f', 'possible': 'p', 'none': 'n', 'open': 'o'}; bare = lambda s: ''.join(c for c in U.normalize('NFD', s.lower()) if not U.combining(c)).replace('ς', 'σ')
LETTERS = re.compile('τε(οσ|ον|α|οι|αι|ουσ|ασ|αν|ων|οισ|αισ)$'); OTHER = ('τεοσ', 'οστεον', 'πλατυσ')
def lines(): return ROW('verbal_adjectives.tsv')
def verbal(lem): return bare(lem).endswith(('τεοσ', 'τεον')) and lem not in ('τεός', 'ὀστέον')
def forms(lem):
    """the whole declension, accent on the ε of -τέ- throughout (Smyth 425 c; like ἄξιος in its endings, -α after ε): [m, f, n], the ten cells of each"""
    s = lem[:-2]; f = lambda e: '|'.join(s + x for x in e.split()); return [f('ος ου ῳ ον ε οι ων οις ους οι'), f('α ας ᾳ αν α αι ων αις ας αι'), f('ον ου ῳ ον ον α ων οις α α')]
def neuter(lem, plural=False): s = lem[:-2]; p = s + 'α' if plural else ''; return ['|' * 9, '|' * 9, f'{s}ον|||{s}ον||{p}|||{p}|']
def cards():
    for f in sorted(glob.glob(os.path.join(R, 'data', '*.json'))):
        X = json.load(open(f, encoding='utf8')); t = os.path.basename(f)[:-5]
        if isinstance(X, dict) and 'W' in X and 'P' in X:
            for w in X['W']:
                l, p = X['L'][w[1]][0] if w[1] is not None else '', X['P'][w[2]][0] if w[2] is not None else ''
                if verbal(l) or LETTERS.search(bare(w[0])) and ('τέ' in w[0] and (not l or p.startswith('adjective'))) and bare(l) not in OTHER: yield t, w[0], l, p
def problems(rows, adjs, words):
    """[what is wrong]: a line that is not one, a table that is not the one its kind asks for, a card without a line, a card that says personal where the line says there is no such construction"""
    bad = []; K = {}
    for r in rows:
        if len(r) != 6 or r[3] not in KINDS or not re.fullmatch('[AGDI0]+', r[2]) or not all(x.strip() for x in r) or r[0] in K or not r[0].endswith('τέος'): bad.append(('line', r)); continue
        if r[3] in ('found', 'possible') and 'A' not in r[2]: bad.append(('a personal construction without an accusative object', r[:4]))
        if r[3] == 'none' and 'A' in r[2]: bad.append(('an accusative object, and yet no personal construction', r[:4]))
        K[r[0]] = r[3]; v = adjs.get(r[0])
        if not isinstance(v, list): bad.append(('no table', r[0])); continue
        want = [forms(r[0])] if r[3] in ('found', 'possible') else [neuter(r[0]), neuter(r[0], True)]
        if len(v) > 5 and v[:3] == neuter(r[0], True) != want[0] and r[3] in ('none', 'open') and v[5][5] == 'g': bad.append(('a plural -τέα that nothing attests', r[0]))
        if v[:3] not in want: bad.append((f'the table is not that of a word of the kind "{r[3]}"', r[0]))
    for t, w, l, p in words:
        if not p: bad.append(('a card without a parse', (t, w, l)))
        elif l not in K: bad.append(('a card without a line', (t, w, l)))
        elif K[l] in ('none', 'open') and not p.endswith('neuter'): bad.append(('a personal card of a word that has no such construction', (t, w, p)))
    return bad
def build(): return {r[0]: [r[1], r[2], KINDS[r[3]]] for r in lines()}
def main():
    p = os.path.join(R, 'data', 'teos.json'); A = json.load(open(os.path.join(R, 'data', 'adjs.json'), encoding='utf8')); bad = problems(lines(), A, list(cards())); B = build(); have = json.load(open(p, encoding='utf8')) if os.path.exists(p) else None
    for x in bad[:20]: print('WRONG', *x)
    print(f'verbal adjectives: {len(B)}; {dict(collections.Counter(r[3] for r in lines()))}; wrong: {len(bad)}; ' + ('as written' if B == have else 'not as written' if '--check' in sys.argv else 'written'))
    if '--check' in sys.argv: return 1 if bad or B != have else 0
    if B != have: json.dump(B, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    return 1 if bad else 0
if __name__ == '__main__': sys.exit(main())
