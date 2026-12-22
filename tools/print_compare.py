#!/usr/bin/env python3
"""Compare a text on the site with the PRINTED edition itself, through the OCR layers of its archive.org scans.
Why: the digital texts of Xenophon (site, GLAUx, Perseus) go back to one typing of the book, so a typing mistake is in all of them;
the scan is the only witness that does not depend on it. The OCR is a pointer to the page, never evidence of a reading: what this
program reports is looked at on the image (print_compare.py show) and logged in tools/stages/print_checks.tsv.
usage: print_compare.py edition TEXT PERSEUS.xml OUT_PREFIX       against the edition as typed by Perseus: words, brackets, section starts
       print_compare.py compare TEXT SCAN_DIR OUT_PREFIX         report OUT_PREFIX.tsv, place of every word OUT_PREFIX.words.tsv
       print_compare.py show TEXT PLACE SCAN_DIR OUT.png [WORDS.tsv]     PLACE = 1.4 or word number w1203: the lines of the page, cut from the scan
       print_compare.py sheet TEXT SCAN_DIR OUT_PREFIX PNG_PREFIX [KIND,… [CHAPTER,…]]     all reported places as numbered strips of the page, 24 on a sheet
       print_compare.py fetch TEXT SCAN_DIR                      download the OCR layers named in tools/stages/sources.json (print_scans)
Two scans of the same printing are read, each with its own OCR errors. Kinds of rows:
  different   no scan has our letters and both have the same other letters          (a possible variant or misprint)
  accents     both have our letters, neither has our accents, both the same others
  accents unread  a scan has our letters, no scan has our accents, and they do not agree with each other
  not in print / only in print   a word without a counterpart in both, its neighbours being in place
  bracket     both scans have the same square bracket or ⟨ ⟩ at a word
  unread      neither scan has our letters and they do not agree: the program cannot say, the page must be looked at
Not compared: punctuation, capitals, breathings of capital letters, words added at a page break."""
import collections, difflib, functools, json, os, re, subprocess, sys, tempfile, unicodedata as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import burnet_compare as bc
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOOK = str.maketrans({'a': 'α', 'o': 'ο', 'v': 'ν', 'p': 'ρ', 'k': 'κ', 'i': 'ι', 'y': 'γ', 'x': 'χ', 't': 'τ', 'u': 'υ', 'e': 'ε', 'ϑ': 'θ', 'ϕ': 'φ', '$': 'φ', 'ς': 'σ', 'c': 'σ', 'w': 'ω', 'n': 'η'})
@functools.lru_cache(None)
def skel(w): return ''.join(c for c in U.normalize('NFD', w.lower().translate(LOOK)) if '\u0370' <= c <= '\u03ff' and c.isalpha())
@functools.lru_cache(None)
def full(w, cap=False):
    """letters with accents; grave = acute; cap: without the breathing and accent of the first letter (the OCR loses or doubles them on a capital)"""
    w = re.sub(r'^[^\w]+|[^\w’]+$', '', U.normalize('NFC', w))
    w = U.normalize('NFD', bc.norm(w)).replace('ς', 'σ'); return ''.join(c for i, c in enumerate(w) if not (cap and i < 3 and c in '\u0313\u0314\u0301')).replace('’', '')
big = lambda w: (c := re.sub(r'^[^\w]+', '', U.normalize('NFC', w))[:1]) != c.lower()
def same(x, y): cap = big(x) or big(y); return full(x, cap) == full(y, cap)            # a paragraph of the print begins with a capital, the site's does not

def scans(work):
    """[(archive.org identifier, …)] of the edition a text is printed in, from tools/stages/sources.json"""
    s = json.load(open(os.path.join(R, 'tools/stages/sources.json'), encoding='utf8')).get('print_scans', {}); f = s.get('files', {}).get(work)
    if not f: raise SystemExit(f'{work}: no scan is named in tools/stages/sources.json (print_scans)')
    return f.split('+')
