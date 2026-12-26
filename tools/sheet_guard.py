#!/usr/bin/env python3
"""Is the Greek of a sheet for readers or auditors that of the site? A sheet is made by a program and then lies in a folder: a careless command can change it (Meno 91.3, 26 December 2026: λάβοι became μανία
in the sheet of an auditor, who then reported a fault in the text). Here every Greek word of a sheet is compared with data/TEXT.json, when the sheet is made, before it is given out, and when the answer comes back.
usage: sheet_guard.py [--text TEXT] SHEET.md…            exit 1 and one line for each difference
What is compared, by the headings "## TEXT.SECTION" or "## N. TEXT SECTION …": the text of the section must stand there whole and unchanged, words, accents and capitals; what stands before and after it
("before: …", "after: …") must be a passage of the same text; in a list line "- [id] FORM" the form must be the word that the id names, in "- FORM | mark: words ← word | …" every form must be a word of the section
or of FORM@SECTION. Notes and the answers of readers ("note:", "A:", "B:") are free. A sheet without a single heading, or a heading whose text or section does not exist, is an error, never "nothing to compare"."""
import functools, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import infinitives as inf
G = r"[Ͱ-Ͽἀ-῿̀-ͯ’ʼ]"; nfc = lambda s: unicodedata.normalize('NFC', s).replace('ʼ', '’')
letters = lambda s: ''.join(re.findall(G, nfc(s))).replace(';', '').replace('·', '')
HEAD = re.compile(r'^## (?:\d+\. )?(?:([a-z]+(?:-\d+)?)[. ])?(\d+\.\d+)\b')
@functools.lru_cache(None)
def text(t):
    d = inf.data(t); S = inf.sections(d); W = d['W']; P = {f'{q[0]}.{x[0]}': x[1] for q in d['pages'] for x in q[1]}
    return S, [nfc(w[0]) for w in W], {letters(''.join(w[0] for w in W)), letters(''.join(P.values()))}, {s: {letters(P[s]), letters(''.join(w[0] for w in W[a:b]))} for s, (a, b) in S.items() if s in P}
def forms(t, sec):
    S, W, _, _ = text(t); return set(W[slice(*S[sec])]) if sec in S else set()
def check(sheet, name='', of=None):
    """[what differs]; sheet: the words of the file; of: the text of headings that name the section alone"""
    bad = []; at = None; n = 0; seen = {}
    for k, l in enumerate(sheet.split('\n'), 1):
        no = lambda why, *x: bad.append((name, k, *(at or ()), why, *x)); m = HEAD.match(l)
        if l.startswith('#'):
            if m and (m.group(1) or of):
                at = m.group(1) or of, m.group(2); n += 1
                try: ok = at[1] in text(at[0])[3]
                except FileNotFoundError: ok = False
                if not ok: no('no such text or section'); at = None
                else: seen.setdefault((at, k), False); now = (at, k)
            elif l.startswith('## '): at = None; bad.append((name, k, 'a heading without text and section', l[:60]))
            continue
        if not at or not re.search(G, l): continue
        S, W, whole, own = text(at[0]); t = at[0]
        if re.match(r'\s*[AB]: |Question: ', l): continue   # the answers of two readers, a question
        if l.startswith('- ['):
            i = re.match(r'- \[([^\]]+)\] (\S+)', l)
            try: a, w = i.group(1).rsplit('.', 1); sec = a.split('.', 1)[1]; j = S[sec][0] + int(w); ok = int(w) > 0 and nfc(i.group(2)) == W[j - 1]   # the ids count from 1
            except (AttributeError, ValueError, KeyError, IndexError): ok = False
            if not ok: no('the form is not the word of the id', l[:60])
            continue
        if l.startswith('- '):
            own_, *rest = l[2:].split(' | note:')[0].split(' | '); near = forms(t, at[1])
            for x in [own_, *rest]:
                if x.startswith('cards '): x = re.sub(r'=[^,]*', '', x[6:])
                for w in re.findall(rf'({G}+)(?:#\d+)?(?:@(\d+\.\d+))?', nfc(x)):
                    if w[0] not in (forms(t, w[1]) if w[1] else near) and not any(w[0] in forms(t, q) for q in _next(t, at[1])): no('a form that the text does not have there', w[0])
            continue
        body = re.sub(r'/-?\d+', '', l).replace('**', ''); free = re.match(r'\((before|after)', body)
        for p in re.split(r'…|\(before:|\(after:', body):
            p = letters(p)
            if p and not any(p in z for z in whole): no('no passage of the text', nearest(p, whole))
        if not free and any(letters(body) == z for z in own[at[1]]): seen[now] = True
    for (a, k), y in seen.items():
        if not y: bad.append((name, k, *a, 'the text of the section does not stand there whole'))
    if not n: bad.append((name, 'no section named: nothing could be compared'))
    return bad
def _next(t, s): K = list(text(t)[0]); i = K.index(s); return K[max(0, i - 1):i + 2]
def nearest(p, whole):
    """the first letters that part from the text"""
    z = max(whole, key=len); lo, hi = 0, len(p)
    while lo < hi:
        mid = (lo + hi + 1) // 2; lo, hi = (mid, hi) if p[:mid] in z else (lo, mid - 1)
    return f'… {p[max(0, lo - 12):lo]}|{p[lo:lo + 14]} …'
def files(paths, of=None): return [y for p in paths for y in check(open(p, encoding='utf8').read(), os.path.basename(p), of)]
def stop(paths, of=None):
    """for the programs that make sheets or take answers"""
    b = files(paths, of)
    if b: sys.exit('the Greek of a sheet is not that of the site:\n' + '\n'.join(' '.join(map(str, y)) for y in b[:20]))
if __name__ == '__main__':
    a = sys.argv[1:]; of = a[1] if a[:1] == ['--text'] else None; a = a[2:] if of else a
    if not a: sys.exit(__doc__)
    b = files(a, of); [print(*y) for y in b]; print(f'{len(a)} sheets, {len(b)} differences'); sys.exit(1 if b else 0)
