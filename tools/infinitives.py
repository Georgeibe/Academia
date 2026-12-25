#!/usr/bin/env python3
"""Register of the infinitives (tools/infinitives.tsv; so far Anabasis I-III): every infinitive of these texts has one line, so none can lack a mark unnoticed.
marks     what stands in data[...]['C'] on this word: aci, nci, an_inf, art_inf, hoste_inf, prin
function  S subject of an impersonal verb or expression (Smyth 1984-85, Goodwin 1879 §259) · C complement or object of a verb of will, power, effort, command (Smyth 1989-2000, Goodwin §260.1) ·
          O indirect discourse (Smyth 2016-22, Goodwin §260.2) · F purpose (Smyth 2008-10, Goodwin §265) · E with an adjective, adverb or noun (Smyth 2001-07, Goodwin §261) · A articular · R result · T with πρίν · B absolute (Smyth 2012) · · not asked
subject   acc its own, in the accusative · accp left out, an accusative predicate or participle shows it · nom personal construction · nomp a nominative predicate shows it · same that of the governing verb, understood ·
          obj / dat / gen a word of the governing clause · ctx another, from the context · gnr people in general · imp none: impersonal, or a clause or infinitive · - none
status    marked before · added (from this reading; the mark itself comes from tools/mark_fixes.tsv) · no mark (read, none of the six) · taken out (a mark that stood before was wrong; the drop line is in mark_fixes.tsv) · open (the Greek allows two
          readings; no mark was put)
Rules (EDITORIAL.md §15, rule 14): aci only with a subject of its own in the accusative; an accusative that is the object of the infinitive or of the governing verb makes none.
Evidence: the answers of all readers and the keys of the controls in tools/stages/infinitives_1/; report tools/stages/syntax_infinitives_1_2026-12-26.md.
usage: infinitives.py [--check]   problems, exit 1 · --stats   the numbers · --unmarked   list of the read infinitives without a mark"""
import collections, json, os, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); from token_select import one
F = os.path.join(R, 'tools', 'infinitives.tsv'); CODES = ('aci', 'nci', 'an_inf', 'art_inf', 'hoste_inf', 'prin'); ST = {'marked before', 'added', 'no mark', 'open', 'taken out'}
FU = dict(S='subject', C='complement or object of a verb', O='indirect discourse', F='purpose', E='with an adjective, adverb or noun', A='articular', R='result', T='πρίν', B='absolute'); SU = set('acc accp nom nomp same obj dat gen ctx gnr imp - ·'.split())
def lines(): return [l.rstrip('\n').split('\t') for l in open(F, encoding='utf8') if l.strip() and l[0] != '#']
def data(t): return json.load(open(os.path.join(R, 'data', t + '.json'), encoding='utf8'))
def sections(d): return {f'{p[0]}.{s[0]}': (s[2][0] - 1, s[2][1]) for p in d['pages'] for s in p[1]}
def problems(rows, texts):
    """[what is wrong]; rows: the lines, texts: {name: data} of the texts that must be complete"""
    bad, seen = [], collections.Counter()
    for r in rows:
        if len(r) != 12 or r[0] not in texts: bad.append(('line', r[:3])); continue
        d = texts[r[0]]; S = sections(d); W, P = d['W'], d['P']; par = lambda i: P[W[i][2]][0] if W[i][2] is not None else ''
        try: i = one(W, *S[r[1]], r[2])
        except (KeyError, ValueError) as e: bad.append(('no such word', r[:3], str(e))); continue
        seen[r[0], i] += 1; M = [c for c in d['C'] if c[0] == i and c[1] in CODES]; have = {c[1] for c in M}; say = set() if r[3] == '-' else set(r[3].split('+'))
        if 'infinitive' not in par(i): bad.append(('no infinitive', r[:3], par(i)))
        if say != have: bad.append(('the mark is not that of the text', r[:4], sorted(have)))
        if r[4] not in FU and r[4] != '·' or r[5] not in SU or r[7] not in ST: bad.append(('unknown code', r[:8])); continue
        if r[7] in ('marked before', 'added') and not say or r[7] in ('no mark', 'open', 'taken out') and say: bad.append(('status against mark', r[:8]))
        if r[7] not in ('marked before', 'taken out') and (r[4] == '·' or not r[8] or not r[9]): bad.append(('not read by two', r[:4]))
        if r[7] == 'open' and not r[11].startswith('open'): bad.append(('open without the two readings', r[:4]))
        if r[7] == 'added' and 'aci' in say and r[5] != 'acc': bad.append(('aci without a subject of its own', r[:6]))
        if r[7] == 'added' and 'nci' in say and (r[5] not in ('nom', 'nomp') or r[4] != 'O'): bad.append(('nci without the subject of the governing verb', r[:6]))
        if r[7] == 'no mark' and r[5] == 'acc': bad.append(('a subject in the accusative and no mark', r[:6]))
        if r[7] == 'added':
            for c in M:
                m = [par(j) for j in c[2]]; low = [unicodedata.normalize('NFC', W[j][0]).lower() for j in c[2]]
                if c[1] == 'aci' and not any('accusative' in p for p in m) or c[1] == 'nci' and any('nominative' not in p and 'infinitive' not in p and not p.startswith('numeral') for p in m) or c[1] == 'an_inf' and not set(low) & {'ἄν', 'ἂν'} \
                        or c[1] == 'art_inf' and not any(d['L'][W[j][1]][0] == 'ὁ' for j in c[2]): bad.append(('the words of the mark do not fit it', r[:4], low))
    for (t, i), n in seen.items():
        if n > 1: bad.append(('twice', t, texts[t]['W'][i][0]))
    for t, d in texts.items():
        for s, (a, b) in sections(d).items():
            for i in range(a, b):
                w = d['W'][i]
                if w[2] is not None and 'infinitive' in d['P'][w[2]][0] and (t, i) not in seen: bad.append(('an infinitive without a line', t, s, w[0]))
    return bad
def main():
    L = lines(); T = {t: data(t) for t in dict.fromkeys(r[0] for r in L)}; bad = problems(L, T); C = collections.Counter
    for b in bad[:20]: print('WRONG', *b)
    if '--stats' in sys.argv:
        for code in CODES: print(f'{code:10} {sum(code in r[3].split("+") for r in L):4}')
        print('status  ', dict(C(r[7] for r in L))); print('function', {k: (v, FU.get(k, 'not asked')) for k, v in C(r[4] for r in L).most_common()}); print('subject ', dict(C(r[5] for r in L).most_common()))
    if '--unmarked' in sys.argv: [print(*r[:7], sep='\t') for r in L if r[3] == '-']
    print(f'infinitives: {len(L)} in {len(T)} texts; {dict(C(r[7] for r in L))}; wrong: {len(bad)}'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main())