def ocr(path):
    """[word, leaf, line number, (x0, y0, x1, y1)] of a djvu.xml; a word divided at the end of a line is put together again"""
    out = []; xml = open(path, encoding='utf8').read(); ln = 0
    import html
    for leaf, ob in enumerate(re.split(r'(?=<OBJECT)', xml)[1:]):
        for line in re.findall(r'<LINE>(.*?)</LINE>', ob, re.S):
            W = [(html.unescape(t), tuple(int(x) for x in c.split(',')[:4])) for c, t in re.findall(r'<WORD coords="([\d,]+)"[^>]*>([^<]*)</WORD>', line)]
            L = [len(skel(t)) for t, _ in W if skel(t)]
            if sum(L) < 5 or sum(L) < 2.4 * len(L): continue                    # a line of stray accents (the OCR reads them as short words), a line number, a page number
            ln += 1
            for t, (x0, y1, x1, y0) in W:
                if not skel(t) and not re.search(r'[\[\]⟨⟩]', t): continue
                if out and out[-1][4] and len(skel(t)) and ln == out[-1][2] + 1:
                    p = out[-1]; p[0] = p[0].rstrip('-­¬') + t; p[4] = False; continue
                out.append([t, leaf, ln, (x0, y0, x1, y1), False])
            if out and out[-1][2] == ln and re.search(r'[-­¬]$', out[-1][0]): out[-1][4] = True
    return out
