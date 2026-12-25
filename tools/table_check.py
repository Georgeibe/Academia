#!/usr/bin/env python3
"""Every declined or conjugated word of a text against the table its card opens: the form must stand in the cell the card's parse names.
Two different errors show themselves here: a wrong parse (the form is in the table, in another cell) and a wrong table (the form is nowhere in it).
Neither Morpheus nor Lemming sees either: they do not know our tables. It lists suspects; it corrects nothing.
usage: table_check.py TEXT [TEXT …] [--tsv FILE]      exit 1 = something listed
kinds: CELL form stands in the table, but in other cells · ABSENT form nowhere in the table · NOTABLE no table for this lemma · DEGREE comparative or superlative (the tables hold the positive only)
Adjectives: an adjective card names one gender; endings shared by two genders are no error, so only the named cell is asked for."""
import json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda f: json.load(open(os.path.join(R, 'data', f), encoding='utf8'))
CASES = ['nominative', 'genitive', 'dative', 'accusative', 'vocative']; MOOD = {'indicative': 'i', 'subjunctive': 's', 'optative': 'o', 'imperative': 'm', 'infinitive': 'n', 'participle': 'p'}
TENSE = {'present': 'p', 'imperfect': 'i', 'future': 'f', 'aorist': 'a', 'perfect': 'r', 'pluperfect': 'l', 'future perfect': 't'}
def voices(tense, voice):
    """the voice groups of a table where a form of this tense and voice may stand. One set of forms serves the middle and the passive in the present, imperfect, perfect and pluperfect (Smyth 356);
    in the aorist and the future they are two: ἐλύσατο is no passive, ἐλύθη no middle. A card that says middle/passive leaves the choice open; a card without a voice, all three."""
    if voice == 'middle/passive' or voice in ('middle', 'passive') and tense in ('present', 'imperfect', 'perfect', 'pluperfect', 'future perfect'): return ['m', 'p']      # the future perfect middle and passive are one set, like the perfect (Smyth 580–581)
    return {'active': ['a'], 'middle': ['m'], 'passive': ['p']}.get(voice, ['a', 'm', 'p'])
ENCL = {'εἰμί', 'φημί', 'σύνειμι²', 'εἰμί¹', 'τις', 'ἐγώ', 'σύ', 'ἕ', 'σφεῖς', 'νιν', 'μιν'}      # the present indicative, the pronouns: enclitic, their accent belongs to the sentence
def norm(s):
    """acute for grave; no accent thrown back by an enclitic; no movable nu, no capital, no elision mark; an apostrophe before the word is a lost ε (’θέλω, Smyth 76);
    a bare ι after a first vowel that carries the breathing is ι adscript (Ὤιμην at the beginning of a sentence = ᾠ-, Smyth 5)"""
    s = re.sub("^[’ʼ'](?=.)", 'ἐ', s)
    s = U.normalize('NFD', s.replace('\u0300', '\u0301')).replace('\u0300', '\u0301').lower().rstrip('’ʼ\'').replace('(ν)', '').replace('*', '')
    s = re.sub('^([αηω][\u0313\u0314][\u0301\u0342]?)ι(?![\u0300-\u036f])', '\\1\u0345', s)
    p = [i for i, c in enumerate(s) if c in '\u0301\u0342']; s = s[:p[1]] + s[p[1] + 1:] if len(p) > 1 else s
    return U.normalize('NFC', s)
def movable(short, key):
    """may ν be added to this form (Smyth 134)? key = the cell: pia2 (3rd singular), dat.p, m.dat.p …; '' = unknown, then no.
    -σι: 3rd singular and plural of a verb, dative plural; -ε: 3rd singular; ἐστί; ᾔει, and -ει of the pluperfect. Never: ἔλυσα(ν), ἐποίει (134 b), ἀρετή(ν), ἄλλο(ν)"""
    s = strip(short); v = re.fullmatch(r'([a-z])([a-z])[a-z](\d)', key)
    if v: return v[3] in '25' and s.endswith(('σι', 'ξι', 'ψι')) or v[3] == '2' and (s.endswith(('ε', 'εστι', 'ηει', 'ηιει')) or v[1] == 'l' and s.endswith('ει'))
    return bool(re.search(r'(^|\.)dat\.p$', key)) and s.endswith(('σι', 'ξι', 'ψι'))
