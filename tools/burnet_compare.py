"""Compare a text on the site with its printed edition as digitised by Perseus (canonical-greekLit perseus-grc2):
Burnet's Plato (Stephanus sections, speaker labels) or a text divided into book / chapter / section (Marchant's Xenophon;
sections named 1.4, the book taken from the name of the data file: anabasis-5 = book 5). The site's own file says which: "scheme".
usage: burnet_compare.py TEXT_ID PERSEUS_GRC.xml [OUT_PREFIX]
Reports (stdout + OUT_PREFIX.tsv):
  - word differences: words missing on the site, extra words, different spellings (accents/breathing/elision ignored
    only where stated), with the Stephanus section;
  - words with a capital letter inside (a speaker name pasted into a word);
  - Stephanus boundaries: where a section starts on the site vs in Burnet (token offset);
and writes OUT_PREFIX_speakers.json: for every Stephanus section of the site, Burnet's speaker labels in order
(ΣΩ., ΜΕΝ. …) mapped onto the site's tokens — the reference for checking the speakers in the translations.
Nothing is changed; corrections go to tools/text_corrections.tsv after a philological decision."""
import sys, os, re, json, html, difflib, unicodedata as U

def nfd(s): return U.normalize('NFD', s)
def norm(w, accents=True):
    w = U.normalize('NFC', w).replace('᾽', '’').replace('ʼ', '’').replace("'", '’')
    w = re.sub(r'[^\w’]', '', w).lower().rstrip('’')
    if len(w) == 2 and w[1] == 'ι' and w[0] in 'ἧὧἇἥὥ': w = U.normalize('NFC', nfd(w[0]) + 'ͅ')   # Ἧι = ᾗ
    d = nfd(w).replace('̀', '́')
    if not accents: d = ''.join(c for c in d if not U.combining(c))
    return U.normalize('NFC', d)

def burnet(xml):
    s = open(xml, encoding='utf8').read()
    s = s[s.find('<body'):]
    s = re.sub(r'<(note|bibl)\b.*?</\1>', ' ', s, flags=re.S)
    # words Burnet brackets as spurious (<del>): kept and marked; the site must show them in [ ] (EDITORIAL.md)
    s = re.sub(r'<del\b[^>]*>(.*?)</del>', lambda m: ' ' + re.sub(r'(\S+)', '\x03\\1', re.sub(r'<[^>]+>', ' ', m.group(1))) + ' ', s, flags=re.S)
    s = re.sub(r'<milestone(?=[^>]*unit="section")[^>]*\bn="(\d+[a-e])"[^>]*/>', lambda m: ' \x01S' + m.group(1) + '\x01 ', s)
    s = re.sub(r'<label[^>]*>([^<]*)</label>', lambda m: ' \x01L' + m.group(1).strip() + '\x01 ', s)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    toks, sec, spk = [], None, None
    for piece in re.split(r'(\x01[SL][^\x01]*\x01)', t):
        if piece.startswith('\x01S'): sec = piece[2:-1]; continue
        if piece.startswith('\x01L'): spk = piece[2:-1]; toks.append(('\x02', sec, spk)); continue
        for w in re.split(r'[\s—–]+', piece):
            if norm(w): toks.append((w.replace('\x03', ''), sec, 'del' if '\x03' in w else None))
    return toks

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
            if norm(w): toks.append((w.strip('\x03\x04').replace('\x03', '').replace('\x04', ''), sec, 'del' if '\x03' in w else 'add' if '\x04' in w else None))
    if not toks: raise SystemExit(f'{xml}: no text' + (f' for book {book}' if book else ''))
    return toks

def is_steph(d): return d.get('scheme') == 'stephanus'
def load(text): return json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', text + '.json'), encoding='utf8'))
def edition(text, xml, d):
    """the edition's tokens for one data file of the site"""
    if is_steph(d): return burnet(xml)
    m = re.search(r'-(\d+)$', text); return textpart(xml, m.group(1) if m else None)

PART = {}      # token number → True: a later part of a printed word; False: starts one; missing: not known
def site(text):
    d = load(text)
    out = []
    for pg in d['pages']:
        for sc in pg[1]:
            k = f"{pg[0]}{'abcde'[sc[0] - 1]}" if is_steph(d) else f'{pg[0]}.{sc[0]}'
            # is the token the first / a later part of one printed word (οὔτε = οὔ + τε), or a word of its own (εἴ τε, Prm. 135a)?
            i, e = sc[2][0] - 1, sc[2][1]; F = lambda x: norm(re.sub(r'^[^\w]+|[^\w’]+$', '', x), False)
            for w in sc[1].split():
                if not F(w): continue
                got = ''; j = i
                while j < e and got != F(w) and len(got) < len(F(w)) + 1: got += F(d['W'][j][0]); j += 1
                if got != F(w): break
                PART.update({x + 1: x > i for x in range(i, j)}); i = j
            for i in range(sc[2][0] - 1, sc[2][1]): out.append((d['W'][i][0], k, i + 1))
    return out

