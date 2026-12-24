#!/usr/bin/env python3
"""Does everything in the published texts still belong to the same word, and is every difference one that was meant?
Compares the working copy with a commit. The words of the two states are aligned section by section (inserted words, repeated
forms and moved numbers are taken into account). A "tie" is one value of one field of one old word: form, lemma, analysis,
tense marks, sentence member, source, review status, preposition mark, syntax marks, idioms, reading in context, textual note,
and the decision in force for it in token_fixes, role_fixes, alt_context, hortative, text_notes. Every tie must be the same,
or its change must be allowed in tools/stages/token_changes.tsv FOR THIS WORD, THIS FIELD AND THIS OLD AND NEW VALUE:
   text|section|word|field|old|new|reason|date
   word = FORM#n, the n-th such form of the section in the NEW text; lemma:X or analysis:X for an entry shared by many words
The status r (read by AI) needs no line: provenance.py counts it from the kept answers, test_provenance.py proves it.
One line allows one change. A second change of the same kind in the same text is not covered by it. There is no line for a whole text.
The Greek of a section may differ only by the lines of text_corrections.tsv and critical_signs.tsv that are new since the
commit: they are applied to the old section and must give the new one letter by letter; inserted words must be those of the lines.
usage: key_check.py REF [--propose] [TEXT …]     --propose prints the missing lines with an empty reason (they are not valid
       until a reason is written)
exit 1 = a word lost, a word inserted without a line, or a change nobody allowed"""
import collections, copy, difflib, glob, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from token_select import number, token_hits, nfc
from insert_tokens import move_border
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ('token_fixes.tsv', 'role_fixes.tsv', 'alt_context.tsv', 'hortative.tsv', 'text_notes.tsv')
LEDGER = 'tools/stages/token_changes.tsv'
def old(ref, f):
    r = subprocess.run(['git', 'show', f'{ref}:{f}'], capture_output=True, cwd=ROOT); return r.stdout.decode('utf8') if r.returncode == 0 else ''
def now(f):
    p = os.path.join(ROOT, f); return open(p, encoding='utf8').read() if os.path.exists(p) else ''
def lines(txt): return [l for l in txt.split('\n') if l.strip() and not l.startswith('#')]
def esc(v): return ('' if v is None else v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)).replace('|', '¦').replace('\n', '⏎')

def inside(d, k, x, y):
    """[(form, stands in [ ] or ⟨ ⟩)] for the tokens x..y of section k"""
    txt = nfc(next(s[1] for p in d['pages'] if p[0] == k[0] for s in p[1] if s[0] == k[1])); cur = 0; out = []
    for w in d['W'][x - 1:y]:
        w = nfc(w[0]); i = txt.find(w, cur); cur = i + len(w) if i >= 0 else cur; h = txt[:max(i, 0)]
        out.append((w, h.count('[') + h.count('⟨') > h.count(']') + h.count('⟩')))
    return out
def secs(d): return {(p[0], s[0]): s for p in d['pages'] for s in p[1]}
def align(a, b):
    """{old token number: new token number}, [lost tokens]; tokens of a section are aligned within the section"""
    A, B, m, lost = secs(a), secs(b), {}, []
    for k, s in A.items():
        x, y = s[2]
        if k not in B: lost += range(x - 1, y); continue
        u, v = B[k][2]; f, g = inside(a, k, x, y), inside(b, k, u, v)
        # a word in signs is not the same as one without; words that only got the sign are matched by form afterwards
        sm = [(0, 0, len(f))] if f == g else difflib.SequenceMatcher(None, f, g, autojunk=False).get_matching_blocks()
        i0 = j0 = 0
        for i, j, n in list(sm) + [(len(f), len(g), 0)]:
            if i > i0 and j > j0:
                for p, q, r in difflib.SequenceMatcher(None, [w for w, _ in f[i0:i]], [w for w, _ in g[j0:j]], autojunk=False).get_matching_blocks():
                    for z in range(r): m[x - 1 + i0 + p + z] = u - 1 + j0 + q + z
            if i - i0 == j - j0:                          # as many words as before: a corrected spelling (ἧι → ᾗ) is the same word
                for z in range(i - i0): m.setdefault(x - 1 + i0 + z, u - 1 + j0 + z)
            for z in range(n): m[x - 1 + i + z] = u - 1 + j + z
            i0, j0 = i + n, j + n
        # words put in their right place (Rouse 81.11): the text and the words of the section are the same, the new order spells
        # the text, the old one did not; each moved word is still compared tie by tie
        gone = [i for i in range(x - 1, y) if i not in m]; got = set(m.values()); free = [j for j in range(u - 1, v) if j not in got]
        spell = lambda d, p, q: ''.join(c for w in d['W'][p - 1:q] for c in nfc(w[0]).lower() if c.isalpha()); txt = ''.join(c for c in nfc(B[k][1]).lower() if c.isalpha())
        if gone and nfc(s[1]) == nfc(B[k][1]) and sorted(nfc(a['W'][i][0]) for i in gone) == sorted(nfc(b['W'][j][0]) for j in free) and spell(b, u, v) == txt != spell(a, x, y):
            for i in gone: j = next(j for j in free if nfc(b['W'][j][0]) == nfc(a['W'][i][0])); m[i] = j; free.remove(j)
        lost += [i for i in range(x - 1, y) if i not in m]
    return m, lost
