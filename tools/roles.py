"""Sentence members (subject, predicate, objects, attributes, adverbials …) for the reader's "Sentence members" button.
For every treebank text: read the dependency tree (GLAUx; the same alignment to the site tokens as tools/constructions.py)
and write data['R'] = one character per token of data['W'] (codes below; '-' = none / not aligned) and
data['Rsrc'] = 'manual' | 'auto' | 'mixed' (share of sentences annotated by hand in GLAUx).
Run after constructions.py / apply_glosses.py (any change of the token list needs a rerun: test_data.py checks the length).
usage: roles.py [text ...]   (default: all texts in TEXTS; needs the GLAUx clone in /tmp/gt/glaux/xml)"""
import sys, os, re, json, collections, unicodedata as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insert_tokens import restored
from token_select import one_in, write_all
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GX = '/tmp/gt/glaux/xml/'
TEXTS = {'apology': ('0059-002', None), 'euthyphro': ('0059-001', None), 'crito': ('0059-003', None), 'phaedo': ('0059-004', None), 'alcibiades': ('0059-013', None), 'hippiasmajor': ('0059-025', None), 'laches': ('0059-019', None), 'charmides': ('0059-018', None), 'ion': ('0059-027', None), 'protagoras': ('0059-022', None), 'meno': ('0059-024', None), 'gorgias': ('0059-023', None), 'phaedrus': ('0059-012', None), 'psymposium': ('0059-011', None), 'theaetetus': ('0059-006', None), 'sophist': ('0059-007', None), 'statesman': ('0059-008', None), 'parmenides': ('0059-009', None),
         'xapology': ('0032-005', None), 'symposium': ('0032-004', None), 'oeconomicus': ('0032-003', None)}
TEXTS.update({f'anabasis-{n}': ('0032-006', str(n)) for n in range(1, 8)})
TEXTS.update({f'cyropaedia-{n}': ('0032-007', str(n)) for n in range(1, 9)})
TEXTS.update({f'memorabilia-{n}': ('0032-002', str(n)) for n in range(1, 5)})
CODE = dict(subj='s', pred='p', pnom='n', obj='o', iobj='i', attr='a', adv='d', isubj='S', ipred='P', conj='c', art='t')

def nfc(s): return U.normalize('NFC', s)
G2W = {'ηι': 'η', 'ωι': 'ω'}      # GLAUx keeps the iota adscript of Burnet's capitals (Ἧι): ᾗ on the site; a question mark can be glued to its next word
ADSCR = {'ωι': 'ω', 'ηι': 'η'}   # ὧι, ἧι = ᾧ, ᾗ
def base(s): b = nfc(''.join(c for c in U.normalize('NFD', s) if not U.combining(c))).lower(); return ADSCR.get(b, b)

def role(t, T):
    pt = t['pt']; r = t['rel']; h = T.get(t.get('head')) or {}
    hp = h.get('pt', '---------')
    # the real head of a coordinated member is the head of the coordination
    if hp[0] in 'c-' and h.get('rel', '').startswith('COORD') or h.get('rel') == 'AuxP':
        g = T.get(h.get('head')) or {}
        if g: hp = g.get('pt', hp)
    if pt[0] == 'l': return 'art'
    if r in ('AuxC', 'AuxY', 'AuxZ', 'AuxP', 'COORD', 'AuxV') or pt[0] in ('c', 'r', 'g', 'd') and r not in ('ADV', 'PNOM', 'OBJ', 'SBJ', 'ATR', 'PRED'):
        return 'conj' if pt[0] in ('c', 'r', 'g') or r in ('AuxC', 'AuxY', 'AuxZ', 'AuxP', 'COORD') else 'adv'
    if pt[0] == 'v':
        if pt[4] == 'n': return 'ipred'
        if pt[4] == 'p':
            return {'SBJ': 'subj', 'OBJ': {'a': 'obj', 'g': 'iobj', 'd': 'iobj'}.get(pt[7], 'ipred'), 'ATR': 'attr', 'PNOM': 'pnom'}.get(r, 'ipred')      # by its case, as every other word (until December 23, 2026 every participle was "object")
        return 'pred'
    if r == 'SBJ': return 'isubj' if hp[0] == 'v' and hp[4] in 'np' else 'subj'
    if r in ('PNOM', 'OCOMP'): return 'pnom'
    if r == 'OBJ': return 'obj' if pt[7] == 'a' else 'iobj'
    if r in ('ATR', 'APOS'): return 'attr'
    if r == 'ADV': return 'adv'
    if r == 'PRED': return 'pred'
    return None