def same(form, cell, key=''):
    f = norm(form); el = form[-1] in '’ʼ\''
    for c in re.split(r'[/,]', cell):
        c = norm(c.strip())
        if not c: continue
        if f == c or f == c + 'ν' and movable(c, key) or f + 'ν' == c and movable(f, key): return True
        if el and movable(c[:-1], key) and c.endswith('ν'): c = c[:-1]          # ἔοικ’ beside a cell written ἔοικεν
        if el and strip(c)[:-1] == strip(f)[:len(strip(c)) - 1] and len(strip(c)) - len(strip(f)) in (1, 2): return True
        if el and strip(f)[-1:] in 'φθχ' and strip(c)[:-2] == strip(f)[:-1]: return True
    return False
def unaccented(form, cell, key):
    """an enclitic without its accent: the same letters, ν only where it is movable"""
    f = strip(norm(form)); return any(f == c or f == c + 'ν' and movable(c, key) or f + 'ν' == c and movable(f, key) for c in (strip(norm(x)) for x in re.split('[/,]', cell) if x))
def strip(s): return ''.join(c for c in U.normalize('NFD', s) if not U.combining(c))
class Tables:
    def __init__(t):
        t.n, t.a, t.p = J('nouns.json'), J('adjs.json'), J('prons.json'); t.v = {}
        for f in os.listdir(os.path.join(R, 'data/verbs')): t.v.update({k: v for k, v in J('verbs/' + f).items() if isinstance(v, dict)})
        for V in [v for v in t.v.values() if v.get('+')]:                      # by-forms (tools/verbs/byforms.tsv): their cells stand beside the verb's own, as the card shows them
            for g, x in [i for b in V['+'].split('|') for i in t.v[b].items() if i[0] != '#']: V[g] = '|'.join('/'.join(filter(None, p)) for p in zip(V.get(g, '|' * x.count('|')).split('|'), x.split('|')))
    def cells(t, lemma, parse):
        """(all cells as {name: forms}, the names the parse allows) or None"""
        m = re.search(r'(nominative|genitive|dative|accusative|vocative) (singular|plural|dual)(?: \(dualis\))?(?: (masculine|feminine|neuter))?', parse)
        if parse.startswith('verb') and 'participle' not in parse:
            T = t.v.get(lemma)
            if not T: return None
            C = {}
            for k, x in T.items():
                if not re.fullmatch(r'[a-z]{3}', k) or not isinstance(x, str): continue
                if k[1] == 'n': C[k] = x
                elif k[1] != 'p':
                    for i, y in enumerate(x.split('|')): C[f'{k}{i}'] = y
            for k, x in T.items():          # the dual, only where a table has it: group + 'd', cells 1st|2nd|3rd person (tools/verbs/hand_groups.tsv)
                if re.fullmatch(r'[a-z]{3}d', k) and isinstance(x, str) and k[1] not in 'np':
                    for i, y in enumerate(x.split('|')): C[f'{k}{i}'] = y
            q = re.match(r'verb: (future perfect|\w+)(?: ([\w/-]+))? (indicative|subjunctive|optative|imperative|infinitive)(?:, (\d)\w\w person (\w+))?', parse)
            if not q: return None
            want = [TENSE.get(q[1], '?') + MOOD[q[3]] + v for v in voices(q[1], q[2] or 'active')]
            if q[4]:
                if q[5] == 'dual':
                    if not any(k[:3] + 'd' in T for k in want): return None      # no dual in this table: not compared
                    return C, [w + 'd' + str(int(q[4]) - 1) for w in want]
                want = [w + str(int(q[4]) - 1 + 3 * (q[5] == 'plural')) for w in want]
            return C, want
        if not m or 'participle' in parse: return None
        i = CASES.index(m[1]) + 5 * (m[2] == 'plural')
        if parse.startswith('noun'):
            T = t.n.get(lemma)
            if not T: return None
            if T[1] == 'indecl': return {}, None      # one form for all cases: nothing to compare
            C = {f'{CASES[j % 5][:3]}.{"sp"[j // 5]}': x for j, x in enumerate(T[3].split('|'))}
            if len(T) > 5: C.update({f'dual{j}': x for j, x in enumerate(T[5].split('|'))})
            return C, [f'{CASES[i % 5][:3]}.{"sp"[i // 5]}'] if m[2] != 'dual' else ['dual0', 'dual1']
        T = t.a.get(lemma) or t.p.get(lemma)
        k = T[6] if T and lemma in t.p else 0; dual = T[7] if T and len(T) > 7 else None      # a pronoun: 0 three genders, 1 masculine-feminine and neuter, 2 no gender (tools/nominal_tables.py)
        num = parse.startswith('numeral') and isinstance(T, list)      # δύο, ἄμφω: one form for all genders; τρεῖς, τέτταρες: a card may name no gender
        if num or T and lemma not in t.p and T[6] == 2: k = T[6] if T[6] == 2 else k
        if not T or m[2] == 'dual' and not dual or not m[3] and lemma not in t.p and not num and k != 2: return None
        g = ['masculine', 'feminine', 'neuter'].index(m[3]) if m[3] else None; C = {}
        for h in range(3):
            for j, x in enumerate((T[h] or '').split('|')): C[f'{"mfn"[h]}.{CASES[j % 5][:3]}.{"sp"[j // 5]}'] = x
            for j, x in enumerate(dual[h].split('|') if dual else ()): C[f'{"mfn"[h]}.dual{j}'] = x
        G = 'm' if k == 2 else ('n' if g == 2 else 'm' if g is not None else 'mn') if k == 1 else 'mfn' if g is None else 'mfn'[g]      # a card without a gender (common): any cell of its case
        return C, [f'{x}.dual{int(m[1] in ("genitive", "dative"))}' if m[2] == 'dual' else f'{x}.{CASES[i % 5][:3]}.{"sp"[i // 5]}' for x in G]