def decisions(txt, t, d):
    out = {}
    for l in txt.split('\n'):
        c = l.split('|')
        if l.startswith('#') or len(c) < 3 or c[0] != t: continue
        for i in token_hits(d, c[1], c[2]): out[i] = '|'.join(c[3:])
    return out
def ties(d, txts, t, mp=None):
    """{field: {token: value as text}}; mp = old number -> new number (values that name other words are written in new numbers)"""
    f = (lambda i: mp.get(i, ('lost', i))) if mp is not None else (lambda i: i); W, L, P = d['W'], d['L'], d['P']; o = {}
    rel = lambda h, i: f'{f(i) - f(h):+d}' if isinstance(f(i), int) and isinstance(f(h), int) else 'lost'
    o['form'] = {f(i): nfc(w[0]) for i, w in enumerate(W)}
    o['lemma'] = {f(i): f'{nfc(L[w[1]][0])} ({L[w[1]][2]})' if w[1] is not None else '' for i, w in enumerate(W)}
    o['analysis'] = {f(i): P[w[2]][0] if w[2] is not None else '' for i, w in enumerate(W)}
    o['tense marks'] = {f(i): ' '.join(map(str, w[3:])).strip() for i, w in enumerate(W)}
    for n, k in (('sentence member', 'R'), ('source', 'S'), ('review status', 'Q')): o[n] = {f(i): c for i, c in enumerate(d.get(k) or '')}
    o['preposition mark'] = {f(int(i)): v if v else 'none' for i, v in (d.get('PC') or {}).items()}
    C = collections.defaultdict(list); I = collections.defaultdict(list)
    for c in d.get('C') or []: C[f(c[0])].append(f"{c[1]}({','.join(rel(c[0], i) for i in c[2])};{','.join(rel(c[0], i) for i in c[3])})")
    for x in d.get('I') or []: I[f(x[0][0])].append(f"{x[1]}({','.join(rel(x[0][0], i) for i in x[0])})")
    o['syntax marks'] = {i: ' '.join(sorted(v)) for i, v in C.items()}; o['idioms'] = {i: ' '.join(sorted(v)) for i, v in I.items()}
    for n, k in (('reading in context', 'AC'), ('textual note', 'TN')): o[n] = {f(int(i) - 1): esc(v) for i, v in (d.get(k) or {}).items()}
    for g in FILES: o[g] = {f(i): v or 'named' for i, v in decisions(txts[g], t, d).items()}
    return o
def entries(d):
    """what the words share: entries of lemmas and labels of analyses"""
    e = collections.defaultdict(list); used = {w[1] for w in d['W']}; up = {w[2] for w in d['W']}
    for i, l in enumerate(d['L']):
        if i in used: e['lemma:' + nfc(l[0])].append([l[1], l[2], l[3], l[4], (l + [''] * 7)[6]])
    for i, p in enumerate(d['P']):
        if i in up: e['analysis:' + p[0]].append(p[1:])
    return {k: esc(sorted(v, key=str)) for k, v in e.items()}