def load(text): return json.load(open(os.path.join(os.environ.get('ANAGNOSIS_ROOT', R), 'data', text + '.json'), encoding='utf8'))
def site(text):
    """burnet_compare.site() for a text in chapters and sections. That program names sections 43a–e; it is given the same text with the
    sections numbered in fives, and its names are translated back. Returns its token list and {its name: chapter.section}"""
    d = load(text); name, pages = {}, []
    for i, (k, s) in enumerate((f'{p[0]}.{s[0]}', s) for p in d['pages'] for s in p[1]):
        if i % 5 == 0: pages.append([i // 5 + 1, []])
        pages[-1][1].append([i % 5 + 1, s[1], s[2]]); name[f"{i // 5 + 1}{'abcde'[i % 5]}"] = k
    t = tempfile.mkdtemp(); f = os.path.join(t, text); json.dump({'W': d['W'], 'pages': pages}, open(f + '.json', 'w', encoding='utf8'), ensure_ascii=False)
    bc.PART.clear(); return bc.site(f), name, f
def textpart(xml, book=None):
    """the same token list for an edition divided into <div type="textpart"> books, chapters and sections: section names are
    chapter.section, as on the site (a work without chapters is chapter 1). Titles are left out, <corr> replaces <sic>."""
    s = open(xml, encoding='utf8').read(); s = s[s.find('<body'):]
    s = re.sub(r'<(note|bibl|head)\b[^>]*?(?<!/)>.*?</\1>', ' ', s, flags=re.S)
    s = re.sub(r'<choice>.*?</choice>', lambda m: re.sub(r'<sic>.*?</sic>', '', m.group(0), flags=re.S), s, flags=re.S)
    for tag, sign in (('del', '\x03'), ('add', '\x04')):
        s = re.sub(rf'<{tag}\b[^>]*>(.*?)</{tag}>', lambda m: ' ' + re.sub(r'(\S+)', sign + '\\1', re.sub(r'<[^>]+>', ' ', m.group(1))) + ' ', s, flags=re.S)
    toks, bk, ch, sec = [], None, '1', None
    for piece in re.split(r'(<div\b[^>]*>)', s):
        if piece.startswith('<div'):
            at = dict(re.findall(r'([\w:]+)="([^"]*)"', piece)); lv, n = at.get('subtype'), at.get('n')
            if lv == 'book': bk = n
            elif lv == 'chapter': ch = n
            elif lv == 'section': sec = f'{ch}.{n}'
            continue
        if book is not None and bk != str(book): continue
        for w in re.split(r'[\s—–]+', html.unescape(re.sub(r'<[^>]+>', ' ', piece))):
            if bc.norm(w): toks.append((w.strip('\x03\x04').replace('\x03', '').replace('\x04', ''), sec, 'del' if '\x03' in w else 'add' if '\x04' in w else None))
    if not toks: raise SystemExit(f'{xml}: no text' + (f' for book {book}' if book else ''))
    return toks

def edition(text, xml, pre):
    """the text against its edition as typed by Perseus: the comparison itself is burnet_compare.py (words, brackets, section starts)"""
    _, name, f = site(text); back = {v: k for k, v in name.items()}; m = re.search(r'-(\d+)$', text)
    toks = [(w, back.get(k, k), x) for w, k, x in textpart(xml, m.group(1) if m else None)]
    lost = sorted({k for _, k, _ in toks} - set(name)); keep, argv = bc.burnet, sys.argv
    bc.burnet = lambda x: toks; sys.argv = ['x', f, xml, pre]
    try: bc.main()
    finally: bc.burnet, sys.argv = keep, argv
    L = [l.rstrip('\n').split('\t') for l in open(pre + '.tsv', encoding='utf8')]; os.path.exists(pre + '_speakers.json') and os.remove(pre + '_speakers.json')
    with open(pre + '.tsv', 'w', encoding='utf8') as o:
        for r in L[:1] + [[r[0], name.get(r[1], r[1]), *r[2:]] for r in L[1:]] + [['section missing on site', k, '', '', ''] for k in lost]: o.write('\t'.join(r) + '\n')
def words(text):
    """printed words of the site's text: (word, section, number of its first token); οὔ + τε is one word"""
    S, name, _ = site(text); out = []
    for w, k, n in S:
        if not bc.norm(w): continue
        if bc.PART.get(n) and out: out[-1][0] += w
        else: out.append([w, name[k], n])
    return out
def leaves(a, O):
    """the pages the text stands on: where runs of four words are found"""
    g = {}
    for i in range(len(a) - 3): g.setdefault(tuple(a[i:i + 4]), []).append(i)
    b = [skel(o[0]) for o in O]; hit = collections.Counter(O[j][1] for j in range(len(b) - 3) if tuple(b[j:j + 4]) in g)
    ok = sorted(l for l, n in hit.items() if n >= 8)
    if not ok: raise SystemExit('the text was not found in the scan')
    run = max((r for r in functools.reduce(lambda r, l: (r[-1].append(l) or r) if r and l - r[-1][-1] <= 2 else r + [[l]], ok, [])), key=len)
    return max(0, run[0] - 1), run[-1] + 1                                      # and the page before and after: a book begins in mid-page
def sim(x, y): return difflib.SequenceMatcher(None, x, y, autojunk=False).ratio() if x and y else 0
def local(a, b):
    """small gap: pairs (i, [j…]) of least cost; one word may be cut into two or three by the OCR"""
    n, m = len(a), len(b); C = [[0] * (m + 1) for _ in range(n + 1)]; B = {}
    for i in range(n + 1):
        for j in range(m + 1):
            if not i and not j: continue
            c = [(C[i - 1][j] + .75, (1, 0))] if i else []
            if j: c.append((C[i][j - 1] + .3, (0, 1)))
            if i:
                for k in (1, 2, 3):
                    if j >= k and (k == 1 or len(''.join(b[j - k:j])) <= len(a[i - 1]) + 2):
                        s = sim(a[i - 1], ''.join(b[j - k:j]))
                        if s >= .5: c.append((C[i - 1][j - k] + 1.2 * (1 - s) + .05 * (k - 1), (1, k)))
            C[i][j], B[i, j] = min(c)
    i, j, out = n, m, []
    while i or j:
        x, y = B[i, j]
        if x and y: out.append((i - 1, list(range(j - y, j))))
        i -= x; j -= y
    return out[::-1]
def align(W, O):
    """{index of our word: [indexes of OCR words]}"""
    a = [skel(w[0]) for w in W]; b = [skel(o[0]) for o in O]; M = {}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal': M.update({i1 + k: [j1 + k] for k in range(i2 - i1)})
        elif op == 'replace': M.update({i1 + i: [j1 + j for j in js] for i, js in local(a[i1:i2], b[j1:j2])})
    return M
def compare(text, d):
    W = words(text); a = [skel(w[0]) for w in W]; S = []; known = {x for x in a if len(x) > 1}       # a stray 'τς' of the OCR is no word
    for s in scans(text):
        O = ocr(os.path.join(d, s + '_djvu.xml')); lo, hi = leaves(a, O); O = [o for o in O if lo <= o[1] <= hi]; S.append((s, O, align(W, O)))
    rd = lambda x, i: ''.join(S[x][1][j][0] for j in S[x][2].get(i, []))
    rows, place, cnt = [], [], collections.Counter(); T = lambda i: f'{W[i][1]}\t{W[i][0]}'
    where = lambda i: ' '.join(f'{s}:n{O[M[i][0]][1]}' if i in M else f'{s}:-' for s, O, M in S)
    strip = lambda t: re.sub(r'[\[\]⟨⟩]', '', t); X = range(len(S)); add = lambda kind, i, theirs: rows.append((kind, W[i][1], W[i][0], theirs, W[i][2], where(i)))
    def gone(x, i):
        """the scan has nothing for our word i although the words before and after it stand next to each other"""
        O, M = S[x][1:]; return i not in M and i - 1 in M and i + 1 in M and M[i + 1][0] == M[i - 1][-1] + 1
    best = lambda O, M, i: max(M[i], key=lambda j: sim(a[i], skel(O[j][0])))        # of a word cut in pieces, the piece that shows most of it
    for i, (w, k, n) in enumerate(W):
        r = [strip(rd(x, i)) for x in X]; sk = [skel(t) for t in r]; me = a[i]
        place.append((k, n, w) + tuple(f'{O[best(O, M, i)][1]}:' + ','.join(map(str, O[best(O, M, i)][3])) if i in M else '-' for _, O, M in S))
        if me in sk:
            if any(sk[x] == me and same(r[x], w) for x in X): cnt['letters and accents'] += 1
            else:
                cnt['letters only'] += 1
                if len(set(sk)) == 1 and all(same(t, r[0]) for t in r): add('accents', i, r[0])
                else: add('accents unread', i, ' / '.join(t or '-' for t in r))
        elif all(gone(x, i) for x in X): add('not in print', i, '')
        elif sk[0] and len(set(sk)) == 1: add('different', i, r[0])
        else: add('unread', i, ' / '.join(t or '-' for t in r))
        br = [''.join(re.findall(r'[\[\]⟨⟩]', rd(x, i))) for x in X]
        if br[0] and len(set(br)) == 1: add('bracket', i, rd(0, i))
        # words the print has between ours and the next one, on the same page
        ex = []
        for _, O, M in S:
            if i in M and i + 1 in M and O[M[i][-1]][1] == O[M[i + 1][0]][1]: ex.append([O[j][0] for j in range(M[i][-1] + 1, M[i + 1][0])])
        if len(ex) == len(S):
            both = [t for t in ex[0] if len(skel(t)) > 1 and any(skel(t) == skel(u) for u in ex[1:][0])] if len(ex) > 1 else ex[0]
            if any(len(skel(t)) > 3 or skel(t) in known for t in both): add('only in print', i, ' '.join(both))
    return W, rows, place, cnt
def show(text, at, d, out, wt=None):
    """cut the lines of one section (or one word) out of the page images"""
    from PIL import Image
    wt = wt or f'/tmp/print_{text}.words.tsv'; ids = scans(text)
    if not os.path.exists(wt): compare_to(text, d, wt[:-len('.words.tsv')])
    P = [l.rstrip('\n').split('\t') for l in open(wt, encoding='utf8')][1:]; hit = [p for p in P if (p[1] == at[1:] if at[0] == 'w' else p[0] == at)]
    if not hit: raise SystemExit(f'{at}: no such place')
    if all(q == '-' for p in hit for q in p[3:]):      # the OCR lost this word: the lines of its neighbours
        i = P.index(hit[0]); hit = P[max(0, i - 14):i + 15]
    x = next((x for x in range(len(ids)) if any(p[3 + x] != '-' for p in hit)), None)
    if x is None: raise SystemExit(f'{at}: found on no scan')
    box = collections.defaultdict(list); [box[int(p[3 + x].split(':')[0])].append([int(v) for v in p[3 + x].split(':')[1].split(',')]) for p in hit if p[3 + x] != '-']
    ims = []
    for leaf, B in sorted(box.items()):
        f = page_image(ids[x], leaf, d)
        im = Image.open(f).convert('RGB'); W = page_size(os.path.join(d, ids[x] + '_djvu.xml'), leaf); q = im.width / W[0]
        ims.append(im.crop((0, max(0, int((min(b[1] for b in B) - 90) * q)), im.width, min(im.height, int((max(b[3] for b in B) + 90) * q)))))
        print(f'{ids[x]} leaf n{leaf}')
    C = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims) + 12 * (len(ims) - 1)), 'red'); y = 0
    for i in ims: C.paste(i, (0, y)); y += i.height + 12
    C.save(out); print(out, C.size)