def check(text, T):
    d = J(text + '.json'); at = {}
    for p in d['pages']:
        for s in p[1]:
            for i in range(s[2][0], s[2][1] + 1): at[i] = f'{p[0]}.{s[0]}'
    n = 0; out = []
    for i, w in enumerate(d['W']):
        if w[1] is None or w[2] is None: continue
        L, P = d['L'][w[1]], d['P'][w[2]][0]
        if not re.match(r'(noun|adjective|verb|\w+ pronoun|pronoun|numeral)\b', P) or not re.search('nominative|genitive|dative|accusative|vocative|person|infinitive', P) or 'participle' in P: continue
        if '(comparative)' in P or '(superlative)' in P: k = 'DEGREE'; out.append((text, at.get(i + 1, '?'), i, w[0], L[0], P, k, '')); continue
        c = T.cells(L[0], P)
        if c is None: out.append((text, at.get(i + 1, at.get(i, '?')), i, w[0], L[0], P, 'NOTABLE', '')); continue
        n += 1; C, want = c
        if want is None: continue
        if any(same(w[0], C.get(k, ''), k) or L[0] in ENCL and unaccented(w[0], C.get(k, ''), k) for k in want): continue
        hit = [k for k, x in C.items() if x and same(w[0], x, k)]
        out.append((text, at.get(i + 1, '?'), i, w[0], L[0], P, 'CELL' if hit else 'ABSENT', ' '.join(hit[:8]) or 'cell has: ' + ' / '.join(C.get(k, '') for k in want)))
    return n, out
if __name__ == '__main__':
    a = sys.argv[1:]; f = a.pop(a.index('--tsv') + 1) if '--tsv' in a else None; a = [x for x in a if x != '--tsv']; T = Tables(); out = []; n = 0
    for t in a: k, o = check(t, T); n += k; out += o
    if f: open(f, 'w', encoding='utf8').write('\n'.join('\t'.join(map(str, r)) for r in out) + '\n')
    c = {k: sum(r[6] == k for r in out) for k in ('CELL', 'ABSENT', 'NOTABLE', 'DEGREE')}; print(f'{n} words compared with their table;', c); sys.exit(bool(c['CELL'] + c['ABSENT']))
