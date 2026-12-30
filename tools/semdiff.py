#!/usr/bin/env python3
"""What building one text changed in the others: every data file against a reference commit, by meaning, not by bytes.
usage: semdiff.py REF [--work NEW_TEXT …] [--strict] [--report FILE]
Texts: token forms, lemma + part of speech, heading, analysis, meanings (en ru ka) of every token; section text, numbers and
borders; every translation; sentence members, syntax marks, preposition marks, idioms; source and review status. The other
analyses of the same form (AF, AP, PG, AC) are derived from the tables of all texts: they are counted apart.
Shared files: tables of nouns, adjectives, pronouns, verbs, government, meanings of the lexicon: entries removed or altered.
--strict: exit 1 if a published text changed in anything but the derived analyses and the change is not allowed. For the words
of a text that is decided word by word in tools/key_check.py (token_changes.tsv: this word, this field, this old and new
value; the Greek by its correction lines); a translation may only have its cuts moved, each logged, or a change of words
logged in tr_typos.tsv (tools/tr_moves.py); shared entries in tools/stages/changes.tsv (file or lexicon|entry|reason|date)."""
import collections, glob, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import key_check as K, tr_moves as M_
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# compared word by word in tools/key_check.py; a change needs its own line in token_changes.tsv (word, field, old value, new value)
KEYED = {'word forms', 'lemma, part of speech, heading', 'analysis', 'meanings', 'section text and borders', 'syntax marks', 'preposition marks', 'sentence members', 'idioms', 'source and review status', 'textual notes'}
DERIVED = {'other analyses'}      # and data/ptco, data/lexex: examples picked anew from all texts
def git(ref, f):
    r = subprocess.run(['git', 'show', f'{ref}:{f}'], capture_output=True, cwd=R); return json.loads(r.stdout) if r.returncode == 0 else None
def is_text(d): return isinstance(d, dict) and 'W' in d and 'L' in d and 'P' in d and 'pages' in d
def view(d):
    """the text as a reader sees it, independent of how lemmas and analyses are numbered in the file"""
    W, L, P = d['W'], d['L'], d['P']; v = {}
    lem = lambda w: L[w[1]] if w[1] is not None else ['', '', '', '', '', 0, '']
    v['word forms'] = [w[0] for w in W]
    v['lemma, part of speech, heading'] = [lem(w)[:3] for w in W]
    v['analysis'] = [P[w[2]] if w[2] is not None else None for w in W]
    v['meanings'] = [[lem(w)[3], lem(w)[4], (lem(w) + [''] * 7)[6], w[3:]] for w in W]
    v['section text and borders'] = [[pg[0], sc] for pg in d['pages'] for sc in pg[1]]
    for l, t in (d.get('tr') or {}).items(): v[f'translation {l}'] = t
    v['syntax marks'] = d.get('C'); v['aci with the subject left out'] = d.get('CP'); v['preposition marks'] = d.get('PC'); v['sentence members'] = d.get('R'); v['idioms'] = d.get('I')
    v['source and review status'] = [d.get('S'), d.get('Q')]
    v['other analyses'] = [d.get(k) for k in ('AF', 'AP', 'PG', 'AC')]
    v['other fields'] = {k: x for k, x in d.items() if k not in ('W', 'L', 'P', 'pages', 'tr', 'C', 'PC', 'R', 'I', 'S', 'Q', 'AF', 'AP', 'PG', 'AC', 'TN', 'TA', 'TX', 'AR', 'CP', 'GC')}; v['genitives of comparison'] = d.get('GC'); v['textual notes'] = d.get('TN'); v['sections translated by an AI'] = d.get('TA'); v['notes under a translation'] = d.get('TX')
    return v
def count(a, b):
    if isinstance(a, dict) and isinstance(b, dict): return sum(a.get(k) != b.get(k) for k in set(a) | set(b))
    if isinstance(a, (list, str)) and isinstance(b, type(a)) and len(a) == len(b): return sum(x != y for x, y in zip(a, b))
    return -1        # another length: everything after the first difference may have moved
def compare(old, new):
    a, b = view(old), view(new); return {k: count(a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)}
def only_new(a, b, k):
    """a translation that differs only by the sections put into the Greek (their line is checked by key_check.py)"""
    if not k.startswith('translation '): return False
    x, y = ((d.get('tr') or {}).get(k.split()[1]) or {} for d in (a, b)); had = {f'{p[0]}.{s[0]}' for p in a['pages'] for s in p[1]}; has = {f'{p[0]}.{s[0]}' for p in b['pages'] for s in p[1]}
    return all(q in has - had for q in set(x) | set(y) if x.get(q) != y.get(q))
