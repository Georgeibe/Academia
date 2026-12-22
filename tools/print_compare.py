#!/usr/bin/env python3
"""A text on the site against the PRINTED edition, through the OCR of its scan (Internet Archive *_djvu.xml: words with coordinates).

Why: the Greek of the prose texts comes from GLAUx, and GLAUx took it from Perseus. A comparison with Perseus alone cannot find
an error both have (Xenophon's Apology: 2000 of 2000 words the same). The scan is an independent witness.
What it is: a list of places to LOOK AT on the page image. OCR is not the page: it never decides a reading.
What it cannot see: accents, breathings, iota subscript, punctuation, brackets (the OCR has them wrong or not at all).

  extra      words the site has and the print does not       reading   the print has another real Greek word there
  missing    words the print has and the site does not       division  the same letters divided otherwise (ὅτι / ὅ τι)
  noise      the OCR has no known Greek word there: almost always bad OCR, but a rare word of the print lands here too
  unread     a section the OCR does not cover: the whole section has to be read on the image

usage: print_compare.py TEXT SCAN_djvu.xml [SECOND_SCAN_djvu.xml …] | FOLDER     prints ITEM<TAB>id<TAB>sec:KEY<TAB>description and CHECKED<TAB>sections
  order      every word is there, but no scan has these two side by side: transposed, or something stands between them
Several scans of one edition (other copies): a place is listed only if NO scan has the text of the site there. This removes most
noise. A scan that does not hold the text is named (NOT USED) and left out.
exit 1 without CHECKED if the scan is not this text or lacks more than a tenth of its sections. Look at a place:
python3 tools/print_page.py SCAN_ID LEAF --crop X,Y,W,H  (leaf and crop stand in every description)"""
import difflib, glob, hashlib, html, json, os, re, sys, unicodedata as U
ROOT = os.environ.get('ANAGNOSIS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def letters(s): return ''.join(c for c in U.normalize('NFD', s.lower()) if 'α' <= c <= 'ω').replace('ς', 'σ')
def site_words(d):
    out = []
    for page, ss in d['pages']:
        for s in ss: out += [(letters(w), w, f'{page}.{s[0]}') for w in re.split(r'[\s—–]+', s[1]) if letters(w)]
    return out
def known_forms():
    """letters of every form of every text on the site: is a string of the OCR a Greek word at all?"""
    k = set()
    for f in glob.glob(os.path.join(ROOT, 'data', '*.json')):
        d = json.load(open(f, encoding='utf8'))
        if isinstance(d, dict) and 'W' in d and 'pages' in d: k |= {letters(w[0]) for w in d['W']} | {x[0] for x in site_words(d)}
    return k
def ocr_letters(w, known):
    """letters of a word of the OCR; a final ς is often read as 9 $ * ? (πολίτα9): accepted when that gives a Greek word"""
    x = letters(w); return x + 'σ' if re.search(r'[α-ωά-ώἀ-ῼ][9$*?5]+[^\w]*$', w) and x + 'σ' in known else x
def scan_words(path, known):
    """[(letters, word, leaf, line number, box)]; words broken at a line end are joined; heads, numbers and Latin are left out"""
    out = []; ln = 0
    for leaf, obj in enumerate(re.split(r'(?=<OBJECT )', open(path, encoding='utf8').read())[1:]):
        carry = None
        for line in re.findall(r'<LINE>(.*?)</LINE>', obj, re.S):
            ln += 1; ws = [(html.unescape(t).strip(), [int(float(c)) for c in b.split(',')[:4]]) for b, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>(.*?)</WORD>', line, re.S)]
            for i, (w, b) in enumerate(ws):
                # a hyphen at the end of the line (some OCR keeps both halves on one line): join with the next word
                if carry: w, b, carry = carry[0] + w, carry[1], None
                if re.search(r'\w[-¬­]$', w): carry = (w[:-1], b); continue
                x = ocr_letters(w, known); greek = len(x); other = sum(c.isascii() and c.isalpha() for c in w)
                if not greek or other > greek or (greek > 1 and sum(c.isupper() for c in w) > 0.6 * greek) or (greek == 1 and w.isupper()): continue
                out.append((x, w, leaf, ln, b))
    return out
def locate(site, scan):
    """the part of the volume that holds this text: the leaves that share its word triples"""
    tri = lambda x: {tuple(w[0] for w in x[i:i + 3]) for i in range(len(x) - 2)}
    T = tri(site); by = {}
    for w in scan: by.setdefault(w[2], []).append(w)
    good = [l for l, ws in by.items() if len(ws) > 3 and len(tri(ws) & T) >= max(2, 0.12 * len(tri(ws)))]
    if not good: return []
    runs = [[good[0]]]
    for l in good[1:]: runs[-1].append(l) if l - runs[-1][-1] <= 3 else runs.append([l])
    best = max(runs, key=lambda r: sum(len(tri(by[l]) & T) for l in r)); return [w for w in scan if best[0] - 1 <= w[2] <= best[-1] + 1]
def pairs(a, b):
    """best pairing of two short runs of words (letters): [(i or None, j or None)]"""
    n, m = len(a), len(b); D = [[(0.55 * (i + j), None) for j in range(m + 1)] for i in range(n + 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            if i == j == 0: continue
            c = []
            if i and j: c.append((D[i-1][j-1][0] + 1.2 * (1 - difflib.SequenceMatcher(None, a[i-1], b[j-1]).ratio()), 'x'))
            if i: c.append((D[i-1][j][0] + 0.55, 'a'))
            if j: c.append((D[i][j-1][0] + 0.55, 'b'))
            D[i][j] = min(c)
    out = []; i, j = n, m
    while i or j:
        s = D[i][j][1]
        if s == 'x': i -= 1; j -= 1; out.append((i, j))
        elif s == 'a': i -= 1; out.append((i, None))
        else: j -= 1; out.append((None, j))
    return out[::-1]
def compare(text, S, path, known):
    """(items with the number of the site word, {site word: scan word}, sections not covered) for one scan, or (None, why)"""
    P = locate(S, scan_words(path, known)); scan = os.path.basename(path).replace('_djvu.xml', ''); secs = list(dict.fromkeys(w[2] for w in S))
    if not P: return None, f'this scan does not contain {text}, or its OCR is not Greek'
    ops = difflib.SequenceMatcher(None, [w[0] for w in S], [w[0] for w in P], autojunk=False).get_opcodes()
    eq = [o for o in ops if o[0] == 'equal']; hit = {}; tot = {}; lines = {}; where = {}
    for w in S: tot[w[2]] = tot.get(w[2], 0) + 1
    for _, i1, i2, j1, j2 in eq:
        for i, j in zip(range(i1, i2), range(j1, j2)): hit[S[i][2]] = hit.get(S[i][2], 0) + 1; lines[P[j][3]] = lines.get(P[j][3], 0) + 1; where[i] = j
    unread = [s for s in secs if hit.get(s, 0) < 0.35 * tot[s]]
    if len(unread) > 0.1 * len(secs): return None, f'the scan covers {len(secs) - len(unread)} of {len(secs)} sections of {text}: not this text, or not all of it'
    lastline = {}
    for w in P:
        if lines.get(w[3]): lastline[w[2]] = w[3]                       # the last line of the page that belongs to the text; below it is the apparatus
    out = []; seen = {}
    def near(i, j):
        if j is not None: return P[j]
        for k in range(i, -1, -1):
            if k in where: return P[where[k]]
        return P[0]
    def hitout(kind, i, j, ours, theirs, note=''):
        i = min(i, len(S) - 1); k = S[i][2]
        if k in unread: return
        x = near(i, j); b = x[4]; x0, x1 = min(b[0], b[2]), max(b[0], b[2]); y0, y1 = min(b[1], b[3]), max(b[1], b[3]); crop = f'{max(0, x0 - 500)},{max(0, y0 - 130)},{x1 - x0 + 1000},{y1 - y0 + 260}'
        h = hashlib.sha256(f'{ours}|{theirs}|{" ".join(w[0] for w in S[max(0, i - 2):i])}'.encode()).hexdigest()[:6]; n = seen[(k, kind, h)] = seen.get((k, kind, h), 0) + 1
        ctx = ' '.join(w[1] for w in S[max(0, i - 4):i + 5])
        out.append((kind, i, f'print:{text}:{kind}:{k}:{h}' + (f'#{n}' if n > 1 else ''), f'sec:{k}', f'{kind}: site «{ours}» / OCR «{theirs}» | … {ctx} … | {scan} leaf n{x[2]} crop={crop}' + note))
    first, last = eq[0], eq[-1]
    for op, i1, i2, j1, j2 in ops:
        if op == 'equal': continue
        a, b = S[i1:i2], P[j1:j2]
        if not a and (j1 < first[3] or j1 >= last[4]): continue           # the neighbouring work in the volume
        # below the last line of the text on a page stands the apparatus; margins and heads have been left out already
        b = [w for w in b if w[3] <= lastline.get(w[2], -1)]
        if not a and not b: continue
        if ''.join(w[0] for w in a) == ''.join(w[0] for w in b):
            if all(w[0] in known for w in b): hitout('division', i1, j1, ' '.join(w[1] for w in a), ' '.join(w[1] for w in b))
            continue
        run = []                                                          # neighbouring words of one kind are one place
        J = {id(w): j1 + n for n, w in enumerate(P[j1:j2])}
        for x, y in pairs([w[0] for w in a], [w[0] for w in b]):
            if x is not None and y is not None:
                if a[x][0] == b[y][0]: continue
                run.append(('reading' if b[y][0] in known else 'noise', i1 + x, J[id(b[y])], a[x][1], b[y][1]))
            elif y is None: run.append(('extra', i1 + x, None, a[x][1], ''))
            else: run.append(('missing' if b[y][0] in known and len(b[y][0]) > 1 else 'noise', i1 + sum(1 for q in run if q[3]), J[id(b[y])], '', b[y][1]))
        g = []
        for r in run:
            if g and g[-1][0] == r[0] and r[0] in ('extra', 'missing'): g[-1] = (r[0], g[-1][1], g[-1][2], (g[-1][3] + ' ' + r[3]).strip(), (g[-1][4] + ' ' + r[4]).strip())
            else: g.append(r)
        for r in g: hitout(*r)
    for k in unread:
        i = next(n for n, w in enumerate(S) if w[2] == k); x = near(i, None)
        out.append(('unread', i, f'print:{text}:unread:{k}', f'sec:{k}', f'unread: the OCR has {hit.get(k, 0)} of {tot[k]} words of this section; read it on the image, {scan} from leaf n{x[2]}'))
    def spot(i):
        x = near(i, where.get(i)); b = x[4]; return f'{scan} leaf n{x[2]} crop={max(0, min(b[0], b[2]) - 500)},{max(0, min(b[1], b[3]) - 130)},{abs(b[2] - b[0]) + 1000},{abs(b[3] - b[1]) + 260}'
    return out, where, unread, spot
def merge(text, paths):
    """A word of the site is settled when at least one scan has it at its place; two neighbouring words are settled when at least one scan
    has them side by side. Everything else is listed, whichever scan shows it best: the order of the scans does not matter."""
    d = json.load(open(os.path.join(ROOT, 'data', text + '.json'), encoding='utf8')); S = site_words(d); known = known_forms(); secs = list(dict.fromkeys(w[2] for w in S)); R = []; notes = []
    for p in paths:
        r = compare(text, S, p, known)
        if r[0] is None: notes.append(f'NOT USED {os.path.basename(p)}: {r[1]}')
        else: R.append(r)
    if not R: return None, '\n'.join(notes), notes
    word = [any(i in r[1] for r in R) for i in range(len(S))]
    pair = [True] + [any(i in r[1] and i - 1 in r[1] and r[1][i] == r[1][i - 1] + 1 for r in R) for i in range(1, len(S))]
    unread = {k for k in secs if all(k in r[2] for r in R)}; rank = {'reading': 0, 'missing': 0, 'division': 1, 'extra': 2, 'noise': 3}; best = {}
    for r in R:
        for it in r[0]:
            if it[0] == 'unread': continue
            key = ('gap' if 'site «»' in it[4] else 'word', it[1])
            if key not in best or rank[it[0]] < rank[best[key][0]]: best[key] = it
    keep = []; shown = set(); best_scan = lambda i: max(R, key=lambda r: (i in r[1]) + (i - 1 in r[1]))[3](i)
    def add(it):
        if it[2] not in shown: shown.add(it[2]); keep.append(it[2:])
    for i, w in enumerate(S):
        if w[2] in unread: continue
        if not word[i]:
            if ('word', i) in best: add(best[('word', i)])
            elif not any(('word', q) in best and best[('word', q)][0] in ('extra', 'division') for q in range(max(0, i - 12), i)): add(('noise', i, f'print:{text}:noise:{w[2]}:w{i}', f'sec:{w[2]}', f'noise: site «{w[1]}» / no scan has it | … {" ".join(x[1] for x in S[max(0, i - 4):i + 5])} … | {best_scan(i)}'))
        elif not pair[i] and word[i - 1]:
            if ('gap', i) in best: add(best[('gap', i)])
            else: add(('order', i, f'print:{text}:order:{w[2]}:' + hashlib.sha256(' '.join(x[0] for x in S[max(0, i - 3):i + 2]).encode()).hexdigest()[:6], f'sec:{w[2]}', f'order: no scan has «{S[i - 1][1]} {w[1]}» side by side | … {" ".join(x[1] for x in S[max(0, i - 4):i + 5])} … | {best_scan(i)}'))
    for k in secs:
        if k in unread: add(next(x for r in R for x in r[0] if x[0] == 'unread' and x[3] == 'sec:' + k))
    return keep, len(secs), notes + [f'{len(R)} scan(s) of the text; {sum(word)} of {len(S)} words and {sum(pair)} of {len(S)} joins read by at least one; {len(keep)} places to look at']
if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    # scans of the edition the site follows first: places are shown in the first scan that has them (order of SCANS in tools/sources.py)
    order = [i for v in __import__('sources').SCANS.values() for i in v] if any(os.path.isdir(a) for a in sys.argv[2:]) else []
    rank_ = lambda f: next((n for n, i in enumerate(order) if os.path.basename(f) == i + '_djvu.xml'), 99)
    paths = [f for a in sys.argv[2:] for f in (sorted(glob.glob(os.path.join(a, '*_djvu.xml')), key=lambda f: (rank_(f), f)) if os.path.isdir(a) else [a])]
    if not paths: sys.exit('no *_djvu.xml there (python3 tools/sources.py fetch scan_prose TEXT)')
    items, n, notes = merge(sys.argv[1], paths)
    if items is None: print(n); sys.exit(1)
    for it in items: print('ITEM\t' + '\t'.join(it))
    print('\n'.join(notes))
    print(f'CHECKED\t{n}')