def main():
    text, xml = sys.argv[1], sys.argv[2]; pre = sys.argv[3] if len(sys.argv) > 3 else f'/tmp/burnet_{text}'
    B = edition(text, xml, load(text)); S = site(text)
    bw = [b for b in B if b[0] != '\x02']
    # GLAUx splits οὔτε, οὐδέ, εἴτε, μηδέ … into two tokens: compare them joined (the site keeps its tokens)
    J = []
    for i, (w, k, n) in enumerate(S):
        pw, cw = (norm(J[-1][0], False) if J else ''), norm(w, False)
        pa = U.normalize('NFC', J[-1][0]) if J else ''
        if J and J[-1][3] == 1 and PART.get(n, True) and ((cw in ('τε', 'τ', 'θ') and pa in ('οὐ', 'οὔ', 'οὐκ', 'μή', 'μη', 'εἴ', 'εἰ', 'ἐάν', 'ἐὰν')) or (cw in ('δε', 'δ') and pa in ('οὐ', 'μή', 'μη'))):
            J[-1] = (J[-1][0] + w, J[-1][1], J[-1][2], 2); continue
        J.append((w, k, n, 1))
    S = [(w, k, n) for w, k, n, _ in J]
    a = [norm(w) for w, _, _ in S]; b = [norm(w) for w, _, _ in bw]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    rows = []; amap = {}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1): amap[j1 + k] = i1 + k
            continue
        if op == 'replace' and i2 - i1 == j2 - j1:
            for k in range(i2 - i1):
                amap[j1 + k] = i1 + k
                if norm(S[i1 + k][0], False) == norm(bw[j1 + k][0], False): kind = 'accent'
                else: kind = 'spelling'
                rows.append((kind, S[i1 + k][1], S[i1 + k][0], bw[j1 + k][0], S[i1 + k][2]))
            continue
        if op == 'insert' and all(x[2] == 'del' for x in bw[j1:j2]):
            rows.append(('bracketed word missing', S[i1][1] if i1 < len(S) else S[-1][1], '', ' '.join(w for w, _, _ in bw[j1:j2]), S[i1][2] if i1 < len(S) else '')); continue
        rows.append(({'delete': 'extra on site', 'insert': 'missing on site', 'replace': 'different words'}[op],
                      S[i1][1] if i1 < len(S) else S[-1][1], ' '.join(w for w, _, _ in S[i1:i2]),
                      ' '.join(w for w, _, _ in bw[j1:j2]), S[i1][2] if i1 < len(S) else ''))
    for w, k, n in S:
        if any(c.isupper() and p.islower() for p, c in zip(w, w[1:])): rows.append(('capital inside word', k, w, '', n))
    # Stephanus boundaries: first Burnet token of each section, mapped to the site
    first = {}
    for j, (w, sec, _) in enumerate(bw):
        if sec and sec not in first: first[sec] = j
    sstart = {}
    for i, (w, k, n) in enumerate(S):
        sstart.setdefault(k, i)
    for sec, j in first.items():
        if sec in sstart and j in amap and amap[j] != sstart[sec]:
            rows.append(('boundary', sec, f'site starts at token {sstart[sec] + 1} ({S[sstart[sec]][0]})',
                         f'Burnet starts at token {amap[j] + 1} ({S[amap[j]][0]})', amap[j] - sstart[sec]))
    # speakers mapped onto the site's sections
    spk = {}; j = -1
    for t in B:
        if t[0] == '\x02':
            nxt = j + 1
            while nxt < len(bw) and nxt not in amap: nxt += 1
            if nxt < len(bw): spk.setdefault(S[amap[nxt]][1], []).append([t[2], amap[nxt] + 1])
        else: j += 1
    json.dump(spk, open(pre + '_speakers.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    with open(pre + '.tsv', 'w', encoding='utf8') as f:
        f.write('kind\tsection\tsite\tBurnet\ttoken/offset\n')
        for r in rows: f.write('\t'.join(str(x) for x in r) + '\n')
    from collections import Counter
    print(text, len(S), 'site tokens,', len(bw), 'Burnet tokens;', dict(Counter(r[0] for r in rows)))

if __name__ == '__main__': main()
