#!/usr/bin/env python3
"""What became of each proposal of a reader of cards.

  python3 tools/proposals.py table SUFFIX READERS [--write FILE]   e.g. table 2812 N: the proposals of the readers N…-2812
  python3 tools/proposals.py compare SUFFIX READERS FILE           the table kept in FILE against today: it is dated and never rewritten; a result that changed since stands in tools/stages/proposals_later.tsv with its reason
  python3 tools/proposals.py alts [--write FILE]                   every alternative (ALT) in the kept answers that nobody judged

card_read.py asks the third readers about corrections and questions, not about ALT: an alternative does not change the card. So an ALT left no trace. Here each proposal gets one result, worked out from the
kept answers and from the cards as they are now, never typed in:
  entered                        the value proposed stands in the data
  entered in another form        a later reader corrected the proposal, and that value stands
  confirmed by another reading   it stands, and no question had been made of it: another reader came to it independently
  refused                        a later reader of the same target kept the card; his reason is given
  admissible alternative         judged in tools/stages/card_alts.tsv
  put off                        tools/stages/card_deferred.tsv
  open                           none of these
"""
import sys, os, glob, json, functools, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import card_read as c, stages as s
EV = os.path.join(s.SD, 'evidence'); RESULTS = ('entered', 'entered in another form', 'confirmed by another reading', 'refused', 'admissible alternative', 'put off', 'open')
def label(m, q):
    x = m['S'][q['k']]
    if 'word' in q: return c.word(x, q['word']) + ': ' + ', '.join(f'{c.FIELDS[j]} {q["was"][j] or "none"} → {q["new"][j] or "none"}' for j in range(1, 5) if q['new'][j] != q['was'][j])
    if 'mark+' in q: return f'mark+ {q["mark+"][0]}: ' + ' '.join(c.word(x, i) for i in q['mark+'][1])
    if 'mark' in q: return 'without ' + c.show_mark(x, q['mark']).strip()
    return str(q.get('text', '')).replace('\t', ' ')
def answers(pattern):
    """(path, reader, sheet, judged) of the kept answers of third readers"""
    for f in sorted(glob.glob(os.path.join(EV, '*', 'cards_answers', pattern))):
        k = c.kept(f[:-8])
        if k: yield f, f.split('.third.')[1].split('.')[0] if '.third.' in f else os.path.basename(f), *k
@functools.lru_cache(None)
def now(t): return c.state(c.load(t))
def stands(t, q):
    """does the text have now what the proposal wanted?"""
    x = now(t)[q['k']]
    if 'word' in q: return all(c.nfc(x['cards'][q['word']][j]) == c.nfc(q['new'][j]) for j in range(1, 5) if q['new'][j] != q['was'][j])
    if 'mark+' in q: return any(m[1] == q['mark+'][0] and set(q['mark+'][1]) <= {m[0], *m[2], *m[3]} for m in x['marks'])        # the reader names the words, not always all of them
    return 'mark' in q and q['mark'] not in x['marks']
def table(suffix, first):
    P, Q, G = [], collections.defaultdict(list), []
    for f, who, m, j in answers(f'*.third.*-{suffix}*.ans.tsv'):
        t = m['text']
        if who.startswith(first): P += [(t, q, who, m) for q in j['props']]; continue
        rows = {r.split('\t')[0]: (r.split('\t') + ['', ''])[1:3] for r in open(f, encoding='utf8').read().split('\n') if r}; own = [q for q in j['props']]
        for F, g in m['flags'].items():
            G.append((t, g[0], who, F, {str(tuple(z[0])) for z in (g[4] if len(g) > 4 else [])}, g[3] if len(g) > 3 else '', *rows.get(F, ['?', ''])))
            for z in (g[4] if len(g) > 4 else []): Q[t, g[0], str(tuple(z[0]))].append((who, F, *rows.get(F, ['?', ''])))
        for q in own:
            for z, _ in c.targets(q): Q[t, q['k'], str(tuple(z))].append((who, 'own line', 'FIX', q['why']))
    off = {tuple(r[:3]) for r in s.rows(os.path.join(s.SD, 'card_deferred.tsv'), '\t')}; alt = {tuple(r[:3]): r[3:] for r in s.rows(os.path.join(s.SD, 'card_alts.tsv'), '\t')}; out = []
    for t, q, who, m in P:
        x = m['S'][q['k']]; w = c.word(x, q['word'] if 'word' in q else q['mark'][0] if 'mark' in q else q['mark+'][1][0]); key = (t, q['k'], w)
        A = list(dict.fromkeys(a for z, _ in c.targets(q) for a in Q.get((t, q['k'], str(tuple(z))), []))); asked = [a for a in A if a[1] != 'own line']; ok = [a for a in A if a[2] == 'OK']
        if key in off: r = 'put off', 'tools/stages/card_deferred.tsv'
        elif key in alt: r = alt[key][0], alt[key][1] + ': ' + alt[key][2]
        elif q['verdict'] == 'ALT': r = 'open', 'an alternative nobody judged'
        elif stands(t, q): r = ('entered' if asked else 'confirmed by another reading' if A else 'entered'), '; '.join(f'{a[0]} {a[1]} {a[2]}' for a in A) or 'the word of this third reader, entered without a further question'
        elif ok and not any(a[2] == 'FIX' for a in A[A.index(ok[-1]) + 1:]): r = 'refused', f'{ok[-1][0]} {ok[-1][1]}: {ok[-1][3]}'
        elif any(a[2] == 'FIX' for a in A): r = 'entered in another form', '; '.join(f'{a[0]} {a[1]} {a[2]}: {a[3]}' for a in A)
        else: r = 'open', 'no later answer'
        out.append((t, q['k'], label(m, q), q['verdict'], who, ', '.join(f'{a[0]} {a[1]}' for a in asked) or '-', *r, q['why']))
    seen = {(t, q['k'], str(tuple(z))) for t, q, _, _ in P for z, _ in c.targets(q)}
    return out, [(t, k, what, who, F, ans, why, 'proposed by a reader of this series' if any((t, k, z) in seen for z in T) else 'older proposal') for t, k, who, F, T, what, ans, why in G]
