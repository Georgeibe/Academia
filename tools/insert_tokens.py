"""Insert words into a published text without losing what is tied to the other words (used by tools/apply_glosses.py for
the lines "after FORM: words" of tools/text_corrections.tsv).
Tied by number, moved along here: section borders, syntax marks C, preposition marks PC, idioms I, readings in context AC,
textual notes TN, sentence members R, source and review status S and Q. The new words get '-' in R, S, Q: their cards come
from tools/token_fixes.tsv, their members from tools/role_fixes.tsv, their status from tools/provenance.py.
Tied by section and form ("ἐστιν#2"): the lines of token_fixes, role_fixes, alt_context … — tools/key_check.py proves
that every such line still means the same word."""
def insert_tokens(d, pos, words, sc=None):
    """words go before the present token number pos (0-based); sc = the section that receives them"""
    k = len(words); W = d['W']; near = W[pos - 1] if pos else W[0]
    mv = lambda i: i + k if i >= pos else i              # 0-based numbers
    for j, f in enumerate(words): W.insert(pos + j, [f, near[1], near[2], '', ''])
    for pg in d['pages']:
        for s in pg[1]:
            x, y = s[2]                                  # 1-based, inclusive
            if s is sc: s[2] = [x, y + k]
            elif x - 1 >= pos: s[2] = [x + k, y + k]
            elif y > pos: s[2] = [x, y + k]
    if d.get('C'): d['C'] = [[mv(c[0]), c[1], [mv(i) for i in c[2]], [mv(i) for i in c[3]]] + c[4:] for c in d['C']]
    if d.get('I'): d['I'] = [[[mv(i) for i in x[0]]] + x[1:] for x in d['I']]
    if d.get('PC'): d['PC'] = {str(mv(int(i))): v for i, v in d['PC'].items()}
    for key in ('AC', 'TN'):                             # keyed by the 1-based number the page uses
        if d.get(key): d[key] = {str(mv(int(i) - 1) + 1): v for i, v in d[key].items()}
    if d.get('GC'): d['GC'] = {str(mv(int(i) - 1) + 1): [mv(j - 1) + 1 for j in v] for i, v in d['GC'].items()}
    for key in ('R', 'S', 'Q'):
        if isinstance(d.get(key), str) and len(d[key]) == len(W) - k: d[key] = d[key][:pos] + '-' * k + d[key][pos:]

def place(d, sc, ins):
    """(0-based place, words) of "after FORM[#n]: words" / "at the start: words" (last column of text_corrections.tsv) in the section sc"""
    import re
    from token_select import one
    a, b = sc[2]; m = re.fullmatch(r'(?:after (\S+)|at the start): (.+)', ins)
    if not m: raise ValueError(f'"after FORM#n: words" or "at the start: words", not {ins!r}')
    return one(d['W'], a - 1, b, m[1]) + 1 if m[1] else a - 1, m[2].split()

def insert_section(d, page, sec, text, words, before):
    """a whole section the site lacks (Marchant brackets An. 4.1.1–4), put before the section `before` ("1.5"); its words like insert_tokens"""
    pg, i = next((pg, i) for pg in d['pages'] for i, s in enumerate(pg[1]) if f'{pg[0]}.{s[0]}' == before); assert pg[0] == page
    pos = pg[1][i][2][0] - 1; insert_tokens(d, pos, words); pg[1].insert(i, [sec, text, [pos + 1, pos + len(words)]])

def strip_signs(w):
    """the word the editor reads in a printed form with signs: [ἀνα]λεγόμενον → λεγόμενον (An. 2.1.17), ⟨κατα⟩καινόντων → κατακαινόντων (Cyr. 4.2.24),
    [παρ]έχοιμι → ἔχοιμι (Cyr. 6.1.39: the prefix is gone, the word begins with a vowel and takes its smooth breathing)"""
    import re, unicodedata as U
    x = re.sub(r'\[[\w’]+\](?=[\w’])', '', w); y = re.sub(r'(?<=\w)[⟨⟩](?=\w)|(?<!\w)⟨(?=\w+⟩\w)', '', x).strip('«»“”.,·;:!?()—[]⟨⟩')
    if x != w and U.normalize('NFD', y[:1])[:1].lower() in tuple('αεηιουω') and not re.search('[\u0313\u0314]', U.normalize('NFD', y)): q = U.normalize('NFD', y); y = U.normalize('NFC', q[0] + '\u0313' + q[1:])
    return y

def move_border(d, c):
    """section border as printed (Cyr. 4.4.3): a line of text_corrections.tsv ending in "border: the first N words of SECTION belong here" gives the first N
    words of the next section to this one. No token moves. True if the border was moved now, None if it stands there already"""
    import re, unicodedata as U
    n, nxt = re.fullmatch(r'border: the first (\d+) words? of (\S+) belong here', c[7]).groups(); n = int(n); S = {f'{pg[0]}.{s[0]}': s for pg in d['pages'] for s in pg[1]}; a, b = S[c[1]], S[nxt]; g = b[1].split(' ')
    words = U.normalize('NFC', c[3])[len(U.normalize('NFC', c[2])):].split()
    if [U.normalize('NFC', x) for x in g[:n]] != words: return None
    assert a[1].endswith(c[2]) and a[2][1] + 1 == b[2][0] and [strip_signs(x) for x in g[:n]] == [w[0] for w in d['W'][b[2][0] - 1:b[2][0] - 1 + n]], c[:2]
    a[1] += ' ' + ' '.join(g[:n]); b[1] = ' '.join(g[n:]); a[2] = [a[2][0], a[2][1] + n]; b[2] = [b[2][0] + n, b[2][1]]; return True

def add_marks(text, d):
    """syntax marks of restored words (tools/syntax_marks.tsv): the treebank does not have them, constructions.py cannot find them.
    text|section|head FORM#n|code|members: +1 -2 …|governor: -3|reason — numbers count words from the head. A head that is not one word, or a number outside the text, stops the run (ValueError)"""
    import os
    from token_select import one_in
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'syntax_marks.tsv'); n = 0; num = lambda x, h: [h + int(k) for k in x.split()]
    for l in open(f, encoding='utf8') if os.path.exists(f) else []:
        c = l.rstrip('\n').split('|')
        if c[0] != text or len(c) < 7: continue
        h = one_in(d, c[1], c[2]); m = [h, c[3], num(c[4], h), num(c[5], h)]
        if any(not 0 <= i < len(d['W']) for i in m[2] + m[3]): raise ValueError(f'syntax_marks.tsv: a number outside the text: {l.strip()[:80]}')
        d['C'] = sorted([x for x in d.get('C', []) if x[:2] != m[:2]] + [m]); n += 1
    return n

def restored(text, d):
    """numbers of the words put back into a published text (role_fixes.tsv, reason "… restored …"): GLAUx does not have
    them, so the alignment of roles.py and provenance.py with GLAUx passes over them"""
    import os
    from token_select import token_hits
    out = set(); f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'role_fixes.tsv')
    for l in open(f, encoding='utf8'):
        c = l.rstrip('\n').split('|')
        if c[0] == text and len(c) > 4 and "[ ] restored" in c[4]: out.update(token_hits(d, c[1], c[2]))
    return out