def sheet(text, d, pre, out, kinds='', chapters=''):
    """contact sheets OUT-1.png …: every reported place (of the kinds and chapters named, comma-separated; '' = all) as a strip of its line, numbered; the list goes to OUT.txt"""
    from PIL import Image, ImageDraw
    ids = scans(text); P = {l.split('\t')[1]: l.rstrip('\n').split('\t') for l in list(open(pre + '.words.tsv', encoding='utf8'))[1:]}; strips = []; note = []
    order = list(P); at = {n: i for i, n in enumerate(order)}
    for l in list(open(pre + '.tsv', encoding='utf8'))[1:]:
        kind, sec, w, theirs, tok, _ = l.rstrip('\n').split('\t')
        if kinds and kind not in kinds.split(',') or chapters and sec.split('.')[0] not in chapters.split(','): continue
        near = sorted(range(max(0, at[tok] - 14), min(len(order), at[tok] + 15)), key=lambda i: abs(i - at[tok]))
        i, x = next(((i, x) for i in near for x in range(len(ids)) if P[order[i]][3 + x] != '-'), (None, None)); note.append(f'{len(note) + 1}\t{kind}\t{sec}\tw{tok}\t{w}\t{theirs}')
        if i is None: note[-1] += '\tNOT FOUND ON THE SCANS'; continue
        leaf, c = P[order[i]][3 + x].split(':'); c = [int(v) for v in c.split(',')]; lost = i != at[tok]
        im = Image.open(page_image(ids[x], int(leaf), d)).convert('RGB'); wd = page_size(os.path.join(d, ids[x] + '_djvu.xml'), int(leaf))[0]; z = im.width / wd
        # a word the OCR lost: the whole width of the page, the line of its nearest neighbour and the lines around it; else its line and the next (divided words)
        l, t, r, u = (0, c[1] - 95, wd, c[3] + 95) if lost else (c[0] - 330, c[1] - 25, c[2] + 330, c[3] + 80)
        s = im.crop((max(0, int(l * z)), max(0, int(t * z)), min(im.width, int(r * z)), min(im.height, int(u * z)))); s.thumbnail((880, 150))
        if strips and lost and strips[-1][1] == (leaf, c[1] // 60): note[-1] += f'\tsee {strips[-1][2]}'; continue
        b = Image.new('RGB', (960, 156), 'white'); b.paste(s, (74, 3)); ImageDraw.Draw(b).text((4, 50), str(len(note)), fill='red', font_size=26); strips.append((b, (leaf, c[1] // 60) if lost else None, len(note)))
    for n in range(0, len(strips), 24):
        g = strips[n:n + 24]; S = Image.new('RGB', (1920, 156 * ((len(g) + 1) // 2)), 'white')
        for i, b in enumerate(g): S.paste(b[0], (960 * (i % 2), 156 * (i // 2)))
        S.save(f'{out}-{n // 24 + 1}.png'); print(f'{out}-{n // 24 + 1}.png')
    open(out + '.txt', 'w', encoding='utf8').write('\n'.join(note) + '\n'); print(len(note), 'places,', out + '.txt')
def page_image(s, leaf, d):
    f = os.path.join(d, f'{s}_n{leaf}.jpg')
    if not os.path.exists(f): get(f'https://archive.org/download/{s}/page/n{leaf}.jpg', f)
    return f
@functools.lru_cache(None)
def page_sizes(path): return [(int(m.group(1)), int(m.group(2))) for m in re.finditer(r'<OBJECT[^>]*?width="(\d+)" height="(\d+)"', open(path, encoding='utf8').read())]
def page_size(path, leaf):
    return page_sizes(path)[leaf]
def get(url, f):
    r = subprocess.run(['curl', '-fsSL', '-m', '300', '-o', f + '.part', url])
    if r.returncode: raise SystemExit(f'{url}: not available')
    os.replace(f + '.part', f)
def compare_to(text, d, pre):
    W, rows, place, cnt = compare(text, d)
    with open(pre + '.tsv', 'w', encoding='utf8') as f: f.write('kind\tsection\tsite\tprint (OCR)\ttoken\tleaf\n' + ''.join('\t'.join(map(str, r)) + '\n' for r in rows))
    with open(pre + '.words.tsv', 'w', encoding='utf8') as f: f.write('section\ttoken\tword\t' + '\t'.join(scans(text)) + '\n' + ''.join('\t'.join(map(str, p)) + '\n' for p in place))
    c = collections.Counter(r[0] for r in rows); q = sum(cnt.values()) + c['different'] + c['not in print'] + c['unread']
    print(f'{text}: {len(W)} printed words of the site, {q} looked up; confirmed by at least one scan: {dict(cnt)}; reported: {dict(c)}')
if __name__ == '__main__':
    if len(sys.argv) < 4: sys.exit(__doc__)
    a = sys.argv[1:]
    if a[0] == 'compare': compare_to(*a[1:4])
    elif a[0] == 'edition': edition(*a[1:4])
    elif a[0] == 'show': show(*a[1:])
    elif a[0] == 'sheet': sheet(*a[1:])
    elif a[0] == 'fetch':
        os.makedirs(a[2], exist_ok=True)
        for s in scans(a[1]):
            f = os.path.join(a[2], s + '_djvu.xml')
            if not os.path.exists(f): get(f'https://archive.org/download/{s}/{s}_djvu.xml', f)
            print(f)
    else: sys.exit(__doc__)
