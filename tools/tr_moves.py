#!/usr/bin/env python3
"""Translations against a reference commit: the words stay, only the cuts between sections move, and every move is logged.
usage: tr_moves.py REF [TEXT …]
For every translation of a text that is in both states:
1. the whole translation, read in the order of the Greek sections, is the same character for character (white space
   normalised) — words, their order, punctuation. A deliberate change of the words needs its line in tools/tr_typos.tsv
   (text, language, section, old, new …): the old translation with exactly these replacements must give the new one;
2. every cut that moved has its line in tools/tr_section_moves.tsv: text, language, `142b now starts «…» (…)` with the
   words the section starts with now.
A translation replaced as a whole by another text (the source itself was wrong) is declared in tools/tr_replaced.tsv: text, language, sha256 of the whole
new text, the file it comes from, date, reason, number of the lines of tr_section_moves.tsv that belonged to the old text. It is accepted only if the
data have exactly that text and exactly the sections of that file; the cuts of the new text are read anew in stage A05.
A translation taken off the site for its rights stands in tools/tr_withdrawn.tsv; it must then be absent from data/ and its source file from tools/.
Exit 1 if anything else changed. Used by tools/semdiff.py --strict (publish.sh)."""
import hashlib, json, os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tr_check import sections
norm = lambda s: ' '.join(str(s).split())
def read(f): p = os.path.join(R, f); return [l.rstrip('\n').split('\t') for l in open(p, encoding='utf8') if l.strip() and l[0] != '#'] if os.path.exists(p) else []
def order(d, T): return sections(d, T) or list(T)
def text(ks, T): return re.sub(r'—\s', '—', ' '.join(x for x in (norm(T[k]) for k in ks if k in T) if x))       # a cut after a dash puts a space there
def starts(ks, T):
    """section → number of characters before it (white space left out: a cut may fall at a dash)"""
    o, n = {}, 0
    for k in ks:
        o[k] = n; n += len(re.sub(r'\s', '', T.get(k, '')))
    return o
def replaced(t, lang, new, rows=None):
    """the line of tr_replaced.tsv whose text is exactly the one in the data (whole text by its hash, sections by its source file)"""
    T = new['tr'].get(lang) or {}; f = lambda r: json.load(open(os.path.join(R, r[3]), encoding='utf8'))
    return next((r for r in (read('tools/tr_replaced.tsv') if rows is None else rows) if len(r) > 6 and r[:2] == [t, lang] and hashlib.sha256(text(order(new, T), T).encode('utf8')).hexdigest() == r[2] and f(r) == T), None)
def withdrawn(t, lang): return next((r for r in read('tools/tr_withdrawn.tsv') if len(r) > 5 and r[:2] == [t, lang]), None)
def compare(t, lang, old, new):
    """(problems, moved sections, sha256 of the old whole text with the logged changes of words, sha256 of the new one, number of those changes)"""
    A, B = old['tr'].get(lang) or {}, new['tr'].get(lang) or {}; bad = []
    added = {f'{p[0]}.{s[0]}' for p in new['pages'] for s in p[1]} - {f'{p[0]}.{s[0]}' for p in old['pages'] for s in p[1]}; B = {k: x for k, x in B.items() if k not in added or k in A}      # sections put into the Greek itself bring their translation (key_check.py has their line)
    if set(A) != set(B): bad.append(f'sections added or removed: {sorted(set(A) ^ set(B))[:6]}')
    if replaced(t, lang, new): return bad, [], *(hashlib.sha256(text(order(d, T), T).encode('utf8')).hexdigest() for d, T in ((old, A), (new, B))), 0
    ka, kb = order(old, A), order(new, B); a, b = dict(A), dict(B); fixes = 0
    for r in read('tools/tr_typos.tsv'):       # deliberate changes of the words, each at its own place
        if len(r) < 5 or r[0] != t or r[1] != lang or r[2] not in b: continue
        o, n = norm(r[3]), norm(r[4]); at = [k for k in ka if o and o in norm(a[k])]        # the section may have been cut elsewhere before: there must be one such place in the whole text
        if len(at) != 1 or norm(a[at[0]]).count(o) != 1 or norm(b[r[2]]).count(o) > (norm(b[r[2]]).count(n) * n.count(o) if n else 0) or not (at[0] == r[2] or n and n in norm(b[r[2]])): continue
        if o in n and norm(a[at[0]]).count(n) >= norm(b[r[2]]).count(n): continue        # words were only added and the published text has them already: an old line, not to be applied twice
        a[at[0]] = norm(norm(a[at[0]]).replace(o, n)); fixes += 1
    ta, tb = text(ka, a), text(kb, b); h = lambda s: hashlib.sha256(s.encode('utf8')).hexdigest()
    if ta != tb:
        i = next((i for i, (p, q) in enumerate(zip(ta, tb)) if p != q), min(len(ta), len(tb))); bad.append(f'the words changed: «{ta[max(0, i - 25):i + 25]}» → «{tb[max(0, i - 25):i + 25]}»')
        return bad, [], h(ta), h(tb), fixes
    sa, sb = starts(ka, a), starts(kb, b); moved = [k for k in kb if sa.get(k) != sb[k]]; log = {}
    for r in read('tools/tr_section_moves.tsv'):
        m = re.match(r'(\S+) now starts «(.*)» \(', r[2]) if len(r) > 2 else None
        if m and r[0] == t and r[1] == lang: log.setdefault(m[1], []).append(norm(m[2]))
    for k in moved:
        if not any(x and norm(b[k]).startswith(x) for x in log.get(k, [])): bad.append(f'{k}: the cut moved without a line in tr_section_moves.tsv (it starts now «{norm(b[k])[:40]}»)')
    return bad, moved, h(ta), h(tb), fixes
def main():
    ref, only = sys.argv[1], sys.argv[2:]; fail = 0
    for f in sorted(os.listdir(os.path.join(R, 'data'))):
        t = f[:-5]
        if not f.endswith('.json') or only and t not in only: continue
        new = json.load(open(os.path.join(R, 'data', f), encoding='utf8'))
        if not isinstance(new, dict) or not new.get('tr') or 'pages' not in new: continue
        r = subprocess.run(['git', 'show', f'{ref}:data/{f}'], capture_output=True, cwd=R)
        if r.returncode: continue
        old = json.loads(r.stdout)
        for l in sorted(set(old['tr']) | set(new['tr'])):
            if old['tr'].get(l) == new['tr'].get(l) or not old['tr'].get(l): continue
            if not new['tr'].get(l) and withdrawn(t, l): print(f'{t} {l}: withdrawn (tools/tr_withdrawn.tsv)'); continue
            bad, mv, h1, h2, fx = compare(t, l, old, new); fail += len(bad); w = text(order(new, new['tr'][l]), new['tr'][l])
            print(f'{t} {l}: {len(w.split())} words, {len(w)} characters; sha256 before {h1[:16]} after {h2[:16]} {"DIFFERENT" if h1 != h2 else f"identical except {fx} change(s) of words logged in tr_typos.tsv" if fx else "IDENTICAL"}; cuts moved {len(mv)}')
            for x in bad[:20]: print('  FAIL', x)
    print('translations against', ref, 'FAIL:', fail); return 1 if fail else 0
if __name__ == '__main__': sys.exit(main())
