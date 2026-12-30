#!/usr/bin/env python3
"""Is the Greek of a sheet for readers or auditors that of the site? A sheet is made by a program and then lies in a folder: a careless command can change it (Meno 91.3, 26 December 2026: λάβοι became μανία
in the sheet of an auditor, who then reported a fault in the text). Here every Greek word of a sheet is compared with data/TEXT.json, when the sheet is made, before it is given out, and when the answer comes back.
usage: sheet_guard.py [--text TEXT] SHEET.md…            exit 1 and one line for each difference
A sheet made by a program is sealed too (seal, sealed): its hash is kept, so that nothing in it can change, words, numbers, items, sections or punctuation.
What is compared, by the headings "## TEXT.SECTION" or "## N. TEXT SECTION …": the text of the section must stand there whole and unchanged, words, accents and capitals; what stands before and after it
("before: …", "after: …") must be the words that adjoin the section; a number after a word (WORD/12) must be its number, in the text of the section between 1 and its last word; in a list line "- [TEXT.SECTION.N] FORM" the id must be of the text and section of the heading, N a word of that section and FORM that word, in "- FORM | mark: words ← word | …" every form must be a word of the section
or of FORM@SECTION. Notes and the answers of readers ("note:", "A:", "B:") are free. A sheet without a single heading, or a heading whose text or section does not exist, is an error, never "nothing to compare"."""
import functools, hashlib, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import infinitives as inf
G = r"[Ͱ-Ͽἀ-῿̀-ͯ’ʼ]"; nfc = lambda s: unicodedata.normalize('NFC', s).replace('ʼ', '’')
letters = lambda s: ''.join(re.findall(G, nfc(s))).replace(';', '').replace('·', '')
def is_word(z, w):
    """z, as a sheet writes one word, is the word w of the site: letter by letter, with accents and breathing. Free are only true signs of the editor (⟨κατα⟩καινόντων), a mark that closes the quotation before it (.’ ὦ), and letters in [ ] that the site
    leaves out: [παρ]έχοιμι for ἔχοιμι, where the first letter that is left takes its breathing"""
    z = re.sub(r'^(\W*)[Α-Ω][α-ω]{0,3}\. ', r'\1', nfc(z)); a, b = letters(z), letters(w)   # Σμ. ὑμῖν: the speaker's name, shortened
    if not b: return not a and nfc(w) == '[…]' and nfc(z).endswith('[…]')   # a gap of the tradition is counted as a word
    if a == b or a.lstrip('’') == b.lstrip('’') and a.endswith(b): return True
    m = re.search(r'(?:^|\s)\[[^\]\s]+\](\S+)$', nfc(z).strip()); c = unicodedata.normalize('NFD', b)
    return bool(m) and letters(m.group(1)) == nfc(re.sub('^([^\u0300-\u036f][\u0300-\u0312]*)[\u0313\u0314]', r'\1', c))
HEAD = re.compile(r'^## (?:\d+\. )?(?:([a-z]+(?:-\d+)?)[. ])?(\d+\.\d+)\b')
@functools.lru_cache(None)
def text(t):
    d = inf.data(t); S = inf.sections(d); W = d['W']; P = {f'{q[0]}.{x[0]}': x[1] for q in d['pages'] for x in q[1]}
    return S, [nfc(w[0]) for w in W], {letters(''.join(w[0] for w in W)), letters(''.join(P.values()))}, {s: {letters(P[s]), letters(''.join(w[0] for w in W[a:b]))} for s, (a, b) in S.items() if s in P}
def forms(t, sec):
    S, W, _, _ = text(t); return set(W[slice(*S[sec])]) if sec in S else set()