def changed(old, new, later):
    """what is wrong between the results kept [(text, section, proposal, result)], those of today, and the changes declared [text, section, proposal, was, now, reason]"""
    o, n = {x[:3]: x[3] for x in old}, {x[:3]: x[3] for x in new}; L = {tuple(r[:3]): r[3:] for r in later}; e = [f'in one table only: {x}' for x in set(o) ^ set(n)]
    for k in set(o) & set(n):
        if n[k] == 'open': e.append(f'open: {k}')
        if o[k] != n[k] and (len(L.get(k, [])) != 3 or L[k][:2] != [o[k], n[k]] or not L[k][2].strip()): e.append(f'changed and not declared: {k}: {o[k]} → {n[k]}')
    return e + [f'declared, but not so: {k}' for k in L if k not in o or n.get(k) == o[k]]
def alts():
    have = {tuple(r[:3]) for r in s.rows(os.path.join(s.SD, 'card_alts.tsv'), '\t')}; out = {}
    for f, who, m, j in answers('*.ans.tsv'):
        for q in j['props']:
            if q['verdict'] != 'ALT' or 'word' not in q: continue
            t, k = m['text'], q['k']; x = now(t).get(k); w = c.word(m['S'][k], q['word'])
            if not x or q['word'] >= len(x['cards']) or x['cards'][q['word']][0] != q['new'][0] or (t, k, w) in have or stands(t, q): continue
            out.setdefault((t, k, label(m, q)), q['why'])
    return [(*a, b) for a, b in out.items()]
def main():
    a = sys.argv[1:]; w = a[a.index('--write') + 1] if '--write' in a else None
    if a[:1] == ['table']: rows, asked = table(a[1], a[2]); head = '# text\tsection\tproposal\tverdict\treader\tquestions made of it\tresult\tby what\tthe reader\'s reason'; count = collections.Counter(r[6] for r in rows)
    elif a[:1] == ['compare'] and len(a) == 4:
        c1 = lambda y: ' '.join(str(y).split()); old = [(r[0], r[1], r[2], r[6]) for r in s.rows(a[3], '\t') if not r[0].startswith('? ')]; new = [(c1(r[0]), c1(r[1]), c1(r[2]), r[6]) for r in table(a[1], a[2])[0]]
        e = changed(old, new, s.rows(os.path.join(s.SD, 'proposals_later.tsv'), '\t')); [print('FAIL', x) for x in e]; print(f'compare: {len(old)} proposals kept, {len(new)} today; FAIL: {len(e)}'); return bool(e)
    elif a[:1] == ['alts']: rows = alts(); head = '# text\tsection\talternative\treason'; count = {}
    else: sys.exit(__doc__)
    if w: open(w, 'w', encoding='utf8').write(f'# written by tools/proposals.py {" ".join(a[:3] if a[0] == "table" else a[:1])}; all readers are AI\n{head}\n' + ''.join('\t'.join(' '.join(str(y).split()) for y in r) + '\n' for r in rows) + ('' if a[0] != 'table' else '#\n# the questions, one by one: text\tsection\tquestion\treader\tno.\tanswer\treason\twhere it came from\n' + ''.join('? ' + '\t'.join(' '.join(str(y).split()) for y in r) + '\n' for r in asked)))
    elif a[0] == 'table': [print('\t'.join(map(str, r))) for r in rows if r[6] != 'entered']
    print(f'{a[0]}: {len(rows)}; ' + ', '.join(f'{k}: {v}' for k, v in sorted(count.items())) + (f'; questions: {len(asked)}, of older proposals: {sum(r[7] == "older proposal" for r in asked)}' if a[0] == 'table' else ''))
    if count.get('open'): return 1
if __name__ == '__main__': sys.exit(main())