def replay(t, sec, txt, corr, signs):
    """the old section after the new lines of text_corrections.tsv and critical_signs.tsv; and the words these lines insert"""
    left = [c for c in corr if c[0] == t and c[1] == sec and not (len(c) > 7 and c[7].startswith('border: '))]; words = []; txt = nfc(txt); again = True
    while again:
        again = False
        for c in list(left):
            o, n = nfc(c[2]), nfc(c[3])
            if o in txt and not (o in n and n in txt):
                txt = txt.replace(o, n, 1); left.remove(c); again = True
                if len(c) > 7: words += re.sub(r'^(after \S+: |at the start: )', '', nfc(c[7])).split()
    for c in signs:
        if c[0] != t or c[1] != sec or not c[4].startswith('in our text') or c[2] not in ('deleted', 'added'): continue
        op, cl = '[]' if c[2] == 'deleted' else '⟨⟩'; w = nfc(c[3])
        if ' within ' in c[4]:
            form, n = number(c[4].split(' within ')[1]); ms = list(re.finditer(r'(?<![\w’])' + re.escape(form) + r'(?![\w’])', txt)); n = n or 1
            if form[:-len(w)] + op + w + cl not in txt and len(ms) >= n: m = ms[n - 1]; txt = txt[:m.start()] + form[:-len(w)] + op + w + cl + txt[m.end():]
            continue
        if op + w + cl in txt: continue
        prev, n = number(c[4].split('in our text after ')[1]) if ' after ' in c[4] else ('', 1); n = n or 1
        ms = list(re.finditer((r'(?<!\S)' + re.escape(prev) + r'\s+' if prev else r'^\s*') + '(' + re.escape(w) + r')(?![\w’])', txt))
        if len(ms) >= n: m = ms[n - 1]; txt = txt[:m.start(1)] + op + w + cl + txt[m.end(1):]
    return txt, words

class Ctx:
    """the files that belong to the two states"""
    def __init__(s, ref):
        s.old = {f: old(ref, 'tools/' + f) for f in FILES}; s.new = {f: now('tools/' + f) for f in FILES}
        had = {f: set(lines(old(ref, 'tools/' + f))) for f in ('text_corrections.tsv', 'critical_signs.tsv')}
        s.corr = [l.split('|') for l in lines(now('tools/text_corrections.tsv')) if l not in had['text_corrections.tsv']]
        s.signs = [c for c in (l.split('|') for l in lines(now('tools/critical_signs.tsv')) if l not in had['critical_signs.tsv']) if len(c) > 4]
        s.allow = {}; s.bad_lines = []; s.used = set()
        for l in lines(now(LEDGER)):
            c = l.split('|')
            if len(c) != 8 or not c[6].strip(): s.bad_lines.append(l[:90]); continue
            s.allow[tuple(c[:6])] = c[6]