LEDGERS = ('tools/tr_section_moves.tsv', 'tools/stages/completed.tsv', 'tools/stages/human_signoff.tsv', 'tools/stages/restored_signs.tsv', 'tools/stages/restored_signs_marchant.tsv', 'tools/stages/restored_signs_marchant_2_4.tsv')
def logged(root=None):
    """logged corrections that are not in the data any more. A merge that falls back to the state of main looks like "no change" to every
    comparison with main; the logs still say what the data must be: the last move of a cut, and the corrected Greek (or what a later line made of it)"""
    D, out = {}, []; root = root or R
    def data(t):
        if t not in D: f = os.path.join(root, 'data', t + '.json'); D[t] = json.load(open(f, encoding='utf8')) if os.path.exists(f) else None
        return D[t]
    read = lambda f: [l.rstrip('\n') for l in open(os.path.join(root, f), encoding='utf8') if l.strip() and l[0] != '#'] if os.path.exists(os.path.join(root, f)) else []
    gone = {tuple(r[:2]): int(r[6]) for r in (l.split('\t') for l in read('tools/tr_replaced.tsv')) if len(r) > 6}      # moves of a translation that was replaced as a whole: its first N lines are history
    last = {}
    for l in read('tools/tr_section_moves.tsv'):
        r = l.split('\t'); m = len(r) > 2 and re.match(r'(\S+) now starts «(.*?)» \(', r[2])
        if len(r) > 2 and gone.get((r[0], r[1]), 0) > 0: gone[r[0], r[1]] -= 1; continue
        if m: last[r[0], r[1], m[1]] = m[2].strip()
    typo = {}
    for r in (l.split('\t') for l in read('tools/tr_typos.tsv')):
        if len(r) > 4: typo.setdefault((r[0], r[1], r[2]), []).append((r[3], r[4]))
    for (t, l, k), v in last.items():
        s = (((data(t) or {}).get('tr') or {}).get(l) or {}).get(k)
        if s is None: continue
        s = re.sub(r'\s+', ' ', s.strip()); was = s
        for x in reversed(typo.get((t, l, k), [])): was = was.replace(x[1], x[0], 1)             # the move was logged before the word was corrected
        if not s.startswith(v) and not was.startswith(v): out.append((t, f'translation {l}', f'{k} does not start «{v}» as logged in tr_section_moves.tsv'))
    C = [r for r in (l.split('|') for l in read('tools/text_corrections.tsv')) if len(r) > 3]
    for i, r in enumerate(C):
        d = data(r[0]); g = next((x[1] for p in d['pages'] for x in p[1] if f'{p[0]}.{x[0]}' == r[1]), None) if d else None
        if g is not None and r[3] not in g and not any(q[:2] == r[:2] and (q[2] in r[3] or r[3] in q[2]) for q in C[i + 1:]): out.append((r[0], 'Greek text', f'{r[1]}: «{r[3]}» (text_corrections.tsv) is not in the text'))
    return out
def ledgers(ref):
    """lines of the logs that only grow which stood there at REF and are gone"""
    out = []
    for f in LEDGERS:
        r = subprocess.run(['git', 'show', f'{ref}:{f}'], capture_output=True, text=True, cwd=R); p = os.path.join(R, f)
        now = set(open(p, encoding='utf8').read().split('\n')) if os.path.exists(p) else set()
        out += [(os.path.basename(f), 'line removed', l[:90]) for l in (r.stdout.split('\n') if r.returncode == 0 else []) if l.strip() and l[0] != '#' and l not in now]
    return out