def fixes(text, d):
    """hand corrections of the text: [(token, code)]; tools/role_fixes.tsv: text|page.section|form or form#n|code|reason. A wrong line stops the run"""
    out = []; fx = os.path.join(ROOT, 'tools', 'role_fixes.tsv')
    for ln in (open(fx, encoding='utf8') if os.path.exists(fx) else ()):
        c = ln.rstrip('\n').split('|')
        if ln.startswith('#') or len(c) < 5 or c[0] != text: continue
        try: i = one_in(d, c[1], c[2])
        except ValueError as e: sys.exit(f'role_fixes.tsv: no such word or code: {ln.strip()[:80]} — {e}')
        if c[3] not in set(CODE.values()) | {'-'}: sys.exit(f'role_fixes.tsv: no such word or code: {ln.strip()[:80]}')
        out.append((i, c[3]))
    return out

def run(text):
    xf, book = TEXTS[text]; xmlf = GX + xf + '.xml'; dataf = os.path.join(ROOT, 'data', text + '.json')
    if not os.path.exists(xmlf):
        print(text, 'skipped: no', xmlf); return
    toks = []; sid = 0; man = {}
    for m in re.finditer(r'<sentence ([^>]*)>|<word ([^>]*)/>', open(xmlf, encoding='utf8').read()):
        if m.group(2) is None:
            sid += 1; man[sid] = 'analysis="manual"' in m.group(1); continue
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(2)))
        if book and a.get('div_book') != book: continue
        a['sid'] = sid; a['form'] = nfc(a['form']); a['pt'] = a.get('postag', '---------').ljust(9, '-')
        a['rel'] = a.get('relation', '').split('_')[0]; toks.append(a)
    T = {t['id']: t for t in toks}
    d = json.load(open(dataf, encoding='utf8')); W = d['W']
    put = restored(text, d); BW = [base(w[0]) for i, w in enumerate(W) if i not in put]; NO = [i for i in range(len(W)) if i not in put]
    words = [t for t in toks if t['pt'][0] not in 'u' and t['form'] not in ('', '·', ',', '.', ';')]
    idx = {}; wi = 0
    for k, t in enumerate(words):          # = the alignment in tools/constructions.py
        f = base(t['form'].lstrip(';·')); f = G2W.get(f, f)
        for j in range(wi, min(wi + 6, len(BW))):
            if BW[j] == f:
                idx[t['id']] = NO[j]; wi = j + 1; break
        else:
            nx = [base(x['form'].lstrip(';·')) for x in words[k + 1:k + 3]]
            for j in range(wi, min(wi + 400, len(BW) - 2)):
                if BW[j] == f and BW[j + 1:j + 1 + len(nx)] == nx:
                    idx[t['id']] = NO[j]; wi = j + 1; break
    R = ['-'] * len(W); st = collections.Counter()
    for t in words:
        if t['id'] not in idx: continue
        r = role(t, T)
        if r: R[idx[t['id']]] = CODE[r]; st[r] += 1
    nfx = 0
    for i, c in fixes(text, d): R[i] = c; nfx += 1
    sids = {t['sid'] for t in words}
    m = sum(1 for s in sids if man.get(s)) / max(1, len(sids))
    d['R'] = ''.join(R); d['Rsrc'] = 'manual' if m > .95 else 'auto' if m < .05 else 'mixed'
    write_all({dataf: d})
    print(text, 'aligned', len(idx), 'of', len(words), 'tokens', len(W), d['Rsrc'], dict(st), 'hand corrections:', nfx)

for t in (sys.argv[1:] or TEXTS):      # all corrections of all texts first: a wrong line of the last text must not leave the others written
    f = os.path.join(ROOT, 'data', t + '.json')
    if os.path.exists(f): fixes(t, json.load(open(f, encoding='utf8')))
for t in (sys.argv[1:] or TEXTS):
    run(t)