def check(sheet, name='', of=None):
    """[what differs]; sheet: the words of the file; of: the text of headings that name the section alone"""
    bad = []; at = None; n = 0; seen = {}; ends = {}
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
        if at and l.startswith(('(before', '(after')): ends.setdefault(now, set()).add(l[1:3])
        if not at or not re.search(G, l): continue
        S, W, whole, own = text(at[0]); t = at[0]
        if re.match(r'\s*[AB]: |Question: ', l): continue   # the answers of two readers, a question
        if l.startswith('- ['):
            i = re.match(r'- \[(.+)\.([1-9][0-9]*)\] (\S+)', l); a, b = S[at[1]]
            if not i or i.group(1) != f'{t}.{at[1]}': no('the id is not one of this text and section', l[:60])
            elif int(i.group(2)) > b - a: no('the id names a word beyond the section', l[:60], f'{b - a} words')
            elif nfc(i.group(3)) != W[a + int(i.group(2)) - 1]: no('the form is not the word of the id', l[:60])
            continue
        if l.startswith('- '):
            own_, *rest = l[2:].split(' | note:')[0].split(' | '); near = forms(t, at[1])
            for x in [own_, *rest]:
                if x.startswith('cards '): x = re.sub(r'=[^,]*', '', x[6:])
                for w in re.findall(rf'({G}+)(?:#\d+)?(?:@@?(\d+\.\d+))?', nfc(x)):
                    if w[0] not in (forms(t, w[1]) if w[1] else near) and not any(w[0] in forms(t, q) for q in _next(t, at[1])): no('a form that the text does not have there', w[0])
            continue
        a, b = S[at[1]]
        body = re.sub(r'/-?\d+', '', l).replace('**', ''); free = re.match(r'\((before|after)', body); lo, hi = {'before': (1 - a, 0), 'after': (b - a + 1, len(W) - a)}[free.group(1)] if free else (1, b - a)
        N = re.findall(r'([^/]*)/(-?\d+)', re.sub(r'^\((before|after):', '', l).replace('**', ''))   # a word with its number: readers answer by the number. What stands between two numbers is one word
        for w, k_ in N:
            if not lo <= int(k_) <= hi: no('a number outside the section' if not free else f'a number that does not lie {free.group(1)} the section', f'{w.strip()}/{k_}')
            elif not is_word(re.sub(r'^\s*…\s', '', w), W[a + int(k_) - 1]): no('a number that is not that of the word', f'{w.strip()}/{k_}')
        if N and letters(l[l.rindex('/') + 1:].lstrip('-0123456789')).strip('’'): no('a word without its number', l[l.rindex('/'):][:40])
        if free:
            p = letters(body[7:]); q = letters(''.join(W[max(0, a - 80):a] if free.group(1) == 'before' else W[b:b + 80]))
            if not (q.endswith(p) if free.group(1) == 'before' else q.startswith(p)): no(f'not the words {free.group(1)} the section', p[:30])
            continue
        for p in re.split(r'…|\(before:|\(after:', body):
            p = letters(p)
            if p and not any(p in z for z in whole): no('no passage of the text', nearest(p, whole))
        if any(letters(body) == z for z in own[at[1]]): seen[now] = True
    for (a, k), y in seen.items():
        if not y: bad.append((name, k, *a, 'the text of the section does not stand there whole'))
    bad += [(name, k, *a, 'the words before or after the section are missing') for (a, k), z in ends.items() if len(z) < 2]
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
def seal(DIR, names):
    """when sheets are made: their Greek is compared, and their hashes are kept in DIR/sheets.json"""
    stop([os.path.join(DIR, x) for x in names]); p = os.path.join(DIR, 'sheets.json'); old = json.load(open(p, encoding='utf8')) if os.path.exists(p) else {}
    json.dump({**old, **{x: sha(os.path.join(DIR, x)) for x in names}}, open(p, 'w', encoding='utf8'), indent=0)
def sealed(DIR):
    """before a sheet is given out or an answer is read: every sheet is byte for byte the one that was made, none is missing; then the Greek once more, against the site of now"""
    p = os.path.join(DIR, 'sheets.json')
    if not os.path.exists(p): sys.exit(f'{p} is missing: nobody knows whether the sheets are those that were made')
    K = json.load(open(p, encoding='utf8')); b = [x for x, h in K.items() if not os.path.exists(os.path.join(DIR, x)) or sha(os.path.join(DIR, x)) != h]
    if b: sys.exit(f'a sheet is not the one that was made: {", ".join(b)}. The Greek of a sheet that was changed is not that of the site until it is made again')
    stop([os.path.join(DIR, x) for x in K])
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
def stop(paths, of=None):
    """for the programs that make sheets or take answers"""
    b = files(paths, of)
    if b: sys.exit('the Greek of a sheet is not that of the site:\n' + '\n'.join(' '.join(map(str, y)) for y in b[:20]))
if __name__ == '__main__':
    a = sys.argv[1:]; of = a[1] if a[:1] == ['--text'] else None; a = a[2:] if of else a
    if not a: sys.exit(__doc__)
    b = files(a, of); [print(*y) for y in b]; print(f'{len(a)} sheets, {len(b)} differences'); sys.exit(1 if b else 0)