def compare(t, a, b, ctx):
    """dict: words, same (unchanged ties), meant [..], bad [..] (as ledger tuples), inserted, lost"""
    for c in ctx.corr:                                        # a section border put where the print has it, by its own line
        if c[0] == t and len(c) > 7 and c[7].startswith('border: '): a = copy.deepcopy(a); move_border(a, c)
    m, lost = align(a, b); inv = set(m.values()); new = [i for i in range(len(b['W'])) if i not in inv]
    r = dict(words=len(a['W']), same=0, meant=[], bad=[], inserted=len(new), lost=len(lost), new=[b['W'][i][0] for i in new])
    where = {}
    for k, s in secs(b).items():
        n = collections.Counter()
        for i in range(s[2][0] - 1, s[2][1]): f = nfc(b['W'][i][0]); n[f] += 1; where[i] = (f'{k[0]}.{k[1]}', f'{f}#{n[f]}')
    def note(sec, word, field, o, v):
        key = (t, sec, word, field, esc(o), esc(v))
        if key in ctx.allow: ctx.used.add(key); r['meant'].append(key)
        else: r['bad'].append(key)
    A, B = secs(a), secs(b); byk = collections.defaultdict(list)
    for i in new: byk[where[i][0]].append(nfc(b['W'][i][0]))
    for i in lost: r['bad'].append((t, '?', nfc(a['W'][i][0]), 'word lost', '', ''))
    new_ = {'.'.join(map(str, k)): k for k in B if k not in A}; line = {c[1]: c for c in ctx.corr if c[0] == t and len(c) > 7 and c[7].startswith('new section before ')}
    for s_, k in new_.items():                                # a whole section put in: its own line, letter by letter, word by word
        if s_ in line and nfc(line[s_][3]) == nfc(B[k][1]) and nfc(line[s_][7]).split(': ', 1)[1].split() == byk.get(s_, []): r['new sections'] = r.get('new sections', 0) + 1
        else: r['bad'].append((t, s_, '-', 'new section without its line in text_corrections', '', ''))
    if list(A) != [k for k in B if k in A]: r['bad'].append((t, '-', '-', 'set or order of sections', '', ''))
    for k, s in A.items():
        if k not in B: continue
        sec = f'{k[0]}.{k[1]}'; txt, words = (nfc(s[1]), []) if nfc(s[1]) == nfc(B[k][1]) else replay(t, sec, s[1], ctx.corr, ctx.signs)
        if txt != nfc(B[k][1]): r['bad'].append((t, sec, '-', 'section text not explained by text_corrections/critical_signs', '', ''))
        if sorted(words) != sorted(byk.get(sec, [])): r['bad'].append((t, sec, '-', 'inserted words without a line in text_corrections', '', ' '.join(byk.get(sec, []))))
        if B[k][2][1] - B[k][2][0] - (s[2][1] - s[2][0]) != len(byk.get(sec, [])): r['bad'].append((t, sec, '-', 'borders of the section', '', ''))
    x, y = ties(a, ctx.old, t, m), ties(b, ctx.new, t); proved = {i for p, q in b.get('AR', []) for i in range(p - 1, q)}
    for f in x:
        for i in set(x[f]) | {j for j in y[f] if j in inv}:
            if not isinstance(i, int): continue
            o, v = x[f].get(i, ''), y[f].get(i, '')
            if o == v: r['same'] += bool(o)
            elif f == 'review status' and {o, v} == {'a', 'r'} and (v == 'a' or i in proved): r['derived'] = r.get('derived', 0) + 1      # not typed by anybody: counted from the answers of the readers (provenance.py; proof: test_provenance.py)
            else: note(*where[i], f, o, v)
    x, y = entries(a), entries(b)
    for e in x:
        if e in y and x[e] != y[e]: note('-', e, 'entry', x[e], y[e])
    return r

def main():
    a_ = sys.argv[1:]; ref = a_[0]; prop = '--propose' in a_; only = {x for x in a_[1:] if not x.startswith('--')}
    if subprocess.run(['git', 'rev-parse', '-q', '--verify', ref + '^{commit}'], capture_output=True, cwd=ROOT).returncode: sys.exit(f'no commit {ref}')
    ctx = Ctx(ref); T = collections.Counter(); meant, bad = [], []
    for f in sorted(glob.glob(os.path.join(ROOT, 'data/*.json'))):
        t = os.path.basename(f)[:-5]
        if only and t not in only: continue
        b = json.load(open(f, encoding='utf8'))
        if not isinstance(b, dict) or 'W' not in b or 'pages' not in b: continue
        s = old(ref, f'data/{t}.json')
        if not s: continue
        r = compare(t, json.loads(s), b, ctx); meant += r['meant']; bad += r['bad']
        for k in ('words', 'same', 'inserted', 'lost', 'derived'): T[k] += r.get(k, 0)
        if r['inserted'] and not prop: print(f"{t}: {r['words']} words, {r['inserted']} inserted: " + ' '.join(r['new'][:8]) + (' …' if len(r['new']) > 8 else ''))
    if prop:
        for x in sorted(bad): print('|'.join(x) + '||')
        return 1 if bad else 0
    for x in sorted(meant): print('  meant:', *x[:3], '|', x[3], '|', x[4][:60] or '(nothing)', '→', x[5][:60] or '(nothing)')
    for x in ctx.bad_lines: print('  LEDGER LINE NOT VALID (8 columns, a reason):', x)
    for x in sorted(bad)[:60]: print('  UNEXPLAINED', *x[:3], '|', x[3], '|', x[4][:80] or '(nothing)', '→', x[5][:80] or '(nothing)')
    print(f"compared with {ref}: old words {T['words']}; ties unchanged {T['same']}; changes meant {len(meant)}; changes unexplained {len(bad)}; words inserted {T['inserted']}; words lost {T['lost']}; read by AI, counted from the answers (a ↔ r) {T['derived']}")
    return 1 if bad or ctx.bad_lines else 0
if __name__ == '__main__': sys.exit(main())