def main():
    a = sys.argv[1:]; ref = a[0]; strict = '--strict' in a; work = set(); rep = None
    if '--work' in a: work = {x for x in a[a.index('--work') + 1:] if not x.startswith('--')}
    if '--report' in a: rep = a[a.index('--report') + 1]; work.discard(rep)
    if subprocess.run(['git', 'rev-parse', '-q', '--verify', ref + '^{commit}'], capture_output=True, cwd=R).returncode: sys.exit(f'no commit {ref}')
    dec = set(); p = os.path.join(R, 'tools/stages/changes.tsv')
    if os.path.exists(p): dec = {tuple(l.split('|')[:2]) for l in open(p, encoding='utf8') if l.strip() and not l.startswith('#')}
    out, bad, n, tok, same = [], [], 0, 0, 0; ctx = None
    names = {os.path.relpath(f, R) for f in glob.glob(os.path.join(R, 'data/*.json')) + glob.glob(os.path.join(R, 'data/verbs/*.json'))}
    names |= set(subprocess.run(['git', 'ls-tree', '-r', '--name-only', ref, 'data'], capture_output=True, text=True, cwd=R).stdout.split('\n'))
    lex = [0, 0, 0]
    for f in sorted(x for x in names if x.endswith('.json') and (x.count('/') == 1 or x.startswith('data/verbs/'))):
        old = git(ref, f); new = json.load(open(os.path.join(R, f), encoding='utf8')) if os.path.exists(os.path.join(R, f)) else None
        t = os.path.basename(f)[:-5]
        if old is None: out.append((t, 'new file', '')); continue
        if new is None: out.append((t, 'FILE REMOVED', '')); bad.append((t, 'file removed')); continue
        if is_text(old) or is_text(new):
            n += 1; tok += len(new['W']); r = compare(old, new)
            for k, c in r.items():
                out.append((t, k, 'length differs' if c < 0 else c))
                if t in work or k not in DERIVED and only_new(old, new, k): continue
                if k.startswith('translation '):       # the words the same, every moved cut logged (tools/tr_moves.py)
                    l = k.split(' ', 1)[1]; had, has = bool((old.get('tr') or {}).get(l)), bool((new.get('tr') or {}).get(l))
                    bad += [(t, k, x) for x in (M_.compare(t, l, old, new)[0] if had and has else ([] if M_.withdrawn(t, l) else ['translation removed']) if had else ['new translation'])]
                elif k == 'notes under a translation':     # declared in tools/tr_notes.tsv
                    from provenance_tables import under
                    if (new.get('TX') or {}) != under(t): bad.append((t, k))
                elif k == 'sections translated by an AI':      # declared one by one in tools/tr_added.tsv
                    from provenance_tables import added
                    if (new.get('TA') or {}) != added(t): bad.append((t, k))
                elif k == 'genitives of comparison':     # declared one by one in tools/gen_comp.tsv
                    from provenance_tables import comparison
                    if (new.get('GC') or {}) != comparison(t, new): bad.append((t, k))
                elif k == 'aci with the subject left out':     # made from the register, tools/infinitives.tsv
                    import infinitives as I_
                    if (new.get('CP') or []) != I_.understood(I_.lines(), new, t): bad.append((t, k))
                elif k not in DERIVED and k not in KEYED: bad.append((t, k))
            if t not in work and set(r) - {'other analyses'} | {k for k in r if k == 'other analyses' and old.get('AC') != new.get('AC')}:
                ctx = ctx or K.Ctx(ref); q = K.compare(t, old, new, ctx); bad += [(t, *x[1:]) for x in q['bad']]     # word by word: token_changes.tsv
            if not set(r) - DERIVED: same += 1
        elif f == 'data/lexicon.json':
            A = {(h[0], h[2]): h[1:7] for h in old['h']}; B = {(h[0], h[2]): h[1:7] for h in new['h']}
            M = lambda h: (h[0], h[2], h[3], h[-1] if isinstance(h[-1], str) else '')
            lost = [k for k in A if k not in B]; ch = [k for k in A if k in B and M(A[k]) != M(B[k])]
            out.append(('lexicon', 'headwords', f'{len(B) - len(A):+d}; removed {len(lost)}; heading or meanings changed {len(ch)}: ' + ', '.join(k[0] for k in (lost + ch)[:12])))
            for k in lost + ch:
                if ('lexicon', k[0]) not in dec: bad.append(('lexicon', k[0]))
        elif isinstance(old, dict) and old != new:
            if t in ('nouns', 'adjs', 'prons'):      # what is found of a form (plain, grey) is no change of the form: tools/noun_evidence.py and adj_evidence.py, pron_evidence.py --check answer for the marks; here only what a reader learns to decline
                form = (lambda v: [*v[:4], v[5] if len(v) > 5 else ''] if isinstance(v, list) else v) if t == 'nouns' else lambda v: [*v[:3], v[6], (v[7] or 0) if len(v) > 7 else 0, (v[9] or 0) if len(v) > 9 else 0] if isinstance(v, list) and len(v) > 6 else v
                m_ = sum(k in new and old[k] != new[k] and form(old[k]) == form(new[k]) for k in old); out.append((t, 'only the marks plain/grey', m_)); old = {k: form(v) for k, v in old.items()}; new = {k: form(v) for k, v in new.items()}
            verb = f.startswith('data/verbs/'); strip = lambda v: {k: x for k, x in v.items() if k[-1] not in '~!'} if verb and isinstance(v, dict) else v
            lost = [k for k in old if k not in new]; ch = [k for k in old if k in new and strip(old[k]) != strip(new[k])]; add = [k for k in new if k not in old]
            out.append(('verbs/' + t if verb else t, 'entries', f'added {len(add)}, altered {len(ch)}, removed {len(lost)}' + (': ' + ', '.join((lost + ch)[:10]) if lost + ch else '') + ('; added: ' + ', '.join(add[:12]) if add else '')))
            for k in lost + ch:
                if (t, k) not in dec and t not in ('ptco', 'lexex'): bad.append((t, k))
        elif old != new: out.append((t, 'changed', ''))
    bad += logged() + ledgers(ref)
    head = f'{n} published texts, {tok} words compared with {ref}: {same} have the same text, cards, translations, syntax and status; undeclared changes: {len(bad)}'
    body = '\n'.join(' | '.join(map(str, x)) for x in out)
    if rep: open(rep, 'w', encoding='utf8').write(head + '\n' + body + '\n')
    print(body); print(head)
    for b in bad[:40]: print('  UNDECLARED', *b)
    return 1 if strict and bad else 0
if __name__ == '__main__': sys.exit(main())
